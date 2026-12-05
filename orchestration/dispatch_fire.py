"""One graph record of each dispatcher fire: what it did and why.

Agent: orchestration
Role: DSP-OBS-05 / DSP-FAIL-05 (DL-334): after a fire's dispatch, any listening and
      the fleet's sleep (DSP-OBS-07, DL-338), write one DispatchFire node saying what
      the fire did, as its printed lines say it, so a night's fires can be read from
      the graph, not only from the job's console. A record that cannot be written
      becomes a Fault and one error line; it never changes the fire's lines, its exit
      code or the sensor after it.
External I/O: process environment; builds the graph through an injected factory;
    writes one DispatchFire node, or a Fault; returns the line to print on a failure.
"""

from __future__ import annotations

import os
import sys
from contextlib import suppress
from dataclasses import dataclass
from datetime import UTC
from typing import TYPE_CHECKING, cast

from kernel import CollectingFaultSink, GraphFaultSink
from kernel.errors import fault_boundary
from orchestration.scheduled_dispatch import scheduled_run_id
from orchestration.scheduled_dispatch_actions import fire_tick

if TYPE_CHECKING:
    from collections.abc import Callable, Mapping
    from datetime import date, datetime

    from kernel import GraphStore
    from orchestration.fleet_sleep import FleetSleep
    from orchestration.hold_listener import Listened
    from orchestration.scheduled_dispatch import ScheduledDispatchResult

FIRE_LABEL = "DispatchFire"
FAILED = "failed"


class FireNotRecordedError(RuntimeError):
    """A fire's record was not written; the message names an error type only."""


@dataclass(frozen=True)
class Fire:
    """What one fire did and why, as its printed lines say it (DSP-OBS-04)."""

    started_at: datetime
    run_id: str
    as_of: date
    action: str
    reason: str
    status: int = 0
    failures: int = 0
    listened: Listened | None = None
    fleet: FleetSleep | None = None


def fire_of(
    started_at: datetime,
    as_of: date,
    result: ScheduledDispatchResult,
    listened: Listened | None = None,
) -> Fire:
    """The fire whose dispatch returned *result*; its reason is the printed line's."""
    reason = result.reason
    if result.action == "held":
        reason = result.readiness_state or result.reason
    return Fire(
        started_at,
        result.run_id,
        as_of,
        result.action,
        reason,
        failures=len(result.failures),
        listened=listened,
    )


def failed_fire(started_at: datetime, as_of: date, error: str) -> Fire:
    """A fire that ended with exit code 1; *error* is a word, never a message."""
    return Fire(started_at, scheduled_run_id(as_of), as_of, FAILED, error, status=1)


def fire_key(started_at: datetime) -> str:
    """One key per fire: its start in UTC, to the second."""
    return f"dispatch-fire:{started_at.astimezone(UTC):%Y-%m-%dT%H:%M:%SZ}"


def fire_props(fire: Fire, ended_at: datetime) -> dict[str, object]:
    """The record's properties: words and counts, never an amount (DSP-SEC-02)."""
    started = fire.started_at.astimezone(UTC)
    props: dict[str, object] = {
        "run_id": fire.run_id,
        "as_of": fire.as_of.isoformat(),
        "tick": f"{fire_tick(started):%H:%M}",
        "started_at": started.isoformat(timespec="seconds"),
        "ended_at": ended_at.astimezone(UTC).isoformat(timespec="seconds"),
        "action": fire.action,
        "reason": fire.reason,
        "failures": fire.failures,
        "status": fire.status,
    }
    if fire.listened is not None:
        props["listened_seconds"] = fire.listened.seconds
        props["listen_outcome"] = fire.listened.outcome
        if fire.listened.result is not None:
            props["listen_action"] = fire.listened.result.action
    if fire.fleet is not None:  # only a fire that called the fleet (DSP-OBS-07)
        props["fleet_action"] = fire.fleet.action
        props["fleet_changed"] = fire.fleet.changed
        props["fleet_busy"] = fire.fleet.busy
        props["fleet_failed"] = fire.fleet.failed
        if fire.fleet.error:
            props["fleet_error"] = fire.fleet.error
    return props


def record_from_env(
    fire: Fire,
    *,
    ended_at: datetime,
    graph_factory: Callable[[], object],
    environ: Mapping[str, str] | None = None,
) -> str | None:
    """Record *fire* when the job has a graph; return a line only when it was not."""
    env = os.environ if environ is None else environ
    if not env.get("POSTGRES_DSN"):
        return None  # no graph to record in; the fire's own line already says so
    try:
        graph = cast("GraphStore", graph_factory())
    except Exception as exc:  # the boundary itself: a type name, never a message
        return f"error fire record not written: {type(exc).__name__}"
    try:
        return record_safely(graph, fire, ended_at=ended_at)
    finally:
        close = getattr(graph, "close", None)
        if callable(close):
            try:
                close()
            except Exception as exc:  # a close that fails must not end the fire
                sys.stderr.write(f"error fire record close: {type(exc).__name__}\n")


def record_safely(graph: GraphStore, fire: Fire, *, ended_at: datetime) -> str | None:
    """Write the record; a write the graph refuses becomes one Fault and a line."""
    try:
        graph.merge_node(
            FIRE_LABEL, fire_key(fire.started_at), fire_props(fire, ended_at)
        )
    except Exception as exc:  # the boundary itself: a type name, never a message
        failure = type(exc).__name__
    else:
        return None
    # Raised outside any `except`, so the Fault's traceback chains no earlier error.
    with (
        suppress(Exception),  # the graph refused the Fault too: the line still tells
        fault_boundary(
            GraphFaultSink(graph, CollectingFaultSink()),
            agent="orchestration",
            module="orchestration.dispatch_fire",
            capability="dispatch_fire",
            reraise=False,
        ),
    ):
        raise FireNotRecordedError(f"dispatcher fire not recorded: {failure}")
    return f"error fire record not written: {failure}"
