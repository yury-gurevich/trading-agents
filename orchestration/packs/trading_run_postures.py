"""Trading-pack declarations for run postures.

Agent: orchestration
Role: load baked trading posture data without hard-coding trading agent names.
External I/O: reads the packaged JSON resource.
"""

from __future__ import annotations

import json
from importlib import resources
from typing import TYPE_CHECKING, cast

if TYPE_CHECKING:
    from collections.abc import Iterable, Mapping


def degradable_agent_types() -> frozenset[str]:
    """Return agent types the trading pack permits a degraded run to omit."""
    return frozenset(_agent_rows())


def failures_hold_buys(failures: Iterable[str]) -> bool:
    """Return whether a failed agent is one whose loss holds the run's buys.

    Only a row that says ``"holds_buys": false`` frees them: an agent with no row, or
    whose row does not say, holds them.
    """
    rows = _agent_rows()
    return any(
        rows.get(agent, {}).get("holds_buys") is not False
        for agent in (failure.split(":", 2)[1] for failure in failures)
    )


def _agent_rows() -> dict[str, Mapping[str, object]]:
    raw = resources.files(__package__).joinpath("trading_run_postures.json").read_text()
    data = json.loads(raw)
    postures = cast("dict[str, object]", data.get("postures", {}))
    degraded = cast("dict[str, object]", postures.get("degraded", {}))
    rows = degraded.get("degradable_agents", ())
    if not isinstance(rows, list):
        return {}
    return {
        str(row["agent_type"]): row
        for row in rows
        if isinstance(row, dict) and isinstance(row.get("agent_type"), str)
    }
