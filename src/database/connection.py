import os
from contextlib import contextmanager

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

import src.config  # noqa: F401  (loads .env)

engine = create_engine(os.environ["DATABASE_URL"], pool_pre_ping=True)
SessionLocal = sessionmaker(bind=engine, expire_on_commit=False)


@contextmanager
def session_scope():
    """Commit if everything succeeds, otherwise roll back."""
    with SessionLocal.begin() as session:
        yield session