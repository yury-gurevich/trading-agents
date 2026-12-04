"""Private-chat and command-shape boundaries for status asks.

Agent: orchestration
Role: prove exactly which updates may ask for the operator's brief.
External I/O: none.
"""

from __future__ import annotations

from orchestration.status_asks import Ask, sort_updates
from orchestration.tests.status_fakes import ASKED, CHAT, STRANGER, ask, press


def test_only_the_operators_own_private_chat_can_ask() -> None:
    """DSP-IN-06: strangers, groups and button presses cannot ask."""
    read = sort_updates(
        [ask(11), ask(12, chat=STRANGER), ask(13, kind="group"), press(14)],
        chat_id=CHAT,
    )
    assert read.asks == (Ask(11, ASKED),)
    assert (read.other_text, read.ignored, read.last_update_id) == (0, 3, 14)


def test_an_ask_is_the_one_word_in_any_case_with_or_without_the_bots_name() -> None:
    """DSP-IN-06: whitespace, case and a bot suffix are allowed; extra words aren't."""
    texts = ("  /STATUS ", "/status@TradingAgentsBot", "/status now", "hi", "/statuses")
    read = sort_updates(
        [ask(i, text=text) for i, text in enumerate(texts, 21)], chat_id=CHAT
    )
    assert read.asks == (Ask(21, ASKED), Ask(22, ASKED))
    assert (read.other_text, read.ignored, read.last_update_id) == (3, 0, 25)


def test_a_malformed_update_is_ignored_and_never_counted_as_an_ask() -> None:
    """DSP-IN-06: malformed ids and shapes are ignored; unreadable time becomes 0."""
    message = {
        "date": ASKED,
        "chat": {"id": CHAT, "type": "private"},
        "text": "/status",
    }
    updates: list[object] = [
        "not a mapping",
        {"update_id": True, "message": ask(1)["message"]},
        {"update_id": 31},
        {"update_id": 32, "message": "text"},
        {"update_id": 33, "message": {"chat": message["chat"]}},
        {"update_id": 34, "message": message | {"date": "yesterday"}},
        {
            "update_id": 35,
            "message": message | {"chat": {"id": str(CHAT), "type": "private"}},
        },
    ]
    read = sort_updates(updates, chat_id=CHAT)
    assert read.asks == (Ask(34, 0),)
    assert (read.other_text, read.ignored, read.last_update_id) == (1, 5, 35)


def test_an_empty_read_has_nothing_to_confirm() -> None:
    """DSP-IN-06: an empty queue has no asks, other text or cursor to confirm."""
    read = sort_updates([], chat_id=CHAT)
    assert read.asks == ()
    assert (read.other_text, read.ignored, read.last_update_id) == (0, 0, 0)
