"""The band tables the packet's glossary states, as data.

Agent: deliberator
Role: hold each 0-100 sub-score's bands, copied from the analyst code that scores
      them, and say them in words; tests pin every band to that code (DLIB-NEV-09).
External I/O: none.
"""

from __future__ import annotations

#: One band: ``(op, threshold, score)``; the first band whose test holds wins.
Band = tuple[str, float, float]
#: A fundamental rule: ``(sub-score, Finnhub keys in the order the first present
#: one is read, skipped when the value is 0 or below, bands, default score)``.
FundamentalRule = tuple[str, tuple[str, ...], bool, tuple[Band, ...], float]

_OPS = {"lt": "<", "le": "<=", "gt": ">"}

#: Sub-scores the analyst computes from their own raw key alone:
#: sub-score key -> (raw key, bands, default, which way the bands point).
SINGLE_INPUT_BANDS: dict[str, tuple[str, tuple[Band, ...], float, str]] = {
    "atr_pct_score": (
        "atr_pct",
        (("lt", 2.0, 70.0), ("lt", 4.0, 55.0)),
        35.0,
        "lower volatility scores higher",
    ),
    "bollinger_position_score": (
        "bollinger_position",
        (("lt", 0.3, 75.0), ("lt", 0.7, 50.0)),
        30.0,
        "nearer the lower band scores higher",
    ),
    "choppiness_score": (
        "choppiness",
        (("lt", 38.2, 75.0), ("gt", 61.8, 30.0)),
        50.0,
        "a trending reading scores higher than a choppy one",
    ),
    "ema_spread_pct_score": (
        "ema_spread_pct",
        (("gt", 1.0, 75.0), ("gt", 0.0, 60.0), ("gt", -1.0, 40.0)),
        25.0,
        "a wider positive spread scores higher",
    ),
    "nw_deviation_pct_score": (
        "nw_deviation_pct",
        (("lt", -1.0, 70.0), ("gt", 1.0, 30.0)),
        50.0,
        "contrarian: below the smoothed line scores higher",
    ),
    "rs_score": (
        "relative_strength",
        (("gt", 5.0, 80.0), ("gt", 0.0, 60.0), ("gt", -5.0, 40.0)),
        20.0,
        "beating the benchmark by more scores higher",
    ),
    "rsi_score": (
        "rsi",
        (("lt", 30.0, 80.0), ("lt", 50.0, 65.0), ("lt", 70.0, 50.0)),
        25.0,
        "contrarian: a lower (oversold) RSI scores higher",
    ),
    "rsi2_score": (
        "rsi2",
        (("lt", 10.0, 80.0), ("gt", 90.0, 20.0)),
        50.0,
        "contrarian: oversold scores higher, overbought lower",
    ),
    "sma_distance_pct_score": (
        "sma_distance_pct",
        (("gt", 5.0, 75.0), ("gt", 0.0, 60.0), ("gt", -5.0, 40.0)),
        20.0,
        "further above the long SMA scores higher",
    ),
    "williams_r_score": (
        "williams_r",
        (("lt", -80.0, 75.0), ("gt", -20.0, 25.0)),
        50.0,
        "contrarian: oversold scores higher, overbought lower",
    ),
}

#: The analyst's fundamental rule table, row for row.
FUNDAMENTAL_RULES: tuple[FundamentalRule, ...] = (
    (
        "pe",
        ("peBasicExclExtraTTM", "peTTM"),
        True,
        (("lt", 10.0, 80.0), ("le", 25.0, 60.0)),
        30.0,
    ),
    ("roe", ("roeTTM",), False, (("gt", 15.0, 80.0), ("gt", 5.0, 55.0)), 25.0),
    (
        "net_margin",
        ("netProfitMarginTTM",),
        False,
        (("gt", 20.0, 80.0), ("gt", 10.0, 55.0)),
        30.0,
    ),
    (
        "current_ratio",
        ("currentRatioQuarterly",),
        True,
        (("gt", 1.5, 70.0), ("gt", 1.0, 50.0)),
        25.0,
    ),
    (
        "pb",
        ("pbQuarterly", "pbAnnual"),
        True,
        (("lt", 1.5, 80.0), ("le", 3.0, 60.0), ("le", 5.0, 40.0)),
        20.0,
    ),
    (
        "debt_equity",
        ("totalDebt/totalEquityQuarterly", "totalDebt/totalEquityAnnual"),
        False,
        (("lt", 0.5, 80.0), ("lt", 1.0, 65.0), ("lt", 2.0, 45.0)),
        20.0,
    ),
    (
        "eps_growth",
        ("epsGrowthTTMYoy",),
        False,
        (("gt", 20.0, 85.0), ("gt", 5.0, 65.0), ("gt", -5.0, 45.0)),
        20.0,
    ),
    (
        "revenue_growth",
        ("revenueGrowthTTMYoy",),
        False,
        (("gt", 15.0, 80.0), ("gt", 5.0, 60.0), ("gt", -5.0, 45.0)),
        25.0,
    ),
)


def band_text(subject: str, bands: tuple[Band, ...], default: float) -> str:
    """Say a band table in words: ``80 if rsi < 30; else 65 if rsi < 50; else 25``."""
    parts = [
        f"{_n(score)} if {subject} {_OPS[op]} {_n(cut)}" for op, cut, score in bands
    ]
    return "; else ".join(parts) + f"; else {_n(default)}"


def _n(value: float) -> str:
    return f"{value:g}"
