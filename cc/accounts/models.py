# Shared starter code | Reviewer: Iftikhar. Coordinate interface changes before editing.
"""Additive tables. Existing customers, addresses and installations stay intact."""

from sqlalchemy import BigInteger, Column, ForeignKey, String

from cc.db import Base, uid


class Account(Base):
    __tablename__ = "customer_accounts"
    owner = Column(ForeignKey("customers.id"), primary_key=True)
    email = Column(String(254), unique=True, nullable=False)
    password_hash = Column(String(256), nullable=False)
    created = Column(BigInteger, nullable=False)


class LoginSession(Base):
    __tablename__ = "login_sessions"
    id = Column(String(32), primary_key=True, default=uid)
    owner = Column(ForeignKey("customer_accounts.owner"), index=True, nullable=False)
    expires = Column(BigInteger, nullable=False, index=True)
