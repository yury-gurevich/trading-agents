"""The meanings of the analyst's technical keys, as the packet's glossary states them.

Agent: deliberator
Role: say what each technical value and sub-score in quant_metrics is in this
      system; tests pin every sentence to the analyst code (DLIB-NEV-09).
External I/O: none.
"""

from __future__ import annotations

from agents.deliberator.glossary_bands import SINGLE_INPUT_BANDS, band_text

_RAW = {
    "atr_pct": (
        "average true range over the analyst's ATR period, in percent points of "
        "the last close (3.5 means 3.5 %)."
    ),
    "bollinger_position": (
        "where the last close sits between its lower (0) and upper (1) Bollinger "
        "band, held to 0-1."
    ),
    "choppiness": (
        "Choppiness Index of the daily bars, about 0-100; low reads as trending, "
        "high as choppy."
    ),
    "ema_spread_pct": (
        "the short EMA of the daily closes minus the long EMA, in percent points of "
        "the long EMA."
    ),
    "geometric_pattern": (
        "the confidence, 0-1, of the first chart pattern found in the analyst's "
        "pattern lookback; the pattern's name is not in this packet."
    ),
    "golden_cross": (
        "1 when the short-period SMA of the closes is above the long-period SMA, "
        "else 0."
    ),
    "macd_histogram": (
        "the MACD line minus its signal line, in usd per share (price units, "
        "not percent)."
    ),
    "nw_deviation_pct": (
        "the last close's distance from a Gaussian-kernel (Nadaraya-Watson) "
        "smoothed line of the closes, in percent points of that line."
    ),
    "obv": (
        "on-balance volume: each up close adds that day's volume and each down "
        "close subtracts it, summed from 0 over the bars the analyst read; shares."
    ),
    "relative_strength": (
        "the ticker's trailing return minus the benchmark's over the analyst's "
        "relative-strength window, in percentage points (5 means it beat the "
        "benchmark by 5 points); not the scanner's relative_strength."
    ),
    "rsi": (
        "relative strength index of the daily closes over the analyst's RSI "
        "period, 0-100."
    ),
    "rsi2": (
        "relative strength index of the daily closes over the analyst's short RSI "
        "period, 0-100."
    ),
    "sma_distance_pct": (
        "the last close's distance from its long-period SMA, in percent points of "
        "the SMA."
    ),
    "stochastic_k": "stochastic %K over the analyst's stochastic period, 0-100.",
    "turnaround": (
        "1 when the last bar is a Monday that closed below the latest Friday among "
        "the 4 bars before it, else 0."
    ),
    "williams_r": (
        "Williams %R over the analyst's Williams period, from -100 (at the period's "
        "low) to 0 (at its high)."
    ),
}

_OTHER_SCORES = {
    "geometric_pattern_score": (
        "0-100 sub-score: 50 + 30 x geometric_pattern for a bullish pattern (double "
        "bottom, inverse head and shoulders, ascending triangle), 50 - 30 x "
        "geometric_pattern for any other pattern."
    ),
    "golden_cross_score": "0-100 sub-score: 75 if golden_cross is 1; else 25.",
    "macd_histogram_score": (
        "0-100 sub-score: 75 if the MACD line and macd_histogram are both above 0; "
        "else 60 if macd_histogram > 0; else 25 if both are below 0; else 45. The "
        "MACD line itself is not in this packet."
    ),
    "obv_score": (
        "0-100 sub-score: 70 if obv is above its signal line (the mean of its last "
        "values over the analyst's OBV signal period); else 35. The signal line is "
        "not in this packet."
    ),
    "stochastic_k_score": (
        "0-100 sub-score: 80 if %K and %D are both below 20; else 65 if %K < 20; "
        "else 20 if both are above 80; else 35 if %K > 80; else 50. %D is not in "
        "this packet; contrarian: oversold scores higher."
    ),
    "turnaround_score": "0-100 sub-score: 75 if turnaround is 1; else 50.",
}


def _banded() -> dict[str, str]:
    return {
        key: f"0-100 sub-score: {band_text(raw, bands, default)}; {direction}."
        for key, (raw, bands, default, direction) in SINGLE_INPUT_BANDS.items()
    }


TECHNICAL: dict[str, str] = {**_RAW, **_OTHER_SCORES, **_banded()}
