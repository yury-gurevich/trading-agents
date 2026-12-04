"""What one read of the operator's bot holds: their `/status` asks, and the rest.

Agent: orchestration
Role: sort Telegram updates into the operator's asks, the operator's other text, and
      everything else, which is never answered (DSP-IN-06).
External I/O: none.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass

STATUS = "/status"


@dataclass(frozen=True)
class Ask:
    """One `/status` from the operator's own chat."""

    update_id: int
    asked_at: int  # the message's own Unix time, as Telegram stamped it


@dataclass(frozen=True)
class StatusRead:
    """One read, sorted: the newest update id, the asks, other text, and the rest."""

    last_update_id: int
    asks: tuple[Ask, ...]
    other_text: int
    ignored: int


def sort_updates(updates: list[object], *, chat_id: int) -> StatusRead:
    """Return what *updates* hold for the operator whose private chat is *chat_id*."""
    asks: list[Ask] = []
    last, other, ignored = 0, 0, 0
    for update in updates:
        if not isinstance(update, Mapping) or type(update.get("update_id")) is not int:
            ignored += 1
            continue
        update_id = int(update["update_id"])
        last = max(last, update_id)
        message = update.get("message")
        if not isinstance(message, Mapping) or not _from_operator(message, chat_id):
            ignored += 1
        elif _is_status(message.get("text")):
            asks.append(Ask(update_id, _date(message)))
        else:
            other += 1
    return StatusRead(last, tuple(asks), other, ignored)


def _from_operator(message: Mapping[str, object], chat_id: int) -> bool:
    chat = message.get("chat")
    return (
        isinstance(chat, Mapping)
        and chat.get("type") == "private"
        and type(chat.get("id")) is int
        and chat.get("id") == chat_id
    )


def _is_status(text: object) -> bool:
    """`/status`, any case, alone; `/status@SomeBot` is the same ask."""
    if not isinstance(text, str):
        return False
    words = text.split()
    return len(words) == 1 and words[0].split("@", 1)[0].lower() == STATUS


def _date(message: Mapping[str, object]) -> int:
    stamped = message.get("date")
    return stamped if type(stamped) is int else 0
