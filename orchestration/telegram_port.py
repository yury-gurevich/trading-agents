"""Minimal Telegram operations required by the scheduled dispatcher.

Agent: orchestration
Role: type the injected Telegram boundary: the dispatcher's, and a status fire's.
External I/O: none.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Protocol

if TYPE_CHECKING:
    from orchestration.telegram_updates import TelegramAnswer, WaitedUpdates


class TelegramPort(Protocol):
    """Operations used to announce, read, and settle a held-run answer."""

    def send_hold_notice(
        self, *, run_id: str, failures: tuple[str, ...], act_by: str
    ) -> int | None:
        """Send the two-choice notification for one newly held run."""
        ...  # pragma: no cover - protocol declaration only.

    def send_degraded_notice(
        self, *, run_id: str, failures: tuple[str, ...], buys_held: bool
    ) -> int | None:
        """Send a no-buttons notice for one degraded run: whether its buys are held."""
        ...  # pragma: no cover - protocol declaration only.

    def send_brief(self, *, text: str) -> int | None:
        """Send one daily brief, as composed, to the configured operator chat."""
        ...  # pragma: no cover - protocol declaration only.

    def poll_answers(self) -> tuple[TelegramAnswer, ...]:
        """Return valid callback answers awaiting local recording."""
        ...  # pragma: no cover - protocol declaration only.

    def ack_button(self, *, callback_query_id: str, text: str) -> bool:
        """Acknowledge one callback in Telegram's user interface."""
        ...  # pragma: no cover - protocol declaration only.

    def confirm(self, *, up_to_update_id: int) -> bool:
        """Advance the remote update cursor through one handled update."""
        ...  # pragma: no cover - protocol declaration only.


class ListeningTelegramPort(TelegramPort, Protocol):
    """The dispatcher's port plus the long poll a listening fire waits on."""

    def wait_for_updates(self, *, timeout_seconds: int) -> WaitedUpdates | None:
        """Wait up to *timeout_seconds* for updates; confirm none (DSP-TRG-05)."""
        ...  # pragma: no cover - protocol declaration only.


class StatusPort(Protocol):
    """The three bot operations a status fire uses, and the port's last error word."""

    last_error: str

    def read_updates(self) -> list[object] | None:
        """Return every queued update; confirm nothing."""
        ...  # pragma: no cover - protocol declaration only.

    def send_status(self, *, text: str) -> int | None:
        """Send *text* to the configured operator chat; return its message id."""
        ...  # pragma: no cover - protocol declaration only.

    def confirm(self, *, up_to_update_id: int) -> bool:
        """Advance the bot's update cursor past *up_to_update_id*."""
        ...  # pragma: no cover - protocol declaration only.
