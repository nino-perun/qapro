"""Database addresses. The driver is psycopg 3 for both the application and the migrations."""

from __future__ import annotations


def sqlalchemy_url(url: str) -> str:
    """Turn a ``postgresql://`` address into the psycopg form that SQLAlchemy needs."""
    if url.startswith("postgresql+psycopg://"):
        return url
    if url.startswith("postgresql://"):
        return "postgresql+psycopg://" + url.removeprefix("postgresql://")
    raise ValueError("The database address must start with postgresql://.")
