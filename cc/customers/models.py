# Shared starter code | Reviewer: Abdul Razzaq. Coordinate interface changes before editing.
from sqlalchemy import Boolean, Column, ForeignKey, Integer, String

from cc.db import Base


class Customer(Base):
    __tablename__ = "customers"
    id = Column(String, primary_key=True)
    name = Column(String, nullable=False)
    email = Column(String, nullable=False)
    phone = Column(String, nullable=False)
    sms = Column(Boolean, default=True, nullable=False)
    mail = Column(Boolean, default=True, nullable=False)
    alerts = Column(Boolean, default=False, nullable=False)
    version = Column(Integer, nullable=False, default=1)


class Address(Base):
    __tablename__ = "addresses"
    id = Column(String, primary_key=True)
    owner = Column(ForeignKey("customers.id"), unique=True, nullable=False)
    street = Column(String, nullable=False)
    area = Column(ForeignKey("service_areas.name"), nullable=False)
    version = Column(Integer, default=1, nullable=False)
