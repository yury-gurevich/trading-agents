"""A held fire listens through the real dispatcher and synthetic Telegram.

Agent: orchestration
Role: prove DSP-TRG-05 and DSP-PERF-02 using long-poll elapsed time.
External I/O: none.
"""

from collections.abc import Callable
from datetime import UTC, date, datetime, timedelta

import pytest

from kernel import InMemoryGraphStore
from orchestration.hold_listener import listen_while_held
from orchestration.scheduled_dispatch_human import dispatch_with_human_answer
from orchestration.settings import OrchestratorSettings
from orchestration.telegram_client import TelegramClient
from orchestration.tests.hold_drill_fakes import TEST_BOT_VALUE, FakeBot
from orchestration.tests.scheduled_dispatch_human_helpers import preflight

D1 = date(2026, 11, 27)
R1 = "sched-2026-11-27"
SETTINGS = OrchestratorSettings(_env_file=None)


def held(
    bot: FakeBot, hour: int = 22, minute: int = 30
) -> tuple[InMemoryGraphStore, TelegramClient, Callable[[], datetime]]:
    """Plant failing readiness, fire once, then expose its moving UTC clock."""
    graph = InMemoryGraphStore()
    start = datetime(2026, 11, 27, hour, minute, 20, tzinfo=UTC)
    preflight(
        graph,
        passed=False,
        checked_at=start.replace(hour=22, minute=25, second=0),
        failures=("transient:execution:alpaca-broker:TimeoutError",),
    )
    client = TelegramClient(api_token=TEST_BOT_VALUE, chat_id="42", sender=bot)
    result = dispatch_with_human_answer(
        graph, as_of=D1, now=start, telegram=client, settings=SETTINGS
    )
    assert result.action == "held"
    return graph, client, lambda: start + timedelta(seconds=bot.elapsed())


def test_a_held_fire_listens_until_30_s_before_the_next_tick() -> None:
    """DSP-TRG-05: the margin and 25-second waits bound an unanswered fire."""
    bot = FakeBot()
    graph, client, clock = held(bot, minute=40)
    heard = listen_while_held(graph, as_of=D1, telegram=client, clock=clock)
    assert heard.line() == "listened 550 s: no answer"
    assert clock() == datetime(2026, 11, 27, 22, 49, 30, tzinfo=UTC)
    assert bot.waits == 22


def test_a_press_is_recorded_acknowledged_and_acted_on_at_once() -> None:
    """DSP-TRG-05 / DSP-PERF-02: a delayed press reaches this fire immediately."""
    bot = FakeBot(operator={R1: ("run_now", 200)})
    graph, client, clock = held(bot)
    heard = listen_while_held(graph, as_of=D1, telegram=client, clock=clock)
    assert heard.line() == "listened 200 s: answered, placed NYSE trading session"
    assert bot.acks == [0.0]
    answers = graph.list_nodes("RunHoldAnswer")
    assert len(answers) == 1
    assert answers[0].props["answered_at"] == "2026-11-27T22:33:40+00:00"
    assert graph.get_node("RunRequest", f"run-request:{R1}") is not None
    assert graph.list_nodes("Fault") == ()
    assert bot.updates == []


@pytest.mark.parametrize(
    ("hour", "minute", "delay", "outcome", "placed"),
    [
        (23, 0, 500, "answered, placed NYSE trading session", True),
        (23, 10, 60, "answered after the act-by time, recorded only", False),
    ],
)
def test_an_answer_acts_only_by_the_act_by_time(
    hour: int,
    minute: int,
    delay: int,
    outcome: str,
    placed: bool,
) -> None:
    """DSP-TRG-05 / DSP-TRG-01: act by the clock's cutoff, never its tick."""
    bot = FakeBot(operator={R1: ("run_now", delay)})
    graph, client, clock = held(bot, hour=hour, minute=minute)
    heard = listen_while_held(graph, as_of=D1, telegram=client, clock=clock)
    assert heard.line() == f"listened {delay} s: {outcome}"
    assert bool(graph.list_nodes("RunRequest")) is placed
    assert len(graph.list_nodes("RunHoldAnswer")) == 1
    assert bot.acks == [0.0]


def test_a_failed_wait_is_one_fault_and_ends_the_listening() -> None:
    """DSP-TRG-05 / DSP-STA-02: a failed wait faults once and stops."""
    bot = FakeBot(wait_ok=False)
    graph, client, clock = held(bot)
    heard = listen_while_held(graph, as_of=D1, telegram=client, clock=clock)
    assert heard.line() == "listened 0 s: stopped, the wait failed (a telegram Fault)"
    assert bot.waits == 1
    faults = graph.list_nodes("Fault")
    assert len(faults) == 1
    assert faults[0].props["capability"] == "telegram"


def test_an_update_that_is_not_an_answer_is_confirmed_and_the_wait_goes_on() -> None:
    """DSP-TRG-05 / DSP-IN-04: confirm text after another run's earlier press."""
    bot = FakeBot(operator={R1: ("skip_today", 100)})
    graph, client, clock = held(bot)
    bot.press("run_now", "sched-2026-11-25")
    bot.text("hello")
    heard = listen_while_held(graph, as_of=D1, telegram=client, clock=clock)
    assert heard.line() == "listened 100 s: answered, skipped operator"
    assert bot.waits == 5
    assert bot.updates == []
    assert sorted(n.props["run_id"] for n in graph.list_nodes("RunHoldAnswer")) == [
        "sched-2026-11-25",
        R1,
    ]
    assert graph.list_nodes("RunRequest") == ()


def test_a_stopped_clock_cannot_hold_the_fire() -> None:
    """DSP-TRG-05: four waits per available poll bound a frozen clock."""
    bot = FakeBot()
    graph, client, clock = held(bot)
    frozen = clock()
    heard = listen_while_held(graph, as_of=D1, telegram=client, clock=lambda: frozen)
    assert heard.line() == "listened 0 s: no answer"
    assert bot.waits == 88


def test_a_fire_that_is_not_held_or_is_answered_does_not_listen() -> None:
    """DSP-TRG-05: an answered hold and an absent hold never wait."""
    bot = FakeBot()
    graph, client, clock = held(bot)
    bot.press("run_now", R1)
    dispatch_with_human_answer(graph, as_of=D1, now=clock(), telegram=client)
    for store in (graph, InMemoryGraphStore()):
        heard = listen_while_held(store, as_of=D1, telegram=client, clock=clock)
        assert heard.line() == "listened 0 s: not held or answered"
    assert bot.waits == 0
