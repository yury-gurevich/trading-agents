"""Direct execution, error exits and import closure of the status entrypoint.

Agent: tooling
Role: exercise the real main with in-memory graph and bot replacements.
External I/O: local subprocess and source reads; no network or actual .env.
"""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path
from typing import TYPE_CHECKING

import scripts.answer_status as script
from tests.image_closure import first_party_modules

from kernel import InMemoryGraphStore
from orchestration.tests.daily_brief_scenarios import seed_pair
from orchestration.tests.status_fakes import CHAT, FakeStatusTelegram, ask

if TYPE_CHECKING:
    import pytest

_ENV = {"POSTGRES_DSN": "x", "TELEGRAM_BOT_TOKEN": "t", "TELEGRAM_CHAT_ID": str(CHAT)}
_ROOT = Path(__file__).resolve().parents[1]


def _environment(monkeypatch: pytest.MonkeyPatch) -> None:
    for name, value in _ENV.items():
        monkeypatch.setenv(name, value)


def _wired(
    monkeypatch: pytest.MonkeyPatch, bot: FakeStatusTelegram
) -> InMemoryGraphStore:
    _environment(monkeypatch)
    graph = InMemoryGraphStore()
    seed_pair(graph)
    monkeypatch.setattr(script, "_live_graph", lambda: graph)
    monkeypatch.setattr(script, "TelegramClient", lambda **kwargs: bot)
    return graph


def test_the_script_runs_directly_and_names_what_it_lacks() -> None:
    """DSP-FAIL-06: direct invocation finds the repo and refuses missing inputs."""
    env = {
        key: value
        for key, value in os.environ.items()
        if key not in (*_ENV, "PYTHONPATH")
    }
    result = subprocess.run(
        [sys.executable, "scripts/answer_status.py", "--env-file", "missing.env"],
        cwd=_ROOT,
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 1
    assert (
        result.stderr.strip()
        == "error status: POSTGRES_DSN, TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID required"
    )
    assert result.stdout == ""


def test_a_chat_id_that_is_not_a_number_is_refused(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """DSP-FAIL-06: a nonnumeric chat id is refused before building any graph."""
    _wired(monkeypatch, FakeStatusTelegram())
    monkeypatch.setenv("TELEGRAM_CHAT_ID", "@operator")
    assert script.main(["--env-file", "missing.env"]) == 1
    assert (
        capsys.readouterr().err.strip()
        == "error status: TELEGRAM_CHAT_ID is not a chat id"
    )


def test_a_fire_prints_its_one_line_and_exits_0(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """DSP-IDN-06 / DSP-OBS-06: real main prints a successful fire's one line."""
    graph = _wired(monkeypatch, FakeStatusTelegram([ask(81)]))
    assert script.main(["--env-file", "missing.env"]) == 0
    captured = capsys.readouterr()
    assert captured.out.startswith("status read 1 updates: 1 asks answered")
    assert captured.err == ""
    assert graph.get_node("StatusRequest", "status-request:81") is not None


def test_an_error_line_goes_to_stderr_with_exit_1(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """DSP-FAIL-06: real main sends a failed-read line to stderr and exits 1."""
    _wired(monkeypatch, FakeStatusTelegram(fail="read"))
    assert script.main(["--env-file", "missing.env"]) == 1
    captured = capsys.readouterr()
    assert captured.err.startswith("error status read failed: telegram_400")
    assert captured.out == ""


def test_a_graph_that_fails_is_its_type_only(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """DSP-FAIL-06 / DSP-SEC-01: graph errors disclose type without message text."""
    _wired(monkeypatch, FakeStatusTelegram())

    def broken() -> InMemoryGraphStore:
        raise ConnectionError("synthetic dsn text 123.45")

    monkeypatch.setattr(script, "_live_graph", broken)
    assert script.main(["--env-file", "missing.env"]) == 1
    assert capsys.readouterr().err.strip() == "error status failed: ConnectionError"


def test_the_dispatcher_image_carries_everything_the_status_script_imports() -> None:
    """DSP-IDN-06: the image carries the status script's whole import closure."""
    modules = first_party_modules(("scripts/answer_status.py",))
    assert "scripts/answer_status.py" in modules
    dockerfile = (
        Path("orchestration/Dockerfile").read_text(encoding="utf-8").splitlines()
    )
    for path in modules:
        assert f"COPY {path} {path}" in dockerfile, path
