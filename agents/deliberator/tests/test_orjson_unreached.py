"""The served debate turn never calls orjson, the premise of DL-346's acceptance.

Agent: deliberator
Role: run every recorded turn with orjson's decoder and encoder made to fail, and
      prove no first-party module imports orjson.
External I/O: reads the committed fixture and the source trees; no model calls.

DSPy imports orjson when it loads, so the deliberator image carries it. Its three
open advisories (DL-346) are reachable only through `orjson.loads` and
`orjson.dumps`. If a DSPy upgrade or a change here routes a served turn through
either, these tests fail and the acceptance in
`scripts/dependency_audit_baseline.py` must be re-read.
"""

from __future__ import annotations

import ast
from pathlib import Path
from typing import Any

import pytest
from dspy.primitives import base_module  # type: ignore[import-untyped]

from agents.deliberator.tests.dspy_fixtures import (
    MAIN,
    Client,
    answer_for,
    request_for,
    served,
)

# The orjson module DSPy itself imported: patching it is patching what DSPy calls.
_ORJSON = base_module.orjson
_ROOT = Path(__file__).resolve().parents[3]
_TREES = ("kernel", "contracts", "agents", "orchestration", "surfaces", "scripts")


def _id(case: dict[str, Any]) -> str:
    return f"{case['role']}-{case['user_case']}-{case['answer']}"


def _outcome(agent: Any, request: Any) -> dict[str, Any]:
    try:
        return dict(agent.debate_turn(request).turn.model_dump(mode="json"))
    except Exception as exc:
        return {"raised": type(exc).__name__, "text": str(exc)}


@pytest.mark.parametrize("case", MAIN["cases"], ids=_id)
def test_a_served_turn_never_calls_orjson(
    case: dict[str, Any], monkeypatch: pytest.MonkeyPatch
) -> None:
    """Every recorded turn keeps main's outcome with orjson's calls failing."""
    calls: list[str] = []

    def trip(name: str) -> Any:
        def tripped(*_args: object, **_kwargs: object) -> Any:
            calls.append(name)
            raise AssertionError(f"orjson.{name} reached from a served turn")

        return tripped

    monkeypatch.setattr(_ORJSON, "loads", trip("loads"))
    monkeypatch.setattr(_ORJSON, "dumps", trip("dumps"))
    client = Client(answer_for(case["answer"]))
    agent, _ = served(case["role"], client)
    assert _outcome(agent, request_for(case)) == case["outcome"]
    assert calls == []


def _imports_orjson(path: Path) -> bool:
    tree = ast.parse(path.read_text("utf-8"), filename=str(path))
    for node in ast.walk(tree):
        if isinstance(node, ast.Import) and any(
            alias.name.split(".")[0] == "orjson" for alias in node.names
        ):
            return True
        module = (node.module or "") if isinstance(node, ast.ImportFrom) else ""
        if module.split(".")[0] == "orjson":
            return True
    return False


def test_no_first_party_module_imports_orjson() -> None:
    """Only DSPy brings orjson in: no module of ours names it."""
    files = [p for tree in _TREES for p in (_ROOT / tree).rglob("*.py")]
    assert files, "no source files found: the scan read nothing"
    found = [p.relative_to(_ROOT).as_posix() for p in files if _imports_orjson(p)]
    assert found == []
