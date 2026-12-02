"""Synthetic Telegram replies for refusal proofs.

Agent: orchestration
Role: replace Bot API transport with deterministic in-process replies.
External I/O: none.
"""

from __future__ import annotations

from email.message import Message
from io import BytesIO
from typing import TYPE_CHECKING
from urllib.error import HTTPError

from orchestration.telegram_client import TelegramClient

if TYPE_CHECKING:
    from types import TracebackType
    from urllib.request import Request

CREDENTIAL = "test"
RUN = "sched-2026-12-01"
BLOCKED = {
    "ok": False,
    "error_code": 403,
    "description": "Forbidden: bot was blocked by the user",
}
BLOCKED_WORD = "telegram_403_forbidden_bot_was_blocked_by_the_user"


def answering_client(reply: object) -> TelegramClient:
    """Return the same answer, or raise the same exception, on every call."""

    def sender(method: str, payload: dict[str, object], timeout: float) -> object:
        if isinstance(reply, Exception):
            raise reply
        return reply

    return TelegramClient(api_token=CREDENTIAL, chat_id="operator", sender=sender)


def http_refusal(request: Request, status: int, body: bytes | None) -> HTTPError:
    """Build urllib's error with an optional readable response body."""
    return HTTPError(
        request.full_url, status, "refused", Message(), BytesIO(body) if body else None
    )


class Reply:
    """Minimal context-managed successful HTTP response."""

    def __init__(self, body: bytes) -> None:
        self.body = body

    def __enter__(self) -> Reply:
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        pass

    def read(self) -> bytes:
        """Return the canned response body."""
        return self.body
