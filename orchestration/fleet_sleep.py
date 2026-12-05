"""The fleet sleeps once the night's run is done, and is started again after its window.

Agent: orchestration
Role: DSP-TRG-08 / DSP-NEV-06 (DL-338): decide whether a fire stops or starts the
      fleet's apps, and stop or start each one whose running status says it needs it.
External I/O: none; calls the injected FleetPort.

A stopped app ignores its wake window (DL-219), so every app a fire stops is started
again by a fire after the window has ended, the same night: no app is left stopped into
the day. A start outside the window gives the app one replica for about six minutes
before it scales in (measured 2026-12-05).
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import time
from typing import TYPE_CHECKING, Final, Literal

from orchestration.fleet_arm import FleetCallError

if TYPE_CHECKING:
    from collections.abc import Sequence

    from orchestration.fleet_arm import FleetPort, Verb

# The fleet's window, as `infra/deploy-agents.ps1` defaults it: the master wakes at
# $MasterScaleStart and every app's window ends at $ScaleEnd (DL-294, DL-300).
WINDOW_START = time(22, 0)
WINDOW_END = time(23, 30)
RUNNING = "Running"
STOPPED = "Stopped"
OFF: Final = "off"


@dataclass(frozen=True)
class FleetSleep:
    """What one fire did to the fleet's apps, counted (DSP-OBS-07)."""

    action: Literal["stop", "start", "off"]
    changed: int = 0
    already: int = 0
    busy: int = 0
    failed: int = 0
    error: str = ""

    def line(self) -> str:
        """The fire's fleet line; a failure makes it an error line closed by a word."""
        done = "stopped" if self.action == "stop" else "started"
        text = (
            f"fleet {self.action}: {self.changed} {done}, {self.already} already, "
            f"{self.busy} busy, {self.failed} failed"
        )
        return f"error {text} ({self.error})" if self.failed else text


def wanted(tick: time, *, done: bool) -> Verb:
    """Stop inside the window once the day is done; start at every other fire."""
    return "stop" if done and WINDOW_START <= tick < WINDOW_END else "start"


def sleep_fleet(port: FleetPort, apps: Sequence[str], verb: Verb) -> FleetSleep:
    """Stop or start each app that needs it: the master first to start, last to stop."""
    order = list(apps) if verb == "start" else list(reversed(apps))
    target, source = (STOPPED, RUNNING) if verb == "stop" else (RUNNING, STOPPED)
    changed = already = busy = failed = 0
    error = ""
    for app in order:
        try:
            status = port.status(app)
            if status == target:
                already += 1
            elif status != source or not port.act(app, verb):
                busy += 1  # a status in between, or a 409: the next fire asks again
            else:
                changed += 1
        except FleetCallError as exc:
            failed += 1
            error = error or str(exc)
    return FleetSleep(verb, changed, already, busy, failed, error)
