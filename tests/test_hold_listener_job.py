"""Listener transport and job integration on synthetic ports.

Agent: tooling
Role: prove DSP-TRG-05, DSP-FAIL-01 and DSP-OBS-04 at the job boundary.
External I/O: none; replaces PostgreSQL, Telegram, clock and sensor in process.
"""

from datetime import UTC, date, datetime, timedelta

import pytest
from scripts import dispatch_scheduled_run as entrypoint

from kernel import InMemoryGraphStore
from orchestration.telegram_client import TelegramClient
from orchestration.telegram_updates import TelegramAnswer, WaitedUpdates
from orchestration.tests.hold_drill_fakes import TEST_BOT_VALUE, FakeBot
from orchestration.tests.scheduled_dispatch_human_helpers import preflight

R1 = "sched-2026-11-27"


def test_the_client_waits_on_one_long_poll_and_confirms_nothing() -> None:
    """DSP-TRG-05: preserve the newest id, parse answers and extend HTTP timeout."""
    calls: list[tuple[str, dict[str, object], float]] = []

    def sender(method: str, payload: dict[str, object], timeout: float) -> object:
        calls.append((method, payload, timeout))
        return {
            "ok": True,
            "result": [
                {"update_id": 7, "message": {"text": "hello"}},
                {
                    "update_id": 6,
                    "callback_query": {"id": "cb6", "data": f"run_now:{R1}"},
                },
                "not an update",
            ],
        }

    client = TelegramClient(api_token=TEST_BOT_VALUE, chat_id="42", sender=sender)
    assert client.wait_for_updates(timeout_seconds=25) == WaitedUpdates(
        7, (TelegramAnswer(6, "run_now", R1, "cb6"),)
    )
    assert calls == [("getUpdates", {"timeout": 25}, 35.0)]


@pytest.mark.parametrize("raises", [True, False])
def test_a_wait_that_fails_returns_none_and_says_why(raises: bool) -> None:
    """DSP-TRG-05 / DSP-FAIL-01: transport and malformed replies are safe values."""

    def sender(method: str, payload: dict[str, object], timeout: float) -> object:
        if raises:
            raise RuntimeError("synthetic wait failed")
        return {"ok": True, "result": "not a list"}

    client = TelegramClient(api_token=TEST_BOT_VALUE, chat_id="42", sender=sender)
    assert client.wait_for_updates(timeout_seconds=25) is None
    assert client.last_error == (
        "RuntimeError" if raises else "telegram_response_invalid"
    )


@pytest.mark.parametrize("passed", [False, True])
def test_a_held_fire_prints_what_it_heard_and_a_placed_one_never_waits(
    passed: bool,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """DSP-OBS-04 / DSP-TRG-05: only a held fire prints and performs listening."""
    graph = InMemoryGraphStore()
    start = datetime(2026, 11, 27, 22, 30, 20, tzinfo=UTC)
    preflight(
        graph,
        passed=passed,
        checked_at=start.replace(minute=25, second=0),
        failures=() if passed else ("transient:execution:alpaca-broker:TimeoutError",),
    )
    bot = FakeBot(operator={R1: ("run_now", 40)})
    client = TelegramClient(api_token=TEST_BOT_VALUE, chat_id="42", sender=bot)
    monkeypatch.setenv("POSTGRES_DSN", "postgresql://synthetic.invalid/test")
    monkeypatch.setattr(entrypoint, "_live_graph", lambda: graph)
    monkeypatch.setattr(entrypoint, "_telegram", lambda: client)
    monkeypatch.setattr(
        entrypoint, "_now", lambda: start + timedelta(seconds=bot.elapsed())
    )
    monkeypatch.setattr(entrypoint, "sense_from_env", lambda **_: "")
    assert (
        entrypoint.main(
            ["--as-of", date(2026, 11, 27).isoformat(), "--env-file", "none"]
        )
        == 0
    )
    assert capsys.readouterr().out.splitlines() == (
        [f"placed {R1} reason=NYSE trading session"]
        if passed
        else [
            f"held {R1} reason=failing failures=1",
            "listened 40 s: answered, placed NYSE trading session",
        ]
    )
    assert bot.waits == (0 if passed else 2)
