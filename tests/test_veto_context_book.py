"""The debate reads the market run's book and its ticker's prior fills.

Agent: deliberator
Role: prove the book and fill limbs of DLIB-OUT-10.
External I/O: none.
"""

from tests.veto_context_book_fixtures import (
    BOOK_AT,
    PM_AT,
    fill,
    holding,
    snapshot,
    timed_graph,
)
from tests.veto_context_fixtures import intent, order_set

from agents.deliberator.context import build_veto_context
from kernel import InMemoryGraphStore


def test_the_runs_latest_book_is_rendered_with_every_holding() -> None:
    """DLIB-OUT-10: latest market-run book, every holding and debated position."""
    graph = InMemoryGraphStore()
    pm = timed_graph(graph)
    item = intent()
    snapshot(graph, "market", "2026-07-02", [holding("OLD", 1, 1, 1)])
    snapshot(graph, "pm", PM_AT, [holding("WRONG", 1, 1, 1)])
    snapshot(
        graph,
        "market",
        BOOK_AT,
        [
            holding("MSFT", 3, 20000, 57000),
            "not a mapping",
            holding("AAPL", 2, 10000, 24000),
        ],
        account_status="fresh",
        account_equity_cents=200000,
        account_cash_cents=119000,
        account_buying_power_cents=238000,
    )
    context = build_veto_context(graph, pm, order_set(item), item)
    assert (
        f"Broker book recorded for run market at {BOOK_AT}: account_status=fresh; "
        "account_equity_usd=2000.00; account_cash_usd=1190.00; "
        "account_buying_power_usd=2380.00; holding_count=2; "
        "holdings_market_value_usd=810.00"
    ) in context
    assert (
        "Holdings in that book (ticker: quantity_shares, market_value_usd, "
        "unrealized_pnl_usd, weight_of_equity_pct): "
        "MSFT: 3, 570.00, -30.00, 28.50%; AAPL: 2, 240.00, +40.00, 12.00%"
    ) in context
    assert (
        "AAPL in that book: quantity_shares=2; avg_entry_usd=100.00; "
        "market_value_usd=240.00; unrealized_pnl_usd=+40.00."
    ) in context
    assert "OLD:" not in context
    assert "WRONG:" not in context


def test_a_stale_account_states_its_reason_and_no_figures() -> None:
    """DLIB-OUT-10: stale account states reason and count without figures."""
    graph = InMemoryGraphStore()
    pm = timed_graph(graph)
    item = intent()
    snapshot(
        graph,
        "market",
        BOOK_AT,
        [holding("MSFT", 1, 10000, 11000)],
        account_status="stale",
        account_stale_reason="broker_timeout",
    )
    context = build_veto_context(graph, pm, order_set(item), item)
    assert (
        "account_status=stale; account_stale_reason=broker_timeout; holding_count=1"
        in context
    )
    assert "account_equity_usd" not in context
    assert "account_cash_usd" not in context
    assert "account_buying_power_usd" not in context
    assert "MSFT: 1, 110.00, +10.00, n/a" in context
    assert "AAPL in that book: not held." in context


def test_a_missing_book_says_why() -> None:
    """DLIB-OUT-10: unavailable book and market lineage each name the gap."""
    graph = InMemoryGraphStore()
    pm = timed_graph(graph)
    item = intent()
    context = build_veto_context(graph, pm, order_set(item), item)
    assert (
        "Broker book: unavailable; no BrokerPositionSnapshot recorded for market."
        in context
    )
    empty = InMemoryGraphStore()
    pm = empty.merge_node("PMRun", "pm", {})
    context = build_veto_context(empty, pm, order_set(item), item)
    assert "Broker book: unavailable; no MarketData lineage names the run." in context
    assert (
        "VIX reading: unavailable (no RegimeContext linked to MarketData)." in context
    )
    assert (
        "Earnings calendar: unavailable (no MarketData linked to this run)." in context
    )
    from agents.deliberator.context_book import book_lines

    snapshot(empty, "empty", BOOK_AT, [], account_status="fresh")
    lines = book_lines(empty, "empty", "AAPL")
    assert "account_equity_usd=n/a" in lines[0]
    assert lines[1].endswith(": none")
    snapshot(empty, "bad", BOOK_AT, [{"ticker": "BAD", "quantity": True}])
    assert "BAD: 0, 0.00, +0.00, n/a" in book_lines(empty, "bad", "BAD")[1]


def test_only_fills_recorded_as_filled_before_the_pm_run_are_rendered() -> None:
    """DLIB-OUT-10: broker state, cutoff, ticker, drop and valid P&L filter."""
    graph = InMemoryGraphStore()
    pm = timed_graph(graph)
    item = intent()
    fill(
        graph,
        "exit",
        side="sell",
        broker_status_refreshed_at="2026-07-02",
        quantity=2,
        broker_price_cents=9500,
        realized_pnl_cents=-1000,
    )
    fill(
        graph,
        "invalid",
        side="sell",
        broker_status_refreshed_at="2026-07-03",
        quantity=1,
        realized_pnl_cents=9000,
        pnl_invalidated_at="2026-07-03",
    )
    fill(
        graph,
        "entry",
        broker_status_refreshed_at="2026-07-01",
        broker_price_cents=10100,
    )
    fill(graph, "pending", status="filled", broker_status="new", quantity=91)
    fill(graph, "dropped", drop_reason="expired", quantity=92)
    fill(graph, "later", broker_status_refreshed_at="2026-07-04", quantity=93)
    fill(graph, "other", ticker="MSFT", quantity=94)
    fill(graph, "at-cutoff", broker_status_refreshed_at=PM_AT, quantity=95)
    context = build_veto_context(graph, pm, order_set(item), item)
    line = next(line for line in context.splitlines() if line.startswith("Past fills"))
    assert line == (
        "Past fills in AAPL recorded as filled before this PM run "
        "(fills=3; sells_with_realized_pnl=1; realized_pnl_usd_total=-10.00): "
        "recorded 2026-07-01: buy 2 shares @ 101.00 usd; "
        "recorded 2026-07-02: sell 2 shares @ 95.00 usd realized_pnl_usd=-10.00; "
        "recorded 2026-07-03: sell 1 shares @ 100.00 usd"
    )


def test_fills_without_a_pm_time_are_unavailable() -> None:
    """DLIB-OUT-10: no PM cutoff is unavailable; no prior fill is a real zero."""
    from tests.veto_context_fixtures import linked_graph

    graph = InMemoryGraphStore()
    pm = linked_graph(graph, full=True)
    fill(graph, "entry")
    item = intent()
    context = build_veto_context(graph, pm, order_set(item), item)
    assert "Past fills in AAPL: unavailable; no created_at on the PM run." in context
    graph = InMemoryGraphStore()
    pm = timed_graph(graph)
    context = build_veto_context(graph, pm, order_set(item), item)
    assert (
        "Past fills in AAPL recorded as filled before this PM run "
        "(fills=0; sells_with_realized_pnl=0; realized_pnl_usd_total=+0.00): none"
    ) in context
    from agents.deliberator.context_book import fill_lines

    assert "unavailable" in fill_lines(graph, "AAPL", "")[0]
    fill(graph, "boolean", realized_pnl_cents=True)
    assert "sells_with_realized_pnl=0" in fill_lines(graph, "AAPL", PM_AT)[0]
