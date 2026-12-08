"""Glossary technical statements pinned to the analyst's own computations.

Agent: tooling
Role: prove every band, raw input, hidden input and technical unit.
External I/O: none.
"""

import pytest
from tests.glossary_probes import first_match, probes, technical_metrics

from agents.analyst.domain import (
    indicators as i,
)
from agents.analyst.domain import (
    indicators_event as e,
)
from agents.analyst.domain import (
    indicators_kernel as k,
)
from agents.analyst.domain import (
    indicators_pattern as p,
)
from agents.analyst.domain import (
    indicators_range as r,
)
from agents.analyst.domain import (
    technical_rules as t,
)
from agents.analyst.domain import (
    technical_rules_event as te,
)
from agents.analyst.domain import (
    technical_rules_pattern as tp,
)
from agents.analyst.domain import (
    technical_rules_range as tr,
)
from agents.analyst.domain.relative_strength import score_relative_strength
from agents.analyst.settings import AnalystSettings
from agents.deliberator.glossary_bands import SINGLE_INPUT_BANDS
from agents.deliberator.glossary_technical import TECHNICAL

SCORERS = {
    "atr_pct_score": tr.score_atr,
    "bollinger_position_score": t.score_bollinger,
    "choppiness_score": tr.score_choppiness,
    "ema_spread_pct_score": t.score_ema_crossover,
    "nw_deviation_pct_score": tp.score_kernel,
    "rs_score": score_relative_strength,
    "rsi_score": t.score_rsi,
    "rsi2_score": te.score_rsi2,
    "sma_distance_pct_score": t.score_sma_distance,
    "williams_r_score": tr.score_williams,
}


@pytest.mark.parametrize("key", sorted(SINGLE_INPUT_BANDS))
def test_every_stated_band_is_the_analysts_score(key):
    """DLIB-NEV-09 / DLIB-OUT-11: every cut and its two neighbours match the scorer."""
    raw, bands, default, _ = SINGLE_INPUT_BANDS[key]
    assert set(SINGLE_INPUT_BANDS) == set(SCORERS)
    for value in probes(bands):
        assert SCORERS[key](value) == first_match(bands, default, value), (key, value)
    assert TECHNICAL[key].startswith("0-100 sub-score: ")
    assert f" if {raw} " in TECHNICAL[key]


def test_each_band_scores_the_raw_key_it_names():
    """DLIB-NEV-09: score_technical stores the stated raw input and its score."""
    _, metrics = technical_metrics()
    for key, (raw, _, _, _) in SINGLE_INPUT_BANDS.items():
        if key != "rs_score":
            assert metrics[key] == SCORERS[key](metrics[raw])


def test_the_scores_that_read_a_value_not_shown():
    """DLIB-NEV-09: hidden-input cases and every other score's stated rule."""
    for a, b, expected in (
        (10, 10, 80),
        (10, 30, 65),
        (90, 90, 20),
        (90, 70, 35),
        (50, 50, 50),
    ):
        assert tr.score_stochastic(a, b) == expected
    for a, b, expected in (
        (1, 1, 75),
        (-1, 1, 60),
        (-1, -1, 25),
        (1, -1, 45),
        (0, 0, 45),
    ):
        assert t.score_macd(a, b) == expected
    for a, b, expected in ((2, 1, 70), (1, 1, 35), (0, 1, 35)):
        assert te.score_obv(a, b) == expected
    assert [te.score_golden_cross(v) for v in (True, False)] == [75, 25]
    assert [tp.score_turnaround(v) for v in (True, False)] == [75, 50]
    bullish = {"double_bottom", "inverse_head_and_shoulders", "ascending_triangle"}
    assert bullish == tp._BULLISH_PATTERNS
    assert all(tp.score_pattern(name, 0.5) == 65 for name in bullish)
    assert tp.score_pattern("double_top", 0.5) == 35
    expected = {
        ("stochastic_k_score"): (
            "0-100 sub-score: 80 if %K and %D are both below 20; else 65 if %K < "
            "20; else 20 if both are above 80; else 35 if %K > 80; else 50. %D "
            "is not in this packet; contrarian: oversold scores higher."
        ),
        ("macd_histogram_score"): (
            "0-100 sub-score: 75 if the MACD line and macd_histogram are both "
            "above 0; else 60 if macd_histogram > 0; else 25 if both are below "
            "0; else 45. The MACD line itself is not in this packet."
        ),
        ("obv_score"): (
            "0-100 sub-score: 70 if obv is above its signal line (the mean of "
            "its last values over the analyst's OBV signal period); else 35. The "
            "signal line is not in this packet."
        ),
        "golden_cross_score": "0-100 sub-score: 75 if golden_cross is 1; else 25.",
        "turnaround_score": "0-100 sub-score: 75 if turnaround is 1; else 50.",
        ("geometric_pattern_score"): (
            "0-100 sub-score: 50 + 30 x geometric_pattern for a bullish pattern "
            "(double bottom, inverse head and shoulders, ascending triangle), 50 "
            "- 30 x geometric_pattern for any other pattern."
        ),
    }
    for key, sentence in expected.items():
        assert TECHNICAL[key] == sentence


def test_each_raw_value_is_the_named_indicator_in_its_stated_unit():
    """DLIB-NEV-09: all raw technical metrics use the stated function and scale."""
    rows, metrics = technical_metrics()
    s = AnalystSettings()
    closes, highs, lows, volumes = (
        [getattr(b, attr) for b in rows] for attr in ("close", "high", "low", "volume")
    )
    macd = i.macd(closes, s.macd_fast, s.macd_slow, s.macd_signal)
    stoch = r.stochastic(highs, lows, closes, s.stoch_k_period, s.stoch_d_period)
    obv = e.obv(closes, volumes, s.obv_signal_period)
    pattern = p.geometric_patterns(
        closes, highs, lows, s.pattern_lookback, s.pattern_min_swing_pct
    )
    assert macd is not None
    assert stoch is not None
    assert obv is not None
    assert pattern is not None
    raw = {
        "atr_pct": r.atr(highs, lows, closes, s.atr_period) / closes[-1] * 100,
        "rsi": i.rsi(closes, s.rsi_period),
        "rsi2": i.rsi(closes, s.rsi2_period),
        "bollinger_position": i.bollinger_position(
            closes, s.bollinger_window, s.bollinger_sigma
        ),
        "sma_distance_pct": i.sma_distance(closes, s.sma_long_period),
        "ema_spread_pct": i.ema_crossover_spread(
            closes, s.ema_short_period, s.ema_long_period
        ),
        "macd_histogram": macd[0] - macd[1],
        "stochastic_k": stoch[0],
        "williams_r": r.williams_r(highs, lows, closes, s.williams_period),
        "choppiness": r.choppiness(highs, lows, closes, s.choppiness_period),
        "obv": obv[0],
        "golden_cross": float(
            e.golden_cross(closes, s.golden_cross_short_period, s.sma_long_period)
        ),
        "nw_deviation_pct": k.nadaraya_watson(closes, s.nw_bandwidth, s.nw_lookback),
        "turnaround": float(k.turnaround_signal(closes, [b.bar_date for b in rows])),
    }
    raw["geometric_pattern"] = pattern[1]
    assert len(raw) == 15
    for key, value in raw.items():
        assert metrics[key] == pytest.approx(value), key
    assert TECHNICAL["atr_pct"] == (
        "average true range over the analyst's ATR period, in percent points of "
        "the last close (3.5 means 3.5 %)."
    )
    assert TECHNICAL["macd_histogram"] == (
        "the MACD line minus its signal line, in usd per share (price units, "
        "not percent)."
    )
