"""ARM identity, URL and refusal proofs.

Agent: tooling
Role: prove the three allowed calls against recording replies.
External I/O: none.
"""

from urllib.error import URLError
from urllib.parse import parse_qs, urlsplit
from urllib.request import HTTPSHandler, OpenerDirector

import pytest
from tests.fleet_sleep_fakes import IDENTITY, SCOPE, Opener, arm, http

from orchestration.fleet_arm import ArmFleet, FleetCallError

TOKEN = {"access_token": "synthetic-bearer"}


def test_every_arm_call_leaves_labelled_json_as_urllib_sends_it():
    """DSP-SEC-05: urllib sends JSON labels on the GET and both empty POSTs."""
    port, opener = arm(TOKEN, {"properties": {"runningStatus": "Running"}}, b"", b"")
    assert port.status("master") == "Running"
    assert port.act("master", "stop") is True
    assert port.act("master", "start") is True
    handler = HTTPSHandler()
    handler.add_parent(OpenerDirector())
    requests = [handler.https_request(request) for request, _ in opener.calls[1:]]
    assert [request.get_method() for request in requests] == ["GET", "POST", "POST"]
    assert [request.get_header("Content-type") for request in requests] == [
        "application/json"
    ] * 3


def test_status_reads_the_apps_running_status_as_the_jobs_identity():
    """DSP-SEC-05: identity GET precedes the app GET at the measured API."""
    port, opener = arm(TOKEN, {"properties": {"runningStatus": "Running"}})
    assert port.status("master") == "Running"
    (identity, timeout), (request, other_timeout) = opener.calls
    assert timeout == other_timeout == 3
    assert identity.get_method() == "GET"
    assert identity.get_header("X-identity-header") == IDENTITY["IDENTITY_HEADER"]
    parsed = urlsplit(identity.full_url)
    assert parsed._replace(query="").geturl() == IDENTITY["IDENTITY_ENDPOINT"]
    assert parse_qs(parsed.query) == {
        "resource": ["https://management.azure.com/"],
        "api-version": ["2019-08-01"],
    }
    assert request.get_method() == "GET"
    assert (
        request.full_url
        == f"https://management.azure.com{SCOPE}/providers/Microsoft.App/containerApps/master?api-version=2024-03-01"
    )
    assert request.get_header("Authorization") == "Bearer synthetic-bearer"


def test_stop_and_start_post_to_the_app_and_a_202_is_done():
    """DSP-SEC-05: both POSTs share one fetched token; empty 202 bodies succeed."""
    port, opener = arm(TOKEN, b"", b"")
    for verb in ("stop", "start"):
        assert port.act("master", verb) is True
    assert len(opener.calls) == 3
    for (request, _), verb in zip(opener.calls[1:], ("stop", "start"), strict=True):
        assert request.get_method() == "POST"
        assert request.data == b""
        assert (
            request.full_url
            == f"https://management.azure.com{SCOPE}/providers/Microsoft.App/containerApps/master/{verb}?api-version=2024-03-01"
        )
        assert request.get_header("Authorization") == "Bearer synthetic-bearer"


@pytest.mark.parametrize("verb", ["stop", "start"])
def test_a_409_to_stop_or_start_is_busy_not_a_failure(verb):
    """DSP-FAIL-07: POST 409 defers the app to the next fire."""
    port, _ = arm(TOKEN, http(409))
    assert port.act("master", verb) is False


@pytest.mark.parametrize(
    ("reply", "word", "token"),
    [
        (http(403), "403", TOKEN),
        (http(409), "409", TOKEN),
        (URLError("private host"), "transport", TOKEN),
        (TimeoutError("private"), "transport", TOKEN),
        (b"not json", "shape", TOKEN),
        ([], "shape", TOKEN),
        ({"properties": {}}, "shape", TOKEN),
        ({"properties": []}, "shape", TOKEN),
        ({}, "no-token", {"access_token": ""}),
        ({}, "403", http(403)),
    ],
)
def test_a_status_that_fails_is_one_word(reply, word, token):
    """DSP-FAIL-07 / DSP-SEC-05: even GET 409 is a bounded failure word."""
    port, _ = arm(token, reply)
    with pytest.raises(FleetCallError, match=f"^{word}$"):
        port.status("master")


def test_a_refused_stop_is_its_status_code():
    """DSP-FAIL-07: a refused POST retains only its code."""
    port, _ = arm(TOKEN, http(403))
    with pytest.raises(FleetCallError, match=r"^403$"):
        port.act("master", "stop")


def test_no_identity_and_no_call():
    """DSP-SEC-05: either missing identity name prevents every request."""
    for env in ({}, {"IDENTITY_ENDPOINT": IDENTITY["IDENTITY_ENDPOINT"]}):
        port, opener = arm(environ=env)
        with pytest.raises(FleetCallError, match=r"^no-identity$"):
            port.status("master")
        assert opener.calls == []


@pytest.mark.parametrize("name", ["Master", "scanner/stop", "../x", "a", "a" * 33, ""])
def test_a_name_outside_the_platforms_rule_is_never_put_in_a_url(name):
    """DSP-SEC-05: unsafe app names are refused before URL or token I/O."""
    port, opener = arm()
    with pytest.raises(FleetCallError, match=r"^app-name$"):
        port.status(name)
    assert opener.calls == []


@pytest.mark.parametrize(
    "scope", ["", "/subscriptions/short/resourceGroups/fleet", SCOPE + "/providers/x"]
)
def test_a_scope_that_is_not_one_resource_group_is_refused(scope):
    """DSP-SEC-05: a complete group scope is required before any call."""
    opener = Opener()
    with pytest.raises(FleetCallError, match=r"^scope$"):
        ArmFleet(scope, environ=IDENTITY, timeout=3, opener=opener)
    assert opener.calls == []
