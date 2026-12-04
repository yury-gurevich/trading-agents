"""Status operations on the real Telegram client with a synthetic sender.

Agent: orchestration
Role: prove offset-free reads and plain replies to the configured chat.
External I/O: none; the injected sender records requests in process.
"""

from orchestration.telegram_client import TelegramClient
from orchestration.tests.status_fakes import STRANGER, ask
from orchestration.tests.telegram_refusal_fakes import CREDENTIAL


def _client(
    reply: object,
) -> tuple[TelegramClient, list[tuple[str, dict[str, object]]]]:
    calls: list[tuple[str, dict[str, object]]] = []

    def sender(method: str, payload: dict[str, object], timeout: float) -> object:
        calls.append((method, payload))
        return reply

    return TelegramClient(api_token=CREDENTIAL, chat_id="7000001", sender=sender), calls


def test_a_read_returns_every_update_and_confirms_nothing() -> None:
    """DSP-IN-06: getUpdates has no offset and returns all queued updates."""
    updates = [ask(1), ask(2, chat=STRANGER)]
    client, calls = _client({"ok": True, "result": updates})
    assert client.read_updates() == updates
    assert calls == [("getUpdates", {})]


def test_a_read_that_is_not_a_list_is_none_with_a_word() -> None:
    """DSP-IN-06: an invalid read shape becomes None with a bounded error word."""
    client, _ = _client({"ok": True, "result": {"update_id": 1}})
    assert client.read_updates() is None
    assert client.last_error == "telegram_response_invalid"


def test_a_status_reply_goes_to_the_configured_chat_only() -> None:
    """DSP-OUT-11: sendMessage carries only the configured chat and plain text."""
    client, calls = _client({"ok": True, "result": {"message_id": 77}})
    assert client.send_status(text="Status: ...") == 77
    assert calls == [("sendMessage", {"chat_id": "7000001", "text": "Status: ..."})]
