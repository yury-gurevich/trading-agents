"""The crash loop of an app the master refused: one kind of failure, told once a run.

Agent: orchestration
Role: find the alarms an open credential escalation explains, word them as one kind
    of failure, and join the repeats to the read that told this run's first (DL-347).
External I/O: reads the injected GraphStore; adds `TOLD` edges to it.

The master refuses an app whose required credential fails its test, writes one
`Escalation` per attempt and answers 422. The app exits, and the platform restarts it
for as long as the fleet is up. Every restart is the same fact, so the operator is
told of it once a run, under its cause. An alarm this module cannot tie to a refusal
is left exactly as it was.
"""

from __future__ import annotations

from datetime import UTC, timedelta
from typing import TYPE_CHECKING

from orchestration.container_events import EXIT_ERROR, PROVISION_FAILED, START_FAILED
from orchestration.container_sensor_graph import SENSOR_READ, TOLD
from orchestration.daily_brief_fills import parse_instant

if TYPE_CHECKING:
    from collections.abc import Mapping, Sequence
    from datetime import datetime

    from kernel import GraphStore, Node

    Refusals = dict[str, list[tuple[datetime, str]]]

ESCALATION = "Escalation"
# A restart waits at most five minutes: 457 of 457 crash alarms came at most 295 s after
# their app's latest refusal (2026-12-10 to 12-18).
REFUSAL_WINDOW = timedelta(minutes=10)
REFUSED_ANSWER = "HTTP Error 422"  # the master's answer, as the app's last line has it
_RESTARTED = "Persistent Failure to start container"  # an image-pull failure says more
_REFUSED_EXIT = 1
TOLD_ONCE = "the master has escalated it; its restarts are not told again this run"


def open_refusals(graph: GraphStore) -> Refusals:
    """Return each app's refused activations still open: when, and which credentials."""
    found: Refusals = {}
    for node in graph.list_nodes(ESCALATION):
        at = parse_instant(node.props.get("created_at"))
        failed = node.props.get("failed_credentials")
        if at is None or not isinstance(failed, list | tuple) or not failed:
            continue
        if node.props.get("resolution_status") == "resolved":
            continue
        app = str(node.props.get("agent_type", "")).replace("_", "-")
        names = ", ".join(sorted(str(name) for name in failed))
        found.setdefault(app, []).append((at, names))
    return found


def refused_credentials(fact: Mapping[str, object], refusals: Refusals) -> str:
    """Name the refused credentials that explain this alarm; ``""`` when none does."""
    at = parse_instant(fact.get("occurred_at"))
    if at is None or not _is_restart(fact):
        return ""
    before = [
        refusal
        for refusal in refusals.get(str(fact.get("app", "")), [])
        if refusal[0] <= at <= refusal[0] + REFUSAL_WINDOW
    ]
    return max(before)[1] if before else ""


def worded(
    facts: Sequence[Mapping[str, object]], refusals: Refusals
) -> list[Mapping[str, object]]:
    """Give every alarm a refusal explains that cause's words; keep the rest as is."""
    return [
        {
            **fact,
            "words": f"stopped by a refused {names} credential",
            "error_line": TOLD_ONCE,
        }
        if (names := refused_credentials(fact, refusals))
        else fact
        for fact in facts
    ]


def join_told(
    graph: GraphStore, alarms: Sequence[Node], refusals: Refusals, until: datetime
) -> list[Node]:
    """Join each alarm whose refusal this run already told to the read that told it.

    Returns the alarms still to tell. One run's fires share one UTC date, so a read
    of ``until``'s date is of this run.
    """
    causes = [refused_credentials(node.props, refusals) for node in alarms]
    if not any(causes):
        return list(alarms)
    told = _told_causes(graph, refusals, until)
    left: list[Node] = []
    for node, names in zip(alarms, causes, strict=True):
        read = told.get((str(node.props.get("app")), names)) if names else None
        if read is None:
            left.append(node)
        else:
            graph.add_edge(read, node, TOLD)
    return left


def _told_causes(
    graph: GraphStore, refusals: Refusals, until: datetime
) -> dict[tuple[str, str], Node]:
    told: dict[tuple[str, str], Node] = {}
    for read in graph.list_nodes(SENSOR_READ):
        ended = parse_instant(read.props.get("read_until"))
        if ended is None or ended.astimezone(UTC).date() != until.date():
            continue
        for node in graph.descendants(read, max_depth=1, edge_types={TOLD}):
            names = refused_credentials(node.props, refusals)
            told.setdefault((str(node.props.get("app")), names), read)
    return told


def _is_restart(fact: Mapping[str, object]) -> bool:
    line = str(fact.get("error_line") or "")
    if line and REFUSED_ANSWER not in line:
        return False  # the app's own last line gives another cause
    kind = fact.get("kind")
    if kind == START_FAILED:
        return str(fact.get("message", "")).startswith(_RESTARTED)
    if kind == EXIT_ERROR:
        return fact.get("exit_code") == _REFUSED_EXIT
    return kind == PROVISION_FAILED
