"""Shared value formatting for deliberation evidence.

Agent: deliberator
Role: render packet numbers with explicit unit/scope labels where this agent owns
      the label, and as owner-marked maps where it does not.
External I/O: none.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Iterable

    from contracts.analyst import Recommendation
    from contracts.common import Explanation

SOURCE_VALUE_BOUNDARY = (
    "Source-owned metric dictionaries: each map names its owner (analyst-owned, "
    "scanner-owned, finnhub-owned) and keeps that owner's key names; the meaning "
    "of every key is stated after the past fills, before the score arithmetic."
)

_GATE_VALUE_LABELS = {
    "sizing": ("value_portfolio_ratio", "threshold_portfolio_ratio"),
    "min_order_quantity": ("value_shares", "threshold_shares"),
    "max_positions": ("value_positions", "threshold_positions"),
    "cash_available": ("value_order_cost_usd", "threshold_available_cash_usd"),
    "reward_risk": ("value_reward_risk_ratio", "threshold_reward_risk_ratio"),
    "max_sector_pct": (
        "value_sector_exposure_ratio",
        "threshold_sector_exposure_ratio",
    ),
    "max_names_per_sector": ("value_sector_issuers", "threshold_sector_issuers"),
    "correlated_cluster_pct": (
        "value_cluster_exposure_ratio",
        "threshold_cluster_exposure_ratio",
    ),
}


def gate_value_labels(name: str) -> tuple[str, str]:
    """Return unit/scope-aware labels for a generic gate value pair."""
    return _GATE_VALUE_LABELS.get(
        name, ("value_units_scope_unknown", "threshold_units_scope_unknown")
    )


def explain(value: Explanation) -> str:
    """Render an explanation summary with its evidence refs when present."""
    refs = f" refs={list(value.evidence_refs)}" if value.evidence_refs else ""
    return f"{value.summary}{refs}"


def number(value: float | None) -> str:
    """Render a dimensionless numeric score."""
    return "n/a" if value is None else f"{value:.3f}"


def percent(value: float | None) -> str:
    """Render a ratio as a percentage."""
    return "n/a" if value is None else f"{value:.2%}"


def quant_metrics(rec: Recommendation) -> str:
    """Render the analyst's quant metrics as an analyst-owned map."""
    if not rec.quant_metrics:
        return "{}"
    return owned_map("analyst", ((m.name, m.value) for m in rec.quant_metrics))


def source_metric_map(values: dict[str, float], owner: str) -> str:
    """Render an open-name value map marked with its owner, keys A to Z."""
    return owned_map(owner, ((key, values[key]) for key in sorted(values)))


def owned_map(owner: str, entries: Iterable[tuple[str, float]]) -> str:
    """Render a value map marked with the owner whose key names it keeps."""
    body = ", ".join(f"{key}={value:.4g}" for key, value in entries)
    return f"{owner}-owned{{{body}}}"
