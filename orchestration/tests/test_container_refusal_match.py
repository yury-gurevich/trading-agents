"""Positive and negative facts that tie a crash alarm to a refusal.

Agent: orchestration
Role: prove exact matching and open-escalation selection boundaries.
External I/O: none; synthetic facts and in-memory graph only.
"""

from datetime import timedelta

import pytest

from kernel import InMemoryGraphStore
from orchestration.container_refusals import open_refusals, refused_credentials
from orchestration.tests.container_refusal_helpers import escalation
from orchestration.tests.container_sensor_helpers import NOW, fact


@pytest.mark.parametrize(
    "props",
    [
        {"kind": "exit-error", "exit_code": 1, "error_line": "HTTP Error 422"},
        {"kind": "exit-error", "exit_code": 1},
        {
            "kind": "exit-error",
            "exit_code": 1,
            "occurred_at": (NOW + timedelta(seconds=600)).isoformat(),
        },
        {"kind": "start-failed", "message": "Persistent Failure to start container"},
        {"kind": "provision-failed"},
    ],
)
def test_a_refused_start_leaves_these_alarms(props: dict[str, object]) -> None:
    """DSP-IDM-06: all three crash shapes, no line and the 600s boundary match."""
    graph = InMemoryGraphStore()
    escalation(graph, NOW)
    assert (
        refused_credentials(fact("", app="operator") | props, open_refusals(graph))
        == "openai"
    )


@pytest.mark.parametrize(
    "props",
    [
        {"error_line": "ValueError: another cause"},
        {"exit_code": 139},
        {"app": "provider"},
        {"occurred_at": "unreadable"},
        {"occurred_at": (NOW - timedelta(seconds=1)).isoformat()},
        {"occurred_at": (NOW + timedelta(seconds=601)).isoformat()},
        {"kind": "start-failed", "message": "Persistent Image Pull Errors"},
        {"exit_code": 137},
        {"kind": "memory-kill"},
        {"kind": "platform-warning"},
    ],
)
def test_every_other_alarm_keeps_its_own_cause(props: dict[str, object]) -> None:
    """DSP-IDM-06: a different app, time, line, exit or kind is never suppressed."""
    graph = InMemoryGraphStore()
    escalation(graph, NOW)
    alarm = fact("exit-error", app="operator", exit_code=1) | props
    assert refused_credentials(alarm, open_refusals(graph)) == ""


def test_only_an_open_dated_escalation_that_names_a_credential_counts() -> None:
    """DSP-IDM-06: reject malformed/closed escalations and normalize app names."""
    invalid: tuple[dict[str, object], ...] = (
        {"resolution_status": "resolved"},
        {"created_at": "bad"},
        {"failed_credentials": []},
        {"failed_credentials": "openai"},
    )
    for props in invalid:
        graph = InMemoryGraphStore()
        escalation(graph, NOW, properties=props)
        assert open_refusals(graph) == {}
    graph = InMemoryGraphStore()
    escalation(graph, NOW, ["tiingo", "alpaca"], agent="portfolio_manager")
    refusals = open_refusals(graph)
    assert refusals == {"portfolio-manager": [(NOW, "alpaca, tiingo")]}
    assert (
        refused_credentials(
            fact("exit-error", app="portfolio-manager", exit_code=1), refusals
        )
        == "alpaca, tiingo"
    )


def test_the_latest_refusal_names_the_credentials() -> None:
    """DSP-IDM-06: use the latest preceding escalation, never a future or old one."""
    graph = InMemoryGraphStore()
    escalation(graph, NOW, ["openai"])
    escalation(graph, NOW + timedelta(minutes=2), ["alpaca"])
    for minutes, names in ((1, "openai"), (3, "alpaca")):
        alarm = fact(
            "exit-error",
            app="operator",
            exit_code=1,
            occurred_at=(NOW + timedelta(minutes=minutes)).isoformat(),
        )
        assert refused_credentials(alarm, open_refusals(graph)) == names
