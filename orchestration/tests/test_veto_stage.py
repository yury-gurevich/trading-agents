"""Deliberation challenger-veto stage tests (DL-31 Part B).

Agent: orchestration
Role: prove the opt-in veto runs between PM and execution, that an overturn verdict
      SUBTRACTS an order (execution honours it, EXEC-NEV-01) while the judge can never
      add one, that it is fail-open on an LLM outage, and that omitting the LLM leaves
      the deterministic cascade unchanged.
External I/O: none.
"""

from __future__ import annotations

from agents.execution.paper_broker import PaperBroker
from agents.execution.settings import ExecutionSettings
from agents.provider import ProviderAgent
from agents.provider.settings import ProviderSettings
from kernel import FakeLLMClient, InMemoryGraphStore, InProcessBus
from orchestration import veto
from orchestration.local_pipeline import cascade_once
from orchestration.start import place_run_request
from orchestration.tests.helpers import node_count, source

_OVERTURN = '{"ruling": "overturn", "rationale": "too concentrated"}'
_UPHOLD = '{"ruling": "uphold", "rationale": "clears the guardrails"}'


class _RaisingLLM:
    """An LLM that always errors — to prove the veto fails OPEN (never blocks)."""

    def complete(
        self, *, system: str, user: str, tool_schema: dict[str, object]
    ) -> str:
        raise RuntimeError("LLM unavailable")


class _RecordingLLM:
    """Capture the exact prompt context the veto sends to the debate."""

    def __init__(self) -> None:
        self.users: list[tuple[str, str]] = []

    def complete(
        self, *, system: str, user: str, tool_schema: dict[str, object]
    ) -> str:
        del tool_schema
        role = (
            "judge"
            if "JUDGE" in system
            else "challenger"
            if "CHALLENGER" in system
            else "defender"
        )
        self.users.append((role, user))
        if "JUDGE" in system:
            return _UPHOLD
        return "context recorded"


def _provider(graph: InMemoryGraphStore) -> ProviderAgent:
    return ProviderAgent(
        InProcessBus(),
        graph=graph,
        source=source(),
        settings=ProviderSettings(max_staleness_days=7),
    )


def _run(
    graph: InMemoryGraphStore, llm: object | None, judge_llm: object | None = None
) -> None:
    place_run_request(graph, run_id="veto", tickers=("AAPL", "MSFT"))
    cascade_once(
        graph,
        provider_agent=_provider(graph),
        broker=PaperBroker(),
        deliberation_llm=llm,  # type: ignore[arg-type]
        deliberation_judge_llm=judge_llm,  # type: ignore[arg-type]
        execution_settings=ExecutionSettings(deliberation_posture="advisory"),
    )


def _submitted(graph: InMemoryGraphStore) -> int:
    return sum(int(n.props["submitted"]) for n in graph.list_nodes("ExecutionRun"))


def test_uphold_all_submits_normally_and_records_no_vetoes() -> None:
    """A clean review vetoes nothing — the baseline trade count flows through."""
    graph = InMemoryGraphStore()
    _run(graph, FakeLLMClient({"review": _UPHOLD}))
    (delib,) = graph.list_nodes("DeliberationRun")
    assert not delib.props["vetoed_tickers"]
    assert delib.props["failed_open_count"] == 0
    assert delib.props["failed_open_tickers"] == ()
    assert delib.props["real_debate_count"] >= 1
    assert _submitted(graph) >= 1  # orders still executed


def test_overturn_subtracts_every_order_execution_honours_it() -> None:
    """FORE-NEV-02 analogue / EXEC-NEV-01: overturn drops the order; the
    judge only subtracts — nothing is submitted that the PM did not approve."""
    graph = InMemoryGraphStore()
    _run(graph, FakeLLMClient({"review": _OVERTURN}))
    (delib,) = graph.list_nodes("DeliberationRun")
    assert delib.props["vetoed_tickers"]  # at least one order was vetoed
    assert _submitted(graph) == 0  # execution honoured the veto
    # the full debate transcript is persisted per order (the auditable "why")
    record = next(iter(dict(delib.props["debates"]).values()))
    assert record["verdict"] == "overturn"
    assert record["turns"]


def test_dedicated_judge_llm_controls_veto_ruling() -> None:
    """S109: debate Judge is threaded separately from the arguing LLM."""
    graph = InMemoryGraphStore()
    _run(
        graph,
        FakeLLMClient({"review": _UPHOLD}),
        FakeLLMClient({"review": _OVERTURN}),
    )
    (delib,) = graph.list_nodes("DeliberationRun")
    assert delib.props["vetoed_tickers"]
    assert _submitted(graph) == 0


def test_veto_prompt_includes_upstream_analysis_context() -> None:
    """The debate sees the graph evidence, not only the PM order shell."""
    graph = InMemoryGraphStore()
    llm = _RecordingLLM()
    _run(graph, llm)

    prompt = "\n".join(user for _, user in llm.users)

    assert "PM order: action=buy; ticker=AAPL" in prompt
    assert "Analyst recommendation for AAPL" in prompt
    assert "confidence_score=0.600" in prompt
    assert "Scanner filter trace:" in prompt
    assert "Scanner candidate for AAPL" in prompt
    assert "Market data quality:" in prompt
    assert "Latest OHLCV for AAPL:" in prompt
    assert "close_usd=106" in prompt
    assert "base_min_confidence_score=" in prompt
    assert "PM gate outcome: name=sizing" in prompt
    assert "PM disclosed figure, not a gate: name=reward_risk" in prompt
    assert "confidence_floor gate: enforced_by=analyst" in prompt
    assert "stop_target_regime basis:" in prompt
    assert "PASSED" in prompt


def test_veto_context_renders_quant_signals_to_all_three_roles() -> None:
    """DLIB-OUT-11: analyst metrics and their meanings reach all three roles."""
    graph = InMemoryGraphStore()
    llm = _RecordingLLM()
    _run(graph, llm)

    by_role = dict(llm.users)

    assert set(by_role) == {"defender", "challenger", "judge"}
    for role in ("defender", "challenger", "judge"):
        context = by_role[role]
        assert "quant_metrics=analyst-owned{" in context
        assert "analyst.composite_score: the analyst's blend" in context
        assert "composite_score=0.5" in context
        assert "history_bars=11" in context
        assert "confidence_score=0.6" in context


def test_veto_is_fail_open_on_llm_outage() -> None:
    """An LLM error upholds (never blocks trading) — the trade still flows."""
    graph = InMemoryGraphStore()
    _run(graph, _RaisingLLM())
    (delib,) = graph.list_nodes("DeliberationRun")
    assert not delib.props["vetoed_tickers"]
    assert delib.props["failed_open_count"] >= 1
    assert delib.props["failed_open_tickers"]
    assert delib.props["real_debate_count"] == 0
    assert _submitted(graph) >= 1


def test_no_llm_means_no_veto_stage() -> None:
    """No LLM under advisory leaves the cascade unchanged - no DeliberationRun."""
    graph = InMemoryGraphStore()
    _run(graph, None)
    assert node_count(graph, "DeliberationRun") == 0
    assert _submitted(graph) >= 1


def test_find_pending_gates_on_the_deliberation_marker() -> None:
    graph = InMemoryGraphStore()
    graph.merge_node("PMRun", "legacy", {})
    pm_run = graph.merge_node("PMRun", "pm-1", {"order_intent_set": {"run_id": "pm-1"}})
    assert [n.key for n in veto.find_pending(graph)] == ["pm-1"]
    marker = graph.merge_node(veto.DELIBERATION_RUN_LABEL, "pm-1", {})
    graph.add_edge(pm_run, marker, veto.DELIBERATED_EDGE)
    assert veto.find_pending(graph) == []
