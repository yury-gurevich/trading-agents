"""Environment, graph and fault boundaries of fleet sleep.

Agent: tooling
Role: prove off, done and failure behavior using synthetic ports.
External I/O: none.
"""

from dataclasses import replace
from datetime import timedelta

import pytest
from tests.dispatch_fire_fakes import at
from tests.fleet_sleep_fakes import (
    APPS,
    DAY,
    ENV,
    HOLIDAY,
    RUN,
    FakeFleet,
    every,
    run_graph,
)

from orchestration import fleet_sleep_guard as guard
from orchestration.dispatch_fire import Fire
from orchestration.fleet_arm import FleetCallError
from orchestration.fleet_sleep import FleetSleep
from orchestration.hold_listener import Listened


def _fire(hour=22, minute=50, day=DAY):
    return Fire(at(hour, minute, day=day), RUN, day, "skipped", "after window")


def _sleep(graph, port, fire=None, environ=None):
    return guard.sleep_from_env(
        fire or _fire(),
        graph_factory=lambda: graph,
        port_factory=lambda _scope, _env: port,
        environ=ENV if environ is None else environ,
    )


@pytest.mark.parametrize(
    "case", ["scope", "apps", "commas", "dsn", "listened", "other-day"]
)
def test_the_step_is_off_and_calls_nothing_unless_set_up_for_its_own_day(case):
    """DSP-TRG-08: all setup and own-day non-listening requirements are gates."""
    env, fire, opened = dict(ENV), _fire(), []
    if case in ("scope", "apps", "dsn"):
        env.pop(
            {
                "scope": "FLEET_SLEEP_SCOPE",
                "apps": "FLEET_SLEEP_APPS",
                "dsn": "POSTGRES_DSN",
            }[case]
        )
    elif case == "commas":
        env["FLEET_SLEEP_APPS"] = ",,"
    elif case == "listened":
        fire = replace(fire, listened=Listened(540, "deadline"))
    else:
        fire = replace(fire, as_of=DAY - timedelta(days=1))

    def factory():
        opened.append(True)
        return run_graph()

    port = FakeFleet(every("Running"))
    assert guard.sleep_from_env(
        fire, graph_factory=factory, port_factory=lambda *_: port, environ=env
    ) == FleetSleep("off")
    assert opened == port.calls == []


def test_a_finished_run_stops_the_fleet_inside_the_window():
    """DSP-TRG-08: Snapshot reached at 22:50 makes the day done."""
    graph, port = run_graph(), FakeFleet(every("Running"))
    assert _sleep(graph, port) == FleetSleep("stop", 3)
    assert graph.closed


@pytest.mark.parametrize("upto", ["MonitorRun", "PMRun", None])
def test_a_run_without_its_snapshot_never_stops_the_fleet(upto):
    """DSP-NEV-06: late unfinished and absent chains may only start."""
    port = FakeFleet(every("Stopped"))
    assert _sleep(run_graph(upto), port) == FleetSleep("start", 3)
    assert all(op != "stop" for op, _ in port.calls)


def test_a_day_with_no_session_stops_the_fleet_without_a_run():
    """DSP-TRG-08: a weekday exchange holiday is done without any chain."""
    assert _sleep(
        run_graph(None), FakeFleet(every("Running")), _fire(22, 0, HOLIDAY)
    ) == FleetSleep("stop", 3)


def test_after_the_window_the_stopped_fleet_is_started_again():
    """DSP-TRG-08: the 23:30 fire wakes all stopped apps the same night."""
    port = FakeFleet(every("Stopped"))
    assert _sleep(run_graph(), port, _fire(23, 30)) == FleetSleep("start", 3)
    assert port.calls == [(op, app) for app in APPS for op in ("status", "start")]


@pytest.mark.parametrize("broken", ["factory", "reader"])
def test_a_graph_that_cannot_be_built_never_stops_the_fleet(broken, monkeypatch):
    """DSP-NEV-06 / DSP-FAIL-07: unreadable graph or calendar means awake."""

    def factory():
        if broken == "factory":
            raise OSError("private host")
        return object()

    port = FakeFleet(every("Stopped"))
    assert guard.sleep_from_env(
        _fire(), graph_factory=factory, port_factory=lambda *_: port, environ=ENV
    ) == FleetSleep("start", 3)

    def calendar(_day):
        raise ValueError("unreadable day")

    monkeypatch.setattr(guard, "decide_scheduled_run", calendar)
    assert _sleep(run_graph(), port) == FleetSleep("start", 3)
    assert all(op != "stop" for op, _ in port.calls)


def test_a_failed_call_is_one_fault_naming_its_word_and_the_graph_is_closed():
    """DSP-FAIL-07: one word-only fault and a closed graph after app failure."""
    graph = run_graph()
    assert _sleep(graph, FakeFleet(every("Running"), down=("scanner",))) == FleetSleep(
        "stop", 2, failed=1, error="403"
    )
    (fault,) = graph.list_nodes("Fault")
    assert fault.props["capability"] == "fleet_sleep"
    assert fault.props["message"] == "fleet stop failed on 1 apps: 403"
    assert "private host" not in str(dict(fault.props))
    assert graph.closed


@pytest.mark.parametrize(
    ("error", "word"),
    [(FleetCallError("scope"), "scope"), (KeyError("private host"), "KeyError")],
)
def test_a_port_that_cannot_be_built_fails_every_app_into_one_fault(error, word):
    """DSP-FAIL-07: port construction fails all apps into one safe fault."""

    def factory(*_args):
        raise error

    graph = run_graph()
    assert guard.sleep_from_env(
        _fire(), graph_factory=lambda: graph, port_factory=factory, environ=ENV
    ) == FleetSleep("stop", failed=3, error=word)
    (fault,) = graph.list_nodes("Fault")
    assert fault.props["message"] == f"fleet stop failed on 3 apps: {word}"
    assert "private host" not in str(dict(fault.props))
    assert graph.closed


def test_the_default_port_is_the_jobs_identity_and_sends_nothing_without_it(
    monkeypatch,
):
    """DSP-SEC-05: default ARM port has no fallback identity or network call."""
    for key, value in ENV.items():
        monkeypatch.setenv(key, value)
    monkeypatch.delenv("IDENTITY_ENDPOINT", raising=False)
    monkeypatch.delenv("IDENTITY_HEADER", raising=False)
    graph = run_graph()
    assert guard.sleep_from_env(_fire(), graph_factory=lambda: graph) == FleetSleep(
        "stop", failed=3, error="no-identity"
    )
    (fault,) = graph.list_nodes("Fault")
    assert fault.props["capability"] == "fleet_sleep"
    assert graph.closed


def test_a_graph_that_refuses_the_fault_leaves_the_result_standing(monkeypatch):
    """DSP-FAIL-07: fault write and close failures cannot change the result."""
    graph = run_graph()

    def refuse(*_args, **_kwargs):
        raise RuntimeError("private host")

    monkeypatch.setattr(graph, "merge_node", refuse)
    monkeypatch.setattr(graph, "close", refuse)
    assert _sleep(graph, FakeFleet(every("Running"), fail=APPS)) == FleetSleep(
        "stop", failed=3, error="500"
    )
