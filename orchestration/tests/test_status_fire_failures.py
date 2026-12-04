"""Listening exclusion and failed-call evidence for status fires.

Agent: orchestration
Role: prove safe retries, bounded error wording and held-run exclusion.
External I/O: none; uses an in-memory graph and synthetic Telegram port.
"""

from datetime import date

from kernel import InMemoryGraphStore
from orchestration.hold_answers import record_answer
from orchestration.status_fire import answer_status
from orchestration.tests.daily_brief_fixtures import DAY, at, fire
from orchestration.tests.daily_brief_scenarios import fault_text, seed_pair
from orchestration.tests.scheduled_dispatch_human_helpers import FakeTelegram, preflight
from orchestration.tests.status_fakes import CHAT, REFUSED, FakeStatusTelegram, ask


def _held() -> InMemoryGraphStore:
    graph = InMemoryGraphStore()
    preflight(graph, passed=False, checked_at=at(22, 25))
    assert fire(graph, FakeTelegram(), at(22, 30)).action == "held"
    return graph


def _fire(
    graph: InMemoryGraphStore, bot: FakeStatusTelegram, hour: int = 23, minute: int = 40
) -> str:
    return answer_status(
        graph, bot, chat_id=CHAT, now=at(hour, minute), timezone="Australia/Melbourne"
    )


def test_a_held_unanswered_run_keeps_the_fire_off_the_bot() -> None:
    """DSP-TRG-06: a possibly listening held fire excludes every bot operation."""
    graph = _held()
    for hour, minute in ((22, 32), (23, 57)):
        bot = FakeStatusTelegram([ask(61)])
        assert (
            _fire(graph, bot, hour, minute)
            == "status skipped: the dispatcher is listening for a held run"
        )
        assert bot.reads == 0
        assert bot.sent == []
        assert bot.confirmations == []


def test_outside_those_hours_or_once_answered_the_fire_reads_the_bot() -> None:
    """DSP-TRG-06: yesterday's hold or today's answered hold cannot silence status."""
    graph = _held()
    bot = FakeStatusTelegram([ask(62)])
    answer_status(
        graph, bot, chat_id=CHAT, now=at(0, 2, date(2026, 9, 26)), timezone="UTC"
    )
    assert bot.reads == 1
    assert len(bot.sent) == 1
    record_answer(
        graph,
        run_id="sched-2026-09-25",
        as_of=DAY,
        answer="skip_today",
        source="telegram",
        answered_at=at(22, 33),
        update_id=9,
    )
    answered = FakeStatusTelegram([ask(63)])
    _fire(graph, answered, 22, 37)
    assert answered.reads == 1
    assert len(answered.sent) == 1


def test_a_refused_read_is_a_status_fault_and_an_error_line() -> None:
    """DSP-FAIL-06: a refused read is one status fault and confirms nothing."""
    graph = InMemoryGraphStore()
    bot = FakeStatusTelegram(fail="read")
    assert _fire(graph, bot) == f"error status read failed: {REFUSED}"
    faults = graph.list_nodes("Fault")
    assert len(faults) == 1
    assert faults[0].props["capability"] == "status"
    assert REFUSED in fault_text(faults[0])
    assert bot.confirmations == []


def test_a_reply_not_sent_records_and_confirms_nothing_so_the_next_fire_answers() -> (
    None
):
    """DSP-FAIL-06 / DSP-IDM-05: a failed reply leaves the ask available for retry."""
    graph = InMemoryGraphStore()
    seed_pair(graph)
    refused = FakeStatusTelegram([ask(65)], fail="send")
    assert _fire(graph, refused).startswith("error status reply not sent: telegram_400")
    assert refused.sent == []
    assert refused.confirmations == []
    assert graph.list_nodes("StatusRequest") == ()
    retry = FakeStatusTelegram([ask(65)])
    _fire(graph, retry, 23, 45)
    assert len(retry.sent) == 1
    assert retry.confirmations == [65]
    assert graph.get_node("StatusRequest", "status-request:65") is not None


def test_a_help_line_not_sent_leaves_the_queue_unconfirmed() -> None:
    """DSP-FAIL-06: failed help leaves the operator's text unconfirmed."""
    graph = InMemoryGraphStore()
    bot = FakeStatusTelegram([ask(66, text="hello")], fail="help")
    assert _fire(graph, bot).startswith("error status help not sent: telegram_400")
    assert bot.confirmations == []


def test_a_refused_confirm_is_a_fault_and_the_answer_stands() -> None:
    """DSP-FAIL-06: confirm failure records a fault while preserving the sent answer."""
    graph = InMemoryGraphStore()
    seed_pair(graph)
    bot = FakeStatusTelegram([ask(67)], fail="confirm")
    assert _fire(graph, bot).startswith("status read 1 updates: 1 asks answered")
    assert graph.get_node("StatusRequest", "status-request:67") is not None
    assert [fault.props["capability"] for fault in graph.list_nodes("Fault")] == [
        "status"
    ]


def test_a_port_that_raises_is_a_fault_naming_the_type_never_the_message() -> None:
    """DSP-FAIL-06 / DSP-SEC-01: neither the line nor any fault field chains a URL."""
    graph = InMemoryGraphStore()
    assert (
        _fire(graph, FakeStatusTelegram(raises=True))
        == "error status read failed: TimeoutError"
    )
    faults = graph.list_nodes("Fault")
    assert len(faults) == 1
    text = fault_text(faults[0])
    assert "TimeoutError" in text
    assert "SECRET" not in text
    assert "api.telegram.org" not in text
