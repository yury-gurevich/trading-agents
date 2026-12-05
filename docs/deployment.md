# Deployment

> **Status: interim.** The current setup deploys all agents in a **single monolithic container**.
> This is a temporary shortcut. The accepted architecture (ADR-0007) is **one Docker image per
> agent**, orchestrated by a **master bootstrap agent**, running on Azure Container Apps. The
> per-agent split is tracked under the P14 milestone. The documentation below describes the
> current monolith deployment; it will be superseded when P14 ships.

Container deployment for the trading-agents app and its Prometheus observability sidecar.

## Files

| File | Purpose |
| --- | --- |
| `agents/<name>/Dockerfile` | One image per agent (13) — two-stage `dhi.io/python:3.13-dev` → `dhi.io/python:3.13`. There is no root `Dockerfile`: the pre-P15 monolith image was deleted 2026-07-27 (DL-65) |
| `orchestration/Dockerfile` | The 14th image — the `dispatcher-cron` job |
| `docker-compose.yml` | Local multi-agent dev runner (P15/S74): master first, then the 12 trading agents, each built from its own `agents/<name>/Dockerfile`. Plus an opt-in `workbench` profile for Neo4j analysis (never a runtime backend) |
| `infra/setup-prometheus-auth.ps1` | Generates `prometheus.local.yml` and writes Azure SP creds to `.env` |
| `infra/setup-azure.ps1` | Provisions Azure Monitor Workspace + Azure Managed Grafana |
| `infra/setup-grafana-datasource.ps1` | Wires Prometheus data source into Grafana and patches the dashboard |

## Prerequisites

0. **PostgreSQL graph spine** — the system of record is PostgreSQL
   ([ADR-0014](decisions/0014-postgresql-system-of-record.md)). Point `.env` `POSTGRES_DSN` at the
   direct Postgres/Neon host and apply the schema before any app starts:

   ```bash
   uv run --extra runtime --extra postgres alembic -c infra/migrations/alembic.ini upgrade head
   ```

1. **`.env` file** — copy `.env.example` and fill in `POSTGRES_DSN` plus the live provider/broker/LLM keys:

   ```bash
   cp .env.example .env
   # edit .env
   ```

2. **Prometheus config** — the committed `prometheus.compose.yml` scrapes metrics locally with no Azure creds. To enable remote_write to Azure Monitor, generate `prometheus.local.yml` first:

   ```powershell
   .\infra\setup-prometheus-auth.ps1
   ```

   Then point `configs.prometheus_config.file` in `docker-compose.yml` at `prometheus.local.yml`.

## Local dev

Start both services and tail logs:

```bash
uv run --extra runtime --extra postgres alembic -c infra/migrations/alembic.ini upgrade head
make stack-up
# or
docker compose up
```

| Endpoint | URL |
| --- | --- |
| App `/metrics` | <http://localhost:8000/metrics> |
| Prometheus UI | <http://localhost:9090> |

Stop:

```bash
make stack-down
# or
docker compose down
```

## Swarm stack deploy

Build the image, initialise a single-node swarm if needed, then deploy:

```bash
make stack-deploy
# expands to:
docker build -t trading-agents:local .
docker swarm init           # skip if already a swarm node
docker stack deploy -c docker-compose.yml trading-agents
```

Remove the stack:

```bash
make stack-rm
# or
docker stack rm trading-agents
```

## Enabling Azure remote_write

The Swarm stack uses Docker `configs:` to inject the Prometheus config. To switch to the generated config with Azure credentials:

1. Generate `infra/prometheus/prometheus.local.yml`:

   ```powershell
   .\infra\setup-prometheus-auth.ps1
   ```

2. Update `docker-compose.yml` — change the last two lines under `configs:`:

   ```yaml
   configs:
     prometheus_config:
       file: ./infra/prometheus/prometheus.local.yml   # was prometheus.compose.yml
   ```

3. Re-deploy:

   ```bash
   docker stack deploy -c docker-compose.yml trading-agents
   ```

## Azure observability stack

| Component | Details |
| --- | --- |
| Azure Monitor Workspace | `trading-agents-monitor`, Australia East, resource group `trading-agents-prod` |
| Prometheus query endpoint | `https://trading-agents-monitor-bhg7e8avecgscecw.australiaeast.prometheus.monitor.azure.com` |
| Azure Managed Grafana | `https://trading-agents-grafana-hecpbea2b9cqckf2.eau.grafana.azure.com` |
| Dashboard | "Trading Agents — System Health" (`uid: trading-agents-main`) |
| Prometheus auth | Service principal `trading-agents-prometheus`; credentials in `.env` (gitignored) |

Provision from scratch:

```powershell
.\infra\setup-azure.ps1               # Azure Monitor Workspace + Grafana
.\infra\setup-prometheus-auth.ps1     # SP auth + prometheus.local.yml
.\infra\setup-grafana-datasource.ps1  # wire data source + patch dashboard
```

## Container Apps Fleet Deploy

`infra/deploy-agents.ps1 up` loads `.env`, verifies `POSTGRES_DSN` with a live `SELECT 1`, runs
`alembic upgrade head`, verifies the stable Service Bus served-agent routes, then deploys master, the
12 agent containers, and the `dispatcher-cron` Container Apps Job. `POSTGRES_DSN` and scoped Service
Bus credentials are injected as Container Apps secret references; the script never prints either
value. Rollback after S118 is no longer a graph environment-variable operation: use `git revert` and
redeploy. Previous GHCR images remain available for image-level rollback.

The normal scheduled posture is a standing fleet scaled to zero outside the daily paper-run window:

**The window activates, it does not lock (operator decision, restated 2026-08-12).** Each app carries
exactly **one** KEDA rule — a `cron` rule with `desiredReplicas: 1`, against `minReplicas: 0` /
`maxReplicas: 1`. A cron rule only *demands* replicas inside its window; nothing forbids them outside
it. So anything that demands a replica — a request to master's internal ingress, a manual
`--min-replicas` bump, a new revision coming up after a retag — starts the app at any hour and it
returns to zero after the 300 s cooldown. That is deliberate while the project is in active
development: **testing a run outside the window must never require rewiring cron.** A replica seen
outside the window is therefore not evidence of a fault; check what demanded it.

```powershell
pwsh infra/deploy-agents.ps1 up -Tag latest
```

Service Bus SAS delivery can be flipped without changing images. Run outside the
fleet window (22:00-23:30 UTC, weekdays):

```powershell
pwsh -NoProfile -File infra\deploy-agents.ps1 servicebus-flip
```

Rollback keeps the shared namespace string untouched and re-points the fleet to it:

```powershell
pwsh -NoProfile -File infra\deploy-agents.ps1 servicebus-flip -UseSharedServiceBusDsn
```

### Switching the LLM vendor

Edit `provider` in [`trading_llm.json`](../orchestration/packs/trading_llm.json), then run
the command below with the configured live graph environment. App order in the pack is apply order:
master first, then operator and the three deliberators. A full `up` reads the same declaration; its
keys override the old provider entries in the tunables pack.

```powershell
uv run --env-file .env python scripts/switch_llm_provider.py
uv run --env-file .env python scripts/switch_llm_provider.py --apply --evidence-dir C:\outside-repo\llm-switch
uv run --env-file .env python scripts/switch_llm_provider.py --prove-since <UTC-ISO> --evidence-dir C:\outside-repo\llm-switch
```

Report mode reads and changes nothing: exit 0 means all five live values equal the declaration,
exit 3 names pending differences. An apply with nothing to change says so and exits 0 at
once, writing no evidence. Apply snapshots all five apps before and after, updates only
the differing values in pack order, then checks containers (excluding the selected variable),
scale, secret names, ingress, registries and identity stayed equal. Any replica refuses before
the first update unless `--even-if-running` is given; `runningStatus` is not a replica count.
A failed update stops immediately and names apps already changed. Evidence must live outside the repo.

Apply/proof exit 0 requires a passing `FleetPreflight` at or after the printed start instant, and
an active, fresh `AgentInstance` for each changed non-master app with every selected-vendor probe
passed and no other-vendor probe declared. Unchanged apps read `unchanged, activation not re-proven`.
Exit 1 names a failed check or missing proof term; exit 2 names invalid configuration, an unknown
provider, an evidence directory inside the repo, or missing `POSTGRES_DSN`. Proof polls every 30
seconds for up to 900 seconds, configurable with `--poll-seconds` and `--wait-seconds`.
`--resource-group` defaults to `trading-agents`; `--subscription` otherwise uses the Azure CLI default.

For proof retry, reuse the original evidence directory to recover exactly the apps that changed.
Without it, `--prove-since` conservatively requires activations of all non-master pack targets.
The command applies the file's vendor and accepts no vendor argument. It does not retag images,
replace master's secret/probe packs, wake unchanged apps, change scale, or make a model call.
The operator container retains its fake client; real operator model calls happen through dashboard chat.

🪤 **The master's provider and its two packs go together.** The master refuses to start when it is
granted a vendor's key and holds no probe tagged for that vendor, and with no provider it runs every
vendor's probes. When a deploy changes `MASTER_CREDENTIAL_TESTS_B64` or `MASTER_SECRET_MAP_B64` by
hand, set them and `MASTER_LLM_PROVIDER` in one `az containerapp update` (measured 2026-10-09).

### Verifying which credential the fleet actually holds

**`preflight` and `az containerapp show` cannot answer this.** A flip rewrites the *value* of the
`postgres-dsn` secret while the env var name stays `POSTGRES_DSN=secretref:postgres-dsn`, so both
read the same before and after a flip — and before and after a *rollback*. STATE once carried a
false "flip not yet applied" item for two days for exactly this reason (DL-54).

Use the credential audit, which reads the delivered value, reports the role it names, and connects
as it. It prints roles and verdicts, never a credential:

```powershell
uv run --extra runtime python scripts\cred_audit.py --check-bus --strict
```

`--strict` exits non-zero unless every target is on its own scoped role. Verdicts are `scoped`,
`scoped-degraded` (own role, missing spine grants), `shared` (an unrecognised role — the rollback
state), `cross-wired` (holding *another* agent's role), `unreachable`, and `missing`. Run it after
any flip or rollback, and after a Key Vault rotation, to confirm delivery matches intent.

Default schedule:

| Component | Schedule |
| --- | --- |
| `dispatcher-cron` job | `*/10 22-23 * * 1-5` UTC: every ten minutes, weekdays; it places a run only from the 22:30 fire to the 23:10 fire, and only once ([DL-183](design-log-archive/INDEX.md), [DL-309](design-log.md)) |
| `status-cron` job | `2-59/5 * * * *` UTC: every five minutes, all day, off the dispatcher's ten-minute ticks; answers the operator's `/status` on the dispatcher's image (`python scripts/answer_status.py`), at most 240 s a fire (the operator, 2026-12-04, [DL-337](design-log.md)); created alone by `deploy-agents.ps1 status-job -Tag <tag>` |
| `master` app cron scale window | starts `0 22 * * 1-5` UTC on the live app (operator, 2026-10-12, [DL-294](design-log.md) amendment 1): one readiness check before the 22:30 run; the script's default since [S274](sprints/sprint-274-a-full-up-keeps-the-masters-live-start.md) |
| 15 agent app cron scale window | starts `30 22 * * 1-5` UTC |
| all app scale windows | end `30 23 * * 1-5` UTC (operator, 2026-10-11, [DL-294](design-log.md): weekdays only, one hour; it was every day until 00:30) |

These are deployment parameters, not code literals:

```powershell
pwsh infra/deploy-agents.ps1 up -Tag latest `
  -MasterScaleStart '0 22 * * 1-5' `
  -AgentScaleStart '30 22 * * 1-5' `
  -ScaleEnd '30 23 * * 1-5' `
  -ScaleTimezone UTC `
  -ScaleDesiredReplicas 1 `
  -DispatcherCron '*/10 22-23 * * 1-5'
```

To pause the fleet **without deleting it** ([DL-219](design-log.md), measured 2026-09-25). Two
traps shaped these steps. `az resource update` on the job fails with `ContainerAppSecretInvalid`,
because a read returns secrets without values and the write-back sends them empty. And setting a
wake window to `desiredReplicas=0` **does not drain a window that is already open**: KEDA treats the
cron trigger as active until the window ends and keeps one replica, measured 20 minutes after the
change. Stop the apps instead; `stop` drains to 0 replicas within about 30 seconds.

```powershell
# 1. No run can be placed: switch the dispatcher to a manual trigger (PATCH, not resource update).
$jobId = az containerapp job show -n dispatcher-cron -g trading-agents --query id -o tsv
'{"properties":{"configuration":{"triggerType":"Manual","manualTriggerConfig":{"parallelism":1,"replicaCompletionCount":1}}}}' |
  Set-Content "$env:TEMP\jobpatch.json"
az rest --method patch --url "https://management.azure.com$jobId`?api-version=2024-03-01" --body "@$env:TEMP\jobpatch.json"

# 2. Pods to zero now: stop every app (all 16, read from Azure, not from a list here).
foreach ($id in (az containerapp list -g trading-agents --query "[].id" -o tsv)) {
  az rest --method post --url "https://management.azure.com$id/stop?api-version=2024-03-01"
}
```

To bring the pods down after a run **but keep the schedule**, do nothing: since S302 the
dispatcher does it every weekday night ([DL-338](design-log.md)). The first fire after the run's
`Snapshot`, from 22:00 to before 23:30 UTC, stops every app the job lists (the master last), and the
fires from 23:30 start them again (the master first), because a stopped app ignores its wake window
and would sleep through the next run. A start outside the window gives each app one replica for about
six minutes; starting one inside an open window wakes it straight back up. The job does this as its
own identity, which holds the custom role `trading-agents-fleet-sleep` (read, start and stop of
container apps) on the resource group; `deploy-agents.ps1 fleet-sleep` sets it up, and every full
`up` keeps it. To turn it off until the next full `up`, remove `FLEET_SLEEP_APPS` from
`dispatcher-cron` (`az containerapp job update ... --remove-env-vars FLEET_SLEEP_APPS`): a fire
without it calls nothing; `up` sets it again. 🪤 **A pause
still needs step 1 first:** while the dispatcher is on its schedule, its next fire starts every
stopped app again.

To resume, start every app, then put the dispatcher back on its schedule:

```powershell
foreach ($id in (az containerapp list -g trading-agents --query "[].id" -o tsv)) {
  az rest --method post --url "https://management.azure.com$id/start?api-version=2024-03-01"
}
'{"properties":{"configuration":{"triggerType":"Schedule","manualTriggerConfig":null,"scheduleTriggerConfig":{"cronExpression":"*/10 22-23 * * 1-5","parallelism":1,"replicaCompletionCount":1}}}}' |
  Set-Content "$env:TEMP\jobpatch.json"
az rest --method patch --url "https://management.azure.com$jobId`?api-version=2024-03-01" --body "@$env:TEMP\jobpatch.json"
```

`pwsh infra/status.ps1` shows either state: *NEXT RUN none — paused* for the dispatcher, and
*stopped* in the POWER column for an app. 🪤 The previous version of this section listed 13 apps (the
fleet has 16) and a master start of 22:25 UTC (it was 20:25 then, and is 22:00 since 2026-10-12). Read the live values; never copy them
from here.

To fire the same dispatcher image manually:

```powershell
az containerapp job start -n dispatcher-cron -g trading-agents
```

To simulate a non-trading day, temporarily inject the date into the job template, start the
same image, then remove the override. Do not use `job start --env-vars` for this; on Container Apps
Jobs it can replace the existing secret-backed environment values for that execution.

```powershell
az containerapp job update -n dispatcher-cron -g trading-agents `
  --set-env-vars DISPATCHER_AS_OF=2026-07-04
az containerapp job start -n dispatcher-cron -g trading-agents
az containerapp job update -n dispatcher-cron -g trading-agents `
  --remove-env-vars DISPATCHER_AS_OF
```

Observe fired, skipped, and failed executions through the job execution history and logs:

```powershell
az containerapp job execution list -n dispatcher-cron -g trading-agents -o table
az containerapp job execution show -n dispatcher-cron -g trading-agents `
  --job-execution-name <execution-name> -o jsonc
az containerapp logs show -n dispatcher-cron -g trading-agents --type console --follow
```

After the window closes, prove idle cost by checking every app has zero replicas:

```powershell
foreach ($app in @(
  'master','scanner','analyst','portfolio-manager','execution','monitor','reporter',
  'forecaster','operator','supervisor','curator','researcher','provider'
)) {
  $json = az containerapp replica list -n $app -g trading-agents --only-show-errors -o json
  $count = @($json | ConvertFrom-Json).Count
  "$app replicas=$count"
}
az containerapp job execution list -n dispatcher-cron -g trading-agents -o table
```

`infra/deploy-agents.ps1 down` is the rollback/cost-stop escape hatch. It deletes the
`dispatcher-cron` job and all 16 apps; it is not the normal S103 end state.

## Architecture

```text
┌─────────────────────────────┐
│  Docker stack: trading-agents│
│                              │
│  ┌──────────┐  :8000         │
│  │  app     │──/metrics      │
│  │          │                │
│  │ surfaces │                │
│  │.entrypoint               │
│  └──────────┘                │
│       ▲                      │
│       │ scrape app:8000      │
│  ┌────────────┐  :9090        │
│  │ prometheus │──UI           │
│  └────────────┘               │
│       │ remote_write          │
└───────┼──────────────────────┘
        ▼
  Azure Monitor Workspace
        │
  Azure Managed Grafana
```

The `observability` bridge network lets Prometheus reach the app by service name.
The app's health check on `/metrics` gates Prometheus startup via `depends_on: condition: service_healthy`.
