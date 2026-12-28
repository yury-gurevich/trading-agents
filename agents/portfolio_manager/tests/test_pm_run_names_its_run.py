"""Portfolio Manager run lineage tests.

Agent: portfolio_manager
Role: prove the run request id is carried from linked market data.
External I/O: none. Uses an in-memory graph.
"""

from agents.portfolio_manager.poll import evaluate_analyst_node
from agents.portfolio_manager.tests.test_pm_poll import _seed_analyst_run, _settings
from kernel import InMemoryGraphStore


def test_a_pm_run_names_the_run_its_market_data_was_ingested_for() -> None:
    """PM-OBS-01: the PMRun names the request served by its market data."""
    graph = InMemoryGraphStore()
    evaluate_analyst_node(_seed_analyst_run(graph), graph=graph, settings=_settings())

    (pm,) = graph.list_nodes("PMRun")
    (market,) = graph.list_nodes("MarketData")
    assert pm.props["request_run_id"] == market.props["run_id"]
    assert pm.props["request_run_id"] != pm.key


def test_a_pm_run_with_no_market_data_names_no_run() -> None:
    """PM-OBS-01: without market data the request id has no evidence."""
    graph = InMemoryGraphStore()
    analyst = _seed_analyst_run(graph, market=False)
    evaluate_analyst_node(analyst, graph=graph, settings=_settings())

    (pm,) = graph.list_nodes("PMRun")
    assert "request_run_id" not in pm.props
