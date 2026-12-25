# Sprint 307 — A crash loop the master has escalated is told once a run

**Phase:** Etalon-first continuous improvement (DL-19)
**Branch:** `sprint-307-a-crash-loop-the-master-has-escalated-is-told-once-a-run`
**Status:** MERGED 2026-12-19 — `0.139.00`, fast-forwarded to `08a2140f` (GATE PROVEN), tag `v0.139.00`; built by Codex (`841026fe`, closeout `08a2140f`), 24 / 24 breaks red against its tests; the planner's tests 28 passed in place of the builder's; 12 of 12 Appendix B blobs equal the prototype's; the dependency audit, which the builder's sandbox could not run, clean; CodeQL 151 against 151, 0 errors; F1 PASS (26 messages become 10, 0 alarms left untold); DEPLOYED 2026-12-19 on the operator's word: images `s307` from `v0.139.00` (run 50461317486, 15 of 15), `dispatcher-cron` and `status-cron` retagged 07:46 to 07:47 UTC and, on the operator's second word, the 16 apps 09:22 to 09:25 UTC; `DeployRecord` written; rollback `s306a`; F2 (a) and (b) PASS 2026-12-25 on the four nights of 2026-12-21 to 12-24 UTC
**Version:** `0.138.01` → **`0.139.00`** (feat: the sensor gains a guarantee it did not make)
**Effort:** S
**Decisions:** [DL-347](../design-log.md) (seven decisions, each with what it ruled out) · [DL-301](../design-log-archive/DL-274-to-301.md) (the container sensor, S275) · work-queue 151

> **Why a feature.** The dispatcher's law promises that each alarm is told once, and it is. Nothing
> promises that one cause is told once. This sprint adds that clause (`DSP-IDM-06`). Full cycle: a
> Python module is added and four change.

---

## 🔴 MUST RULE — read the laws for every element you touch, BEFORE you write any code

**This is a gate, not advice. Do not open an editor until step 5 is done.**

| Location | What lives there | How to treat it |
| --- | --- | --- |
| `orchestration/laws/dispatcher/laws.md` | The dispatcher's **locked constitution** (v1.15) | **LOCKED.** This sprint's amendment to v1.16 is given in full in Appendix B; apply it, never edit it |
| `orchestration/laws/dispatcher/test-plan.md` | Proven (🟩) vs unproven (⬜) per clause | Its new and amended rows name your tests: keep the names and the files |
| `docs/laws/*.md` | Conventions, ledger, INDEX, drift register | `drift-register.md` is the one file you may append to |

Binding sections here: **`IDM`**, **`OUT`**, **`OBS`**, **`FAIL`**, **`DEP`**, **`CAP`**.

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

**Yes, a guarantee; no contracts change.** New `DSP-IDM-06`. Amended: `DSP-IDN-05`, `DSP-OUT-07`,
`DSP-OUT-08`, `DSP-IDM-04`, `DSP-DEP-01`, `DSP-OBS-03` and `CAP` (the sensor and the brief now read
`Escalation`). Dispatcher law v1.15 → v1.16, 69 / 72 → 70 / 73. The clause, its test-plan row, the
amended rows and both rollup rows are in Appendix B.

### Element → law map

| Element you will touch | Law file(s) to read first | Why it binds |
| --- | --- | --- |
| `orchestration/container_refusals.py` (new) | dispatcher `laws.md` + `test-plan.md`; `docs/laws/conventions.md` | `DSP-IDM-06` (which alarms, told once a run) |
| `orchestration/container_sensor.py`, `container_sensor_guard.py` | the same | `DSP-IDM-04` (`TOLD`), `DSP-OBS-03` (the line), `DSP-FAIL-04` (a failure stays inside the sensor) |
| `orchestration/container_alarm_text.py`, `container_brief.py` | the same | `DSP-OUT-07`, `DSP-OUT-08` (one line per kind, or per named cause) |
| `orchestration/Dockerfile` | the same | `DSP-FAIL-04` (a module the image lacks is a fault on every fire) |
| `docs/laws/INDEX.md`, `docs/laws/ledger.md` | none (rollups) | v1.16, 70 / 73 |

⚠️ **No alarm is dropped.** Every alarm the sensor kept is still recorded, still counted in the brief,
and still reaches the operator at once unless `DSP-IDM-06` names it. Every existing test passes with
its expectations unchanged; the one existing file you edit, `test_container_vocabulary.py`, only gains
the new module's name. If your change would alter another expectation, stop and report.

---

## Goal

On a night when the master refuses an app's credential, the operator gets one message for that app's
crash loop, and it names the cause; the later restarts of the same run join it and are not sent. Any
other alarm, of that app or of another, is sent at once as today.

## Why (context)

Since 2026-12-10 the `operator` app's OpenAI key has had no credit. At each activation the master
tests the key, refuses the app, writes an `Escalation` and answers 422; the app exits; the platform
restarts it until the fleet sleeps. The container sensor (S275, [DL-301](../design-log-archive/DL-274-to-301.md)) reports
every restart as a new alarm: two to four messages a night, each listing three kinds of failure, and
none of them naming the cause. The operator read them as something new on 2026-12-15 and again on
2026-12-19.

That is a cost beyond the noise. On `sched-2026-12-16` a real and different event (the platform could
not read `deliberator-opponent`'s image-pull secret) arrived inside a message of 18 repeats. An alarm
channel that cries the same cause every night teaches its reader to skip it.

This instance ends when the OpenAI account is topped up. The pattern returns with the next refused
credential of any app that has no fallback.

### Measured, 2026-12-19 — read these before designing

| Claim | Value | How it was measured |
| --- | --- | --- |
| The noise, 2026-12-10 to 12-18 (7 runs) | 483 alarms, 457 of them the `operator` app's crash loop; 26 messages, 24 of them carrying it, two to four a night | *[measured 2026-12-19]* live graph, read-only: `ContainerEvent`, `ContainerSensorRead` (kit `s307_measure.py`) |
| What a refused start leaves | 181 `start-failed` (*Persistent Failure to start container*), 138 `exit-error` with code 1, 138 `provision-failed` | *[measured 2026-12-19]* the same, all 457 |
| Their why line | 318 carry `HTTP Error 422`; 139 have none (every `provision-failed`, one `start-failed`) | *[measured 2026-12-19]* the same |
| How long after the app's latest `Escalation` | at most **295 s**, 457 of 457; none came before one | *[measured 2026-12-19]* the same; the platform's restart wait is capped near five minutes |
| `Escalation`s | 129 since 2026-09-24: `operator` 111, the three deliberator apps 18; **every one open, none ever resolved** | *[measured 2026-12-19]* the same |
| An app's name and its `agent_type` | equal for every app but one: `portfolio_manager` is the app `portfolio-manager` | *[measured 2026-12-19]* `AgentInstance.agent_type` against `$AGENTS` in `infra/deploy-agents.ps1` |
| An image-pull failure is also a `start-failed` | its message starts *Persistent Image Pull Errors* (`status-cron`, 2026-12-18 19:27 UTC), so the kind alone cannot tell the two apart | *[measured 2026-12-19]* the same |
| The prototype on the seven real nights | **26 messages become 10**: one a night for the refusal (7) and the 3 others unchanged, the `deliberator-opponent` one now alone; 0 alarms left untold | *[measured 2026-12-19]* kit `s307_replay.py`: the recorded events and escalations replayed read by read through the sensor (in memory; the live graph only read), `s307_replay_cc43d624.txt` |
| The cost of the new reads | `Escalation` (129) 0.05 s, `ContainerSensorRead` (576) 0.12 s, one read's `TOLD` edges 0.03 s | *[measured 2026-12-19]* from the operator's machine to the live graph |
| Whether another app's refused start leaves the same three alarms | every app activates through the same `kernel.bootstrap` call, so it should; only `operator` has crash-looped since the sensor began (2026-10-15) | *[ASSUMED — not measured]*: an alarm that differs is told at once, as today |

The message the operator would have had on 2026-12-18, in place of three:

```text
Container alarm: 1 app, 1 kind of failure
stopped by a refused openai credential ×21: operator · Sat 19 Dec 09:39 (22:39 UTC)
  why (operator): the master has escalated it; its restarts are not told again this run
```

and that morning's brief line:

```text
Containers: 53 alarms in 24 hours: stopped by a refused openai credential ×49 (operator); platform warning ×3 (status-cron); failed to start (status-cron)
```

---

## Scope — and what is deliberately NOT here

1. **The failing tests first**, in the three files of the Test plan. On the unchanged code they fail.
2. **`orchestration/container_refusals.py`** (Appendix B): the open escalations by app; which of an
   alarm's facts make it a refusal's; the words; and joining the repeats to the read that told the first.
3. **The four call sites** (Appendix B): the sensor splits the untold alarms before it sends; the text
   groups by a named cause when there is one; the brief's container line uses the same words; the
   sensor's printed line counts the repeats.
4. **The image** copies the module (Appendix B); the test that lists the sensor's modules names ten.
5. **The law cycle and the version** (Appendix B).

### Out of scope (do NOT build this sprint)

- **Closing an `Escalation`.** None is ever resolved today. That is the master's law, not this one's.
- **Giving the `operator` app a fallback vendor.** A decision about the app, not about its alarms.
- **The LLM line of the brief, the degraded notice, the hold loop.** They already name the cause.
- **No new graph label, property or edge type, no new setting, no ADR reversal.**

### The road not taken (LAW-06)

The seven decisions and what each ruled out are in [DL-347](../design-log.md). The three that a
builder might reach for: a mute list by app (hides the next, different failure), "once until the
escalation is resolved" (none ever is, so it would be silent for good), and leaving the repeats untold
(each fire would weigh up to a week of them again, and the next night's message would count them).

---

## The design decisions — made, and recorded in DL-347

1. **D1 — four facts tie an alarm to a refusal**: its app, its time (at or within ten minutes after
   the `Escalation`), its kind, and its why line. Any one that differs leaves the alarm as it was.
2. **D2 — a repeat gets its `TOLD` edge from the read that told the first.** No graph vocabulary change.
3. **D3 — once a run, and a run is the UTC date of its fires.**
4. **D4 — the cause is the app and the set of credentials.** Another credential is told again.
5. **D5 — the brief uses the same words and still counts every alarm.**
6. **D6 — the ten minutes are a constant, as the sensor's other time windows around a line are.**
7. **D7 — `0.139.00`; the deploy retags the two dispatcher jobs, on the operator's word.**

---

## Blast radius — measured 2026-12-19

| What | Detail |
| --- | --- |
| Files changed | `orchestration/container_refusals.py` (new, 132 lines); `container_sensor.py` (179 → 187); `container_alarm_text.py` (183 → 189); `container_brief.py` (58 → 59); `container_sensor_guard.py` (160 → 162); `Dockerfile`; dispatcher `laws.md`, `test-plan.md`; `docs/laws/ledger.md`, `INDEX.md`; `pyproject.toml`, `uv.lock`; the tests |
| Agents affected | none: `orchestration` only |
| Contract change? | no |
| Graph vocabulary change? | no: `Escalation`, `TOLD` and both its ends are in the pack already |
| New env keys / tunables | none |
| Deploy implication | image-only retag of `dispatcher-cron` and `status-cron`: both run the dispatcher's image, and `/status` composes the same brief. The 16 apps do not move |
| Rollback | both jobs back to `s306a`. The `TOLD` edges already added stay and are harmless: the older image then tells each new alarm as it does today |

---

## Steps, in order

1. **Read the laws** (MUST RULE above) and write the Law reading record.
2. **Write the tests first** and watch them fail. Paste the red output.
3. **Apply Appendix B** with `git apply`; check the twelve blob ids.
4. **Run the tests green.** Paste the output.
5. **Prove the guards can fail** — Appendix C's twenty-four breaks, each red, each restored.
6. **`make ci` green** — every step, **redirected to a file, never piped**.
7. **Fill the handback sections** at the bottom of this file.

---

## Test plan

`NOW` is `container_sensor_helpers.NOW`, 2026-10-14 22:30 UTC. A *crash* is the three rows one refused
start leaves, one second apart: `ContainerBackOff` with *Persistent Failure to start container*;
`Error` with *Container 'operator' was terminated with exit code '1'*; and a row with no reason at
level `error` with *Error provisioning revision operator--0000215* and no replica. The first two share
a replica named for the crash's time, and the fake reader gives that replica the line
`urllib.error.HTTPError: HTTP Error 422: Unprocessable Entity`. An *escalation* is an `Escalation` node
as `agents/master/store.py::write_escalation` writes it.

**`orchestration/tests/container_refusal_helpers.py`** holds the helpers (an escalation, a crash, one
fire of `sense_safely`).

**`orchestration/tests/test_container_refusals.py`** — fire by fire, through `sense_safely`:

| # | Test | Plants | Must prove |
| --- | --- | --- | --- |
| R1 | 🎯 `test_a_nights_refused_app_is_told_once_and_named` (`DSP-IDM-06`, `DSP-OBS-03`) | an escalation at 22:29:00 and a crash at 22:29:30 read at 22:30; then, read at 22:40 and 23:50, an escalation and a crash five minutes before each | one message in all, its text exact (header `1 app, 1 kind of failure`; the line `stopped by a refused openai credential ×3: operator · Thu 15 Oct 09:29 (22:29 UTC)`; the why); the first printed line ends `3 alarms, told 3`; the other two end `told 0, 3 of a refusal already told`; no alarm left untold; the 22:30 read holds 9 `TOLD` edges, the others 0 |
| R2 | `test_the_next_run_and_another_credential_are_told` (`DSP-IDM-06`) | `openai` refused at 22:30; `tiingo` and `openai` at 22:35; `openai` again 24 hours after the first | three messages: `openai`; `openai, tiingo`; `openai` |
| R3 | 🪤 `test_a_refusal_not_sent_is_told_by_the_next_fire` (`DSP-IDM-06`, `DSP-IDM-04`) | the port refuses the first message; a second crash of the same refusal at 22:34 | the first line says `told 0, send failed`; the next fire tells all six alarms in one message, counted `×5` (each replica's highest count, summed) |
| R4 | 🪤 `test_another_alarm_is_told_at_once_beside_a_told_refusal` (`DSP-IDM-06`) | a told refusal; then in one fire its repeat, the same three rows of `provider` (no escalation), and the `operator` app's memory kill | `told 4, 3 of a refusal already told`; the message has 2 apps and 4 kinds, names both, and no refusal |
| R5 | `test_an_alarm_first_seen_with_a_refusal_keeps_its_own_line` (`DSP-OUT-07`, `DSP-IDM-06`) | a crash and another app's failed start in one fire | one message, 2 apps and 2 kinds, a line for each |
| R6 | `test_the_brief_names_the_cause_apart_from_other_failures` (`DSP-OUT-08`) | two crashes of one refusal and another app's failed start | `container_line` reads exactly `Containers: 6 alarms in 24 hours: stopped by a refused openai credential ×5 (operator); failed to start (scanner)` |

**`orchestration/tests/test_container_refusal_match.py`** — `refused_credentials` and `open_refusals`:

| # | Test | Plants | Must prove |
| --- | --- | --- | --- |
| M1 | `test_a_refused_start_leaves_these_alarms` (`DSP-IDM-06`), five cases | an exit 1 with the 422 line; the same with no line; the same exactly 600 s after the escalation; the back-off; a failed revision | each names `openai` |
| M2 | 🪤 `test_every_other_alarm_keeps_its_own_cause` (`DSP-IDM-06`), ten cases | an exit 1 whose line is *ValueError: another cause*; exit 139; another app; an unreadable time; 1 s before the escalation; 601 s after it; *Persistent Image Pull Errors*; exit 137; a memory kill; a platform warning | each names nothing |
| M3 | 🪤 `test_only_an_open_dated_escalation_that_names_a_credential_counts` (`DSP-IDM-06`) | escalations that are resolved, undated, with an empty list, and with a string in place of the list; then one of `portfolio_manager` naming `tiingo` and `alpaca` | the first four give no refusal at all; the last gives the app `portfolio-manager` and `alpaca, tiingo` |
| M4 | `test_the_latest_refusal_names_the_credentials` (`DSP-IDM-06`) | `openai` at 22:30, `alpaca` at 22:32 | an alarm at 22:31 names `openai`, one at 22:33 `alpaca` |

**Existing files.** `test_container_vocabulary.py`: add `container_refusals` to `MODULES` and say ten
where it says nine. `test_dispatcher_capability.py` is not edited: it goes red by itself if the law's
`CAP` does not declare `Escalation`.

The red run, R1 to R6 and the vocabulary file on the unchanged code: **7 failed, 3 passed**; M1 to M4
cannot be collected (`No module named 'orchestration.container_refusals'`). The green run with
Appendix B, the two new files with `test_container_vocabulary.py` and `test_dispatcher_capability.py`:
**28 passed**.

---

## Success factors

- [x] R1 to R6 and the module test red on the unchanged code, all green after Appendix B (both outputs pasted).
- [x] The twelve files equal Appendix B's blob ids after `git apply`.
- [x] Every existing test passes with its expectations unchanged.
- [x] Law cycle: `DSP-IDM-06` proven, v1.16, 70 / 73 (Appendix B).
- [x] Appendix C's twenty-four breaks each red on their named test, each restored.
- [x] Every touched module < 200 lines.
- [ ] `make ci` exit 0, 100.00 % coverage (a step the sandbox cannot run named "not done").

---

## Traps

🪤 **The count after `×` is not the number of rows.** The text takes each replica's highest repeat count
and sums them; a row with no replica (the failed revision) is one incident however often it is logged.
Two crashes are six rows and read `×5`.
🪤 **`row(...)` in `container_sensor_helpers.py` gives no replica and one fixed time.** Set
`ReplicaName_s`, `TimeGenerated` and `time_t` on each row, or rows with equal fields share one key and
are recorded once.
🪤 **`fact(kind, ...)` takes the kind by position.** Merge a case's `kind` over the result
(`fact("", app="operator") | props`); passing it as a keyword is a `TypeError`.
🪤 **Use `TIMES` from `container_alarm_text` for the sign**, never a literal `×`: ruff refuses the
literal (`RUF001`).
🪤 **`container_sensor.py` is 187 lines and `container_alarm_text.py` 189.** Both are under the block
with little room: do not grow them past Appendix B.

---

## Guardrails (every sprint)

- No agent imports another agent; kernel imports nothing above it (`import-linter`).
- Every module < 200 lines (warn at 150). 📌 `container_refusals.py` **132**, `container_sensor.py`
  **187**, `container_alarm_text.py` **189**.
- Module docstring declares `Agent:` / `Role:` / `External I/O:`.
- `make ci` **every step** green, **100.00 %**. **Never measure the gate through a pipe.**
- The version bump is Appendix B's; no `uv lock`, no `uv sync`.
- Secrets never through the worktree — the worktree has **no `.env`**, and nothing here needs one.

---

## Sequencing after merge (the planner's)

1. The planner's tests in place of the builder's; Appendix C's breaks against the builder's tests; the
   planner's own `make ci`; push; **`make gate-ran`** from `../ta-s307` (check the SHA); CodeQL set-diff
   after the branch's CI; fast-forward `main`; tag `v0.139.00`.
2. **F1, $0, the live graph only read:** on merged `main`, kit `s307_replay.py` from 2026-12-10 prints
   26 live messages against 10 replayed, 0 alarms left untold, and the same texts as
   `s307_replay_cc43d624.txt`.
3. **Deploy, on the operator's word:** images from merged `main`; `dispatcher-cron` and `status-cron`
   alone retagged; read back equal to the snapshot before it but for the tag. Rollback in the Blast
   radius row.
4. **F2 (a), the first weekday night after it:** twelve sensor reads, no `container_sensor` `Fault` but
   a workspace read's own, and any alarm of another cause sent at once. Work-queue 151 closes here.
   **F2 (b), the first night a credential is refused:** one message for that app, naming it, and every
   later alarm of it joined. If the OpenAI top-up comes first no refusal is due, so (b) waits for the
   next one and holds nothing open; F1 has replayed seven of them.

---

## Handover — paste this to Codex

```text
You are building Sprint 307 in the worktree ../ta-s307, on the branch
sprint-307-a-crash-loop-the-master-has-escalated-is-told-once-a-run. Never work on main.

Read docs/sprints/sprint-307-a-crash-loop-the-master-has-escalated-is-told-once-a-run.md, whole,
before anything else. It is the spec, and its bottom sections are your handback. Every decision is
made: Appendix B is the whole production change (12 files, the law text and the version included),
and you write the tests.

In order:
1. Read orchestration/laws/dispatcher/laws.md and test-plan.md, docs/laws/conventions.md and
   docs/laws/drift-register.md, and DL-347 in docs/design-log.md. Fill the Law reading record in
   the spec BEFORE any change. The law-cycle answer: Yes, one new clause, DSP-IDM-06, and six
   amended with CAP; no contracts change; all of it written in full in Appendix B (v1.16, 70 / 73).
2. Write orchestration/tests/container_refusal_helpers.py, test_container_refusals.py (R1 to R6)
   and test_container_refusal_match.py (M1 to M4) as the Test plan describes, with exactly those
   test names, each docstring citing the clause named for it; add container_refusals to MODULES in
   orchestration/tests/test_container_vocabulary.py and make its "nine" read "ten". On the
   unchanged code, with PYTHON_DOTENV_DISABLED=1, run
     uv run --no-sync pytest orchestration/tests/test_container_refusals.py orchestration/tests/test_container_vocabulary.py --no-cov -q -p no:cacheprovider
   and paste the output into the Closeout. Expected: 7 failed, 3 passed. Then run
   orchestration/tests/test_container_refusal_match.py the same way: it cannot be collected
   (No module named 'orchestration.container_refusals'); paste that line too.
3. Apply Appendix B: save its diff block to a file outside the repository's tracked files and run
   git apply on it. Then git hash-object on the 12 files must print the 12 blob ids Appendix B gives.
4. Run, with PYTHON_DOTENV_DISABLED=1,
     uv run --no-sync pytest orchestration/tests/test_container_refusals.py orchestration/tests/test_container_refusal_match.py orchestration/tests/test_container_vocabulary.py orchestration/tests/test_dispatcher_capability.py --no-cov -q -p no:cacheprovider
   Expected: 28 passed.
5. Plant the 24 breaks of Appendix C one at a time. Each must go red on the test named for it.
   Restore each with git checkout of that file before the next (commit your work first).
6. Run uv run --no-sync ruff format on the test files, then make ci redirected to a file, and read
   the file. If a step cannot run in your sandbox (the dependency audit needs a network), say
   "not done" for that step and paste its lines.
7. Fill Test plan results, Closeout and Return notes; set Status to BUILT here and in this sprint's
   row of docs/sprints/README.md (the row's status cell must lead with BUILT). Commit on the branch.

DO NOT: run uv lock or uv sync; change the version beyond Appendix B; make any network call; read
the live graph or call Azure or Telegram; change any file Appendix B does not name except the three
new test files, orchestration/tests/test_container_vocabulary.py, this spec and
docs/sprints/README.md; change any other existing test; add a design-log entry; edit docs/STATE.md,
docs/work-queue.md or docs/design-log.md; add a noqa; paste a whole make ci log into the spec;
measure make ci through a pipe.

Traps: the count after the multiplication sign is each replica's highest repeat count, summed, so
two crashes (six rows) read x5; row() gives no replica and one fixed time, so set ReplicaName_s,
TimeGenerated and time_t on every row or equal rows are recorded once; fact() takes the kind by
position, so merge a case's kind over its result; use TIMES from container_alarm_text, a literal
multiplication sign fails ruff; container_sensor.py is 187 lines and container_alarm_text.py 189,
do not grow them; apply the diff, never retype it; ruff format is a pre-commit hook; every module
under 200 lines.

Two tiers of trouble. A wrong path, count or command in this spec whose intent is plain: correct
it, go on, and record it in the Return notes. A blob id that does not match after a clean git
apply, a law that contradicts the spec, an existing test that fails, or a break that stays green:
STOP and report. State anything not done as "not done" or "verified failing". Never write a Result
for work you have not done.

Handback checklist, each answered in the Closeout:
 1. Law reading record filled before the first change; the law-cycle answer with its reason.
 2. Red output of step 2 pasted.
 3. The 12 blob ids after git apply, as printed.
 4. Green output of step 4 pasted.
 5. git diff --stat against the base: exactly Appendix B's 12 files, the three new test files,
    test_container_vocabulary.py, this spec and docs/sprints/README.md.
 6. The 24 breaks, one line each: the test that went red, and restored.
 7. The line count of each new test file.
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
| Refusal matching and joining | dispatcher laws.md v1.15 and test-plan.md; conventions.md; drift-register.md (whole); DL-347 | DSP-IDM-06 (Appendix amendment), DSP-IDM-04, DSP-FAIL-04 | No: D1-D4 fix the match and once-per-UTC-date boundary. |
| Sensor and printed line | same | DSP-IDN-05, DSP-IDM-04, DSP-OBS-03, DSP-FAIL-04, CAP | No: preserve every event and the original read's told count. |
| Alarm text and brief | same | DSP-OUT-07, DSP-OUT-08, DSP-DEP-01 | No: D5 preserves counts while naming the cause. |
| Image, laws, rollups and version | same | DSP-FAIL-04, CAP; conventions sections 3-4 | No: apply Appendix B verbatim, no contracts change. |

**Law-cycle question — does this sprint change `contracts/` or add a new guarantee?** Yes: new DSP-IDM-06; six amended clauses and CAP, dispatcher v1.16, 70 / 73. No contracts change. Record written before tests or production edits, 2026-12-19; clean branch at 0363c64a810016a568ed4753e20b735cbb994fd6 in ../ta-s307, no .env.

**Contradictions found between a law and this spec:** None found; the intended new guarantee is supplied by the authorized Appendix B amendment.

**Laws found silent where a decision was needed:** No undecided silence; DL-347 D1-D7 and Appendix B settle the new guarantee.

**Clauses that were ⬜ and are now proven:** New DSP-IDM-06 is proven by R1-R5 and M1-M4. Amended DSP-OUT-07, DSP-OUT-08, DSP-IDM-04 and DSP-OBS-03 are re-proven. DSP-DEP-01 retains its existing gray row for the unproven dependency envelope.

---

## Test plan results — fill at handback

| Plan # | Final test name | File | Status | Clause(s) cited |
| --- | --- | --- | --- | --- |
| R1 | `test_a_nights_refused_app_is_told_once_and_named` | `orchestration/tests/test_container_refusals.py` | PASS | DSP-IDM-06, DSP-OBS-03 |
| R2 | `test_the_next_run_and_another_credential_are_told` | `orchestration/tests/test_container_refusals.py` | PASS | DSP-IDM-06 |
| R3 | `test_a_refusal_not_sent_is_told_by_the_next_fire` | `orchestration/tests/test_container_refusals.py` | PASS | DSP-IDM-06, DSP-IDM-04 |
| R4 | `test_another_alarm_is_told_at_once_beside_a_told_refusal` | `orchestration/tests/test_container_refusals.py` | PASS | DSP-IDM-06 |
| R5 | `test_an_alarm_first_seen_with_a_refusal_keeps_its_own_line` | `orchestration/tests/test_container_refusals.py` | PASS | DSP-OUT-07, DSP-IDM-06 |
| R6 | `test_the_brief_names_the_cause_apart_from_other_failures` | `orchestration/tests/test_container_refusals.py` | PASS | DSP-OUT-08 |
| M1 | `test_a_refused_start_leaves_these_alarms` | `orchestration/tests/test_container_refusal_match.py` | PASS | DSP-IDM-06 |
| M2 | `test_every_other_alarm_keeps_its_own_cause` | `orchestration/tests/test_container_refusal_match.py` | PASS | DSP-IDM-06 |
| M3 | `test_only_an_open_dated_escalation_that_names_a_credential_counts` | `orchestration/tests/test_container_refusal_match.py` | PASS | DSP-IDM-06 |
| M4 | `test_the_latest_refusal_names_the_credentials` | `orchestration/tests/test_container_refusal_match.py` | PASS | DSP-IDM-06 |

**Tests added beyond the plan:** None. Ten exact names; M1 has five cases and M2 ten cases. Assertions also pin the original read's told count, every TOLD edge and the absence of pending alarms.

---

## Closeout — evidence

**Status:** BUILT; implementation/proof checkpoint committed as `841026fe3303825189e8fa2c11856a9ac2354134`. Final handback is a subsequent docs commit on this branch; its SHA is returned with the handback.

**Tree the proofs ran in (and `.env` present?):** `C:/Users/yury_/Downloads/project/ta-s307`, branch `sprint-307-a-crash-loop-the-master-has-escalated-is-told-once-a-run`. `Test-Path .env` returned `False`, verified again at closeout. Production and tests at checkpoint `841026fe3303825189e8fa2c11856a9ac2354134`; only this spec and the README status change afterward.

**Result:** 12 / 12 exact Appendix B blobs; 28 focused tests passed; 24 / 24 named breaks red and restored with git checkout; full pytest passed at 100.00% coverage. Full `make ci` is verified failing, exit 2, because dependency audit is not done under the no-network instruction. Both remaining security checks passed separately. Push, remote gate, merge, deployment and live proof are not done.

**Files changed:** all 12 production blobs match Appendix B after git apply:

```text
58f6807a849224000e172c5b3909aeae668d604e  docs/laws/INDEX.md
f0995f69436bac544db5d88b2ac7d0311f578481  docs/laws/ledger.md
51ff9311b67f6a4c566949915e7556ea11550520  orchestration/Dockerfile
5c2ed95e229d6262d1f8cea98590ca104b18dd0c  orchestration/container_alarm_text.py
5408dec076265ce7134ef81a6d0b66609403b268  orchestration/container_brief.py
faaae546f73e0a9f02ab57f88d0606b547a999b4  orchestration/container_refusals.py
8e63d16ae3801ad405026b05d6383c71a414cfb8  orchestration/container_sensor.py
f3bd7830a11503bfc50bec4f54b3e453628d1b4d  orchestration/container_sensor_guard.py
eba0c5693f73fdff8853824b5d348ed57d28eefd  orchestration/laws/dispatcher/laws.md
7517610c542eae8c897f06e217b6eedf12bf1ec7  orchestration/laws/dispatcher/test-plan.md
d8d699931ca54c0c60bcac68c19a764916d89748  pyproject.toml
47357686586ba2f12200528eec0b5dce7d1c7960  uv.lock
```

Base `0363c64a810016a568ed4753e20b735cbb994fd6`; exactly the 18 authorized files. Actual `git diff --stat 0363c64a810016a568ed4753e20b735cbb994fd6` snapshot before inserting this evidence block (only this spec's evidence-line count changes afterward):

```text
 docs/laws/INDEX.md                                 |   2 +-
 docs/laws/ledger.md                                |   2 +-
 docs/sprints/README.md                             |   2 +-
 ...-the-master-has-escalated-is-told-once-a-run.md | 305 ++++++++++++++++++---
 orchestration/Dockerfile                           |   1 +
 orchestration/container_alarm_text.py              |  16 +-
 orchestration/container_brief.py                   |   3 +-
 orchestration/container_refusals.py                | 132 +++++++++
 orchestration/container_sensor.py                  |  16 +-
 orchestration/container_sensor_guard.py            |   2 +
 orchestration/laws/dispatcher/laws.md              |  47 +++-
 orchestration/laws/dispatcher/test-plan.md         |  15 +-
 orchestration/tests/container_refusal_helpers.py   |  93 +++++++
 .../tests/test_container_refusal_match.py          | 101 +++++++
 orchestration/tests/test_container_refusals.py     | 151 ++++++++++
 orchestration/tests/test_container_vocabulary.py   |   5 +-
 pyproject.toml                                     |   2 +-
 uv.lock                                            |   2 +-
 18 files changed, 824 insertions(+), 73 deletions(-)
```

**Design decisions:** recorded as [`DL-347`](../design-log.md) by the planner; nothing new.

**Proof — the red run first:** both commands run with PYTHON_DOTENV_DISABLED=1, UV_NO_SYNC=1 and UV_OFFLINE=1; exits 1 and 2.

```text
FFFFFF..FF                                                               [100%]
================================== FAILURES ===================================
______________ test_a_nights_refused_app_is_told_once_and_named _______________
orchestration\tests\test_container_refusals.py:32: in test_a_nights_refused_app_is_told_once_and_named
    assert port.alarms == [expected]
E   AssertionError: assert ['Container a...sable Entity'] == ['Container a...ain this run']
E
E     At index 0 diff: 'Container alarm: 1 app, 3 kinds of failure\nrevision failed to provision: operator · Thu 15 Oct 09:29 (22:29 UTC)\nexited with code 1: operator · Thu 15 Oct 09:29 (22:29 UTC)\n  why (operator): urllib.error.HTTPError: HTTP Error 422: Unprocessable Entity\nfailed to start: operator · Thu 15 Oct 09:29 (22:29 UTC)\n  why (operator): urllib.error.HTTPError: HTTP Error 422: Unprocessable Entity' != 'Container alarm: 1 app, 1 kind of failure\nstopped by a refused openai credential ×3: operator · Thu 15 Oct 09:29 (22:29 UTC)\n  why (operator): the master has ...
E
E     ...Full output truncated, use '-vv' to show
______________ test_the_next_run_and_another_credential_are_told ______________
orchestration\tests\test_container_refusals.py:59: in test_the_next_run_and_another_credential_are_told
    assert f"stopped by a refused {names} credential" in text
E   AssertionError: assert 'stopped by a refused openai credential' in 'Container alarm: 1 app, 3 kinds of failure\nrevision failed to provision: operator · Thu 15 Oct 09:29 (22:29 UTC)\nex...perator · Thu 15 Oct 09:29 (22:29 UTC)\n  why (operator): urllib.error.HTTPError: HTTP Error 422: Unprocessable Entity'
______________ test_a_refusal_not_sent_is_told_by_the_next_fire _______________
orchestration\tests\test_container_refusals.py:74: in test_a_refusal_not_sent_is_told_by_the_next_fire
    assert f"stopped by a refused openai credential {TIMES}5:" in port.alarms[1]
E   AssertionError: assert 'stopped by a refused openai credential ×5:' in 'Container alarm: 1 app, 3 kinds of failure\nrevision failed to provision: operator · Thu 15 Oct 09:33 (22:33 UTC)\nex...perator · Thu 15 Oct 09:33 (22:33 UTC)\n  why (operator): urllib.error.HTTPError: HTTP Error 422: Unprocessable Entity'
__________ test_another_alarm_is_told_at_once_beside_a_told_refusal ___________
orchestration\tests\test_container_refusals.py:88: in test_another_alarm_is_told_at_once_beside_a_told_refusal
    assert fire(graph, port, at, rows).endswith("told 4, 3 of a refusal already told")
E   AssertionError: assert False
E    +  where False = <built-in method endswith of str object at 0x0000016B2C920570>('told 4, 3 of a refusal already told')
E    +    where <built-in method endswith of str object at 0x0000016B2C920570> = 'container-sensor read 7 rows: 7 new events, 7 alarms, told 7'.endswith
E    +      where 'container-sensor read 7 rows: 7 new events, 7 alarms, told 7' = fire(<kernel.graph_memory.InMemoryGraphStore object at 0x0000016B2B7C63F0>, FakeAlarm(alarms=['Container alarm: 1 app, 3 kinds of failure\nrevision failed to provision: operator · Thu 15 Oct 09:...why (provider): urllib.error.HTTPError: HTTP Error 422: Unprocessable Entity'], sent=True, failure=None, last_error=''), datetime.datetime(2026, 10, 14, 22, 34, tzinfo=datetime.timezone.utc), [{'TimeGenerated': '2026-10-14T22:33:30+00:00', 'time_t': '2026-10-14T22:33:30+00:00', 'ContainerAppName_s': 'operator...4T22:33:42+00:00', 'time_t': '2026-10-14T22:33:42+00:00', 'ContainerAppName_s': 'provider', 'JobName_s': '', ...}, ...])
_________ test_an_alarm_first_seen_with_a_refusal_keeps_its_own_line __________
orchestration\tests\test_container_refusals.py:102: in test_an_alarm_first_seen_with_a_refusal_keeps_its_own_line
    assert port.alarms[0].startswith("Container alarm: 2 apps, 2 kinds of failure\n")
E   AssertionError: assert False
E    +  where False = <built-in method startswith of str object at 0x0000016B2B8C05A0>('Container alarm: 2 apps, 2 kinds of failure\n')
E    +    where <built-in method startswith of str object at 0x0000016B2B8C05A0> = 'Container alarm: 2 apps, 3 kinds of failure\nfailed to start ×2: operator, scanner · Thu 15 Oct 09:30 (22:30 UTC)\n  ...perator · Thu 15 Oct 09:29 (22:29 UTC)\n  why (operator): urllib.error.HTTPError: HTTP Error 422: Unprocessable Entity'.startswith
__________ test_the_brief_names_the_cause_apart_from_other_failures ___________
orchestration\tests\test_container_refusals.py:114: in test_the_brief_names_the_cause_apart_from_other_failures
    assert container_line(graph, now=at, timezone="Australia/Melbourne") == (
E   AssertionError: assert 'Containers: ...tor, scanner)' == 'Containers: ...art (scanner)'
E
E     - Containers: 6 alarms in 24 hours: stopped by a refused openai credential ×5 (operator); failed to start (scanner)
E     + Containers: 6 alarms in 24 hours: revision failed to provision (operator); exited with code 1 ×2 (operator); failed to start ×3 (operator, scanner)
_____________ test_a29_sensor_has_only_log_reads_and_identity_get _____________
orchestration\tests\test_container_vocabulary.py:101: in test_a29_sensor_has_only_log_reads_and_identity_get
    (ROOT / "orchestration" / f"{name}.py").read_text(encoding="utf-8")
..\..\..\miniconda3\Lib\pathlib\_local.py:546: in read_text
    return PathBase.read_text(self, encoding, errors, newline)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
..\..\..\miniconda3\Lib\pathlib\_abc.py:632: in read_text
    with self.open(mode='r', encoding=encoding, errors=errors, newline=newline) as f:
         ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
..\..\..\miniconda3\Lib\pathlib\_local.py:537: in open
    return io.open(self, mode, buffering, encoding, errors, newline)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
E   FileNotFoundError: [Errno 2] No such file or directory: 'C:\\Users\\yury_\\Downloads\\project\\ta-s307\\orchestration\\container_refusals.py'
____________________ test_image_copies_all_sensor_modules _____________________
orchestration\tests\test_container_vocabulary.py:118: in test_image_copies_all_sensor_modules
    assert f"COPY {path} {path}\n" in dockerfile
E   assert 'COPY orchestration/container_refusals.py orchestration/container_refusals.py\n' in '# Scheduled dispatcher image.\n# Places the day-keyed RunRequest from a Container Apps Job.\nFROM dhi.io/python:3.13-...nENV PATH="/app/.venv/bin:${PATH}"\nCOPY --from=build /app /app\nCMD ["python", "scripts/dispatch_scheduled_run.py"]\n'
============================== warnings summary ===============================
.venv\Lib\site-packages\anyio\pytest_plugin.py:14
  C:\Users\yury_\Downloads\project\ta-s307\.venv\Lib\site-packages\anyio\pytest_plugin.py:14: PytestRemovedIn10Warning: _pytest.python.CallSpec2 has been renamed to CallSpec.
  The CallSpec2 alias will be removed in pytest 10.
  Update imports to use CallSpec instead.
  See https://docs.pytest.org/en/stable/deprecations.html#callspec2-renamed
    from _pytest.python import CallSpec2

-- Docs: https://docs.pytest.org/en/stable/how-to/capture-warnings.html
=========================== short test summary info ===========================
FAILED orchestration/tests/test_container_refusals.py::test_a_nights_refused_app_is_told_once_and_named
FAILED orchestration/tests/test_container_refusals.py::test_the_next_run_and_another_credential_are_told
FAILED orchestration/tests/test_container_refusals.py::test_a_refusal_not_sent_is_told_by_the_next_fire
FAILED orchestration/tests/test_container_refusals.py::test_another_alarm_is_told_at_once_beside_a_told_refusal
FAILED orchestration/tests/test_container_refusals.py::test_an_alarm_first_seen_with_a_refusal_keeps_its_own_line
FAILED orchestration/tests/test_container_refusals.py::test_the_brief_names_the_cause_apart_from_other_failures
FAILED orchestration/tests/test_container_vocabulary.py::test_a29_sensor_has_only_log_reads_and_identity_get
FAILED orchestration/tests/test_container_vocabulary.py::test_image_copies_all_sensor_modules
8 failed, 2 passed, 1 warning in 2.76s
```

```text
=================================== ERRORS ====================================
____ ERROR collecting orchestration/tests/test_container_refusal_match.py _____
ImportError while importing test module 'C:\Users\yury_\Downloads\project\ta-s307\orchestration\tests\test_container_refusal_match.py'.
Hint: make sure your test modules/packages have valid Python names.
Traceback:
..\..\..\miniconda3\Lib\importlib\__init__.py:88: in import_module
    return _bootstrap._gcd_import(name[level:], package, level)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
orchestration\tests\test_container_refusal_match.py:13: in <module>
    from orchestration.container_refusals import open_refusals, refused_credentials
E   ModuleNotFoundError: No module named 'orchestration.container_refusals'
============================== warnings summary ===============================
.venv\Lib\site-packages\anyio\pytest_plugin.py:14
  C:\Users\yury_\Downloads\project\ta-s307\.venv\Lib\site-packages\anyio\pytest_plugin.py:14: PytestRemovedIn10Warning: _pytest.python.CallSpec2 has been renamed to CallSpec.
  The CallSpec2 alias will be removed in pytest 10.
  Update imports to use CallSpec instead.
  See https://docs.pytest.org/en/stable/deprecations.html#callspec2-renamed
    from _pytest.python import CallSpec2

-- Docs: https://docs.pytest.org/en/stable/how-to/capture-warnings.html
=========================== short test summary info ===========================
ERROR orchestration/tests/test_container_refusal_match.py
!!!!!!!!!!!!!!!!!!! Interrupted: 1 error during collection !!!!!!!!!!!!!!!!!!!!
1 warning, 1 error in 2.38s
```

**Proof — the green run:** exact four-file command in step 4; exit 0.

```text
............................                                             [100%]
============================== warnings summary ===============================
.venv\Lib\site-packages\anyio\pytest_plugin.py:14
  C:\Users\yury_\Downloads\project\ta-s307\.venv\Lib\site-packages\anyio\pytest_plugin.py:14: PytestRemovedIn10Warning: _pytest.python.CallSpec2 has been renamed to CallSpec.
  The CallSpec2 alias will be removed in pytest 10.
  Update imports to use CallSpec instead.
  See https://docs.pytest.org/en/stable/deprecations.html#callspec2-renamed
    from _pytest.python import CallSpec2

-- Docs: https://docs.pytest.org/en/stable/how-to/capture-warnings.html
28 passed, 1 warning in 3.13s

```

**Guards planted:** each on its named test, exit 1, restored before the next. Individual outputs are `../s307-evidence/break-1.txt` through `break-24.txt`.

```text
B1: test_a_nights_refused_app_is_told_once_and_named - RED (exit 1); restored with git checkout
B2: test_a_nights_refused_app_is_told_once_and_named - RED (exit 1); restored with git checkout
B3: test_the_next_run_and_another_credential_are_told - RED (exit 1); restored with git checkout
B4: test_the_next_run_and_another_credential_are_told - RED (exit 1); restored with git checkout
B5: test_every_other_alarm_keeps_its_own_cause - RED (exit 1); restored with git checkout
B6: test_every_other_alarm_keeps_its_own_cause - RED (exit 1); restored with git checkout
B7: test_every_other_alarm_keeps_its_own_cause - RED (exit 1); restored with git checkout
B8: test_every_other_alarm_keeps_its_own_cause - RED (exit 1); restored with git checkout
B9: test_every_other_alarm_keeps_its_own_cause - RED (exit 1); restored with git checkout
B10: test_a_refused_start_leaves_these_alarms - RED (exit 1); restored with git checkout
B11: test_every_other_alarm_keeps_its_own_cause - RED (exit 1); restored with git checkout
B12: test_only_an_open_dated_escalation_that_names_a_credential_counts - RED (exit 1); restored with git checkout
B13: test_only_an_open_dated_escalation_that_names_a_credential_counts - RED (exit 1); restored with git checkout
B14: test_the_latest_refusal_names_the_credentials - RED (exit 1); restored with git checkout
B15: test_a_nights_refused_app_is_told_once_and_named - RED (exit 1); restored with git checkout
B16: test_the_brief_names_the_cause_apart_from_other_failures - RED (exit 1); restored with git checkout
B17: test_a_nights_refused_app_is_told_once_and_named - RED (exit 1); restored with git checkout
B18: test_image_copies_all_sensor_modules - RED (exit 1); restored with git checkout
B19: test_every_fire_stays_inside_the_declared_capability - RED (exit 1); restored with git checkout
B20: test_every_other_alarm_keeps_its_own_cause - RED (exit 1); restored with git checkout
B21: test_a_refusal_not_sent_is_told_by_the_next_fire - RED (exit 1); restored with git checkout
B22: test_a_nights_refused_app_is_told_once_and_named - RED (exit 1); restored with git checkout
B23: test_a_nights_refused_app_is_told_once_and_named - RED (exit 1); restored with git checkout
B24: test_only_an_open_dated_escalation_that_names_a_credential_counts - RED (exit 1); restored with git checkout
```

**Module line counts:**

```text
orchestration/container_refusals.py: 132
orchestration/container_sensor.py: 187
orchestration/container_alarm_text.py: 189
orchestration/container_brief.py: 59
orchestration/container_sensor_guard.py: 162
orchestration/tests/container_refusal_helpers.py: 93
orchestration/tests/test_container_refusals.py: 151
orchestration/tests/test_container_refusal_match.py: 101
```

**`make ci`:** redirected directly to `C:/Users/yury_/Downloads/project/s307-evidence/make-ci.txt`, exit **2** (`make-ci.exit`); never measured through a pipe. Environment: `PYTHON_DOTENV_DISABLED=1`, `UV_NO_SYNC=1`, `UV_OFFLINE=1`, `PYTHONUTF8=1`; an external `PYTHONPATH` guard blocks audit entry and external Python sockets/DNS. Make probes of the exact audit recipe and pip-audit each exited 2 / child 86 before entry (`probe-audit.txt`, `probe-pip.txt`, re-proven after guard narrowing in `probe-audit-final.txt`, `probe-pip-final.txt`). No lock or sync command ran.

| Step | Verdict | Printed evidence / exit proof |
| --- | --- | --- |
| 1 ruff | PASS | `uv run ruff check . --output-format=github` completed silently; step 2 reached |
| 2 format | PASS | `1928 files already formatted` |
| 3 mypy | PASS | `Success: no issues found in 1351 source files` |
| 4 import-linter | PASS | `Contracts: 5 kept, 0 broken.` |
| 5 module size | PASS | recipe completed, existing WARN/LEGACY lines only; step 6 reached |
| 6 module header | PASS | `uv run python scripts/check_module_header.py kernel contracts agents orchestration surfaces scripts` completed silently; step 7 reached |
| 7 law coverage | PASS | `uv run python scripts/check_law_coverage.py` completed silently; step 8 reached |
| 8 PARAM/settings | PASS | recipe completed, existing envelope warnings only; step 9 reached |
| 9 sprint status | PASS | `docs_seen=313 SPEC=11 BUILT=0 MERGED=302 UNMAPPED=0 MISSING=0` (before final BUILT docs edit) |
| 10 tracker size | PASS | all trackers within limits; existing functionality-checks warning at 93% |
| 11 markdown links | PASS | `uv run python scripts/check_markdown_links.py` completed silently; step 12 reached |
| 12 version scheme | PASS | `uv run python scripts/check_version_scheme.py` completed silently; pytest reached |
| 13 pytest | PASS | exact totals and coverage below |
| 14 dependency audit | not done | blocked before entry, child 86, make exit 2; exact lines below |
| 15 detect-secrets | PASS separately | not reached by make after step 14; same recipe run separately, exit 0 (`security-final.txt`) |
| 16 untracked secrets | PASS separately | not reached by make after step 14; same recipe run separately, exit 0 (`security-final.txt`) |

```text
========= 5848 passed, 9 skipped, 2471 warnings in 742.78s (0:12:22) ==========
Required test coverage of 100.0% reached. Total coverage: 100.00%
uv run python scripts/check_dependency_audit.py
S307: dependency audit not done: network forbidden; blocked before audit entry.
make: *** [Makefile:60: ci] Error 86
```

Separately run remaining recipes, actual output:

```text
uv run pre-commit run detect-secrets --all-files
Detect secrets...........................................................Passed
DETECT_SECRETS_EXIT=0
uv run python scripts/check_untracked_secrets.py
detect-secrets (untracked): no untracked files to scan
UNTRACKED_SECRETS_EXIT=0
```

Initial separate detect-secrets was verified failing: the external guard matched an audit filename in the scanner's file arguments (child 86; `security.txt`). The guard was narrowed to the actual launched entry point, both audit probes remained blocked, and the successful retry above scanned all files. Repository code and tests did not change.

Final doc checks: sprint status, tracker size and Markdown links each exited 0 after the BUILT edits (`post-closeout-status.txt`, `post-closeout-tracker.txt`, `post-closeout-links.txt`). Printed status verdict:

```text
docs_seen=313 SPEC=10 BUILT=1 MERGED=302 UNMAPPED=0 MISSING=0
```

Full CI success is not claimed.

**`make gate-ran`:** not done; the planner's after push, which is forbidden in this build. Remote CI, CodeQL comparison, merge, F1 replay, deploy and F2 live proof are not done.

**Not met / verified failing:** Full `make ci` is verified failing (exit 2); dependency audit not done because network is forbidden. No other local gate remains failing. Remote and live steps are not done, as listed above.

---

## Return notes

- Red-count correction: 8 failed, 2 passed (not 7 / 3): adding the missing module to MODULES makes both the source-read test A29 and image-copy test fail, as well as R1-R6. Both are intentional missing-module failures; no existing expectation was changed. Appendix B supplies the module and image copy.
- Initial clean base: 0363c64a810016a568ed4753e20b735cbb994fd6; no network, sync, live graph, Azure or Telegram calls authorized.

- Count correction: Appendix B's new module is 132 stored lines, not the prose's 128; its blob is still exactly faaae546f73e0a9f02ab57f88d0606b547a999b4. Sensor 187 and alarm text 189 remain exact.
- Path correction: Appendix C B19's file is `orchestration/laws/dispatcher/laws.md`, not `orchestration/dispatcher/laws.md`; the intended CAP deletion went red on its named existing test, then was restored.
- Initial commit hooks caught annotations in the new tests, corrected before checkpoint and mutation proof. Successful checkpoint hooks include mypy, Markdown, detect-secrets and law coverage. No existing test expectation changed.
- The audit needs a network-enabled planner run; no substitute audit report was used. The external guard and evidence are outside the repo. Nothing changed in contracts, STATE, work-queue, design-log or other existing tests; no network, lock, sync, live graph, Azure or Telegram call was made.

---

## Closeout of the planner's prototype — measured 2026-12-19

Prototype `../proto-s307`, local branch `proto-s307` (never pushed), on `main` `5fb2f72e`, commit
`cc43d624`. Kit OneDrive `s307-2026-12-19/`.

- **Red**, the planner's tests on the unchanged code: R1 to R6 and
  `test_image_copies_all_sensor_modules`, **7 failed, 3 passed**; R1 shows the message as it is sent
  today, *Container alarm: 1 app, 3 kinds of failure*; M1 to M4 not collected
  (`No module named 'orchestration.container_refusals'`). With the module alone and the old `CAP`,
  `test_every_fire_stays_inside_the_declared_capability` is red on `Escalation`.
- **Green** on `cc43d624`: the two new files with `test_container_vocabulary.py` and
  `test_dispatcher_capability.py`, **28 passed**.
- **`make ci`** on `cc43d624` (redirected to kit `proto_make_ci_cc43d624.txt`): **exit 0, all 16 steps;
  5,848 passed, 9 skipped, 100.00 %**.
- **Breaks: 24 of 24 red** on `cc43d624`, each on its named test, the tree clean after (kit
  `s307_breaks_proto.txt`).
- **On the seven real nights** (kit `s307_replay.py`, `s307_replay_cc43d624.txt`): the recorded alarms
  and escalations of 2026-12-10 to 12-18, read from the live graph and replayed in memory read by
  read: **26 messages live, 10 replayed** (seven refusals, one a night; the three others as they were),
  483 alarms, **0 left untold**.
- **Dry run** in `../ta-s307` (`main` `5fb2f72e`, its venv synced by the planner with `uv sync --frozen`):
  Appendix B's block, cut from this spec as assembled, `git apply` exit 0; **0 of 12** blobs differ; with
  the planner's tests in place, **28 passed**; the tree clean after.

---

## Appendix B — the change, measured on the planner's prototype

12 files. Apply the block below with `git apply`; then `git hash-object` on each file must print:

```text
58f6807a849224000e172c5b3909aeae668d604e  docs/laws/INDEX.md
f0995f69436bac544db5d88b2ac7d0311f578481  docs/laws/ledger.md
51ff9311b67f6a4c566949915e7556ea11550520  orchestration/Dockerfile
5c2ed95e229d6262d1f8cea98590ca104b18dd0c  orchestration/container_alarm_text.py
5408dec076265ce7134ef81a6d0b66609403b268  orchestration/container_brief.py
faaae546f73e0a9f02ab57f88d0606b547a999b4  orchestration/container_refusals.py
8e63d16ae3801ad405026b05d6383c71a414cfb8  orchestration/container_sensor.py
f3bd7830a11503bfc50bec4f54b3e453628d1b4d  orchestration/container_sensor_guard.py
eba0c5693f73fdff8853824b5d348ed57d28eefd  orchestration/laws/dispatcher/laws.md
7517610c542eae8c897f06e217b6eedf12bf1ec7  orchestration/laws/dispatcher/test-plan.md
d8d699931ca54c0c60bcac68c19a764916d89748  pyproject.toml
47357686586ba2f12200528eec0b5dce7d1c7960  uv.lock
```

The block (`git diff` from `main` `5fb2f72e` to the prototype's `cc43d624`, these 12 files only; four backticks fence it, because the docs hold code blocks):

````diff
diff --git a/docs/laws/INDEX.md b/docs/laws/INDEX.md
index 79a906efb9798340c7c568d2d0a98c467156e08f..58f6807a849224000e172c5b3909aeae668d604e 100644
--- a/docs/laws/INDEX.md
+++ b/docs/laws/INDEX.md
@@ -52,7 +52,7 @@ Each agent's law files live at `agents/<name>/laws/`:
 | curator | ✅ LOCKED v1.1 (S205) | 23 / 47 | S205 rewrites and proves `CUR-TYP-01`; counters are clauses proven / clauses declared |
 | researcher | ✅ LOCKED v1.2 (DL-203) | 20 / 43 | DL-203 reconciles `PARAM` only; S205 rewrites and proves `RES-TYP-01`; counters are clauses proven / clauses declared |
 | master | ✅ LOCKED v1.12 (S277, DL-289) | 33 / 58 | S277 (DL-289 amendment 4) re-proves every-candidate probing, later proven fallback/key handover, refusal and unanswered pass-over, and recorded llm_fallbacks; no clause added. S276 (DL-289 amendment 1) adds and proves MST-OUT-05, MST-NEV-08 and MST-FAIL-08; amended MST-OUT-04, MST-NEV-07 and MST-OBS-04 re-proven for ordered candidate choice, key containment and recorded passed-over outcomes. Before that S272 (DL-297) adds and proves MST-TRG-03, MST-ORD-04 and MST-OBS-05 and proves amended MST-OUT-03; DRIFT-113 corrected, recovery at boot not built; before that S262 (DL-282) amends and re-proves `MST-OUT-04` for selected-vendor readiness and adds and proves `MST-NEV-07` for validated probe/key selection; DRIFT-105 corrected; before that S251 adds and proves `MST-FAIL-07` (the start-up refusal of an unhonourable remediation mode; remediation outside the constitution until DL-36 C/D; DRIFT-059); S244 amends and proves `MST-TRG-01`/`MST-ORD-02`, re-proves `MST-STA-02`/`MST-IDM-01`, and adds and proves `MST-IDM-03` (boot-id replay), `MST-ORD-03` (concurrent EHLO) and `MST-FAIL-06` (loud budget exhaustion), DRIFT-091; S232 adds and proves `MST-DEP-05` (substrate-only imports) and corrects `MST-NEV-01`/`MST-SEC-03`/`MST-DEP-03` to name the pack data actually consulted; DL-203 reconciles `PARAM` only; S217 adds and proves `MST-OUT-04` whole-fleet readiness and `MST-FAIL-05` classification; S205 rewrites and proves `MST-TYP-01`; S188 adds and proves credential-test handover guards; RSA/Key Vault clauses deferred S74; S204 gives every clause a row and makes rowless clauses a hard gate |
-| dispatcher | ✅ LOCKED v1.15 (S304, S302, DL-341, DL-338) | 69 / 72 | S304 (DL-341) amends DSP-SEC-05: every ARM call is labelled `application/json` (unlabelled, ARM refused all 16 stops 415 on 2026-12-07). S302 (DL-338) adds and proves DSP-IDN-07, DSP-TRG-08, DSP-NEV-06, DSP-FAIL-07, DSP-SEC-05, DSP-DEP-03 and DSP-OBS-07 (the fleet's apps are stopped once the night's run has its Snapshot and started again after the window, as the job's identity holding read, start and stop on the resource group only; a failure is one Fault and never changes the fire), and amends the purpose line, DSP-IDN-03, DSP-SEC-03, DSP-DEP-01, DSP-OBS-05 and CAP. S301 (DL-337) adds and proves DSP-TRG-07 (status fires are the job `status-cron`, every five minutes all day, at most 240 s), DSP-SEC-04 (the job holds the graph and the bot only) and DSP-DEP-02 (every deploy path keeps it). S300 (DL-336) adds and proves the status reader's eight clauses (DSP-IDN-06, DSP-IN-06, DSP-TRG-06, DSP-OUT-11, DSP-NEV-05, DSP-IDM-05, DSP-FAIL-06, DSP-OBS-06: the operator's `/status` answered once, to the operator's chat only, with the newest scheduled run's brief) and amends the purpose line, DSP-IDN-03, DSP-SEC-02, DSP-DEP-01 and CAP. S298 (DL-334) adds and proves DSP-OBS-05 (every fire leaves one `DispatchFire` record of what it did, after its dispatch and before the sensor) and DSP-FAIL-05 (a record that cannot be written is one Fault and one line, never a change to the fire), and amends the purpose line, DSP-IDN-03's scope and CAP. S297 (DL-333) amends and re-proves DSP-FAIL-01 (a refused send's fault names Telegram's own reason as one word, and no later step replaces the first failure's word) and DSP-OUT-05 (the held-run notice promises no answer cadence); no clause added; count unchanged. S296 (DL-332) adds and proves DSP-TRG-05 (a held fire stays on the operator's bot until 30 s before the next tick and acts on a press at once) and DSP-PERF-02 (a press acknowledged within seconds), and amends DSP-STA-02, DSP-OBS-04 and CAP (`wait_answer`). S287 (DL-311) adds and proves DSP-OUT-10 (the brief's book lines: the held names past their declared target and the forecast's odds, from the active Positions and the session's held claims read by key), amends DSP-DEP-01 and CAP for the Position and BarrierForecast reads, and moves DSP-OUT-09 back under Outputs. S285 (DL-309) adds and proves DSP-NEV-04 (a placed run is never held again) and DSP-OBS-04 (each fire's line says what it did), amends DSP-TRG-01 and DSP-PERF-01 (the last placing fire is the 23:10 tick) and DSP-IDM-02, and proves DSP-TYP-01 with the fourth action, `already-placed`. S278 (DL-301 amendment 7) amends and re-proves DSP-IN-05 for named platform failures, unknown warnings except the five measured deploy/wake by-products, and the platform's own safe why; A31-A37 also re-prove DSP-IDM-04 and DSP-OUT-07. No clause added; count unchanged. S277 (DL-289 amendment 4) re-proves DSP-OUT-09 with activation parts before the runs switch lines; no clause added. S276 (DL-289 amendment 1) adds and proves DSP-OUT-09 for the brief LLM line; DSP-DEP-01 and CAP include recent AgentInstance reads, dependency envelope still gray. Before that S275 (DL-301 amendments 1 and 2) adds and proves the ten sensor clauses; A1–A30 pass and all 35 specified breaks turn a builder test red, then restore. S251 names the daily brief in the purpose line and `DSP-IDN-03` (DRIFT-077); Component book under `orchestration/laws/dispatcher/`; scheduled placement, the human-hold loop and the daily brief (S234, DL-230/DL-231); `orchestration.dispatcher.Dispatcher` named out of scope by DL-221; closes DRIFT-068 and DRIFT-069 |
+| dispatcher | ✅ LOCKED v1.16 (S307, S304, S302, DL-347, DL-341, DL-338) | 70 / 73 | S307 (DL-347) adds and proves DSP-IDM-06 (a crash loop whose cause the master has escalated is told once a run, under that cause; every other alarm at once as before), and amends DSP-IDN-05, DSP-OUT-07, DSP-OUT-08, DSP-IDM-04, DSP-DEP-01, DSP-OBS-03 and CAP (`Escalation` read). S304 (DL-341) amends DSP-SEC-05: every ARM call is labelled `application/json` (unlabelled, ARM refused all 16 stops 415 on 2026-12-07). S302 (DL-338) adds and proves DSP-IDN-07, DSP-TRG-08, DSP-NEV-06, DSP-FAIL-07, DSP-SEC-05, DSP-DEP-03 and DSP-OBS-07 (the fleet's apps are stopped once the night's run has its Snapshot and started again after the window, as the job's identity holding read, start and stop on the resource group only; a failure is one Fault and never changes the fire), and amends the purpose line, DSP-IDN-03, DSP-SEC-03, DSP-DEP-01, DSP-OBS-05 and CAP. S301 (DL-337) adds and proves DSP-TRG-07 (status fires are the job `status-cron`, every five minutes all day, at most 240 s), DSP-SEC-04 (the job holds the graph and the bot only) and DSP-DEP-02 (every deploy path keeps it). S300 (DL-336) adds and proves the status reader's eight clauses (DSP-IDN-06, DSP-IN-06, DSP-TRG-06, DSP-OUT-11, DSP-NEV-05, DSP-IDM-05, DSP-FAIL-06, DSP-OBS-06: the operator's `/status` answered once, to the operator's chat only, with the newest scheduled run's brief) and amends the purpose line, DSP-IDN-03, DSP-SEC-02, DSP-DEP-01 and CAP. S298 (DL-334) adds and proves DSP-OBS-05 (every fire leaves one `DispatchFire` record of what it did, after its dispatch and before the sensor) and DSP-FAIL-05 (a record that cannot be written is one Fault and one line, never a change to the fire), and amends the purpose line, DSP-IDN-03's scope and CAP. S297 (DL-333) amends and re-proves DSP-FAIL-01 (a refused send's fault names Telegram's own reason as one word, and no later step replaces the first failure's word) and DSP-OUT-05 (the held-run notice promises no answer cadence); no clause added; count unchanged. S296 (DL-332) adds and proves DSP-TRG-05 (a held fire stays on the operator's bot until 30 s before the next tick and acts on a press at once) and DSP-PERF-02 (a press acknowledged within seconds), and amends DSP-STA-02, DSP-OBS-04 and CAP (`wait_answer`). S287 (DL-311) adds and proves DSP-OUT-10 (the brief's book lines: the held names past their declared target and the forecast's odds, from the active Positions and the session's held claims read by key), amends DSP-DEP-01 and CAP for the Position and BarrierForecast reads, and moves DSP-OUT-09 back under Outputs. S285 (DL-309) adds and proves DSP-NEV-04 (a placed run is never held again) and DSP-OBS-04 (each fire's line says what it did), amends DSP-TRG-01 and DSP-PERF-01 (the last placing fire is the 23:10 tick) and DSP-IDM-02, and proves DSP-TYP-01 with the fourth action, `already-placed`. S278 (DL-301 amendment 7) amends and re-proves DSP-IN-05 for named platform failures, unknown warnings except the five measured deploy/wake by-products, and the platform's own safe why; A31-A37 also re-prove DSP-IDM-04 and DSP-OUT-07. No clause added; count unchanged. S277 (DL-289 amendment 4) re-proves DSP-OUT-09 with activation parts before the runs switch lines; no clause added. S276 (DL-289 amendment 1) adds and proves DSP-OUT-09 for the brief LLM line; DSP-DEP-01 and CAP include recent AgentInstance reads, dependency envelope still gray. Before that S275 (DL-301 amendments 1 and 2) adds and proves the ten sensor clauses; A1–A30 pass and all 35 specified breaks turn a builder test red, then restore. S251 names the daily brief in the purpose line and `DSP-IDN-03` (DRIFT-077); Component book under `orchestration/laws/dispatcher/`; scheduled placement, the human-hold loop and the daily brief (S234, DL-230/DL-231); `orchestration.dispatcher.Dispatcher` named out of scope by DL-221; closes DRIFT-068 and DRIFT-069 |
 | surfaces | ✅ LOCKED v1.10 (S298, S287, S274, S270, S267, S263, S262, S251, S236, S229, S228) | 33 / 40 | S298 (DL-334) adds and proves `SRF-OUT-10` (the fleet panel's cron stage reads the run's dispatcher fires: how many, the one that placed it in the operator's time, how many failed); before that S287 (DL-311) adds and proves `SRF-OUT-09` (the selected run's book panel: the brief's book lines and a row per held name, the likeliest to reach its stop first leading) and aligns the test-plan's status line; before that S274 (DL-300) reconciles `PARAM` only: `master_window_start_utc` is 22:00, the master's live wake (DL-294 amendment 1); no clause changes; before that S270 (DL-295) reconciles `PARAM` only: `window_end_utc` is 23:30 and the new `window_days_utc` is 1-5, the operator's wake window (DL-294); no clause changes; before that S267 (DL-288) adds and proves `SRF-DEP-04`: complete-tag evidence from every attempt of a successful image-build run, latest first and earlier attempts newest first, with main-history and unreadable-evidence guards; DRIFT-111 corrected; before that S263 (DL-284) amends and re-proves `SRF-DEP-03` for model-family disconnection and its start-up reason; before that S262 (DL-282) adds and proves `SRF-DEP-03`: dashboard chat binds only through its selected provider and disconnects for absent keys, unknown providers and either vendor configuration error; DRIFT-105 corrected; before that S251 narrows `SRF-OUT-03` (quick asks write no audit fact; DRIFT-078); Component book under `surfaces/laws/`; dashboard, CLI, MCP, chat and operator-intent write boundaries; S236 adds and proves `SRF-OUT-08` (the unattended scorecard) and the `scorecard` tool, and files DRIFT-078; selected-run scoping cites corrected DRIFT-022 |

 See [ledger.md](ledger.md) for the canonical version of this table.
diff --git a/docs/laws/ledger.md b/docs/laws/ledger.md
index eb3f8fc46f956906fa1c444da85928816a578b9c..f0995f69436bac544db5d88b2ac7d0311f578481 100644
--- a/docs/laws/ledger.md
+++ b/docs/laws/ledger.md
@@ -49,7 +49,7 @@ and torn down to zero. Historical Neo4j rows remain valid evidence for the pre-S
 | operator | ✅ v1.10 (LOCKED) | 20 / 51 | 🟨 partial — **20 of 51 clauses proven** after S269 (DL-292) rewords and re-proves `OPR-FAIL-02`: only text, a number or a boolean is a value; `null`, lists and objects are omitted from required and optional parameters, so missing required values are refused with the existing sentence and audit, while scalar text and blank-text behavior are unchanged; DRIFT-112 corrected; no clause added; before that S268 (DL-290) rewords and re-proves `OPR-FAIL-02`: an intent of no known family, or lacking a parameter its family requires under any accepted name, is refused before its audit, which reads `refused`, and no `Intent` is written; the prompt states each family's parameter names; DRIFT-109 corrected; no clause added; before that S265 (DL-286) rewords and re-proves `OPR-FAIL-01`: failed requests are audited on both capabilities, one operator fault and one plain reason, no grammar or error text in graph; malformed JSON is a fault-free refusal; DRIFT-107/108 corrected; no clause added; before that S264 (DL-285) re-proves `OPR-STA-03` for vendor stop reasons and billed counts on both reply paths and adds/proves `OPR-FAIL-04` for audited, fault-free cut-offs with one sentence and explicit grammar preserved; DRIFT-106 corrected; before that S263 (DL-284) amends and re-proves `OPR-DEP-01` for provider effort resolution and pre-call model-family refusal; PARAM effort and CAP reconciled; before that S262 (DL-282) amends and re-proves `OPR-DEP-01` for the selected vendor, model resolution and no fallback; PARAM reconciled; before that S256 (DL-272) rewrites and proves `OPR-IDM-02`: duplicate commands share audit/intent while every model call has its own row; DRIFT-104 corrected; S222 proves `OPR-SEC-01` key containment and `OPR-DEP-01` Anthropic-only dependency; S205 rewrites and proves `OPR-TYP-01`; 31 have a gray row |
 | supervisor | ✅ v1.3 (LOCKED) | 23 / 48 | 🟨 partial — **23 of 48 clauses proven** after S251 (DL-260) declares the divergence-family exception in `SUP-IDN-02` (DRIFT-094) and proves `SUP-OBS-02` on its real sources (live `Fault` incidents, unresolved critical Flags; DRIFT-076); v1.2 (DL-225) was never reflected here and is now; after S205 rewrites and proves `SUP-TYP-01`; S179 proves append-only `FaultResolution` retirement (`SUP-OBS-03`); 26 have a gray row |
 | master | ✅ v1.12 (LOCKED) | 33 / 58 | S277 (DL-289 amendment 4) re-proves every-candidate probing, later proven fallback/key handover, refusal and unanswered pass-over, and recorded llm_fallbacks; no clause added. S276 (DL-289 amendment 1) adds and proves MST-OUT-05, MST-NEV-08 and MST-FAIL-08; amended MST-OUT-04, MST-NEV-07 and MST-OBS-04 re-proven for ordered candidate choice, key containment and recorded passed-over outcomes. 🟨 partial — **33 of 58 clauses proven** after S272 (DL-297) adds and proves MST-TRG-03, MST-ORD-04 and MST-OBS-05 and proves amended MST-OUT-03; DRIFT-113 corrected, recovery at boot not built; before that S262 (DL-282) amends and re-proves `MST-OUT-04` for selected-vendor readiness and adds and proves `MST-NEV-07` for validated probe/key selection; DRIFT-105 corrected; before that S251 (DL-260) adds and proves `MST-FAIL-07`: master refuses to start in a remediation mode it cannot honour; attempting remediation is stated outside the constitution until DL-36 Pieces C/D (DRIFT-059); after S244 amends and proves `MST-TRG-01` (`POST /ehlo`, the agent's bounded resend with one boot id) and `MST-ORD-02` (master may be asleep or busy), re-proves `MST-STA-02`/`MST-IDM-01` on their amended text, and adds and proves `MST-IDM-03` (a repeated boot id replays), `MST-ORD-03` (concurrent EHLO service) and `MST-FAIL-06` (a spent budget exits loud); S232 adds and proves `MST-DEP-05` (substrate-only imports) and corrects `MST-NEV-01`/`MST-SEC-03`/`MST-DEP-03` to name the pack data actually consulted; S217 adds and proves `MST-OUT-04` whole-fleet readiness and `MST-FAIL-05` classification; S205 rewrites and proves `MST-TYP-01`; S188 adds and proves credential-test handover guards; S204 gives every clause a row and promotes missing rows to a hard gate · RSA signing + Key Vault + integration clauses deferred (S73/S74) |
-| dispatcher | ✅ v1.15 (LOCKED) | 69 / 72 | S304 (DL-341) amends DSP-SEC-05: every ARM call is labelled `application/json` (unlabelled, ARM refused all 16 stops 415 on 2026-12-07). S302 (DL-338) adds and proves DSP-IDN-07, DSP-TRG-08, DSP-NEV-06, DSP-FAIL-07, DSP-SEC-05, DSP-DEP-03 and DSP-OBS-07 (the fleet's apps are stopped once the night's run has its Snapshot and started again after the window, as the job's identity holding read, start and stop on the resource group only; a failure is one Fault and never changes the fire), and amends the purpose line, DSP-IDN-03, DSP-SEC-03, DSP-DEP-01, DSP-OBS-05 and CAP. S301 (DL-337) adds and proves DSP-TRG-07 (status fires are the job `status-cron`, every five minutes all day, at most 240 s), DSP-SEC-04 (the job holds the graph and the bot only) and DSP-DEP-02 (every deploy path keeps it). S300 (DL-336) adds and proves the status reader's eight clauses, DSP-IDN-06, DSP-IN-06, DSP-TRG-06, DSP-OUT-11, DSP-NEV-05, DSP-IDM-05, DSP-FAIL-06 and DSP-OBS-06 (the operator's `/status` answered once, to the operator's chat only, with the newest scheduled run's brief as it reads now), and amends the purpose line, DSP-IDN-03, DSP-SEC-02, DSP-DEP-01 and CAP. S298 (DL-334) adds and proves DSP-OBS-05 (every fire leaves one `DispatchFire` record of what it did, after its dispatch and before the sensor) and DSP-FAIL-05 (a record that cannot be written is one Fault and one line, never a change to the fire), and amends the purpose line, DSP-IDN-03's scope and CAP. S297 (DL-333) amends and re-proves DSP-FAIL-01 (a refused send's fault names Telegram's own reason as one word, and no later step replaces the first failure's word) and DSP-OUT-05 (the held-run notice promises no answer cadence); no clause added; count unchanged. S296 (DL-332) adds and proves DSP-TRG-05 (a held fire stays on the operator's bot until 30 s before the next tick and acts on a press at once) and DSP-PERF-02 (a press acknowledged within seconds), and amends DSP-STA-02, DSP-OBS-04 and CAP (`wait_answer`). S287 (DL-311) adds and proves DSP-OUT-10 (the brief's book lines: the held names past their declared target and the forecast's odds, from the active Positions and the session's held claims read by key), amends DSP-DEP-01 and CAP for the Position and BarrierForecast reads, and moves DSP-OUT-09 back under Outputs. S285 (DL-309) adds and proves DSP-NEV-04 (a placed run is never held again) and DSP-OBS-04 (each fire's line says what it did), amends DSP-TRG-01 and DSP-PERF-01 (the last placing fire is the 23:10 tick) and DSP-IDM-02, and proves DSP-TYP-01 with the fourth action, `already-placed`. S278 (DL-301 amendment 7) amends and re-proves DSP-IN-05 for named platform failures, unknown warnings except the five measured deploy/wake by-products, and the platform's own safe why; A31-A37 also re-prove DSP-IDM-04 and DSP-OUT-07. No clause added; count unchanged. S277 (DL-289 amendment 4) re-proves DSP-OUT-09 with activation parts before the runs switch lines; no clause added. S276 (DL-289 amendment 1) adds and proves DSP-OUT-09 for the brief LLM line; DSP-DEP-01 and CAP include recent AgentInstance reads, dependency envelope still gray. S275 (DL-301 amendments 1 and 2) adds and proves the ten sensor clauses; A1–A30 pass and all 35 specified breaks turn a builder test red, then restore. 🟨 partial — **51 of 54 clauses proven**; S251 names the daily brief in the purpose line and `DSP-IDN-03`'s scope (DRIFT-077), count unchanged; after S234 adds and proves the daily brief (`DSP-IDN-04`, `DSP-TRG-03`, `DSP-OUT-06`, `DSP-IDM-03`, `DSP-SEC-02`, `DSP-FAIL-03`) and proves `DSP-SEC-01` across every port operation; `DSP-DEP-01` amended and still gray (partial: `CAP` conformance). S229 covered scheduled run placement, readiness holds, degraded placement, human answers and notices; names `orchestration.dispatcher.Dispatcher` out of scope by DL-221; closes DRIFT-068 and DRIFT-069. |
+| dispatcher | ✅ v1.16 (LOCKED) | 70 / 73 | S307 (DL-347) adds and proves DSP-IDM-06 (a crash loop whose cause the master has escalated is told once a run, under that cause; every other alarm at once as before), and amends DSP-IDN-05, DSP-OUT-07, DSP-OUT-08, DSP-IDM-04, DSP-DEP-01, DSP-OBS-03 and CAP (`Escalation` read). S304 (DL-341) amends DSP-SEC-05: every ARM call is labelled `application/json` (unlabelled, ARM refused all 16 stops 415 on 2026-12-07). S302 (DL-338) adds and proves DSP-IDN-07, DSP-TRG-08, DSP-NEV-06, DSP-FAIL-07, DSP-SEC-05, DSP-DEP-03 and DSP-OBS-07 (the fleet's apps are stopped once the night's run has its Snapshot and started again after the window, as the job's identity holding read, start and stop on the resource group only; a failure is one Fault and never changes the fire), and amends the purpose line, DSP-IDN-03, DSP-SEC-03, DSP-DEP-01, DSP-OBS-05 and CAP. S301 (DL-337) adds and proves DSP-TRG-07 (status fires are the job `status-cron`, every five minutes all day, at most 240 s), DSP-SEC-04 (the job holds the graph and the bot only) and DSP-DEP-02 (every deploy path keeps it). S300 (DL-336) adds and proves the status reader's eight clauses, DSP-IDN-06, DSP-IN-06, DSP-TRG-06, DSP-OUT-11, DSP-NEV-05, DSP-IDM-05, DSP-FAIL-06 and DSP-OBS-06 (the operator's `/status` answered once, to the operator's chat only, with the newest scheduled run's brief as it reads now), and amends the purpose line, DSP-IDN-03, DSP-SEC-02, DSP-DEP-01 and CAP. S298 (DL-334) adds and proves DSP-OBS-05 (every fire leaves one `DispatchFire` record of what it did, after its dispatch and before the sensor) and DSP-FAIL-05 (a record that cannot be written is one Fault and one line, never a change to the fire), and amends the purpose line, DSP-IDN-03's scope and CAP. S297 (DL-333) amends and re-proves DSP-FAIL-01 (a refused send's fault names Telegram's own reason as one word, and no later step replaces the first failure's word) and DSP-OUT-05 (the held-run notice promises no answer cadence); no clause added; count unchanged. S296 (DL-332) adds and proves DSP-TRG-05 (a held fire stays on the operator's bot until 30 s before the next tick and acts on a press at once) and DSP-PERF-02 (a press acknowledged within seconds), and amends DSP-STA-02, DSP-OBS-04 and CAP (`wait_answer`). S287 (DL-311) adds and proves DSP-OUT-10 (the brief's book lines: the held names past their declared target and the forecast's odds, from the active Positions and the session's held claims read by key), amends DSP-DEP-01 and CAP for the Position and BarrierForecast reads, and moves DSP-OUT-09 back under Outputs. S285 (DL-309) adds and proves DSP-NEV-04 (a placed run is never held again) and DSP-OBS-04 (each fire's line says what it did), amends DSP-TRG-01 and DSP-PERF-01 (the last placing fire is the 23:10 tick) and DSP-IDM-02, and proves DSP-TYP-01 with the fourth action, `already-placed`. S278 (DL-301 amendment 7) amends and re-proves DSP-IN-05 for named platform failures, unknown warnings except the five measured deploy/wake by-products, and the platform's own safe why; A31-A37 also re-prove DSP-IDM-04 and DSP-OUT-07. No clause added; count unchanged. S277 (DL-289 amendment 4) re-proves DSP-OUT-09 with activation parts before the runs switch lines; no clause added. S276 (DL-289 amendment 1) adds and proves DSP-OUT-09 for the brief LLM line; DSP-DEP-01 and CAP include recent AgentInstance reads, dependency envelope still gray. S275 (DL-301 amendments 1 and 2) adds and proves the ten sensor clauses; A1–A30 pass and all 35 specified breaks turn a builder test red, then restore. 🟨 partial — **51 of 54 clauses proven**; S251 names the daily brief in the purpose line and `DSP-IDN-03`'s scope (DRIFT-077), count unchanged; after S234 adds and proves the daily brief (`DSP-IDN-04`, `DSP-TRG-03`, `DSP-OUT-06`, `DSP-IDM-03`, `DSP-SEC-02`, `DSP-FAIL-03`) and proves `DSP-SEC-01` across every port operation; `DSP-DEP-01` amended and still gray (partial: `CAP` conformance). S229 covered scheduled run placement, readiness holds, degraded placement, human answers and notices; names `orchestration.dispatcher.Dispatcher` out of scope by DL-221; closes DRIFT-068 and DRIFT-069. |
 | surfaces | ✅ v1.10 (LOCKED) | 33 / 40 | 🟨 partial — **33 of 40 clauses proven**; S298 (DL-334) adds and proves `SRF-OUT-10` (the fleet panel's cron stage reads the run's dispatcher fires: how many, the one that placed it in the operator's time, how many failed); before that S287 (DL-311) adds and proves `SRF-OUT-09` (the selected run's book panel: the brief's book lines and a row per held name, the likeliest to reach its stop first leading) and aligns the test-plan's status line; before that S274 (DL-300) reconciles `PARAM` only: `master_window_start_utc` is 22:00, the master's live wake (DL-294 amendment 1); no clause changes; before that S270 (DL-295) reconciles `PARAM` only: `window_end_utc` is 23:30 and the new `window_days_utc` is 1-5, the operator's wake window (DL-294); no clause changes; before that S267 (DL-288) adds and proves `SRF-DEP-04`: complete-tag evidence from every attempt of a successful image-build run, latest first and earlier attempts newest first, with main-history and unreadable-evidence guards; DRIFT-111 corrected; before that S263 (DL-284) amends and re-proves `SRF-DEP-03` for model-family disconnection and its start-up reason; before that S262 (DL-282) adds and proves `SRF-DEP-03`: dashboard chat binds only through its selected provider and disconnects for absent keys, unknown providers and either vendor configuration error; DRIFT-105 corrected; before that S251 narrows `SRF-OUT-03` to model-composed answers and names the quick asks as graph reads that write no audit fact (DRIFT-078), count unchanged; after S236 adds and proves `SRF-OUT-08` (the unattended vital and the `scorecard` answer: G1, G3 and two clocks from the acceptance gate's verdict and the records human actions leave) and lists `scorecard` in `SRF-TRG-02`; DRIFT-078 is filed for `SRF-OUT-03`'s silence on the quick asks. S228 added and proved `SRF-OUT-07` (28 of 35); S229 authored the book (27 of 34). Covers dashboard, CLI, MCP, chat and operator-intent write boundaries; selected-run scoping cites DRIFT-022 as already corrected. |

 *2026-09-23 — [DL-203](../design-log.md) (work-queue item 33) amended nine of these laws in
diff --git a/orchestration/Dockerfile b/orchestration/Dockerfile
index 773056b274f563fa805f47a375d17d04a81d8707..51ff9311b67f6a4c566949915e7556ea11550520 100644
--- a/orchestration/Dockerfile
+++ b/orchestration/Dockerfile
@@ -75,6 +75,7 @@ COPY orchestration/container_events.py orchestration/container_events.py
 COPY orchestration/container_lines.py orchestration/container_lines.py
 COPY orchestration/container_logs.py orchestration/container_logs.py
 COPY orchestration/container_queries.py orchestration/container_queries.py
+COPY orchestration/container_refusals.py orchestration/container_refusals.py
 COPY orchestration/container_sensor.py orchestration/container_sensor.py
 COPY orchestration/container_sensor_graph.py orchestration/container_sensor_graph.py
 COPY orchestration/container_sensor_guard.py orchestration/container_sensor_guard.py
diff --git a/orchestration/container_alarm_text.py b/orchestration/container_alarm_text.py
index 832df2da8a18a0ed9515925b545c8a00f6e0794b..5c2ed95e229d6262d1f8cea98590ca104b18dd0c 100644
--- a/orchestration/container_alarm_text.py
+++ b/orchestration/container_alarm_text.py
@@ -54,7 +54,7 @@ BRIEF_GROUPS = 3

 @dataclass(frozen=True)
 class AlarmGroup:
-    """Events of one kind and exit code: their apps, count, latest time and why."""
+    """Events of one kind and exit code, or of one named cause: apps, count, why."""

     kind: str
     exit_code: int | None
@@ -63,19 +63,24 @@ class AlarmGroup:
     last: datetime
     why: str
     why_app: str = ""
+    words: str = ""  # a cause the sensor named, in place of the kind's own words


 def group_events(facts: Iterable[Mapping[str, object]]) -> list[AlarmGroup]:
-    """Group event properties by kind and exit code; the newest group first."""
-    buckets: dict[tuple[str, int | None], list[Mapping[str, object]]] = {}
+    """Group event properties by kind and exit code, or by words; the newest first."""
+    buckets: dict[tuple[str, int | None, str], list[Mapping[str, object]]] = {}
     for fact in facts:
-        buckets.setdefault((str(fact.get("kind", "")), _code(fact)), []).append(fact)
+        words = str(fact.get("words", ""))
+        kind = ("", None) if words else (str(fact.get("kind", "")), _code(fact))
+        buckets.setdefault((*kind, words), []).append(fact)
     groups = [_group(key, items) for key, items in buckets.items()]
     return sorted(groups, key=lambda item: (-item.last.timestamp(), item.kind))


 def kind_words(group: AlarmGroup) -> str:
     """Say what happened, in the operator's words."""
+    if group.words:
+        return group.words
     if group.kind == EXIT_ERROR:
         if group.exit_code is None:
             return "exited with an error"
@@ -122,7 +127,7 @@ def brief_summary(groups: Sequence[AlarmGroup]) -> str:


 def _group(
-    key: tuple[str, int | None], items: list[Mapping[str, object]]
+    key: tuple[str, int | None, str], items: list[Mapping[str, object]]
 ) -> AlarmGroup:
     # One replica's repeats arrive as rows with a rising count: take its highest.
     peaks: dict[tuple[str, str, str], int] = {}
@@ -144,6 +149,7 @@ def _group(
         last=_moment(ordered[-1]),
         why=str(latest.get("error_line", "")),
         why_app=str(latest.get("app", "")),
+        words=key[2],
     )


diff --git a/orchestration/container_brief.py b/orchestration/container_brief.py
index 6b5408d10a4e2f6113e02bc990e6b8949956a684..5408dec076265ce7134ef81a6d0b66609403b268 100644
--- a/orchestration/container_brief.py
+++ b/orchestration/container_brief.py
@@ -14,6 +14,7 @@ from datetime import timedelta
 from typing import TYPE_CHECKING

 from orchestration.container_alarm_text import brief_summary, group_events
+from orchestration.container_refusals import open_refusals, worded
 from orchestration.container_sensor_graph import CONTAINER_EVENT, READ_OK, SENSOR_READ
 from orchestration.daily_brief_fills import parse_instant
 from orchestration.daily_brief_text import local_stamp
@@ -52,7 +53,7 @@ def container_line(graph: GraphStore, *, now: datetime, timezone: str) -> str |
     ]
     if not recorded:
         return "Containers: no alarm in 24 hours"
-    groups = group_events(recorded)
+    groups = group_events(worded(recorded, open_refusals(graph)))
     total = sum(group.times for group in groups)
     noun = "alarm" if total == 1 else "alarms"
     return f"Containers: {total} {noun} in 24 hours: {brief_summary(groups)}"
diff --git a/orchestration/container_refusals.py b/orchestration/container_refusals.py
new file mode 100644
index 0000000000000000000000000000000000000000..faaae546f73e0a9f02ab57f88d0606b547a999b4
--- /dev/null
+++ b/orchestration/container_refusals.py
@@ -0,0 +1,132 @@
+"""The crash loop of an app the master refused: one kind of failure, told once a run.
+
+Agent: orchestration
+Role: find the alarms an open credential escalation explains, word them as one kind
+    of failure, and join the repeats to the read that told this run's first (DL-347).
+External I/O: reads the injected GraphStore; adds `TOLD` edges to it.
+
+The master refuses an app whose required credential fails its test, writes one
+`Escalation` per attempt and answers 422. The app exits, and the platform restarts it
+for as long as the fleet is up. Every restart is the same fact, so the operator is
+told of it once a run, under its cause. An alarm this module cannot tie to a refusal
+is left exactly as it was.
+"""
+
+from __future__ import annotations
+
+from datetime import UTC, timedelta
+from typing import TYPE_CHECKING
+
+from orchestration.container_events import EXIT_ERROR, PROVISION_FAILED, START_FAILED
+from orchestration.container_sensor_graph import SENSOR_READ, TOLD
+from orchestration.daily_brief_fills import parse_instant
+
+if TYPE_CHECKING:
+    from collections.abc import Mapping, Sequence
+    from datetime import datetime
+
+    from kernel import GraphStore, Node
+
+    Refusals = dict[str, list[tuple[datetime, str]]]
+
+ESCALATION = "Escalation"
+# A restart waits at most five minutes: 457 of 457 crash alarms came at most 295 s after
+# their app's latest refusal (2026-12-10 to 12-18).
+REFUSAL_WINDOW = timedelta(minutes=10)
+REFUSED_ANSWER = "HTTP Error 422"  # the master's answer, as the app's last line has it
+_RESTARTED = "Persistent Failure to start container"  # an image-pull failure says more
+_REFUSED_EXIT = 1
+TOLD_ONCE = "the master has escalated it; its restarts are not told again this run"
+
+
+def open_refusals(graph: GraphStore) -> Refusals:
+    """Return each app's refused activations still open: when, and which credentials."""
+    found: Refusals = {}
+    for node in graph.list_nodes(ESCALATION):
+        at = parse_instant(node.props.get("created_at"))
+        failed = node.props.get("failed_credentials")
+        if at is None or not isinstance(failed, list | tuple) or not failed:
+            continue
+        if node.props.get("resolution_status") == "resolved":
+            continue
+        app = str(node.props.get("agent_type", "")).replace("_", "-")
+        names = ", ".join(sorted(str(name) for name in failed))
+        found.setdefault(app, []).append((at, names))
+    return found
+
+
+def refused_credentials(fact: Mapping[str, object], refusals: Refusals) -> str:
+    """Name the refused credentials that explain this alarm; ``""`` when none does."""
+    at = parse_instant(fact.get("occurred_at"))
+    if at is None or not _is_restart(fact):
+        return ""
+    before = [
+        refusal
+        for refusal in refusals.get(str(fact.get("app", "")), [])
+        if refusal[0] <= at <= refusal[0] + REFUSAL_WINDOW
+    ]
+    return max(before)[1] if before else ""
+
+
+def worded(
+    facts: Sequence[Mapping[str, object]], refusals: Refusals
+) -> list[Mapping[str, object]]:
+    """Give every alarm a refusal explains that cause's words; keep the rest as is."""
+    return [
+        {
+            **fact,
+            "words": f"stopped by a refused {names} credential",
+            "error_line": TOLD_ONCE,
+        }
+        if (names := refused_credentials(fact, refusals))
+        else fact
+        for fact in facts
+    ]
+
+
+def join_told(
+    graph: GraphStore, alarms: Sequence[Node], refusals: Refusals, until: datetime
+) -> list[Node]:
+    """Join each alarm whose refusal this run already told to the read that told it.
+
+    Returns the alarms still to tell. One run's fires share one UTC date, so a read
+    of ``until``'s date is of this run.
+    """
+    causes = [refused_credentials(node.props, refusals) for node in alarms]
+    if not any(causes):
+        return list(alarms)
+    told = _told_causes(graph, refusals, until)
+    left: list[Node] = []
+    for node, names in zip(alarms, causes, strict=True):
+        read = told.get((str(node.props.get("app")), names)) if names else None
+        if read is None:
+            left.append(node)
+        else:
+            graph.add_edge(read, node, TOLD)
+    return left
+
+
+def _told_causes(
+    graph: GraphStore, refusals: Refusals, until: datetime
+) -> dict[tuple[str, str], Node]:
+    told: dict[tuple[str, str], Node] = {}
+    for read in graph.list_nodes(SENSOR_READ):
+        ended = parse_instant(read.props.get("read_until"))
+        if ended is None or ended.astimezone(UTC).date() != until.date():
+            continue
+        for node in graph.descendants(read, max_depth=1, edge_types={TOLD}):
+            names = refused_credentials(node.props, refusals)
+            told.setdefault((str(node.props.get("app")), names), read)
+    return told
+
+
+def _is_restart(fact: Mapping[str, object]) -> bool:
+    line = str(fact.get("error_line") or "")
+    if line and REFUSED_ANSWER not in line:
+        return False  # the app's own last line gives another cause
+    kind = fact.get("kind")
+    if kind == START_FAILED:
+        return str(fact.get("message", "")).startswith(_RESTARTED)
+    if kind == EXIT_ERROR:
+        return fact.get("exit_code") == _REFUSED_EXIT
+    return kind == PROVISION_FAILED
diff --git a/orchestration/container_sensor.py b/orchestration/container_sensor.py
index 1e717a54bb2faaef68e1001deb7f1d93a18d9601..8e63d16ae3801ad405026b05d6383c71a414cfb8 100644
--- a/orchestration/container_sensor.py
+++ b/orchestration/container_sensor.py
@@ -19,6 +19,7 @@ from orchestration.container_alarm_text import alarm_message, group_events
 from orchestration.container_events import ContainerEvent, classify
 from orchestration.container_lines import LINE_WINDOW, choose_line, platform_why
 from orchestration.container_queries import EVENT_ROWS_MAX
+from orchestration.container_refusals import join_told, open_refusals, worded
 from orchestration.container_sensor_graph import (
     CONTAINER_EVENT,
     READ_OK,
@@ -39,6 +40,7 @@ if TYPE_CHECKING:
     from kernel import GraphStore, Node
     from orchestration.container_logs import LogReader
     from orchestration.container_queries import Row
+    from orchestration.container_refusals import Refusals
     from orchestration.settings import OrchestratorSettings

 _Lines = dict[str, list[tuple["datetime", str]]]
@@ -64,6 +66,7 @@ class SensorOutcome:
     alarms: int
     told: int
     send_error: str
+    repeats: int = 0


 def sense_containers(
@@ -87,9 +90,13 @@ def sense_containers(
             CONTAINER_EVENT, event.key, event_props(event, why, key, until)
         )
     lookback = until - timedelta(hours=settings.container_sensor_max_lookback_hours)
-    untold = untold_alarms(graph, lookback)
+    pending, refusals = untold_alarms(graph, lookback), open_refusals(graph)
+    untold = join_told(graph, pending, refusals, until)
+    repeats = len(pending) - len(untold)
     cap = settings.container_sensor_max_lookback_hours if capped else None
-    message_id, send_error = _tell(port, untold, settings=settings, capped_hours=cap)
+    message_id, send_error = _tell(
+        port, untold, refusals, settings=settings, capped_hours=cap
+    )
     alarms = sum(1 for event in events if event.alarm)
     told = len(untold) if message_id is not None else 0
     props: dict[str, object] = {
@@ -113,7 +120,7 @@ def sense_containers(
     if message_id is not None:
         for node in untold:
             graph.add_edge(read, node, TOLD)
-    return SensorOutcome(key, len(rows), len(events), alarms, told, send_error)
+    return SensorOutcome(key, len(rows), len(events), alarms, told, send_error, repeats)


 def _new_events(graph: GraphStore, rows: Sequence[Row]) -> list[ContainerEvent]:
@@ -157,6 +164,7 @@ def _why(event: ContainerEvent, lines: _Lines) -> str:
 def _tell(
     port: AlarmPort,
     untold: Sequence[Node],
+    refusals: Refusals,
     *,
     settings: OrchestratorSettings,
     capped_hours: int | None,
@@ -164,7 +172,7 @@ def _tell(
     if not untold:
         return None, ""
     text = alarm_message(
-        group_events(node.props for node in untold),
+        group_events(worded([node.props for node in untold], refusals)),
         timezone=settings.operator_timezone,
         limit=settings.container_sensor_alarm_groups_max,
         capped_hours=capped_hours,
diff --git a/orchestration/container_sensor_guard.py b/orchestration/container_sensor_guard.py
index 448b940223f8fb1d8a07c2ad74ffdecf23662221..f3bd7830a11503bfc50bec4f54b3e453628d1b4d 100644
--- a/orchestration/container_sensor_guard.py
+++ b/orchestration/container_sensor_guard.py
@@ -106,6 +106,8 @@ def _told(graph: GraphStore, outcome: SensorOutcome) -> str:
         f"container-sensor read {outcome.rows} rows: {outcome.recorded} new events, "
         f"{outcome.alarms} alarms, told {outcome.told}"
     )
+    if outcome.repeats:
+        line += f", {outcome.repeats} of a refusal already told"
     if outcome.send_error:
         _record(graph, f"container alarm not sent: {outcome.send_error}")
         line += f", send failed ({outcome.send_error})"
diff --git a/orchestration/laws/dispatcher/laws.md b/orchestration/laws/dispatcher/laws.md
index ed0f06a350f58052f854bf8ba854925d4515cfe6..eba0c5693f73fdff8853824b5d348ed57d28eefd 100644
--- a/orchestration/laws/dispatcher/laws.md
+++ b/orchestration/laws/dispatcher/laws.md
@@ -1,6 +1,6 @@
 # `Dispatcher` — Laws

-**Prefix:** `DSP` · **status:** LOCKED v1.15 · **Owner:** Yury Gurevich
+**Prefix:** `DSP` · **status:** LOCKED v1.16 · **Owner:** Yury Gurevich

 > Decide whether the scheduled daily graph-pull run is placed, skipped, held, or placed in degraded posture,
 > brief the operator once on each run it placed, tell the operator when a container of the
@@ -35,7 +35,8 @@ green only when a functional test cites its ID (conventions §3). Tests + status
   component owns.
 - **DSP-IDN-05** — The scheduled dispatcher runs the container sensor (`orchestration/container_*.py`,
   DL-301): on each fire it reads the platform's container events from the log workspace, records the
-  ones it keeps and tells the operator of each alarm once. It reports and never decides: no sensor read
+  ones it keeps and tells the operator of each alarm once, and of a crash loop the master has already
+  escalated once a run (`DSP-IDM-06`). It reports and never decides: no sensor read
   changes a placement, a hold, a notice, the brief's other lines, or any container.
 - **DSP-IDN-06** — The status reader answers the operator's `/status` (`orchestration/status_*.py`,
   `scripts/answer_status.py`, DL-336): one fire reads the operator's bot once and answers each new
@@ -159,7 +160,8 @@ green only when a functional test cites its ID (conventions §3). Tests + status
   `ContainerSensorRead` (its window; the rows it read; what it recorded, its alarms and reports; how
   many it told, and its message id or why the message was not sent; whether the look-back cap or the
   row limit cut it). When alarms are untold it sends one plain-text message for all of them, one line
-  per kind of failure (a kind and an exit code) across apps (DL-301 D5): first how many apps and how
+  per kind of failure (a kind and an exit code, or the one cause `DSP-IDM-06` names) across apps
+  (DL-301 D5): first how many apps and how
   many kinds; then each kind, newest first, with its apps (four named, the rest counted), its repeat
   count when above one (each replica's highest count, summed), its latest time in the operator's zone
   with UTC beside it (UTC alone when the zone cannot be read), and under it the why line of its latest
@@ -168,7 +170,8 @@ green only when a functional test cites its ID (conventions §3). Tests + status
 - **DSP-OUT-08** — From the sensor's first read on, every brief carries one container line before
   needs-you: that the sensor's latest read failed and why; or that it has not read in 24 hours; or that
   it recorded no alarm in 24 hours; or how many alarms it recorded in 24 hours, repeats counted as in
-  `DSP-OUT-07`, naming at most three kinds of failure with their apps and counting the rest. Before the
+  `DSP-OUT-07`, naming at most three kinds of failure with their apps and counting the rest; a refused
+  app's alarms are one kind, under their cause (`DSP-IDM-06`). Before the
   first read the brief carries no such line.
 - **DSP-OUT-09** — A brief whose last 24 hours hold an `AgentInstance` activated on an LLM candidate
   with another passed over, or whose run's `DeliberationRun` names an `llm_switches` line, carries
@@ -244,12 +247,28 @@ green only when a functional test cites its ID (conventions §3). Tests + status
   own fields. Each alarm is told by one message: a sent message adds a `TOLD` edge from its
   `ContainerSensorRead` to every alarm it told. An alarm whose message was not sent stays untold and
   is told by a later fire's message, while it was recorded less than
-  `container_sensor_max_lookback_hours` before that fire.
+  `container_sensor_max_lookback_hours` before that fire. A repeat of a refusal already told gets its
+  `TOLD` edge from the read that told it (`DSP-IDM-06`); that read's `told` stays the number its own
+  message carried.
 - **DSP-IDM-05** — Each ask is answered once. A sent reply writes one `StatusRequest`
   (`status-request:` and the update id) for each new ask it answered, and an ask whose record
   exists is not answered again. A fire confirms past the newest update it read only once its
   reply and help line were sent; a reply or help line not sent leaves the queue unconfirmed, so a
   later fire answers it.
+- **DSP-IDM-06** — A crash loop whose cause the master has escalated is told once a run (DL-347). An
+  alarm is a refusal's when all of these hold: its app has an `Escalation` that names failed
+  credentials and is not resolved (its `agent_type`, `_` read as `-`), written at or at most ten
+  minutes before the alarm happened; it is what a refused start leaves (the platform's `Persistent
+  Failure to start container`, an exit with code 1, or a revision that failed to provision); and its
+  why line is empty or carries the master's answer, `HTTP Error 422`. Such alarms are one kind of
+  failure, `stopped by a refused ` and the credentials of the latest such `Escalation` and
+  ` credential`, and its why says that the master has escalated it and that its restarts are not told
+  again this run. Once a message of a fire told that app's refusal, every later alarm of the same app
+  and the same credentials that a fire of the same UTC date (one run's fires share one) reads joins
+  it and is not sent. Every other alarm is told at once as before: the same app's of another kind,
+  exit code or why line, another app's, other credentials', and the first of the next date. No alarm
+  is dropped: each is recorded, each is counted in the brief (`DSP-OUT-08`), and a refusal whose
+  message was not sent stays untold (`DSP-IDM-04`).

 ## Ordering & concurrency (`ORD`)

@@ -346,8 +365,9 @@ green only when a functional test cites its ID (conventions §3). Tests + status
   run's chain to its `Snapshot`, `Fill`, `Fault` and `Flag` facts with their resolutions, the
   master's `AgentInstance` records of the last 24 hours, the active `Position` lots and the
   forecaster's held `BarrierForecast` claims for the run's session, and the pack's acceptance
-  verdict. The sensor depends on the job's managed-identity endpoint and the log
-  workspace's query API. The fleet's sleep depends on the job's managed-identity endpoint, Azure
+  verdict. The sensor depends on the job's managed-identity endpoint, the log
+  workspace's query API and the master's `Escalation` records, which the brief's container line reads
+  too. The fleet's sleep depends on the job's managed-identity endpoint, Azure
   Resource Manager and the run's chain to its `Snapshot`. The status reader depends on the graph
   store, the UTC clock and the operator's bot through the injected port.
 - **DSP-DEP-02** — Every deploy path that makes or changes the dispatcher job keeps the status job
@@ -369,8 +389,9 @@ green only when a functional test cites its ID (conventions §3). Tests + status
   reconstructable from graph facts and returned dispatcher results.
 - **DSP-OBS-02** — Human notice deadlines name the operator's Melbourne time first and include the
   UTC deadline as a fallback.
-- **DSP-OBS-03** — Each sensor run prints one line: the rows read, the new events, the alarms and how
-  many were told, or the failure. Every alarm and report the sensor kept, and every read, is
+- **DSP-OBS-03** — Each sensor run prints one line: the rows read, the new events, the alarms, how
+  many were told and, when there are any, how many were of a refusal already told, or the failure.
+  Every alarm and report the sensor kept, and every read, is
   reconstructable from `ContainerEvent` and `ContainerSensorRead` facts and their `TOLD` edges.
 - **DSP-OBS-04** — Each fire prints one line that names what it did and why: `placed` with the
   calendar's reason on the fire that wrote the run; `already-placed` on every later fire; `held`
@@ -427,7 +448,7 @@ green only when a functional test cites its ID (conventions §3). Tests + status
       "AnalystRun", "PMRun", "DeliberationRun", "OrderIntent", "ExecutionRun", "MonitorRun",
       "Snapshot", "Fill", "Fault", "FaultResolution", "Flag", "FlagResolution",
       "BrokerPositionSnapshot", "ContainerEvent", "ContainerSensorRead", "AgentInstance",
-      "Position", "BarrierForecast", "StatusRequest"
+      "Position", "BarrierForecast", "StatusRequest", "Escalation"
     ],
     "access": "bounded dispatcher placement; the brief marks only its own RunRequest"
   },
@@ -552,3 +573,9 @@ green only when a functional test cites its ID (conventions §3). Tests + status
   call 415, because urllib labels a POST's empty body `application/x-www-form-urlencoded`; the
   probe apps of v1.14 were driven by `az rest`, which labels its calls JSON. Re-measured 2026-12-08
   on a running app: the same request 415, labelled JSON 202. `DSP-SEC-05` amended. 69 / 72.
+- v1.16 — S307 (DL-347, work-queue 151): a crash loop the master has escalated is told once a run.
+  Measured 2026-12-19: from 2026-12-10 to 12-18 the `operator` app's refused OpenAI key made 457 of
+  the sensor's 483 alarms and 24 of its 26 messages carried them, two to four a night; all 457 came at most
+  295 s after the app's latest `Escalation`. New `DSP-IDM-06`; `DSP-IDN-05`, `DSP-OUT-07`,
+  `DSP-OUT-08`, `DSP-IDM-04`, `DSP-DEP-01`, `DSP-OBS-03` and `CAP` (`Escalation` read) amended.
+  69 / 72 → 70 / 73.
diff --git a/orchestration/laws/dispatcher/test-plan.md b/orchestration/laws/dispatcher/test-plan.md
index 8e8fc9373d5526e7305e584b70099b2c43810092..7517610c542eae8c897f06e217b6eedf12bf1ec7 100644
--- a/orchestration/laws/dispatcher/test-plan.md
+++ b/orchestration/laws/dispatcher/test-plan.md
@@ -1,6 +1,6 @@
 # `Dispatcher` — Law Test-Plan

-**Prefix:** `DSP` · **status:** LOCKED v1.15 · **aligned with:** laws.md LOCKED v1.15
+**Prefix:** `DSP` · **status:** LOCKED v1.16 · **aligned with:** laws.md LOCKED v1.16

 | Clause | Description | Test | Status |
 | --- | --- | --- | --- |
@@ -36,20 +36,20 @@
 | DSP-TYP-01 | `ScheduledDispatchResult` action space is `placed`, `already-placed`, `skipped`, or `held`, with readiness details only when relevant. | `tests/test_dispatch_fire_lines.py::test_the_result_names_one_of_four_actions_and_readiness_only_when_held` | 🟩 |
 | DSP-SEC-01 | Telegram credentials remain inside the injected Telegram port and are never logged or returned by scheduled-dispatch logic. | `tests/test_dispatcher_credential.py::test_the_bot_credential_never_leaves_the_port_on_any_path`; `orchestration/tests/test_container_vocabulary.py::test_a28_send_alarm_posts_only_chat_and_plain_text` | 🟩 |
 | DSP-SEC-02 | P&L amounts leave the dispatcher only in the daily brief and the status reply, only to the configured operator chat, and only through the injected Telegram port (DL-230); the job's printed output and every fault carry no amount, a brief's fault naming its step and an error type, never a value. | `tests/test_dispatch_brief_script.py::test_a10_no_amount_leaves_through_the_job_log_or_a_fault`; `orchestration/tests/test_daily_brief_dispatch.py::test_a6_a_failed_send_changes_nothing_else_and_the_next_fire_retries`; `orchestration/tests/test_daily_brief_boundaries.py::test_a7_a_malformed_snapshot_is_a_fault_and_nothing_else`; `orchestration/tests/test_telegram_brief.py::test_send_brief_posts_plain_text_to_the_configured_chat_only`; `orchestration/tests/test_telegram_brief.py::test_a_refused_brief_leaves_the_ports_error_word_and_never_its_text`; `tests/test_dispatcher_credential.py::test_the_bot_credential_never_leaves_the_port_on_any_path`; `orchestration/tests/test_status_fire.py::test_a_briefed_run_says_when_and_the_line_carries_no_amount` | 🟩 |
-| DSP-DEP-01 | The scheduled dispatcher depends on graph, UTC clock, provider calendar, universe source and Telegram for optional notices, answers and brief. Brief reads include its run chain to Snapshot, Fill, Fault and Flag with resolutions, master-owned AgentInstance records of the last 24 hours, active Position lots and the session's held BarrierForecast claims, and pack acceptance. Sensor depends on managed identity and the log query API. The status reader depends on the graph, the UTC clock and the operator's bot through the port. | partial: `orchestration/tests/test_dispatcher_capability.py::test_every_fire_stays_inside_the_declared_capability` and `orchestration/tests/test_status_capability.py::test_every_status_fire_stays_inside_the_declared_capability` hold the graph reads, writes and Telegram operations of real fires against `CAP`; no test proves the UTC clock, provider calendar or universe-source dependencies; partial AgentInstance reads: `orchestration/tests/test_llm_brief_candidates.py::test_a22_llm_line_groups_replicas_and_filters_old_or_undated`; `orchestration/tests/test_llm_brief_candidates.py::test_a24_real_fire_carries_the_candidate_line`; clock/calendar/universe dependencies remain unproven | ⬜ |
+| DSP-DEP-01 | The scheduled dispatcher depends on graph, UTC clock, provider calendar, universe source and Telegram for optional notices, answers and brief. Brief reads include its run chain to Snapshot, Fill, Fault and Flag with resolutions, master-owned AgentInstance records of the last 24 hours, active Position lots and the session's held BarrierForecast claims, and pack acceptance. Sensor depends on managed identity, the log query API and the master's `Escalation` records, which the brief's container line reads too. The status reader depends on the graph, the UTC clock and the operator's bot through the port. | partial: `orchestration/tests/test_dispatcher_capability.py::test_every_fire_stays_inside_the_declared_capability` and `orchestration/tests/test_status_capability.py::test_every_status_fire_stays_inside_the_declared_capability` hold the graph reads, writes and Telegram operations of real fires against `CAP`; no test proves the UTC clock, provider calendar or universe-source dependencies; partial AgentInstance reads: `orchestration/tests/test_llm_brief_candidates.py::test_a22_llm_line_groups_replicas_and_filters_old_or_undated`; `orchestration/tests/test_llm_brief_candidates.py::test_a24_real_fire_carries_the_candidate_line`; clock/calendar/universe dependencies remain unproven | ⬜ |
 | DSP-OBS-01 | Holds, releases, answers, notices, degraded causes, and Telegram faults are reconstructable from graph facts and returned results. | `orchestration/tests/test_scheduled_dispatch_notices.py::test_c2_new_hold_sends_one_notice_and_marks_the_hold`; `orchestration/tests/test_scheduled_dispatch_notices.py::test_c6_run_now_places_despite_a_failing_preflight`; `orchestration/tests/test_scheduled_dispatch_degraded_notices.py::test_degraded_run_sends_one_informational_notice_and_no_hold`; `orchestration/tests/test_scheduled_dispatch_polling.py::test_c12_telegram_outage_records_a_fault_without_stopping_dispatch` | 🟩 |
 | DSP-OBS-02 | Human notice deadlines name Melbourne time first and include UTC fallback. | `orchestration/tests/test_act_by_local_time.py::test_act_by_reads_melbourne_first_and_follows_daylight_saving`; `orchestration/tests/test_act_by_local_time.py::test_act_by_falls_back_to_utc_without_usable_zone_data`; `orchestration/tests/test_act_by_local_time.py::test_a_new_hold_notice_carries_the_local_deadline` | 🟩 |
 | DSP-PERF-01 | Human override placement is bounded to the 22:30-23:10 UTC action window. | `orchestration/tests/test_scheduled_dispatch_polling.py::test_late_run_now_is_recorded_but_never_placed`; `orchestration/tests/test_scheduled_dispatch_once.py::test_a_held_run_released_at_the_2310_fire_is_placed_and_at_2320_is_not`; `orchestration/tests/test_daily_brief_boundaries.py::test_a4_the_brief_survives_the_windows_early_return` | 🟩 |
-| DSP-IDN-05 | The scheduled dispatcher runs the container sensor (`orchestration/container_*.py`, DL-301): on each fire it reads the platform's container events from the log workspace, records the ones it keeps and tells the operator of each alarm once. It reports and never decides: no sensor read changes a placement, a hold, a notice, the brief's other lines, or any container. | `tests/test_container_sensor_script.py::test_every_outcome_keeps_dispatch_order_and_status`; `orchestration/tests/test_container_brief.py::test_a23_real_brief_facts_include_the_sensor_line` | 🟩 |
+| DSP-IDN-05 | The scheduled dispatcher runs the container sensor (`orchestration/container_*.py`, DL-301): on each fire it reads the platform's container events from the log workspace, records the ones it keeps and tells the operator of each alarm once, and of a crash loop the master has already escalated once a run (`DSP-IDM-06`). It reports and never decides: no sensor read changes a placement, a hold, a notice, the brief's other lines, or any container. | `tests/test_container_sensor_script.py::test_every_outcome_keeps_dispatch_order_and_status`; `orchestration/tests/test_container_brief.py::test_a23_real_brief_facts_include_the_sensor_line` | 🟩 |
 | DSP-IN-05 | The sensor's input is the rows of the workspace's `ContainerAppSystemLogs_CL` that reached it inside the read window, read by their ingestion time, and for an alarm's why the stderr lines of `ContainerAppConsoleLogs_CL` of the same replica, or, for a failure of the platform itself, the row's own reason and message. A row is an alarm (a failed start or a failed scale-up, a revision that failed to provision, a scale rule the scaler refused, a memory kill, an exit with code 137, any other exit whose code is not 0 or cannot be read, a revision update the platform failed, the platform's autoscaler failing to read or update a scale unless it found the revision gone, any other row the platform marks `error`, and any other row it marks `Warning` except the five each deploy and each wake leave behind: a replica waiting for its node, a probe refused while a replica starts or stops, a scale object checked or removed with its revision, and a completed container), a report (a preemption, or a node scale-down that moved a replica), or nothing; an exit with code 0 is nothing. The app is the row's app or job name, else its revision's name less the revision suffix, else `unknown`. | `orchestration/tests/test_container_events.py::test_a1_measured_kinds`; `orchestration/tests/test_container_events.py::test_a2_noise_and_clean_exit_are_nothing`; `orchestration/tests/test_container_events.py::test_a3_unknown_error_and_unreadable_exit`; `orchestration/tests/test_container_events.py::test_a4_app_precedence_and_unknown`; `orchestration/tests/test_container_events.py::test_a7_query_matches_classifier_and_ingestion_window`; `orchestration/tests/test_container_lines.py::test_a8_traceback_order_and_shape_precedence`; `orchestration/tests/test_container_lines.py::test_a9_console_window`; `orchestration/tests/test_container_telling.py::test_a20_replica_line_reaches_graph_and_message`; `orchestration/tests/test_container_platform.py::test_a31_platform_failures_alarm`; `orchestration/tests/test_container_platform.py::test_a32_revision_gone_is_nothing`; `orchestration/tests/test_container_platform.py::test_a33_measured_warnings_are_nothing`; `orchestration/tests/test_container_platform.py::test_a34_unknown_warning_alarms_and_unmarked_unknown_does_not`; `orchestration/tests/test_container_platform.py::test_a35_query_asks_for_unknown_warnings_not_measured_ones`; `orchestration/tests/test_container_platform.py::test_a36_platform_why_is_its_own_words` | 🟩 |
 | DSP-TRG-04 | Every fire runs the sensor once, after its dispatch, whatever the dispatch's outcome: placed, skipped, held, or failed. With no `LOG_ANALYTICS_WORKSPACE_ID` in the job's environment the sensor does nothing and the fire's output is unchanged. A read ends at the fire's time and starts `container_sensor_overlap_minutes` before the previous successful read ended; the first read starts `container_sensor_first_read_hours` back, and no read starts further back than `container_sensor_max_lookback_hours`. | `orchestration/tests/test_container_sensor.py::test_a14_first_read_then_overlapping_fire`; `orchestration/tests/test_container_sensor.py::test_a15_long_gap_caps_window_and_message`; `orchestration/tests/test_container_env.py::test_a25_unconfigured_sensor_builds_nothing`; `tests/test_container_sensor_script.py::test_every_outcome_keeps_dispatch_order_and_status` | 🟩 |
-| DSP-OUT-07 | A sensor read writes one `ContainerEvent` for each new row it keeps (app, revision, replica, kind, whether it is an alarm, the platform's reason and message, the exit code when there is one, the repeat count, when it happened, the why line for an alarm, the read that found it) and one `ContainerSensorRead` (its window; the rows it read; what it recorded, its alarms and reports; how many it told, and its message id or why the message was not sent; whether the look-back cap or the row limit cut it). When alarms are untold it sends one plain-text message for all of them, one line per kind of failure (a kind and an exit code) across apps (DL-301 D5): first how many apps and how many kinds; then each kind, newest first, with its apps (four named, the rest counted), its repeat count when above one (each replica's highest count, summed), its latest time in the operator's zone with UTC beside it (UTC alone when the zone cannot be read), and under it the why line of its latest alarm that has one, naming that alarm's app; at most `container_sensor_alarm_groups_max` kinds, the remaining kinds counted; and a note when the cap cut the read. | `orchestration/tests/test_container_sensor.py::test_a16_records_every_kept_row_and_tells_seven_alarms`; `orchestration/tests/test_container_sensor.py::test_a19_report_only_and_row_limit`; `orchestration/tests/test_container_alarm_text.py::test_a21_message_exactly_groups_kinds_across_apps`; `orchestration/tests/test_container_alarm_text.py::test_a21_five_apps_name_four_and_count_the_rest`; `orchestration/tests/test_container_alarm_words.py::test_a21_every_kind_has_its_words`; `orchestration/tests/test_container_platform.py::test_a36_platform_why_is_its_own_words`; `orchestration/tests/test_container_platform.py::test_a37_platform_kinds_in_the_operators_words` | 🟩 |
-| DSP-OUT-08 | From the sensor's first read on, every brief carries one container line before needs-you: that the sensor's latest read failed and why; or that it has not read in 24 hours; or that it recorded no alarm in 24 hours; or how many alarms it recorded in 24 hours, repeats counted as in `DSP-OUT-07`, naming at most three kinds of failure with their apps and counting the rest. Before the first read the brief carries no such line. | `orchestration/tests/test_container_brief.py::test_a22_first_failed_stale_and_quiet_read`; `orchestration/tests/test_container_brief.py::test_a22_recording_window_counts_repeat_peaks`; `orchestration/tests/test_container_brief.py::test_a23_container_line_is_just_before_needs_you`; `orchestration/tests/test_container_brief.py::test_a23_real_brief_facts_include_the_sensor_line`; `orchestration/tests/test_container_alarm_words.py::test_brief_names_three_kinds_and_counts_the_rest` | 🟩 |
+| DSP-OUT-07 | A sensor read writes one `ContainerEvent` for each new row it keeps (app, revision, replica, kind, whether it is an alarm, the platform's reason and message, the exit code when there is one, the repeat count, when it happened, the why line for an alarm, the read that found it) and one `ContainerSensorRead` (its window; the rows it read; what it recorded, its alarms and reports; how many it told, and its message id or why the message was not sent; whether the look-back cap or the row limit cut it). When alarms are untold it sends one plain-text message for all of them, one line per kind of failure (a kind and an exit code, or the one cause `DSP-IDM-06` names) across apps (DL-301 D5): first how many apps and how many kinds; then each kind, newest first, with its apps (four named, the rest counted), its repeat count when above one (each replica's highest count, summed), its latest time in the operator's zone with UTC beside it (UTC alone when the zone cannot be read), and under it the why line of its latest alarm that has one, naming that alarm's app; at most `container_sensor_alarm_groups_max` kinds, the remaining kinds counted; and a note when the cap cut the read. | `orchestration/tests/test_container_sensor.py::test_a16_records_every_kept_row_and_tells_seven_alarms`; `orchestration/tests/test_container_sensor.py::test_a19_report_only_and_row_limit`; `orchestration/tests/test_container_alarm_text.py::test_a21_message_exactly_groups_kinds_across_apps`; `orchestration/tests/test_container_alarm_text.py::test_a21_five_apps_name_four_and_count_the_rest`; `orchestration/tests/test_container_alarm_words.py::test_a21_every_kind_has_its_words`; `orchestration/tests/test_container_platform.py::test_a36_platform_why_is_its_own_words`; `orchestration/tests/test_container_platform.py::test_a37_platform_kinds_in_the_operators_words`; `orchestration/tests/test_container_refusals.py::test_an_alarm_first_seen_with_a_refusal_keeps_its_own_line` | 🟩 |
+| DSP-OUT-08 | From the sensor's first read on, every brief carries one container line before needs-you: that the sensor's latest read failed and why; or that it has not read in 24 hours; or that it recorded no alarm in 24 hours; or how many alarms it recorded in 24 hours, repeats counted as in `DSP-OUT-07`, naming at most three kinds of failure with their apps and counting the rest; a refused app's alarms are one kind, under their cause (`DSP-IDM-06`). Before the first read the brief carries no such line. | `orchestration/tests/test_container_brief.py::test_a22_first_failed_stale_and_quiet_read`; `orchestration/tests/test_container_brief.py::test_a22_recording_window_counts_repeat_peaks`; `orchestration/tests/test_container_brief.py::test_a23_container_line_is_just_before_needs_you`; `orchestration/tests/test_container_brief.py::test_a23_real_brief_facts_include_the_sensor_line`; `orchestration/tests/test_container_alarm_words.py::test_brief_names_three_kinds_and_counts_the_rest`; `orchestration/tests/test_container_refusals.py::test_the_brief_names_the_cause_apart_from_other_failures` | 🟩 |
 | DSP-NEV-03 | The sensor never acts on a container: it starts, stops, scales, restarts and reconfigures nothing, and calls no management API. It reads the log workspace and tells. | `orchestration/tests/test_container_vocabulary.py::test_a29_sensor_has_only_log_reads_and_identity_get` | 🟩 |
-| DSP-IDM-04 | A row read twice is recorded once: a `ContainerEvent`'s key is a digest of the row's own fields. Each alarm is told by one message: a sent message adds a `TOLD` edge from its `ContainerSensorRead` to every alarm it told. An alarm whose message was not sent stays untold and is told by a later fire's message, while it was recorded less than `container_sensor_max_lookback_hours` before that fire. | `orchestration/tests/test_container_events.py::test_a6_key_is_the_row_and_message_is_bounded`; `orchestration/tests/test_container_sensor.py::test_a17_same_row_in_two_reads_is_never_remerged`; `orchestration/tests/test_container_telling.py::test_a18_unsent_then_raised_then_sent`; `orchestration/tests/test_container_sensor.py::test_recording_age_controls_pending_alarms` | 🟩 |
+| DSP-IDM-04 | A row read twice is recorded once: a `ContainerEvent`'s key is a digest of the row's own fields. Each alarm is told by one message: a sent message adds a `TOLD` edge from its `ContainerSensorRead` to every alarm it told. An alarm whose message was not sent stays untold and is told by a later fire's message, while it was recorded less than `container_sensor_max_lookback_hours` before that fire. A repeat of a refusal already told gets its `TOLD` edge from the read that told it (`DSP-IDM-06`); that read's `told` stays the number its own message carried. | `orchestration/tests/test_container_events.py::test_a6_key_is_the_row_and_message_is_bounded`; `orchestration/tests/test_container_sensor.py::test_a17_same_row_in_two_reads_is_never_remerged`; `orchestration/tests/test_container_telling.py::test_a18_unsent_then_raised_then_sent`; `orchestration/tests/test_container_sensor.py::test_recording_age_controls_pending_alarms`; `orchestration/tests/test_container_refusals.py::test_a_refusal_not_sent_is_told_by_the_next_fire` | 🟩 |
 | DSP-FAIL-04 | The sensor can fail only into its own records and its own line. Once the graph is open, a workspace read that fails, a missing managed identity, a sensor module the image lacks (the script imports only `container_sensor_guard`), or a graph write that fails becomes one `Fault` and a failed `ContainerSensorRead`; a graph that refuses even those gets an error line on stderr. A message the port reports unsent is a `Fault` too. Before the graph is open (no `POSTGRES_DSN`, or settings, a reader or a graph that cannot be built) the sensor prints one error line and records nothing. The fire's placement and its exit code are never changed by the sensor, and a failed read does not move the next read's start. | `orchestration/tests/test_container_faults.py::test_a24_read_failure_is_one_fault_and_failed_read`; `orchestration/tests/test_container_faults.py::test_a24_missing_sensor_module_is_contained`; `orchestration/tests/test_container_faults.py::test_a24_refusing_port_records_one_fault_and_no_told_edge`; `orchestration/tests/test_container_faults.py::test_a24_graph_refusing_all_writes_still_never_raises`; `orchestration/tests/test_container_env.py::test_a25_configured_without_dsn_is_a_safe_line`; `orchestration/tests/test_container_env.py::test_pre_graph_construction_failures_are_safe`; `tests/test_container_sensor_script.py::test_a26_weekend_skip_then_sensor_or_safe_failure` | 🟩 |
 | DSP-SEC-03 | The sensor reads as the job's system-assigned managed identity, which holds the role Log Analytics Reader on the one log workspace and nothing else; no credential for it is stored anywhere. A console line leaves only with credentials in a URL, named secrets, bearer tokens, runs of 32 or more token characters and amounts masked, and cut to 160 characters. A printed line, a fault and a read record name a failure by its error type and a status word, never a reply body, a query or a token. Only a replica name that matches the platform's naming rule is put into a query. | `orchestration/tests/test_container_lines.py::test_a10_credentials_and_amounts_are_masked`; `orchestration/tests/test_container_reader.py::test_a11_one_identity_get_then_workspace_posts`; `orchestration/tests/test_container_reader.py::test_a12_http_status_never_includes_reason_or_body`; `orchestration/tests/test_container_queries.py::test_a13_hostile_replica_is_never_sent`; `tests/test_container_sensor_deploy.py::test_a30_sensor_identity_role_and_workspace_are_exact` | 🟩 |
-| DSP-OBS-03 | Each sensor run prints one line: the rows read, the new events, the alarms and how many were told, or the failure. Every alarm and report the sensor kept, and every read, is reconstructable from `ContainerEvent` and `ContainerSensorRead` facts and their `TOLD` edges. | `orchestration/tests/test_container_sensor.py::test_a16_records_every_kept_row_and_tells_seven_alarms`; `orchestration/tests/test_container_vocabulary.py::test_a27_pack_accepts_events_reads_edges_and_failures`; `orchestration/tests/test_container_env.py::test_a25_configured_reader_and_a24_close`; `tests/test_container_sensor_script.py::test_a26_weekend_skip_then_sensor_or_safe_failure` | 🟩 |
+| DSP-OBS-03 | Each sensor run prints one line: the rows read, the new events, the alarms, how many were told and, when there are any, how many were of a refusal already told, or the failure. Every alarm and report the sensor kept, and every read, is reconstructable from `ContainerEvent` and `ContainerSensorRead` facts and their `TOLD` edges. | `orchestration/tests/test_container_sensor.py::test_a16_records_every_kept_row_and_tells_seven_alarms`; `orchestration/tests/test_container_vocabulary.py::test_a27_pack_accepts_events_reads_edges_and_failures`; `orchestration/tests/test_container_env.py::test_a25_configured_reader_and_a24_close`; `tests/test_container_sensor_script.py::test_a26_weekend_skip_then_sensor_or_safe_failure`; `orchestration/tests/test_container_refusals.py::test_a_nights_refused_app_is_told_once_and_named` | 🟩 |
 | DSP-OUT-09 | A recent activation with another candidate passed over, or the runs DeliberationRun naming switches, adds one LLM line after containers and before needs-you. Sorted agent types are grouped by distinct choice/passed-over list with chosen vendor/model/effort and reasons; then each run switch followed by during the run. Parts join with the middle-dot separator; neither fact means no line. | `orchestration/tests/test_llm_brief_candidates.py::test_a21_quiet_night_has_no_llm_line`; `test_a22_llm_line_groups_replicas_and_filters_old_or_undated`; `test_a23_llm_line_follows_container_before_needs_you`; `test_a24_real_fire_carries_the_candidate_line`; `orchestration/tests/test_llm_brief_switches.py::test_a19_brief_names_each_switch_in_run_order`; `orchestration/tests/test_llm_brief_switches.py::test_a20_activation_parts_precede_run_switches`; `orchestration/tests/test_llm_brief_switches.py::test_a21_no_switch_means_no_line`; `orchestration/tests/test_llm_brief_switches.py::test_a22_real_fire_carries_the_runs_switch` | 🟩 |
 | DSP-NEV-04 | The dispatcher never holds a run whose day-keyed `RunRequest` exists: a later fire reads no readiness, writes no `RunHold` and sends no hold notice; it reports `already-placed` and, inside the action window, retries only an unsent degraded notice. | `orchestration/tests/test_scheduled_dispatch_once.py::test_a_placed_run_is_never_held_when_a_later_check_fails`; `orchestration/tests/test_scheduled_dispatch_once.py::test_an_override_placed_run_is_already_placed_at_the_next_fire`; `orchestration/tests/test_scheduled_dispatch_once.py::test_an_unsent_degraded_notice_is_retried_inside_the_window_only`; `orchestration/tests/test_scheduled_dispatch_notices.py::test_c5_rehold_after_release_gets_its_own_notice` | 🟩 |
 | DSP-OBS-04 | Each fire prints one line naming what it did and why: `placed` with the calendar's reason, `already-placed` on every later fire, `held` with the readiness state or that the action window has passed, `skipped` with the calendar's reason, the operator, or which side of the action window the fire is on; a fire that listens prints a second line, how long and what came of it. | `tests/test_hold_listener_job.py::test_a_held_fire_prints_what_it_heard_and_a_placed_one_never_waits`; `tests/test_dispatch_fire_lines.py::test_each_fire_prints_what_it_did`; `tests/test_dispatch_fire_lines.py::test_a_skip_answer_still_says_operator`; `orchestration/tests/test_scheduled_dispatch_once.py::test_a_night_places_the_run_once_and_every_later_fire_says_so` | 🟩 |
@@ -64,6 +64,7 @@
 | DSP-OUT-11 | New asks get one plain-text reply to the configured chat only: the newest scheduled run (latest `sched-` date on or before the fire's), briefed when or not yet, then its brief composed now; none yet, or a brief that cannot compose, is said; other text gets one help line. | `orchestration/tests/test_status_fire.py::test_an_ask_gets_the_newest_runs_brief_and_one_record`; `orchestration/tests/test_status_fire.py::test_a_briefed_run_says_when_and_the_line_carries_no_amount`; `orchestration/tests/test_status_fire.py::test_other_text_from_the_operator_gets_the_one_help_line`; `orchestration/tests/test_status_fire.py::test_before_the_first_run_the_reply_says_so`; `orchestration/tests/test_telegram_client_status.py::test_a_status_reply_goes_to_the_configured_chat_only`; `orchestration/tests/test_status_reply.py::test_the_newest_run_is_the_latest_scheduled_session_not_after_today`; `orchestration/tests/test_status_reply.py::test_a_brief_that_cannot_be_composed_is_named_by_its_field` | 🟩 |
 | DSP-NEV-05 | The status reader never answers, records or prints an ignored update, never records a hold answer or acts on a press, never prints or stores an update's text, and writes only `StatusRequest` and `Fault`. | `orchestration/tests/test_status_fire.py::test_a_stranger_or_a_press_is_never_answered_or_recorded`; `orchestration/tests/test_status_capability.py::test_every_status_fire_stays_inside_the_declared_capability` | 🟩 |
 | DSP-IDM-05 | Each ask is answered once: a sent reply writes one `StatusRequest` (`status-request:<update id>`) per new ask; a recorded ask is not answered again; the fire confirms only after its reply and help line were sent. | `orchestration/tests/test_status_fire.py::test_an_ask_already_recorded_is_not_answered_again`; `orchestration/tests/test_status_fire.py::test_several_asks_in_one_read_get_one_reply_and_a_record_each`; `orchestration/tests/test_status_fire_failures.py::test_a_reply_not_sent_records_and_confirms_nothing_so_the_next_fire_answers` | 🟩 |
+| DSP-IDM-06 | A crash loop whose cause the master has escalated is told once a run: the alarms a refused start leaves, at most ten minutes after an unresolved `Escalation` of their app that names credentials and with no other why line, are one kind of failure under that cause; after the run's first message the same app's and credentials' later ones join the read that told it and are not sent; every other alarm is told at once, and none is dropped. | `orchestration/tests/test_container_refusals.py::test_a_nights_refused_app_is_told_once_and_named`; `orchestration/tests/test_container_refusals.py::test_the_next_run_and_another_credential_are_told`; `orchestration/tests/test_container_refusals.py::test_a_refusal_not_sent_is_told_by_the_next_fire`; `orchestration/tests/test_container_refusals.py::test_another_alarm_is_told_at_once_beside_a_told_refusal`; `orchestration/tests/test_container_refusals.py::test_an_alarm_first_seen_with_a_refusal_keeps_its_own_line`; `orchestration/tests/test_container_refusal_match.py::test_a_refused_start_leaves_these_alarms`; `orchestration/tests/test_container_refusal_match.py::test_every_other_alarm_keeps_its_own_cause`; `orchestration/tests/test_container_refusal_match.py::test_only_an_open_dated_escalation_that_names_a_credential_counts`; `orchestration/tests/test_container_refusal_match.py::test_the_latest_refusal_names_the_credentials` | 🟩 |
 | DSP-FAIL-06 | A status fire fails only into a `status` `Fault` (the port's word or the exception's type) and its line; a failed read, reply or help line is an error line and exit 1; a refused confirm leaves the answer; missing environment or a bad chat id is one line and exit 1 before any call. | `orchestration/tests/test_status_fire_failures.py::test_a_refused_read_is_a_status_fault_and_an_error_line`; `orchestration/tests/test_status_fire_failures.py::test_a_help_line_not_sent_leaves_the_queue_unconfirmed`; `orchestration/tests/test_status_fire_failures.py::test_a_refused_confirm_is_a_fault_and_the_answer_stands`; `orchestration/tests/test_status_fire_failures.py::test_a_port_that_raises_is_a_fault_naming_the_type_never_the_message`; `tests/test_answer_status_script.py::test_the_script_runs_directly_and_names_what_it_lacks`; `tests/test_answer_status_script.py::test_a_chat_id_that_is_not_a_number_is_refused`; `tests/test_answer_status_script.py::test_an_error_line_goes_to_stderr_with_exit_1`; `tests/test_answer_status_script.py::test_a_graph_that_fails_is_its_type_only` | 🟩 |
 | DSP-OBS-06 | Each status fire prints one line (skipped; or what it read, answered, already answered, other text, ignored; or an error), and each `StatusRequest` holds the update id, the message's time, when answered, the run id, the outcome and the reply's message id. | `orchestration/tests/test_status_fire.py::test_an_ask_gets_the_newest_runs_brief_and_one_record`; `orchestration/tests/test_status_fire.py::test_an_empty_queue_sends_and_confirms_nothing`; `tests/test_answer_status_script.py::test_a_fire_prints_its_one_line_and_exits_0` | 🟩 |
 | DSP-TRG-07 | Status fires are the job `status-cron` on the dispatcher's image, running `scripts/answer_status.py` on the deploy script's `$STATUS_CRON`, `2-59/5 * * * *` UTC (every five minutes, all day, off the dispatcher's ticks); one replica, no retry, at most 240 s a fire. | `tests/test_status_job_deploy.py::test_the_status_cron_is_every_five_minutes_off_the_dispatchers_ticks`; `tests/test_status_job_deploy.py::test_a_status_fire_runs_the_status_script_alone_and_ends_before_the_next` | 🟩 |
diff --git a/pyproject.toml b/pyproject.toml
index 2b99c1bf2589d9bd80b093c0f3c4ee38ae79f79a..d8d699931ca54c0c60bcac68c19a764916d89748 100644
--- a/pyproject.toml
+++ b/pyproject.toml
@@ -1,6 +1,6 @@
 [project]
 name = "trading-agents"
-version = "0.138.01"
+version = "0.139.00"
 description = "An operator-controlled, single-user, agent-based trading system. Domain logic lives only in agents; the kernel is plumbing; contracts are the shared boundary."
 requires-python = ">=3.13"
 dependencies = [
diff --git a/uv.lock b/uv.lock
index 52323e5dfb608c91770ced5a6ffb661a5ee8a110..47357686586ba2f12200528eec0b5dce7d1c7960 100644
--- a/uv.lock
+++ b/uv.lock
@@ -3161,7 +3161,7 @@ wheels = [

 [[package]]
 name = "trading-agents"
-version = "0.138.1"
+version = "0.139.0"
 source = { virtual = "." }
 dependencies = [
     { name = "cryptography" },
````

---

## Appendix C — the 24 breaks, as exact replacements

Each old text occurs exactly once in its file after Appendix B. `⏎` is a line break. Files without a
path are in `orchestration/`.

| # | File | Replace | With | Must go red |
| --- | --- | --- | --- | --- |
| B1 | `container_sensor.py` | `untold = join_told(graph, pending, refusals, until)` | `untold = pending` | `test_a_nights_refused_app_is_told_once_and_named` |
| B2 | `container_refusals.py` | `graph.add_edge(read, node, TOLD)` | `pass` | `test_a_nights_refused_app_is_told_once_and_named` |
| B3 | `container_refusals.py` | `if ended is None or ended.astimezone(UTC).date() != until.date():` | `if ended is None:` | `test_the_next_run_and_another_credential_are_told` |
| B4 | `container_refusals.py` | `told.get((str(node.props.get("app")), names)) if names else None` | `next(iter(told.values()), None) if names else None` | `test_the_next_run_and_another_credential_are_told` |
| B5 | `container_refusals.py` | `if line and REFUSED_ANSWER not in line:` | `if False:` | `test_every_other_alarm_keeps_its_own_cause` |
| B6 | `container_refusals.py` | `return fact.get("exit_code") == _REFUSED_EXIT` | `return True` | `test_every_other_alarm_keeps_its_own_cause` |
| B7 | `container_refusals.py` | `.startswith(_RESTARTED)` | `.startswith("Persistent")` | `test_every_other_alarm_keeps_its_own_cause` |
| B8 | `container_refusals.py` | `return kind == PROVISION_FAILED` | `return True` | `test_every_other_alarm_keeps_its_own_cause` |
| B9 | `container_refusals.py` | `REFUSAL_WINDOW = timedelta(minutes=10)` | `REFUSAL_WINDOW = timedelta(hours=1)` | `test_every_other_alarm_keeps_its_own_cause` |
| B10 | `container_refusals.py` | `REFUSAL_WINDOW = timedelta(minutes=10)` | `REFUSAL_WINDOW = timedelta(minutes=5)` | `test_a_refused_start_leaves_these_alarms` |
| B11 | `container_refusals.py` | `if refusal[0] <= at <= refusal[0] + REFUSAL_WINDOW` | `if at <= refusal[0] + REFUSAL_WINDOW` | `test_every_other_alarm_keeps_its_own_cause` |
| B12 | `container_refusals.py` | `== "resolved"` | `== "never"` | `test_only_an_open_dated_escalation_that_names_a_credential_counts` |
| B13 | `container_refusals.py` | `.replace("_", "-")` | *(nothing: delete it)* | `test_only_an_open_dated_escalation_that_names_a_credential_counts` |
| B14 | `container_refusals.py` | `max(before)[1]` | `min(before)[1]` | `test_the_latest_refusal_names_the_credentials` |
| B15 | `container_sensor.py` | `worded([node.props for node in untold], refusals)` | `[node.props for node in untold]` | `test_a_nights_refused_app_is_told_once_and_named` |
| B16 | `container_brief.py` | `worded(recorded, open_refusals(graph))` | `recorded` | `test_the_brief_names_the_cause_apart_from_other_failures` |
| B17 | `container_sensor_guard.py` | `if outcome.repeats:` | `if False:` | `test_a_nights_refused_app_is_told_once_and_named` |
| B18 | `Dockerfile` | `COPY orchestration/container_refusals.py orchestration/container_refusals.py⏎` | *(nothing: delete it)* | `test_image_copies_all_sensor_modules` |
| B19 | `laws/dispatcher/laws.md` | `"StatusRequest", "Escalation"` | `"StatusRequest"` | `test_every_fire_stays_inside_the_declared_capability` |
| B20 | `container_refusals.py` | `refusals.get(str(fact.get("app", "")), [])` | `[one for each in refusals.values() for one in each]` | `test_every_other_alarm_keeps_its_own_cause` |
| B21 | `container_sensor.py` | `if message_id is not None:⏎        for node in untold:` | `if untold:⏎        for node in untold:` | `test_a_refusal_not_sent_is_told_by_the_next_fire` |
| B22 | `container_alarm_text.py` | `kind = ("", None) if words else (str(fact.get("kind", "")), _code(fact))` | `kind = (str(fact.get("kind", "")), _code(fact))` | `test_a_nights_refused_app_is_told_once_and_named` |
| B23 | `container_alarm_text.py` | `if group.words:` | `if False:` | `test_a_nights_refused_app_is_told_once_and_named` |
| B24 | `container_refusals.py` | `not isinstance(failed, list \| tuple) or not failed` | `not failed` | `test_only_an_open_dated_escalation_that_names_a_credential_counts` |

## Planner's verification — 2026-12-19

Kit OneDrive `s307-2026-12-19/handback/`.

- **Blobs:** each of the 12 Appendix B files on `08a2140f` has the blob Appendix B names and the prototype's; the branch changes those twelve, the four test files, this spec and the sprint README, nothing else. In this spec the builder changed its own sections and three errors of the planner's, each correctly: the new module is 132 lines, not 128; the red run is 8 failed, 2 passed, not 7 and 3 (the module list reaches a second test, `test_a29_sensor_has_only_log_reads_and_identity_get`); B19's file is `orchestration/laws/dispatcher/laws.md`.
- **Breaks:** the kit's `s307_breaks.py` against the builder's tests: 24 of 24 red, each on its named test, the tree clean after (`s307_breaks_builder.txt`).
- **The planner's tests in place** of the builder's: 28 passed; the builder's files restored after (`planner_tests.txt`).
- **The step the builder could not run:** `scripts/check_dependency_audit.py` in `../ta-s307`, exit 0, only the four accepted advisories (`audit.txt`). The planner did not repeat the rest of `make ci`: the remote gate ran all 16 steps on the same commit.
- **Gate:** `make gate-ran` from `../ta-s307`: GATE PROVEN for `08a2140f5f88e7dd089041af8b99b095843a5aac` (CI, CodeQL, Security Findings, attempt 1).
- **CodeQL:** 151 open on the branch against S306's 151, the same by rule, severity and path; 0 errors (`codeql_open_sprint307.txt`, now the baseline).
- **`main`:** fast-forwarded `0363c64a` → `08a2140f`, tag `v0.139.00`.
- **F1:** `s307_replay.py 2026-12-10` on `08a2140f`, the live graph only read: 26 live messages against 10 replayed, 483 alarms, 0 left untold, every text equal to the prototype's (`s307_replay_08a2140f.txt`).
- **Deploy:** on the operator's word. No injected pack moved since `s306a`'s `626cbef4`, and every pack on the 18 targets decodes to the repository's file, so an image-only retag. Images `s307` from `v0.139.00` (run 50461317486, 15 of 15); `dispatcher-cron` 07:46:57 and `status-cron` 07:47:23 UTC, both `Succeeded`; all 18 targets equal to the snapshot taken before but for those two tags (`deploy_verify_s307.txt`). `status-cron` then fired 14 times on `s307`, 07:52 to 08:57 UTC, all `Succeeded` in about 20 s with their usual line, 0 `Fault`s; no `/status` was asked in that hour, so no brief has yet been sent from `s307`. No `DeployRecord`: it records a whole-fleet tag, and 16 apps did not move. So the board read the fleet *behind* until the 16 apps followed, below.
- **Then the 16 apps**, on the operator's word (*"move the 16 apps to s307"*), the same images: the master first, then the fifteen, 09:22:53 to 09:25:24 UTC, 16 of 16 `Succeeded`; all 18 targets equal to a new snapshot but for the tag, every pack the repository's, the latest revision ready on 16 of 16, 14 agents activated, 0 `Fault`s (`deploy_verify_apps_s307.txt`). `DeployRecord` `deploy:2026-12-19T09:26:09.813420+00:00:s307:08a2140f…`; the board's own check reads *current*. All 16 were back at zero replicas by 09:31 UTC. The retag started the `operator` app, so its OpenAI key was refused again (six `Escalation`s, 09:24:37 to 09:27:54 UTC). The sensor next reads on 2026-12-21 at 22:00 UTC and covers the weekend: that refusal is then the run's one message for the app, dated Saturday, and the restarts of 22:30 join it, since a run is a UTC date (D3), as the merged code does when given these times in memory; the retag's own platform warnings may arrive in the same message.
- **Not done:** F2 (a), the night of 2026-12-21 UTC; F2 (b), the next night a credential is refused.
- **F2 (a) and (b), 2026-12-25: PASS**, the four nights of 2026-12-21 to 12-24 UTC: 12 reads and 0 sensor `Fault`s on the first; one message a night for the refused `operator` app; 315 alarms, 0 left untold; another app's alarm told at the next read. The row is in [functionality-checks](../laws/functionality-checks.md). Work-queue 151 closed.
