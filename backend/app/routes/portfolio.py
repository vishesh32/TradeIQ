from fastapi import APIRouter, Depends
from sqlmodel import Session

from app.models.database import get_session
from app.services.portfolio_sim import get_portfolio_state

router = APIRouter(prefix="/api/portfolio", tags=["portfolio"])


@router.get("")
def get_portfolio(session: Session = Depends(get_session)):
    state = get_portfolio_state(session)

    positions_with_pl = []
    for p in state["positions"]:
        mock_current = p["avg_entry_price"] * 1.05
        pl = (mock_current - p["avg_entry_price"]) * p["quantity"]
        pl_pct = (
            (mock_current - p["avg_entry_price"]) / p["avg_entry_price"]
        ) * 100
        positions_with_pl.append(
            {
                **p,
                "current_price": round(mock_current, 2),
                "market_value": round(mock_current * p["quantity"], 2),
                "unrealised_pl": round(pl, 2),
                "unrealised_pl_pct": round(pl_pct, 2),
            }
        )

    total_positions_value = sum(pp["market_value"] for pp in positions_with_pl)

    return {
        "cash": round(state["cash"], 2),
        "positions_value": round(total_positions_value, 2),
        "total_value": round(state["cash"] + total_positions_value, 2),
        "positions": positions_with_pl,
    }
