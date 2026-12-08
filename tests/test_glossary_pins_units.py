"""Known-series answers independently pin technical units and ranges.

Agent: tooling
Role: prove glossary unit and range statements without using glossary math.
External I/O: none.
"""

from datetime import timedelta
from math import exp

import pytest
from tests.glossary_probes import START, dated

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
from agents.deliberator.glossary_technical import TECHNICAL


def test_the_percent_point_and_range_claims_hold_on_known_series():
    """DLIB-NEV-09: independently calculated extremes, units, calendars and caps."""
    rise = [float(x) for x in range(100, 130)]
    assert i.rsi(rise, 14) == 100
    assert i.rsi(rise[::-1], 14) == 0
    assert i.sma_distance([100.0] * 9 + [110.0], 10) == pytest.approx(9 / 101 * 100)
    assert i.ema_crossover_spread([100.0] * 30, 5, 20) == 0
    assert i.bollinger_position([100.0] * 19 + [150.0], 20, 2) == 1
    assert i.bollinger_position([100.0] * 19 + [50.0], 20, 2) == 0
    assert r.williams_r(rise, rise, rise, 14) == 0
    assert r.williams_r(rise[::-1], rise[::-1], rise[::-1], 14) == -100
    assert r.stochastic(rise, rise, rise, 14, 3) == (100, 100)
    weights = [exp(-0.5 * ((n - 19) / 8) ** 2) for n in range(20)]
    smooth = sum(w * v for w, v in zip(weights, rise[-20:], strict=True)) / sum(weights)
    assert k.nadaraya_watson(rise, 8, 20) == pytest.approx(
        (rise[-1] / smooth - 1) * 100
    )
    zigzag = [100.0 + (j % 2) * 5 for j in range(30)]
    trend = r.choppiness([x + 1 for x in rise], [x - 1 for x in rise], rise, 14)
    chop = r.choppiness([x + 1 for x in zigzag], [x - 1 for x in zigzag], zigzag, 14)
    assert 0 <= trend < chop <= 100
    assert e.obv([10, 11, 10, 11, 12], [1, 1, 3, 4, 7], 2) == (9, 5.5)
    assert e.golden_cross(rise, 5, 20) is True
    rows = dated([100.0, 99.0, 98.0, 97.0], start=START + timedelta(days=4))
    dates = [b.bar_date for b in rows]
    assert k.turnaround_signal([100, 99, 98, 97], dates) is True
    assert k.turnaround_signal([100, 99, 98, 101], dates) is False
    assert (
        k.turnaround_signal(
            [100, 99, 98, 97, 96], [*dates, dates[-1] + timedelta(days=1)]
        )
        is False
    )
    assert k.turnaround_signal([100, 99], dates[:2]) is None
    assert max(p._DOUBLE_CONF_CAP, p._SHOULDER_CONF, p._TRIANGLE_CONF) <= 1
    phrases = {
        "rsi": "period, 0-100.",
        "rsi2": "period, 0-100.",
        "sma_distance_pct": "in percent points of the SMA.",
        "ema_spread_pct": "in percent points of the long EMA.",
        "bollinger_position": "band, held to 0-1.",
        "williams_r": "from -100 (at the period's low) to 0 (at its high).",
        "stochastic_k": "stochastic %K over the analyst's stochastic period, 0-100.",
        "nw_deviation_pct": "in percent points of that line.",
        "choppiness": "about 0-100; low reads as trending, high as choppy.",
        "obv": "summed from 0 over the bars the analyst read; shares.",
        "golden_cross": "else 0.",
        ("turnaround"): (
            "1 when the last bar is a Monday that closed below the latest Friday "
            "among the 4 bars before it, else 0."
        ),
        "geometric_pattern": "the confidence, 0-1, of the first chart pattern found",
    }
    for key, phrase in phrases.items():
        assert phrase in TECHNICAL[key]
