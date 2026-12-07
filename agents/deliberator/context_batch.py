"""The batch, the order's own facts and the calendar, for deliberation evidence.

Agent: deliberator
Role: render the PM run's other orders, the order's ATR and position identity,
      the VIX reading's status and the earnings calendar's horizon (DLIB-OUT-10).
External I/O: none.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from contracts.portfolio_manager import OrderIntent

if TYPE_CHECKING:
    from contracts.portfolio_manager import OrderIntentSet
    from contracts.provider import MarketData, RegimeContext


def order_fact_lines(intent: OrderIntent) -> list[str]:
    """Render two order fields the order line omits, with their contract meaning."""
    fields = OrderIntent.model_fields
    atr = intent.decision_atr_pct
    return [
        f"Order facts for {intent.ticker}: "
        f"decision_atr_pct={'n/a' if atr is None else f'{atr:.4g}'} "
        f"({fields['decision_atr_pct'].description}); "
        f"position_ref={intent.position_ref or 'none'} "
        f"({fields['position_ref'].description})"
    ]


def batch_lines(order_set: OrderIntentSet, intent: OrderIntent) -> list[str]:
    """Render every other order the PM run approved and every ticker it rejected."""
    others = [item for item in order_set.approved if item != intent]
    approved = "; ".join(
        f"{item.ticker} {item.action} {item.quantity} shares @ "
        f"{item.est_price.amount} {item.est_price.currency.lower()}"
        for item in others
    )
    by_reason: dict[str, list[str]] = {}
    for item in order_set.rejected:
        by_reason.setdefault(item.reason, []).append(item.ticker)
    rejected = "; ".join(
        f"{reason}={sorted(tickers)}" for reason, tickers in sorted(by_reason.items())
    )
    return [
        f"Other orders approved in PM run {order_set.run_id} "
        f"(count={len(others)}): {approved or 'none'}",
        f"Rejected in PM run {order_set.run_id} by reason "
        f"(count={len(order_set.rejected)}): {rejected or 'none'}",
    ]


def calendar_lines(
    market: MarketData | None, regime: RegimeContext | None, ticker: str
) -> list[str]:
    """Render the VIX reading's status and the earnings calendar's horizon."""
    if regime is None:
        vix = "VIX reading: unavailable (no RegimeContext linked to MarketData)."
    else:
        vix = (
            f"VIX reading: vix_status={regime.vix_status}; "
            f"vix_as_of={regime.vix_as_of or 'n/a'}; "
            f"regime_as_of={regime.as_of.date()}"
        )
    return [vix, _earnings_line(market, ticker)]


def _earnings_line(market: MarketData | None, ticker: str) -> str:
    if market is None:
        return "Earnings calendar: unavailable (no MarketData linked to this run)."
    horizon = market.earnings_horizon_days
    if horizon is None:
        return "Earnings calendar: earnings_horizon_days=n/a (no coverage recorded)."
    date = market.earnings.get(ticker)
    found = f"next_earnings={date}" if date else "no date for this ticker in it"
    return f"Earnings calendar: earnings_horizon_days={horizon}; {ticker}: {found}."
