"""Prove Finnhub withheld-figure notes through the provider.

Agent: provider
Role: exercise bounded notes, fetch dates, chunk merges, and configured age limits.
External I/O: reads the committed Finnhub response fixture; all feeds are substituted.
"""

from __future__ import annotations

import json
from datetime import date
from pathlib import Path
from typing import TypedDict, cast

import pytest

from agents.provider import ProviderAgent
from agents.provider.composite import CompositeDataSource, market_source_from_settings
from agents.provider.fundamentals import FinnhubDataSource
from agents.provider.ingest_chunked import _merge_parts
from agents.provider.settings import ProviderSettings
from agents.provider.sources import FakeDataSource
from contracts.common import Window
from contracts.feed_notes import is_degraded_feed_note
from contracts.provider import DataRequest, MarketData, OHLCVBar
from kernel import InMemoryGraphStore, InProcessBus

_FIXTURE = (
    Path(__file__).resolve().parents[3]
    / "tests/fixtures/finnhub_metric_2026_12_20.json"
)
_WINDOW = Window(start=date(2026, 12, 16), end=date(2026, 12, 18))
_TICKERS = ("AAPL", "AFL", "PM")
_WITHHELD_NOTE = "fundamentals_withheld:2:AFL,PM:no_recent_period"


class _Answer(TypedDict):
    metric: dict[str, float]
    series: object


@pytest.fixture(scope="module")
def answers() -> dict[str, _Answer]:
    return cast("dict[str, _Answer]", json.loads(_FIXTURE.read_text(encoding="utf-8")))


@pytest.fixture
def source(
    monkeypatch: pytest.MonkeyPatch, answers: dict[str, _Answer]
) -> FinnhubDataSource:
    finnhub = FinnhubDataSource(
        api_key="",
        base_url="https://example.invalid",
        timeout=1,
        request_budget_per_minute=0,
        degraded_note_ticker_cap=2,
    )

    def download(ticker: str) -> str:
        if ticker == "BAD":
            raise RuntimeError("fixture download failed")
        if ticker == "OLD":
            return '{"metric": {"roeTTM": 9.0}}'
        return json.dumps(answers[ticker])

    monkeypatch.setattr(finnhub, "_download", download)
    return finnhub


@pytest.fixture
def provider(source: FinnhubDataSource) -> ProviderAgent:
    prices = FakeDataSource(
        bars=tuple(
            OHLCVBar(
                ticker=ticker,
                bar_date=_WINDOW.end,
                open=100.0,
                high=102.0,
                low=99.0,
                close=101.0,
                volume=1000,
            )
            for ticker in _TICKERS
        )
    )
    return ProviderAgent(
        InProcessBus(),
        graph=InMemoryGraphStore(),
        source=CompositeDataSource(prices, source, prices),
    )


def _request(provider: ProviderAgent, tickers: tuple[str, ...]) -> MarketData:
    return provider._get_market_data(
        DataRequest(tickers=tickers, window=_WINDOW, fields=("ohlcv", "fundamentals"))
    )


def test_the_withheld_tickers_are_named_once_and_bounded(
    source: FinnhubDataSource,
) -> None:
    """PROV-OUT-10: one capped note counts all affected tickers once."""
    tickers = ("AAPL", "AFL", "JPM", "PM")
    assert source.fetch_fundamentals(tickers, _WINDOW).keys() == set(tickers)
    assert source.consume_degraded_feed_notes() == (
        "fundamentals_withheld:3:AFL,JPM:no_recent_period",
    )
    assert source.consume_degraded_feed_notes() == ()


def test_a_ticker_left_with_no_figure_is_named(source: FinnhubDataSource) -> None:
    """PROV-OUT-10 / PROV-FAIL-02: attribute the omission and the failed fetch."""
    assert source.fetch_fundamentals(("OLD", "BAD"), _WINDOW) == {}
    assert source.consume_degraded_feed_notes() == (
        "fundamentals_degraded:1:BAD:RuntimeError",
        "fundamentals_withheld:1:OLD:no_recent_period",
    )


def test_the_windows_end_is_the_as_of(source: FinnhubDataSource) -> None:
    """PROV-OUT-10: the same PM answer ages out by the later window's end."""
    early = Window(start=date(2012, 6, 1), end=date(2012, 6, 30))
    late = Window(start=early.end, end=date(2013, 6, 30))
    assert source.fetch_fundamentals(("PM",), early)["PM"]["pbQuarterly"] > 1368
    assert source.consume_degraded_feed_notes() == ()
    assert "pbQuarterly" not in source.fetch_fundamentals(("PM",), late)["PM"]
    assert source.consume_degraded_feed_notes() == (
        "fundamentals_withheld:1:PM:no_recent_period",
    )


def test_recent_answers_leave_no_note(source: FinnhubDataSource) -> None:
    """PROV-OUT-10: a recent answer produces no withheld note."""
    assert source.fetch_fundamentals(("AAPL",), _WINDOW)["AAPL"]
    assert source.consume_degraded_feed_notes() == ()


def test_the_response_carries_the_note_and_is_not_degraded(
    provider: ProviderAgent, answers: dict[str, _Answer]
) -> None:
    """PROV-OUT-10 / PROV-STA-04: quality names stale omissions without fallback."""
    response = _request(provider, _TICKERS)
    assert response.quality.notes == (_WITHHELD_NOTE,)
    assert response.quality.used_fallback is False
    assert not is_degraded_feed_note(response.quality.notes[0])
    assert "pbQuarterly" not in response.fundamentals["PM"]
    assert response.fundamentals["PM"]["peTTM"] == answers["PM"]["metric"]["peTTM"]


def test_the_chunked_ingest_keeps_the_note(provider: ProviderAgent) -> None:
    """PROV-OUT-10: merging a clean part and a withheld part keeps the note."""
    parts = (_request(provider, ("AAPL",)), _request(provider, ("AFL", "PM")))
    merged = _merge_parts(provider, parts, _TICKERS, _WINDOW)
    assert merged.quality.notes == (_WITHHELD_NOTE,)


def test_the_settings_set_the_limits() -> None:
    """PROV-OUT-10: configured ages reach Finnhub and defaults agree."""
    from agents.provider.fundamentals_dating import FigureAgeLimits

    settings = ProviderSettings(
        max_quarterly_figure_age_days=200, max_annual_figure_age_days=500
    )
    source = cast(
        "FinnhubDataSource", market_source_from_settings(settings)._fundamentals_source
    )
    assert source._figure_ages == FigureAgeLimits(quarterly=200, annual=500)

    defaults = ProviderSettings()
    assert defaults.max_quarterly_figure_age_days == FigureAgeLimits().quarterly == 270
    assert defaults.max_annual_figure_age_days == FigureAgeLimits().annual == 550
