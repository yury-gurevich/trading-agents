"""Synthetic updates and bot operations for status-reader proofs.

Agent: orchestration
Role: replace Telegram with deterministic updates, sends and refusals.
External I/O: none.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Iterable

CHAT = 7_000_001
STRANGER = 7_000_002
ASKED = 1_758_840_000
REFUSED = "telegram_400_bad_request_chat_not_found"


def ask(
    update_id: int, *, text: str = "/status", chat: int = CHAT, kind: str = "private"
) -> dict[str, object]:
    """Build one typed message in a synthetic chat."""
    return {
        "update_id": update_id,
        "message": {
            "message_id": update_id,
            "date": ASKED,
            "chat": {"id": chat, "type": kind},
            "text": text,
        },
    }


def press(update_id: int) -> dict[str, object]:
    """Build a held-run button press, which the status reader must ignore."""
    return {
        "update_id": update_id,
        "callback_query": {"id": str(update_id), "data": "run_now:sched-2026-09-25"},
    }


class FakeStatusTelegram:
    """A bot that records successful calls and can refuse a selected step."""

    def __init__(
        self, updates: Iterable[object] = (), *, fail: str = "", raises: bool = False
    ) -> None:
        self.updates = list(updates)
        self.fail = fail
        self.raises = raises
        self.last_error = ""
        self.reads = 0
        self.sent: list[str] = []
        self.confirmations: list[int] = []

    def _refused(self, step: str) -> bool:
        if self.fail != step:
            return False
        self.last_error = REFUSED
        return True

    def read_updates(self) -> list[object] | None:
        """Read once without advancing the cursor."""
        self.reads += 1
        if self.raises:
            raise TimeoutError("https://api.telegram.org/bot123:SECRET/getUpdates")
        return None if self._refused("read") else self.updates

    def send_status(self, *, text: str) -> int | None:
        """Record sent text only when the selected step succeeds."""
        if self._refused("help" if text.startswith("I answer") else "send"):
            return None
        self.sent.append(text)
        return 900 + len(self.sent)

    def confirm(self, *, up_to_update_id: int) -> bool:
        """Remember successful cursor advancement."""
        if self._refused("confirm"):
            return False
        self.confirmations.append(up_to_update_id)
        return True
