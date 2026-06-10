from sqlmodel import Session, SQLModel, create_engine
from app.config import settings

# echo=True logs SQL queries — useful for debugging, disable in production
engine = create_engine(
    settings.DATABASE_URL,
    echo=settings.DEBUG,
    pool_pre_ping=True,      # Reconnect on stale connections
    pool_recycle=300,        # Recycle connections every 5 minutes
)


def create_db_and_tables() -> None:
    """Create all tables defined in SQLModel models.
    Used in development; in production, use Alembic migrations instead.
    """
    SQLModel.metadata.create_all(engine)


def get_session():
    """FastAPI dependency that yields a database session."""
    with Session(engine) as session:
        yield session
