# Shared starter code | Reviewer: Quratulain. Coordinate interface changes before editing.
from sqlalchemy import Column, Integer, String

from cc.db import Base


class Package(Base):
    __tablename__ = "packages"
    id = Column(String, primary_key=True)
    name = Column(String, nullable=False)
    speed = Column(Integer, nullable=False)
    price = Column(Integer, nullable=False)
    install = Column(Integer, default=5000, nullable=False)
    router = Column(Integer, default=3000, nullable=False)
    discount = Column(Integer, default=2000, nullable=False)
    version = Column(Integer, default=1, nullable=False)
