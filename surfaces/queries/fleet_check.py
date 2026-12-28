"""Read-only fleet-readiness alert shared by the dashboard banner and status answers.

Agent: surfaces
Role: project dispatcher holds and master fleet-check failures for operators.
External I/O: reads the injected GraphStore only.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from orchestration.fleet_readiness import fleet_readiness, is_active_run_hold
from orchestration.packs.trading_run_postures import (
    degradable_agent_types,
    failures_hold_buys,
)

if TYPE_CHECKING:
    from datetime import datetime

    from kernel import GraphStore

_HELD = "Tonight's run is held \N{EM DASH} the fleet check is failing"
_HELD_UNKNOWN = "Tonight's run is held \N{EM DASH} no recent fleet check"
_FAILING = "Tonight's run will be held unless the next fleet check passes"
_DEGRADED = "Tonight's run will place no new buys unless the next fleet check passes"
_DEGRADED_BUYS = "Tonight's run trades as usual \N{EM DASH} the fleet check is failing"

#: How long a failed fleet check stays true. The master checks only inside its
#: daily scale window (20:25-00:30 UTC), so the last result stands until the next
#: window's first check, up to ~20 hours later; a day bounds it (DL-213).
LAST_CHECK_HORIZON_MINUTES = 1440


def readiness_override(
    graph: GraphStore, *, now: datetime, max_age_minutes: int
) -> dict[str, object] | None:
    """Return the operator-facing readiness problem, when one is current.

    It describes the fleet *now* and tonight's run, never the selected run, so the
    dashboard shows it as a page banner rather than inside that run's verdict.
    """
    active_holds = [
        node for node in graph.list_nodes("RunHold") if is_active_run_hold(node)
    ]
    if active_holds:
        hold = max(active_holds, key=lambda node: str(node.props.get("as_of", "")))
        failures = _failures(hold.props)
        unknown = hold.props.get("readiness_state") == "unknown"
        headline = _HELD_UNKNOWN if unknown else _HELD
        return _alert("held", headline, failures, "")

    readiness = fleet_readiness(
        graph,
        now=now,
        max_age_minutes=max_age_minutes,
        degradable_agents=degradable_agent_types(),
    )
    if readiness.state == "failing":
        return _alert("failing", _FAILING, readiness.failures, readiness.checked_at)
    if readiness.state == "degraded":
        held = failures_hold_buys(readiness.failures)
        headline = _DEGRADED if held else _DEGRADED_BUYS
        alert = _alert("degraded", headline, readiness.failures, readiness.checked_at)
        return alert | {"buys_held": held}
    return None


def _alert(
    state: str, headline: str, failures: tuple[str, ...], checked_at: str
) -> dict[str, object]:
    problems = problem_lines(failures)
    first = problems[0] if problems else "no failure detail recorded"
    return {
        "state": state,
        "summary": f"{headline}: {first}",
        "headline": headline,
        "problems": problems,
        "checked_at": checked_at,
        "failures": list(failures),
    }


def mark_refused_agents(
    graph: GraphStore, agents: list[dict[str, object]], *, now: datetime
) -> int:
    """Tag each agent row the latest failing fleet check names; return the count.

    Activation rows record what happened on the selected run; this records what
    the master found since, so "active" never stands alone over a refused agent.
    """
    readiness = fleet_readiness(
        graph,
        now=now,
        max_age_minutes=LAST_CHECK_HORIZON_MINUTES,
        degradable_agents=degradable_agent_types(),
    )
    if readiness.state not in {"failing", "degraded"}:
        return 0
    refused: dict[str, str] = {}
    for failure in readiness.failures:
        parts = failure.split(":")
        if len(parts) >= 4:
            refused.setdefault(parts[1], f"{parts[2]} {_reason(parts[3:])}")
    for row in agents:
        if row.get("agent") in refused:
            row["check"] = refused[str(row["agent"])]
    return sum(1 for row in agents if "check" in row)


def problem_lines(failures: tuple[str, ...]) -> list[str]:
    """Group `<kind>:<agent>:<check>:<reason>` failures into one line per cause.

    Four agents refused on the same credential read as one cause naming four
    agents, not four machine strings. An unparseable failure passes through.
    """
    grouped: dict[tuple[str, str], list[str]] = {}
    raw: list[str] = []
    for failure in failures:
        parts = failure.split(":")
        if len(parts) < 4:
            raw.append(failure)
            continue
        agent, check = parts[1], parts[2]
        grouped.setdefault((check, _reason(parts[3:])), []).append(agent)
    lines = [
        f"{check} {reason} \N{EM DASH} {len(agents)} "
        f"agent{'s' if len(agents) != 1 else ''} can't start: {', '.join(agents)}"
        for (check, reason), agents in grouped.items()
    ]
    return lines + raw


def _reason(parts: list[str]) -> str:
    last = parts[-1]
    return (
        f"answered HTTP {last[5:]}" if last.startswith("http_") else f"failed: {last}"
    )


def _failures(props: object) -> tuple[str, ...]:
    if not hasattr(props, "get"):
        return ()
    value = props.get("failures", ())
    return (
        tuple(str(item) for item in value) if isinstance(value, (list, tuple)) else ()
    )
