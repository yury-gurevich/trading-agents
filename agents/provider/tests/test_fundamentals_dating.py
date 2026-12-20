"""Date vendor fundamentals using recorded Finnhub answers.

Agent: provider
Role: prove figure freshness, value preservation, and undated handling.
External I/O: reads the committed Finnhub response fixture.
"""

from __future__ import annotations

import json
from datetime import date, timedelta
from pathlib import Path
from typing import TypedDict, cast

import pytest

from agents.provider.fundamentals_dating import (
    _HISTORY,
    _SERVED_UNDATED,
    FigureAgeLimits,
    RecentFigures,
)
from agents.provider.fundamentals_parse import _FUNDAMENTAL_KEYS, _parse_metrics

_AS_OF = date(2026, 12, 20)
_FIXTURE = Path(__file__).parents[3] / "tests/fixtures/finnhub_metric_2026_12_20.json"
_BOOK_FIGURES = {
    "roeTTM",
    "pbQuarterly",
    "pbAnnual",
    "totalDebt/totalEquityQuarterly",
    "totalDebt/totalEquityAnnual",
}
_UNDATED = {"peBasicExclExtraTTM", "peTTM", "netProfitMarginTTM", "epsGrowthTTMYoy"}


class _Answer(TypedDict):
    metric: dict[str, float]
    series: dict[str, dict[str, list[dict[str, str | float]]]]


_Answers = dict[str, _Answer]


@pytest.fixture(scope="module")
def answers() -> _Answers:
    return cast("_Answers", json.loads(_FIXTURE.read_text(encoding="utf-8")))


def _withheld(ticker: str, answer: _Answer, as_of: date = _AS_OF) -> set[str]:
    served = RecentFigures(as_of, FigureAgeLimits()).read(ticker, json.dumps(answer))
    return answer["metric"].keys() - served.keys()


def test_a_negative_equity_companys_last_positive_figures_are_withheld(
    answers: _Answers,
) -> None:
    """PROV-OUT-10: PM's last positive-equity figures are stale."""
    assert answers["PM"]["metric"]["pbQuarterly"] > 1368
    assert _withheld("PM", answers["PM"]) == _BOOK_FIGURES


def test_an_insurers_2008_current_ratio_is_withheld(answers: _Answers) -> None:
    """PROV-OUT-10: AFL's 2008 current ratio is withheld."""
    assert _withheld("AFL", answers["AFL"]) == {"currentRatioQuarterly"}


def test_a_banks_undated_revenue_growth_is_withheld(answers: _Answers) -> None:
    """PROV-OUT-10: JPM's unsupported revenue growth is withheld."""
    assert answers["JPM"]["metric"]["revenueGrowthTTMYoy"] > 108
    assert _withheld("JPM", answers["JPM"]) == {"revenueGrowthTTMYoy"}


def test_figures_of_a_statement_that_stopped_in_2012_are_withheld(
    answers: _Answers,
) -> None:
    """PROV-OUT-10: OKE's old statement history dates both withheld figures."""
    withheld = _withheld("OKE", answers["OKE"])
    assert withheld == {"netProfitMarginTTM", "revenueGrowthTTMYoy"}


def test_an_annual_ratio_does_not_stand_in_for_a_withheld_quarter(
    answers: _Answers,
) -> None:
    """PROV-OUT-10: VRSK's recent-enough annual ratio needs a recent quarter."""
    answer = answers["VRSK"]
    periods = answer["series"]["annual"]["pb"]
    newest = max(date.fromisoformat(str(point["period"])) for point in periods)
    assert 270 < (_AS_OF - newest).days <= 550
    assert _withheld("VRSK", answer) == _BOOK_FIGURES


def test_an_old_annual_ratio_is_withheld_beside_a_recent_quarter(
    answers: _Answers,
) -> None:
    """PROV-OUT-10: recent quarters cannot make CRH's old annual ratios eligible."""
    withheld = _withheld("CRH", answers["CRH"])
    assert withheld == {"pbAnnual", "totalDebt/totalEquityAnnual"}


def test_recent_figures_are_served_unchanged(answers: _Answers) -> None:
    """PROV-OUT-10 / PROV-NEV-07: return all eleven AAPL vendor numbers as parsed."""
    raw = json.dumps(answers["AAPL"])
    served = RecentFigures(_AS_OF, FigureAgeLimits()).read("AAPL", raw)
    assert len(served) == 11
    assert served == _parse_metrics(raw)


def test_the_as_of_dates_a_figure_not_the_clock(answers: _Answers) -> None:
    """PROV-OUT-10: PM's book figures qualify for the earlier as-of."""
    assert _withheld("PM", answers["PM"], date(2012, 6, 30)) == set()


@pytest.mark.parametrize(
    ("key", "history", "annual"),
    [
        ("peBasicExclExtraTTM", "peTTM", False),
        ("peTTM", "peTTM", False),
        ("roeTTM", "roeTTM", False),
        ("netProfitMarginTTM", "netMargin", False),
        ("currentRatioQuarterly", "currentRatio", False),
        ("pbQuarterly", "pb", False),
        ("pbAnnual", "pb", True),
        ("totalDebt/totalEquityQuarterly", "totalDebtToEquity", False),
        ("totalDebt/totalEquityAnnual", "totalDebtToEquity", True),
        ("epsGrowthTTMYoy", "eps", False),
        ("revenueGrowthTTMYoy", "salesPerShare", False),
    ],
)
def test_the_limit_is_inclusive_and_the_newest_period_counts(
    key: str, history: str, annual: bool
) -> None:
    """PROV-OUT-10: the newest quarter counts and is allowed through day 270."""
    for age, expected in ((270, {key: 9.0}), (271, {})):
        latest = (_AS_OF - timedelta(days=age)).isoformat()
        quarters = [{"period": "2001-03-31", "v": 1.0}, {"period": latest, "v": 2.0}]
        series = {"quarterly": {history: quarters}}
        if annual:
            series["annual"] = {history: [{"period": _AS_OF.isoformat(), "v": 3.0}]}
        raw = json.dumps({"metric": {key: 9.0}, "series": series})
        assert RecentFigures(_AS_OF, FigureAgeLimits()).read("CASE", raw) == expected


@pytest.mark.parametrize(
    ("key", "history"),
    [("pbAnnual", "pb"), ("totalDebt/totalEquityAnnual", "totalDebtToEquity")],
)
def test_the_annual_limit_is_inclusive(key: str, history: str) -> None:
    """PROV-OUT-10: a recent quarter permits an own year through day 550."""
    for age, expected in ((550, {key: 9.0}), (551, {})):
        year = (_AS_OF - timedelta(days=age)).isoformat()
        series = {
            "quarterly": {history: [{"period": _AS_OF.isoformat(), "v": 1.0}]},
            "annual": {history: [{"period": year, "v": 2.0}]},
        }
        raw = json.dumps({"metric": {key: 9.0}, "series": series})
        assert RecentFigures(_AS_OF, FigureAgeLimits()).read("CASE", raw) == expected


@pytest.mark.parametrize(
    "shape", ["null", "list", "null-quarter", "string-history", "bad-points"]
)
def test_an_undated_figure_is_withheld_but_for_the_four_measured(
    answers: _Answers, shape: str
) -> None:
    """PROV-OUT-10 / PROV-FAIL-01: only the exceptions survive bad history."""
    names = answers["AAPL"]["series"]["quarterly"]
    bad_points = [
        "bad point",
        {"period": _AS_OF.isoformat(), "v": None},
        {"period": _AS_OF.isoformat(), "v": True},
        {"period": "not a date", "v": 1.0},
    ]
    shapes: dict[str, object] = {
        "null": None,
        "list": [],
        "null-quarter": {"quarterly": None},
        "string-history": {"quarterly": dict.fromkeys(names, "bad history")},
        "bad-points": {"quarterly": {"roeTTM": bad_points}},
    }
    metrics = answers["AAPL"]["metric"]
    raw = json.dumps({"metric": metrics, "series": shapes[shape]})
    served = RecentFigures(_AS_OF, FigureAgeLimits()).read("CASE", raw)
    assert served == {key: metrics[key] for key in _UNDATED}
    assert _SERVED_UNDATED == _UNDATED


def test_an_answer_that_is_not_an_object_serves_nothing() -> None:
    """PROV-FAIL-01: a non-object supplies neither figures nor withheld tickers."""
    reader = RecentFigures(_AS_OF, FigureAgeLimits())
    assert reader.read("CASE", "[1, 2]") == {}
    assert reader.note(2) is None


def test_every_figure_has_a_history_that_dates_it() -> None:
    """PROV-OUT-10: every parsed metric has a dating rule."""
    assert _HISTORY.keys() == set(_FUNDAMENTAL_KEYS)
