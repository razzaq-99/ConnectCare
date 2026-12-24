# Shared starter code | Reviewer: Abdul Razzaq. Coordinate interface changes before editing.
"""Initialize a local, private pilot without requiring Docker."""

import argparse
import os
from datetime import datetime, time, timedelta
from getpass import getpass
from pathlib import Path
from secrets import token_urlsafe
from urllib.parse import quote

ROOT = Path(__file__).resolve().parents[1]


def configure(quick, create_db=False):
    env = ROOT / ".env"
    if all(os.environ.get(k) for k in ("DATABASE_URL", "JWT_SECRET", "MCP_SECRET")):
        return
    if env.exists():
        if create_db:
            raise SystemExit(
                "An .env file already exists. Use your existing database and run setup without --create-db."
            )
        # Preserve existing local settings and signing keys.
        from dotenv import dotenv_values, set_key

        values = dotenv_values(env)
        for key in ("JWT_SECRET", "MCP_SECRET"):
            if not (os.getenv(key) or values.get(key)):
                set_key(str(env), key, token_urlsafe(48))
        return
    if quick:
        url = "sqlite:///" + (ROOT / "connectcare_starter.db").as_posix()
    else:
        password = getpass(
            "Password for postgres on localhost (database connectcare_starter): "
        )
        if create_db:
            import psycopg

            with psycopg.connect(
                host="127.0.0.1",
                port=5432,
                dbname="postgres",
                user="postgres",
                password=password,
                autocommit=True,
            ) as admin:
                if not admin.execute(
                    "SELECT 1 FROM pg_database WHERE datname = %s",
                    ("connectcare_starter",),
                ).fetchone():
                    admin.execute("CREATE DATABASE connectcare_starter")
        url = f"postgresql+psycopg://postgres:{quote(password, safe='')}@127.0.0.1:5432/connectcare_starter"
    template = (ROOT / ".env.example").read_text()
    template = template.replace(template.splitlines()[1], "DATABASE_URL=" + url)
    template = "\n".join(
        line + token_urlsafe(48) if line in {"JWT_SECRET=", "MCP_SECRET="} else line
        for line in template.splitlines()
    )
    with env.open("x", encoding="utf-8") as f:
        f.write(template + "\n")
    env.chmod(0o600)


def seed():
    from cc.accounts import models as accounts  # noqa: F401
    from cc.applications.models import Application, Document
    from cc.applications.service import DOCUMENTS
    from cc.assistant import models  # noqa: F401
    from cc.coverage.models import Area
    from cc.customers.models import Address, Customer
    from cc.db import Base, Session, engine, now
    from cc.installations.models import Booking, Slot
    from cc.packages.models import Package
    from cc.packages.service import calculate_initial_cost

    Base.metadata.create_all(engine)
    areas = [
        ("Gulberg III", 12, 500),
        ("DHA Phase 5", 7, 250),
        ("Model Town", 5, 100),
        ("Cantt", 0, 250),
        ("Garden Town", 3, 100),
        ("Jail Road", 9, 200),
    ]
    today = now().date()
    saturday = today + timedelta(days=(5 - today.weekday()) % 7 or 7)
    with Session.begin() as s:
        fresh = s.get(Customer, "CC-2048") is None
        if fresh:
            for name, n, speed in areas:
                s.add(Area(name=name, ports=n, limit=speed, survey=name == "Jail Road"))
            for key, name, speed, price in [
                ("P50", "Fiber Start", 50, 3500),
                ("P75", "Fiber Plus", 75, 4800),
                ("P100", "Fiber Max", 100, 5500),
            ]:
                s.add(Package(id=key, name=name, speed=speed, price=price))
            for i, name in enumerate(["Abdul Razzaq", "Demo Customer"]):
                s.add(
                    Customer(
                        id="CC-" + str(2048 + i),
                        name=name,
                        email=["abdul@example.com", "demo@example.com"][i],
                        phone="+92 300 000 000" + str(i),
                    )
                )
            s.flush()
            for i in range(2):
                s.add(
                    Address(
                        id=f"A-{i + 1}",
                        owner="CC-" + str(2048 + i),
                        area="Gulberg III",
                        street=["24 Main Boulevard", "25 Main Boulevard"][i],
                    )
                )
            s.flush()
        for i, (name, _, _) in enumerate(areas):
            for week in range(4):
                for delta, h in [(0, 10), (0, 14), (2, 9), (2, 13), (3, 11)]:
                    dt = datetime.combine(
                        saturday + timedelta(days=week * 7 + delta), time(h)
                    )
                    key = f"S{i}-{dt:%Y%m%d%H}"
                    if not s.get(Slot, key):
                        s.add(Slot(id=key, area=name, start=dt, technician=f"T{i}"))
        if fresh:
            s.flush()
            s.add(
                Application(
                    id="CC-1086",
                    address_id="A-1",
                    package_id="P75",
                    state="scheduled",
                    created=today - timedelta(days=2),
                    approved=today - timedelta(days=1),
                    quote=calculate_initial_cost(s.get(Package, "P75")),
                )
            )
            s.flush()
            s.add_all(
                Document(app_id="CC-1086", name=n, state="verified") for n in DOCUMENTS
            )
            s.add(
                Booking(
                    id="B-1086", app_id="CC-1086", slot_id=f"S0-{saturday:%Y%m%d}10"
                )
            )
    print(
        f"Ready · {engine.dialect.name} · {len(Base.metadata.tables)} tables · sample records "
        + ("created" if fresh else "preserved")
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    group = parser.add_mutually_exclusive_group()
    group.add_argument(
        "--create-db",
        action="store_true",
        help="Create the local connectcare_starter database if missing (first setup only).",
    )
    group.add_argument(
        "--quick",
        action="store_true",
        help="Create a SQLite .env for offline testing if .env does not exist.",
    )
    args = parser.parse_args()
    configure(args.quick, args.create_db)
    seed()
