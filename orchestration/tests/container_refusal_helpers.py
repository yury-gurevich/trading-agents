"""Synthetic refused activations and container fires for Sprint 307.

Agent: orchestration
Role: build escalations, distinct crash rows and injected sensor fires.
External I/O: none; in-memory graph and recording ports only.
"""

from __future__ import annotations

from datetime import datetime, timedelta
from typing import TYPE_CHECKING

from orchestration.container_sensor_guard import sense_safely
from orchestration.tests.container_sensor_helpers import (
    SETTINGS,
    FakeAlarm,
    FakeReader,
    row,
)

if TYPE_CHECKING:
    from kernel import InMemoryGraphStore, Node


def escalation(
    graph: InMemoryGraphStore,
    at: datetime,
    credentials: object = ("openai",),
    *,
    agent: str = "operator",
    properties: dict[str, object] | None = None,
) -> Node:
    """Write the master's escalation shape without calling the master."""
    return graph.merge_node(
        "Escalation",
        f"escalation:{agent}:{at.isoformat()}",
        {
            "agent_type": agent,
            "failed_credentials": credentials,
            "mode": "manual",
            "auto_attempts": 0,
            "status": "open",
            "created_at": at.isoformat(),
        }
        | (properties or {}),
    )


def crash(at: datetime, app: str = "operator") -> list[dict[str, object]]:
    """One restart leaves three distinct rows, with one replica on its first two."""
    replica = f"{app}-{at:%H%M%S}"
    events = [
        row("ContainerBackOff", app=app, Log_s="Persistent Failure to start container"),
        row(
            "Error",
            app=app,
            Log_s=f"Container '{app}' was terminated with exit code '1'",
        ),
        row(
            "",
            app=app,
            Level="error",
            Log_s=f"Error provisioning revision {app}--0000215",
        ),
    ]
    return [
        event
        | {
            "ReplicaName_s": replica if index < 2 else "",
            "TimeGenerated": (at + timedelta(seconds=index)).isoformat(),
            "time_t": (at + timedelta(seconds=index)).isoformat(),
        }
        for index, event in enumerate(events)
    ]


def fire(
    graph: InMemoryGraphStore,
    port: FakeAlarm,
    at: datetime,
    rows: list[dict[str, object]],
) -> str:
    """Read synthetic events and a 422 line for each replica through the boundary."""
    lines = [
        {
            "ContainerGroupName_s": event["ReplicaName_s"],
            "TimeGenerated": event["TimeGenerated"],
            "Log_s": "urllib.error.HTTPError: HTTP Error 422: Unprocessable Entity",
        }
        for event in rows
        if event["ReplicaName_s"]
    ]
    return sense_safely(graph, FakeReader(rows, lines), port, now=at, settings=SETTINGS)
