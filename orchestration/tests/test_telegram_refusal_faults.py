"""Refusals reach durable faults and notices state the actual deadline.

Agent: orchestration
Role: prove real dispatch and brief paths preserve Telegram's reason.
External I/O: none; Bot API HTTP is replaced in-process.
"""

import json
from datetime import UTC, date, datetime
from urllib.request import Request

import pytest

from kernel import InMemoryGraphStore
from orchestration import telegram_http
from orchestration.scheduled_dispatch_human import dispatch_with_human_answer
from orchestration.settings import OrchestratorSettings
from orchestration.telegram_client import TelegramClient
from orchestration.tests.daily_brief_fixtures import at, fire
from orchestration.tests.daily_brief_scenarios import seed_pair
from orchestration.tests.telegram_refusal_fakes import (
    BLOCKED,
    BLOCKED_WORD,
    CREDENTIAL,
    RUN,
    Reply,
    answering_client,
    http_refusal,
)


def test_a_refused_hold_notice_is_a_fault_that_names_the_refusal(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """DSP-FAIL-01 / DSP-OBS-01: the real sender's refusal reaches the graph."""
    called: list[str] = []

    def respond(request: Request, *, timeout: float) -> Reply:
        called.append(request.full_url.rsplit("/", 1)[-1])
        if called[-1] == "sendMessage":
            raise http_refusal(request, 403, json.dumps(BLOCKED).encode())
        return Reply(b'{"ok": true, "result": []}')

    monkeypatch.setattr(telegram_http, "urlopen", respond)
    graph = InMemoryGraphStore()
    checked = "2026-12-01T22:25:00+00:00"
    graph.merge_node(
        "FleetPreflight",
        f"preflight:{checked}",
        {
            "checked_at": checked,
            "passed": False,
            "failures": ["transient:execution:alpaca-broker:TimeoutError"],
        },
    )
    result = dispatch_with_human_answer(
        graph,
        as_of=date(2026, 12, 1),
        now=datetime(2026, 12, 1, 22, 30, 20, tzinfo=UTC),
        telegram=TelegramClient(api_token=CREDENTIAL, chat_id="operator"),
        settings=OrchestratorSettings(_env_file=None),
    )
    assert result.action == "held"
    assert "sendMessage" in called
    (hold,) = graph.list_nodes("RunHold")
    assert "notified_at" not in hold.props
    (fault,) = graph.list_nodes("Fault")
    assert fault.props["capability"] == "telegram"
    assert fault.props["message"] == BLOCKED_WORD


def test_a_refused_brief_is_a_fault_that_names_the_refusal() -> None:
    """DSP-FAIL-03 / DSP-SEC-02: the brief's guard preserves the refusal word."""
    graph = InMemoryGraphStore()
    seed_pair(graph)
    fire(graph, answering_client(BLOCKED), at(22, 50))
    (fault,) = graph.list_nodes("Fault")
    assert fault.props["message"] == (
        "daily brief not sent for sched-2026-09-25: send failed "
        "(telegram_403_forbidden_bot_was_blocked_by_the_user)"
    )


def test_the_hold_notice_names_the_act_by_time_and_promises_no_cadence() -> None:
    """DSP-OUT-05 / DSP-OBS-02: exact notice, local deadline and two buttons."""
    sent: list[dict[str, object]] = []

    def sender(method: str, payload: dict[str, object], timeout: float) -> object:
        assert method == "sendMessage"
        sent.append(payload)
        return {"ok": True, "result": {"message_id": 7}}

    client = TelegramClient(api_token=CREDENTIAL, chat_id="operator", sender=sender)
    assert (
        client.send_hold_notice(
            run_id=RUN, failures=("a", "b"), act_by="10:10 Melbourne (23:10 UTC)"
        )
        == 7
    )
    assert sent == [
        {
            "chat_id": "operator",
            "text": "Run sched-2026-12-01 is held. Checks: a; b. "
            "Choose Run now by 10:10 Melbourne (23:10 UTC). "
            "An answer after 10:10 Melbourne (23:10 UTC) is recorded "
            "but cannot start a run today.",
            "reply_markup": {
                "inline_keyboard": [
                    [
                        {
                            "text": "Run now",
                            "callback_data": "run_now:sched-2026-12-01",
                        },
                        {
                            "text": "Skip today",
                            "callback_data": "skip_today:sched-2026-12-01",
                        },
                    ]
                ]
            },
        }
    ]
