"""Read, stop and start the fleet's container apps as the dispatcher job's identity.

Agent: orchestration
Role: the three management calls the fleet's sleep makes (DSP-SEC-05, DL-338), no other.
External I/O: HTTP GET to the job's managed-identity endpoint; HTTPS GET and POST to
    Azure Resource Manager for one named container app, through an injectable opener.

No SDK, as for the sensor (`container_logs`). An error is a status word, never a
response body, a URL or a token.
"""

from __future__ import annotations

import json
import re
from typing import TYPE_CHECKING, Any, Literal, Protocol
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

if TYPE_CHECKING:
    from collections.abc import Callable, Mapping

ARM = "https://management.azure.com"
API_VERSION = "2024-03-01"  # measured 2026-12-05: stop and start answer 202
_RESOURCE = "https://management.azure.com/"
_IDENTITY_API = "2019-08-01"
BUSY = 409  # another operation on the app is still running (measured 2026-12-05)
JSON = "application/json"  # urllib labels a bare body a form: ARM answers 415
APP_NAME = re.compile(r"^[a-z][a-z0-9-]{0,30}[a-z0-9]$")
SCOPE = re.compile(
    r"^/subscriptions/[0-9a-f-]{36}/resourceGroups/[A-Za-z0-9._()-]{1,90}$"
)

Verb = Literal["stop", "start"]


class FleetCallError(RuntimeError):
    """A management call failed; the message is one word, never a body or a URL."""


class FleetPort(Protocol):
    """What the fleet's sleep asks of the management API, one app at a time."""

    def status(self, app: str) -> str:
        """Return the app's running status as the platform names it."""
        ...  # pragma: no cover - protocol declaration only.

    def act(self, app: str, verb: Verb) -> bool:
        """Stop or start the app; return False when it is busy with another call."""
        ...  # pragma: no cover - protocol declaration only.


class ArmFleet:
    """The resource group's container apps, called as the job's managed identity."""

    def __init__(
        self,
        scope: str,
        *,
        environ: Mapping[str, str],
        timeout: float,
        opener: Callable[..., Any] = urlopen,
    ) -> None:
        """Bind the resource group's scope, the identity endpoint and the opener."""
        if not SCOPE.match(scope):
            raise FleetCallError("scope")
        self._scope = scope
        self._environ = environ
        self._timeout = timeout
        self._opener = opener
        self._token = ""

    def status(self, app: str) -> str:
        """Return the app's `runningStatus`; anything that is not text is `shape`."""
        payload = self._call("GET", self._url(app, ""))
        properties = payload.get("properties")
        status = (
            properties.get("runningStatus") if isinstance(properties, dict) else None
        )
        if not isinstance(status, str) or not status:
            raise FleetCallError("shape")
        return status

    def act(self, app: str, verb: Verb) -> bool:
        """Stop or start the app; a 409 is busy, any other refusal its status code."""
        try:
            self._call("POST", self._url(app, f"/{verb}"))
        except _BusyError:
            return False
        return True

    def _url(self, app: str, suffix: str) -> str:
        if not APP_NAME.match(app):
            raise FleetCallError("app-name")
        return (
            f"{ARM}{self._scope}/providers/Microsoft.App/containerApps/{app}{suffix}"
            f"?api-version={API_VERSION}"
        )

    def _call(self, method: str, url: str) -> dict[str, object]:
        request = Request(  # noqa: S310 - a fixed HTTPS origin.
            url,
            data=b"" if method == "POST" else None,
            headers={"Authorization": f"Bearer {self._bearer()}", "Content-Type": JSON},
            method=method,
        )
        return self._send(request)

    def _bearer(self) -> str:
        if self._token:
            return self._token
        endpoint = self._environ.get("IDENTITY_ENDPOINT", "")
        header = self._environ.get("IDENTITY_HEADER", "")
        if not endpoint or not header:
            raise FleetCallError("no-identity")
        query = urlencode({"resource": _RESOURCE, "api-version": _IDENTITY_API})
        request = Request(  # noqa: S310 - the platform's own identity endpoint.
            f"{endpoint}?{query}", headers={"X-IDENTITY-HEADER": header}, method="GET"
        )
        token = self._send(request).get("access_token")
        if not isinstance(token, str) or not token:
            raise FleetCallError("no-token")
        self._token = token
        return token

    def _send(self, request: Request) -> dict[str, object]:
        try:
            with self._opener(request, timeout=self._timeout) as response:
                body = response.read()
        except HTTPError as exc:
            if exc.code == BUSY and request.get_method() == "POST":
                raise _BusyError from None
            raise FleetCallError(str(exc.code)) from None
        except (URLError, TimeoutError, OSError):
            raise FleetCallError("transport") from None
        if not body:
            return {}  # a 202 to stop or start carries no body
        try:
            payload = json.loads(body)
        except ValueError:
            raise FleetCallError("shape") from None
        if not isinstance(payload, dict):
            raise FleetCallError("shape")
        return payload


class _BusyError(Exception):
    """A 409 to a stop or start: the app is busy, and the next fire asks again."""
