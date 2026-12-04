"""Status entrypoint: answer the operator's `/status` once per ask (DSP-IDN-06).

Agent: tooling
Role: load environment, require PostgreSQL and the operator's bot, run one status fire
      and print its line (DSP-OBS-06).
External I/O: environment, PostgreSQL graph, Telegram through the client, stdout/stderr.

Run it:
  PYTHONPATH=. python scripts/answer_status.py
"""

from __future__ import annotations

import argparse
import os
import sys
from datetime import UTC, datetime
from pathlib import Path
from typing import TYPE_CHECKING

_ROOT = Path(__file__).resolve().parents[1]
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from dotenv import load_dotenv  # noqa: E402

from orchestration.settings import OrchestratorSettings  # noqa: E402
from orchestration.status_fire import answer_status  # noqa: E402
from orchestration.telegram_client import TelegramClient  # noqa: E402

if TYPE_CHECKING:
    from kernel import GraphStore

_REQUIRED = ("POSTGRES_DSN", "TELEGRAM_BOT_TOKEN", "TELEGRAM_CHAT_ID")


def main(argv: list[str] | None = None) -> int:
    """Run one status fire; exit 0 on its line, 1 on an error line."""
    parser = argparse.ArgumentParser(description="answer the operator's /status")
    parser.add_argument(
        "--env-file", default=".env", help="optional .env to load first"
    )
    args = parser.parse_args(argv)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    load_dotenv(Path(args.env_file), override=False)
    missing = [name for name in _REQUIRED if not os.environ.get(name, "").strip()]
    if missing:
        return _fail(f"error status: {', '.join(missing)} required")
    chat = os.environ["TELEGRAM_CHAT_ID"].strip()
    if not chat.lstrip("-").isdigit():
        return _fail("error status: TELEGRAM_CHAT_ID is not a chat id")
    try:
        graph = _live_graph()
        try:
            line = answer_status(
                graph,
                TelegramClient(
                    api_token=os.environ["TELEGRAM_BOT_TOKEN"].strip(), chat_id=chat
                ),
                chat_id=int(chat),
                now=datetime.now(tz=UTC),
                timezone=OrchestratorSettings().operator_timezone,
            )
        finally:
            close = getattr(graph, "close", None)
            if callable(close):
                close()
    except Exception as exc:  # the type only: a message could carry a value
        return _fail(f"error status failed: {type(exc).__name__}")
    if line.startswith("error"):
        return _fail(line)
    print(line)
    return 0


def _fail(line: str) -> int:
    print(line, file=sys.stderr)
    return 1


def _live_graph() -> GraphStore:
    from kernel.graph_env import build_graph_from_env

    return build_graph_from_env()


if __name__ == "__main__":
    raise SystemExit(main())
