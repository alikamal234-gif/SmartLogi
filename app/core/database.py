from sqlalchemy import create_engine
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import sessionmaker, declarative_base

from app.core.config import DATABASE_URL


engine = create_engine(DATABASE_URL)

SessionLocal = sessionmaker(bind=engine)

Base = declarative_base()


def is_unique_violation(exc: IntegrityError) -> bool:
    """Distingue un doublon des autres erreurs de la base."""
    return (
        getattr(exc.orig, "sqlstate", None) == "23505"
        or getattr(exc.orig, "sqlite_errorname", None) == "SQLITE_CONSTRAINT_UNIQUE"
    )


def get_db():
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()
