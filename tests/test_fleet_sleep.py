"""Window, ordering and counted fleet outcomes.

Agent: tooling
Role: prove the sleep decision and each app's independent result.
External I/O: none.
"""

from datetime import time

import pytest
from tests.fleet_sleep_fakes import APPS, FakeFleet, every

from orchestration.fleet_sleep import FleetSleep, sleep_fleet, wanted


@pytest.mark.parametrize(
    ("tick", "done", "expected"),
    [
        (time(22), True, "stop"),
        (time(22, 50), True, "stop"),
        (time(23, 20), True, "stop"),
        (time(23, 30), True, "start"),
        (time(23, 50), True, "start"),
        (time(21, 50), True, "start"),
        (time(3), True, "start"),
        (time(22), False, "start"),
        (time(22, 50), False, "start"),
        (time(23, 20), False, "start"),
        (time(23, 30), False, "start"),
    ],
)
def test_a_fire_stops_only_inside_the_window_once_the_day_is_done(tick, done, expected):
    """DSP-TRG-08 / DSP-NEV-06: only a done day inside [22:00, 23:30) stops."""
    assert wanted(tick, done=done) == expected


def test_a_stop_reads_each_app_and_stops_the_master_last():
    """DSP-TRG-08: each status precedes its stop, master last."""
    port = FakeFleet(every("Running"))
    assert sleep_fleet(port, APPS, "stop") == FleetSleep("stop", 3)
    assert port.calls == [
        (op, app) for app in reversed(APPS) for op in ("status", "stop")
    ]
    port = FakeFleet(every("Stopped"))
    assert sleep_fleet(port, APPS, "stop") == FleetSleep("stop", already=3)
    assert port.calls == [("status", app) for app in reversed(APPS)]


def test_a_start_starts_the_master_first_and_leaves_running_apps_alone():
    """DSP-TRG-08 / DSP-NEV-06: only listed Stopped apps start, master first."""
    port = FakeFleet(dict(every("Stopped"), analyst="Running", unlisted="Stopped"))
    assert sleep_fleet(port, APPS, "start") == FleetSleep("start", 2, already=1)
    assert port.calls == [
        ("status", "master"),
        ("start", "master"),
        ("status", "scanner"),
        ("start", "scanner"),
        ("status", "analyst"),
    ]


def test_an_app_in_between_or_busy_is_left_for_the_next_fire():
    """DSP-FAIL-07: transitional status makes no POST; 409 counts busy too."""
    port = FakeFleet(dict(every("Running"), analyst="Stopping"), busy=("scanner",))
    assert sleep_fleet(port, APPS, "stop") == FleetSleep("stop", 1, busy=2)
    assert port.calls == [
        ("status", "analyst"),
        ("status", "scanner"),
        ("stop", "scanner"),
        ("status", "master"),
        ("stop", "master"),
    ]


def test_a_failure_on_one_app_does_not_stop_the_others_and_the_first_word_stays():
    """DSP-FAIL-07: read and act failures leave later apps tried, first word kept."""
    port = FakeFleet(every("Running"), down=("analyst",), fail=("scanner",))
    assert sleep_fleet(port, APPS, "stop") == FleetSleep(
        "stop", 1, failed=2, error="403"
    )
    assert port.calls == [
        ("status", "analyst"),
        ("status", "scanner"),
        ("stop", "scanner"),
        ("status", "master"),
        ("stop", "master"),
    ]


def test_each_fire_prints_one_fleet_line():
    """DSP-OBS-07: the line carries verb, all counts and a failure's word."""
    assert (
        FleetSleep("stop", 16).line()
        == "fleet stop: 16 stopped, 0 already, 0 busy, 0 failed"
    )
    assert (
        FleetSleep("start", 16).line()
        == "fleet start: 16 started, 0 already, 0 busy, 0 failed"
    )
    assert (
        FleetSleep("start", failed=16, error="403").line()
        == "error fleet start: 0 started, 0 already, 0 busy, 16 failed (403)"
    )
