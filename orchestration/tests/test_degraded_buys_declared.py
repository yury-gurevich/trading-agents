"""Scheduled buy-hold declaration tests.

Agent: orchestration
Role: prove the dispatcher, posture pack and Telegram agree on buy holds.
External I/O: local pack reads; uses an in-memory graph and injected sender.
"""

from __future__ import annotations

from importlib import import_module
from typing import TYPE_CHECKING

import pytest

from kernel import InMemoryGraphStore
from orchestration.telegram_client import TelegramClient
from orchestration.tests.scheduled_dispatch_human_helpers import (
    FakeTelegram,
    dispatch,
    preflight,
)

if TYPE_CHECKING:
    from kernel import Node


def _failure(agent: str) -> str:
    return f"unrecoverable:{agent}:openai:unrecoverable:http_429"


def _place(agents: tuple[str, ...]) -> Node:
    graph = InMemoryGraphStore()
    preflight(graph, passed=not agents, failures=tuple(map(_failure, agents)))

    assert dispatch(graph, FakeTelegram()).action == "placed"
    (run,) = graph.list_nodes("RunRequest")
    return run


@pytest.mark.parametrize(
    ("agents", "held"),
    [
        (("operator",), False),
        (("deliberator-manager",), True),
        (("deliberator-opponent",), True),
        (("deliberator-proponent",), True),
        (("operator", "deliberator-manager"), True),
    ],
)
def test_the_run_records_whether_its_buys_are_held(
    agents: tuple[str, ...], held: bool
) -> None:
    """DSP-OUT-04: only the operator failure leaves degraded buys free."""
    run = _place(agents)

    assert run.props["run_posture"] == "degraded"
    assert run.props["buys_held"] is held


def test_a_normal_run_records_nothing_about_its_buys() -> None:
    """DSP-OUT-01 / DSP-OUT-04: normal placement omits the degraded buy field."""
    run = _place(())

    assert "buys_held" not in run.props


def test_an_agent_the_pack_does_not_free_holds_the_buys(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """DSP-OUT-04: only an explicit pack value frees buys."""
    pack = import_module("orchestration.packs.trading_run_postures")

    class Resource:
        def joinpath(self, _name: str) -> Resource:
            return self

        def read_text(self) -> str:
            return (
                '{"postures":{"degraded":{"degradable_agents":['
                '{"agent_type":"silent"},{"agent_type":"free","holds_buys":false}]}}}'
            )

    monkeypatch.setattr(pack.resources, "files", lambda _package: Resource())

    assert pack.degradable_agent_types() == frozenset({"silent", "free"})
    assert pack.failures_hold_buys((_failure("free"),)) is False
    assert pack.failures_hold_buys((_failure("free"), _failure("silent"))) is True
    assert pack.failures_hold_buys((_failure("unlisted"),)) is True


@pytest.mark.parametrize(
    ("held", "suffix"),
    [
        (True, "No new buys tonight; sync, stops and the monitor run."),
        (False, "Buys, exits and stops run as usual."),
    ],
)
def test_the_notice_says_what_the_run_will_do(held: bool, suffix: str) -> None:
    """DSP-OUT-05: the informational notice states the recorded outcome."""
    sent: list[dict[str, object]] = []

    def send(_url: str, payload: dict[str, object], _timeout: float) -> object:
        sent.append(payload)
        return {"ok": True, "result": {"message_id": 42}}

    fake_credential = "fixture"
    telegram = TelegramClient(api_token=fake_credential, chat_id="42", sender=send)

    assert (
        telegram.send_degraded_notice(
            run_id="sched-2026-12-21", failures=(_failure("operator"),), buys_held=held
        )
        == 42
    )
    (message,) = sent
    assert str(message["text"]).endswith(suffix)
    assert "reply_markup" not in message
