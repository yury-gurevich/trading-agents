"""Non-technical glossary statements pinned to analyst and provider code.

Agent: tooling
Role: prove fundamentals, pillars, sentiment, counts, strength and excursion.
External I/O: local recorded fixture reads only.
"""

import json
from datetime import timedelta

import pytest
from tests.glossary_probes import (
    EXCURSION_MEANINGS,
    SENTIMENT_MEANINGS,
    START,
    dated,
    first_match,
    fixture_metrics,
)
from tests.score_arithmetic_analyst_support import FUNDAMENTALS, bars
from tests.score_arithmetic_support import recorded_order

from agents.analyst.domain import fundamental_rules as f
from agents.analyst.domain.relative_strength import compute_relative_strength
from agents.analyst.domain.scoring import score_candidate
from agents.analyst.domain.sentiment_subject import own_headlines, subject_sentiment
from agents.analyst.domain.sentiment_weights import batch_headline_weights
from agents.analyst.domain.stop_target_outcome import trailing_favorable_excursion
from agents.analyst.settings import AnalystSettings
from agents.analyst.tests.helpers import candidate
from agents.deliberator.context_arithmetic import arithmetic_lines
from agents.deliberator.glossary_analyst import ANALYST
from agents.deliberator.glossary_bands import FUNDAMENTAL_RULES
from agents.deliberator.glossary_sources import FINNHUB
from agents.provider.fundamentals_parse import _FUNDAMENTAL_KEYS, _parse_metrics


def test_the_fundamental_bands_are_the_analysts_table():
    """DLIB-NEV-09: exact fundamental rules and positive-only handling."""
    assert FUNDAMENTAL_RULES == f._FUNDAMENTAL_RULES
    assert f.score_fundamental({"peBasicExclExtraTTM": 41.92})[1]["pe"] == 30
    assert f.score_fundamental({"peBasicExclExtraTTM": -1}) == (None, {})
    assert ANALYST["pe"] == (
        "0-100 sub-score of finnhub peBasicExclExtraTTM (peTTM when it is absent), "
        "not the ratio itself: 80 if the value < 10; else 60 if the value <= 25; "
        "else 30; absent when the value is 0 or below."
    )
    assert ANALYST["roe"].endswith("else 55 if the value > 5; else 25.")


def test_each_finnhub_field_is_passed_through_and_read_in_order():
    """DLIB-NEV-09: every vendor field passes unchanged and fallback order holds."""
    assert set(FINNHUB) == set(_FUNDAMENTAL_KEYS)
    values = {key: float(index + 1) for index, key in enumerate(_FUNDAMENTAL_KEYS)}
    assert _parse_metrics(json.dumps({"metric": {**values, "other": 999}})) == values
    for name, keys, _, bands, default in FUNDAMENTAL_RULES:
        for index, key in enumerate(keys):
            served = dict.fromkeys(keys[index:], 999.0)
            served[key] = 2.0
            assert f.score_fundamental(served)[1][name] == first_match(
                bands, default, 2.0
            )
            when = (
                "" if index == 0 else f" only when {', '.join(keys[:index])} is absent"
            )
            assert FINNHUB[key] == (
                "a Finnhub metric field, passed through unchanged as the vendor "
                f"serves it; the analyst's {name} sub-score reads it{when}."
            )
            assert ("only when" in FINNHUB[key]) == (index > 0)


def test_the_pillars_are_zero_to_one_and_stated_by_the_arithmetic():
    """DLIB-NEV-09: normalized pillar meanings refer to recorded arithmetic."""
    metrics = fixture_metrics()
    rec, regime = recorded_order()
    line = arithmetic_lines(rec, regime, rec.ticker)[0]
    for key in (
        "technical_score",
        "fundamental_score",
        "composite_score",
        "confidence",
    ):
        assert f"{key} = " in line
        assert 0 <= metrics[key] <= 1
        assert ANALYST[key].endswith(
            "score arithmetic at the end of this packet states."
        )
        assert "0-1" in ANALYST[key]


def test_sentiment_is_the_weighted_net_tone_over_one_hundred():
    """DLIB-NEV-09: weighted net tone, company filtering and seven distinct counts."""
    positive, negative = "Apple profit", "Apple loss"
    headlines = (positive, negative, "Microsoft profit")
    weights = batch_headline_weights({"AAPL": headlines, "MSFT": (negative,)})
    assert weights[positive] == 1
    assert weights[negative] == 0.5
    raw, metrics = subject_sentiment("AAPL", headlines, 1, headline_weights=weights)
    assert raw == pytest.approx((100 * 1 + 0 * 0.5) / 1.5)
    assert metrics == {
        "sentiment_articles": 2.0,
        "sentiment_batch_weighted_articles": 1.5,
        "sentiment_positive_words": 1.0,
        "sentiment_negative_words": 1.0,
        "sentiment_served_headlines": 3.0,
        "sentiment_own_headlines": 2.0,
        "sentiment_subject_filtered": 1.0,
    }
    assert own_headlines("AAPL", headlines) == (positive, negative)
    _, unfiltered = subject_sentiment("ZZZZ", (positive,), 1)
    assert unfiltered["sentiment_subject_filtered"] == 0
    score = score_candidate(
        candidate(),
        bars(),
        FUNDAMENTALS,
        bars("SPY"),
        (positive, negative),
        AnalystSettings(),
    )
    assert score.metrics["sentiment_score"] == 0.5
    phrases = SENTIMENT_MEANINGS
    for key, phrase in phrases.items():
        assert phrase in ANALYST[key]


def test_the_counts_count_what_they_say():
    """DLIB-NEV-09: history and present sub-score counts use their stated scopes."""
    metrics = fixture_metrics()
    assert metrics["history_bars"] == len(bars())
    from tests.glossary_probes import technical_metrics

    _, technical = technical_metrics()
    assert metrics["indicators_available"] == sum(
        key.endswith("_score") for key in technical
    )
    assert metrics["fundamentals_available"] == sum(
        name in metrics for name, *_ in FUNDAMENTAL_RULES
    )
    assert (
        ANALYST["history_bars"]
        == "how many daily bars the analyst scored this ticker on."
    )
    assert ANALYST["indicators_available"] == (
        "how many technical sub-scores were averaged into technical_score "
        "(rs_score is not one of them)."
    )
    assert ANALYST["fundamentals_available"] == (
        "how many of the fundamental sub-scores were present and averaged "
        "into fundamental_score."
    )


def test_the_relative_strength_is_a_spread_in_percentage_points():
    """DLIB-NEV-09: ticker minus benchmark in percentage points, not a fraction."""
    stock = dated([100.0] * 20 + [110.0])
    benchmark = dated([100.0] * 20 + [104.0], ticker="SPY")
    assert compute_relative_strength(stock, benchmark, 20) == pytest.approx(6.0)
    assert ANALYST["relative_strength"] == (
        "the ticker's trailing return minus the benchmark's over the analyst's "
        "relative-strength window, in percentage points (5 means it beat the "
        "benchmark by 5 points); not the scanner's relative_strength."
    )


def test_the_excursion_is_a_floored_median_fraction():
    """DLIB-NEV-09: a backward median fraction, floored and with bounded windows."""
    rows = dated([100.0, 101.0, 102.0, 103.0, 104.0, 105.0])
    estimate = trailing_favorable_excursion(rows, rows[-1].bar_date, 2, 3)
    assert estimate.excursion_pct == pytest.approx(3 / 102)
    assert estimate.sample_count == 3
    assert estimate.horizon_days == 2
    falling = dated([105.0, 100.0, 95.0, 90.0, 85.0, 80.0])
    assert (
        trailing_favorable_excursion(falling, falling[-1].bar_date, 2, 3).excursion_pct
        == 0
    )
    assert trailing_favorable_excursion(rows, START - timedelta(days=1), 2, 3) is None
    metrics, s = fixture_metrics(), AnalystSettings()
    assert (
        metrics["favorable_excursion_horizon_days"]
        == s.stop_target_drawdown_horizon_days
    )
    assert (
        metrics["favorable_excursion_lookback_windows"]
        == s.stop_target_excursion_lookback_windows
    )
    expected = EXCURSION_MEANINGS
    for key, sentence in expected.items():
        assert ANALYST[key] == sentence
