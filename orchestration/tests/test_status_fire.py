"""Status replies, durable ask records and replay handling.

Agent: orchestration
Role: prove the public status fire on real brief fixtures and a synthetic bot.
External I/O: none; graph and Telegram are in memory.
"""

from kernel import InMemoryGraphStore
from orchestration.status_fire import HELP, answer_status
from orchestration.status_reply import NO_RUN
from orchestration.tests.daily_brief_fixtures import at
from orchestration.tests.daily_brief_scenarios import amount_free, seed_pair
from orchestration.tests.status_fakes import (
    ASKED,
    CHAT,
    STRANGER,
    FakeStatusTelegram,
    ask,
    press,
)


def _fire(graph: InMemoryGraphStore, bot: FakeStatusTelegram) -> str:
    return answer_status(
        graph, bot, chat_id=CHAT, now=at(23, 40), timezone="Australia/Melbourne"
    )


def test_an_ask_gets_the_newest_runs_brief_and_one_record() -> None:
    """DSP-OUT-11 / DSP-OBS-06: one newest-run brief, exact record and count line."""
    graph = InMemoryGraphStore()
    seed_pair(graph)
    bot = FakeStatusTelegram([ask(41)])
    line = _fire(graph, bot)
    assert len(bot.sent) == 1
    assert (
        bot.sent[0].splitlines()[0]
        == "Status: the latest scheduled run, sched-2026-09-25, not briefed yet."
    )
    assert "Equity $101,976.32" in bot.sent[0]
    node = graph.get_node("StatusRequest", "status-request:41")
    assert node is not None
    assert dict(node.props) == {
        "update_id": 41,
        "asked_at": ASKED,
        "run_id": "sched-2026-09-25",
        "outcome": "answered",
        "reply_message_id": 901,
        "answered_at": "2026-09-25T23:40:00+00:00",
    }
    assert bot.reads == 1
    assert bot.confirmations == [41]
    assert line == (
        "status read 1 updates: 1 asks answered, 0 already answered, "
        "0 other text, 0 ignored"
    )


def test_a_briefed_run_says_when_and_the_line_carries_no_amount() -> None:
    """DSP-OUT-11 / DSP-SEC-02: amounts go in the reply; the log carries counts."""
    graph = InMemoryGraphStore()
    seed_pair(graph, briefed=True)
    bot = FakeStatusTelegram([ask(42)])
    line = _fire(graph, bot)
    assert bot.sent[0].startswith(
        "Status: the latest scheduled run, sched-2026-09-25, briefed Sat 26 Sep 08:50."
    )
    assert not amount_free(bot.sent[0])
    assert amount_free(line)


def test_an_ask_already_recorded_is_not_answered_again() -> None:
    """DSP-IDM-05: a repeated ask is confirmed but only the new ask gets a reply."""
    graph = InMemoryGraphStore()
    seed_pair(graph)
    _fire(graph, FakeStatusTelegram([ask(43)]))
    bot = FakeStatusTelegram([ask(43), ask(44)])
    line = _fire(graph, bot)
    assert len(bot.sent) == 1
    assert graph.get_node("StatusRequest", "status-request:44") is not None
    assert len(graph.list_nodes("StatusRequest")) == 2
    assert bot.confirmations == [44]
    assert "1 asks answered, 1 already answered" in line


def test_several_asks_in_one_read_get_one_reply_and_a_record_each() -> None:
    """DSP-IDM-05: a batch shares one reply while preserving every ask record."""
    graph = InMemoryGraphStore()
    seed_pair(graph)
    bot = FakeStatusTelegram([ask(45), ask(46)])
    _fire(graph, bot)
    assert len(bot.sent) == 1
    for update in (45, 46):
        node = graph.get_node("StatusRequest", f"status-request:{update}")
        assert node is not None
        assert node.props["reply_message_id"] == 901


def test_a_stranger_or_a_press_is_never_answered_or_recorded() -> None:
    """DSP-NEV-05: ignored updates never answer, write asks or decide a hold."""
    graph = InMemoryGraphStore()
    bot = FakeStatusTelegram([ask(47, chat=STRANGER), press(48)])
    line = _fire(graph, bot)
    assert bot.sent == []
    assert graph.list_nodes("StatusRequest") == ()
    assert graph.list_nodes("RunHoldAnswer") == ()
    assert bot.confirmations == [48]
    assert line.endswith("0 other text, 2 ignored")


def test_other_text_from_the_operator_gets_the_one_help_line() -> None:
    """DSP-OUT-11: other operator text gets one help line per read."""
    graph = InMemoryGraphStore()
    bot = FakeStatusTelegram([ask(49, text="hi"), ask(50, text="/run")])
    _fire(graph, bot)
    assert bot.sent == [HELP]
    assert graph.list_nodes("StatusRequest") == ()
    assert bot.confirmations == [50]


def test_before_the_first_run_the_reply_says_so() -> None:
    """DSP-OUT-11: before the first run, say so and retain a no-run ask record."""
    graph = InMemoryGraphStore()
    bot = FakeStatusTelegram([ask(51)])
    _fire(graph, bot)
    assert bot.sent == [NO_RUN]
    node = graph.get_node("StatusRequest", "status-request:51")
    assert node is not None
    assert (node.props["run_id"], node.props["outcome"]) == ("", "no-run")


def test_an_empty_queue_sends_and_confirms_nothing() -> None:
    """DSP-OBS-06: an empty read reports zero and makes no send or confirm call."""
    bot = FakeStatusTelegram()
    line = _fire(InMemoryGraphStore(), bot)
    assert bot.reads == 1
    assert bot.sent == []
    assert bot.confirmations == []
    assert line.startswith("status read 0 updates: 0 asks answered")
