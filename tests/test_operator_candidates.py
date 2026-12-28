"""Cross-agent activation tests for the operator's declared LLM candidates.

Agent: integration
Role: prove candidate probes, handover and operator settings agree.
External I/O: local pack reads; credentials, transport and graph are injected fixtures.
"""

from __future__ import annotations

import pytest

from agents.master.credential_test import ActivationRefused
from agents.master.tests.candidate_testkit import FIRST, SECOND, world
from agents.operator.settings import OperatorSettings


@pytest.mark.parametrize(("first", "chosen"), [(200, FIRST), (429, SECOND)])
def test_the_operator_starts_on_the_first_vendor_that_works(
    first: int, chosen: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    """MST-OUT-05 / MST-FAIL-08 / OPR-DEP-01: use the proven startup candidate."""
    fixture = world(first=first)
    reply = fixture.activate("operator")

    assert fixture.labels() == [FIRST, SECOND]
    assert "ANTHROPIC_API_KEY" in reply.config
    assert ("OPENAI_API_KEY" in reply.config) is (first == 200)
    assert fixture.graph.list_nodes("Escalation") == ()
    fleet = fixture.fleet()
    assert fleet.passed
    assert fleet.failures == ()

    for key in ("OPERATOR_LLM_PROVIDER", "OPERATOR_MODEL", "OPERATOR_EFFORT"):
        monkeypatch.delenv(key, raising=False)
    for key, value in reply.config.items():
        monkeypatch.setenv(key, value)
    settings = OperatorSettings(_env_file=None)

    assert (
        settings.llm_provider,
        settings.resolved_model,
        settings.resolved_effort,
    ) == tuple(chosen.split("/"))


def test_both_vendors_refused_still_refuses_the_operator() -> None:
    """MST-NEV-06 / MST-FAIL-08: two definitive refusals escalate and fail readiness."""
    fixture = world(first=429, second=400)

    with pytest.raises(ActivationRefused):
        fixture.activate("operator")

    assert fixture.labels() == [FIRST, SECOND]
    assert len(fixture.graph.list_nodes("Escalation")) == 1
    fleet = fixture.fleet()
    assert not fleet.passed
    assert any(failure.agent_type == "operator" for failure in fleet.failures)
