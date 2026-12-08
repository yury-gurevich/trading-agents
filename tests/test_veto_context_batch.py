"""The packet states order facts, batch decisions and calendar coverage.

Agent: deliberator
Role: prove batch disclosure and placement before score arithmetic.
External I/O: local recorded fixture reads only.
"""

from datetime import date

from tests.score_arithmetic_support import packet, recorded_order
from tests.veto_context_book_fixtures import NEW_BOUNDARY
from tests.veto_context_fixtures import intent, order_set
from tests.veto_context_provider_fixtures import market_data, regime

from agents.deliberator.context_arithmetic import arithmetic_lines
from agents.deliberator.context_batch import (
    batch_lines,
    calendar_lines,
    order_fact_lines,
)
from agents.deliberator.glossary import GLOSSARY_HEADER
from contracts.portfolio_manager import OrderIntent, RejectedOrder
from contracts.provider import MarketData, RegimeContext


def test_the_batch_lists_every_other_order_and_every_rejection() -> None:
    """DLIB-OUT-10: omit debated order; list all others and sorted rejections."""
    item = intent()
    msft = item.model_copy(update={"ticker": "MSFT"})
    sell = item.model_copy(update={"ticker": "IBM", "action": "sell"})
    orders = order_set(item).model_copy(
        update={
            "approved": (item, msft, sell),
            "rejected": tuple(
                RejectedOrder(ticker=t, reason=r)
                for t, r in (
                    ("ZTS", "sizing"),
                    ("MSFT", "hold_recommendation"),
                    ("AMD", "sizing"),
                    ("AAPL", "hold_recommendation"),
                )
            ),
        }
    )
    assert batch_lines(orders, item) == [
        "Other orders approved in PM run pm (count=2): "
        "MSFT buy 7 shares @ 116.00 usd; IBM sell 7 shares @ 116.00 usd",
        "Rejected in PM run pm by reason (count=4): "
        "hold_recommendation=['AAPL', 'MSFT']; sizing=['AMD', 'ZTS']",
    ]
    assert batch_lines(order_set(item), item) == [
        "Other orders approved in PM run pm (count=0): none",
        "Rejected in PM run pm by reason (count=0): none",
    ]


def test_order_facts_carry_the_contracts_own_meanings(monkeypatch) -> None:
    """DLIB-OUT-10 / DLIB-NEV-09: meanings come from the live contract fields."""
    fields = OrderIntent.model_fields
    sell = intent().model_copy(
        update={
            "action": "sell",
            "decision_atr_pct": 2.3456,
            "position_ref": "position-123",
        }
    )
    assert order_fact_lines(sell) == [
        "Order facts for AAPL: decision_atr_pct=2.346 "
        f"({fields['decision_atr_pct'].description}); position_ref=position-123 "
        f"({fields['position_ref'].description})"
    ]
    for field in ("decision_atr_pct", "position_ref"):
        monkeypatch.setattr(
            fields[field], "description", f"contract meaning of {field}"
        )
    assert order_fact_lines(sell) == [
        "Order facts for AAPL: decision_atr_pct=2.346 "
        "(contract meaning of decision_atr_pct); position_ref=position-123 "
        "(contract meaning of position_ref)"
    ]
    assert "decision_atr_pct=n/a" in order_fact_lines(intent())[0]
    assert "position_ref=none" in order_fact_lines(intent())[0]


def test_the_vix_status_and_earnings_horizon_are_stated() -> None:
    """DLIB-OUT-10: VIX observation date differs from regime; calendar horizon."""
    market = MarketData.model_validate(market_data(True)).model_copy(
        update={
            "earnings_horizon_days": 35,
        }
    )
    reading = RegimeContext.model_validate(regime()).model_copy(
        update={
            "vix_status": "prior_session",
            "vix_as_of": date(2026, 7, 2),
        }
    )
    assert calendar_lines(market, reading, "AAPL") == [
        "VIX reading: vix_status=prior_session; vix_as_of=2026-07-02; "
        "regime_as_of=2026-07-03",
        "Earnings calendar: earnings_horizon_days=35; AAPL: next_earnings=2026-07-30.",
    ]
    assert calendar_lines(market, reading, "IBM")[1] == (
        "Earnings calendar: earnings_horizon_days=35; "
        "IBM: no date for this ticker in it."
    )
    assert calendar_lines(None, None, "IBM") == [
        "VIX reading: unavailable (no RegimeContext linked to MarketData).",
        "Earnings calendar: unavailable (no MarketData linked to this run).",
    ]
    assert (
        "vix_as_of=n/a"
        in calendar_lines(market, RegimeContext.model_validate(regime()), "AAPL")[0]
    )
    assert calendar_lines(
        MarketData.model_validate(market_data(True)), reading, "AAPL"
    )[1] == ("Earnings calendar: earnings_horizon_days=n/a (no coverage recorded).")


def test_the_block_sits_before_the_arithmetic_and_the_boundary_names_it() -> None:
    """DLIB-OUT-10 / DLIB-OUT-08 / DLIB-OUT-11: facts, glossary, arithmetic last."""
    rec, reading = recorded_order()
    lines = packet(rec, reading).splitlines()
    assert lines[1] == NEW_BOUNDARY
    start = (
        next(
            i
            for i, line in enumerate(lines)
            if line.startswith("stop_target_regime basis:")
        )
        + 1
    )
    block = lines[start : start + 7]
    assert [line.split(":", 1)[0] for line in block] == [
        f"Order facts for {rec.ticker}",
        "VIX reading",
        "Earnings calendar",
        "Broker book",
        "Other orders approved in PM run pm (count=0)",
        "Rejected in PM run pm by reason (count=0)",
        f"Past fills in {rec.ticker}",
    ]
    arithmetic = arithmetic_lines(rec, reading, rec.ticker)
    assert lines[-len(arithmetic) :] == arithmetic
    assert lines[start + 7] == GLOSSARY_HEADER
    assert all(
        line.startswith(("analyst.", "scanner.", "finnhub."))
        for line in lines[start + 8 : -len(arithmetic)]
    )
