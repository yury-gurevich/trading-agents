"""Refused crash loops, their messages, joins and daily brief.

Agent: orchestration
Role: prove Sprint 307's once-per-run promise through real sensor fires.
External I/O: none; synthetic reader, alarm port and in-memory graph.
"""

from datetime import timedelta

from kernel import InMemoryGraphStore
from orchestration.container_alarm_text import TIMES
from orchestration.container_brief import container_line
from orchestration.container_sensor_graph import untold_alarms
from orchestration.tests.container_refusal_helpers import crash, escalation, fire
from orchestration.tests.container_sensor_helpers import NOW, FakeAlarm, row


def test_a_nights_refused_app_is_told_once_and_named() -> None:
    """DSP-IDM-06 / DSP-OBS-03: later crashes join the first read and print repeats."""
    graph, port = InMemoryGraphStore(), FakeAlarm()
    escalation(graph, NOW - timedelta(minutes=1))
    assert fire(graph, port, NOW, crash(NOW - timedelta(seconds=30))).endswith(
        "3 alarms, told 3"
    )
    expected = (
        "Container alarm: 1 app, 1 kind of failure\n"
        f"stopped by a refused openai credential {TIMES}3: operator "
        "· Thu 15 Oct 09:29 (22:29 UTC)\n"
        "  why (operator): the master has escalated it; "
        "its restarts are not told again this run"
    )
    assert port.alarms == [expected]
    for minutes in (10, 80):
        at = NOW + timedelta(minutes=minutes)
        escalation(graph, at - timedelta(minutes=5))
        assert fire(graph, port, at, crash(at - timedelta(minutes=5))).endswith(
            "told 0, 3 of a refusal already told"
        )
    assert port.alarms == [expected]
    assert untold_alarms(graph, NOW - timedelta(days=7)) == []
    reads = graph.list_nodes("ContainerSensorRead")
    assert [
        len(list(graph.descendants(n, max_depth=1, edge_types={"TOLD"}))) for n in reads
    ] == [9, 0, 0]
    assert [n.props["told"] for n in reads] == [3, 0, 0]
    assert len(graph.list_nodes("ContainerEvent")) == 9


def test_the_next_run_and_another_credential_are_told() -> None:
    """DSP-IDM-06: a changed credential set and a new UTC date each get told."""
    graph, port = InMemoryGraphStore(), FakeAlarm()
    for at, names in (
        (NOW, ("openai",)),
        (NOW + timedelta(minutes=5), ("tiingo", "openai")),
        (NOW + timedelta(days=1), ("openai",)),
    ):
        escalation(graph, at - timedelta(minutes=1), names)
        assert fire(graph, port, at, crash(at - timedelta(seconds=30))).endswith(
            "told 3"
        )
    assert len(port.alarms) == 3
    for text, named in zip(
        port.alarms, ("openai", "openai, tiingo", "openai"), strict=True
    ):
        assert f"stopped by a refused {named} credential" in text
    assert untold_alarms(graph, NOW - timedelta(days=7)) == []


def test_a_refusal_not_sent_is_told_by_the_next_fire() -> None:
    """DSP-IDM-06 / DSP-IDM-04: a failed send leaves all alarms pending for retry."""
    graph, port = InMemoryGraphStore(), FakeAlarm(sent=False)
    escalation(graph, NOW - timedelta(minutes=1))
    assert fire(graph, port, NOW, crash(NOW - timedelta(seconds=30))).endswith(
        "told 0, send failed (no message id)"
    )
    assert len(untold_alarms(graph, NOW - timedelta(days=7))) == 3
    port.sent = True
    assert fire(
        graph, port, NOW + timedelta(minutes=4), crash(NOW + timedelta(minutes=3))
    ).endswith("told 6")
    assert len(port.alarms) == 2
    assert f"stopped by a refused openai credential {TIMES}5:" in port.alarms[1]
    assert untold_alarms(graph, NOW - timedelta(days=7)) == []
    reads = graph.list_nodes("ContainerSensorRead")
    assert [
        len(list(graph.descendants(n, max_depth=1, edge_types={"TOLD"}))) for n in reads
    ] == [0, 6]


def test_another_alarm_is_told_at_once_beside_a_told_refusal() -> None:
    """DSP-IDM-06: same-app memory death and another app's crash stay immediate."""
    graph, port = InMemoryGraphStore(), FakeAlarm()
    escalation(graph, NOW - timedelta(minutes=1))
    fire(graph, port, NOW, crash(NOW - timedelta(seconds=30)))
    at = NOW + timedelta(minutes=4)
    rows = crash(at - timedelta(seconds=30)) + crash(
        at - timedelta(seconds=20), "provider"
    )
    rows.append(
        row(
            "OOMKilled",
            app="operator",
            TimeGenerated=at.isoformat(),
            time_t=at.isoformat(),
        )
    )
    assert fire(graph, port, at, rows).endswith("told 4, 3 of a refusal already told")
    assert len(port.alarms) == 2
    assert port.alarms[1].startswith("Container alarm: 2 apps, 4 kinds of failure\n")
    assert "provider" in port.alarms[1]
    assert "operator" in port.alarms[1]
    assert "stopped by a refused" not in port.alarms[1]
    assert untold_alarms(graph, NOW - timedelta(days=7)) == []


def test_an_alarm_first_seen_with_a_refusal_keeps_its_own_line() -> None:
    """DSP-OUT-07 / DSP-IDM-06: explained and unexplained starts are distinct kinds."""
    graph, port = InMemoryGraphStore(), FakeAlarm()
    escalation(graph, NOW - timedelta(minutes=1))
    fire(
        graph,
        port,
        NOW,
        [*crash(NOW - timedelta(seconds=30)), row("ContainerBackOff", app="scanner")],
    )
    assert len(port.alarms) == 1
    assert port.alarms[0].startswith("Container alarm: 2 apps, 2 kinds of failure\n")
    assert (
        f"\nstopped by a refused openai credential {TIMES}3: operator ·"
        in port.alarms[0]
    )
    assert "\nfailed to start: scanner ·" in port.alarms[0]


def test_the_brief_names_the_cause_apart_from_other_failures() -> None:
    """DSP-OUT-08: the brief counts repeat peaks and names both causes separately."""
    graph, port = InMemoryGraphStore(), FakeAlarm()
    escalation(graph, NOW - timedelta(minutes=1))
    fire(graph, port, NOW, crash(NOW - timedelta(seconds=30)))
    at = NOW + timedelta(minutes=4)
    fire(
        graph,
        port,
        at,
        [*crash(NOW + timedelta(minutes=3)), row("ContainerBackOff", app="scanner")],
    )
    assert container_line(graph, now=at, timezone="Australia/Melbourne") == (
        "Containers: 6 alarms in 24 hours: "
        f"stopped by a refused openai credential {TIMES}5 (operator); "
        "failed to start (scanner)"
    )
