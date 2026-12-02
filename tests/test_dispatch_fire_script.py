"""Every fire records what the real entrypoint printed, before its sensor.

Agent: tooling
Role: prove fire records across skips, placement, listening and failures.
External I/O: none; all external ports replaced in-process.
"""

import json
from datetime import date, timedelta

import pytest
from tests.dispatch_fire_fakes import (
    BASE,
    DAY,
    HOLIDAY,
    RUN,
    VOCABULARY,
    WEEKEND,
    at,
    fire,
    fire_records,
)

from kernel import InMemoryGraphStore
from kernel.graph_guarded import GuardedGraphStore
from kernel.graph_vocabulary import Vocabulary
from orchestration.tests.hold_drill_fakes import FakeBot
from orchestration.tests.scheduled_dispatch_human_helpers import preflight

SENSOR = "container-sensor read 0 rows: 0 new events, 0 alarms, told 0"


def test_every_fire_leaves_one_record_of_what_it_did(monkeypatch, capsys):
    """DSP-OBS-05 / DSP-OBS-04: each distinct fire records exactly its line."""
    graph = InMemoryGraphStore()
    preflight(graph, passed=True, checked_at=at(22, 25))
    cases = [
        (WEEKEND, at(22, 0, 26, WEEKEND), "22:00", "skipped", HOLIDAY),
        (
            DAY,
            at(22, 10, 26),
            "22:10",
            "skipped",
            "before the placing window, 22:30 to 23:10 UTC",
        ),
        (DAY, at(22, 30, 26), "22:30", "placed", "NYSE trading session"),
        (DAY, at(22, 41, 5), "22:40", "already-placed", "placed by an earlier fire"),
    ]
    expected = []
    for day, start, tick, action, reason in cases:
        assert fire(monkeypatch, capsys, graph, start, as_of=day) == (
            0,
            f"{action} sched-{day} reason={reason}\n",
            "",
        )
        expected.append(
            {
                "key": f"dispatch-fire:{start:%Y-%m-%dT%H:%M:%SZ}",
                "run_id": f"sched-{day}",
                "as_of": day.isoformat(),
                "tick": tick,
                "started_at": start.isoformat(timespec="seconds"),
                "ended_at": start.isoformat(timespec="seconds"),
                "action": action,
                "reason": reason,
                "failures": 0,
                "status": 0,
            }
        )
    assert fire_records(graph) == expected


@pytest.mark.parametrize("pressed", [True, False])
def test_a_held_fire_records_what_its_listening_heard(monkeypatch, capsys, pressed):
    """DSP-OBS-05 / DSP-TRG-05: retain the hold and the listening's outcome."""
    graph = InMemoryGraphStore()
    preflight(
        graph,
        passed=False,
        checked_at=at(22, 25),
        failures=("transient:execution:alpaca-broker:TimeoutError",),
    )
    bot = FakeBot(operator={RUN: ("run_now", 40)}) if pressed else FakeBot()
    seconds = 40 if pressed else 550
    outcome = "answered, placed NYSE trading session" if pressed else "no answer"
    assert fire(monkeypatch, capsys, graph, at(22, 30, 20), bot=bot) == (
        0,
        f"held {RUN} reason=failing failures=1\nlistened {seconds} s: {outcome}\n",
        "",
    )
    (record,) = fire_records(graph)
    assert set(record) - {"key"} == BASE | {"listened_seconds", "listen_outcome"} | (
        {"listen_action"} if pressed else set()
    )
    assert (record["action"], record["reason"], record["failures"]) == (
        "held",
        "failing",
        1,
    )
    assert (record["listened_seconds"], record["listen_outcome"]) == (seconds, outcome)
    assert record["ended_at"] == (
        at(22, 30, 20) + timedelta(seconds=seconds)
    ).isoformat(timespec="seconds")
    if pressed:
        assert record["listen_action"] == "placed"


def test_a_failed_fire_is_recorded_with_its_error_word_only(monkeypatch, capsys):
    """DSP-OBS-05 / DSP-SEC-02: failures retain a type, never error text."""
    graph = InMemoryGraphStore()
    assert fire(monkeypatch, capsys, graph, at(22, 30, 26), broken=True) == (
        1,
        "",
        "error scheduled dispatcher failed: RuntimeError\n",
    )
    future = date(2099, 1, 5)
    assert (
        fire(monkeypatch, capsys, graph, at(22, 30, 40, future), as_of=future)[0] == 1
    )
    records = fire_records(graph)
    assert [(r["action"], r["reason"], r["status"], r["run_id"]) for r in records] == [
        ("failed", "RuntimeError", 1, RUN),
        ("failed", "calendar-window-exceeded", 1, "sched-2099-01-05"),
    ]
    assert "synthetic" not in json.dumps(records)


def test_a_record_the_graph_refuses_is_one_fault_and_the_fire_is_unchanged(
    monkeypatch, capsys
):
    """DSP-FAIL-05: a refused record faults once without changing the fire."""
    declared = json.loads((VOCABULARY / "trading_graph_vocabulary.json").read_text())
    declared["labels"].remove("DispatchFire")
    declared["properties"].pop("DispatchFire", None)
    inner = InMemoryGraphStore()
    graph = GuardedGraphStore(
        inner, Vocabulary.from_mapping(declared), writer="dispatcher"
    )
    seen = []

    def sensor(**_kwargs):
        seen.append(len(inner.list_nodes("Fault")))
        return SENSOR

    assert fire(
        monkeypatch, capsys, graph, at(22, 0, 26, WEEKEND), as_of=WEEKEND, sensor=sensor
    ) == (
        0,
        f"skipped sched-{WEEKEND} reason={HOLIDAY}\n{SENSOR}\n",
        "error fire record not written: VocabularyError\n",
    )
    assert inner.list_nodes("DispatchFire") == ()
    (fault,) = inner.list_nodes("Fault")
    assert fault.props["capability"] == "dispatch_fire"
    assert fault.props["message"] == "dispatcher fire not recorded: VocabularyError"
    assert seen == [1]


def test_the_record_comes_after_the_dispatch_and_before_the_sensor(monkeypatch, capsys):
    """DSP-OBS-05 / DSP-TRG-04: the sensor sees the completed fire record."""
    graph, seen = InMemoryGraphStore(), []

    def sensor(**_kwargs):
        seen.append(len(graph.list_nodes("DispatchFire")))
        return SENSOR

    status, out, err = fire(
        monkeypatch, capsys, graph, at(22, 0, 26, WEEKEND), as_of=WEEKEND, sensor=sensor
    )
    assert (status, err) == (0, "")
    assert out.endswith(SENSOR + "\n")
    assert seen == [1]
