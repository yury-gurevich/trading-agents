"""The boundary around the fleet's sleep: it can only become its line and one fault.

Agent: orchestration
Role: DSP-TRG-08 / DSP-FAIL-07 (DL-338): read the job's scope and app list, decide
      whether the fire's day is done, stop or start the fleet, and turn a failure into
      one Fault; never change the fire's placement, its exit code or its other lines.
External I/O: process environment; builds the graph through an injected factory and
    reads the day's run chain; writes at most one Fault; calls Azure Resource Manager.
"""

from __future__ import annotations

import os
from contextlib import suppress
from datetime import UTC
from typing import TYPE_CHECKING, cast

from kernel import CollectingFaultSink, GraphFaultSink
from kernel.errors import fault_boundary
from orchestration.batch_chain import walk_chain
from orchestration.fleet_arm import ArmFleet, FleetCallError
from orchestration.fleet_sleep import OFF, FleetSleep, sleep_fleet, wanted
from orchestration.scheduled_dispatch import decide_scheduled_run
from orchestration.scheduled_dispatch_actions import fire_tick

if TYPE_CHECKING:
    from collections.abc import Callable, Mapping

    from kernel import GraphStore
    from orchestration.dispatch_fire import Fire
    from orchestration.fleet_arm import FleetPort

SCOPE_ENV = "FLEET_SLEEP_SCOPE"
APPS_ENV = "FLEET_SLEEP_APPS"
TIMEOUT_SECONDS = 10.0


class FleetNotSleptError(RuntimeError):
    """A fire's stop or start failed on an app; the message names a word only."""


def sleep_from_env(
    fire: Fire,
    *,
    graph_factory: Callable[[], object],
    port_factory: Callable[[str, Mapping[str, str]], FleetPort] | None = None,
    environ: Mapping[str, str] | None = None,
) -> FleetSleep:
    """Stop or start the fleet for *fire*; `off` when the job is not set up for it."""
    env = os.environ if environ is None else environ
    scope = env.get(SCOPE_ENV, "")
    apps = tuple(name for name in env.get(APPS_ENV, "").split(",") if name)
    if (
        not scope
        or not apps
        or not env.get("POSTGRES_DSN")
        or fire.listened is not None  # it stayed on the bot until the next tick
        or fire.as_of != fire.started_at.astimezone(UTC).date()
    ):
        return FleetSleep(OFF)
    graph = _graph(graph_factory)
    try:
        verb = wanted(
            fire_tick(fire.started_at.astimezone(UTC)), done=_done(graph, fire)
        )
        try:
            port = (port_factory or _arm)(scope, env)
            result = sleep_fleet(port, apps, verb)
        except Exception as exc:  # the boundary itself: a word, never a message
            result = FleetSleep(verb, failed=len(apps), error=_word(exc))
        if result.failed and graph is not None:
            _fault(graph, result)
        return result
    finally:
        _close(graph)


def _done(graph: GraphStore | None, fire: Fire) -> bool:
    """The day is done when it is no session, or its run's `Snapshot` exists."""
    try:
        if decide_scheduled_run(fire.as_of).action == "skip":
            return True
        return graph is not None and "Snapshot" in walk_chain(graph, fire.run_id)
    except Exception:  # a day that cannot be read is not done: the fleet stays awake
        return False


def _graph(graph_factory: Callable[[], object]) -> GraphStore | None:
    try:
        return cast("GraphStore", graph_factory())
    except Exception:  # no graph: the day is not done, so the fire only starts
        return None


def _arm(scope: str, env: Mapping[str, str]) -> FleetPort:
    return ArmFleet(scope, environ=env, timeout=TIMEOUT_SECONDS)


def _word(exc: Exception) -> str:
    return str(exc) if isinstance(exc, FleetCallError) else type(exc).__name__


def _fault(graph: GraphStore, result: FleetSleep) -> None:
    # Raised outside any `except`, so the Fault's traceback chains no earlier error.
    with (
        suppress(Exception),  # the graph refused the Fault too: the line still tells
        fault_boundary(
            GraphFaultSink(graph, CollectingFaultSink()),
            agent="orchestration",
            module="orchestration.fleet_sleep_guard",
            capability="fleet_sleep",
            reraise=False,
        ),
    ):
        raise FleetNotSleptError(
            f"fleet {result.action} failed on {result.failed} apps: {result.error}"
        )


def _close(graph: GraphStore | None) -> None:
    close = getattr(graph, "close", None)
    if callable(close):
        with suppress(Exception):  # a close that fails must not end the fire
            close()
