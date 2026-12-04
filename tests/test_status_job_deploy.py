"""Source proofs for the operator's scheduled status job.

Agent: tooling
Role: prove status-job bounds, privilege and every deployment path.
External I/O: read local repository source only.
"""

import re
from pathlib import Path

SOURCE = Path(__file__).resolve().parents[1] / "infra/deploy-agents.ps1"


def _script() -> str:
    return SOURCE.read_text(encoding="utf-8")


def _function(name: str) -> str:
    found = re.search(
        rf"(?ms)^function {re.escape(name)}(?=[ (])[^\n]*\n(.*?)^\}}", _script()
    )
    assert found is not None, f"missing function {name}"
    return found.group(1)


def test_the_status_cron_is_every_five_minutes_off_the_dispatchers_ticks() -> None:
    """DSP-TRG-07: all-day five-minute ticks are off the dispatcher's ticks."""
    source = _script()
    assert '$STATUS_JOB = "status-cron"' in source
    assert '$STATUS_CRON = "2-59/5 * * * *"' in source
    minutes = list(range(2, 60, 5))
    assert minutes == [2, 7, 12, 17, 22, 27, 32, 37, 42, 47, 52, 57]
    assert all(minute % 10 for minute in minutes)
    body = _function("Deploy-StatusJob")
    assert "$cron = $STATUS_CRON" in body
    assert '"--cron-expression", $cron' in body
    assert "Resolve-StatusCron" not in source
    assert "Resolve-DispatcherCron" not in body


def test_a_status_fire_runs_the_status_script_alone_and_ends_before_the_next() -> None:
    """DSP-TRG-07: create and update share the image, command and fire bounds."""
    body = _function("Deploy-StatusJob")
    assert "$STATUS_TIMEOUT_SECONDS = 240" in _script()
    assert '$image = "$REGISTRY/$OWNER/trading-agents-dispatcher:$Tag"' in body
    run = body.split("$run = @(", 1)[1].split("\n  )", 1)[0]
    for option in (
        '"--image", $image',
        '"--replica-timeout", "$STATUS_TIMEOUT_SECONDS", "--replica-retry-limit", "0",',
        '"--parallelism", "1", "--replica-completion-count", "1",',
        '"--command", "python", "--args", "scripts/answer_status.py",',
    ):
        assert option in run
    update, create = body.split("\n  else {", 1)
    assert '"job", "update", "--name", $STATUS_JOB' in update
    assert ") + $envv + $run)" in update
    assert '"job", "create", "--name", $STATUS_JOB' in create
    assert ') + $secrets + @("--env-vars") + $envv + $run)' in create
    assert '"--trigger-type", "Schedule"' in create
    assert '"--cpu", "0.5", "--memory", "1.0Gi"' in create


def test_the_status_job_carries_the_graph_and_the_bot_and_nothing_else() -> None:
    """DSP-SEC-04: the job carries only the dispatcher's graph and the bot."""
    body = _function("Deploy-StatusJob")
    assert "$telegram = Get-TelegramConfig" in body
    assert "$envv = @($graph.envVars) + @($telegram.envVars)\n" in body
    assert "$secrets = @($graph.secrets) + @($telegram.secrets)\n" in body
    code = "\n".join(
        line for line in body.splitlines() if not line.lstrip().startswith("#")
    )
    assert not re.search(r"ServiceBus|SENSOR|identity|workspace", code, re.I)
    assert (
        'Deploy-StatusJob $ghcr (Get-GraphConfig "dispatcher") | Out-Null'
        in _function("Up")
    )


def test_the_job_is_read_back_from_the_resource_and_its_vocabulary_set() -> None:
    """DSP-DEP-02: resource read-back and vocabulary determine the one verdict."""
    body = _function("Deploy-StatusJob")
    assert (
        '$jobOk = ($null -ne $state) -and ((Get-JobState $STATUS_JOB) -eq "Succeeded")'
        in body
    )
    assert "$vocabOk = $jobOk -and (Set-JobVocabulary $STATUS_JOB)" in body
    assert "$ok = $secretOk -and $jobOk -and $vocabOk" in body
    assert body.count("Check ") == 1
    assert 'Check $ok "$STATUS_JOB $verb ($cron UTC)"' in body
    assert "return $ok" in body
    assert (
        body.index("Get-JobState")
        < body.index("Set-JobVocabulary")
        < body.index("Check ")
    )


def test_set_job_vocabulary_sets_and_reads_back_the_job_it_is_given() -> None:
    """DSP-DEP-02: the generic setter and dispatcher callers name their job."""
    assert "function Set-JobVocabulary([string]$job)" in _script()
    body = _function("Set-JobVocabulary")
    assert '"--name", $job' in body
    assert 'return (Get-JobState $job) -eq "Succeeded"' in body
    assert "$DISPATCHER_JOB" not in body
    assert "$STATUS_JOB" not in body
    assert "if ($null -eq $state) { return $false }" in body
    assert (
        _function("Deploy-DispatcherJob").count("(Set-JobVocabulary $DISPATCHER_JOB)")
        == 2
    )
    assert "(Set-JobVocabulary $DISPATCHER_JOB)" in _function("Enable-ContainerSensor")
    assert "$jobOk = Set-JobVocabulary $DISPATCHER_JOB" in _function(
        "Enable-Vocabulary"
    )


def test_a_full_up_deploys_the_status_job_after_the_dispatchers() -> None:
    """DSP-DEP-02: full up deploys dispatcher, status, then sensor."""
    body = _function("Up")
    dispatcher = (
        'Deploy-DispatcherJob $ghcr (Get-GraphConfig "dispatcher") '
        '(Get-ServiceBusConfig "dispatcher")'
    )
    status = 'Deploy-StatusJob $ghcr (Get-GraphConfig "dispatcher") | Out-Null'
    assert (
        body.index(dispatcher)
        < body.index(status)
        < body.index("Enable-ContainerSensor | Out-Null")
    )


def test_the_vocabulary_step_sets_the_status_job_and_fails_on_it() -> None:
    """DSP-DEP-02: the status vocabulary verdict contributes to the step."""
    body = _function("Enable-Vocabulary")
    assert "$statusOk = Set-JobVocabulary $STATUS_JOB" in body
    assert 'Check $statusOk "graph vocabulary on $STATUS_JOB"' in body
    assert "return $ok -and $jobOk -and $statusOk" in body


def test_the_env_guard_holds_the_status_job_and_an_absent_target_has_no_keys() -> None:
    """DSP-DEP-02: preserve hand-set status keys and ignore an absent target."""
    body = _function("Assert-FleetEnvPreserved")
    assert (
        '$statusPlanned = @("POSTGRES_DSN", "TELEGRAM_BOT_TOKEN", "TELEGRAM_CHAT_ID")'
        in body
    )
    assert (
        "$ok = (Assert-EnvPreserved $STATUS_JOB "
        "(Get-LiveJobEnvNames $STATUS_JOB) $statusPlanned) -and $ok" in body
    )
    assert (
        "Where-Object { $_ -and $planned -notcontains $_ "
        "-and $DropEnv -notcontains $_ }" in _function("Assert-EnvPreserved")
    )


def test_the_role_flip_moves_the_status_jobs_dsn_with_the_dispatchers() -> None:
    """DSP-SEC-04 / DSP-DEP-02: the status credential follows the dispatcher."""
    flip = _function("Flip-PostgresRoles")
    assert flip.index("$ok = (Set-DispatcherPostgresDsn) -and $ok") < flip.index(
        "$ok = (Set-StatusPostgresDsn) -and $ok"
    )
    body = _function("Set-StatusPostgresDsn")
    assert '$graph = Get-GraphConfig "dispatcher"' in body
    assert "job secret set --name $STATUS_JOB" in body
    assert "--secrets $graph.secrets" in body
    assert "$secretOk = $LASTEXITCODE -eq 0" in body
    assert "job update --name $STATUS_JOB" in body
    assert "--set-env-vars $graph.envVars" in body
    assert 'return $secretOk -and $state -eq "Succeeded"' in body


def test_down_deletes_the_status_job_and_the_action_deploys_it_alone() -> None:
    """DSP-DEP-02: down deletes status; its standalone action fails loudly."""
    body = _function("Down")
    assert "az containerapp job delete --name $STATUS_JOB" in body
    assert 'Check $true "deleted $STATUS_JOB job"' in body
    source = _script()
    declared = re.search(r"\[ValidateSet\((.*?)\)\]", source, re.S)
    assert declared is not None
    assert "'status-job'" in declared.group(1)
    action = (
        source.split("switch ($Action)", 1)[1]
        .split("'status-job' {", 1)[1]
        .split("'down'", 1)[0]
    )
    assert "Load-DotEnv" in action
    assert (
        'if (-not (Deploy-StatusJob (Load-Json "ghcr.local.json") '
        '(Get-GraphConfig "dispatcher")))' in action
    )
    assert 'throw "status job not deployed"' in action
    assert "Up" not in action
    assert "Deploy-DispatcherJob" not in action
