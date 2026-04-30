import json
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from sqlmodel import Session, select

from app.agent.learner import get_proactive_advice, get_user_context, record_decision
from app.agent.tradeiq import analyse_input
from app.models.database import get_session
from app.models.trade import TradeExecution, TradeFormula
from app.services.portfolio_sim import execute_buy, execute_sell, get_portfolio_state

router = APIRouter(prefix="/api/agent", tags=["agent"])


class AnalyseRequest(BaseModel):
    input: str


class DecisionRequest(BaseModel):
    modification: str | None = None
    reason: str | None = None


def _parse_sse_data_line(chunk: str) -> dict | None:
    for line in chunk.split("\n"):
        line = line.strip()
        if not line.startswith("data:"):
            continue
        raw = line[5:].strip()
        if raw == "[DONE]":
            continue
        try:
            return json.loads(raw)
        except json.JSONDecodeError:
            continue
    return None


@router.post("/analyse")
def analyse(req: AnalyseRequest, session: Session = Depends(get_session)):
    user_context = get_user_context(session)

    formula_record = TradeFormula(
        raw_input=req.input,
        formula_json="{}",
        confidence=0.0,
        signals_json="[]",
        status="pending",
    )
    session.add(formula_record)
    session.commit()
    session.refresh(formula_record)
    formula_id = formula_record.id
    assert formula_id is not None

    def event_stream():
        final_formula: dict | None = None
        for chunk in analyse_input(req.input, user_context):
            yield chunk
            parsed = _parse_sse_data_line(chunk)
            if parsed and parsed.get("type") == "formula":
                final_formula = parsed.get("data")

        fr = session.get(TradeFormula, formula_id)
        if fr and final_formula:
            fr.formula_json = json.dumps(final_formula)
            fr.confidence = float(final_formula.get("confidence") or 0.0)
            fr.signals_json = json.dumps(
                {
                    "supporting": final_formula.get("signals_supporting") or [],
                    "against": final_formula.get("signals_against") or [],
                }
            )
            if final_formula.get("flags"):
                fr.status = "flagged"
                fr.flag_reason = "; ".join(final_formula["flags"])
            session.add(fr)
            session.commit()

        yield f"data: {json.dumps({'type': 'formula_id', 'id': formula_id})}\n\n"

    return StreamingResponse(event_stream(), media_type="text/event-stream")


@router.post("/approve/{formula_id}")
def approve(
    formula_id: int,
    req: DecisionRequest,
    session: Session = Depends(get_session),
):
    formula = session.get(TradeFormula, formula_id)
    if not formula:
        raise HTTPException(status_code=404, detail="Formula not found")

    record_decision(formula_id, "approved", req.modification, session)

    try:
        formula_data = json.loads(formula.formula_json)
    except json.JSONDecodeError as e:
        raise HTTPException(status_code=400, detail="Invalid formula JSON") from e

    portfolio = get_portfolio_state(session)
    total_value = portfolio["cash"] + sum(
        p["quantity"] * p["avg_entry_price"] for p in portfolio["positions"]
    )

    executions = []
    for pos in formula_data.get("positions", []):
        symbol = str(pos["symbol"]).upper()
        action = str(pos["action"]).lower()
        size_pct = float(pos.get("size_value", 5)) / 100
        dollar_amount = total_value * size_pct
        mock_price = 150.0
        quantity = round(dollar_amount / mock_price, 4)

        if action == "buy":
            result = execute_buy(symbol, quantity, mock_price, session)
        else:
            result = execute_sell(symbol, quantity, mock_price, session)

        execution = TradeExecution(
            formula_id=formula_id,
            symbol=symbol,
            side=action,
            quantity=quantity,
            price_at_execution=mock_price,
            status=result["status"],
        )
        session.add(execution)
        executions.append(result)

    formula.status = "complete"
    formula.executed_at = datetime.utcnow()
    session.add(formula)
    session.commit()

    return {"status": "executed", "executions": executions}


@router.post("/reject/{formula_id}")
def reject(
    formula_id: int,
    req: DecisionRequest,
    session: Session = Depends(get_session),
):
    formula = session.get(TradeFormula, formula_id)
    if not formula:
        raise HTTPException(status_code=404, detail="Formula not found")

    record_decision(formula_id, "rejected", req.reason, session)
    formula.status = "rejected"
    session.add(formula)
    session.commit()

    return {"status": "rejected"}


@router.get("/advice")
def get_advice(session: Session = Depends(get_session)):
    portfolio = get_portfolio_state(session)
    advice = get_proactive_advice(portfolio, session)
    return {"advice": advice}


@router.get("/history")
def get_history(session: Session = Depends(get_session)):
    formulas = session.exec(
        select(TradeFormula).order_by(TradeFormula.created_at.desc()).limit(10)
    ).all()
    history = []
    for f in formulas:
        summary = ""
        if f.formula_json and f.formula_json != "{}":
            try:
                summary = json.loads(f.formula_json).get("plain_english_summary", "") or ""
            except json.JSONDecodeError:
                summary = ""
        history.append(
            {
                "id": f.id,
                "raw_input": f.raw_input,
                "confidence": f.confidence,
                "status": f.status,
                "created_at": f.created_at.isoformat(),
                "summary": summary,
            }
        )
    return {"history": history}
