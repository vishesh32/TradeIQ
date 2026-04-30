from datetime import datetime
from typing import Optional

from sqlmodel import Field, SQLModel


class UserPattern(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    pattern_type: str
    value: str
    confidence: float
    observed_count: int = 0
    last_updated: datetime = Field(default_factory=datetime.utcnow)


class UserDecision(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    formula_id: int = Field(foreign_key="tradeformula.id")
    decision: str
    modification: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
