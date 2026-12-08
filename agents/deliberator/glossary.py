"""The packet's glossary: the meaning of every source-owned key it shows.

Agent: deliberator
Role: after the packet's facts and before the score arithmetic, list each key of
      the owner-marked maps rendered above with its meaning in this system, or
      say that it has none (DLIB-OUT-11).
External I/O: none.
"""

from __future__ import annotations

import re
from typing import TYPE_CHECKING

from agents.deliberator.glossary_analyst import ANALYST
from agents.deliberator.glossary_sources import FINNHUB, SCANNER

if TYPE_CHECKING:
    from collections.abc import Iterable

#: Map owners in the order the glossary lists them.
OWNERS = ("analyst", "scanner", "finnhub")
MEANINGS: dict[str, dict[str, str]] = {
    "analyst": ANALYST,
    "scanner": SCANNER,
    "finnhub": FINNHUB,
}
GLOSSARY_HEADER = (
    "Meanings of the source-owned keys above, the rule for every order (from the "
    "code that computes each value, the same for every reviewer):"
)
NO_MEANING = "no meaning recorded; its units and scope are unknown."
# Only the four lines that carry an owner-marked map are read: a headline is text
# from a vendor and must not add a key.
_MAP_LINE = re.compile(
    r"^(?:Analyst recommendation|Scanner candidate|Scanner verdict|Fundamentals) for "
)
_MAP = re.compile(r"\b(analyst|scanner|finnhub)-owned\{([^}]*)\}")


def glossary_lines(lines: Iterable[str]) -> list[str]:
    """One line per key of every owner-marked map above, owner by owner, A to Z."""
    seen: dict[str, set[str]] = {owner: set() for owner in OWNERS}
    for line in lines:
        if not _MAP_LINE.match(line):
            continue
        for owner, body in _MAP.findall(line):
            seen[owner].update(
                pair.split("=", 1)[0] for pair in body.split(", ") if pair
            )
    keyed = [(owner, key) for owner in OWNERS for key in sorted(seen[owner])]
    if not keyed:
        return []
    return [
        GLOSSARY_HEADER,
        *(
            f"{owner}.{key}: {MEANINGS[owner].get(key, NO_MEANING)}"
            for owner, key in keyed
        ),
    ]
