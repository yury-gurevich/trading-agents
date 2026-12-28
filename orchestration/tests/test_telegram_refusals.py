"""Telegram refusal words at the sender and every send operation.

Agent: orchestration
Role: prove first-failure preservation and bounded identifiers.
External I/O: none; HTTP is replaced in-process.
"""

import json
from collections.abc import Callable
from urllib.error import HTTPError
from urllib.request import Request

import pytest

from orchestration import telegram_http
from orchestration.telegram_client import TelegramClient
from orchestration.tests.telegram_refusal_fakes import (
    BLOCKED,
    BLOCKED_WORD,
    CREDENTIAL,
    RUN,
    answering_client,
    http_refusal,
)

SENDS: dict[str, Callable[[TelegramClient], int | None]] = {
    "hold": lambda client: client.send_hold_notice(
        run_id=RUN, failures=("a",), act_by="x"
    ),
    "degraded": lambda client: client.send_degraded_notice(
        run_id=RUN, failures=("a",), buys_held=True
    ),
    "brief": lambda client: client.send_brief(text="b"),
    "alarm": lambda client: client.send_alarm(text="c"),
}


@pytest.mark.parametrize("send", SENDS.values(), ids=SENDS.keys())
def test_every_send_keeps_telegrams_reason_for_a_refusal(
    send: Callable[[TelegramClient], int | None],
) -> None:
    """DSP-FAIL-01: each refused send preserves Telegram's reason."""
    client = answering_client(BLOCKED)
    assert send(client) is None
    assert client.last_error == BLOCKED_WORD


@pytest.mark.parametrize("send", SENDS.values(), ids=SENDS.keys())
def test_every_send_keeps_the_transport_error_and_names_a_missing_id(
    send: Callable[[TelegramClient], int | None],
) -> None:
    """DSP-FAIL-01: only an accepted send can lack a message id."""
    client = answering_client(TimeoutError())
    assert send(client) is None
    assert client.last_error == "TimeoutError"
    client = answering_client({"ok": True, "result": {}})
    assert send(client) is None
    assert client.last_error == "telegram_message_id_missing"


def test_the_refusal_word_is_one_bounded_identifier() -> None:
    """DSP-FAIL-01 / DSP-SEC-02: refusal words are bounded identifiers."""
    cases = (
        (
            409,
            "Conflict: terminated by other getUpdates request; make sure that only "
            "one bot instance is running",
            "telegram_409_conflict_terminated_by_other_getupdates_request_make_sure_that_only",
        ),
        (400, "Bad Request: chat not found", "telegram_400_bad_request_chat_not_found"),
        (
            429,
            "Too Many Requests: retry after 35",
            "telegram_429_too_many_requests_retry_after_35",
        ),
        (400, None, "telegram_400"),
    )
    for code, description, expected in cases:
        word = telegram_http.error_word(
            {"ok": False, "error_code": code, "description": description}
        )
        assert word == expected
        assert word.isidentifier()
        assert len(word) <= 80
    for response in (
        {"ok": False},
        {"ok": False, "error_code": "400"},
        ["ok", False],
        None,
    ):
        assert telegram_http.error_word(response) == "telegram_response_invalid"


def test_the_http_sender_hands_back_telegrams_refusal_and_raises_anything_else(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """DSP-FAIL-01: only an explained JSON refusal crosses as a value."""

    def refuse(request: Request, *, timeout: float) -> None:
        raise http_refusal(request, _status, _body)

    monkeypatch.setattr(telegram_http, "urlopen", refuse)
    _status = 403
    _body: bytes | None = json.dumps(BLOCKED).encode()
    assert telegram_http.send_request(CREDENTIAL, "sendMessage", {}, 1.0) == BLOCKED
    for _status, _body in (
        (502, b"<html>Bad Gateway</html>"),
        (500, b'{"ok": true}'),
        (400, b'["ok", false]'),
        (400, b"\xff"),
        (400, None),
    ):
        with pytest.raises(HTTPError):
            telegram_http.send_request(CREDENTIAL, "sendMessage", {}, 1.0)
