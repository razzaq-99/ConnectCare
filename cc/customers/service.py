# Shared starter code | Reviewer: Abdul Razzaq. Coordinate interface changes before editing.
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import select

from cc.applications.models import Application
from cc.coverage.service import area_row
from cc.db import require

from .models import Address, Customer


def records(s, owner, lock=False):
    c = s.get(Customer, owner, with_for_update=lock)
    require(c, "Customer unavailable.", 404)
    addr = s.scalar(select(Address).where(Address.owner == owner))
    app = s.scalar(
        select(Application).where(
            Application.address_id == addr.id, Application.state != "closed"
        )
    )
    return c, addr, app


def details(s, owner, private=False):
    c, addr, app = records(s, owner)
    data = {
        "customer": c.id,
        "name": c.name,
        "address_id": addr.id,
        "area": addr.area,
        "city": "Lahore",
        "application_id": app.id if app else None,
        "stage": app.state if app else "new",
    }
    if private:
        data.update(
            street=addr.street,
            email=c.email,
            phone=c.phone,
            sms=c.sms,
            mail=c.mail,
            alerts=c.alerts,
            version=c.version,
        )
    return data


class ProfilePatch(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    version: int
    name: str | None = Field(None, min_length=2, max_length=38)
    email: str | None = Field(
        None, pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$", max_length=254
    )
    phone: str | None = Field(None, pattern=r"^[0-9 +()\-]{8,20}$")
    street: str | None = Field(None, min_length=3, max_length=40)
    area: str | None = Field(None, min_length=2, max_length=60)
    sms: bool | None = None
    mail: bool | None = None
    alerts: bool | None = None


def update_profile(s, owner, patch):
    c, addr, app = records(s, owner, True)
    require(patch.version == c.version, "Your details changed. Refresh and review.")
    if patch.street or patch.area:
        require(
            not app,
            "The service address is locked to your application. Contact support to relocate.",
        )
        if patch.area:
            addr.area = area_row(s, patch.area).name
        if patch.street:
            addr.street = patch.street
        addr.version += 1
    for k, v in patch.model_dump(
        exclude_none=True, exclude={"version", "street", "area"}
    ).items():
        setattr(c, k, v)
    c.version += 1
    return {"message": "Profile updated."}
