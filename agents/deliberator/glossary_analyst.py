"""The meanings of the analyst's non-technical keys, as the glossary states them.

Agent: deliberator
Role: say what each pillar, fundamental sub-score, count, excursion and sentiment
      key in quant_metrics is in this system; tests pin every sentence to the
      analyst code (DLIB-NEV-09).
External I/O: none.
"""

from __future__ import annotations

from agents.deliberator.glossary_bands import FUNDAMENTAL_RULES, band_text
from agents.deliberator.glossary_technical import TECHNICAL

_ARITHMETIC = "computed as the score arithmetic at the end of this packet states."

_PILLARS = {
    "composite_score": f"the analyst's blend of its pillars, 0-1, {_ARITHMETIC}",
    "confidence": f"the analyst's confidence, 0-1, {_ARITHMETIC}",
    "fundamental_score": f"the analyst's fundamental pillar, 0-1, {_ARITHMETIC}",
    "technical_score": f"the analyst's technical pillar, 0-1, {_ARITHMETIC}",
    "sentiment_score": (
        "the analyst's news-sentiment pillar, 0-1: the weighted mean over the scored "
        "headlines of 50 + 50 x (positive - negative) / (positive + negative) "
        "lexicon words, divided by 100 (0.5 is neutral)."
    ),
}

_COUNTS = {
    "fundamentals_available": (
        "how many of the fundamental sub-scores were present and averaged into "
        "fundamental_score."
    ),
    "history_bars": "how many daily bars the analyst scored this ticker on.",
    "indicators_available": (
        "how many technical sub-scores were averaged into technical_score "
        "(rs_score is not one of them)."
    ),
    "favorable_excursion_pct": (
        "the median, over the last favorable_excursion_sample_count windows of "
        "favorable_excursion_horizon_days bars ending by the decision day, of the "
        "window's highest high over its starting close minus 1, floored at 0; a "
        "fraction (0.047 means 4.7 %)."
    ),
    "favorable_excursion_horizon_days": (
        "the length in bars of each window favorable_excursion_pct reads."
    ),
    "favorable_excursion_lookback_windows": (
        "the most windows favorable_excursion_pct may read."
    ),
    "favorable_excursion_sample_count": (
        "how many windows favorable_excursion_pct read (0 when none could be formed)."
    ),
}

_SENTIMENT = {
    "sentiment_served_headlines": (
        "how many headlines the provider served for this ticker."
    ),
    "sentiment_own_headlines": (
        "how many served headlines the analyst kept as being about this company "
        "(all of them when sentiment_subject_filtered is 0)."
    ),
    "sentiment_subject_filtered": (
        "1 when the analyst kept only headlines about this company; 0 when its "
        "company table does not list the ticker and every served headline was kept."
    ),
    "sentiment_articles": (
        "how many kept headlines carried at least one lexicon word and were scored."
    ),
    "sentiment_positive_words": (
        "positive lexicon words counted over the scored headlines; one headline "
        "can carry several."
    ),
    "sentiment_negative_words": (
        "negative lexicon words counted over the scored headlines; one headline "
        "can carry several."
    ),
    "sentiment_batch_weighted_articles": (
        "the sum of the scored headlines' weights, where a headline served for n "
        "tickers of the batch weighs 1/n; it divides sentiment_score's mean."
    ),
}


def _fundamental() -> dict[str, str]:
    meanings = {}
    for name, keys, positive, bands, default in FUNDAMENTAL_RULES:
        source = keys[0] + "".join(f" ({key} when it is absent)" for key in keys[1:])
        absent = "; absent when the value is 0 or below" if positive else ""
        meanings[name] = (
            f"0-100 sub-score of finnhub {source}, not the ratio itself: "
            f"{band_text('the value', bands, default)}{absent}."
        )
    return meanings


ANALYST: dict[str, str] = {
    **TECHNICAL,
    **_PILLARS,
    **_COUNTS,
    **_SENTIMENT,
    **_fundamental(),
}
