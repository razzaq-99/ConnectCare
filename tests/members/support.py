# Shared starter code | Reviewer: Abdul Razzaq. Coordinate interface changes before editing.
"""Helpers use the real API, authenticated MCP transport and disposable database."""


def call(client, name, **arguments):
    return client.post("/tools", json={"name": name, "arguments": arguments})


def succeed(response):
    assert response.status_code == 200, response.text
    return response.json()


def result(client, name, **arguments):
    return succeed(call(client, name, **arguments))["result"]


def preview(client, name, **arguments):
    data = succeed(call(client, name, **arguments))
    assert data["result"]["saved"] is False
    assert len(data["reviews"]) == 1
    return data["reviews"][0]["id"]


def confirm(client, key):
    return client.post("/reviews/" + key, json={"accept": True})


def home(client):
    return succeed(client.get("/me"))


def ports(client):
    return succeed(
        client.get("/coverage/check", params={"city": "Lahore", "area": "Gulberg III"})
    )["free_ports"]
