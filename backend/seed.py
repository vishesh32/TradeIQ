import json
import sys
from datetime import datetime

sys.path.insert(0, ".")

from sqlmodel import Session

from app.models.database import create_db, engine
from app.models.pattern import UserDecision, UserPattern
from app.models.trade import TradeFormula

create_db()

with Session(engine) as session:
    f1 = TradeFormula(
        raw_input="buy some nvidia if it looks cheap",
        formula_json=json.dumps(
            {
                "intent": "buy nvidia on a dip",
                "positions": [
                    {
                        "symbol": "NVDA",
                        "action": "buy",
                        "size_value": 4,
                        "size_type": "percentage_of_portfolio",
                        "stop_loss_pct": 5,
                        "take_profit_pct": 15,
                        "reasoning": "strong AI tailwinds",
                    }
                ],
                "signals_supporting": ["strong earnings momentum", "AI capex cycle"],
                "signals_against": ["elevated valuation"],
                "confidence": 0.76,
                "flags": [],
                "plain_english_summary": "Buy a small position in Nvidia on any dip, with a 5% stop loss and 15% profit target.",
            }
        ),
        confidence=0.76,
        signals_json="[]",
        status="complete",
        created_at=datetime.utcnow(),
        executed_at=datetime.utcnow(),
    )
    session.add(f1)
    session.commit()
    session.refresh(f1)

    d1 = UserDecision(
        formula_id=f1.id,
        decision="approved",
        modification="reduced size from 8% to 4%",
        created_at=datetime.utcnow(),
    )

    f2 = TradeFormula(
        raw_input="go all in on tesla",
        formula_json=json.dumps(
            {
                "intent": "large tesla position",
                "positions": [
                    {
                        "symbol": "TSLA",
                        "action": "buy",
                        "size_value": 25,
                        "size_type": "percentage_of_portfolio",
                        "stop_loss_pct": 8,
                        "take_profit_pct": 20,
                        "reasoning": "user conviction",
                    }
                ],
                "signals_supporting": [],
                "signals_against": ["high volatility", "concentration risk"],
                "confidence": 0.45,
                "flags": [
                    "25% concentration exceeds recommended limits",
                    "low confidence",
                ],
                "plain_english_summary": "Large concentrated Tesla position — flagged for high risk.",
            }
        ),
        confidence=0.45,
        signals_json="[]",
        status="rejected",
        created_at=datetime.utcnow(),
    )
    session.add(f2)
    session.commit()
    session.refresh(f2)

    d2 = UserDecision(
        formula_id=f2.id,
        decision="rejected",
        modification=None,
        created_at=datetime.utcnow(),
    )

    f3 = TradeFormula(
        raw_input="protect my portfolio from a downturn",
        formula_json=json.dumps(
            {
                "intent": "defensive positioning",
                "positions": [
                    {
                        "symbol": "AAPL",
                        "action": "sell",
                        "size_value": 20,
                        "size_type": "percentage_of_portfolio",
                        "stop_loss_pct": 3,
                        "take_profit_pct": 10,
                        "reasoning": "reduce equity exposure",
                    }
                ],
                "signals_supporting": ["elevated VIX", "yield curve concerns"],
                "signals_against": ["strong corporate earnings"],
                "confidence": 0.71,
                "flags": [],
                "plain_english_summary": "Reduce equity exposure by trimming positions and moving to cash as a defensive measure.",
            }
        ),
        confidence=0.71,
        signals_json="[]",
        status="complete",
        created_at=datetime.utcnow(),
        executed_at=datetime.utcnow(),
    )
    session.add(f3)
    session.commit()
    session.refresh(f3)

    d3 = UserDecision(
        formula_id=f3.id,
        decision="approved",
        modification="tightened stop loss to 3%",
        created_at=datetime.utcnow(),
    )

    for d in [d1, d2, d3]:
        session.add(d)

    session.add(
        UserPattern(
            pattern_type="position_size",
            value="typically reduces suggested position sizes by half — prefers 3-5% positions",
            confidence=0.8,
            observed_count=2,
        )
    )
    session.add(
        UserPattern(
            pattern_type="risk_tolerance",
            value="rejects strategies below 0.6 confidence, always tightens stop losses",
            confidence=0.85,
            observed_count=3,
        )
    )
    session.add(
        UserPattern(
            pattern_type="concentration",
            value="uncomfortable with single positions above 10% of portfolio",
            confidence=0.9,
            observed_count=1,
        )
    )

    session.commit()

print("seeded 3 decisions and 3 patterns")
