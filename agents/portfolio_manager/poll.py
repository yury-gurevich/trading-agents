"""Portfolio Manager graph-poll work source (DL-08 / DL-08b).

Agent: portfolio_manager
Role: find AnalystRun nodes the PM has not evaluated yet and size+risk-check them
      straight from the graph — reading the analyst's RecommendationSet, the
      provider's MarketData (via the AnalystRun's ScanRun lineage) and same-day
      RegimeContext — with no live bus RPC, so neither the analyst nor the provider
      need be alive.
External I/O: none (reads/writes the injected GraphStore).
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from agents.portfolio_manager.graph_portfolio import portfolio_from_graph
from agents.portfolio_manager.issuer_map import IssuerMap, load_issuer_map_from_env
from agents.portfolio_manager.run import run_evaluation
from agents.portfolio_manager.settings import PortfolioManagerSettings
from contracts.analyst import RecommendationSet
from contracts.provider import REGIME_CONTEXT_LABEL, MarketData, RegimeContext
from kernel import CollectingFaultSink
from kernel.fault_graph import GraphFaultSink
from kernel.graph_pending import pending_nodes

if TYPE_CHECKING:
    from agents.portfolio_manager.portfolio import PortfolioState
    from kernel import FaultSink, GraphStore, Node

ANALYST_RUN_LABEL = "AnalystRun"
EVALUATED_EDGE = "EVALUATED_BY"
_ANALYZED_EDGE = "ANALYZED_BY"
_DERIVED_FROM = "DERIVED_FROM"


def find_pending(graph: GraphStore) -> list[Node]:
    """Return AnalystRun nodes with no downstream PMRun (unprocessed work).

    Found by key and edge alone; only the pending AnalystRuns are fetched (DL-246).
    """
    return pending_nodes(graph, ANALYST_RUN_LABEL, EVALUATED_EDGE)


def evaluate_analyst_node(
    node: Node,
    *,
    graph: GraphStore,
    settings: PortfolioManagerSettings | None = None,
    portfolio: PortfolioState | None = None,
    issuer_map: IssuerMap | None = None,
    sink: FaultSink | None = None,
) -> None:
    """Evaluate one AnalystRun node from the graph and link the PMRun back to it."""
    settings = settings or PortfolioManagerSettings()
    issuer_map = issuer_map if issuer_map is not None else load_issuer_map_from_env()
    sink = sink if sink is not None else GraphFaultSink(graph, CollectingFaultSink())
    recommendation_set = RecommendationSet.model_validate(
        node.props["recommendation_set"]
    )
    market, regime, source_run_id = _market_and_regime(graph, node)
    portfolio = portfolio or portfolio_from_graph(
        graph, settings.starting_cash, run_id=source_run_id
    )
    result = run_evaluation(
        graph,
        recommendation_set=recommendation_set,
        market=market,
        correlation_market=market,
        regime=regime,
        settings=settings,
        portfolio=portfolio,
        sink=sink,
        issuer_map=issuer_map,
    )
    # Persist the full OrderIntentSet on the PMRun so execution can pull it from the
    # graph (DL-08b) instead of receiving it as a bus payload, beside the id of the
    # RunRequest it serves: `result.run_id` is the PM's own (DL-350).
    props: dict[str, object] = {"order_intent_set": result.model_dump(mode="json")}
    if source_run_id:
        props["request_run_id"] = source_run_id
    pm_run = graph.merge_node("PMRun", result.run_id, props)
    graph.add_edge(node, pm_run, EVALUATED_EDGE)


def _market_and_regime(
    graph: GraphStore, analyst_run: Node
) -> tuple[MarketData | None, RegimeContext | None, str | None]:
    # write_analysis links (scan)-[:ANALYZED_BY]->(analyst), and write_scan links
    # (scan)-[:DERIVED_FROM]->(market), so the MarketData the analyst consumed is the
    # ANALYZED_BY ancestor's DERIVED_FROM descendant. Regime is keyed by window_end.
    scan_run = next(
        iter(graph.ancestors(analyst_run, max_depth=1, edge_types={_ANALYZED_EDGE})),
        None,
    )
    if scan_run is None:
        return None, None, None
    market_node = next(
        iter(graph.descendants(scan_run, max_depth=1, edge_types={_DERIVED_FROM})),
        None,
    )
    if market_node is None:
        return None, None, None
    market = MarketData.model_validate(market_node.props["snapshot"])
    source_run_id = str(market_node.props.get("run_id", ""))
    regime_node = graph.get_node(
        REGIME_CONTEXT_LABEL, f"regime-context:{market_node.props['run_id']}"
    )
    regime = (
        RegimeContext.model_validate(regime_node.props["snapshot"])
        if regime_node
        else None
    )
    return market, regime, source_run_id
