# Shared starter code | Reviewer: Abdul Razzaq. Coordinate interface changes before editing.
from sqlalchemy import JSON, Column, Date, ForeignKey, Index, Integer, String, text

from cc.db import Base, uid


class Application(Base):
    __tablename__ = "applications"
    id = Column(String, primary_key=True, default=lambda: "CC-" + uid()[:10].upper())
    address_id = Column(ForeignKey("addresses.id"), nullable=False)
    package_id = Column(ForeignKey("packages.id"), nullable=False)
    quote = Column(JSON, nullable=False)
    state = Column(String, nullable=False)
    version = Column(Integer, default=1, nullable=False)
    created = Column(Date, nullable=False)
    approved = Column(Date)
    __table_args__ = (
        Index(
            "one_open_application",
            "address_id",
            unique=True,
            postgresql_where=text("state != 'closed'"),
            sqlite_where=text("state != 'closed'"),
        ),
    )


class Document(Base):
    __tablename__ = "application_documents"
    app_id = Column(ForeignKey("applications.id"), primary_key=True)
    name = Column(String, primary_key=True)
    state = Column(String, default="missing", nullable=False)
