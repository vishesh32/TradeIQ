from sqlmodel import SQLModel, create_engine, Session

DATABASE_URL = "sqlite:///./tradeiq.db"
engine = create_engine(DATABASE_URL, echo=False)


def get_session():
    with Session(engine) as session:
        yield session


def create_db():
    # Ensure all table models are registered on SQLModel.metadata
    from app.models import trade, pattern  # noqa: F401
    from app.services.portfolio_sim import SimAccount, SimPosition  # noqa: F401

    SQLModel.metadata.create_all(engine)
