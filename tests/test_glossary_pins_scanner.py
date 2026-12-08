"""Scanner source pins and the complete registry of glossary proofs.

Agent: tooling
Role: prove scanner feature scopes and require a real pin for each defined key.
External I/O: none.
"""

import inspect
from datetime import timedelta
from itertools import pairwise
from statistics import covariance, variance

import pytest
from tests.glossary_probes import START, dated

from agents.deliberator.glossary import MEANINGS
from agents.deliberator.glossary_sources import SCANNER
from agents.scanner.domain.filters import _features
from agents.scanner.settings import ScannerSettings
from tests import test_glossary_pins_analyst as a
from tests import test_glossary_pins_technical as n


def test_each_scanner_feature_is_what_the_glossary_says():
    """DLIB-NEV-09: scanner return is its own fraction; beta uses shared dates."""
    rows = dated(
        [100.0, 102.0, 101.0, 105.0, 108.0, 110.0], volumes=[10, 20, 30, 40, 50, 60]
    )
    benchmark = dated([100.0, 103.0, 102.0, 106.0, 107.0, 109.0], ticker="SPY")
    benchmark = benchmark[:2] + benchmark[3:]
    settings = ScannerSettings(beta_min_observations=2)
    features = _features(
        list(rows), benchmark, {"AAPL": START + timedelta(days=3)}, START, settings
    )
    shared = [
        (bar.close, other.close)
        for bar in rows
        for other in benchmark
        if bar.bar_date == other.bar_date
    ]
    returns = [
        ((y[0] - x[0]) / x[0], (y[1] - x[1]) / x[1]) for x, y in pairwise(shared)
    ]
    stock, bench = zip(*returns, strict=True)
    assert features == pytest.approx(
        {
            "latest_close": 110,
            "average_volume": 35,
            "relative_strength": 0.10,
            "beta": covariance(stock, bench) / variance(bench),
            "days_to_earnings": 3,
        }
    )
    assert (
        _features(
            list(rows), benchmark, {"AAPL": START - timedelta(days=2)}, START, settings
        )["days_to_earnings"]
        == -2
    )
    assert SCANNER == {
        ("average_volume"): (
            "mean daily volume over the bars the scanner read, in shares."
        ),
        ("beta"): (
            "covariance of the ticker's daily close-to-close returns with the "
            "benchmark's, over the variance of the benchmark's, on the dates "
            "both have in the bars the scanner read."
        ),
        ("days_to_earnings"): (
            "calendar days from the scan date to the ticker's next known "
            "earnings date; negative when that date is past."
        ),
        "latest_close": "the last close the scanner read, in usd.",
        ("relative_strength"): (
            "the ticker's own return from the first to the last bar the scanner "
            "read, as a fraction (0.15 means 15 %); not measured against the "
            "benchmark, unlike the analyst's relative_strength."
        ),
    }


def _pins(keys, pin):
    """Map independently enumerated names to their functional source proof."""
    return dict.fromkeys(keys.split(), pin)


PINS = {
    "analyst": {
        **_pins(
            (
                "atr_pct bollinger_position choppiness ema_spread_pct "
                "geometric_pattern golden_cross macd_histogram nw_deviation_pct "
                "obv rsi rsi2 sma_distance_pct stochastic_k turnaround williams_r"
            ),
            n.test_each_raw_value_is_the_named_indicator_in_its_stated_unit,
        ),
        **_pins(
            (
                "atr_pct_score bollinger_position_score choppiness_score "
                "ema_spread_pct_score nw_deviation_pct_score rs_score rsi_score "
                "rsi2_score sma_distance_pct_score williams_r_score"
            ),
            n.test_every_stated_band_is_the_analysts_score,
        ),
        **_pins(
            (
                "geometric_pattern_score golden_cross_score macd_histogram_score "
                "obv_score stochastic_k_score turnaround_score"
            ),
            n.test_the_scores_that_read_a_value_not_shown,
        ),
        **_pins(
            (
                "pe roe net_margin current_ratio pb debt_equity eps_growth "
                "revenue_growth"
            ),
            a.test_the_fundamental_bands_are_the_analysts_table,
        ),
        **_pins(
            ("technical_score fundamental_score composite_score confidence"),
            a.test_the_pillars_are_zero_to_one_and_stated_by_the_arithmetic,
        ),
        **_pins(
            (
                "sentiment_score sentiment_served_headlines "
                "sentiment_own_headlines sentiment_subject_filtered "
                "sentiment_articles sentiment_positive_words "
                "sentiment_negative_words sentiment_batch_weighted_articles"
            ),
            a.test_sentiment_is_the_weighted_net_tone_over_one_hundred,
        ),
        **_pins(
            ("history_bars indicators_available fundamentals_available"),
            a.test_the_counts_count_what_they_say,
        ),
        (
            "relative_strength"
        ): a.test_the_relative_strength_is_a_spread_in_percentage_points,
        **_pins(
            (
                "favorable_excursion_pct favorable_excursion_horizon_days "
                "favorable_excursion_lookback_windows "
                "favorable_excursion_sample_count"
            ),
            a.test_the_excursion_is_a_floored_median_fraction,
        ),
    },
    "scanner": _pins(
        ("average_volume beta days_to_earnings latest_close relative_strength"),
        test_each_scanner_feature_is_what_the_glossary_says,
    ),
    "finnhub": _pins(
        (
            "peBasicExclExtraTTM peTTM roeTTM netProfitMarginTTM "
            "currentRatioQuarterly pbQuarterly pbAnnual "
            "totalDebt/totalEquityQuarterly totalDebt/totalEquityAnnual "
            "epsGrowthTTMYoy revenueGrowthTTMYoy"
        ),
        a.test_each_finnhub_field_is_passed_through_and_read_in_order,
    ),
}


def test_every_meaning_the_glossary_states_has_a_pin():
    """DLIB-NEV-09 / DLIB-OUT-11: exactly every definition has an actual test pin."""
    assert set(PINS) == set(MEANINGS)
    for owner, pins in PINS.items():
        assert set(pins) == set(MEANINGS[owner])
        for pin in pins.values():
            assert inspect.isfunction(pin)
            assert pin.__name__.startswith("test_")
            assert getattr(inspect.getmodule(pin), pin.__name__) is pin
