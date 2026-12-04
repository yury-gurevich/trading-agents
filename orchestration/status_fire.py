"""One status fire: read the operator's bot once and answer each new `/status` once.

Agent: orchestration
Role: stay off the bot while the dispatcher listens for a held run (DSP-TRG-06); answer
      every new ask with one reply to the configured chat (DSP-OUT-11), record each ask
      (DSP-IDM-05, DSP-OBS-06), and confirm only what was handled (DSP-FAIL-06).
External I/O: calls the injected Telegram port; reads/writes the injected GraphStore.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from kernel import CollectingFaultSink, GraphFaultSink
from kernel.errors import fault_boundary
from orchestration.fleet_readiness import is_active_run_hold
from orchestration.hold_answers import effective_answer
from orchestration.scheduled_dispatch import scheduled_run_id
from orchestration.status_asks import sort_updates
from orchestration.status_reply import status_reply

if TYPE_CHECKING:
    from collections.abc import Callable
    from datetime import datetime

    from kernel import GraphStore
    from orchestration.status_asks import Ask
    from orchestration.status_reply import Reply
    from orchestration.telegram_port import StatusPort

LABEL = "StatusRequest"
HELP = "I answer /status only: the latest scheduled run's brief, as it reads now."
# The dispatcher cron's hours (UTC): only then can a fire of it listen (DSP-TRG-05).
_DISPATCHER_HOURS = (22, 23)


def answer_status(
    graph: GraphStore,
    telegram: StatusPort,
    *,
    chat_id: int,
    now: datetime,
    timezone: str,
) -> str:
    """Run one status fire at *now*; return its one printed line (DSP-OBS-06)."""
    if dispatcher_may_listen(graph, now):
        return "status skipped: the dispatcher is listening for a held run"
    updates = _call(graph, telegram, telegram.read_updates)
    if updates is None:
        return _error("read failed", telegram)
    read = sort_updates(updates, chat_id=chat_id)
    fresh = [ask for ask in read.asks if graph.get_node(LABEL, _key(ask)) is None]
    if fresh:
        reply = status_reply(graph, now=now, timezone=timezone)
        sent = _send(graph, telegram, reply.text)
        if sent is None:
            return _error("reply not sent", telegram)
        for ask in fresh:
            _record(graph, ask, reply, sent, now)
    if read.other_text and _send(graph, telegram, HELP) is None:
        return _error("help not sent", telegram)
    last = read.last_update_id
    if last:
        _call(graph, telegram, lambda: telegram.confirm(up_to_update_id=last))
    return (
        f"status read {len(updates)} updates: {len(fresh)} asks answered, "
        f"{len(read.asks) - len(fresh)} already answered, "
        f"{read.other_text} other text, {read.ignored} ignored"
    )


def dispatcher_may_listen(graph: GraphStore, now: datetime) -> bool:
    """Today's run held and unanswered, inside the dispatcher's hours (DSP-TRG-05)."""
    if now.hour not in _DISPATCHER_HOURS:
        return False
    run_id = scheduled_run_id(now.date())
    held = any(
        node.props.get("run_id") == run_id and is_active_run_hold(node)
        for node in graph.list_nodes("RunHold")
    )
    return held and effective_answer(graph, run_id=run_id) is None


def _key(ask: Ask) -> str:
    return f"status-request:{ask.update_id}"


def _record(
    graph: GraphStore, ask: Ask, reply: Reply, sent: int, now: datetime
) -> None:
    graph.merge_node(
        LABEL,
        _key(ask),
        {
            "update_id": ask.update_id,
            "asked_at": ask.asked_at,
            "answered_at": now.isoformat(timespec="seconds"),
            "run_id": reply.run_id or "",
            "outcome": reply.outcome,
            "reply_message_id": sent,
        },
    )


def _send(graph: GraphStore, telegram: StatusPort, text: str) -> int | None:
    return _call(graph, telegram, lambda: telegram.send_status(text=text))


def _error(what: str, telegram: StatusPort) -> str:
    return f"error status {what}: {telegram.last_error or 'telegram_refused'}"


def _call[T](
    graph: GraphStore, telegram: StatusPort, call: Callable[[], T | None]
) -> T | None:
    """Return the call's result, or None after one `status` Fault (DSP-FAIL-06)."""
    try:
        result = call()
    except Exception as exc:
        # The type only, faulted outside the handler: no message chains in (DSP-SEC-01).
        telegram.last_error = type(exc).__name__
        result = None
    if result is None or result is False:
        _fault(graph, telegram.last_error or "telegram_refused")
        return None
    return result


def _fault(graph: GraphStore, word: str) -> None:
    sink = GraphFaultSink(graph, CollectingFaultSink())
    with fault_boundary(
        sink,
        agent="orchestration",
        module="orchestration.status_fire",
        capability="status",
        reraise=False,
    ):
        raise RuntimeError(word)  # a word, never a reply body or the token (DSP-SEC-01)
