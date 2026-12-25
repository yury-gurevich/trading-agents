"""The dependency advisories this repo accepts, and the premises behind each.

Agent: tooling
Role: name every advisory the dependency audit tolerates, with the facts that
      must stay true for it to keep tolerating them.
External I/O: none; exports immutable checker constants.

An acceptance here is not a mute button. Every field below is re-measured on each
run by `scripts/check_dependency_audit.py`, and the gate fails the moment one of
them stops holding - a fix ships, the advisory disappears, or the package becomes
reachable from a deployed container.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class AcceptedAdvisory:
    """An advisory the audit tolerates, plus the premises that justify it."""

    vuln_id: str
    package: str
    aliases: tuple[str, ...]
    decision: str
    reason: str
    retire_when: str
    # The sole optional extra that pulls the package in. The audit fails if any
    # installing command does not exclude the package by name. None means the
    # acceptance rests on other grounds only.
    reachable_only_via_extra: str | None = None
    # True when the dev group pulls the package in as well (CI needs it to run
    # the tests). A sync command without `--no-dev` then installs it exactly as
    # one naming the extra would, and owes the same exclusion.
    also_in_dev_group: bool = False


# DL-346: three orjson advisories published 2026-12-08 and 2026-12-10, unpatched
# in every release (3.13.0 is affected). DSPy imports orjson when it loads, so the
# deliberator image carries it: the acceptance rests on the served path, not on
# an exclusion, and agents/deliberator/tests/test_orjson_unreached.py holds it.
_ORJSON_REASON = (
    "no fix release exists; DSPy imports orjson, so the deliberator image carries "
    "it, but no served turn calls orjson.loads or orjson.dumps (DSPy's caches are "
    "off and no first-party module imports it): "
    "agents/deliberator/tests/test_orjson_unreached.py runs all 132 recorded turns "
    "with both made to fail"
)
_ORJSON_RETIRE = (
    "orjson publishes a fixed release (the gate then names it), or DSPy stops "
    "importing orjson"
)
_ORJSON = (
    ("PYSEC-2026-4403", ("CVE-2026-111182", "GHSA-8w9h-qcf8-jg86")),
    ("PYSEC-2026-4405", ("CVE-2026-111189", "GHSA-xx49-6mph-j9xm")),
    ("PYSEC-2026-4406", ("CVE-2026-120506", "GHSA-x24x-6cph-g679")),
)


ACCEPTED: tuple[AcceptedAdvisory, ...] = (
    AcceptedAdvisory(
        vuln_id="PYSEC-2026-2447",
        package="diskcache",
        aliases=("GHSA-w8v5-vhqr-4h9v", "CVE-2025-69872"),
        decision="DL-184",
        reason=(
            "no fix release exists; every deployed optimizer installation "
            "excludes diskcache by name (S254, DL-266, ADR-0032)"
        ),
        retire_when=(
            "diskcache publishes a fixed release, or the optimizer extra is dropped"
        ),
        reachable_only_via_extra="optimizer",
        also_in_dev_group=True,
    ),
    # DL-349: LightGBM writes out of bounds while computing SHAP values for a
    # crafted text model; 4.7.0, the latest release, is affected.
    # tests/test_lightgbm_unshipped.py holds both premises: no image installs it
    # and no first-party module asks for SHAP values.
    AcceptedAdvisory(
        vuln_id="CVE-2026-92786",
        package="lightgbm",
        aliases=("GHSA-fhjh-xqqj-cjf5",),
        decision="DL-349",
        reason=(
            "no fix release exists; it needs a crafted model file and a SHAP "
            "prediction, and the offline scripts load only boosters trained here "
            "and never ask for SHAP values"
        ),
        retire_when=(
            "LightGBM publishes a fixed release (the gate then names it), or the "
            "forecaster extra drops it"
        ),
        reachable_only_via_extra="forecaster",
    ),
    *(
        AcceptedAdvisory(
            vuln_id=vuln_id,
            package="orjson",
            aliases=aliases,
            decision="DL-346",
            reason=_ORJSON_REASON,
            retire_when=_ORJSON_RETIRE,
        )
        for vuln_id, aliases in _ORJSON
    ),
)
