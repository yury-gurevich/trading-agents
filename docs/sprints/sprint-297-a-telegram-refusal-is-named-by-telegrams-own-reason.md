<!-- Agent: planning | Role: sprint handover -->
# Sprint 297 — a Telegram refusal is named by Telegram's own reason

**Phase:** Etalon-first continuous improvement (DL-19)
**Branch:** `sprint-297-a-telegram-refusal-is-named-by-telegrams-own-reason`
**Status:** MERGED 2026-12-02 — `0.133.02`, fast-forwarded to `ed068667`, tag `v0.133.02`, GATE PROVEN; F1 PASS; work-queue 145 closed; no deploy
**Version:** `0.133.02`
**Effort:** S
**Decisions:** [DL-333](../design-log.md) (this sprint's seven decisions, made and measured) · [work-queue 145](../work-queue.md)

> **Why this bump kind.** A fix: `DSP-FAIL-01` already promises that a Telegram failure becomes a
> fault, and the fault names the wrong cause; the notice promises a cadence the fleet no longer
> keeps. No new capability; a PATCH.

---

## 🔴 MUST RULE — read the laws for every element you touch, BEFORE you write any code

**This is a gate, not advice. Do not open an editor until step 1 is done.**

| Location | What lives there | How to treat it |
| --- | --- | --- |
| `orchestration/laws/dispatcher/laws.md` | The dispatcher's **locked constitution** (`DSP`, v1.9): holds, answers, notices, faults | **This sprint is its law cycle to v1.10**, written in full in Appendix B: two clauses amended, none added. Apply it; do not write your own |
| `orchestration/laws/dispatcher/test-plan.md` | Which `DSP` clauses are proven, by which tests | Appendix B amends three rows; they name **your** tests, so the names in the Test plan are binding |
| `docs/laws/ledger.md`, `docs/laws/INDEX.md` | The rollups (`49 / 52`) | Appendix B moves both to v1.10; the count stays `49 / 52` |
| `docs/laws/conventions.md` | Module headers, test docstrings, clause citations | Binds every new file and every test docstring |
| `docs/laws/drift-register.md` | Where a law found wrong or silent is recorded | The one law-adjacent file you may append to; this sprint expects no row |

Binding, unchanged: **`DSP-STA-02`** (a Telegram failure is a value, never a crash), **`DSP-SEC-01`**
(the token lives in the port), **`DSP-SEC-02`** (no amount in a fault), **`DSP-SEC-03`** (the sensor's
faults name a failure by an error type and a status word), **`DSP-FAIL-03`** (a brief fails only into a
fault), **`DSP-OBS-01`** (Telegram faults are reconstructable from the graph), **`DSP-OBS-02`** (the
deadline names the operator's time first). Amended: **`DSP-FAIL-01`** (what the fault's word is, and
that no later step replaces it) and **`DSP-OUT-05`** (what the held-run notice says).

### The rule

1. **Before writing code**, read `orchestration/laws/dispatcher/laws.md` and its `test-plan.md`,
   [`docs/laws/conventions.md`](../laws/conventions.md) and
   [`docs/laws/drift-register.md`](../laws/drift-register.md), whole, and DL-333 in
   `docs/design-log.md`.
2. **Answer the law-cycle question** (answered below; confirm it) and **write the Law reading record**
   (at the bottom) before your first change.
3. **If a law contradicts this spec, STOP and report.**
4. **If a law is silent** where you needed a decision, record it and add a `drift-register.md` row.
5. Every test for behaviour a clause governs **cites the clause ID in its docstring** (conventions §3).

### The law-cycle question — answered

> **Does this sprint change any file in `contracts/`, or add a guarantee an agent did not previously
> make?**

No `contracts/` change. **Yes, a sharper guarantee**: `DSP-FAIL-01` now says which word a Telegram
fault carries and that no later step replaces the first failure's word; `DSP-OUT-05` now says what the
held-run notice's text names and that it promises no cadence. Both amendments, the three test-plan rows
and both rollups are written in full in Appendix B. No clause is added, so the count stays `49 / 52`.

### Element → law map

| Element you will touch | Law file(s) to read first | Why it binds |
| --- | --- | --- |
| `orchestration/telegram_http.py` (the sender; the new `error_word`) | dispatcher `laws.md` + `test-plan.md`; conventions | `DSP-FAIL-01` (amended), `DSP-SEC-01`, `DSP-SEC-02`, `DSP-SEC-03` |
| `orchestration/telegram_client.py` (the four sends, `_request`, the notice text) | the same | `DSP-FAIL-01`, `DSP-OUT-05` (amended), `DSP-OBS-02`, `DSP-STA-02` |
| `orchestration/tests/test_hold_drill.py` (one expectation) | DL-330, DL-333 D6 | the refused-notice round's printed fault |

⚠️ **The word must stay an identifier.** `daily_brief.py::_port_error` and
`container_sensor.py::_tell` reduce any `last_error` that fails `str.isidentifier()` to `no message id`
(`DSP-SEC-02`, `DSP-SEC-03`). Do not touch either guard; if a refusal word ever fails it, stop and report.

---

## Goal

When Telegram refuses a call, the client's `last_error` and the `Fault` the fire writes carry Telegram's
own reason as one bounded identifier word (`telegram_403_forbidden_bot_was_blocked_by_the_user`); a
later step never replaces an earlier step's word, so `telegram_message_id_missing` means only that
Telegram accepted a send and returned no message id; and the held-run notice no longer says the answer is
checked every ten minutes.

## Why (context)

The held-run notice is the one place the fleet asks the operator a question (work-queue 120, S295, S296).
If Telegram refuses it, because the operator blocked the bot, never pressed Start, or a value is wrong,
the Fault says `telegram_message_id_missing`: it does not say that Telegram refused, or why. The live
graph has had no such refusal yet (0 telegram Faults of 6,513), so this is the cheap time to fix it. Found
by S295's prototype (DL-330); measured on the wire 2026-12-02 (DL-333). The cadence sentence became
untrue when S296 merged (`0.133.01`).

### Measured, 2026-12-02 — read these before designing

Kit OneDrive `trading-agents-data/wq145-2026-12-02/` (outside the repository; the planner's).

| Claim | Value | How it was measured |
| --- | --- | --- |
| A refused call raises, and its body names the reason | `HTTPError` 400 `{"ok":false,"error_code":400,"description":"Bad Request: chat not found"}`; 401 `"Unauthorized"`; `answerCallbackQuery` 400 `"Bad Request: query is too old and response timeout expired or query ID is invalid"` | *[measured 2026-12-02]* `probe_refusal.py` on the operator's **test** bot, chat id `1` (nothing delivered), the unchanged `send_request` |
| What the unchanged client keeps | `send_hold_notice` and `send_degraded_notice` → `telegram_message_id_missing`; `send_brief` and `ack_button` → `HTTPError` | *[measured 2026-12-02]* the same probe, through `TelegramClient` |
| DL-330 named the overwritten word `telegram_response_invalid` | wrong for the real sender: it is `HTTPError`; `telegram_response_invalid` comes only from a sender returning `{"ok": false}` (the test fakes) | *[measured 2026-12-02]* the probe, and `telegram_client.py::_request` read whole |
| The word becomes the Fault's `message` | `fault_safe` raises `RuntimeError(last_error)` into a `fault_boundary`; `message=str(exc)` | *[measured, read whole]* `scheduled_dispatch_polling.py`, `kernel/errors.py`, `kernel/fault_graph.py` |
| Two readers drop a word that is not an identifier | `daily_brief.py::_port_error`, `container_sensor.py::_tell` → `no message id` | *[measured, read]* both functions |
| Telegram faults on the live graph | 0 of 6,513 `Fault` nodes | *[measured 2026-12-02]* `live_telegram_faults.py`, read-only |
| No test pins the notice's text | only `test_hold_drill.py` asserts its first clause | *[measured 2026-12-02]* a search of `orchestration/tests`, `tests`, `scripts` for the notice's sentences |
| Since S296 a held fire listens until 30 s before the next tick | so *"checked every 10 minutes"* is untrue | *[measured, read whole]* `orchestration/hold_listener.py`, `scripts/dispatch_scheduled_run.py` |
| How Telegram words a blocked bot | `Forbidden: bot was blocked by the user` (403) | *[ASSUMED — not measured]*: blocking the test bot needs the operator; the code and the tests do not depend on it, only the example word in the law does |

---

## Scope — and what is deliberately NOT here

In: the sender hands back Telegram's JSON refusal; `error_word` names it; the four sends share one
helper that keeps the first failure's word; the notice's text; one expectation in
`test_hold_drill.py`; the law cycle to v1.10; PATCH `0.133.02`.

### Out of scope (do NOT build this sprint)

- **The two identifier guards** (`daily_brief.py`, `container_sensor.py`): unchanged; they already pass
  the new word.
- **Retrying a refused notice, or telling the operator some other way.** Separate, and not asked.
- **The acknowledgement's or the drill's wording.**
- **The deploy.** The fleet runs this only after a dispatcher retag, the operator's word.

### The road not taken (LAW-06)

- **Only the two lines in the notices** (`self.last_error = self.last_error or …`). Ruled out: the Fault
  would then read `HTTPError`, which says something failed, not that Telegram refused or why.
- **Telegram's description verbatim.** Ruled out: both identifier guards would reduce it to `no message
  id`, worse than today, and they exist to keep amounts and alarm text out of Faults.
- **The status code alone** (`telegram_400`). Ruled out: 400 is both "chat not found" and "query is too old".
- **A second attribute for the description.** Ruled out: two fields for one fact; every reader would have
  to learn it.
- **Catching `HTTPError` in the client.** Ruled out: it ties the port to `urllib`; the sender is the boundary.
- **A new timing promise in the notice** (*"heard within a minute"*). Ruled out: a press in the half minute
  around a tick waits for the next fire, and that interval is not measured.

---

## The design decisions — made, and recorded in DL-333

D1 the sender returns a JSON refusal and re-raises anything else · D2 `error_word`: `telegram_`, the
integer code, the description lowercased with every other run of characters made `_`, cut to 80, trailing
`_` stripped; else `telegram_response_invalid` · D3 one send helper; the first failure's word stands · D4
the notice drops the cadence sentence · D5 law cycle v1.10, PATCH · D6 the drill test expects the first
failure's word · D7 the deploy is a dispatcher retag. Read DL-333 for each one's reason and what it
ruled out.

---

## Blast radius — measured 2026-12-02

| What | Detail |
| --- | --- |
| Files changed | `orchestration/telegram_http.py` (26 → 58 lines), `orchestration/telegram_client.py` (155 → 136); the dispatcher's `laws.md` and `test-plan.md`; `docs/laws/ledger.md`, `docs/laws/INDEX.md`; one line each in `pyproject.toml` and `uv.lock`. Tests: three new files, one amended (Test plan). This spec; `docs/sprints/README.md` |
| Agents affected | none. The dispatcher job (`orchestration`); the brief and the container sensor read the client's word through their unchanged guards |
| Contract change? | no |
| Graph vocabulary change? | no. A `Fault`'s `message` text changes, not its shape |
| New env keys / tunables | none (`WORD_LIMIT` is a named constant, not a tunable: it bounds a fault's word) |
| Deploy implication | the dispatcher image changes (no new module, so `orchestration/Dockerfile` is unchanged). The fleet runs it only after a dispatcher retag, the operator's word; it can share the retag S296's F1 is waiting for |
| Rollback | revert the commit; after a deploy, retag the dispatcher job back. Nothing else: no graph write but a Fault's wording |

---

## Steps, in order

1. **Read the laws** (MUST RULE above) and write the Law reading record.
2. **Write the three test files of the Test plan and amend the one test**, then run, on the unchanged
   production files:
   `uv run --no-sync pytest orchestration/tests/test_telegram_refusals.py orchestration/tests/test_telegram_refusal_faults.py orchestration/tests/test_hold_drill.py --no-cov -q -p no:cacheprovider`.
   Paste the output. On the planner's dry run: **12 failed, 12 passed**.
3. **Apply Appendix B**, exactly, and check the eight blob ids it gives.
4. **Run the same command again: 24 passed.**
5. **Prove the guards can fail (DL-70):** the 12 breaks of Appendix C, one at a time, each red on the
   test named for it, each restored before the next.
6. **`make ci` green**, every step of the `ci:` target (count them from the `Makefile`),
   **redirected to a file, never piped**.
7. **Fill the handback sections** at the bottom of this file.

---

## Test plan

Three new files and one amended test, under **exactly these names**: the planner's break script and
the dispatcher's test-plan rows (Appendix B) judge by them. Each new file's docstring declares
`Agent: orchestration`, a `Role:` and `External I/O: none` (or what it replaces in-process). No test
makes a network call, sleeps, or reads an actual `.env`.

**`orchestration/tests/telegram_refusal_fakes.py`** (new; no tests of its own) provides:

- `CREDENTIAL = "test"`, `RUN = "sched-2026-12-01"`,
  `BLOCKED = {"ok": False, "error_code": 403, "description": "Forbidden: bot was blocked by the user"}`,
  `BLOCKED_WORD = "telegram_403_forbidden_bot_was_blocked_by_the_user"`.
- `answering_client(reply)`: a `TelegramClient(api_token=CREDENTIAL, chat_id="operator", sender=…)`
  whose sender returns `reply` for every call, or raises it when it is an exception.
- `http_refusal(request, status, body)`: `HTTPError(request.full_url, status, "refused", Message(),
  BytesIO(body) if body else None)`.
- `Reply(body)`: what `urlopen` returns for a 2xx answer (a context manager whose `read()` returns `body`).

**`orchestration/tests/test_telegram_refusals.py`** (new, 4 tests, 10 cases). `SENDS` maps `hold`,
`degraded`, `brief`, `alarm` to a call of `send_hold_notice(run_id=RUN, failures=("a",), act_by="x")`,
`send_degraded_notice(run_id=RUN, failures=("a",))`, `send_brief(text="b")`, `send_alarm(text="c")`.
Import the sender's module as `from orchestration import telegram_http` and call
`telegram_http.error_word` / `telegram_http.send_request` through it, so on the unchanged tree each test
fails on its own rather than the file failing to collect.

| # | Test | Cites | Must prove |
| --- | --- | --- | --- |
| R1 | 🎯 `test_every_send_keeps_telegrams_reason_for_a_refusal`, parametrized over `SENDS` (ids `hold`, `degraded`, `brief`, `alarm`) | DSP-FAIL-01 | `answering_client(BLOCKED)`: the send returns `None` and `last_error == BLOCKED_WORD` |
| R2 | `test_every_send_keeps_the_transport_error_and_names_a_missing_id`, parametrized the same | DSP-FAIL-01 | a sender raising `TimeoutError()`: `None`, `last_error == "TimeoutError"`; a sender returning `{"ok": True, "result": {}}`: `None`, `"telegram_message_id_missing"` |
| R3 | `test_the_refusal_word_is_one_bounded_identifier` | DSP-FAIL-01, DSP-SEC-02 | `error_word` gives `telegram_409_conflict_terminated_by_other_getupdates_request_make_sure_that_only` for code 409 with `"Conflict: terminated by other getUpdates request; make sure that only one bot instance is running"`; `telegram_400_bad_request_chat_not_found`; `telegram_429_too_many_requests_retry_after_35` for `"Too Many Requests: retry after 35"`; `telegram_400` for code 400 with no description; each an identifier of at most 80 characters; and `telegram_response_invalid` for `{"ok": False}`, `{"ok": False, "error_code": "400"}`, `["ok", False]` and `None` |
| R4 | `test_the_http_sender_hands_back_telegrams_refusal_and_raises_anything_else` | DSP-FAIL-01 | `urlopen` patched on `telegram_http` to raise `http_refusal(request, 403, json.dumps(BLOCKED).encode())`: `send_request` returns `BLOCKED`; then for each of `(502, b"<html>Bad Gateway</html>")`, `(500, b'{"ok": true}')`, `(400, b'["ok", false]')`, `(400, b"\xff")`, `(400, None)` it raises `HTTPError` |

**`orchestration/tests/test_telegram_refusal_faults.py`** (new, 3 tests).

| # | Test | Cites | Must prove |
| --- | --- | --- | --- |
| F1 | 🎯 `test_a_refused_hold_notice_is_a_fault_that_names_the_refusal` | DSP-FAIL-01, DSP-OBS-01 | `urlopen` patched on `telegram_http`: `sendMessage` raises `http_refusal(request, 403, <BLOCKED as JSON>)`, any other method returns `Reply(b'{"ok": true, "result": []}')`. A `FleetPreflight` keyed `preflight:2026-12-01T22:25:00+00:00` (`checked_at` the same, `passed` false, failures `["transient:execution:alpaca-broker:TimeoutError"]`); `dispatch_with_human_answer(graph, as_of=date(2026, 12, 1), now=22:30:20 UTC that day, telegram=TelegramClient(api_token=CREDENTIAL, chat_id="operator"), settings=OrchestratorSettings(_env_file=None))` (the default sender, so the real `send_request`): `held`; `sendMessage` was called; the one `RunHold` has no `notified_at`; exactly one `Fault`, `capability` `telegram`, `message == BLOCKED_WORD` |
| F2 | `test_a_refused_brief_is_a_fault_that_names_the_refusal` | DSP-FAIL-03, DSP-SEC-02 | `seed_pair(graph)` (`daily_brief_scenarios`), `fire(graph, answering_client(BLOCKED), at(22, 50))` (`daily_brief_fixtures`): exactly one `Fault`, message `daily brief not sent for sched-2026-09-25: send failed (telegram_403_forbidden_bot_was_blocked_by_the_user)` |
| F3 | `test_the_hold_notice_names_the_act_by_time_and_promises_no_cadence` | DSP-OUT-05, DSP-OBS-02 | `send_hold_notice(run_id=RUN, failures=("a", "b"), act_by="10:10 Melbourne (23:10 UTC)")` returns 7 (the sender answers `{"ok": True, "result": {"message_id": 7}}`) and sent exactly one payload: `chat_id` `operator`; `text` `Run sched-2026-12-01 is held. Checks: a; b. Choose Run now by 10:10 Melbourne (23:10 UTC). An answer after 10:10 Melbourne (23:10 UTC) is recorded but cannot start a run today.`; `reply_markup` the two buttons `Run now` → `run_now:sched-2026-12-01`, `Skip today` → `skip_today:sched-2026-12-01` |

**`orchestration/tests/test_hold_drill.py`** (amended, one test). In
`test_a_notice_telegram_refuses_fails_the_round_at_once`, the second expected line becomes
`"  notice not sent (held) (telegram: telegram_response_invalid)"` (was `telegram_message_id_missing`:
the defect itself; the fake bot refuses with `{"ok": false}` and no code), and its docstring cites
`DL-330 D4 / DL-333`. Nothing else in the file changes.

---

## Success factors

- [x] The eight files of Appendix B carry its blob ids.
- [x] A refusal Telegram explains is one identifier word at every send, and reaches the hold's and the brief's Fault: R1, R3, F1, F2.
- [x] A transport error keeps its type at every send; a missing message id is named only for an accepted send: R2.
- [x] Anything but a JSON refusal still raises from the sender: R4.
- [x] The notice's text is exactly F3's, with its two buttons.
- [x] The drill's refused-notice round prints `telegram_response_invalid`.
- [x] Laws v1.10, the test plan and both rollups as Appendix B gives; `check_law_coverage` passes.
- [x] The three new test files exist under the names given; the red run was seen first, then the green run.
- [x] The law-cycle answer and the reading record are filled before the first change.
- [x] Each of the 12 breaks was planted, seen red on its named test, and restored.
- [x] Every module under 200 lines.
- [ ] `make ci` exit 0, 100.00 % coverage; a step the sandbox cannot run is named "not done".

---

## Traps

🪤 **Do not run `uv lock` or `uv sync`, in any form.** The lock changes in **one line**, given in
Appendix B (`0.133.1` → `0.133.2`, the lock's normalised form).

🪤 **Patch `urlopen` on `orchestration.telegram_http`**, not `send_request`: F1 must go through the real
sender, which is the point. `monkeypatch.setattr(telegram_http, "urlopen", fake)`.

🪤 **`HTTPError` with no body.** Pass `None` as its file; `HTTPError` then reads `b""`, and the sender must
re-raise, not return.

🪤 **R2's `brief` and `alarm` cases pass on the unchanged tree** (the old `_send_text` already kept the
transport's word); every other case of the three new files fails there. That is expected; the red count
includes it.

🪤 **The test-plan rows name your tests.** A test the rows name that is renamed, or whose docstring does
not cite the row's clause, fails the law-coverage step.

🪤 **Apply the diff; do not retype.** The blob ids catch a single different byte.

🪤 **`ruff format` runs as a pre-commit hook.** Run `uv run --no-sync ruff format` on the test files
before committing. No `# noqa` (the one in `telegram_http.py` is existing and stays).

🪤 **Every module under 200 lines, tests included.** One test file holding all seven tests is over 200;
hence the fakes module and two files.

🪤 **Paste step lines and verdicts into the Closeout, not the whole `make ci` log.**

---

## Guardrails (every sprint)

- No agent imports another agent; kernel imports nothing above it (`import-linter`).
- Every module < 200 lines (warn at 150), tests included. No new `# noqa`.
  📌 Prototype sizes: `orchestration/telegram_http.py` **58**, `orchestration/telegram_client.py` **136**,
  `telegram_refusal_fakes.py` **65**, `test_telegram_refusals.py` **128**, `test_telegram_refusal_faults.py` **123**.
- Module docstring declares `Agent:` / `Role:` / `External I/O:`.
- No magic numbers in code: the word's limit is `WORD_LIMIT`, named in Appendix B.
- `make ci` **every step** green, **100.00 % coverage floor**. **Never measure the gate through a
  pipe.** Redirect to a file and read the file.
- Version bump of the kind named at the top, `uv.lock` staged with it, both from Appendix B.
- Secrets never through the worktree. The worktree has **no `.env`** and this sprint needs none; the
  credentials in the tests are invented. **State which tree you ran in.**

---

## Sequencing after merge (the planner's)

1. The planner re-measures: the eight blobs against Appendix B; the planner's three test files and the
   amended drill test run in place of the builder's; the break script against the builder's test files
   (12 breaks); the branch pushed; **`make gate-ran` exits 0** from `../ta-s297`, its SHA checked against
   `git rev-parse HEAD`; the open CodeQL alerts set-diffed against the baseline of 139, **after the
   branch's CI has finished**.
2. Merge to `main`, tag. **Post-merge CodeQL** and the image build checked on `main`.
3. **F1, from the main checkout, $0, no operator needed:** `probe_refusal.py` (kit) re-run on merged
   `main` against the **test** bot and chat id `1`: `send_hold_notice` and `send_degraded_notice` leave
   `telegram_400_bad_request_chat_not_found`, `send_brief` the same, `ack_button` with a stale id
   `telegram_400_bad_request_query_is_too_old_and_response_timeout_expired_or_query`. Then the test bot's
   `getWebhookInfo` reads 0 pending. **Not while S296's drill runs** (one reader of the bot at a time).
4. **The deploy, on the operator's word:** the dispatcher retag that S296's F1 is waiting for carries
   this too. F2: the first weekday night after it reads `ACCEPTANCE PASS` with no new telegram Fault.
5. Work-queue 145 closes at F1 (the word is the fix; F2 only confirms nothing else moved).

---

## Handover — paste this to Codex

```text
You are building Sprint 297 in the worktree ../ta-s297, on the branch
sprint-297-a-telegram-refusal-is-named-by-telegrams-own-reason. Never work on main.

Read docs/sprints/sprint-297-a-telegram-refusal-is-named-by-telegrams-own-reason.md, whole, before
anything else. It is the spec, and its bottom sections are your handback. Every decision is made:
Appendix B is the whole production change (eight files, the law cycle included), and you write three
test files and amend one test.

In order:
1. Read orchestration/laws/dispatcher/laws.md and test-plan.md, docs/laws/conventions.md and
   docs/laws/drift-register.md, and DL-333 in docs/design-log.md. Fill the Law reading record in the
   spec BEFORE any change. The law-cycle answer: Yes, a sharper guarantee (DSP-FAIL-01 and
   DSP-OUT-05 amended, no clause added), written in full in Appendix B.
2. Write the test files of the Test plan: create orchestration/tests/telegram_refusal_fakes.py,
   orchestration/tests/test_telegram_refusals.py and
   orchestration/tests/test_telegram_refusal_faults.py; amend the one test in
   orchestration/tests/test_hold_drill.py as described. Exactly the test names given; docstrings cite
   the clauses the tables give. Run
     uv run --no-sync pytest orchestration/tests/test_telegram_refusals.py orchestration/tests/test_telegram_refusal_faults.py orchestration/tests/test_hold_drill.py --no-cov -q -p no:cacheprovider
   on the unchanged production files and paste the output into the Closeout. Expected: 12 failed, 12 passed.
3. Apply Appendix B: save its diff block to a file outside the repository's tracked files and run
   git apply on it. Then git hash-object on the eight files must print the eight blob ids
   Appendix B gives. Do NOT run uv lock or uv sync in any form.
4. Run the same pytest command again: 24 passed.
5. Plant the 12 breaks of Appendix C one at a time. Each must go red on the test named for it.
   Restore each with git checkout of that file before the next (commit your work first, or keep a
   copy, so the restore returns your built file).
6. Run uv run --no-sync ruff format on the test files, then make ci redirected to a file, and read
   the file. If a step cannot run in your sandbox (the dependency audit needs a network), say
   "not done" for that step and paste its lines.
7. Fill Test plan results, Closeout and Return notes; set Status to BUILT here and in this sprint's
   row of docs/sprints/README.md (the row's status cell must lead with BUILT). Commit on the branch
   if your sandbox lets you write the repository's git directory; if not, leave the tree
   uncommitted and say so.

DO NOT: run uv lock or uv sync; run any script outside pytest and make ci; make any network call,
including to Telegram; run any az command; change any file Appendix B does not name except the three
new test files, the one test in test_hold_drill.py, this spec and docs/sprints/README.md; edit
daily_brief.py, container_sensor.py, scheduled_dispatch_polling.py or kernel/; add a design-log
entry; edit docs/STATE.md, docs/work-queue.md or docs/design-log.md; add entries to
.secrets.baseline; add a noqa; name a test constant *TOKEN* (ruff S105); paste a whole make ci log
into the spec; measure make ci through a pipe.

Traps: patch urlopen on orchestration.telegram_http, so F1 runs the real sender; an HTTPError built
with no body reads b"" and must re-raise; R2's brief and alarm cases already pass on the unchanged
tree, which the expected red count includes; the test-plan rows name your tests, so keep the names
and cite the clauses; every module under 200 lines, tests included; apply the diff, never retype;
ruff format is a pre-commit hook.

Two tiers of trouble. A wrong path, count or command in this spec whose intent is plain: correct
it, go on, and record it in the Return notes. A blob id that does not match after a clean git
apply, a law that contradicts the spec, an existing test that fails, or a break that stays green:
STOP and report. State anything not done as "not done" or "verified failing". Never write a Result
for work you have not done.

Handback checklist, each answered in the Closeout:
 1. Law reading record filled before the first change; the law-cycle answer with its reason.
 2. Red output of step 2 pasted.
 3. The eight blob ids after git apply, as printed.
 4. Green output of step 4 pasted.
 5. git diff --stat against the base: exactly Appendix B's eight files, the three new test files,
    test_hold_drill.py, this spec and docs/sprints/README.md.
 6. The 12 breaks, one line each: the test that went red, and restored.
 7. The line counts of the two changed modules and the three new test files.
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
| Sender and client | `orchestration/laws/dispatcher/laws.md` and `test-plan.md`, whole; `docs/laws/conventions.md` and `drift-register.md`, whole; DL-333 | DSP-FAIL-01, DSP-STA-02, DSP-SEC-01, DSP-SEC-02, DSP-SEC-03, DSP-OUT-05, DSP-OBS-01, DSP-OBS-02, DSP-FAIL-03 | Confirmed before code changes: apply the prescribed v1.10 amendment; preserve identifier guards and the first failure word. |
| Drill expectation | Dispatcher book, conventions and DL-333 D6 | DL-330 D4 / DL-333 | Fake refusal has no code: expect `telegram_response_invalid`. |

**Law-cycle question — does this sprint change `contracts/` or add a new guarantee?** No contracts change. Yes, a sharper guarantee: DSP-FAIL-01 specifies the refusal word and preserves the first failure; DSP-OUT-05 specifies notice content without cadence. Appendix B supplies the complete v1.10 amendment; no clause added, 49 / 52 unchanged.

**Contradictions found between a law and this spec:** None; the two sharpened clauses are an explicit authorized amendment.

**Laws found silent where a decision was needed:** None beyond the guarantees already decided in DL-333 and supplied in Appendix B.

**Clauses that were ⬜ and are now proven:** None claimed at reading time; this sprint re-proves existing green clauses.

---

## Test plan results — fill at handback

| Plan # | Final test name | File | Status | Clause(s) cited |
| --- | --- | --- | --- | --- |
| R1 | `test_every_send_keeps_telegrams_reason_for_a_refusal` | `orchestration/tests/test_telegram_refusals.py` | PASS, 4 cases | DSP-FAIL-01 |
| R2 | `test_every_send_keeps_the_transport_error_and_names_a_missing_id` | `orchestration/tests/test_telegram_refusals.py` | PASS, 4 cases | DSP-FAIL-01 |
| R3 | `test_the_refusal_word_is_one_bounded_identifier` | `orchestration/tests/test_telegram_refusals.py` | PASS | DSP-FAIL-01 / DSP-SEC-02 |
| R4 | `test_the_http_sender_hands_back_telegrams_refusal_and_raises_anything_else` | `orchestration/tests/test_telegram_refusals.py` | PASS | DSP-FAIL-01 |
| F1 | `test_a_refused_hold_notice_is_a_fault_that_names_the_refusal` | `orchestration/tests/test_telegram_refusal_faults.py` | PASS, real sender and in-memory graph | DSP-FAIL-01 / DSP-OBS-01 |
| F2 | `test_a_refused_brief_is_a_fault_that_names_the_refusal` | `orchestration/tests/test_telegram_refusal_faults.py` | PASS | DSP-FAIL-03 / DSP-SEC-02 |
| F3 | `test_the_hold_notice_names_the_act_by_time_and_promises_no_cadence` | `orchestration/tests/test_telegram_refusal_faults.py` | PASS | DSP-OUT-05 / DSP-OBS-02 |
| Drill | `test_a_notice_telegram_refuses_fails_the_round_at_once` | `orchestration/tests/test_hold_drill.py` | PASS, amended expectation | DL-330 D4 / DL-333 |

**Tests added beyond the plan:** None. `telegram_refusal_fakes.py` provides only the planned synthetic helpers.

---

## Closeout — evidence

**Status:** BUILT

**Tree the proofs ran in (and `.env` present?):** `C:\Users\yury_\Downloads\project\ta-s297`, branch `sprint-297-a-telegram-refusal-is-named-by-telegrams-own-reason`, initially clean at base `cd34b8b045ce1cfc5adc860287e43a64713f3841` (also local `origin/main`). `Test-Path .env` printed `False`. Proof commands used `UV_NO_SYNC=1`, `UV_OFFLINE=1`, `PYTHONUTF8=1`, `PYTHON_DOTENV_DISABLED=1`; no live bot or graph was called.

**Result:** Appendix B applied with `git apply`; eight of eight blobs matched. Required focused run: 12 failed / 12 passed before production changes, then 24 passed. All 12 breaks failed on their named test and were restored with `git checkout -- <file>` from the staged built files; copies also kept outside the worktree. Full CI evidence follows below; no remote or live proof claimed.

**Files changed:** Appendix B's eight files, the three new test files, the one test in `test_hold_drill.py`, this spec and `docs/sprints/README.md`: 14 paths. Exact blob output after the clean apply:

```text
977f3eec6c641dcf28b63ff690648918ef052bad  docs/laws/INDEX.md
10dbb675f2f0c028a26c2d5b1d800cb55fdf5446  docs/laws/ledger.md
65d1edd4c450cbb92f4ddcb33038e6f2d8f5504b  orchestration/laws/dispatcher/laws.md
5004c722563b03262f2351af8ea13dc71e40e238  orchestration/laws/dispatcher/test-plan.md
c4bd4f5ed1fcfeb6b12a3e398b7c1ac88647cb0f  orchestration/telegram_client.py
42ed8bd0218c161b8bc969a1628299ad6a3b2811  orchestration/telegram_http.py
d28581cb413e16ad9ce525be7eaca40da78da99f  pyproject.toml
dfd259e3e331fe4e4dbc8f7122ac41036ff5cb64  uv.lock
```

**Design decisions:** recorded as [`DL-333`](../design-log.md) by the planner — seven decisions, each
with what it ruled out.

**Commit:** Build and recorded proof committed on the required branch as `de96c3be156788a89b005ee10d54188014ef3556`; all commit hooks passed. This evidence amendment follows as a documentation-only commit; its final SHA is returned in the builder's reply. Status is BUILT in both the spec and this sprint's README row.

**Scope diff against base:** `git diff --stat cd34b8b045ce1cfc5adc860287e43a64713f3841`, including this evidence amendment:

```text
 docs/laws/INDEX.md                                 |   2 +-
 docs/laws/ledger.md                                |   2 +-
 docs/sprints/README.md                             |   2 +-
 ...ram-refusal-is-named-by-telegrams-own-reason.md | 266 ++++++++++++++++++---
 orchestration/laws/dispatcher/laws.md              |  20 +-
 orchestration/laws/dispatcher/test-plan.md         |   8 +-
 orchestration/telegram_client.py                   |  41 +---
 orchestration/telegram_http.py                     |  41 +++-
 orchestration/tests/telegram_refusal_fakes.py      |  68 ++++++
 orchestration/tests/test_hold_drill.py             |   4 +-
 .../tests/test_telegram_refusal_faults.py          | 122 ++++++++++
 orchestration/tests/test_telegram_refusals.py      | 112 +++++++++
 pyproject.toml                                     |   2 +-
 uv.lock                                            |   2 +-
 14 files changed, 614 insertions(+), 78 deletions(-)
```

**Proof — the red run first:**

```text
FFFFFF..FFFFF.....F.....                                                 [100%]
================================== FAILURES ===================================
_________ test_every_send_keeps_telegrams_reason_for_a_refusal[hold] __________
orchestration\tests\test_telegram_refusals.py:43: in test_every_send_keeps_telegrams_reason_for_a_refusal
    assert client.last_error == BLOCKED_WORD
E   AssertionError: assert 'telegram_message_id_missing' == 'telegram_403...d_by_the_user'
E
E     - telegram_403_forbidden_bot_was_blocked_by_the_user
E     + telegram_message_id_missing
_______ test_every_send_keeps_telegrams_reason_for_a_refusal[degraded] ________
orchestration\tests\test_telegram_refusals.py:43: in test_every_send_keeps_telegrams_reason_for_a_refusal
    assert client.last_error == BLOCKED_WORD
E   AssertionError: assert 'telegram_message_id_missing' == 'telegram_403...d_by_the_user'
E
E     - telegram_403_forbidden_bot_was_blocked_by_the_user
E     + telegram_message_id_missing
_________ test_every_send_keeps_telegrams_reason_for_a_refusal[brief] _________
orchestration\tests\test_telegram_refusals.py:43: in test_every_send_keeps_telegrams_reason_for_a_refusal
    assert client.last_error == BLOCKED_WORD
E   AssertionError: assert 'telegram_response_invalid' == 'telegram_403...d_by_the_user'
E
E     - telegram_403_forbidden_bot_was_blocked_by_the_user
E     + telegram_response_invalid
_________ test_every_send_keeps_telegrams_reason_for_a_refusal[alarm] _________
orchestration\tests\test_telegram_refusals.py:43: in test_every_send_keeps_telegrams_reason_for_a_refusal
    assert client.last_error == BLOCKED_WORD
E   AssertionError: assert 'telegram_response_invalid' == 'telegram_403...d_by_the_user'
E
E     - telegram_403_forbidden_bot_was_blocked_by_the_user
E     + telegram_response_invalid
___ test_every_send_keeps_the_transport_error_and_names_a_missing_id[hold] ____
orchestration\tests\test_telegram_refusals.py:53: in test_every_send_keeps_the_transport_error_and_names_a_missing_id
    assert client.last_error == "TimeoutError"
E   AssertionError: assert 'telegram_message_id_missing' == 'TimeoutError'
E
E     - TimeoutError
E     + telegram_message_id_missing
_ test_every_send_keeps_the_transport_error_and_names_a_missing_id[degraded] __
orchestration\tests\test_telegram_refusals.py:53: in test_every_send_keeps_the_transport_error_and_names_a_missing_id
    assert client.last_error == "TimeoutError"
E   AssertionError: assert 'telegram_message_id_missing' == 'TimeoutError'
E
E     - TimeoutError
E     + telegram_message_id_missing
_______________ test_the_refusal_word_is_one_bounded_identifier _______________
orchestration\tests\test_telegram_refusals.py:70: in test_the_refusal_word_is_one_bounded_identifier
    word = telegram_http.error_word(
           ^^^^^^^^^^^^^^^^^^^^^^^^
E   AttributeError: module 'orchestration.telegram_http' has no attribute 'error_word'
_ test_the_http_sender_hands_back_telegrams_refusal_and_raises_anything_else __
orchestration\tests\test_telegram_refusals.py:89: in test_the_http_sender_hands_back_telegrams_refusal_and_raises_anything_else
    assert telegram_http.send_request(CREDENTIAL, "sendMessage", {}, 1.0) == BLOCKED
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
orchestration\telegram_http.py:24: in send_request
    with urlopen(request, timeout=timeout) as response:  # noqa: S310
         ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
orchestration\tests\test_telegram_refusals.py:85: in refuse
    raise http_refusal(request, status, body)
E   urllib.error.HTTPError: HTTP Error 403: refused
________ test_a_refused_hold_notice_is_a_fault_that_names_the_refusal _________
orchestration\tests\test_telegram_refusal_faults.py:65: in test_a_refused_hold_notice_is_a_fault_that_names_the_refusal
    assert fault.props["message"] == BLOCKED_WORD
E   AssertionError: assert 'telegram_message_id_missing' == 'telegram_403...d_by_the_user'
E
E     - telegram_403_forbidden_bot_was_blocked_by_the_user
E     + telegram_message_id_missing
___________ test_a_refused_brief_is_a_fault_that_names_the_refusal ____________
orchestration\tests\test_telegram_refusal_faults.py:74: in test_a_refused_brief_is_a_fault_that_names_the_refusal
    assert fault.props["message"] == (
E   AssertionError: assert 'daily brief ...onse_invalid)' == 'daily brief ..._by_the_user)'
E
E     Skipping 55 identical leading characters in diff, use -v to show
E     - (telegram_403_forbidden_bot_was_blocked_by_the_user)
E     + (telegram_response_invalid)
_____ test_the_hold_notice_names_the_act_by_time_and_promises_no_cadence ______
orchestration\tests\test_telegram_refusal_faults.py:93: in test_the_hold_notice_names_the_act_by_time_and_promises_no_cadence
    assert sent == [{
E   AssertionError: assert [{'chat_id': ...6-12-01'}]]}}] == [{'chat_id': ...6-12-01'}]]}}]
E
E     At index 0 diff: {'chat_id': 'operator', 'text': 'Run sched-2026-12-01 is held. Checks: a; b. Choose Run now by 10:10 Melbourne (23:10 UTC). Your answer is checked every 10 minutes. After 10:10 Melbourne (23:10 UTC), it is recorded but cannot start a run today.', 'reply_markup': {'inline_keyboard': [[{'text': 'Run now', 'callback_data': 'run_now:sched-2026-12-01'}, {'text': 'Skip today', 'callback_data': 'skip_today:sched-2026-12-01'}]]}} != {'chat_id': 'operator', 'text': 'Run sched-2026-12-01 is held. Checks: a; b. Choose Run now by 10:10 Melbourne (23:10 UTC). An ans...
E
E     ...Full output truncated (2 lines hidden), use '-vv' to show
___________ test_a_notice_telegram_refuses_fails_the_round_at_once ____________
orchestration\tests\test_hold_drill.py:94: in test_a_notice_telegram_refuses_fails_the_round_at_once
    assert lines == [
E   AssertionError: assert ['sched-2026-..._id_missing)'] == ['sched-2026-...nse_invalid)']
E
E     At index 1 diff: '  notice not sent (held) (telegram: telegram_message_id_missing)' != '  notice not sent (held) (telegram: telegram_response_invalid)'
E     Use -v to get more diff
=========================== short test summary info ===========================
FAILED orchestration/tests/test_telegram_refusals.py::test_every_send_keeps_telegrams_reason_for_a_refusal[hold]
FAILED orchestration/tests/test_telegram_refusals.py::test_every_send_keeps_telegrams_reason_for_a_refusal[degraded]
FAILED orchestration/tests/test_telegram_refusals.py::test_every_send_keeps_telegrams_reason_for_a_refusal[brief]
FAILED orchestration/tests/test_telegram_refusals.py::test_every_send_keeps_telegrams_reason_for_a_refusal[alarm]
FAILED orchestration/tests/test_telegram_refusals.py::test_every_send_keeps_the_transport_error_and_names_a_missing_id[hold]
FAILED orchestration/tests/test_telegram_refusals.py::test_every_send_keeps_the_transport_error_and_names_a_missing_id[degraded]
FAILED orchestration/tests/test_telegram_refusals.py::test_the_refusal_word_is_one_bounded_identifier
FAILED orchestration/tests/test_telegram_refusals.py::test_the_http_sender_hands_back_telegrams_refusal_and_raises_anything_else
FAILED orchestration/tests/test_telegram_refusal_faults.py::test_a_refused_hold_notice_is_a_fault_that_names_the_refusal
FAILED orchestration/tests/test_telegram_refusal_faults.py::test_a_refused_brief_is_a_fault_that_names_the_refusal
FAILED orchestration/tests/test_telegram_refusal_faults.py::test_the_hold_notice_names_the_act_by_time_and_promises_no_cadence
FAILED orchestration/tests/test_hold_drill.py::test_a_notice_telegram_refuses_fails_the_round_at_once
12 failed, 12 passed in 2.51s
```

**Proof — the green run:**

```text
........................                                                 [100%]
24 passed in 1.63s
```

**Guards planted:** Every break ran separately with `uv run --no-sync pytest <named-test> --no-cov -q -p no:cacheprovider`. Raw outputs are `C:\Users\yury_\Downloads\project\s297-break-1.txt` through `s297-break-12.txt`; each exited 1. Each built file was restored before the next break.

```text
B1 R3 test_the_refusal_word_is_one_bounded_identifier: 1 failed; restored
B2 F1 test_a_refused_hold_notice_is_a_fault_that_names_the_refusal: 1 failed; restored
B3 R4 test_the_http_sender_hands_back_telegrams_refusal_and_raises_anything_else: 1 failed; restored
B4 R4 test_the_http_sender_hands_back_telegrams_refusal_and_raises_anything_else: 1 failed; restored
B5 R1 test_every_send_keeps_telegrams_reason_for_a_refusal: 4 failed; restored
B6 R3 test_the_refusal_word_is_one_bounded_identifier: 1 failed; restored
B7 R3 test_the_refusal_word_is_one_bounded_identifier: 1 failed; restored
B8 R2 test_every_send_keeps_the_transport_error_and_names_a_missing_id: 4 failed; restored
B9 F2 test_a_refused_brief_is_a_fault_that_names_the_refusal: 1 failed; restored
B10 F3 test_the_hold_notice_names_the_act_by_time_and_promises_no_cadence: 1 failed; restored
B11 F3 test_the_hold_notice_names_the_act_by_time_and_promises_no_cadence: 1 failed; restored
B12 F3 test_the_hold_notice_names_the_act_by_time_and_promises_no_cadence: 1 failed; restored
```

**Module line counts:** Measured after `uv run --no-sync ruff format` on the four test files:

```text
58  orchestration/telegram_http.py
136  orchestration/telegram_client.py
68  orchestration/tests/telegram_refusal_fakes.py
112  orchestration/tests/test_telegram_refusals.py
122  orchestration/tests/test_telegram_refusal_faults.py
```

**`make ci`:** Verified failing overall, exit **2**. Command: `make ci 'SHELL=C:/Program Files/Git/bin/bash.exe' > C:\Users\yury_\Downloads\project\s297-make-ci.txt 2>&1`; exit captured immediately, without a pipe. The log was read. All 16 steps counted from the current Makefile:

| Step | Verdict | Observed line / evidence |
| --- | --- | --- |
| 1 Ruff | PASS, exit 0 | `uv run ruff check . --output-format=github` was silent and the format step followed |
| 2 Format | PASS, exit 0 | `1876 files already formatted` |
| 3 Mypy | PASS, exit 0 | `Success: no issues found in 1322 source files` |
| 4 Import-linter | PASS, exit 0 | `Contracts: 5 kept, 0 broken.` |
| 5 Module size | PASS, exit 0 | `uv run python scripts/check_module_size.py kernel contracts agents orchestration surfaces tests scripts`; warnings and frozen legacy rows only; module-header step followed |
| 6 Module headers | PASS, exit 0 | `uv run python scripts/check_module_header.py kernel contracts agents orchestration surfaces scripts`; silent, law-coverage step followed |
| 7 Law coverage | PASS, exit 0 | `uv run python scripts/check_law_coverage.py`; silent, PARAM sync followed |
| 8 PARAM/settings sync | PASS, exit 0 | `uv run python scripts/check_param_law_sync.py`; existing PM envelope warnings only, sprint-status step followed |
| 9 Sprint status | PASS, exit 0 | `docs_seen=303 SPEC=10 BUILT=1 MERGED=292 UNMAPPED=0 MISSING=0` |
| 10 Tracker size | PASS, exit 0 | `[WARN] docs/sprints/README.md: 94,460 of 96,000 bytes (98 %)`; other tracker rows OK; links step followed |
| 11 Markdown links | PASS, exit 0 | `uv run python scripts/check_markdown_links.py`; silent, version step followed |
| 12 Version scheme | PASS, exit 0 | `uv run python scripts/check_version_scheme.py`; silent, pytest followed |
| 13 Pytest | PASS, exit 0 | `5497 passed, 8 skipped, 2470 warnings in 566.41s (0:09:26)`; `100.00%` coverage |
| 14 Dependency audit | **not done**, interrupted | `uv run python scripts/check_dependency_audit.py` launched despite the intended wrapper; audit processes terminated; `make: *** [Makefile:60: ci] Error -1` |
| 15 Detect-secrets in CI | **not done** | Make stopped at step 14 |
| 16 Untracked secrets | **not done** | Make stopped at step 14 |

Pasted final lines:

```text
TOTAL                                                           22437      0   4798      0  100.00%
Coverage HTML written to dir htmlcov
Required test coverage of 100.0% reached. Total coverage: 100.00%
========= 5497 passed, 8 skipped, 2470 warnings in 566.41s (0:09:26) ==========
uv run python scripts/check_dependency_audit.py
make: *** [Makefile:60: ci] Error -1
```

**No-network compliance:** **unverified**. The external shell wrapper was intended to block the audit before launch, and Bash `command -v uv` resolved to it. Windows Make's direct executable launch bypassed it and started the real audit, including pip-audit processes. Those processes were terminated when observed. No completed audit verdict was produced, and no claim is made that no network request occurred. This is a builder process failure, not a green gate.

**Separate commit-hook evidence:** The build commit exited 0; hooks included `Detect secrets ... Passed`, `markdownlint-cli2 ... Passed`, Ruff, mypy, module size/header, law coverage and import-linter. This does not turn the interrupted CI audit or its unrun final steps green. Hook output: `C:\Users\yury_\Downloads\project\s297-commit.txt`. `.secrets.baseline` was unchanged. Commit hooks used offline/no-sync flags, `PIP_NO_INDEX=1`, `npm_config_offline=true`, and `GIT_ALLOW_PROTOCOL=file`.

**`make gate-ran`:** the planner's, after the push (the builder's sandbox has no network).

**Not met / verified failing:** Overall `make ci` verified failing (exit 2); dependency audit not done (interrupted), CI detect-secrets and untracked-secrets steps not done. No-network compliance unverified because the audit blocker failed. Push, exact-SHA remote gate, CodeQL comparison, merge, deployment and F1/F2 not done. Status is BUILT in the spec and the README row; local test proof does not establish a green CI/security gate.

---

## Return notes

- No path/count correction or production pivot was needed: all eight Appendix B blobs matched after clean `git apply`; no `uv lock` or `uv sync` was run.
- The first `make ci` attempt stopped at Ruff on the new tests (two imports needed a `TYPE_CHECKING` block; the HTTP fake's closure variables needed underscore names). Corrected within the three test files, formatted and re-ran the gate. No existing test failure was repaired or concealed.
- The attempted external `uv` shell blocker was insufficient on Windows Make: `command -v uv` resolved to it, but Make launched the real executable directly. The audit and pip-audit processes were terminated when observed. No-network compliance is unverified; no audit result is claimed. A future offline run needs a blocker at the actual executable boundary, validated through Make itself before launching the gate.
- The sprint's explicit file list overrides the general skill's `docs/local/STATE.md` updates. No state, queue, design-log, baseline, guard, kernel or contracts file was edited. Repository diagnostic scripts ran through `make ci`, pytest, or the required commit hooks.
- Existing tracker warning: `docs/sprints/README.md` is 94,460 of 96,000 bytes (98 %); trimming it is outside this sprint.
- Planner sequencing remains: online audit and exact-SHA remote gates, CodeQL comparison, F1 on the test bot, then an operator-authorized dispatcher retag and F2. Push, merge, deploy and live proof: not done.

---

## Planner review — 2026-12-02

**Review of the handback (`ed068667`, built by Codex; build commit `de96c3be`).** The eight
production blobs equal Appendix B's and the prototype's (0 of 8 differ); the diff touches exactly
those eight paths, the four test files, this spec and the sprint README; no `.secrets.baseline`,
`Makefile` or workflow change. The planner's four test files in place of the builder's: 24 passed,
the tree restored clean after (kit `wq145-2026-12-02/planner_tests_on_builder_ed068667.txt`). The 12
breaks of Appendix C against the builder's tests: 12 of 12 red, the tree clean after (kit
`breaks_builder_ed068667.txt`). The builder's own `make ci` log, read: 5,497 passed, 8 skipped,
100.00 %, every step through pytest passed; exit 2 because the builder stopped the dependency audit,
which its wrapper failed to block, so the audit and the two secrets steps did not run there. That is
the builder's process, not the change: the remote gate runs all sixteen steps on a clean tree.

**No rebase needed:** `main` had not moved since the spec (`cd34b8b0` = the branch's base). The remote
gate: **GATE PROVEN `ed068667`** (CI, CodeQL, Security Findings, attempt 1), run from `../ta-s297` with
that `HEAD` (kit `gate_ran_ed068667.txt`). CodeQL on the branch, read after its CI had finished: 139
open against 139, none added, none removed, 0 errors (kit `codeql_open_sprint297.txt`, the new
baseline). `main` fast-forwarded to `ed068667`, tag `v0.133.02`. `main`'s runs on `ed068667`: CI, CodeQL,
Security Findings and the image build all `success`; 0 open error-level alerts on `main`. The builder's logs
are in kit `codex_handback/`.

**F1 PASS** (2026-12-02, merged `main` `ed068667`, $0, the test bot, chat id `1`, no operator):
`probe_refusal.py` reads the sender handing back each refusal as Telegram's JSON (400 chat not found,
401 Unauthorized, 400 query too old) instead of raising; `send_hold_notice`, `send_degraded_notice` and
`send_brief` leave `telegram_400_bad_request_chat_not_found` (before: `telegram_message_id_missing`
twice and `HTTPError`); `ack_button` with a stale id leaves
`telegram_400_bad_request_query_is_too_old_and_response_timeout_expired_or_query`, cut at 80 (before:
`HTTPError`). The test bot's `getWebhookInfo`: 0 pending, no webhook (kit
`probe_refusal_f1_ed068667.txt`). S296's drill was not running. Work-queue 145 closed.

**Owed:** the deploy, on the operator's word, rides the dispatcher retag that S296's F1 is waiting
for; F2 is then a weekday night reading `ACCEPTANCE PASS` with no new telegram Fault.

---

## Closeout of the planner's prototype — measured 2026-12-02

Prototype `../ta-s297-proto`, local branch `proto-s297` (never pushed), from `main` `06594bfe`;
final commit `d9f81255`. Kit OneDrive `wq145-2026-12-02/`.

- **Red**, the three new test files and the amended drill test on the unchanged production files:
  **12 failed, 12 passed** (kit `red_on_unchanged.txt` holds the first run, before the drill test was amended). The
  failures read the defect itself: the hold and degraded notices leave `telegram_message_id_missing`
  for a refusal and for a raised `TimeoutError`; the brief and the alarm leave
  `telegram_response_invalid`; `error_word` does not exist; the sender raises the refusal; the hold's
  Fault reads `telegram_message_id_missing`; the notice says *"Your answer is checked every 10 minutes"*.
- **Green**, the same command after the change: **24 passed**.
- **`make ci`** on `d9f81255` (`UV_NO_SYNC=1`, redirected to kit `proto_make_ci.txt`): exit 0;
  5,497 passed, 8 skipped, 100.00 %; dependency audit `No unaccepted vulnerabilities; 1 accepted
  advisory re-checked`; detect-secrets passed.
- **Breaks: 12 of 12 red** on `d9f81255`, the tree clean after (kit `s297_breaks_on_prototype.txt`).
- **One existing test went red on the way, and its amendment is part of the change:**
  `test_hold_drill.py::test_a_notice_telegram_refuses_fails_the_round_at_once` pinned
  `telegram_message_id_missing`, the defect (DL-333 D6).
- **A first test file of 255 lines** crossed the 200-line block; hence the fakes module and two files.
- **Dry run** from the committed spec (`9c46ac88`) in `../ta-s297`, the planner's four test files in
  place: red 12 failed, 12 passed; Appendix B extracted and applied with `git apply`, **0 of 8 blobs
  differ** (the commit hook had stripped the blank context lines' single space; `git apply` took them);
  green 24 passed; the tree restored clean (kit `dry_run_297.txt`).

---

## Appendix B — the change, measured on the planner's prototype

Eight files. Apply the block below with `git apply`; then `git hash-object` on each file must print:

```text
977f3eec6c641dcf28b63ff690648918ef052bad  docs/laws/INDEX.md
10dbb675f2f0c028a26c2d5b1d800cb55fdf5446  docs/laws/ledger.md
65d1edd4c450cbb92f4ddcb33038e6f2d8f5504b  orchestration/laws/dispatcher/laws.md
5004c722563b03262f2351af8ea13dc71e40e238  orchestration/laws/dispatcher/test-plan.md
c4bd4f5ed1fcfeb6b12a3e398b7c1ac88647cb0f  orchestration/telegram_client.py
42ed8bd0218c161b8bc969a1628299ad6a3b2811  orchestration/telegram_http.py
d28581cb413e16ad9ce525be7eaca40da78da99f  pyproject.toml
dfd259e3e331fe4e4dbc8f7122ac41036ff5cb64  uv.lock
```

The block (`git diff` from `main` `06594bfe` to the prototype's `d9f81255`, these eight files only):

```diff
diff --git a/docs/laws/INDEX.md b/docs/laws/INDEX.md
index 6d90d989..977f3eec 100644
--- a/docs/laws/INDEX.md
+++ b/docs/laws/INDEX.md
@@ -52,7 +52,7 @@ Each agent's law files live at `agents/<name>/laws/`:
 | curator | ✅ LOCKED v1.1 (S205) | 23 / 47 | S205 rewrites and proves `CUR-TYP-01`; counters are clauses proven / clauses declared |
 | researcher | ✅ LOCKED v1.2 (DL-203) | 20 / 43 | DL-203 reconciles `PARAM` only; S205 rewrites and proves `RES-TYP-01`; counters are clauses proven / clauses declared |
 | master | ✅ LOCKED v1.12 (S277, DL-289) | 33 / 58 | S277 (DL-289 amendment 4) re-proves every-candidate probing, later proven fallback/key handover, refusal and unanswered pass-over, and recorded llm_fallbacks; no clause added. S276 (DL-289 amendment 1) adds and proves MST-OUT-05, MST-NEV-08 and MST-FAIL-08; amended MST-OUT-04, MST-NEV-07 and MST-OBS-04 re-proven for ordered candidate choice, key containment and recorded passed-over outcomes. Before that S272 (DL-297) adds and proves MST-TRG-03, MST-ORD-04 and MST-OBS-05 and proves amended MST-OUT-03; DRIFT-113 corrected, recovery at boot not built; before that S262 (DL-282) amends and re-proves `MST-OUT-04` for selected-vendor readiness and adds and proves `MST-NEV-07` for validated probe/key selection; DRIFT-105 corrected; before that S251 adds and proves `MST-FAIL-07` (the start-up refusal of an unhonourable remediation mode; remediation outside the constitution until DL-36 C/D; DRIFT-059); S244 amends and proves `MST-TRG-01`/`MST-ORD-02`, re-proves `MST-STA-02`/`MST-IDM-01`, and adds and proves `MST-IDM-03` (boot-id replay), `MST-ORD-03` (concurrent EHLO) and `MST-FAIL-06` (loud budget exhaustion), DRIFT-091; S232 adds and proves `MST-DEP-05` (substrate-only imports) and corrects `MST-NEV-01`/`MST-SEC-03`/`MST-DEP-03` to name the pack data actually consulted; DL-203 reconciles `PARAM` only; S217 adds and proves `MST-OUT-04` whole-fleet readiness and `MST-FAIL-05` classification; S205 rewrites and proves `MST-TYP-01`; S188 adds and proves credential-test handover guards; RSA/Key Vault clauses deferred S74; S204 gives every clause a row and makes rowless clauses a hard gate |
-| dispatcher | ✅ LOCKED v1.9 (S296, DL-332) | 49 / 52 | S296 (DL-332) adds and proves DSP-TRG-05 (a held fire stays on the operator's bot until 30 s before the next tick and acts on a press at once) and DSP-PERF-02 (a press acknowledged within seconds), and amends DSP-STA-02, DSP-OBS-04 and CAP (`wait_answer`). S287 (DL-311) adds and proves DSP-OUT-10 (the brief's book lines: the held names past their declared target and the forecast's odds, from the active Positions and the session's held claims read by key), amends DSP-DEP-01 and CAP for the Position and BarrierForecast reads, and moves DSP-OUT-09 back under Outputs. S285 (DL-309) adds and proves DSP-NEV-04 (a placed run is never held again) and DSP-OBS-04 (each fire's line says what it did), amends DSP-TRG-01 and DSP-PERF-01 (the last placing fire is the 23:10 tick) and DSP-IDM-02, and proves DSP-TYP-01 with the fourth action, `already-placed`. S278 (DL-301 amendment 7) amends and re-proves DSP-IN-05 for named platform failures, unknown warnings except the five measured deploy/wake by-products, and the platform's own safe why; A31-A37 also re-prove DSP-IDM-04 and DSP-OUT-07. No clause added; count unchanged. S277 (DL-289 amendment 4) re-proves DSP-OUT-09 with activation parts before the runs switch lines; no clause added. S276 (DL-289 amendment 1) adds and proves DSP-OUT-09 for the brief LLM line; DSP-DEP-01 and CAP include recent AgentInstance reads, dependency envelope still gray. Before that S275 (DL-301 amendments 1 and 2) adds and proves the ten sensor clauses; A1–A30 pass and all 35 specified breaks turn a builder test red, then restore. S251 names the daily brief in the purpose line and `DSP-IDN-03` (DRIFT-077); Component book under `orchestration/laws/dispatcher/`; scheduled placement, the human-hold loop and the daily brief (S234, DL-230/DL-231); `orchestration.dispatcher.Dispatcher` named out of scope by DL-221; closes DRIFT-068 and DRIFT-069 |
+| dispatcher | ✅ LOCKED v1.10 (S297, DL-333) | 49 / 52 | S297 (DL-333) amends and re-proves DSP-FAIL-01 (a refused send's fault names Telegram's own reason as one word, and no later step replaces the first failure's word) and DSP-OUT-05 (the held-run notice promises no answer cadence); no clause added; count unchanged. S296 (DL-332) adds and proves DSP-TRG-05 (a held fire stays on the operator's bot until 30 s before the next tick and acts on a press at once) and DSP-PERF-02 (a press acknowledged within seconds), and amends DSP-STA-02, DSP-OBS-04 and CAP (`wait_answer`). S287 (DL-311) adds and proves DSP-OUT-10 (the brief's book lines: the held names past their declared target and the forecast's odds, from the active Positions and the session's held claims read by key), amends DSP-DEP-01 and CAP for the Position and BarrierForecast reads, and moves DSP-OUT-09 back under Outputs. S285 (DL-309) adds and proves DSP-NEV-04 (a placed run is never held again) and DSP-OBS-04 (each fire's line says what it did), amends DSP-TRG-01 and DSP-PERF-01 (the last placing fire is the 23:10 tick) and DSP-IDM-02, and proves DSP-TYP-01 with the fourth action, `already-placed`. S278 (DL-301 amendment 7) amends and re-proves DSP-IN-05 for named platform failures, unknown warnings except the five measured deploy/wake by-products, and the platform's own safe why; A31-A37 also re-prove DSP-IDM-04 and DSP-OUT-07. No clause added; count unchanged. S277 (DL-289 amendment 4) re-proves DSP-OUT-09 with activation parts before the runs switch lines; no clause added. S276 (DL-289 amendment 1) adds and proves DSP-OUT-09 for the brief LLM line; DSP-DEP-01 and CAP include recent AgentInstance reads, dependency envelope still gray. Before that S275 (DL-301 amendments 1 and 2) adds and proves the ten sensor clauses; A1–A30 pass and all 35 specified breaks turn a builder test red, then restore. S251 names the daily brief in the purpose line and `DSP-IDN-03` (DRIFT-077); Component book under `orchestration/laws/dispatcher/`; scheduled placement, the human-hold loop and the daily brief (S234, DL-230/DL-231); `orchestration.dispatcher.Dispatcher` named out of scope by DL-221; closes DRIFT-068 and DRIFT-069 |
 | surfaces | ✅ LOCKED v1.9 (S287, S274, S270, S267, S263, S262, S251, S236, S229, S228) | 32 / 39 | S287 (DL-311) adds and proves `SRF-OUT-09` (the selected run's book panel: the brief's book lines and a row per held name, the likeliest to reach its stop first leading) and aligns the test-plan's status line; before that S274 (DL-300) reconciles `PARAM` only: `master_window_start_utc` is 22:00, the master's live wake (DL-294 amendment 1); no clause changes; before that S270 (DL-295) reconciles `PARAM` only: `window_end_utc` is 23:30 and the new `window_days_utc` is 1-5, the operator's wake window (DL-294); no clause changes; before that S267 (DL-288) adds and proves `SRF-DEP-04`: complete-tag evidence from every attempt of a successful image-build run, latest first and earlier attempts newest first, with main-history and unreadable-evidence guards; DRIFT-111 corrected; before that S263 (DL-284) amends and re-proves `SRF-DEP-03` for model-family disconnection and its start-up reason; before that S262 (DL-282) adds and proves `SRF-DEP-03`: dashboard chat binds only through its selected provider and disconnects for absent keys, unknown providers and either vendor configuration error; DRIFT-105 corrected; before that S251 narrows `SRF-OUT-03` (quick asks write no audit fact; DRIFT-078); Component book under `surfaces/laws/`; dashboard, CLI, MCP, chat and operator-intent write boundaries; S236 adds and proves `SRF-OUT-08` (the unattended scorecard) and the `scorecard` tool, and files DRIFT-078; selected-run scoping cites corrected DRIFT-022 |

 See [ledger.md](ledger.md) for the canonical version of this table.
diff --git a/docs/laws/ledger.md b/docs/laws/ledger.md
index 2d1fc491..10dbb675 100644
--- a/docs/laws/ledger.md
+++ b/docs/laws/ledger.md
@@ -49,7 +49,7 @@ and torn down to zero. Historical Neo4j rows remain valid evidence for the pre-S
 | operator | ✅ v1.10 (LOCKED) | 20 / 51 | 🟨 partial — **20 of 51 clauses proven** after S269 (DL-292) rewords and re-proves `OPR-FAIL-02`: only text, a number or a boolean is a value; `null`, lists and objects are omitted from required and optional parameters, so missing required values are refused with the existing sentence and audit, while scalar text and blank-text behavior are unchanged; DRIFT-112 corrected; no clause added; before that S268 (DL-290) rewords and re-proves `OPR-FAIL-02`: an intent of no known family, or lacking a parameter its family requires under any accepted name, is refused before its audit, which reads `refused`, and no `Intent` is written; the prompt states each family's parameter names; DRIFT-109 corrected; no clause added; before that S265 (DL-286) rewords and re-proves `OPR-FAIL-01`: failed requests are audited on both capabilities, one operator fault and one plain reason, no grammar or error text in graph; malformed JSON is a fault-free refusal; DRIFT-107/108 corrected; no clause added; before that S264 (DL-285) re-proves `OPR-STA-03` for vendor stop reasons and billed counts on both reply paths and adds/proves `OPR-FAIL-04` for audited, fault-free cut-offs with one sentence and explicit grammar preserved; DRIFT-106 corrected; before that S263 (DL-284) amends and re-proves `OPR-DEP-01` for provider effort resolution and pre-call model-family refusal; PARAM effort and CAP reconciled; before that S262 (DL-282) amends and re-proves `OPR-DEP-01` for the selected vendor, model resolution and no fallback; PARAM reconciled; before that S256 (DL-272) rewrites and proves `OPR-IDM-02`: duplicate commands share audit/intent while every model call has its own row; DRIFT-104 corrected; S222 proves `OPR-SEC-01` key containment and `OPR-DEP-01` Anthropic-only dependency; S205 rewrites and proves `OPR-TYP-01`; 31 have a gray row |
 | supervisor | ✅ v1.3 (LOCKED) | 23 / 48 | 🟨 partial — **23 of 48 clauses proven** after S251 (DL-260) declares the divergence-family exception in `SUP-IDN-02` (DRIFT-094) and proves `SUP-OBS-02` on its real sources (live `Fault` incidents, unresolved critical Flags; DRIFT-076); v1.2 (DL-225) was never reflected here and is now; after S205 rewrites and proves `SUP-TYP-01`; S179 proves append-only `FaultResolution` retirement (`SUP-OBS-03`); 26 have a gray row |
 | master | ✅ v1.12 (LOCKED) | 33 / 58 | S277 (DL-289 amendment 4) re-proves every-candidate probing, later proven fallback/key handover, refusal and unanswered pass-over, and recorded llm_fallbacks; no clause added. S276 (DL-289 amendment 1) adds and proves MST-OUT-05, MST-NEV-08 and MST-FAIL-08; amended MST-OUT-04, MST-NEV-07 and MST-OBS-04 re-proven for ordered candidate choice, key containment and recorded passed-over outcomes. 🟨 partial — **33 of 58 clauses proven** after S272 (DL-297) adds and proves MST-TRG-03, MST-ORD-04 and MST-OBS-05 and proves amended MST-OUT-03; DRIFT-113 corrected, recovery at boot not built; before that S262 (DL-282) amends and re-proves `MST-OUT-04` for selected-vendor readiness and adds and proves `MST-NEV-07` for validated probe/key selection; DRIFT-105 corrected; before that S251 (DL-260) adds and proves `MST-FAIL-07`: master refuses to start in a remediation mode it cannot honour; attempting remediation is stated outside the constitution until DL-36 Pieces C/D (DRIFT-059); after S244 amends and proves `MST-TRG-01` (`POST /ehlo`, the agent's bounded resend with one boot id) and `MST-ORD-02` (master may be asleep or busy), re-proves `MST-STA-02`/`MST-IDM-01` on their amended text, and adds and proves `MST-IDM-03` (a repeated boot id replays), `MST-ORD-03` (concurrent EHLO service) and `MST-FAIL-06` (a spent budget exits loud); S232 adds and proves `MST-DEP-05` (substrate-only imports) and corrects `MST-NEV-01`/`MST-SEC-03`/`MST-DEP-03` to name the pack data actually consulted; S217 adds and proves `MST-OUT-04` whole-fleet readiness and `MST-FAIL-05` classification; S205 rewrites and proves `MST-TYP-01`; S188 adds and proves credential-test handover guards; S204 gives every clause a row and promotes missing rows to a hard gate · RSA signing + Key Vault + integration clauses deferred (S73/S74) |
-| dispatcher | ✅ v1.9 (LOCKED) | 49 / 52 | S296 (DL-332) adds and proves DSP-TRG-05 (a held fire stays on the operator's bot until 30 s before the next tick and acts on a press at once) and DSP-PERF-02 (a press acknowledged within seconds), and amends DSP-STA-02, DSP-OBS-04 and CAP (`wait_answer`). S287 (DL-311) adds and proves DSP-OUT-10 (the brief's book lines: the held names past their declared target and the forecast's odds, from the active Positions and the session's held claims read by key), amends DSP-DEP-01 and CAP for the Position and BarrierForecast reads, and moves DSP-OUT-09 back under Outputs. S285 (DL-309) adds and proves DSP-NEV-04 (a placed run is never held again) and DSP-OBS-04 (each fire's line says what it did), amends DSP-TRG-01 and DSP-PERF-01 (the last placing fire is the 23:10 tick) and DSP-IDM-02, and proves DSP-TYP-01 with the fourth action, `already-placed`. S278 (DL-301 amendment 7) amends and re-proves DSP-IN-05 for named platform failures, unknown warnings except the five measured deploy/wake by-products, and the platform's own safe why; A31-A37 also re-prove DSP-IDM-04 and DSP-OUT-07. No clause added; count unchanged. S277 (DL-289 amendment 4) re-proves DSP-OUT-09 with activation parts before the runs switch lines; no clause added. S276 (DL-289 amendment 1) adds and proves DSP-OUT-09 for the brief LLM line; DSP-DEP-01 and CAP include recent AgentInstance reads, dependency envelope still gray. S275 (DL-301 amendments 1 and 2) adds and proves the ten sensor clauses; A1–A30 pass and all 35 specified breaks turn a builder test red, then restore. 🟨 partial — **49 of 52 clauses proven**; S251 names the daily brief in the purpose line and `DSP-IDN-03`'s scope (DRIFT-077), count unchanged; after S234 adds and proves the daily brief (`DSP-IDN-04`, `DSP-TRG-03`, `DSP-OUT-06`, `DSP-IDM-03`, `DSP-SEC-02`, `DSP-FAIL-03`) and proves `DSP-SEC-01` across every port operation; `DSP-DEP-01` amended and still gray (partial: `CAP` conformance). S229 covered scheduled run placement, readiness holds, degraded placement, human answers and notices; names `orchestration.dispatcher.Dispatcher` out of scope by DL-221; closes DRIFT-068 and DRIFT-069. |
+| dispatcher | ✅ v1.10 (LOCKED) | 49 / 52 | S297 (DL-333) amends and re-proves DSP-FAIL-01 (a refused send's fault names Telegram's own reason as one word, and no later step replaces the first failure's word) and DSP-OUT-05 (the held-run notice promises no answer cadence); no clause added; count unchanged. S296 (DL-332) adds and proves DSP-TRG-05 (a held fire stays on the operator's bot until 30 s before the next tick and acts on a press at once) and DSP-PERF-02 (a press acknowledged within seconds), and amends DSP-STA-02, DSP-OBS-04 and CAP (`wait_answer`). S287 (DL-311) adds and proves DSP-OUT-10 (the brief's book lines: the held names past their declared target and the forecast's odds, from the active Positions and the session's held claims read by key), amends DSP-DEP-01 and CAP for the Position and BarrierForecast reads, and moves DSP-OUT-09 back under Outputs. S285 (DL-309) adds and proves DSP-NEV-04 (a placed run is never held again) and DSP-OBS-04 (each fire's line says what it did), amends DSP-TRG-01 and DSP-PERF-01 (the last placing fire is the 23:10 tick) and DSP-IDM-02, and proves DSP-TYP-01 with the fourth action, `already-placed`. S278 (DL-301 amendment 7) amends and re-proves DSP-IN-05 for named platform failures, unknown warnings except the five measured deploy/wake by-products, and the platform's own safe why; A31-A37 also re-prove DSP-IDM-04 and DSP-OUT-07. No clause added; count unchanged. S277 (DL-289 amendment 4) re-proves DSP-OUT-09 with activation parts before the runs switch lines; no clause added. S276 (DL-289 amendment 1) adds and proves DSP-OUT-09 for the brief LLM line; DSP-DEP-01 and CAP include recent AgentInstance reads, dependency envelope still gray. S275 (DL-301 amendments 1 and 2) adds and proves the ten sensor clauses; A1–A30 pass and all 35 specified breaks turn a builder test red, then restore. 🟨 partial — **49 of 52 clauses proven**; S251 names the daily brief in the purpose line and `DSP-IDN-03`'s scope (DRIFT-077), count unchanged; after S234 adds and proves the daily brief (`DSP-IDN-04`, `DSP-TRG-03`, `DSP-OUT-06`, `DSP-IDM-03`, `DSP-SEC-02`, `DSP-FAIL-03`) and proves `DSP-SEC-01` across every port operation; `DSP-DEP-01` amended and still gray (partial: `CAP` conformance). S229 covered scheduled run placement, readiness holds, degraded placement, human answers and notices; names `orchestration.dispatcher.Dispatcher` out of scope by DL-221; closes DRIFT-068 and DRIFT-069. |
 | surfaces | ✅ v1.9 (LOCKED) | 32 / 39 | 🟨 partial — **32 of 39 clauses proven**; S287 (DL-311) adds and proves `SRF-OUT-09` (the selected run's book panel: the brief's book lines and a row per held name, the likeliest to reach its stop first leading) and aligns the test-plan's status line; before that S274 (DL-300) reconciles `PARAM` only: `master_window_start_utc` is 22:00, the master's live wake (DL-294 amendment 1); no clause changes; before that S270 (DL-295) reconciles `PARAM` only: `window_end_utc` is 23:30 and the new `window_days_utc` is 1-5, the operator's wake window (DL-294); no clause changes; before that S267 (DL-288) adds and proves `SRF-DEP-04`: complete-tag evidence from every attempt of a successful image-build run, latest first and earlier attempts newest first, with main-history and unreadable-evidence guards; DRIFT-111 corrected; before that S263 (DL-284) amends and re-proves `SRF-DEP-03` for model-family disconnection and its start-up reason; before that S262 (DL-282) adds and proves `SRF-DEP-03`: dashboard chat binds only through its selected provider and disconnects for absent keys, unknown providers and either vendor configuration error; DRIFT-105 corrected; before that S251 narrows `SRF-OUT-03` to model-composed answers and names the quick asks as graph reads that write no audit fact (DRIFT-078), count unchanged; after S236 adds and proves `SRF-OUT-08` (the unattended vital and the `scorecard` answer: G1, G3 and two clocks from the acceptance gate's verdict and the records human actions leave) and lists `scorecard` in `SRF-TRG-02`; DRIFT-078 is filed for `SRF-OUT-03`'s silence on the quick asks. S228 added and proved `SRF-OUT-07` (28 of 35); S229 authored the book (27 of 34). Covers dashboard, CLI, MCP, chat and operator-intent write boundaries; selected-run scoping cites DRIFT-022 as already corrected. |

 *2026-09-23 — [DL-203](../design-log.md) (work-queue item 33) amended nine of these laws in
diff --git a/orchestration/laws/dispatcher/laws.md b/orchestration/laws/dispatcher/laws.md
index f621aac1..65d1edd4 100644
--- a/orchestration/laws/dispatcher/laws.md
+++ b/orchestration/laws/dispatcher/laws.md
@@ -1,6 +1,6 @@
 # `Dispatcher` — Laws

-**Prefix:** `DSP` · **status:** LOCKED v1.9 · **Owner:** Yury Gurevich
+**Prefix:** `DSP` · **status:** LOCKED v1.10 · **Owner:** Yury Gurevich

 > Decide whether the scheduled daily graph-pull run is placed, skipped, held, or placed in degraded posture,
 > brief the operator once on each run it placed, and tell the operator when a container of the
@@ -100,7 +100,9 @@ green only when a functional test cites its ID (conventions §3). Tests + status
 - **DSP-OUT-04** — A degraded placement writes `run_posture="degraded"` and `degraded_by` on the
   `RunRequest`, releases any active hold, and leaves normal placements byte-compatible.
 - **DSP-OUT-05** — A newly held run sends one operator notice with exactly the two legal answer
-  buttons. A degraded placement sends one informational notice and no answer buttons.
+  buttons. Its text names the failed checks, the act-by time, and that an answer after it is
+  recorded but starts no run; it promises no answer cadence (DL-333). A degraded placement sends
+  one informational notice and no answer buttons.
 - **DSP-OUT-06** — A brief is plain text, with the fire's time in the operator's zone (UTC only
   without zone data). It carries the pack's acceptance verdict (`accept_run`) and a `degraded` mark
   for a degraded run; the equity the run's `Snapshot` stored and its change since the previous
@@ -197,7 +199,13 @@ green only when a functional test cites its ID (conventions §3). Tests + status
 ## Failure, recovery & rollback (`FAIL`)

 - **DSP-FAIL-01** — Telegram-port exceptions or reported protocol errors become durable faults and
-  caller-selected fallbacks.
+  caller-selected fallbacks. A fault names the call's first failure, and no later step's word
+  replaces it: a refusal Telegram explains (an HTTP error whose body is its JSON answer with `ok`
+  false) is one word, `telegram_`, the error code and the description lowercased with every other
+  run of characters made `_`, cut to 80 characters (`telegram_403_forbidden_bot_was_blocked_by_the_user`);
+  a transport exception is its type; any other answer is `telegram_response_invalid`; and
+  `telegram_message_id_missing` is only a send Telegram accepted without a message id (DL-333). The
+  word carries no request text, token or URL.
 - **DSP-FAIL-02** — An empty configured universe fails loudly rather than placing an empty
   `RunRequest`.
 - **DSP-FAIL-03** — Composing or sending a brief can fail only into a fault: an exception, a send the
@@ -367,3 +375,9 @@ green only when a functional test cites its ID (conventions §3). Tests + status
   about 15 seconds after the press, so a fire that polled once lost most presses (DL-331). New
   `DSP-TRG-05` and `DSP-PERF-02`; `DSP-STA-02`, `DSP-OBS-04` and `CAP` (`wait_answer`) amended.
   47 / 50 → 49 / 52.
+- v1.10 — S297 (DL-333, work-queue 145): a refused send's fault names Telegram's own reason.
+  Measured 2026-12-02 on a test bot: Telegram refuses with an HTTP error whose body names the
+  reason (`Bad Request: chat not found`, `Unauthorized`, `query is too old ...`); the two notices
+  overwrote the transport's word with `telegram_message_id_missing`, and every other call kept only
+  `HTTPError`. The held-run notice no longer says the answer is checked every 10 minutes, untrue
+  since v1.9. `DSP-FAIL-01` and `DSP-OUT-05` amended; no clause added, 49 / 52 unchanged.
diff --git a/orchestration/laws/dispatcher/test-plan.md b/orchestration/laws/dispatcher/test-plan.md
index 238b898d..5004c722 100644
--- a/orchestration/laws/dispatcher/test-plan.md
+++ b/orchestration/laws/dispatcher/test-plan.md
@@ -1,6 +1,6 @@
 # `Dispatcher` — Law Test-Plan

-**Prefix:** `DSP` · **status:** LOCKED v1.9 · **aligned with:** laws.md LOCKED v1.9
+**Prefix:** `DSP` · **status:** LOCKED v1.10 · **aligned with:** laws.md LOCKED v1.10

 | Clause | Description | Test | Status |
 | --- | --- | --- | --- |
@@ -19,7 +19,7 @@
 | DSP-OUT-02 | Skips return a stated reason and write no `RunRequest` or `RunHold`. | `orchestration/tests/test_scheduled_dispatch.py::test_weekend_and_holiday_skip_with_stated_reason`; `orchestration/tests/test_scheduled_dispatch_notices.py::test_c7_skip_today_writes_no_run_and_formats_operator_skip` | 🟩 |
 | DSP-OUT-03 | Readiness hold writes one active `RunHold` with run id, as-of date, readiness state, preflight key, and failures; repeated failing fires reuse it. | `orchestration/tests/test_scheduled_dispatch_readiness.py::test_failing_fleet_holds_run_and_records_both_failures`; `orchestration/tests/test_scheduled_dispatch_readiness.py::test_failing_refire_merges_one_hold` | 🟩 |
 | DSP-OUT-04 | Degraded placement writes posture evidence, releases any active hold, and leaves normal placements byte-compatible. | `orchestration/tests/test_scheduled_dispatch_degraded_readiness.py::test_llm_only_failing_check_places_degraded_run_and_releases_hold`; `orchestration/tests/test_scheduled_dispatch_degraded_readiness.py::test_passing_check_places_normal_run_without_posture_property` | 🟩 |
-| DSP-OUT-05 | Held-run notice is sent once with exactly two legal answer buttons; degraded notice is once and informational. | `orchestration/tests/test_scheduled_dispatch_notices.py::test_c2_new_hold_sends_one_notice_and_marks_the_hold`; `orchestration/tests/test_scheduled_dispatch_notices.py::test_c3_notice_has_act_by_and_exactly_two_callback_buttons`; `orchestration/tests/test_scheduled_dispatch_notices.py::test_c4_second_fire_on_one_hold_sends_no_second_notice`; `orchestration/tests/test_scheduled_dispatch_degraded_notices.py::test_degraded_run_sends_one_informational_notice_and_no_hold`; `orchestration/tests/test_scheduled_dispatch_degraded_notices.py::test_degraded_notice_has_no_callback_buttons` | 🟩 |
+| DSP-OUT-05 | Held-run notice is sent once with exactly two legal answer buttons, names the act-by time and what a late answer does, and promises no cadence; degraded notice is once and informational. | `orchestration/tests/test_scheduled_dispatch_notices.py::test_c2_new_hold_sends_one_notice_and_marks_the_hold`; `orchestration/tests/test_scheduled_dispatch_notices.py::test_c3_notice_has_act_by_and_exactly_two_callback_buttons`; `orchestration/tests/test_scheduled_dispatch_notices.py::test_c4_second_fire_on_one_hold_sends_no_second_notice`; `orchestration/tests/test_scheduled_dispatch_degraded_notices.py::test_degraded_run_sends_one_informational_notice_and_no_hold`; `orchestration/tests/test_scheduled_dispatch_degraded_notices.py::test_degraded_notice_has_no_callback_buttons`; `orchestration/tests/test_telegram_refusal_faults.py::test_the_hold_notice_names_the_act_by_time_and_promises_no_cadence` | 🟩 |
 | DSP-OUT-06 | A brief is plain text with the fire's time in the operator's zone (UTC only without zone data): `accept_run`'s verdict and a `degraded` mark; the `Snapshot`'s stored equity and its change since the previous scheduled run with a `Snapshot` (by `PMRun.created_at`), or that there is no figure; the `headline_summary` benchmark clause; the run's orders; fills known (`broker_status_refreshed_at`) since that run, a resting stop's fill as stopped out; the health-derived open incidents and critical flags. Every figure read as stored, never recomputed. A RED brief says the run did not finish, names the last stage finished, and carries its orders and needs-you. | `orchestration/tests/test_daily_brief_dispatch.py::test_a1_a_finished_run_gets_its_brief`; `orchestration/tests/test_daily_brief_facts.py::test_a8_only_fills_that_became_known_since_the_previous_brief`; `orchestration/tests/test_daily_brief_facts.py::test_orders_are_this_runs_fills_including_a_resumed_runs`; `orchestration/tests/test_daily_brief_facts.py::test_the_reference_is_the_previous_scheduled_run_by_pm_time`; `orchestration/tests/test_daily_brief_facts.py::test_no_reference_figure_reads_no_earlier_figure`; `orchestration/tests/test_daily_brief_facts_edges.py::test_a12_needs_you_is_what_health_counts_and_degraded_says_so`; `orchestration/tests/test_daily_brief_facts_edges.py::test_this_runs_missing_figure_prints_no_amount`; `orchestration/tests/test_daily_brief_facts_edges.py::test_the_scoreboard_is_the_reporters_clause_as_stored`; `orchestration/tests/test_daily_brief_facts_edges.py::test_a_red_brief_names_the_stage_and_what_the_run_ordered`; `orchestration/tests/test_daily_brief_text.py::test_the_measured_run_reads_exactly_as_specified`; `orchestration/tests/test_daily_brief_text.py::test_a9_money_is_integer_cents_with_separators_and_a_signed_change`; `orchestration/tests/test_daily_brief_text.py::test_a9_orders_and_fills_read_as_the_broker_holds_them`; `orchestration/tests/test_daily_brief_text.py::test_the_header_colour_is_the_verdicts`; `orchestration/tests/test_daily_brief_text.py::test_needs_you_counts_read_as_words`; `orchestration/tests/test_daily_brief_text.py::test_the_time_is_the_operators_and_utc_without_zone_data`; `tests/test_brief_preview.py::test_a13_the_preview_prints_the_brief_and_sends_and_writes_nothing` | 🟩 |
 | DSP-NEV-01 | The scheduled dispatcher never writes master-owned `FleetPreflight` evidence. | `orchestration/tests/test_scheduled_dispatch_readiness.py::test_readiness_reader_never_writes_master_owned_preflight` | 🟩 |
 | DSP-NEV-02 | The scheduled dispatcher never talks to the broker, never chooses beyond universe membership, and never decides buy/sell/size/veto. | _tbd_ | ⬜ |
@@ -30,9 +30,9 @@
 | DSP-IDM-03 | At most one brief per run id: a fire sends only while the `RunRequest` carries no `brief_sent_at`; a successful send writes `brief_sent_at`, `brief_message_id` and `brief_verdict` (`NOT_FINISHED` for RED) on it; a failed send writes nothing, so a later fire retries. | `orchestration/tests/test_daily_brief_dispatch.py::test_a1_a_finished_run_gets_its_brief`; `orchestration/tests/test_daily_brief_dispatch.py::test_a2_a_second_fire_sends_nothing`; `orchestration/tests/test_daily_brief_dispatch.py::test_a3_nothing_before_the_snapshot_then_red_on_the_last_fire`; `orchestration/tests/test_daily_brief_dispatch.py::test_a6_a_failed_send_changes_nothing_else_and_the_next_fire_retries`; `tests/test_brief_preview.py::test_a13_the_preview_prints_the_brief_and_sends_and_writes_nothing` | 🟩 |
 | DSP-ORD-01 | Latest valid `FleetPreflight` wins over older, malformed, or non-string facts. | `orchestration/tests/test_scheduled_dispatch_readiness.py::test_latest_preflight_wins_over_an_older_failure`; `orchestration/tests/test_scheduled_dispatch_readiness.py::test_invalid_or_out_of_order_preflight_facts_do_not_displace_latest` | 🟩 |
 | DSP-ORD-02 | First effective answer wins; later answers remain visible and replayed updates do not duplicate evidence. | `orchestration/tests/test_scheduled_dispatch_polling.py::test_c8_same_telegram_update_is_written_once`; `orchestration/tests/test_scheduled_dispatch_polling.py::test_c9_first_answer_wins_when_later_answer_disagrees` | 🟩 |
-| DSP-FAIL-01 | Telegram-port exceptions or protocol errors become faults and fallbacks. | `orchestration/tests/test_scheduled_dispatch_polling.py::test_c12_telegram_outage_records_a_fault_without_stopping_dispatch`; `orchestration/tests/test_scheduled_dispatch_human_edges.py::test_fault_safe_records_port_reported_error`; `orchestration/tests/test_telegram_brief.py::test_send_brief_failures_are_values_that_keep_the_transport_error` | 🟩 |
+| DSP-FAIL-01 | Telegram-port exceptions or protocol errors become faults and fallbacks; the fault names the first failure: Telegram's refusal as one word of at most 80 characters, else the transport's type, else `telegram_response_invalid`; a missing message id only for an accepted send. | `orchestration/tests/test_scheduled_dispatch_polling.py::test_c12_telegram_outage_records_a_fault_without_stopping_dispatch`; `orchestration/tests/test_scheduled_dispatch_human_edges.py::test_fault_safe_records_port_reported_error`; `orchestration/tests/test_telegram_brief.py::test_send_brief_failures_are_values_that_keep_the_transport_error`; `orchestration/tests/test_telegram_refusals.py::test_every_send_keeps_telegrams_reason_for_a_refusal`; `orchestration/tests/test_telegram_refusals.py::test_every_send_keeps_the_transport_error_and_names_a_missing_id`; `orchestration/tests/test_telegram_refusals.py::test_the_refusal_word_is_one_bounded_identifier`; `orchestration/tests/test_telegram_refusals.py::test_the_http_sender_hands_back_telegrams_refusal_and_raises_anything_else`; `orchestration/tests/test_telegram_refusal_faults.py::test_a_refused_hold_notice_is_a_fault_that_names_the_refusal` | 🟩 |
 | DSP-FAIL-02 | Empty configured universe fails loudly rather than placing an empty `RunRequest`. | `orchestration/tests/test_scheduled_dispatch.py::test_empty_configured_universe_is_an_error`; `orchestration/tests/test_scheduled_dispatch_human_edges.py::test_place_override_rejects_empty_universe` | 🟩 |
-| DSP-FAIL-03 | Composing or sending a brief can fail only into a fault: an exception, a send the port reports failed, or a brief module the image lacks becomes one `Fault` and the fire goes on; a brief never changes the placement outcome and never crashes the fire. | `orchestration/tests/test_daily_brief_dispatch.py::test_a6_a_failed_send_changes_nothing_else_and_the_next_fire_retries`; `orchestration/tests/test_daily_brief_boundaries.py::test_a7_a_malformed_snapshot_is_a_fault_and_nothing_else`; `orchestration/tests/test_daily_brief_boundaries.py::test_a_missing_brief_module_is_a_fault_and_the_fire_places`; `orchestration/tests/test_daily_brief_boundaries.py::test_a_fault_the_graph_refuses_still_never_stops_the_fire`; `orchestration/tests/test_daily_brief_facts_edges.py::test_unreadable_facts_are_named_data_errors_not_guesses` | 🟩 |
+| DSP-FAIL-03 | Composing or sending a brief can fail only into a fault: an exception, a send the port reports failed, or a brief module the image lacks becomes one `Fault` and the fire goes on; a brief never changes the placement outcome and never crashes the fire. | `orchestration/tests/test_daily_brief_dispatch.py::test_a6_a_failed_send_changes_nothing_else_and_the_next_fire_retries`; `orchestration/tests/test_daily_brief_boundaries.py::test_a7_a_malformed_snapshot_is_a_fault_and_nothing_else`; `orchestration/tests/test_daily_brief_boundaries.py::test_a_missing_brief_module_is_a_fault_and_the_fire_places`; `orchestration/tests/test_daily_brief_boundaries.py::test_a_fault_the_graph_refuses_still_never_stops_the_fire`; `orchestration/tests/test_daily_brief_facts_edges.py::test_unreadable_facts_are_named_data_errors_not_guesses`; `orchestration/tests/test_telegram_refusal_faults.py::test_a_refused_brief_is_a_fault_that_names_the_refusal` | 🟩 |
 | DSP-TYP-01 | `ScheduledDispatchResult` action space is `placed`, `already-placed`, `skipped`, or `held`, with readiness details only when relevant. | `tests/test_dispatch_fire_lines.py::test_the_result_names_one_of_four_actions_and_readiness_only_when_held` | 🟩 |
 | DSP-SEC-01 | Telegram credentials remain inside the injected Telegram port and are never logged or returned by scheduled-dispatch logic. | `tests/test_dispatcher_credential.py::test_the_bot_credential_never_leaves_the_port_on_any_path`; `orchestration/tests/test_container_vocabulary.py::test_a28_send_alarm_posts_only_chat_and_plain_text` | 🟩 |
 | DSP-SEC-02 | P&L amounts leave the dispatcher only in the daily brief, only to the configured operator chat, and only through the injected Telegram port (DL-230); the job's printed output and every fault carry no amount, a brief's fault naming its step and an error type, never a value. | `tests/test_dispatch_brief_script.py::test_a10_no_amount_leaves_through_the_job_log_or_a_fault`; `orchestration/tests/test_daily_brief_dispatch.py::test_a6_a_failed_send_changes_nothing_else_and_the_next_fire_retries`; `orchestration/tests/test_daily_brief_boundaries.py::test_a7_a_malformed_snapshot_is_a_fault_and_nothing_else`; `orchestration/tests/test_telegram_brief.py::test_send_brief_posts_plain_text_to_the_configured_chat_only`; `orchestration/tests/test_telegram_brief.py::test_a_refused_brief_leaves_the_ports_error_word_and_never_its_text`; `tests/test_dispatcher_credential.py::test_the_bot_credential_never_leaves_the_port_on_any_path` | 🟩 |
diff --git a/orchestration/telegram_client.py b/orchestration/telegram_client.py
index 800dc2c5..c4bd4f5e 100644
--- a/orchestration/telegram_client.py
+++ b/orchestration/telegram_client.py
@@ -10,7 +10,7 @@ from __future__ import annotations
 from collections.abc import Callable, Mapping
 from functools import partial

-from orchestration.telegram_http import send_request
+from orchestration.telegram_http import error_word, send_request
 from orchestration.telegram_updates import (
     TelegramAnswer,
     WaitedUpdates,
@@ -46,8 +46,8 @@ class TelegramClient:
         failures_text = "; ".join(failures) or "no failure detail recorded"
         text = (
             f"Run {run_id} is held. Checks: {failures_text}. "
-            f"Choose Run now by {act_by}. Your answer is checked every 10 minutes. "
-            f"After {act_by}, it is recorded but cannot start a run today."
+            f"Choose Run now by {act_by}. "
+            f"An answer after {act_by} is recorded but cannot start a run today."
         )
         reply_markup = {
             "inline_keyboard": [
@@ -57,16 +57,7 @@ class TelegramClient:
                 ]
             ]
         }
-        response = self._request(
-            "sendMessage",
-            {"chat_id": self._chat_id, "text": text, "reply_markup": reply_markup},
-        )
-        result = response.get("result") if response else None
-        message_id = result.get("message_id") if isinstance(result, Mapping) else None
-        if not isinstance(message_id, int):
-            self.last_error = "telegram_message_id_missing"
-            return None
-        return message_id
+        return self._send({"text": text, "reply_markup": reply_markup})

     def send_degraded_notice(
         self, *, run_id: str, failures: tuple[str, ...]
@@ -77,32 +68,22 @@ class TelegramClient:
             f"Run {run_id} is degraded. Checks: {failures_text}. "
             "No new buys tonight; sync, stops and the monitor run."
         )
-        response = self._request(
-            "sendMessage", {"chat_id": self._chat_id, "text": text}
-        )
-        result = response.get("result") if response else None
-        message_id = result.get("message_id") if isinstance(result, Mapping) else None
-        if not isinstance(message_id, int):
-            self.last_error = "telegram_message_id_missing"
-            return None
-        return message_id
+        return self._send({"text": text})

     def send_brief(self, *, text: str) -> int | None:
         """Send the daily brief as plain text to the configured chat, no buttons."""
-        return self._send_text(text)
+        return self._send({"text": text})

     def send_alarm(self, *, text: str) -> int | None:
         """Send a container alarm as plain text to the configured chat, no buttons."""
-        return self._send_text(text)
+        return self._send({"text": text})

-    def _send_text(self, text: str) -> int | None:
-        response = self._request(
-            "sendMessage", {"chat_id": self._chat_id, "text": text}
-        )
+    def _send(self, message: dict[str, object]) -> int | None:
+        response = self._request("sendMessage", {"chat_id": self._chat_id, **message})
         result = response.get("result") if response else None
         message_id = result.get("message_id") if isinstance(result, Mapping) else None
         if not isinstance(message_id, int):
-            # Keep a transport error word when there is one; it says more.
+            # Keep the transport's or Telegram's word when there is one (DSP-FAIL-01).
             self.last_error = self.last_error or "telegram_message_id_missing"
             return None
         return message_id
@@ -150,6 +131,6 @@ class TelegramClient:
             self.last_error = type(exc).__name__
             return None
         if not isinstance(response, Mapping) or response.get("ok") is not True:
-            self.last_error = "telegram_response_invalid"
+            self.last_error = error_word(response)
             return None
         return response
diff --git a/orchestration/telegram_http.py b/orchestration/telegram_http.py
index 0cf10625..42ed8bd0 100644
--- a/orchestration/telegram_http.py
+++ b/orchestration/telegram_http.py
@@ -1,25 +1,58 @@
 """Default HTTPS sender for the dispatcher Telegram port.

 Agent: orchestration
-Role: issue one bounded Telegram JSON request.
+Role: issue one bounded Telegram JSON request; hand back and name Telegram's refusal.
 External I/O: Telegram HTTPS.
 """

 from __future__ import annotations

 import json
+import re
+from collections.abc import Mapping
+from http.client import HTTPException
+from urllib.error import HTTPError
 from urllib.request import Request, urlopen

+WORD_LIMIT = 80  # a refusal word stays one short identifier in a Fault (DSP-FAIL-01)
+

 def send_request(
     api_token: str, method: str, payload: dict[str, object], timeout: float
 ) -> object:
-    """Post one JSON payload to the selected Telegram bot method."""
+    """Post one JSON payload; a refusal Telegram explains comes back as its body."""
     request = Request(
         f"https://api.telegram.org/bot{api_token}/{method}",
         data=json.dumps(payload).encode("utf-8"),
         headers={"Content-Type": "application/json"},
         method="POST",
     )
-    with urlopen(request, timeout=timeout) as response:  # noqa: S310
-        return json.loads(response.read().decode("utf-8"))
+    try:
+        with urlopen(request, timeout=timeout) as response:  # noqa: S310
+            return json.loads(response.read().decode("utf-8"))
+    except HTTPError as error:
+        with error:
+            refusal = _refusal(error)
+        if refusal is None:
+            raise
+        return refusal
+
+
+def error_word(response: object) -> str:
+    """Name a failed answer as one word: `telegram_<code>_<description>` (DL-333)."""
+    if not isinstance(response, Mapping):
+        return "telegram_response_invalid"
+    code = response.get("error_code")
+    if not isinstance(code, int):
+        return "telegram_response_invalid"
+    description = str(response.get("description") or "").lower()
+    reason = re.sub(r"[^a-z0-9]+", "_", description).strip("_")
+    return f"telegram_{code}_{reason}"[:WORD_LIMIT].rstrip("_")
+
+
+def _refusal(error: HTTPError) -> dict[str, object] | None:
+    try:
+        body = json.loads(error.read())
+    except (OSError, ValueError, HTTPException):
+        return None
+    return body if isinstance(body, dict) and body.get("ok") is False else None
diff --git a/pyproject.toml b/pyproject.toml
index eef8f205..d28581cb 100644
--- a/pyproject.toml
+++ b/pyproject.toml
@@ -1,6 +1,6 @@
 [project]
 name = "trading-agents"
-version = "0.133.01"
+version = "0.133.02"
 description = "An operator-controlled, single-user, agent-based trading system. Domain logic lives only in agents; the kernel is plumbing; contracts are the shared boundary."
 requires-python = ">=3.13"
 dependencies = [
diff --git a/uv.lock b/uv.lock
index b76e3f9e..dfd259e3 100644
--- a/uv.lock
+++ b/uv.lock
@@ -3669,7 +3669,7 @@ wheels = [

 [[package]]
 name = "trading-agents"
-version = "0.133.1"
+version = "0.133.2"
 source = { virtual = "." }
 dependencies = [
     { name = "cryptography" },
```

---

## Appendix C — the 12 breaks, as exact replacements

Each break replaces the first text with the second in the file named, once; the named test must then
fail. Restore with `git checkout -- <file>` before the next. The planner's script
(`s297_breaks.py`, kit) applies exactly these.

**R** = `orchestration/tests/test_telegram_refusals.py`, **F** = `orchestration/tests/test_telegram_refusal_faults.py`.

| # | File | Replace | With | Must fail |
| --- | --- | --- | --- | --- |
| B1 | `orchestration/telegram_http.py` | `WORD_LIMIT = 80` | `WORD_LIMIT = 200` | R3 |
| B2 | the same | `    except HTTPError as error:` | `    except LookupError as error:` (the refusal is never caught) | F1 |
| B3 | the same | in `_refusal`, `return body if isinstance(body, dict) and body.get("ok") is False else None` | `return body if isinstance(body, dict) else None` | R4 |
| B4 | the same | `    except (OSError, ValueError, HTTPException):` | `    except OSError:` | R4 |
| B5 | the same | `    description = str(response.get("description") or "").lower()` | the same without `.lower()` | R1 |
| B6 | the same | `    return f"telegram_{code}_{reason}"[:WORD_LIMIT].rstrip("_")` | the same without `.rstrip("_")` | R3 |
| B7 | the same | `    if not isinstance(code, int):` | `    if code is None:` | R3 |
| B8 | `orchestration/telegram_client.py` | in `_send`, `self.last_error = self.last_error or "telegram_message_id_missing"` | `self.last_error = "telegram_message_id_missing"` | R2 |
| B9 | the same | in `_request`, `self.last_error = error_word(response)` | `self.last_error = "telegram_response_invalid"` | F2 |
| B10 | the same | `            f"Choose Run now by {act_by}. "` | `            f"Choose Run now by {act_by}. Your answer is checked every 10 minutes. "` | F3 |
| B11 | the same | `        return self._send({"text": text, "reply_markup": reply_markup})` | `        return self._send({"text": text})` | F3 |
| B12 | the same | `{"chat_id": self._chat_id, **message}` | `dict(message)` | F3 |

The byte-exact replacements are the planner's `s297_breaks.py` (kit `wq145-2026-12-02/`), which plants
each, runs the two test files, and prints every test that failed.
