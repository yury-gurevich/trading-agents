"""Real fire integration and deploy-source fleet sleep proofs.

Agent: tooling
Role: prove output, record, least authority and image delivery.
External I/O: reads local source only; synthetic runtime ports.
"""

import json
import re
from datetime import time
from pathlib import Path

from tests.dispatch_fire_fakes import at, fire, fire_records
from tests.fleet_sleep_fakes import ENV, FakeFleet, every, run_graph

from orchestration import fleet_sleep_guard as guard
from orchestration.fleet_sleep import WINDOW_END, WINDOW_START

ROOT = Path(__file__).resolve().parents[1]


def _source():
    return (ROOT / "infra/deploy-agents.ps1").read_text(encoding="utf-8")


def _function(name):
    found = re.search(
        rf"(?ms)^function {re.escape(name)}(?=[ (])[^\n]*\n(.*?)^\}}", _source()
    )
    assert found is not None
    return found.group(1)


def _setup(monkeypatch, port):
    for key, value in dict(ENV, FLEET_SLEEP_APPS="master,scanner").items():
        monkeypatch.setenv(key, value)
    monkeypatch.setattr(guard, "_arm", lambda *_: port)


def test_the_fire_after_the_snapshot_stops_the_fleet_and_records_it(
    monkeypatch, capsys
):
    """DSP-IDN-07 / DSP-TRG-08 / DSP-OBS-07: real dispatch then sleep then record."""
    port, graph = FakeFleet(every("Running")), run_graph()
    _setup(monkeypatch, port)
    status, out, err = fire(monkeypatch, capsys, graph, at(22, 50))
    assert status == 0
    assert err == ""
    assert out.splitlines() == [
        "already-placed sched-2026-12-01 reason=placed by an earlier fire",
        "fleet stop: 2 stopped, 0 already, 0 busy, 0 failed",
    ]
    (record,) = fire_records(graph)
    assert {k: v for k, v in record.items() if k.startswith("fleet_")} == {
        "fleet_action": "stop",
        "fleet_changed": 2,
        "fleet_busy": 0,
        "fleet_failed": 0,
    }
    assert port.calls == [
        ("status", "scanner"),
        ("stop", "scanner"),
        ("status", "master"),
        ("stop", "master"),
    ]


def test_a_failed_start_is_an_error_line_and_the_fire_still_exits_0(
    monkeypatch, capsys
):
    """DSP-FAIL-07: both failures reach stderr and record, exit remains zero."""
    graph = run_graph()
    _setup(monkeypatch, FakeFleet(every("Stopped"), fail=("master", "scanner")))
    status, out, err = fire(monkeypatch, capsys, graph, at(23, 40))
    assert status == 0
    assert "fleet" not in out
    assert err == "error fleet start: 0 started, 0 already, 0 busy, 2 failed (500)\n"
    (record,) = fire_records(graph)
    assert record["fleet_failed"] == 2
    assert record["fleet_error"] == "500"
    assert len(graph.list_nodes("Fault")) == 1


def test_a_fire_with_no_fleet_set_up_prints_and_records_nothing_of_it(
    monkeypatch, capsys
):
    """DSP-TRG-08: unconfigured real fires preserve output and record shape."""
    for key in ("FLEET_SLEEP_SCOPE", "FLEET_SLEEP_APPS"):
        monkeypatch.delenv(key, raising=False)
    graph = run_graph()
    status, out, err = fire(monkeypatch, capsys, graph, at(22, 50))
    assert status == 0
    assert err == ""
    assert "fleet" not in out
    assert not any(key.startswith("fleet_") for key in fire_records(graph)[0])


def test_the_window_is_the_deploy_scripts_defaults():
    """DSP-TRG-08: sleep uses the master start and all-app end defaults."""
    for name, actual in (("MasterScaleStart", WINDOW_START), ("ScaleEnd", WINDOW_END)):
        found = re.search(rf'\[string\]\${name}\s*=\s*[\'"]([^\'"]+)[\'"]', _source())
        assert found is not None
        minute, hour, *_rest = found.group(1).split()
        assert actual == time(int(hour), int(minute))


def test_the_role_holds_read_start_and_stop_on_the_resource_group_only():
    """DSP-SEC-05: exact role read-back gates the group assignment."""
    source, body = _source(), _function("Enable-FleetSleep")
    actions = re.search(r"(?s)\$SLEEP_ACTIONS = @\((.*?)\n\)", source)
    assert actions is not None
    assert re.findall(r'"([^"]+)"', actions.group(1)) == [
        "Microsoft.App/containerApps/read",
        "Microsoft.App/containerApps/start/action",
        "Microsoft.App/containerApps/stop/action",
    ]
    assert '$SLEEP_ROLE = "trading-agents-fleet-sleep"' in source
    assert '$scope = "/subscriptions/$SUB/resourceGroups/$RG"' in body
    assert "Actions = $SLEEP_ACTIONS; NotActions = @()" in body
    assert "AssignableScopes = @($scope)" in body
    assert "@(Get-SleepRoleActions $scope).Count -eq 0" in body
    assert (
        '$roleOk = ($actions -join ",") -eq (($SLEEP_ACTIONS | Sort-Object) -join ",")'
        in body
    )
    assignment = body.split('if ($roleOk -and $held -ne "1") {', 1)[1].split(
        "\n  }", 1
    )[0]
    assert "az role assignment create --assignee-object-id $principal" in assignment
    assert "--role $SLEEP_ROLE --scope $scope --subscription $SUB" in assignment
    assert "--system-assigned" in body
    assert "--custom-role-only true --scope $scope" in _function("Get-SleepRoleActions")


def test_up_keeps_the_sleep_and_the_action_deploys_it_alone():
    """DSP-DEP-03: own function bodies prove ordering, env retention and action."""
    source, up = _source(), _function("Up")
    assert up.index("Enable-ContainerSensor | Out-Null") < up.index(
        "Enable-FleetSleep | Out-Null"
    )
    assert "@($SLEEP_SCOPE_ENV, $SLEEP_APPS_ENV) +" in _function(
        "Assert-FleetEnvPreserved"
    )
    assert "'fleet-sleep'" in source.split("[ValidateSet(", 1)[1].split(")]", 1)[0]
    assert (
        "'fleet-sleep' { if (-not (Enable-FleetSleep)) { "
        'throw "fleet sleep not enabled" } }' in source.split("switch ($Action)", 1)[1]
    )
    body = _function("Enable-FleetSleep")
    assert '$apps = (@("master") + @($AGENTS.Keys)) -join ","' in body
    assert '"$SLEEP_SCOPE_ENV=$scope" "$SLEEP_APPS_ENV=$apps"' in body
    assert '$SLEEP_SCOPE_ENV = "FLEET_SLEEP_SCOPE"' in source
    assert '$SLEEP_APPS_ENV = "FLEET_SLEEP_APPS"' in source


def test_the_image_carries_the_three_modules_and_the_graph_the_record():
    """DSP-OBS-07: image and vocabulary ship every new module and field."""
    docker = (ROOT / "orchestration/Dockerfile").read_text(encoding="utf-8")
    for name in ("fleet_arm", "fleet_sleep", "fleet_sleep_guard"):
        assert f"COPY orchestration/{name}.py orchestration/{name}.py" in docker
    vocabulary = json.loads(
        (ROOT / "orchestration/packs/trading_graph_vocabulary.json").read_text(
            encoding="utf-8"
        )
    )
    assert {
        "fleet_action",
        "fleet_changed",
        "fleet_busy",
        "fleet_failed",
        "fleet_error",
    } <= set(vocabulary["properties"]["DispatchFire"])
