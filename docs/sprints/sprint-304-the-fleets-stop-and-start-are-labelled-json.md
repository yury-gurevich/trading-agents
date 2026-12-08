# Sprint 304 — The fleet's stop and start are labelled JSON, so Azure accepts them

**Phase:** Etalon-first continuous improvement (DL-19)
**Branch:** `sprint-304-the-fleets-stop-and-start-are-labelled-json`
**Status:** MERGED 2026-12-08 — `0.137.01`, fast-forwarded to `a6afe7fa`, tag `v0.137.01`, GATE PROVEN; built by Codex (`8cf6792d`, closeout `a6afe7fa`), 8 / 8 breaks red against its tests; the planner's test 52 passed in place of the builder's (with the two other fleet test files); 7 of 7 Appendix B blobs equal the prototype's; the planner's `make ci` exit 0, all 16 steps (5,638 passed, 100.00 %, audit clean: the builder's sandbox had blocked it); CodeQL 147 against 147, the same alerts, 0 errors; F1 PASS (`ArmFleet` on merged `main` starts the running `reporter`: `True`, where `main` before raised `FleetCallError 415`); DEPLOYED 2026-12-08 on the operator's word: images `s304` built from `v0.137.01` (run 48004303458, 15 of 15); `dispatcher-cron` alone retagged `s303` → `s304` at about 06:44 UTC (17:44 AEDT), `Succeeded`, equal to its snapshot but the image; the 16 apps and `status-cron` stay on `s303`; no `DeployRecord` (only the job moved; a whole-fleet record would be false); rollback `s303`, never while the fleet is stopped; F2 owed the night of 2026-12-08 UTC (22:50 stops 16, 23:30 starts 16)
**Version:** `0.137.00` → **`0.137.01`** (fix: S302's sleep never reached Azure in a form it accepts)
**Effort:** S
**Decisions:** [DL-341](../design-log.md) (five decisions, each with what it ruled out) · [DL-338](../design-log.md) (the fleet's sleep, S302) · work-queue 131 (a)

> **Why a fix.** The dispatcher's law already promises that the fleet's sleep stops and starts the
> apps (`DSP-TRG-08`, `DSP-SEC-05`); on its first night every call was refused, because the request
> carried the wrong label. No new capability. Full cycle: a Python module changes.

---

## 🔴 MUST RULE — read the laws for every element you touch, BEFORE you write any code

**This is a gate, not advice. Do not open an editor until step 5 is done.**

| Location | What lives there | How to treat it |
| --- | --- | --- |
| `orchestration/laws/dispatcher/laws.md` | The dispatcher's **locked constitution** (v1.14) | **LOCKED.** This sprint's amendment to v1.15 is given in full in Appendix B; apply it, never edit it |
| `orchestration/laws/dispatcher/test-plan.md` | Proven (🟩) vs unproven (⬜) per clause | The `DSP-SEC-05` row names your test: keep the name |
| `docs/laws/*.md` | Conventions, ledger, INDEX, drift register | `drift-register.md` is the one file you may append to |

Binding sections here: **`SEC`**, **`FAIL`**, **`TRG`**.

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

**No new clause, no contracts change; one clause's text is sharpened.** `DSP-SEC-05` already fixes
the three calls the sleep makes; it now also says each is labelled `application/json`. Dispatcher
law v1.14 → v1.15, 69 / 72 unchanged. The amendment, its test-plan row and both rollup rows are in
Appendix B.

### Element → law map

| Element you will touch | Law file(s) to read first | Why it binds |
| --- | --- | --- |
| `orchestration/fleet_arm.py` | dispatcher `laws.md` + `test-plan.md`; `docs/laws/conventions.md` | `DSP-SEC-05` (the three calls, now each labelled), `DSP-FAIL-07` (a refusal is one word) |
| `tests/test_fleet_arm.py` | the same | `DSP-SEC-05` (the new test is named in its row) |
| `docs/laws/INDEX.md`, `docs/laws/ledger.md` | none (rollups) | v1.15, 69 / 72 |

⚠️ **Nothing but the label changes.** The URL, the API version, the empty POST body, the identity
call, the 409 rule and every failure word stay as they are, and every existing test in
`tests/test_fleet_arm.py`, `tests/test_fleet_sleep_fire.py` and `tests/test_fleet_sleep_guard.py`
passes unchanged. If your change would alter one, stop and report.

---

## Goal

Every call the fleet's sleep makes to Azure Resource Manager leaves the process labelled
`Content-Type: application/json`, the POST to `stop` or `start` with its empty body, so ARM answers
202 where it answered 415; a test reads the label through urllib's own HTTPS handler, the step that
put the wrong one there.

## Why (context)

S302 ([DL-338](../design-log.md)) taught the dispatcher's fires to stop the 16 apps once the night's
run has its `Snapshot` and start them from 23:30 UTC. Its first weekday night was `sched-2026-12-07`
(the job on `s303`). The run went normally; the four fires from 22:50 to 23:20 UTC each asked all 16
apps to stop, and ARM refused every call with **415 Unsupported Media Type**. Nothing slept; nothing
else changed (`DSP-FAIL-07` held: placement, lines, exit codes and records as before). S302's F2 is
**verified failing**.

The cause is urllib's, and the spec's probe could not see it. `ArmFleet._call` sends a POST with
`data=b""` and no `Content-Type`; urllib's `AbstractHTTPHandler.do_request_` then labels the body
`application/x-www-form-urlencoded`, and ARM refuses that label. S302's probe (2026-12-05) drove stop
and start with `az rest`, which labels its calls JSON; the tests' fake opener receives the `Request`
before urllib's handler adds the label, so no test could catch it.

### Measured, 2026-12-07 and 2026-12-08 — read these before designing

| Claim | Value | How it was measured |
| --- | --- | --- |
| The night's fires | 22:50, 23:00, 23:10, 23:20 UTC: `error fleet stop: 0 stopped, 0 already, 0 busy, 16 failed (415)`; 22:00 to 22:40 and 23:30 to 23:50: `fleet start: 0 started, 16 already, 0 busy, 0 failed` | *[measured 2026-12-08]* Log Analytics `ContainerAppConsoleLogs_CL`, job `dispatcher-cron`, 12 executions all `Succeeded` |
| The records | 4 `DispatchFire` with `fleet_action` `stop`, `fleet_failed` 16, `fleet_error` `415`; 4 `Fault`s `FleetNotSleptError` *"fleet stop failed on 16 apps: 415"*, capability `fleet_sleep` | *[measured 2026-12-08]* live graph, read-only |
| The run itself | `DeliberationRun` 22:46 UTC, 1 real debate (MSFT), 0 failed open | *[measured 2026-12-08]* live graph, read-only |
| The request as built, on a real app | `POST .../containerApps/reporter/start?api-version=2024-03-01`, `data=b""`, no label (urllib sends `application/x-www-form-urlencoded`): **415** | *[measured 2026-12-08 02:43 UTC]* the planner's own ARM token, urllib, `fleet_arm`'s request shape; `reporter` was `Running`, so the call could change nothing |
| The same request labelled `application/json` | **202**; the app read `Running`, `Succeeded` 20 s later | *[measured 2026-12-08]* the same probe |
| `ArmFleet` itself, the identity answered with the planner's token | `main` `901b1e51`: `act("reporter", "start")` raises `FleetCallError: 415`; the prototype `c2379ca2`: `True` | *[measured 2026-12-08]* kit `f1_arm.py`, `f1_on_main_901b1e51.txt`, `f1_on_proto_c2379ca2.txt` |
| A GET of the app labelled `application/json` | 200, `runningStatus` read, as unlabelled | *[measured 2026-12-08]* the same probe |
| An app that does not exist | 404 `ResourceNotFound` for every label: ARM finds the app before it reads the body, so a probe on a missing app cannot show this defect | *[measured 2026-12-08]* the same probe |
| Whether a POST with no body at all (`data=None`) is accepted | not known | *[ASSUMED — not measured]*: it would stop a real app to find out, and DL-341 D1 does not need it |
| The start POST, live | never called: every app was already running at every start fire | *[measured 2026-12-08]*: the fires' lines above; the fix's F2 is its first live call |

---

## Scope — and what is deliberately NOT here

1. **The failing test first.** `test_every_arm_call_leaves_labelled_json_as_urllib_sends_it` in
   `tests/test_fleet_arm.py`: the port reads one app's status, stops it and starts it against
   recorded replies; each of the three ARM requests the opener received is passed through
   `urllib.request.HTTPSHandler().https_request` (the handler given an `OpenerDirector` parent),
   and the label each would leave with is `application/json`. On the unchanged code it reads
   `[None, 'application/x-www-form-urlencoded', 'application/x-www-form-urlencoded']`.
2. **The fix** (Appendix B): one constant, `JSON = "application/json"`, and one header in
   `ArmFleet._call`, so the GET and both POSTs carry it.
3. **The law text** (Appendix B): `DSP-SEC-05` says each call is labelled `application/json`;
   dispatcher law v1.15; the `DSP-SEC-05` test-plan row names the new test; `ledger.md` and
   `INDEX.md` rows read v1.15, 69 / 72.
4. **The version** (Appendix B): `0.137.01` in `pyproject.toml` and `uv.lock`.

### Out of scope (do NOT build this sprint)

- **The identity call.** It goes to the platform's local endpoint with a GET and no body; it worked
  every fire. Not labelled.
- **The sensor's Log Analytics call** (`orchestration/container_logs.py`): it labels its JSON body
  already and read rows the same night.
- **Telling the operator about a `fleet_sleep` `Fault`.** The four Faults were written as
  `DSP-FAIL-07` says; whether the brief should carry them is a separate question.
- **No new clause, no contracts change, no ADR reversal.**

### The road not taken (LAW-06)

- **A POST with no body (`data=None`).** Rejected: not measured against ARM (finding out stops a
  real app), and it would change S302's pinned `request.data == b""`.
- **Labelling the POSTs only.** Rejected: two header sets for one constant; a labelled GET was
  measured 200, so one header serves all three calls.
- **Asserting the header on the `Request` as built.** Rejected as the only test: the defect lives in
  the step after it. The test reads the label the handler would send, which is where the 415 came
  from.
- **Re-probing with `az rest`.** Rejected: that is how S302's probe missed it.

---

## The design decisions — made, and recorded in DL-341

1. **D1 — every ARM call is labelled `application/json`; the POST body stays empty.** The measured
   202.
2. **D2 — the test runs the recorded requests through urllib's own HTTPS handler.**
3. **D3 — `DSP-SEC-05` names the label; v1.15; 69 / 72; `0.137.01`, a fix.**
4. **D4 — the deploy retags `dispatcher-cron` alone, on the operator's word.** The apps and
   `status-cron` never call ARM.
5. **D5 — an external API is probed through the code's own request, never only through a CLI.**
   A planner's rule from here on, stated in DL-341.

---

## Blast radius — measured 2026-12-08

| What | Detail |
| --- | --- |
| Files changed | `orchestration/fleet_arm.py` (148 → 149 lines); `tests/test_fleet_arm.py` (119 → 135, the builder's test); `orchestration/laws/dispatcher/laws.md`, `test-plan.md`; `docs/laws/ledger.md`, `INDEX.md`; `pyproject.toml`, `uv.lock` |
| Agents affected | none: `orchestration` only; no import added |
| Contract change? | no |
| Graph vocabulary change? | no |
| New env keys / tunables | none |
| Deploy implication | image-only retag of `dispatcher-cron` (images built from merged `main`) |
| Rollback | `dispatcher-cron` back to `s303`; nothing else moves. A retag does not restart a stopped app: if the fleet is stopped when the job is rolled back, the old image's start (the same defect) cannot start it, so start the 16 apps by hand (`az containerapp start`), master first, or roll back only after 23:30 UTC with every app running |

---

## Steps, in order

1. **Read the laws** (MUST RULE above) and write the Law reading record.
2. **Plant the failing test first** and watch it fail. Paste the red output.
3. **Apply Appendix B** with `git apply`; check the seven blob ids.
4. **Run the tests green.** Paste the output.
5. **Prove the guards can fail** — Appendix C's eight breaks, each red, each restored.
6. **`make ci` green** — every step, **redirected to a file, never piped**.
7. **Fill the handback sections** at the bottom of this file.

---

## Test plan

| # | Test | Plants | Must prove |
| --- | --- | --- | --- |
| L1 | 🎯 `test_every_arm_call_leaves_labelled_json_as_urllib_sends_it` (`DSP-SEC-05`) | `arm(TOKEN, {"properties": {"runningStatus": "Running"}}, b"", b"")`; `status`, `act(stop)`, `act(start)` on `master` | the opener's three ARM requests (after the identity call), passed through `HTTPSHandler().https_request` with an `OpenerDirector` parent, are `GET`, `POST`, `POST`, and each `get_header("Content-type")` is `application/json` |
| E1 | `test_stop_and_start_post_to_the_app_and_a_202_is_done` (existing, unchanged) | as today | the POST body is still `b""` |

The red run: `tests/test_fleet_arm.py` with L1 added, on the unchanged code: **1 failed, 25 passed**;
L1's assertion shows `[None, 'appli...m-urlencoded'] == ['application...ication/json']`. The green
run with Appendix B: **26 passed**; with `test_fleet_sleep_fire.py` and `test_fleet_sleep_guard.py`
added, **52 passed**.

---

## Success factors

- [x] L1 red on the unchanged code, green after Appendix B (both outputs pasted).
- [x] The seven files equal Appendix B's blob ids after `git apply`.
- [x] Every existing test passes unchanged.
- [x] Law-cycle question answered: no new clause; `DSP-SEC-05`'s text, v1.15, 69 / 72 (Appendix B).
- [x] Appendix C's eight breaks each red on their named test, each restored.
- [x] Every touched module < 200 lines.
- [ ] `make ci` exit 0, 100.00 % coverage (a step the sandbox cannot run named "not done").

---

## Traps

🪤 **The fake opener never sees urllib's label.** `Opener` records the `Request` before any handler
runs, so `request.get_header("Content-type")` on it reads `None` whether or not urllib would add a
form label. L1 must pass each request through `HTTPSHandler().https_request` first. A bare
`HTTPSHandler()` raises `AttributeError: ... 'parent'`: call `handler.add_parent(OpenerDirector())`.
🪤 **urllib stores a header as `Content-type`** (`str.capitalize`); read it with
`get_header("Content-type")`.
🪤 **The identity request is the opener's first call** and is not an ARM call; L1 reads
`opener.calls[1:]`.
🪤 **`fleet_arm.py` is 149 lines after the fix**, one under the warning; do not grow it.

---

## Guardrails (every sprint)

- No agent imports another agent; kernel imports nothing above it (`import-linter`).
- Every module < 200 lines (warn at 150). 📌 `orchestration/fleet_arm.py` **149**,
  `tests/test_fleet_arm.py` **135**.
- Module docstring declares `Agent:` / `Role:` / `External I/O:`.
- `make ci` **every step** green, **100.00 %**. **Never measure the gate through a pipe.**
- The version bump is Appendix B's; no `uv lock`, no `uv sync`.
- Secrets never through the worktree — the worktree has **no `.env`**, and nothing here needs one.

---

## Sequencing after merge (the planner's)

1. The planner's test in place of the builder's; Appendix C's eight breaks against the builder's
   test; the planner's own `make ci`; push; **`make gate-ran`** from `../ta-s304` (check the SHA);
   CodeQL set-diff against 147 after the branch's CI; fast-forward `main`; tag `v0.137.01`.
2. **F1, $0, no state change:** on merged `main`, kit `f1_arm.py` drives `ArmFleet` itself, the
   identity call answered with the planner's ARM token and every ARM call sent by urllib:
   `act("reporter", "start")` on the running `reporter` returns `True` (202), where `main` before
   the merge raised `FleetCallError: 415` (kit `f1_on_main_901b1e51.txt`), and the app reads
   `Running`, `Succeeded` after it.
3. **Deploy, on the operator's word:** images from merged `main`; `dispatcher-cron` alone retagged;
   read back equal to the snapshot before it but for the tag. Rollback in the Blast radius row.
4. **F2, the first weekday night after it:** the first fire from 22:50 UTC after the run's
   `Snapshot` prints `fleet stop: 16 stopped`, the apps read `Stopped`; the 23:30 fire prints
   `fleet start: 16 started`; no `fleet_sleep` `Fault`; the next night's run normal (ACCEPTANCE as
   before). This closes S302's F2 too.

---

## Handover — paste this to Codex

```text
You are building Sprint 304 in the worktree ../ta-s304, on the branch
sprint-304-the-fleets-stop-and-start-are-labelled-json. Never work on main.

Read docs/sprints/sprint-304-the-fleets-stop-and-start-are-labelled-json.md, whole, before
anything else. It is the spec, and its bottom sections are your handback. Every decision is made:
Appendix B is the whole production change (7 files, the law text and the version included), and
you write one test in tests/test_fleet_arm.py.

In order:
1. Read orchestration/laws/dispatcher/laws.md and test-plan.md, docs/laws/conventions.md and
   docs/laws/drift-register.md, and DL-341 in docs/design-log.md. Fill the Law reading record in
   the spec BEFORE any change. The law-cycle answer: No new clause, no contracts change;
   DSP-SEC-05's text names the label, written in full in Appendix B (v1.15, 69 / 72).
2. Add test_every_arm_call_leaves_labelled_json_as_urllib_sends_it to tests/test_fleet_arm.py as
   the Test plan's L1 describes, its docstring citing DSP-SEC-05. Run
     uv run --no-sync pytest tests/test_fleet_arm.py --no-cov -q -p no:cacheprovider
   with PYTHON_DOTENV_DISABLED=1 on the unchanged code, and paste the output into the Closeout.
   Expected: 1 failed, 25 passed.
3. Apply Appendix B: save its diff block to a file outside the repository's tracked files and run
   git apply on it. Then git hash-object on the 7 files must print the 7 blob ids Appendix B gives.
4. Run
     uv run --no-sync pytest tests/test_fleet_arm.py tests/test_fleet_sleep_fire.py tests/test_fleet_sleep_guard.py --no-cov -q -p no:cacheprovider
   with PYTHON_DOTENV_DISABLED=1: 52 passed.
5. Plant the 8 breaks of Appendix C one at a time. Each must go red on the test named for it.
   Restore each with git checkout of that file before the next (commit your work first).
6. Run uv run --no-sync ruff format on the test file, then make ci redirected to a file, and read
   the file. If a step cannot run in your sandbox (the dependency audit needs a network), say
   "not done" for that step and paste its lines.
7. Fill Test plan results, Closeout and Return notes; set Status to BUILT here and in this sprint's
   row of docs/sprints/README.md (the row's status cell must lead with BUILT). Commit on the branch.

DO NOT: run uv lock or uv sync; change the version beyond Appendix B; make any network call or
call Azure; change any file Appendix B does not name except tests/test_fleet_arm.py, this spec
and docs/sprints/README.md; change any existing test; add a design-log entry; edit
docs/STATE.md, docs/work-queue.md or docs/design-log.md; add a noqa; paste a whole make ci log
into the spec; measure make ci through a pipe.

Traps: the fake Opener records the Request before urllib's handler runs, so the label must be
read after HTTPSHandler().https_request(request); a bare HTTPSHandler() has no parent, give it one
with handler.add_parent(OpenerDirector()); urllib stores the header as "Content-type"; the
opener's first call is the identity GET, not an ARM call, so read opener.calls[1:];
orchestration/fleet_arm.py is 149 lines after Appendix B, do not grow it; apply the diff, never
retype it; ruff format is a pre-commit hook; every module under 200 lines.

Two tiers of trouble. A wrong path, count or command in this spec whose intent is plain: correct
it, go on, and record it in the Return notes. A blob id that does not match after a clean git
apply, a law that contradicts the spec, an existing test that fails, or a break that stays green:
STOP and report. State anything not done as "not done" or "verified failing". Never write a Result
for work you have not done.

Handback checklist, each answered in the Closeout:
 1. Law reading record filled before the first change; the law-cycle answer with its reason.
 2. Red output of step 2 pasted.
 3. The 7 blob ids after git apply, as printed.
 4. Green output of step 4 pasted.
 5. git diff --stat against the base: exactly Appendix B's 7 files, tests/test_fleet_arm.py, this
    spec and docs/sprints/README.md.
 6. The 8 breaks, one line each: the test that went red, and restored.
 7. The line count of tests/test_fleet_arm.py.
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
| `orchestration/fleet_arm.py` and `tests/test_fleet_arm.py` | dispatcher `laws.md` v1.14 and `test-plan.md`, whole; `docs/laws/conventions.md` and `drift-register.md`, whole; DL-341 | DSP-SEC-05, DSP-FAIL-07, DSP-TRG-08, DSP-NEV-06; conventions §§3, 4, 7 | No: follow DL-341 and Appendix B exactly; test the three ARM requests through urllib's HTTPS handler, preserving the empty POST body. Read and recorded 2026-12-08 before any code change. |
| Appendix B law amendment and rollups | same readings; `docs/laws/INDEX.md` | DSP-SEC-05; conventions §4 | No: apply the supplied v1.15 amendment and retain 69 / 72. |

**Law-cycle question — does this sprint change `contracts/` or add a new guarantee?** No new clause, no contracts change. DSP-SEC-05 already governs the sleep's three calls; its text names the JSON label in full in Appendix B, dispatcher v1.15, 69 / 72 unchanged.

**Contradictions found between a law and this spec:** None in the required behavior; Appendix B is the authorized locked-law amendment.

**Laws found silent where a decision was needed:** None; DL-341 D1–D5 settle the decisions before this build.

**Clauses that were ⬜ and are now proven:** None; DSP-SEC-05 was already green. The amended clause is re-proven by L1 and the existing fleet tests below.

---

## Test plan results — fill at handback

| Plan # | Final test name | File | Status | Clause(s) cited |
| --- | --- | --- | --- | --- |
| L1 | `test_every_arm_call_leaves_labelled_json_as_urllib_sends_it` | `tests/test_fleet_arm.py` | PASS: red first, then green; B1–B6 red/restored | DSP-SEC-05 |
| E1 | `test_stop_and_start_post_to_the_app_and_a_202_is_done` | `tests/test_fleet_arm.py` | PASS unchanged; B7–B8 red/restored | DSP-SEC-05 |

**Tests added beyond the plan:** None. Exactly L1 was added; every existing test is unchanged.

---

## Closeout — evidence

**Status:** BUILT 2026-12-08 (the builder's); MERGED 2026-12-08 by the planner, see the header and *Planner's verification* at the end. In the builder's run: local implementation and test proof complete; dependency audit not done.

**Implementation commit:** `8cf6792d55e73e52ef2c9da169dfcad1ab96914f` on `sprint-304-the-fleets-stop-and-start-are-labelled-json`; this handback is committed afterward on the same branch.

**Law record and law cycle:** The Law reading record above was filled before the test or production edits. No new clause, no contracts change: DSP-SEC-05 already governs the three calls, and Appendix B names the label (v1.15, 69 / 72).

**Tree the proofs ran in (and `.env` present?):** `C:\Users\yury_\Downloads\project\ta-s304`, the named sprint branch, base `b6cca100d26724ae4feb3b35cab3b672db19b05f`; `.env` present: `False`. PYTHON_DOTENV_DISABLED=1 throughout pytest; UV_NO_SYNC=1 and UV_OFFLINE=1 for Make and hooks. No network or Azure command was run.

**Result:** Appendix B applied verbatim; all seven blobs matched immediately after apply and again after mutation restoration. L1 failed on unchanged production (1 failed, 25 passed), then the three fleet files passed (52 passed). All eight breaks went red and were restored. The full pytest result and partial CI verdicts are pasted below; make ci exit 0 is not met because the dependency audit is not done.

**Files changed:** Exactly Appendix B's seven paths, `tests/test_fleet_arm.py`, this spec and `docs/sprints/README.md`; no contracts change. Against base `b6cca100d26724ae4feb3b35cab3b672db19b05f`:

<!-- s304-stat-start -->

```text
docs/laws/INDEX.md                                 |   2 +-
 docs/laws/ledger.md                                |   2 +-
 docs/sprints/README.md                             |   2 +-
 ...-the-fleets-stop-and-start-are-labelled-json.md | 160 +++++++++++++++++----
 orchestration/fleet_arm.py                         |   3 +-
 orchestration/laws/dispatcher/laws.md              |  10 +-
 orchestration/laws/dispatcher/test-plan.md         |   4 +-
 pyproject.toml                                     |   2 +-
 tests/test_fleet_arm.py                            |  16 +++
 uv.lock                                            |   2 +-
 10 files changed, 167 insertions(+), 36 deletions(-)
```

<!-- s304-stat-end -->

**Seven blobs after git apply:** `git hash-object docs/laws/INDEX.md docs/laws/ledger.md orchestration/fleet_arm.py orchestration/laws/dispatcher/laws.md orchestration/laws/dispatcher/test-plan.md pyproject.toml uv.lock`, exit 0; output in that order:

```text
8e8738874072acd3a3320f3c54820bdb26f48c3d
6355715904dd2ff3e2e0380783ba8ccf6148683d
5f19e65c63b3b7aec834e9089b016034e3d51bd7
ed0f06a350f58052f854bf8ba854925d4515cfe6
8e8fc9373d5526e7305e584b70099b2c43810092
86a8ab999a7e1652bd6e11bfa936284d50825cbb
6ddd359e4a7fd324b3ae9af588d531996f27cc6a
```

**Design decisions:** recorded as [`DL-341`](../design-log.md) by the planner; nothing new.

**Proof — the red run first:** `PYTHON_DOTENV_DISABLED=1 uv run --no-sync pytest tests/test_fleet_arm.py --no-cov -q -p no:cacheprovider`, exit 1, production unchanged.

```text
F.........................                                               [100%]
================================== FAILURES ===================================
_________ test_every_arm_call_leaves_labelled_json_as_urllib_sends_it _________
tests\test_fleet_arm.py:30: in test_every_arm_call_leaves_labelled_json_as_urllib_sends_it
    assert [request.get_header("Content-type") for request in requests] == [
E   AssertionError: assert [None, 'appli...m-urlencoded'] == ['application...ication/json']
E
E     At index 0 diff: None != 'application/json'
E     Use -v to get more diff
=========================== short test summary info ===========================
FAILED tests/test_fleet_arm.py::test_every_arm_call_leaves_labelled_json_as_urllib_sends_it
1 failed, 25 passed in 1.82s
```

**Proof — the green run:** `PYTHON_DOTENV_DISABLED=1 uv run --no-sync pytest tests/test_fleet_arm.py tests/test_fleet_sleep_fire.py tests/test_fleet_sleep_guard.py --no-cov -q -p no:cacheprovider`, exit 0.

```text
....................................................                     [100%]
52 passed in 2.26s
```

**Guards planted:** committed implementation first; one exact Appendix C replacement at a time, each restored with `git checkout -- orchestration/fleet_arm.py` before the next. Each named test ran with `PYTHON_DOTENV_DISABLED=1 uv run --no-sync pytest tests/test_fleet_arm.py::<test> --no-cov -q -p no:cacheprovider`.

```text
B1: test_every_arm_call_leaves_labelled_json_as_urllib_sends_it: exit 1; red=True; restored=True
B2: test_every_arm_call_leaves_labelled_json_as_urllib_sends_it: exit 1; red=True; restored=True
B3: test_every_arm_call_leaves_labelled_json_as_urllib_sends_it: exit 1; red=True; restored=True
B4: test_every_arm_call_leaves_labelled_json_as_urllib_sends_it: exit 1; red=True; restored=True
B5: test_every_arm_call_leaves_labelled_json_as_urllib_sends_it: exit 1; red=True; restored=True
B6: test_every_arm_call_leaves_labelled_json_as_urllib_sends_it: exit 1; red=True; restored=True
B7: test_stop_and_start_post_to_the_app_and_a_202_is_done: exit 1; red=True; restored=True
B8: test_stop_and_start_post_to_the_app_and_a_202_is_done: exit 1; red=True; restored=True
8 of 8 red; each restored with git checkout
```

**Module line counts:** `orchestration/fleet_arm.py`: 149; `tests/test_fleet_arm.py`: 135 (UTF-8 splitlines). Both below 200. After mutation restoration, `uv run --no-sync ruff format tests/test_fleet_arm.py` printed `1 file left unchanged`.

**`make ci`:** redirected directly to `C:\Users\yury_\AppData\Local\Temp\s304-proof-20261208\make-ci.txt`, never piped; exit **2**. Read the file; the log-derived verdict excerpt is below. Steps 1–13 passed. Step 14 is **not done**; Make stopped there. Steps 15 and 16 are **not done within make ci**, then passed separately (output below). The external Python startup guard was first verified through Make using a harmless script of the audit's basename: exit 2, `Error 86`, no script body run. It blocks the real audit before launch; Python external sockets/DNS are also blocked, with loopback retained for local tests. This guard is proof tooling outside the repository.

```text
01. ruff: PASS | uv run ruff check . --output-format=github
02. format: PASS | uv run ruff format --check .
03. mypy: PASS | uv run mypy kernel contracts agents orchestration surfaces
04. import-linter: PASS | uv run lint-imports
05. module size: PASS | uv run python scripts/check_module_size.py kernel contracts agents orchestration surfaces tests scripts
06. module header: PASS | uv run python scripts/check_module_header.py kernel contracts agents orchestration surfaces scripts
07. law coverage: PASS | uv run python scripts/check_law_coverage.py
08. PARAM/settings sync: PASS | uv run python scripts/check_param_law_sync.py
09. sprint status: PASS | uv run python scripts/check_sprint_status.py
10. tracker size: PASS | uv run python scripts/check_tracker_size.py
11. markdown links: PASS | uv run python scripts/check_markdown_links.py
12. version scheme: PASS | uv run python scripts/check_version_scheme.py
13. pytest: PASS | uv run pytest
14. dependency audit: not done (blocked before launch; network forbidden) | uv run python scripts/check_dependency_audit.py
15. detect-secrets: not done within make ci; PASS separately (exit 0)
16. untracked secrets: not done within make ci; PASS separately (exit 0)
Evidence: silent commands 1-12 passed because Make reached their next recipe; pytest's totals and coverage follow.
1909 files already formatted
Success: no issues found in 1341 source files
Contracts: 5 kept, 0 broken.
TOTAL                                                           22990      0   4912      0  100.00%
Required test coverage of 100.0% reached. Total coverage: 100.00%
========= 5638 passed, 8 skipped, 2470 warnings in 694.81s (0:11:34) ==========
NOT DONE: dependency audit blocked before launch; network forbidden by Sprint 304.
make: *** [Makefile:60: ci] Error 86
MAKE_CI_EXIT=2
```

Separate secrets checks, same tree, after Make stopped:

```text
Detect secrets...........................................................Passed
DETECT_SECRETS_EXIT=0
detect-secrets (untracked): no untracked files to scan
UNTRACKED_SECRETS_EXIT=0
```

**`make gate-ran`:** the planner's, after push.

**Not met / verified failing:** Full make ci green / exit 0: verified failing (exit 2). Dependency audit: not done (network forbidden). Steps 15–16 in that Make invocation: not done; separately passed as shown. Push, remote gate, merge, tag, Azure/deployment and live F1/F2: not done, left to the planner/operator. No unexpected existing-test failure, surviving break, or blob mismatch occurred.

---

## Return notes

- Built in the requested worktree and branch. No path/count/command correction to the spec was needed; the test is exactly 135 lines after formatting.
- No new design decision or design-log entry; DL-341 and the exact Appendix govern this work. Only the ten allowed files changed. No lock/sync command, push, merge or Azure call.
- The first commit attempt's whitespace hook trimmed a blank pytest-output line; restaged and committed with all hooks passing. The preserved red assertion, counts and exit status are unchanged.
- Carry forward the dependency audit and remote/live gates. Local test success is not a deployed 202 or F2 proof. The full CI log is outside the repository; only verdicts, totals and blocking lines are pasted here.

---

## Closeout of the planner's prototype — measured 2026-12-08

Prototype `../proto-s304`, local branch `proto-s304` (never pushed), on `main` `901b1e51`, commit
`c2379ca2`. Kit OneDrive `wq131b-2026-12-08/`.

- **Red**, L1 added to `tests/test_fleet_arm.py` on the unchanged code (`../ta-s304`, `main`
  `901b1e51`): **1 failed, 25 passed**, L1 failing on
  `[None, 'appli...m-urlencoded'] == ['application...ication/json']` (kit `red_on_unchanged.txt`).
- **Green** on `c2379ca2`: `tests/test_fleet_arm.py` **26 passed**; with the two other fleet test
  files, **52 passed**.
- **`make ci`** on `c2379ca2` (redirected to kit `proto_make_ci_c2379ca2.txt`): **exit 0, all 16 steps; 5,638 passed, 8 skipped, 100.00 %**; the
  dependency audit clean but the one accepted advisory; detect-secrets and the untracked scan passed.
- **Breaks: 8 of 8 red** on `c2379ca2`, each on its named test, the tree clean after (kit `s304_breaks_c2379ca2.txt`).
- **Dry run** in `../ta-s304`: (`main` `901b1e51`, its venv synced by the planner with `uv sync --frozen`):
  Appendix B's block, cut from this spec as assembled, `git apply` exit 0; **0 of 7** blobs differ;
  with the planner's test file in place, the three fleet test files **52 passed**; the tree clean
  after (kit `dry_run_from_spec.txt`).
- **On the live ARM, the planner's own token** (kit `probe415.py`, 2026-12-08 02:43 UTC): the
  request as `main` builds it, to the running `reporter`'s `start`, **415**; labelled
  `application/json`, **202**; a GET labelled JSON, 200; a missing app, 404 for every label.
- **`ArmFleet` itself on the live ARM** (kit `f1_arm.py`, the identity call answered with the
  planner's token): `main` `901b1e51` raises `FleetCallError: 415` on the running `reporter`'s
  start; the prototype returns `True`; the app read `Running`, `Succeeded` after each.

---

## Appendix B — the change, measured on the planner's prototype

7 files. Apply the block below with `git apply`; then `git hash-object` on each file must print:

```text
8e8738874072acd3a3320f3c54820bdb26f48c3d  docs/laws/INDEX.md
6355715904dd2ff3e2e0380783ba8ccf6148683d  docs/laws/ledger.md
5f19e65c63b3b7aec834e9089b016034e3d51bd7  orchestration/fleet_arm.py
ed0f06a350f58052f854bf8ba854925d4515cfe6  orchestration/laws/dispatcher/laws.md
8e8fc9373d5526e7305e584b70099b2c43810092  orchestration/laws/dispatcher/test-plan.md
86a8ab999a7e1652bd6e11bfa936284d50825cbb  pyproject.toml
6ddd359e4a7fd324b3ae9af588d531996f27cc6a  uv.lock
```

The block (`git diff` from `main` `901b1e51` to the prototype's `c2379ca2`, these 7 files only; four backticks fence it, because the docs hold code blocks):

````diff
diff --git a/docs/laws/INDEX.md b/docs/laws/INDEX.md
index e964710b..8e873887 100644
--- a/docs/laws/INDEX.md
+++ b/docs/laws/INDEX.md
@@ -52,7 +52,7 @@ Each agent's law files live at `agents/<name>/laws/`:
 | curator | ✅ LOCKED v1.1 (S205) | 23 / 47 | S205 rewrites and proves `CUR-TYP-01`; counters are clauses proven / clauses declared |
 | researcher | ✅ LOCKED v1.2 (DL-203) | 20 / 43 | DL-203 reconciles `PARAM` only; S205 rewrites and proves `RES-TYP-01`; counters are clauses proven / clauses declared |
 | master | ✅ LOCKED v1.12 (S277, DL-289) | 33 / 58 | S277 (DL-289 amendment 4) re-proves every-candidate probing, later proven fallback/key handover, refusal and unanswered pass-over, and recorded llm_fallbacks; no clause added. S276 (DL-289 amendment 1) adds and proves MST-OUT-05, MST-NEV-08 and MST-FAIL-08; amended MST-OUT-04, MST-NEV-07 and MST-OBS-04 re-proven for ordered candidate choice, key containment and recorded passed-over outcomes. Before that S272 (DL-297) adds and proves MST-TRG-03, MST-ORD-04 and MST-OBS-05 and proves amended MST-OUT-03; DRIFT-113 corrected, recovery at boot not built; before that S262 (DL-282) amends and re-proves `MST-OUT-04` for selected-vendor readiness and adds and proves `MST-NEV-07` for validated probe/key selection; DRIFT-105 corrected; before that S251 adds and proves `MST-FAIL-07` (the start-up refusal of an unhonourable remediation mode; remediation outside the constitution until DL-36 C/D; DRIFT-059); S244 amends and proves `MST-TRG-01`/`MST-ORD-02`, re-proves `MST-STA-02`/`MST-IDM-01`, and adds and proves `MST-IDM-03` (boot-id replay), `MST-ORD-03` (concurrent EHLO) and `MST-FAIL-06` (loud budget exhaustion), DRIFT-091; S232 adds and proves `MST-DEP-05` (substrate-only imports) and corrects `MST-NEV-01`/`MST-SEC-03`/`MST-DEP-03` to name the pack data actually consulted; DL-203 reconciles `PARAM` only; S217 adds and proves `MST-OUT-04` whole-fleet readiness and `MST-FAIL-05` classification; S205 rewrites and proves `MST-TYP-01`; S188 adds and proves credential-test handover guards; RSA/Key Vault clauses deferred S74; S204 gives every clause a row and makes rowless clauses a hard gate |
-| dispatcher | ✅ LOCKED v1.14 (S302, DL-338) | 69 / 72 | S302 (DL-338) adds and proves DSP-IDN-07, DSP-TRG-08, DSP-NEV-06, DSP-FAIL-07, DSP-SEC-05, DSP-DEP-03 and DSP-OBS-07 (the fleet's apps are stopped once the night's run has its Snapshot and started again after the window, as the job's identity holding read, start and stop on the resource group only; a failure is one Fault and never changes the fire), and amends the purpose line, DSP-IDN-03, DSP-SEC-03, DSP-DEP-01, DSP-OBS-05 and CAP. S301 (DL-337) adds and proves DSP-TRG-07 (status fires are the job `status-cron`, every five minutes all day, at most 240 s), DSP-SEC-04 (the job holds the graph and the bot only) and DSP-DEP-02 (every deploy path keeps it). S300 (DL-336) adds and proves the status reader's eight clauses (DSP-IDN-06, DSP-IN-06, DSP-TRG-06, DSP-OUT-11, DSP-NEV-05, DSP-IDM-05, DSP-FAIL-06, DSP-OBS-06: the operator's `/status` answered once, to the operator's chat only, with the newest scheduled run's brief) and amends the purpose line, DSP-IDN-03, DSP-SEC-02, DSP-DEP-01 and CAP. S298 (DL-334) adds and proves DSP-OBS-05 (every fire leaves one `DispatchFire` record of what it did, after its dispatch and before the sensor) and DSP-FAIL-05 (a record that cannot be written is one Fault and one line, never a change to the fire), and amends the purpose line, DSP-IDN-03's scope and CAP. S297 (DL-333) amends and re-proves DSP-FAIL-01 (a refused send's fault names Telegram's own reason as one word, and no later step replaces the first failure's word) and DSP-OUT-05 (the held-run notice promises no answer cadence); no clause added; count unchanged. S296 (DL-332) adds and proves DSP-TRG-05 (a held fire stays on the operator's bot until 30 s before the next tick and acts on a press at once) and DSP-PERF-02 (a press acknowledged within seconds), and amends DSP-STA-02, DSP-OBS-04 and CAP (`wait_answer`). S287 (DL-311) adds and proves DSP-OUT-10 (the brief's book lines: the held names past their declared target and the forecast's odds, from the active Positions and the session's held claims read by key), amends DSP-DEP-01 and CAP for the Position and BarrierForecast reads, and moves DSP-OUT-09 back under Outputs. S285 (DL-309) adds and proves DSP-NEV-04 (a placed run is never held again) and DSP-OBS-04 (each fire's line says what it did), amends DSP-TRG-01 and DSP-PERF-01 (the last placing fire is the 23:10 tick) and DSP-IDM-02, and proves DSP-TYP-01 with the fourth action, `already-placed`. S278 (DL-301 amendment 7) amends and re-proves DSP-IN-05 for named platform failures, unknown warnings except the five measured deploy/wake by-products, and the platform's own safe why; A31-A37 also re-prove DSP-IDM-04 and DSP-OUT-07. No clause added; count unchanged. S277 (DL-289 amendment 4) re-proves DSP-OUT-09 with activation parts before the runs switch lines; no clause added. S276 (DL-289 amendment 1) adds and proves DSP-OUT-09 for the brief LLM line; DSP-DEP-01 and CAP include recent AgentInstance reads, dependency envelope still gray. Before that S275 (DL-301 amendments 1 and 2) adds and proves the ten sensor clauses; A1–A30 pass and all 35 specified breaks turn a builder test red, then restore. S251 names the daily brief in the purpose line and `DSP-IDN-03` (DRIFT-077); Component book under `orchestration/laws/dispatcher/`; scheduled placement, the human-hold loop and the daily brief (S234, DL-230/DL-231); `orchestration.dispatcher.Dispatcher` named out of scope by DL-221; closes DRIFT-068 and DRIFT-069 |
+| dispatcher | ✅ LOCKED v1.15 (S304, S302, DL-341, DL-338) | 69 / 72 | S304 (DL-341) amends DSP-SEC-05: every ARM call is labelled `application/json` (unlabelled, ARM refused all 16 stops 415 on 2026-12-07). S302 (DL-338) adds and proves DSP-IDN-07, DSP-TRG-08, DSP-NEV-06, DSP-FAIL-07, DSP-SEC-05, DSP-DEP-03 and DSP-OBS-07 (the fleet's apps are stopped once the night's run has its Snapshot and started again after the window, as the job's identity holding read, start and stop on the resource group only; a failure is one Fault and never changes the fire), and amends the purpose line, DSP-IDN-03, DSP-SEC-03, DSP-DEP-01, DSP-OBS-05 and CAP. S301 (DL-337) adds and proves DSP-TRG-07 (status fires are the job `status-cron`, every five minutes all day, at most 240 s), DSP-SEC-04 (the job holds the graph and the bot only) and DSP-DEP-02 (every deploy path keeps it). S300 (DL-336) adds and proves the status reader's eight clauses (DSP-IDN-06, DSP-IN-06, DSP-TRG-06, DSP-OUT-11, DSP-NEV-05, DSP-IDM-05, DSP-FAIL-06, DSP-OBS-06: the operator's `/status` answered once, to the operator's chat only, with the newest scheduled run's brief) and amends the purpose line, DSP-IDN-03, DSP-SEC-02, DSP-DEP-01 and CAP. S298 (DL-334) adds and proves DSP-OBS-05 (every fire leaves one `DispatchFire` record of what it did, after its dispatch and before the sensor) and DSP-FAIL-05 (a record that cannot be written is one Fault and one line, never a change to the fire), and amends the purpose line, DSP-IDN-03's scope and CAP. S297 (DL-333) amends and re-proves DSP-FAIL-01 (a refused send's fault names Telegram's own reason as one word, and no later step replaces the first failure's word) and DSP-OUT-05 (the held-run notice promises no answer cadence); no clause added; count unchanged. S296 (DL-332) adds and proves DSP-TRG-05 (a held fire stays on the operator's bot until 30 s before the next tick and acts on a press at once) and DSP-PERF-02 (a press acknowledged within seconds), and amends DSP-STA-02, DSP-OBS-04 and CAP (`wait_answer`). S287 (DL-311) adds and proves DSP-OUT-10 (the brief's book lines: the held names past their declared target and the forecast's odds, from the active Positions and the session's held claims read by key), amends DSP-DEP-01 and CAP for the Position and BarrierForecast reads, and moves DSP-OUT-09 back under Outputs. S285 (DL-309) adds and proves DSP-NEV-04 (a placed run is never held again) and DSP-OBS-04 (each fire's line says what it did), amends DSP-TRG-01 and DSP-PERF-01 (the last placing fire is the 23:10 tick) and DSP-IDM-02, and proves DSP-TYP-01 with the fourth action, `already-placed`. S278 (DL-301 amendment 7) amends and re-proves DSP-IN-05 for named platform failures, unknown warnings except the five measured deploy/wake by-products, and the platform's own safe why; A31-A37 also re-prove DSP-IDM-04 and DSP-OUT-07. No clause added; count unchanged. S277 (DL-289 amendment 4) re-proves DSP-OUT-09 with activation parts before the runs switch lines; no clause added. S276 (DL-289 amendment 1) adds and proves DSP-OUT-09 for the brief LLM line; DSP-DEP-01 and CAP include recent AgentInstance reads, dependency envelope still gray. Before that S275 (DL-301 amendments 1 and 2) adds and proves the ten sensor clauses; A1–A30 pass and all 35 specified breaks turn a builder test red, then restore. S251 names the daily brief in the purpose line and `DSP-IDN-03` (DRIFT-077); Component book under `orchestration/laws/dispatcher/`; scheduled placement, the human-hold loop and the daily brief (S234, DL-230/DL-231); `orchestration.dispatcher.Dispatcher` named out of scope by DL-221; closes DRIFT-068 and DRIFT-069 |
 | surfaces | ✅ LOCKED v1.10 (S298, S287, S274, S270, S267, S263, S262, S251, S236, S229, S228) | 33 / 40 | S298 (DL-334) adds and proves `SRF-OUT-10` (the fleet panel's cron stage reads the run's dispatcher fires: how many, the one that placed it in the operator's time, how many failed); before that S287 (DL-311) adds and proves `SRF-OUT-09` (the selected run's book panel: the brief's book lines and a row per held name, the likeliest to reach its stop first leading) and aligns the test-plan's status line; before that S274 (DL-300) reconciles `PARAM` only: `master_window_start_utc` is 22:00, the master's live wake (DL-294 amendment 1); no clause changes; before that S270 (DL-295) reconciles `PARAM` only: `window_end_utc` is 23:30 and the new `window_days_utc` is 1-5, the operator's wake window (DL-294); no clause changes; before that S267 (DL-288) adds and proves `SRF-DEP-04`: complete-tag evidence from every attempt of a successful image-build run, latest first and earlier attempts newest first, with main-history and unreadable-evidence guards; DRIFT-111 corrected; before that S263 (DL-284) amends and re-proves `SRF-DEP-03` for model-family disconnection and its start-up reason; before that S262 (DL-282) adds and proves `SRF-DEP-03`: dashboard chat binds only through its selected provider and disconnects for absent keys, unknown providers and either vendor configuration error; DRIFT-105 corrected; before that S251 narrows `SRF-OUT-03` (quick asks write no audit fact; DRIFT-078); Component book under `surfaces/laws/`; dashboard, CLI, MCP, chat and operator-intent write boundaries; S236 adds and proves `SRF-OUT-08` (the unattended scorecard) and the `scorecard` tool, and files DRIFT-078; selected-run scoping cites corrected DRIFT-022 |

 See [ledger.md](ledger.md) for the canonical version of this table.
diff --git a/docs/laws/ledger.md b/docs/laws/ledger.md
index 28a9024e..63557159 100644
--- a/docs/laws/ledger.md
+++ b/docs/laws/ledger.md
@@ -49,7 +49,7 @@ and torn down to zero. Historical Neo4j rows remain valid evidence for the pre-S
 | operator | ✅ v1.10 (LOCKED) | 20 / 51 | 🟨 partial — **20 of 51 clauses proven** after S269 (DL-292) rewords and re-proves `OPR-FAIL-02`: only text, a number or a boolean is a value; `null`, lists and objects are omitted from required and optional parameters, so missing required values are refused with the existing sentence and audit, while scalar text and blank-text behavior are unchanged; DRIFT-112 corrected; no clause added; before that S268 (DL-290) rewords and re-proves `OPR-FAIL-02`: an intent of no known family, or lacking a parameter its family requires under any accepted name, is refused before its audit, which reads `refused`, and no `Intent` is written; the prompt states each family's parameter names; DRIFT-109 corrected; no clause added; before that S265 (DL-286) rewords and re-proves `OPR-FAIL-01`: failed requests are audited on both capabilities, one operator fault and one plain reason, no grammar or error text in graph; malformed JSON is a fault-free refusal; DRIFT-107/108 corrected; no clause added; before that S264 (DL-285) re-proves `OPR-STA-03` for vendor stop reasons and billed counts on both reply paths and adds/proves `OPR-FAIL-04` for audited, fault-free cut-offs with one sentence and explicit grammar preserved; DRIFT-106 corrected; before that S263 (DL-284) amends and re-proves `OPR-DEP-01` for provider effort resolution and pre-call model-family refusal; PARAM effort and CAP reconciled; before that S262 (DL-282) amends and re-proves `OPR-DEP-01` for the selected vendor, model resolution and no fallback; PARAM reconciled; before that S256 (DL-272) rewrites and proves `OPR-IDM-02`: duplicate commands share audit/intent while every model call has its own row; DRIFT-104 corrected; S222 proves `OPR-SEC-01` key containment and `OPR-DEP-01` Anthropic-only dependency; S205 rewrites and proves `OPR-TYP-01`; 31 have a gray row |
 | supervisor | ✅ v1.3 (LOCKED) | 23 / 48 | 🟨 partial — **23 of 48 clauses proven** after S251 (DL-260) declares the divergence-family exception in `SUP-IDN-02` (DRIFT-094) and proves `SUP-OBS-02` on its real sources (live `Fault` incidents, unresolved critical Flags; DRIFT-076); v1.2 (DL-225) was never reflected here and is now; after S205 rewrites and proves `SUP-TYP-01`; S179 proves append-only `FaultResolution` retirement (`SUP-OBS-03`); 26 have a gray row |
 | master | ✅ v1.12 (LOCKED) | 33 / 58 | S277 (DL-289 amendment 4) re-proves every-candidate probing, later proven fallback/key handover, refusal and unanswered pass-over, and recorded llm_fallbacks; no clause added. S276 (DL-289 amendment 1) adds and proves MST-OUT-05, MST-NEV-08 and MST-FAIL-08; amended MST-OUT-04, MST-NEV-07 and MST-OBS-04 re-proven for ordered candidate choice, key containment and recorded passed-over outcomes. 🟨 partial — **33 of 58 clauses proven** after S272 (DL-297) adds and proves MST-TRG-03, MST-ORD-04 and MST-OBS-05 and proves amended MST-OUT-03; DRIFT-113 corrected, recovery at boot not built; before that S262 (DL-282) amends and re-proves `MST-OUT-04` for selected-vendor readiness and adds and proves `MST-NEV-07` for validated probe/key selection; DRIFT-105 corrected; before that S251 (DL-260) adds and proves `MST-FAIL-07`: master refuses to start in a remediation mode it cannot honour; attempting remediation is stated outside the constitution until DL-36 Pieces C/D (DRIFT-059); after S244 amends and proves `MST-TRG-01` (`POST /ehlo`, the agent's bounded resend with one boot id) and `MST-ORD-02` (master may be asleep or busy), re-proves `MST-STA-02`/`MST-IDM-01` on their amended text, and adds and proves `MST-IDM-03` (a repeated boot id replays), `MST-ORD-03` (concurrent EHLO service) and `MST-FAIL-06` (a spent budget exits loud); S232 adds and proves `MST-DEP-05` (substrate-only imports) and corrects `MST-NEV-01`/`MST-SEC-03`/`MST-DEP-03` to name the pack data actually consulted; S217 adds and proves `MST-OUT-04` whole-fleet readiness and `MST-FAIL-05` classification; S205 rewrites and proves `MST-TYP-01`; S188 adds and proves credential-test handover guards; S204 gives every clause a row and promotes missing rows to a hard gate · RSA signing + Key Vault + integration clauses deferred (S73/S74) |
-| dispatcher | ✅ v1.14 (LOCKED) | 69 / 72 | S302 (DL-338) adds and proves DSP-IDN-07, DSP-TRG-08, DSP-NEV-06, DSP-FAIL-07, DSP-SEC-05, DSP-DEP-03 and DSP-OBS-07 (the fleet's apps are stopped once the night's run has its Snapshot and started again after the window, as the job's identity holding read, start and stop on the resource group only; a failure is one Fault and never changes the fire), and amends the purpose line, DSP-IDN-03, DSP-SEC-03, DSP-DEP-01, DSP-OBS-05 and CAP. S301 (DL-337) adds and proves DSP-TRG-07 (status fires are the job `status-cron`, every five minutes all day, at most 240 s), DSP-SEC-04 (the job holds the graph and the bot only) and DSP-DEP-02 (every deploy path keeps it). S300 (DL-336) adds and proves the status reader's eight clauses, DSP-IDN-06, DSP-IN-06, DSP-TRG-06, DSP-OUT-11, DSP-NEV-05, DSP-IDM-05, DSP-FAIL-06 and DSP-OBS-06 (the operator's `/status` answered once, to the operator's chat only, with the newest scheduled run's brief as it reads now), and amends the purpose line, DSP-IDN-03, DSP-SEC-02, DSP-DEP-01 and CAP. S298 (DL-334) adds and proves DSP-OBS-05 (every fire leaves one `DispatchFire` record of what it did, after its dispatch and before the sensor) and DSP-FAIL-05 (a record that cannot be written is one Fault and one line, never a change to the fire), and amends the purpose line, DSP-IDN-03's scope and CAP. S297 (DL-333) amends and re-proves DSP-FAIL-01 (a refused send's fault names Telegram's own reason as one word, and no later step replaces the first failure's word) and DSP-OUT-05 (the held-run notice promises no answer cadence); no clause added; count unchanged. S296 (DL-332) adds and proves DSP-TRG-05 (a held fire stays on the operator's bot until 30 s before the next tick and acts on a press at once) and DSP-PERF-02 (a press acknowledged within seconds), and amends DSP-STA-02, DSP-OBS-04 and CAP (`wait_answer`). S287 (DL-311) adds and proves DSP-OUT-10 (the brief's book lines: the held names past their declared target and the forecast's odds, from the active Positions and the session's held claims read by key), amends DSP-DEP-01 and CAP for the Position and BarrierForecast reads, and moves DSP-OUT-09 back under Outputs. S285 (DL-309) adds and proves DSP-NEV-04 (a placed run is never held again) and DSP-OBS-04 (each fire's line says what it did), amends DSP-TRG-01 and DSP-PERF-01 (the last placing fire is the 23:10 tick) and DSP-IDM-02, and proves DSP-TYP-01 with the fourth action, `already-placed`. S278 (DL-301 amendment 7) amends and re-proves DSP-IN-05 for named platform failures, unknown warnings except the five measured deploy/wake by-products, and the platform's own safe why; A31-A37 also re-prove DSP-IDM-04 and DSP-OUT-07. No clause added; count unchanged. S277 (DL-289 amendment 4) re-proves DSP-OUT-09 with activation parts before the runs switch lines; no clause added. S276 (DL-289 amendment 1) adds and proves DSP-OUT-09 for the brief LLM line; DSP-DEP-01 and CAP include recent AgentInstance reads, dependency envelope still gray. S275 (DL-301 amendments 1 and 2) adds and proves the ten sensor clauses; A1–A30 pass and all 35 specified breaks turn a builder test red, then restore. 🟨 partial — **51 of 54 clauses proven**; S251 names the daily brief in the purpose line and `DSP-IDN-03`'s scope (DRIFT-077), count unchanged; after S234 adds and proves the daily brief (`DSP-IDN-04`, `DSP-TRG-03`, `DSP-OUT-06`, `DSP-IDM-03`, `DSP-SEC-02`, `DSP-FAIL-03`) and proves `DSP-SEC-01` across every port operation; `DSP-DEP-01` amended and still gray (partial: `CAP` conformance). S229 covered scheduled run placement, readiness holds, degraded placement, human answers and notices; names `orchestration.dispatcher.Dispatcher` out of scope by DL-221; closes DRIFT-068 and DRIFT-069. |
+| dispatcher | ✅ v1.15 (LOCKED) | 69 / 72 | S304 (DL-341) amends DSP-SEC-05: every ARM call is labelled `application/json` (unlabelled, ARM refused all 16 stops 415 on 2026-12-07). S302 (DL-338) adds and proves DSP-IDN-07, DSP-TRG-08, DSP-NEV-06, DSP-FAIL-07, DSP-SEC-05, DSP-DEP-03 and DSP-OBS-07 (the fleet's apps are stopped once the night's run has its Snapshot and started again after the window, as the job's identity holding read, start and stop on the resource group only; a failure is one Fault and never changes the fire), and amends the purpose line, DSP-IDN-03, DSP-SEC-03, DSP-DEP-01, DSP-OBS-05 and CAP. S301 (DL-337) adds and proves DSP-TRG-07 (status fires are the job `status-cron`, every five minutes all day, at most 240 s), DSP-SEC-04 (the job holds the graph and the bot only) and DSP-DEP-02 (every deploy path keeps it). S300 (DL-336) adds and proves the status reader's eight clauses, DSP-IDN-06, DSP-IN-06, DSP-TRG-06, DSP-OUT-11, DSP-NEV-05, DSP-IDM-05, DSP-FAIL-06 and DSP-OBS-06 (the operator's `/status` answered once, to the operator's chat only, with the newest scheduled run's brief as it reads now), and amends the purpose line, DSP-IDN-03, DSP-SEC-02, DSP-DEP-01 and CAP. S298 (DL-334) adds and proves DSP-OBS-05 (every fire leaves one `DispatchFire` record of what it did, after its dispatch and before the sensor) and DSP-FAIL-05 (a record that cannot be written is one Fault and one line, never a change to the fire), and amends the purpose line, DSP-IDN-03's scope and CAP. S297 (DL-333) amends and re-proves DSP-FAIL-01 (a refused send's fault names Telegram's own reason as one word, and no later step replaces the first failure's word) and DSP-OUT-05 (the held-run notice promises no answer cadence); no clause added; count unchanged. S296 (DL-332) adds and proves DSP-TRG-05 (a held fire stays on the operator's bot until 30 s before the next tick and acts on a press at once) and DSP-PERF-02 (a press acknowledged within seconds), and amends DSP-STA-02, DSP-OBS-04 and CAP (`wait_answer`). S287 (DL-311) adds and proves DSP-OUT-10 (the brief's book lines: the held names past their declared target and the forecast's odds, from the active Positions and the session's held claims read by key), amends DSP-DEP-01 and CAP for the Position and BarrierForecast reads, and moves DSP-OUT-09 back under Outputs. S285 (DL-309) adds and proves DSP-NEV-04 (a placed run is never held again) and DSP-OBS-04 (each fire's line says what it did), amends DSP-TRG-01 and DSP-PERF-01 (the last placing fire is the 23:10 tick) and DSP-IDM-02, and proves DSP-TYP-01 with the fourth action, `already-placed`. S278 (DL-301 amendment 7) amends and re-proves DSP-IN-05 for named platform failures, unknown warnings except the five measured deploy/wake by-products, and the platform's own safe why; A31-A37 also re-prove DSP-IDM-04 and DSP-OUT-07. No clause added; count unchanged. S277 (DL-289 amendment 4) re-proves DSP-OUT-09 with activation parts before the runs switch lines; no clause added. S276 (DL-289 amendment 1) adds and proves DSP-OUT-09 for the brief LLM line; DSP-DEP-01 and CAP include recent AgentInstance reads, dependency envelope still gray. S275 (DL-301 amendments 1 and 2) adds and proves the ten sensor clauses; A1–A30 pass and all 35 specified breaks turn a builder test red, then restore. 🟨 partial — **51 of 54 clauses proven**; S251 names the daily brief in the purpose line and `DSP-IDN-03`'s scope (DRIFT-077), count unchanged; after S234 adds and proves the daily brief (`DSP-IDN-04`, `DSP-TRG-03`, `DSP-OUT-06`, `DSP-IDM-03`, `DSP-SEC-02`, `DSP-FAIL-03`) and proves `DSP-SEC-01` across every port operation; `DSP-DEP-01` amended and still gray (partial: `CAP` conformance). S229 covered scheduled run placement, readiness holds, degraded placement, human answers and notices; names `orchestration.dispatcher.Dispatcher` out of scope by DL-221; closes DRIFT-068 and DRIFT-069. |
 | surfaces | ✅ v1.10 (LOCKED) | 33 / 40 | 🟨 partial — **33 of 40 clauses proven**; S298 (DL-334) adds and proves `SRF-OUT-10` (the fleet panel's cron stage reads the run's dispatcher fires: how many, the one that placed it in the operator's time, how many failed); before that S287 (DL-311) adds and proves `SRF-OUT-09` (the selected run's book panel: the brief's book lines and a row per held name, the likeliest to reach its stop first leading) and aligns the test-plan's status line; before that S274 (DL-300) reconciles `PARAM` only: `master_window_start_utc` is 22:00, the master's live wake (DL-294 amendment 1); no clause changes; before that S270 (DL-295) reconciles `PARAM` only: `window_end_utc` is 23:30 and the new `window_days_utc` is 1-5, the operator's wake window (DL-294); no clause changes; before that S267 (DL-288) adds and proves `SRF-DEP-04`: complete-tag evidence from every attempt of a successful image-build run, latest first and earlier attempts newest first, with main-history and unreadable-evidence guards; DRIFT-111 corrected; before that S263 (DL-284) amends and re-proves `SRF-DEP-03` for model-family disconnection and its start-up reason; before that S262 (DL-282) adds and proves `SRF-DEP-03`: dashboard chat binds only through its selected provider and disconnects for absent keys, unknown providers and either vendor configuration error; DRIFT-105 corrected; before that S251 narrows `SRF-OUT-03` to model-composed answers and names the quick asks as graph reads that write no audit fact (DRIFT-078), count unchanged; after S236 adds and proves `SRF-OUT-08` (the unattended vital and the `scorecard` answer: G1, G3 and two clocks from the acceptance gate's verdict and the records human actions leave) and lists `scorecard` in `SRF-TRG-02`; DRIFT-078 is filed for `SRF-OUT-03`'s silence on the quick asks. S228 added and proved `SRF-OUT-07` (28 of 35); S229 authored the book (27 of 34). Covers dashboard, CLI, MCP, chat and operator-intent write boundaries; selected-run scoping cites DRIFT-022 as already corrected. |

 *2026-09-23 — [DL-203](../design-log.md) (work-queue item 33) amended nine of these laws in
diff --git a/orchestration/fleet_arm.py b/orchestration/fleet_arm.py
index 1af10733..5f19e65c 100644
--- a/orchestration/fleet_arm.py
+++ b/orchestration/fleet_arm.py
@@ -26,6 +26,7 @@ API_VERSION = "2024-03-01"  # measured 2026-12-05: stop and start answer 202
 _RESOURCE = "https://management.azure.com/"
 _IDENTITY_API = "2019-08-01"
 BUSY = 409  # another operation on the app is still running (measured 2026-12-05)
+JSON = "application/json"  # urllib labels a bare body a form: ARM answers 415
 APP_NAME = re.compile(r"^[a-z][a-z0-9-]{0,30}[a-z0-9]$")
 SCOPE = re.compile(
     r"^/subscriptions/[0-9a-f-]{36}/resourceGroups/[A-Za-z0-9._()-]{1,90}$"
@@ -101,7 +102,7 @@ class ArmFleet:
         request = Request(  # noqa: S310 - a fixed HTTPS origin.
             url,
             data=b"" if method == "POST" else None,
-            headers={"Authorization": f"Bearer {self._bearer()}"},
+            headers={"Authorization": f"Bearer {self._bearer()}", "Content-Type": JSON},
             method=method,
         )
         return self._send(request)
diff --git a/orchestration/laws/dispatcher/laws.md b/orchestration/laws/dispatcher/laws.md
index 9db0aacc..ed0f06a3 100644
--- a/orchestration/laws/dispatcher/laws.md
+++ b/orchestration/laws/dispatcher/laws.md
@@ -1,6 +1,6 @@
 # `Dispatcher` — Laws

-**Prefix:** `DSP` · **status:** LOCKED v1.14 · **Owner:** Yury Gurevich
+**Prefix:** `DSP` · **status:** LOCKED v1.15 · **Owner:** Yury Gurevich

 > Decide whether the scheduled daily graph-pull run is placed, skipped, held, or placed in degraded posture,
 > brief the operator once on each run it placed, tell the operator when a container of the
@@ -334,7 +334,8 @@ green only when a functional test cites its ID (conventions §3). Tests + status
   system-assigned identity, which holds the custom role `trading-agents-fleet-sleep` on the fleet's
   resource group: `Microsoft.App/containerApps/read`, `.../start/action` and `.../stop/action`, and
   no other action. No credential is stored. It makes three calls only, a GET of one app, and a POST
-  to its `stop` or `start`, at API version `2024-03-01`; an app name is put into a URL only when it
+  to its `stop` or `start`, at API version `2024-03-01`, each labelled `application/json` (unlabelled,
+  urllib calls the POST's empty body a form and ARM refuses it 415); an app name is put into a URL only when it
   matches the platform's naming rule, and the scope only when it is one resource group in full.

 ## Dependencies (`DEP`)
@@ -546,3 +547,8 @@ green only when a functional test cites its ID (conventions §3). Tests + status
   New `DSP-IDN-07`, `DSP-TRG-08`, `DSP-NEV-06`, `DSP-FAIL-07`, `DSP-SEC-05`, `DSP-DEP-03` and
   `DSP-OBS-07`; the purpose line, `DSP-IDN-03`'s scope sentence, `DSP-SEC-03`, `DSP-DEP-01`,
   `DSP-OBS-05` and `CAP` (`container_apps`) amended. 62 / 65 → 69 / 72.
+- v1.15 — S304 (DL-341, work-queue 131 (a)): every ARM call is labelled `application/json`.
+  Measured 2026-12-07 22:50 to 23:20 UTC: four fires asked all 16 apps to stop and ARM refused every
+  call 415, because urllib labels a POST's empty body `application/x-www-form-urlencoded`; the
+  probe apps of v1.14 were driven by `az rest`, which labels its calls JSON. Re-measured 2026-12-08
+  on a running app: the same request 415, labelled JSON 202. `DSP-SEC-05` amended. 69 / 72.
diff --git a/orchestration/laws/dispatcher/test-plan.md b/orchestration/laws/dispatcher/test-plan.md
index 72ccf227..8e8fc937 100644
--- a/orchestration/laws/dispatcher/test-plan.md
+++ b/orchestration/laws/dispatcher/test-plan.md
@@ -1,6 +1,6 @@
 # `Dispatcher` — Law Test-Plan

-**Prefix:** `DSP` · **status:** LOCKED v1.14 · **aligned with:** laws.md LOCKED v1.14
+**Prefix:** `DSP` · **status:** LOCKED v1.15 · **aligned with:** laws.md LOCKED v1.15

 | Clause | Description | Test | Status |
 | --- | --- | --- | --- |
@@ -73,6 +73,6 @@
 | DSP-TRG-08 | A fire for its own day that did not listen, on a job with the scope, the apps and a graph, sleeps the fleet after its dispatch: stop on a done day (no session, or the run's `Snapshot`) at ticks 22:00 to before 23:30 UTC, the master last; else start each `Stopped` app, the master first; any other fire calls nothing. | `tests/test_fleet_sleep.py::test_a_fire_stops_only_inside_the_window_once_the_day_is_done`; `tests/test_fleet_sleep.py::test_a_stop_reads_each_app_and_stops_the_master_last`; `tests/test_fleet_sleep.py::test_a_start_starts_the_master_first_and_leaves_running_apps_alone`; `tests/test_fleet_sleep_guard.py::test_the_step_is_off_and_calls_nothing_unless_set_up_for_its_own_day`; `tests/test_fleet_sleep_guard.py::test_a_finished_run_stops_the_fleet_inside_the_window`; `tests/test_fleet_sleep_guard.py::test_a_day_with_no_session_stops_the_fleet_without_a_run`; `tests/test_fleet_sleep_fire.py::test_a_fire_with_no_fleet_set_up_prints_and_records_nothing_of_it`; `tests/test_fleet_sleep_fire.py::test_the_window_is_the_deploy_scripts_defaults` | 🟩 |
 | DSP-NEV-06 | The sleep never stops an app before the run's `Snapshot` on a session day or outside 22:00 to before 23:30, never touches an unlisted app, and only reads status and calls stop or start; an unreadable day is not done. | `tests/test_fleet_sleep_guard.py::test_a_run_without_its_snapshot_never_stops_the_fleet`; `tests/test_fleet_sleep_guard.py::test_a_graph_that_cannot_be_built_never_stops_the_fleet`; `tests/test_fleet_sleep.py::test_a_start_starts_the_master_first_and_leaves_running_apps_alone` | 🟩 |
 | DSP-FAIL-07 | The sleep fails only into its counts, its line and one `fleet_sleep` `Fault` (verb, count, first word); every app is tried; a 409 to a stop or start, or a status in between, is busy; the fire's placement, lines, exit code, record and sensor are unchanged. | `tests/test_fleet_sleep.py::test_an_app_in_between_or_busy_is_left_for_the_next_fire`; `tests/test_fleet_sleep.py::test_a_failure_on_one_app_does_not_stop_the_others_and_the_first_word_stays`; `tests/test_fleet_sleep_guard.py::test_a_failed_call_is_one_fault_naming_its_word_and_the_graph_is_closed`; `tests/test_fleet_sleep_guard.py::test_a_port_that_cannot_be_built_fails_every_app_into_one_fault`; `tests/test_fleet_sleep_guard.py::test_a_graph_that_refuses_the_fault_leaves_the_result_standing`; `tests/test_fleet_sleep_fire.py::test_a_failed_start_is_an_error_line_and_the_fire_still_exits_0`; `tests/test_fleet_arm.py::test_a_409_to_stop_or_start_is_busy_not_a_failure`; `tests/test_fleet_arm.py::test_a_status_that_fails_is_one_word` | 🟩 |
-| DSP-SEC-05 | The sleep calls ARM as the job's identity holding `trading-agents-fleet-sleep` (read, start, stop of container apps) on the resource group; three calls only; a name or scope outside the platform's rule never reaches a URL. | `tests/test_fleet_arm.py::test_status_reads_the_apps_running_status_as_the_jobs_identity`; `tests/test_fleet_sleep_guard.py::test_the_default_port_is_the_jobs_identity_and_sends_nothing_without_it`; `tests/test_fleet_arm.py::test_stop_and_start_post_to_the_app_and_a_202_is_done`; `tests/test_fleet_arm.py::test_no_identity_and_no_call`; `tests/test_fleet_arm.py::test_a_name_outside_the_platforms_rule_is_never_put_in_a_url`; `tests/test_fleet_arm.py::test_a_scope_that_is_not_one_resource_group_is_refused`; `tests/test_fleet_sleep_fire.py::test_the_role_holds_read_start_and_stop_on_the_resource_group_only` | 🟩 |
+| DSP-SEC-05 | The sleep calls ARM as the job's identity holding `trading-agents-fleet-sleep` (read, start, stop of container apps) on the resource group; three calls only; a name or scope outside the platform's rule never reaches a URL. | `tests/test_fleet_arm.py::test_status_reads_the_apps_running_status_as_the_jobs_identity`; `tests/test_fleet_arm.py::test_every_arm_call_leaves_labelled_json_as_urllib_sends_it`; `tests/test_fleet_sleep_guard.py::test_the_default_port_is_the_jobs_identity_and_sends_nothing_without_it`; `tests/test_fleet_arm.py::test_stop_and_start_post_to_the_app_and_a_202_is_done`; `tests/test_fleet_arm.py::test_no_identity_and_no_call`; `tests/test_fleet_arm.py::test_a_name_outside_the_platforms_rule_is_never_put_in_a_url`; `tests/test_fleet_arm.py::test_a_scope_that_is_not_one_resource_group_is_refused`; `tests/test_fleet_sleep_fire.py::test_the_role_holds_read_start_and_stop_on_the_resource_group_only` | 🟩 |
 | DSP-DEP-03 | Every `up` keeps the sleep after the sensor: identity, the role created with its three actions and read back, assigned on the group only when exact, both names on the job, both planned by the env guard; `fleet-sleep` does it alone. | `tests/test_fleet_sleep_fire.py::test_up_keeps_the_sleep_and_the_action_deploys_it_alone`; `tests/test_fleet_sleep_fire.py::test_the_role_holds_read_start_and_stop_on_the_resource_group_only` | 🟩 |
 | DSP-OBS-07 | A fire whose sleep made calls prints `fleet stop: ` or `fleet start: ` and its counts (an `error ` line closed by its word after a failure), and its `DispatchFire` adds `fleet_action`, `fleet_changed`, `fleet_busy`, `fleet_failed` and `fleet_error`; a fire that made no call prints and records nothing of it. | `tests/test_fleet_sleep.py::test_each_fire_prints_one_fleet_line`; `tests/test_fleet_sleep_fire.py::test_the_fire_after_the_snapshot_stops_the_fleet_and_records_it`; `tests/test_fleet_sleep_fire.py::test_a_fire_with_no_fleet_set_up_prints_and_records_nothing_of_it`; `tests/test_fleet_sleep_fire.py::test_the_image_carries_the_three_modules_and_the_graph_the_record`; `orchestration/tests/test_dispatch_fire.py::test_the_pack_vocabulary_declares_exactly_what_a_record_can_hold` | 🟩 |
diff --git a/pyproject.toml b/pyproject.toml
index 25ba2fbc..86a8ab99 100644
--- a/pyproject.toml
+++ b/pyproject.toml
@@ -1,6 +1,6 @@
 [project]
 name = "trading-agents"
-version = "0.137.00"
+version = "0.137.01"
 description = "An operator-controlled, single-user, agent-based trading system. Domain logic lives only in agents; the kernel is plumbing; contracts are the shared boundary."
 requires-python = ">=3.13"
 dependencies = [
diff --git a/uv.lock b/uv.lock
index 9723feaf..6ddd359e 100644
--- a/uv.lock
+++ b/uv.lock
@@ -3715,7 +3715,7 @@ wheels = [

 [[package]]
 name = "trading-agents"
-version = "0.137.0"
+version = "0.137.1"
 source = { virtual = "." }
 dependencies = [
     { name = "cryptography" },
````

---

## Appendix C — the 8 breaks, as exact replacements

Each break replaces the first text with the second in the file named, once; the named test must then fail. Restore with `git checkout -- <file>` before the next. The planner's script (`s304_breaks.py`, kit `wq131b-2026-12-08/`) printed `8 of 8 red; tree clean after: True` on `c2379ca2`.

| # | File | Replace | With | Must fail |
| --- | --- | --- | --- | --- |
| B1 | `orchestration/fleet_arm.py` | `"Authorization": f"Bearer {self._bearer()}", "Content-Type": JSON}` | `"Authorization": f"Bearer {self._bearer()}"}` | L1 |
| B2 | `orchestration/fleet_arm.py` | `JSON = "application/json"` | `JSON = "application/x-www-form-urlencoded"` | L1 |
| B3 | `orchestration/fleet_arm.py` | `JSON = "application/json"` | `JSON = "text/json"` | L1 |
| B4 | `orchestration/fleet_arm.py` | `"Authorization": f"Bearer {self._bearer()}", "Content-Type": JSON}` | `"Authorization": f"Bearer {self._bearer()}", **({"Content-Type": JSON} if method == "GET" else {})}` | L1 |
| B5 | `orchestration/fleet_arm.py` | `"Authorization": f"Bearer {self._bearer()}", "Content-Type": JSON}` | `"Authorization": f"Bearer {self._bearer()}", **({"Content-Type": JSON} if method == "POST" else {})}` | L1 |
| B6 | `orchestration/fleet_arm.py` | `"Content-Type": JSON}` | `"Content-Kind": JSON}` | L1 |
| B7 | `orchestration/fleet_arm.py` | `data=b"" if method == "POST" else None,` | `data=None,` | E1 |
| B8 | `orchestration/fleet_arm.py` | `data=b"" if method == "POST" else None,` | `data=b"{}" if method == "POST" else None,` | E1 |

## Planner's verification — 2026-12-08

Kit OneDrive `wq131b-2026-12-08/handback/`.

- **Blobs:** each of the 7 Appendix B files on `a6afe7fa` equals `proto-s304` `c2379ca2`; only the test file and two docs differ. The builder's L1 is the prototype's test with its return values asserted too.
- **Breaks:** `s304_breaks.py` against the builder's test: 8 of 8 red, each on its named test, the tree clean after (`s304_breaks_a6afe7fa.txt`).
- **The planner's test in place:** the prototype's `tests/test_fleet_arm.py` in place of the builder's, run with the two other fleet test files: 52 passed on the builder's code; the builder's file restored after (`planner_test_in_place.txt`).
- **`make ci`:** exit 0, all 16 steps; 5,638 passed, 8 skipped, 100.00 %; the dependency audit clean but the one accepted advisory; detect-secrets and the untracked scan passed (`make_ci_a6afe7fa.txt`).
- **Gate:** `make gate-ran` from `../ta-s304`: GATE PROVEN for `a6afe7fa5696d26343a8d38de023eeb37e0ce81e` (CI, CodeQL, Security Findings, attempt 1).
- **CodeQL:** 147 open on the branch, the same alert numbers as S303's baseline, read after the analyses had finished; 0 errors (`codeql_open_sprint304.txt`, now the baseline).
- **F1:** kit `f1_arm.py` from the main checkout on merged `main`, the planner's own ARM token answering the identity call: `status reporter: Running`, `act(reporter, start): True`, `status reporter: Running`; on `main` before (`901b1e51`) the same call raised `FleetCallError 415`. PASS (`f1_on_main_a6afe7fa.txt`).
- **`main`:** fast-forwarded `b6cca100` → `a6afe7fa`, tag `v0.137.01`; the main checkout's venv needed no change (`uv sync --inexact --locked --all-extras --dry-run`: no changes).
- **Deploy:** on the operator's *"deploy"*: no injected pack moved since `s303`'s `3278513a` (0 lines in `orchestration/packs/`), so an image-only retag; images `s304` from `v0.137.01` (run 48004303458, 15 of 15; `main` already held a docs commit above it); `dispatcher-cron` alone `s303` → `s304`, `Succeeded`, its configuration equal to the snapshot taken before but the image (cron `*/10 22-23 * * 1-5`, timeout 1800, retry 0); the 16 apps read `s303`, `Succeeded`, `Running`, `status-cron` `s303`; no `DeployRecord` (job only, as for S298 and S302) (`dispatcher_cron_before_s304.json`, `dispatcher_cron_after_s304.json`).
- **Not done:** F2 (the first weekday night after it stops 16 and starts 16, no `fleet_sleep` `Fault`; the start POST has never run live).
