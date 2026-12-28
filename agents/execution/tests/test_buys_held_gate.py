"""Execution's scheduled buy-hold gate tests.

Agent: execution
Role: prove named held requests drop buys promptly and preserve the debate gate.
External I/O: none. Uses an in-memory graph and paper broker.
"""

from __future__ import annotations

from datetime import UTC, datetime
from typing import TYPE_CHECKING

import pytest

from agents.execution import poll as execution_poll
from agents.execution.paper_broker import PaperBroker
from agents.execution.settings import ExecutionSettings
from agents.execution.tests.helpers import order, order_set
from agents.execution.tests.test_deliberation_posture import _seed_pm_run, _sell
from kernel import InMemoryGraphStore

if TYPE_CHECKING:
    from kernel import Node

_RUN = "sched-2026-12-21"
_SETTINGS = ExecutionSettings(
    deliberation_posture="binding", deliberation_grace_seconds=900
)


def _gate(
    request: dict[str, object] | None,
    *,
    name_request: bool = True,
    buy: bool = True,
) -> tuple[InMemoryGraphStore, Node]:
    graph = InMemoryGraphStore()
    if request is not None:
        graph.merge_node(
            "RunRequest", f"run-request:{_RUN}", {"run_id": _RUN, **request}
        )
    sale = _sell("MSFT")
    payload = order_set(order("AAPL"), sale) if buy else order_set(sale)
    pm = _seed_pm_run(graph, payload)
    props = {"created_at": datetime.now(tz=UTC).isoformat()}
    if name_request:
        props["request_run_id"] = _RUN
    return graph, graph.merge_node("PMRun", pm.key, props)


def _debate(graph: InMemoryGraphStore, pm: Node, vetoes: list[str]) -> None:
    debate = graph.merge_node("DeliberationRun", pm.key, {"vetoed_tickers": vetoes})
    graph.add_edge(pm, debate, "DELIBERATED_BY")


def _execute(
    graph: InMemoryGraphStore, pm: Node
) -> tuple[object, set[tuple[object, object]]]:
    execution_poll.execute_pm_node(
        pm, graph=graph, broker=PaperBroker(), settings=_SETTINGS
    )
    (execution,) = graph.list_nodes("ExecutionRun")
    return execution.props["deliberation_status"], {
        (fill.props["ticker"], fill.props["side"]) for fill in graph.list_nodes("Fill")
    }


@pytest.mark.parametrize(
    "record",
    [{"buys_held": True}, {}, {"buys_held": None}],
    ids=["true", "absent", "null"],
)
def test_a_run_placed_with_its_buys_held_sends_the_sell_at_once(
    record: dict[str, object],
) -> None:
    """EXEC-NEV-07: a held buy does not make a sell wait for the debate."""
    graph, pm = _gate({"run_posture": "degraded", **record})

    assert [
        node.key for node in execution_poll.find_pending(graph, settings=_SETTINGS)
    ] == [pm.key]
    assert _execute(graph, pm) == ("held_degraded", {("MSFT", "sell")})


def test_a_debate_that_arrived_does_not_free_a_held_run() -> None:
    """EXEC-NEV-07: a permissive debate still leaves the buy held."""
    graph, pm = _gate({"run_posture": "degraded", "buys_held": True})
    _debate(graph, pm, [])

    assert _execute(graph, pm) == ("held_degraded", {("MSFT", "sell")})


def test_a_held_run_with_nothing_to_buy_is_not_a_held_night() -> None:
    """EXEC-NEV-07 / EXEC-OUT-09: a sell alone requires no buy-hold status."""
    graph, pm = _gate({"run_posture": "degraded", "buys_held": True}, buy=False)

    assert _execute(graph, pm) == ("not_required", {("MSFT", "sell")})


def test_a_degraded_run_whose_buys_are_free_waits_for_its_debate() -> None:
    """EXEC-NEV-06 / EXEC-NEV-07: explicit freedom still requires a debate."""
    graph, _ = _gate({"run_posture": "degraded", "buys_held": False})

    assert execution_poll.find_pending(graph, settings=_SETTINGS) == []


def test_a_degraded_run_whose_buys_are_free_sends_what_the_debate_leaves() -> None:
    """EXEC-NEV-07: a run free to buy obeys the debate's verdict."""
    for vetoes, expected in (
        ([], {("AAPL", "buy"), ("MSFT", "sell")}),
        (["AAPL"], {("MSFT", "sell")}),
    ):
        graph, pm = _gate({"run_posture": "degraded", "buys_held": False})
        _debate(graph, pm, vetoes)

        assert _execute(graph, pm) == ("applied", expected)


@pytest.mark.parametrize(
    ("request_props", "name_request"),
    [({}, True), ({"run_posture": "degraded", "buys_held": True}, False), (None, True)],
    ids=["normal", "not-named", "missing"],
)
def test_without_a_held_run_the_buy_waits_for_the_debate(
    request_props: dict[str, object] | None, name_request: bool
) -> None:
    """EXEC-NEV-06: the ordinary grace applies without a linked held request."""
    graph, _ = _gate(request_props, name_request=name_request)

    assert execution_poll.find_pending(graph, settings=_SETTINGS) == []
