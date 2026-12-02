"""Drive the real dispatcher entrypoint with synthetic ports and time.

Agent: tooling
Role: share deterministic fire inputs and graph record reads.
External I/O: none; replaces graph, Telegram, clock and sensor in-process.
"""

from datetime import UTC, date, datetime, timedelta
from pathlib import Path

import scripts.dispatch_scheduled_run as entrypoint

from orchestration.dispatch_fire import FIRE_LABEL
from orchestration.telegram_client import TelegramClient
from orchestration.tests.hold_drill_fakes import TEST_BOT_VALUE, FakeBot

DAY = date(2026, 12, 1)
WEEKEND = date(2026, 7, 4)
RUN = "sched-2026-12-01"
HOLIDAY = "2026-07-04 is not a NYSE trading session"
BASE = {
    "run_id",
    "as_of",
    "tick",
    "started_at",
    "ended_at",
    "action",
    "reason",
    "failures",
    "status",
}
VOCABULARY = Path(__file__).resolve().parents[1] / "orchestration" / "packs"


def at(hour, minute, second=0, day=DAY):
    return datetime.combine(day, datetime.min.time(), tzinfo=UTC).replace(
        hour=hour, minute=minute, second=second
    )


def fire(
    monkeypatch, capsys, graph, start, *, as_of=DAY, bot=None, sensor=None, broken=False
):
    bot = bot or FakeBot()

    def telegram():
        if broken:
            raise RuntimeError("synthetic text 123.45")
        return TelegramClient(api_token=TEST_BOT_VALUE, chat_id="42", sender=bot)

    monkeypatch.setenv("POSTGRES_DSN", "postgresql://unused")
    monkeypatch.setattr(entrypoint, "_live_graph", lambda: graph)
    monkeypatch.setattr(entrypoint, "_telegram", telegram)
    monkeypatch.setattr(
        entrypoint, "_now", lambda: start + timedelta(seconds=bot.elapsed())
    )
    monkeypatch.setattr(entrypoint, "sense_from_env", sensor or (lambda **_kwargs: ""))
    status = entrypoint.main(["--as-of", as_of.isoformat(), "--env-file", "none"])
    output = capsys.readouterr()
    return status, output.out, output.err


def fire_records(graph):
    return [
        dict(node.props, key=node.key)
        for node in sorted(graph.list_nodes(FIRE_LABEL), key=lambda n: n.key)
    ]
