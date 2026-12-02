"""Dashboard fleet panel: the cron stage, read from Azure and from the run's fires.

Agent: surfaces
Role: SRF-OUT-10 (DL-334): the cron stage shows the job's execution as Azure reports it
      and, from the graph, the dispatcher's fires for the run: how many, the one that
      placed it (or, if none did, the first that held it) in the operator's time, and
      how many failed. A run with no fire record reads as it did before.
External I/O: injected GraphStore reads only.
"""

from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING
from zoneinfo import ZoneInfo

from orchestration.dispatch_fire import FAILED, FIRE_LABEL

if TYPE_CHECKING:
    from kernel import GraphStore, Node
    from surfaces.dashboard.azure_port import AzureRow
    from surfaces.dashboard.settings import DashboardSettings


def cron_stage(
    graph: GraphStore,
    execution: AzureRow | None,
    available: bool,
    run_id: str,
    settings: DashboardSettings,
) -> tuple[str, str]:
    """Return the cron stage's detail and status."""
    detail = _execution_detail(execution)
    status = _job_status(execution, available)
    fires = sorted(
        (
            node
            for node in graph.list_nodes(FIRE_LABEL)
            if node.props.get("run_id") == run_id
        ),
        key=lambda node: str(node.props.get("started_at", "")),
    )
    if not fires:
        return detail, status
    parts = [detail, f"{len(fires)} fire" + ("" if len(fires) == 1 else "s")]
    placed = next((node for node in fires if _placed(node)), None)
    held = next((node for node in fires if node.props.get("action") == "held"), None)
    if placed is not None:
        parts.append("placed" + _when(placed, "at", settings))
    elif held is not None:
        parts.append("held" + _when(held, "from", settings))
    failed = sum(node.props.get("action") == FAILED for node in fires)
    if failed:
        parts.append(f"{failed} failed")
    if status == "idle" and placed is not None:
        status = "good"  # the graph proves what Azure could not be asked
    if failed and status == "good":
        status = "warn"
    return " · ".join(parts), status


def _placed(node: Node) -> bool:
    return "placed" in (node.props.get("action"), node.props.get("listen_action"))


def _when(node: Node, word: str, settings: DashboardSettings) -> str:
    try:
        started = datetime.fromisoformat(str(node.props.get("started_at", "")))
        local = started.astimezone(ZoneInfo(settings.operator_timezone))
    except (TypeError, ValueError):
        return ""  # a time that cannot be read is left out, never guessed
    return f" {word} {local:%H:%M} {settings.operator_timezone.rsplit('/', 1)[-1]}"


def _execution_detail(row: AzureRow | None) -> str:
    if row is None:
        return "Azure job data unavailable"
    return f"{row.get('start_time', '')} - {row.get('status', 'unknown')}"


def _job_status(row: AzureRow | None, available: bool) -> str:
    if not available or row is None:
        return "idle"
    return "good" if row.get("status") == "Succeeded" else "crit"
