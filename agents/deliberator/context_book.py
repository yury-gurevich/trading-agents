"""The broker book and the ticker's past fills, for deliberation evidence.

Agent: deliberator
Role: render the broker snapshot recorded for the run and the debated ticker's
      fills known before the PM run, each value with its unit (DLIB-OUT-10).
External I/O: none (reads the injected GraphStore).
"""

from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Iterable

    from kernel import GraphStore, Node

SNAPSHOT_LABEL = "BrokerPositionSnapshot"
FILL_LABEL = "Fill"
FILLED = "filled"


def book_lines(graph: GraphStore, run_id: str | None, ticker: str) -> list[str]:
    """Render the latest broker snapshot recorded under ``run_id``."""
    if run_id is None:
        return ["Broker book: unavailable; no MarketData lineage names the run."]
    snapshot = _latest(
        node
        for node in graph.list_nodes(SNAPSHOT_LABEL)
        if node.props.get("run_id") == run_id
    )
    if snapshot is None:
        return [f"Broker book: unavailable; no {SNAPSHOT_LABEL} recorded for {run_id}."]
    props = snapshot.props
    holdings = [item for item in props.get("holdings", ()) if isinstance(item, Mapping)]
    equity = props.get("account_equity_cents")
    return [
        _account_line(run_id, props, holdings),
        "Holdings in that book (ticker: quantity_shares, market_value_usd, "
        "unrealized_pnl_usd, weight_of_equity_pct): "
        + ("; ".join(_holding(item, equity) for item in holdings) or "none"),
        _ticker_line(ticker, holdings),
    ]


def fill_lines(graph: GraphStore, ticker: str, cutoff: object) -> list[str]:
    """Render the ticker's fills the graph recorded as filled before ``cutoff``."""
    if not isinstance(cutoff, str) or not cutoff:
        return [f"Past fills in {ticker}: unavailable; no created_at on the PM run."]
    fills = sorted(
        (
            node
            for node in graph.list_nodes(FILL_LABEL)
            if node.props.get("ticker") == ticker
            and node.props.get("broker_status") == FILLED
            and not node.props.get("drop_reason")
            and str(node.props.get("broker_status_refreshed_at", "")) < cutoff
        ),
        key=lambda node: (str(node.props["broker_status_refreshed_at"]), node.key),
    )
    pnls = [cents for node in fills if (cents := _pnl(node)) is not None]
    head = (
        f"Past fills in {ticker} recorded as filled before this PM run "
        f"(fills={len(fills)}; sells_with_realized_pnl={len(pnls)}; "
        f"realized_pnl_usd_total={_signed(sum(pnls))}): "
    )
    return [head + ("; ".join(_fill(node) for node in fills) or "none")]


def _account_line(
    run_id: str, props: Mapping[str, object], holdings: list[Mapping[str, object]]
) -> str:
    status = props.get("account_status")
    line = (
        f"Broker book recorded for run {run_id} at {props.get('created_at', 'n/a')}: "
        f"account_status={status}"
    )
    if status != "fresh":
        reason = props.get("account_stale_reason") or props.get("stale_reason")
        return f"{line}; account_stale_reason={reason}; holding_count={len(holdings)}"
    deployed = sum(_int(item, "market_value_cents") for item in holdings)
    return (
        f"{line}; account_equity_usd={_usd(props.get('account_equity_cents'))}; "
        f"account_cash_usd={_usd(props.get('account_cash_cents'))}; "
        f"account_buying_power_usd={_usd(props.get('account_buying_power_cents'))}; "
        f"holding_count={len(holdings)}; holdings_market_value_usd={_usd(deployed)}"
    )


def _ticker_line(ticker: str, holdings: list[Mapping[str, object]]) -> str:
    held = next((item for item in holdings if item.get("ticker") == ticker), None)
    if held is None:
        return f"{ticker} in that book: not held."
    quantity = _int(held, "quantity")
    entry = _int(held, "avg_entry_cents")
    value = _int(held, "market_value_cents")
    return (
        f"{ticker} in that book: quantity_shares={quantity}; "
        f"avg_entry_usd={_usd(entry)}; market_value_usd={_usd(value)}; "
        f"unrealized_pnl_usd={_signed(value - quantity * entry)}."
    )


def _holding(item: Mapping[str, object], equity: object) -> str:
    quantity = _int(item, "quantity")
    value = _int(item, "market_value_cents")
    unrealized = value - quantity * _int(item, "avg_entry_cents")
    weight = (
        f"{value / equity:.2%}" if isinstance(equity, int) and equity > 0 else "n/a"
    )
    return (
        f"{item.get('ticker')}: {quantity}, {_usd(value)}, {_signed(unrealized)}, "
        f"{weight}"
    )


def _fill(node: Node) -> str:
    props = node.props
    day = str(props["broker_status_refreshed_at"])[:10]
    text = (
        f"recorded {day}: {props.get('side')} {props.get('quantity')} shares @ "
        f"{_usd(props.get('broker_price_cents', props.get('price_cents')))} usd"
    )
    pnl = _pnl(node)
    return text if pnl is None else f"{text} realized_pnl_usd={_signed(pnl)}"


def _pnl(node: Node) -> int | None:
    value = node.props.get("realized_pnl_cents")
    if "pnl_invalidated_at" in node.props or isinstance(value, bool):
        return None
    return value if isinstance(value, int) else None


def _latest(nodes: Iterable[Node]) -> Node | None:
    return max(
        nodes, key=lambda node: str(node.props.get("created_at", "")), default=None
    )


def _int(item: Mapping[str, object], key: str) -> int:
    value = item.get(key, 0)
    return value if isinstance(value, int) and not isinstance(value, bool) else 0


def _usd(cents: object) -> str:
    return f"{cents / 100:.2f}" if isinstance(cents, int) else "n/a"


def _signed(cents: int) -> str:
    return f"{cents / 100:+.2f}"
