"""Synthetic book and fill records for Sprint 303.

Agent: deliberator
Role: supply offline evidence packets and independent expected text.
External I/O: none.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from tests.veto_context_fixtures import linked_graph

if TYPE_CHECKING:
    from kernel import InMemoryGraphStore, Node

PM_AT = "2026-07-03T22:40:00+00:00"
BOOK_AT = "2026-07-03T22:30:00+00:00"
OLD_BOUNDARY = (
    "Portfolio/batch context: unavailable; this packet contains no holdings, "
    "open positions, sibling orders, or dual-class exposure facts. Reviewers must "
    "not infer them beyond the explicit PM gate outcomes rendered below."
)
NEW_BOUNDARY = (
    "Portfolio/batch context: the broker book recorded for this run, the other "
    "orders of this PM run and this ticker's past fills are rendered below, before "
    "the score arithmetic; dual-class exposure is not rendered."
)
FIXTURE_BLOCK = "\n".join(
    (
        "Order facts for AAPL: decision_atr_pct=n/a "
        "(analyst ATR as a percent of price at decision time); position_ref=none "
        "(stable identity of the position being exited; None for entries)",
        "VIX reading: vix_status=missing; vix_as_of=n/a; regime_as_of=2026-07-03",
        "Earnings calendar: earnings_horizon_days=n/a (no coverage recorded).",
        "Broker book: unavailable; no BrokerPositionSnapshot recorded for market.",
        "Other orders approved in PM run pm (count=0): none",
        "Rejected in PM run pm by reason (count=0): none",
        "Past fills in AAPL: unavailable; no created_at on the PM run.",
    )
)


def with_block(main_packet: str) -> str:
    """Add the frozen seven lines to a pre-S303 packet without arithmetic."""
    return main_packet.replace(OLD_BOUNDARY, NEW_BOUNDARY) + "\n" + FIXTURE_BLOCK


def timed_graph(graph: InMemoryGraphStore, at: str = PM_AT) -> Node:
    """Build S255 lineage and stamp the PM time."""
    pm = linked_graph(graph, full=True)
    return graph.merge_node("PMRun", pm.key, {"created_at": at})


def snapshot(
    graph: InMemoryGraphStore,
    run_id: str,
    at: str,
    holdings: list[object],
    **account: object,
) -> Node:
    """Record a broker snapshot with integer-cent account values."""
    return graph.merge_node(
        "BrokerPositionSnapshot",
        f"book:{run_id}:{at}",
        {"run_id": run_id, "created_at": at, "holdings": holdings, **account},
    )


def holding(ticker: str, quantity: int, entry: int, value: int) -> dict[str, object]:
    """Return one holding whose entry and value are cents."""
    return {
        "ticker": ticker,
        "quantity": quantity,
        "avg_entry_cents": entry,
        "market_value_cents": value,
    }


def fill(graph: InMemoryGraphStore, key: str, **props: object) -> Node:
    """Record a fill whose write-once status deliberately defaults pending."""
    return graph.merge_node(
        "Fill",
        key,
        {
            "ticker": "AAPL",
            "status": "pending",
            "broker_status": "filled",
            "side": "buy",
            "quantity": 2,
            "price_cents": 10000,
            "broker_status_refreshed_at": BOOK_AT,
            **props,
        },
    )
