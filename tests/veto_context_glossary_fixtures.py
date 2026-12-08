"""Frozen glossary expectations for packets without score arithmetic.

Agent: tooling
Role: adapt pre-S305 fixture text using independent literal expectations.
External I/O: none.
"""

OLD_SOURCE_BOUNDARY = (
    "Source-owned metric dictionaries: keys keep producer/vendor names; "
    "units/scope are unknown unless the key names them."
)
NEW_SOURCE_BOUNDARY = (
    "Source-owned metric dictionaries: each map names its owner (analyst-owned, "
    "scanner-owned, finnhub-owned) and keeps that owner's key names; the meaning "
    "of every key is stated after the past fills, before the score arithmetic."
)


def with_glossary(packet: str, *, analyst: bool) -> str:
    """Append the independently frozen meanings for the two S255 old packets."""
    packet = packet.replace(OLD_SOURCE_BOUNDARY, NEW_SOURCE_BOUNDARY)
    for prefix, owner in (
        ("quant_metrics=", "analyst"),
        ("metrics=", "scanner"),
        ("features=", "scanner"),
        ("Fundamentals for AAPL: ", "finnhub"),
    ):
        packet = packet.replace(
            prefix + "source-owned-units-scope-unknown{", prefix + owner + "-owned{"
        )
    lines = [
        "Meanings of the source-owned keys above, the rule for every order (from the "
        "code that computes each value, the same for every reviewer):"
    ]
    if analyst:
        lines += [
            "analyst.composite_score: the analyst's blend of its pillars, 0-1, "
            "computed as the score arithmetic at the end of this packet states.",
            (
                "analyst.history_bars: how many daily bars the analyst scored this "
                "ticker on."
            ),
            (
                "analyst.relative_strength: the ticker's trailing return minus the "
                "benchmark's over the analyst's relative-strength window, in "
                "percentage points (5 means it beat the benchmark by 5 points); "
                "not the scanner's relative_strength."
            ),
        ]
    lines += [
        "scanner.beta: covariance of the ticker's daily close-to-close returns with "
        "the benchmark's, over the variance of the benchmark's, on the dates both "
        "have in the bars the scanner read.",
        "scanner.return_5d: no meaning recorded; its units and scope are unknown.",
        "finnhub.pe: no meaning recorded; its units and scope are unknown.",
        "finnhub.roe: no meaning recorded; its units and scope are unknown.",
    ]
    return packet + "\n" + "\n".join(lines)
