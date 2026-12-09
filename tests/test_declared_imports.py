"""Declared import checker proof for Sprint 306 (DL-344).

Agent: tooling
Role: pin repository declarations and both static import rules with synthetic cases.
External I/O: reads tracked repository sources; writes synthetic TOML under tmp_path.
"""

from __future__ import annotations

from pathlib import Path

import pytest
import scripts.declared_imports as di

ROOT = Path(__file__).resolve().parents[1]
PROJECT = """
[project]
dependencies = ["Pydantic_Settings>=2", "shared"]
[project.optional-dependencies]
llm = ["openai>=2", "shared"]
azure = ["azure-core>=1"]
[dependency-groups]
dev = ["psycopg[binary]>=3", {include-group = "tools"}, "shared"]
tools = ["tool_pkg>=1"]
"""


def test_the_repository_declares_every_import_it_makes() -> None:
    """P1: every tracked import is declared and all eight literal roots are read."""
    sources = di.tracked_sources(ROOT)
    assert {Path(p).parts[0] for p in sources} == {
        "kernel",
        "contracts",
        "agents",
        "orchestration",
        "surfaces",
        "scripts",
        "tests",
        "conftest.py",
    }
    assert (
        di.findings((ROOT / "pyproject.toml").read_text(encoding="utf-8"), sources)
        == []
    )


@pytest.mark.parametrize(
    ("package", "version"),
    [
        ("python-dotenv", "1.2.2"),
        ("azure-core", "1.41.0"),
        ("httpx", "0.28.1"),
        ("openai", "2.49.0"),
        ("requests", "2.34.2"),
    ],
)
def test_each_declaration_s306_adds_is_load_bearing(package: str, version: str) -> None:
    """P2: removing exactly one added declaration yields exactly its finding."""
    project = (ROOT / "pyproject.toml").read_text(encoding="utf-8")
    line = f'    "{package}>={version}",\n'
    assert project.count(line) == 1
    lines = di.findings(project.replace(line, ""), di.tracked_sources(ROOT))
    reason = (
        "CI imports it, but only extra llm names it"
        if package == "openai"
        else "named nowhere in pyproject.toml"
    )
    assert len(lines) == 1
    assert lines[0].startswith(f"{package}: {reason} (")
    assert "files, e.g. " in lines[0]


def test_tables_are_read_by_canonical_name_and_skip_group_includes() -> None:
    """U1: normalize names, discard extras brackets and skip include-group objects."""
    assert di.named(PROJECT) == {
        "pydantic-settings": frozenset({"project"}),
        "shared": frozenset({"project", "extra llm", "group dev"}),
        "openai": frozenset({"extra llm"}),
        "azure-core": frozenset({"extra azure"}),
        "psycopg": frozenset({"group dev"}),
        "tool-pkg": frozenset({"group tools"}),
    }


@pytest.mark.parametrize(
    ("module", "expected"),
    [
        ("azure.keyvault.secrets", "azure-keyvault-secrets"),
        ("azure.core.exceptions", "azure-core"),
        ("azure.servicebus.management", "azure-servicebus"),
        ("dotenv", "python-dotenv"),
        ("prometheus_client.parser", "prometheus-client"),
        ("Some_Pkg.sub", "some-pkg"),
    ],
)
def test_an_import_maps_to_its_distribution(module: str, expected: str) -> None:
    """U2: use the longest dotted table prefix, then canonical top-level fallback."""
    assert di.distribution(module) == expected


def test_where_an_import_sits_decides_whether_ci_runs_it() -> None:
    """U3: module and type-checking imports run; only non-test def imports defer."""
    source = (
        "import alpha\nif TYPE_CHECKING:\n    from beta import x\n"
        "async def f():\n    import gamma\n"
    )
    assert set(di.imports("scripts/worker.py", source)) == {
        di.Import("scripts/worker.py", "alpha", True),
        di.Import("scripts/worker.py", "beta", True),
        di.Import("scripts/worker.py", "gamma", False),
    }
    for path in ("tests/unit/a.py", "conftest.py", "x/test_a.py"):
        assert di.is_test_file(path)
        assert di.imports(path, "def f():\n    import openai\n") == [
            di.Import(path, "openai", True)
        ]
    assert not di.is_test_file("scripts/tests_helper.py")


@pytest.mark.parametrize(
    ("path", "source", "expected"),
    [
        (
            "scripts/a.py",
            "import openai",
            "openai: CI imports it, but only extra llm names it",
        ),
        ("scripts/a.py", "def f():\n    import openai", None),
        (
            "tests/a.py",
            "def f():\n    import openai",
            "openai: CI imports it, but only extra llm names it",
        ),
        (
            "scripts/a.py",
            "def f():\n    import absent",
            "absent: named nowhere in pyproject.toml",
        ),
        (
            "scripts/a.py",
            "from azure.core import x",
            "azure-core: CI imports it, but only extra azure names it",
        ),
        (
            "scripts/a.py",
            "import tool_pkg",
            "tool-pkg: CI imports it, but only group tools names it",
        ),
        ("scripts/a.py", "import pydantic_settings", None),
        ("scripts/a.py", "import psycopg", None),
    ],
)
def test_findings_name_each_rule(path: str, source: str, expected: str | None) -> None:
    """U4: enforce declaration and CI tables separately, naming the offending file."""
    lines = di.findings(PROJECT, {path: source})
    assert lines == ([] if expected is None else [f"{expected} (1 files, e.g. {path})"])


def test_local_stdlib_future_and_relative_imports_are_not_third_party() -> None:
    """U5: ignore stdlib, future, first-party packages, local stems and relatives."""
    sources = {
        "scripts/vocab.py": "from __future__ import annotations\nimport os",
        "scripts/consumer.py": (
            "import vocab, kernel.x, contracts.x, agents.x, orchestration.x, "
            "surfaces.x\n"
            "from . import y\nfrom .r import s\nimport conftest\n"
            "from scripts import z\nfrom tests import q"
        ),
        "conftest.py": "",
    }
    assert di.findings(PROJECT, sources) == []


def test_an_empty_file_list_is_an_error_not_a_pass(tmp_path: Path) -> None:
    """U6: a non-repository cannot silently prove an empty set of imports."""
    with pytest.raises(RuntimeError, match="listed no Python file"):
        di.tracked_sources(tmp_path)


def test_main_prints_and_exits_on_findings(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """U7: CLI prints findings and exit 1, or exactly the success line and exit 0."""
    (tmp_path / "pyproject.toml").write_text(PROJECT, encoding="utf-8")
    monkeypatch.setattr(di, "ROOT", tmp_path)
    sources = {"scripts/a.py": "import absent"}
    monkeypatch.setattr(di, "tracked_sources", lambda _root: sources)
    assert di.main() == 1
    assert (
        capsys.readouterr().out
        == "absent: named nowhere in pyproject.toml (1 files, e.g. scripts/a.py)\n"
        "1 undeclared\n"
    )
    sources.clear()
    assert di.main() == 0
    assert capsys.readouterr().out == "every import is declared\n"
