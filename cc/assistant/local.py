# Shared starter code | Reviewer: Abdul Razzaq. Coordinate interface changes before editing.
"""Deterministic offline demo. No pretend LLM, policy index or geocoding successes."""

import re

from sqlalchemy import select

from cc.coverage.models import Area
from cc.coverage.service import coverage
from cc.db import Session
from cc.knowledge.retrieval import local_policy, search_installation_cases
from cc.packages.service import estimate_bandwidth, recommend_package

from .client import invoke


async def answer(owner, trace, text, area):
    query = text.casefold().replace(",", "")
    calls = []

    def has(pattern):
        return bool(re.search(pattern, query))

    def reply(msg, action=None, citations=None):
        return {
            "answer": msg,
            "calls": calls,
            "action": action,
            "citations": citations or [],
        }

    async def call(name, **args):
        calls.append(name)
        return await invoke(owner, trace, name, args)

    with Session() as s:
        known = list(s.scalars(select(Area.name)))
    mentioned = next((n for n in known if n.lower() in query), None)
    location = mentioned or area
    if has("similar|delay|histor|past case"):
        calls.append("search_installation_cases · local keyword")
        rows = search_installation_cases(
            text, location, "apartment" if has("apartment") else None
        )
        return reply(
            "Historical examples only. "
            + (" ".join(r["text"] for r in rows) or "No matching case."),
            citations=[r["id"] for r in rows],
        )
    if has("permission|policy|terms|equipment|discount|rescheduling rules"):
        key = next(
            (
                n
                for k, n in [
                    ("permission", "permission"),
                    ("cancel", "cancel"),
                    ("resched", "reschedule"),
                    ("discount", "promotion"),
                    ("equipment|router", "equipment"),
                    ("fee", "fees"),
                    ("identit", "identity"),
                ]
                if has(k)
            ),
            "installation",
        )
        doc = local_policy(key)
        calls.append("local policy")
        return reply(doc["answer"], citations=[doc["source"]])
    if has("coverage|available in|ports|can i get fiber") and not has(
        "budget|under|recommend"
    ):
        if not location:
            return reply("Which Lahore service area should I check?", "coverage")
        calls.append("checkCoverage · local")
        with Session() as s:
            v = coverage(s, location)
        if v["survey_required"]:
            return reply("A site survey is needed in " + location + ".", "coverage")
        if not v["free_ports"]:
            return reply(
                "All ports are in use in "
                + location
                + ". Ask support about the waitlist.",
                "coverage",
            )
        return reply(
            f"{location} has {v['free_ports']} free ports and supports up to {v['max_mbps']} Mbps.",
            "coverage",
        )
    if query.strip("! .?") in {"hello", "hi", "help", "hey"}:
        return reply(
            "Try asking about fiber coverage in Gulberg III, building permission or past apartment delays.",
            "coverage",
        )
    profile = await call("get_customer_details")
    app_id = profile["application_id"]
    if has("recommend|under|budget|work from|remotely"):
        if not location:
            return reply("Choose an area to compare eligible packages.", "coverage")
        budget = re.search(
            r"(?:under|budget|pkr|up to)\s*(?:of |is |pkr )?(\d+)", query
        )
        if not budget:
            return reply("What monthly budget in PKR should I use?", "plans")
        nums = {"one": 1, "two": 2, "three": 3, "four": 4}

        def count(pattern):
            m = re.search(r"(\d+|one|two|three|four)\s+(?:of us )?" + pattern, query)
            return int(nums.get(m[1], m[1])) if m else 0

        work, streams = count("(?:work|remote)"), count("(?:tv|stream)")
        needed = estimate_bandwidth(work, streams)["required_mbps"]
        calls.extend(["checkCoverage", "estimate_bandwidth"])
        await call("list_internet_packages", area=location)
        calls.append("recommend_package")
        with Session() as s:
            r = recommend_package(s, location, needed, int(budget[1]))
        if not r["offer"]:
            return reply(r["reason"], "plans")
        q = r["offer"]
        calls.append("calculate_initial_cost")
        return reply(
            f"For {work} work sessions and {streams} streams, estimate {needed} Mbps. {q['name']} offers {q['speed_mbps']} Mbps at PKR {q['monthly_pkr']:,} monthly and PKR {q['initial_pkr']:,} initially.",
            "plans",
        )
    if has("plan|package|price|cost|mbps|monthly|apply|new connection"):
        result = await call("list_internet_packages", area=location or profile["area"])
        plans = result["packages"]
        q = next((x for x in plans if str(x["speed_mbps"]) in query), None)
        if q and not app_id and has("apply|create|submit"):
            await call(
                "create_connection_application",
                address_id=profile["address_id"],
                **{k: q[k] for k in ("package_id", "quote_version", "initial_pkr")},
            )
            return reply("Review your application and full quote before submitting.")
        if app_id and not q and not has("compare|packages|plans"):
            q = (await call("get_application_status", application_id=app_id))["quote"]
        return reply(
            "\n".join(
                f"{p['name']} · {p['speed_mbps']} Mbps · PKR {p['monthly_pkr']:,}/month · PKR {p['initial_pkr']:,} initially"
                for p in ([q] if q else plans)
            ),
            "plans",
        )
    if has("profile|contact|phone|email"):
        return reply(
            "Your details and notification settings are in My Profile.", "page2"
        )
    if not app_id:
        return reply("Compare plans to start your application.", "plans")
    if has("document|paper|proof|cnic|identity"):
        docs = await call("get_document_checklist", application_id=app_id)
        return reply(docs["next"], "docs")
    if has(
        "visit|technician|resched|when|track|status|cancel|book|appointment|installation"
    ):
        app = await call("get_application_status", application_id=app_id)
        v = app["visit"]
        if v and has("cancel"):
            await call(
                "cancel_installation",
                booking_id=v["booking_id"],
                version=v["version"],
                reason="Customer request",
            )
            return reply(
                "Review this visit before cancelling. Your application will stay open."
            )
        if has("resched|postpone|move|book|slot") and app["stage"] in [
            "approved",
            "scheduled",
        ]:
            return reply(
                "Select an available time in PKT. You can review the details before confirming.",
                "reschedule",
            )
        if v:
            return reply(
                f"Your visit is scheduled for {v['day']}, {v['date']}, {v['time']} PKT in {profile['area']}.",
                "visit",
            )
        return reply("Your application stage is " + app["stage"] + ".", "page1")
    return reply(
        "Try “When is my visit?”, “Which documents do I need?” or “Compare plans”.",
        "page1",
    )
