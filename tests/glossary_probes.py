"""Independent numeric probes for glossary source pins.

Agent: tooling
Role: provide dated inputs and evaluate the words of a band table.
External I/O: local recorded fixtures only.
"""

from datetime import date, timedelta

from tests.score_arithmetic_analyst_support import bars, scored_order

from agents.analyst.domain.technical_rules import score_technical
from agents.analyst.settings import AnalystSettings
from contracts.provider import OHLCVBar

START = date(2026, 1, 5)


def first_match(bands, default, value):
    """Evaluate the first matching stated comparison, independently of production."""
    for op, cut, score in bands:
        if {"lt": value < cut, "le": value <= cut, "gt": value > cut}[op]:
            return score
    return default


def probes(bands):
    """Probe each cut itself and either side, plus both distant tails."""
    cuts = [cut for _, cut, _ in bands]
    return [min(cuts) - 1e6, max(cuts) + 1e6] + [
        cut + delta for cut in cuts for delta in (-1e-6, 0, 1e-6)
    ]


def dated(closes, *, ticker="AAPL", start=START, spread=1.0, volumes=None):
    """One daily bar per supplied close; no trading-calendar inference."""
    return tuple(
        OHLCVBar(
            ticker=ticker,
            bar_date=start + timedelta(days=i),
            open=close,
            high=close + spread,
            low=close - spread,
            close=close,
            volume=1000 if volumes is None else volumes[i],
        )
        for i, close in enumerate(closes)
    )


def technical_metrics():
    """Read the actual analyst's technical values on S255's 250-bar input."""
    rows = sorted(bars(), key=lambda bar: bar.bar_date)
    return rows, score_technical(rows, AnalystSettings())[1]


def fixture_metrics():
    """Read every metric of the actual analyst's scored recommendation."""
    _, rec = scored_order(AnalystSettings())
    return {metric.name: metric.value for metric in rec.quant_metrics}


SENTIMENT_MEANINGS = {
    ("sentiment_score"): (
        "the weighted mean over the scored headlines of 50 + 50 x (positive "
        "- negative) / (positive + negative) lexicon words, divided by 100 "
        "(0.5 is neutral)."
    ),
    ("sentiment_served_headlines"): (
        "how many headlines the provider served for this ticker."
    ),
    ("sentiment_own_headlines"): (
        "how many served headlines the analyst kept as being about this "
        "company (all of them when sentiment_subject_filtered is 0)."
    ),
    ("sentiment_subject_filtered"): (
        "1 when the analyst kept only headlines about this company; 0 when "
        "its company table does not list the ticker and every served "
        "headline was kept."
    ),
    ("sentiment_articles"): (
        "how many kept headlines carried at least one lexicon word and were scored."
    ),
    ("sentiment_positive_words"): (
        "positive lexicon words counted over the scored headlines; one "
        "headline can carry several."
    ),
    ("sentiment_negative_words"): (
        "negative lexicon words counted over the scored headlines; one "
        "headline can carry several."
    ),
    ("sentiment_batch_weighted_articles"): (
        "the sum of the scored headlines' weights, where a headline served "
        "for n tickers of the batch weighs 1/n; it divides sentiment_score's "
        "mean."
    ),
}


EXCURSION_MEANINGS = {
    ("favorable_excursion_pct"): (
        "the median, over the last favorable_excursion_sample_count windows "
        "of favorable_excursion_horizon_days bars ending by the decision "
        "day, of the window's highest high over its starting close minus 1, "
        "floored at 0; a fraction (0.047 means 4.7 %)."
    ),
    ("favorable_excursion_horizon_days"): (
        "the length in bars of each window favorable_excursion_pct reads."
    ),
    ("favorable_excursion_lookback_windows"): (
        "the most windows favorable_excursion_pct may read."
    ),
    ("favorable_excursion_sample_count"): (
        "how many windows favorable_excursion_pct read (0 when none could be formed)."
    ),
}
