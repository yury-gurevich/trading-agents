---
name: check-fleet
description: Fleet health + deploy-currency audit — are all 16 Container Apps (master + the 15 in deploy-agents.ps1's $AGENTS) + dispatcher job healthy, on the code you think they are on (DL-46), activated, and able to reach the spine and bus? Use for "is the fleet ok", "are we running latest", pre/post-deploy verification.
---

# Check the fleet

The standing fleet fails **silently**: scale-to-zero means "0 replicas" is normal, and tag-pinned
images mean a green CI says nothing about what is deployed (DL-46). This audit distinguishes
healthy-idle from broken.

## Procedure

1. **Inventory + tags (the DL-46 tripwire, manual):**

   ```bash
   az containerapp list -g trading-agents --query "[].{n:name, img:properties.template.containers[0].image}" -o table
   az containerapp job show -n dispatcher-cron -g trading-agents --query "properties.template.containers[0].image" -o tsv
   az containerapp job show -n status-cron -g trading-agents --query "properties.template.containers[0].image" -o tsv
   gh run list --workflow build-images.yml --limit 5
   ```

   **Expect 16 apps + two jobs** (`dispatcher-cron`, and `status-cron` since S301). The roster is `master` plus the 15 keys of `$AGENTS` in
   `infra/deploy-agents.ps1` — 17 deploy targets built from 15 images (the deliberator runs
   three apps from one image). A short count is a missing app, not an idle one.

   Every app + the job should share one tag; compare its build date against the latest merge to
   `main` that touched `agents/ kernel/ contracts/ orchestration/`. **Behind = finding**, even if
   everything else is green. The operations dashboard automates this judgement from the latest
   graph `DeployRecord`, every observed app/job tag, and the newest successful main image build.
   Treat `unverified` as missing evidence, not as current and not as an outage.

2. **Job cadence:** `az containerapp job execution list -g trading-agents -n dispatcher-cron -o table`
   — one `Succeeded` per trading day at 22:30 UTC. `status-cron`: one execution every five
   minutes (`:02`, `:07`, …), each `Succeeded`; a `Failed` one is a status `Fault` in the graph
   with its word, and the container sensor tells it at the next nightly fire.

3. **Scale windows:** replicas must be 0 outside the wake window and 1 inside: weekdays, 22:30–23:30 UTC, the master from 22:00 (DL-294 amendment 1). Outside the
   window, `az containerapp replica list` returning empty is **healthy**, not down.
   Since S302 (DL-338) the dispatcher's fires **stop** every app once the night's run has its
   `Snapshot` (usually the 22:50 fire) and **start** them again from the 23:30 fire: an app whose
   `properties.runningStatus` is `Stopped` between those fires is the fleet's sleep, and each fire's
   `DispatchFire` says what it did (`fleet_action`, `fleet_changed`, `fleet_failed`). An app still
   `Stopped` after the 23:50 fire, or a `fleet_sleep` `Fault`, **is** a finding: a stopped app
   ignores its wake window and would sleep through the next run (DL-219). A start outside the window
   gives each app one replica for about six minutes before it scales in; that is expected.

4. **Activation registry (graph):** `AgentInstance` + `CapabilityGrant` nodes exist per agent
   type; recent `Escalation` nodes mean a credential failed its live activation test (DL-36).

5. **Spine + bus:**

   ```bash
   PYTHONPATH=. uv run python -c "import os,psycopg;from dotenv import load_dotenv;load_dotenv();psycopg.connect(os.environ['POSTGRES_DSN'],connect_timeout=10).close();print('spine ok')"
   uv run python scripts/servicebus_prepare_routes.py   # idempotent; also verifies reachability
   ```

6. **Last run's verdict** — a fleet audit without a pipeline outcome is half an answer:
   `PYTHONPATH=. uv run python scripts/accept.py --run-id <latest sched-*>`.

7. **Unclean starts and stops (by hand, until the sensor of work-queue 119 exists):** read the
   platform's event log since the last check. Any row is reported with its time, app and reason.

   ```bash
   az monitor log-analytics query -w a281f88c-8224-4a8e-8d5d-7c655c8d939e -o json --analytics-query "ContainerAppSystemLogs_CL | where TimeGenerated > ago(1d) | where Reason_s in ('ContainerBackOff','Error','OOMKilled','Preempted') | project TimeGenerated, ContainerAppName_s, Reason_s, Log_s, RevisionName_s | order by TimeGenerated asc"
   ```

   🪤 Not an alarm: `AssigningReplicaFailed` ("Waiting for infrastructure to be ready") and the
   master's start-up probe refused while it boots; both occur every day. 🪤 `first`, `last`, `day`
   and `kind` are reserved words in the query language. 🪤 Since `s272` (2026-10-14) every container
   exits 0 on a stop, so an exit code 137 at a deploy or a scale-down is no longer the known case
   (work-queue 116): report it as a fault. A clean stop leaves no exit line in this log; its
   proof is the closing line in the app's console log (`stopped on SIGTERM ... exit 0`). The
   master's readiness probe failing for up to 30 seconds after its stop is not an alarm. The
   workspace keeps 30 days.

## Report format

One line per layer (images/tags · job · scale · activation · spine · bus · last verdict) with
✓/⚠/✗ and the evidence. If images are behind main: recommend `/deploy-fleet` (operator-approved).
Never "all green" without having run every step (LAW-02).
