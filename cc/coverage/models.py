# Shared starter code | Reviewer: Dastageer. Coordinate interface changes before editing.
from sqlalchemy import Boolean, CheckConstraint, Column, Integer, String

from cc.db import Base


class Area(Base):
    __tablename__ = "service_areas"
    name = Column(String, primary_key=True)
    city = Column(String, default="Lahore", nullable=False)
    limit = Column(Integer, nullable=False)
    ports = Column(Integer, nullable=False)
    survey = Column(Boolean, default=False, nullable=False)
    __table_args__ = (CheckConstraint("ports >= 0"),)
