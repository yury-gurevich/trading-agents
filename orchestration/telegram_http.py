"""Default HTTPS sender for the dispatcher Telegram port.

Agent: orchestration
Role: issue one bounded Telegram JSON request; hand back and name Telegram's refusal.
External I/O: Telegram HTTPS.
"""

from __future__ import annotations

import json
import re
from collections.abc import Mapping
from http.client import HTTPException
from urllib.error import HTTPError
from urllib.request import Request, urlopen

WORD_LIMIT = 80  # a refusal word stays one short identifier in a Fault (DSP-FAIL-01)


def send_request(
    api_token: str, method: str, payload: dict[str, object], timeout: float
) -> object:
    """Post one JSON payload; a refusal Telegram explains comes back as its body."""
    request = Request(
        f"https://api.telegram.org/bot{api_token}/{method}",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urlopen(request, timeout=timeout) as response:  # noqa: S310
            return json.loads(response.read().decode("utf-8"))
    except HTTPError as error:
        with error:
            refusal = _refusal(error)
        if refusal is None:
            raise
        return refusal


def error_word(response: object) -> str:
    """Name a failed answer as one word: `telegram_<code>_<description>` (DL-333)."""
    if not isinstance(response, Mapping):
        return "telegram_response_invalid"
    code = response.get("error_code")
    if not isinstance(code, int):
        return "telegram_response_invalid"
    description = str(response.get("description") or "").lower()
    reason = re.sub(r"[^a-z0-9]+", "_", description).strip("_")
    return f"telegram_{code}_{reason}"[:WORD_LIMIT].rstrip("_")


def _refusal(error: HTTPError) -> dict[str, object] | None:
    try:
        body = json.loads(error.read())
    except (OSError, ValueError, HTTPException):
        return None
    return body if isinstance(body, dict) and body.get("ok") is False else None
