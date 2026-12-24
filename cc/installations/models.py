# Shared starter code | Reviewer: Shahbaz. Coordinate interface changes before editing.
from sqlalchemy import Column, DateTime, ForeignKey, Index, Integer, String, text

from cc.db import Base, uid


class Slot(Base):
    __tablename__ = "installation_slots"
    id = Column(String, primary_key=True)
    area = Column(ForeignKey("service_areas.name"), nullable=False)
    start = Column(DateTime, nullable=False)  # naive local PKT, no DST in the pilot
    technician = Column(String, nullable=False)
    version = Column(Integer, default=1, nullable=False)


class Booking(Base):
    __tablename__ = "appointments"
    id = Column(String, primary_key=True, default=lambda: "B-" + uid()[:10].upper())
    app_id = Column(ForeignKey("applications.id"), nullable=False)
    slot_id = Column(ForeignKey("installation_slots.id"), nullable=False)
    state = Column(String, default="scheduled", nullable=False)
    version = Column(Integer, default=1, nullable=False)
    __table_args__ = tuple(
        Index(
            "one_visit_" + c,
            c,
            unique=True,
            postgresql_where=text("state = 'scheduled'"),
            sqlite_where=text("state = 'scheduled'"),
        )
        for c in ("slot_id", "app_id")
    )
