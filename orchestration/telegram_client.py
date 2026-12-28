"""Bounded Telegram notices and callback polling for dispatcher holds.

Agent: orchestration
Role: send held-run notices, read legal callback answers, and serve `/status`.
External I/O: Telegram HTTPS through an injected sender.
"""

from __future__ import annotations

from collections.abc import Callable, Mapping
from functools import partial

from orchestration.telegram_http import error_word, send_request
from orchestration.telegram_updates import (
    TelegramAnswer,
    WaitedUpdates,
    parse_answer,
    waited_updates,
)

Sender = Callable[[str, dict[str, object], float], object]
_BUYS_HELD = "No new buys tonight; sync, stops and the monitor run."
_BUYS_FREE = "Buys, exits and stops run as usual."


class TelegramClient:
    """Small Telegram port that turns boundary failures into falsy results."""

    def __init__(
        self,
        *,
        api_token: str,
        chat_id: str,
        sender: Sender | None = None,
        timeout_seconds: float = 10.0,
    ) -> None:
        """Store boundary configuration and an optional test sender."""
        self._api_token = api_token
        self._chat_id = chat_id
        self._sender = sender or partial(send_request, self._api_token)
        self._timeout_seconds = timeout_seconds
        self.last_error = ""

    def send_hold_notice(
        self, *, run_id: str, failures: tuple[str, ...], act_by: str
    ) -> int | None:
        """Send one held-run notice with the two legal answers."""
        failures_text = "; ".join(failures) or "no failure detail recorded"
        text = (
            f"Run {run_id} is held. Checks: {failures_text}. "
            f"Choose Run now by {act_by}. "
            f"An answer after {act_by} is recorded but cannot start a run today."
        )
        reply_markup = {
            "inline_keyboard": [
                [
                    {"text": "Run now", "callback_data": f"run_now:{run_id}"},
                    {"text": "Skip today", "callback_data": f"skip_today:{run_id}"},
                ]
            ]
        }
        return self._send({"text": text, "reply_markup": reply_markup})

    def send_degraded_notice(
        self, *, run_id: str, failures: tuple[str, ...], buys_held: bool
    ) -> int | None:
        """Send one degraded-run notice without answer buttons."""
        failures_text = "; ".join(failures) or "no failure detail recorded"
        outcome = _BUYS_HELD if buys_held else _BUYS_FREE
        text = f"Run {run_id} is degraded. Checks: {failures_text}. {outcome}"
        return self._send({"text": text})

    def send_brief(self, *, text: str) -> int | None:
        """Send the daily brief as plain text to the configured chat, no buttons."""
        return self._send({"text": text})

    def send_alarm(self, *, text: str) -> int | None:
        """Send a container alarm as plain text to the configured chat, no buttons."""
        return self._send({"text": text})

    def _send(self, message: dict[str, object]) -> int | None:
        response = self._request("sendMessage", {"chat_id": self._chat_id, **message})
        result = response.get("result") if response else None
        message_id = result.get("message_id") if isinstance(result, Mapping) else None
        if not isinstance(message_id, int):
            # Keep the transport's or Telegram's word when there is one (DSP-FAIL-01).
            self.last_error = self.last_error or "telegram_message_id_missing"
            return None
        return message_id

    def poll_answers(self) -> tuple[TelegramAnswer, ...]:
        """Return valid callback answers while ignoring all other update shapes."""
        response = self._request("getUpdates", {})
        updates = response.get("result") if response else ()
        if not isinstance(updates, list):
            return ()
        answers = (parse_answer(update) for update in updates)
        return tuple(answer for answer in answers if answer is not None)

    def read_updates(self) -> list[object] | None:
        """Return every queued update as sent; confirm nothing (DSP-IN-06)."""
        response = self._request("getUpdates", {})
        updates = response.get("result") if response else None
        if not isinstance(updates, list):
            self.last_error = self.last_error or "telegram_response_invalid"
            return None
        return updates

    def send_status(self, *, text: str) -> int | None:
        """Send a status reply as plain text to the configured chat (DSP-OUT-11)."""
        return self._send({"text": text})

    def wait_for_updates(self, *, timeout_seconds: int) -> WaitedUpdates | None:
        """Long-poll for up to *timeout_seconds*; confirm nothing (DSP-TRG-05)."""
        payload: dict[str, object] = {"timeout": timeout_seconds}
        response = self._request("getUpdates", payload, waiting=timeout_seconds)
        updates = response.get("result") if response else None
        if not isinstance(updates, list):
            self.last_error = self.last_error or "telegram_response_invalid"
            return None
        return waited_updates(updates)

    def confirm(self, *, up_to_update_id: int) -> bool:
        """Advance Telegram's cursor without creating local mutable state."""
        return self._request("getUpdates", {"offset": up_to_update_id + 1}) is not None

    def ack_button(self, *, callback_query_id: str, text: str) -> bool:
        """Acknowledge one callback so Telegram stops showing a pending control."""
        return (
            self._request(
                "answerCallbackQuery",
                {"callback_query_id": callback_query_id, "text": text},
            )
            is not None
        )

    def _request(
        self, method: str, payload: dict[str, object], *, waiting: float = 0.0
    ) -> Mapping[str, object] | None:
        self.last_error = ""
        try:
            response = self._sender(method, payload, self._timeout_seconds + waiting)
        except Exception as exc:
            self.last_error = type(exc).__name__
            return None
        if not isinstance(response, Mapping) or response.get("ok") is not True:
            self.last_error = error_word(response)
            return None
        return response
