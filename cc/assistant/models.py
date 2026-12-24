# Shared starter code | Reviewer: Abdul Razzaq. Coordinate interface changes before editing.
from sqlalchemy import JSON, Column, ForeignKey, Integer, String

from cc.db import Base, uid


class Conversation(Base):
    __tablename__ = "conversations"
    id = Column(String, primary_key=True, default=uid)
    owner = Column(ForeignKey("customers.id"), nullable=False)
    remote = Column(String)
    mode = Column(String, nullable=False)
    messages = Column(JSON, default=list, nullable=False)


class Action(Base):
    __tablename__ = "agent_actions"
    id = Column(String, primary_key=True, default=uid)
    owner = Column(ForeignKey("customers.id"), nullable=False)
    operation = Column(String, nullable=False)
    trace = Column(String, index=True, nullable=False)
    args = Column(JSON, nullable=False)
    snapshot = Column(JSON, nullable=False)
    status = Column(String, default="pending", nullable=False)
    expires = Column(Integer, nullable=False)
    result = Column(JSON)
