"""Synthetic fleet ports, ARM replies and a run's stage chain.

Agent: tooling
Role: deterministic stand-ins for the fleet sleep proofs.
External I/O: none.
"""

import io
import json
from datetime import date
from urllib.error import HTTPError

from kernel import InMemoryGraphStore
from orchestration.batch_chain import CHAIN
from orchestration.fleet_arm import ArmFleet, FleetCallError

SCOPE = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/fleet"
APPS = ("master", "scanner", "analyst")
DAY = date(2026, 12, 1)
HOLIDAY = date(2026, 12, 25)
RUN = "sched-2026-12-01"
IDENTITY = {
    "IDENTITY_ENDPOINT": "http://identity.invalid/token",
    "IDENTITY_HEADER": "fake",
}
ENV = {
    "FLEET_SLEEP_SCOPE": SCOPE,
    "FLEET_SLEEP_APPS": ",".join(APPS),
    "POSTGRES_DSN": "unused",
}


class ClosingGraph(InMemoryGraphStore):
    closed = False

    def close(self):
        self.closed = True


def run_graph(upto="Snapshot"):
    graph = ClosingGraph()
    if upto is None:
        return graph
    parent = graph.merge_node(
        "RunRequest",
        f"run-request:{RUN}",
        {"run_id": RUN, "brief_sent_at": "2026-12-01T22:50:00+00:00"},
    )
    for edge, label in CHAIN:
        child = graph.merge_node(label, f"{label}:{RUN}", {})
        graph.add_edge(parent, child, edge)
        if label == upto:
            break
        parent = child
    return graph


def every(status):
    return dict.fromkeys(APPS, status)


class FakeFleet:
    def __init__(self, statuses, *, fail=(), busy=(), down=()):
        self.statuses = statuses
        self.fail, self.busy, self.down = fail, busy, down
        self.calls = []

    def status(self, app):
        self.calls.append(("status", app))
        if app in self.down:
            raise FleetCallError("403")
        return self.statuses[app]

    def act(self, app, verb):
        self.calls.append((verb, app))
        if app in self.fail:
            raise FleetCallError("500")
        return app not in self.busy


def http(code):
    return HTTPError(
        "https://arm.invalid", code, "private body", {}, io.BytesIO(b"private")
    )


class Opener:
    def __init__(self, *replies):
        self.replies = list(replies)
        self.calls = []

    def __call__(self, request, *, timeout):
        self.calls.append((request, timeout))
        answer = self.replies.pop(0)
        if isinstance(answer, Exception):
            raise answer
        body = answer if isinstance(answer, bytes) else json.dumps(answer).encode()
        return io.BytesIO(body)


def arm(*replies, environ=None):
    opener = Opener(*replies)
    return ArmFleet(
        SCOPE,
        environ=IDENTITY if environ is None else environ,
        timeout=3,
        opener=opener,
    ), opener
