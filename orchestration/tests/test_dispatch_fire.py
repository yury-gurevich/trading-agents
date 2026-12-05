"""Fire record boundaries, declared fields and UTC identity.

Agent: orchestration
Role: prove DSP-OBS-05 and DSP-FAIL-05 with synthetic graph factories.
External I/O: reads committed vocabulary only; injected graph writes.
"""

from __future__ import annotations

import json
from dataclasses import replace
from datetime import UTC, date, datetime
from pathlib import Path
from typing import TYPE_CHECKING, Any
from zoneinfo import ZoneInfo

from kernel import InMemoryGraphStore
from kernel.graph_guarded import GuardedGraphStore
from kernel.graph_vocabulary import Vocabulary
from orchestration.dispatch_fire import (
    Fire,
    failed_fire,
    fire_key,
    fire_of,
    fire_props,
    record_from_env,
    record_safely,
)
from orchestration.fleet_sleep import FleetSleep
from orchestration.hold_listener import Listened
from orchestration.scheduled_dispatch import ScheduledDispatchResult

if TYPE_CHECKING:
    import pytest

DAY = date(2026, 12, 1)
START = datetime(2026, 12, 1, 22, 30, 26, tzinfo=UTC)
END = datetime(2026, 12, 1, 22, 31, 6, tzinfo=UTC)
RUN = "sched-2026-12-01"
PLACED = ScheduledDispatchResult("placed", RUN, "NYSE trading session")
HELD = ScheduledDispatchResult(
    "held", RUN, "not ready", readiness_state="failing", failures=("a", "b")
)
HEARD = Listened(40, "answered, placed NYSE trading session", PLACED)
ENV = {"POSTGRES_DSN": "postgresql://unused"}
VOCABULARY = (
    Path(__file__).resolve().parents[1] / "packs" / "trading_graph_vocabulary.json"
)


def test_no_graph_means_no_record_and_no_line() -> None:
    """DSP-FAIL-05: an unconfigured graph is never opened."""
    calls: list[str] = []

    def factory() -> InMemoryGraphStore:
        calls.append("opened")
        return InMemoryGraphStore()

    assert (
        record_from_env(
            fire_of(START, DAY, PLACED), ended_at=END, graph_factory=factory, environ={}
        )
        is None
    )
    assert calls == []


def test_a_graph_that_cannot_be_built_or_refuses_everything_leaves_one_line(
    capsys: pytest.CaptureFixture[str],
) -> None:
    """DSP-FAIL-05: build, write and close failures never escape the record."""
    fire = failed_fire(START, DAY, "RuntimeError")

    def unavailable() -> object:
        raise OSError("synthetic dsn text")

    assert (
        record_from_env(fire, ended_at=END, graph_factory=unavailable, environ=ENV)
        == "error fire record not written: OSError"
    )
    assert capsys.readouterr().err == ""

    class Refusing(InMemoryGraphStore):
        def merge_node(self, *args: Any, **kwargs: Any) -> Any:
            raise RuntimeError("synthetic write text")

        def close(self) -> None:
            raise OSError("synthetic close text")

    refusing = Refusing()
    assert (
        record_from_env(fire, ended_at=END, graph_factory=lambda: refusing, environ=ENV)
        == "error fire record not written: RuntimeError"
    )
    assert refusing.list_nodes("Fault") == ()
    assert capsys.readouterr().err == "error fire record close: OSError\n"

    class BadClose(InMemoryGraphStore):
        def close(self) -> None:
            raise OSError("synthetic close text")

    written = BadClose()
    assert (
        record_from_env(fire, ended_at=END, graph_factory=lambda: written, environ=ENV)
        is None
    )
    assert len(written.list_nodes("DispatchFire")) == 1
    assert capsys.readouterr().err == "error fire record close: OSError\n"


def test_the_pack_vocabulary_declares_exactly_what_a_record_can_hold() -> None:
    """DSP-OBS-05 / DSP-OBS-07: admit every listened and fleet result field."""
    declared = json.loads(VOCABULARY.read_text(encoding="utf-8"))
    fire = replace(
        fire_of(START, DAY, HELD, HEARD),
        fleet=FleetSleep("stop", 15, failed=1, error="500"),
    )
    props = fire_props(fire, END)
    assert "DispatchFire" in declared["labels"]
    assert set(declared["properties"]["DispatchFire"]) == set(props)
    inner = InMemoryGraphStore()
    graph = GuardedGraphStore(
        inner, Vocabulary.from_mapping(declared), writer="dispatcher"
    )
    assert record_safely(graph, fire, ended_at=END) is None
    (node,) = inner.list_nodes("DispatchFire")
    assert dict(node.props) == props
    assert (
        props["action"],
        props["reason"],
        props["failures"],
        props["listen_action"],
    ) == ("held", "failing", 2, "placed")


def test_the_key_and_the_times_are_utc_to_the_second() -> None:
    """DSP-OBS-05: local inputs retain a UTC identity and second-resolution times."""
    melbourne = ZoneInfo("Australia/Melbourne")
    fire = Fire(START.astimezone(melbourne), RUN, DAY, "placed", "NYSE trading session")
    assert fire_key(fire.started_at) == "dispatch-fire:2026-12-01T22:30:26Z"
    props = fire_props(fire, END.astimezone(melbourne))
    assert props["tick"] == "22:30"
    assert props["started_at"] == "2026-12-01T22:30:26+00:00"
    assert props["ended_at"] == "2026-12-01T22:31:06+00:00"
    assert (props["status"], props["failures"]) == (0, 0)
    assert "listened_seconds" not in props
