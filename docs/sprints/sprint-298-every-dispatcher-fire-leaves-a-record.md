<!-- Agent: planning | Role: sprint handover -->
# Sprint 298 — every dispatcher fire leaves a record of what it did

**Phase:** Etalon-first continuous improvement (DL-19)
**Branch:** `sprint-298-every-dispatcher-fire-leaves-a-record`
**Status:** MERGED 2026-12-03 — `0.134.00`, fast-forwarded to `db3570ef`, tag `v0.134.00`, GATE PROVEN; F1 PASS; deployed 2026-12-03 (the vocabulary, then the dispatcher job alone on `s298`); F2 PASS 2026-12-04 (`sched-2026-12-03`)
**Version:** `0.134.00`
**Effort:** M
**Decisions:** [DL-334](../design-log.md) (this sprint's eight decisions, made and measured) · [work-queue 131](../work-queue.md)

> **Why this bump kind.** A feat: a new graph record (`DispatchFire`) that every dispatcher fire writes,
> and a new reading of it on the dashboard's cron stage. Two dispatcher clauses and one surfaces clause
> are added. MINOR.

---

## 🔴 MUST RULE — read the laws for every element you touch, BEFORE you write any code

**This is a gate, not advice. Do not open an editor until step 1 is done.**

| Location | What lives there | How to treat it |
| --- | --- | --- |
| `orchestration/laws/dispatcher/laws.md` | The dispatcher's **locked constitution** (`DSP`, v1.10) | **This sprint is its law cycle to v1.11**, written in full in Appendix B: `DSP-OBS-05` and `DSP-FAIL-05` added; the purpose line, `DSP-IDN-03`'s scope and `CAP` amended. Apply it; do not write your own |
| `orchestration/laws/dispatcher/test-plan.md` | Which `DSP` clauses are proven, by which tests | Appendix B adds two rows and amends `DSP-IDN-03`'s description; the rows name **your** tests, so the names in the Test plan are binding |
| `surfaces/laws/laws.md`, `surfaces/laws/test-plan.md` | The surfaces' constitution (`SRF`, v1.9) | **Law cycle to v1.10** in Appendix B: `SRF-OUT-10` added, with its row |
| `docs/laws/ledger.md`, `docs/laws/INDEX.md` | The rollups | Appendix B moves the dispatcher to v1.11, `51 / 54`, and the surfaces to v1.10, `33 / 40` |
| `docs/laws/conventions.md` | Module headers, test docstrings, clause citations | Binds every new file and every test docstring |
| `docs/laws/drift-register.md` | Where a law found wrong or silent is recorded | The one law-adjacent file you may append to; this sprint expects no row |

Binding, unchanged: **`DSP-TRG-04`** (every fire runs the sensor once, after its dispatch, whatever
happened), **`DSP-OBS-04`** (each fire's line says what it did and why), **`DSP-TRG-05`** (a held fire
listens), **`DSP-SEC-02`** (no amount in the job's output or a fault), **`DSP-FAIL-04`** (the sensor fails
only into its own records), **`SRF-OUT-04`** (the operator's time, 24-hour), **`SRF-OUT-05`** (no sprint
ids on the dashboard). Added: **`DSP-OBS-05`** (the record), **`DSP-FAIL-05`** (how it fails),
**`SRF-OUT-10`** (the cron stage reads it).

### The rule

1. **Before writing code**, read `orchestration/laws/dispatcher/laws.md` and its `test-plan.md`,
   `surfaces/laws/laws.md` and its `test-plan.md`, [`docs/laws/conventions.md`](../laws/conventions.md)
   and [`docs/laws/drift-register.md`](../laws/drift-register.md), whole, and DL-334 in
   `docs/design-log.md`.
2. **Answer the law-cycle question** (answered below; confirm it) and **write the Law reading record**
   (at the bottom) before your first change.
3. **If a law contradicts this spec, STOP and report.**
4. **If a law is silent** where you needed a decision, record it and add a `drift-register.md` row.
5. Every test for behaviour a clause governs **cites the clause ID in its docstring** (conventions §3).

### The law-cycle question — answered

> **Does this sprint change any file in `contracts/`, or add a guarantee an agent did not previously
> make?**

No `contracts/` change. **Yes, new guarantees**: every fire leaves one `DispatchFire` record of what it
did (`DSP-OBS-05`); that record fails only into a `Fault` and a line, never changing the fire
(`DSP-FAIL-05`); the dashboard's cron stage reads the run's records (`SRF-OUT-10`). The clauses, the
amended purpose line, `DSP-IDN-03` and `CAP`, the test-plan rows and both rollups are written in full in
Appendix B: dispatcher `49 / 52` → `51 / 54`, surfaces `32 / 39` → `33 / 40`.

### Element → law map

| Element you will touch | Law file(s) to read first | Why it binds |
| --- | --- | --- |
| `orchestration/dispatch_fire.py` (new: the record) | dispatcher `laws.md` + `test-plan.md`; conventions | `DSP-OBS-05`, `DSP-FAIL-05`, `DSP-SEC-02`, `DSP-IDN-03` |
| `scripts/dispatch_scheduled_run.py` (the job's entrypoint) | the same | `DSP-OBS-05`, `DSP-TRG-04`, `DSP-OBS-04`, `DSP-TRG-05` |
| `orchestration/packs/trading_graph_vocabulary.json`, `orchestration/Dockerfile` | the same; DL-303 (the vocabulary deploy) | `CAP`; the guard refuses a label it does not declare |
| `surfaces/dashboard/projections_fires.py` (new), `projections_fleet.py` | surfaces `laws.md` + `test-plan.md` | `SRF-OUT-10`, `SRF-OUT-04`, `SRF-OUT-05` |
| `tests/test_container_sensor_script.py`, `orchestration/tests/test_dispatcher_capability.py` (amended) | dispatcher book | `DSP-TRG-04`, `CAP` |

⚠️ **The record never changes the fire.** Whatever happens to the record, the fire's printed lines, its
exit code and the sensor after it are exactly as before (`DSP-FAIL-05`). If a test shows otherwise, stop
and report.

---

## Goal

Every dispatcher fire leaves one `DispatchFire` node in the graph saying what it did (skipped, placed,
already-placed, held and what its listening heard, or failed with an error word), keyed by its start in
UTC; and the dashboard's cron stage shows, after Azure's execution, how many fires the run had, the one
that placed it in the operator's time, and how many failed.

## Why (context)

The job fires twelve times a weekday night. What each fire did is printed in one line that lives only in
Log Analytics, which only an `az` reader sees. The graph holds the run's `RunRequest`, a `RunHold` when
one held, and the sensor's read per fire, but nothing of the eleven fires that placed nothing, of a fire
that failed, or of when the placing fire ran. The dashboard's cron stage shows only Azure's latest
execution, and *"Azure job data unavailable"* when Azure cannot be read. Work-queue 131 has carried this
since S285 (2026-10-21): *"a fire that does nothing leaves no record the dashboard can show."*

### Measured, 2026-12-02 — read these before designing

Kit OneDrive `trading-agents-data/wq131fire-2026-12-02/` (outside the repository; the planner's).

| Claim | Value | How it was measured |
| --- | --- | --- |
| Fires a night, and what they print | 12 every weekday night from 2026-11-17 to 12-01; ten nights read 3 `skipped … before the placing window`, 1 `placed NYSE trading session`, 8 `already-placed`; 2026-11-26 (Thanksgiving) 12 `skipped … is not a NYSE trading session`; 0 lines on stderr | *[measured 2026-12-02]* `measure/fire_lines.kql` (read-only Log Analytics, 15 days) and `measure/fire_nights.py` |
| When a fire's line lands | 24 to 52 s after its tick | *[measured 2026-12-02]* the same |
| The job already writes one node a fire through the guard | 420 `ContainerSensorRead`, exactly 12 on every weekday night since 2026-11-10 | *[measured 2026-12-02]* `measure/sensor_reads_per_night.py`, read-only on the live graph |
| What the graph holds of holds and faults | 0 `RunHold`, 0 `RunHoldAnswer`, 6,513 `Fault` | *[measured 2026-12-02]* the same |
| Every exit of a fire | calendar window exceeded → exit 1 before anything; a skip → its line, exit 0, before any graph; no `POSTGRES_DSN` → exit 1; a dispatch → its line, a held run listens; an exception → its type on stderr, exit 1; the sensor after whichever | *[measured, read whole]* `scripts/dispatch_scheduled_run.py` |
| A label the vocabulary does not declare is refused | `VocabularyError` from the guarded store | *[measured, read]* `kernel/graph_guarded.py`; the prototype's refused-record test |
| The encoded vocabulary fits the deploy's call | `GRAPH_VOCABULARY_B64` 18,156 → 18,516 characters, under `CreateProcess`'s 32,767 (DL-85) | *[measured 2026-12-02]* base64 of the pack file before and after |
| The dashboard's cron stage today | Azure's latest execution (`start_time - status`), `good` or `crit`, or *"Azure job data unavailable"* and `idle`; in `projections_fleet.py`, **195 lines** | *[measured, read whole]* `surfaces/dashboard/projections_fleet.py` |
| The dashboard has no image | it runs from the operator's checkout; no `Dockerfile` under `surfaces/` | *[measured 2026-09-20, DL-176-to-223 archive; re-read 2026-12-02]* |
| A new module the entrypoint imports needs a `COPY` | `test_dispatcher_image_copies_everything_its_entrypoint_imports` fails without it | *[measured 2026-12-02]* red on the prototype until the line was added |

---

## Scope — and what is deliberately NOT here

In: a new module `orchestration/dispatch_fire.py`; the entrypoint builds one `Fire` on every exit that
has a date and records it after the dispatch and any listening, before the sensor; the label and its
twelve properties in the pack's vocabulary; the `COPY` line in `orchestration/Dockerfile`; a new module
`surfaces/dashboard/projections_fires.py` that the fleet panel's cron stage reads through; the law cycles
(dispatcher v1.11, surfaces v1.10); MINOR `0.134.00`.

### Out of scope (do NOT build this sprint)

- **A dashboard panel listing the fires.** The stage names the count, the placing fire and the failures.
- **Anything in `orchestration/scheduled_dispatch*.py`, `hold_listener.py`, `container_sensor*.py` or
  `kernel/`.** The record is built from what they already return.
- **Retrying a record that was not written**, or failing the fire over it.
- **The deploy.** The vocabulary, then the dispatcher's image, each on the operator's word.

### The road not taken (LAW-06)

- **Writing the record inside `dispatch_with_human_answer`.** Ruled out: it sees neither the calendar's
  skip (which returns before any graph), nor an exception, nor the listening.
- **Adding the action to the sensor's `ContainerSensorRead`.** Ruled out: another clause's record, and the
  sensor reads nothing where its workspace is not set.
- **The dashboard querying Log Analytics for the lines.** Ruled out: an `az` reader in the dashboard, and
  the lines are text, not a record.
- **A key by tick or by run.** Ruled out: two fires on one tick, or a run's twelve fires, would merge.
- **An edge to the `RunRequest`.** Ruled out: a skipped fire has none; the dashboard needs only `run_id`.
- **The printed line verbatim as the record.** Ruled out: text where fields serve; and a failure's message
  could carry what `DSP-SEC-02` keeps out.
- **A skipped fire as a warning on the stage.** Ruled out: three are normal every night, twelve on a holiday.

---

## The design decisions — made, and recorded in DL-334

D1 the record is written by the job's entrypoint, after the dispatch and any listening, before the
sensor, through a new module · D2 one `DispatchFire` node a fire, keyed by its start in UTC to the second
· D3 it holds words and counts; a failed fire's reason is an error word, never a message · D4 the record
never changes the fire: no `POSTGRES_DSN`, no record; a failure is one line and, for a refused write, one
`Fault` · D5 the vocabulary declares the label and its twelve properties, and deploys first · D6 the
dashboard's cron stage reads the run's fires, in a new module · D7 law cycles dispatcher v1.11 and
surfaces v1.10, MINOR · D8 the deploy: the vocabulary, then the dispatcher retag; the dashboard needs
none. Read DL-334 for each one's reason and what it ruled out.

---

## Blast radius — measured 2026-12-02

| What | Detail |
| --- | --- |
| Files changed | New `orchestration/dispatch_fire.py` (158 lines), `surfaces/dashboard/projections_fires.py` (84); `scripts/dispatch_scheduled_run.py` (154 → 167), `surfaces/dashboard/projections_fleet.py` (195 → 183, two helpers move out); `orchestration/Dockerfile` (one line), the pack's vocabulary; both law books, both test plans, `docs/laws/ledger.md`, `docs/laws/INDEX.md`; one line each in `pyproject.toml` and `uv.lock`. Tests: four new files, two amended (Test plan). This spec; `docs/sprints/README.md` |
| Agents affected | none. The dispatcher job (`orchestration`) and the dashboard (`surfaces`, run from the checkout) |
| Contract change? | no |
| Graph vocabulary change? | **yes**: label `DispatchFire` and its twelve properties. Deploy it before the dispatcher's image (D5) |
| New env keys / tunables | none |
| Deploy implication | the dispatcher image gains a module. On the operator's word: `deploy-agents.ps1 vocabulary` first (a new revision of the master, the 15 apps and the job), then the dispatcher retag; it can be the retag S296's F1 waits for. A skipped fire with a graph now opens one connection to write its record: three a normal night, twelve on a holiday |
| Rollback | revert the commit; after a deploy, retag the dispatcher job back. The `DispatchFire` nodes already written stay, read by nothing |

---

## Steps, in order

1. **Read the laws** (MUST RULE above) and write the Law reading record.
2. **Write the four test files of the Test plan and amend the two tests**, then run, on the unchanged
   production files:
   `uv run --no-sync pytest tests/test_dispatch_fire_script.py orchestration/tests/test_dispatch_fire.py surfaces/tests/test_dashboard_fires.py orchestration/tests/test_dispatcher_capability.py tests/test_container_sensor_script.py --no-cov -q -p no:cacheprovider --continue-on-collection-errors`.
   Paste the output. On the planner's dry run: **4 failed, 3 passed, 4 errors**.
3. **Apply Appendix B**, exactly, and check the fourteen blob ids it gives.
4. **Run the same command again: 23 passed.**
5. **Prove the guards can fail (DL-70):** the 25 breaks of Appendix C, one at a time, each red on the
   test named for it, each restored before the next.
6. **`make ci` green**, every step of the `ci:` target (count them from the `Makefile`),
   **redirected to a file, never piped**.
7. **Fill the handback sections** at the bottom of this file.

---

## Test plan

Four new files and two amended tests, under **exactly these names**: the planner's break script and the
test-plan rows (Appendix B) judge by them. Each new file's docstring declares `Agent:` (`tooling` under
`tests/`, `orchestration` or `surfaces` under theirs), a `Role:` and `External I/O: none` (or what it
replaces in-process). No test makes a network call, sleeps, or reads an actual `.env`.

**`tests/dispatch_fire_fakes.py`** (new; no tests of its own) provides:

- `DAY = date(2026, 12, 1)`, `WEEKEND = date(2026, 7, 4)`, `RUN = "sched-2026-12-01"`,
  `HOLIDAY = "2026-07-04 is not a NYSE trading session"`, `BASE` = the set `run_id`, `as_of`, `tick`,
  `started_at`, `ended_at`, `action`, `reason`, `failures`, `status`, and `VOCABULARY`, the path of
  `orchestration/packs`.
- `at(hour, minute, second, day=DAY)`: that time in UTC.
- `fire(monkeypatch, capsys, graph, start, *, as_of=DAY, bot=None, sensor=None, broken=False)`: runs
  the real `scripts/dispatch_scheduled_run.main(["--as-of", as_of.isoformat(), "--env-file", "none"])`
  once and returns `(status, stdout, stderr)`. It sets `POSTGRES_DSN` to a synthetic value and patches,
  on the script module: `_live_graph` to return `graph`; `_telegram` to return a
  `TelegramClient(api_token=TEST_BOT_VALUE, chat_id="42", sender=bot or FakeBot())` (both from
  `orchestration/tests/hold_drill_fakes.py`), or to raise `RuntimeError("synthetic text 123.45")` when
  `broken`; `_now` to return `start` plus the bot's `elapsed()` seconds; `sense_from_env` to `sensor`,
  or to a function returning `""`.
- `fire_records(graph)`: the graph's `DispatchFire` nodes sorted by key, each as its props plus `key`.

**`tests/test_dispatch_fire_script.py`** (new, 5 tests, 6 cases): through the real entrypoint.

| # | Test | Cites | Must prove |
| --- | --- | --- | --- |
| S1 | 🎯 `test_every_fire_leaves_one_record_of_what_it_did` | DSP-OBS-05, DSP-OBS-04 | One `InMemoryGraphStore` with a passing preflight checked at 22:25:00 (`preflight(graph, passed=True, checked_at=…)`, `orchestration/tests/scheduled_dispatch_human_helpers.py`). Four fires, each returning `(0, "<action> sched-<as_of> reason=<reason>\n", "")`: `WEEKEND` at 22:00:26 (`skipped`, `HOLIDAY`); `DAY` at 22:10:26 (`skipped`, `before the placing window, 22:30 to 23:10 UTC`); 22:30:26 (`placed`, `NYSE trading session`); **22:41:05** (`already-placed`, `placed by an earlier fire`). The records' keys are `dispatch-fire:2026-07-04T22:00:26Z`, `…2026-12-01T22:10:26Z`, `…T22:30:26Z`, `…T22:41:05Z`, and each record equals exactly: `run_id`, `as_of` (ISO), `tick` (`22:00`, `22:10`, `22:30`, **`22:40`**), `started_at` and `ended_at` both the start's `isoformat(timespec="seconds")`, `action`, `reason`, `failures` 0, `status` 0, and `key` |
| S2 | `test_a_held_fire_records_what_its_listening_heard`, parametrized `pressed` True / False | DSP-OBS-05, DSP-TRG-05 | A failing preflight at 22:25:00 with failures `("transient:execution:alpaca-broker:TimeoutError",)`; the bot `FakeBot(operator={RUN: ("run_now", 40)})` when pressed, else `FakeBot()`; a fire at 22:30:20: status 0, stderr empty, stdout exactly `held sched-2026-12-01 reason=failing failures=1` then `listened 40 s: answered, placed NYSE trading session` (pressed) or `listened 550 s: no answer`. The one record's fields are `BASE` plus `listened_seconds` and `listen_outcome`, plus `listen_action` only when pressed; `action` `held`, `reason` `failing`, `failures` 1; `listened_seconds` and `listen_outcome` as printed; `listen_action` `placed` when pressed, absent otherwise; `ended_at` is 22:30:20 plus the seconds |
| S3 | `test_a_failed_fire_is_recorded_with_its_error_word_only` | DSP-OBS-05, DSP-SEC-02 | `broken=True` at 22:30:26: `(1, "")` and stderr exactly `error scheduled dispatcher failed: RuntimeError\n`; then `as_of` 2099-01-05 at 22:30:40 that day: status 1. Two records: `failed`, `RuntimeError`, `status` 1, `run_id` `RUN`; then `failed`, `calendar-window-exceeded`, `status` 1, `run_id` `sched-2099-01-05`. `synthetic` appears in neither (`json.dumps` of both) |
| S4 | 🎯 `test_a_record_the_graph_refuses_is_one_fault_and_the_fire_is_unchanged` | DSP-FAIL-05 | The pack's vocabulary file with `DispatchFire` taken out of `labels` and `properties`, through `GuardedGraphStore(inner, Vocabulary.from_mapping(declared), writer="dispatcher")`; a sensor that notes `inner`'s `Fault` count and returns `container-sensor read 0 rows: 0 new events, 0 alarms, told 0`. A `WEEKEND` fire at 22:00:26: status 0; stdout exactly the skip line then the sensor's line; stderr exactly `error fire record not written: VocabularyError\n`; no `DispatchFire` in `inner`; exactly one `Fault`, `capability` `dispatch_fire`, `message` `dispatcher fire not recorded: VocabularyError`; the sensor saw that one `Fault` |
| S5 | `test_the_record_comes_after_the_dispatch_and_before_the_sensor` | DSP-OBS-05, DSP-TRG-04 | A sensor that notes the graph's `DispatchFire` count; a `WEEKEND` fire at 22:00:26: status 0, stdout ends with the sensor's line, and the sensor saw 1 |

**`orchestration/tests/test_dispatch_fire.py`** (new, 4 tests). `START` = 2026-12-01 22:30:26 UTC, `END` =
22:31:06; `PLACED = ScheduledDispatchResult("placed", RUN, "NYSE trading session")`; `HELD` the same with
action `held`, `readiness_state="failing"`, `failures=("a", "b")`;
`HEARD = Listened(40, "answered, placed NYSE trading session", PLACED)`; a synthetic DSN mapping.

| # | Test | Cites | Must prove |
| --- | --- | --- | --- |
| U1 | `test_no_graph_means_no_record_and_no_line` | DSP-FAIL-05 | `record_from_env(fire_of(START, DAY, PLACED), ended_at=END, graph_factory=<notes each call>, environ={})` is `None` and the factory was never called |
| U2 | 🎯 `test_a_graph_that_cannot_be_built_or_refuses_everything_leaves_one_line` | DSP-FAIL-05 | With `failed_fire(START, DAY, "RuntimeError")` and the DSN: a factory raising `OSError("synthetic dsn text")` → `error fire record not written: OSError`; a graph whose `merge_node` raises `RuntimeError` and whose `close` raises `OSError` → `error fire record not written: RuntimeError`, no `Fault` in it, stderr exactly `error fire record close: OSError\n`; a graph that writes but whose `close` raises `OSError` → `None`, one `DispatchFire` in it, stderr exactly `error fire record close: OSError\n` |
| U3 | `test_the_pack_vocabulary_declares_exactly_what_a_record_can_hold` | DSP-OBS-05 | The pack's vocabulary file lists `DispatchFire` in `labels`, and its property list, as a set, equals the keys of `fire_props(fire_of(START, DAY, HELD, HEARD), END)`. Recording that fire through `GuardedGraphStore` over the pack's vocabulary (`writer="dispatcher"`) returns `None`, and the one node's props equal those props: `action` `held`, `reason` `failing`, `failures` 2, `listen_action` `placed` |
| U4 | `test_the_key_and_the_times_are_utc_to_the_second` | DSP-OBS-05 | A `Fire` whose start is `START` in `Australia/Melbourne`: `fire_key` gives `dispatch-fire:2026-12-01T22:30:26Z`; `fire_props` with `END` in Melbourne gives `tick` `22:30`, `started_at` `2026-12-01T22:30:26+00:00`, `ended_at` `2026-12-01T22:31:06+00:00`, `status` 0, `failures` 0, and no `listened_seconds` |

**`surfaces/tests/test_dashboard_fires.py`** (new, 5 tests). A helper merges a `DispatchFire` with
`run_id` (default `sched-2026-12-01`), `started_at` `2026-12-01T<hh:mm:ss>+00:00` and `action` (plus any
extra props). *A night*: `skipped` at 22:00:26, 22:10:27, 22:20:25; `placed` at 22:30:26; `already-placed`
at 22:40:31 and every ten minutes to 23:50:31 (eight); and one `placed` at 22:30:30 for
`sched-2026-11-30`. `OK` = `{"start_time": "2026-12-01T22:30:12Z", "status": "Succeeded"}`, `FAILED_JOB`
the same with `Failed`; settings are `surfaces/tests/test_dashboard_costs.py::_settings()`.

| # | Test | Cites | Must prove |
| --- | --- | --- | --- |
| D1 | 🎯 `test_the_cron_stage_names_the_fires_and_the_one_that_placed_the_run` | SRF-OUT-10, SRF-OUT-04 | Through `fleet_projection(graph, FakeAzureReader(), _settings(), RUN)`'s first stage, on a graph with the run placed (`place_run_request`): after *a night*, `detail` is the detail before it plus ` · 12 fires · placed at 09:30 Melbourne`; status `good` before and after |
| D2 | `test_a_press_heard_while_listening_names_the_fire_that_placed_the_run` | SRF-OUT-10 | `cron_stage(graph, OK, True, RUN, _settings())`: `held` at 22:30:20 with `listen_action` `placed`, and `already-placed` at 22:40:31 → `("2026-12-01T22:30:12Z - Succeeded · 2 fires · placed at 09:30 Melbourne", "good")`; `held` at 22:30:20 with `listen_action` `skipped`, and `held` at 22:40:20 → `(… · 2 fires · held from 09:30 Melbourne", "good")` |
| D3 | `test_a_failed_fire_turns_a_good_stage_to_warn_and_keeps_a_failed_job` | SRF-OUT-10 | *A night* plus `failed` at 23:50:40: with `OK` the detail ends ` · 13 fires · placed at 09:30 Melbourne · 1 failed` and the status is `warn`; with `FAILED_JOB` the status is `crit` |
| D4 | `test_with_azure_unreadable_a_fire_that_placed_the_run_proves_the_stage` | SRF-OUT-10 | `cron_stage(graph, None, False, …)`: *a night* → `("Azure job data unavailable · 12 fires · placed at 09:30 Melbourne", "good")`; only `held` at 22:30:20 → `("Azure job data unavailable · 1 fire · held from 09:30 Melbourne", "idle")`; only `skipped` at 22:00:26 and 22:10:27 (a holiday) → `("Azure job data unavailable · 2 fires", "idle")` |
| D5 | `test_a_run_with_no_fire_record_reads_as_before_and_a_bad_time_is_left_out` | SRF-OUT-10 | Only another run's `placed` → `("2026-12-01T22:30:12Z - Succeeded", "good")`; then one record for the run with `started_at` `not a time` and `action` `placed` → `("2026-12-01T22:30:12Z - Succeeded · 1 fire · placed", "good")` |

**`tests/test_container_sensor_script.py`** (amended, two tests). In
`test_every_outcome_keeps_dispatch_order_and_status` the fake `dispatch` returns `(status, None)` and is
annotated `-> tuple[int, None]`. `test_unconfigured_weekend_stdout_is_unchanged` adds
`monkeypatch.delenv("POSTGRES_DSN", raising=False)` and its docstring becomes
`"""DSP-TRG-04 / DSP-OBS-05: with no sensor and no graph, only the skip prints."""` (the `DSP-OBS-05` row
cites it). Nothing else in the file changes.

**`orchestration/tests/test_dispatcher_capability.py`** (amended, one test). In
`test_every_fire_stays_inside_the_declared_capability`, import `failed_fire` and `record_safely` from
`orchestration.dispatch_fire`; add a `_Recording()` graph with `recording = True`, call
`record_safely(recorded, failed_fire(at(22, 50), DAY, "x"), ended_at=at(22, 51))` on it, and add it to
the graphs whose writes are checked against `CAP`; the docstring gains the sentence
`Every fire's record is declared too (DSP-OBS-05).` Nothing else in the file changes.

---

## Success factors

- [x] The fourteen files of Appendix B carry its blob ids.
- [x] Every exit of a fire that has a date leaves one record saying what its line says, keyed by its start in UTC: S1, S3, U4.
- [x] A held fire's record carries its listening, and the action an answer led to: S2, U3.
- [x] A failed fire's record holds an error word, never a message: S3.
- [x] A record that cannot be written changes nothing about the fire, and leaves one line (and one `Fault` for a refused write): S4, U1, U2.
- [x] The record is written before the sensor runs: S4, S5.
- [x] The pack's vocabulary declares exactly the record's properties; `CAP` declares the label: U3 and the capability test.
- [x] The cron stage reads the run's fires as `SRF-OUT-10` says: D1 to D5.
- [x] Laws dispatcher v1.11 and surfaces v1.10, both test plans and both rollups as Appendix B gives; `check_law_coverage` passes.
- [x] The four new test files exist under the names given; the red run was seen first, then the green run.
- [x] The law-cycle answer and the reading record are filled before the first change.
- [x] Each of the 25 breaks was planted, seen red on its named test, and restored.
- [x] Every module under 200 lines.
- [ ] `make ci` exit 0, 100.00 % coverage; a step the sandbox cannot run is named "not done".

---

## Traps

🪤 **Do not run `uv lock` or `uv sync`, in any form.** The lock changes in **one line**, given in
Appendix B (`0.133.2` → `0.134.0`, the lock's normalised form).

🪤 **Patch the entrypoint's own names** (`_live_graph`, `_telegram`, `_now`, `sense_from_env` on the
script module), never the modules they come from: S1 to S5 must run the real `main`.

🪤 **`POSTGRES_DSN` decides whether a record is written.** The fakes set it; the unconfigured-weekend
test must unset it, or it would open a graph. The root `conftest.py` loads a `.env` when one exists:
run with `PYTHON_DOTENV_DISABLED=1`, and your tree has none.

🪤 **S1's last fire starts at 22:41:05, not on a tick.** Its `tick` is `22:40`. A fire exactly on a tick
cannot tell the tick from the start's hour and minute.

🪤 **On the unchanged tree four files fail to collect** (each imports `orchestration.dispatch_fire`), and
`test_every_outcome_keeps_dispatch_order_and_status` fails in its four cases (the old `main` returns the
fake's tuple). That is the expected red; `--continue-on-collection-errors` lets the fifth file run.

🪤 **The test-plan rows name your tests.** A test the rows name that is renamed, or whose docstring does
not cite the row's clause, fails the law-coverage step.

🪤 **Apply the diff; do not retype.** The blob ids catch a single different byte.

🪤 **`ruff format` runs as a pre-commit hook.** Run `uv run --no-sync ruff format` on the test files
before committing. No new `# noqa` (the entrypoint's `E402` ones are existing and Appendix B's import
follows them).

🪤 **Every module under 200 lines, tests included.** One file holding S1 to S5 with their driver is over
200; hence `tests/dispatch_fire_fakes.py`.

🪤 **Paste step lines and verdicts into the Closeout, not the whole `make ci` log.**

---

## Guardrails (every sprint)

- No agent imports another agent; kernel imports nothing above it (`import-linter`). The dashboard
  already reads `orchestration` modules (`hold_answer_panel.py`); `projections_fires.py` reads
  `orchestration.dispatch_fire`'s two names only.
- Every module < 200 lines (warn at 150), tests included. No new `# noqa`.
  📌 Prototype sizes: `orchestration/dispatch_fire.py` **158**, `scripts/dispatch_scheduled_run.py`
  **167**, `surfaces/dashboard/projections_fires.py` **84**, `surfaces/dashboard/projections_fleet.py`
  **183**, `tests/dispatch_fire_fakes.py` **66**, `tests/test_dispatch_fire_script.py` **183**,
  `orchestration/tests/test_dispatch_fire.py` **156**, `surfaces/tests/test_dashboard_fires.py` **131**.
- Module docstring declares `Agent:` / `Role:` / `External I/O:`.
- No magic numbers in code.
- `make ci` **every step** green, **100.00 % coverage floor**. **Never measure the gate through a
  pipe.** Redirect to a file and read the file.
- Version bump of the kind named at the top, `uv.lock` staged with it, both from Appendix B.
- Secrets never through the worktree. The worktree has **no `.env`** and this sprint needs none; every
  DSN and credential in the tests is invented. **State which tree you ran in.**

---

## Sequencing after merge (the planner's)

1. The planner re-measures: the fourteen blobs against Appendix B; the planner's four test files and two
   amended tests run in place of the builder's; the break script against the builder's test files (25
   breaks); the branch pushed; **`make gate-ran` exits 0** from `../ta-s298`, its SHA checked against
   `git rev-parse HEAD`; the open CodeQL alerts set-diffed against the baseline of 139 (kit
   `wq145-2026-12-02/codeql_open_sprint297.txt`), **after the branch's CI has finished**.
2. Merge to `main`, tag `v0.134.00`. **Post-merge CodeQL** and the image build checked on `main`.
3. **F1, from the main checkout, $0, read-only, no operator needed:** (a) merged `main`'s fleet
   projection over the live graph for the latest run: the cron stage reads exactly as before (no record
   exists yet); (b) the job's deployed `GRAPH_VOCABULARY_B64` (read-only `az`) does not declare
   `DispatchFire`, merged `main`'s encoded vocabulary does and is 18,516 characters: the vocabulary must
   go first.
4. **The deploy, on the operator's word:** `deploy-agents.ps1 vocabulary`, then the dispatcher retag
   (which can carry S296 and S297, whose retag waits for S296's F1).
5. **F2, the first weekday night after both:** the run has 12 `DispatchFire` records whose actions match
   the job's 12 lines in Log Analytics and whose starts fall before each line; 0 `dispatch_fire` Faults;
   0 lines on stderr; the dashboard's cron stage reads `· 12 fires · placed at 09:30 Melbourne` (or what
   the night did). Work-queue 131's last leftover closes at F2.

---

## Handover — paste this to Codex

```text
You are building Sprint 298 in the worktree ../ta-s298, on the branch
sprint-298-every-dispatcher-fire-leaves-a-record. Never work on main.

Read docs/sprints/sprint-298-every-dispatcher-fire-leaves-a-record.md, whole, before anything else.
It is the spec, and its bottom sections are your handback. Every decision is made: Appendix B is the
whole production change (fourteen files, both law cycles included), and you write four test files
and amend two tests.

In order:
1. Read orchestration/laws/dispatcher/laws.md and test-plan.md, surfaces/laws/laws.md and
   test-plan.md, docs/laws/conventions.md and docs/laws/drift-register.md, and DL-334 in
   docs/design-log.md. Fill the Law reading record in the spec BEFORE any change. The law-cycle
   answer: Yes, new guarantees (DSP-OBS-05, DSP-FAIL-05, SRF-OUT-10 added; the dispatcher's purpose
   line, DSP-IDN-03 and CAP amended), written in full in Appendix B.
2. Write the test files of the Test plan: create tests/dispatch_fire_fakes.py,
   tests/test_dispatch_fire_script.py, orchestration/tests/test_dispatch_fire.py and
   surfaces/tests/test_dashboard_fires.py; amend the two tests in tests/test_container_sensor_script.py
   and the one in orchestration/tests/test_dispatcher_capability.py as described. Exactly the test
   names given; docstrings cite the clauses the tables give. Run
     uv run --no-sync pytest tests/test_dispatch_fire_script.py orchestration/tests/test_dispatch_fire.py surfaces/tests/test_dashboard_fires.py orchestration/tests/test_dispatcher_capability.py tests/test_container_sensor_script.py --no-cov -q -p no:cacheprovider --continue-on-collection-errors
   with PYTHON_DOTENV_DISABLED=1 on the unchanged production files, and paste the output into the
   Closeout. Expected: 4 failed, 3 passed, 4 errors.
3. Apply Appendix B: save its diff block to a file outside the repository's tracked files and run
   git apply on it. Then git hash-object on the fourteen files must print the fourteen blob ids
   Appendix B gives. Do NOT run uv lock or uv sync in any form.
4. Run the same pytest command again: 23 passed.
5. Plant the 25 breaks of Appendix C one at a time. Each must go red on the test named for it.
   Restore each with git checkout of that file before the next (commit your work first, or keep a
   copy, so the restore returns your built file).
6. Run uv run --no-sync ruff format on the test files, then make ci redirected to a file, and read
   the file. If a step cannot run in your sandbox (the dependency audit needs a network), say
   "not done" for that step and paste its lines.
7. Fill Test plan results, Closeout and Return notes; set Status to BUILT here and in this sprint's
   row of docs/sprints/README.md (the row's status cell must lead with BUILT). Commit on the branch
   if your sandbox lets you write the repository's git directory; if not, leave the tree
   uncommitted and say so.

DO NOT: run uv lock or uv sync; run any script outside pytest and make ci; make any network call;
run any az command or deploy-agents.ps1; change any file Appendix B does not name except the four new
test files, the two amended test files, this spec and docs/sprints/README.md; edit
orchestration/scheduled_dispatch*.py, hold_listener.py, container_sensor*.py or kernel/; add a
design-log entry; edit docs/STATE.md, docs/work-queue.md or docs/design-log.md; add entries to
.secrets.baseline; add a noqa; name a test constant *TOKEN* (ruff S105); paste a whole make ci log
into the spec; measure make ci through a pipe.

Traps: patch the entrypoint's own names (_live_graph, _telegram, _now, sense_from_env) so S1 to S5
run the real main; POSTGRES_DSN decides whether a record is written, so the unconfigured-weekend
test unsets it; S1's last fire starts at 22:41:05 so its tick (22:40) differs from its minute; four
test files fail to collect on the unchanged tree, which is the expected red; the test-plan rows name
your tests, so keep the names and cite the clauses; every module under 200 lines, tests included;
apply the diff, never retype; ruff format is a pre-commit hook.

Two tiers of trouble. A wrong path, count or command in this spec whose intent is plain: correct
it, go on, and record it in the Return notes. A blob id that does not match after a clean git
apply, a law that contradicts the spec, an existing test that fails, or a break that stays green:
STOP and report. State anything not done as "not done" or "verified failing". Never write a Result
for work you have not done.

Handback checklist, each answered in the Closeout:
 1. Law reading record filled before the first change; the law-cycle answer with its reason.
 2. Red output of step 2 pasted.
 3. The fourteen blob ids after git apply, as printed.
 4. Green output of step 4 pasted.
 5. git diff --stat against the base: exactly Appendix B's fourteen files, the four new test files,
    the two amended test files, this spec and docs/sprints/README.md.
 6. The 25 breaks, one line each: the test that went red, and restored.
 7. The line counts of the four changed or new modules and the four new test files.
 8. make ci: the file's path, the exit code, each step's verdict line, the pytest totals and
    coverage; every step not run named "not done".
 9. The tree the proofs ran in, and that it holds no .env.
10. Status BUILT in the spec and in the README row; committed or not, and the SHA if committed.
```

---

## Handback contract — MANDATORY

1. Fill the **Law reading record** *before* your first change.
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
| The record and the entrypoint | Dispatcher laws v1.10 and test-plan; conventions; drift-register; DL-334 | DSP-OBS-05 / DSP-FAIL-05 (authorized v1.11 amendment), DSP-TRG-04, DSP-OBS-04, DSP-TRG-05, DSP-SEC-02, DSP-IDN-03 | No; record after dispatch/listening, before sensor; preserve output/status. Read before source edits on clean base 18c5830f9b57784b4181664b214392a99eb33883. |
| The vocabulary and the image | Dispatcher laws and test-plan; conventions; drift-register; DL-334 | CAP, DSP-OBS-05, DSP-FAIL-05 | No; declare the label/properties and copy the module exactly as Appendix B. |
| The dashboard's cron stage | Surfaces laws v1.9 and test-plan; conventions; drift-register; DL-334 | SRF-OUT-10 (authorized v1.10 amendment), SRF-OUT-04, SRF-OUT-05 | No; read only, operator-local 24-hour time, preserve failed Azure execution. |

**Law-cycle question — does this sprint change `contracts/` or add a new guarantee?** Yes: new DSP-OBS-05, DSP-FAIL-05 and SRF-OUT-10 guarantees; amended dispatcher purpose, DSP-IDN-03 and CAP. No contracts change. Both full amendments are authorized in Appendix B.

**Contradictions found between a law and this spec:** none.

**Laws found silent where a decision was needed:** none beyond the three new guarantees already decided in DL-334 and supplied in Appendix B.

**Clauses that were ⬜ and are now proven:** none pre-existing. DSP-OBS-05, DSP-FAIL-05 and SRF-OUT-10 are new and proven; existing gray clauses remain gray.

---

## Test plan results — fill at handback

| Plan # | Final test name | File | Status | Clause(s) cited |
| --- | --- | --- | --- | --- |
| S1 | test_every_fire_leaves_one_record_of_what_it_did | tests/test_dispatch_fire_script.py | passed | DSP-OBS-05, DSP-OBS-04 |
| S2 | test_a_held_fire_records_what_its_listening_heard | tests/test_dispatch_fire_script.py | passed | DSP-OBS-05, DSP-TRG-05 |
| S3 | test_a_failed_fire_is_recorded_with_its_error_word_only | tests/test_dispatch_fire_script.py | passed | DSP-OBS-05, DSP-SEC-02 |
| S4 | test_a_record_the_graph_refuses_is_one_fault_and_the_fire_is_unchanged | tests/test_dispatch_fire_script.py | passed | DSP-FAIL-05 |
| S5 | test_the_record_comes_after_the_dispatch_and_before_the_sensor | tests/test_dispatch_fire_script.py | passed | DSP-OBS-05, DSP-TRG-04 |
| U1 | test_no_graph_means_no_record_and_no_line | orchestration/tests/test_dispatch_fire.py | passed | DSP-FAIL-05 |
| U2 | test_a_graph_that_cannot_be_built_or_refuses_everything_leaves_one_line | orchestration/tests/test_dispatch_fire.py | passed | DSP-FAIL-05 |
| U3 | test_the_pack_vocabulary_declares_exactly_what_a_record_can_hold | orchestration/tests/test_dispatch_fire.py | passed | DSP-OBS-05 |
| U4 | test_the_key_and_the_times_are_utc_to_the_second | orchestration/tests/test_dispatch_fire.py | passed | DSP-OBS-05 |
| D1 | test_the_cron_stage_names_the_fires_and_the_one_that_placed_the_run | surfaces/tests/test_dashboard_fires.py | passed | SRF-OUT-10, SRF-OUT-04 |
| D2 | test_a_press_heard_while_listening_names_the_fire_that_placed_the_run | surfaces/tests/test_dashboard_fires.py | passed | SRF-OUT-10 |
| D3 | test_a_failed_fire_turns_a_good_stage_to_warn_and_keeps_a_failed_job | surfaces/tests/test_dashboard_fires.py | passed | SRF-OUT-10 |
| D4 | test_with_azure_unreadable_a_fire_that_placed_the_run_proves_the_stage | surfaces/tests/test_dashboard_fires.py | passed | SRF-OUT-10 |
| D5 | test_a_run_with_no_fire_record_reads_as_before_and_a_bad_time_is_left_out | surfaces/tests/test_dashboard_fires.py | passed | SRF-OUT-10 |
| Sensor script (2 amended) | test_every_outcome_keeps_dispatch_order_and_status (4 cases); test_unconfigured_weekend_stdout_is_unchanged | tests/test_container_sensor_script.py | passed | DSP-TRG-04, DSP-IDN-05, DSP-FAIL-04; DSP-TRG-04, DSP-OBS-05 |
| Capability (amended) | test_every_fire_stays_inside_the_declared_capability | orchestration/tests/test_dispatcher_capability.py | passed | CAP, DSP-DEP-01 (partial), DSP-TRG-05, DSP-OBS-05 |

**Tests added beyond the plan:** none.

---

## Closeout — evidence

**Status:** BUILT

**Tree the proofs ran in (and `.env` present?):** C:\Users\yury_\Downloads\project\ta-s298; sprint-298-every-dispatcher-fire-leaves-a-record; no .env (checked before proofs). PYTHON_DOTENV_DISABLED=1, UV_NO_SYNC=1, UV_OFFLINE=1 for pytest.

**Result:** The real entrypoint records skips, placement, re-fires, held listening and failures before the sensor; the cron stage reads the selected run's records. All fourteen Appendix B blobs match; the focused suite passed 23 cases; all 25 prescribed breaks failed their named tests and were restored.

**Files changed:** Exactly the fourteen Appendix B files, four new test files, two amended test files, this spec and docs/sprints/README.md; see the base diff below.

**Proof — git diff --stat against base 18c5830f9b57784b4181664b214392a99eb33883:** (captured before embedding this output; the handback's own line count grows by this evidence.)

```text
 docs/laws/INDEX.md                                 |   4 +-
 docs/laws/ledger.md                                |   4 +-
 docs/sprints/README.md                             |   2 +-
 ...nt-298-every-dispatcher-fire-leaves-a-record.md | 290 +++++++++++++++++----
 orchestration/Dockerfile                           |   1 +
 orchestration/dispatch_fire.py                     | 158 +++++++++++
 orchestration/laws/dispatcher/laws.md              |  38 ++-
 orchestration/laws/dispatcher/test-plan.md         |   6 +-
 orchestration/packs/trading_graph_vocabulary.json  |  17 +-
 orchestration/tests/test_dispatch_fire.py          | 141 ++++++++++
 orchestration/tests/test_dispatcher_capability.py  |   7 +-
 pyproject.toml                                     |   2 +-
 scripts/dispatch_scheduled_run.py                  |  35 ++-
 surfaces/dashboard/projections_fires.py            |  84 ++++++
 surfaces/dashboard/projections_fleet.py            |  26 +-
 surfaces/laws/laws.md                              |  13 +-
 surfaces/laws/test-plan.md                         |   3 +-
 surfaces/tests/test_dashboard_fires.py             | 148 +++++++++++
 tests/dispatch_fire_fakes.py                       |  67 +++++
 tests/test_container_sensor_script.py              |   7 +-
 tests/test_dispatch_fire_script.py                 | 172 ++++++++++++
 uv.lock                                            |   2 +-
 22 files changed, 1120 insertions(+), 107 deletions(-)
```

**Design decisions:** recorded as [`DL-334`](../design-log.md) by the planner — eight decisions, each
with what it ruled out.

**Proof — the red run first:**

```text
..FFFF.                                                                  [100%]
=================================== ERRORS ====================================
_____________ ERROR collecting tests/test_dispatch_fire_script.py _____________
ImportError while importing test module 'C:\Users\yury_\Downloads\project\ta-s298\tests\test_dispatch_fire_script.py'.
Hint: make sure your test modules/packages have valid Python names.
Traceback:
..\..\..\miniconda3\Lib\importlib\__init__.py:88: in import_module
    return _bootstrap._gcd_import(name[level:], package, level)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
tests\test_dispatch_fire_script.py:18: in <module>
    from tests.dispatch_fire_fakes import (
tests\dispatch_fire_fakes.py:13: in <module>
    from orchestration.dispatch_fire import FIRE_LABEL
E   ModuleNotFoundError: No module named 'orchestration.dispatch_fire'
_________ ERROR collecting orchestration/tests/test_dispatch_fire.py __________
ImportError while importing test module 'C:\Users\yury_\Downloads\project\ta-s298\orchestration\tests\test_dispatch_fire.py'.
Hint: make sure your test modules/packages have valid Python names.
Traceback:
..\..\..\miniconda3\Lib\importlib\__init__.py:88: in import_module
    return _bootstrap._gcd_import(name[level:], package, level)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
orchestration\tests\test_dispatch_fire.py:19: in <module>
    from orchestration.dispatch_fire import (
E   ModuleNotFoundError: No module named 'orchestration.dispatch_fire'
___________ ERROR collecting surfaces/tests/test_dashboard_fires.py ___________
ImportError while importing test module 'C:\Users\yury_\Downloads\project\ta-s298\surfaces\tests\test_dashboard_fires.py'.
Hint: make sure your test modules/packages have valid Python names.
Traceback:
..\..\..\miniconda3\Lib\importlib\__init__.py:88: in import_module
    return _bootstrap._gcd_import(name[level:], package, level)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
surfaces\tests\test_dashboard_fires.py:16: in <module>
    from surfaces.dashboard.projections_fires import cron_stage
E   ModuleNotFoundError: No module named 'surfaces.dashboard.projections_fires'
_____ ERROR collecting orchestration/tests/test_dispatcher_capability.py ______
ImportError while importing test module 'C:\Users\yury_\Downloads\project\ta-s298\orchestration\tests\test_dispatcher_capability.py'.
Hint: make sure your test modules/packages have valid Python names.
Traceback:
..\..\..\miniconda3\Lib\importlib\__init__.py:88: in import_module
    return _bootstrap._gcd_import(name[level:], package, level)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
orchestration\tests\test_dispatcher_capability.py:20: in <module>
    from orchestration.dispatch_fire import failed_fire, record_safely
E   ModuleNotFoundError: No module named 'orchestration.dispatch_fire'
================================== FAILURES ===================================
________ test_every_outcome_keeps_dispatch_order_and_status[placed-0] _________
tests\test_container_sensor_script.py:87: in test_every_outcome_keeps_dispatch_order_and_status
    assert entrypoint.main([]) == status
E   assert (0, None) == 0
E    +  where (0, None) = <function main at 0x000001A89EAEA2A0>([])
E    +    where <function main at 0x000001A89EAEA2A0> = entrypoint.main
---------------------------- Captured stdout call -----------------------------
placed
container-sensor read 0 rows: 0 new events, 0 alarms, told 0
________ test_every_outcome_keeps_dispatch_order_and_status[skipped-0] ________
tests\test_container_sensor_script.py:87: in test_every_outcome_keeps_dispatch_order_and_status
    assert entrypoint.main([]) == status
E   assert (0, None) == 0
E    +  where (0, None) = <function main at 0x000001A89EAEA2A0>([])
E    +    where <function main at 0x000001A89EAEA2A0> = entrypoint.main
---------------------------- Captured stdout call -----------------------------
skipped
container-sensor read 0 rows: 0 new events, 0 alarms, told 0
_________ test_every_outcome_keeps_dispatch_order_and_status[held-0] __________
tests\test_container_sensor_script.py:87: in test_every_outcome_keeps_dispatch_order_and_status
    assert entrypoint.main([]) == status
E   assert (0, None) == 0
E    +  where (0, None) = <function main at 0x000001A89EAEA2A0>([])
E    +    where <function main at 0x000001A89EAEA2A0> = entrypoint.main
---------------------------- Captured stdout call -----------------------------
held
container-sensor read 0 rows: 0 new events, 0 alarms, told 0
________ test_every_outcome_keeps_dispatch_order_and_status[failed-1] _________
tests\test_container_sensor_script.py:87: in test_every_outcome_keeps_dispatch_order_and_status
    assert entrypoint.main([]) == status
E   assert (1, None) == 1
E    +  where (1, None) = <function main at 0x000001A89EAEA2A0>([])
E    +    where <function main at 0x000001A89EAEA2A0> = entrypoint.main
---------------------------- Captured stdout call -----------------------------
failed
container-sensor read 0 rows: 0 new events, 0 alarms, told 0
=========================== short test summary info ===========================
ERROR tests/test_dispatch_fire_script.py
ERROR orchestration/tests/test_dispatch_fire.py
ERROR surfaces/tests/test_dashboard_fires.py
ERROR orchestration/tests/test_dispatcher_capability.py
FAILED tests/test_container_sensor_script.py::test_every_outcome_keeps_dispatch_order_and_status[placed-0]
FAILED tests/test_container_sensor_script.py::test_every_outcome_keeps_dispatch_order_and_status[skipped-0]
FAILED tests/test_container_sensor_script.py::test_every_outcome_keeps_dispatch_order_and_status[held-0]
FAILED tests/test_container_sensor_script.py::test_every_outcome_keeps_dispatch_order_and_status[failed-1]
4 failed, 3 passed, 4 errors in 2.86s
```

**Proof — the green run:**

```text
.......................                                                  [100%]
23 passed in 2.54s
```

**Proof — fourteen git hash-object results after git apply:**

```text
8fafe8fd147c187ac120abddd9e569cf39335f9d  docs/laws/INDEX.md
ce2600400c8e2a539bf2c6e260c95e05a7e81b91  docs/laws/ledger.md
e34f473169f3b3d47992ed9bd240fe040aa54439  orchestration/Dockerfile
ca61c106591d959b4f56d8f1d1e7f3aa7eb6dd3d  orchestration/dispatch_fire.py
17f0f1faa239a30517ca2318b72dbe658ac23fa6  orchestration/laws/dispatcher/laws.md
498ea0424c93c0b05c6ed5aed0467e464f358852  orchestration/laws/dispatcher/test-plan.md
1663efb212071bbb59e8100645bd9184c99f2aa8  orchestration/packs/trading_graph_vocabulary.json
522177dbe78fb4ad89e47e36aee28eafd98a1d58  pyproject.toml
e4acfb0cb14acfa1fcbd51d4abe77a099c79dac0  scripts/dispatch_scheduled_run.py
406ac547f6b83b508b021fac34ed8b6e9e286d11  surfaces/dashboard/projections_fires.py
b48f8163c896296d03804b649d19da85549c4815  surfaces/dashboard/projections_fleet.py
265b106e2ccc6f0162d2a58e00adbd787bab6809  surfaces/laws/laws.md
39c1b8f874d46776a19a9f312e2c4c42549ea6ee  surfaces/laws/test-plan.md
5d3d78af8e1e98e9b48e77558447872182d99f8b  uv.lock
```

**Guards planted:** Appendix C's exact replacement per B1-B25, one at a time. Built restore point: 08b79997; each restored with git checkout before the next.

```text
B1: orchestration/tests/test_dispatch_fire.py::test_the_key_and_the_times_are_utc_to_the_second RED (exit 1); restored with git checkout.
B2: tests/test_dispatch_fire_script.py::test_every_fire_leaves_one_record_of_what_it_did RED (exit 1); restored with git checkout.
B3: tests/test_dispatch_fire_script.py::test_a_held_fire_records_what_its_listening_heard RED (exit 1); restored with git checkout.
B4: orchestration/tests/test_dispatch_fire.py::test_the_pack_vocabulary_declares_exactly_what_a_record_can_hold RED (exit 1); restored with git checkout.
B5: tests/test_dispatch_fire_script.py::test_a_held_fire_records_what_its_listening_heard RED (exit 1); restored with git checkout.
B6: tests/test_dispatch_fire_script.py::test_a_failed_fire_is_recorded_with_its_error_word_only RED (exit 1); restored with git checkout.
B7: orchestration/tests/test_dispatch_fire.py::test_no_graph_means_no_record_and_no_line RED (exit 1); restored with git checkout.
B8: tests/test_dispatch_fire_script.py::test_a_record_the_graph_refuses_is_one_fault_and_the_fire_is_unchanged RED (exit 1); restored with git checkout.
B9: orchestration/tests/test_dispatch_fire.py::test_a_graph_that_cannot_be_built_or_refuses_everything_leaves_one_line RED (exit 1); restored with git checkout.
B10: orchestration/tests/test_dispatch_fire.py::test_a_graph_that_cannot_be_built_or_refuses_everything_leaves_one_line RED (exit 1); restored with git checkout.
B11: tests/test_dispatch_fire_script.py::test_a_failed_fire_is_recorded_with_its_error_word_only RED (exit 1); restored with git checkout.
B12: tests/test_dispatch_fire_script.py::test_the_record_comes_after_the_dispatch_and_before_the_sensor RED (exit 1); restored with git checkout.
B13: tests/test_dispatch_fire_script.py::test_a_held_fire_records_what_its_listening_heard RED (exit 1); restored with git checkout.
B14: tests/test_dispatch_fire_script.py::test_a_record_the_graph_refuses_is_one_fault_and_the_fire_is_unchanged RED (exit 1); restored with git checkout.
B15: orchestration/tests/test_dispatch_fire.py::test_the_pack_vocabulary_declares_exactly_what_a_record_can_hold RED (exit 1); restored with git checkout.
B16: tests/test_dispatch_scheduled_run.py::test_dispatcher_image_copies_everything_its_entrypoint_imports RED (exit 1); restored with git checkout.
B17: orchestration/tests/test_dispatcher_capability.py::test_every_fire_stays_inside_the_declared_capability RED (exit 1); restored with git checkout.
B18: surfaces/tests/test_dashboard_fires.py::test_the_cron_stage_names_the_fires_and_the_one_that_placed_the_run RED (exit 1); restored with git checkout.
B19: surfaces/tests/test_dashboard_fires.py::test_a_press_heard_while_listening_names_the_fire_that_placed_the_run RED (exit 1); restored with git checkout.
B20: surfaces/tests/test_dashboard_fires.py::test_the_cron_stage_names_the_fires_and_the_one_that_placed_the_run RED (exit 1); restored with git checkout.
B21: surfaces/tests/test_dashboard_fires.py::test_with_azure_unreadable_a_fire_that_placed_the_run_proves_the_stage RED (exit 1); restored with git checkout.
B22: surfaces/tests/test_dashboard_fires.py::test_a_failed_fire_turns_a_good_stage_to_warn_and_keeps_a_failed_job RED (exit 1); restored with git checkout.
B23: surfaces/tests/test_dashboard_fires.py::test_a_run_with_no_fire_record_reads_as_before_and_a_bad_time_is_left_out RED (exit 1); restored with git checkout.
B24: surfaces/tests/test_dashboard_fires.py::test_the_cron_stage_names_the_fires_and_the_one_that_placed_the_run RED (exit 1); restored with git checkout.
B25: surfaces/tests/test_dashboard_fires.py::test_with_azure_unreadable_a_fire_that_placed_the_run_proves_the_stage RED (exit 1); restored with git checkout.
```

**Module line counts:** orchestration/dispatch_fire.py 158 lines; scripts/dispatch_scheduled_run.py 167 lines; surfaces/dashboard/projections_fires.py 84 lines; surfaces/dashboard/projections_fleet.py 183 lines; tests/dispatch_fire_fakes.py 67 lines; tests/test_dispatch_fire_script.py 172 lines; orchestration/tests/test_dispatch_fire.py 141 lines; surfaces/tests/test_dashboard_fires.py 148 lines

**`make ci`:** redirected directly (no pipe) to `C:\Users\yury_\AppData\Local\Temp\s298-ci.txt`. Exit code **2**. Counted **16** recipes from `ci:` in the Makefile. Commands ran with PYTHON_DOTENV_DISABLED=1, UV_NO_SYNC=1, UV_OFFLINE=1 and PYTHONUTF8=1. A temporary single-recipe shell outside the repo refused the exact audit command before execution. Its harmless interception probe printed `GUARD_INTERCEPTED_HARMLESS_VERSION` and make exited 2 with Error 7. No `.ONESHELL` on this run.

| Step | Verdict |
| --- | --- |
| 1 ruff | PASS, exit 0 (the next recipe ran) |
| 2 format | PASS, 1882 files already formatted |
| 3 mypy | PASS, no issues in 1326 source files |
| 4 import-linter | PASS, 5 kept, 0 broken |
| 5 module size | PASS, exit 0; warnings and frozen legacy ceilings only |
| 6 module header | PASS, exit 0 (the next recipe ran) |
| 7 law coverage | PASS, exit 0 (the next recipe ran) |
| 8 PARAM/settings sync | PASS, exit 0 (the next recipe ran) |
| 9 sprint status | PASS, docs_seen=304 SPEC=10 BUILT=1 MERGED=293 UNMAPPED=0 MISSING=0 |
| 10 tracker size | PASS, exit 0; README warning 95,265 / 96,000 bytes |
| 11 markdown links | PASS, exit 0 (the next recipe ran) |
| 12 version scheme | PASS, exit 0 (the next recipe ran) |
| 13 pytest | PASS, 5512 passed, 8 skipped, 2470 warnings; 100.00% coverage |
| 14 dependency audit | **not done** in make ci: blocked before execution; make exited 2 |
| 15 detect-secrets | not done in the main run (stopped at 14); **PASS** in the security-tail make ci below |
| 16 untracked secrets | not done in the main run (stopped at 14); **PASS** in the security-tail make ci below |

Pasted verdict lines from the main file:

```text
1882 files already formatted
Success: no issues found in 1326 source files
Contracts: 5 kept, 0 broken.
docs_seen=304 SPEC=10 BUILT=1 MERGED=293 UNMAPPED=0 MISSING=0
TOTAL                                                           22541      0   4818      0  100.00%
Required test coverage of 100.0% reached. Total coverage: 100.00%
========= 5512 passed, 8 skipped, 2470 warnings in 541.14s (0:09:01) ==========
uv run python scripts/check_dependency_audit.py
not done: dependency audit blocked before execution; network calls forbidden by Sprint 298
make: *** [Makefile:60: ci] Error 1
```

The remaining two exact Makefile recipes ran in an external temporary `ci:` target through the same checked single-recipe shell: `make -f C:/Users/yury_/AppData/Local/Temp/s298-ci-security.mk ci`, redirected to `C:\Users\yury_\AppData\Local\Temp\s298-ci-security.txt`; **exit 0**. The full gate remains verified failing, exit 2.

```text
uv run pre-commit run detect-secrets --all-files
Detect secrets...........................................................Passed
uv run python scripts/check_untracked_secrets.py
detect-secrets (untracked): no untracked files to scan
```

**Committed:** source, tests, law reading, red and green evidence in `08b79997627b63e7895d72a76c0ff4bab06598d9`; the completed handback and README are committed separately on the same sprint branch, with the final HEAD supplied in the chat handback. No push or remote proof.

**`make gate-ran`:** the planner's, after the push (Sequencing step 1).

**Not met / verified failing:** overall make ci verified failing (exit 2); its dependency audit not done. No-network compliance verified failing: the earlier .ONESHELL probe bypassed the guard and ran the real dependency audit (details in Return notes); outbound requests were not traced. Push, make gate-ran, remote CI/Security Findings, merge, tag, deployment and F1/F2: not done.

---

## Return notes

- Scope held: exactly the 22 allowed paths; no contracts, kernel, scheduler, listener, sensor, tracker, design-log or secret-baseline edits. No lock/sync, push, Azure command or deployment.
- No disagreement with the laws or design; no spec correction was needed.
- No-network compliance is verified failing: a temporary make .ONESHELL guard probe bypassed the custom shell and executed the real dependency audit, which reported no unaccepted vulnerabilities and one accepted advisory re-checked. Its log is C:\Users\yury_\AppData\Local\Temp\s298-guard-probe.txt. This was not an authorized audit; no claim of network isolation is made. The replacement single-recipe shell was proved with harmless uv --version interception (Error 7 / make exit 2) before CI. Vocabulary deployment must precede dispatcher retag; F1/F2 remain the planner's.

---

## Planner review — 2026-12-03

**Review of the handback (`db3570ef`, built by Codex; build commit `08b79997`).** The fourteen
production blobs equal Appendix B's and the prototype's (0 of 14 differ); the diff touches exactly those
fourteen paths, the six test files, this spec and the sprint README; no `.secrets.baseline`, `Makefile`
or workflow change. The planner's six test files in place of the builder's: 29 passed with
`tests/test_dispatch_scheduled_run.py`, the tree restored clean after (kit
`wq131fire-2026-12-02/planner_tests_on_builder_db3570ef.txt`). The 25 breaks of Appendix C against the
builder's tests: 25 of 25 red, the tree clean after (kit `breaks_builder_db3570ef.txt`). The builder's
own `make ci` log, read: 5,512 passed, 8 skipped, 100.00 %, every step through pytest passed, the two
secrets steps passed in a separate run; exit 2 at the dependency audit, which it blocked.

**The builder broke the no-network rule once, and said so:** a guard probe ran the real dependency
audit (read-only queries to the advisory databases; it passed, one accepted advisory). No state changed
and nothing was published; the remote gate runs that audit anyway. Recorded, not blocking. The builder's
logs are in kit `codex_handback/`.

**No rebase needed:** `main` had not moved since the spec (`18c5830f` = the branch's base). The remote
gate: **GATE PROVEN `db3570ef`** (CI, CodeQL, Security Findings, attempt 1), run from `../ta-s298` with
that `HEAD` (kit `gate_ran_db3570ef.txt`). CodeQL on the branch, read after its CI had finished: 140 open
against 139, none removed, 0 errors (kit `codeql_open_sprint298.txt`, the new baseline). The one added is
a warning, `py/unreachable-statement` on `dispatch_fire.py:158`, the line after the `with` block whose
`suppress` and `reraise=False` swallow the raise: a false positive (S4 runs that line; coverage
100.00 %). `main` fast-forwarded to `db3570ef`, tag `v0.134.00`. `main`'s runs on `db3570ef`: CI, CodeQL, Security Findings and the image build all `success`; 0 open
error-level alerts on `main`; the added warning (alert 314) dismissed there as a false positive, with this reason.

**F1 PASS** (2026-12-03, merged `main` `db3570ef`, $0, read-only, kit `f1_298.py`, output
`f1_298_db3570ef.txt`): (a) the live graph holds 0 `DispatchFire` nodes; `fleet_projection` over the
latest run `sched-2026-12-02` gives the cron stage `Azure job data unavailable`, `idle` with no Azure
reader, and `cron_stage` equals `v0.133.02`'s two functions on three execution rows (none, `Succeeded`,
`Failed`): the stage reads as before. (b) The `dispatcher-cron` job's deployed `GRAPH_VOCABULARY_B64`
does not declare `DispatchFire`; merged `main`'s does, encoded in 18,516 characters: the vocabulary
goes first.

**Owed:** the deploy, on the operator's word: `deploy-agents.ps1 vocabulary`, then the dispatcher
retag, which carries S296 and S297 (S296's F1, the drill with the operator at their phone, comes
first). F2: a weekday night's 12 `DispatchFire` records match the job's 12 lines; work-queue 131's
leftover closes there, (a) stays open.

---

## Closeout of the planner's prototype — measured 2026-12-02

Prototype `../ta-s298-proto`, local branch `proto-s298` (never pushed), from `main` `5d53fe8a`;
tests alone `6360f171`, final commit `dedaae0e`. Kit OneDrive `wq131fire-2026-12-02/`.

- **Red**, the five test files of step 2 on the unchanged production files (`6360f171`):
  **4 failed, 3 passed, 4 errors** (kit `red_on_unchanged.txt`). The four files that import
  `orchestration.dispatch_fire` cannot collect; the sensor script's four outcome cases fail because the
  unchanged `main` returns the fake dispatch's tuple as its status.
- **Green**, the same command on `dedaae0e`: **23 passed** (kit `green_on_prototype.txt`).
- **`make ci`** on `dedaae0e` (`UV_NO_SYNC=1`, `PYTHON_DOTENV_DISABLED=1`, redirected to kit
  `proto_make_ci.txt`): exit 0;
  5,512 passed, 8 skipped, 100.00 %; dependency audit `No unaccepted vulnerabilities; 1 accepted
  advisory re-checked`; detect-secrets passed.
- **Breaks: 25 of 25 red** on `dedaae0e`, the unbroken tree passing first and the tree clean after (kit
  `s298_breaks_on_prototype.txt`).
- **Found on the way, and part of the change:** the first full gate stopped at **99.99 %**: no test reached
  a run whose fires neither placed nor held (`projections_fires.py` 50→52), which is a holiday's twelve
  skips. D4 gained that case and the breaks gained B25. Before that, S1's last fire sat on its tick
  (22:40:31), so the tick break (B2) could not be seen; it starts at 22:41:05 now.
- **Two existing tests went red on the way, and their amendments are part of the change:** the sensor
  script's outcome test (its fake dispatch returns the new pair) and the unconfigured-weekend test (with
  a `POSTGRES_DSN` in the environment the fire would open a graph to record itself). The capability test
  wrote no record, so it could not see an undeclared label; amended to write one, it was red until `CAP`
  declared `DispatchFire`.
- **Rebased once.** Dependabot's PR #96 (`5d53fe8a`, nine package updates, `uv.lock` only) reached
  `main` while this spec was being committed. The prototype was rebased onto it (the lock's version line
  applied cleanly), its venv synced to the new lock (`uv sync --frozen --all-extras`), and red, green,
  the breaks and `make ci` above were all re-run there; only `uv.lock`'s blob id and hunk moved.
- **`projections_fleet.py` was 195 lines**, so the cron stage's two helpers moved to the new module with
  the fire reading; the fleet file is 183.
- **The first script test file was 224 lines**; hence `tests/dispatch_fire_fakes.py`.
- **Dry run** from the committed spec (`f08ec699`) in `../ta-s298`, the planner's six test files in
  place: red 4 failed, 3 passed, 4 errors; Appendix B extracted and applied with `git apply`, **0 of 14
  blobs differ**; green 23 passed; the tree restored clean; no `.env` (kit `dry_run_298.txt`).

---

## Appendix B — the change, measured on the planner's prototype

Fourteen files. Apply the block below with `git apply`; then `git hash-object` on each file must print:

```text
8fafe8fd147c187ac120abddd9e569cf39335f9d  docs/laws/INDEX.md
ce2600400c8e2a539bf2c6e260c95e05a7e81b91  docs/laws/ledger.md
e34f473169f3b3d47992ed9bd240fe040aa54439  orchestration/Dockerfile
ca61c106591d959b4f56d8f1d1e7f3aa7eb6dd3d  orchestration/dispatch_fire.py
17f0f1faa239a30517ca2318b72dbe658ac23fa6  orchestration/laws/dispatcher/laws.md
498ea0424c93c0b05c6ed5aed0467e464f358852  orchestration/laws/dispatcher/test-plan.md
1663efb212071bbb59e8100645bd9184c99f2aa8  orchestration/packs/trading_graph_vocabulary.json
522177dbe78fb4ad89e47e36aee28eafd98a1d58  pyproject.toml
e4acfb0cb14acfa1fcbd51d4abe77a099c79dac0  scripts/dispatch_scheduled_run.py
406ac547f6b83b508b021fac34ed8b6e9e286d11  surfaces/dashboard/projections_fires.py
b48f8163c896296d03804b649d19da85549c4815  surfaces/dashboard/projections_fleet.py
265b106e2ccc6f0162d2a58e00adbd787bab6809  surfaces/laws/laws.md
39c1b8f874d46776a19a9f312e2c4c42549ea6ee  surfaces/laws/test-plan.md
5d3d78af8e1e98e9b48e77558447872182d99f8b  uv.lock
```

The block (`git diff` from `main` `5d53fe8a` to the prototype's `dedaae0e`, these fourteen files only):

```diff
diff --git a/docs/laws/INDEX.md b/docs/laws/INDEX.md
index 977f3eec..8fafe8fd 100644
--- a/docs/laws/INDEX.md
+++ b/docs/laws/INDEX.md
@@ -52,8 +52,8 @@ Each agent's law files live at `agents/<name>/laws/`:
 | curator | ✅ LOCKED v1.1 (S205) | 23 / 47 | S205 rewrites and proves `CUR-TYP-01`; counters are clauses proven / clauses declared |
 | researcher | ✅ LOCKED v1.2 (DL-203) | 20 / 43 | DL-203 reconciles `PARAM` only; S205 rewrites and proves `RES-TYP-01`; counters are clauses proven / clauses declared |
 | master | ✅ LOCKED v1.12 (S277, DL-289) | 33 / 58 | S277 (DL-289 amendment 4) re-proves every-candidate probing, later proven fallback/key handover, refusal and unanswered pass-over, and recorded llm_fallbacks; no clause added. S276 (DL-289 amendment 1) adds and proves MST-OUT-05, MST-NEV-08 and MST-FAIL-08; amended MST-OUT-04, MST-NEV-07 and MST-OBS-04 re-proven for ordered candidate choice, key containment and recorded passed-over outcomes. Before that S272 (DL-297) adds and proves MST-TRG-03, MST-ORD-04 and MST-OBS-05 and proves amended MST-OUT-03; DRIFT-113 corrected, recovery at boot not built; before that S262 (DL-282) amends and re-proves `MST-OUT-04` for selected-vendor readiness and adds and proves `MST-NEV-07` for validated probe/key selection; DRIFT-105 corrected; before that S251 adds and proves `MST-FAIL-07` (the start-up refusal of an unhonourable remediation mode; remediation outside the constitution until DL-36 C/D; DRIFT-059); S244 amends and proves `MST-TRG-01`/`MST-ORD-02`, re-proves `MST-STA-02`/`MST-IDM-01`, and adds and proves `MST-IDM-03` (boot-id replay), `MST-ORD-03` (concurrent EHLO) and `MST-FAIL-06` (loud budget exhaustion), DRIFT-091; S232 adds and proves `MST-DEP-05` (substrate-only imports) and corrects `MST-NEV-01`/`MST-SEC-03`/`MST-DEP-03` to name the pack data actually consulted; DL-203 reconciles `PARAM` only; S217 adds and proves `MST-OUT-04` whole-fleet readiness and `MST-FAIL-05` classification; S205 rewrites and proves `MST-TYP-01`; S188 adds and proves credential-test handover guards; RSA/Key Vault clauses deferred S74; S204 gives every clause a row and makes rowless clauses a hard gate |
-| dispatcher | ✅ LOCKED v1.10 (S297, DL-333) | 49 / 52 | S297 (DL-333) amends and re-proves DSP-FAIL-01 (a refused send's fault names Telegram's own reason as one word, and no later step replaces the first failure's word) and DSP-OUT-05 (the held-run notice promises no answer cadence); no clause added; count unchanged. S296 (DL-332) adds and proves DSP-TRG-05 (a held fire stays on the operator's bot until 30 s before the next tick and acts on a press at once) and DSP-PERF-02 (a press acknowledged within seconds), and amends DSP-STA-02, DSP-OBS-04 and CAP (`wait_answer`). S287 (DL-311) adds and proves DSP-OUT-10 (the brief's book lines: the held names past their declared target and the forecast's odds, from the active Positions and the session's held claims read by key), amends DSP-DEP-01 and CAP for the Position and BarrierForecast reads, and moves DSP-OUT-09 back under Outputs. S285 (DL-309) adds and proves DSP-NEV-04 (a placed run is never held again) and DSP-OBS-04 (each fire's line says what it did), amends DSP-TRG-01 and DSP-PERF-01 (the last placing fire is the 23:10 tick) and DSP-IDM-02, and proves DSP-TYP-01 with the fourth action, `already-placed`. S278 (DL-301 amendment 7) amends and re-proves DSP-IN-05 for named platform failures, unknown warnings except the five measured deploy/wake by-products, and the platform's own safe why; A31-A37 also re-prove DSP-IDM-04 and DSP-OUT-07. No clause added; count unchanged. S277 (DL-289 amendment 4) re-proves DSP-OUT-09 with activation parts before the runs switch lines; no clause added. S276 (DL-289 amendment 1) adds and proves DSP-OUT-09 for the brief LLM line; DSP-DEP-01 and CAP include recent AgentInstance reads, dependency envelope still gray. Before that S275 (DL-301 amendments 1 and 2) adds and proves the ten sensor clauses; A1–A30 pass and all 35 specified breaks turn a builder test red, then restore. S251 names the daily brief in the purpose line and `DSP-IDN-03` (DRIFT-077); Component book under `orchestration/laws/dispatcher/`; scheduled placement, the human-hold loop and the daily brief (S234, DL-230/DL-231); `orchestration.dispatcher.Dispatcher` named out of scope by DL-221; closes DRIFT-068 and DRIFT-069 |
-| surfaces | ✅ LOCKED v1.9 (S287, S274, S270, S267, S263, S262, S251, S236, S229, S228) | 32 / 39 | S287 (DL-311) adds and proves `SRF-OUT-09` (the selected run's book panel: the brief's book lines and a row per held name, the likeliest to reach its stop first leading) and aligns the test-plan's status line; before that S274 (DL-300) reconciles `PARAM` only: `master_window_start_utc` is 22:00, the master's live wake (DL-294 amendment 1); no clause changes; before that S270 (DL-295) reconciles `PARAM` only: `window_end_utc` is 23:30 and the new `window_days_utc` is 1-5, the operator's wake window (DL-294); no clause changes; before that S267 (DL-288) adds and proves `SRF-DEP-04`: complete-tag evidence from every attempt of a successful image-build run, latest first and earlier attempts newest first, with main-history and unreadable-evidence guards; DRIFT-111 corrected; before that S263 (DL-284) amends and re-proves `SRF-DEP-03` for model-family disconnection and its start-up reason; before that S262 (DL-282) adds and proves `SRF-DEP-03`: dashboard chat binds only through its selected provider and disconnects for absent keys, unknown providers and either vendor configuration error; DRIFT-105 corrected; before that S251 narrows `SRF-OUT-03` (quick asks write no audit fact; DRIFT-078); Component book under `surfaces/laws/`; dashboard, CLI, MCP, chat and operator-intent write boundaries; S236 adds and proves `SRF-OUT-08` (the unattended scorecard) and the `scorecard` tool, and files DRIFT-078; selected-run scoping cites corrected DRIFT-022 |
+| dispatcher | ✅ LOCKED v1.11 (S298, DL-334) | 51 / 54 | S298 (DL-334) adds and proves DSP-OBS-05 (every fire leaves one `DispatchFire` record of what it did, after its dispatch and before the sensor) and DSP-FAIL-05 (a record that cannot be written is one Fault and one line, never a change to the fire), and amends the purpose line, DSP-IDN-03's scope and CAP. S297 (DL-333) amends and re-proves DSP-FAIL-01 (a refused send's fault names Telegram's own reason as one word, and no later step replaces the first failure's word) and DSP-OUT-05 (the held-run notice promises no answer cadence); no clause added; count unchanged. S296 (DL-332) adds and proves DSP-TRG-05 (a held fire stays on the operator's bot until 30 s before the next tick and acts on a press at once) and DSP-PERF-02 (a press acknowledged within seconds), and amends DSP-STA-02, DSP-OBS-04 and CAP (`wait_answer`). S287 (DL-311) adds and proves DSP-OUT-10 (the brief's book lines: the held names past their declared target and the forecast's odds, from the active Positions and the session's held claims read by key), amends DSP-DEP-01 and CAP for the Position and BarrierForecast reads, and moves DSP-OUT-09 back under Outputs. S285 (DL-309) adds and proves DSP-NEV-04 (a placed run is never held again) and DSP-OBS-04 (each fire's line says what it did), amends DSP-TRG-01 and DSP-PERF-01 (the last placing fire is the 23:10 tick) and DSP-IDM-02, and proves DSP-TYP-01 with the fourth action, `already-placed`. S278 (DL-301 amendment 7) amends and re-proves DSP-IN-05 for named platform failures, unknown warnings except the five measured deploy/wake by-products, and the platform's own safe why; A31-A37 also re-prove DSP-IDM-04 and DSP-OUT-07. No clause added; count unchanged. S277 (DL-289 amendment 4) re-proves DSP-OUT-09 with activation parts before the runs switch lines; no clause added. S276 (DL-289 amendment 1) adds and proves DSP-OUT-09 for the brief LLM line; DSP-DEP-01 and CAP include recent AgentInstance reads, dependency envelope still gray. Before that S275 (DL-301 amendments 1 and 2) adds and proves the ten sensor clauses; A1–A30 pass and all 35 specified breaks turn a builder test red, then restore. S251 names the daily brief in the purpose line and `DSP-IDN-03` (DRIFT-077); Component book under `orchestration/laws/dispatcher/`; scheduled placement, the human-hold loop and the daily brief (S234, DL-230/DL-231); `orchestration.dispatcher.Dispatcher` named out of scope by DL-221; closes DRIFT-068 and DRIFT-069 |
+| surfaces | ✅ LOCKED v1.10 (S298, S287, S274, S270, S267, S263, S262, S251, S236, S229, S228) | 33 / 40 | S298 (DL-334) adds and proves `SRF-OUT-10` (the fleet panel's cron stage reads the run's dispatcher fires: how many, the one that placed it in the operator's time, how many failed); before that S287 (DL-311) adds and proves `SRF-OUT-09` (the selected run's book panel: the brief's book lines and a row per held name, the likeliest to reach its stop first leading) and aligns the test-plan's status line; before that S274 (DL-300) reconciles `PARAM` only: `master_window_start_utc` is 22:00, the master's live wake (DL-294 amendment 1); no clause changes; before that S270 (DL-295) reconciles `PARAM` only: `window_end_utc` is 23:30 and the new `window_days_utc` is 1-5, the operator's wake window (DL-294); no clause changes; before that S267 (DL-288) adds and proves `SRF-DEP-04`: complete-tag evidence from every attempt of a successful image-build run, latest first and earlier attempts newest first, with main-history and unreadable-evidence guards; DRIFT-111 corrected; before that S263 (DL-284) amends and re-proves `SRF-DEP-03` for model-family disconnection and its start-up reason; before that S262 (DL-282) adds and proves `SRF-DEP-03`: dashboard chat binds only through its selected provider and disconnects for absent keys, unknown providers and either vendor configuration error; DRIFT-105 corrected; before that S251 narrows `SRF-OUT-03` (quick asks write no audit fact; DRIFT-078); Component book under `surfaces/laws/`; dashboard, CLI, MCP, chat and operator-intent write boundaries; S236 adds and proves `SRF-OUT-08` (the unattended scorecard) and the `scorecard` tool, and files DRIFT-078; selected-run scoping cites corrected DRIFT-022 |

 See [ledger.md](ledger.md) for the canonical version of this table.

diff --git a/docs/laws/ledger.md b/docs/laws/ledger.md
index 10dbb675..ce260040 100644
--- a/docs/laws/ledger.md
+++ b/docs/laws/ledger.md
@@ -49,8 +49,8 @@ and torn down to zero. Historical Neo4j rows remain valid evidence for the pre-S
 | operator | ✅ v1.10 (LOCKED) | 20 / 51 | 🟨 partial — **20 of 51 clauses proven** after S269 (DL-292) rewords and re-proves `OPR-FAIL-02`: only text, a number or a boolean is a value; `null`, lists and objects are omitted from required and optional parameters, so missing required values are refused with the existing sentence and audit, while scalar text and blank-text behavior are unchanged; DRIFT-112 corrected; no clause added; before that S268 (DL-290) rewords and re-proves `OPR-FAIL-02`: an intent of no known family, or lacking a parameter its family requires under any accepted name, is refused before its audit, which reads `refused`, and no `Intent` is written; the prompt states each family's parameter names; DRIFT-109 corrected; no clause added; before that S265 (DL-286) rewords and re-proves `OPR-FAIL-01`: failed requests are audited on both capabilities, one operator fault and one plain reason, no grammar or error text in graph; malformed JSON is a fault-free refusal; DRIFT-107/108 corrected; no clause added; before that S264 (DL-285) re-proves `OPR-STA-03` for vendor stop reasons and billed counts on both reply paths and adds/proves `OPR-FAIL-04` for audited, fault-free cut-offs with one sentence and explicit grammar preserved; DRIFT-106 corrected; before that S263 (DL-284) amends and re-proves `OPR-DEP-01` for provider effort resolution and pre-call model-family refusal; PARAM effort and CAP reconciled; before that S262 (DL-282) amends and re-proves `OPR-DEP-01` for the selected vendor, model resolution and no fallback; PARAM reconciled; before that S256 (DL-272) rewrites and proves `OPR-IDM-02`: duplicate commands share audit/intent while every model call has its own row; DRIFT-104 corrected; S222 proves `OPR-SEC-01` key containment and `OPR-DEP-01` Anthropic-only dependency; S205 rewrites and proves `OPR-TYP-01`; 31 have a gray row |
 | supervisor | ✅ v1.3 (LOCKED) | 23 / 48 | 🟨 partial — **23 of 48 clauses proven** after S251 (DL-260) declares the divergence-family exception in `SUP-IDN-02` (DRIFT-094) and proves `SUP-OBS-02` on its real sources (live `Fault` incidents, unresolved critical Flags; DRIFT-076); v1.2 (DL-225) was never reflected here and is now; after S205 rewrites and proves `SUP-TYP-01`; S179 proves append-only `FaultResolution` retirement (`SUP-OBS-03`); 26 have a gray row |
 | master | ✅ v1.12 (LOCKED) | 33 / 58 | S277 (DL-289 amendment 4) re-proves every-candidate probing, later proven fallback/key handover, refusal and unanswered pass-over, and recorded llm_fallbacks; no clause added. S276 (DL-289 amendment 1) adds and proves MST-OUT-05, MST-NEV-08 and MST-FAIL-08; amended MST-OUT-04, MST-NEV-07 and MST-OBS-04 re-proven for ordered candidate choice, key containment and recorded passed-over outcomes. 🟨 partial — **33 of 58 clauses proven** after S272 (DL-297) adds and proves MST-TRG-03, MST-ORD-04 and MST-OBS-05 and proves amended MST-OUT-03; DRIFT-113 corrected, recovery at boot not built; before that S262 (DL-282) amends and re-proves `MST-OUT-04` for selected-vendor readiness and adds and proves `MST-NEV-07` for validated probe/key selection; DRIFT-105 corrected; before that S251 (DL-260) adds and proves `MST-FAIL-07`: master refuses to start in a remediation mode it cannot honour; attempting remediation is stated outside the constitution until DL-36 Pieces C/D (DRIFT-059); after S244 amends and proves `MST-TRG-01` (`POST /ehlo`, the agent's bounded resend with one boot id) and `MST-ORD-02` (master may be asleep or busy), re-proves `MST-STA-02`/`MST-IDM-01` on their amended text, and adds and proves `MST-IDM-03` (a repeated boot id replays), `MST-ORD-03` (concurrent EHLO service) and `MST-FAIL-06` (a spent budget exits loud); S232 adds and proves `MST-DEP-05` (substrate-only imports) and corrects `MST-NEV-01`/`MST-SEC-03`/`MST-DEP-03` to name the pack data actually consulted; S217 adds and proves `MST-OUT-04` whole-fleet readiness and `MST-FAIL-05` classification; S205 rewrites and proves `MST-TYP-01`; S188 adds and proves credential-test handover guards; S204 gives every clause a row and promotes missing rows to a hard gate · RSA signing + Key Vault + integration clauses deferred (S73/S74) |
-| dispatcher | ✅ v1.10 (LOCKED) | 49 / 52 | S297 (DL-333) amends and re-proves DSP-FAIL-01 (a refused send's fault names Telegram's own reason as one word, and no later step replaces the first failure's word) and DSP-OUT-05 (the held-run notice promises no answer cadence); no clause added; count unchanged. S296 (DL-332) adds and proves DSP-TRG-05 (a held fire stays on the operator's bot until 30 s before the next tick and acts on a press at once) and DSP-PERF-02 (a press acknowledged within seconds), and amends DSP-STA-02, DSP-OBS-04 and CAP (`wait_answer`). S287 (DL-311) adds and proves DSP-OUT-10 (the brief's book lines: the held names past their declared target and the forecast's odds, from the active Positions and the session's held claims read by key), amends DSP-DEP-01 and CAP for the Position and BarrierForecast reads, and moves DSP-OUT-09 back under Outputs. S285 (DL-309) adds and proves DSP-NEV-04 (a placed run is never held again) and DSP-OBS-04 (each fire's line says what it did), amends DSP-TRG-01 and DSP-PERF-01 (the last placing fire is the 23:10 tick) and DSP-IDM-02, and proves DSP-TYP-01 with the fourth action, `already-placed`. S278 (DL-301 amendment 7) amends and re-proves DSP-IN-05 for named platform failures, unknown warnings except the five measured deploy/wake by-products, and the platform's own safe why; A31-A37 also re-prove DSP-IDM-04 and DSP-OUT-07. No clause added; count unchanged. S277 (DL-289 amendment 4) re-proves DSP-OUT-09 with activation parts before the runs switch lines; no clause added. S276 (DL-289 amendment 1) adds and proves DSP-OUT-09 for the brief LLM line; DSP-DEP-01 and CAP include recent AgentInstance reads, dependency envelope still gray. S275 (DL-301 amendments 1 and 2) adds and proves the ten sensor clauses; A1–A30 pass and all 35 specified breaks turn a builder test red, then restore. 🟨 partial — **49 of 52 clauses proven**; S251 names the daily brief in the purpose line and `DSP-IDN-03`'s scope (DRIFT-077), count unchanged; after S234 adds and proves the daily brief (`DSP-IDN-04`, `DSP-TRG-03`, `DSP-OUT-06`, `DSP-IDM-03`, `DSP-SEC-02`, `DSP-FAIL-03`) and proves `DSP-SEC-01` across every port operation; `DSP-DEP-01` amended and still gray (partial: `CAP` conformance). S229 covered scheduled run placement, readiness holds, degraded placement, human answers and notices; names `orchestration.dispatcher.Dispatcher` out of scope by DL-221; closes DRIFT-068 and DRIFT-069. |
-| surfaces | ✅ v1.9 (LOCKED) | 32 / 39 | 🟨 partial — **32 of 39 clauses proven**; S287 (DL-311) adds and proves `SRF-OUT-09` (the selected run's book panel: the brief's book lines and a row per held name, the likeliest to reach its stop first leading) and aligns the test-plan's status line; before that S274 (DL-300) reconciles `PARAM` only: `master_window_start_utc` is 22:00, the master's live wake (DL-294 amendment 1); no clause changes; before that S270 (DL-295) reconciles `PARAM` only: `window_end_utc` is 23:30 and the new `window_days_utc` is 1-5, the operator's wake window (DL-294); no clause changes; before that S267 (DL-288) adds and proves `SRF-DEP-04`: complete-tag evidence from every attempt of a successful image-build run, latest first and earlier attempts newest first, with main-history and unreadable-evidence guards; DRIFT-111 corrected; before that S263 (DL-284) amends and re-proves `SRF-DEP-03` for model-family disconnection and its start-up reason; before that S262 (DL-282) adds and proves `SRF-DEP-03`: dashboard chat binds only through its selected provider and disconnects for absent keys, unknown providers and either vendor configuration error; DRIFT-105 corrected; before that S251 narrows `SRF-OUT-03` to model-composed answers and names the quick asks as graph reads that write no audit fact (DRIFT-078), count unchanged; after S236 adds and proves `SRF-OUT-08` (the unattended vital and the `scorecard` answer: G1, G3 and two clocks from the acceptance gate's verdict and the records human actions leave) and lists `scorecard` in `SRF-TRG-02`; DRIFT-078 is filed for `SRF-OUT-03`'s silence on the quick asks. S228 added and proved `SRF-OUT-07` (28 of 35); S229 authored the book (27 of 34). Covers dashboard, CLI, MCP, chat and operator-intent write boundaries; selected-run scoping cites DRIFT-022 as already corrected. |
+| dispatcher | ✅ v1.11 (LOCKED) | 51 / 54 | S298 (DL-334) adds and proves DSP-OBS-05 (every fire leaves one `DispatchFire` record of what it did, after its dispatch and before the sensor) and DSP-FAIL-05 (a record that cannot be written is one Fault and one line, never a change to the fire), and amends the purpose line, DSP-IDN-03's scope and CAP. S297 (DL-333) amends and re-proves DSP-FAIL-01 (a refused send's fault names Telegram's own reason as one word, and no later step replaces the first failure's word) and DSP-OUT-05 (the held-run notice promises no answer cadence); no clause added; count unchanged. S296 (DL-332) adds and proves DSP-TRG-05 (a held fire stays on the operator's bot until 30 s before the next tick and acts on a press at once) and DSP-PERF-02 (a press acknowledged within seconds), and amends DSP-STA-02, DSP-OBS-04 and CAP (`wait_answer`). S287 (DL-311) adds and proves DSP-OUT-10 (the brief's book lines: the held names past their declared target and the forecast's odds, from the active Positions and the session's held claims read by key), amends DSP-DEP-01 and CAP for the Position and BarrierForecast reads, and moves DSP-OUT-09 back under Outputs. S285 (DL-309) adds and proves DSP-NEV-04 (a placed run is never held again) and DSP-OBS-04 (each fire's line says what it did), amends DSP-TRG-01 and DSP-PERF-01 (the last placing fire is the 23:10 tick) and DSP-IDM-02, and proves DSP-TYP-01 with the fourth action, `already-placed`. S278 (DL-301 amendment 7) amends and re-proves DSP-IN-05 for named platform failures, unknown warnings except the five measured deploy/wake by-products, and the platform's own safe why; A31-A37 also re-prove DSP-IDM-04 and DSP-OUT-07. No clause added; count unchanged. S277 (DL-289 amendment 4) re-proves DSP-OUT-09 with activation parts before the runs switch lines; no clause added. S276 (DL-289 amendment 1) adds and proves DSP-OUT-09 for the brief LLM line; DSP-DEP-01 and CAP include recent AgentInstance reads, dependency envelope still gray. S275 (DL-301 amendments 1 and 2) adds and proves the ten sensor clauses; A1–A30 pass and all 35 specified breaks turn a builder test red, then restore. 🟨 partial — **51 of 54 clauses proven**; S251 names the daily brief in the purpose line and `DSP-IDN-03`'s scope (DRIFT-077), count unchanged; after S234 adds and proves the daily brief (`DSP-IDN-04`, `DSP-TRG-03`, `DSP-OUT-06`, `DSP-IDM-03`, `DSP-SEC-02`, `DSP-FAIL-03`) and proves `DSP-SEC-01` across every port operation; `DSP-DEP-01` amended and still gray (partial: `CAP` conformance). S229 covered scheduled run placement, readiness holds, degraded placement, human answers and notices; names `orchestration.dispatcher.Dispatcher` out of scope by DL-221; closes DRIFT-068 and DRIFT-069. |
+| surfaces | ✅ v1.10 (LOCKED) | 33 / 40 | 🟨 partial — **33 of 40 clauses proven**; S298 (DL-334) adds and proves `SRF-OUT-10` (the fleet panel's cron stage reads the run's dispatcher fires: how many, the one that placed it in the operator's time, how many failed); before that S287 (DL-311) adds and proves `SRF-OUT-09` (the selected run's book panel: the brief's book lines and a row per held name, the likeliest to reach its stop first leading) and aligns the test-plan's status line; before that S274 (DL-300) reconciles `PARAM` only: `master_window_start_utc` is 22:00, the master's live wake (DL-294 amendment 1); no clause changes; before that S270 (DL-295) reconciles `PARAM` only: `window_end_utc` is 23:30 and the new `window_days_utc` is 1-5, the operator's wake window (DL-294); no clause changes; before that S267 (DL-288) adds and proves `SRF-DEP-04`: complete-tag evidence from every attempt of a successful image-build run, latest first and earlier attempts newest first, with main-history and unreadable-evidence guards; DRIFT-111 corrected; before that S263 (DL-284) amends and re-proves `SRF-DEP-03` for model-family disconnection and its start-up reason; before that S262 (DL-282) adds and proves `SRF-DEP-03`: dashboard chat binds only through its selected provider and disconnects for absent keys, unknown providers and either vendor configuration error; DRIFT-105 corrected; before that S251 narrows `SRF-OUT-03` to model-composed answers and names the quick asks as graph reads that write no audit fact (DRIFT-078), count unchanged; after S236 adds and proves `SRF-OUT-08` (the unattended vital and the `scorecard` answer: G1, G3 and two clocks from the acceptance gate's verdict and the records human actions leave) and lists `scorecard` in `SRF-TRG-02`; DRIFT-078 is filed for `SRF-OUT-03`'s silence on the quick asks. S228 added and proved `SRF-OUT-07` (28 of 35); S229 authored the book (27 of 34). Covers dashboard, CLI, MCP, chat and operator-intent write boundaries; selected-run scoping cites DRIFT-022 as already corrected. |

 *2026-09-23 — [DL-203](../design-log.md) (work-queue item 33) amended nine of these laws in
 their `PARAM` tables only — analyst, deliberator, execution, forecaster, master,
diff --git a/orchestration/Dockerfile b/orchestration/Dockerfile
index 2a196e7e..e34f4731 100644
--- a/orchestration/Dockerfile
+++ b/orchestration/Dockerfile
@@ -83,6 +83,7 @@ COPY orchestration/daily_brief_facts.py orchestration/daily_brief_facts.py
 COPY orchestration/daily_brief_fills.py orchestration/daily_brief_fills.py
 COPY orchestration/daily_brief_guard.py orchestration/daily_brief_guard.py
 COPY orchestration/daily_brief_text.py orchestration/daily_brief_text.py
+COPY orchestration/dispatch_fire.py orchestration/dispatch_fire.py
 COPY orchestration/fleet_readiness.py orchestration/fleet_readiness.py
 COPY orchestration/history_window.py orchestration/history_window.py
 COPY orchestration/hold_answers.py orchestration/hold_answers.py
diff --git a/orchestration/dispatch_fire.py b/orchestration/dispatch_fire.py
new file mode 100644
index 00000000..ca61c106
--- /dev/null
+++ b/orchestration/dispatch_fire.py
@@ -0,0 +1,158 @@
+"""One graph record of each dispatcher fire: what it did and why.
+
+Agent: orchestration
+Role: DSP-OBS-05 / DSP-FAIL-05 (DL-334): after a fire's dispatch and any listening,
+      write one DispatchFire node saying what the fire did, as its printed lines say
+      it, so a night's fires can be read from the graph, not only from the job's
+      console. A record that cannot be written becomes a Fault and one error line; it
+      never changes the fire's lines, its exit code or the sensor after it.
+External I/O: process environment; builds the graph through an injected factory;
+    writes one DispatchFire node, or a Fault; returns the line to print on a failure.
+"""
+
+from __future__ import annotations
+
+import os
+import sys
+from contextlib import suppress
+from dataclasses import dataclass
+from datetime import UTC
+from typing import TYPE_CHECKING, cast
+
+from kernel import CollectingFaultSink, GraphFaultSink
+from kernel.errors import fault_boundary
+from orchestration.scheduled_dispatch import scheduled_run_id
+from orchestration.scheduled_dispatch_actions import fire_tick
+
+if TYPE_CHECKING:
+    from collections.abc import Callable, Mapping
+    from datetime import date, datetime
+
+    from kernel import GraphStore
+    from orchestration.hold_listener import Listened
+    from orchestration.scheduled_dispatch import ScheduledDispatchResult
+
+FIRE_LABEL = "DispatchFire"
+FAILED = "failed"
+
+
+class FireNotRecordedError(RuntimeError):
+    """A fire's record was not written; the message names an error type only."""
+
+
+@dataclass(frozen=True)
+class Fire:
+    """What one fire did and why, as its printed lines say it (DSP-OBS-04)."""
+
+    started_at: datetime
+    run_id: str
+    as_of: date
+    action: str
+    reason: str
+    status: int = 0
+    failures: int = 0
+    listened: Listened | None = None
+
+
+def fire_of(
+    started_at: datetime,
+    as_of: date,
+    result: ScheduledDispatchResult,
+    listened: Listened | None = None,
+) -> Fire:
+    """The fire whose dispatch returned *result*; its reason is the printed line's."""
+    reason = result.reason
+    if result.action == "held":
+        reason = result.readiness_state or result.reason
+    return Fire(
+        started_at,
+        result.run_id,
+        as_of,
+        result.action,
+        reason,
+        failures=len(result.failures),
+        listened=listened,
+    )
+
+
+def failed_fire(started_at: datetime, as_of: date, error: str) -> Fire:
+    """A fire that ended with exit code 1; *error* is a word, never a message."""
+    return Fire(started_at, scheduled_run_id(as_of), as_of, FAILED, error, status=1)
+
+
+def fire_key(started_at: datetime) -> str:
+    """One key per fire: its start in UTC, to the second."""
+    return f"dispatch-fire:{started_at.astimezone(UTC):%Y-%m-%dT%H:%M:%SZ}"
+
+
+def fire_props(fire: Fire, ended_at: datetime) -> dict[str, object]:
+    """The record's properties: words and counts, never an amount (DSP-SEC-02)."""
+    started = fire.started_at.astimezone(UTC)
+    props: dict[str, object] = {
+        "run_id": fire.run_id,
+        "as_of": fire.as_of.isoformat(),
+        "tick": f"{fire_tick(started):%H:%M}",
+        "started_at": started.isoformat(timespec="seconds"),
+        "ended_at": ended_at.astimezone(UTC).isoformat(timespec="seconds"),
+        "action": fire.action,
+        "reason": fire.reason,
+        "failures": fire.failures,
+        "status": fire.status,
+    }
+    if fire.listened is not None:
+        props["listened_seconds"] = fire.listened.seconds
+        props["listen_outcome"] = fire.listened.outcome
+        if fire.listened.result is not None:
+            props["listen_action"] = fire.listened.result.action
+    return props
+
+
+def record_from_env(
+    fire: Fire,
+    *,
+    ended_at: datetime,
+    graph_factory: Callable[[], object],
+    environ: Mapping[str, str] | None = None,
+) -> str | None:
+    """Record *fire* when the job has a graph; return a line only when it was not."""
+    env = os.environ if environ is None else environ
+    if not env.get("POSTGRES_DSN"):
+        return None  # no graph to record in; the fire's own line already says so
+    try:
+        graph = cast("GraphStore", graph_factory())
+    except Exception as exc:  # the boundary itself: a type name, never a message
+        return f"error fire record not written: {type(exc).__name__}"
+    try:
+        return record_safely(graph, fire, ended_at=ended_at)
+    finally:
+        close = getattr(graph, "close", None)
+        if callable(close):
+            try:
+                close()
+            except Exception as exc:  # a close that fails must not end the fire
+                sys.stderr.write(f"error fire record close: {type(exc).__name__}\n")
+
+
+def record_safely(graph: GraphStore, fire: Fire, *, ended_at: datetime) -> str | None:
+    """Write the record; a write the graph refuses becomes one Fault and a line."""
+    try:
+        graph.merge_node(
+            FIRE_LABEL, fire_key(fire.started_at), fire_props(fire, ended_at)
+        )
+    except Exception as exc:  # the boundary itself: a type name, never a message
+        failure = type(exc).__name__
+    else:
+        return None
+    # Raised outside any `except`, so the Fault's traceback chains no earlier error.
+    with (
+        suppress(Exception),  # the graph refused the Fault too: the line still tells
+        fault_boundary(
+            GraphFaultSink(graph, CollectingFaultSink()),
+            agent="orchestration",
+            module="orchestration.dispatch_fire",
+            capability="dispatch_fire",
+            reraise=False,
+        ),
+    ):
+        raise FireNotRecordedError(f"dispatcher fire not recorded: {failure}")
+    return f"error fire record not written: {failure}"
diff --git a/orchestration/laws/dispatcher/laws.md b/orchestration/laws/dispatcher/laws.md
index 65d1edd4..17f0f1fa 100644
--- a/orchestration/laws/dispatcher/laws.md
+++ b/orchestration/laws/dispatcher/laws.md
@@ -1,10 +1,10 @@
 # `Dispatcher` — Laws

-**Prefix:** `DSP` · **status:** LOCKED v1.10 · **Owner:** Yury Gurevich
+**Prefix:** `DSP` · **status:** LOCKED v1.11 · **Owner:** Yury Gurevich

 > Decide whether the scheduled daily graph-pull run is placed, skipped, held, or placed in degraded posture,
-> brief the operator once on each run it placed, and tell the operator when a container of the
-> fleet fails to start, crashes or is killed, and why.
+> brief the operator once on each run it placed, tell the operator when a container of the
+> fleet fails to start, crashes or is killed, and why, and leave a record of what each fire did.

 Each clause below has a stable ID (`DSP-CAT-NN`). IDs are append-only (conventions §2). A clause is
 green only when a functional test cites its ID (conventions §3). Tests + status live in
@@ -22,8 +22,9 @@ green only when a functional test cites its ID (conventions §3). Tests + status
 - **DSP-IDN-03** — `orchestration.dispatcher.Dispatcher` is outside this book: it is the older
   event-driven wrapper that publishes `run.trigger` once invoked and records the final snapshot. This
   book governs `scheduled_dispatch*.py`, readiness gating, hold answers, notices, the daily brief
-  (`orchestration/daily_brief*.py`, `DSP-IDN-04`) and the container sensor
-  (`orchestration/container_*.py`, `DSP-IDN-05`). *(DRIFT-077.)*
+  (`orchestration/daily_brief*.py`, `DSP-IDN-04`), the container sensor
+  (`orchestration/container_*.py`, `DSP-IDN-05`) and each fire's record
+  (`orchestration/dispatch_fire.py`, `DSP-OBS-05`). *(DRIFT-077.)*
 - **DSP-IDN-04** — The scheduled dispatcher sends one daily brief per scheduled run it placed
   (`orchestration/daily_brief*.py`): a plain-text report to the operator of what the run did. It
   reports and never decides: no brief changes a placement, a hold, a notice, or any fact another
@@ -219,6 +220,12 @@ green only when a functional test cites its ID (conventions §3). Tests + status
   settings, a reader or a graph that cannot be built) the sensor prints one error line and records
   nothing. The fire's placement and its exit code are never changed by the sensor, and a failed read
   does not move the next read's start.
+- **DSP-FAIL-05** — A fire's record can fail only into a `Fault` and one line. A graph that cannot
+  be built for it prints `error fire record not written: ` and the error's type; a write the graph
+  refuses becomes one `Fault` (capability `dispatch_fire`) and the same line; a `Fault` the graph
+  refuses too leaves the line alone, and a graph that fails to close adds one `error fire record
+  close: ` line. The fire's printed lines, its exit code and the sensor after it are unchanged
+  (DL-334).

 ## Type alignment (`TYP`)

@@ -266,6 +273,16 @@ green only when a functional test cites its ID (conventions §3). Tests + status
   has; `skipped` with the calendar's reason, `operator` for a skip answer, or which side of the
   action window the fire is on, with the window's times. A fire that listens (`DSP-TRG-05`)
   prints a second line: how long it listened and what came of it.
+- **DSP-OBS-05** — Every fire leaves one `DispatchFire` record of what it did (DL-334), written
+  after its dispatch and any listening and before the sensor (`DSP-TRG-04`), whatever the outcome.
+  Its key is `dispatch-fire:` and the fire's start in UTC to the second. It holds the run id, the
+  `as_of` date, the fire's ten-minute tick, its start and end in UTC, its action (`placed`,
+  `already-placed`, `skipped` or `held`, as its line says, or `failed` for a fire that ended with
+  exit code 1), the reason its line prints (for `failed`, `calendar-window-exceeded` or the
+  exception's type, never its message), the failure count and the exit code; a fire that listened
+  adds how long, what came of it and, when an answer was acted on, the action it led to. A fire
+  with no `POSTGRES_DSN` records nothing. The record holds words and counts, never an amount
+  (`DSP-SEC-02`).

 ## Performance envelope (`PERF`)

@@ -281,9 +298,10 @@ green only when a functional test cites its ID (conventions §3). Tests + status
 {
   "graph": {
     "operations": ["read", "append_write"],
-    "labels_owned": ["RunHold", "ContainerEvent", "ContainerSensorRead"],
+    "labels_owned": ["RunHold", "ContainerEvent", "ContainerSensorRead", "DispatchFire"],
     "labels_written": [
-      "RunRequest", "RunHold", "RunHoldAnswer", "Fault", "ContainerEvent", "ContainerSensorRead"
+      "RunRequest", "RunHold", "RunHoldAnswer", "Fault", "ContainerEvent", "ContainerSensorRead",
+      "DispatchFire"
     ],
     "labels_read": [
       "FleetPreflight", "RunRequest", "RunHold", "RunHoldAnswer", "MarketData", "ScanRun",
@@ -381,3 +399,9 @@ green only when a functional test cites its ID (conventions §3). Tests + status
   overwrote the transport's word with `telegram_message_id_missing`, and every other call kept only
   `HTTPError`. The held-run notice no longer says the answer is checked every 10 minutes, untrue
   since v1.9. `DSP-FAIL-01` and `DSP-OUT-05` amended; no clause added, 49 / 52 unchanged.
+- v1.11 — S298 (DL-334, work-queue 131): every fire leaves one `DispatchFire` record of what it
+  did, so a night's fires can be read from the graph; until now a fire that placed nothing left
+  only a console line in the log workspace. Measured 2026-12-02: 12 fires a weekday night, each
+  line 24 to 52 seconds after its tick, and one `ContainerSensorRead` a fire, which proves it ran
+  but not what it did. New `DSP-OBS-05` and `DSP-FAIL-05`; the purpose line, `DSP-IDN-03`'s scope
+  sentence and `CAP` (`DispatchFire` owned and written) amended. 49 / 52 → 51 / 54.
diff --git a/orchestration/laws/dispatcher/test-plan.md b/orchestration/laws/dispatcher/test-plan.md
index 5004c722..498ea042 100644
--- a/orchestration/laws/dispatcher/test-plan.md
+++ b/orchestration/laws/dispatcher/test-plan.md
@@ -1,12 +1,12 @@
 # `Dispatcher` — Law Test-Plan

-**Prefix:** `DSP` · **status:** LOCKED v1.10 · **aligned with:** laws.md LOCKED v1.10
+**Prefix:** `DSP` · **status:** LOCKED v1.11 · **aligned with:** laws.md LOCKED v1.11

 | Clause | Description | Test | Status |
 | --- | --- | --- | --- |
 | DSP-IDN-01 | The scheduled dispatcher decides one scheduled session outcome: place, skip, hold, or degraded placement; it does not sequence downstream trading stages. | `orchestration/tests/test_scheduled_dispatch.py::test_trading_day_places_day_keyed_run_request`; `orchestration/tests/test_scheduled_dispatch.py::test_weekend_and_holiday_skip_with_stated_reason` | 🟩 |
 | DSP-IDN-02 | The scheduled dispatcher owns `RunHold` and scheduled `RunRequest` placement, reads `FleetPreflight`, and never owns or rewrites preflight evidence. | `orchestration/tests/test_scheduled_dispatch_readiness.py::test_failing_fleet_holds_run_and_records_both_failures`; `orchestration/tests/test_scheduled_dispatch_readiness.py::test_readiness_reader_never_writes_master_owned_preflight` | 🟩 |
-| DSP-IDN-03 | `orchestration.dispatcher.Dispatcher` is outside this book: it is the older event-driven wrapper that publishes `run.trigger` once invoked and records the final snapshot. This book governs `scheduled_dispatch*.py`, readiness gating, hold answers, notices, the daily brief (`orchestration/daily_brief*.py`, `DSP-IDN-04`) and the container sensor (`orchestration/container_*.py`, `DSP-IDN-05`). *(DRIFT-077.)* | _tbd_ | ⬜ |
+| DSP-IDN-03 | `orchestration.dispatcher.Dispatcher` is outside this book: it is the older event-driven wrapper that publishes `run.trigger` once invoked and records the final snapshot. This book governs `scheduled_dispatch*.py`, readiness gating, hold answers, notices, the daily brief (`orchestration/daily_brief*.py`, `DSP-IDN-04`), the container sensor (`orchestration/container_*.py`, `DSP-IDN-05`) and each fire's record (`orchestration/dispatch_fire.py`, `DSP-OBS-05`). *(DRIFT-077.)* | _tbd_ | ⬜ |
 | DSP-IDN-04 | The dispatcher sends one daily brief per scheduled run it placed (`daily_brief*.py`); it reports and never decides: no brief changes a placement, hold, notice, or another component's fact. | `orchestration/tests/test_daily_brief_dispatch.py::test_a1_a_finished_run_gets_its_brief`; `orchestration/tests/test_daily_brief_boundaries.py::test_a4_the_brief_survives_the_windows_early_return`; `orchestration/tests/test_daily_brief_boundaries.py::test_a5_no_brief_for_a_skipped_or_a_never_placed_run` | 🟩 |
 | DSP-IN-01 | `as_of` must be in the known NYSE calendar; beyond-window raises and non-session days skip before side effects. | `orchestration/tests/test_scheduled_dispatch.py::test_calendar_window_exceeded_raises_explicit_error`; `orchestration/tests/test_scheduled_dispatch.py::test_weekend_and_holiday_skip_with_stated_reason` | 🟩 |
 | DSP-IN-02 | Normal and override placement require a non-empty configured universe. | `orchestration/tests/test_scheduled_dispatch.py::test_empty_configured_universe_is_an_error`; `orchestration/tests/test_scheduled_dispatch_human_edges.py::test_place_override_rejects_empty_universe` | 🟩 |
@@ -56,3 +56,5 @@
 | DSP-OUT-10 | A finished brief whose book holds a name carries the book's lines after the fills: the active Positions by ticker joined to the session's held claims, read by key; one line with no claim, else the names past their declared target (gain now, above target, at their stops) and the odds line (expected target first, stop first, neither; three likelier to stop; four with no forecast). A RED brief has none. | `orchestration/tests/test_book_odds.py::test_the_book_joins_each_held_name_to_its_sessions_claim`; `orchestration/tests/test_book_odds.py::test_a_name_without_a_readable_claim_is_unforecast`; `orchestration/tests/test_book_odds.py::test_nothing_held_is_no_book`; `orchestration/tests/test_book_odds.py::test_the_book_reads_positions_once_and_each_claim_by_key`; `orchestration/tests/test_book_odds.py::test_the_label_and_prefix_are_the_forecasters`; `orchestration/tests/test_book_brief.py::test_the_book_line_totals_the_names_past_their_target`; `orchestration/tests/test_book_brief.py::test_the_odds_line_sums_the_claims_and_names_the_likelier_to_stop`; `orchestration/tests/test_book_brief.py::test_a_book_with_no_claim_says_so_in_one_line`; `orchestration/tests/test_book_brief.py::test_no_name_past_its_target_reads_none`; `orchestration/tests/test_daily_brief_book.py::test_a_finished_brief_carries_the_book_after_its_fills`; `orchestration/tests/test_daily_brief_book.py::test_a_red_brief_carries_no_book`; `orchestration/tests/test_daily_brief_book.py::test_a_malformed_session_names_its_field` | 🟩 |
 | DSP-TRG-05 | A fire that leaves its run held and unanswered stays on the bot until 30 s before the next tick, in long polls of at most 25 s that confirm nothing, at most four per poll the time allows; on a press it records, acknowledges and confirms at once and acts by `_ACT_BY`, after it records only; it stops at the first effective answer, the deadline or a failed wait (a `telegram` Fault); a non-answer update is confirmed; a placed, skipped or answered fire does not listen. | `orchestration/tests/test_hold_listener.py::test_a_held_fire_listens_until_30_s_before_the_next_tick`; `orchestration/tests/test_hold_listener.py::test_an_answer_acts_only_by_the_act_by_time`; `orchestration/tests/test_hold_listener.py::test_a_failed_wait_is_one_fault_and_ends_the_listening`; `orchestration/tests/test_hold_listener.py::test_an_update_that_is_not_an_answer_is_confirmed_and_the_wait_goes_on`; `orchestration/tests/test_hold_listener.py::test_a_stopped_clock_cannot_hold_the_fire`; `orchestration/tests/test_hold_listener.py::test_a_fire_that_is_not_held_or_is_answered_does_not_listen`; `tests/test_hold_listener_job.py::test_the_client_waits_on_one_long_poll_and_confirms_nothing` | 🟩 |
 | DSP-PERF-02 | While a fire listens, a press is acknowledged within seconds of reaching the bot, inside Telegram's limit of about 15 s, and a `run_now` pressed by `_ACT_BY` starts the run in that fire. | `orchestration/tests/test_hold_listener.py::test_a_press_is_recorded_acknowledged_and_acted_on_at_once` | 🟩 |
+| DSP-OBS-05 | Every fire leaves one `DispatchFire` record of what it did, after its dispatch and any listening and before the sensor: keyed by its start in UTC to the second; the run id, `as_of`, tick, start and end, the action its line names or `failed` for exit code 1, the line's reason or an error word, the failure count and exit code, and for a listening fire how long, what came of it and the action an answer led to. No `POSTGRES_DSN`, no record; no amount. | `tests/test_dispatch_fire_script.py::test_every_fire_leaves_one_record_of_what_it_did`; `tests/test_dispatch_fire_script.py::test_a_held_fire_records_what_its_listening_heard`; `tests/test_dispatch_fire_script.py::test_a_failed_fire_is_recorded_with_its_error_word_only`; `tests/test_dispatch_fire_script.py::test_the_record_comes_after_the_dispatch_and_before_the_sensor`; `orchestration/tests/test_dispatch_fire.py::test_the_pack_vocabulary_declares_exactly_what_a_record_can_hold`; `orchestration/tests/test_dispatch_fire.py::test_the_key_and_the_times_are_utc_to_the_second`; `tests/test_container_sensor_script.py::test_unconfigured_weekend_stdout_is_unchanged` | 🟩 |
+| DSP-FAIL-05 | A fire's record fails only into a `Fault` and one line: a graph that cannot be built prints `error fire record not written: <type>`; a refused write is one `Fault` (`dispatch_fire`) and the same line; a refused `Fault` leaves the line; a failed close adds one line. The fire's lines, exit code and sensor are unchanged. | `tests/test_dispatch_fire_script.py::test_a_record_the_graph_refuses_is_one_fault_and_the_fire_is_unchanged`; `orchestration/tests/test_dispatch_fire.py::test_no_graph_means_no_record_and_no_line`; `orchestration/tests/test_dispatch_fire.py::test_a_graph_that_cannot_be_built_or_refuses_everything_leaves_one_line` | 🟩 |
diff --git a/orchestration/packs/trading_graph_vocabulary.json b/orchestration/packs/trading_graph_vocabulary.json
index 62e88782..1663efb2 100644
--- a/orchestration/packs/trading_graph_vocabulary.json
+++ b/orchestration/packs/trading_graph_vocabulary.json
@@ -84,7 +84,8 @@
     "WorkItemQuarantine",
     "_Reachability",
     "ContainerEvent",
-    "ContainerSensorRead"
+    "ContainerSensorRead",
+    "DispatchFire"
   ],
   "edge_types": [
     "ADVISES",
@@ -671,6 +672,20 @@
       "send_error",
       "told",
       "truncated"
+    ],
+    "DispatchFire": [
+      "action",
+      "as_of",
+      "ended_at",
+      "failures",
+      "listen_action",
+      "listen_outcome",
+      "listened_seconds",
+      "reason",
+      "run_id",
+      "started_at",
+      "status",
+      "tick"
     ]
   },
   "_owners_note": "Empty deliberately. The 8 agents that declare labels_owned mix write-sets with read-sets (reporter) and a wildcard (supervisor 'all'), so the declarations are not yet accurate enough to enforce. Reconciling them is the named next step - the mechanism (Vocabulary.check_node writer=) is built and tested."
diff --git a/pyproject.toml b/pyproject.toml
index d28581cb..522177db 100644
--- a/pyproject.toml
+++ b/pyproject.toml
@@ -1,6 +1,6 @@
 [project]
 name = "trading-agents"
-version = "0.133.02"
+version = "0.134.00"
 description = "An operator-controlled, single-user, agent-based trading system. Domain logic lives only in agents; the kernel is plumbing; contracts are the shared boundary."
 requires-python = ">=3.13"
 dependencies = [
diff --git a/scripts/dispatch_scheduled_run.py b/scripts/dispatch_scheduled_run.py
index 3cfe44f3..e4acfb0c 100644
--- a/scripts/dispatch_scheduled_run.py
+++ b/scripts/dispatch_scheduled_run.py
@@ -3,7 +3,7 @@
 Agent: tooling
 Role: load environment, require PostgreSQL, and place or skip today's RunRequest; while
       the run is held, stay on the operator's bot until shortly before the next fire
-      (DSP-TRG-05).
+      (DSP-TRG-05); then record what the fire did (DSP-OBS-05).
 External I/O: environment, PostgreSQL graph, stdout/stderr.

 Run it:
@@ -26,6 +26,12 @@ if str(_ROOT) not in sys.path:
 from dotenv import load_dotenv  # noqa: E402

 from orchestration.container_sensor_guard import sense_from_env  # noqa: E402
+from orchestration.dispatch_fire import (  # noqa: E402
+    Fire,
+    failed_fire,
+    fire_of,
+    record_from_env,
+)
 from orchestration.hold_listener import listen_while_held  # noqa: E402
 from orchestration.scheduled_dispatch import (  # noqa: E402
     CalendarWindowExceededError,
@@ -39,8 +45,12 @@ from orchestration.telegram_client import TelegramClient  # noqa: E402


 def main(argv: list[str] | None = None) -> int:
-    """Run one scheduled dispatch attempt, then the container sensor (DSP-TRG-04)."""
-    status = _dispatch(argv)
+    """Run one dispatch, record it (DSP-OBS-05), then the sensor (DSP-TRG-04)."""
+    status, fire = _dispatch(argv)
+    if fire is not None:
+        failed = record_from_env(fire, ended_at=_now(), graph_factory=_live_graph)
+        if failed:
+            print(failed, file=sys.stderr)
     line = sense_from_env(
         now=datetime.now(tz=UTC), graph_factory=_live_graph, port_factory=_telegram
     )
@@ -49,8 +59,8 @@ def main(argv: list[str] | None = None) -> int:
     return status


-def _dispatch(argv: list[str] | None) -> int:
-    """Run one scheduled dispatch attempt and return a process status."""
+def _dispatch(argv: list[str] | None) -> tuple[int, Fire | None]:
+    """Run one scheduled dispatch attempt; return its status and what it did."""
     parser = argparse.ArgumentParser(description="scheduled graph-pull dispatcher")
     parser.add_argument(
         "--as-of",
@@ -66,22 +76,23 @@ def _dispatch(argv: list[str] | None) -> int:

     _configure_stdout()
     load_dotenv(Path(args.env_file), override=False)
+    started = _now()
     as_of = _as_of_date(args.as_of)
     try:
         decision = decide_scheduled_run(as_of)
     except CalendarWindowExceededError as exc:
         print(f"error calendar-window-exceeded: {exc}", file=sys.stderr)
-        return 1
+        return 1, failed_fire(started, as_of, "calendar-window-exceeded")
     if decision.action == "skip":
         print(f"skipped {decision.run_id} reason={decision.reason}")
-        return 0
+        return 0, Fire(started, decision.run_id, as_of, "skipped", decision.reason)

     if not os.environ.get("POSTGRES_DSN"):
         print(
             "error scheduled dispatcher failed: POSTGRES_DSN is required",
             file=sys.stderr,
         )
-        return 1
+        return 1, None

     try:
         graph = _live_graph()
@@ -91,25 +102,27 @@ def _dispatch(argv: list[str] | None) -> int:
                 graph, as_of=as_of, now=_now(), telegram=telegram
             )
             print(format_dispatch_result(result))
+            heard = None
             if result.action == "held":
                 heard = listen_while_held(
                     graph, as_of=as_of, telegram=telegram, clock=_now
                 )
                 print(heard.line())
+            fire = fire_of(started, as_of, result, heard)
         finally:
             close = getattr(graph, "close", None)
             if callable(close):
                 close()
     except CalendarWindowExceededError as exc:
         print(f"error calendar-window-exceeded: {exc}", file=sys.stderr)
-        return 1
+        return 1, failed_fire(started, as_of, "calendar-window-exceeded")
     except Exception as exc:
         print(
             f"error scheduled dispatcher failed: {type(exc).__name__}",
             file=sys.stderr,
         )
-        return 1
-    return 0
+        return 1, failed_fire(started, as_of, type(exc).__name__)
+    return 0, fire


 def _now() -> datetime:
diff --git a/surfaces/dashboard/projections_fires.py b/surfaces/dashboard/projections_fires.py
new file mode 100644
index 00000000..406ac547
--- /dev/null
+++ b/surfaces/dashboard/projections_fires.py
@@ -0,0 +1,84 @@
+"""Dashboard fleet panel: the cron stage, read from Azure and from the run's fires.
+
+Agent: surfaces
+Role: SRF-OUT-10 (DL-334): the cron stage shows the job's execution as Azure reports it
+      and, from the graph, the dispatcher's fires for the run: how many, the one that
+      placed it (or, if none did, the first that held it) in the operator's time, and
+      how many failed. A run with no fire record reads as it did before.
+External I/O: injected GraphStore reads only.
+"""
+
+from __future__ import annotations
+
+from datetime import datetime
+from typing import TYPE_CHECKING
+from zoneinfo import ZoneInfo
+
+from orchestration.dispatch_fire import FAILED, FIRE_LABEL
+
+if TYPE_CHECKING:
+    from kernel import GraphStore, Node
+    from surfaces.dashboard.azure_port import AzureRow
+    from surfaces.dashboard.settings import DashboardSettings
+
+
+def cron_stage(
+    graph: GraphStore,
+    execution: AzureRow | None,
+    available: bool,
+    run_id: str,
+    settings: DashboardSettings,
+) -> tuple[str, str]:
+    """Return the cron stage's detail and status."""
+    detail = _execution_detail(execution)
+    status = _job_status(execution, available)
+    fires = sorted(
+        (
+            node
+            for node in graph.list_nodes(FIRE_LABEL)
+            if node.props.get("run_id") == run_id
+        ),
+        key=lambda node: str(node.props.get("started_at", "")),
+    )
+    if not fires:
+        return detail, status
+    parts = [detail, f"{len(fires)} fire" + ("" if len(fires) == 1 else "s")]
+    placed = next((node for node in fires if _placed(node)), None)
+    held = next((node for node in fires if node.props.get("action") == "held"), None)
+    if placed is not None:
+        parts.append("placed" + _when(placed, "at", settings))
+    elif held is not None:
+        parts.append("held" + _when(held, "from", settings))
+    failed = sum(node.props.get("action") == FAILED for node in fires)
+    if failed:
+        parts.append(f"{failed} failed")
+    if status == "idle" and placed is not None:
+        status = "good"  # the graph proves what Azure could not be asked
+    if failed and status == "good":
+        status = "warn"
+    return " · ".join(parts), status
+
+
+def _placed(node: Node) -> bool:
+    return "placed" in (node.props.get("action"), node.props.get("listen_action"))
+
+
+def _when(node: Node, word: str, settings: DashboardSettings) -> str:
+    try:
+        started = datetime.fromisoformat(str(node.props.get("started_at", "")))
+        local = started.astimezone(ZoneInfo(settings.operator_timezone))
+    except (TypeError, ValueError):
+        return ""  # a time that cannot be read is left out, never guessed
+    return f" {word} {local:%H:%M} {settings.operator_timezone.rsplit('/', 1)[-1]}"
+
+
+def _execution_detail(row: AzureRow | None) -> str:
+    if row is None:
+        return "Azure job data unavailable"
+    return f"{row.get('start_time', '')} - {row.get('status', 'unknown')}"
+
+
+def _job_status(row: AzureRow | None, available: bool) -> str:
+    if not available or row is None:
+        return "idle"
+    return "good" if row.get("status") == "Succeeded" else "crit"
diff --git a/surfaces/dashboard/projections_fleet.py b/surfaces/dashboard/projections_fleet.py
index 42550815..b48f8163 100644
--- a/surfaces/dashboard/projections_fleet.py
+++ b/surfaces/dashboard/projections_fleet.py
@@ -1,7 +1,8 @@
 """Dashboard Section-II projection — fleet lifecycle as logical stages.

 Agent: surfaces
-Role: combine graph activation/escalation proof with Azure job and replica state.
+Role: combine graph activation/escalation proof with Azure job and replica state; the
+      cron stage is `projections_fires.cron_stage` (SRF-OUT-10).
 External I/O: injected GraphStore reads and AzureReader calls only.
 """

@@ -12,6 +13,7 @@ from typing import TYPE_CHECKING

 from surfaces.dashboard.azure_port import AzureReadError
 from surfaces.dashboard.projections import run_stages
+from surfaces.dashboard.projections_fires import cron_stage
 from surfaces.dashboard.projections_state import run_recovery
 from surfaces.dashboard.time_windows import scheduled_execution
 from surfaces.queries.fleet_check import mark_refused_agents
@@ -39,15 +41,13 @@ def fleet_projection(
     agents = _agent_rows(instances, recovery)
     refused = mark_refused_agents(graph, agents, now=datetime.now(tz=UTC))
     reached = [bool(stage["reached"]) for stage in run_stages(graph, run_id)]
+    cron_detail, cron_status = cron_stage(
+        graph, execution, azure_available, run_id, settings
+    )
     replicas = [row.get("replicas") for row in apps]
     replica_total = sum(value for value in replicas if isinstance(value, int))
     stages = [
-        _stage(
-            "cron",
-            "Fired on schedule",
-            _execution_detail(execution),
-            _job_status(execution, azure_available),
-        ),
+        _stage("cron", "Fired on schedule", cron_detail, cron_status),
         _stage(
             "master",
             "Woke first, keys ready",
@@ -163,12 +163,6 @@ def _stage(who: str, did: str, detail: str, status: str) -> dict[str, str]:
     }


-def _execution_detail(row: AzureRow | None) -> str:
-    if row is None:
-        return "Azure job data unavailable"
-    return f"{row.get('start_time', '')} - {row.get('status', 'unknown')}"
-
-
 def _control_plane_status(row: AzureRow | None, available: bool) -> str:
     # idle = could not verify (no Azure, no execution row); a Failed night is a
     # real "needs attention", not an availability gap.
@@ -177,12 +171,6 @@ def _control_plane_status(row: AzureRow | None, available: bool) -> str:
     return "good" if row.get("status") == "Succeeded" else "warn"


-def _job_status(row: AzureRow | None, available: bool) -> str:
-    if not available or row is None:
-        return "idle"
-    return "good" if row.get("status") == "Succeeded" else "crit"
-
-
 def _app_detail(rows: list[AzureRow], name: str) -> str:
     row = next((item for item in rows if item.get("name") == name), None)
     return str(row.get("running_status", "unavailable")) if row else "unavailable"
diff --git a/surfaces/laws/laws.md b/surfaces/laws/laws.md
index c330524c..265b106e 100644
--- a/surfaces/laws/laws.md
+++ b/surfaces/laws/laws.md
@@ -1,6 +1,6 @@
 # `Surfaces` — Laws

-**Prefix:** `SRF` · **status:** LOCKED v1.9 · **Owner:** Yury Gurevich
+**Prefix:** `SRF` · **status:** LOCKED v1.10 · **Owner:** Yury Gurevich

 > Project graph-backed operating evidence to the human and route only bounded, audited operator intents.

@@ -82,6 +82,14 @@ green only when a functional test cites its ID (conventions §3). Tests + status
   first and ties by ticker; a name with none follows, showing its ticker, its quantity and that it
   has no forecast. A run whose session is not a date, or with nothing held, shows no row. The panel
   reads only; it writes nothing and offers no control.
+- **SRF-OUT-10** — The fleet panel's cron stage (DL-334) shows the dispatcher job's execution as
+  Azure reports it and then, when the graph holds `DispatchFire` records for the run, how many
+  fires the run had; the first fire that placed it, by its own action or the action an answer led
+  to, or when none did the first that held it, at its start in the operator's zone (`SRF-OUT-04`);
+  and how many fires failed. A failed fire turns a stage that did its job to needs-attention, and
+  never hides a failed execution; when Azure cannot be read, a fire that placed the run shows the
+  stage did its job. A run with no record reads as it did before, and a start that cannot be read
+  is left out. The stage reads only.

 ## Prohibitions (`NEV`)

@@ -234,6 +242,9 @@ green only when a functional test cites its ID (conventions §3). Tests + status

 ## Changelog

+- v1.10 — S298 / DL-334 (2026-12-02): new `SRF-OUT-10`, the fleet panel's cron stage reads the
+  dispatcher's fire records for the run: how many fires, the one that placed it (or first held
+  it) in the operator's time, and how many failed. 32 / 39 → 33 / 40.
 - v1.9 — S287 / DL-311 (2026-10-21): new `SRF-OUT-09`, the selected run's book
   panel: the brief's own book lines and one row per held name, the likeliest to reach its stop
   first leading. The test-plan's status line, left at v1.6 by the PARAM-only v1.7 and v1.8, is
diff --git a/surfaces/laws/test-plan.md b/surfaces/laws/test-plan.md
index f8beaecc..39c1b8f8 100644
--- a/surfaces/laws/test-plan.md
+++ b/surfaces/laws/test-plan.md
@@ -1,6 +1,6 @@
 # `Surfaces` — Law Test-Plan

-**Prefix:** `SRF` · **status:** LOCKED v1.9 · **aligned with:** laws.md LOCKED v1.9
+**Prefix:** `SRF` · **status:** LOCKED v1.10 · **aligned with:** laws.md LOCKED v1.10

 | Clause | Description | Test | Status |
 | --- | --- | --- | --- |
@@ -43,3 +43,4 @@
 | SRF-PERF-01 | Log and bundle reads are bounded by tail settings; invalid tail inputs fall back to the default. | `surfaces/tests/test_dashboard_app.py::test_s123_routes_use_fake_azure_and_tail_bounds`; `surfaces/tests/test_dashboard_bundle_azure.py::test_bundle_has_per_container_logs_and_real_image_tags` | 🟩 |
 | SRF-PERF-02 | Projection, fleet, cost, self-heal, GitHub, and Azure reads are bounded by declared timeout/cache settings. | _tbd_ | ⬜ |
 | SRF-OUT-09 | The selected run's book panel shows the brief's own book lines, then a row per held name from its held claim for the run's session (close, stop, target, past target, the three chances, gain), the likeliest to reach its stop first leading and names with no claim last; no session or no book, no row; it reads only. | `surfaces/tests/test_dashboard_book.py::test_the_book_view_says_what_the_brief_says_and_leads_with_the_stop`; `surfaces/tests/test_dashboard_book.py::test_a_run_with_no_request_or_no_book_shows_nothing`; `surfaces/tests/test_dashboard_book.py::test_the_panel_is_served_and_wired` | 🟩 |
+| SRF-OUT-10 | The fleet panel's cron stage shows Azure's execution, then the run's dispatcher fires: how many, the first that placed the run (its action or an answer's) or else first held it, at its start in the operator's zone, and how many failed; a failed fire turns a good stage to needs-attention and never hides a failed execution; with Azure unreadable a placing fire shows the stage did its job; no record reads as before; an unreadable start is left out. | `surfaces/tests/test_dashboard_fires.py::test_the_cron_stage_names_the_fires_and_the_one_that_placed_the_run`; `surfaces/tests/test_dashboard_fires.py::test_a_press_heard_while_listening_names_the_fire_that_placed_the_run`; `surfaces/tests/test_dashboard_fires.py::test_a_failed_fire_turns_a_good_stage_to_warn_and_keeps_a_failed_job`; `surfaces/tests/test_dashboard_fires.py::test_with_azure_unreadable_a_fire_that_placed_the_run_proves_the_stage`; `surfaces/tests/test_dashboard_fires.py::test_a_run_with_no_fire_record_reads_as_before_and_a_bad_time_is_left_out` | 🟩 |
diff --git a/uv.lock b/uv.lock
index 1a2b2aec..5d3d78af 100644
--- a/uv.lock
+++ b/uv.lock
@@ -3715,7 +3715,7 @@ wheels = [

 [[package]]
 name = "trading-agents"
-version = "0.133.2"
+version = "0.134.0"
 source = { virtual = "." }
 dependencies = [
     { name = "cryptography" },
```

---

## Appendix C — the 25 breaks, as exact replacements

Each break replaces the first text with the second in the file named, once; the named test must then
fail. Restore with `git checkout -- <file>` before the next. The planner's script (`s298_breaks.py`,
kit `wq131fire-2026-12-02/`) applies exactly these, byte for byte; after each it runs five test files
(`tests/test_dispatch_fire_script.py`, `orchestration/tests/test_dispatch_fire.py`,
`surfaces/tests/test_dashboard_fires.py`, `orchestration/tests/test_dispatcher_capability.py`,
`tests/test_dispatch_scheduled_run.py`) and prints every test that failed.

**F** = `orchestration/dispatch_fire.py`, **E** = `scripts/dispatch_scheduled_run.py`,
**P** = `surfaces/dashboard/projections_fires.py`.

| # | File | Replace | With | Must fail |
| --- | --- | --- | --- | --- |
| B1 | F | in `fire_key`, `{started_at.astimezone(UTC):%Y-%m-%dT%H:%M:%SZ}` | `{started_at:%Y-%m-%dT%H:%M:%SZ}` | U4 |
| B2 | F | `"tick": f"{fire_tick(started):%H:%M}",` | `"tick": f"{started:%H:%M}",` | S1 |
| B3 | F | `reason = result.readiness_state or result.reason` | `reason = result.reason` | S2 |
| B4 | F | `failures=len(result.failures),` | `failures=0,` | U3 |
| B5 | F | `if fire.listened.result is not None:` | `if fire.listened.result is None:` | S2 |
| B6 | F | `"status": fire.status,` | `"status": 0,` | S3 |
| B7 | F | `if not env.get("POSTGRES_DSN"):` | `if False:` | U1 |
| B8 | F | `capability="dispatch_fire",` | `capability="container_sensor",` | S4 |
| B9 | F | the last line of `record_safely`, `return f"error fire record not written: {failure}"` | `return None` | U2 |
| B10 | F | `except Exception as exc:  # a close that fails must not end the fire` | `except LookupError as exc:  # …` (the same comment) | U2 |
| B11 | E | `return 1, failed_fire(started, as_of, type(exc).__name__)` | `return 1, None` | S3 |
| B12 | E | `return 0, Fire(started, decision.run_id, as_of, "skipped", decision.reason)` | `return 0, None` | S5 |
| B13 | E | `fire = fire_of(started, as_of, result, heard)` | `fire = fire_of(started, as_of, result)` | S2 |
| B14 | E | `print(failed, file=sys.stderr)` | `print(failed)` | S4 |
| B15 | `orchestration/packs/trading_graph_vocabulary.json` | the line `"listen_action",` | nothing | U3 |
| B16 | `orchestration/Dockerfile` | `COPY orchestration/dispatch_fire.py orchestration/dispatch_fire.py` | nothing | `test_dispatcher_image_copies_everything_its_entrypoint_imports` |
| B17 | `orchestration/laws/dispatcher/laws.md` | in `CAP`'s `labels_written`, `"ContainerSensorRead",` then `"DispatchFire"` | `"ContainerSensorRead"` | `test_every_fire_stays_inside_the_declared_capability` |
| B18 | P | `if node.props.get("run_id") == run_id` | `if node.props.get("run_id") is not None` | D1 |
| B19 | P | in `_placed`, `return "placed" in (node.props.get("action"), node.props.get("listen_action"))` | `return node.props.get("action") == "placed"` | D2 |
| B20 | P | `local = started.astimezone(ZoneInfo(settings.operator_timezone))` | `local = started` | D1 |
| B21 | P | `if status == "idle" and placed is not None:` | `if status == "idle":` | D4 |
| B22 | P | `if failed and status == "good":` | `if failed and status != "idle":` | D3 |
| B23 | P | `except (TypeError, ValueError):` | `except TypeError:` | D5 |
| B24 | `surfaces/dashboard/projections_fleet.py` | `_stage("cron", "Fired on schedule", cron_detail, cron_status)` | the same with `cron_detail.split(" · ")[0]` | D1 |
| B25 | P | `elif held is not None:` | `else:` | D4 |

The byte-exact replacements are the planner's `s298_breaks.py`.

**Deployed 2026-12-03, on the operator's word:** `deploy-agents.ps1 -Action vocabulary` read back `[OK]` on
all 17 targets (05:33 UTC); images built from `v0.134.00` at `s298` (run `47043481372`, 15 of 15); the
`dispatcher-cron` job alone retagged to `s298` (05:35 UTC), `Succeeded`, equal to its snapshot but for
the image. The apps stay on `s291`; no `DeployRecord` (a whole-fleet record would be false). Kit
`wq131fire-2026-12-02/`. **F2 PASS 2026-12-04** on `sched-2026-12-03`: 12 `DispatchFire` records whose actions match the job's 12
lines one for one (3 skipped, 1 placed, 8 already-placed), 0 failures, 0 stderr (kit
`wq131fire-2026-12-02/f2_298_2026-12-03.txt`). Work-queue 131's leftover closed; (a) stays open.
