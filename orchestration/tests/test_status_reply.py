"""Scheduled-run selection and safe composition failure for status replies.

Agent: orchestration
Role: prove latest-session selection and field-only error wording.
External I/O: none; reads an in-memory graph.
"""

from datetime import date

from kernel import InMemoryGraphStore
from orchestration.status_reply import newest_run_id, status_reply
from orchestration.tests.daily_brief_fixtures import DAY, at, seed_run


def test_the_newest_run_is_the_latest_scheduled_session_not_after_today() -> None:
    """DSP-OUT-11: only scheduled sessions on or before today may be newest."""
    graph = InMemoryGraphStore()
    for run in (
        "sched-2026-09-24",
        "sched-2026-09-23",
        "verify-2026-09-25",
        "sched-not-a-date",
        "sched-2026-09-26",
    ):
        graph.merge_node("RunRequest", f"run-request:{run}", {})
    assert newest_run_id(graph, DAY) == "sched-2026-09-24"
    assert newest_run_id(graph, date(2026, 9, 22)) is None


def test_a_brief_that_cannot_be_composed_is_named_by_its_field() -> None:
    """DSP-OUT-11: a malformed brief names the field, never its stored value."""
    graph = InMemoryGraphStore()
    seed_run(graph, pm_created="not-a-time")
    reply = status_reply(graph, now=at(23, 40), timezone="UTC")
    assert reply.text == (
        "Status: the latest scheduled run, sched-2026-09-25, not briefed yet.\n"
        "Its brief could not be composed (PMRun.created_at)."
    )
    assert reply.run_id == "sched-2026-09-25"
    assert reply.outcome == "compose-failed"
