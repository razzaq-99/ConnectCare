# Shared starter code | Reviewer: Abdul Razzaq. Coordinate interface changes before editing.
"""Shared transaction boundary. Business rules live under the corresponding feature."""

from datetime import datetime, timedelta, timezone
from uuid import uuid4

from sqlalchemy import create_engine, event
from sqlalchemy.orm import DeclarativeBase, sessionmaker

from .config import cfg

PKT = timezone(timedelta(hours=5), name="PKT")


def now():
    return datetime.now(PKT)


def uid():
    return uuid4().hex


class Base(DeclarativeBase):
    pass


engine = create_engine(cfg.database_url, pool_pre_ping=True, hide_parameters=True)
if engine.dialect.name == "sqlite":

    @event.listens_for(engine, "connect")
    def sqlite(dbapi, _):
        dbapi.execute("PRAGMA foreign_keys=ON")
        dbapi.execute("PRAGMA busy_timeout=12000")
        dbapi.isolation_level = None

    @event.listens_for(engine, "begin")
    def reserve(connection):
        connection.exec_driver_sql("BEGIN IMMEDIATE")


Session = sessionmaker(engine, expire_on_commit=False)


class Rejected(Exception):
    def __init__(self, message, status=409):
        self.message, self.status = message, status
        super().__init__(message)


def require(ok, message="Record unavailable.", status=409):
    if not ok:
        raise Rejected(message, status)
