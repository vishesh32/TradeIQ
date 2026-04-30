import json
from datetime import datetime
from typing import Optional

from sqlmodel import Field, SQLModel, Session, select

from app.models.database import engine


class SimPosition(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    symbol: str
    quantity: float
    avg_entry_price: float
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)


class SimAccount(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    cash: float = 100_000.0
    updated_at: datetime = Field(default_factory=datetime.utcnow)


def get_or_create_account(session: Session) -> SimAccount:
    account = session.exec(select(SimAccount)).first()
    if not account:
        account = SimAccount()
        session.add(account)
        session.commit()
        session.refresh(account)
    return account


def execute_buy(symbol: str, quantity: float, price: float, session: Session) -> dict:
    account = get_or_create_account(session)
    cost = quantity * price
    if cost > account.cash:
        return {"status": "rejected", "reason": "insufficient cash"}

    existing = session.exec(select(SimPosition).where(SimPosition.symbol == symbol)).first()
    if existing:
        total_qty = existing.quantity + quantity
        existing.avg_entry_price = (
            existing.avg_entry_price * existing.quantity + price * quantity
        ) / total_qty
        existing.quantity = total_qty
        existing.updated_at = datetime.utcnow()
    else:
        session.add(
            SimPosition(symbol=symbol, quantity=quantity, avg_entry_price=price)
        )

    account.cash -= cost
    account.updated_at = datetime.utcnow()
    session.commit()
    return {"status": "filled", "symbol": symbol, "quantity": quantity, "price": price}


def execute_sell(symbol: str, quantity: float, price: float, session: Session) -> dict:
    account = get_or_create_account(session)
    position = session.exec(
        select(SimPosition).where(SimPosition.symbol == symbol)
    ).first()

    if not position or position.quantity < quantity:
        return {"status": "rejected", "reason": "insufficient shares"}

    proceeds = quantity * price
    position.quantity -= quantity
    if position.quantity == 0:
        session.delete(position)

    account.cash += proceeds
    account.updated_at = datetime.utcnow()
    session.commit()
    return {"status": "filled", "symbol": symbol, "quantity": quantity, "price": price}


def get_portfolio_state(session: Session) -> dict:
    account = get_or_create_account(session)
    positions = session.exec(select(SimPosition)).all()
    return {
        "cash": account.cash,
        "positions": [
            {
                "symbol": p.symbol,
                "quantity": p.quantity,
                "avg_entry_price": p.avg_entry_price,
            }
            for p in positions
            if p.quantity > 0
        ],
    }


def portfolio_market_value(session: Session, marks: dict[str, float]) -> float:
    state = get_portfolio_state(session)
    equity = state["cash"]
    for p in state["positions"]:
        px = marks.get(p["symbol"], p["avg_entry_price"])
        equity += p["quantity"] * px
    return equity


def attach_unrealized_pnl(
    session: Session, marks: dict[str, float]
) -> dict:
    state = get_portfolio_state(session)
    positions_out = []
    unrealized_total = 0.0
    for p in state["positions"]:
        mark = marks.get(p["symbol"], p["avg_entry_price"])
        qty = p["quantity"]
        cost_basis = qty * p["avg_entry_price"]
        mkt = qty * mark
        pnl = mkt - cost_basis
        unrealized_total += pnl
        positions_out.append(
            {
                **p,
                "mark_price": mark,
                "unrealized_pnl": pnl,
            }
        )
    return {
        "cash": state["cash"],
        "positions": positions_out,
        "unrealized_pnl_total": unrealized_total,
        "marks": marks,
    }
