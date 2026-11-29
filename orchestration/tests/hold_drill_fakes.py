"""Synthetic Bot API with measured press lifetimes.

Agent: orchestration
Role: provide DL-331/DL-332 presses on a clock advanced only by long polls.
External I/O: none.
"""

from __future__ import annotations

from datetime import UTC, date, datetime
from typing import Any

from orchestration.hold_drill import Drill
from orchestration.settings import OrchestratorSettings
from orchestration.telegram_client import TelegramClient

TODAY = date(2026, 11, 28)
SAFE_NOW = datetime(2026, 11, 28, 6, 0, tzinfo=UTC)
TEST_BOT_VALUE = "7000000001:test-drill-key"  # pragma: allowlist secret
FLEET_BOT_VALUE = "8000000002:fleet-key"  # pragma: allowlist secret
PRESS_LIFETIME = 180.0
ACK_LIMIT = 15.0


class FakeBot:
    """Queue presses without sleeping or contacting a bot."""

    def __init__(
        self,
        *,
        send_ok: bool = True,
        ack_ok: bool = True,
        confirm_ok: bool = True,
        wait_ok: bool = True,
        operator: dict[str, tuple[str, float]] | None = None,
    ) -> None:
        self.send_ok, self.ack_ok = send_ok, ack_ok
        self.confirm_ok, self.wait_ok = confirm_ok, wait_ok
        self.operator = dict(operator or {})
        self.now = 0.0
        self.waits = 0
        self.sent: list[tuple[str, list[str]]] = []
        self.acks: list[float] = []
        self.updates: list[dict[str, Any]] = []
        self._due: list[tuple[float, str, str]] = []
        self._ages: dict[str, float] = {}
        self._next_id = 501

    def __call__(self, method: str, payload: dict[str, Any], timeout: float) -> object:
        """Answer a request; only an empty long poll advances elapsed time."""
        if method == "sendMessage":
            buttons = [
                button["callback_data"]
                for row in payload.get("reply_markup", {}).get("inline_keyboard", [])
                for button in row
            ]
            self.sent.append((payload["text"], buttons))
            if buttons:
                run_id = buttons[0].split(":", 1)[1]
                if run_id in self.operator:
                    answer, seconds = self.operator[run_id]
                    self.press(answer, run_id, after=seconds)
            return {"ok": self.send_ok, "result": {"message_id": 100 + len(self.sent)}}
        if method == "getUpdates":
            self._arrive()
            if "offset" in payload:
                if not self.confirm_ok:
                    return {"ok": False, "description": "confirmation refused"}
                self.updates = [
                    u for u in self.updates if u["update_id"] >= payload["offset"]
                ]
            if "timeout" in payload:
                self.waits += 1
                if not self.wait_ok:
                    return {"ok": False, "description": "wait refused"}
                if not self.updates:
                    end = self.now + payload["timeout"]
                    self.now = min(end, min((p[0] for p in self._due), default=end))
                    self._arrive()
            return {"ok": True, "result": list(self.updates)}
        assert method == "answerCallbackQuery"
        age = self.now - self._ages[payload["callback_query_id"]]
        self.acks.append(age)
        return {"ok": self.ack_ok and age <= ACK_LIMIT, "result": True}

    def press(self, answer: str, run_id: str, *, after: float = 0.0) -> None:
        """Schedule a press relative to the fake clock."""
        self._due.append((self.now + after, answer, run_id))
        self._arrive()

    def _arrive(self) -> None:
        for made, answer, run_id in sorted(self._due):
            if made <= self.now:
                update_id = self._next_id
                self._next_id += 1
                callback_id = f"cb{update_id}"
                self._ages[callback_id] = made
                self.updates.append(
                    {
                        "update_id": update_id,
                        "callback_query": {
                            "id": callback_id,
                            "data": f"{answer}:{run_id}",
                        },
                    }
                )
        self._due = [p for p in self._due if p[0] > self.now]
        self.updates = [
            u
            for u in self.updates
            if "callback_query" not in u
            or self.now - self._ages[u["callback_query"]["id"]] < PRESS_LIFETIME
        ]

    def text(self, words: str) -> None:
        """Queue text after any preceding due press (the L5 order matters)."""
        self._arrive()
        self.updates.append({"update_id": self._next_id, "message": {"text": words}})
        self._next_id += 1

    def elapsed(self) -> float:
        """Read elapsed seconds without advancing them."""
        return self.now

    def notices(self) -> list[tuple[str, list[str]]]:
        """Return only messages carrying answer buttons."""
        return [message for message in self.sent if message[1]]


def drill_on(bot: FakeBot, lines: list[str]) -> Drill:
    """Build the real client and drill on synthetic transport and time."""
    return Drill(
        telegram=TelegramClient(api_token=TEST_BOT_VALUE, chat_id="42", sender=bot),
        settings=OrchestratorSettings(_env_file=None),
        elapsed=bot.elapsed,
        report=lines.append,
    )
