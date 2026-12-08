"""The evidence packet defines exactly its displayed source-owned keys.

Agent: deliberator
Role: prove owners, glossary placement, deduplication and headline exclusion.
External I/O: local live-key fixture reads only.
"""

import json
import re
from pathlib import Path

from tests.score_arithmetic_support import packet, recorded_order
from tests.veto_context_fixtures import intent, linked_graph, order_set
from tests.veto_context_glossary_fixtures import NEW_SOURCE_BOUNDARY

from agents.deliberator.context import build_veto_context
from agents.deliberator.context_arithmetic import arithmetic_lines
from agents.deliberator.context_values import SOURCE_VALUE_BOUNDARY
from agents.deliberator.glossary import (
    GLOSSARY_HEADER,
    MEANINGS,
    NO_MEANING,
    OWNERS,
    glossary_lines,
)
from kernel import InMemoryGraphStore


def _expected(facts):
    seen = {owner: set() for owner in OWNERS}
    for line in facts:
        if not line.startswith(
            (
                "Analyst recommendation for ",
                "Scanner candidate for ",
                "Scanner verdict for ",
                "Fundamentals for ",
            )
        ):
            continue
        for owner, body in re.findall(
            r"(analyst|scanner|finnhub)-owned\{([^}]*)\}", line
        ):
            seen[owner].update(part.split("=")[0] for part in body.split(", ") if part)
    return [
        f"{owner}.{key}: {MEANINGS[owner].get(key, NO_MEANING)}"
        for owner in OWNERS
        for key in sorted(seen[owner])
    ]


def test_every_owned_key_has_one_meaning_between_the_fills_and_the_arithmetic():
    """DLIB-OUT-11: each key once, after fills and before arithmetic."""
    rec, regime = recorded_order()
    lines = packet(rec, regime).splitlines()
    head = lines.index(GLOSSARY_HEADER)
    arithmetic = arithmetic_lines(rec, regime, rec.ticker)
    assert lines[head - 1].startswith(f"Past fills in {rec.ticker}:")
    assert lines[-len(arithmetic) :] == arithmetic
    assert lines[head + 1 : -len(arithmetic)] == _expected(lines[:head])
    assert any(
        line.startswith("analyst.") and NO_MEANING not in line
        for line in lines[head + 1 : -len(arithmetic)]
    )


def test_the_maps_name_their_owner_and_every_owner_is_glossed():
    """DLIB-OUT-11 / DLIB-NEV-09: all four maps name their real source."""
    graph = InMemoryGraphStore()
    pm = linked_graph(graph, full=True)
    item = intent()
    lines = build_veto_context(graph, pm, order_set(item), item).splitlines()
    text = "\n".join(lines)
    assert SOURCE_VALUE_BOUNDARY == NEW_SOURCE_BOUNDARY == lines[2]
    for prefix in (
        "quant_metrics=analyst-owned{",
        "; metrics=scanner-owned{",
        "; features=scanner-owned{",
        "Fundamentals for AAPL: finnhub-owned{",
    ):
        assert prefix in text
    assert "source-owned-units-scope-unknown" not in text
    head = lines.index(GLOSSARY_HEADER)
    assert lines[head + 1 :] == _expected(lines[:head])
    assert {line.split(".")[0] for line in lines[head + 1 :]} == set(OWNERS)


def test_a_key_with_no_meaning_says_so_and_a_key_in_two_maps_is_defined_once():
    """DLIB-OUT-11: duplicate scanner keys appear once; an unknown is explicit."""
    assert glossary_lines(
        [
            "Scanner candidate for X: metrics=scanner-owned{beta=1, return_5d=0.1}",
            "Scanner verdict for X: features=scanner-owned{beta=1, return_5d=0.1}",
        ]
    ) == [
        "Meanings of the source-owned keys above, the rule for every order (from the "
        "code that computes each value, the same for every reviewer):",
        "scanner.beta: covariance of the ticker's daily close-to-close returns with "
        "the benchmark's, over the variance of the benchmark's, on the dates both "
        "have in the bars the scanner read.",
        "scanner.return_5d: no meaning recorded; its units and scope are unknown.",
    ]


def test_a_headline_cannot_add_a_key_and_no_map_means_no_glossary():
    """DLIB-OUT-11: vendor prose cannot inject a key and an empty map adds nothing."""
    for line in (
        "News for X: analyst-owned{rsi=99} | quiet day",
        "no map here",
        "Analyst recommendation for X: quant_metrics={}",
    ):
        assert glossary_lines([line]) == []


def test_the_keys_measured_live_are_exactly_the_keys_defined():
    """DLIB-OUT-11: exactly the measured 75 owner/key pairs are defined."""
    keys = json.loads(
        (Path(__file__).parent / "fixtures/glossary_live_keys.json").read_text(
            encoding="utf-8"
        )
    )["keys"]
    assert set(keys) == set(MEANINGS)
    for owner in keys:
        assert set(keys[owner]) == set(MEANINGS[owner])
    assert sum(map(len, keys.values())) == 75
