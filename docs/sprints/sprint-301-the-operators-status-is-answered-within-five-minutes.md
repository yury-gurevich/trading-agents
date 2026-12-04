# Sprint 301 — The operator's `/status` is answered within five minutes, all day

**Phase:** Etalon-first continuous improvement (DL-19)
**Branch:** `sprint-301-the-operators-status-is-answered-within-five-minutes`
**Status:** MERGED 2026-12-04 — fast-forwarded to `449916b5`, GATE PROVEN; no bump, no tag; built by Codex, 20 / 20 breaks red against its tests; the planner's tests 88 passed in place of the builder's; 8 of 8 production blobs equal the prototype's; the planner's `make ci` exit 0, all 16 steps (5,561 passed, 100.00 %, audit clean: the builder's sandbox had blocked it); CodeQL 142 against 142, 0 new; F1 PASS (the stand-in deploy run on merged `main` prints what the prototype's printed, line for line); DEPLOYED 2026-12-04 on the operator's word: images `s301` built from `eef99652` (15 of 15), `status-cron` created 20:18 AEDT on `s301`, the vocabulary set on 16 apps and both jobs; F2 (a) PASS: the first fire, 20:22 AEDT, answered the operator's two waiting `/status` (F2 (b) a day's executions and (c) a week's cost still owed)
**Version:** no bump
**Effort:** S
**Decisions:** [DL-337](../design-log.md) (eight decisions, each with what it ruled out) · [DL-336](../design-log.md) amendment 1 (the cadence, the operator's) · work-queue 120 (b)

> **Why no bump.** The change ships no package behaviour: the deploy script, the dispatcher's law
> and its rollups, two skills and the deployment doc. The status reader shipped as `0.135.00`
> (S300); S271, also a deploy-script sprint, took none. It is still the full cycle — branch, gate,
> `make gate-ran` — because `infra/deploy-agents.ps1` changes production.

---

## 🔴 MUST RULE — read the laws for every element you touch, BEFORE you write any code

**This is a gate, not advice. Do not open an editor until step 5 is done.**

| Location | What lives there | How to treat it |
| --- | --- | --- |
| `orchestration/laws/dispatcher/laws.md` | The dispatcher's **locked constitution** (v1.12) | **LOCKED.** This sprint's amendment to v1.13 is given in full in Appendix B; apply it, never edit it |
| `orchestration/laws/dispatcher/test-plan.md` | Proven (🟩) vs unproven (⬜) per clause | The three new rows name your tests: keep the names |
| `docs/laws/*.md` | Conventions, ledger, INDEX, drift register | `drift-register.md` is the one file you may append to |

Binding sections here: **`TRG`**, **`SEC`**, **`DEP`**.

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

**Yes — three new guarantees, no contracts change.** `DSP-TRG-07` (status fires are the job
`status-cron`, every five minutes all day, one at a time, at most 240 s), `DSP-SEC-04` (the job
holds the graph credential and the bot only) and `DSP-DEP-02` (every deploy path keeps it). The
amendment to v1.13, its three test-plan rows and both rollups (59 / 62 → 62 / 65) are in Appendix B.

### Element → law map

| Element you will touch | Law file(s) to read first | Why it binds |
| --- | --- | --- |
| `infra/deploy-agents.ps1` (the status job, the env guard, the vocabulary and flip steps, `down`, the action) | dispatcher `laws.md` + `test-plan.md`; `docs/laws/conventions.md` | `DSP-TRG-06` (a status fire stays off a listening dispatcher), `DSP-TRG-07`, `DSP-SEC-01`, `DSP-SEC-04`, `DSP-DEP-01`, `DSP-DEP-02` |
| `tests/test_status_job_deploy.py` (new), `tests/test_vocabulary_step.py`, `tests/test_container_sensor_deploy.py` (amended) | the same | `DSP-TRG-07`, `DSP-SEC-04`, `DSP-DEP-02`; the sensor's `DSP-TRG-04` and `DSP-SEC-03` stay as they are |
| `.claude/skills/deploy-fleet/SKILL.md`, `.claude/skills/check-fleet/SKILL.md`, `docs/deployment.md` | none (docs) | They say how many jobs the fleet has and how to retag them |

⚠️ **The dispatcher job's behaviour must not change.** Every call `Deploy-DispatcherJob`,
`Enable-ContainerSensor`, `Set-DispatcherPostgresDsn` and `Set-DispatcherServiceBusConfig` makes is
the same before and after, but for `Set-JobVocabulary` now being given the job's name. If your
change would alter one of them, stop and report.

---

## Goal

The fleet answers the operator's `/status` within five minutes, at any hour: a Container Apps job
`status-cron` runs S300's `python scripts/answer_status.py` on the dispatcher's image on the cron
`2-59/5 * * * *` UTC, one replica at a time and at most 240 seconds a fire, holding the
dispatcher's graph credential and the operator's bot and nothing else; and every deploy path that
makes or changes the dispatcher job — `up`, `vocabulary`, `postgres-flip`, the env guard, `down` —
keeps this job too, with a new action `status-job` that deploys it alone.

## Why (context)

S300 merged on 2026-12-04 as `0.135.00`: the status reader answers a `/status` once, to the
operator's chat only, with the newest scheduled run's brief (F1 passed on the test bot). Nothing
runs it. The only scheduled job, `dispatcher-cron`, fires ten times an hour on weekday nights for
the run, and its fire listens on the bot (`DSP-TRG-05`). Until this job exists the operator's
phone still cannot ask the fleet anything, which is what work-queue 120 (b) asks for.

### Measured, 2026-12-04 — read these before designing

| Claim | Value | How it was measured |
| --- | --- | --- |
| Azure accepts the cron and fires on it | `2-59/5 * * * *` read back; fires at 04:57:00 and 05:02:00 UTC, 18 and 25 s, both `Succeeded` | *[measured 2026-12-04]* a throwaway job `probe-cron-s301` (public sample image), created, read, deleted 05:02:49 UTC (kit OneDrive `wq120b-2026-12-04/s301/probe_cron_*.txt`) |
| What a fire costs | `dispatcher-cron` A$0.17 in November for about 250 fires at 0.5 vCPU / 1 GiB; about A$6 a month for 8,640 status fires | *[measured for the dispatcher]* Cost Management, RG `trading-agents`, by resource and meter (DL-336 amendment 1); *[ASSUMED for the status job]* until its own meter is read at F2 |
| The cadence | every five minutes, all day | *[the operator, 2026-12-04]*, asked with four costed options (DL-336 amendment 1) |
| The tunables pack is a replay decision path | any edit to `trading_tunables.json` marks every replayed session deployed before it unclean | *[measured, read]* `scripts/replay_fidelity_git.py`: `DECISION_PATHS` and `git diff --name-only` |
| The env guard refuses a target that does not exist yet | `dropped count: 1` for an absent target; `0` with `$_ -and` in the filter | *[measured]* pwsh 7: `Assert-EnvPreserved`'s filter on `Get-LiveJobEnvNames`'s `@()`, which arrives as `$null` |
| The dispatcher's Postgres role can write the reader's labels | table-level grants | *[measured, read]* `scripts/pg_role_plan.py` |
| A fire that exits 1 is a container alarm | one grouped message at the next nightly dispatcher fire | *[measured, read]* `orchestration/container_events.py` (`exit-error`), `container_alarm_text.py` |
| A typed `/status` waits in Telegram | at least 60 minutes | *[measured 2026-12-04]* DL-336 |

---

## Scope — and what is deliberately NOT here

1. **The tests first** (`tests/test_status_job_deploy.py`, ten tests; two existing tests amended),
   seen red on the unchanged script.
2. **The status job in `infra/deploy-agents.ps1`** (Appendix B): `$STATUS_JOB`, `$STATUS_CRON`,
   `$STATUS_TIMEOUT_SECONDS`; `Deploy-StatusJob`; `Set-JobVocabulary` given the job's name; `up`,
   `vocabulary`, `postgres-flip` (`Set-StatusPostgresDsn`), the env guard and `down` keep it; the
   action `status-job`.
3. **The env guard reads an absent target as holding no keys** (`$_ -and` in its filter).
4. **Law cycle to v1.13** — `DSP-TRG-07`, `DSP-SEC-04`, `DSP-DEP-02`; test plan; both rollups.
5. **The docs that count jobs**: `deploy-fleet` retags both jobs, `check-fleet` expects two,
   `docs/deployment.md`'s schedule table names the job.

### Out of scope (do NOT build this sprint)

- **No change to the status reader** (`orchestration/status_*.py`, `scripts/answer_status.py`) or
  any Python module. S300 built it; this sprint only runs it.
- **No change to `orchestration/packs/trading_tunables.json`** (replay fidelity, measured above).
- **`infra/status.ps1`, the dashboard's image-currency check and the credential audit** each name one
  job. They stay as they are (DL-337, named residue).
- **No deploy.** The planner creates the job after merge.
- **No version bump** (above).

### The road not taken (LAW-06)

- **The cron in the tunables pack, beside `dispatcher.cron`.** Rejected: the pack is a replay
  decision path, and the edit would mark every session replayed before it unclean.
- **Folding status into `dispatcher-cron`.** Rejected: its cron is weekday nights only, and its
  fire listens on the bot until 30 s before its next tick.
- **A Postgres role of its own.** Rejected: a new role and Key Vault secret for a reader that writes
  two labels; the dispatcher's role holds table-level grants.
- **Retries.** Rejected: a refused reply is answered by the next fire (`DSP-IDM-05`), five minutes on.
- **A cheaper cadence.** The operator's choice, offered at 10 and 15 minutes and at waking hours only.

---

## The design decisions — made, and recorded in DL-337

1. **One job on the dispatcher's image**, `python scripts/answer_status.py`, 0.5 vCPU and 1 GiB.
2. **The cron is a script constant**, `$STATUS_CRON = "2-59/5 * * * *"`, not a pack key.
3. **One at a time**: one replica, no retry, 240 s.
4. **The graph and the bot only**: the dispatcher's DSN and the two Telegram secrets.
5. **Every path that keeps the dispatcher job keeps this one**, plus the action `status-job`.
6. **The env guard reads an absent target as holding no keys.**
7. **No version bump.**
8. **A failing fire is a container alarm, accepted**; F2 counts how often.

---

## Blast radius — measured 2026-12-04

| What | Detail |
| --- | --- |
| Files changed | `infra/deploy-agents.ps1` (1,041 → 1,130 lines; PowerShell, outside the module-size scope), the dispatcher's `laws.md` and `test-plan.md`, `docs/laws/INDEX.md`, `docs/laws/ledger.md`, `docs/deployment.md`, two skills: Appendix B's 8 files. Tests: one new file, two amended |
| Agents affected | none; no Python module changes |
| Contract change? | no |
| Graph vocabulary change? | no (S300 added `StatusRequest`; it is not yet deployed: the vocabulary step after merge carries it) |
| New env keys / tunables | none; the job's three env names are the dispatcher's |
| Deploy implication | after merge, the planner: build the dispatcher image, `deploy-agents.ps1 status-job -Tag <tag>`, then `deploy-agents.ps1 vocabulary` |
| Rollback | `az containerapp job delete -n status-cron -g trading-agents`; nothing else moves. A `StatusRequest` or `Fault` the job wrote stays in the graph |

---

## Steps, in order

1. **Read the laws** (MUST RULE above) and write the Law reading record.
2. **Write the tests** of the Test plan and run, on the unchanged script, with
   `PYTHON_DOTENV_DISABLED=1`:
   `uv run --no-sync pytest tests/test_status_job_deploy.py tests/test_vocabulary_step.py tests/test_container_sensor_deploy.py tests/test_deploy_script_invariants.py tests/test_deploy_tunables_pack.py --no-cov -q -p no:cacheprovider`. Expected: **12 failed, 76 passed**.
3. **Apply Appendix B** with `git apply`; `git hash-object` on its 8 files must print its blob ids.
4. **The same command again**: **88 passed**.
5. **Plant the 20 breaks of Appendix C**, one at a time; each must go red on its named test.
6. **`make ci`**, redirected to a file, never piped.
7. **Fill the handback sections** at the bottom of this file.

---

## Test plan

All in `tests/test_status_job_deploy.py` unless named. They read the script's source; `make ci`
cannot run PowerShell. The planner's stand-in run (every `az` call recorded, no network) proves
the same calls are sent.

| # | Test | Plants | Must prove |
| --- | --- | --- | --- |
| J1 | 🎯 `test_the_status_cron_is_every_five_minutes_off_the_dispatchers_ticks` | the script's `$STATUS_CRON` | `2-59/5 * * * *`: the minutes 2, 7, …, 57, none a multiple of ten; `Deploy-StatusJob` uses it; no `Resolve-StatusCron` (not the pack) — `DSP-TRG-07` |
| J2 | `test_a_status_fire_runs_the_status_script_alone_and_ends_before_the_next` | `Deploy-StatusJob` | the dispatcher's image at `$Tag`; `--command python --args scripts/answer_status.py`; timeout `$STATUS_TIMEOUT_SECONDS` = 240; retry 0; one replica; create and update both carry these — `DSP-TRG-07` |
| J3 | `test_the_status_job_carries_the_graph_and_the_bot_and_nothing_else` | the same | env and secrets are the graph's and Telegram's; no Service Bus, sensor or identity; `up` passes the dispatcher's graph config — `DSP-SEC-04` |
| J4 | `test_the_job_is_read_back_from_the_resource_and_its_vocabulary_set` | the same | state from `Get-JobState $STATUS_JOB`; then `Set-JobVocabulary $STATUS_JOB`; one `Check`; returns `$ok` — `DSP-DEP-02` |
| J5 | `test_set_job_vocabulary_sets_and_reads_back_the_job_it_is_given` | `Set-JobVocabulary` | takes `[string]$job`, names no job itself; the three dispatcher callers pass `$DISPATCHER_JOB` — `DSP-DEP-02` |
| J6 | `test_a_full_up_deploys_the_status_job_after_the_dispatchers` | `Up` | dispatcher job, then status job, then the sensor — `DSP-DEP-02` |
| J7 | `test_the_vocabulary_step_sets_the_status_job_and_fails_on_it` | `Enable-Vocabulary` | sets `$STATUS_JOB`, checks it, and its result is in the step's — `DSP-DEP-02` |
| J8 | `test_the_env_guard_holds_the_status_job_and_an_absent_target_has_no_keys` | `Assert-FleetEnvPreserved`, `Assert-EnvPreserved` | the status job's three planned names; `$_ -and` in the filter — `DSP-DEP-02` |
| J9 | `test_the_role_flip_moves_the_status_jobs_dsn_with_the_dispatchers` | `Flip-PostgresRoles`, `Set-StatusPostgresDsn` | after the dispatcher's, with the dispatcher's graph config — `DSP-SEC-04`, `DSP-DEP-02` |
| J10 | `test_down_deletes_the_status_job_and_the_action_deploys_it_alone` | `Down`, the action | `down` deletes it; `status-job` declared, dispatched, throws on failure — `DSP-DEP-02` |
| V1 | `tests/test_vocabulary_step.py::test_the_step_sets_every_app_and_the_job_and_reads_each_back` (amended) | `Set-JobVocabulary` | reads back `Get-JobState $job` (was `$DISPATCHER_JOB`) |
| V2 | `tests/test_container_sensor_deploy.py::test_a30_sensor_identity_role_and_workspace_are_exact` (amended) | `Enable-ContainerSensor` | `(Set-JobVocabulary $DISPATCHER_JOB)` (was `(Set-JobVocabulary)`) |

---

## Success factors

- [x] Appendix B's 8 files carry its blob ids.
- [x] Ten new tests and two amended, red on the unchanged script (12 failed, 76 passed), green after (88 passed).
- [x] Each of the 20 breaks of Appendix C planted, seen red on its named test, restored.
- [x] Law dispatcher v1.13, its test plan and both rollups as Appendix B gives; `check_law_coverage` passes.
- [x] `orchestration/packs/trading_tunables.json` and every Python module outside the three test files unchanged.
- [x] The Law reading record filled before the first change.
- [ ] `make ci` exit 0, 100.00 % coverage, redirected to a file.

---

## Traps

🪤 **The pack is not the place for the cron**, though `dispatcher.cron` lives there. Replay fidelity
reads the pack's file name, not its content.
🪤 **`function Up` also matches `function Upgrade-PostgresSchema`.** A test helper that finds a
function by name must stop at a space or a parenthesis after it.
🪤 **`make ci` cannot run PowerShell.** The tests read the source; a test that passes because a
string is present somewhere else in the file proves nothing. Read each function's body.
🪤 **The env guard's fix is one guard, `$_ -and`.** Do not rewrite `Assert-EnvPreserved`.
🪤 **Apply Appendix B with `git apply`; never retype it.**

---

## Guardrails (every sprint)

- No agent imports another agent; kernel imports nothing above it (`import-linter`).
- Every module < 200 lines (warn at 150). 📌 `tests/test_status_job_deploy.py` **150**,
  `tests/test_vocabulary_step.py` **70**, `tests/test_container_sensor_deploy.py` **73**.
- Module docstring declares `Agent:` / `Role:` / `External I/O:`.
- `make ci` **every step** green, **100.00 %**. **Never measure the gate through a pipe.**
- No version bump, no `uv lock`, no `uv sync`.
- Secrets never through the worktree — the worktree has **no `.env`**, and nothing here needs one.

---

## Sequencing after merge (the planner's)

1. Run the planner's tests in place of the builder's; 20 breaks against the builder's tests;
   the planner's own `make ci`; push; **`make gate-ran`** from `../ta-s301` (check the SHA); CodeQL
   set-diff against 142 after the branch's CI; fast-forward `main`; no tag (no bump).
2. **F1, $0:** on merged `main`, kit `s301/standin_s301.ps1` against `infra/deploy-agents.ps1`: the
   create and update calls carry the cron, the image, the command and the bounds; `vocabulary`,
   `postgres-flip` and `down` reach `status-cron`; a hand-set key on it refuses `up`.
3. **Deploy, on the operator's word:** build the dispatcher image from merged `main`
   (`build-images.yml`, `image_tag=s301`); `deploy-agents.ps1 status-job -Tag s301` right after a
   `:x2` or `:x7` tick (it creates the job, then sets its vocabulary); then
   `deploy-agents.ps1 vocabulary` (all 16 apps, both jobs: `StatusRequest` reaches them). Read back
   the job: cron, image, args, timeout, `Succeeded`.
4. **F2:** the operator types `/status` to the **fleet** bot and is answered within five minutes;
   a day's executions (about 288, all `Succeeded`, none over 240 s); the job's own cost after a week
   against the A$6 assumption; how many status `Fault`s and container alarms the job raised.

---

## Handover — paste this to Codex

```text
You are building Sprint 301 in the worktree ../ta-s301, on the branch
sprint-301-the-operators-status-is-answered-within-five-minutes. Never work on main.

Read docs/sprints/sprint-301-the-operators-status-is-answered-within-five-minutes.md, whole,
before anything else. It is the spec, and its bottom sections are your handback. Every decision is
made: Appendix B is the whole production change (8 files, the law cycle included), and you write
one test file and amend two tests.

In order:
1. Read orchestration/laws/dispatcher/laws.md and test-plan.md, docs/laws/conventions.md and
   docs/laws/drift-register.md, and DL-337 in docs/design-log.md. Fill the Law reading record in the
   spec BEFORE any change. The law-cycle answer: Yes, three new guarantees (DSP-TRG-07, DSP-SEC-04,
   DSP-DEP-02), written in full in Appendix B; no contracts change.
2. Write tests/test_status_job_deploy.py with exactly the ten test names of the Test plan (J1 to
   J10), each docstring citing the clauses the table gives; amend the two existing tests (V1, V2)
   as described. Run
     uv run --no-sync pytest tests/test_status_job_deploy.py tests/test_vocabulary_step.py tests/test_container_sensor_deploy.py tests/test_deploy_script_invariants.py tests/test_deploy_tunables_pack.py --no-cov -q -p no:cacheprovider
   with PYTHON_DOTENV_DISABLED=1 on the unchanged script, and paste the output into the Closeout.
   Expected: 12 failed, 76 passed.
3. Apply Appendix B: save its diff block to a file outside the repository's tracked files and run
   git apply on it. Then git hash-object on the 8 files must print the 8 blob ids Appendix B gives.
4. Run the same pytest command again: 88 passed.
5. Plant the 20 breaks of Appendix C one at a time. Each must go red on the test named for
   it. Restore each with git checkout of that file before the next (commit your work first).
6. Run uv run --no-sync ruff format on the test files, then make ci redirected to a file, and read
   the file. If a step cannot run in your sandbox (the dependency audit needs a network), say
   "not done" for that step and paste its lines.
7. Fill Test plan results, Closeout and Return notes; set Status to BUILT here and in this sprint's
   row of docs/sprints/README.md (the row's status cell must lead with BUILT). Commit on the branch.

DO NOT: run uv lock or uv sync; bump the version; run any az command or deploy-agents.ps1; make any
network call; change any file Appendix B does not name except tests/test_status_job_deploy.py,
tests/test_vocabulary_step.py, tests/test_container_sensor_deploy.py, this spec and
docs/sprints/README.md; edit orchestration/packs/trading_tunables.json or any Python module; add a
design-log entry; edit docs/STATE.md, docs/work-queue.md or docs/design-log.md; add a noqa; paste a
whole make ci log into the spec; measure make ci through a pipe.

Traps: a helper that finds "function Up" must not match "function Upgrade-PostgresSchema"; read each
function's own body, not the whole file; the cron is a script constant, not a pack key; apply the
diff, never retype it; ruff format is a pre-commit hook; every module under 200 lines.

Two tiers of trouble. A wrong path, count or command in this spec whose intent is plain: correct
it, go on, and record it in the Return notes. A blob id that does not match after a clean git
apply, a law that contradicts the spec, an existing test that fails, or a break that stays green:
STOP and report. State anything not done as "not done" or "verified failing". Never write a Result
for work you have not done.

Handback checklist, each answered in the Closeout:
 1. Law reading record filled before the first change; the law-cycle answer with its reason.
 2. Red output of step 2 pasted.
 3. The 8 blob ids after git apply, as printed.
 4. Green output of step 4 pasted.
 5. git diff --stat against the base: exactly Appendix B's 8 files, the three test files, this
    spec and docs/sprints/README.md.
 6. The 20 breaks, one line each: the test that went red, and restored.
 7. The line counts of the three test files.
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
| The status job in the deploy script | Dispatcher laws v1.12 and test-plan, whole; conventions, whole; drift register, whole; DL-337 | DSP-TRG-06, DSP-TRG-07, DSP-SEC-01, DSP-SEC-04 | No; apply the prescribed v1.13 amendment, keeping the listening dispatcher untouched. |
| The env guard, the vocabulary and flip steps, `down`, the action | Same whole law files and DL-337, read before this record | DSP-DEP-01, DSP-DEP-02, DSP-SEC-04; sensor DSP-TRG-04 and DSP-SEC-03 unchanged | No; use function-local assertions and preserve dispatcher calls except the vocabulary argument. |
| The docs that count jobs | No agent law required; Appendix B and DL-337 read | Documentation only | No; apply the exact diff. |

**Law-cycle question — does this sprint change `contracts/` or add a new guarantee?**

Yes: DSP-TRG-07, DSP-SEC-04 and DSP-DEP-02 add three guarantees; no contracts change. Appendix B supplies the full v1.13 law cycle. Record written before test or production changes, base `836790773ee896a3b462ee9f3d786540979f518f`, requested branch and tree confirmed, no `.env`.

**Contradictions found between a law and this spec:** None found.

**Laws found silent where a decision was needed:** None beyond the three guarantees already decided in DL-337 and supplied in Appendix B.

**Clauses that were ⬜ and are now proven:** New DSP-TRG-07, DSP-SEC-04 and DSP-DEP-02 are proven by J1–J10; existing gray clauses remain gray.

---

## Test plan results — fill at handback

| Plan # | Final test name | File | Status | Clause(s) cited |
| --- | --- | --- | --- | --- |
| J1 | `test_the_status_cron_is_every_five_minutes_off_the_dispatchers_ticks` | `tests/test_status_job_deploy.py` | PASS | DSP-TRG-07 |
| J2 | `test_a_status_fire_runs_the_status_script_alone_and_ends_before_the_next` | `tests/test_status_job_deploy.py` | PASS | DSP-TRG-07 |
| J3 | `test_the_status_job_carries_the_graph_and_the_bot_and_nothing_else` | `tests/test_status_job_deploy.py` | PASS | DSP-SEC-04 |
| J4 | `test_the_job_is_read_back_from_the_resource_and_its_vocabulary_set` | `tests/test_status_job_deploy.py` | PASS | DSP-DEP-02 |
| J5 | `test_set_job_vocabulary_sets_and_reads_back_the_job_it_is_given` | `tests/test_status_job_deploy.py` | PASS | DSP-DEP-02 |
| J6 | `test_a_full_up_deploys_the_status_job_after_the_dispatchers` | `tests/test_status_job_deploy.py` | PASS | DSP-DEP-02 |
| J7 | `test_the_vocabulary_step_sets_the_status_job_and_fails_on_it` | `tests/test_status_job_deploy.py` | PASS | DSP-DEP-02 |
| J8 | `test_the_env_guard_holds_the_status_job_and_an_absent_target_has_no_keys` | `tests/test_status_job_deploy.py` | PASS | DSP-DEP-02 |
| J9 | `test_the_role_flip_moves_the_status_jobs_dsn_with_the_dispatchers` | `tests/test_status_job_deploy.py` | PASS | DSP-SEC-04, DSP-DEP-02 |
| J10 | `test_down_deletes_the_status_job_and_the_action_deploys_it_alone` | `tests/test_status_job_deploy.py` | PASS | DSP-DEP-02 |
| V1 | `test_the_step_sets_every_app_and_the_job_and_reads_each_back` | `tests/test_vocabulary_step.py` | PASS | DL-303 D7 (existing citation) |
| V2 | `test_a30_sensor_identity_role_and_workspace_are_exact` | `tests/test_container_sensor_deploy.py` | PASS | DSP-SEC-03 |

**Tests added beyond the plan:** None.

---

## Closeout — evidence

**Status:** BUILT; implementation proven locally; full CI verified failing at the blocked dependency audit.

**Committed BUILT handback SHA:** `4cc6b9cd69b61ebf733a1e1cbb6886e7344cc879` includes BUILT in this spec and the README row; this follow-up records that committed SHA.

**Tree the proofs ran in (and `.env` present?):** `C:\Users\yury_\Downloads\project\ta-s301`, branch `sprint-301-the-operators-status-is-answered-within-five-minutes`. No `.env`: root existence check false and recursive `rg --files --hidden --no-ignore -g .env .` returned no matches. Proof artifacts are outside the worktree, in `C:\Users\yury_\Downloads\project\ta-s301-proof`.

**Result:** Appendix B applied using `git apply ../ta-s301-proof/appendix-b.patch`; all eight blob IDs matched. Red 12 failed / 76 passed, green 88 passed; all 20 named breaks red and restored; formatted/restored suite 88 passed. Implementation and law-reading record committed as `8d978e49d17065936bb8db054e1990a6eaa2ba1f` before the mutations. No version, lock, pack, contracts or other Python-module changes.

**Files changed:** Exactly the 13 authorized files against base `836790773ee896a3b462ee9f3d786540979f518f`:

```text
 .claude/skills/check-fleet/SKILL.md                |   7 +-
 .claude/skills/deploy-fleet/SKILL.md               |  13 +-
 docs/deployment.md                                 |   1 +
 docs/laws/INDEX.md                                 |   2 +-
 docs/laws/ledger.md                                |   2 +-
 docs/sprints/README.md                             |   2 +-
 ...ators-status-is-answered-within-five-minutes.md | 284 ++++++++++++++++++---
 infra/deploy-agents.ps1                            | 111 +++++++-
 orchestration/laws/dispatcher/laws.md              |  21 +-
 orchestration/laws/dispatcher/test-plan.md         |   5 +-
 tests/test_container_sensor_deploy.py              |   5 +-
 tests/test_status_job_deploy.py                    | 194 ++++++++++++++
 tests/test_vocabulary_step.py                      |   2 +-
 13 files changed, 593 insertions(+), 56 deletions(-)
```

**Design decisions:** recorded as [DL-337](../design-log.md) by the planner — eight decisions, each with what it ruled out. No new decision or design-log entry.

**Law-first evidence:** The record above was written before any test or production edit. Yes: three new guarantees (DSP-TRG-07, DSP-SEC-04, DSP-DEP-02), no contracts change; full v1.13 amendment and both 62 / 65 rollups applied from Appendix B. Law coverage passed in hooks and CI.

**Proof — the red run first:** `PYTHON_DOTENV_DISABLED=1`, `UV_NO_SYNC=1`, `UV_OFFLINE=1`; unchanged deploy script, exit 1. Command for both red and green:

```text
uv run --no-sync pytest tests/test_status_job_deploy.py tests/test_vocabulary_step.py tests/test_container_sensor_deploy.py tests/test_deploy_script_invariants.py tests/test_deploy_tunables_pack.py --no-cov -q -p no:cacheprovider
```

Output, pasted from `../ta-s301-proof/red.txt`:

```text
FFFFFFFFFF.F..F......................................................... [ 81%]
................                                                         [100%]
================================== FAILURES ===================================
____ test_the_status_cron_is_every_five_minutes_off_the_dispatchers_ticks _____
tests\test_status_job_deploy.py:27: in test_the_status_cron_is_every_five_minutes_off_the_dispatchers_ticks
    assert '$STATUS_JOB = "status-cron"' in source
E   assert '$STATUS_JOB = "status-cron"' in '# deploy-agents.ps1 � One-command fleet deploy/teardown for Azure Container Apps.\n#\n#   pwsh infra/deploy-agents.ps...} }\n  \'vocabulary\' { if (-not (Enable-Vocabulary)) { throw "graph vocabulary not set" } }\n  \'down\' { Down }\n}\n'
__ test_a_status_fire_runs_the_status_script_alone_and_ends_before_the_next ___
tests\test_status_job_deploy.py:41: in test_a_status_fire_runs_the_status_script_alone_and_ends_before_the_next
    body = _function("Deploy-StatusJob")
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
tests\test_status_job_deploy.py:20: in _function
    assert found is not None, f"missing function {name}"
E   AssertionError: missing function Deploy-StatusJob
E   assert None is not None
_____ test_the_status_job_carries_the_graph_and_the_bot_and_nothing_else ______
tests\test_status_job_deploy.py:63: in test_the_status_job_carries_the_graph_and_the_bot_and_nothing_else
    body = _function("Deploy-StatusJob")
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
tests\test_status_job_deploy.py:20: in _function
    assert found is not None, f"missing function {name}"
E   AssertionError: missing function Deploy-StatusJob
E   assert None is not None
_____ test_the_job_is_read_back_from_the_resource_and_its_vocabulary_set ______
tests\test_status_job_deploy.py:74: in test_the_job_is_read_back_from_the_resource_and_its_vocabulary_set
    body = _function("Deploy-StatusJob")
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
tests\test_status_job_deploy.py:20: in _function
    assert found is not None, f"missing function {name}"
E   AssertionError: missing function Deploy-StatusJob
E   assert None is not None
_______ test_set_job_vocabulary_sets_and_reads_back_the_job_it_is_given _______
tests\test_status_job_deploy.py:86: in test_set_job_vocabulary_sets_and_reads_back_the_job_it_is_given
    assert "function Set-JobVocabulary([string]$job)" in _script()
E   assert 'function Set-JobVocabulary([string]$job)' in '# deploy-agents.ps1 � One-command fleet deploy/teardown for Azure Container Apps.\n#\n#   pwsh infra/deploy-agents.ps...} }\n  \'vocabulary\' { if (-not (Enable-Vocabulary)) { throw "graph vocabulary not set" } }\n  \'down\' { Down }\n}\n'
E    +  where '# deploy-agents.ps1 � One-command fleet deploy/teardown for Azure Container Apps.\n#\n#   pwsh infra/deploy-agents.ps...} }\n  \'vocabulary\' { if (-not (Enable-Vocabulary)) { throw "graph vocabulary not set" } }\n  \'down\' { Down }\n}\n' = _script()
_________ test_a_full_up_deploys_the_status_job_after_the_dispatchers _________
tests\test_status_job_deploy.py:102: in test_a_full_up_deploys_the_status_job_after_the_dispatchers
    assert body.index(dispatcher) < body.index(status) < body.index("Enable-ContainerSensor | Out-Null")
                                    ^^^^^^^^^^^^^^^^^^
E   ValueError: substring not found
________ test_the_vocabulary_step_sets_the_status_job_and_fails_on_it _________
tests\test_status_job_deploy.py:108: in test_the_vocabulary_step_sets_the_status_job_and_fails_on_it
    assert "$statusOk = Set-JobVocabulary $STATUS_JOB" in body
E   assert '$statusOk = Set-JobVocabulary $STATUS_JOB' in '  # DL-303: a vocabulary that moved reaches the master, every agent app and the job\n  # without a full `up`, which w...n  $jobOk = Set-JobVocabulary\n  Check $jobOk "graph vocabulary on $DISPATCHER_JOB"\n  Bot\n  return $ok -and $jobOk\n'
__ test_the_env_guard_holds_the_status_job_and_an_absent_target_has_no_keys ___
tests\test_status_job_deploy.py:116: in test_the_env_guard_holds_the_status_job_and_an_absent_target_has_no_keys
    assert '$statusPlanned = @("POSTGRES_DSN", "TELEGRAM_BOT_TOKEN", "TELEGRAM_CHAT_ID")' in body
E   assert '$statusPlanned = @("POSTGRES_DSN", "TELEGRAM_BOT_TOKEN", "TELEGRAM_CHAT_ID")' in '  # Runs BEFORE the first create, so a refusal leaves the fleet untouched rather\n  # than half-deployed. Master is n...EnvPreserved $DISPATCHER_JOB (Get-LiveJobEnvNames $DISPATCHER_JOB) $dispatcherPlanned) -and $ok\n  Bot\n  return $ok\n'
______ test_the_role_flip_moves_the_status_jobs_dsn_with_the_dispatchers ______
tests\test_status_job_deploy.py:124: in test_the_role_flip_moves_the_status_jobs_dsn_with_the_dispatchers
    assert flip.index("$ok = (Set-DispatcherPostgresDsn) -and $ok") < flip.index("$ok = (Set-StatusPostgresDsn) -and $ok")
                                                                      ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
E   ValueError: substring not found
______ test_down_deletes_the_status_job_and_the_action_deploys_it_alone _______
tests\test_status_job_deploy.py:138: in test_down_deletes_the_status_job_and_the_action_deploys_it_alone
    assert "az containerapp job delete --name $STATUS_JOB" in body
E   assert 'az containerapp job delete --name $STATUS_JOB' in '  Top "TEARDOWN"\n  az containerapp job delete --name $DISPATCHER_JOB --resource-group $RG `\n    --subscription $SUB...deleted $name"\n  }\n  Bot\n  Write-Host "`nFleet down. Scheduler removed and spend stopped." -ForegroundColor Green\n'
________ test_the_step_sets_every_app_and_the_job_and_reads_each_back _________
tests\test_vocabulary_step.py:52: in test_the_step_sets_every_app_and_the_job_and_reads_each_back
    assert "Get-JobState $job" in _function("Set-JobVocabulary")
E   assert 'Get-JobState $job' in '  $state = Invoke-Az @(\n    "containerapp", "job", "update", "--name", $DISPATCHER_JOB,\n    "--resource-group", $RG..."-o", "tsv"\n  )\n  if ($null -eq $state) { return $false }\n  return (Get-JobState $DISPATCHER_JOB) -eq "Succeeded"\n'
E    +  where '  $state = Invoke-Az @(\n    "containerapp", "job", "update", "--name", $DISPATCHER_JOB,\n    "--resource-group", $RG..."-o", "tsv"\n  )\n  if ($null -eq $state) { return $false }\n  return (Get-JobState $DISPATCHER_JOB) -eq "Succeeded"\n' = _function('Set-JobVocabulary')
____________ test_a30_sensor_identity_role_and_workspace_are_exact ____________
tests\test_container_sensor_deploy.py:47: in test_a30_sensor_identity_role_and_workspace_are_exact
    assert '$vocabOk = ($state -eq "Succeeded") -and (Set-JobVocabulary $DISPATCHER_JOB)' in sensor
E   assert '$vocabOk = ($state -eq "Succeeded") -and (Set-JobVocabulary $DISPATCHER_JOB)' in '\n  # DL-301: the dispatcher job reads the platform\'s container events as its own\n  # system-assigned identity, whi...r") -eq "Succeeded")\n  Check $packOk "credential and LLM packs on master"\n  Bot\n  return $vocabOk -and $packOk\n}\n'
=========================== short test summary info ===========================
FAILED tests/test_status_job_deploy.py::test_the_status_cron_is_every_five_minutes_off_the_dispatchers_ticks
FAILED tests/test_status_job_deploy.py::test_a_status_fire_runs_the_status_script_alone_and_ends_before_the_next
FAILED tests/test_status_job_deploy.py::test_the_status_job_carries_the_graph_and_the_bot_and_nothing_else
FAILED tests/test_status_job_deploy.py::test_the_job_is_read_back_from_the_resource_and_its_vocabulary_set
FAILED tests/test_status_job_deploy.py::test_set_job_vocabulary_sets_and_reads_back_the_job_it_is_given
FAILED tests/test_status_job_deploy.py::test_a_full_up_deploys_the_status_job_after_the_dispatchers
FAILED tests/test_status_job_deploy.py::test_the_vocabulary_step_sets_the_status_job_and_fails_on_it
FAILED tests/test_status_job_deploy.py::test_the_env_guard_holds_the_status_job_and_an_absent_target_has_no_keys
FAILED tests/test_status_job_deploy.py::test_the_role_flip_moves_the_status_jobs_dsn_with_the_dispatchers
FAILED tests/test_status_job_deploy.py::test_down_deletes_the_status_job_and_the_action_deploys_it_alone
FAILED tests/test_vocabulary_step.py::test_the_step_sets_every_app_and_the_job_and_reads_each_back
FAILED tests/test_container_sensor_deploy.py::test_a30_sensor_identity_role_and_workspace_are_exact
12 failed, 76 passed in 5.96s
```

**Proof — the eight blobs after `git apply`, as printed:**

```text
e3162aafb2f7c154eac11ef9305988ff9a5e555c  .claude/skills/check-fleet/SKILL.md
3c784c54a5af68604839e23c98f5c266303c53df  .claude/skills/deploy-fleet/SKILL.md
f99a0681c244c9dddd7c5fe46a55df62134b447e  docs/deployment.md
8997cd18d5a930bffef6d86d5ff8c2865e2aed6f  docs/laws/INDEX.md
00a08032da5c7bdf323cc4a09dd599344342633f  docs/laws/ledger.md
2f87e93422021be3885077632ce49e233e351bd1  infra/deploy-agents.ps1
9c27786ca62325e9628bb7cf204127b2fbcf23ea  orchestration/laws/dispatcher/laws.md
0a4595b4678d024999553e345065bcd7b6d35cc6  orchestration/laws/dispatcher/test-plan.md
```

**Proof — the green run:** Same command and environment, exit 0; `../ta-s301-proof/green.txt`:

```text
........................................................................ [ 81%]
................                                                         [100%]
88 passed in 3.61s
```

After all breaks were restored, same command, exit 0 (`green-restored.txt`):

```text
........................................................................ [ 81%]
................                                                         [100%]
88 passed in 3.59s
```

**Guards planted:** Each exact Appendix C replacement applied once; the five-file command ran on every break; the named test failed, then `git checkout -- infra/deploy-agents.ps1` restored it before the next. Detailed outputs: external `B1.txt` through `B20.txt`; summary:

```text
B1: test_the_status_cron_is_every_five_minutes_off_the_dispatchers_ticks went red; restored with git checkout -- infra/deploy-agents.ps1
B2: test_the_status_cron_is_every_five_minutes_off_the_dispatchers_ticks went red; restored with git checkout -- infra/deploy-agents.ps1
B3: test_a_status_fire_runs_the_status_script_alone_and_ends_before_the_next went red; restored with git checkout -- infra/deploy-agents.ps1
B4: test_a_status_fire_runs_the_status_script_alone_and_ends_before_the_next went red; restored with git checkout -- infra/deploy-agents.ps1
B5: test_a_status_fire_runs_the_status_script_alone_and_ends_before_the_next went red; restored with git checkout -- infra/deploy-agents.ps1
B6: test_a_status_fire_runs_the_status_script_alone_and_ends_before_the_next went red; restored with git checkout -- infra/deploy-agents.ps1
B7: test_a_status_fire_runs_the_status_script_alone_and_ends_before_the_next went red; restored with git checkout -- infra/deploy-agents.ps1
B8: test_the_status_job_carries_the_graph_and_the_bot_and_nothing_else went red; restored with git checkout -- infra/deploy-agents.ps1
B9: test_a_full_up_deploys_the_status_job_after_the_dispatchers went red; restored with git checkout -- infra/deploy-agents.ps1
B10: test_the_job_is_read_back_from_the_resource_and_its_vocabulary_set went red; restored with git checkout -- infra/deploy-agents.ps1
B11: test_the_job_is_read_back_from_the_resource_and_its_vocabulary_set went red; restored with git checkout -- infra/deploy-agents.ps1
B12: test_set_job_vocabulary_sets_and_reads_back_the_job_it_is_given went red; restored with git checkout -- infra/deploy-agents.ps1
B13: test_the_vocabulary_step_sets_the_status_job_and_fails_on_it went red; restored with git checkout -- infra/deploy-agents.ps1
B14: test_the_env_guard_holds_the_status_job_and_an_absent_target_has_no_keys went red; restored with git checkout -- infra/deploy-agents.ps1
B15: test_the_env_guard_holds_the_status_job_and_an_absent_target_has_no_keys went red; restored with git checkout -- infra/deploy-agents.ps1
B16: test_the_role_flip_moves_the_status_jobs_dsn_with_the_dispatchers went red; restored with git checkout -- infra/deploy-agents.ps1
B17: test_the_role_flip_moves_the_status_jobs_dsn_with_the_dispatchers went red; restored with git checkout -- infra/deploy-agents.ps1
B18: test_down_deletes_the_status_job_and_the_action_deploys_it_alone went red; restored with git checkout -- infra/deploy-agents.ps1
B19: test_down_deletes_the_status_job_and_the_action_deploys_it_alone went red; restored with git checkout -- infra/deploy-agents.ps1
B20: test_a_full_up_deploys_the_status_job_after_the_dispatchers went red; restored with git checkout -- infra/deploy-agents.ps1
```

**Module line counts:** After required `uv run --no-sync ruff format` on all three test files; all below 200:

```text
test_status_job_deploy.py: 194 lines
test_vocabulary_step.py: 70 lines
test_container_sensor_deploy.py: 73 lines
```

**`make ci`:** Redirected directly to `C:\Users\yury_\Downloads\project\ta-s301-proof\make-ci.txt`; exit 2, also saved in `make-ci.exit.txt`. Ran on committed baseline `8d978e49d17065936bb8db054e1990a6eaa2ba1f`, with no `.env`; `PYTHON_DOTENV_DISABLED=1`, `UV_NO_SYNC=1`, `UV_OFFLINE=1`, UTF-8 and an external proof-only Python guard. Before the gate, harmless `--help` / `--version` probes through the same Makefile proved interception of the audit and pip-audit entry points (both exited 125 before their work, Make exit 2). The guard also refuses external Python sockets; it is not a claim about arbitrary non-Python subprocess isolation.

Every step verdict (quiet successes are proven by Make advancing to the next recipe):

| Step | Verdict | Evidence |
| --- | --- | --- |
| 1. Ruff lint | PASS | `ruff check . --output-format=github`: quiet exit 0; Make advanced. |
| 2. Ruff format | PASS | `1896 files already formatted` |
| 3. Mypy | PASS | `Success: no issues found in 1336 source files` |
| 4. Import-linter | PASS | `Contracts: 5 kept, 0 broken.` |
| 5. Module size | PASS | Exit 0; new test warning is 194 lines, below 200. |
| 6. Module header | PASS | `check_module_header.py`: quiet exit 0; Make advanced. |
| 7. Law coverage | PASS | `check_law_coverage.py`: quiet exit 0; Make advanced. |
| 8. PARAM/settings sync | PASS | `check_param_law_sync.py`: exit 0, existing envelope warnings. |
| 9. Sprint status | PASS | `docs_seen=307 SPEC=11 BUILT=0 MERGED=296 UNMAPPED=0 MISSING=0` at proof baseline. |
| 10. Tracker size | PASS | Exit 0; all trackers within hard limits; design-log warning only. |
| 11. Markdown links | PASS | `check_markdown_links.py`: quiet exit 0; Make advanced. |
| 12. Version scheme | PASS | `check_version_scheme.py`: quiet exit 0; Make advanced. |
| 13. Pytest | PASS | 5,561 passed, 8 skipped, 2,470 warnings; 100.00% coverage; exit 0. |
| 14. Dependency audit | not done | Guard exit 125 before audit work; Make exit 2. No vulnerability verdict. |
| 15. Detect-secrets | not done in make ci; PASS separately | Not reached after audit. Separate `uv run --no-sync pre-commit run detect-secrets --all-files`: exit 0. |
| 16. Untracked secrets | not done in make ci; PASS separately | Not reached after audit. Separate `uv run --no-sync python scripts/check_untracked_secrets.py`: exit 0. |

Actual gate excerpts (not the whole log):

```text
TOTAL                                                           22697      0   4856      0  100.00%
Required test coverage of 100.0% reached. Total coverage: 100.00%
========= 5561 passed, 8 skipped, 2470 warnings in 532.69s (0:08:52) ==========
uv run python scripts/check_dependency_audit.py
not done: dependency audit (Sprint 301 forbids network)
make: *** [Makefile:60: ci] Error 125
```

Separate secrets checks, after the blocked gate:

```text
Detect secrets...........................................................Passed
detect-secrets (untracked): no untracked files to scan
```

**Handback checks:** After filling BUILT, sprint-status, tracker-size and Markdown-link checks each exited 0. Sprint-status printed `docs_seen=307 SPEC=10 BUILT=1 MERGED=296 UNMAPPED=0 MISSING=0`; scope verification found exactly the 13 authorized files, and all eight production blobs still matched.

**Not met / verified failing:** `make ci` verified failing (exit 2); dependency audit **not done** under the no-network instruction. Push, remote CI, `make gate-ran`, merge, deploy, stand-in F1 and live F2 **not done**, reserved for the planner. No `az` command or deploy script was run.

---

## Return notes

- The spec's 150-line estimate for the new test file is corrected by the measured 194 lines after formatting; all three test files remain below the hard 200-line limit.
- Formatting also ran before the mutation baseline commit because its required pre-commit hook checks formatting, and ran again at step 6 (no changes). The first commit attempt reported seven new-test lint issues; corrected, and the retry passed every applicable hook. This did not change Appendix B.
- The supplied `check-fleet` skill says 16 apps plus two jobs but still says 17 deploy targets (18 by that roster). The exact Appendix B blob was retained; this documentation count is a planner follow-up.
- No Appendix B path, diff or blob correction was required. All 20 Appendix C replacements matched exactly once. No law contradiction, existing-test regression or surviving break was found.
- Full CI remains owed because the dependency audit needs network access that this task forbids. This BUILT record does not claim a green full gate, remote proof, deployment or a five-minute live reply.

---

## Closeout of the planner's prototype — measured 2026-12-04

Prototype `../ta-s301-proto`, local branch `proto-s301` (never pushed), from `main` `0dbdaaa0`; tests
alone `4829598b`, final commit `bef35f9d`. Kit OneDrive `wq120b-2026-12-04/s301/`.

- **Red**, the five test files of step 2 on the unchanged script (`4829598b`): **12 failed, 76 passed** (kit
  `red_on_unchanged.txt`): the ten new tests, and the two amended ones that now read
  `Set-JobVocabulary`'s argument.
- **Green**, the same command on `bef35f9d`: **88 passed** (kit `green_on_prototype.txt`).
- **`make ci`** on `bef35f9d` (redirected to kit `proto_make_ci.txt`): **exit 0, all 16 steps; 5,561 passed, 8 skipped, 100.00 %**; dependency audit clean but the one accepted advisory; detect-secrets and the untracked scan passed.
- **Breaks: 20 of 20 red** on `bef35f9d`, the unbroken tree passing first and the tree clean after
  (kit `s301_breaks_on_prototype.txt`).
- **The stand-in run** (kit `standin_s301.ps1`, every `az` call recorded, no network, no secret;
  output `standin_proto.txt`): the create call sends `--cron-expression "2-59/5 * * * *"`, the image
  `ghcr.io/yury-gurevich/trading-agents-dispatcher:s301`, `--replica-timeout 240`,
  `--replica-retry-limit 0`, `--parallelism 1`, `--command python --args scripts/answer_status.py`,
  0.5 vCPU and 1 GiB, and only `postgres-dsn` and the two Telegram secrets; the update sends the same
  bounds after `job secret set`; both then set the vocabulary on `status-cron` and read the job back.
  `vocabulary` reaches 16 apps and both jobs; `postgres-flip` sets the status job's DSN from the
  dispatcher's config; `down` deletes it; `up` deploys it after the dispatcher job; a key set by hand
  on the live status job (`EXTRA_HAND_SET`) is the one env-guard failure.
- **Found on the way, and part of the change:**
  - The env guard reported `would DROP:` with an empty name for every target that does not exist
    yet (pwsh: an absent job's `@()` arrives as `$null`, and `$null | Where-Object` yields one item).
    The first full `up` before `status-cron` existed would have refused. `$_ -and` fixes it (B15).
  - The first draft put the cron in the tunables pack beside `dispatcher.cron`; replay fidelity reads
    that file's name, so it moved to a script constant (B1, B2).
  - A test helper matching `function Up` found `function Upgrade-PostgresSchema` first.
- **Measured live, the planner's:** the cron probe job (above, created and deleted, cost about nil).
- **Dry run** from the committed spec in `../ta-s301`, the planner's test files in place: red **12 failed, 76 passed**; `git apply` exit 0; **0 of 8** blobs differ; green **88 passed**; the tree clean after (kit `dry_run_301.txt`).

---

## Appendix B — the change, measured on the planner's prototype

8 files. Apply the block below with `git apply`; then `git hash-object` on each file must print:

```text
e3162aafb2f7c154eac11ef9305988ff9a5e555c  .claude/skills/check-fleet/SKILL.md
3c784c54a5af68604839e23c98f5c266303c53df  .claude/skills/deploy-fleet/SKILL.md
f99a0681c244c9dddd7c5fe46a55df62134b447e  docs/deployment.md
8997cd18d5a930bffef6d86d5ff8c2865e2aed6f  docs/laws/INDEX.md
00a08032da5c7bdf323cc4a09dd599344342633f  docs/laws/ledger.md
2f87e93422021be3885077632ce49e233e351bd1  infra/deploy-agents.ps1
9c27786ca62325e9628bb7cf204127b2fbcf23ea  orchestration/laws/dispatcher/laws.md
0a4595b4678d024999553e345065bcd7b6d35cc6  orchestration/laws/dispatcher/test-plan.md
```

The block (`git diff` from `main` `0dbdaaa0` to the prototype's `bef35f9d`, these 8 files only; four backticks fence it, because the skills hold code blocks):

````diff
diff --git a/.claude/skills/check-fleet/SKILL.md b/.claude/skills/check-fleet/SKILL.md
index 33580800..e3162aaf 100644
--- a/.claude/skills/check-fleet/SKILL.md
+++ b/.claude/skills/check-fleet/SKILL.md
@@ -16,10 +16,11 @@ healthy-idle from broken.
    ```bash
    az containerapp list -g trading-agents --query "[].{n:name, img:properties.template.containers[0].image}" -o table
    az containerapp job show -n dispatcher-cron -g trading-agents --query "properties.template.containers[0].image" -o tsv
+   az containerapp job show -n status-cron -g trading-agents --query "properties.template.containers[0].image" -o tsv
    gh run list --workflow build-images.yml --limit 5
    ```

-   **Expect 16 apps + the job.** The roster is `master` plus the 15 keys of `$AGENTS` in
+   **Expect 16 apps + two jobs** (`dispatcher-cron`, and `status-cron` since S301). The roster is `master` plus the 15 keys of `$AGENTS` in
    `infra/deploy-agents.ps1` — 17 deploy targets built from 15 images (the deliberator runs
    three apps from one image). A short count is a missing app, not an idle one.

@@ -30,7 +31,9 @@ healthy-idle from broken.
    Treat `unverified` as missing evidence, not as current and not as an outage.

 2. **Job cadence:** `az containerapp job execution list -g trading-agents -n dispatcher-cron -o table`
-   — one `Succeeded` per trading day at 22:30 UTC.
+   — one `Succeeded` per trading day at 22:30 UTC. `status-cron`: one execution every five
+   minutes (`:02`, `:07`, …), each `Succeeded`; a `Failed` one is a status `Fault` in the graph
+   with its word, and the container sensor tells it at the next nightly fire.

 3. **Scale windows:** replicas must be 0 outside the wake window and 1 inside: weekdays, 22:30–23:30 UTC, the master from 22:00 (DL-294 amendment 1). Outside the
    window, `az containerapp replica list` returning empty is **healthy**, not down.
diff --git a/.claude/skills/deploy-fleet/SKILL.md b/.claude/skills/deploy-fleet/SKILL.md
index 86a4f08a..3c784c54 100644
--- a/.claude/skills/deploy-fleet/SKILL.md
+++ b/.claude/skills/deploy-fleet/SKILL.md
@@ -117,7 +117,7 @@ preserve env vars, secrets, and KEDA scale rules — verified then.
    apps you do retag all report `Succeeded`. Reconcile the inventory against the pairs below and
    **add any app that is missing** before running step 4.

-4. **Retag every app + the job** (image-only update):
+4. **Retag every app + both jobs** (image-only update):

    ```bash
    # app name : image suffix — portfolio-manager maps to portfolio_manager,
@@ -132,10 +132,16 @@ preserve env vars, secrets, and KEDA scale rules — verified then.
        --image "ghcr.io/yury-gurevich/trading-agents-${pair##*:}:<tag>" \
        --query properties.provisioningState -o tsv
    done
-   az containerapp job update -n dispatcher-cron -g trading-agents \
-     --image "ghcr.io/yury-gurevich/trading-agents-dispatcher:<tag>"
+   for job in dispatcher-cron status-cron; do
+     az containerapp job update -n "$job" -g trading-agents \
+       --image "ghcr.io/yury-gurevich/trading-agents-dispatcher:<tag>" \
+       --query properties.provisioningState -o tsv
+   done
    ```

+   Both jobs run the dispatcher's image; `status-cron` answers the operator's `/status`
+   (DL-337). An image-only update keeps its command, cron and timeout.
+
    Every update must return `Succeeded`.

 5. **Verify** — every app on the new tag, config intact. The tag count must equal the
@@ -146,6 +152,7 @@ preserve env vars, secrets, and KEDA scale rules — verified then.
    az containerapp list -g trading-agents --query "[].properties.provisioningState" -o tsv | sort | uniq -c
    az containerapp list -g trading-agents --query "[].{name:name,min:properties.template.scale.minReplicas,rules:length(properties.template.scale.rules)}" -o tsv
    az containerapp job show -n dispatcher-cron -g trading-agents --query "{image:properties.template.containers[0].image,cron:properties.configuration.scheduleTriggerConfig.cronExpression}" -o tsv
+   az containerapp job show -n status-cron -g trading-agents --query "{image:properties.template.containers[0].image,cron:properties.configuration.scheduleTriggerConfig.cronExpression,args:properties.template.containers[0].args}" -o tsv
    ```

    Check the KEDA rules across **all** apps, not one sampled app — an image-only update is
diff --git a/docs/deployment.md b/docs/deployment.md
index f750790d..f99a0681 100644
--- a/docs/deployment.md
+++ b/docs/deployment.md
@@ -231,6 +231,7 @@ Default schedule:
 | Component | Schedule |
 | --- | --- |
 | `dispatcher-cron` job | `*/10 22-23 * * 1-5` UTC: every ten minutes, weekdays; it places a run only from the 22:30 fire to the 23:10 fire, and only once ([DL-183](design-log-archive/INDEX.md), [DL-309](design-log.md)) |
+| `status-cron` job | `2-59/5 * * * *` UTC: every five minutes, all day, off the dispatcher's ten-minute ticks; answers the operator's `/status` on the dispatcher's image (`python scripts/answer_status.py`), at most 240 s a fire (the operator, 2026-12-04, [DL-337](design-log.md)); created alone by `deploy-agents.ps1 status-job -Tag <tag>` |
 | `master` app cron scale window | starts `0 22 * * 1-5` UTC on the live app (operator, 2026-10-12, [DL-294](design-log.md) amendment 1): one readiness check before the 22:30 run; the script's default since [S274](sprints/sprint-274-a-full-up-keeps-the-masters-live-start.md) |
 | 15 agent app cron scale window | starts `30 22 * * 1-5` UTC |
 | all app scale windows | end `30 23 * * 1-5` UTC (operator, 2026-10-11, [DL-294](design-log.md): weekdays only, one hour; it was every day until 00:30) |
diff --git a/docs/laws/INDEX.md b/docs/laws/INDEX.md
index 2a367d21..8997cd18 100644
--- a/docs/laws/INDEX.md
+++ b/docs/laws/INDEX.md
@@ -52,7 +52,7 @@ Each agent's law files live at `agents/<name>/laws/`:
 | curator | ✅ LOCKED v1.1 (S205) | 23 / 47 | S205 rewrites and proves `CUR-TYP-01`; counters are clauses proven / clauses declared |
 | researcher | ✅ LOCKED v1.2 (DL-203) | 20 / 43 | DL-203 reconciles `PARAM` only; S205 rewrites and proves `RES-TYP-01`; counters are clauses proven / clauses declared |
 | master | ✅ LOCKED v1.12 (S277, DL-289) | 33 / 58 | S277 (DL-289 amendment 4) re-proves every-candidate probing, later proven fallback/key handover, refusal and unanswered pass-over, and recorded llm_fallbacks; no clause added. S276 (DL-289 amendment 1) adds and proves MST-OUT-05, MST-NEV-08 and MST-FAIL-08; amended MST-OUT-04, MST-NEV-07 and MST-OBS-04 re-proven for ordered candidate choice, key containment and recorded passed-over outcomes. Before that S272 (DL-297) adds and proves MST-TRG-03, MST-ORD-04 and MST-OBS-05 and proves amended MST-OUT-03; DRIFT-113 corrected, recovery at boot not built; before that S262 (DL-282) amends and re-proves `MST-OUT-04` for selected-vendor readiness and adds and proves `MST-NEV-07` for validated probe/key selection; DRIFT-105 corrected; before that S251 adds and proves `MST-FAIL-07` (the start-up refusal of an unhonourable remediation mode; remediation outside the constitution until DL-36 C/D; DRIFT-059); S244 amends and proves `MST-TRG-01`/`MST-ORD-02`, re-proves `MST-STA-02`/`MST-IDM-01`, and adds and proves `MST-IDM-03` (boot-id replay), `MST-ORD-03` (concurrent EHLO) and `MST-FAIL-06` (loud budget exhaustion), DRIFT-091; S232 adds and proves `MST-DEP-05` (substrate-only imports) and corrects `MST-NEV-01`/`MST-SEC-03`/`MST-DEP-03` to name the pack data actually consulted; DL-203 reconciles `PARAM` only; S217 adds and proves `MST-OUT-04` whole-fleet readiness and `MST-FAIL-05` classification; S205 rewrites and proves `MST-TYP-01`; S188 adds and proves credential-test handover guards; RSA/Key Vault clauses deferred S74; S204 gives every clause a row and makes rowless clauses a hard gate |
-| dispatcher | ✅ LOCKED v1.12 (S300, DL-336) | 59 / 62 | S300 (DL-336) adds and proves the status reader's eight clauses (DSP-IDN-06, DSP-IN-06, DSP-TRG-06, DSP-OUT-11, DSP-NEV-05, DSP-IDM-05, DSP-FAIL-06, DSP-OBS-06: the operator's `/status` answered once, to the operator's chat only, with the newest scheduled run's brief) and amends the purpose line, DSP-IDN-03, DSP-SEC-02, DSP-DEP-01 and CAP. S298 (DL-334) adds and proves DSP-OBS-05 (every fire leaves one `DispatchFire` record of what it did, after its dispatch and before the sensor) and DSP-FAIL-05 (a record that cannot be written is one Fault and one line, never a change to the fire), and amends the purpose line, DSP-IDN-03's scope and CAP. S297 (DL-333) amends and re-proves DSP-FAIL-01 (a refused send's fault names Telegram's own reason as one word, and no later step replaces the first failure's word) and DSP-OUT-05 (the held-run notice promises no answer cadence); no clause added; count unchanged. S296 (DL-332) adds and proves DSP-TRG-05 (a held fire stays on the operator's bot until 30 s before the next tick and acts on a press at once) and DSP-PERF-02 (a press acknowledged within seconds), and amends DSP-STA-02, DSP-OBS-04 and CAP (`wait_answer`). S287 (DL-311) adds and proves DSP-OUT-10 (the brief's book lines: the held names past their declared target and the forecast's odds, from the active Positions and the session's held claims read by key), amends DSP-DEP-01 and CAP for the Position and BarrierForecast reads, and moves DSP-OUT-09 back under Outputs. S285 (DL-309) adds and proves DSP-NEV-04 (a placed run is never held again) and DSP-OBS-04 (each fire's line says what it did), amends DSP-TRG-01 and DSP-PERF-01 (the last placing fire is the 23:10 tick) and DSP-IDM-02, and proves DSP-TYP-01 with the fourth action, `already-placed`. S278 (DL-301 amendment 7) amends and re-proves DSP-IN-05 for named platform failures, unknown warnings except the five measured deploy/wake by-products, and the platform's own safe why; A31-A37 also re-prove DSP-IDM-04 and DSP-OUT-07. No clause added; count unchanged. S277 (DL-289 amendment 4) re-proves DSP-OUT-09 with activation parts before the runs switch lines; no clause added. S276 (DL-289 amendment 1) adds and proves DSP-OUT-09 for the brief LLM line; DSP-DEP-01 and CAP include recent AgentInstance reads, dependency envelope still gray. Before that S275 (DL-301 amendments 1 and 2) adds and proves the ten sensor clauses; A1–A30 pass and all 35 specified breaks turn a builder test red, then restore. S251 names the daily brief in the purpose line and `DSP-IDN-03` (DRIFT-077); Component book under `orchestration/laws/dispatcher/`; scheduled placement, the human-hold loop and the daily brief (S234, DL-230/DL-231); `orchestration.dispatcher.Dispatcher` named out of scope by DL-221; closes DRIFT-068 and DRIFT-069 |
+| dispatcher | ✅ LOCKED v1.13 (S301, DL-337) | 62 / 65 | S301 (DL-337) adds and proves DSP-TRG-07 (status fires are the job `status-cron`, every five minutes all day, at most 240 s), DSP-SEC-04 (the job holds the graph and the bot only) and DSP-DEP-02 (every deploy path keeps it). S300 (DL-336) adds and proves the status reader's eight clauses (DSP-IDN-06, DSP-IN-06, DSP-TRG-06, DSP-OUT-11, DSP-NEV-05, DSP-IDM-05, DSP-FAIL-06, DSP-OBS-06: the operator's `/status` answered once, to the operator's chat only, with the newest scheduled run's brief) and amends the purpose line, DSP-IDN-03, DSP-SEC-02, DSP-DEP-01 and CAP. S298 (DL-334) adds and proves DSP-OBS-05 (every fire leaves one `DispatchFire` record of what it did, after its dispatch and before the sensor) and DSP-FAIL-05 (a record that cannot be written is one Fault and one line, never a change to the fire), and amends the purpose line, DSP-IDN-03's scope and CAP. S297 (DL-333) amends and re-proves DSP-FAIL-01 (a refused send's fault names Telegram's own reason as one word, and no later step replaces the first failure's word) and DSP-OUT-05 (the held-run notice promises no answer cadence); no clause added; count unchanged. S296 (DL-332) adds and proves DSP-TRG-05 (a held fire stays on the operator's bot until 30 s before the next tick and acts on a press at once) and DSP-PERF-02 (a press acknowledged within seconds), and amends DSP-STA-02, DSP-OBS-04 and CAP (`wait_answer`). S287 (DL-311) adds and proves DSP-OUT-10 (the brief's book lines: the held names past their declared target and the forecast's odds, from the active Positions and the session's held claims read by key), amends DSP-DEP-01 and CAP for the Position and BarrierForecast reads, and moves DSP-OUT-09 back under Outputs. S285 (DL-309) adds and proves DSP-NEV-04 (a placed run is never held again) and DSP-OBS-04 (each fire's line says what it did), amends DSP-TRG-01 and DSP-PERF-01 (the last placing fire is the 23:10 tick) and DSP-IDM-02, and proves DSP-TYP-01 with the fourth action, `already-placed`. S278 (DL-301 amendment 7) amends and re-proves DSP-IN-05 for named platform failures, unknown warnings except the five measured deploy/wake by-products, and the platform's own safe why; A31-A37 also re-prove DSP-IDM-04 and DSP-OUT-07. No clause added; count unchanged. S277 (DL-289 amendment 4) re-proves DSP-OUT-09 with activation parts before the runs switch lines; no clause added. S276 (DL-289 amendment 1) adds and proves DSP-OUT-09 for the brief LLM line; DSP-DEP-01 and CAP include recent AgentInstance reads, dependency envelope still gray. Before that S275 (DL-301 amendments 1 and 2) adds and proves the ten sensor clauses; A1–A30 pass and all 35 specified breaks turn a builder test red, then restore. S251 names the daily brief in the purpose line and `DSP-IDN-03` (DRIFT-077); Component book under `orchestration/laws/dispatcher/`; scheduled placement, the human-hold loop and the daily brief (S234, DL-230/DL-231); `orchestration.dispatcher.Dispatcher` named out of scope by DL-221; closes DRIFT-068 and DRIFT-069 |
 | surfaces | ✅ LOCKED v1.10 (S298, S287, S274, S270, S267, S263, S262, S251, S236, S229, S228) | 33 / 40 | S298 (DL-334) adds and proves `SRF-OUT-10` (the fleet panel's cron stage reads the run's dispatcher fires: how many, the one that placed it in the operator's time, how many failed); before that S287 (DL-311) adds and proves `SRF-OUT-09` (the selected run's book panel: the brief's book lines and a row per held name, the likeliest to reach its stop first leading) and aligns the test-plan's status line; before that S274 (DL-300) reconciles `PARAM` only: `master_window_start_utc` is 22:00, the master's live wake (DL-294 amendment 1); no clause changes; before that S270 (DL-295) reconciles `PARAM` only: `window_end_utc` is 23:30 and the new `window_days_utc` is 1-5, the operator's wake window (DL-294); no clause changes; before that S267 (DL-288) adds and proves `SRF-DEP-04`: complete-tag evidence from every attempt of a successful image-build run, latest first and earlier attempts newest first, with main-history and unreadable-evidence guards; DRIFT-111 corrected; before that S263 (DL-284) amends and re-proves `SRF-DEP-03` for model-family disconnection and its start-up reason; before that S262 (DL-282) adds and proves `SRF-DEP-03`: dashboard chat binds only through its selected provider and disconnects for absent keys, unknown providers and either vendor configuration error; DRIFT-105 corrected; before that S251 narrows `SRF-OUT-03` (quick asks write no audit fact; DRIFT-078); Component book under `surfaces/laws/`; dashboard, CLI, MCP, chat and operator-intent write boundaries; S236 adds and proves `SRF-OUT-08` (the unattended scorecard) and the `scorecard` tool, and files DRIFT-078; selected-run scoping cites corrected DRIFT-022 |

 See [ledger.md](ledger.md) for the canonical version of this table.
diff --git a/docs/laws/ledger.md b/docs/laws/ledger.md
index 0502fe28..00a08032 100644
--- a/docs/laws/ledger.md
+++ b/docs/laws/ledger.md
@@ -49,7 +49,7 @@ and torn down to zero. Historical Neo4j rows remain valid evidence for the pre-S
 | operator | ✅ v1.10 (LOCKED) | 20 / 51 | 🟨 partial — **20 of 51 clauses proven** after S269 (DL-292) rewords and re-proves `OPR-FAIL-02`: only text, a number or a boolean is a value; `null`, lists and objects are omitted from required and optional parameters, so missing required values are refused with the existing sentence and audit, while scalar text and blank-text behavior are unchanged; DRIFT-112 corrected; no clause added; before that S268 (DL-290) rewords and re-proves `OPR-FAIL-02`: an intent of no known family, or lacking a parameter its family requires under any accepted name, is refused before its audit, which reads `refused`, and no `Intent` is written; the prompt states each family's parameter names; DRIFT-109 corrected; no clause added; before that S265 (DL-286) rewords and re-proves `OPR-FAIL-01`: failed requests are audited on both capabilities, one operator fault and one plain reason, no grammar or error text in graph; malformed JSON is a fault-free refusal; DRIFT-107/108 corrected; no clause added; before that S264 (DL-285) re-proves `OPR-STA-03` for vendor stop reasons and billed counts on both reply paths and adds/proves `OPR-FAIL-04` for audited, fault-free cut-offs with one sentence and explicit grammar preserved; DRIFT-106 corrected; before that S263 (DL-284) amends and re-proves `OPR-DEP-01` for provider effort resolution and pre-call model-family refusal; PARAM effort and CAP reconciled; before that S262 (DL-282) amends and re-proves `OPR-DEP-01` for the selected vendor, model resolution and no fallback; PARAM reconciled; before that S256 (DL-272) rewrites and proves `OPR-IDM-02`: duplicate commands share audit/intent while every model call has its own row; DRIFT-104 corrected; S222 proves `OPR-SEC-01` key containment and `OPR-DEP-01` Anthropic-only dependency; S205 rewrites and proves `OPR-TYP-01`; 31 have a gray row |
 | supervisor | ✅ v1.3 (LOCKED) | 23 / 48 | 🟨 partial — **23 of 48 clauses proven** after S251 (DL-260) declares the divergence-family exception in `SUP-IDN-02` (DRIFT-094) and proves `SUP-OBS-02` on its real sources (live `Fault` incidents, unresolved critical Flags; DRIFT-076); v1.2 (DL-225) was never reflected here and is now; after S205 rewrites and proves `SUP-TYP-01`; S179 proves append-only `FaultResolution` retirement (`SUP-OBS-03`); 26 have a gray row |
 | master | ✅ v1.12 (LOCKED) | 33 / 58 | S277 (DL-289 amendment 4) re-proves every-candidate probing, later proven fallback/key handover, refusal and unanswered pass-over, and recorded llm_fallbacks; no clause added. S276 (DL-289 amendment 1) adds and proves MST-OUT-05, MST-NEV-08 and MST-FAIL-08; amended MST-OUT-04, MST-NEV-07 and MST-OBS-04 re-proven for ordered candidate choice, key containment and recorded passed-over outcomes. 🟨 partial — **33 of 58 clauses proven** after S272 (DL-297) adds and proves MST-TRG-03, MST-ORD-04 and MST-OBS-05 and proves amended MST-OUT-03; DRIFT-113 corrected, recovery at boot not built; before that S262 (DL-282) amends and re-proves `MST-OUT-04` for selected-vendor readiness and adds and proves `MST-NEV-07` for validated probe/key selection; DRIFT-105 corrected; before that S251 (DL-260) adds and proves `MST-FAIL-07`: master refuses to start in a remediation mode it cannot honour; attempting remediation is stated outside the constitution until DL-36 Pieces C/D (DRIFT-059); after S244 amends and proves `MST-TRG-01` (`POST /ehlo`, the agent's bounded resend with one boot id) and `MST-ORD-02` (master may be asleep or busy), re-proves `MST-STA-02`/`MST-IDM-01` on their amended text, and adds and proves `MST-IDM-03` (a repeated boot id replays), `MST-ORD-03` (concurrent EHLO service) and `MST-FAIL-06` (a spent budget exits loud); S232 adds and proves `MST-DEP-05` (substrate-only imports) and corrects `MST-NEV-01`/`MST-SEC-03`/`MST-DEP-03` to name the pack data actually consulted; S217 adds and proves `MST-OUT-04` whole-fleet readiness and `MST-FAIL-05` classification; S205 rewrites and proves `MST-TYP-01`; S188 adds and proves credential-test handover guards; S204 gives every clause a row and promotes missing rows to a hard gate · RSA signing + Key Vault + integration clauses deferred (S73/S74) |
-| dispatcher | ✅ v1.12 (LOCKED) | 59 / 62 | S300 (DL-336) adds and proves the status reader's eight clauses, DSP-IDN-06, DSP-IN-06, DSP-TRG-06, DSP-OUT-11, DSP-NEV-05, DSP-IDM-05, DSP-FAIL-06 and DSP-OBS-06 (the operator's `/status` answered once, to the operator's chat only, with the newest scheduled run's brief as it reads now), and amends the purpose line, DSP-IDN-03, DSP-SEC-02, DSP-DEP-01 and CAP. S298 (DL-334) adds and proves DSP-OBS-05 (every fire leaves one `DispatchFire` record of what it did, after its dispatch and before the sensor) and DSP-FAIL-05 (a record that cannot be written is one Fault and one line, never a change to the fire), and amends the purpose line, DSP-IDN-03's scope and CAP. S297 (DL-333) amends and re-proves DSP-FAIL-01 (a refused send's fault names Telegram's own reason as one word, and no later step replaces the first failure's word) and DSP-OUT-05 (the held-run notice promises no answer cadence); no clause added; count unchanged. S296 (DL-332) adds and proves DSP-TRG-05 (a held fire stays on the operator's bot until 30 s before the next tick and acts on a press at once) and DSP-PERF-02 (a press acknowledged within seconds), and amends DSP-STA-02, DSP-OBS-04 and CAP (`wait_answer`). S287 (DL-311) adds and proves DSP-OUT-10 (the brief's book lines: the held names past their declared target and the forecast's odds, from the active Positions and the session's held claims read by key), amends DSP-DEP-01 and CAP for the Position and BarrierForecast reads, and moves DSP-OUT-09 back under Outputs. S285 (DL-309) adds and proves DSP-NEV-04 (a placed run is never held again) and DSP-OBS-04 (each fire's line says what it did), amends DSP-TRG-01 and DSP-PERF-01 (the last placing fire is the 23:10 tick) and DSP-IDM-02, and proves DSP-TYP-01 with the fourth action, `already-placed`. S278 (DL-301 amendment 7) amends and re-proves DSP-IN-05 for named platform failures, unknown warnings except the five measured deploy/wake by-products, and the platform's own safe why; A31-A37 also re-prove DSP-IDM-04 and DSP-OUT-07. No clause added; count unchanged. S277 (DL-289 amendment 4) re-proves DSP-OUT-09 with activation parts before the runs switch lines; no clause added. S276 (DL-289 amendment 1) adds and proves DSP-OUT-09 for the brief LLM line; DSP-DEP-01 and CAP include recent AgentInstance reads, dependency envelope still gray. S275 (DL-301 amendments 1 and 2) adds and proves the ten sensor clauses; A1–A30 pass and all 35 specified breaks turn a builder test red, then restore. 🟨 partial — **51 of 54 clauses proven**; S251 names the daily brief in the purpose line and `DSP-IDN-03`'s scope (DRIFT-077), count unchanged; after S234 adds and proves the daily brief (`DSP-IDN-04`, `DSP-TRG-03`, `DSP-OUT-06`, `DSP-IDM-03`, `DSP-SEC-02`, `DSP-FAIL-03`) and proves `DSP-SEC-01` across every port operation; `DSP-DEP-01` amended and still gray (partial: `CAP` conformance). S229 covered scheduled run placement, readiness holds, degraded placement, human answers and notices; names `orchestration.dispatcher.Dispatcher` out of scope by DL-221; closes DRIFT-068 and DRIFT-069. |
+| dispatcher | ✅ v1.13 (LOCKED) | 62 / 65 | S301 (DL-337) adds and proves DSP-TRG-07 (status fires are the job `status-cron`, every five minutes all day, at most 240 s), DSP-SEC-04 (the job holds the graph and the bot only) and DSP-DEP-02 (every deploy path keeps it). S300 (DL-336) adds and proves the status reader's eight clauses, DSP-IDN-06, DSP-IN-06, DSP-TRG-06, DSP-OUT-11, DSP-NEV-05, DSP-IDM-05, DSP-FAIL-06 and DSP-OBS-06 (the operator's `/status` answered once, to the operator's chat only, with the newest scheduled run's brief as it reads now), and amends the purpose line, DSP-IDN-03, DSP-SEC-02, DSP-DEP-01 and CAP. S298 (DL-334) adds and proves DSP-OBS-05 (every fire leaves one `DispatchFire` record of what it did, after its dispatch and before the sensor) and DSP-FAIL-05 (a record that cannot be written is one Fault and one line, never a change to the fire), and amends the purpose line, DSP-IDN-03's scope and CAP. S297 (DL-333) amends and re-proves DSP-FAIL-01 (a refused send's fault names Telegram's own reason as one word, and no later step replaces the first failure's word) and DSP-OUT-05 (the held-run notice promises no answer cadence); no clause added; count unchanged. S296 (DL-332) adds and proves DSP-TRG-05 (a held fire stays on the operator's bot until 30 s before the next tick and acts on a press at once) and DSP-PERF-02 (a press acknowledged within seconds), and amends DSP-STA-02, DSP-OBS-04 and CAP (`wait_answer`). S287 (DL-311) adds and proves DSP-OUT-10 (the brief's book lines: the held names past their declared target and the forecast's odds, from the active Positions and the session's held claims read by key), amends DSP-DEP-01 and CAP for the Position and BarrierForecast reads, and moves DSP-OUT-09 back under Outputs. S285 (DL-309) adds and proves DSP-NEV-04 (a placed run is never held again) and DSP-OBS-04 (each fire's line says what it did), amends DSP-TRG-01 and DSP-PERF-01 (the last placing fire is the 23:10 tick) and DSP-IDM-02, and proves DSP-TYP-01 with the fourth action, `already-placed`. S278 (DL-301 amendment 7) amends and re-proves DSP-IN-05 for named platform failures, unknown warnings except the five measured deploy/wake by-products, and the platform's own safe why; A31-A37 also re-prove DSP-IDM-04 and DSP-OUT-07. No clause added; count unchanged. S277 (DL-289 amendment 4) re-proves DSP-OUT-09 with activation parts before the runs switch lines; no clause added. S276 (DL-289 amendment 1) adds and proves DSP-OUT-09 for the brief LLM line; DSP-DEP-01 and CAP include recent AgentInstance reads, dependency envelope still gray. S275 (DL-301 amendments 1 and 2) adds and proves the ten sensor clauses; A1–A30 pass and all 35 specified breaks turn a builder test red, then restore. 🟨 partial — **51 of 54 clauses proven**; S251 names the daily brief in the purpose line and `DSP-IDN-03`'s scope (DRIFT-077), count unchanged; after S234 adds and proves the daily brief (`DSP-IDN-04`, `DSP-TRG-03`, `DSP-OUT-06`, `DSP-IDM-03`, `DSP-SEC-02`, `DSP-FAIL-03`) and proves `DSP-SEC-01` across every port operation; `DSP-DEP-01` amended and still gray (partial: `CAP` conformance). S229 covered scheduled run placement, readiness holds, degraded placement, human answers and notices; names `orchestration.dispatcher.Dispatcher` out of scope by DL-221; closes DRIFT-068 and DRIFT-069. |
 | surfaces | ✅ v1.10 (LOCKED) | 33 / 40 | 🟨 partial — **33 of 40 clauses proven**; S298 (DL-334) adds and proves `SRF-OUT-10` (the fleet panel's cron stage reads the run's dispatcher fires: how many, the one that placed it in the operator's time, how many failed); before that S287 (DL-311) adds and proves `SRF-OUT-09` (the selected run's book panel: the brief's book lines and a row per held name, the likeliest to reach its stop first leading) and aligns the test-plan's status line; before that S274 (DL-300) reconciles `PARAM` only: `master_window_start_utc` is 22:00, the master's live wake (DL-294 amendment 1); no clause changes; before that S270 (DL-295) reconciles `PARAM` only: `window_end_utc` is 23:30 and the new `window_days_utc` is 1-5, the operator's wake window (DL-294); no clause changes; before that S267 (DL-288) adds and proves `SRF-DEP-04`: complete-tag evidence from every attempt of a successful image-build run, latest first and earlier attempts newest first, with main-history and unreadable-evidence guards; DRIFT-111 corrected; before that S263 (DL-284) amends and re-proves `SRF-DEP-03` for model-family disconnection and its start-up reason; before that S262 (DL-282) adds and proves `SRF-DEP-03`: dashboard chat binds only through its selected provider and disconnects for absent keys, unknown providers and either vendor configuration error; DRIFT-105 corrected; before that S251 narrows `SRF-OUT-03` to model-composed answers and names the quick asks as graph reads that write no audit fact (DRIFT-078), count unchanged; after S236 adds and proves `SRF-OUT-08` (the unattended vital and the `scorecard` answer: G1, G3 and two clocks from the acceptance gate's verdict and the records human actions leave) and lists `scorecard` in `SRF-TRG-02`; DRIFT-078 is filed for `SRF-OUT-03`'s silence on the quick asks. S228 added and proved `SRF-OUT-07` (28 of 35); S229 authored the book (27 of 34). Covers dashboard, CLI, MCP, chat and operator-intent write boundaries; selected-run scoping cites DRIFT-022 as already corrected. |

 *2026-09-23 — [DL-203](../design-log.md) (work-queue item 33) amended nine of these laws in
diff --git a/infra/deploy-agents.ps1 b/infra/deploy-agents.ps1
index 43a6b497..2f87e934 100644
--- a/infra/deploy-agents.ps1
+++ b/infra/deploy-agents.ps1
@@ -2,7 +2,8 @@
 #
 #   pwsh infra/deploy-agents.ps1 preflight   # just the readiness checks
 #   pwsh infra/deploy-agents.ps1 up -Tag s103 # preflight → schema → master → 15 agents + cron job
-#   pwsh infra/deploy-agents.ps1 down         # delete apps + dispatcher job
+#   pwsh infra/deploy-agents.ps1 down         # delete apps + both jobs
+#   pwsh infra/deploy-agents.ps1 status-job -Tag s301 # the /status job alone (DL-337)
 #   pwsh infra/deploy-agents.ps1 sensor       # the job's identity + workspace read (DL-301)
 #
 # Operator tunables and the dispatcher cron come from the pack
@@ -15,7 +16,7 @@
 # POSTGRES_DSN is the schema/admin DSN; fleet roles use per-target DSNs.

 param(
-  [ValidateSet('preflight', 'up', 'postgres-flip', 'servicebus-flip', 'sensor', 'llm-candidates', 'vocabulary', 'down')]
+  [ValidateSet('preflight', 'up', 'postgres-flip', 'servicebus-flip', 'sensor', 'llm-candidates', 'vocabulary', 'status-job', 'down')]
   [string]$Action = 'preflight',
   [string]$Tag = 'latest',
   # DL-294 amendment 1: one readiness check, at the wake, before the 22:30 UTC dispatch.
@@ -41,6 +42,13 @@ $ENV_NAME = "trading-agents-env"
 $REGISTRY = "ghcr.io"
 $OWNER = "yury-gurevich"
 $DISPATCHER_JOB = "dispatcher-cron"
+# DL-337: the operator's /status, answered on the dispatcher's image. A fire ends
+# well before the next tick, so two never read the bot at once.
+# Every five minutes, all day, two off the dispatcher's ticks (the operator). Not in the
+# tunables pack: a pack edit marks every replayed session before it unclean (DL-337).
+$STATUS_JOB = "status-cron"
+$STATUS_CRON = "2-59/5 * * * *"
+$STATUS_TIMEOUT_SECONDS = 240
 $POSTGRES_APP_SECRET = "postgres-dsn" # pragma: allowlist secret
 $SERVICEBUS_APP_SECRET = "servicebus-connection-string" # pragma: allowlist secret
 $SERVICEBUS_BUNDLE_SECRET = "servicebus-connection-strings" # pragma: allowlist secret
@@ -501,7 +509,8 @@ function Assert-EnvPreserved($name, [string[]]$liveNames, [string[]]$plannedName
   # GRAPH_VOCABULARY_B64 is set by its own narrow call after create (DL-85), so
   # it is planned even though it never appears in the create line.
   $planned = @($plannedNames) + @("GRAPH_VOCABULARY_B64")
-  $dropped = @($liveNames | Where-Object { $planned -notcontains $_ -and $DropEnv -notcontains $_ })
+  # A target not yet created reads as no names; piped, that $null is one item (DL-337).
+  $dropped = @($liveNames | Where-Object { $_ -and $planned -notcontains $_ -and $DropEnv -notcontains $_ })
   $label = "$name env preserved"
   if ($dropped.Count -gt 0) {
     $label = "$name would DROP: $($dropped -join ', ') — add to the tunables pack, or pass -DropEnv"
@@ -523,6 +532,8 @@ function Assert-FleetEnvPreserved {
   $dispatcherPlanned = @("POSTGRES_DSN", "TELEGRAM_BOT_TOKEN", "TELEGRAM_CHAT_ID", $SENSOR_ENV) +
   @((Get-ServiceBusConfig "dispatcher").envVars | ForEach-Object { ($_ -split "=", 2)[0] })
   $ok = (Assert-EnvPreserved $DISPATCHER_JOB (Get-LiveJobEnvNames $DISPATCHER_JOB) $dispatcherPlanned) -and $ok
+  $statusPlanned = @("POSTGRES_DSN", "TELEGRAM_BOT_TOKEN", "TELEGRAM_CHAT_ID")
+  $ok = (Assert-EnvPreserved $STATUS_JOB (Get-LiveJobEnvNames $STATUS_JOB) $statusPlanned) -and $ok
   Bot
   return $ok
 }
@@ -559,7 +570,7 @@ function Deploy-DispatcherJob($ghcr, $graph, $serviceBus) {
       --replica-timeout 1800 --replica-retry-limit 0 --parallelism 1 `
       --replica-completion-count 1 --set-env-vars $envv `
       --query properties.provisioningState -o tsv 2>$null
-    $vocabOk = ($state -eq "Succeeded") -and (Set-JobVocabulary)
+    $vocabOk = ($state -eq "Succeeded") -and (Set-JobVocabulary $DISPATCHER_JOB)
     Check ($secretOk -and $state -eq "Succeeded" -and $vocabOk) "$DISPATCHER_JOB updated ($cron UTC)"
   }
   else {
@@ -571,12 +582,62 @@ function Deploy-DispatcherJob($ghcr, $graph, $serviceBus) {
       --replica-retry-limit 0 --parallelism 1 --replica-completion-count 1 `
       --cpu 0.5 --memory 1.0Gi --secrets $secrets --env-vars $envv `
       --query properties.provisioningState -o tsv 2>$null
-    $vocabOk = ($state -eq "Succeeded") -and (Set-JobVocabulary)
+    $vocabOk = ($state -eq "Succeeded") -and (Set-JobVocabulary $DISPATCHER_JOB)
     Check ($state -eq "Succeeded" -and $vocabOk) "$DISPATCHER_JOB created ($cron UTC)"
   }
   Bot
 }

+function Deploy-StatusJob($ghcr, $graph) {
+  # DL-337: one status fire every five minutes, all day. The graph and the bot only:
+  # no Service Bus, no sensor identity. Command and timeout are set on create and on
+  # every update, so a job left on the dispatcher's command is put right.
+  Top "DEPLOY STATUS JOB"
+  $cron = $STATUS_CRON
+  $telegram = Get-TelegramConfig
+  $envv = @($graph.envVars) + @($telegram.envVars)
+  $secrets = @($graph.secrets) + @($telegram.secrets)
+  $image = "$REGISTRY/$OWNER/trading-agents-dispatcher:$Tag"
+  $run = @(
+    "--cron-expression", $cron, "--image", $image,
+    "--replica-timeout", "$STATUS_TIMEOUT_SECONDS", "--replica-retry-limit", "0",
+    "--parallelism", "1", "--replica-completion-count", "1",
+    "--command", "python", "--args", "scripts/answer_status.py",
+    "--query", "properties.provisioningState", "-o", "tsv"
+  )
+  $exists = az containerapp job show --name $STATUS_JOB --resource-group $RG `
+    --subscription $SUB --query name -o tsv 2>$null
+  if ($exists) {
+    $secretOk = $null -ne (Invoke-Az (@(
+          "containerapp", "job", "secret", "set", "--name", $STATUS_JOB,
+          "--resource-group", $RG, "--subscription", $SUB, "--secrets"
+        ) + $secrets + @("--query", "[0].name", "-o", "tsv")))
+    $state = Invoke-Az (@(
+        "containerapp", "job", "update", "--name", $STATUS_JOB, "--resource-group", $RG,
+        "--subscription", $SUB, "--set-env-vars"
+      ) + $envv + $run)
+    $verb = "updated"
+  }
+  else {
+    $secretOk = $true
+    $state = Invoke-Az (@(
+        "containerapp", "job", "create", "--name", $STATUS_JOB, "--resource-group", $RG,
+        "--environment", $ENV_NAME, "--subscription", $SUB, "--trigger-type", "Schedule",
+        "--registry-server", $REGISTRY, "--registry-username", $ghcr.username,
+        "--registry-password", $ghcr.pat, "--cpu", "0.5", "--memory", "1.0Gi",
+        "--secrets"
+      ) + $secrets + @("--env-vars") + $envv + $run)
+    $verb = "created"
+  }
+  # The state comes from the resource, not from the deploying call's stream (row Q).
+  $jobOk = ($null -ne $state) -and ((Get-JobState $STATUS_JOB) -eq "Succeeded")
+  $vocabOk = $jobOk -and (Set-JobVocabulary $STATUS_JOB)
+  $ok = $secretOk -and $jobOk -and $vocabOk
+  Check $ok "$STATUS_JOB $verb ($cron UTC)"
+  Bot
+  return $ok
+}
+
 # ── Preflight ─────────────────────────────────────────────────────────────────
 function Preflight {
   Top "FLEET PREFLIGHT"
@@ -723,15 +784,15 @@ function Set-AppVocabulary($name) {
   return (Get-AppState $name) -eq "Succeeded"
 }

-function Set-JobVocabulary {
+function Set-JobVocabulary([string]$job) {
   $state = Invoke-Az @(
-    "containerapp", "job", "update", "--name", $DISPATCHER_JOB,
+    "containerapp", "job", "update", "--name", $job,
     "--resource-group", $RG, "--subscription", $SUB,
     "--set-env-vars", (Get-VocabularyEnv),
     "--query", "properties.provisioningState", "-o", "tsv"
   )
   if ($null -eq $state) { return $false }
-  return (Get-JobState $DISPATCHER_JOB) -eq "Succeeded"
+  return (Get-JobState $job) -eq "Succeeded"
 }

 function Enable-ContainerSensor {
@@ -763,7 +824,7 @@ function Enable-ContainerSensor {
     --subscription $SUB --set-env-vars "$SENSOR_ENV=$($ws.customerId)" `
     --query properties.provisioningState -o tsv 2>$null
   Check ($state -eq "Succeeded") "$SENSOR_ENV set on $DISPATCHER_JOB"
-  $vocabOk = ($state -eq "Succeeded") -and (Set-JobVocabulary)
+  $vocabOk = ($state -eq "Succeeded") -and (Set-JobVocabulary $DISPATCHER_JOB)
   Check $vocabOk "graph vocabulary on $DISPATCHER_JOB"
   Bot
   return ($held -eq "1") -and $vocabOk
@@ -781,10 +842,12 @@ function Enable-Vocabulary {
     Check $appOk "graph vocabulary on $name"
     $ok = $ok -and $appOk
   }
-  $jobOk = Set-JobVocabulary
+  $jobOk = Set-JobVocabulary $DISPATCHER_JOB
   Check $jobOk "graph vocabulary on $DISPATCHER_JOB"
+  $statusOk = Set-JobVocabulary $STATUS_JOB
+  Check $statusOk "graph vocabulary on $STATUS_JOB"
   Bot
-  return $ok -and $jobOk
+  return $ok -and $jobOk -and $statusOk
 }

 function Enable-LlmCandidates {
@@ -907,6 +970,7 @@ function Up {
   }
   Bot
   Deploy-DispatcherJob $ghcr (Get-GraphConfig "dispatcher") (Get-ServiceBusConfig "dispatcher")
+  Deploy-StatusJob $ghcr (Get-GraphConfig "dispatcher") | Out-Null
   # A full `up` keeps the sensor's identity, role and workspace id (DL-301).
   Enable-ContainerSensor | Out-Null

@@ -916,7 +980,7 @@ function Up {
     Write-Host "The fleet may be partially updated. Re-run after fixing, or roll back to the previous tag." -ForegroundColor Red
     exit 1
   }
-  Write-Host "`nFleet deployed with cron scale windows and dispatcher job. Watch:  pwsh infra/status.ps1 -Watch" -ForegroundColor Green
+  Write-Host "`nFleet deployed with cron scale windows and both jobs. Watch:  pwsh infra/status.ps1 -Watch" -ForegroundColor Green
 }

 function Set-AppPostgresDsn($name) {
@@ -943,6 +1007,19 @@ function Set-DispatcherPostgresDsn {
   return $secretOk -and $state -eq "Succeeded"
 }

+function Set-StatusPostgresDsn {
+  # DL-337: the status job connects as the dispatcher's role, so it flips with it.
+  $graph = Get-GraphConfig "dispatcher"
+  az containerapp job secret set --name $STATUS_JOB --resource-group $RG `
+    --subscription $SUB --secrets $graph.secrets -o none 2>$null | Out-Null
+  $secretOk = $LASTEXITCODE -eq 0
+  $state = az containerapp job update --name $STATUS_JOB --resource-group $RG `
+    --subscription $SUB --set-env-vars $graph.envVars `
+    --query properties.provisioningState -o tsv 2>$null
+  Check ($secretOk -and $state -eq "Succeeded") "$STATUS_JOB POSTGRES_DSN secretref"
+  return $secretOk -and $state -eq "Succeeded"
+}
+
 function Flip-PostgresRoles {
   Top "POSTGRES ROLE FLIP"
   Load-DotEnv
@@ -952,6 +1029,7 @@ function Flip-PostgresRoles {
     $ok = (Set-AppPostgresDsn $name) -and $ok
   }
   $ok = (Set-DispatcherPostgresDsn) -and $ok
+  $ok = (Set-StatusPostgresDsn) -and $ok
   Bot
   if (-not $ok) { throw "Postgres role flip failed" }
 }
@@ -1018,6 +1096,9 @@ function Down {
   az containerapp job delete --name $DISPATCHER_JOB --resource-group $RG `
     --subscription $SUB --yes 2>$null | Out-Null
   Check $true "deleted $DISPATCHER_JOB job"
+  az containerapp job delete --name $STATUS_JOB --resource-group $RG `
+    --subscription $SUB --yes 2>$null | Out-Null
+  Check $true "deleted $STATUS_JOB job"
   $all = @("master") + @($AGENTS.Keys)
   foreach ($name in $all) {
     az containerapp delete --name $name --resource-group $RG --subscription $SUB --yes 2>$null | Out-Null
@@ -1037,5 +1118,11 @@ switch ($Action) {
   'sensor' { if (-not (Enable-ContainerSensor)) { throw "container sensor not enabled" } }
   'llm-candidates' { if (-not (Enable-LlmCandidates)) { throw "LLM candidates not enabled" } }
   'vocabulary' { if (-not (Enable-Vocabulary)) { throw "graph vocabulary not set" } }
+  'status-job' {
+    Load-DotEnv
+    if (-not (Deploy-StatusJob (Load-Json "ghcr.local.json") (Get-GraphConfig "dispatcher"))) {
+      throw "status job not deployed"
+    }
+  }
   'down' { Down }
 }
diff --git a/orchestration/laws/dispatcher/laws.md b/orchestration/laws/dispatcher/laws.md
index e6bbc7cc..9c27786c 100644
--- a/orchestration/laws/dispatcher/laws.md
+++ b/orchestration/laws/dispatcher/laws.md
@@ -1,6 +1,6 @@
 # `Dispatcher` — Laws

-**Prefix:** `DSP` · **status:** LOCKED v1.12 · **Owner:** Yury Gurevich
+**Prefix:** `DSP` · **status:** LOCKED v1.13 · **Owner:** Yury Gurevich

 > Decide whether the scheduled daily graph-pull run is placed, skipped, held, or placed in degraded posture,
 > brief the operator once on each run it placed, tell the operator when a container of the
@@ -106,6 +106,11 @@ green only when a functional test cites its ID (conventions §3). Tests + status
   date is held with no effective answer and the time is 22:00 to 23:59 UTC, the hours a dispatcher
   fire can listen (`DSP-TRG-05`): a second reader of the bot ends one of the two with 409, and a
   status read confirms past a press. Such a fire prints that it skipped.
+- **DSP-TRG-07** — Status fires are the Container Apps job `status-cron` on the dispatcher's image,
+  running `python scripts/answer_status.py` on the cron `2-59/5 * * * *` UTC, the deploy script's
+  `$STATUS_CRON`: every five minutes, all day, two minutes off the dispatcher's ten-minute ticks (the
+  operator, 2026-12-04, DL-337). One replica a fire, no retry, and at most 240 seconds, so a fire has
+  ended before the next one starts and two status fires never read the bot at once.

 ## Outputs (`OUT`)

@@ -286,6 +291,10 @@ green only when a functional test cites its ID (conventions §3). Tests + status
   32 or more token characters and amounts masked, and cut to 160 characters. A printed line, a fault
   and a read record name a failure by its error type and a status word, never a reply body, a query or
   a token. Only a replica name that matches the platform's naming rule is put into a query.
+- **DSP-SEC-04** — The status job holds the dispatcher's graph credential and the operator's bot and
+  nothing else: no Service Bus connection, no managed identity, no workspace id (DL-337). It
+  connects as the dispatcher's Postgres role, so the role flip that moves the dispatcher job's
+  credential moves the status job's in the same step.

 ## Dependencies (`DEP`)

@@ -298,6 +307,12 @@ green only when a functional test cites its ID (conventions §3). Tests + status
   verdict. The sensor depends on the job's managed-identity endpoint and the log
   workspace's query API. The status reader depends on the graph store, the UTC clock and the
   operator's bot through the injected port.
+- **DSP-DEP-02** — Every deploy path that makes or changes the dispatcher job keeps the status job
+  (`infra/deploy-agents.ps1`, DL-337): a full `up` creates or updates it after the dispatcher job,
+  reading its state back from the job; `vocabulary` sets its graph vocabulary and fails if that
+  fails; `postgres-flip` sets its credential; the env guard refuses an `up` that would drop a key set
+  on it by hand, and reads a target that does not exist yet as holding no keys; `down` deletes it.
+  The action `status-job` creates or updates it alone, without a full `up`.

 ## Observability & audit (`OBS`)

@@ -460,3 +475,7 @@ green only when a functional test cites its ID (conventions §3). Tests + status
   `DSP-TRG-06`, `DSP-OUT-11`, `DSP-NEV-05`, `DSP-IDM-05`, `DSP-FAIL-06` and `DSP-OBS-06`; the
   purpose line, `DSP-IDN-03`'s scope sentence, `DSP-SEC-02`, `DSP-DEP-01` and `CAP`
   (`StatusRequest`; `read_updates`, `send_status`) amended. 51 / 54 → 59 / 62.
+- v1.13 — S301 (DL-337, work-queue 120 (b)): the status reader's job. Measured 2026-12-04: Azure
+  accepts the cron `2-59/5 * * * *` (a probe job, read back and deleted); `dispatcher-cron` cost
+  A$0.17 in November for about 250 fires of 0.5 vCPU and 1 GiB. New `DSP-TRG-07`, `DSP-SEC-04` and
+  `DSP-DEP-02`. 59 / 62 → 62 / 65.
diff --git a/orchestration/laws/dispatcher/test-plan.md b/orchestration/laws/dispatcher/test-plan.md
index c052b302..0a4595b4 100644
--- a/orchestration/laws/dispatcher/test-plan.md
+++ b/orchestration/laws/dispatcher/test-plan.md
@@ -1,6 +1,6 @@
 # `Dispatcher` — Law Test-Plan

-**Prefix:** `DSP` · **status:** LOCKED v1.12 · **aligned with:** laws.md LOCKED v1.12
+**Prefix:** `DSP` · **status:** LOCKED v1.13 · **aligned with:** laws.md LOCKED v1.13

 | Clause | Description | Test | Status |
 | --- | --- | --- | --- |
@@ -66,3 +66,6 @@
 | DSP-IDM-05 | Each ask is answered once: a sent reply writes one `StatusRequest` (`status-request:<update id>`) per new ask; a recorded ask is not answered again; the fire confirms only after its reply and help line were sent. | `orchestration/tests/test_status_fire.py::test_an_ask_already_recorded_is_not_answered_again`; `orchestration/tests/test_status_fire.py::test_several_asks_in_one_read_get_one_reply_and_a_record_each`; `orchestration/tests/test_status_fire_failures.py::test_a_reply_not_sent_records_and_confirms_nothing_so_the_next_fire_answers` | 🟩 |
 | DSP-FAIL-06 | A status fire fails only into a `status` `Fault` (the port's word or the exception's type) and its line; a failed read, reply or help line is an error line and exit 1; a refused confirm leaves the answer; missing environment or a bad chat id is one line and exit 1 before any call. | `orchestration/tests/test_status_fire_failures.py::test_a_refused_read_is_a_status_fault_and_an_error_line`; `orchestration/tests/test_status_fire_failures.py::test_a_help_line_not_sent_leaves_the_queue_unconfirmed`; `orchestration/tests/test_status_fire_failures.py::test_a_refused_confirm_is_a_fault_and_the_answer_stands`; `orchestration/tests/test_status_fire_failures.py::test_a_port_that_raises_is_a_fault_naming_the_type_never_the_message`; `tests/test_answer_status_script.py::test_the_script_runs_directly_and_names_what_it_lacks`; `tests/test_answer_status_script.py::test_a_chat_id_that_is_not_a_number_is_refused`; `tests/test_answer_status_script.py::test_an_error_line_goes_to_stderr_with_exit_1`; `tests/test_answer_status_script.py::test_a_graph_that_fails_is_its_type_only` | 🟩 |
 | DSP-OBS-06 | Each status fire prints one line (skipped; or what it read, answered, already answered, other text, ignored; or an error), and each `StatusRequest` holds the update id, the message's time, when answered, the run id, the outcome and the reply's message id. | `orchestration/tests/test_status_fire.py::test_an_ask_gets_the_newest_runs_brief_and_one_record`; `orchestration/tests/test_status_fire.py::test_an_empty_queue_sends_and_confirms_nothing`; `tests/test_answer_status_script.py::test_a_fire_prints_its_one_line_and_exits_0` | 🟩 |
+| DSP-TRG-07 | Status fires are the job `status-cron` on the dispatcher's image, running `scripts/answer_status.py` on the deploy script's `$STATUS_CRON`, `2-59/5 * * * *` UTC (every five minutes, all day, off the dispatcher's ticks); one replica, no retry, at most 240 s a fire. | `tests/test_status_job_deploy.py::test_the_status_cron_is_every_five_minutes_off_the_dispatchers_ticks`; `tests/test_status_job_deploy.py::test_a_status_fire_runs_the_status_script_alone_and_ends_before_the_next` | 🟩 |
+| DSP-SEC-04 | The status job holds the dispatcher's graph credential and the operator's bot and nothing else; the role flip moves its credential with the dispatcher job's. | `tests/test_status_job_deploy.py::test_the_status_job_carries_the_graph_and_the_bot_and_nothing_else`; `tests/test_status_job_deploy.py::test_the_role_flip_moves_the_status_jobs_dsn_with_the_dispatchers` | 🟩 |
+| DSP-DEP-02 | Every deploy path keeps the status job: `up` creates or updates it after the dispatcher job and reads it back; `vocabulary` sets it and fails on it; `postgres-flip` sets its credential; the env guard holds it and reads an absent target as no keys; `down` deletes it; `status-job` deploys it alone. | `tests/test_status_job_deploy.py::test_the_job_is_read_back_from_the_resource_and_its_vocabulary_set`; `tests/test_status_job_deploy.py::test_set_job_vocabulary_sets_and_reads_back_the_job_it_is_given`; `tests/test_status_job_deploy.py::test_a_full_up_deploys_the_status_job_after_the_dispatchers`; `tests/test_status_job_deploy.py::test_the_vocabulary_step_sets_the_status_job_and_fails_on_it`; `tests/test_status_job_deploy.py::test_the_env_guard_holds_the_status_job_and_an_absent_target_has_no_keys`; `tests/test_status_job_deploy.py::test_the_role_flip_moves_the_status_jobs_dsn_with_the_dispatchers`; `tests/test_status_job_deploy.py::test_down_deletes_the_status_job_and_the_action_deploys_it_alone` | 🟩 |
````

---

## Appendix C — the 20 breaks, as exact replacements

Each break replaces the first text with the second in the file named, once (⏎ marks a line break); the named test must then fail. Restore with `git checkout -- <file>` before the next. The planner's script (`s301_breaks.py`, kit `wq120b-2026-12-04/s301/`) applies exactly these, byte for byte; after each it runs the five test files of step 2 and prints every test that failed.

| # | File | Replace | With | Must fail |
| --- | --- | --- | --- | --- |
| B1 | `infra/deploy-agents.ps1` | `$STATUS_CRON = "2-59/5 * * * *"` | `$STATUS_CRON = "*/5 * * * *"` | J1 |
| B2 | `infra/deploy-agents.ps1` | `$cron = $STATUS_CRON` | `$cron = Resolve-DispatcherCron` | J1 |
| B3 | `infra/deploy-agents.ps1` | `$STATUS_TIMEOUT_SECONDS = 240` | `$STATUS_TIMEOUT_SECONDS = 1800` | J2 |
| B4 | `infra/deploy-agents.ps1` | `"--command", "python", "--args", "scripts/answer_status.py",` | nothing | J2 |
| B5 | `infra/deploy-agents.ps1` | `"--replica-timeout", "$STATUS_TIMEOUT_SECONDS", "--replica-retry-limit", "0",` | `"--replica-timeout", "$STATUS_TIMEOUT_SECONDS", "--replica-retry-limit", "1",` | J2 |
| B6 | `infra/deploy-agents.ps1` | `$image = "$REGISTRY/$OWNER/trading-agents-dispatcher:$Tag" ⏎   $run = @(` | `$image = "$REGISTRY/$OWNER/trading-agents-master:$Tag" ⏎   $run = @(` | J2 |
| B7 | `infra/deploy-agents.ps1` | `) + $secrets + @("--env-vars") + $envv + $run)` | `) + $secrets + @("--env-vars") + $envv)` | J2 |
| B8 | `infra/deploy-agents.ps1` | `$envv = @($graph.envVars) + @($telegram.envVars) ⏎   $secrets` | `$envv = @($graph.envVars) + @($telegram.envVars) + @((Get-ServiceBusConfig "dispatcher").envVars) ⏎   $secrets` | J3 |
| B9 | `infra/deploy-agents.ps1` | `Deploy-StatusJob $ghcr (Get-GraphConfig "dispatcher") \| Out-Null` | nothing | J6 |
| B10 | `infra/deploy-agents.ps1` | `$jobOk = ($null -ne $state) -and ((Get-JobState $STATUS_JOB) -eq "Succeeded")` | `$jobOk = ($null -ne $state)` | J4 |
| B11 | `infra/deploy-agents.ps1` | `$vocabOk = $jobOk -and (Set-JobVocabulary $STATUS_JOB)` | `$vocabOk = $jobOk` | J4 |
| B12 | `infra/deploy-agents.ps1` | `return (Get-JobState $job) -eq "Succeeded"` | `return (Get-JobState $DISPATCHER_JOB) -eq "Succeeded"` | J5 |
| B13 | `infra/deploy-agents.ps1` | `return $ok -and $jobOk -and $statusOk` | `return $ok -and $jobOk` | J7 |
| B14 | `infra/deploy-agents.ps1` | `$ok = (Assert-EnvPreserved $STATUS_JOB (Get-LiveJobEnvNames $STATUS_JOB) $statusPlanned) -and $ok` | nothing | J8 |
| B15 | `infra/deploy-agents.ps1` | `Where-Object { $_ -and $planned -notcontains $_` | `Where-Object { $planned -notcontains $_` | J8 |
| B16 | `infra/deploy-agents.ps1` | `$ok = (Set-StatusPostgresDsn) -and $ok` | nothing | J9 |
| B17 | `infra/deploy-agents.ps1` | `# DL-337: the status job connects as the dispatcher's role, so it flips with it. ⏎   $graph = Get-GraphConfig "dispatcher"` | `# DL-337: the status job connects as the dispatcher's role, so it flips with it. ⏎   $graph = Get-GraphConfig "status"` | J9 |
| B18 | `infra/deploy-agents.ps1` | `Check $true "deleted $STATUS_JOB job"` | nothing | J10 |
| B19 | `infra/deploy-agents.ps1` | `throw "status job not deployed"` | `Write-Host "status job not deployed"` | J10 |
| B20 | `infra/deploy-agents.ps1` | `Deploy-DispatcherJob $ghcr (Get-GraphConfig "dispatcher") (Get-ServiceBusConfig "dispatcher") ⏎   Deploy-StatusJob $ghcr (Get-GraphConfig "dispatcher") \| Out-Null` | `Deploy-StatusJob $ghcr (Get-GraphConfig "dispatcher") \| Out-Null ⏎   Deploy-DispatcherJob $ghcr (Get-GraphConfig "dispatcher") (Get-ServiceBusConfig "dispatcher")` | J6 |
