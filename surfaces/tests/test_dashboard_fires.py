"""Cron-stage fire evidence for the selected run.

Agent: surfaces
Role: prove SRF-OUT-10 and the operator's local time through real projections.
External I/O: none; in-memory graph and fixture-backed Azure reader.
"""

from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING, cast

from kernel import InMemoryGraphStore
from orchestration.start import place_run_request
from surfaces.dashboard.projections_fires import cron_stage
from surfaces.dashboard.projections_fleet import fleet_projection
from surfaces.tests.dashboard_fakes import FakeAzureReader
from surfaces.tests.test_dashboard_costs import _settings

if TYPE_CHECKING:
    from surfaces.dashboard.azure_port import AzureRow

RUN = "sched-2026-12-01"
OK: AzureRow = {"start_time": "2026-12-01T22:30:12Z", "status": "Succeeded"}
FAILED_JOB: AzureRow = {**OK, "status": "Failed"}


def _fire(
    graph: InMemoryGraphStore,
    time: str,
    action: str,
    *,
    run_id: str = RUN,
    **extra: object,
) -> None:
    graph.merge_node(
        "DispatchFire",
        f"{run_id}:{time}",
        {
            "run_id": run_id,
            "started_at": f"2026-12-01T{time}+00:00",
            "action": action,
            **extra,
        },
    )


def _night(graph: InMemoryGraphStore) -> None:
    for time in ("22:00:26", "22:10:27", "22:20:25"):
        _fire(graph, time, "skipped")
    _fire(graph, "22:30:26", "placed")
    for hour, minute in [(22, 40), (22, 50), *[(23, m) for m in range(0, 60, 10)]]:
        _fire(graph, f"{hour:02}:{minute:02}:31", "already-placed")
    _fire(graph, "22:30:30", "placed", run_id="sched-2026-11-30")


def test_the_cron_stage_names_the_fires_and_the_one_that_placed_the_run() -> None:
    """SRF-OUT-10 / SRF-OUT-04: fleet integration scopes fires and local time."""
    graph = InMemoryGraphStore()
    place_run_request(graph, run_id=RUN, tickers=("AAPL",), as_of=date(2026, 12, 1))

    def stage() -> dict[str, str]:
        return cast(
            "list[dict[str, str]]",
            fleet_projection(graph, FakeAzureReader(), _settings(), RUN)["stages"],
        )[0]

    before = stage()
    _night(graph)
    after = stage()
    assert (
        after["detail"] == before["detail"] + " · 12 fires · placed at 09:30 Melbourne"
    )
    assert before["status"] == after["status"] == "good"


def test_a_press_heard_while_listening_names_the_fire_that_placed_the_run() -> None:
    """SRF-OUT-10: an acted-on press is placement; a skip press remains held."""
    graph = InMemoryGraphStore()
    _fire(graph, "22:30:20", "held", listen_action="placed")
    _fire(graph, "22:40:31", "already-placed")
    assert cron_stage(graph, OK, True, RUN, _settings()) == (
        "2026-12-01T22:30:12Z - Succeeded · 2 fires · placed at 09:30 Melbourne",
        "good",
    )
    held = InMemoryGraphStore()
    _fire(held, "22:30:20", "held", listen_action="skipped")
    _fire(held, "22:40:20", "held")
    assert cron_stage(held, OK, True, RUN, _settings()) == (
        "2026-12-01T22:30:12Z - Succeeded · 2 fires · held from 09:30 Melbourne",
        "good",
    )


def test_a_failed_fire_turns_a_good_stage_to_warn_and_keeps_a_failed_job() -> None:
    """SRF-OUT-10: failed fires warn while a failed Azure job remains critical."""
    graph = InMemoryGraphStore()
    _night(graph)
    _fire(graph, "23:50:40", "failed")
    detail, status = cron_stage(graph, OK, True, RUN, _settings())
    assert (
        detail == "2026-12-01T22:30:12Z - Succeeded"
        " · 13 fires · placed at 09:30 Melbourne · 1 failed"
    )
    assert status == "warn"
    assert cron_stage(graph, FAILED_JOB, True, RUN, _settings())[1] == "crit"


def test_with_azure_unreadable_a_fire_that_placed_the_run_proves_the_stage() -> None:
    """SRF-OUT-10: only a placing fire proves success without Azure."""
    graph = InMemoryGraphStore()
    _night(graph)
    assert cron_stage(graph, None, False, RUN, _settings()) == (
        "Azure job data unavailable · 12 fires · placed at 09:30 Melbourne",
        "good",
    )
    held = InMemoryGraphStore()
    _fire(held, "22:30:20", "held")
    assert cron_stage(held, None, False, RUN, _settings()) == (
        "Azure job data unavailable · 1 fire · held from 09:30 Melbourne",
        "idle",
    )
    skipped = InMemoryGraphStore()
    _fire(skipped, "22:00:26", "skipped")
    _fire(skipped, "22:10:27", "skipped")
    assert cron_stage(skipped, None, False, RUN, _settings()) == (
        "Azure job data unavailable · 2 fires",
        "idle",
    )


def test_a_run_with_no_fire_record_reads_as_before_and_a_bad_time_is_left_out() -> None:
    """SRF-OUT-10: other runs do not count, and unreadable starts add no time."""
    graph = InMemoryGraphStore()
    _fire(graph, "22:30:30", "placed", run_id="sched-2026-11-30")
    assert cron_stage(graph, OK, True, RUN, _settings()) == (
        "2026-12-01T22:30:12Z - Succeeded",
        "good",
    )
    graph.merge_node(
        "DispatchFire",
        "bad",
        {"run_id": RUN, "started_at": "not a time", "action": "placed"},
    )
    assert cron_stage(graph, OK, True, RUN, _settings()) == (
        "2026-12-01T22:30:12Z - Succeeded · 1 fire · placed",
        "good",
    )
