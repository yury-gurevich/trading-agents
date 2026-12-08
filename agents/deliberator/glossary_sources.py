"""The meanings of the scanner's and Finnhub's keys, as the glossary states them.

Agent: deliberator
Role: say what each scanner feature and each Finnhub field in the packet is in
      this system; tests pin every sentence to the scanner, provider and analyst
      code (DLIB-NEV-09).
External I/O: none.
"""

from __future__ import annotations

from agents.deliberator.glossary_bands import FUNDAMENTAL_RULES

SCANNER: dict[str, str] = {
    "average_volume": "mean daily volume over the bars the scanner read, in shares.",
    "beta": (
        "covariance of the ticker's daily close-to-close returns with the "
        "benchmark's, over the variance of the benchmark's, on the dates both have "
        "in the bars the scanner read."
    ),
    "days_to_earnings": (
        "calendar days from the scan date to the ticker's next known earnings date; "
        "negative when that date is past."
    ),
    "latest_close": "the last close the scanner read, in usd.",
    "relative_strength": (
        "the ticker's own return from the first to the last bar the scanner read, "
        "as a fraction (0.15 means 15 %); not measured against the benchmark, "
        "unlike the analyst's relative_strength."
    ),
}


def _finnhub() -> dict[str, str]:
    meanings = {}
    for name, keys, _, _, _ in FUNDAMENTAL_RULES:
        for index, key in enumerate(keys):
            when = f" only when {', '.join(keys[:index])} is absent" if index else ""
            meanings[key] = (
                "a Finnhub metric field, passed through unchanged as the vendor "
                f"serves it; the analyst's {name} sub-score reads it{when}."
            )
    return meanings


FINNHUB: dict[str, str] = _finnhub()
