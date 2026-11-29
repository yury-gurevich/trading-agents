"""Hold listener: while today's run is held and unanswered, the fire stays on the bot.

Agent: orchestration
Role: DSP-TRG-05 / DSP-PERF-02 (DL-332): after a fire that leaves the run held,
      long-poll the operator's bot until 30 s before the next ten-minute tick; on a
      press, record, acknowledge and confirm it at once and, at or before the act-by
      time, act on it in the same fire. Telegram drops a press nobody reads in minutes
      and refuses an acknowledgement about 15 s after the press (DL-331), so a fire
      that only polled once lost most presses.
External I/O: the injected Telegram port and GraphStore; the clock it is handed.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import timedelta
from functools import partial
from math import ceil
from typing import TYPE_CHECKING

from orchestration.fleet_readiness import is_active_run_hold
from orchestration.hold_answers import effective_answer
from orchestration.scheduled_dispatch import scheduled_run_id
from orchestration.scheduled_dispatch_actions import may_act, next_tick
from orchestration.scheduled_dispatch_human import dispatch_with_human_answer
from orchestration.scheduled_dispatch_polling import fault_safe, poll_answers

if TYPE_CHECKING:
    from collections.abc import Callable
    from datetime import date, datetime

    from kernel import GraphStore
    from orchestration.scheduled_dispatch import ScheduledDispatchResult
    from orchestration.settings import OrchestratorSettings
    from orchestration.telegram_port import ListeningTelegramPort

LISTEN_MARGIN = timedelta(seconds=30)  # off the bot before the next fire polls (409)
WAIT_SECONDS = 25  # one long poll
WAITS_PER_POLL = 4  # waits that return at once (updates, a stopped clock) stay bounded


@dataclass(frozen=True)
class Listened:
    """What one listening fire heard: for how long, and what an answer led to."""

    seconds: int
    outcome: str
    result: ScheduledDispatchResult | None = None

    def line(self) -> str:
        """The fire's second printed line (DSP-OBS-04)."""
        return f"listened {self.seconds} s: {self.outcome}"


def listen_while_held(
    graph: GraphStore,
    *,
    as_of: date,
    telegram: ListeningTelegramPort,
    clock: Callable[[], datetime],
    settings: OrchestratorSettings | None = None,
) -> Listened:
    """Stay on the bot while *as_of*'s run is held and unanswered; act on a press."""
    start = clock()
    until = next_tick(start) - LISTEN_MARGIN
    run_id = scheduled_run_id(as_of)
    waits = WAITS_PER_POLL * ceil((until - start).total_seconds() / WAIT_SECONDS)
    while _unanswered(graph, run_id) and waits > 0:
        left = int((until - clock()).total_seconds())
        if left <= 0:
            break
        waits -= 1
        timeout = min(WAIT_SECONDS, left)
        wait = partial(telegram.wait_for_updates, timeout_seconds=timeout)
        waited = fault_safe(graph, telegram, wait, None)
        if waited is None:
            return _heard(start, clock(), "stopped, the wait failed (a telegram Fault)")
        if waited.answers:
            now = clock()
            poll_answers(graph, telegram, as_of=as_of, now=now)
            if effective_answer(graph, run_id=run_id) is not None:
                return _act(graph, as_of, telegram, start, now, settings)
        if waited.last_update_id:
            confirm = partial(telegram.confirm, up_to_update_id=waited.last_update_id)
            fault_safe(graph, telegram, confirm, False)
    held = _unanswered(graph, run_id)
    return _heard(start, clock(), "no answer" if held else "not held or answered")


def _act(
    graph: GraphStore,
    as_of: date,
    telegram: ListeningTelegramPort,
    start: datetime,
    now: datetime,
    settings: OrchestratorSettings | None,
) -> Listened:
    if not may_act(now):
        return _heard(start, now, "answered after the act-by time, recorded only")
    result = dispatch_with_human_answer(
        graph, as_of=as_of, now=now, telegram=telegram, settings=settings
    )
    return _heard(start, now, f"answered, {result.action} {result.reason}", result)


def _unanswered(graph: GraphStore, run_id: str) -> bool:
    held = any(
        node.props.get("run_id") == run_id and is_active_run_hold(node)
        for node in graph.list_nodes("RunHold")
    )
    return held and effective_answer(graph, run_id=run_id) is None


def _heard(
    start: datetime,
    end: datetime,
    outcome: str,
    result: ScheduledDispatchResult | None = None,
) -> Listened:
    return Listened(int((end - start).total_seconds()), outcome, result)
