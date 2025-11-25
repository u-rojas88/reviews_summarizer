from __future__ import annotations
from contextlib import contextmanager
from sqlmodel import SQLModel, create_engine, Session
from ..core.settings import settings

engine = create_engine(settings.database_url, echo=False)


def init_db() -> None:
    # Import models to register metadata
    from . import models  # noqa: F401
    SQLModel.metadata.create_all(engine)


@contextmanager
def get_session():
    session = Session(engine)
    try:
        yield session
    finally:
        session.close()
