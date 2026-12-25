import os
from collections.abc import Iterator

from sqlalchemy import create_engine
from sqlalchemy.orm import Session

LOCAL = "postgresql+psycopg://assistant:local-only@localhost:5432/assistant"
DATABASE_URL = os.environ.get("DATABASE_URL", LOCAL)

engine = create_engine(DATABASE_URL, pool_pre_ping=True)


def get_session() -> Iterator[Session]:
    """One session per request. Uncommitted work is rolled back."""
    with Session(engine) as session:
        yield session