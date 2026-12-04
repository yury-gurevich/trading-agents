"""Status-fire graph and bot operations conform to the dispatcher CAP declaration.

Agent: orchestration
Role: compare observed reads, writes and bot operations to the locked law book.
External I/O: reads the local dispatcher law book; all service calls are synthetic.
"""

from orchestration.status_fire import answer_status
from orchestration.tests.daily_brief_fixtures import at
from orchestration.tests.daily_brief_scenarios import seed_pair
from orchestration.tests.status_fakes import CHAT, FakeStatusTelegram, ask
from orchestration.tests.test_dispatcher_capability import _declared, _Recording


def test_every_status_fire_stays_inside_the_declared_capability() -> None:
    """CAP / DSP-DEP-01 / DSP-NEV-05: status reads and writes only declared labels."""
    graph = _Recording()
    seed_pair(graph)
    graph.recording = True
    bot = FakeStatusTelegram([ask(91), ask(92, text="hi")])
    answer_status(graph, bot, chat_id=CHAT, now=at(23, 40), timezone="UTC")
    operations = {
        name
        for name, seen in (
            ("read_updates", bot.reads),
            ("send_status", bot.sent),
            ("confirm_offset", bot.confirmations),
        )
        if seen
    }
    refused = FakeStatusTelegram([ask(93)], fail="send")
    answer_status(graph, refused, chat_id=CHAT, now=at(23, 40), timezone="UTC")
    cap = _declared()
    assert operations == {"read_updates", "send_status", "confirm_offset"}
    assert operations <= set(cap["telegram"]["operations"])
    assert graph.written == {"StatusRequest", "Fault"}
    assert graph.written <= set(cap["graph"]["labels_written"])
    assert graph.read <= set(cap["graph"]["labels_read"])
