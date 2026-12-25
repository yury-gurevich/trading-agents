"""LightGBM's accepted advisory keeps its two premises (DL-349, CVE-2026-92786).

Agent: tooling
Role: hold that no agent image installs LightGBM and no first-party module asks a
    booster for SHAP values, the only call the advisory's crafted model reaches.
External I/O: reads tracked Dockerfiles and first-party source.
"""

from __future__ import annotations

from pathlib import Path

import pytest
from scripts.check_dependency_audit import tracked_dockerfiles
from scripts.dependency_audit_baseline import ACCEPTED
from scripts.dependency_audit_rules import evaluate, extras_installed_by

ROOT = Path(__file__).resolve().parents[1]
PACKAGES = ("kernel", "contracts", "agents", "orchestration", "surfaces", "scripts")
SHAP_ARGUMENTS = ("pred_contrib", "predict_contrib")
LIGHTGBM = tuple(entry for entry in ACCEPTED if entry.package == "lightgbm")
REPORT = {
    "dependencies": [
        {
            "name": "lightgbm",
            "version": "4.7.0",
            "vulns": [{"id": "CVE-2026-92786", "aliases": [], "fix_versions": []}],
        }
    ]
}


def _shap_callers(root: Path) -> list[str]:
    return [
        path.relative_to(root).as_posix()
        for package in PACKAGES
        for path in sorted((root / package).rglob("*.py"))
        if any(name in path.read_text(encoding="utf-8") for name in SHAP_ARGUMENTS)
    ]


def test_no_tracked_image_installs_lightgbm() -> None:
    dockerfiles = tracked_dockerfiles(ROOT)

    errors, notes = evaluate(REPORT, dockerfiles, accepted=LIGHTGBM)

    assert len(LIGHTGBM) == 1
    assert "forecaster" not in extras_installed_by(dockerfiles)
    assert errors == []
    assert f"installed by 0 of {len(dockerfiles)} Dockerfiles" in notes[0]


@pytest.mark.parametrize(
    "command",
    [
        "RUN uv sync --frozen --extra forecaster --no-dev",
        "RUN uv sync --frozen --extra runtime \\\n    --extra=forecaster --no-dev",
    ],
)
def test_an_image_that_installs_it_voids_the_acceptance(command: str) -> None:
    errors, notes = evaluate(
        REPORT, {"agents/forecaster/Dockerfile": command}, accepted=LIGHTGBM
    )

    assert notes == []
    assert len(errors) == 1
    assert "agents/forecaster/Dockerfile" in errors[0]
    assert "reaches a deployed container" in errors[0]


def test_no_first_party_module_asks_for_shap_values(tmp_path: Path) -> None:
    assert _shap_callers(ROOT) == []

    planted = tmp_path / "scripts" / "explain.py"
    planted.parent.mkdir()
    planted.write_text("booster.predict(x, pred_contrib=True)", encoding="utf-8")
    assert _shap_callers(tmp_path) == ["scripts/explain.py"]
