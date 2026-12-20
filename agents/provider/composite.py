"""Composite DataSource routing OHLCV, regime, fundamentals/news, and sentiment.

Agent: provider
Role: combine a price source (Alpaca), a regime source (FMP ^VIX),
a fundamentals/news source (Finnhub), and a sentiment source (Alpha Vantage).
External I/O: none directly (delegates to the wrapped sources).
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from contracts.feed_notes import consume_degraded_feed_notes

if TYPE_CHECKING:
    from datetime import date

    from agents.provider.settings import ProviderSettings
    from agents.provider.sources import DataSource, RegimeInputs, RegimeSource
    from contracts.common import Window
    from contracts.provider import OHLCVBar


class CompositeDataSource:
    """Route each provider call to its owned source adapter."""

    def __init__(
        self,
        price_source: DataSource,
        fundamentals_source: DataSource,
        sentiment_source: DataSource,
        regime_source: RegimeSource | None = None,
    ) -> None:
        """Wrap price, regime, fundamentals/news, and sentiment sources."""
        self._price_source = price_source
        self._fundamentals_source = fundamentals_source
        self._sentiment_source = sentiment_source
        self._regime_source = regime_source or price_source

    def fetch_ohlcv(
        self, tickers: tuple[str, ...], window: Window
    ) -> tuple[OHLCVBar, ...]:
        """Delegate OHLCV fetches to the price source."""
        return self._price_source.fetch_ohlcv(tickers, window)

    def fetch_regime_inputs(self, as_of: date) -> RegimeInputs:
        """Delegate regime-input fetches to the regime source."""
        return self._regime_source.fetch_regime_inputs(as_of)

    def fetch_fundamentals(
        self, tickers: tuple[str, ...], window: Window
    ) -> dict[str, dict[str, float]]:
        """Delegate fundamentals fetches to the fundamentals source."""
        return self._fundamentals_source.fetch_fundamentals(tickers, window)

    def fetch_news(
        self, tickers: tuple[str, ...], window: Window
    ) -> dict[str, tuple[str, ...]]:
        """Delegate news fetches to the fundamentals (Finnhub) source."""
        return self._fundamentals_source.fetch_news(tickers, window)

    def fetch_sentiment(self, tickers: tuple[str, ...]) -> dict[str, float]:
        """Delegate vendor-sentiment fetches to the sentiment (Alpha Vantage) source."""
        return self._sentiment_source.fetch_sentiment(tickers)

    def fetch_sectors(self, tickers: tuple[str, ...]) -> dict[str, str]:
        """Delegate sector fetches to the fundamentals (Finnhub) source."""
        return self._fundamentals_source.fetch_sectors(tickers)

    def fetch_earnings(
        self, tickers: tuple[str, ...], window: Window
    ) -> dict[str, date]:
        """Delegate earnings fetches to the fundamentals (Finnhub) source."""
        return self._fundamentals_source.fetch_earnings(tickers, window)

    def consume_degraded_feed_notes(self) -> tuple[str, ...]:
        """Drain source-owned feed notes from wrapped sources."""
        notes = (
            *consume_degraded_feed_notes(self._price_source),
            *consume_degraded_feed_notes(self._fundamentals_source),
            *consume_degraded_feed_notes(self._sentiment_source),
        )
        if self._regime_source is self._price_source:
            return notes
        return (*notes, *consume_degraded_feed_notes(self._regime_source))


def market_source_from_settings(settings: ProviderSettings) -> CompositeDataSource:
    """Compose live feeds: Alpaca OHLCV + FMP ^VIX + Finnhub + AV sentiment."""
    from agents.provider.alpaca_data import AlpacaDataSource
    from agents.provider.av_sentiment import AlphaVantageSentimentSource
    from agents.provider.fmp_vix import FMPVixSource
    from agents.provider.fundamentals import FinnhubDataSource
    from agents.provider.fundamentals_dating import FigureAgeLimits

    return CompositeDataSource(
        price_source=AlpacaDataSource(
            api_key=settings.alpaca_api_key,
            api_secret=settings.alpaca_api_secret,
            base_url=settings.alpaca_data_base_url,
            feed=settings.alpaca_data_feed,
            timeout=settings.alpaca_data_timeout,
        ),
        fundamentals_source=FinnhubDataSource(
            api_key=settings.finnhub_api_key,
            base_url=settings.finnhub_base_url,
            timeout=settings.finnhub_timeout,
            news_lookback_days=settings.finnhub_news_lookback_days,
            max_news_per_ticker=settings.max_news_per_ticker,
            earnings_lookahead_days=settings.finnhub_earnings_lookahead_days,
            request_budget_per_minute=settings.finnhub_request_budget_per_minute,
            degraded_note_ticker_cap=settings.finnhub_degraded_note_ticker_cap,
            figure_ages=FigureAgeLimits(
                quarterly=settings.max_quarterly_figure_age_days,
                annual=settings.max_annual_figure_age_days,
            ),
        ),
        sentiment_source=AlphaVantageSentimentSource(
            api_key=settings.alphavantage_api_key,
            base_url=settings.alphavantage_base_url,
            timeout=settings.alphavantage_timeout,
        ),
        regime_source=FMPVixSource(
            api_key=settings.fmp_api_key,
            base_url=settings.fmp_base_url,
            timeout=settings.fmp_timeout,
        ),
    )
