# Sprint 302 — The fleet sleeps once the night's run is done

**Phase:** Etalon-first continuous improvement (DL-19)
**Branch:** `sprint-302-the-fleet-sleeps-once-the-nights-run-is-done`
**Status:** MERGED 2026-12-05 — `0.136.00`, fast-forwarded to `8dceb445`, tag `v0.136.00`, GATE PROVEN; built by Codex (`8fe405b7`, closeout `8dceb445`), 28 / 28 breaks red against its tests; the planner's tests 71 passed in place of the builder's; 16 of 16 production blobs equal the prototype's; the planner's `make ci` exit 0, all 16 steps (5,628 passed, 100.00 %, audit clean: the builder's sandbox had blocked it); CodeQL 144 against 142, the two added note-level `py/ineffectual-statement` on the new `FleetPort` Protocol bodies, 0 errors; F1 PASS (the stand-in deploy run on merged `main` prints what the prototype's printed, line for line but the temp file's name and the role JSON's key order, which an unordered hashtable varies run to run on the same tree); DEPLOYED 2026-12-05 on the operator's word, 18:10 to 18:30 AEDT: the build was first red 15 of 15 at the Trivy step on two new OpenSSL QUIC CVEs in the DHI base, accepted until 2026-12-19 by `chore-trivy-openssl-quic` (`77cdf2fd`, GATE PROVEN, no bump, [DL-339](../design-log.md)); images `s302` built from `77cdf2fd` (run 47493572558, 15 of 15); `vocabulary` [OK] on 16 apps and both jobs; `fleet-sleep` [OK] (the role holds read, start and stop only, assigned on the group, `FLEET_SLEEP_SCOPE` and `FLEET_SLEEP_APPS` the 16 apps, master first, read back); `dispatcher-cron` alone on `s302`, its cron, timeout, retry and resources unchanged; the 16 apps stay on `s291`, `status-cron` on `s301`; F2 owed on the first weekday night, 2026-12-07 22:50 UTC (2026-12-08 09:50 AEDT)
**Version:** `0.135.00` → **`0.136.00`** (feat: new package behaviour on the dispatcher's image)
**Effort:** M
**Decisions:** [DL-338](../design-log.md) (nine decisions, each with what it ruled out) · [DL-294](../design-log.md) (the idea: *"wind the fleet down when the run completes"*) · work-queue 131 (a)

> **Why a feat.** The dispatcher's fires gain a step that stops and starts the fleet's container
> apps, and their record gains five properties. Full cycle: `infra/deploy-agents.ps1` changes
> production (a role, an assignment, two env names) and Python modules are added.

---

## 🔴 MUST RULE — read the laws for every element you touch, BEFORE you write any code

**This is a gate, not advice. Do not open an editor until step 5 is done.**

| Location | What lives there | How to treat it |
| --- | --- | --- |
| `orchestration/laws/dispatcher/laws.md` | The dispatcher's **locked constitution** (v1.13) | **LOCKED.** This sprint's amendment to v1.14 is given in full in Appendix B; apply it, never edit it |
| `orchestration/laws/dispatcher/test-plan.md` | Proven (🟩) vs unproven (⬜) per clause | The new rows name your tests: keep the names |
| `docs/laws/*.md` | Conventions, ledger, INDEX, drift register | `drift-register.md` is the one file you may append to |

Binding sections here: **`IDN`**, **`TRG`**, **`NEV`**, **`FAIL`**, **`SEC`**, **`DEP`**, **`OBS`**.

### The rule

1. **Before writing code**, read every law file in the map below — whole file, first time.
2. Read the dispatcher's `test-plan.md` alongside its `laws.md`.
3. Read [`docs/laws/conventions.md`](../laws/conventions.md) and
   [`docs/laws/drift-register.md`](../laws/drift-register.md).
4. **Answer the law-cycle question below.**
5. **Write the Law reading record** (bottom of this file) **before** your first change.
6. **If a law contradicts this spec, STOP and report.**
7. **If a law is silent** where you needed a decision, record it and add a `drift-register.md` row.
8. Every test cites the clause it proves in its docstring (conventions §3).

### The law-cycle question — answered

> **Does this sprint change any file in `contracts/`, or add a guarantee an agent did not previously
> make?**

**Yes — seven new clauses, no contracts change.** `DSP-IDN-07` (the dispatcher puts the fleet to
sleep), `DSP-TRG-08` (when a fire stops or starts it), `DSP-NEV-06` (what it never does),
`DSP-FAIL-07` (how it fails), `DSP-SEC-05` (the one role, the three calls), `DSP-DEP-03` (every
full `up` keeps it) and `DSP-OBS-07` (the line and the record). The purpose line, `DSP-IDN-03`,
`DSP-SEC-03`, `DSP-DEP-01`, `DSP-OBS-05` and `CAP` (`container_apps`) are amended. The amendment to
v1.14, its test-plan rows and both rollups (62 / 65 → 69 / 72) are in Appendix B.

### Element → law map

| Element you will touch | Law file(s) to read first | Why it binds |
| --- | --- | --- |
| `orchestration/fleet_arm.py` (new) | dispatcher `laws.md` + `test-plan.md`; `docs/laws/conventions.md` | `DSP-SEC-05`, `DSP-FAIL-07` |
| `orchestration/fleet_sleep.py` (new) | the same | `DSP-TRG-08`, `DSP-NEV-06`, `DSP-FAIL-07`, `DSP-OBS-07` |
| `orchestration/fleet_sleep_guard.py` (new) | the same; `DSP-TRG-05` (a fire that listens) | `DSP-IDN-07`, `DSP-TRG-08`, `DSP-NEV-06`, `DSP-FAIL-07` |
| `orchestration/dispatch_fire.py`, `scripts/dispatch_scheduled_run.py` | the same; `DSP-OBS-05` (the record) | `DSP-TRG-08` (after the dispatch, before the record), `DSP-OBS-07` |
| `orchestration/Dockerfile`, `orchestration/packs/trading_graph_vocabulary.json` | the same | `DSP-OBS-07`: the image carries the modules, the graph admits the record |
| `infra/deploy-agents.ps1` (`Enable-FleetSleep`, `Up`, the env guard, the action) | the same; the sensor's `DSP-SEC-03` | `DSP-SEC-05`, `DSP-DEP-03` |
| `.claude/skills/check-fleet/SKILL.md`, `docs/deployment.md` | none (docs) | They say what a stopped app means and how to pause the fleet |

⚠️ **The fire's dispatch, its other lines, its exit code, its record's existing properties and the
sensor after it must not change.** Every existing dispatcher test passes unchanged but one, named in
the Test plan (V1). If your change would alter another, stop and report.

---

## Goal

Once the night's run is done, the dispatcher's next fire stops the fleet's 16 container apps, and
the first fire from 23:30 UTC starts them again: no app idles from the run's end (about 22:50) to
the window's end (23:30, scale-in about 23:34), and none is left stopped into the day. Each fire
reads every app's running status before it acts, a failure is one `fleet_sleep` `Fault` and an
error line and never changes the fire's outcome, and the fire's `DispatchFire` record says what the
sleep did. The job calls Azure Resource Manager as its own identity, holding one custom role that
reads, starts and stops container apps on the resource group and does nothing else; every full
`up` keeps it, and a new action `fleet-sleep` deploys it alone.

## Why (context)

The fleet wakes at 22:00 UTC (the master) and 22:30 (the agents) and scales in at the window's end,
23:30. The run is done by about 22:50, so for about 44 minutes a night 16 apps of 0.5 vCPU and
1 GiB idle. That idle time is about two thirds of the Container Apps bill. DL-294 cut the window to
one hour and named this as the next step, set aside only because it needs code: a stopped app
ignores its next wake window (DL-219), so whatever stops the fleet must also start it again.
Work-queue 131 (a) is that code.

### Measured, 2026-12-05 — read these before designing

| Claim | Value | How it was measured |
| --- | --- | --- |
| When a run is done | the run's last write (the second `MonitorRun`) 22:40:26 to 22:48:28 UTC; the brief at the 22:50 fire (22:50:21 to 22:50:36); after it only the master's `FleetPreflight` (about 23:01) and the `Session` ending at the scale-in (23:34:40 to 23:34:55) | *[measured]* the live graph, every string timestamp of every node, the four weekday nights 2026-12-01 to 12-04 |
| The chain's last stage | `Snapshot` (`REPORTED_BY`) | *[measured, read]* `orchestration/batch_chain.py`, `CHAIN` |
| What the tail costs | Container Apps A$14.73 from 2026-11-04 to 12-04, idle A$10.09 (vCPU A$3.36, memory A$6.73); the tail about two thirds: about A$8 to A$10 a month | *[measured for the bill]* Cost Management, RG `trading-agents`, by meter; *[ASSUMED]* the share proportional to vCPU-seconds |
| Stop | `POST .../containerApps/<app>/stop?api-version=2024-03-01` answers 202; the app reads `Stopped` within 2 s at 0 replicas; its system log has one Warning, `ScaledObjectDeleted` (already in `BENIGN_WARNINGS`), and no exit row | *[measured]* two probe apps in a throwaway environment, created, measured and deleted 01:16 to 01:40 UTC; 0 probe resources left |
| Start | answers 202; inside an open window a replica in about 22 s; **outside the window one replica, which scales in after about six minutes** (01:28:17 to 01:34:11) | *[measured]* the same probe |
| A call during another | **409 `ContainerAppOperationInProgress`**; the app stays as it was until a later call. A second stop on a stopped app answers 202 | *[measured]* the same probe |
| A start after the window | left only the master's boot in the graph: a `FleetPreflight`, a `Session`, 24 `AgentInstance` and their grants; no run stage, no order, no `Flag` | *[measured]* the live graph, the one such start (DL-219, 2026-09-25 00:38 UTC) |
| The job's identity | system-assigned, reads the log workspace with no SDK (`orchestration/container_logs.py`); every full `up` keeps it (`Enable-ContainerSensor`) | *[measured, read]* |
| The ARM actions exist | `Microsoft.App/containerApps/read`, `.../start/action`, `.../stop/action` | *[measured]* `az provider operation show` |
| A stderr line alone is no alarm | the sensor reads a replica's stderr only to explain a platform event | *[measured, read]* `orchestration/container_lines.py`; so a failure must leave a `Fault` |

---

## Scope — and what is deliberately NOT here

1. **The tests first** (four new test files and a shared fake module; one existing test amended),
   seen red on the unchanged code.
2. **`orchestration/fleet_arm.py`**: `ArmFleet`, the three calls (a GET of one app, a POST to its
   `stop` or `start`), the token from the job's identity endpoint, every failure one word.
3. **`orchestration/fleet_sleep.py`**: the window rule (`wanted`), the order (the master last to
   stop, first to start), read before acting, the counts and the line.
4. **`orchestration/fleet_sleep_guard.py`**: `sleep_from_env`: when the step is off, when the day is
   done (no session, or the run's chain reaches `Snapshot`), one `fleet_sleep` `Fault` on failure.
5. **The fire**: `scripts/dispatch_scheduled_run.py` runs it after the dispatch and before the
   record; `Fire` carries the result; `fire_props` adds five properties; the vocabulary declares them;
   the Dockerfile copies the three modules.
6. **`infra/deploy-agents.ps1`**: `Enable-FleetSleep` (the role, read back, its assignment, the two
   env names); `Up` calls it after the sensor; the env guard plans both names; the action `fleet-sleep`.
7. **Law cycle to v1.14**; test plan; both rollups.
8. **The docs**: `check-fleet` reads a stopped app after the run as the sleep; `docs/deployment.md`
   says how the sleep works, how to switch it off, and that a pause still needs the dispatcher on Manual.
9. **The version**: `0.136.00` in `pyproject.toml`, and the package's one line in `uv.lock`, by hand.

### Out of scope (do NOT build this sprint)

- **No change to the dispatch, the listening, the brief, the record's existing properties or the
  sensor.** The sleep sits between them and changes none of them.
- **No change to the cron scaler or the wake window.** The apps keep their windows; the sleep stops
  them inside it and starts them after it.
- **`infra/status.ps1` and the dashboard** read a stopped app as *stopped*, with no word that the
  sleep stopped it (DL-338, named residue).
- **An operator's *Skip today* does not count as done** (DL-338 D2, named residue).
- **No deploy.** The planner deploys after merge, on the operator's word.

### The road not taken (LAW-06)

- **The master stops the fleet and itself.** Rejected: nothing would be left running to start it.
- **A new job.** Rejected: a second identity, schedule and deploy path for twenty lines of decision.
- **A queue scaler in place of the cron scaler.** Rejected: the agents pull from the graph, so a
  queue says nothing about their work.
- **The brief's stamp as the signal.** Rejected: a Telegram outage would keep the fleet awake for a
  reason unrelated to the run.
- **Starting the fleet at 22:00 the next night.** Rejected: the fleet stopped all day breaks deploys,
  `/check-fleet`, test runs and `/resume-run`, and a failed start has three fires before the run
  instead of seven.
- **Contributor, one assignment per app, or the app list read from ARM.** Rejected: Contributor can
  change images and secrets; sixteen assignments must follow `$AGENTS`; ARM's list includes any app
  in the group (a probe, a future dashboard).
- **A shared identity helper with the sensor.** Rejected: it touches the sensor's module and tests
  for fifteen lines.

---

## The design decisions — made, and recorded in DL-338

1. **The dispatcher's own fires do it**, after the dispatch and before the record.
2. **Stop once the day is done, from the 22:00 tick to before 23:30; start at every other fire.**
   Done = no session that day, or the run's chain reaches its `Snapshot`. The master is stopped last
   and started first.
3. **Start the same night, from the 23:30 fire.** Cost: one replica per app for about six minutes,
   2,880 vCPU-s against 21,120 saved.
4. **Read before acting; a 409 and an in-between status are busy**, left for the next fire.
5. **One custom role, `trading-agents-fleet-sleep`, on the resource group**: read, start, stop. The
   app list is the job's `FLEET_SLEEP_APPS`, set by the deploy.
6. **Fail only into the line and one `Fault`.** A graph that cannot be read means the day is not
   done: a broken graph can wake the fleet, never put it to sleep.
7. **The record says what it did**; a fire that made no call adds nothing.
8. **Stdlib, like the sensor.**
9. **`0.136.00`, a feat.**

---

## Blast radius — measured 2026-12-05

| What | Detail |
| --- | --- |
| Files changed | 3 new modules (`fleet_arm.py` 148 lines, `fleet_sleep.py` 80, `fleet_sleep_guard.py` 124); `orchestration/dispatch_fire.py` (→ 168), `scripts/dispatch_scheduled_run.py` (→ 179), `orchestration/Dockerfile`, the graph vocabulary, `infra/deploy-agents.ps1` (→ 1,191 lines; PowerShell, outside the module-size scope), the dispatcher's `laws.md` and `test-plan.md`, `docs/laws/INDEX.md`, `docs/laws/ledger.md`, `docs/deployment.md`, the `check-fleet` skill, `pyproject.toml`, `uv.lock`: Appendix B's 16 files. Tests: five new files, one amended |
| Agents affected | none; the dispatcher job only (`orchestration/`, `scripts/`) |
| Contract change? | no |
| Graph vocabulary change? | yes: `DispatchFire` gains `fleet_action`, `fleet_busy`, `fleet_changed`, `fleet_error`, `fleet_failed` |
| New env keys / tunables | two env names on the dispatcher job, set by the deploy: `FLEET_SLEEP_SCOPE`, `FLEET_SLEEP_APPS`; no tunable |
| Deploy implication | after merge, the planner: images from merged `main`; `deploy-agents.ps1 vocabulary`; `deploy-agents.ps1 fleet-sleep`; the dispatcher job retagged |
| Rollback | remove `FLEET_SLEEP_APPS` from the job (`az containerapp job update --remove-env-vars FLEET_SLEEP_APPS`): every fire is then `off` and makes no call. If an app is left stopped, `az containerapp start`. The role and assignment can stay |

---

## Steps, in order

1. **Read the laws** (MUST RULE above) and write the Law reading record.
2. **Write the tests** of the Test plan and run, on the unchanged code, with
   `PYTHON_DOTENV_DISABLED=1`:
   `uv run --no-sync pytest tests/test_fleet_arm.py tests/test_fleet_sleep.py tests/test_fleet_sleep_guard.py tests/test_fleet_sleep_fire.py orchestration/tests/test_dispatch_fire.py --no-cov -q -p no:cacheprovider`.
   Expected: **5 errors during collection** (each file imports a module that does not exist yet).
3. **Apply Appendix B** with `git apply`; `git hash-object` on its 16 files must print its blob ids.
4. **The same command again**: **71 passed**.
5. **Plant the 28 breaks of Appendix C**, one at a time; each must go red on its named test.
6. **`make ci`**, redirected to a file, never piped.
7. **Fill the handback sections** at the bottom of this file.

---

## Test plan

The shared stand-ins live in `tests/fleet_sleep_fakes.py` (no test of its own): a resource-group
`SCOPE`; `APPS = ("master", "scanner", "analyst")`; `DAY` a session (2026-12-01) and `HOLIDAY` a
weekday the exchange is shut (2026-12-25); `run_graph(upto=...)`, an in-memory graph whose run chain
(`RunRequest` → `MarketData` → … → `Snapshot`, with the chain's own edge names) stops at `upto`;
`FakeFleet(statuses, fail=, busy=, down=)`, an in-memory `FleetPort` that records each call
(`down` refuses the status read with `403`, `fail` refuses the act with `500`, `busy` answers it
busy); `every(status)`; and a recording opener for `ArmFleet` with an `http(code)` error builder.
The F tests run the real entrypoint through the existing `tests/dispatch_fire_fakes.py` (`fire`,
`fire_records`), with `fleet_sleep_guard._arm` replaced by a `FakeFleet`.

| # | Test | File | Must prove |
| --- | --- | --- | --- |
| A1 | 🎯 `test_status_reads_the_apps_running_status_as_the_jobs_identity` | `tests/test_fleet_arm.py` | one token GET to `IDENTITY_ENDPOINT` with `X-IDENTITY-HEADER` and `resource=https://management.azure.com/`; then a GET of the app's URL at `API_VERSION`, which is `2024-03-01`, with the bearer — `DSP-SEC-05` |
| A2 | `test_stop_and_start_post_to_the_app_and_a_202_is_done` | the same | a POST to `<app>/stop` and `<app>/start`; an empty body is done; the token is fetched once — `DSP-SEC-05` |
| A3 | `test_a_409_to_stop_or_start_is_busy_not_a_failure` | the same | `act` returns `False` on 409 — `DSP-FAIL-07` |
| A4 | `test_a_status_that_fails_is_one_word` | the same | parametrized: 403, 409 (a GET is never busy), transport, timeout, bad JSON, a list, no `runningStatus`, a non-dict `properties`, an empty token, a refused token: each one word — `DSP-FAIL-07`, `DSP-SEC-05` |
| A5 | `test_a_refused_stop_is_its_status_code` | the same | a 403 to a POST raises `403` — `DSP-FAIL-07` |
| A6 | `test_no_identity_and_no_call` | the same | no identity endpoint: `no-identity`, no request — `DSP-SEC-05` |
| A7 | `test_a_name_outside_the_platforms_rule_is_never_put_in_a_url` | the same | `Master`, `scanner/stop`, `../x`, `a`, 33 characters, empty: `app-name`, no URL holds `containerApps` — `DSP-SEC-05` |
| A8 | `test_a_scope_that_is_not_one_resource_group_is_refused` | the same | empty, a short subscription id, a scope past the group: `scope` — `DSP-SEC-05` |
| S1 | 🎯 `test_a_fire_stops_only_inside_the_window_once_the_day_is_done` | `tests/test_fleet_sleep.py` | 22:00, 22:50, 23:20 done → stop; 23:30, 23:50, 21:50, 03:00 → start; not done → start; the window is 22:00 to 23:30 — `DSP-TRG-08`, `DSP-NEV-06` |
| S2 | `test_a_stop_reads_each_app_and_stops_the_master_last` | the same | status then stop, per app, in reverse order — `DSP-TRG-08` |
| S3 | `test_a_start_starts_the_master_first_and_leaves_running_apps_alone` | the same | only `Stopped` apps started, in order; a `Running` one counts already — `DSP-TRG-08`, `DSP-NEV-06` |
| S4 | `test_an_app_in_between_or_busy_is_left_for_the_next_fire` | the same | `Stopping` gets no call; a busy answer; both count busy — `DSP-FAIL-07` |
| S5 | `test_a_failure_on_one_app_does_not_stop_the_others_and_the_first_word_stays` | the same | every app tried; the first failure's word kept — `DSP-FAIL-07` |
| S6 | `test_each_fire_prints_one_fleet_line` | the same | `fleet stop: 16 stopped, 0 already, 0 busy, 0 failed`; a start's; `error fleet start: … 16 failed (403)` — `DSP-OBS-07` |
| G1 | `test_the_step_is_off_and_calls_nothing_unless_set_up_for_its_own_day` | `tests/test_fleet_sleep_guard.py` | no scope; no apps; `,,`; no `POSTGRES_DSN`; a fire that listened; a fire for another day: `FleetSleep("off")`, no call — `DSP-TRG-08` |
| G2 | `test_a_finished_run_stops_the_fleet_inside_the_window` | the same | the 22:50 fire on a run with its `Snapshot` stops 3 — `DSP-TRG-08` |
| G3 | `test_a_run_without_its_snapshot_never_stops_the_fleet` | the same | a chain to `MonitorRun`, to `PMRun`, none: start only — `DSP-NEV-06` |
| G4 | `test_a_day_with_no_session_stops_the_fleet_without_a_run` | the same | `HOLIDAY` at 22:00, empty graph: stop — `DSP-TRG-08` |
| G5 | `test_after_the_window_the_stopped_fleet_is_started_again` | the same | the 23:30 fire starts 3 — `DSP-TRG-08` |
| G6 | `test_a_graph_that_cannot_be_built_never_stops_the_fleet` | the same | parametrized: a factory that raises, and one that returns a graph that cannot be read (`object`): start only — `DSP-NEV-06`, `DSP-FAIL-07` |
| G7 | `test_a_failed_call_is_one_fault_naming_its_word_and_the_graph_is_closed` | the same | one `Fault`, `capability` `fleet_sleep`, message `fleet stop failed on 1 apps: 403`, no host name; the graph closed — `DSP-FAIL-07` |
| G8 | `test_a_port_that_cannot_be_built_fails_every_app_into_one_fault` | the same | a `FleetCallError("scope")` → `scope`; a `KeyError` → `KeyError`; every app failed; one `Fault` — `DSP-FAIL-07` |
| G9 | `test_the_default_port_is_the_jobs_identity_and_sends_nothing_without_it` | the same | no port given and no identity in the environment: every app failed `no-identity`, one `Fault` — `DSP-SEC-05` |
| G10 | `test_a_graph_that_refuses_the_fault_leaves_the_result_standing` | the same | `merge_node` raising: the result returned as it was — `DSP-FAIL-07` |
| F1 | 🎯 `test_the_fire_after_the_snapshot_stops_the_fleet_and_records_it` | `tests/test_fleet_sleep_fire.py` | `main` at 22:50 with the job's two names (`master,scanner`): the dispatch line, then `fleet stop: 2 stopped, 0 already, 0 busy, 0 failed`; the `DispatchFire` holds four `fleet_*` properties and no `fleet_error` — `DSP-IDN-07`, `DSP-TRG-08`, `DSP-OBS-07` |
| F2 | `test_a_failed_start_is_an_error_line_and_the_fire_still_exits_0` | the same | the 23:40 fire, both starts refused: stderr is the one line `error fleet start: 0 started, 0 already, 0 busy, 2 failed (500)`; exit 0; the record holds `fleet_failed` 2 and `fleet_error` `500` — `DSP-FAIL-07` |
| F3 | `test_a_fire_with_no_fleet_set_up_prints_and_records_nothing_of_it` | the same | without the two names: no fleet line, no `fleet_*` property — `DSP-TRG-08` |
| F4 | `test_the_window_is_the_deploy_scripts_defaults` | the same | `WINDOW_START` and `WINDOW_END` equal `$MasterScaleStart` and `$ScaleEnd`'s defaults in `infra/deploy-agents.ps1` — `DSP-TRG-08` |
| F5 | `test_the_role_holds_read_start_and_stop_on_the_resource_group_only` | the same | `$SLEEP_ACTIONS` exactly the three; the assignment at the group scope; only when the role read back is exact — `DSP-SEC-05` |
| F6 | `test_up_keeps_the_sleep_and_the_action_deploys_it_alone` | the same | `Up` calls `Enable-FleetSleep` after `Enable-ContainerSensor`; the env guard plans both names; `fleet-sleep` declared, dispatched, throws on failure — `DSP-DEP-03` |
| F7 | `test_the_image_carries_the_three_modules_and_the_graph_the_record` | the same | the Dockerfile copies the three modules; the vocabulary declares the five properties — `DSP-OBS-07` |
| V1 | `orchestration/tests/test_dispatch_fire.py::test_the_pack_vocabulary_declares_exactly_what_a_record_can_hold` (amended) | — | the fire given `fleet=FleetSleep("stop", 15, failed=1, error="500")`, so the record holds every property the vocabulary declares; docstring cites `DSP-OBS-05 / DSP-OBS-07` |

---

## Success factors

- [x] Appendix B's 16 files carry its blob ids.
- [x] 31 new tests and one amended, red on the unchanged code (5 collection errors), green after (71 passed).
- [x] Each of the 28 breaks of Appendix C planted, seen red on its named test, restored.
- [x] Law dispatcher v1.14, its test plan and both rollups as Appendix B gives; `check_law_coverage` passes.
- [x] No Python module outside Appendix B changed; no existing test changed but V1.
- [x] The Law reading record filled before the first change.
- [ ] `make ci` exit 0, 100.00 % coverage, redirected to a file.

---

## Traps

🪤 **`OFF` is typed `Final`.** As a bare `str` it fails mypy where `FleetSleep(OFF)` expects the
`Literal`. Appendix B has it right; do not retype it.
🪤 **The vocabulary test (V1) is exact.** It compares the declared properties with what a record can
hold; without a fleet result on its fire it fails on the five new names.
🪤 **A 409 is busy only for a POST.** A 409 to a status read is a failure, `409` (A4, B17).
🪤 **`make ci` cannot run PowerShell.** F4 to F6 read the deploy script's source; read each
function's own body. The planner's stand-in run (every `az` call recorded, no network) is F1 below.
🪤 **Never run `uv lock`.** Appendix B changes the package's one version line in `uv.lock` by hand;
`uv lock --offline` re-resolves and downgrades packages (measured on the prototype).
🪤 **Apply Appendix B with `git apply`; never retype it.**

---

## Guardrails (every sprint)

- No agent imports another agent; kernel imports nothing above it (`import-linter`).
- Every module < 200 lines (warn at 150). 📌 `tests/test_fleet_sleep_guard.py` **164**,
  `tests/test_fleet_sleep_fire.py` **149**, `tests/test_fleet_arm.py` **112**,
  `tests/test_fleet_sleep.py` **103**, `tests/fleet_sleep_fakes.py` **103**,
  `orchestration/tests/test_dispatch_fire.py` **144**.
- Module docstring declares `Agent:` / `Role:` / `External I/O:`.
- `make ci` **every step** green, **100.00 %**. **Never measure the gate through a pipe.**
- The version bump is Appendix B's; no `uv lock`, no `uv sync`.
- Secrets never through the worktree — the worktree has **no `.env`**, and nothing here needs one.

---

## Sequencing after merge (the planner's)

1. Run the planner's tests in place of the builder's; 28 breaks against the builder's tests; the
   planner's own `make ci`; push; **`make gate-ran`** from `../ta-s302` (check the SHA); CodeQL
   set-diff against 142 after the branch's CI; fast-forward `main`; tag `v0.136.00`.
2. **F1, $0:** on merged `main`, kit `wq131a-2026-12-05/standin_s302.ps1` against
   `infra/deploy-agents.ps1`: on nothing, `Enable-FleetSleep` assigns the identity, creates the role
   with the three actions, reads it back, assigns it on `trading-agents` and sets both names (the
   16 apps, the master first); again, it creates nothing; on a role with a fourth action, both role
   checks fail and no assignment is made; the env guard holds both names; `Up` ends with the sensor,
   then the sleep. The output equals the prototype's, line for line (kit
   `standin_s302_on_prototype.txt`).
3. **Deploy, on the operator's word,** on a weekday before 22:00 UTC: build the images from merged
   `main` (`build-images.yml`, `image_tag=s302`); `deploy-agents.ps1 vocabulary` (the five
   properties reach all 16 apps and both jobs); `deploy-agents.ps1 fleet-sleep` (read back: role,
   assignment, both names); then the dispatcher job alone to `s302`. The 16 apps stay on `s291`
   (S291's F2), `status-cron` on `s301`.
4. **F2, that night:** the 22:50 fire's line reads `fleet stop: 16 stopped, 0 already, 0 busy,
   0 failed` (or a later fire's, if the run ends later), and every app reads `Stopped`; the 23:30
   fire's reads `fleet start: 16 started, …`, and every app reads `Running` and then scales in; no
   `fleet_sleep` `Fault`; no container alarm in the next night's brief; the next night's run reaches
   its `Snapshot` as before. After a week: the idle meters against the A$8 to A$10 a month assumed.

---

## Handover — paste this to Codex

```text
You are building Sprint 302 in the worktree ../ta-s302, on the branch
sprint-302-the-fleet-sleeps-once-the-nights-run-is-done. Never work on main.

Read docs/sprints/sprint-302-the-fleet-sleeps-once-the-nights-run-is-done.md, whole, before
anything else. It is the spec, and its bottom sections are your handback. Every decision is made:
Appendix B is the whole production change (16 files, the law cycle and the version included), and
you write five test files and amend one test.

In order:
1. Read orchestration/laws/dispatcher/laws.md and test-plan.md, docs/laws/conventions.md and
   docs/laws/drift-register.md, and DL-338 in docs/design-log.md. Fill the Law reading record in the
   spec BEFORE any change. The law-cycle answer: Yes, seven new clauses (DSP-IDN-07, DSP-TRG-08,
   DSP-NEV-06, DSP-FAIL-07, DSP-SEC-05, DSP-DEP-03, DSP-OBS-07), written in full in Appendix B; no
   contracts change.
2. Write tests/fleet_sleep_fakes.py and the four test files with exactly the 31 test names of the
   Test plan (A1 to A8, S1 to S6, G1 to G10, F1 to F7), each docstring citing the clauses the table
   gives; amend V1 as described. Run
     uv run --no-sync pytest tests/test_fleet_arm.py tests/test_fleet_sleep.py tests/test_fleet_sleep_guard.py tests/test_fleet_sleep_fire.py orchestration/tests/test_dispatch_fire.py --no-cov -q -p no:cacheprovider
   with PYTHON_DOTENV_DISABLED=1 on the unchanged code, and paste the output into the Closeout.
   Expected: 5 errors during collection.
3. Apply Appendix B: save its diff block to a file outside the repository's tracked files and run
   git apply on it. Then git hash-object on the 16 files must print the 16 blob ids Appendix B gives.
4. Run the same pytest command again: 71 passed.
5. Plant the 28 breaks of Appendix C one at a time. Each must go red on the test named for it.
   Restore each with git checkout of that file before the next (commit your work first).
6. Run uv run --no-sync ruff format on the test files, then make ci redirected to a file, and read
   the file. If a step cannot run in your sandbox (the dependency audit needs a network), say
   "not done" for that step and paste its lines.
7. Fill Test plan results, Closeout and Return notes; set Status to BUILT here and in this sprint's
   row of docs/sprints/README.md (the row's status cell must lead with BUILT). Commit on the branch.

DO NOT: run uv lock or uv sync; change the version beyond Appendix B; run any az command or
deploy-agents.ps1; make any network call; change any file Appendix B does not name except the five
new test files, orchestration/tests/test_dispatch_fire.py, this spec and docs/sprints/README.md;
change any existing test but V1; add a design-log entry; edit docs/STATE.md, docs/work-queue.md or
docs/design-log.md; add a noqa; paste a whole make ci log into the spec; measure make ci through a
pipe.

Traps: OFF is typed Final (mypy); V1 fails on the five new names until its fire carries a fleet
result; a 409 is busy only for a POST; read each PowerShell function's own body, not the whole file;
apply the diff, never retype it; ruff format is a pre-commit hook; every module under 200 lines.

Two tiers of trouble. A wrong path, count or command in this spec whose intent is plain: correct
it, go on, and record it in the Return notes. A blob id that does not match after a clean git
apply, a law that contradicts the spec, an existing test that fails, or a break that stays green:
STOP and report. State anything not done as "not done" or "verified failing". Never write a Result
for work you have not done.

Handback checklist, each answered in the Closeout:
 1. Law reading record filled before the first change; the law-cycle answer with its reason.
 2. Red output of step 2 pasted.
 3. The 16 blob ids after git apply, as printed.
 4. Green output of step 4 pasted.
 5. git diff --stat against the base: exactly Appendix B's 16 files, the six test files, this spec
    and docs/sprints/README.md.
 6. The 28 breaks, one line each: the test that went red, and restored.
 7. The line counts of the six test files.
 8. make ci: the file's path, the exit code, each step's verdict line, the pytest totals and
    coverage; every step not run named "not done".
 9. The tree the proofs ran in, and that it holds no .env.
10. Status BUILT in the spec and in the README row; the SHA committed.
```

---

## Handback contract — MANDATORY

1. Fill the **Law reading record** *before* your first code change.
2. Fill the **Test plan results** table. A test you chose not to write needs a reason, not a blank.
3. Fill **Closeout — evidence** with real pasted output.
4. Fill **Return notes**.
5. Set **Status:** to `BUILT`.
6. State anything not met plainly as "verified failing" or "not done" (LAW-02). **Never write a
   `Result:` for work you have not done.**

An incomplete handback is returned, not repaired (DL-48).

---

## Law reading record — fill BEFORE writing code

| Element | Law file(s) read | Clauses that bind it | Did reading change your approach? |
| --- | --- | --- | --- |
| ARM calls | dispatcher laws.md v1.13 and test-plan.md, whole; docs/laws/conventions.md and drift-register.md, whole | DSP-SEC-05, DSP-FAIL-07 (Appendix B) | No; validate names and scope, keep failures to one word. |
| Sleep and guard | Same books; DL-338 D1-D9 and named residue | DSP-IDN-07, DSP-TRG-08, DSP-NEV-06, DSP-FAIL-07; DSP-TRG-05 | No; Snapshot decides done, unreadable means awake, listening fires are off. |
| Fire, image and vocabulary | Same books and DL-338 | DSP-OBS-05, DSP-OBS-07, DSP-FAIL-05 | No; sleep follows dispatch and precedes record; sensor and outcome stand. |
| Deploy, role and env guard | Same books and DL-338 | DSP-SEC-03, DSP-SEC-05, DSP-DEP-01, DSP-DEP-03 | No; exact three actions, group scope, sensor before sleep. |
| Law cycle, docs and version | Same books, conventions sections 2-4 and 7, DL-338 D9 | Seven new clauses; amended purpose, scope, SEC, DEP, OBS and CAP | No; apply the authorized Appendix B amendment verbatim. |

Recorded before any code change, in C:/Users/yury_/Downloads/project/ta-s302 on
`sprint-302-the-fleet-sleeps-once-the-nights-run-is-done`, clean base
`0d56e1c81f6609d4731866d27ae5f6fe596e4539`; `.env` absent.

**Law-cycle question — does this sprint change `contracts/` or add a new guarantee?**

Yes: seven new guarantees, DSP-IDN-07, DSP-TRG-08, DSP-NEV-06, DSP-FAIL-07,
DSP-SEC-05, DSP-DEP-03 and DSP-OBS-07, authorized in Appendix B as v1.14.
No contracts change. The existing sensor-only prohibition remains sensor-only;
Appendix B explicitly amends the identity role envelope for the separate sleep step.

**Contradictions found between a law and this spec:**

None found in the law reading; the v1.14 changes are the prescribed deliberate amendment.

**Laws found silent where a decision was needed:**

None unresolved: DL-338 and Appendix B settle this sprint's seven new guarantees.

**Clauses that were ⬜ and are now proven:** Seven newly declared clauses are proven:
DSP-IDN-07, DSP-TRG-08, DSP-NEV-06, DSP-FAIL-07, DSP-SEC-05, DSP-DEP-03, DSP-OBS-07.
The three pre-existing gray dispatcher clauses remain gray; rollups are 69 / 72.

---

## Test plan results — fill at handback

| Plan # | Final test name | File | Status | Clause(s) cited |
| --- | --- | --- | --- | --- |
| A1 | `test_status_reads_the_apps_running_status_as_the_jobs_identity` | `tests/test_fleet_arm.py` | passed | DSP-SEC-05 |
| A2 | `test_stop_and_start_post_to_the_app_and_a_202_is_done` | `tests/test_fleet_arm.py` | passed | DSP-SEC-05 |
| A3 | `test_a_409_to_stop_or_start_is_busy_not_a_failure` | `tests/test_fleet_arm.py` | passed | DSP-FAIL-07 |
| A4 | `test_a_status_that_fails_is_one_word` | `tests/test_fleet_arm.py` | passed | DSP-FAIL-07, DSP-SEC-05 |
| A5 | `test_a_refused_stop_is_its_status_code` | `tests/test_fleet_arm.py` | passed | DSP-FAIL-07 |
| A6 | `test_no_identity_and_no_call` | `tests/test_fleet_arm.py` | passed | DSP-SEC-05 |
| A7 | `test_a_name_outside_the_platforms_rule_is_never_put_in_a_url` | `tests/test_fleet_arm.py` | passed | DSP-SEC-05 |
| A8 | `test_a_scope_that_is_not_one_resource_group_is_refused` | `tests/test_fleet_arm.py` | passed | DSP-SEC-05 |
| S1 | `test_a_fire_stops_only_inside_the_window_once_the_day_is_done` | `tests/test_fleet_sleep.py` | passed | DSP-TRG-08, DSP-NEV-06 |
| S2 | `test_a_stop_reads_each_app_and_stops_the_master_last` | `tests/test_fleet_sleep.py` | passed | DSP-TRG-08 |
| S3 | `test_a_start_starts_the_master_first_and_leaves_running_apps_alone` | `tests/test_fleet_sleep.py` | passed | DSP-TRG-08, DSP-NEV-06 |
| S4 | `test_an_app_in_between_or_busy_is_left_for_the_next_fire` | `tests/test_fleet_sleep.py` | passed | DSP-FAIL-07 |
| S5 | `test_a_failure_on_one_app_does_not_stop_the_others_and_the_first_word_stays` | `tests/test_fleet_sleep.py` | passed | DSP-FAIL-07 |
| S6 | `test_each_fire_prints_one_fleet_line` | `tests/test_fleet_sleep.py` | passed | DSP-OBS-07 |
| G1 | `test_the_step_is_off_and_calls_nothing_unless_set_up_for_its_own_day` | `tests/test_fleet_sleep_guard.py` | passed | DSP-TRG-08 |
| G2 | `test_a_finished_run_stops_the_fleet_inside_the_window` | `tests/test_fleet_sleep_guard.py` | passed | DSP-TRG-08 |
| G3 | `test_a_run_without_its_snapshot_never_stops_the_fleet` | `tests/test_fleet_sleep_guard.py` | passed | DSP-NEV-06 |
| G4 | `test_a_day_with_no_session_stops_the_fleet_without_a_run` | `tests/test_fleet_sleep_guard.py` | passed | DSP-TRG-08 |
| G5 | `test_after_the_window_the_stopped_fleet_is_started_again` | `tests/test_fleet_sleep_guard.py` | passed | DSP-TRG-08 |
| G6 | `test_a_graph_that_cannot_be_built_never_stops_the_fleet` | `tests/test_fleet_sleep_guard.py` | passed | DSP-NEV-06, DSP-FAIL-07 |
| G7 | `test_a_failed_call_is_one_fault_naming_its_word_and_the_graph_is_closed` | `tests/test_fleet_sleep_guard.py` | passed | DSP-FAIL-07 |
| G8 | `test_a_port_that_cannot_be_built_fails_every_app_into_one_fault` | `tests/test_fleet_sleep_guard.py` | passed | DSP-FAIL-07 |
| G9 | `test_the_default_port_is_the_jobs_identity_and_sends_nothing_without_it` | `tests/test_fleet_sleep_guard.py` | passed | DSP-SEC-05 |
| G10 | `test_a_graph_that_refuses_the_fault_leaves_the_result_standing` | `tests/test_fleet_sleep_guard.py` | passed | DSP-FAIL-07 |
| F1 | `test_the_fire_after_the_snapshot_stops_the_fleet_and_records_it` | `tests/test_fleet_sleep_fire.py` | passed | DSP-IDN-07, DSP-TRG-08, DSP-OBS-07 |
| F2 | `test_a_failed_start_is_an_error_line_and_the_fire_still_exits_0` | `tests/test_fleet_sleep_fire.py` | passed | DSP-FAIL-07 |
| F3 | `test_a_fire_with_no_fleet_set_up_prints_and_records_nothing_of_it` | `tests/test_fleet_sleep_fire.py` | passed | DSP-TRG-08 |
| F4 | `test_the_window_is_the_deploy_scripts_defaults` | `tests/test_fleet_sleep_fire.py` | passed | DSP-TRG-08 |
| F5 | `test_the_role_holds_read_start_and_stop_on_the_resource_group_only` | `tests/test_fleet_sleep_fire.py` | passed | DSP-SEC-05 |
| F6 | `test_up_keeps_the_sleep_and_the_action_deploys_it_alone` | `tests/test_fleet_sleep_fire.py` | passed | DSP-DEP-03 |
| F7 | `test_the_image_carries_the_three_modules_and_the_graph_the_record` | `tests/test_fleet_sleep_fire.py` | passed | DSP-OBS-07 |
| V1 | `test_the_pack_vocabulary_declares_exactly_what_a_record_can_hold` | `orchestration/tests/test_dispatch_fire.py` | passed | DSP-OBS-05, DSP-OBS-07 |

**Tests added beyond the plan:** None. 31 new named tests, 67 parametrized cases; V1 amended.

---

## Closeout — evidence

**Status:** BUILT (the builder's); MERGED 2026-12-05 by the planner, see the header and *Planner's verification* below

**Committed BUILT handback SHA:** `252160c77b9ce708022aa1491a758195e426668e`

This identifies the evidence-bearing BUILT commit. A following documentation-only
commit records its SHA; production and tests are unchanged from the proof baseline.

**Tree the proofs ran in (and `.env` present?):** C:/Users/yury_/Downloads/project/ta-s302;
requested sprint branch, `.env` absent; PYTHON_DOTENV_DISABLED=1, UV_NO_SYNC=1 and UV_OFFLINE=1.

**Result:** Built locally: all 16 production blobs match Appendix B; 71 focused cases
passed; 28 / 28 named breaks went red and were restored; full pytest 5,628 passed,
8 skipped, 100.00 % coverage. `make ci` is verified failing (exit 2): dependency audit
not done under the no-network instruction. Remote and live proof not done.

**Files changed:** Exactly the authorized 24 files: Appendix B's 16, the five new
test files and amended V1 file, this spec and docs/sprints/README.md.

`git diff --stat 0d56e1c81f6609d4731866d27ae5f6fe596e4539`:

```text
 .claude/skills/check-fleet/SKILL.md                |   7 +
 docs/deployment.md                                 |  16 +-
 docs/laws/INDEX.md                                 |   2 +-
 docs/laws/ledger.md                                |   2 +-
 docs/sprints/README.md                             |   2 +-
 ...the-fleet-sleeps-once-the-nights-run-is-done.md | 368 +++++++++++++++++++--
 infra/deploy-agents.ps1                            |  65 +++-
 orchestration/Dockerfile                           |   3 +
 orchestration/dispatch_fire.py                     |  20 +-
 orchestration/fleet_arm.py                         | 148 +++++++++
 orchestration/fleet_sleep.py                       |  80 +++++
 orchestration/fleet_sleep_guard.py                 | 124 +++++++
 orchestration/laws/dispatcher/laws.md              |  85 ++++-
 orchestration/laws/dispatcher/test-plan.md         |  11 +-
 orchestration/packs/trading_graph_vocabulary.json  |   5 +
 orchestration/tests/test_dispatch_fire.py          |   9 +-
 pyproject.toml                                     |   2 +-
 scripts/dispatch_scheduled_run.py                  |  18 +-
 tests/fleet_sleep_fakes.py                         | 108 ++++++
 tests/test_fleet_arm.py                            | 119 +++++++
 tests/test_fleet_sleep.py                          | 103 ++++++
 tests/test_fleet_sleep_fire.py                     | 172 ++++++++++
 tests/test_fleet_sleep_guard.py                    | 188 +++++++++++
 uv.lock                                            |   2 +-
 24 files changed, 1609 insertions(+), 50 deletions(-)
```

**Design decisions:** recorded as [DL-338](../design-log.md) by the planner.

**Law-first evidence:** Law reading record preceded every code change; clean base
`0d56e1c81f6609d4731866d27ae5f6fe596e4539`. Yes: seven new guarantees, no contracts change.

**Proof — the red run first:**

Required command, PYTHON_DOTENV_DISABLED=1; exit 2, unchanged production:

```text

=================================== ERRORS ====================================
__________________ ERROR collecting tests/test_fleet_arm.py ___________________
ImportError while importing test module 'C:\Users\yury_\Downloads\project\ta-s302\tests\test_fleet_arm.py'.
Hint: make sure your test modules/packages have valid Python names.
Traceback:
..\..\..\miniconda3\Lib\importlib\__init__.py:88: in import_module
    return _bootstrap._gcd_import(name[level:], package, level)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
tests\test_fleet_arm.py:13: in <module>
    from orchestration.fleet_arm import ArmFleet, FleetCallError
E   ModuleNotFoundError: No module named 'orchestration.fleet_arm'
_________________ ERROR collecting tests/test_fleet_sleep.py __________________
ImportError while importing test module 'C:\Users\yury_\Downloads\project\ta-s302\tests\test_fleet_sleep.py'.
Hint: make sure your test modules/packages have valid Python names.
Traceback:
..\..\..\miniconda3\Lib\importlib\__init__.py:88: in import_module
    return _bootstrap._gcd_import(name[level:], package, level)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
tests\test_fleet_sleep.py:12: in <module>
    from orchestration.fleet_sleep import FleetSleep, sleep_fleet, wanted
E   ModuleNotFoundError: No module named 'orchestration.fleet_sleep'
______________ ERROR collecting tests/test_fleet_sleep_guard.py _______________
ImportError while importing test module 'C:\Users\yury_\Downloads\project\ta-s302\tests\test_fleet_sleep_guard.py'.
Hint: make sure your test modules/packages have valid Python names.
Traceback:
..\..\..\miniconda3\Lib\importlib\__init__.py:88: in import_module
    return _bootstrap._gcd_import(name[level:], package, level)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
tests\test_fleet_sleep_guard.py:13: in <module>
    from orchestration import fleet_sleep_guard as guard
E   ImportError: cannot import name 'fleet_sleep_guard' from 'orchestration' (C:\Users\yury_\Downloads\project\ta-s302\orchestration\__init__.py)
_______________ ERROR collecting tests/test_fleet_sleep_fire.py _______________
ImportError while importing test module 'C:\Users\yury_\Downloads\project\ta-s302\tests\test_fleet_sleep_fire.py'.
Hint: make sure your test modules/packages have valid Python names.
Traceback:
..\..\..\miniconda3\Lib\importlib\__init__.py:88: in import_module
    return _bootstrap._gcd_import(name[level:], package, level)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
tests\test_fleet_sleep_fire.py:13: in <module>
    from orchestration import fleet_sleep_guard as guard
E   ImportError: cannot import name 'fleet_sleep_guard' from 'orchestration' (C:\Users\yury_\Downloads\project\ta-s302\orchestration\__init__.py)
_________ ERROR collecting orchestration/tests/test_dispatch_fire.py __________
ImportError while importing test module 'C:\Users\yury_\Downloads\project\ta-s302\orchestration\tests\test_dispatch_fire.py'.
Hint: make sure your test modules/packages have valid Python names.
Traceback:
..\..\..\miniconda3\Lib\importlib\__init__.py:88: in import_module
    return _bootstrap._gcd_import(name[level:], package, level)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
orchestration\tests\test_dispatch_fire.py:30: in <module>
    from orchestration.fleet_sleep import FleetSleep
E   ModuleNotFoundError: No module named 'orchestration.fleet_sleep'
=========================== short test summary info ===========================
ERROR tests/test_fleet_arm.py
ERROR tests/test_fleet_sleep.py
ERROR tests/test_fleet_sleep_guard.py
ERROR tests/test_fleet_sleep_fire.py
ERROR orchestration/tests/test_dispatch_fire.py
!!!!!!!!!!!!!!!!!!! Interrupted: 5 errors during collection !!!!!!!!!!!!!!!!!!!
5 errors in 2.46s
```

**Proof — Appendix B's blob ids:**

```text
c75a19108d9f12b7f7f9839fb76b6506d7a6ed6a  .claude/skills/check-fleet/SKILL.md
aace517d1d3d820620330787a744b9e603d15ed8  docs/deployment.md
5e2ecef0abfe9c5a0ad431f859027e12e57910b0  docs/laws/INDEX.md
6abad822bf628479546451ae1d72bf4c11e4d02d  docs/laws/ledger.md
a31b98b6b92d4a9afdb9e42bc1f751f4f84cfa72  infra/deploy-agents.ps1
773056b274f563fa805f47a375d17d04a81d8707  orchestration/Dockerfile
61f8277cc8d4f8ef64feae0c926322ec91ba1aa4  orchestration/dispatch_fire.py
1af10733a2fae3eeb2b186ca7b4645f70ac3a263  orchestration/fleet_arm.py
4c3a65be2fcd1e7c775512538c1b9d1a74d02045  orchestration/fleet_sleep.py
b61f11bd56a6375e7a8e6d3d8043ba8f439f33b1  orchestration/fleet_sleep_guard.py
9db0aacc5f6eeea2825f0fc36d29d3ef84b4ca87  orchestration/laws/dispatcher/laws.md
72ccf22731966e572518bbc78f378f663172b30a  orchestration/laws/dispatcher/test-plan.md
43c8eb61da6f831e244b100b30d89629e3976f19  orchestration/packs/trading_graph_vocabulary.json
50e209c101d44ddd3776feed93a6077eef40f3b7  pyproject.toml
db09ffdd36e8df368f870f55751dea4647b73407  scripts/dispatch_scheduled_run.py
548c39ba384baa820da67f04aa7ad120c7d1f6d2  uv.lock
```

**Proof — green:**

```text
.......................................................................  [100%]
71 passed in 2.34s
```

**Proof — the 28 breaks:**

Committed baseline `8fe405b7fe64779758cb2bf90b6ad0988f8390b7`; each mutation ran alone and
was restored with `git checkout -- <file>` before the next.

```text
B1: tests/test_fleet_sleep.py::test_a_fire_stops_only_inside_the_window_once_the_day_is_done — red (exit 1), restored
B2: tests/test_fleet_sleep_fire.py::test_the_window_is_the_deploy_scripts_defaults — red (exit 1), restored
B3: tests/test_fleet_sleep_guard.py::test_a_run_without_its_snapshot_never_stops_the_fleet — red (exit 1), restored
B4: tests/test_fleet_sleep.py::test_a_stop_reads_each_app_and_stops_the_master_last — red (exit 1), restored
B5: tests/test_fleet_sleep.py::test_a_start_starts_the_master_first_and_leaves_running_apps_alone — red (exit 1), restored
B6: tests/test_fleet_sleep.py::test_an_app_in_between_or_busy_is_left_for_the_next_fire — red (exit 1), restored
B7: tests/test_fleet_sleep.py::test_a_failure_on_one_app_does_not_stop_the_others_and_the_first_word_stays — red (exit 1), restored
B8: tests/test_fleet_sleep_fire.py::test_a_failed_start_is_an_error_line_and_the_fire_still_exits_0 — red (exit 1), restored
B9: tests/test_fleet_sleep_guard.py::test_the_step_is_off_and_calls_nothing_unless_set_up_for_its_own_day — red (exit 1), restored
B10: tests/test_fleet_sleep_guard.py::test_the_step_is_off_and_calls_nothing_unless_set_up_for_its_own_day — red (exit 1), restored
B11: tests/test_fleet_sleep_guard.py::test_the_step_is_off_and_calls_nothing_unless_set_up_for_its_own_day — red (exit 1), restored
B12: tests/test_fleet_sleep_guard.py::test_a_day_with_no_session_stops_the_fleet_without_a_run — red (exit 1), restored
B13: tests/test_fleet_sleep_guard.py::test_a_run_without_its_snapshot_never_stops_the_fleet — red (exit 1), restored
B14: tests/test_fleet_sleep_guard.py::test_a_graph_that_cannot_be_built_never_stops_the_fleet — red (exit 1), restored
B15: tests/test_fleet_sleep_guard.py::test_a_failed_call_is_one_fault_naming_its_word_and_the_graph_is_closed — red (exit 1), restored
B16: tests/test_fleet_sleep_guard.py::test_a_failed_call_is_one_fault_naming_its_word_and_the_graph_is_closed — red (exit 1), restored
B17: tests/test_fleet_arm.py::test_a_status_that_fails_is_one_word — red (exit 1), restored
B18: tests/test_fleet_arm.py::test_a_name_outside_the_platforms_rule_is_never_put_in_a_url — red (exit 1), restored
B19: tests/test_fleet_arm.py::test_status_reads_the_apps_running_status_as_the_jobs_identity — red (exit 1), restored
B20: tests/test_fleet_arm.py::test_status_reads_the_apps_running_status_as_the_jobs_identity — red (exit 1), restored
B21: tests/test_fleet_sleep_fire.py::test_the_fire_after_the_snapshot_stops_the_fleet_and_records_it — red (exit 1), restored
B22: tests/test_fleet_sleep_fire.py::test_the_fire_after_the_snapshot_stops_the_fleet_and_records_it — red (exit 1), restored
B23: tests/test_fleet_sleep_fire.py::test_the_role_holds_read_start_and_stop_on_the_resource_group_only — red (exit 1), restored
B24: tests/test_fleet_sleep_fire.py::test_the_role_holds_read_start_and_stop_on_the_resource_group_only — red (exit 1), restored
B25: tests/test_fleet_sleep_fire.py::test_up_keeps_the_sleep_and_the_action_deploys_it_alone — red (exit 1), restored
B26: tests/test_fleet_sleep_fire.py::test_up_keeps_the_sleep_and_the_action_deploys_it_alone — red (exit 1), restored
B27: tests/test_fleet_sleep_fire.py::test_the_image_carries_the_three_modules_and_the_graph_the_record — red (exit 1), restored
B28: tests/test_fleet_sleep_fire.py::test_the_image_carries_the_three_modules_and_the_graph_the_record — red (exit 1), restored
```

Test file stored-line counts after the required Ruff format:

```text
119  tests/test_fleet_arm.py
103  tests/test_fleet_sleep.py
188  tests/test_fleet_sleep_guard.py
172  tests/test_fleet_sleep_fire.py
108  tests/fleet_sleep_fakes.py
146  orchestration/tests/test_dispatch_fire.py
```

**Proof — `make ci`:**

Redirected directly, no pipe: `make ci > C:/Users/yury_/Downloads/project/s302-evidence/make-ci.txt 2>&1`.
Exit code **2** (stored in `s302-evidence/make-ci.exit.txt`, beside the log).
PYTHON_DOTENV_DISABLED=1, UV_NO_SYNC=1, UV_OFFLINE=1, PYTHONUTF8=1;
PYTHONPATH points to the external proof-only guard in `s302-evidence/guard`.
The source/test proof baseline is `8fe405b7fe64779758cb2bf90b6ad0988f8390b7`;
only this spec and the README row changed afterward.

| Step | Verdict | Evidence from the redirected run |
| --- | --- | --- |
| 1 Ruff | passed | No findings; Make advanced to format. |
| 2 Format | passed | `1904 files already formatted` |
| 3 mypy | passed | `Success: no issues found in 1339 source files` |
| 4 Import boundaries | passed | `Contracts: 5 kept, 0 broken.` |
| 5 Module size | passed | No hard block; new test warnings at 172 and 188 lines. |
| 6 Module headers | passed | Silent exit 0; Make advanced to law coverage. |
| 7 Law coverage | passed | Silent exit 0; Make advanced to PARAM sync. |
| 8 PARAM/settings sync | passed | Two existing portfolio-manager envelope warnings; Make advanced. |
| 9 Sprint status | passed | `docs_seen=308 SPEC=10 BUILT=1 MERGED=297 UNMAPPED=0 MISSING=0` |
| 10 Tracker size | passed | Existing design-log warning at 93 %; no block. |
| 11 Markdown links | passed | Silent exit 0; Make advanced to version check. |
| 12 Version scheme | passed | Silent exit 0; Make advanced to pytest. |
| 13 pytest | passed | 5,628 passed, 8 skipped; 100.00 % coverage. |
| 14 Dependency audit | not done | Guard stopped Python before the audit launched, exit 86; Make exit 2. |
| 15 Detect-secrets | not done in Make; passed separately | Separate hook output below. |
| 16 Untracked secrets | not done in Make; passed separately | Separate checker output below. |

Selected raw lines from the file, in execution order (warnings, test progress and
coverage rows for unchanged modules omitted):

```text
uv run ruff check . --output-format=github
uv run ruff format --check .
1904 files already formatted
uv run mypy kernel contracts agents orchestration surfaces
Success: no issues found in 1339 source files
uv run lint-imports
Contracts: 5 kept, 0 broken.
uv run python scripts/check_module_size.py kernel contracts agents orchestration surfaces tests scripts
[WARN] tests/test_fleet_sleep_fire.py: 172 lines (warn 150, hard block 200)
[WARN] tests/test_fleet_sleep_guard.py: 188 lines (warn 150, hard block 200)
uv run python scripts/check_module_header.py kernel contracts agents orchestration surfaces scripts
uv run python scripts/check_law_coverage.py
uv run python scripts/check_param_law_sync.py
[WARN] portfolio_manager.max_position_pct declared_default=0.10 envelope=(0.01, 0.05) source=FCA COLL 5.2 — UCITS investment powers and limits
[WARN] portfolio_manager.max_positions declared_default=10 envelope=(30.0, 60.0) source=Evans and Archer, forty years later
uv run python scripts/check_sprint_status.py
docs_seen=308 SPEC=10 BUILT=1 MERGED=297 UNMAPPED=0 MISSING=0
uv run python scripts/check_tracker_size.py
[WARN] docs/design-log.md: 478,341 of 512,000 bytes (93 %)
uv run python scripts/check_markdown_links.py
uv run python scripts/check_version_scheme.py
uv run pytest
orchestration\fleet_arm.py                                         82      0     18      0  100.00%
orchestration\fleet_sleep.py                                       41      0      6      0  100.00%
orchestration\fleet_sleep_guard.py                                 58      0      8      0  100.00%
TOTAL                                                           22886      0   4892      0  100.00%
Required test coverage of 100.0% reached. Total coverage: 100.00%
========= 5628 passed, 8 skipped, 2470 warnings in 531.08s (0:08:51) ==========
uv run python scripts/check_dependency_audit.py
not done: dependency audit blocked before launch (Sprint 302 forbids network)
make: *** [Makefile:60: ci] Error 86
```

Steps 15 and 16 run separately after Make stopped, each exit 0:
`uv run --no-sync pre-commit run detect-secrets --all-files` and
`uv run --no-sync python scripts/check_untracked_secrets.py`.

```text
Detect secrets...........................................................Passed
detect-secrets (untracked): no untracked files to scan
```

Harmless probes through the same Make/uv/Python execution path, before CI:

```text
uv run python C:/Users/yury_/Downloads/project/s302-evidence/probe/check_dependency_audit.py
not done: dependency audit blocked before launch (Sprint 302 forbids network)
make: *** [C:/Users/yury_/Downloads/project/s302-evidence/probe/Makefile:2: guard-audit] Error 86
```

The second probe emitted `socket.connect` as an audit event only (no connection)
and raised `OSError: Sprint 302 external Python network blocked`, Make exit 2.
The guard proves those Python paths; it is not a claim of OS-wide isolation of
arbitrary non-Python subprocesses. All invoked tools used local installed/cached inputs.

**Not met / verified failing:** `make ci` verified failing, exit 2. Dependency
audit not done; its network use is forbidden. Steps 15 and 16 not done within Make,
but both passed separately. The eight prerequisite-dependent tests were skipped.
Push, remote gates / `make gate-ran`, CodeQL comparison, merge, tag, deployment,
planner stand-in F1 and live F2 are not done; they belong to the planner's sequence.

---

## Return notes

- Appendix B was extracted to `C:/Users/yury_/Downloads/project/s302-evidence/appendix-b.patch`
  and applied with `git apply`; every blob matched on apply and after all restores.
- Actual base is `0d56e1c81f6609d4731866d27ae5f6fe596e4539`; the prototype's older base
  is context only. No path, count or command in the spec needed correction.
- Builder test line counts differ from the prototype estimates: 119, 103, 188,
  172, 108 and 146 in the order of the six-file count block above. Every file is below 200.
- Ruff format ran before the baseline commit to satisfy its hook, then again at step 6;
  the latter reported `6 files left unchanged`. Only V1 and its required imports changed
  in the existing test file; an AST comparison verified the other test bodies unchanged.
- During new-test development, corrected the fake's graph call to `add_edge`, parsed the
  deploy defaults as cron expressions, retained the dispatch line's reason and marked
  the synthetic run already briefed. All 71 focused cases then passed; no existing test failed.
- The audit guard, probes, mutation runner and all logs are outside the repository in
  `s302-evidence`. No `uv lock`, `uv sync`, Azure command, deploy script, push or remote
  API call ran. No extra `noqa`, design-log entry, contracts edit or tracker edit was made.
- Carry forward the network-dependent audit and the planner's remote, stand-in and live
  proof sequence. The full CI result remains failing until the audit is actually run.

---

## Closeout of the planner's prototype — measured 2026-12-05

Prototype `../proto-s302`, local branch `proto-s302` (never pushed), from `main` `4b59de9b`; final
commit `4a88232a`. Kit OneDrive `wq131a-2026-12-05/`.

- **Red**, the five test files of step 2 on the unchanged code (`main` `4b59de9b` in `../ta-s302`,
  the planner's test files copied in, then removed): **5 errors during collection**, each a
  `ModuleNotFoundError` for a module this sprint adds (kit `red_on_unchanged.txt`).
- **Green**, the same command on `4a88232a`: **71 passed** (kit `green_on_prototype.txt`).
- **`make ci`** on `4a88232a`'s tree (redirected to kit `proto_make_ci.txt`): **exit 0, all 16
  steps; 5,628 passed, 8 skipped, 100.00 %**; dependency audit clean but the one accepted advisory;
  detect-secrets and the untracked scan passed.
- **Breaks: 28 of 28 red** on `4a88232a`, each on its named test, the tree clean after (kit
  `s302_breaks_on_prototype.txt`).
- **The stand-in run** (kit `standin_s302.ps1`, every `az` call recorded, no network, no secret;
  output `standin_s302_on_prototype.txt`): on nothing, `Enable-FleetSleep` assigns the job's
  identity, sends a role definition with exactly the three actions and the group as its one
  assignable scope, reads it back, assigns it on `trading-agents` and sets `FLEET_SLEEP_SCOPE` and
  `FLEET_SLEEP_APPS` (`master` then the 15 keys of `$AGENTS`); run again, it creates nothing; on a
  role that holds a fourth action, both role checks read `[XX]`, no assignment is made and it
  returns `False`; the env guard passes with both names live; `Up` ends with the dispatcher job,
  the status job, the sensor, then the sleep.
- **Dry run** in `../ta-s302` (`main` `4b59de9b`): Appendix B's block, cut from this file as it
  is committed (blank context lines without their space, as the whitespace hook leaves them; one
  hunk header's pragma completed, which `git apply` ignores), `git apply` exit 0; **0 of 16** blobs
  differ (kit `appendix_b_from_spec.patch`); with the planner's test files in place **71 passed**; the tree clean after
  (kit `dry_run_302.txt`).
- **Found on the way, and part of the change:**
  - `Enable-FleetSleep` first read `(Get-SleepRoleActions $scope).Count` on an empty answer, which
    throws under strict mode; it is `@(...)` now. The stand-in run caught it.
  - The first draft put the two env names inside the env guard's existing line, which an existing
    sensor test reads literally; they are appended on the next line, and no existing deploy test
    changed.
  - `uv lock --offline` re-resolved the lock and downgraded packages; the version line is changed
    by hand, and `uv lock --check --offline` exits 0 on it.
  - The vocabulary test (V1) compares the declared properties with a record's exactly, so its
    fire now carries a fleet result.
- **Measured live, the planner's:** the stop, start and 409 probe (two throwaway apps in a
  throwaway environment, created and deleted 2026-12-05 01:16 to 01:40 UTC, 0 left), the four
  nights of run timings on the live graph, and the bill by meter.

---

## Appendix B — the change, measured on the planner's prototype

16 files. Apply the block below with `git apply`; then `git hash-object` on each file must print:

```text
c75a19108d9f12b7f7f9839fb76b6506d7a6ed6a  .claude/skills/check-fleet/SKILL.md
aace517d1d3d820620330787a744b9e603d15ed8  docs/deployment.md
5e2ecef0abfe9c5a0ad431f859027e12e57910b0  docs/laws/INDEX.md
6abad822bf628479546451ae1d72bf4c11e4d02d  docs/laws/ledger.md
a31b98b6b92d4a9afdb9e42bc1f751f4f84cfa72  infra/deploy-agents.ps1
773056b274f563fa805f47a375d17d04a81d8707  orchestration/Dockerfile
61f8277cc8d4f8ef64feae0c926322ec91ba1aa4  orchestration/dispatch_fire.py
1af10733a2fae3eeb2b186ca7b4645f70ac3a263  orchestration/fleet_arm.py
4c3a65be2fcd1e7c775512538c1b9d1a74d02045  orchestration/fleet_sleep.py
b61f11bd56a6375e7a8e6d3d8043ba8f439f33b1  orchestration/fleet_sleep_guard.py
9db0aacc5f6eeea2825f0fc36d29d3ef84b4ca87  orchestration/laws/dispatcher/laws.md
72ccf22731966e572518bbc78f378f663172b30a  orchestration/laws/dispatcher/test-plan.md
43c8eb61da6f831e244b100b30d89629e3976f19  orchestration/packs/trading_graph_vocabulary.json
50e209c101d44ddd3776feed93a6077eef40f3b7  pyproject.toml
db09ffdd36e8df368f870f55751dea4647b73407  scripts/dispatch_scheduled_run.py
548c39ba384baa820da67f04aa7ad120c7d1f6d2  uv.lock
```

The block (`git diff` from `main` `4b59de9b` to the prototype's `4a88232a`, these 16 files only; four backticks fence it, because the docs hold code blocks):

````diff
diff --git a/.claude/skills/check-fleet/SKILL.md b/.claude/skills/check-fleet/SKILL.md
index e3162aaf..c75a1910 100644
--- a/.claude/skills/check-fleet/SKILL.md
+++ b/.claude/skills/check-fleet/SKILL.md
@@ -37,6 +37,13 @@ healthy-idle from broken.

 3. **Scale windows:** replicas must be 0 outside the wake window and 1 inside: weekdays, 22:30–23:30 UTC, the master from 22:00 (DL-294 amendment 1). Outside the
    window, `az containerapp replica list` returning empty is **healthy**, not down.
+   Since S302 (DL-338) the dispatcher's fires **stop** every app once the night's run has its
+   `Snapshot` (usually the 22:50 fire) and **start** them again from the 23:30 fire: an app whose
+   `properties.runningStatus` is `Stopped` between those fires is the fleet's sleep, and each fire's
+   `DispatchFire` says what it did (`fleet_action`, `fleet_changed`, `fleet_failed`). An app still
+   `Stopped` after the 23:50 fire, or a `fleet_sleep` `Fault`, **is** a finding: a stopped app
+   ignores its wake window and would sleep through the next run (DL-219). A start outside the window
+   gives each app one replica for about six minutes before it scales in; that is expected.

 4. **Activation registry (graph):** `AgentInstance` + `CapabilityGrant` nodes exist per agent
    type; recent `Escalation` nodes mean a credential failed its live activation test (DL-36).
diff --git a/docs/deployment.md b/docs/deployment.md
index f99a0681..aace517d 100644
--- a/docs/deployment.md
+++ b/docs/deployment.md
@@ -268,9 +268,19 @@ foreach ($id in (az containerapp list -g trading-agents --query "[].id" -o tsv))
 }
 ```

-To bring the pods down after a run **but keep the schedule**, do step 2 only, then start the apps
-again **after** the window closes (23:30 UTC). A stopped app ignores its wake window, so it sleeps
-through the next run until it is started. Starting it inside an open window wakes it straight back up.
+To bring the pods down after a run **but keep the schedule**, do nothing: since S302 the
+dispatcher does it every weekday night ([DL-338](design-log.md)). The first fire after the run's
+`Snapshot`, from 22:00 to before 23:30 UTC, stops every app the job lists (the master last), and the
+fires from 23:30 start them again (the master first), because a stopped app ignores its wake window
+and would sleep through the next run. A start outside the window gives each app one replica for about
+six minutes; starting one inside an open window wakes it straight back up. The job does this as its
+own identity, which holds the custom role `trading-agents-fleet-sleep` (read, start and stop of
+container apps) on the resource group; `deploy-agents.ps1 fleet-sleep` sets it up, and every full
+`up` keeps it. To turn it off until the next full `up`, remove `FLEET_SLEEP_APPS` from
+`dispatcher-cron` (`az containerapp job update ... --remove-env-vars FLEET_SLEEP_APPS`): a fire
+without it calls nothing; `up` sets it again. 🪤 **A pause
+still needs step 1 first:** while the dispatcher is on its schedule, its next fire starts every
+stopped app again.

 To resume, start every app, then put the dispatcher back on its schedule:

diff --git a/docs/laws/INDEX.md b/docs/laws/INDEX.md
index 8997cd18..5e2ecef0 100644
--- a/docs/laws/INDEX.md
+++ b/docs/laws/INDEX.md
@@ -52,7 +52,7 @@ Each agent's law files live at `agents/<name>/laws/`:
 | curator | ✅ LOCKED v1.1 (S205) | 23 / 47 | S205 rewrites and proves `CUR-TYP-01`; counters are clauses proven / clauses declared |
 | researcher | ✅ LOCKED v1.2 (DL-203) | 20 / 43 | DL-203 reconciles `PARAM` only; S205 rewrites and proves `RES-TYP-01`; counters are clauses proven / clauses declared |
 | master | ✅ LOCKED v1.12 (S277, DL-289) | 33 / 58 | S277 (DL-289 amendment 4) re-proves every-candidate probing, later proven fallback/key handover, refusal and unanswered pass-over, and recorded llm_fallbacks; no clause added. S276 (DL-289 amendment 1) adds and proves MST-OUT-05, MST-NEV-08 and MST-FAIL-08; amended MST-OUT-04, MST-NEV-07 and MST-OBS-04 re-proven for ordered candidate choice, key containment and recorded passed-over outcomes. Before that S272 (DL-297) adds and proves MST-TRG-03, MST-ORD-04 and MST-OBS-05 and proves amended MST-OUT-03; DRIFT-113 corrected, recovery at boot not built; before that S262 (DL-282) amends and re-proves `MST-OUT-04` for selected-vendor readiness and adds and proves `MST-NEV-07` for validated probe/key selection; DRIFT-105 corrected; before that S251 adds and proves `MST-FAIL-07` (the start-up refusal of an unhonourable remediation mode; remediation outside the constitution until DL-36 C/D; DRIFT-059); S244 amends and proves `MST-TRG-01`/`MST-ORD-02`, re-proves `MST-STA-02`/`MST-IDM-01`, and adds and proves `MST-IDM-03` (boot-id replay), `MST-ORD-03` (concurrent EHLO) and `MST-FAIL-06` (loud budget exhaustion), DRIFT-091; S232 adds and proves `MST-DEP-05` (substrate-only imports) and corrects `MST-NEV-01`/`MST-SEC-03`/`MST-DEP-03` to name the pack data actually consulted; DL-203 reconciles `PARAM` only; S217 adds and proves `MST-OUT-04` whole-fleet readiness and `MST-FAIL-05` classification; S205 rewrites and proves `MST-TYP-01`; S188 adds and proves credential-test handover guards; RSA/Key Vault clauses deferred S74; S204 gives every clause a row and makes rowless clauses a hard gate |
-| dispatcher | ✅ LOCKED v1.13 (S301, DL-337) | 62 / 65 | S301 (DL-337) adds and proves DSP-TRG-07 (status fires are the job `status-cron`, every five minutes all day, at most 240 s), DSP-SEC-04 (the job holds the graph and the bot only) and DSP-DEP-02 (every deploy path keeps it). S300 (DL-336) adds and proves the status reader's eight clauses (DSP-IDN-06, DSP-IN-06, DSP-TRG-06, DSP-OUT-11, DSP-NEV-05, DSP-IDM-05, DSP-FAIL-06, DSP-OBS-06: the operator's `/status` answered once, to the operator's chat only, with the newest scheduled run's brief) and amends the purpose line, DSP-IDN-03, DSP-SEC-02, DSP-DEP-01 and CAP. S298 (DL-334) adds and proves DSP-OBS-05 (every fire leaves one `DispatchFire` record of what it did, after its dispatch and before the sensor) and DSP-FAIL-05 (a record that cannot be written is one Fault and one line, never a change to the fire), and amends the purpose line, DSP-IDN-03's scope and CAP. S297 (DL-333) amends and re-proves DSP-FAIL-01 (a refused send's fault names Telegram's own reason as one word, and no later step replaces the first failure's word) and DSP-OUT-05 (the held-run notice promises no answer cadence); no clause added; count unchanged. S296 (DL-332) adds and proves DSP-TRG-05 (a held fire stays on the operator's bot until 30 s before the next tick and acts on a press at once) and DSP-PERF-02 (a press acknowledged within seconds), and amends DSP-STA-02, DSP-OBS-04 and CAP (`wait_answer`). S287 (DL-311) adds and proves DSP-OUT-10 (the brief's book lines: the held names past their declared target and the forecast's odds, from the active Positions and the session's held claims read by key), amends DSP-DEP-01 and CAP for the Position and BarrierForecast reads, and moves DSP-OUT-09 back under Outputs. S285 (DL-309) adds and proves DSP-NEV-04 (a placed run is never held again) and DSP-OBS-04 (each fire's line says what it did), amends DSP-TRG-01 and DSP-PERF-01 (the last placing fire is the 23:10 tick) and DSP-IDM-02, and proves DSP-TYP-01 with the fourth action, `already-placed`. S278 (DL-301 amendment 7) amends and re-proves DSP-IN-05 for named platform failures, unknown warnings except the five measured deploy/wake by-products, and the platform's own safe why; A31-A37 also re-prove DSP-IDM-04 and DSP-OUT-07. No clause added; count unchanged. S277 (DL-289 amendment 4) re-proves DSP-OUT-09 with activation parts before the runs switch lines; no clause added. S276 (DL-289 amendment 1) adds and proves DSP-OUT-09 for the brief LLM line; DSP-DEP-01 and CAP include recent AgentInstance reads, dependency envelope still gray. Before that S275 (DL-301 amendments 1 and 2) adds and proves the ten sensor clauses; A1–A30 pass and all 35 specified breaks turn a builder test red, then restore. S251 names the daily brief in the purpose line and `DSP-IDN-03` (DRIFT-077); Component book under `orchestration/laws/dispatcher/`; scheduled placement, the human-hold loop and the daily brief (S234, DL-230/DL-231); `orchestration.dispatcher.Dispatcher` named out of scope by DL-221; closes DRIFT-068 and DRIFT-069 |
+| dispatcher | ✅ LOCKED v1.14 (S302, DL-338) | 69 / 72 | S302 (DL-338) adds and proves DSP-IDN-07, DSP-TRG-08, DSP-NEV-06, DSP-FAIL-07, DSP-SEC-05, DSP-DEP-03 and DSP-OBS-07 (the fleet's apps are stopped once the night's run has its Snapshot and started again after the window, as the job's identity holding read, start and stop on the resource group only; a failure is one Fault and never changes the fire), and amends the purpose line, DSP-IDN-03, DSP-SEC-03, DSP-DEP-01, DSP-OBS-05 and CAP. S301 (DL-337) adds and proves DSP-TRG-07 (status fires are the job `status-cron`, every five minutes all day, at most 240 s), DSP-SEC-04 (the job holds the graph and the bot only) and DSP-DEP-02 (every deploy path keeps it). S300 (DL-336) adds and proves the status reader's eight clauses (DSP-IDN-06, DSP-IN-06, DSP-TRG-06, DSP-OUT-11, DSP-NEV-05, DSP-IDM-05, DSP-FAIL-06, DSP-OBS-06: the operator's `/status` answered once, to the operator's chat only, with the newest scheduled run's brief) and amends the purpose line, DSP-IDN-03, DSP-SEC-02, DSP-DEP-01 and CAP. S298 (DL-334) adds and proves DSP-OBS-05 (every fire leaves one `DispatchFire` record of what it did, after its dispatch and before the sensor) and DSP-FAIL-05 (a record that cannot be written is one Fault and one line, never a change to the fire), and amends the purpose line, DSP-IDN-03's scope and CAP. S297 (DL-333) amends and re-proves DSP-FAIL-01 (a refused send's fault names Telegram's own reason as one word, and no later step replaces the first failure's word) and DSP-OUT-05 (the held-run notice promises no answer cadence); no clause added; count unchanged. S296 (DL-332) adds and proves DSP-TRG-05 (a held fire stays on the operator's bot until 30 s before the next tick and acts on a press at once) and DSP-PERF-02 (a press acknowledged within seconds), and amends DSP-STA-02, DSP-OBS-04 and CAP (`wait_answer`). S287 (DL-311) adds and proves DSP-OUT-10 (the brief's book lines: the held names past their declared target and the forecast's odds, from the active Positions and the session's held claims read by key), amends DSP-DEP-01 and CAP for the Position and BarrierForecast reads, and moves DSP-OUT-09 back under Outputs. S285 (DL-309) adds and proves DSP-NEV-04 (a placed run is never held again) and DSP-OBS-04 (each fire's line says what it did), amends DSP-TRG-01 and DSP-PERF-01 (the last placing fire is the 23:10 tick) and DSP-IDM-02, and proves DSP-TYP-01 with the fourth action, `already-placed`. S278 (DL-301 amendment 7) amends and re-proves DSP-IN-05 for named platform failures, unknown warnings except the five measured deploy/wake by-products, and the platform's own safe why; A31-A37 also re-prove DSP-IDM-04 and DSP-OUT-07. No clause added; count unchanged. S277 (DL-289 amendment 4) re-proves DSP-OUT-09 with activation parts before the runs switch lines; no clause added. S276 (DL-289 amendment 1) adds and proves DSP-OUT-09 for the brief LLM line; DSP-DEP-01 and CAP include recent AgentInstance reads, dependency envelope still gray. Before that S275 (DL-301 amendments 1 and 2) adds and proves the ten sensor clauses; A1–A30 pass and all 35 specified breaks turn a builder test red, then restore. S251 names the daily brief in the purpose line and `DSP-IDN-03` (DRIFT-077); Component book under `orchestration/laws/dispatcher/`; scheduled placement, the human-hold loop and the daily brief (S234, DL-230/DL-231); `orchestration.dispatcher.Dispatcher` named out of scope by DL-221; closes DRIFT-068 and DRIFT-069 |
 | surfaces | ✅ LOCKED v1.10 (S298, S287, S274, S270, S267, S263, S262, S251, S236, S229, S228) | 33 / 40 | S298 (DL-334) adds and proves `SRF-OUT-10` (the fleet panel's cron stage reads the run's dispatcher fires: how many, the one that placed it in the operator's time, how many failed); before that S287 (DL-311) adds and proves `SRF-OUT-09` (the selected run's book panel: the brief's book lines and a row per held name, the likeliest to reach its stop first leading) and aligns the test-plan's status line; before that S274 (DL-300) reconciles `PARAM` only: `master_window_start_utc` is 22:00, the master's live wake (DL-294 amendment 1); no clause changes; before that S270 (DL-295) reconciles `PARAM` only: `window_end_utc` is 23:30 and the new `window_days_utc` is 1-5, the operator's wake window (DL-294); no clause changes; before that S267 (DL-288) adds and proves `SRF-DEP-04`: complete-tag evidence from every attempt of a successful image-build run, latest first and earlier attempts newest first, with main-history and unreadable-evidence guards; DRIFT-111 corrected; before that S263 (DL-284) amends and re-proves `SRF-DEP-03` for model-family disconnection and its start-up reason; before that S262 (DL-282) adds and proves `SRF-DEP-03`: dashboard chat binds only through its selected provider and disconnects for absent keys, unknown providers and either vendor configuration error; DRIFT-105 corrected; before that S251 narrows `SRF-OUT-03` (quick asks write no audit fact; DRIFT-078); Component book under `surfaces/laws/`; dashboard, CLI, MCP, chat and operator-intent write boundaries; S236 adds and proves `SRF-OUT-08` (the unattended scorecard) and the `scorecard` tool, and files DRIFT-078; selected-run scoping cites corrected DRIFT-022 |

 See [ledger.md](ledger.md) for the canonical version of this table.
diff --git a/docs/laws/ledger.md b/docs/laws/ledger.md
index 00a08032..6abad822 100644
--- a/docs/laws/ledger.md
+++ b/docs/laws/ledger.md
@@ -49,7 +49,7 @@ and torn down to zero. Historical Neo4j rows remain valid evidence for the pre-S
 | operator | ✅ v1.10 (LOCKED) | 20 / 51 | 🟨 partial — **20 of 51 clauses proven** after S269 (DL-292) rewords and re-proves `OPR-FAIL-02`: only text, a number or a boolean is a value; `null`, lists and objects are omitted from required and optional parameters, so missing required values are refused with the existing sentence and audit, while scalar text and blank-text behavior are unchanged; DRIFT-112 corrected; no clause added; before that S268 (DL-290) rewords and re-proves `OPR-FAIL-02`: an intent of no known family, or lacking a parameter its family requires under any accepted name, is refused before its audit, which reads `refused`, and no `Intent` is written; the prompt states each family's parameter names; DRIFT-109 corrected; no clause added; before that S265 (DL-286) rewords and re-proves `OPR-FAIL-01`: failed requests are audited on both capabilities, one operator fault and one plain reason, no grammar or error text in graph; malformed JSON is a fault-free refusal; DRIFT-107/108 corrected; no clause added; before that S264 (DL-285) re-proves `OPR-STA-03` for vendor stop reasons and billed counts on both reply paths and adds/proves `OPR-FAIL-04` for audited, fault-free cut-offs with one sentence and explicit grammar preserved; DRIFT-106 corrected; before that S263 (DL-284) amends and re-proves `OPR-DEP-01` for provider effort resolution and pre-call model-family refusal; PARAM effort and CAP reconciled; before that S262 (DL-282) amends and re-proves `OPR-DEP-01` for the selected vendor, model resolution and no fallback; PARAM reconciled; before that S256 (DL-272) rewrites and proves `OPR-IDM-02`: duplicate commands share audit/intent while every model call has its own row; DRIFT-104 corrected; S222 proves `OPR-SEC-01` key containment and `OPR-DEP-01` Anthropic-only dependency; S205 rewrites and proves `OPR-TYP-01`; 31 have a gray row |
 | supervisor | ✅ v1.3 (LOCKED) | 23 / 48 | 🟨 partial — **23 of 48 clauses proven** after S251 (DL-260) declares the divergence-family exception in `SUP-IDN-02` (DRIFT-094) and proves `SUP-OBS-02` on its real sources (live `Fault` incidents, unresolved critical Flags; DRIFT-076); v1.2 (DL-225) was never reflected here and is now; after S205 rewrites and proves `SUP-TYP-01`; S179 proves append-only `FaultResolution` retirement (`SUP-OBS-03`); 26 have a gray row |
 | master | ✅ v1.12 (LOCKED) | 33 / 58 | S277 (DL-289 amendment 4) re-proves every-candidate probing, later proven fallback/key handover, refusal and unanswered pass-over, and recorded llm_fallbacks; no clause added. S276 (DL-289 amendment 1) adds and proves MST-OUT-05, MST-NEV-08 and MST-FAIL-08; amended MST-OUT-04, MST-NEV-07 and MST-OBS-04 re-proven for ordered candidate choice, key containment and recorded passed-over outcomes. 🟨 partial — **33 of 58 clauses proven** after S272 (DL-297) adds and proves MST-TRG-03, MST-ORD-04 and MST-OBS-05 and proves amended MST-OUT-03; DRIFT-113 corrected, recovery at boot not built; before that S262 (DL-282) amends and re-proves `MST-OUT-04` for selected-vendor readiness and adds and proves `MST-NEV-07` for validated probe/key selection; DRIFT-105 corrected; before that S251 (DL-260) adds and proves `MST-FAIL-07`: master refuses to start in a remediation mode it cannot honour; attempting remediation is stated outside the constitution until DL-36 Pieces C/D (DRIFT-059); after S244 amends and proves `MST-TRG-01` (`POST /ehlo`, the agent's bounded resend with one boot id) and `MST-ORD-02` (master may be asleep or busy), re-proves `MST-STA-02`/`MST-IDM-01` on their amended text, and adds and proves `MST-IDM-03` (a repeated boot id replays), `MST-ORD-03` (concurrent EHLO service) and `MST-FAIL-06` (a spent budget exits loud); S232 adds and proves `MST-DEP-05` (substrate-only imports) and corrects `MST-NEV-01`/`MST-SEC-03`/`MST-DEP-03` to name the pack data actually consulted; S217 adds and proves `MST-OUT-04` whole-fleet readiness and `MST-FAIL-05` classification; S205 rewrites and proves `MST-TYP-01`; S188 adds and proves credential-test handover guards; S204 gives every clause a row and promotes missing rows to a hard gate · RSA signing + Key Vault + integration clauses deferred (S73/S74) |
-| dispatcher | ✅ v1.13 (LOCKED) | 62 / 65 | S301 (DL-337) adds and proves DSP-TRG-07 (status fires are the job `status-cron`, every five minutes all day, at most 240 s), DSP-SEC-04 (the job holds the graph and the bot only) and DSP-DEP-02 (every deploy path keeps it). S300 (DL-336) adds and proves the status reader's eight clauses, DSP-IDN-06, DSP-IN-06, DSP-TRG-06, DSP-OUT-11, DSP-NEV-05, DSP-IDM-05, DSP-FAIL-06 and DSP-OBS-06 (the operator's `/status` answered once, to the operator's chat only, with the newest scheduled run's brief as it reads now), and amends the purpose line, DSP-IDN-03, DSP-SEC-02, DSP-DEP-01 and CAP. S298 (DL-334) adds and proves DSP-OBS-05 (every fire leaves one `DispatchFire` record of what it did, after its dispatch and before the sensor) and DSP-FAIL-05 (a record that cannot be written is one Fault and one line, never a change to the fire), and amends the purpose line, DSP-IDN-03's scope and CAP. S297 (DL-333) amends and re-proves DSP-FAIL-01 (a refused send's fault names Telegram's own reason as one word, and no later step replaces the first failure's word) and DSP-OUT-05 (the held-run notice promises no answer cadence); no clause added; count unchanged. S296 (DL-332) adds and proves DSP-TRG-05 (a held fire stays on the operator's bot until 30 s before the next tick and acts on a press at once) and DSP-PERF-02 (a press acknowledged within seconds), and amends DSP-STA-02, DSP-OBS-04 and CAP (`wait_answer`). S287 (DL-311) adds and proves DSP-OUT-10 (the brief's book lines: the held names past their declared target and the forecast's odds, from the active Positions and the session's held claims read by key), amends DSP-DEP-01 and CAP for the Position and BarrierForecast reads, and moves DSP-OUT-09 back under Outputs. S285 (DL-309) adds and proves DSP-NEV-04 (a placed run is never held again) and DSP-OBS-04 (each fire's line says what it did), amends DSP-TRG-01 and DSP-PERF-01 (the last placing fire is the 23:10 tick) and DSP-IDM-02, and proves DSP-TYP-01 with the fourth action, `already-placed`. S278 (DL-301 amendment 7) amends and re-proves DSP-IN-05 for named platform failures, unknown warnings except the five measured deploy/wake by-products, and the platform's own safe why; A31-A37 also re-prove DSP-IDM-04 and DSP-OUT-07. No clause added; count unchanged. S277 (DL-289 amendment 4) re-proves DSP-OUT-09 with activation parts before the runs switch lines; no clause added. S276 (DL-289 amendment 1) adds and proves DSP-OUT-09 for the brief LLM line; DSP-DEP-01 and CAP include recent AgentInstance reads, dependency envelope still gray. S275 (DL-301 amendments 1 and 2) adds and proves the ten sensor clauses; A1–A30 pass and all 35 specified breaks turn a builder test red, then restore. 🟨 partial — **51 of 54 clauses proven**; S251 names the daily brief in the purpose line and `DSP-IDN-03`'s scope (DRIFT-077), count unchanged; after S234 adds and proves the daily brief (`DSP-IDN-04`, `DSP-TRG-03`, `DSP-OUT-06`, `DSP-IDM-03`, `DSP-SEC-02`, `DSP-FAIL-03`) and proves `DSP-SEC-01` across every port operation; `DSP-DEP-01` amended and still gray (partial: `CAP` conformance). S229 covered scheduled run placement, readiness holds, degraded placement, human answers and notices; names `orchestration.dispatcher.Dispatcher` out of scope by DL-221; closes DRIFT-068 and DRIFT-069. |
+| dispatcher | ✅ v1.14 (LOCKED) | 69 / 72 | S302 (DL-338) adds and proves DSP-IDN-07, DSP-TRG-08, DSP-NEV-06, DSP-FAIL-07, DSP-SEC-05, DSP-DEP-03 and DSP-OBS-07 (the fleet's apps are stopped once the night's run has its Snapshot and started again after the window, as the job's identity holding read, start and stop on the resource group only; a failure is one Fault and never changes the fire), and amends the purpose line, DSP-IDN-03, DSP-SEC-03, DSP-DEP-01, DSP-OBS-05 and CAP. S301 (DL-337) adds and proves DSP-TRG-07 (status fires are the job `status-cron`, every five minutes all day, at most 240 s), DSP-SEC-04 (the job holds the graph and the bot only) and DSP-DEP-02 (every deploy path keeps it). S300 (DL-336) adds and proves the status reader's eight clauses, DSP-IDN-06, DSP-IN-06, DSP-TRG-06, DSP-OUT-11, DSP-NEV-05, DSP-IDM-05, DSP-FAIL-06 and DSP-OBS-06 (the operator's `/status` answered once, to the operator's chat only, with the newest scheduled run's brief as it reads now), and amends the purpose line, DSP-IDN-03, DSP-SEC-02, DSP-DEP-01 and CAP. S298 (DL-334) adds and proves DSP-OBS-05 (every fire leaves one `DispatchFire` record of what it did, after its dispatch and before the sensor) and DSP-FAIL-05 (a record that cannot be written is one Fault and one line, never a change to the fire), and amends the purpose line, DSP-IDN-03's scope and CAP. S297 (DL-333) amends and re-proves DSP-FAIL-01 (a refused send's fault names Telegram's own reason as one word, and no later step replaces the first failure's word) and DSP-OUT-05 (the held-run notice promises no answer cadence); no clause added; count unchanged. S296 (DL-332) adds and proves DSP-TRG-05 (a held fire stays on the operator's bot until 30 s before the next tick and acts on a press at once) and DSP-PERF-02 (a press acknowledged within seconds), and amends DSP-STA-02, DSP-OBS-04 and CAP (`wait_answer`). S287 (DL-311) adds and proves DSP-OUT-10 (the brief's book lines: the held names past their declared target and the forecast's odds, from the active Positions and the session's held claims read by key), amends DSP-DEP-01 and CAP for the Position and BarrierForecast reads, and moves DSP-OUT-09 back under Outputs. S285 (DL-309) adds and proves DSP-NEV-04 (a placed run is never held again) and DSP-OBS-04 (each fire's line says what it did), amends DSP-TRG-01 and DSP-PERF-01 (the last placing fire is the 23:10 tick) and DSP-IDM-02, and proves DSP-TYP-01 with the fourth action, `already-placed`. S278 (DL-301 amendment 7) amends and re-proves DSP-IN-05 for named platform failures, unknown warnings except the five measured deploy/wake by-products, and the platform's own safe why; A31-A37 also re-prove DSP-IDM-04 and DSP-OUT-07. No clause added; count unchanged. S277 (DL-289 amendment 4) re-proves DSP-OUT-09 with activation parts before the runs switch lines; no clause added. S276 (DL-289 amendment 1) adds and proves DSP-OUT-09 for the brief LLM line; DSP-DEP-01 and CAP include recent AgentInstance reads, dependency envelope still gray. S275 (DL-301 amendments 1 and 2) adds and proves the ten sensor clauses; A1–A30 pass and all 35 specified breaks turn a builder test red, then restore. 🟨 partial — **51 of 54 clauses proven**; S251 names the daily brief in the purpose line and `DSP-IDN-03`'s scope (DRIFT-077), count unchanged; after S234 adds and proves the daily brief (`DSP-IDN-04`, `DSP-TRG-03`, `DSP-OUT-06`, `DSP-IDM-03`, `DSP-SEC-02`, `DSP-FAIL-03`) and proves `DSP-SEC-01` across every port operation; `DSP-DEP-01` amended and still gray (partial: `CAP` conformance). S229 covered scheduled run placement, readiness holds, degraded placement, human answers and notices; names `orchestration.dispatcher.Dispatcher` out of scope by DL-221; closes DRIFT-068 and DRIFT-069. |
 | surfaces | ✅ v1.10 (LOCKED) | 33 / 40 | 🟨 partial — **33 of 40 clauses proven**; S298 (DL-334) adds and proves `SRF-OUT-10` (the fleet panel's cron stage reads the run's dispatcher fires: how many, the one that placed it in the operator's time, how many failed); before that S287 (DL-311) adds and proves `SRF-OUT-09` (the selected run's book panel: the brief's book lines and a row per held name, the likeliest to reach its stop first leading) and aligns the test-plan's status line; before that S274 (DL-300) reconciles `PARAM` only: `master_window_start_utc` is 22:00, the master's live wake (DL-294 amendment 1); no clause changes; before that S270 (DL-295) reconciles `PARAM` only: `window_end_utc` is 23:30 and the new `window_days_utc` is 1-5, the operator's wake window (DL-294); no clause changes; before that S267 (DL-288) adds and proves `SRF-DEP-04`: complete-tag evidence from every attempt of a successful image-build run, latest first and earlier attempts newest first, with main-history and unreadable-evidence guards; DRIFT-111 corrected; before that S263 (DL-284) amends and re-proves `SRF-DEP-03` for model-family disconnection and its start-up reason; before that S262 (DL-282) adds and proves `SRF-DEP-03`: dashboard chat binds only through its selected provider and disconnects for absent keys, unknown providers and either vendor configuration error; DRIFT-105 corrected; before that S251 narrows `SRF-OUT-03` to model-composed answers and names the quick asks as graph reads that write no audit fact (DRIFT-078), count unchanged; after S236 adds and proves `SRF-OUT-08` (the unattended vital and the `scorecard` answer: G1, G3 and two clocks from the acceptance gate's verdict and the records human actions leave) and lists `scorecard` in `SRF-TRG-02`; DRIFT-078 is filed for `SRF-OUT-03`'s silence on the quick asks. S228 added and proved `SRF-OUT-07` (28 of 35); S229 authored the book (27 of 34). Covers dashboard, CLI, MCP, chat and operator-intent write boundaries; selected-run scoping cites DRIFT-022 as already corrected. |

 *2026-09-23 — [DL-203](../design-log.md) (work-queue item 33) amended nine of these laws in
diff --git a/infra/deploy-agents.ps1 b/infra/deploy-agents.ps1
index 2f87e934..a31b98b6 100644
--- a/infra/deploy-agents.ps1
+++ b/infra/deploy-agents.ps1
@@ -5,6 +5,7 @@
 #   pwsh infra/deploy-agents.ps1 down         # delete apps + both jobs
 #   pwsh infra/deploy-agents.ps1 status-job -Tag s301 # the /status job alone (DL-337)
 #   pwsh infra/deploy-agents.ps1 sensor       # the job's identity + workspace read (DL-301)
+#   pwsh infra/deploy-agents.ps1 fleet-sleep  # the job stops and starts the apps (DL-338)
 #
 # Operator tunables and the dispatcher cron come from the pack
 # (orchestration/packs/trading_tunables.json), never from live cluster state: a
@@ -16,7 +17,7 @@
 # POSTGRES_DSN is the schema/admin DSN; fleet roles use per-target DSNs.

 param(
-  [ValidateSet('preflight', 'up', 'postgres-flip', 'servicebus-flip', 'sensor', 'llm-candidates', 'vocabulary', 'status-job', 'down')]
+  [ValidateSet('preflight', 'up', 'postgres-flip', 'servicebus-flip', 'sensor', 'fleet-sleep', 'llm-candidates', 'vocabulary', 'status-job', 'down')]
   [string]$Action = 'preflight',
   [string]$Tag = 'latest',
   # DL-294 amendment 1: one readiness check, at the wake, before the 22:30 UTC dispatch.
@@ -56,6 +57,16 @@ $SERVICEBUS_BUNDLE_SECRET = "servicebus-connection-strings" # pragma: allowlist secret
 $LOG_WORKSPACE = "trading-agents-logs"
 $SENSOR_ROLE = "Log Analytics Reader"
 $SENSOR_ENV = "LOG_ANALYTICS_WORKSPACE_ID"
+# DL-338: the dispatcher job stops the apps once the night's run is done and starts
+# them after the window. Its identity holds this one custom role on this group.
+$SLEEP_ROLE = "trading-agents-fleet-sleep"
+$SLEEP_ACTIONS = @(
+  "Microsoft.App/containerApps/read",
+  "Microsoft.App/containerApps/start/action",
+  "Microsoft.App/containerApps/stop/action"
+)
+$SLEEP_SCOPE_ENV = "FLEET_SLEEP_SCOPE"
+$SLEEP_APPS_ENV = "FLEET_SLEEP_APPS"
 # Container App name → GHCR image suffix (app names can't contain underscores).
 $AGENTS = [ordered]@{
   scanner = "scanner"; analyst = "analyst"; "portfolio-manager" = "portfolio_manager"
@@ -530,6 +541,7 @@ function Assert-FleetEnvPreserved {
     $ok = (Assert-EnvPreserved $name (Get-LiveEnvNames $name) $planned) -and $ok
   }
   $dispatcherPlanned = @("POSTGRES_DSN", "TELEGRAM_BOT_TOKEN", "TELEGRAM_CHAT_ID", $SENSOR_ENV) +
+  @($SLEEP_SCOPE_ENV, $SLEEP_APPS_ENV) +
   @((Get-ServiceBusConfig "dispatcher").envVars | ForEach-Object { ($_ -split "=", 2)[0] })
   $ok = (Assert-EnvPreserved $DISPATCHER_JOB (Get-LiveJobEnvNames $DISPATCHER_JOB) $dispatcherPlanned) -and $ok
   $statusPlanned = @("POSTGRES_DSN", "TELEGRAM_BOT_TOKEN", "TELEGRAM_CHAT_ID")
@@ -973,6 +985,8 @@ function Up {
   Deploy-StatusJob $ghcr (Get-GraphConfig "dispatcher") | Out-Null
   # A full `up` keeps the sensor's identity, role and workspace id (DL-301).
   Enable-ContainerSensor | Out-Null
+  # ...and the fleet's sleep, on the identity the sensor step assigned (DL-338).
+  Enable-FleetSleep | Out-Null

   if ($script:Failures.Count -gt 0) {
     Write-Host "`nDeploy FAILED for $($script:Failures.Count) target(s):" -ForegroundColor Red
@@ -1091,6 +1105,54 @@ function Flip-ServiceBusSas {
   if (-not $ok) { throw "Service Bus SAS flip failed" }
 }

+function Get-SleepRoleActions($scope) {
+  $raw = az role definition list --name $SLEEP_ROLE --custom-role-only true --scope $scope `
+    --subscription $SUB --query "[0].permissions[0].actions[]" -o tsv 2>$null
+  return @($raw -split "`r?`n" | Where-Object { $_ } | Sort-Object)
+}
+
+function Enable-FleetSleep {
+  # DL-338: the dispatcher job stops the fleet's apps once the night's run is done and
+  # starts them again after the window, as its system-assigned identity (DL-301), which
+  # holds one custom role on this resource group: read, start and stop of container
+  # apps, nothing else. Nothing is stored for it. Idempotent and read back.
+  Top "FLEET SLEEP"
+  $scope = "/subscriptions/$SUB/resourceGroups/$RG"
+  $principal = az containerapp job identity assign --name $DISPATCHER_JOB --resource-group $RG `
+    --subscription $SUB --system-assigned --query principalId -o tsv 2>$null
+  Check ([bool]$principal) "$DISPATCHER_JOB system-assigned identity"
+  if (-not $principal) { Bot; return $false }
+  if (@(Get-SleepRoleActions $scope).Count -eq 0) {
+    # A file, not an inline JSON argument: cmd.exe mangles quotes passed to az.cmd.
+    $file = New-TemporaryFile
+    @{ Name = $SLEEP_ROLE; IsCustom = $true; Actions = $SLEEP_ACTIONS; NotActions = @()
+      Description = "Read, start and stop the fleet's container apps (DL-338)."
+      AssignableScopes = @($scope) } | ConvertTo-Json | Set-Content -Path $file.FullName
+    az role definition create --role-definition $file.FullName --subscription $SUB `
+      -o none 2>$null | Out-Null
+    Remove-Item $file.FullName -ErrorAction SilentlyContinue
+  }
+  $actions = @(Get-SleepRoleActions $scope)
+  $roleOk = ($actions -join ",") -eq (($SLEEP_ACTIONS | Sort-Object) -join ",")
+  Check $roleOk "${SLEEP_ROLE}: read, start and stop of container apps only"
+  $held = @(az role assignment list --assignee $principal --role $SLEEP_ROLE --scope $scope `
+    --subscription $SUB --query "[].id" -o tsv 2>$null).Count
+  if ($roleOk -and $held -ne "1") {
+    az role assignment create --assignee-object-id $principal --assignee-principal-type ServicePrincipal `
+      --role $SLEEP_ROLE --scope $scope --subscription $SUB -o none 2>$null | Out-Null
+    $held = @(az role assignment list --assignee $principal --role $SLEEP_ROLE --scope $scope `
+      --subscription $SUB --query "[].id" -o tsv 2>$null).Count
+  }
+  Check ($held -eq "1") "$SLEEP_ROLE on $RG only"
+  $apps = (@("master") + @($AGENTS.Keys)) -join ","
+  $state = az containerapp job update --name $DISPATCHER_JOB --resource-group $RG `
+    --subscription $SUB --set-env-vars "$SLEEP_SCOPE_ENV=$scope" "$SLEEP_APPS_ENV=$apps" `
+    --query properties.provisioningState -o tsv 2>$null
+  Check ($state -eq "Succeeded") "$SLEEP_APPS_ENV set on $DISPATCHER_JOB"
+  Bot
+  return $roleOk -and ($held -eq "1") -and ($state -eq "Succeeded")
+}
+
 function Down {
   Top "TEARDOWN"
   az containerapp job delete --name $DISPATCHER_JOB --resource-group $RG `
@@ -1116,6 +1178,7 @@ switch ($Action) {
   'postgres-flip' { Flip-PostgresRoles }
   'servicebus-flip' { Flip-ServiceBusSas }
   'sensor' { if (-not (Enable-ContainerSensor)) { throw "container sensor not enabled" } }
+  'fleet-sleep' { if (-not (Enable-FleetSleep)) { throw "fleet sleep not enabled" } }
   'llm-candidates' { if (-not (Enable-LlmCandidates)) { throw "LLM candidates not enabled" } }
   'vocabulary' { if (-not (Enable-Vocabulary)) { throw "graph vocabulary not set" } }
   'status-job' {
diff --git a/orchestration/Dockerfile b/orchestration/Dockerfile
index 6b1ad189..773056b2 100644
--- a/orchestration/Dockerfile
+++ b/orchestration/Dockerfile
@@ -84,7 +84,10 @@ COPY orchestration/daily_brief_fills.py orchestration/daily_brief_fills.py
 COPY orchestration/daily_brief_guard.py orchestration/daily_brief_guard.py
 COPY orchestration/daily_brief_text.py orchestration/daily_brief_text.py
 COPY orchestration/dispatch_fire.py orchestration/dispatch_fire.py
+COPY orchestration/fleet_arm.py orchestration/fleet_arm.py
 COPY orchestration/fleet_readiness.py orchestration/fleet_readiness.py
+COPY orchestration/fleet_sleep.py orchestration/fleet_sleep.py
+COPY orchestration/fleet_sleep_guard.py orchestration/fleet_sleep_guard.py
 COPY orchestration/history_window.py orchestration/history_window.py
 COPY orchestration/hold_answers.py orchestration/hold_answers.py
 COPY orchestration/hold_listener.py orchestration/hold_listener.py
diff --git a/orchestration/dispatch_fire.py b/orchestration/dispatch_fire.py
index ca61c106..61f8277c 100644
--- a/orchestration/dispatch_fire.py
+++ b/orchestration/dispatch_fire.py
@@ -1,11 +1,12 @@
 """One graph record of each dispatcher fire: what it did and why.

 Agent: orchestration
-Role: DSP-OBS-05 / DSP-FAIL-05 (DL-334): after a fire's dispatch and any listening,
-      write one DispatchFire node saying what the fire did, as its printed lines say
-      it, so a night's fires can be read from the graph, not only from the job's
-      console. A record that cannot be written becomes a Fault and one error line; it
-      never changes the fire's lines, its exit code or the sensor after it.
+Role: DSP-OBS-05 / DSP-FAIL-05 (DL-334): after a fire's dispatch, any listening and
+      the fleet's sleep (DSP-OBS-07, DL-338), write one DispatchFire node saying what
+      the fire did, as its printed lines say it, so a night's fires can be read from
+      the graph, not only from the job's console. A record that cannot be written
+      becomes a Fault and one error line; it never changes the fire's lines, its exit
+      code or the sensor after it.
 External I/O: process environment; builds the graph through an injected factory;
     writes one DispatchFire node, or a Fault; returns the line to print on a failure.
 """
@@ -29,6 +30,7 @@ if TYPE_CHECKING:
     from datetime import date, datetime

     from kernel import GraphStore
+    from orchestration.fleet_sleep import FleetSleep
     from orchestration.hold_listener import Listened
     from orchestration.scheduled_dispatch import ScheduledDispatchResult

@@ -52,6 +54,7 @@ class Fire:
     status: int = 0
     failures: int = 0
     listened: Listened | None = None
+    fleet: FleetSleep | None = None


 def fire_of(
@@ -104,6 +107,13 @@ def fire_props(fire: Fire, ended_at: datetime) -> dict[str, object]:
         props["listen_outcome"] = fire.listened.outcome
         if fire.listened.result is not None:
             props["listen_action"] = fire.listened.result.action
+    if fire.fleet is not None:  # only a fire that called the fleet (DSP-OBS-07)
+        props["fleet_action"] = fire.fleet.action
+        props["fleet_changed"] = fire.fleet.changed
+        props["fleet_busy"] = fire.fleet.busy
+        props["fleet_failed"] = fire.fleet.failed
+        if fire.fleet.error:
+            props["fleet_error"] = fire.fleet.error
     return props


diff --git a/orchestration/fleet_arm.py b/orchestration/fleet_arm.py
new file mode 100644
index 00000000..1af10733
--- /dev/null
+++ b/orchestration/fleet_arm.py
@@ -0,0 +1,148 @@
+"""Read, stop and start the fleet's container apps as the dispatcher job's identity.
+
+Agent: orchestration
+Role: the three management calls the fleet's sleep makes (DSP-SEC-05, DL-338), no other.
+External I/O: HTTP GET to the job's managed-identity endpoint; HTTPS GET and POST to
+    Azure Resource Manager for one named container app, through an injectable opener.
+
+No SDK, as for the sensor (`container_logs`). An error is a status word, never a
+response body, a URL or a token.
+"""
+
+from __future__ import annotations
+
+import json
+import re
+from typing import TYPE_CHECKING, Any, Literal, Protocol
+from urllib.error import HTTPError, URLError
+from urllib.parse import urlencode
+from urllib.request import Request, urlopen
+
+if TYPE_CHECKING:
+    from collections.abc import Callable, Mapping
+
+ARM = "https://management.azure.com"
+API_VERSION = "2024-03-01"  # measured 2026-12-05: stop and start answer 202
+_RESOURCE = "https://management.azure.com/"
+_IDENTITY_API = "2019-08-01"
+BUSY = 409  # another operation on the app is still running (measured 2026-12-05)
+APP_NAME = re.compile(r"^[a-z][a-z0-9-]{0,30}[a-z0-9]$")
+SCOPE = re.compile(
+    r"^/subscriptions/[0-9a-f-]{36}/resourceGroups/[A-Za-z0-9._()-]{1,90}$"
+)
+
+Verb = Literal["stop", "start"]
+
+
+class FleetCallError(RuntimeError):
+    """A management call failed; the message is one word, never a body or a URL."""
+
+
+class FleetPort(Protocol):
+    """What the fleet's sleep asks of the management API, one app at a time."""
+
+    def status(self, app: str) -> str:
+        """Return the app's running status as the platform names it."""
+        ...  # pragma: no cover - protocol declaration only.
+
+    def act(self, app: str, verb: Verb) -> bool:
+        """Stop or start the app; return False when it is busy with another call."""
+        ...  # pragma: no cover - protocol declaration only.
+
+
+class ArmFleet:
+    """The resource group's container apps, called as the job's managed identity."""
+
+    def __init__(
+        self,
+        scope: str,
+        *,
+        environ: Mapping[str, str],
+        timeout: float,
+        opener: Callable[..., Any] = urlopen,
+    ) -> None:
+        """Bind the resource group's scope, the identity endpoint and the opener."""
+        if not SCOPE.match(scope):
+            raise FleetCallError("scope")
+        self._scope = scope
+        self._environ = environ
+        self._timeout = timeout
+        self._opener = opener
+        self._token = ""
+
+    def status(self, app: str) -> str:
+        """Return the app's `runningStatus`; anything that is not text is `shape`."""
+        payload = self._call("GET", self._url(app, ""))
+        properties = payload.get("properties")
+        status = (
+            properties.get("runningStatus") if isinstance(properties, dict) else None
+        )
+        if not isinstance(status, str) or not status:
+            raise FleetCallError("shape")
+        return status
+
+    def act(self, app: str, verb: Verb) -> bool:
+        """Stop or start the app; a 409 is busy, any other refusal its status code."""
+        try:
+            self._call("POST", self._url(app, f"/{verb}"))
+        except _BusyError:
+            return False
+        return True
+
+    def _url(self, app: str, suffix: str) -> str:
+        if not APP_NAME.match(app):
+            raise FleetCallError("app-name")
+        return (
+            f"{ARM}{self._scope}/providers/Microsoft.App/containerApps/{app}{suffix}"
+            f"?api-version={API_VERSION}"
+        )
+
+    def _call(self, method: str, url: str) -> dict[str, object]:
+        request = Request(  # noqa: S310 - a fixed HTTPS origin.
+            url,
+            data=b"" if method == "POST" else None,
+            headers={"Authorization": f"Bearer {self._bearer()}"},
+            method=method,
+        )
+        return self._send(request)
+
+    def _bearer(self) -> str:
+        if self._token:
+            return self._token
+        endpoint = self._environ.get("IDENTITY_ENDPOINT", "")
+        header = self._environ.get("IDENTITY_HEADER", "")
+        if not endpoint or not header:
+            raise FleetCallError("no-identity")
+        query = urlencode({"resource": _RESOURCE, "api-version": _IDENTITY_API})
+        request = Request(  # noqa: S310 - the platform's own identity endpoint.
+            f"{endpoint}?{query}", headers={"X-IDENTITY-HEADER": header}, method="GET"
+        )
+        token = self._send(request).get("access_token")
+        if not isinstance(token, str) or not token:
+            raise FleetCallError("no-token")
+        self._token = token
+        return token
+
+    def _send(self, request: Request) -> dict[str, object]:
+        try:
+            with self._opener(request, timeout=self._timeout) as response:
+                body = response.read()
+        except HTTPError as exc:
+            if exc.code == BUSY and request.get_method() == "POST":
+                raise _BusyError from None
+            raise FleetCallError(str(exc.code)) from None
+        except (URLError, TimeoutError, OSError):
+            raise FleetCallError("transport") from None
+        if not body:
+            return {}  # a 202 to stop or start carries no body
+        try:
+            payload = json.loads(body)
+        except ValueError:
+            raise FleetCallError("shape") from None
+        if not isinstance(payload, dict):
+            raise FleetCallError("shape")
+        return payload
+
+
+class _BusyError(Exception):
+    """A 409 to a stop or start: the app is busy, and the next fire asks again."""
diff --git a/orchestration/fleet_sleep.py b/orchestration/fleet_sleep.py
new file mode 100644
index 00000000..4c3a65be
--- /dev/null
+++ b/orchestration/fleet_sleep.py
@@ -0,0 +1,80 @@
+"""The fleet sleeps once the night's run is done, and is started again after its window.
+
+Agent: orchestration
+Role: DSP-TRG-08 / DSP-NEV-06 (DL-338): decide whether a fire stops or starts the
+      fleet's apps, and stop or start each one whose running status says it needs it.
+External I/O: none; calls the injected FleetPort.
+
+A stopped app ignores its wake window (DL-219), so every app a fire stops is started
+again by a fire after the window has ended, the same night: no app is left stopped into
+the day. A start outside the window gives the app one replica for about six minutes
+before it scales in (measured 2026-12-05).
+"""
+
+from __future__ import annotations
+
+from dataclasses import dataclass
+from datetime import time
+from typing import TYPE_CHECKING, Final, Literal
+
+from orchestration.fleet_arm import FleetCallError
+
+if TYPE_CHECKING:
+    from collections.abc import Sequence
+
+    from orchestration.fleet_arm import FleetPort, Verb
+
+# The fleet's window, as `infra/deploy-agents.ps1` defaults it: the master wakes at
+# $MasterScaleStart and every app's window ends at $ScaleEnd (DL-294, DL-300).
+WINDOW_START = time(22, 0)
+WINDOW_END = time(23, 30)
+RUNNING = "Running"
+STOPPED = "Stopped"
+OFF: Final = "off"
+
+
+@dataclass(frozen=True)
+class FleetSleep:
+    """What one fire did to the fleet's apps, counted (DSP-OBS-07)."""
+
+    action: Literal["stop", "start", "off"]
+    changed: int = 0
+    already: int = 0
+    busy: int = 0
+    failed: int = 0
+    error: str = ""
+
+    def line(self) -> str:
+        """The fire's fleet line; a failure makes it an error line closed by a word."""
+        done = "stopped" if self.action == "stop" else "started"
+        text = (
+            f"fleet {self.action}: {self.changed} {done}, {self.already} already, "
+            f"{self.busy} busy, {self.failed} failed"
+        )
+        return f"error {text} ({self.error})" if self.failed else text
+
+
+def wanted(tick: time, *, done: bool) -> Verb:
+    """Stop inside the window once the day is done; start at every other fire."""
+    return "stop" if done and WINDOW_START <= tick < WINDOW_END else "start"
+
+
+def sleep_fleet(port: FleetPort, apps: Sequence[str], verb: Verb) -> FleetSleep:
+    """Stop or start each app that needs it: the master first to start, last to stop."""
+    order = list(apps) if verb == "start" else list(reversed(apps))
+    target, source = (STOPPED, RUNNING) if verb == "stop" else (RUNNING, STOPPED)
+    changed = already = busy = failed = 0
+    error = ""
+    for app in order:
+        try:
+            status = port.status(app)
+            if status == target:
+                already += 1
+            elif status != source or not port.act(app, verb):
+                busy += 1  # a status in between, or a 409: the next fire asks again
+            else:
+                changed += 1
+        except FleetCallError as exc:
+            failed += 1
+            error = error or str(exc)
+    return FleetSleep(verb, changed, already, busy, failed, error)
diff --git a/orchestration/fleet_sleep_guard.py b/orchestration/fleet_sleep_guard.py
new file mode 100644
index 00000000..b61f11bd
--- /dev/null
+++ b/orchestration/fleet_sleep_guard.py
@@ -0,0 +1,124 @@
+"""The boundary around the fleet's sleep: it can only become its line and one fault.
+
+Agent: orchestration
+Role: DSP-TRG-08 / DSP-FAIL-07 (DL-338): read the job's scope and app list, decide
+      whether the fire's day is done, stop or start the fleet, and turn a failure into
+      one Fault; never change the fire's placement, its exit code or its other lines.
+External I/O: process environment; builds the graph through an injected factory and
+    reads the day's run chain; writes at most one Fault; calls Azure Resource Manager.
+"""
+
+from __future__ import annotations
+
+import os
+from contextlib import suppress
+from datetime import UTC
+from typing import TYPE_CHECKING, cast
+
+from kernel import CollectingFaultSink, GraphFaultSink
+from kernel.errors import fault_boundary
+from orchestration.batch_chain import walk_chain
+from orchestration.fleet_arm import ArmFleet, FleetCallError
+from orchestration.fleet_sleep import OFF, FleetSleep, sleep_fleet, wanted
+from orchestration.scheduled_dispatch import decide_scheduled_run
+from orchestration.scheduled_dispatch_actions import fire_tick
+
+if TYPE_CHECKING:
+    from collections.abc import Callable, Mapping
+
+    from kernel import GraphStore
+    from orchestration.dispatch_fire import Fire
+    from orchestration.fleet_arm import FleetPort
+
+SCOPE_ENV = "FLEET_SLEEP_SCOPE"
+APPS_ENV = "FLEET_SLEEP_APPS"
+TIMEOUT_SECONDS = 10.0
+
+
+class FleetNotSleptError(RuntimeError):
+    """A fire's stop or start failed on an app; the message names a word only."""
+
+
+def sleep_from_env(
+    fire: Fire,
+    *,
+    graph_factory: Callable[[], object],
+    port_factory: Callable[[str, Mapping[str, str]], FleetPort] | None = None,
+    environ: Mapping[str, str] | None = None,
+) -> FleetSleep:
+    """Stop or start the fleet for *fire*; `off` when the job is not set up for it."""
+    env = os.environ if environ is None else environ
+    scope = env.get(SCOPE_ENV, "")
+    apps = tuple(name for name in env.get(APPS_ENV, "").split(",") if name)
+    if (
+        not scope
+        or not apps
+        or not env.get("POSTGRES_DSN")
+        or fire.listened is not None  # it stayed on the bot until the next tick
+        or fire.as_of != fire.started_at.astimezone(UTC).date()
+    ):
+        return FleetSleep(OFF)
+    graph = _graph(graph_factory)
+    try:
+        verb = wanted(
+            fire_tick(fire.started_at.astimezone(UTC)), done=_done(graph, fire)
+        )
+        try:
+            port = (port_factory or _arm)(scope, env)
+            result = sleep_fleet(port, apps, verb)
+        except Exception as exc:  # the boundary itself: a word, never a message
+            result = FleetSleep(verb, failed=len(apps), error=_word(exc))
+        if result.failed and graph is not None:
+            _fault(graph, result)
+        return result
+    finally:
+        _close(graph)
+
+
+def _done(graph: GraphStore | None, fire: Fire) -> bool:
+    """The day is done when it is no session, or its run's `Snapshot` exists."""
+    try:
+        if decide_scheduled_run(fire.as_of).action == "skip":
+            return True
+        return graph is not None and "Snapshot" in walk_chain(graph, fire.run_id)
+    except Exception:  # a day that cannot be read is not done: the fleet stays awake
+        return False
+
+
+def _graph(graph_factory: Callable[[], object]) -> GraphStore | None:
+    try:
+        return cast("GraphStore", graph_factory())
+    except Exception:  # no graph: the day is not done, so the fire only starts
+        return None
+
+
+def _arm(scope: str, env: Mapping[str, str]) -> FleetPort:
+    return ArmFleet(scope, environ=env, timeout=TIMEOUT_SECONDS)
+
+
+def _word(exc: Exception) -> str:
+    return str(exc) if isinstance(exc, FleetCallError) else type(exc).__name__
+
+
+def _fault(graph: GraphStore, result: FleetSleep) -> None:
+    # Raised outside any `except`, so the Fault's traceback chains no earlier error.
+    with (
+        suppress(Exception),  # the graph refused the Fault too: the line still tells
+        fault_boundary(
+            GraphFaultSink(graph, CollectingFaultSink()),
+            agent="orchestration",
+            module="orchestration.fleet_sleep_guard",
+            capability="fleet_sleep",
+            reraise=False,
+        ),
+    ):
+        raise FleetNotSleptError(
+            f"fleet {result.action} failed on {result.failed} apps: {result.error}"
+        )
+
+
+def _close(graph: GraphStore | None) -> None:
+    close = getattr(graph, "close", None)
+    if callable(close):
+        with suppress(Exception):  # a close that fails must not end the fire
+            close()
diff --git a/orchestration/laws/dispatcher/laws.md b/orchestration/laws/dispatcher/laws.md
index 9c27786c..9db0aacc 100644
--- a/orchestration/laws/dispatcher/laws.md
+++ b/orchestration/laws/dispatcher/laws.md
@@ -1,11 +1,12 @@
 # `Dispatcher` — Laws

-**Prefix:** `DSP` · **status:** LOCKED v1.13 · **Owner:** Yury Gurevich
+**Prefix:** `DSP` · **status:** LOCKED v1.14 · **Owner:** Yury Gurevich

 > Decide whether the scheduled daily graph-pull run is placed, skipped, held, or placed in degraded posture,
 > brief the operator once on each run it placed, tell the operator when a container of the
-> fleet fails to start, crashes or is killed, and why, leave a record of what each fire did, and
-> answer the operator's `/status` with the newest scheduled run's brief.
+> fleet fails to start, crashes or is killed, and why, stop the fleet once the night's run is
+> done and start it again after its window, leave a record of what each fire did, and answer the
+> operator's `/status` with the newest scheduled run's brief.

 Each clause below has a stable ID (`DSP-CAT-NN`). IDs are append-only (conventions §2). A clause is
 green only when a functional test cites its ID (conventions §3). Tests + status live in
@@ -25,8 +26,9 @@ green only when a functional test cites its ID (conventions §3). Tests + status
   book governs `scheduled_dispatch*.py`, readiness gating, hold answers, notices, the daily brief
   (`orchestration/daily_brief*.py`, `DSP-IDN-04`), the container sensor
   (`orchestration/container_*.py`, `DSP-IDN-05`), each fire's record
-  (`orchestration/dispatch_fire.py`, `DSP-OBS-05`) and the status reader
-  (`orchestration/status_*.py`, `scripts/answer_status.py`, `DSP-IDN-06`). *(DRIFT-077.)*
+  (`orchestration/dispatch_fire.py`, `DSP-OBS-05`), the fleet's sleep (`orchestration/fleet_*.py`,
+  `DSP-IDN-07`) and the status reader (`orchestration/status_*.py`, `scripts/answer_status.py`,
+  `DSP-IDN-06`). *(DRIFT-077.)*
 - **DSP-IDN-04** — The scheduled dispatcher sends one daily brief per scheduled run it placed
   (`orchestration/daily_brief*.py`): a plain-text report to the operator of what the run did. It
   reports and never decides: no brief changes a placement, a hold, a notice, or any fact another
@@ -40,6 +42,11 @@ green only when a functional test cites its ID (conventions §3). Tests + status
   ask with the newest scheduled run's brief as it reads at that moment. It reports and never
   decides: no reply changes a placement, a hold, an answer, a notice, or any fact another
   component owns. What starts its fires is outside this version.
+- **DSP-IDN-07** — The scheduled dispatcher puts the fleet to sleep (`orchestration/fleet_*.py`,
+  DL-338): once the night's run is done it stops the fleet's container apps, and after the
+  window it starts them again, so no app idles from the run's end to the window's end and none
+  is left stopped into the day. It decides nothing about a run: no stop or start changes a
+  placement, a hold, a notice, the brief, the sensor or any fact another component owns.

 ## Inputs (`IN`)

@@ -111,6 +118,18 @@ green only when a functional test cites its ID (conventions §3). Tests + status
   `$STATUS_CRON`: every five minutes, all day, two minutes off the dispatcher's ten-minute ticks (the
   operator, 2026-12-04, DL-337). One replica a fire, no retry, and at most 240 seconds, so a fire has
   ended before the next one starts and two status fires never read the bot at once.
+- **DSP-TRG-08** — Every fire whose `as_of` is its own UTC date, which did not listen
+  (`DSP-TRG-05`), and whose job holds `FLEET_SLEEP_SCOPE`, `FLEET_SLEEP_APPS` and `POSTGRES_DSN`,
+  runs the fleet's sleep once, after its dispatch and before its record (`DSP-OBS-05`); any other
+  fire makes no call and its output is unchanged. The day is done when it is not a session, or
+  when its run's chain reaches its `Snapshot`. A fire whose ten-minute tick is from 22:00 to
+  before 23:30 UTC (`WINDOW_START`, `WINDOW_END`: the deploy script's `$MasterScaleStart` and
+  `$ScaleEnd`) on a done day stops each listed app whose running status is `Running`, the master
+  last; every other fire starts each one whose status is `Stopped`, the master first. A stopped app
+  ignores its wake window (DL-219), so the 23:30 fire and those after it start the night's
+  stopped apps again; a start outside the window gives an app one replica for about six minutes
+  (measured 2026-12-05). An app in any other status, or one that answers 409, is left for the
+  next fire.

 ## Outputs (`OUT`)

@@ -197,6 +216,11 @@ green only when a functional test cites its ID (conventions §3). Tests + status
 - **DSP-NEV-05** — The status reader never answers, records or prints anything of an ignored
   update, never records a hold answer or acts on a press, never prints or stores an update's
   text, and writes only `StatusRequest` and `Fault`.
+- **DSP-NEV-06** — The fleet's sleep never stops an app before the day's run has its `Snapshot`
+  on a session day, never stops one at a tick outside 22:00 to before 23:30 UTC, never stops or
+  starts an app its job's list does not name, and never changes an app's image, configuration,
+  scale rules or replicas: it reads the running status and calls stop or start, nothing else.
+  A day it cannot read (no graph, a calendar that fails) is not done.

 ## State & effects (`STA`)

@@ -270,6 +294,16 @@ green only when a functional test cites its ID (conventions §3). Tests + status
   leaves the reply and its record standing. A missing `POSTGRES_DSN`, `TELEGRAM_BOT_TOKEN` or
   `TELEGRAM_CHAT_ID`, or a chat id that is not a number, is one error line and exit 1 before any
   call; a graph that fails is named by its type.
+- **DSP-FAIL-07** — The fleet's sleep fails only into its counts, its line and one `Fault`. Every
+  listed app is tried whatever another did. A status read refused with any code, a stop or start
+  refused with any code but 409, a transport failure, a reply of the wrong shape, a missing
+  identity or token, or an app name or scope outside the platform's rule counts the app failed and
+  keeps the first failure's word (the status code, `transport`, `shape`, `no-identity`,
+  `no-token`, `app-name`, `scope`, or an exception's type); a 409 to a stop or start, or an app
+  between states, is busy, not failed. A fire with a failure writes one `Fault` (capability
+  `fleet_sleep`) naming the verb, the count and the word, never a URL, a body or a token, and
+  prints its line on stderr. The fire's placement, its other lines, its exit code, its record and
+  the sensor after it are unchanged.

 ## Type alignment (`TYP`)

@@ -286,7 +320,8 @@ green only when a functional test cites its ID (conventions §3). Tests + status
   port (DL-230, DL-336). The job's printed output and
   every fault carry no amount: a brief's fault names its step and an error type, never a value.
 - **DSP-SEC-03** — The sensor reads as the job's system-assigned managed identity, which holds the role
-  Log Analytics Reader on the one log workspace and nothing else; no credential for it is stored
+  Log Analytics Reader on the one log workspace and, for the fleet's sleep, the one role of
+  `DSP-SEC-05`, and nothing else; no credential for it is stored
   anywhere. A console line leaves only with credentials in a URL, named secrets, bearer tokens, runs of
   32 or more token characters and amounts masked, and cut to 160 characters. A printed line, a fault
   and a read record name a failure by its error type and a status word, never a reply body, a query or
@@ -295,6 +330,12 @@ green only when a functional test cites its ID (conventions §3). Tests + status
   nothing else: no Service Bus connection, no managed identity, no workspace id (DL-337). It
   connects as the dispatcher's Postgres role, so the role flip that moves the dispatcher job's
   credential moves the status job's in the same step.
+- **DSP-SEC-05** — The fleet's sleep calls Azure Resource Manager as the dispatcher job's
+  system-assigned identity, which holds the custom role `trading-agents-fleet-sleep` on the fleet's
+  resource group: `Microsoft.App/containerApps/read`, `.../start/action` and `.../stop/action`, and
+  no other action. No credential is stored. It makes three calls only, a GET of one app, and a POST
+  to its `stop` or `start`, at API version `2024-03-01`; an app name is put into a URL only when it
+  matches the platform's naming rule, and the scope only when it is one resource group in full.

 ## Dependencies (`DEP`)

@@ -305,14 +346,21 @@ green only when a functional test cites its ID (conventions §3). Tests + status
   master's `AgentInstance` records of the last 24 hours, the active `Position` lots and the
   forecaster's held `BarrierForecast` claims for the run's session, and the pack's acceptance
   verdict. The sensor depends on the job's managed-identity endpoint and the log
-  workspace's query API. The status reader depends on the graph store, the UTC clock and the
-  operator's bot through the injected port.
+  workspace's query API. The fleet's sleep depends on the job's managed-identity endpoint, Azure
+  Resource Manager and the run's chain to its `Snapshot`. The status reader depends on the graph
+  store, the UTC clock and the operator's bot through the injected port.
 - **DSP-DEP-02** — Every deploy path that makes or changes the dispatcher job keeps the status job
   (`infra/deploy-agents.ps1`, DL-337): a full `up` creates or updates it after the dispatcher job,
   reading its state back from the job; `vocabulary` sets its graph vocabulary and fails if that
   fails; `postgres-flip` sets its credential; the env guard refuses an `up` that would drop a key set
   on it by hand, and reads a target that does not exist yet as holding no keys; `down` deletes it.
   The action `status-job` creates or updates it alone, without a full `up`.
+- **DSP-DEP-03** — Every full `up` keeps the fleet's sleep after the sensor step (DL-338): it
+  assigns the job its identity, creates the role with exactly its three actions when it is
+  absent, reads the role back and assigns it on the resource group only when the actions are
+  exactly those, and sets `FLEET_SLEEP_SCOPE` (the group) and `FLEET_SLEEP_APPS` (the master and
+  every app of `$AGENTS`) on the job; the env guard plans both names. The action `fleet-sleep` does
+  this alone and fails when any read-back does.

 ## Observability & audit (`OBS`)

@@ -336,7 +384,8 @@ green only when a functional test cites its ID (conventions §3). Tests + status
   `already-placed`, `skipped` or `held`, as its line says, or `failed` for a fire that ended with
   exit code 1), the reason its line prints (for `failed`, `calendar-window-exceeded` or the
   exception's type, never its message), the failure count and the exit code; a fire that listened
-  adds how long, what came of it and, when an answer was acted on, the action it led to. A fire
+  adds how long, what came of it and, when an answer was acted on, the action it led to; a fire
+  whose fleet's sleep made calls adds what `DSP-OBS-07` names. A fire
   with no `POSTGRES_DSN` records nothing. The record holds words and counts, never an amount
   (`DSP-SEC-02`).
 - **DSP-OBS-06** — Each status fire prints one line: that it skipped (`DSP-TRG-06`); or `status
@@ -344,6 +393,12 @@ green only when a functional test cites its ID (conventions §3). Tests + status
   updates; or an error line. A `StatusRequest` holds the update id, the message's own Unix time,
   when it was answered, the run id (empty before the first run), the outcome (`answered`,
   `no-run` or `compose-failed`) and the reply's message id; never the asker's text.
+- **DSP-OBS-07** — A fire whose fleet's sleep made calls prints one line after its dispatch's:
+  `fleet stop: ` or `fleet start: `, then how many apps it stopped or started, how many were
+  already so, busy and failed; a fire with a failure prints it as `error ` and the line, closed by
+  the first failure's word in brackets. Its `DispatchFire` adds `fleet_action`, `fleet_changed`,
+  `fleet_busy`, `fleet_failed` and, after a failure, `fleet_error`. A fire that made no call prints
+  and records nothing of the fleet.

 ## Performance envelope (`PERF`)

@@ -379,6 +434,10 @@ green only when a functional test cites its ID (conventions §3). Tests + status
     "operations": ["query"],
     "access": "managed identity; Log Analytics Reader on one workspace"
   },
+  "container_apps": {
+    "operations": ["read_running_status", "stop", "start"],
+    "access": "managed identity; trading-agents-fleet-sleep on the fleet's resource group"
+  },
   "calendar": {
     "operations": ["read_session_status"],
     "source": "provider-owned NYSE calendar"
@@ -479,3 +538,11 @@ green only when a functional test cites its ID (conventions §3). Tests + status
   accepts the cron `2-59/5 * * * *` (a probe job, read back and deleted); `dispatcher-cron` cost
   A$0.17 in November for about 250 fires of 0.5 vCPU and 1 GiB. New `DSP-TRG-07`, `DSP-SEC-04` and
   `DSP-DEP-02`. 59 / 62 → 62 / 65.
+- v1.14 — S302 (DL-338, work-queue 131 (a)): the fleet sleeps once the night's run is done.
+  Measured 2026-12-05: the run's last write lands 22:40 to 22:48 UTC and the apps scale in at
+  about 23:34, so 16 apps idle about 44 minutes a night, about two thirds of the A$14.73 the apps
+  cost from 2026-11-04 to 12-04; on two probe apps a stop and a start answer 202, a call during
+  another answers 409, and a start outside the window gives one replica for about six minutes.
+  New `DSP-IDN-07`, `DSP-TRG-08`, `DSP-NEV-06`, `DSP-FAIL-07`, `DSP-SEC-05`, `DSP-DEP-03` and
+  `DSP-OBS-07`; the purpose line, `DSP-IDN-03`'s scope sentence, `DSP-SEC-03`, `DSP-DEP-01`,
+  `DSP-OBS-05` and `CAP` (`container_apps`) amended. 62 / 65 → 69 / 72.
diff --git a/orchestration/laws/dispatcher/test-plan.md b/orchestration/laws/dispatcher/test-plan.md
index 0a4595b4..72ccf227 100644
--- a/orchestration/laws/dispatcher/test-plan.md
+++ b/orchestration/laws/dispatcher/test-plan.md
@@ -1,12 +1,12 @@
 # `Dispatcher` — Law Test-Plan

-**Prefix:** `DSP` · **status:** LOCKED v1.13 · **aligned with:** laws.md LOCKED v1.13
+**Prefix:** `DSP` · **status:** LOCKED v1.14 · **aligned with:** laws.md LOCKED v1.14

 | Clause | Description | Test | Status |
 | --- | --- | --- | --- |
 | DSP-IDN-01 | The scheduled dispatcher decides one scheduled session outcome: place, skip, hold, or degraded placement; it does not sequence downstream trading stages. | `orchestration/tests/test_scheduled_dispatch.py::test_trading_day_places_day_keyed_run_request`; `orchestration/tests/test_scheduled_dispatch.py::test_weekend_and_holiday_skip_with_stated_reason` | 🟩 |
 | DSP-IDN-02 | The scheduled dispatcher owns `RunHold` and scheduled `RunRequest` placement, reads `FleetPreflight`, and never owns or rewrites preflight evidence. | `orchestration/tests/test_scheduled_dispatch_readiness.py::test_failing_fleet_holds_run_and_records_both_failures`; `orchestration/tests/test_scheduled_dispatch_readiness.py::test_readiness_reader_never_writes_master_owned_preflight` | 🟩 |
-| DSP-IDN-03 | `orchestration.dispatcher.Dispatcher` is outside this book: it is the older event-driven wrapper that publishes `run.trigger` once invoked and records the final snapshot. This book governs `scheduled_dispatch*.py`, readiness gating, hold answers, notices, the daily brief (`orchestration/daily_brief*.py`, `DSP-IDN-04`), the container sensor (`orchestration/container_*.py`, `DSP-IDN-05`), each fire's record (`orchestration/dispatch_fire.py`, `DSP-OBS-05`) and the status reader (`orchestration/status_*.py`, `scripts/answer_status.py`, `DSP-IDN-06`). *(DRIFT-077.)* | _tbd_ | ⬜ |
+| DSP-IDN-03 | `orchestration.dispatcher.Dispatcher` is outside this book: it is the older event-driven wrapper that publishes `run.trigger` once invoked and records the final snapshot. This book governs `scheduled_dispatch*.py`, readiness gating, hold answers, notices, the daily brief (`orchestration/daily_brief*.py`, `DSP-IDN-04`), the container sensor (`orchestration/container_*.py`, `DSP-IDN-05`), each fire's record (`orchestration/dispatch_fire.py`, `DSP-OBS-05`), the fleet's sleep (`orchestration/fleet_*.py`, `DSP-IDN-07`) and the status reader (`orchestration/status_*.py`, `scripts/answer_status.py`, `DSP-IDN-06`). *(DRIFT-077.)* | _tbd_ | ⬜ |
 | DSP-IDN-04 | The dispatcher sends one daily brief per scheduled run it placed (`daily_brief*.py`); it reports and never decides: no brief changes a placement, hold, notice, or another component's fact. | `orchestration/tests/test_daily_brief_dispatch.py::test_a1_a_finished_run_gets_its_brief`; `orchestration/tests/test_daily_brief_boundaries.py::test_a4_the_brief_survives_the_windows_early_return`; `orchestration/tests/test_daily_brief_boundaries.py::test_a5_no_brief_for_a_skipped_or_a_never_placed_run` | 🟩 |
 | DSP-IN-01 | `as_of` must be in the known NYSE calendar; beyond-window raises and non-session days skip before side effects. | `orchestration/tests/test_scheduled_dispatch.py::test_calendar_window_exceeded_raises_explicit_error`; `orchestration/tests/test_scheduled_dispatch.py::test_weekend_and_holiday_skip_with_stated_reason` | 🟩 |
 | DSP-IN-02 | Normal and override placement require a non-empty configured universe. | `orchestration/tests/test_scheduled_dispatch.py::test_empty_configured_universe_is_an_error`; `orchestration/tests/test_scheduled_dispatch_human_edges.py::test_place_override_rejects_empty_universe` | 🟩 |
@@ -69,3 +69,10 @@
 | DSP-TRG-07 | Status fires are the job `status-cron` on the dispatcher's image, running `scripts/answer_status.py` on the deploy script's `$STATUS_CRON`, `2-59/5 * * * *` UTC (every five minutes, all day, off the dispatcher's ticks); one replica, no retry, at most 240 s a fire. | `tests/test_status_job_deploy.py::test_the_status_cron_is_every_five_minutes_off_the_dispatchers_ticks`; `tests/test_status_job_deploy.py::test_a_status_fire_runs_the_status_script_alone_and_ends_before_the_next` | 🟩 |
 | DSP-SEC-04 | The status job holds the dispatcher's graph credential and the operator's bot and nothing else; the role flip moves its credential with the dispatcher job's. | `tests/test_status_job_deploy.py::test_the_status_job_carries_the_graph_and_the_bot_and_nothing_else`; `tests/test_status_job_deploy.py::test_the_role_flip_moves_the_status_jobs_dsn_with_the_dispatchers` | 🟩 |
 | DSP-DEP-02 | Every deploy path keeps the status job: `up` creates or updates it after the dispatcher job and reads it back; `vocabulary` sets it and fails on it; `postgres-flip` sets its credential; the env guard holds it and reads an absent target as no keys; `down` deletes it; `status-job` deploys it alone. | `tests/test_status_job_deploy.py::test_the_job_is_read_back_from_the_resource_and_its_vocabulary_set`; `tests/test_status_job_deploy.py::test_set_job_vocabulary_sets_and_reads_back_the_job_it_is_given`; `tests/test_status_job_deploy.py::test_a_full_up_deploys_the_status_job_after_the_dispatchers`; `tests/test_status_job_deploy.py::test_the_vocabulary_step_sets_the_status_job_and_fails_on_it`; `tests/test_status_job_deploy.py::test_the_env_guard_holds_the_status_job_and_an_absent_target_has_no_keys`; `tests/test_status_job_deploy.py::test_the_role_flip_moves_the_status_jobs_dsn_with_the_dispatchers`; `tests/test_status_job_deploy.py::test_down_deletes_the_status_job_and_the_action_deploys_it_alone` | 🟩 |
+| DSP-IDN-07 | The dispatcher stops the fleet's apps once the night's run is done and starts them after the window; it decides nothing about a run. | `tests/test_fleet_sleep_fire.py::test_the_fire_after_the_snapshot_stops_the_fleet_and_records_it`; `tests/test_fleet_sleep_guard.py::test_after_the_window_the_stopped_fleet_is_started_again` | 🟩 |
+| DSP-TRG-08 | A fire for its own day that did not listen, on a job with the scope, the apps and a graph, sleeps the fleet after its dispatch: stop on a done day (no session, or the run's `Snapshot`) at ticks 22:00 to before 23:30 UTC, the master last; else start each `Stopped` app, the master first; any other fire calls nothing. | `tests/test_fleet_sleep.py::test_a_fire_stops_only_inside_the_window_once_the_day_is_done`; `tests/test_fleet_sleep.py::test_a_stop_reads_each_app_and_stops_the_master_last`; `tests/test_fleet_sleep.py::test_a_start_starts_the_master_first_and_leaves_running_apps_alone`; `tests/test_fleet_sleep_guard.py::test_the_step_is_off_and_calls_nothing_unless_set_up_for_its_own_day`; `tests/test_fleet_sleep_guard.py::test_a_finished_run_stops_the_fleet_inside_the_window`; `tests/test_fleet_sleep_guard.py::test_a_day_with_no_session_stops_the_fleet_without_a_run`; `tests/test_fleet_sleep_fire.py::test_a_fire_with_no_fleet_set_up_prints_and_records_nothing_of_it`; `tests/test_fleet_sleep_fire.py::test_the_window_is_the_deploy_scripts_defaults` | 🟩 |
+| DSP-NEV-06 | The sleep never stops an app before the run's `Snapshot` on a session day or outside 22:00 to before 23:30, never touches an unlisted app, and only reads status and calls stop or start; an unreadable day is not done. | `tests/test_fleet_sleep_guard.py::test_a_run_without_its_snapshot_never_stops_the_fleet`; `tests/test_fleet_sleep_guard.py::test_a_graph_that_cannot_be_built_never_stops_the_fleet`; `tests/test_fleet_sleep.py::test_a_start_starts_the_master_first_and_leaves_running_apps_alone` | 🟩 |
+| DSP-FAIL-07 | The sleep fails only into its counts, its line and one `fleet_sleep` `Fault` (verb, count, first word); every app is tried; a 409 to a stop or start, or a status in between, is busy; the fire's placement, lines, exit code, record and sensor are unchanged. | `tests/test_fleet_sleep.py::test_an_app_in_between_or_busy_is_left_for_the_next_fire`; `tests/test_fleet_sleep.py::test_a_failure_on_one_app_does_not_stop_the_others_and_the_first_word_stays`; `tests/test_fleet_sleep_guard.py::test_a_failed_call_is_one_fault_naming_its_word_and_the_graph_is_closed`; `tests/test_fleet_sleep_guard.py::test_a_port_that_cannot_be_built_fails_every_app_into_one_fault`; `tests/test_fleet_sleep_guard.py::test_a_graph_that_refuses_the_fault_leaves_the_result_standing`; `tests/test_fleet_sleep_fire.py::test_a_failed_start_is_an_error_line_and_the_fire_still_exits_0`; `tests/test_fleet_arm.py::test_a_409_to_stop_or_start_is_busy_not_a_failure`; `tests/test_fleet_arm.py::test_a_status_that_fails_is_one_word` | 🟩 |
+| DSP-SEC-05 | The sleep calls ARM as the job's identity holding `trading-agents-fleet-sleep` (read, start, stop of container apps) on the resource group; three calls only; a name or scope outside the platform's rule never reaches a URL. | `tests/test_fleet_arm.py::test_status_reads_the_apps_running_status_as_the_jobs_identity`; `tests/test_fleet_sleep_guard.py::test_the_default_port_is_the_jobs_identity_and_sends_nothing_without_it`; `tests/test_fleet_arm.py::test_stop_and_start_post_to_the_app_and_a_202_is_done`; `tests/test_fleet_arm.py::test_no_identity_and_no_call`; `tests/test_fleet_arm.py::test_a_name_outside_the_platforms_rule_is_never_put_in_a_url`; `tests/test_fleet_arm.py::test_a_scope_that_is_not_one_resource_group_is_refused`; `tests/test_fleet_sleep_fire.py::test_the_role_holds_read_start_and_stop_on_the_resource_group_only` | 🟩 |
+| DSP-DEP-03 | Every `up` keeps the sleep after the sensor: identity, the role created with its three actions and read back, assigned on the group only when exact, both names on the job, both planned by the env guard; `fleet-sleep` does it alone. | `tests/test_fleet_sleep_fire.py::test_up_keeps_the_sleep_and_the_action_deploys_it_alone`; `tests/test_fleet_sleep_fire.py::test_the_role_holds_read_start_and_stop_on_the_resource_group_only` | 🟩 |
+| DSP-OBS-07 | A fire whose sleep made calls prints `fleet stop: ` or `fleet start: ` and its counts (an `error ` line closed by its word after a failure), and its `DispatchFire` adds `fleet_action`, `fleet_changed`, `fleet_busy`, `fleet_failed` and `fleet_error`; a fire that made no call prints and records nothing of it. | `tests/test_fleet_sleep.py::test_each_fire_prints_one_fleet_line`; `tests/test_fleet_sleep_fire.py::test_the_fire_after_the_snapshot_stops_the_fleet_and_records_it`; `tests/test_fleet_sleep_fire.py::test_a_fire_with_no_fleet_set_up_prints_and_records_nothing_of_it`; `tests/test_fleet_sleep_fire.py::test_the_image_carries_the_three_modules_and_the_graph_the_record`; `orchestration/tests/test_dispatch_fire.py::test_the_pack_vocabulary_declares_exactly_what_a_record_can_hold` | 🟩 |
diff --git a/orchestration/packs/trading_graph_vocabulary.json b/orchestration/packs/trading_graph_vocabulary.json
index 9ce55632..43c8eb61 100644
--- a/orchestration/packs/trading_graph_vocabulary.json
+++ b/orchestration/packs/trading_graph_vocabulary.json
@@ -679,6 +679,11 @@
       "as_of",
       "ended_at",
       "failures",
+      "fleet_action",
+      "fleet_busy",
+      "fleet_changed",
+      "fleet_error",
+      "fleet_failed",
       "listen_action",
       "listen_outcome",
       "listened_seconds",
diff --git a/pyproject.toml b/pyproject.toml
index 4a5da6f5..50e209c1 100644
--- a/pyproject.toml
+++ b/pyproject.toml
@@ -1,6 +1,6 @@
 [project]
 name = "trading-agents"
-version = "0.135.00"
+version = "0.136.00"
 description = "An operator-controlled, single-user, agent-based trading system. Domain logic lives only in agents; the kernel is plumbing; contracts are the shared boundary."
 requires-python = ">=3.13"
 dependencies = [
diff --git a/scripts/dispatch_scheduled_run.py b/scripts/dispatch_scheduled_run.py
index e4acfb0c..db09ffdd 100644
--- a/scripts/dispatch_scheduled_run.py
+++ b/scripts/dispatch_scheduled_run.py
@@ -3,7 +3,8 @@
 Agent: tooling
 Role: load environment, require PostgreSQL, and place or skip today's RunRequest; while
       the run is held, stay on the operator's bot until shortly before the next fire
-      (DSP-TRG-05); then record what the fire did (DSP-OBS-05).
+      (DSP-TRG-05); stop or start the fleet (DSP-TRG-08); then record what the fire
+      did (DSP-OBS-05).
 External I/O: environment, PostgreSQL graph, stdout/stderr.

 Run it:
@@ -16,6 +17,7 @@ from __future__ import annotations
 import argparse
 import os
 import sys
+from dataclasses import replace
 from datetime import UTC, date, datetime
 from pathlib import Path

@@ -32,6 +34,8 @@ from orchestration.dispatch_fire import (  # noqa: E402
     fire_of,
     record_from_env,
 )
+from orchestration.fleet_sleep import OFF  # noqa: E402
+from orchestration.fleet_sleep_guard import sleep_from_env  # noqa: E402
 from orchestration.hold_listener import listen_while_held  # noqa: E402
 from orchestration.scheduled_dispatch import (  # noqa: E402
     CalendarWindowExceededError,
@@ -45,9 +49,13 @@ from orchestration.telegram_client import TelegramClient  # noqa: E402


 def main(argv: list[str] | None = None) -> int:
-    """Run one dispatch, record it (DSP-OBS-05), then the sensor (DSP-TRG-04)."""
+    """Dispatch, sleep the fleet (DSP-TRG-08), record (DSP-OBS-05), then sense."""
     status, fire = _dispatch(argv)
     if fire is not None:
+        fleet = sleep_from_env(fire, graph_factory=_live_graph)
+        if fleet.action != OFF:
+            _print(fleet.line())
+            fire = replace(fire, fleet=fleet)
         failed = record_from_env(fire, ended_at=_now(), graph_factory=_live_graph)
         if failed:
             print(failed, file=sys.stderr)
@@ -55,10 +63,14 @@ def main(argv: list[str] | None = None) -> int:
         now=datetime.now(tz=UTC), graph_factory=_live_graph, port_factory=_telegram
     )
     if line:
-        print(line, file=sys.stderr if line.startswith("error") else sys.stdout)
+        _print(line)
     return status


+def _print(line: str) -> None:
+    print(line, file=sys.stderr if line.startswith("error") else sys.stdout)
+
+
 def _dispatch(argv: list[str] | None) -> tuple[int, Fire | None]:
     """Run one scheduled dispatch attempt; return its status and what it did."""
     parser = argparse.ArgumentParser(description="scheduled graph-pull dispatcher")
diff --git a/uv.lock b/uv.lock
index eed0641e..548c39ba 100644
--- a/uv.lock
+++ b/uv.lock
@@ -3715,7 +3715,7 @@ wheels = [

 [[package]]
 name = "trading-agents"
-version = "0.135.0"
+version = "0.136.0"
 source = { virtual = "." }
 dependencies = [
     { name = "cryptography" },
````

---

## Appendix C — the 28 breaks, as exact replacements

Each break replaces the first text with the second in the file named, once (⏎ marks a line break; a cell's leading spaces are part of the text, as the file has them); the named test must then fail. Restore with `git checkout -- <file>` before the next. The planner's script (`s302_breaks.py`, kit `wq131a-2026-12-05/`) applies exactly these, byte for byte, and runs the named test after each.

| # | File | Replace | With | Must fail |
| --- | --- | --- | --- | --- |
| B1 | `orchestration/fleet_sleep.py` | `WINDOW_START <= tick < WINDOW_END` | `WINDOW_START <= tick <= WINDOW_END` | S1 |
| B2 | `orchestration/fleet_sleep.py` | `WINDOW_END = time(23, 30)` | `WINDOW_END = time(23, 40)` | F4 |
| B3 | `orchestration/fleet_sleep.py` | `return "stop" if done and WINDOW_START` | `return "stop" if WINDOW_START` | G3 |
| B4 | `orchestration/fleet_sleep.py` | `order = list(apps) if verb == "start" else list(reversed(apps))` | `order = list(apps)` | S2 |
| B5 | `orchestration/fleet_sleep.py` | `order = list(apps) if verb == "start" else list(reversed(apps))` | `order = list(reversed(apps))` | S3 |
| B6 | `orchestration/fleet_sleep.py` | `elif status != source or not port.act(app, verb):` | `elif not port.act(app, verb):` | S4 |
| B7 | `orchestration/fleet_sleep.py` | `error = error or str(exc)` | `error = str(exc)` | S5 |
| B8 | `orchestration/fleet_sleep.py` | `return f"error {text} ({self.error})" if self.failed else text` | `return f"{text} ({self.error})" if self.failed else text` | F2 |
| B9 | `orchestration/fleet_sleep_guard.py` | `        or fire.listened is not None  # it stayed on the bot until the next tick` | nothing | G1 |
| B10 | `orchestration/fleet_sleep_guard.py` | `        or fire.as_of != fire.started_at.astimezone(UTC).date()` | nothing | G1 |
| B11 | `orchestration/fleet_sleep_guard.py` | `        or not env.get("POSTGRES_DSN")` | nothing | G1 |
| B12 | `orchestration/fleet_sleep_guard.py` | `if decide_scheduled_run(fire.as_of).action == "skip": ⏎             return True` | `if decide_scheduled_run(fire.as_of).action == "skip": ⏎             return False` | G4 |
| B13 | `orchestration/fleet_sleep_guard.py` | `"Snapshot" in walk_chain(graph, fire.run_id)` | `"MonitorRun" in walk_chain(graph, fire.run_id)` | G3 |
| B14 | `orchestration/fleet_sleep_guard.py` | `return graph is not None and` | `return graph is None or` | G6 |
| B15 | `orchestration/fleet_sleep_guard.py` | `if result.failed and graph is not None:` | `if result.failed and graph is None:` | G7 |
| B16 | `orchestration/fleet_sleep_guard.py` | `f"fleet {result.action} failed on {result.failed} apps: {result.error}"` | `f"fleet {result.action} failed on {result.failed} apps"` | G7 |
| B17 | `orchestration/fleet_arm.py` | `if exc.code == BUSY and request.get_method() == "POST":` | `if exc.code == BUSY:` | A4 |
| B18 | `orchestration/fleet_arm.py` | `APP_NAME = re.compile(r"^[a-z][a-z0-9-]{0,30}[a-z0-9]$")` | `APP_NAME = re.compile(r"^[a-z][a-z0-9/-]{0,30}[a-z0-9]$")` | A7 |
| B19 | `orchestration/fleet_arm.py` | `_RESOURCE = "https://management.azure.com/"` | `_RESOURCE = "https://api.loganalytics.io"` | A1 |
| B20 | `orchestration/fleet_arm.py` | `API_VERSION = "2024-03-01"` | `API_VERSION = "2023-05-01"` | A1 |
| B21 | `orchestration/dispatch_fire.py` | `        props["fleet_busy"] = fire.fleet.busy` | nothing | F1 |
| B22 | `scripts/dispatch_scheduled_run.py` | `            fire = replace(fire, fleet=fleet)` | nothing | F1 |
| B23 | `infra/deploy-agents.ps1` | `  "Microsoft.App/containerApps/stop/action" ⏎ )` | `  "Microsoft.App/containerApps/stop/action", ⏎   "Microsoft.App/containerApps/write" ⏎ )` | F5 |
| B24 | `infra/deploy-agents.ps1` | `if ($roleOk -and $held -ne "1") {` | `if ($held -ne "1") {` | F5 |
| B25 | `infra/deploy-agents.ps1` | `  Enable-ContainerSensor \| Out-Null ⏎   # ...and the fleet's sleep, on the identity the sensor step assigned (DL-338). ⏎   Enable-FleetSleep \| Out-Null` | `  Enable-FleetSleep \| Out-Null ⏎   Enable-ContainerSensor \| Out-Null` | F6 |
| B26 | `infra/deploy-agents.ps1` | `  @($SLEEP_SCOPE_ENV, $SLEEP_APPS_ENV) +` | nothing | F6 |
| B27 | `orchestration/Dockerfile` | `COPY orchestration/fleet_arm.py orchestration/fleet_arm.py` | nothing | F7 |
| B28 | `orchestration/packs/trading_graph_vocabulary.json` | `      "fleet_error",` | nothing | F7 |

## Planner's verification — 2026-12-05

Kit OneDrive `wq131a-2026-12-05/s302/`.

- **Blobs:** each of the 16 production files on `8dceb445` equals `proto-s302` `4a88232a`; only the six test files and two docs differ.
- **Breaks:** `s302_breaks.py` against the builder's tests: 28 of 28 red, the tree clean after (`s302_breaks_8dceb445.txt`).
- **The planner's tests in place:** 71 passed on the builder's code (`planner_tests_8dceb445.txt`).
- **`make ci`:** exit 0, all 16 steps; 5,628 passed, 8 skipped, 100.00 %; the dependency audit clean but the one accepted advisory (`make_ci_8dceb445.txt`).
- **Gate:** `make gate-ran` from `../ta-s302`: GATE PROVEN for `8dceb445a727eb73e7f7923a92e7213566a77afe` (CI, CodeQL, Security Findings, attempt 1).
- **CodeQL:** 144 open on the branch against 142; the two added are note-level `py/ineffectual-statement` on `orchestration/fleet_arm.py` lines 46 and 50, the `...` bodies of the `FleetPort` Protocol (the class S300 accepted); 0 errors (`codeql_open_sprint302.txt`, now the baseline).
- **F1:** `standin_s302.ps1` on merged `main`: the same lines as the prototype's run but the temp file's name and the order of the role JSON's keys; two runs on the same merged tree give two orders (the role is an unordered `@{}`), and Azure reads the keys by name (`f1_302_8dceb445.txt`). PASS.
- **Deploy:** DEPLOYED 2026-12-05 on the operator's word, 18:10 to 18:30 AEDT: the build was first red 15 of 15 at the Trivy step on two new OpenSSL QUIC CVEs in the DHI base, accepted until 2026-12-19 by `chore-trivy-openssl-quic` (`77cdf2fd`, GATE PROVEN, no bump, [DL-339](../design-log.md)); images `s302` built from `77cdf2fd` (run 47493572558, 15 of 15); `vocabulary` [OK] on 16 apps and both jobs; `fleet-sleep` [OK] (the role holds read, start and stop only, assigned on the group, `FLEET_SLEEP_SCOPE` and `FLEET_SLEEP_APPS` the 16 apps, master first, read back); `dispatcher-cron` alone on `s302`, its cron, timeout, retry and resources unchanged; the 16 apps stay on `s291`, `status-cron` on `s301`; F2 owed on the first weekday night, 2026-12-07 22:50 UTC (2026-12-08 09:50 AEDT). Kit `s302/deploy_*.txt`, `dispatcher_cron_before.json`, `dispatcher_cron_after.json`.
- **F2: VERIFIED FAILING** on `sched-2026-12-07` (read 2026-12-08, kit `wq131b-2026-12-08/`): the run went normally, and the fires of 22:50, 23:00, 23:10 and 23:20 UTC each printed `error fleet stop: 0 stopped, 0 already, 0 busy, 16 failed (415)` and wrote one `fleet_sleep` `Fault`; nothing slept, nothing else changed (`DSP-FAIL-07` held). Cause: urllib labels the POST's empty body `application/x-www-form-urlencoded` and ARM refuses it; this sprint's probe drove ARM with `az rest`, which labels JSON. The fix is [S304](sprint-304-the-fleets-stop-and-start-are-labelled-json.md) ([DL-341](../design-log.md)).
