"""Every package the code imports is named in pyproject.toml (S306, DL-344).

Agent: tooling
Role: find each third-party import that resolves only because another package
      depends on it, and each one CI runs that only an extra names.
External I/O: reads pyproject.toml and the tracked Python files (git ls-files);
writes findings to stdout. Run: uv run python -m scripts.declared_imports

CI installs the project's dependencies and the dev group (`uv sync --frozen`).
A package present only as another's dependency leaves with that package's next
release, as `httpx` did when DSPy 3.5 dropped LiteLLM and OpenAI. Read
statically, so every venv gets one answer; `importlib` imports are not seen.
"""

from __future__ import annotations

import ast
import re
import sys
import tomllib
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple

from scripts.worktree_git import git

if TYPE_CHECKING:
    from collections.abc import Mapping

ROOT = Path(__file__).resolve().parents[1]
FIRST_PARTY = ("kernel", "contracts", "agents", "orchestration", "surfaces")
#: The trees `make ci` holds to its size limit, and the conftest pytest loads.
SCOPE = (*FIRST_PARTY, "scripts", "tests", "conftest.py")
#: Import names whose distribution is called otherwise; the longest prefix wins.
_RENAMED = (
    ("azure.core", "azure-core"),
    ("azure.identity", "azure-identity"),
    ("azure.keyvault.secrets", "azure-keyvault-secrets"),
    ("azure.servicebus", "azure-servicebus"),
    ("dotenv", "python-dotenv"),
    ("prometheus_client", "prometheus-client"),
    ("pydantic_settings", "pydantic-settings"),
)
DISTRIBUTION_OF = dict(_RENAMED)
#: The tables `uv sync --frozen` installs in CI.
CI_TABLES = frozenset({"project", "group dev"})
_NAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]*")


class Import(NamedTuple):
    """One import statement: where it is, what it names, whether CI runs it."""

    path: str
    module: str
    runs_in_ci: bool


def canonical(name: str) -> str:
    """Normalise a distribution name as packaging does (PEP 503)."""
    return re.sub(r"[-_.]+", "-", name).lower()


def named(pyproject: str) -> dict[str, frozenset[str]]:
    """Map each distribution pyproject.toml names to the tables naming it."""
    data = tomllib.loads(pyproject)
    project, groups = data["project"], data.get("dependency-groups", {})
    tables = {"project": project["dependencies"]}
    tables |= {
        f"extra {k}": v for k, v in project.get("optional-dependencies", {}).items()
    }
    tables |= {f"group {k}": v for k, v in groups.items()}
    found: dict[str, set[str]] = {}
    for table, reqs in tables.items():
        for req in reqs:
            match = _NAME.match(req) if isinstance(req, str) else None
            if match:
                found.setdefault(canonical(match.group()), set()).add(table)
    return {name: frozenset(where) for name, where in found.items()}


def distribution(module: str) -> str:
    """The distribution an import name comes from."""
    parts = module.split(".")
    for size in range(len(parts), 0, -1):
        if (prefix := ".".join(parts[:size])) in DISTRIBUTION_OF:
            return DISTRIBUTION_OF[prefix]
    return canonical(parts[0])


def is_test_file(path: str) -> bool:
    """A file pytest collects or loads: CI runs every line of it."""
    *dirs, name = Path(path).parts
    return "tests" in dirs or name.startswith("test_") or name == "conftest.py"


def imports(path: str, source: str) -> list[Import]:
    """Every absolute import in one file; one inside a def runs only when called."""
    tree = ast.parse(source, filename=path)
    defs = (
        n
        for n in ast.walk(tree)
        if isinstance(n, ast.FunctionDef | ast.AsyncFunctionDef)
    )
    deferred = {id(node) for fn in defs for node in ast.walk(fn)}
    test_file = is_test_file(path)
    found: list[Import] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            modules = [alias.name for alias in node.names]
        elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
            modules = [node.module]
        else:
            continue
        runs = test_file or id(node) not in deferred
        found.extend(Import(path, module, runs) for module in modules)
    return found


def _verdict(
    where: frozenset[str], items: list[Import]
) -> tuple[str, list[str]] | None:
    """Why a distribution fails, and the files that show it; None when it passes."""
    if not where:
        return "named nowhere in pyproject.toml", sorted({i.path for i in items})
    in_ci = sorted({i.path for i in items if i.runs_in_ci})
    if in_ci and not where & CI_TABLES:
        return f"CI imports it, but only {', '.join(sorted(where))} names it", in_ci
    return None


def findings(pyproject: str, sources: Mapping[str, str]) -> list[str]:
    """One line per distribution imported but not named where it must be."""
    tables = named(pyproject)
    local = {*FIRST_PARTY, "scripts", "tests", *(Path(p).stem for p in sources)}
    by_dist: dict[str, list[Import]] = {}
    for path, source in sources.items():
        for item in imports(path, source):
            top = item.module.split(".")[0]
            if top in sys.stdlib_module_names or top in local or top == "__future__":
                continue
            by_dist.setdefault(distribution(item.module), []).append(item)
    lines = []
    for dist, items in sorted(by_dist.items()):
        verdict = _verdict(tables.get(dist, frozenset()), items)
        if verdict:
            reason, paths = verdict
            shown = ", ".join(paths[:3])
            lines.append(f"{dist}: {reason} ({len(paths)} files, e.g. {shown})")
    return lines


def tracked_sources(root: Path) -> dict[str, str]:
    """The tracked Python files in scope, by repository path; none is an error."""
    listed = git("ls-files", "--", *SCOPE, cwd=root).split()
    listed = [path for path in listed if path.endswith(".py")]
    if not listed:
        raise RuntimeError(f"git ls-files listed no Python file under {root}")
    return {path: (root / path).read_text(encoding="utf-8") for path in listed}


def main() -> int:
    """Print each finding; exit 1 when there is any."""
    pyproject = (ROOT / "pyproject.toml").read_text(encoding="utf-8")
    lines = findings(pyproject, tracked_sources(ROOT))
    for line in lines:
        print(line)
    print(f"{len(lines)} undeclared" if lines else "every import is declared")
    return 1 if lines else 0


if __name__ == "__main__":  # pragma: no cover - CLI entrypoint
    sys.exit(main())
