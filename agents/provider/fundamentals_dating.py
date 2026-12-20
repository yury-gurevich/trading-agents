"""Withhold the vendor figures that are too old, or that nothing dates.

Agent: provider
Role: date each Finnhub metric by the vendor's own history in the same answer and
      serve it only while that history is recent (PROV-OUT-10).
External I/O: none.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from typing import TYPE_CHECKING

from agents.provider.fundamentals_parse import _parse_iso_date, _parse_metrics

if TYPE_CHECKING:
    from datetime import date

#: The vendor histories that date each figure, as (frequency, series); all of them
#: must be recent. An annual ratio also needs its quarterly one: the analyst reads it
#: only in the quarterly ratio's place, where an old year must not stand in.
_HISTORY: dict[str, tuple[tuple[str, str], ...]] = {
    "peBasicExclExtraTTM": (("quarterly", "peTTM"),),
    "peTTM": (("quarterly", "peTTM"),),
    "roeTTM": (("quarterly", "roeTTM"),),
    "netProfitMarginTTM": (("quarterly", "netMargin"),),
    "currentRatioQuarterly": (("quarterly", "currentRatio"),),
    "pbQuarterly": (("quarterly", "pb"),),
    "pbAnnual": (("quarterly", "pb"), ("annual", "pb")),
    "totalDebt/totalEquityQuarterly": (("quarterly", "totalDebtToEquity"),),
    "totalDebt/totalEquityAnnual": (
        ("quarterly", "totalDebtToEquity"),
        ("annual", "totalDebtToEquity"),
    ),
    "epsGrowthTTMYoy": (("quarterly", "eps"),),
    "revenueGrowthTTMYoy": (("quarterly", "salesPerShare"),),
}
#: Served even when the vendor sends no history for them: the banks' were measured
#: right against their filings (DL-348). Any other undated figure is withheld.
_SERVED_UNDATED = frozenset(
    {"peBasicExclExtraTTM", "peTTM", "netProfitMarginTTM", "epsGrowthTTMYoy"}
)
_WITHHELD_HEAD = "fundamentals_withheld"


@dataclass(frozen=True)
class FigureAgeLimits:
    """The oldest period a figure may belong to, in days before the as-of."""

    quarterly: int = 270
    annual: int = 550


class RecentFigures:
    """Read metric answers as of one date; remember who had a figure withheld."""

    def __init__(self, as_of: date, limits: FigureAgeLimits) -> None:
        """Create a reader for one batch."""
        self._as_of = as_of
        self._limits = limits
        self._withheld: list[str] = []

    def read(self, ticker: str, raw_json: str) -> dict[str, float]:
        """Return the figures of one answer whose period is recent."""
        metrics = _parse_metrics(raw_json)
        payload = json.loads(raw_json)
        series = payload.get("series") if isinstance(payload, dict) else None
        served = {k: v for k, v in metrics.items() if self._is_recent(k, series)}
        if len(served) < len(metrics):
            self._withheld.append(ticker)
        return served

    def note(self, ticker_cap: int) -> str | None:
        """Name the tickers with a withheld figure, bounded; None when there is none.

        Shape: ``fundamentals_withheld:<count>:<first-N-tickers>:no_recent_period``. It
        is not a ``*_degraded`` note: the feed answered, and the gap is the vendor's.
        """
        if not self._withheld:
            return None
        shown = ",".join(self._withheld[: max(1, ticker_cap)])
        return f"{_WITHHELD_HEAD}:{len(self._withheld)}:{shown}:no_recent_period"

    def _is_recent(self, key: str, series: object) -> bool:
        for frequency, name in _HISTORY[key]:
            newest = _newest_period(series, frequency, name)
            if newest is None:
                return key in _SERVED_UNDATED
            annual = frequency == "annual"
            limit = self._limits.annual if annual else self._limits.quarterly
            if (self._as_of - newest).days > limit:
                return False
        return True


def is_withheld_note(note: str) -> bool:
    """Whether *note* names tickers with a withheld figure."""
    return note.split(":", 1)[0] == _WITHHELD_HEAD


def _newest_period(series: object, frequency: str, name: str) -> date | None:
    """Return the latest period of one vendor series; None when nothing dates it."""
    by_name = series.get(frequency) if isinstance(series, dict) else None
    points = by_name.get(name) if isinstance(by_name, dict) else None
    periods = [_period(point) for point in points] if isinstance(points, list) else []
    return max((period for period in periods if period is not None), default=None)


def _period(point: object) -> date | None:
    """Return the period of one history point that holds a number, else None."""
    if not isinstance(point, dict):
        return None
    value = point.get("v")
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    return _parse_iso_date(point.get("period"))
