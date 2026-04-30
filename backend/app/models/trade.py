from datetime import datetime
from typing import Optional

from sqlmodel import Field, SQLModel


class TradeFormula(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    raw_input: str
    formula_json: str
    confidence: float
    signals_json: str
    status: str = "pending"
    flag_reason: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    executed_at: Optional[datetime] = None


class TradeExecution(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    formula_id: int = Field(foreign_key="tradeformula.id")
    symbol: str
    side: str
    quantity: float
    price_at_execution: Optional[float] = None
    status: str = "queued"
    created_at: datetime = Field(default_factory=datetime.utcnow)
