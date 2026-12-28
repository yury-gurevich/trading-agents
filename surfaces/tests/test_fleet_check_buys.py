"""Fleet-check buy-hold display tests.

Agent: surfaces
Role: prove the banner and next dispatch note convey the degraded buy policy.
External I/O: local pack and static file reads; no external services.
"""

from __future__ import annotations

from pathlib import Path

import pytest

from kernel import InMemoryGraphStore
from orchestration.tests.scheduled_dispatch_human_helpers import NOW, preflight
from surfaces.queries.fleet_check import readiness_override

_FREE = "Tonight's run trades as usual — the fleet check is failing"
_HELD = "Tonight's run will place no new buys unless the next fleet check passes"


@pytest.mark.parametrize(
    ("agents", "held", "headline"),
    [
        (("operator",), False, _FREE),
        (("deliberator-manager",), True, _HELD),
        (("operator", "deliberator-manager"), True, _HELD),
    ],
)
def test_the_alert_says_what_the_run_will_do(
    agents: tuple[str, ...], held: bool, headline: str
) -> None:
    """DSP-OUT-04: the degraded alert carries the same policy as the dispatcher."""
    graph = InMemoryGraphStore()
    failures = tuple(
        f"unrecoverable:{agent}:openai:unrecoverable:http_429" for agent in agents
    )
    preflight(graph, passed=False, failures=failures)

    alert = readiness_override(graph, now=NOW, max_age_minutes=70)

    assert alert is not None
    assert alert["state"] == "degraded"
    assert alert["headline"] == headline
    assert alert["buys_held"] is held
    assert str(alert["summary"]).startswith(headline)


def test_the_next_fire_note_reads_the_same_field() -> None:
    """DSP-OUT-04: the next-fire note uses the declared field for degraded runs."""
    script = Path(__file__).resolve().parents[1] / "dashboard/static/verdict.js"
    body = (
        script.read_text(encoding="utf-8")
        .split("function readinessSuffix(readiness) {", 1)[1]
        .split("\n  }", 1)[0]
    )

    assert 'if (readiness.state !== "degraded") return " — will be held";' in body
    assert "readiness.buys_held === false" in body
    assert '" — trades as usual"' in body
    assert '" — no new buys"' in body
