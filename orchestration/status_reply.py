"""The reply to the operator's `/status`: the newest scheduled run's brief, as of now.

Agent: orchestration
Role: name the newest scheduled run, whether its brief went out, and its brief as it
      reads now (DSP-OUT-11); send and write nothing.
External I/O: reads the injected GraphStore.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from typing import TYPE_CHECKING

from contracts.provider import RUN_REQUEST_LABEL
from orchestration.daily_brief import BRIEF_SENT_AT, preview_brief
from orchestration.daily_brief_fills import parse_instant
from orchestration.daily_brief_text import BriefDataError, local_stamp

if TYPE_CHECKING:
    from datetime import datetime

    from kernel import GraphStore

_PREFIX = "run-request:sched-"
NO_RUN = "Status: no scheduled run yet."


@dataclass(frozen=True)
class Reply:
    """The text to send, and the run it is about (none before the first run)."""

    text: str
    run_id: str | None
    outcome: str  # "answered", "no-run" or "compose-failed"


def status_reply(graph: GraphStore, *, now: datetime, timezone: str) -> Reply:
    """Return the reply for an ask at *now*, in the operator's *timezone*."""
    newest = newest_run_id(graph, now.date())
    if newest is None:
        return Reply(NO_RUN, None, "no-run")
    request = graph.get_node(RUN_REQUEST_LABEL, f"run-request:{newest}")
    sent = parse_instant(request.props.get(BRIEF_SENT_AT)) if request else None
    state = f"briefed {local_stamp(sent, timezone)}" if sent else "not briefed yet"
    head = f"Status: the latest scheduled run, {newest}, {state}."
    try:
        brief = preview_brief(graph, newest, now=now, timezone=timezone)
    except BriefDataError as exc:  # the message names a field, never its value
        return Reply(
            f"{head}\nIts brief could not be composed ({exc}).",
            newest,
            "compose-failed",
        )
    return Reply(f"{head}\n{brief}" if brief else head, newest, "answered")


def newest_run_id(graph: GraphStore, today: date) -> str | None:
    """The scheduled run with the latest session on or before *today*, if any."""
    days = []
    for node in graph.list_nodes(RUN_REQUEST_LABEL):
        if not node.key.startswith(_PREFIX):
            continue
        try:
            day = date.fromisoformat(node.key.removeprefix(_PREFIX))
        except ValueError:
            continue
        if day <= today:
            days.append(day)
    return f"sched-{max(days).isoformat()}" if days else None
