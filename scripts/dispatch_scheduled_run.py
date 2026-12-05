"""Scheduled dispatcher entrypoint for Container Apps Jobs.

Agent: tooling
Role: load environment, require PostgreSQL, and place or skip today's RunRequest; while
      the run is held, stay on the operator's bot until shortly before the next fire
      (DSP-TRG-05); stop or start the fleet (DSP-TRG-08); then record what the fire
      did (DSP-OBS-05).
External I/O: environment, PostgreSQL graph, stdout/stderr.

Run it:
  PYTHONPATH=. python scripts/dispatch_scheduled_run.py
  PYTHONPATH=. python scripts/dispatch_scheduled_run.py --as-of 2026-07-04
"""

from __future__ import annotations

import argparse
import os
import sys
from dataclasses import replace
from datetime import UTC, date, datetime
from pathlib import Path

_ROOT = Path(__file__).resolve().parents[1]
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from dotenv import load_dotenv  # noqa: E402

from orchestration.container_sensor_guard import sense_from_env  # noqa: E402
from orchestration.dispatch_fire import (  # noqa: E402
    Fire,
    failed_fire,
    fire_of,
    record_from_env,
)
from orchestration.fleet_sleep import OFF  # noqa: E402
from orchestration.fleet_sleep_guard import sleep_from_env  # noqa: E402
from orchestration.hold_listener import listen_while_held  # noqa: E402
from orchestration.scheduled_dispatch import (  # noqa: E402
    CalendarWindowExceededError,
    ScheduledDispatchResult,
    decide_scheduled_run,
)
from orchestration.scheduled_dispatch_human import (  # noqa: E402
    dispatch_with_human_answer,
)
from orchestration.telegram_client import TelegramClient  # noqa: E402


def main(argv: list[str] | None = None) -> int:
    """Dispatch, sleep the fleet (DSP-TRG-08), record (DSP-OBS-05), then sense."""
    status, fire = _dispatch(argv)
    if fire is not None:
        fleet = sleep_from_env(fire, graph_factory=_live_graph)
        if fleet.action != OFF:
            _print(fleet.line())
            fire = replace(fire, fleet=fleet)
        failed = record_from_env(fire, ended_at=_now(), graph_factory=_live_graph)
        if failed:
            print(failed, file=sys.stderr)
    line = sense_from_env(
        now=datetime.now(tz=UTC), graph_factory=_live_graph, port_factory=_telegram
    )
    if line:
        _print(line)
    return status


def _print(line: str) -> None:
    print(line, file=sys.stderr if line.startswith("error") else sys.stdout)


def _dispatch(argv: list[str] | None) -> tuple[int, Fire | None]:
    """Run one scheduled dispatch attempt; return its status and what it did."""
    parser = argparse.ArgumentParser(description="scheduled graph-pull dispatcher")
    parser.add_argument(
        "--as-of",
        default=os.environ.get("DISPATCHER_AS_OF", ""),
        help="YYYY-MM-DD trading date override; defaults to today's UTC date",
    )
    parser.add_argument(
        "--env-file",
        default=".env",
        help="optional .env file to load before connecting to Postgres",
    )
    args = parser.parse_args(argv)

    _configure_stdout()
    load_dotenv(Path(args.env_file), override=False)
    started = _now()
    as_of = _as_of_date(args.as_of)
    try:
        decision = decide_scheduled_run(as_of)
    except CalendarWindowExceededError as exc:
        print(f"error calendar-window-exceeded: {exc}", file=sys.stderr)
        return 1, failed_fire(started, as_of, "calendar-window-exceeded")
    if decision.action == "skip":
        print(f"skipped {decision.run_id} reason={decision.reason}")
        return 0, Fire(started, decision.run_id, as_of, "skipped", decision.reason)

    if not os.environ.get("POSTGRES_DSN"):
        print(
            "error scheduled dispatcher failed: POSTGRES_DSN is required",
            file=sys.stderr,
        )
        return 1, None

    try:
        graph = _live_graph()
        telegram = _telegram()
        try:
            result = dispatch_with_human_answer(
                graph, as_of=as_of, now=_now(), telegram=telegram
            )
            print(format_dispatch_result(result))
            heard = None
            if result.action == "held":
                heard = listen_while_held(
                    graph, as_of=as_of, telegram=telegram, clock=_now
                )
                print(heard.line())
            fire = fire_of(started, as_of, result, heard)
        finally:
            close = getattr(graph, "close", None)
            if callable(close):
                close()
    except CalendarWindowExceededError as exc:
        print(f"error calendar-window-exceeded: {exc}", file=sys.stderr)
        return 1, failed_fire(started, as_of, "calendar-window-exceeded")
    except Exception as exc:
        print(
            f"error scheduled dispatcher failed: {type(exc).__name__}",
            file=sys.stderr,
        )
        return 1, failed_fire(started, as_of, type(exc).__name__)
    return 0, fire


def _now() -> datetime:
    return datetime.now(tz=UTC)


def _as_of_date(raw: str) -> date:
    if raw:
        return date.fromisoformat(raw)
    return datetime.now(tz=UTC).date()


def _configure_stdout() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[union-attr]


def format_dispatch_result(result: ScheduledDispatchResult) -> str:
    """Render an intentional hold as a successful scheduler decision."""
    if result.action == "held":
        return (
            f"held {result.run_id} reason={result.readiness_state or result.reason} "
            f"failures={len(result.failures)}"
        )
    return f"{result.action} {result.run_id} reason={result.reason}"


def _telegram() -> TelegramClient:
    return TelegramClient(
        api_token=os.environ.get("TELEGRAM_BOT_TOKEN", ""),
        chat_id=os.environ.get("TELEGRAM_CHAT_ID", ""),
    )


def _live_graph() -> object:
    from kernel.graph_env import build_graph_from_env

    return build_graph_from_env()


if __name__ == "__main__":
    raise SystemExit(main())
