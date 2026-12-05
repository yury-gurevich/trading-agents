# deploy-agents.ps1 — One-command fleet deploy/teardown for Azure Container Apps.
#
#   pwsh infra/deploy-agents.ps1 preflight   # just the readiness checks
#   pwsh infra/deploy-agents.ps1 up -Tag s103 # preflight → schema → master → 15 agents + cron job
#   pwsh infra/deploy-agents.ps1 down         # delete apps + both jobs
#   pwsh infra/deploy-agents.ps1 status-job -Tag s301 # the /status job alone (DL-337)
#   pwsh infra/deploy-agents.ps1 sensor       # the job's identity + workspace read (DL-301)
#   pwsh infra/deploy-agents.ps1 fleet-sleep  # the job stops and starts the apps (DL-338)
#
# Operator tunables and the dispatcher cron come from the pack
# (orchestration/packs/trading_tunables.json), never from live cluster state: a
# full `up` REPLACES each app's env set, so anything set by hand was silently
# reverted to its code default (DL-100). `up` refuses if it would drop a live env
# key the pack does not carry; -DropEnv KEY1,KEY2 acknowledges an intended removal.
#
# Creds (all gitignored): infra/ghcr.local.json and infra/key-vault.local.json.
# POSTGRES_DSN is the schema/admin DSN; fleet roles use per-target DSNs.

param(
  [ValidateSet('preflight', 'up', 'postgres-flip', 'servicebus-flip', 'sensor', 'fleet-sleep', 'llm-candidates', 'vocabulary', 'status-job', 'down')]
  [string]$Action = 'preflight',
  [string]$Tag = 'latest',
  # DL-294 amendment 1: one readiness check, at the wake, before the 22:30 UTC dispatch.
  [string]$MasterScaleStart = '0 22 * * 1-5',
  # DL-294: weekdays only, one hour. The dispatcher places no run on a weekend.
  [string]$AgentScaleStart = '30 22 * * 1-5',
  [string]$ScaleEnd = '30 23 * * 1-5',
  [string]$ScaleTimezone = 'UTC',
  [int]$ScaleDesiredReplicas = 1,
  [string]$DispatcherCron = '',
  [string[]]$DropEnv = @(),
  [switch]$UseSharedPostgresDsn,
  [switch]$UseSharedServiceBusDsn
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

# ── Config ────────────────────────────────────────────────────────────────────
$SUB = "5ef50a27-50a4-4d90-9695-da61b2309cf3"
$RG = "trading-agents"
$ENV_NAME = "trading-agents-env"
$REGISTRY = "ghcr.io"
$OWNER = "yury-gurevich"
$DISPATCHER_JOB = "dispatcher-cron"
# DL-337: the operator's /status, answered on the dispatcher's image. A fire ends
# well before the next tick, so two never read the bot at once.
# Every five minutes, all day, two off the dispatcher's ticks (the operator). Not in the
# tunables pack: a pack edit marks every replayed session before it unclean (DL-337).
$STATUS_JOB = "status-cron"
$STATUS_CRON = "2-59/5 * * * *"
$STATUS_TIMEOUT_SECONDS = 240
$POSTGRES_APP_SECRET = "postgres-dsn" # pragma: allowlist secret
$SERVICEBUS_APP_SECRET = "servicebus-connection-string" # pragma: allowlist secret
$SERVICEBUS_BUNDLE_SECRET = "servicebus-connection-strings" # pragma: allowlist secret
# DL-301: the container sensor reads this one workspace, with this one role.
$LOG_WORKSPACE = "trading-agents-logs"
$SENSOR_ROLE = "Log Analytics Reader"
$SENSOR_ENV = "LOG_ANALYTICS_WORKSPACE_ID"
# DL-338: the dispatcher job stops the apps once the night's run is done and starts
# them after the window. Its identity holds this one custom role on this group.
$SLEEP_ROLE = "trading-agents-fleet-sleep"
$SLEEP_ACTIONS = @(
  "Microsoft.App/containerApps/read",
  "Microsoft.App/containerApps/start/action",
  "Microsoft.App/containerApps/stop/action"
)
$SLEEP_SCOPE_ENV = "FLEET_SLEEP_SCOPE"
$SLEEP_APPS_ENV = "FLEET_SLEEP_APPS"
# Container App name → GHCR image suffix (app names can't contain underscores).
$AGENTS = [ordered]@{
  scanner = "scanner"; analyst = "analyst"; "portfolio-manager" = "portfolio_manager"
  "deliberator-manager" = "deliberator"; "deliberator-proponent" = "deliberator"
  "deliberator-opponent" = "deliberator"
  execution = "execution"; monitor = "monitor"; reporter = "reporter"
  forecaster = "forecaster"; operator = "operator"; supervisor = "supervisor"
  curator = "curator"; researcher = "researcher"; provider = "provider"
}

# ── UI helpers ────────────────────────────────────────────────────────────────
function Line($t) { Write-Host "│ $t" }
function Head($t) { Write-Host "│" ; Write-Host "│ $t" -ForegroundColor Yellow }
function Top($t) { Write-Host ("┌─ $t " + ("─" * [Math]::Max(0, 54 - $t.Length))) -ForegroundColor Cyan }
function Bot { Write-Host "└────────────────────────────────────────────────────────────" -ForegroundColor Cyan }
# Every [XX] is recorded, not just printed. A deploy that cannot report its own
# failure is the defect that let the 2026-08-02 :s155 attempt print "Fleet
# deployed" and exit 0 after all 15 agents failed (DL-85).
$script:Failures = @()

function Check($ok, $label) {
  if ($ok) { Write-Host "│   " -NoNewline; Write-Host "[OK] " -ForegroundColor Green -NoNewline; Write-Host $label }
  else {
    $script:Failures += $label
    Write-Host "│   " -NoNewline; Write-Host "[XX] " -ForegroundColor Red -NoNewline; Write-Host $label
  }
}

function Reset-Failures { $script:Failures = @() }

# `az` on Windows is az.cmd, a cmd.exe batch wrapper, so every invocation
# inherits cmd's ~8,191-character command-line ceiling. GRAPH_VOCABULARY_B64
# alone is >12,000 characters, so it cannot be passed at all through that
# wrapper — not even in a call carrying nothing else (measured: 12,053 chars →
# "The command line is too long.", exit 1). Invoking the CLI's own Python
# entry point goes through CreateProcess instead, whose limit is 32,767.
# Resolved once; falls back to `az` where the interpreter is not found (Linux,
# CI, a differently-packaged install), which is safe because those paths do not
# have cmd's ceiling. See DL-85.
$script:AzPython = $null
function Get-AzPython {
  if ($null -ne $script:AzPython) { return $script:AzPython }
  $script:AzPython = ""
  $cmd = Get-Command az -ErrorAction SilentlyContinue
  if ($cmd -and $cmd.Source -and $cmd.Source.EndsWith(".cmd")) {
    # …\CLI2\wbin\az.cmd → …\CLI2\python.exe
    $candidate = Join-Path (Split-Path (Split-Path $cmd.Source -Parent) -Parent) "python.exe"
    if (Test-Path $candidate) { $script:AzPython = $candidate }
  }
  return $script:AzPython
}

# Run an az command and return its STDOUT. stderr goes to a file and never into
# the returned value.
#
# The old shape merged with `2>&1` and took "the last non-empty line that does
# not start with WARNING:". Its own comment admitted it could not trust order —
# and that is exactly the defect (row Q). The containerapp extension writes more
# than the WARNING banner to stderr, and **any** such line arriving *after* the
# tsv value becomes "the state". Reproduced 2026-08-05 with a stub emitting
# `Succeeded` on stdout and a deprecation notice on stderr afterwards: the old
# heuristic returns the notice text, so `$state -eq "Succeeded"` is false and
# every target prints [XX] while the deploy actually succeeded — the :s155 run,
# and again on 2026-08-05 with "Deploy FAILED for 17 target(s)", exit 1, all of
# it wrong. Separating the streams returns `Succeeded` and needs no filtering.
#
# stderr is still surfaced on failure: the old `2>$null` hid "The command line is
# too long." fifteen times over (DL-85), and that must not come back.
function Invoke-Az([string[]]$azArgs) {
  $py = Get-AzPython
  $errFile = [System.IO.Path]::GetTempFileName()
  try {
    if ($py) { $out = & $py -m azure.cli @azArgs 2>$errFile }
    else { $out = az @azArgs 2>$errFile }
    if ($LASTEXITCODE -ne 0) {
      foreach ($line in @(Get-Content -LiteralPath $errFile -ErrorAction SilentlyContinue)) {
        Write-Host "      $line" -ForegroundColor DarkYellow
      }
      foreach ($line in @($out)) { Write-Host "      $line" -ForegroundColor DarkYellow }
      return $null
    }
    return (@($out) | ForEach-Object { "$_".Trim() } | Where-Object { $_ } | Select-Object -Last 1)
  }
  finally { Remove-Item -LiteralPath $errFile -ErrorAction SilentlyContinue }
}

# Read provisioning state from the resource itself, not from the output of the
# call that changed it. Row Q's recommended fix: a mutating call's stream carries
# banners and notices, while `show` answers one question with one value. A deploy
# is the one operation with no cheap undo, so its report is worth a second call.
#
# 🪤 This is not only about provisioning state — the same rule covers CONFIG.
# Measured 2026-09-22: `az containerapp update ... --query properties.template.scale`
# returned the cron rule's metadata as four EMPTY STRINGS (start, end, timezone,
# desiredReplicas) while `az containerapp show` on the same app, seconds later,
# returned every value intact and identical to an untouched sibling app. The
# update response simply does not populate that block. Read as state, it says the
# wake window has been wiped, which is indistinguishable from the real thing:
# an app that never wakes runs nothing and reports no error. That false reading
# cost two needless "restore" calls chasing config damage that had never happened.
# Whatever the question is — provisioning state, image, scale, env — ask `show`.
function Get-AppState([string]$name) {
  return Invoke-Az @(
    "containerapp", "show", "--name", $name, "--resource-group", $RG,
    "--subscription", $SUB, "--query", "properties.provisioningState", "-o", "tsv"
  )
}

function Get-JobState([string]$name) {
  return Invoke-Az @(
    "containerapp", "job", "show", "--name", $name, "--resource-group", $RG,
    "--subscription", $SUB, "--query", "properties.provisioningState", "-o", "tsv"
  )
}

# ── Cred loaders ──────────────────────────────────────────────────────────────
function Load-Json($name) {
  $p = Join-Path $PSScriptRoot $name
  if (Test-Path $p) { return Get-Content $p -Raw | ConvertFrom-Json }
  $envName = switch ($name) {
    "ghcr.local.json" { "GHCR_LOCAL_JSON" }
    "key-vault.local.json" { "KEY_VAULT_LOCAL_JSON" }
    default { "" }
  }
  if (-not $envName) { return $null }
  $raw = [Environment]::GetEnvironmentVariable($envName, "Process")
  if (-not $raw) { return $null }
  $raw | ConvertFrom-Json
}

function Load-DotEnv {
  $p = Join-Path $PSScriptRoot "..\.env"
  if (-not (Test-Path $p)) { return }
  foreach ($line in Get-Content $p) {
    $trimmed = $line.Trim()
    if (-not $trimmed -or $trimmed.StartsWith("#")) { continue }
    $idx = $line.IndexOf("=")
    if ($idx -lt 1) { continue }
    $key = $line.Substring(0, $idx).Trim()
    $value = $line.Substring($idx + 1).Trim()
    if (($value.StartsWith('"') -and $value.EndsWith('"')) -or ($value.StartsWith("'") -and $value.EndsWith("'"))) {
      $value = $value.Substring(1, $value.Length - 2)
    }
    if (-not [Environment]::GetEnvironmentVariable($key, "Process")) {
      [Environment]::SetEnvironmentVariable($key, $value, "Process")
    }
  }
}

function Test-PostgresDsn {
  if (-not $env:POSTGRES_DSN) { return $false }
  $py = "import os, psycopg; d=os.environ.get('POSTGRES_DSN',''); " +
        "c=psycopg.connect(d, connect_timeout=10); cur=c.cursor(); " +
        "cur.execute('SELECT 1'); row=cur.fetchone(); c.close(); " +
        "raise SystemExit(0 if row and row[0] == 1 else 1)"
  uv run --extra runtime python -c $py *> $null
  return $LASTEXITCODE -eq 0
}

function Test-ServiceBusImports {
  # A package can look installed while being unusable: a corrupt azure-core
  # (dist-info with no RECORD file, so uv and pip both still list it) left
  # azure/core/ with subdirectories and zero .py files. Prepare-ServiceBusRoutes
  # imports the admin client lazily inside main(), so that ImportError surfaced
  # mid-procedure -- after `alembic upgrade head` had already migrated -- rather
  # than here. Preflight checked every input to the step and never that the step
  # could import its own dependency.
  $py = "import azure.core.credentials; " +
        "from azure.servicebus.management import ServiceBusAdministrationClient"
  uv run --extra azure python -c $py *> $null
  return $LASTEXITCODE -eq 0
}

function Get-PostgresDsnEnvName($target) {
  return "POSTGRES_DSN_" + $target.ToUpperInvariant().Replace("-", "_")
}

function Get-PostgresDsnSecretName($target) {
  return "postgres-dsn-" + $target.ToLowerInvariant().Replace("_", "-")
}

function Get-KeyVaultName {
  if ($env:POSTGRES_ROLE_KEY_VAULT) { return $env:POSTGRES_ROLE_KEY_VAULT }
  $kv = Load-Json "key-vault.local.json"
  if (-not $kv -or -not $kv.vault_url) { return "" }
  try { return ([uri]$kv.vault_url).Host.Split(".")[0] } catch { return "" }
}

function Get-TargetPostgresDsn($target) {
  if ($UseSharedPostgresDsn) { return $env:POSTGRES_DSN }
  $envName = Get-PostgresDsnEnvName $target
  $value = [Environment]::GetEnvironmentVariable($envName, "Process")
  if ($value) { return $value }
  $vault = Get-KeyVaultName
  if (-not $vault) { return "" }
  $secretName = Get-PostgresDsnSecretName $target
  $value = az keyvault secret show --vault-name $vault --name $secretName `
    --query value -o tsv 2>$null
  if ($LASTEXITCODE -ne 0) { return "" }
  return $value.Trim()
}

function Get-GraphConfig($target = "") {
  if ($target) {
    $secretValue = Get-TargetPostgresDsn $target
    if (-not $secretValue) {
      $envName = Get-PostgresDsnEnvName $target
      $secretName = Get-PostgresDsnSecretName $target
      throw "per-role Postgres DSN missing for $target ($envName or Key Vault $secretName)"
    }
    return [pscustomobject]@{
      mode = "postgres"
      envVars = @("POSTGRES_DSN=secretref:$POSTGRES_APP_SECRET")
      secrets = @("$POSTGRES_APP_SECRET=$secretValue")
    }
  }
  if ($env:POSTGRES_DSN) {
    return [pscustomobject]@{
      mode = "postgres"
      envVars = @("POSTGRES_DSN=secretref:$POSTGRES_APP_SECRET")
      secrets = @("$POSTGRES_APP_SECRET=$($env:POSTGRES_DSN)")
    }
  }
  throw "POSTGRES_DSN is required after ADR-0014; Neo4j env-var rollback was removed in S118"
}

function Get-SharedServiceBusConnectionString {
  $conn = $env:AZURE_SERVICEBUS_CONNECTION_STRING
  if (-not $conn) { $conn = $env:SERVICEBUS_CONNECTION_STRING }
  return $conn
}

function Get-ServiceBusConnectionEnvName($target) {
  return "AZURE_SERVICEBUS_CONNECTION_STRING_" + $target.ToUpperInvariant().Replace("-", "_")
}

function Get-ServiceBusSecretName($target) {
  return "servicebus-connection-string-" + $target.ToLowerInvariant().Replace("_", "-")
}

function Get-ServiceBusBundleSecretName($target) {
  return "servicebus-connection-strings-" + $target.ToLowerInvariant().Replace("_", "-")
}

function Get-ServiceBusKeyVaultName {
  if ($env:SERVICEBUS_SAS_KEY_VAULT) { return $env:SERVICEBUS_SAS_KEY_VAULT }
  return Get-KeyVaultName
}

function Get-KeyVaultSecretValue($vault, $secretName) {
  if (-not $vault) { return "" }
  $value = az keyvault secret show --vault-name $vault --name $secretName `
    --query value -o tsv 2>$null
  if ($LASTEXITCODE -ne 0) { return "" }
  return $value.Trim()
}

function Get-TelegramConfig {
  $vault = Get-KeyVaultName
  $token = Get-KeyVaultSecretValue $vault "telegram-bot-token"
  $chatId = Get-KeyVaultSecretValue $vault "telegram-chat-id"
  if (-not $token -or -not $chatId) {
    throw "Telegram secrets missing from Key Vault"
  }
  return [pscustomobject]@{
    envVars = @(
      "TELEGRAM_BOT_TOKEN=secretref:telegram-bot-token",
      "TELEGRAM_CHAT_ID=secretref:telegram-chat-id"
    )
    secrets = @("telegram-bot-token=$token", "telegram-chat-id=$chatId")
  }
}

function Get-TargetServiceBusConnectionString($target) {
  if ($UseSharedServiceBusDsn) { return Get-SharedServiceBusConnectionString }
  $envName = Get-ServiceBusConnectionEnvName $target
  $value = [Environment]::GetEnvironmentVariable($envName, "Process")
  if ($value) { return $value }
  return Get-KeyVaultSecretValue (Get-ServiceBusKeyVaultName) (Get-ServiceBusSecretName $target)
}

function Get-TargetServiceBusBundle($target) {
  if ($UseSharedServiceBusDsn) { return "" }
  return Get-KeyVaultSecretValue (Get-ServiceBusKeyVaultName) (Get-ServiceBusBundleSecretName $target)
}

function Get-ServiceBusConfig($target = "") {
  if ($target) {
    $conn = Get-TargetServiceBusConnectionString $target
    if (-not $conn) {
      $envName = Get-ServiceBusConnectionEnvName $target
      $secretName = Get-ServiceBusSecretName $target
      throw "per-target Service Bus SAS missing for $target ($envName or Key Vault $secretName)"
    }
    $envVars = @("AZURE_SERVICEBUS_CONNECTION_STRING=secretref:$SERVICEBUS_APP_SECRET")
    $secrets = @("$SERVICEBUS_APP_SECRET=$conn")
    $bundle = Get-TargetServiceBusBundle $target
    if ($bundle) {
      $envVars += @("AZURE_SERVICEBUS_CONNECTION_STRINGS_JSON=secretref:$SERVICEBUS_BUNDLE_SECRET")
      $secrets += @("$SERVICEBUS_BUNDLE_SECRET=$bundle")
    }
    return [pscustomobject]@{ envVars = $envVars; secrets = $secrets }
  }
  $conn = Get-SharedServiceBusConnectionString
  if ($conn) {
    return [pscustomobject]@{
      envVars = @("AZURE_SERVICEBUS_CONNECTION_STRING=secretref:$SERVICEBUS_APP_SECRET")
      secrets = @("$SERVICEBUS_APP_SECRET=$conn")
    }
  }
  throw "AZURE_SERVICEBUS_CONNECTION_STRING or SERVICEBUS_CONNECTION_STRING is required for distributed serve transport"
}

function Upgrade-PostgresSchema {
  Top "POSTGRES SCHEMA"
  uv run --extra runtime --extra postgres alembic -c infra/migrations/alembic.ini upgrade head
  $ok = $LASTEXITCODE -eq 0
  Check $ok "alembic upgrade head"
  Bot
  if (-not $ok) { throw "alembic upgrade head failed" }
}

function Prepare-ServiceBusRoutes {
  Top "SERVICE BUS ROUTES"
  uv run --extra azure python scripts/servicebus_prepare_routes.py
  $ok = $LASTEXITCODE -eq 0
  Check $ok "served request topics + subscriptions"
  Bot
  if (-not $ok) { throw "Service Bus route preparation failed" }
}

# The peer replica count follows the pack's declared debate concurrency, never a
# literal -- the same defect shape as the literal cron default that reverted
# `30 22 * * 1-5` to daily. S172 shipped the dial at K=1 on purpose (DL-153,
# DL-145: K>1 measured 1.78x of a possible 4x and, on one of two runs, 6
# dead-lettered peer replies with 2 of 15 orders failing open). A hardcoded 4 here
# provisioned the worker half of the fan-out the pack deliberately withheld --
# measured live on the 2026-09-05 `up` to :s198, which took both peers from
# max/desired 1 to 4 while the pack still said 1.
function Resolve-DebateConcurrency {
  $apps = (Load-Tunables).apps
  if (@($apps.PSObject.Properties.Name) -notcontains 'deliberator-manager') { return 1 }
  $value = $apps.'deliberator-manager'.DELIBERATOR_DEBATE_CONCURRENCY
  $parsed = 0
  if (-not [int]::TryParse([string]$value, [ref]$parsed)) { return 1 }
  if ($parsed -lt 1) { return 1 }
  return $parsed
}

function Get-AppMaxReplicas($name) {
  if ($name -in @("deliberator-proponent", "deliberator-opponent")) { return (Resolve-DebateConcurrency) }
  if ($name -eq "deliberator-manager") { return 1 }
  return 1
}

function Get-AppDesiredReplicas($name) {
  if ($name -in @("deliberator-proponent", "deliberator-opponent")) { return (Resolve-DebateConcurrency) }
  return $ScaleDesiredReplicas
}

function Get-CronScaleArgs($ruleName, $start, $maxReplicas = 1, $desiredReplicas = $ScaleDesiredReplicas) {
  return @(
    "--min-replicas", "0", "--max-replicas", $maxReplicas,
    "--scale-rule-name", $ruleName,
    "--scale-rule-type", "cron",
    "--scale-rule-metadata",
    "timezone=$ScaleTimezone",
    "start=$start",
    "end=$ScaleEnd",
    "desiredReplicas=$desiredReplicas"
  )
}

# ── Operator tunables: the pack is the source of truth, not the cluster ───────
# A `containerapp create` against an existing app REPLACES its env set. Measured
# 2026-08-08: one `up` wiped SCANNER_CANDIDATE_CAP=25, MAX_POSITION_PCT=0.01
# (a silent 10x position size), MAX_POSITIONS=60 and reverted the weekday-only
# dispatcher cron — every one of them under a green [OK]. The values now live in
# the pack, and the guard below refuses to deploy over anything the pack forgot.
function Load-Tunables {
  $p = Join-Path $PSScriptRoot '..\orchestration\packs\trading_tunables.json'
  # Absence is a broken checkout, not an empty config: proceeding would deploy
  # code defaults over the operator's fleet, which is the defect itself.
  if (-not (Test-Path $p)) { throw "tunables pack missing: $p" }
  return Get-Content $p -Raw | ConvertFrom-Json
}

function Get-AppTunables($name) {
  $apps = (Load-Tunables).apps
  if (@($apps.PSObject.Properties.Name) -notcontains $name) { return @() }
  return @($apps.$name.PSObject.Properties | ForEach-Object { "$($_.Name)=$($_.Value)" })
}

function Load-LlmPack {
  $p = Join-Path $PSScriptRoot '..\orchestration\packs\trading_llm.json'
  if (-not (Test-Path $p)) { throw "LLM pack missing: $p" }
  return Get-Content $p -Raw | ConvertFrom-Json
}

function Get-AppLlmEnv($name) {
  $pack = Load-LlmPack
  if (@($pack.apps.PSObject.Properties.Name) -notcontains $name) { return @() }
  # The first candidate's vendor is the declared provider (DL-289).
  return @("$($pack.apps.$name)=$(@($pack.candidates)[0].vendor)")
}

function Resolve-DispatcherCron {
  # An explicit -DispatcherCron still wins; the script literal no longer exists,
  # because a literal default is what reverted `30 22 * * 1-5` to daily.
  if ($DispatcherCron) { return $DispatcherCron }
  return (Load-Tunables).dispatcher.cron
}

function Get-AgentEnv($name, $masterUrl, $pubB64) {
  $agentGraph = Get-GraphConfig $name
  $agentServiceBus = Get-ServiceBusConfig $name
  $envv = @("MASTER_URL=$masterUrl", "MASTER_PUBLIC_KEY_PEM_B64=$pubB64") +
  @($agentGraph.envVars) + @($agentServiceBus.envVars)
  if ($name.StartsWith("deliberator-")) {
    $envv += @(
      "DELIBERATOR_ROLE=$($name.Substring('deliberator-'.Length))",
      "DELIBERATOR_INSTANCE_NAME=$name"
    )
  }
  if ($name -eq "portfolio-manager") {
    $envv += @(Get-IssuerMapEnv)
  }
  $llmEnv = @(Get-AppLlmEnv $name)
  $llmKeys = @($llmEnv | ForEach-Object { ($_ -split '=', 2)[0] })
  $tunables = @(Get-AppTunables $name | Where-Object {
    $llmKeys -notcontains ($_ -split '=', 2)[0]
  })
  return $envv + $tunables + $llmEnv
}

function Get-LiveEnvNames($name) {
  $raw = az containerapp show --name $name --resource-group $RG --subscription $SUB `
    --query "properties.template.containers[0].env[].name" -o tsv 2>$null
  if ($LASTEXITCODE -ne 0 -or -not $raw) { return @() }
  return @($raw -split "`r?`n" | Where-Object { $_ })
}

function Get-LiveJobEnvNames($name) {
  $raw = az containerapp job show --name $name --resource-group $RG --subscription $SUB `
    --query "properties.template.containers[0].env[].name" -o tsv 2>$null
  if ($LASTEXITCODE -ne 0 -or -not $raw) { return @() }
  return @($raw -split "`r?`n" | Where-Object { $_ })
}

function Assert-EnvPreserved($name, [string[]]$liveNames, [string[]]$plannedNames) {
  # GRAPH_VOCABULARY_B64 is set by its own narrow call after create (DL-85), so
  # it is planned even though it never appears in the create line.
  $planned = @($plannedNames) + @("GRAPH_VOCABULARY_B64")
  # A target not yet created reads as no names; piped, that $null is one item (DL-337).
  $dropped = @($liveNames | Where-Object { $_ -and $planned -notcontains $_ -and $DropEnv -notcontains $_ })
  $label = "$name env preserved"
  if ($dropped.Count -gt 0) {
    $label = "$name would DROP: $($dropped -join ', ') — add to the tunables pack, or pass -DropEnv"
  }
  Check ($dropped.Count -eq 0) $label
  return $dropped.Count -eq 0
}

function Assert-FleetEnvPreserved {
  # Runs BEFORE the first create, so a refusal leaves the fleet untouched rather
  # than half-deployed. Master is not checked: its env is wholly deploy-built
  # (grants, secret map, Key Vault) and carries no operator tunable.
  Top "ENV PRESERVATION"
  $ok = $true
  foreach ($name in $AGENTS.Keys) {
    $planned = @(Get-AgentEnv $name "url" "pub" | ForEach-Object { ($_ -split "=", 2)[0] })
    $ok = (Assert-EnvPreserved $name (Get-LiveEnvNames $name) $planned) -and $ok
  }
  $dispatcherPlanned = @("POSTGRES_DSN", "TELEGRAM_BOT_TOKEN", "TELEGRAM_CHAT_ID", $SENSOR_ENV) +
  @($SLEEP_SCOPE_ENV, $SLEEP_APPS_ENV) +
  @((Get-ServiceBusConfig "dispatcher").envVars | ForEach-Object { ($_ -split "=", 2)[0] })
  $ok = (Assert-EnvPreserved $DISPATCHER_JOB (Get-LiveJobEnvNames $DISPATCHER_JOB) $dispatcherPlanned) -and $ok
  $statusPlanned = @("POSTGRES_DSN", "TELEGRAM_BOT_TOKEN", "TELEGRAM_CHAT_ID")
  $ok = (Assert-EnvPreserved $STATUS_JOB (Get-LiveJobEnvNames $STATUS_JOB) $statusPlanned) -and $ok
  Bot
  return $ok
}

function Get-FleetPostgresTargets {
  return @("master") + @($AGENTS.Keys) + @("dispatcher")
}

function Get-FleetServiceBusTargets {
  return @($AGENTS.Keys) + @("dispatcher")
}

function Deploy-DispatcherJob($ghcr, $graph, $serviceBus) {
  Top "DEPLOY DISPATCHER JOB"
  $cron = Resolve-DispatcherCron
  $telegram = Get-TelegramConfig
  # Vocabulary is set separately below, never on this line (DL-85).
  $envv = @("POSTGRES_DSN=secretref:postgres-dsn") + @($serviceBus.envVars) + @($telegram.envVars)
  $secrets = @($graph.secrets) + @($serviceBus.secrets) + @($telegram.secrets)
  $image = "$REGISTRY/$OWNER/trading-agents-dispatcher:$Tag"
  $exists = az containerapp job show --name $DISPATCHER_JOB --resource-group $RG `
    --subscription $SUB --query name -o tsv 2>$null
  if ($exists) {
    $jobId = az containerapp job show --name $DISPATCHER_JOB --resource-group $RG `
      --subscription $SUB --query id -o tsv 2>$null
    az resource update --ids $jobId --set properties.configuration.triggerType=Schedule `
      properties.configuration.scheduleTriggerConfig.cronExpression="$cron" `
      2>$null | Out-Null
    az containerapp job secret set --name $DISPATCHER_JOB --resource-group $RG `
      --subscription $SUB --secrets $secrets -o none 2>$null | Out-Null
    $secretOk = $LASTEXITCODE -eq 0
    $state = az containerapp job update --name $DISPATCHER_JOB --resource-group $RG `
      --subscription $SUB --image $image --cron-expression $cron `
      --replica-timeout 1800 --replica-retry-limit 0 --parallelism 1 `
      --replica-completion-count 1 --set-env-vars $envv `
      --query properties.provisioningState -o tsv 2>$null
    $vocabOk = ($state -eq "Succeeded") -and (Set-JobVocabulary $DISPATCHER_JOB)
    Check ($secretOk -and $state -eq "Succeeded" -and $vocabOk) "$DISPATCHER_JOB updated ($cron UTC)"
  }
  else {
    $state = az containerapp job create --name $DISPATCHER_JOB --resource-group $RG `
      --environment $ENV_NAME --subscription $SUB --trigger-type Schedule `
      --cron-expression $cron --image $image `
      --registry-server $REGISTRY --registry-username $ghcr.username `
      --registry-password $ghcr.pat --replica-timeout 1800 `
      --replica-retry-limit 0 --parallelism 1 --replica-completion-count 1 `
      --cpu 0.5 --memory 1.0Gi --secrets $secrets --env-vars $envv `
      --query properties.provisioningState -o tsv 2>$null
    $vocabOk = ($state -eq "Succeeded") -and (Set-JobVocabulary $DISPATCHER_JOB)
    Check ($state -eq "Succeeded" -and $vocabOk) "$DISPATCHER_JOB created ($cron UTC)"
  }
  Bot
}

function Deploy-StatusJob($ghcr, $graph) {
  # DL-337: one status fire every five minutes, all day. The graph and the bot only:
  # no Service Bus, no sensor identity. Command and timeout are set on create and on
  # every update, so a job left on the dispatcher's command is put right.
  Top "DEPLOY STATUS JOB"
  $cron = $STATUS_CRON
  $telegram = Get-TelegramConfig
  $envv = @($graph.envVars) + @($telegram.envVars)
  $secrets = @($graph.secrets) + @($telegram.secrets)
  $image = "$REGISTRY/$OWNER/trading-agents-dispatcher:$Tag"
  $run = @(
    "--cron-expression", $cron, "--image", $image,
    "--replica-timeout", "$STATUS_TIMEOUT_SECONDS", "--replica-retry-limit", "0",
    "--parallelism", "1", "--replica-completion-count", "1",
    "--command", "python", "--args", "scripts/answer_status.py",
    "--query", "properties.provisioningState", "-o", "tsv"
  )
  $exists = az containerapp job show --name $STATUS_JOB --resource-group $RG `
    --subscription $SUB --query name -o tsv 2>$null
  if ($exists) {
    $secretOk = $null -ne (Invoke-Az (@(
          "containerapp", "job", "secret", "set", "--name", $STATUS_JOB,
          "--resource-group", $RG, "--subscription", $SUB, "--secrets"
        ) + $secrets + @("--query", "[0].name", "-o", "tsv")))
    $state = Invoke-Az (@(
        "containerapp", "job", "update", "--name", $STATUS_JOB, "--resource-group", $RG,
        "--subscription", $SUB, "--set-env-vars"
      ) + $envv + $run)
    $verb = "updated"
  }
  else {
    $secretOk = $true
    $state = Invoke-Az (@(
        "containerapp", "job", "create", "--name", $STATUS_JOB, "--resource-group", $RG,
        "--environment", $ENV_NAME, "--subscription", $SUB, "--trigger-type", "Schedule",
        "--registry-server", $REGISTRY, "--registry-username", $ghcr.username,
        "--registry-password", $ghcr.pat, "--cpu", "0.5", "--memory", "1.0Gi",
        "--secrets"
      ) + $secrets + @("--env-vars") + $envv + $run)
    $verb = "created"
  }
  # The state comes from the resource, not from the deploying call's stream (row Q).
  $jobOk = ($null -ne $state) -and ((Get-JobState $STATUS_JOB) -eq "Succeeded")
  $vocabOk = $jobOk -and (Set-JobVocabulary $STATUS_JOB)
  $ok = $secretOk -and $jobOk -and $vocabOk
  Check $ok "$STATUS_JOB $verb ($cron UTC)"
  Bot
  return $ok
}

# ── Preflight ─────────────────────────────────────────────────────────────────
function Preflight {
  Top "FLEET PREFLIGHT"
  Load-DotEnv
  $ok = $true

  $acct = az account show --query "{n:name}" -o json 2>$null | ConvertFrom-Json
  $loggedIn = [bool]$acct
  Check $loggedIn ("Azure CLI logged in" + ($(if ($loggedIn) { " ($($acct.n))" } else { " — run: az login" })))
  $ok = $ok -and $loggedIn

  $ext = az extension list --query "[?name=='containerapp'].name" -o tsv 2>$null
  Check ([bool]$ext) "containerapp CLI extension"
  $ok = $ok -and [bool]$ext

  if ($loggedIn) {
    $envExists = az containerapp env show --name $ENV_NAME --resource-group $RG --subscription $SUB --query name -o tsv 2>$null
    Check ([bool]$envExists) "Container Apps env: $ENV_NAME"
    $ok = $ok -and [bool]$envExists
  }

  $ghcr = Load-Json "ghcr.local.json"
  Check ([bool]$ghcr) "GHCR creds (infra/ghcr.local.json)"
  $ok = $ok -and $ghcr

  try { $graph = Get-GraphConfig } catch { $graph = $null }
  Check ([bool]$graph) "schema graph config (Postgres required)"
  $ok = $ok -and [bool]$graph
  if ($graph -and $graph.mode -eq "postgres") {
    $pgOk = Test-PostgresDsn
    Check $pgOk "Postgres connect + SELECT 1"
    $ok = $ok -and $pgOk
  }

  $pgTargets = Get-FleetPostgresTargets
  $pgReady = 0
  foreach ($target in $pgTargets) {
    try {
      Get-GraphConfig $target | Out-Null
      $pgReady += 1
    } catch {}
  }
  $allPgReady = $pgReady -eq $pgTargets.Count
  Check $allPgReady "per-target Postgres DSNs: $pgReady/$($pgTargets.Count)"
  $ok = $ok -and $allPgReady

  try { $serviceBus = Get-ServiceBusConfig } catch { $serviceBus = $null }
  Check ([bool]$serviceBus) "Service Bus admin connection config"
  $ok = $ok -and [bool]$serviceBus

  $sbTargets = Get-FleetServiceBusTargets
  $sbReady = 0
  foreach ($target in $sbTargets) {
    try {
      Get-ServiceBusConfig $target | Out-Null
      $sbReady += 1
    } catch {}
  }
  $allSbReady = $sbReady -eq $sbTargets.Count
  Check $allSbReady "per-target Service Bus SAS strings: $sbReady/$($sbTargets.Count)"
  $ok = $ok -and $allSbReady

  $sbImports = Test-ServiceBusImports
  Check $sbImports "Service Bus route-prep imports (azure extra)"
  $ok = $ok -and $sbImports

  if ($ghcr) {
    $imgs = @()
    try {
      $resp = Invoke-RestMethod -Uri "https://api.github.com/user/packages?package_type=container&per_page=100" `
        -Headers @{ Authorization = "Bearer $($ghcr.pat)"; "User-Agent" = "trading-agents" }
      $imgs = @($resp | Where-Object { $_.name -like "trading-agents-*" })
    } catch {}
    $have = $imgs.Count
    Check ($have -ge 15) "GHCR images present: $have/15"
    $ok = $ok -and ($have -ge 15)
  }

  Bot
  return $ok
}

# ── Master keypair (stable, for ACTIVATE signature verification) ──────────────
function Get-MasterKeypair {
  $path = Join-Path $PSScriptRoot "master-keypair.local.json"
  if (Test-Path $path) { return Get-Content $path -Raw | ConvertFrom-Json }
  Line "generating stable master RSA keypair (first deploy)"
  $py = "from kernel.crypto import generate_keypair; import base64; " +
  "pr,pu=generate_keypair(); print(base64.b64encode(pr.encode()).decode()); " +
  "print(base64.b64encode(pu.encode()).decode())"
  $lines = (uv run python -c $py) -split "`n" | Where-Object { $_.Trim() }
  $kp = [pscustomobject]@{ priv_b64 = $lines[0].Trim(); pub_b64 = $lines[1].Trim() }
  $kp | ConvertTo-Json | Out-File $path -Encoding utf8
  return $kp
}

# ── Deploy ────────────────────────────────────────────────────────────────────
function Get-VocabularyEnv {
  # The graph write-guard vocabulary is pack data, injected as base64 the same way
  # the master's grants and secret map are (S86 / DL-12, S144 / DL-68). None of the
  # 15 images copies orchestration/packs, so GRAPH_VOCABULARY_PATH can only ever
  # resolve in local dev — base64 is the only deployable form.
  $file = Join-Path $PSScriptRoot "..\orchestration\packs\trading_graph_vocabulary.json"
  return "GRAPH_VOCABULARY_B64=" + [Convert]::ToBase64String([IO.File]::ReadAllBytes($file))
}

function Get-MasterCredentialTestsEnv {
  # Rides the master's create call (DL-296): the master refuses to start with a
  # secret map and no probes, so a create without this pack left a revision that
  # crashed until a later update delivered it.
  $file = Join-Path $PSScriptRoot "..\orchestration\packs\trading_credential_tests.json"
  return "MASTER_CREDENTIAL_TESTS_B64=" + [Convert]::ToBase64String([IO.File]::ReadAllBytes($file))
}

function Get-MasterLlmPackEnv {
  # The ordered LLM candidates ride the master's create call too (DL-289): the
  # master expands them into the probes an LLM role is activated through.
  $file = Join-Path $PSScriptRoot "..\orchestration\packs\trading_llm.json"
  return "MASTER_LLM_PACK_B64=" + [Convert]::ToBase64String([IO.File]::ReadAllBytes($file))
}

function Get-IssuerMapEnv {
  # The issuer map is trading-pack data (ADR-0012), not a PM tunable. Inject it
  # as base64 so the portfolio-manager image stays pack-agnostic like master.
  $file = Join-Path $PSScriptRoot "..\orchestration\packs\trading_issuer_map.json"
  return "PORTFOLIO_MANAGER_ISSUER_MAP_B64=" + [Convert]::ToBase64String([IO.File]::ReadAllBytes($file))
}

# The pack must NOT ride on a create/update that also carries secrets, the GHCR
# PAT and the master key: `az` is az.cmd, so every invocation inherits cmd's
# command-line ceiling, and the base64 pack alone is >12,000 characters. Set it
# in its own narrow call — the same two-step Set-AppPostgresDsn already uses.
# Shrinking the pack is not an option: its completeness is what makes the guard
# trustworthy (S143/S144). See DL-85.
function Set-AppVocabulary($name) {
  $state = Invoke-Az @(
    "containerapp", "update", "--name", $name, "--resource-group", $RG,
    "--subscription", $SUB, "--set-env-vars", (Get-VocabularyEnv),
    "--query", "properties.provisioningState", "-o", "tsv"
  )
  # $null means the call itself failed (non-zero exit, stderr already printed).
  # Otherwise ask the resource, not the call that changed it.
  if ($null -eq $state) { return $false }
  return (Get-AppState $name) -eq "Succeeded"
}

function Set-JobVocabulary([string]$job) {
  $state = Invoke-Az @(
    "containerapp", "job", "update", "--name", $job,
    "--resource-group", $RG, "--subscription", $SUB,
    "--set-env-vars", (Get-VocabularyEnv),
    "--query", "properties.provisioningState", "-o", "tsv"
  )
  if ($null -eq $state) { return $false }
  return (Get-JobState $job) -eq "Succeeded"
}

function Enable-ContainerSensor {
  # DL-301: the dispatcher job reads the platform's container events as its own
  # system-assigned identity, which holds one role on the one workspace. Nothing
  # is stored for it. Every step is idempotent and read back, so a re-run is safe.
  Top "CONTAINER SENSOR"
  $ws = az monitor log-analytics workspace show --resource-group $RG --subscription $SUB `
    --workspace-name $LOG_WORKSPACE --query "{id:id, customerId:customerId}" -o json 2>$null |
  ConvertFrom-Json
  Check ([bool]$ws) "log workspace $LOG_WORKSPACE"
  if (-not $ws) { Bot; return $false }
  $principal = az containerapp job identity assign --name $DISPATCHER_JOB --resource-group $RG `
    --subscription $SUB --system-assigned --query principalId -o tsv 2>$null
  Check ([bool]$principal) "$DISPATCHER_JOB system-assigned identity"
  if (-not $principal) { Bot; return $false }
  # One id a line, counted here: `length(@)` reaches az.cmd unquoted and its parentheses
  # break cmd.exe, so the read-back came back empty (2026-10-14, the s275 deploy).
  $held = @(az role assignment list --assignee $principal --role $SENSOR_ROLE --scope $ws.id `
    --subscription $SUB --query "[].id" -o tsv 2>$null).Count
  if ($held -ne "1") {
    az role assignment create --assignee-object-id $principal --assignee-principal-type ServicePrincipal `
      --role $SENSOR_ROLE --scope $ws.id --subscription $SUB -o none 2>$null | Out-Null
    $held = @(az role assignment list --assignee $principal --role $SENSOR_ROLE --scope $ws.id `
      --subscription $SUB --query "[].id" -o tsv 2>$null).Count
  }
  Check ($held -eq "1") "$SENSOR_ROLE on $LOG_WORKSPACE only"
  $state = az containerapp job update --name $DISPATCHER_JOB --resource-group $RG `
    --subscription $SUB --set-env-vars "$SENSOR_ENV=$($ws.customerId)" `
    --query properties.provisioningState -o tsv 2>$null
  Check ($state -eq "Succeeded") "$SENSOR_ENV set on $DISPATCHER_JOB"
  $vocabOk = ($state -eq "Succeeded") -and (Set-JobVocabulary $DISPATCHER_JOB)
  Check $vocabOk "graph vocabulary on $DISPATCHER_JOB"
  Bot
  return ($held -eq "1") -and $vocabOk
}

function Enable-Vocabulary {
  # DL-303: a vocabulary that moved reaches the master, every agent app and the job
  # without a full `up`, which would revert the live-only settings. Run it BEFORE the
  # retag: an older image never writes the new properties, so it reads the new pack
  # unharmed. Each target is read back; a failed one is reported and the rest still set.
  Top "GRAPH VOCABULARY"
  $ok = $true
  foreach ($name in @("master") + @($AGENTS.Keys)) {
    $appOk = Set-AppVocabulary $name
    Check $appOk "graph vocabulary on $name"
    $ok = $ok -and $appOk
  }
  $jobOk = Set-JobVocabulary $DISPATCHER_JOB
  Check $jobOk "graph vocabulary on $DISPATCHER_JOB"
  $statusOk = Set-JobVocabulary $STATUS_JOB
  Check $statusOk "graph vocabulary on $STATUS_JOB"
  Bot
  return $ok -and $jobOk -and $statusOk
}

function Enable-LlmCandidates {
  # DL-289: run BEFORE the retag that brings a master or a role image of S276 or later.
  # Those images write properties the earlier vocabulary refuses: the master
  # llm_passed_over, llm_candidate and llm_fallbacks; each role (the pack's roles) the
  # LLMCall row's llm_passed_over and the DeliberationRun's llm_switches (S277). So the
  # vocabulary goes first, on the master and on every role, then the candidate pack.
  # The credential pack rides with it: the injected one wins over the image's file, and
  # the S276 master refuses to start on an LLM probe without candidate_paths. An older
  # image ignores the candidate pack and the new probe keys. Each step is read back, so a
  # re-run is safe.
  Top "LLM CANDIDATES"
  $vocabOk = Set-AppVocabulary "master"
  Check $vocabOk "graph vocabulary on master"
  foreach ($role in @((Load-LlmPack).roles.PSObject.Properties.Name)) {
    $roleOk = Set-AppVocabulary $role
    Check $roleOk "graph vocabulary on $role"
    $vocabOk = $vocabOk -and $roleOk
  }
  $state = $null
  if ($vocabOk) {
    $state = Invoke-Az @(
      "containerapp", "update", "--name", "master", "--resource-group", $RG,
      "--subscription", $SUB, "--set-env-vars", (Get-MasterCredentialTestsEnv), (Get-MasterLlmPackEnv),
      "--query", "properties.provisioningState", "-o", "tsv"
    )
  }
  $packOk = ($null -ne $state) -and ((Get-AppState "master") -eq "Succeeded")
  Check $packOk "credential and LLM packs on master"
  Bot
  return $vocabOk -and $packOk
}

function Up {
  if (-not (Preflight)) { Write-Host "`nPreflight failed — fix the [XX] items above." -ForegroundColor Red; return }
  # Refuse before the first create, not after the ninth: a deploy that discards
  # operator config must fail whole rather than leave a half-configured fleet.
  if (-not (Assert-FleetEnvPreserved)) {
    Write-Host "`nDeploy refused — it would discard live configuration listed above." -ForegroundColor Red
    Write-Host "Carry each key in orchestration/packs/trading_tunables.json, or pass -DropEnv to drop it deliberately." -ForegroundColor Red
    return
  }
  $ghcr = Load-Json "ghcr.local.json"

  Upgrade-PostgresSchema
  Prepare-ServiceBusRoutes
  $kp = Get-MasterKeypair

  Top "DEPLOY MASTER"
  $kv = Load-Json "key-vault.local.json"
  # Inject the trading pack policy + secret map as base64 env content (not baked
  # into the substrate image — keeps the master image pack-agnostic; S86 / DL-12).
  # The probe pack rides this call, so the revision it creates can start (DL-296).
  # The vocabulary pack cannot join it: together they pass CreateProcess's 32,767.
  $packs = Join-Path $PSScriptRoot "..\orchestration\packs"
  $grantB64 = [Convert]::ToBase64String([IO.File]::ReadAllBytes((Join-Path $packs "trading_grants.json")))
  $secretB64 = [Convert]::ToBase64String([IO.File]::ReadAllBytes((Join-Path $packs "trading_secrets.json")))
  $envv = @(
    "MASTER_GRAPH=auto",
    "MASTER_PRIVATE_KEY_PEM_B64=secretref:master-key-b64",
    "MASTER_GRANT_POLICY_B64=$grantB64", "MASTER_SECRET_MAP_B64=$secretB64",
    (Get-MasterCredentialTestsEnv), (Get-MasterLlmPackEnv)
  ) + (Get-AppLlmEnv "master")
  $masterGraph = Get-GraphConfig "master"
  $envv += @($masterGraph.envVars)
  $masterSecrets = @($masterGraph.secrets) + @("master-key-b64=$($kp.priv_b64)")
  $mArgs = @(
    "containerapp", "create", "--name", "master", "--resource-group", $RG,
    "--environment", $ENV_NAME, "--subscription", $SUB,
    "--image", "$REGISTRY/$OWNER/trading-agents-master:$Tag",
    "--registry-server", $REGISTRY, "--registry-username", $ghcr.username,
    "--registry-password", $ghcr.pat, "--target-port", "8000", "--ingress", "internal",
    "--secrets"
  ) + $masterSecrets + @(
    "--query", "properties.provisioningState", "-o", "tsv"
  )
  if ($kv) {
    $envv += @("MASTER_KEY_VAULT_URL=$($kv.vault_url)", "AZURE_CLIENT_ID=$($kv.client_id)")
    $mArgs += @("--user-assigned", $kv.resource_id)
    Line "Key Vault wired: $($kv.vault_url)"
  }
  else { Line "no Key Vault — master uses env-var secrets" }
  $mArgs += @("--env-vars") + $envv + (Get-CronScaleArgs "daily-master-window" $MasterScaleStart)
  $masterState = Invoke-Az $mArgs
  $vocabOk = Set-AppVocabulary "master"
  $fqdn = az containerapp show --name master --resource-group $RG --subscription $SUB --query "properties.configuration.ingress.fqdn" -o tsv 2>$null
  # The old check tested only [bool]$fqdn, which an already-existing app satisfies
  # whether or not this deploy did anything (DL-85). The state now comes from the
  # resource rather than from the deploying call's stream (row Q).
  $masterOk = ($null -ne $masterState) -and ((Get-AppState "master") -eq "Succeeded")
  Check ($masterOk -and $vocabOk -and [bool]$fqdn) "master @ https://$fqdn"
  Bot
  $masterUrl = "https://$fqdn"

  Top "DEPLOY AGENTS ($($AGENTS.Count))"
  foreach ($name in $AGENTS.Keys) {
    $img = "$REGISTRY/$OWNER/trading-agents-$($AGENTS[$name]):$Tag"
    $agentGraph = Get-GraphConfig $name
    $agentServiceBus = Get-ServiceBusConfig $name
    $agentEnv = Get-AgentEnv $name $masterUrl $kp.pub_b64
    $agentArgs = @(
      "containerapp", "create", "--name", $name, "--resource-group", $RG,
      "--environment", $ENV_NAME, "--subscription", $SUB,
      "--image", $img, "--registry-server", $REGISTRY, "--registry-username",
      $ghcr.username, "--registry-password", $ghcr.pat,
      "--secrets"
    ) + @($agentGraph.secrets) + @($agentServiceBus.secrets) + @(
      "--env-vars"
    ) + $agentEnv + @(
      "--query", "properties.provisioningState", "-o", "tsv"
    ) + (Get-CronScaleArgs "daily-agent-window" $AgentScaleStart (Get-AppMaxReplicas $name) (Get-AppDesiredReplicas $name))
    $state = Invoke-Az $agentArgs
    # State comes from the resource, not from the deploying call's stream (row Q).
    $appOk = ($null -ne $state) -and ((Get-AppState $name) -eq "Succeeded")
    # Image and pack are one unit: a target on new code with a stale vocabulary
    # raises VocabularyError fail-closed on its first write (the S148 stall).
    $vocabOk = $appOk -and (Set-AppVocabulary $name)
    Check ($appOk -and $vocabOk) $name
  }
  Bot
  Deploy-DispatcherJob $ghcr (Get-GraphConfig "dispatcher") (Get-ServiceBusConfig "dispatcher")
  Deploy-StatusJob $ghcr (Get-GraphConfig "dispatcher") | Out-Null
  # A full `up` keeps the sensor's identity, role and workspace id (DL-301).
  Enable-ContainerSensor | Out-Null
  # ...and the fleet's sleep, on the identity the sensor step assigned (DL-338).
  Enable-FleetSleep | Out-Null

  if ($script:Failures.Count -gt 0) {
    Write-Host "`nDeploy FAILED for $($script:Failures.Count) target(s):" -ForegroundColor Red
    foreach ($f in $script:Failures) { Write-Host "  - $f" -ForegroundColor Red }
    Write-Host "The fleet may be partially updated. Re-run after fixing, or roll back to the previous tag." -ForegroundColor Red
    exit 1
  }
  Write-Host "`nFleet deployed with cron scale windows and both jobs. Watch:  pwsh infra/status.ps1 -Watch" -ForegroundColor Green
}

function Set-AppPostgresDsn($name) {
  $graph = Get-GraphConfig $name
  az containerapp secret set --name $name --resource-group $RG --subscription $SUB `
    --secrets $graph.secrets -o none 2>$null | Out-Null
  $secretOk = $LASTEXITCODE -eq 0
  $state = az containerapp update --name $name --resource-group $RG `
    --subscription $SUB --set-env-vars $graph.envVars `
    --query properties.provisioningState -o tsv 2>$null
  Check ($secretOk -and $state -eq "Succeeded") "$name POSTGRES_DSN secretref"
  return $secretOk -and $state -eq "Succeeded"
}

function Set-DispatcherPostgresDsn {
  $graph = Get-GraphConfig "dispatcher"
  az containerapp job secret set --name $DISPATCHER_JOB --resource-group $RG `
    --subscription $SUB --secrets $graph.secrets -o none 2>$null | Out-Null
  $secretOk = $LASTEXITCODE -eq 0
  $state = az containerapp job update --name $DISPATCHER_JOB --resource-group $RG `
    --subscription $SUB --set-env-vars $graph.envVars `
    --query properties.provisioningState -o tsv 2>$null
  Check ($secretOk -and $state -eq "Succeeded") "$DISPATCHER_JOB POSTGRES_DSN secretref"
  return $secretOk -and $state -eq "Succeeded"
}

function Set-StatusPostgresDsn {
  # DL-337: the status job connects as the dispatcher's role, so it flips with it.
  $graph = Get-GraphConfig "dispatcher"
  az containerapp job secret set --name $STATUS_JOB --resource-group $RG `
    --subscription $SUB --secrets $graph.secrets -o none 2>$null | Out-Null
  $secretOk = $LASTEXITCODE -eq 0
  $state = az containerapp job update --name $STATUS_JOB --resource-group $RG `
    --subscription $SUB --set-env-vars $graph.envVars `
    --query properties.provisioningState -o tsv 2>$null
  Check ($secretOk -and $state -eq "Succeeded") "$STATUS_JOB POSTGRES_DSN secretref"
  return $secretOk -and $state -eq "Succeeded"
}

function Flip-PostgresRoles {
  Top "POSTGRES ROLE FLIP"
  Load-DotEnv
  $ok = $true
  $ok = (Set-AppPostgresDsn "master") -and $ok
  foreach ($name in $AGENTS.Keys) {
    $ok = (Set-AppPostgresDsn $name) -and $ok
  }
  $ok = (Set-DispatcherPostgresDsn) -and $ok
  $ok = (Set-StatusPostgresDsn) -and $ok
  Bot
  if (-not $ok) { throw "Postgres role flip failed" }
}

function Set-AppServiceBusConfig($name) {
  $serviceBus = Get-ServiceBusConfig $name
  az containerapp secret set --name $name --resource-group $RG --subscription $SUB `
    --secrets $serviceBus.secrets -o none 2>$null | Out-Null
  $secretOk = $LASTEXITCODE -eq 0
  $state = az containerapp update --name $name --resource-group $RG `
    --subscription $SUB --set-env-vars $serviceBus.envVars `
    --query properties.provisioningState -o tsv 2>$null
  Check ($secretOk -and $state -eq "Succeeded") "$name Service Bus secretref"
  return $secretOk -and $state -eq "Succeeded"
}

function Set-DispatcherServiceBusConfig {
  $serviceBus = Get-ServiceBusConfig "dispatcher"
  az containerapp job secret set --name $DISPATCHER_JOB --resource-group $RG `
    --subscription $SUB --secrets $serviceBus.secrets -o none 2>$null | Out-Null
  $secretOk = $LASTEXITCODE -eq 0
  $state = az containerapp job update --name $DISPATCHER_JOB --resource-group $RG `
    --subscription $SUB --set-env-vars $serviceBus.envVars `
    --query properties.provisioningState -o tsv 2>$null
  Check ($secretOk -and $state -eq "Succeeded") "$DISPATCHER_JOB Service Bus secretref"
  return $secretOk -and $state -eq "Succeeded"
}

function Set-MasterServiceBusConfig {
  if ($UseSharedServiceBusDsn) {
    $serviceBus = Get-ServiceBusConfig
    az containerapp secret set --name "master" --resource-group $RG --subscription $SUB `
      --secrets $serviceBus.secrets -o none 2>$null | Out-Null
    $secretOk = $LASTEXITCODE -eq 0
    $state = az containerapp update --name "master" --resource-group $RG `
      --subscription $SUB --set-env-vars $serviceBus.envVars `
      --query properties.provisioningState -o tsv 2>$null
    Check ($secretOk -and $state -eq "Succeeded") "master shared Service Bus rollback"
    return $secretOk -and $state -eq "Succeeded"
  }
  $state = az containerapp update --name "master" --resource-group $RG `
    --subscription $SUB --remove-env-vars AZURE_SERVICEBUS_CONNECTION_STRING `
    AZURE_SERVICEBUS_CONNECTION_STRINGS_JSON `
    --query properties.provisioningState -o tsv 2>$null
  Check ($state -eq "Succeeded") "master Service Bus env removed"
  return $state -eq "Succeeded"
}

function Flip-ServiceBusSas {
  Top "SERVICE BUS SAS FLIP"
  Load-DotEnv
  $ok = $true
  $ok = (Set-MasterServiceBusConfig) -and $ok
  foreach ($name in $AGENTS.Keys) {
    $ok = (Set-AppServiceBusConfig $name) -and $ok
  }
  $ok = (Set-DispatcherServiceBusConfig) -and $ok
  Bot
  if (-not $ok) { throw "Service Bus SAS flip failed" }
}

function Get-SleepRoleActions($scope) {
  $raw = az role definition list --name $SLEEP_ROLE --custom-role-only true --scope $scope `
    --subscription $SUB --query "[0].permissions[0].actions[]" -o tsv 2>$null
  return @($raw -split "`r?`n" | Where-Object { $_ } | Sort-Object)
}

function Enable-FleetSleep {
  # DL-338: the dispatcher job stops the fleet's apps once the night's run is done and
  # starts them again after the window, as its system-assigned identity (DL-301), which
  # holds one custom role on this resource group: read, start and stop of container
  # apps, nothing else. Nothing is stored for it. Idempotent and read back.
  Top "FLEET SLEEP"
  $scope = "/subscriptions/$SUB/resourceGroups/$RG"
  $principal = az containerapp job identity assign --name $DISPATCHER_JOB --resource-group $RG `
    --subscription $SUB --system-assigned --query principalId -o tsv 2>$null
  Check ([bool]$principal) "$DISPATCHER_JOB system-assigned identity"
  if (-not $principal) { Bot; return $false }
  if (@(Get-SleepRoleActions $scope).Count -eq 0) {
    # A file, not an inline JSON argument: cmd.exe mangles quotes passed to az.cmd.
    $file = New-TemporaryFile
    @{ Name = $SLEEP_ROLE; IsCustom = $true; Actions = $SLEEP_ACTIONS; NotActions = @()
      Description = "Read, start and stop the fleet's container apps (DL-338)."
      AssignableScopes = @($scope) } | ConvertTo-Json | Set-Content -Path $file.FullName
    az role definition create --role-definition $file.FullName --subscription $SUB `
      -o none 2>$null | Out-Null
    Remove-Item $file.FullName -ErrorAction SilentlyContinue
  }
  $actions = @(Get-SleepRoleActions $scope)
  $roleOk = ($actions -join ",") -eq (($SLEEP_ACTIONS | Sort-Object) -join ",")
  Check $roleOk "${SLEEP_ROLE}: read, start and stop of container apps only"
  $held = @(az role assignment list --assignee $principal --role $SLEEP_ROLE --scope $scope `
    --subscription $SUB --query "[].id" -o tsv 2>$null).Count
  if ($roleOk -and $held -ne "1") {
    az role assignment create --assignee-object-id $principal --assignee-principal-type ServicePrincipal `
      --role $SLEEP_ROLE --scope $scope --subscription $SUB -o none 2>$null | Out-Null
    $held = @(az role assignment list --assignee $principal --role $SLEEP_ROLE --scope $scope `
      --subscription $SUB --query "[].id" -o tsv 2>$null).Count
  }
  Check ($held -eq "1") "$SLEEP_ROLE on $RG only"
  $apps = (@("master") + @($AGENTS.Keys)) -join ","
  $state = az containerapp job update --name $DISPATCHER_JOB --resource-group $RG `
    --subscription $SUB --set-env-vars "$SLEEP_SCOPE_ENV=$scope" "$SLEEP_APPS_ENV=$apps" `
    --query properties.provisioningState -o tsv 2>$null
  Check ($state -eq "Succeeded") "$SLEEP_APPS_ENV set on $DISPATCHER_JOB"
  Bot
  return $roleOk -and ($held -eq "1") -and ($state -eq "Succeeded")
}

function Down {
  Top "TEARDOWN"
  az containerapp job delete --name $DISPATCHER_JOB --resource-group $RG `
    --subscription $SUB --yes 2>$null | Out-Null
  Check $true "deleted $DISPATCHER_JOB job"
  az containerapp job delete --name $STATUS_JOB --resource-group $RG `
    --subscription $SUB --yes 2>$null | Out-Null
  Check $true "deleted $STATUS_JOB job"
  $all = @("master") + @($AGENTS.Keys)
  foreach ($name in $all) {
    az containerapp delete --name $name --resource-group $RG --subscription $SUB --yes 2>$null | Out-Null
    Check $true "deleted $name"
  }
  Bot
  Write-Host "`nFleet down. Scheduler removed and spend stopped." -ForegroundColor Green
}

# ── Dispatch ──────────────────────────────────────────────────────────────────
az account set --subscription $SUB 2>$null
switch ($Action) {
  'preflight' { Preflight | Out-Null }
  'up' { Up }
  'postgres-flip' { Flip-PostgresRoles }
  'servicebus-flip' { Flip-ServiceBusSas }
  'sensor' { if (-not (Enable-ContainerSensor)) { throw "container sensor not enabled" } }
  'fleet-sleep' { if (-not (Enable-FleetSleep)) { throw "fleet sleep not enabled" } }
  'llm-candidates' { if (-not (Enable-LlmCandidates)) { throw "LLM candidates not enabled" } }
  'vocabulary' { if (-not (Enable-Vocabulary)) { throw "graph vocabulary not set" } }
  'status-job' {
    Load-DotEnv
    if (-not (Deploy-StatusJob (Load-Json "ghcr.local.json") (Get-GraphConfig "dispatcher"))) {
      throw "status job not deployed"
    }
  }
  'down' { Down }
}
