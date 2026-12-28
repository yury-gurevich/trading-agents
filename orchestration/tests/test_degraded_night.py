"""End-to-end scheduled night tests for degraded buy holds.

Agent: orchestration
Role: prove production lineage connects the dispatcher, PM, execution and acceptance.
External I/O: local pack reads; all graph, provider, LLM and broker activity is faked.
"""

from __future__ import annotations

from datetime import UTC, date, datetime, time, timedelta
from typing import TYPE_CHECKING

import pytest

from agents.execution import deliberation_gate
from agents.execution.paper_broker import PaperBroker
from agents.provider import ProviderAgent
from agents.provider.settings import ProviderSettings
from agents.scanner.universe import FakeUniverse
from kernel import FakeLLMClient, InMemoryGraphStore, InProcessBus
from orchestration.batch_trace import walk_chain
from orchestration.local_pipeline import cascade_once
from orchestration.packs.trading_acceptance import accept_run
from orchestration.packs.trading_observatory import observe_run
from orchestration.resume import resume_run
from orchestration.scheduled_dispatch_human import dispatch_with_human_answer
from orchestration.tests.helpers import source
from orchestration.tests.scheduled_dispatch_human_helpers import FakeTelegram, preflight

if TYPE_CHECKING:
    from orchestration.observatory import StageView

_CHAT = "operator"
_DEBATE = "deliberator-manager"
_TICKERS = ("AAPL", "MSFT")


class _EveryDay:
    def is_trading_session(self, _day: date) -> bool:
        return True

    def window_end(self) -> date:
        return datetime.now(tz=UTC).date()


def _night(
    failed: str = "", *, debate: bool = True
) -> tuple[InMemoryGraphStore, str, FakeTelegram]:
    graph, telegram = InMemoryGraphStore(), FakeTelegram()
    as_of = datetime.now(tz=UTC).date()
    now = datetime.combine(as_of, time(22, 30), tzinfo=UTC)
    failures = (
        (f"unrecoverable:{failed}:openai:unrecoverable:http_429",) if failed else ()
    )
    preflight(
        graph,
        passed=not failures,
        checked_at=now - timedelta(minutes=5),
        failures=failures,
    )
    placement = dispatch_with_human_answer(
        graph,
        as_of=as_of,
        now=now,
        telegram=telegram,
        calendar=_EveryDay(),
        universe_source=FakeUniverse({"sp500": _TICKERS}),
    )
    assert placement.action == "placed"
    provider = ProviderAgent(
        InProcessBus(),
        graph=graph,
        source=source(),
        settings=ProviderSettings(max_staleness_days=7),
    )
    llm = (
        FakeLLMClient(
            {"DECISION UNDER TEST": '{"ruling": "uphold", "rationale": "ok"}'}
        )
        if debate
        else None
    )
    cascade_once(
        graph, provider_agent=provider, broker=PaperBroker(), deliberation_llm=llm
    )
    return graph, placement.run_id, telegram


def _buys(graph: InMemoryGraphStore) -> list[str]:
    return sorted(
        str(fill.props["ticker"])
        for fill in graph.list_nodes("Fill")
        if fill.props.get("side") == "buy"
    )


def _stage(graph: InMemoryGraphStore, run_id: str, name: str) -> StageView:
    return next(stage for stage in observe_run(graph, run_id) if stage.name == name)


def test_a_normal_night_buys_in_this_fixture() -> None:
    """EXEC-NEV-07: the control has buys the held runs would otherwise send."""
    graph, run_id, telegram = _night()

    assert (
        walk_chain(graph, run_id)["ExecutionRun"].props["deliberation_status"]
        == "applied"
    )
    assert _buys(graph) == list(_TICKERS)
    assert telegram.degraded_sent == []
    assert "buys_while_held" not in _stage(graph, run_id, "execution").observed


@pytest.mark.parametrize("debate", [True, False], ids=["arrived", "missing"])
def test_a_night_whose_debate_cannot_run_sends_no_buy(debate: bool) -> None:
    """EXEC-NEV-07 / DSP-OUT-04 / DSP-OUT-05: held buys stay off the broker."""
    graph, run_id, telegram = _night(_DEBATE, debate=debate)

    (notice,) = telegram.degraded_sent
    assert notice["buys_held"] is True
    assert (
        walk_chain(graph, run_id)["ExecutionRun"].props["deliberation_status"]
        == "held_degraded"
    )
    assert _buys(graph) == []
    assert _stage(graph, run_id, "execution").observed["buys_while_held"] == 0
    assert all(
        breach.key != "buys_while_held" for breach in accept_run(graph, run_id).breaches
    )


def test_a_night_without_the_operator_app_buys_after_its_debate() -> None:
    """EXEC-NEV-07 / DSP-OUT-04 / DSP-OUT-05: chat alone leaves debated buys free."""
    graph, run_id, telegram = _night(_CHAT)
    chain = walk_chain(graph, run_id)

    assert chain["RunRequest"].props["run_posture"] == "degraded"
    (notice,) = telegram.degraded_sent
    assert notice["buys_held"] is False
    assert chain["ExecutionRun"].props["deliberation_status"] == "applied"
    assert _buys(graph) == list(_TICKERS)


def test_a_missing_debate_is_a_skip_only_when_the_buys_were_held() -> None:
    """DSP-OUT-06: a free run missing its debate has not reached that stage."""
    held, held_id, _ = _night(_DEBATE, debate=False)
    free, free_id, _ = _night(_CHAT, debate=False)

    intentional = _stage(held, held_id, "deliberation")
    assert intentional.reached
    assert "skipped - degraded run" in intentional.outputs
    assert not _stage(free, free_id, "deliberation").reached


def test_acceptance_fails_a_held_night_that_sent_a_buy() -> None:
    """DSP-OUT-06 / EXEC-NEV-07: a held buy reaching the broker fails acceptance."""
    graph, run_id, _ = _night(_DEBATE)
    pm = walk_chain(graph, run_id)["PMRun"]
    graph.merge_node(
        "Fill",
        f"{pm.key}:AAPL:buy",
        {"ticker": "AAPL", "side": "buy", "status": "filled"},
    )

    result = accept_run(graph, run_id)

    assert _stage(graph, run_id, "execution").observed["buys_while_held"] == 1
    assert any(breach.key == "buys_while_held" for breach in result.breaches)
    assert result.verdict == "FAIL"


def test_a_resumed_run_is_judged_on_its_own_request() -> None:
    """EXEC-NEV-07: the resumed PMRun uses its child's request for the hold."""
    graph, run_id, _ = _night(_DEBATE)
    result = resume_run(graph, source_run_id=run_id, resume_from="execution")
    original = walk_chain(graph, run_id)["PMRun"]
    clone = walk_chain(graph, result.child_run_id)["PMRun"]

    assert clone.props["request_run_id"] == result.child_run_id
    assert deliberation_gate.buys_are_held(graph, original) is True
    assert deliberation_gate.buys_are_held(graph, clone) is False
