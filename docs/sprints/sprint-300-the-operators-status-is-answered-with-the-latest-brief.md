<!-- Agent: planning | Role: sprint handover -->
# Sprint 300 — the operator's `/status` is answered with the latest brief

**Phase:** Etalon-first continuous improvement (DL-19)
**Branch:** `sprint-300-the-operators-status-is-answered-with-the-latest-brief`
**Status:** MERGED 2026-12-04 — `0.135.00`, fast-forwarded to `5dffb319`, tag `v0.135.00`, GATE PROVEN; built by Codex, 31 / 31 breaks red against its tests; the planner's tests 51 passed in place of the builder's; the planner's `make ci` exit 0, all 16 steps (5,551 passed, 100.00 %, audit clean); CodeQL 142 against 139, the three added note-level `py/ineffectual-statement` on the new `StatusPort` Protocol bodies, 0 errors; F1 PASS on the test bot; not deployed: the vocabulary deploy rides S301
**Version:** *next available MINOR at merge* (the planner's prototype: `0.135.00`)
**Effort:** M
**Decisions:** [DL-336](../design-log.md) (this sprint's eight decisions, made and measured) · [work-queue 120](../work-queue.md) (b), the first step of work-queue 83's E19.2

> **Why this bump kind.** A feat: the fleet gains a channel it did not have, a command typed on the
> phone and answered. Eight dispatcher clauses are added. MINOR.

---

## 🔴 MUST RULE — read the laws for every element you touch, BEFORE you write any code

**This is a gate, not advice. Do not open an editor until step 1 is done.**

| Location | What lives there | How to treat it |
| --- | --- | --- |
| `orchestration/laws/dispatcher/laws.md` | The dispatcher's **locked constitution** (`DSP`, v1.11) | **This sprint is its law cycle to v1.12**, written in full in Appendix B: `DSP-IDN-06`, `DSP-IN-06`, `DSP-TRG-06`, `DSP-OUT-11`, `DSP-NEV-05`, `DSP-IDM-05`, `DSP-FAIL-06`, `DSP-OBS-06` added; the purpose line, `DSP-IDN-03`'s scope, `DSP-SEC-02`, `DSP-DEP-01` and `CAP` amended. Apply it; do not write your own |
| `orchestration/laws/dispatcher/test-plan.md` | Which `DSP` clauses are proven, by which tests | Appendix B adds eight rows and amends three; the rows name **your** tests, so the names in the Test plan are binding |
| `docs/laws/ledger.md`, `docs/laws/INDEX.md` | The rollups | Appendix B moves the dispatcher to v1.12, `51 / 54` → `59 / 62` |
| `docs/laws/conventions.md` | Module headers, test docstrings, clause citations | Binds every new file and every test docstring |
| `docs/laws/drift-register.md` | Where a law found wrong or silent is recorded | The one law-adjacent file you may append to; this sprint expects no row |

Binding, unchanged: **`DSP-TRG-05`** (a held fire listens until 30 s before the next tick),
**`DSP-OUT-06`** to **`DSP-OUT-10`** (what the brief says), **`DSP-SEC-01`** (no credential in a fault or
a line), **`DSP-SEC-02`** (no amount outside the operator's chat; amended to name the status reply).

### The rule

1. **Before writing code**, read `orchestration/laws/dispatcher/laws.md` and its `test-plan.md`,
   [`docs/laws/conventions.md`](../laws/conventions.md) and
   [`docs/laws/drift-register.md`](../laws/drift-register.md), whole, and DL-336 in `docs/design-log.md`.
2. **Answer the law-cycle question** (answered below; confirm it) and **write the Law reading record**
   (at the bottom) before your first change.
3. **If a law contradicts this spec, STOP and report.**
4. **If a law is silent** where you needed a decision, record it and add a `drift-register.md` row.
5. Every test for behaviour a clause governs **cites the clause ID in its docstring** (conventions §3).

### The law-cycle question — answered

> **Does this sprint change any file in `contracts/`, or add a guarantee an agent did not previously
> make?**

No `contracts/` change. **Yes, new guarantees**: the dispatcher book gains a status reader that answers
the operator's `/status` once per ask, to the configured chat only, with the newest scheduled run's
brief (eight clauses); `DSP-SEC-02` now names the status reply as the second place an amount may go;
`CAP` declares `StatusRequest` and the bot operations `read_updates` and `send_status`. The clauses, the
amended lines, the test-plan rows and both rollups are written in full in Appendix B: `51 / 54` →
`59 / 62`.

### Element → law map

| Element you will touch | Law file(s) to read first | Why it binds |
| --- | --- | --- |
| `orchestration/status_asks.py` (new: which updates ask) | dispatcher `laws.md` + `test-plan.md`; conventions | `DSP-IN-06`, `DSP-NEV-05` |
| `orchestration/status_reply.py` (new: the reply) | the same | `DSP-OUT-11`, `DSP-OUT-06` to `DSP-OUT-10`, `DSP-SEC-02` |
| `orchestration/status_fire.py` (new: one fire) | the same | `DSP-TRG-06`, `DSP-OUT-11`, `DSP-IDM-05`, `DSP-FAIL-06`, `DSP-OBS-06`, `DSP-SEC-01` |
| `orchestration/telegram_client.py`, `telegram_port.py` | the same | `DSP-IN-06`, `DSP-OUT-11`, `CAP` |
| `scripts/answer_status.py` (new: the entrypoint) | the same | `DSP-IDN-06`, `DSP-FAIL-06`, `DSP-OBS-06` |
| `orchestration/Dockerfile`, `orchestration/packs/trading_graph_vocabulary.json`, `.github/workflows/build-images.yml`, `surfaces/dashboard/image_paths.py` | the same; DL-303 (the vocabulary deploy) | `CAP`; the guard refuses a label it does not declare; the image must carry what the script imports |
| `orchestration/tests/test_dispatcher_capability.py` (amended) | dispatcher book | `CAP` |

⚠️ **The status reader never touches a trading night.** It writes only `StatusRequest` and `Fault`, never
records a hold answer, never acts on a press, and makes no call to the bot while a dispatcher fire may be
listening (`DSP-NEV-05`, `DSP-TRG-06`). If a test shows otherwise, stop and report.

---

## Goal

A status fire reads the operator's bot once. Each new `/status` the operator typed in their own private
chat gets one plain-text reply, to the configured chat: a line naming the newest scheduled run and when
its brief went out, then that run's brief as it reads now. Each ask is recorded once as a
`StatusRequest`, never answered twice; anything else the operator typed gets one help line; everything
from anyone else is ignored. A fire that fails leaves one `status` `Fault` and an error line, and
confirms nothing it did not handle. What starts the fires (a Container Apps job) is S301.

## Why (context)

The fleet reads Telegram in one case only: a held run's two buttons, read by the dispatcher in the
nightly window (`DSP-TRG-05`). Between briefs the operator cannot ask what the fleet did. Work-queue 120
(b) asks for commands typed from the phone; the plan's E19.2 (work-queue 83, *safe two-way commands*)
starts with the one command that changes nothing. The operator, 2026-12-04: *"yes"*, to speccing it.

### Measured, 2026-12-04 — read these before designing

Kit OneDrive `trading-agents-data/wq120b-2026-12-04/` (outside the repository; the planner's).

| Claim | Value | How it was measured |
| --- | --- | --- |
| A typed message waits in the queue | `/status` typed on the test bot at 12:14:15 AEDT (01:14:15 UTC) was still queued, unread, at 5, 15 and 30 minutes, and at 60 minutes, when the probe stopped | *[measured 2026-12-04]* `probe_message_lifetime.py` read the queue without an offset (`probe_message_lifetime.txt`) |
| A press does not wait | gone in about 2.5 to 4 minutes | *[measured 2026-11-28]* DL-331 |
| Telegram can be slow | one `getMe` took 18 s; the probe's first run died on a 20 s read timeout. The client's timeout is 10 s: a slow read is a refused read, a `Fault`, and the next fire | *[measured 2026-12-04]* `probe_message_lifetime_run1_timeout.txt` |
| The reply already exists | `orchestration.daily_brief.preview_brief` composes a run's brief and sends and writes nothing; on the live graph for `sched-2026-12-03` it returns the full brief | *[measured 2026-12-04]* `preview_brief_sched-2026-12-03.txt` |
| The scorecard counts some labels as a human's hand | `CommandAudit`, `RunRequest`, `RunHoldAnswer`, `Escalation`, `DeployRecord`; a `/status` recorded as `CommandAudit` would stop the unattended clock for reading | *[measured, read]* `surfaces/queries/scorecard_actions.py`, `PLACED_LABELS` |
| Who reads the bot today | only a dispatcher fire whose run is held: at its start and until 30 s before the next tick, 22:00 to 23:59 UTC; an overlapping `getUpdates` ends the older one with 409; the listener confirms past any update that is not an answer | *[measured, read whole]* `scheduled_dispatch_human.py`, `hold_listener.py`; 409 measured in S296 |
| Nothing checks who pressed | `parse_answer` reads a callback's data and never its chat | *[measured, read]* `orchestration/telegram_updates.py` |
| A `Fault` raised inside an `except` carries the first exception's text | the prototype's first fault for a raising port held the URL, token included, through Python's implicit chaining | *[measured, on the prototype]*; break B12 keeps it out |
| No run has been held live | 0 `RunHold` on the live graph | *[measured 2026-12-03]* S298's F2 read |

---

## Scope — and what is deliberately NOT here

In: three new modules, `orchestration/status_asks.py` (which updates ask), `status_reply.py` (the reply)
and `status_fire.py` (one fire); `read_updates` and `send_status` on `TelegramClient` and a
`StatusPort` protocol in `telegram_port.py`; a new entrypoint `scripts/answer_status.py`, copied into
the dispatcher's image with its three modules; the label `StatusRequest` and its six properties in the
pack's vocabulary; the script's path in the image build's trigger and the dashboard's copy of it; the law
cycle (dispatcher v1.12); MINOR `0.135.00`.

### Out of scope (do NOT build this sprint)

- **What fires the reader.** The Container Apps job (`status-cron`, DL-336 D8) is S301: its secrets,
  the credential audit, the deploy and teardown functions and the status board.
- **Any other command.** Pause and resume change a trading night: their own sprint, with a confirm step.
- **Anything in `orchestration/scheduled_dispatch*.py`, `hold_listener.py`, `hold_answers.py`,
  `telegram_updates.py`, `daily_brief*.py` or `kernel/`.** The reader is built from what they offer.
- **The deploy.** The vocabulary first, then the dispatcher's image, each on the operator's word.

### The road not taken (LAW-06)

- **A new status summary.** Ruled out: a second wording of the brief's facts.
- **Live broker equity in the reply.** Ruled out: a broker call from the dispatcher (`DSP-NEV-02`).
- **Replying to the chat an update names.** Ruled out: a stranger's `/status` would get the brief,
  amounts included.
- **Skipping while any hold is active.** Ruled out: an unanswered old hold would silence `/status` for good.
- **Sharing one reader with the hold listener.** Ruled out: the listener's loop (S296's) would change.
- **Recording an ask as `CommandAudit`.** Ruled out: the scorecard counts it as a human's hand.
- **No record at all.** Ruled out: a re-read after a crash would answer twice, and nothing would show
  the channel is used.
- **Widening the dispatcher job's cron to every five minutes.** Ruled out: its executions are what the
  dashboard's cron stage and the `DispatchFire` records read, and every fire runs the sensor.

---

## The design decisions — made, and recorded in DL-336

D1 the reply is the brief, after one line naming the run and whether its brief went out · D2 one
command, `/status`, read-only; the operator's other text gets one help line · D3 the operator only, by
chat; the reply goes to the configured id through the port · D4 stay off a listening dispatcher; named
residue: a `/status` typed while the listener waits is confirmed by it unanswered · D5 each ask once:
one `StatusRequest` per ask, keyed by its update id; nothing confirmed until the reply and the help line
were sent · D6 failure is one `status` `Fault` naming a word or a type, recorded outside the `except`,
and an error line with exit 1 · D7 the code now (S300), the job next (S301) · D8 for S301, proposed: a
job `status-cron`, cron `2-59/5 * * * *`. Read DL-336 for each one's reason and what it ruled out.

---

## Blast radius — measured 2026-12-04

| What | Detail |
| --- | --- |
| Files changed | New `orchestration/status_asks.py` (75 lines), `status_reply.py` (70), `status_fire.py` (138), `scripts/answer_status.py` (89); `orchestration/telegram_client.py` (136 → 149), `telegram_port.py` (53 → 71); `orchestration/Dockerfile` (four lines), the pack's vocabulary, `.github/workflows/build-images.yml` and `surfaces/dashboard/image_paths.py` (one line each); the dispatcher's law book and test plan, `docs/laws/ledger.md`, `docs/laws/INDEX.md`; one line each in `pyproject.toml` and `uv.lock`. Tests: seven new test files and their fakes, one amended (Test plan). This spec; `docs/sprints/README.md` |
| Agents affected | none. The dispatcher's image (`orchestration`) gains a script nothing runs yet |
| Contract change? | no |
| Graph vocabulary change? | **yes**: label `StatusRequest` and its six properties. Deploy it before anything writes one |
| New env keys / tunables | none. The script reads the dispatcher's own `POSTGRES_DSN`, `TELEGRAM_BOT_TOKEN`, `TELEGRAM_CHAT_ID` |
| Deploy implication | none this sprint: no job runs the script until S301. A dispatcher retag carries an image with the script in it and changes nothing the job does. A workflow file changes (the image build's trigger): the full cycle applies |
| Rollback | revert the commit. Nothing runs the script until S301, so nothing is written |

---

## Steps, in order

1. **Read the laws** (MUST RULE above) and write the Law reading record.
2. **Write the seven test files of the Test plan and their fakes, and amend the one test**, then run, on the unchanged
   production files:
   `uv run --no-sync pytest orchestration/tests/test_status_asks.py orchestration/tests/test_status_reply.py orchestration/tests/test_status_fire.py orchestration/tests/test_status_fire_failures.py orchestration/tests/test_telegram_client_status.py orchestration/tests/test_status_capability.py orchestration/tests/test_dispatcher_capability.py tests/test_answer_status_script.py surfaces/tests/test_image_paths.py --no-cov -q -p no:cacheprovider --continue-on-collection-errors`.
   Paste the output. On the planner's dry run: **3 failed, 20 passed, 6 errors**.
3. **Apply Appendix B**, exactly, and check the 16 blob ids it gives.
4. **Run the same command again: 51 passed.**
5. **Prove the guards can fail (DL-70):** the 31 breaks of Appendix C, one at a time, each red on the
   test named for it, each restored before the next.
6. **`make ci` green**, every step of the `ci:` target (count them from the `Makefile`),
   **redirected to a file, never piped**.
7. **Fill the handback sections** at the bottom of this file.

---

## Test plan

Seven new test files, their fakes, and one amended test, under **exactly these names**: the planner's break script and the
test-plan rows (Appendix B) judge by them. Each new file's docstring declares `Agent:` (`tooling` under
`tests/`, `orchestration` under theirs), a `Role:` and `External I/O: none` (or what it replaces
in-process). No test makes a network call, sleeps, or reads an actual `.env`.

Existing helpers the tests use, unchanged: `orchestration/tests/daily_brief_fixtures.py` (`DAY` =
2026-09-25, `at(hour, minute, day=DAY)` in UTC, `seed_run`, `fire`),
`orchestration/tests/daily_brief_scenarios.py` (`seed_pair`: `sched-2026-09-24` briefed, then
`sched-2026-09-25`, briefed only with `briefed=True`; `amount_free`; `fault_text`),
`orchestration/tests/scheduled_dispatch_human_helpers.py` (`FakeTelegram`, `preflight`),
`orchestration/tests/telegram_refusal_fakes.py` (`CREDENTIAL`), `orchestration/tests/test_dispatcher_capability.py`
(`_declared`, `_Recording`), `tests/image_closure.py` (`first_party_modules`).

**`orchestration/tests/status_fakes.py`** (new; no tests of its own) provides `CHAT = 7_000_001`,
`STRANGER = 7_000_002`, `ASKED = 1_758_840_000`; `ask(update_id, *, text="/status", chat=CHAT,
kind="private")`, a message update with `message_id`, `date` `ASKED`, `chat` `{"id", "type"}` and
`text`; `press(update_id)`, a `callback_query` update with data `run_now:sched-2026-09-25`; and
`FakeStatusTelegram(updates=(), *, fail="", raises=False)`, which counts `reads`, keeps `sent` texts and
`confirmations`, returns message ids `901`, `902`, … for sends and `True` for a confirm; with `fail`
`read`, `send` (a text not starting `I answer`), `help` (one that does) or `confirm`, that one call sets
`last_error = "telegram_400_bad_request_chat_not_found"` and returns `None` (`False` for the confirm);
with `raises`, `read_updates` raises `TimeoutError("https://api.telegram.org/bot123:SECRET/getUpdates")`.

**`orchestration/tests/test_status_asks.py`** (new, 4 tests), on `sort_updates(updates, chat_id=CHAT)`:

| # | Test | Cites | Must prove |
| --- | --- | --- | --- |
| A1 | 🎯 `test_only_the_operators_own_private_chat_can_ask` | DSP-IN-06 | `ask(11)`, `ask(12, chat=STRANGER)`, `ask(13, kind="group")`, `press(14)`: `asks == (Ask(11, ASKED),)`, other text 0, ignored 3, last update id 14 |
| A2 | `test_an_ask_is_the_one_word_in_any_case_with_or_without_the_bots_name` | DSP-IN-06 | texts `"  /STATUS "`, `"/status@TradingAgentsBot"`, `"/status now"`, `"hi"`, `"/statuses"` (ids 21 to 25): asks 21 and 22; other text 3, ignored 0 |
| A3 | `test_a_malformed_update_is_ignored_and_never_counted_as_an_ask` | DSP-IN-06 | `"not a mapping"`; `{"update_id": True, "message": <ask(1)'s message>}`; `{"update_id": 31}`; `{"update_id": 32, "message": "text"}`; 33 whose message has a chat but no text; 34 whose `date` is `"yesterday"`; 35 whose chat id is the string of `CHAT`: `asks == (Ask(34, 0),)`, other text 1, ignored 5, last update id 35 |
| A4 | `test_an_empty_read_has_nothing_to_confirm` | DSP-IN-06 | `[]`: no asks, 0, 0, last update id 0 |

**`orchestration/tests/test_status_reply.py`** (new, 2 tests):

| # | Test | Cites | Must prove |
| --- | --- | --- | --- |
| R1 | `test_the_newest_run_is_the_latest_scheduled_session_not_after_today` | DSP-OUT-11 | `RunRequest`s keyed `run-request:sched-2026-09-24`, `…sched-2026-09-23`, `…verify-2026-09-25`, `…sched-not-a-date`, `…sched-2026-09-26`: `newest_run_id(graph, DAY) == "sched-2026-09-24"`; with 2026-09-22, `None` |
| R2 | `test_a_brief_that_cannot_be_composed_is_named_by_its_field` | DSP-OUT-11 | `seed_run(graph, pm_created="not-a-time")`; `status_reply(graph, now=at(23, 40), timezone="UTC")` is exactly `"Status: the latest scheduled run, sched-2026-09-25, not briefed yet.\nIts brief could not be composed (PMRun.created_at)."`, run id `sched-2026-09-25`, outcome `compose-failed` |

**`orchestration/tests/test_status_fire.py`** (new, 8 tests). Each fire is
`answer_status(graph, bot, chat_id=CHAT, now=at(23, 40), timezone="Australia/Melbourne")`: a time the
dispatcher has done with.

| # | Test | Cites | Must prove |
| --- | --- | --- | --- |
| F1 | 🎯 `test_an_ask_gets_the_newest_runs_brief_and_one_record` | DSP-OUT-11, DSP-OBS-06 | `seed_pair`, `ask(41)`: one text sent; its first line exactly `Status: the latest scheduled run, sched-2026-09-25, not briefed yet.`; it contains `Equity $101,976.32`; the node `status-request:41` holds exactly `update_id` 41, `asked_at` `ASKED`, `run_id` `sched-2026-09-25`, `outcome` `answered`, `reply_message_id` 901 and `answered_at` `2026-09-25T23:40:00+00:00`; confirmations `[41]`; the line exactly `status read 1 updates: 1 asks answered, 0 already answered, 0 other text, 0 ignored` |
| F2 | `test_a_briefed_run_says_when_and_the_line_carries_no_amount` | DSP-OUT-11, DSP-SEC-02 | `seed_pair(briefed=True)`, `ask(42)`: the reply starts `Status: the latest scheduled run, sched-2026-09-25, briefed Sat 26 Sep 08:50.`; the reply carries an amount, the line none (`amount_free`) |
| F3 | `test_an_ask_already_recorded_is_not_answered_again` | DSP-IDM-05 | after a fire answering `ask(43)`, a fire reading `ask(43)`, `ask(44)` sends one text; `status-request:44` exists; confirmations `[44]`; the line has `1 asks answered, 1 already answered` |
| F4 | `test_several_asks_in_one_read_get_one_reply_and_a_record_each` | DSP-IDM-05 | `ask(45)`, `ask(46)`: one text sent; both records hold `reply_message_id` 901 |
| F5 | `test_a_stranger_or_a_press_is_never_answered_or_recorded` | DSP-NEV-05 | `ask(47, chat=STRANGER)`, `press(48)`: nothing sent; no `StatusRequest`, no `RunHoldAnswer`; confirmations `[48]`; the line ends `0 other text, 2 ignored` |
| F6 | `test_other_text_from_the_operator_gets_the_one_help_line` | DSP-OUT-11 | an empty graph, `ask(49, text="hi")`, `ask(50, text="/run")`: sent exactly `[HELP]`; no `StatusRequest`; confirmations `[50]` |
| F7 | `test_before_the_first_run_the_reply_says_so` | DSP-OUT-11 | an empty graph, `ask(51)`: sent exactly `[NO_RUN]`; the record's `run_id` `""`, `outcome` `no-run` |
| F8 | `test_an_empty_queue_sends_and_confirms_nothing` | DSP-OBS-06 | no updates: one read, nothing sent, nothing confirmed; the line starts `status read 0 updates: 0 asks answered` |

**`orchestration/tests/test_status_fire_failures.py`** (new, 7 tests), the same fire at the time given.
*Held*: a graph with a failing preflight at 22:25 (`preflight(graph, passed=False, checked_at=at(22, 25))`)
and one dispatcher fire at 22:30 (`fire(graph, FakeTelegram(), at(22, 30))`), which leaves
`sched-2026-09-25` held and unanswered.

| # | Test | Cites | Must prove |
| --- | --- | --- | --- |
| X1 | 🎯 `test_a_held_unanswered_run_keeps_the_fire_off_the_bot` | DSP-TRG-06 | *Held*, `ask(61)`, at 22:32 and at 23:57: the line exactly `status skipped: the dispatcher is listening for a held run`; no read, nothing sent, nothing confirmed |
| X2 | `test_outside_those_hours_or_once_answered_the_fire_reads_the_bot` | DSP-TRG-06 | *Held*: a fire at 00:02 on 2026-09-26 reads once and sends once; then `record_answer(graph, run_id="sched-2026-09-25", as_of=DAY, answer="skip_today", source="telegram", answered_at=at(22, 33), update_id=9)` and a fire at 22:37 reads once and sends once |
| X3 | `test_a_refused_read_is_a_status_fault_and_an_error_line` | DSP-FAIL-06 | `fail="read"`: the line exactly `error status read failed: telegram_400_bad_request_chat_not_found`; one `Fault`, `capability` `status`, its `fault_text` naming that word; nothing confirmed |
| X4 | `test_a_reply_not_sent_records_and_confirms_nothing_so_the_next_fire_answers` | DSP-FAIL-06, DSP-IDM-05 | `seed_pair`, `ask(65)`, `fail="send"` at 23:40: the line starts `error status reply not sent: telegram_400`; nothing sent or confirmed; a second fire at 23:45 with a working bot sends once, confirms `[65]`, and `status-request:65` exists |
| X5 | `test_a_help_line_not_sent_leaves_the_queue_unconfirmed` | DSP-FAIL-06 | `ask(66, text="hello")`, `fail="help"`: the line starts `error status help not sent: telegram_400`; nothing confirmed |
| X6 | `test_a_refused_confirm_is_a_fault_and_the_answer_stands` | DSP-FAIL-06 | `seed_pair`, `ask(67)`, `fail="confirm"`: the line starts `status read 1 updates: 1 asks answered`; `status-request:67` exists; the `Fault`s' capabilities are exactly `["status"]` |
| X7 | `test_a_port_that_raises_is_a_fault_naming_the_type_never_the_message` | DSP-FAIL-06, DSP-SEC-01 | `raises=True`: the line exactly `error status read failed: TimeoutError`; one `Fault` whose `fault_text` holds `TimeoutError` and neither `SECRET` nor `api.telegram.org` |

**`orchestration/tests/test_telegram_client_status.py`** (new, 3 tests), on a `TelegramClient` with
`api_token=CREDENTIAL`, `chat_id="7000001"` and a sender that records `(method, payload)` and returns a
set answer:

| # | Test | Cites | Must prove |
| --- | --- | --- | --- |
| C1 | `test_a_read_returns_every_update_and_confirms_nothing` | DSP-IN-06 | answer `{"ok": True, "result": [ask(1), ask(2, chat=STRANGER)]}`: `read_updates()` returns that list; the calls are exactly `[("getUpdates", {})]` |
| C2 | `test_a_read_that_is_not_a_list_is_none_with_a_word` | DSP-IN-06 | `"result": {"update_id": 1}`: `None`, `last_error` `telegram_response_invalid` |
| C3 | `test_a_status_reply_goes_to_the_configured_chat_only` | DSP-OUT-11 | answer `{"ok": True, "result": {"message_id": 77}}`: `send_status(text="Status: ...")` returns 77; the calls are exactly `[("sendMessage", {"chat_id": "7000001", "text": "Status: ..."})]` |

**`orchestration/tests/test_status_capability.py`** (new, 1 test):

| # | Test | Cites | Must prove |
| --- | --- | --- | --- |
| K1 | `test_every_status_fire_stays_inside_the_declared_capability` | CAP, DSP-DEP-01, DSP-NEV-05 | On a `_Recording()` graph with `seed_pair` and then `recording = True`, a fire with `ask(91)` and `ask(92, text="hi")` and a fire with `ask(93)` and `fail="send"`, both at 23:40 UTC: the operations used (`read_updates`, `send_status`, `confirm_offset`, each seen on the first bot) are exactly those three, and `CAP`'s `telegram.operations` hold all three; the labels written are exactly `{"StatusRequest", "Fault"}`; written and read are inside `CAP`'s `labels_written` and `labels_read` |

**`tests/test_answer_status_script.py`** (new, 6 tests), through the real `scripts/answer_status.py`.
`_ENV` = `POSTGRES_DSN` `x`, `TELEGRAM_BOT_TOKEN` `t`, `TELEGRAM_CHAT_ID` the string of `CHAT`. *Wired*:
those set with `monkeypatch`, and `_live_graph` and `TelegramClient` patched **on the script module**
to return the test's graph and bot.

| # | Test | Cites | Must prove |
| --- | --- | --- | --- |
| E1 | `test_the_script_runs_directly_and_names_what_it_lacks` | DSP-FAIL-06 | a subprocess `python scripts/answer_status.py --env-file missing.env` from the repository root, the three names and `PYTHONPATH` removed from its environment: exit 1, stderr exactly `error status: POSTGRES_DSN, TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID required`, stdout empty |
| E2 | `test_a_chat_id_that_is_not_a_number_is_refused` | DSP-FAIL-06 | `_ENV` with `TELEGRAM_CHAT_ID` `@operator`: `main(["--env-file", "missing.env"])` is 1, stderr exactly `error status: TELEGRAM_CHAT_ID is not a chat id` |
| E3 | `test_a_fire_prints_its_one_line_and_exits_0` | DSP-IDN-06, DSP-OBS-06 | *wired*, `ask(81)`: 0; stdout starts `status read 1 updates: 1 asks answered`; stderr empty; `status-request:81` exists |
| E4 | `test_an_error_line_goes_to_stderr_with_exit_1` | DSP-FAIL-06 | *wired*, `fail="read"`: 1; stderr starts `error status read failed: telegram_400` |
| E5 | `test_a_graph_that_fails_is_its_type_only` | DSP-FAIL-06, DSP-SEC-01 | *wired*, then `_live_graph` raising `ConnectionError("synthetic dsn text 123.45")`: 1; stderr exactly `error status failed: ConnectionError` |
| E6 | `test_the_dispatcher_image_carries_everything_the_status_script_imports` | DSP-IDN-06 | `first_party_modules(("scripts/answer_status.py",))` holds the script, and each module it returns has its `COPY <path> <path>` line in `orchestration/Dockerfile` |

**`orchestration/tests/test_dispatcher_capability.py`** (amended, one test). In
`test_every_fire_stays_inside_the_declared_capability`, the operations assertion becomes: the
dispatcher's operations equal `CAP`'s `telegram.operations` less `{"read_updates", "send_status"}`, with
the comment `# The status reader's two are proven by test_status_capability (DSP-OUT-11).` Nothing else
in the file changes.

**Existing tests that now cover the change:** `surfaces/tests/test_image_paths.py`'s
`test_image_paths_are_the_build_workflow_trigger_verbatim` and
`test_every_dockerfile_copy_source_triggers_an_image_build`, unchanged, are red until the workflow's
trigger and `IMAGE_BUILD_PATHS` both name `scripts/answer_status.py` (breaks B30, B31).

---

## Success factors

- [x] The 16 files of Appendix B carry its blob ids.
- [x] Only the operator's own private chat can ask; `/status` alone, any case, a bot's name allowed: A1 to A4.
- [x] A new ask gets one reply to the configured chat: the newest run, when it was briefed, then its brief; none yet, or a brief that cannot compose, is said: F1, F2, F7, R1, R2, C3.
- [x] Each ask is answered once and recorded once; nothing is confirmed until the reply and help line went out: F3, F4, X4, X5.
- [x] A stranger, a group or a press is never answered or recorded; no hold answer is ever written: F5, K1.
- [x] No call to the bot while today's held run may be listening: X1, X2.
- [x] A failure is one `status` `Fault` naming a word or a type, and an error line with exit 1: X3, X6, X7, E1, E2, E4, E5.
- [x] The image carries the script and its imports; the build triggers on the script: E6, and `test_image_paths.py` unchanged.
- [x] Law dispatcher v1.12, its test plan and both rollups as Appendix B gives; `check_law_coverage` passes.
- [x] The seven new test files exist under the names given; the red run was seen first, then the green run.
- [x] The law-cycle answer and the reading record are filled before the first change.
- [x] Each of the 31 breaks was planted, seen red on its named test, and restored.
- [x] Every module under 200 lines.
- [ ] `make ci` exit 0, 100.00 % coverage; a step the sandbox cannot run is named "not done".

---

## Traps

🪤 **Do not run `uv lock` or `uv sync`, in any form.** The lock changes in **one line**, given in
Appendix B (`0.134.0` → `0.135.0`, the lock's normalised form).

🪤 **Patch the entrypoint's own names** (`_live_graph`, `TelegramClient` on the script module), never
the modules they come from: E3 to E5 must run the real `main`.

🪤 **The root `conftest.py` loads a `.env` when one exists:** run with `PYTHON_DOTENV_DISABLED=1`, and
your tree has none.

🪤 **E1 runs the script in a subprocess with `PYTHONPATH` removed.** It proves the script finds the
repository by itself, as the job's image will run it.

🪤 **X7's fault must not hold the URL.** A `Fault` recorded inside the `except` that caught the port's
exception carries that exception's text through Python's implicit chaining; Appendix B records it after
the handler. Check `fault_text`, not only the message.

🪤 **On the unchanged tree six files fail to collect** (each imports a module this sprint adds), and
the client's three tests fail (the client has neither method yet). The amended capability test and the
image-path tests pass there: they turn red only on a half-applied change (breaks B29 to B31). That is
the expected red; `--continue-on-collection-errors` lets the rest run.

🪤 **The test-plan rows name your tests.** A test the rows name that is renamed, or whose docstring does
not cite the row's clause, fails the law-coverage step.

🪤 **Apply the diff; do not retype.** The blob ids catch a single different byte.

🪤 **`ruff format` runs as a pre-commit hook.** Run `uv run --no-sync ruff format` on the test files
before committing. No new `# noqa` (the entrypoint's `E402` ones are Appendix B's, the pattern
`scripts/dispatch_scheduled_run.py` already uses). Never name a test constant `*TOKEN*` (ruff S105):
take `CREDENTIAL` from `telegram_refusal_fakes`.

🪤 **Every module under 200 lines, tests included.**

🪤 **Paste step lines and verdicts into the Closeout, not the whole `make ci` log.**

---

## Guardrails (every sprint)

- No agent imports another agent; kernel imports nothing above it (`import-linter`). The status modules
  import `kernel`, `contracts.provider` and `orchestration` modules only.
- Every module < 200 lines (warn at 150), tests included. No new `# noqa`.
  📌 Prototype sizes: `orchestration/status_asks.py` **75**, `status_reply.py` **70**, `status_fire.py`
  **138**, `telegram_client.py` **149**, `telegram_port.py` **71**, `scripts/answer_status.py` **89**;
  tests `status_fakes.py` **88**, `test_status_asks.py` **81**, `test_status_reply.py` **45**, `test_status_fire.py` **153** (over the warning, under the block), `test_status_fire_failures.py` **137**, `test_telegram_client_status.py` **58**, `test_status_capability.py` **44**, `tests/test_answer_status_script.py` **119**; `test_dispatcher_capability.py` stays **169**.
- Module docstring declares `Agent:` / `Role:` / `External I/O:`.
- No magic numbers in code. `_DISPATCHER_HOURS` names the dispatcher cron's hours, with its reason.
- `make ci` **every step** green, **100.00 % coverage floor**. **Never measure the gate through a
  pipe.** Redirect to a file and read the file.
- Version bump of the kind named at the top, `uv.lock` staged with it, both from Appendix B.
- Secrets never through the worktree. The worktree has **no `.env`** and this sprint needs none; every
  DSN and credential in the tests is invented. **State which tree you ran in.**

---

## Sequencing after merge (the planner's)

1. The planner re-measures: the 16 blobs against Appendix B; the planner's seven test files, their fakes and
   the amended test run in place of the builder's; the break script against the builder's test files (31
   breaks); the branch pushed; **`make gate-ran` exits 0** from `../ta-s300`, its SHA checked against
   `git rev-parse HEAD`; the open CodeQL alerts set-diffed against the baseline of 139 (kit
   `wq147-2026-12-03/codeql_open_sprint299.txt`), **after the branch's CI has finished**.
2. Merge to `main`, tag `v0.135.00`. **Post-merge CodeQL** and the image build checked on `main`.
3. **F1, from the main checkout, $0, the operator's two words on the test bot:** the operator types
   `/status`, then `hello`, into the **test** bot; kit `wq120b-2026-12-04/f1_300.py` runs merged `main`'s
   `answer_status` twice through the real `TelegramClient` on the test bot, over the live graph with
   every write kept in memory. Pass: fire 1 answers 1 ask with the newest run's brief and sends the help
   line (the operator sees both), 1 `StatusRequest` and 0 `Fault`s kept in memory; fire 2 reads 0
   updates; the live graph holds 0 `StatusRequest`.
4. **The deploy, on the operator's word, after S301 is merged:** `deploy-agents.ps1 vocabulary`, then
   the job S301 adds. S300 alone needs no deploy.
5. **F2 is S301's:** the first `/status` typed into the fleet bot is answered within five minutes.

---

## Handover — paste this to Codex

```text
You are building Sprint 300 in the worktree ../ta-s300, on the branch
sprint-300-the-operators-status-is-answered-with-the-latest-brief. Never work on main.

Read docs/sprints/sprint-300-the-operators-status-is-answered-with-the-latest-brief.md, whole,
before anything else. It is the spec, and its bottom sections are your handback. Every decision is
made: Appendix B is the whole production change (16 files, the law cycle included), and you
write seven test files and their fakes, and amend one test.

In order:
1. Read orchestration/laws/dispatcher/laws.md and test-plan.md, docs/laws/conventions.md and
   docs/laws/drift-register.md, and DL-336 in docs/design-log.md. Fill the Law reading record in the
   spec BEFORE any change. The law-cycle answer: Yes, new guarantees (DSP-IDN-06, DSP-IN-06,
   DSP-TRG-06, DSP-OUT-11, DSP-NEV-05, DSP-IDM-05, DSP-FAIL-06, DSP-OBS-06 added; the purpose line,
   DSP-IDN-03, DSP-SEC-02, DSP-DEP-01 and CAP amended), written in full in Appendix B.
2. Write the test files of the Test plan: create orchestration/tests/status_fakes.py and the seven
   test files it names; amend the one test in orchestration/tests/test_dispatcher_capability.py as
   described. Exactly the test names given; docstrings cite the clauses the tables give. Run
     uv run --no-sync pytest orchestration/tests/test_status_asks.py orchestration/tests/test_status_reply.py orchestration/tests/test_status_fire.py orchestration/tests/test_status_fire_failures.py orchestration/tests/test_telegram_client_status.py orchestration/tests/test_status_capability.py orchestration/tests/test_dispatcher_capability.py tests/test_answer_status_script.py surfaces/tests/test_image_paths.py --no-cov -q -p no:cacheprovider --continue-on-collection-errors
   with PYTHON_DOTENV_DISABLED=1 on the unchanged production files, and paste the output into the
   Closeout. Expected: 3 failed, 20 passed, 6 errors.
3. Apply Appendix B: save its diff block to a file outside the repository's tracked files and run
   git apply on it. Then git hash-object on the 16 files must print the 16 blob ids
   Appendix B gives. Do NOT run uv lock or uv sync in any form.
4. Run the same pytest command again: 51 passed.
5. Plant the 31 breaks of Appendix C one at a time. Each must go red on the test named for it.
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
run any az command or deploy-agents.ps1; change any file Appendix B does not name except the eight
new test files, the one amended test file, this spec and docs/sprints/README.md; edit
orchestration/scheduled_dispatch*.py, hold_listener.py, hold_answers.py, telegram_updates.py,
daily_brief*.py or kernel/; add a design-log entry; edit docs/STATE.md, docs/work-queue.md or
docs/design-log.md; add entries to .secrets.baseline; add a noqa; name a test constant *TOKEN*
(ruff S105); paste a whole make ci log into the spec; measure make ci through a pipe.

Traps: patch the entrypoint's own names (_live_graph, TelegramClient) so E3 to E5 run the real main;
E1 runs the script in a subprocess with PYTHONPATH removed; X7's Fault must hold neither the URL nor
the token, so check fault_text; six test files fail to collect on the unchanged tree, which is the
expected red; the test-plan rows name your tests, so keep the names and cite the clauses; every
module under 200 lines, tests included; apply the diff, never retype; ruff format is a pre-commit
hook.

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
 5. git diff --stat against the base: exactly Appendix B's 16 files, the eight new test files,
    the one amended test file, this spec and docs/sprints/README.md.
 6. The 31 breaks, one line each: the test that went red, and restored.
 7. The line counts of the six changed or new modules and the eight new test files.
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
| The asks, the reply and the fire | dispatcher laws.md and test-plan.md v1.11; conventions.md; drift-register.md; DL-336, read 2026-12-04 before source edits | DSP-IN-06, DSP-OUT-11, DSP-TRG-06, DSP-NEV-05, DSP-IDM-05, DSP-FAIL-06, DSP-OBS-06; DSP-OUT-06 to DSP-OUT-10 | Confirmed Appendix B law cycle; reuse the brief, keep holds untouched, fault outside exception handlers. |
| The client, the port and the entrypoint | Same dispatcher book and test plan; conventions and drift register; DL-336 | DSP-IDN-06, DSP-IN-06, DSP-OUT-11, DSP-FAIL-06, DSP-OBS-06, DSP-SEC-01, DSP-SEC-02, CAP | Patch the script module names; prove direct invocation with PYTHONPATH removed; use synthetic ports only. |
| The vocabulary, the image and the build trigger | Same dispatcher book and test plan; conventions and drift register; DL-336 D7-D8 | CAP, DSP-IDN-06, DSP-DEP-01 | Verify import closure and matching triggers; deployment remains the planner's. DL-303 reference is unrelated, noted below. |

**Law-cycle question — does this sprint change `contracts/` or add a new guarantee?** Yes: no contracts change; eight new status-reader guarantees (DSP-IDN-06, DSP-IN-06, DSP-TRG-06, DSP-OUT-11, DSP-NEV-05, DSP-IDM-05, DSP-FAIL-06, DSP-OBS-06). Apply the full v1.12 amendment from Appendix B, including purpose, DSP-IDN-03, DSP-SEC-02, DSP-DEP-01 and CAP.

**Contradictions found between a law and this spec:** None; the current security restriction is explicitly amended by this authorized law cycle.

**Laws found silent where a decision was needed:** None beyond the eight guarantees already decided in DL-336 and supplied in Appendix B; no new drift row needed.

**Clauses that were ⬜ and are now proven:** No pre-existing gray clause promoted. The eight new v1.12 guarantees are proven by the named functional tests; DSP-IDN-03, DSP-NEV-02 and DSP-DEP-01 remain gray as Appendix B specifies.

---

## Test plan results — fill at handback

| Plan # | Final test name | File | Status | Clause(s) cited |
| --- | --- | --- | --- | --- |
| A1 to A4 | `test_only_the_operators_own_private_chat_can_ask`; `test_an_ask_is_the_one_word_in_any_case_with_or_without_the_bots_name`; `test_a_malformed_update_is_ignored_and_never_counted_as_an_ask`; `test_an_empty_read_has_nothing_to_confirm` | `orchestration/tests/test_status_asks.py` | PASS (focused run exit 0) | DSP-IN-06 |
| R1, R2 | `test_the_newest_run_is_the_latest_scheduled_session_not_after_today`; `test_a_brief_that_cannot_be_composed_is_named_by_its_field` | `orchestration/tests/test_status_reply.py` | PASS (focused run exit 0) | DSP-OUT-11 |
| F1 to F8 | `test_an_ask_gets_the_newest_runs_brief_and_one_record`; `test_a_briefed_run_says_when_and_the_line_carries_no_amount`; `test_an_ask_already_recorded_is_not_answered_again`; `test_several_asks_in_one_read_get_one_reply_and_a_record_each`; `test_a_stranger_or_a_press_is_never_answered_or_recorded`; `test_other_text_from_the_operator_gets_the_one_help_line`; `test_before_the_first_run_the_reply_says_so`; `test_an_empty_queue_sends_and_confirms_nothing` | `orchestration/tests/test_status_fire.py` | PASS (focused run exit 0) | DSP-OUT-11, DSP-OBS-06, DSP-SEC-02, DSP-IDM-05, DSP-NEV-05 |
| X1 to X7 | `test_a_held_unanswered_run_keeps_the_fire_off_the_bot`; `test_outside_those_hours_or_once_answered_the_fire_reads_the_bot`; `test_a_refused_read_is_a_status_fault_and_an_error_line`; `test_a_reply_not_sent_records_and_confirms_nothing_so_the_next_fire_answers`; `test_a_help_line_not_sent_leaves_the_queue_unconfirmed`; `test_a_refused_confirm_is_a_fault_and_the_answer_stands`; `test_a_port_that_raises_is_a_fault_naming_the_type_never_the_message` | `orchestration/tests/test_status_fire_failures.py` | PASS (focused run exit 0) | DSP-TRG-06, DSP-FAIL-06, DSP-IDM-05, DSP-SEC-01 |
| C1 to C3 | `test_a_read_returns_every_update_and_confirms_nothing`; `test_a_read_that_is_not_a_list_is_none_with_a_word`; `test_a_status_reply_goes_to_the_configured_chat_only` | `orchestration/tests/test_telegram_client_status.py` | PASS (focused run exit 0) | DSP-IN-06, DSP-OUT-11 |
| K1 | `test_every_status_fire_stays_inside_the_declared_capability` | `orchestration/tests/test_status_capability.py` | PASS (focused run exit 0) | CAP, DSP-DEP-01, DSP-NEV-05 |
| E1 to E6 | `test_the_script_runs_directly_and_names_what_it_lacks`; `test_a_chat_id_that_is_not_a_number_is_refused`; `test_a_fire_prints_its_one_line_and_exits_0`; `test_an_error_line_goes_to_stderr_with_exit_1`; `test_a_graph_that_fails_is_its_type_only`; `test_the_dispatcher_image_carries_everything_the_status_script_imports` | `tests/test_answer_status_script.py` | PASS (focused run exit 0) | DSP-IDN-06, DSP-OBS-06, DSP-FAIL-06, DSP-SEC-01 |
| Capability (amended) | `test_every_fire_stays_inside_the_declared_capability` | `orchestration/tests/test_dispatcher_capability.py` | PASS (focused run exit 0) | CAP, DSP-DEP-01, DSP-TRG-05, DSP-OBS-05 |

**Tests added beyond the plan:** None; 31 new tests, the shared fake module, and the one amended capability assertion.

---

## Closeout — evidence

**Status:** BUILT. All 15 offline steps pass; dependency audit not done; adapted CI exit 2 (not green). Build committed as `971aca3de6e33370d38654ea3cf5958e056093c6` on the required sprint branch; all pre-commit hooks passed. This final Closeout update follows as an evidence-only commit.

**Tree the proofs ran in (and `.env` present?):** `C:/Users/yury_/Downloads/project/ta-s300`, branch `sprint-300-the-operators-status-is-answered-with-the-latest-brief`, base `47f4b36fa915a25d019c024b0ab7f95aa9903f21`. `.env` absent (`Test-Path .env`: False; recursive `rg --files --hidden --no-ignore -g .env -g '!.git' -g '!.venv' .`: no results, exit 1). All pytest runs set `PYTHON_DOTENV_DISABLED=1`; no uv lock or sync command run.

**Result:** Focused red 3 failed, 20 passed, 6 errors; exact Appendix B applied with all 16 blobs matching; focused green 51 passed; all 31 named mutations red and restored. Full pytest: 5,551 passed, 8 skipped, 100.00% coverage. All 15 offline steps pass. The dependency audit is not done under the no-network restriction; adapted CI exit 2, not green. No remote, merge, deployment or live proof claimed.

**Files changed:** exactly the 16 Appendix B files, eight new test/helper files, one amended test, this spec and README (27 files); no out-of-scope file differs from base.

```text
 .github/workflows/build-images.yml                 |   1 +
 docs/laws/INDEX.md                                 |   2 +-
 docs/laws/ledger.md                                |   2 +-
 docs/sprints/README.md                             |   2 +-
 ...ors-status-is-answered-with-the-latest-brief.md | 337 ++++++++++++++++++---
 orchestration/Dockerfile                           |   4 +
 orchestration/laws/dispatcher/laws.md              |  77 ++++-
 orchestration/laws/dispatcher/test-plan.md         |  16 +-
 orchestration/packs/trading_graph_vocabulary.json  |  11 +-
 orchestration/status_asks.py                       |  75 +++++
 orchestration/status_fire.py                       | 138 +++++++++
 orchestration/status_reply.py                      |  70 +++++
 orchestration/telegram_client.py                   |  15 +-
 orchestration/telegram_port.py                     |  20 +-
 orchestration/tests/status_fakes.py                |  83 +++++
 orchestration/tests/test_dispatcher_capability.py  |   6 +-
 orchestration/tests/test_status_asks.py            |  62 ++++
 orchestration/tests/test_status_capability.py      |  38 +++
 orchestration/tests/test_status_fire.py            | 139 +++++++++
 orchestration/tests/test_status_fire_failures.py   | 134 ++++++++
 orchestration/tests/test_status_reply.py           |  40 +++
 orchestration/tests/test_telegram_client_status.py |  44 +++
 pyproject.toml                                     |   2 +-
 scripts/answer_status.py                           |  89 ++++++
 surfaces/dashboard/image_paths.py                  |   1 +
 tests/test_answer_status_script.py                 | 127 ++++++++
 uv.lock                                            |   2 +-
 27 files changed, 1471 insertions(+), 66 deletions(-)
```

**Design decisions:** recorded as [`DL-336`](../design-log.md) by the planner — eight decisions, each
with what it ruled out.

**Law-first evidence:** The Law reading record above was filled before source edits; the first worktree diff changed only that record in this spec. Law-cycle answer Yes: eight new guarantees, the prescribed v1.12 amendments and no contracts change. No contradiction or undecided silence found.

**Proof — the red run first:** Step 2 command exactly, on unchanged production; `PYTHON_DOTENV_DISABLED=1`, `UV_NO_SYNC=1`, `UV_OFFLINE=1`, `PYTHONUTF8=1`; pytest exit 1 (expected red). Log `C:/Users/yury_/AppData/Local/Temp/s300-red.txt`.

```text
FFF....................                                                  [100%]
=================================== ERRORS ====================================
__________ ERROR collecting orchestration/tests/test_status_asks.py ___________
ImportError while importing test module 'C:\Users\yury_\Downloads\project\ta-s300\orchestration\tests\test_status_asks.py'.
Hint: make sure your test modules/packages have valid Python names.
Traceback:
..\..\..\miniconda3\Lib\importlib\__init__.py:88: in import_module
    return _bootstrap._gcd_import(name[level:], package, level)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
orchestration\tests\test_status_asks.py:10: in <module>
    from orchestration.status_asks import Ask, sort_updates
E   ModuleNotFoundError: No module named 'orchestration.status_asks'
__________ ERROR collecting orchestration/tests/test_status_reply.py __________
ImportError while importing test module 'C:\Users\yury_\Downloads\project\ta-s300\orchestration\tests\test_status_reply.py'.
Hint: make sure your test modules/packages have valid Python names.
Traceback:
..\..\..\miniconda3\Lib\importlib\__init__.py:88: in import_module
    return _bootstrap._gcd_import(name[level:], package, level)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
orchestration\tests\test_status_reply.py:11: in <module>
    from orchestration.status_reply import newest_run_id, status_reply
E   ModuleNotFoundError: No module named 'orchestration.status_reply'
__________ ERROR collecting orchestration/tests/test_status_fire.py ___________
ImportError while importing test module 'C:\Users\yury_\Downloads\project\ta-s300\orchestration\tests\test_status_fire.py'.
Hint: make sure your test modules/packages have valid Python names.
Traceback:
..\..\..\miniconda3\Lib\importlib\__init__.py:88: in import_module
    return _bootstrap._gcd_import(name[level:], package, level)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
orchestration\tests\test_status_fire.py:9: in <module>
    from orchestration.status_fire import HELP, answer_status
E   ModuleNotFoundError: No module named 'orchestration.status_fire'
______ ERROR collecting orchestration/tests/test_status_fire_failures.py ______
ImportError while importing test module 'C:\Users\yury_\Downloads\project\ta-s300\orchestration\tests\test_status_fire_failures.py'.
Hint: make sure your test modules/packages have valid Python names.
Traceback:
..\..\..\miniconda3\Lib\importlib\__init__.py:88: in import_module
    return _bootstrap._gcd_import(name[level:], package, level)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
orchestration\tests\test_status_fire_failures.py:12: in <module>
    from orchestration.status_fire import answer_status
E   ModuleNotFoundError: No module named 'orchestration.status_fire'
_______ ERROR collecting orchestration/tests/test_status_capability.py ________
ImportError while importing test module 'C:\Users\yury_\Downloads\project\ta-s300\orchestration\tests\test_status_capability.py'.
Hint: make sure your test modules/packages have valid Python names.
Traceback:
..\..\..\miniconda3\Lib\importlib\__init__.py:88: in import_module
    return _bootstrap._gcd_import(name[level:], package, level)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
orchestration\tests\test_status_capability.py:8: in <module>
    from orchestration.status_fire import answer_status
E   ModuleNotFoundError: No module named 'orchestration.status_fire'
_____________ ERROR collecting tests/test_answer_status_script.py _____________
ImportError while importing test module 'C:\Users\yury_\Downloads\project\ta-s300\tests\test_answer_status_script.py'.
Hint: make sure your test modules/packages have valid Python names.
Traceback:
..\..\..\miniconda3\Lib\importlib\__init__.py:88: in import_module
    return _bootstrap._gcd_import(name[level:], package, level)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
tests\test_answer_status_script.py:16: in <module>
    import scripts.answer_status as script
E   ModuleNotFoundError: No module named 'scripts.answer_status'
================================== FAILURES ===================================
____________ test_a_read_returns_every_update_and_confirms_nothing ____________
orchestration\tests\test_telegram_client_status.py:27: in test_a_read_returns_every_update_and_confirms_nothing
    assert client.read_updates() == updates
           ^^^^^^^^^^^^^^^^^^^
E   AttributeError: 'TelegramClient' object has no attribute 'read_updates'
_____________ test_a_read_that_is_not_a_list_is_none_with_a_word ______________
orchestration\tests\test_telegram_client_status.py:34: in test_a_read_that_is_not_a_list_is_none_with_a_word
    assert client.read_updates() is None
           ^^^^^^^^^^^^^^^^^^^
E   AttributeError: 'TelegramClient' object has no attribute 'read_updates'
____________ test_a_status_reply_goes_to_the_configured_chat_only _____________
orchestration\tests\test_telegram_client_status.py:41: in test_a_status_reply_goes_to_the_configured_chat_only
    assert client.send_status(text="Status: ...") == 77
           ^^^^^^^^^^^^^^^^^^
E   AttributeError: 'TelegramClient' object has no attribute 'send_status'
=========================== short test summary info ===========================
ERROR orchestration/tests/test_status_asks.py
ERROR orchestration/tests/test_status_reply.py
ERROR orchestration/tests/test_status_fire.py
ERROR orchestration/tests/test_status_fire_failures.py
ERROR orchestration/tests/test_status_capability.py
ERROR tests/test_answer_status_script.py
FAILED orchestration/tests/test_telegram_client_status.py::test_a_read_returns_every_update_and_confirms_nothing
FAILED orchestration/tests/test_telegram_client_status.py::test_a_read_that_is_not_a_list_is_none_with_a_word
FAILED orchestration/tests/test_telegram_client_status.py::test_a_status_reply_goes_to_the_configured_chat_only
3 failed, 20 passed, 6 errors in 4.45s
```

**Proof — the green run:** Same Step 2 command and environment, pytest exit 0. Log `C:/Users/yury_/AppData/Local/Temp/s300-green.txt`. Full post-format suite is below.

```text
...................................................                      [100%]
51 passed in 5.91s
```

**Proof — the 16 git hash-object results after git apply:**

```text
41b34584ddc6acbbcb4c5e24ec92e2dd45a73729  .github/workflows/build-images.yml
2a367d21c3b253483ea9d7c88eb0a614d5526987  docs/laws/INDEX.md
0502fe282fde71f517e2b67a947024791695da56  docs/laws/ledger.md
6b1ad1894520ba30bb246f0df18b89d5d31ce056  orchestration/Dockerfile
e6bbc7cce8cb9909754bffa68269c4b7e2adcf1b  orchestration/laws/dispatcher/laws.md
c052b302efb28703b8dcfdd9726d49335f6a8970  orchestration/laws/dispatcher/test-plan.md
9ce556328fc01b28176533ffded9494af5ee5abe  orchestration/packs/trading_graph_vocabulary.json
1468ed6fdfeae39088af24c005c189ea08640099  orchestration/status_asks.py
9c39c1650114968b7c370efdbc25bbc902501f87  orchestration/status_fire.py
34e736a6fff8d13bce94a621607572386d1e96d8  orchestration/status_reply.py
5bb5ac0582d036aaf197b8742d8c866d49780e88  orchestration/telegram_client.py
eabaf3c22ace13b313b1c539c910a573fd159bd4  orchestration/telegram_port.py
4a5da6f554c029189145e7df511aee300eaab1a7  pyproject.toml
cd0e462868cfbdafd2aac72e41d9a9f202b6dfc5  scripts/answer_status.py
59ab849d49ff2d92c9ecce3e8cb3aadb9180e22f  surfaces/dashboard/image_paths.py
eed0641e66668ea861092face9b0426dfde32267  uv.lock
```

**Guards planted:** 31 of 31 RED on the named test, each restored with `git checkout -- <file>` from the staged Appendix B blob; original built files also copied to `C:/Users/yury_/AppData/Local/Temp/s300-built` before mutations.

```text
B1 orchestration/tests/test_status_asks.py::test_only_the_operators_own_private_chat_can_ask : RED (exit 1); restored (1468ed6fdfeae39088af24c005c189ea08640099)
B2 orchestration/tests/test_status_asks.py::test_only_the_operators_own_private_chat_can_ask : RED (exit 1); restored (1468ed6fdfeae39088af24c005c189ea08640099)
B3 orchestration/tests/test_status_asks.py::test_an_ask_is_the_one_word_in_any_case_with_or_without_the_bots_name : RED (exit 1); restored (1468ed6fdfeae39088af24c005c189ea08640099)
B4 orchestration/tests/test_status_asks.py::test_an_ask_is_the_one_word_in_any_case_with_or_without_the_bots_name : RED (exit 1); restored (1468ed6fdfeae39088af24c005c189ea08640099)
B5 orchestration/tests/test_status_asks.py::test_a_malformed_update_is_ignored_and_never_counted_as_an_ask : RED (exit 1); restored (1468ed6fdfeae39088af24c005c189ea08640099)
B6 orchestration/tests/test_status_fire_failures.py::test_a_held_unanswered_run_keeps_the_fire_off_the_bot : RED (exit 1); restored (9c39c1650114968b7c370efdbc25bbc902501f87)
B7 orchestration/tests/test_status_fire_failures.py::test_outside_those_hours_or_once_answered_the_fire_reads_the_bot : RED (exit 1); restored (9c39c1650114968b7c370efdbc25bbc902501f87)
B8 orchestration/tests/test_status_fire.py::test_an_ask_already_recorded_is_not_answered_again : RED (exit 1); restored (9c39c1650114968b7c370efdbc25bbc902501f87)
B9 orchestration/tests/test_status_fire.py::test_several_asks_in_one_read_get_one_reply_and_a_record_each : RED (exit 1); restored (9c39c1650114968b7c370efdbc25bbc902501f87)
B10 orchestration/tests/test_status_fire_failures.py::test_a_reply_not_sent_records_and_confirms_nothing_so_the_next_fire_answers : RED (exit 1); restored (9c39c1650114968b7c370efdbc25bbc902501f87)
B11 orchestration/tests/test_status_fire.py::test_other_text_from_the_operator_gets_the_one_help_line : RED (exit 1); restored (9c39c1650114968b7c370efdbc25bbc902501f87)
B12 orchestration/tests/test_status_fire_failures.py::test_a_port_that_raises_is_a_fault_naming_the_type_never_the_message : RED (exit 1); restored (9c39c1650114968b7c370efdbc25bbc902501f87)
B13 orchestration/tests/test_status_fire_failures.py::test_a_refused_read_is_a_status_fault_and_an_error_line : RED (exit 1); restored (9c39c1650114968b7c370efdbc25bbc902501f87)
B14 orchestration/tests/test_status_fire_failures.py::test_a_refused_confirm_is_a_fault_and_the_answer_stands : RED (exit 1); restored (9c39c1650114968b7c370efdbc25bbc902501f87)
B15 orchestration/tests/test_status_fire.py::test_an_ask_gets_the_newest_runs_brief_and_one_record : RED (exit 1); restored (9c39c1650114968b7c370efdbc25bbc902501f87)
B16 orchestration/tests/test_status_fire_failures.py::test_a_help_line_not_sent_leaves_the_queue_unconfirmed : RED (exit 1); restored (9c39c1650114968b7c370efdbc25bbc902501f87)
B17 orchestration/tests/test_status_fire.py::test_an_ask_gets_the_newest_runs_brief_and_one_record : RED (exit 1); restored (9c39c1650114968b7c370efdbc25bbc902501f87)
B18 orchestration/tests/test_status_fire_failures.py::test_a_refused_read_is_a_status_fault_and_an_error_line : RED (exit 1); restored (9c39c1650114968b7c370efdbc25bbc902501f87)
B19 orchestration/tests/test_status_reply.py::test_the_newest_run_is_the_latest_scheduled_session_not_after_today : RED (exit 1); restored (34e736a6fff8d13bce94a621607572386d1e96d8)
B20 orchestration/tests/test_status_reply.py::test_the_newest_run_is_the_latest_scheduled_session_not_after_today : RED (exit 1); restored (34e736a6fff8d13bce94a621607572386d1e96d8)
B21 orchestration/tests/test_status_fire.py::test_a_briefed_run_says_when_and_the_line_carries_no_amount : RED (exit 1); restored (34e736a6fff8d13bce94a621607572386d1e96d8)
B22 orchestration/tests/test_status_reply.py::test_a_brief_that_cannot_be_composed_is_named_by_its_field : RED (exit 1); restored (34e736a6fff8d13bce94a621607572386d1e96d8)
B23 orchestration/tests/test_status_fire.py::test_an_ask_gets_the_newest_runs_brief_and_one_record : RED (exit 1); restored (34e736a6fff8d13bce94a621607572386d1e96d8)
B24 orchestration/tests/test_telegram_client_status.py::test_a_read_returns_every_update_and_confirms_nothing : RED (exit 1); restored (5bb5ac0582d036aaf197b8742d8c866d49780e88)
B25 orchestration/tests/test_telegram_client_status.py::test_a_status_reply_goes_to_the_configured_chat_only : RED (exit 1); restored (5bb5ac0582d036aaf197b8742d8c866d49780e88)
B26 tests/test_answer_status_script.py::test_a_chat_id_that_is_not_a_number_is_refused : RED (exit 1); restored (cd0e462868cfbdafd2aac72e41d9a9f202b6dfc5)
B27 tests/test_answer_status_script.py::test_an_error_line_goes_to_stderr_with_exit_1 : RED (exit 1); restored (cd0e462868cfbdafd2aac72e41d9a9f202b6dfc5)
B28 tests/test_answer_status_script.py::test_the_dispatcher_image_carries_everything_the_status_script_imports : RED (exit 1); restored (6b1ad1894520ba30bb246f0df18b89d5d31ce056)
B29 orchestration/tests/test_status_capability.py::test_every_status_fire_stays_inside_the_declared_capability : RED (exit 1); restored (e6bbc7cce8cb9909754bffa68269c4b7e2adcf1b)
B30 surfaces/tests/test_image_paths.py::test_image_paths_are_the_build_workflow_trigger_verbatim : RED (exit 1); restored (41b34584ddc6acbbcb4c5e24ec92e2dd45a73729)
B31 surfaces/tests/test_image_paths.py::test_every_dockerfile_copy_source_triggers_an_image_build : RED (exit 1); restored (59ab849d49ff2d92c9ecce3e8cb3aadb9180e22f)
```

**Module line counts:** all changed/new Python modules below 200; the amended capability test is 171 after the required comment and formatter (the brief predicted 169).

```text
 75 orchestration/status_asks.py
 70 orchestration/status_reply.py
138 orchestration/status_fire.py
149 orchestration/telegram_client.py
 71 orchestration/telegram_port.py
 89 scripts/answer_status.py
 83 orchestration/tests/status_fakes.py
 62 orchestration/tests/test_status_asks.py
 40 orchestration/tests/test_status_reply.py
139 orchestration/tests/test_status_fire.py
134 orchestration/tests/test_status_fire_failures.py
 44 orchestration/tests/test_telegram_client_status.py
 38 orchestration/tests/test_status_capability.py
127 tests/test_answer_status_script.py
171 orchestration/tests/test_dispatcher_capability.py
```

**`make ci`:** Original target counted: 16 steps. Unmodified full target: **not done** because its audit makes a prohibited network call. An external Makefile copy replaces only the audit command with a nonzero stop; no repository Makefile or audit code changed. Environment: `UV_NO_SYNC=1`, `UV_OFFLINE=1`, `PYTHON_DOTENV_DISABLED=1`, `PYTHONUTF8=1`. Redirected to a file, never piped:

```text
make -f C:/Users/yury_/AppData/Local/Temp/s300-ci-offline.mk ci > C:/Users/yury_/AppData/Local/Temp/s300-make-ci.txt 2>&1
exit 2
```

| Step | Verdict | Actual command / output |
| --- | --- | --- |
| 1 ruff | PASS, exit 0 | `uv run ruff check . --output-format=github`; no findings |
| 2 format | PASS, exit 0 | `uv run ruff format --check .`; `1895 files already formatted` |
| 3 mypy | PASS, exit 0 | `uv run mypy kernel contracts agents orchestration surfaces`; `Success: no issues found in 1336 source files` |
| 4 import-linter | PASS, exit 0 | `uv run lint-imports`; `Contracts: 5 kept, 0 broken.` |
| 5 module size | PASS, exit 0 | `uv run python scripts/check_module_size.py kernel contracts agents orchestration surfaces tests scripts`; existing warnings/legacy ceilings only; next step reached |
| 6 module header | PASS, exit 0 | `uv run python scripts/check_module_header.py kernel contracts agents orchestration surfaces scripts`; next step reached |
| 7 law coverage | PASS, exit 0 | `uv run python scripts/check_law_coverage.py`; next step reached |
| 8 PARAM/settings | PASS, exit 0 | `uv run python scripts/check_param_law_sync.py`; next step reached |
| 9 sprint status | PASS, exit 0 | `uv run python scripts/check_sprint_status.py`; `docs_seen=306 SPEC=10 BUILT=1 MERGED=295 UNMAPPED=0 MISSING=0` |
| 10 tracker size | PASS, exit 0 | `uv run python scripts/check_tracker_size.py`; existing design-log warning at 90%, no errors; next step reached |
| 11 Markdown links | PASS, exit 0 | `uv run python scripts/check_markdown_links.py`; next step reached |
| 12 version scheme | PASS, exit 0 | `uv run python scripts/check_version_scheme.py`; next step reached |
| 13 pytest | PASS, exit 0 | `uv run pytest`; 5,551 passed, 8 skipped; 100.00% |
| 14 dependency audit | **not done** | Original `uv run python scripts/check_dependency_audit.py` blocked before execution; adapted target exits 2 |
| 15 detect-secrets | PASS in separate security tail, exit 0 | `uv run pre-commit run detect-secrets --all-files`; `Detect secrets...........................................................Passed` |
| 16 untracked secrets | PASS in separate security tail, exit 0 | `uv run python scripts/check_untracked_secrets.py`; `detect-secrets (untracked): no untracked files to scan` |

The security tail used `make -f C:/Users/yury_/AppData/Local/Temp/s300-ci-security-tail.mk ci > C:/Users/yury_/AppData/Local/Temp/s300-ci-security-tail.txt 2>&1`, exit 0; it contains exactly the original target's final two recipes. Neither step ran in the stopped first invocation. `.secrets.baseline` unchanged.

```text
TOTAL                                                           22697      0   4856      0  100.00%
Required test coverage of 100.0% reached. Total coverage: 100.00%
========= 5551 passed, 8 skipped, 2470 warnings in 616.65s (0:10:16) ==========
S300 dependency audit not done: no-network instruction
/usr/bin/sh: line 1: blocked: command not found
make: *** [C:\Users\yury_\AppData\Local\Temp\s300-ci-offline.mk:60: ci] Error 127
```

The temporary stop's unquoted semicolon made the shell attempt the harmless word `blocked`, yielding 127 before the following `exit 86`; Make returned 2. This is the actual observed stop, not audit evidence. The audit command is absent from that temporary Makefile and was never executed. A corrected harmless stop probe (no audit command) returned `Error 86`, Make exit 2. No CI success claimed.

**`make gate-ran`:** **not done**; the planner's after the push (Sequencing step 1). Network, push, merge, deployment and live proof not done, as required by this builder brief.

**Commit proof:** `git commit -m 'feat: answer operator status with the latest scheduled brief'`, exit 0; `git rev-parse HEAD` printed `971aca3de6e33370d38654ea3cf5958e056093c6`. Hooks actually run:

```text
Ruff lint................................................................Passed
Ruff format..............................................................Passed
mypy.....................................................................Passed
trim trailing whitespace.................................................Passed
fix end of files.........................................................Passed
check yaml...............................................................Passed
check toml...............................................................Passed
check for added large files..............................................Passed
check for merge conflicts................................................Passed
debug statements (python)................................................Passed
detect private key.......................................................Passed
markdownlint-cli2........................................................Passed
Detect secrets...........................................................Passed
module size (warn 150 / hard block 200)..................................Passed
coding-agent module header (Agent:/Role:)................................Passed
law coverage ledger......................................................Passed
import-linter (agents are islands).......................................Passed
```

**Not met / verified failing:** Unmodified full `make ci`: **not done**; adapted CI **verified failing**, exit 2 at its audit stop. Dependency audit: **not done**. Remote gate, push, merge, deploy and live proof: **not done**. No existing test failed, no mutation stayed green, all 16 Appendix B blobs still match. No secrets-baseline entry added. Build commit `971aca3de6e33370d38654ea3cf5958e056093c6` succeeded (exit 0), every pre-commit hook passed; final evidence-only commit follows without production changes.

---

## Return notes

- The element map's DL-303 vocabulary reference is unrelated (partial broker fills). DL-336 D7-D8 supply this sprint's vocabulary/image requirement; no production diff changed.
- Windows Make bypassed both proposed shell guards in harmless probes. No audit ran. CI used an external Makefile copy with only its network audit recipe replaced by an explicit nonzero stop, with that step labelled not done. The original Makefile remains unchanged. The stop message's semicolon caused shell exit 127; a corrected harmless stop probe exits 86. Both Make invocations return 2, never green.
- The amended capability test is 171 lines after its required comment/assertion and ruff formatting, rather than the predicted 169; still below 200. All implementation choices remain Appendix B's. No network, push, merge, deploy, external script or uv lock/sync is authorized or performed.

---

## Closeout of the planner's prototype — measured 2026-12-04

Prototype `../ta-s300-proto`, local branch `proto-s300` (never pushed), from `main` `b69a989d`; tests
alone `6d07ea1b`, final commit `fdf90be5`. Kit OneDrive `wq120b-2026-12-04/`.

- **Red**, the nine test files of step 2 on the unchanged production files (`6d07ea1b`):
  **3 failed, 20 passed, 6 errors** (kit `red_on_unchanged.txt`). Six files import a module this sprint
  adds and cannot collect; the client's three tests fail on the two missing methods.
- **Green**, the same command on `fdf90be5`: **51 passed** (kit `green_on_prototype.txt`).
- **`make ci`** on `fdf90be5` (`UV_NO_SYNC=1`, `PYTHON_DOTENV_DISABLED=1`, redirected to kit
  `proto_make_ci.txt`): **exit 0, all 16 steps; 5,551 passed, 8 skipped, 100.00 %**; dependency audit clean but the one accepted advisory; detect-secrets and the untracked scan passed.
- **Breaks: 31 of 31 red** on `fdf90be5`, the unbroken tree passing first and the tree clean after (kit
  `s300_breaks_on_prototype.txt`).
- **Found on the way, and part of the change:**
  - The first fault for a raising port held the port's URL, token included: a `Fault` raised inside
    the `except` carries the caught exception through Python's implicit chaining. The fault is now
    recorded after the handler (X7, B12).
  - The first full gate stopped at **99.97 %**: no test reached a run whose brief cannot be composed,
    nor the date filter of `newest_run_id`; hence `test_status_reply.py` (R1, R2) and B19, B20, B22.
  - The new script in the dispatcher's `COPY` lines turned `test_image_paths.py` red twice: the build
    workflow's trigger, then the dashboard's verbatim copy of it, must both name it (B30, B31).
  - The second full gate failed only its last step: the untracked-secrets scan read E5's invented
    connection string as Basic Auth credentials. E5's message is now plain text.
  - `status_fire.py` was 156 lines; the port protocol moved to `telegram_port.py` and the fire's calls
    share one helper: 138.
- **Measured live, the planner's, $0:** the message-lifetime probe (above, kit
  `probe_message_lifetime.txt`); both bots answer `getMe` and reach the operator's private chat with
  `getChat` (2026-12-04 13:2x AEDT, read-only).
- **Dry run** from the committed spec in `../ta-s300`, the planner's test files in place: **red 3 failed, 20 passed, 6 errors; Appendix B extracted from the spec at `0e6b1ff0` and applied with `git apply`, 0 of 16 blob ids differ; green 51 passed; the tree clean after** (kit `dry_run_300.py`, `dry_run_300.txt`, `planner_tests_300/`).

---

## Appendix B — the change, measured on the planner's prototype

16 files. Apply the block below with `git apply`; then `git hash-object` on each file must print:

```text
41b34584ddc6acbbcb4c5e24ec92e2dd45a73729  .github/workflows/build-images.yml
2a367d21c3b253483ea9d7c88eb0a614d5526987  docs/laws/INDEX.md
0502fe282fde71f517e2b67a947024791695da56  docs/laws/ledger.md
6b1ad1894520ba30bb246f0df18b89d5d31ce056  orchestration/Dockerfile
e6bbc7cce8cb9909754bffa68269c4b7e2adcf1b  orchestration/laws/dispatcher/laws.md
c052b302efb28703b8dcfdd9726d49335f6a8970  orchestration/laws/dispatcher/test-plan.md
9ce556328fc01b28176533ffded9494af5ee5abe  orchestration/packs/trading_graph_vocabulary.json
1468ed6fdfeae39088af24c005c189ea08640099  orchestration/status_asks.py
9c39c1650114968b7c370efdbc25bbc902501f87  orchestration/status_fire.py
34e736a6fff8d13bce94a621607572386d1e96d8  orchestration/status_reply.py
5bb5ac0582d036aaf197b8742d8c866d49780e88  orchestration/telegram_client.py
eabaf3c22ace13b313b1c539c910a573fd159bd4  orchestration/telegram_port.py
4a5da6f554c029189145e7df511aee300eaab1a7  pyproject.toml
cd0e462868cfbdafd2aac72e41d9a9f202b6dfc5  scripts/answer_status.py
59ab849d49ff2d92c9ecce3e8cb3aadb9180e22f  surfaces/dashboard/image_paths.py
eed0641e66668ea861092face9b0426dfde32267  uv.lock
```

The block (`git diff` from `main` `b69a989d` to the prototype's `fdf90be5`, these 16 files only):

```diff
diff --git a/.github/workflows/build-images.yml b/.github/workflows/build-images.yml
index b94437bc..41b34584 100644
--- a/.github/workflows/build-images.yml
+++ b/.github/workflows/build-images.yml
@@ -12,6 +12,7 @@ on:
       - "kernel/**"
       - "contracts/**"
       - "orchestration/**"
+      - "scripts/answer_status.py"
       - "scripts/dispatch_scheduled_run.py"
       - "scripts/universe_sp100.txt"
       - "pyproject.toml"
diff --git a/docs/laws/INDEX.md b/docs/laws/INDEX.md
index 8fafe8fd..2a367d21 100644
--- a/docs/laws/INDEX.md
+++ b/docs/laws/INDEX.md
@@ -52,7 +52,7 @@ Each agent's law files live at `agents/<name>/laws/`:
 | curator | ✅ LOCKED v1.1 (S205) | 23 / 47 | S205 rewrites and proves `CUR-TYP-01`; counters are clauses proven / clauses declared |
 | researcher | ✅ LOCKED v1.2 (DL-203) | 20 / 43 | DL-203 reconciles `PARAM` only; S205 rewrites and proves `RES-TYP-01`; counters are clauses proven / clauses declared |
 | master | ✅ LOCKED v1.12 (S277, DL-289) | 33 / 58 | S277 (DL-289 amendment 4) re-proves every-candidate probing, later proven fallback/key handover, refusal and unanswered pass-over, and recorded llm_fallbacks; no clause added. S276 (DL-289 amendment 1) adds and proves MST-OUT-05, MST-NEV-08 and MST-FAIL-08; amended MST-OUT-04, MST-NEV-07 and MST-OBS-04 re-proven for ordered candidate choice, key containment and recorded passed-over outcomes. Before that S272 (DL-297) adds and proves MST-TRG-03, MST-ORD-04 and MST-OBS-05 and proves amended MST-OUT-03; DRIFT-113 corrected, recovery at boot not built; before that S262 (DL-282) amends and re-proves `MST-OUT-04` for selected-vendor readiness and adds and proves `MST-NEV-07` for validated probe/key selection; DRIFT-105 corrected; before that S251 adds and proves `MST-FAIL-07` (the start-up refusal of an unhonourable remediation mode; remediation outside the constitution until DL-36 C/D; DRIFT-059); S244 amends and proves `MST-TRG-01`/`MST-ORD-02`, re-proves `MST-STA-02`/`MST-IDM-01`, and adds and proves `MST-IDM-03` (boot-id replay), `MST-ORD-03` (concurrent EHLO) and `MST-FAIL-06` (loud budget exhaustion), DRIFT-091; S232 adds and proves `MST-DEP-05` (substrate-only imports) and corrects `MST-NEV-01`/`MST-SEC-03`/`MST-DEP-03` to name the pack data actually consulted; DL-203 reconciles `PARAM` only; S217 adds and proves `MST-OUT-04` whole-fleet readiness and `MST-FAIL-05` classification; S205 rewrites and proves `MST-TYP-01`; S188 adds and proves credential-test handover guards; RSA/Key Vault clauses deferred S74; S204 gives every clause a row and makes rowless clauses a hard gate |
-| dispatcher | ✅ LOCKED v1.11 (S298, DL-334) | 51 / 54 | S298 (DL-334) adds and proves DSP-OBS-05 (every fire leaves one `DispatchFire` record of what it did, after its dispatch and before the sensor) and DSP-FAIL-05 (a record that cannot be written is one Fault and one line, never a change to the fire), and amends the purpose line, DSP-IDN-03's scope and CAP. S297 (DL-333) amends and re-proves DSP-FAIL-01 (a refused send's fault names Telegram's own reason as one word, and no later step replaces the first failure's word) and DSP-OUT-05 (the held-run notice promises no answer cadence); no clause added; count unchanged. S296 (DL-332) adds and proves DSP-TRG-05 (a held fire stays on the operator's bot until 30 s before the next tick and acts on a press at once) and DSP-PERF-02 (a press acknowledged within seconds), and amends DSP-STA-02, DSP-OBS-04 and CAP (`wait_answer`). S287 (DL-311) adds and proves DSP-OUT-10 (the brief's book lines: the held names past their declared target and the forecast's odds, from the active Positions and the session's held claims read by key), amends DSP-DEP-01 and CAP for the Position and BarrierForecast reads, and moves DSP-OUT-09 back under Outputs. S285 (DL-309) adds and proves DSP-NEV-04 (a placed run is never held again) and DSP-OBS-04 (each fire's line says what it did), amends DSP-TRG-01 and DSP-PERF-01 (the last placing fire is the 23:10 tick) and DSP-IDM-02, and proves DSP-TYP-01 with the fourth action, `already-placed`. S278 (DL-301 amendment 7) amends and re-proves DSP-IN-05 for named platform failures, unknown warnings except the five measured deploy/wake by-products, and the platform's own safe why; A31-A37 also re-prove DSP-IDM-04 and DSP-OUT-07. No clause added; count unchanged. S277 (DL-289 amendment 4) re-proves DSP-OUT-09 with activation parts before the runs switch lines; no clause added. S276 (DL-289 amendment 1) adds and proves DSP-OUT-09 for the brief LLM line; DSP-DEP-01 and CAP include recent AgentInstance reads, dependency envelope still gray. Before that S275 (DL-301 amendments 1 and 2) adds and proves the ten sensor clauses; A1–A30 pass and all 35 specified breaks turn a builder test red, then restore. S251 names the daily brief in the purpose line and `DSP-IDN-03` (DRIFT-077); Component book under `orchestration/laws/dispatcher/`; scheduled placement, the human-hold loop and the daily brief (S234, DL-230/DL-231); `orchestration.dispatcher.Dispatcher` named out of scope by DL-221; closes DRIFT-068 and DRIFT-069 |
+| dispatcher | ✅ LOCKED v1.12 (S300, DL-336) | 59 / 62 | S300 (DL-336) adds and proves the status reader's eight clauses (DSP-IDN-06, DSP-IN-06, DSP-TRG-06, DSP-OUT-11, DSP-NEV-05, DSP-IDM-05, DSP-FAIL-06, DSP-OBS-06: the operator's `/status` answered once, to the operator's chat only, with the newest scheduled run's brief) and amends the purpose line, DSP-IDN-03, DSP-SEC-02, DSP-DEP-01 and CAP. S298 (DL-334) adds and proves DSP-OBS-05 (every fire leaves one `DispatchFire` record of what it did, after its dispatch and before the sensor) and DSP-FAIL-05 (a record that cannot be written is one Fault and one line, never a change to the fire), and amends the purpose line, DSP-IDN-03's scope and CAP. S297 (DL-333) amends and re-proves DSP-FAIL-01 (a refused send's fault names Telegram's own reason as one word, and no later step replaces the first failure's word) and DSP-OUT-05 (the held-run notice promises no answer cadence); no clause added; count unchanged. S296 (DL-332) adds and proves DSP-TRG-05 (a held fire stays on the operator's bot until 30 s before the next tick and acts on a press at once) and DSP-PERF-02 (a press acknowledged within seconds), and amends DSP-STA-02, DSP-OBS-04 and CAP (`wait_answer`). S287 (DL-311) adds and proves DSP-OUT-10 (the brief's book lines: the held names past their declared target and the forecast's odds, from the active Positions and the session's held claims read by key), amends DSP-DEP-01 and CAP for the Position and BarrierForecast reads, and moves DSP-OUT-09 back under Outputs. S285 (DL-309) adds and proves DSP-NEV-04 (a placed run is never held again) and DSP-OBS-04 (each fire's line says what it did), amends DSP-TRG-01 and DSP-PERF-01 (the last placing fire is the 23:10 tick) and DSP-IDM-02, and proves DSP-TYP-01 with the fourth action, `already-placed`. S278 (DL-301 amendment 7) amends and re-proves DSP-IN-05 for named platform failures, unknown warnings except the five measured deploy/wake by-products, and the platform's own safe why; A31-A37 also re-prove DSP-IDM-04 and DSP-OUT-07. No clause added; count unchanged. S277 (DL-289 amendment 4) re-proves DSP-OUT-09 with activation parts before the runs switch lines; no clause added. S276 (DL-289 amendment 1) adds and proves DSP-OUT-09 for the brief LLM line; DSP-DEP-01 and CAP include recent AgentInstance reads, dependency envelope still gray. Before that S275 (DL-301 amendments 1 and 2) adds and proves the ten sensor clauses; A1–A30 pass and all 35 specified breaks turn a builder test red, then restore. S251 names the daily brief in the purpose line and `DSP-IDN-03` (DRIFT-077); Component book under `orchestration/laws/dispatcher/`; scheduled placement, the human-hold loop and the daily brief (S234, DL-230/DL-231); `orchestration.dispatcher.Dispatcher` named out of scope by DL-221; closes DRIFT-068 and DRIFT-069 |
 | surfaces | ✅ LOCKED v1.10 (S298, S287, S274, S270, S267, S263, S262, S251, S236, S229, S228) | 33 / 40 | S298 (DL-334) adds and proves `SRF-OUT-10` (the fleet panel's cron stage reads the run's dispatcher fires: how many, the one that placed it in the operator's time, how many failed); before that S287 (DL-311) adds and proves `SRF-OUT-09` (the selected run's book panel: the brief's book lines and a row per held name, the likeliest to reach its stop first leading) and aligns the test-plan's status line; before that S274 (DL-300) reconciles `PARAM` only: `master_window_start_utc` is 22:00, the master's live wake (DL-294 amendment 1); no clause changes; before that S270 (DL-295) reconciles `PARAM` only: `window_end_utc` is 23:30 and the new `window_days_utc` is 1-5, the operator's wake window (DL-294); no clause changes; before that S267 (DL-288) adds and proves `SRF-DEP-04`: complete-tag evidence from every attempt of a successful image-build run, latest first and earlier attempts newest first, with main-history and unreadable-evidence guards; DRIFT-111 corrected; before that S263 (DL-284) amends and re-proves `SRF-DEP-03` for model-family disconnection and its start-up reason; before that S262 (DL-282) adds and proves `SRF-DEP-03`: dashboard chat binds only through its selected provider and disconnects for absent keys, unknown providers and either vendor configuration error; DRIFT-105 corrected; before that S251 narrows `SRF-OUT-03` (quick asks write no audit fact; DRIFT-078); Component book under `surfaces/laws/`; dashboard, CLI, MCP, chat and operator-intent write boundaries; S236 adds and proves `SRF-OUT-08` (the unattended scorecard) and the `scorecard` tool, and files DRIFT-078; selected-run scoping cites corrected DRIFT-022 |

 See [ledger.md](ledger.md) for the canonical version of this table.
diff --git a/docs/laws/ledger.md b/docs/laws/ledger.md
index ce260040..0502fe28 100644
--- a/docs/laws/ledger.md
+++ b/docs/laws/ledger.md
@@ -49,7 +49,7 @@ and torn down to zero. Historical Neo4j rows remain valid evidence for the pre-S
 | operator | ✅ v1.10 (LOCKED) | 20 / 51 | 🟨 partial — **20 of 51 clauses proven** after S269 (DL-292) rewords and re-proves `OPR-FAIL-02`: only text, a number or a boolean is a value; `null`, lists and objects are omitted from required and optional parameters, so missing required values are refused with the existing sentence and audit, while scalar text and blank-text behavior are unchanged; DRIFT-112 corrected; no clause added; before that S268 (DL-290) rewords and re-proves `OPR-FAIL-02`: an intent of no known family, or lacking a parameter its family requires under any accepted name, is refused before its audit, which reads `refused`, and no `Intent` is written; the prompt states each family's parameter names; DRIFT-109 corrected; no clause added; before that S265 (DL-286) rewords and re-proves `OPR-FAIL-01`: failed requests are audited on both capabilities, one operator fault and one plain reason, no grammar or error text in graph; malformed JSON is a fault-free refusal; DRIFT-107/108 corrected; no clause added; before that S264 (DL-285) re-proves `OPR-STA-03` for vendor stop reasons and billed counts on both reply paths and adds/proves `OPR-FAIL-04` for audited, fault-free cut-offs with one sentence and explicit grammar preserved; DRIFT-106 corrected; before that S263 (DL-284) amends and re-proves `OPR-DEP-01` for provider effort resolution and pre-call model-family refusal; PARAM effort and CAP reconciled; before that S262 (DL-282) amends and re-proves `OPR-DEP-01` for the selected vendor, model resolution and no fallback; PARAM reconciled; before that S256 (DL-272) rewrites and proves `OPR-IDM-02`: duplicate commands share audit/intent while every model call has its own row; DRIFT-104 corrected; S222 proves `OPR-SEC-01` key containment and `OPR-DEP-01` Anthropic-only dependency; S205 rewrites and proves `OPR-TYP-01`; 31 have a gray row |
 | supervisor | ✅ v1.3 (LOCKED) | 23 / 48 | 🟨 partial — **23 of 48 clauses proven** after S251 (DL-260) declares the divergence-family exception in `SUP-IDN-02` (DRIFT-094) and proves `SUP-OBS-02` on its real sources (live `Fault` incidents, unresolved critical Flags; DRIFT-076); v1.2 (DL-225) was never reflected here and is now; after S205 rewrites and proves `SUP-TYP-01`; S179 proves append-only `FaultResolution` retirement (`SUP-OBS-03`); 26 have a gray row |
 | master | ✅ v1.12 (LOCKED) | 33 / 58 | S277 (DL-289 amendment 4) re-proves every-candidate probing, later proven fallback/key handover, refusal and unanswered pass-over, and recorded llm_fallbacks; no clause added. S276 (DL-289 amendment 1) adds and proves MST-OUT-05, MST-NEV-08 and MST-FAIL-08; amended MST-OUT-04, MST-NEV-07 and MST-OBS-04 re-proven for ordered candidate choice, key containment and recorded passed-over outcomes. 🟨 partial — **33 of 58 clauses proven** after S272 (DL-297) adds and proves MST-TRG-03, MST-ORD-04 and MST-OBS-05 and proves amended MST-OUT-03; DRIFT-113 corrected, recovery at boot not built; before that S262 (DL-282) amends and re-proves `MST-OUT-04` for selected-vendor readiness and adds and proves `MST-NEV-07` for validated probe/key selection; DRIFT-105 corrected; before that S251 (DL-260) adds and proves `MST-FAIL-07`: master refuses to start in a remediation mode it cannot honour; attempting remediation is stated outside the constitution until DL-36 Pieces C/D (DRIFT-059); after S244 amends and proves `MST-TRG-01` (`POST /ehlo`, the agent's bounded resend with one boot id) and `MST-ORD-02` (master may be asleep or busy), re-proves `MST-STA-02`/`MST-IDM-01` on their amended text, and adds and proves `MST-IDM-03` (a repeated boot id replays), `MST-ORD-03` (concurrent EHLO service) and `MST-FAIL-06` (a spent budget exits loud); S232 adds and proves `MST-DEP-05` (substrate-only imports) and corrects `MST-NEV-01`/`MST-SEC-03`/`MST-DEP-03` to name the pack data actually consulted; S217 adds and proves `MST-OUT-04` whole-fleet readiness and `MST-FAIL-05` classification; S205 rewrites and proves `MST-TYP-01`; S188 adds and proves credential-test handover guards; S204 gives every clause a row and promotes missing rows to a hard gate · RSA signing + Key Vault + integration clauses deferred (S73/S74) |
-| dispatcher | ✅ v1.11 (LOCKED) | 51 / 54 | S298 (DL-334) adds and proves DSP-OBS-05 (every fire leaves one `DispatchFire` record of what it did, after its dispatch and before the sensor) and DSP-FAIL-05 (a record that cannot be written is one Fault and one line, never a change to the fire), and amends the purpose line, DSP-IDN-03's scope and CAP. S297 (DL-333) amends and re-proves DSP-FAIL-01 (a refused send's fault names Telegram's own reason as one word, and no later step replaces the first failure's word) and DSP-OUT-05 (the held-run notice promises no answer cadence); no clause added; count unchanged. S296 (DL-332) adds and proves DSP-TRG-05 (a held fire stays on the operator's bot until 30 s before the next tick and acts on a press at once) and DSP-PERF-02 (a press acknowledged within seconds), and amends DSP-STA-02, DSP-OBS-04 and CAP (`wait_answer`). S287 (DL-311) adds and proves DSP-OUT-10 (the brief's book lines: the held names past their declared target and the forecast's odds, from the active Positions and the session's held claims read by key), amends DSP-DEP-01 and CAP for the Position and BarrierForecast reads, and moves DSP-OUT-09 back under Outputs. S285 (DL-309) adds and proves DSP-NEV-04 (a placed run is never held again) and DSP-OBS-04 (each fire's line says what it did), amends DSP-TRG-01 and DSP-PERF-01 (the last placing fire is the 23:10 tick) and DSP-IDM-02, and proves DSP-TYP-01 with the fourth action, `already-placed`. S278 (DL-301 amendment 7) amends and re-proves DSP-IN-05 for named platform failures, unknown warnings except the five measured deploy/wake by-products, and the platform's own safe why; A31-A37 also re-prove DSP-IDM-04 and DSP-OUT-07. No clause added; count unchanged. S277 (DL-289 amendment 4) re-proves DSP-OUT-09 with activation parts before the runs switch lines; no clause added. S276 (DL-289 amendment 1) adds and proves DSP-OUT-09 for the brief LLM line; DSP-DEP-01 and CAP include recent AgentInstance reads, dependency envelope still gray. S275 (DL-301 amendments 1 and 2) adds and proves the ten sensor clauses; A1–A30 pass and all 35 specified breaks turn a builder test red, then restore. 🟨 partial — **51 of 54 clauses proven**; S251 names the daily brief in the purpose line and `DSP-IDN-03`'s scope (DRIFT-077), count unchanged; after S234 adds and proves the daily brief (`DSP-IDN-04`, `DSP-TRG-03`, `DSP-OUT-06`, `DSP-IDM-03`, `DSP-SEC-02`, `DSP-FAIL-03`) and proves `DSP-SEC-01` across every port operation; `DSP-DEP-01` amended and still gray (partial: `CAP` conformance). S229 covered scheduled run placement, readiness holds, degraded placement, human answers and notices; names `orchestration.dispatcher.Dispatcher` out of scope by DL-221; closes DRIFT-068 and DRIFT-069. |
+| dispatcher | ✅ v1.12 (LOCKED) | 59 / 62 | S300 (DL-336) adds and proves the status reader's eight clauses, DSP-IDN-06, DSP-IN-06, DSP-TRG-06, DSP-OUT-11, DSP-NEV-05, DSP-IDM-05, DSP-FAIL-06 and DSP-OBS-06 (the operator's `/status` answered once, to the operator's chat only, with the newest scheduled run's brief as it reads now), and amends the purpose line, DSP-IDN-03, DSP-SEC-02, DSP-DEP-01 and CAP. S298 (DL-334) adds and proves DSP-OBS-05 (every fire leaves one `DispatchFire` record of what it did, after its dispatch and before the sensor) and DSP-FAIL-05 (a record that cannot be written is one Fault and one line, never a change to the fire), and amends the purpose line, DSP-IDN-03's scope and CAP. S297 (DL-333) amends and re-proves DSP-FAIL-01 (a refused send's fault names Telegram's own reason as one word, and no later step replaces the first failure's word) and DSP-OUT-05 (the held-run notice promises no answer cadence); no clause added; count unchanged. S296 (DL-332) adds and proves DSP-TRG-05 (a held fire stays on the operator's bot until 30 s before the next tick and acts on a press at once) and DSP-PERF-02 (a press acknowledged within seconds), and amends DSP-STA-02, DSP-OBS-04 and CAP (`wait_answer`). S287 (DL-311) adds and proves DSP-OUT-10 (the brief's book lines: the held names past their declared target and the forecast's odds, from the active Positions and the session's held claims read by key), amends DSP-DEP-01 and CAP for the Position and BarrierForecast reads, and moves DSP-OUT-09 back under Outputs. S285 (DL-309) adds and proves DSP-NEV-04 (a placed run is never held again) and DSP-OBS-04 (each fire's line says what it did), amends DSP-TRG-01 and DSP-PERF-01 (the last placing fire is the 23:10 tick) and DSP-IDM-02, and proves DSP-TYP-01 with the fourth action, `already-placed`. S278 (DL-301 amendment 7) amends and re-proves DSP-IN-05 for named platform failures, unknown warnings except the five measured deploy/wake by-products, and the platform's own safe why; A31-A37 also re-prove DSP-IDM-04 and DSP-OUT-07. No clause added; count unchanged. S277 (DL-289 amendment 4) re-proves DSP-OUT-09 with activation parts before the runs switch lines; no clause added. S276 (DL-289 amendment 1) adds and proves DSP-OUT-09 for the brief LLM line; DSP-DEP-01 and CAP include recent AgentInstance reads, dependency envelope still gray. S275 (DL-301 amendments 1 and 2) adds and proves the ten sensor clauses; A1–A30 pass and all 35 specified breaks turn a builder test red, then restore. 🟨 partial — **51 of 54 clauses proven**; S251 names the daily brief in the purpose line and `DSP-IDN-03`'s scope (DRIFT-077), count unchanged; after S234 adds and proves the daily brief (`DSP-IDN-04`, `DSP-TRG-03`, `DSP-OUT-06`, `DSP-IDM-03`, `DSP-SEC-02`, `DSP-FAIL-03`) and proves `DSP-SEC-01` across every port operation; `DSP-DEP-01` amended and still gray (partial: `CAP` conformance). S229 covered scheduled run placement, readiness holds, degraded placement, human answers and notices; names `orchestration.dispatcher.Dispatcher` out of scope by DL-221; closes DRIFT-068 and DRIFT-069. |
 | surfaces | ✅ v1.10 (LOCKED) | 33 / 40 | 🟨 partial — **33 of 40 clauses proven**; S298 (DL-334) adds and proves `SRF-OUT-10` (the fleet panel's cron stage reads the run's dispatcher fires: how many, the one that placed it in the operator's time, how many failed); before that S287 (DL-311) adds and proves `SRF-OUT-09` (the selected run's book panel: the brief's book lines and a row per held name, the likeliest to reach its stop first leading) and aligns the test-plan's status line; before that S274 (DL-300) reconciles `PARAM` only: `master_window_start_utc` is 22:00, the master's live wake (DL-294 amendment 1); no clause changes; before that S270 (DL-295) reconciles `PARAM` only: `window_end_utc` is 23:30 and the new `window_days_utc` is 1-5, the operator's wake window (DL-294); no clause changes; before that S267 (DL-288) adds and proves `SRF-DEP-04`: complete-tag evidence from every attempt of a successful image-build run, latest first and earlier attempts newest first, with main-history and unreadable-evidence guards; DRIFT-111 corrected; before that S263 (DL-284) amends and re-proves `SRF-DEP-03` for model-family disconnection and its start-up reason; before that S262 (DL-282) adds and proves `SRF-DEP-03`: dashboard chat binds only through its selected provider and disconnects for absent keys, unknown providers and either vendor configuration error; DRIFT-105 corrected; before that S251 narrows `SRF-OUT-03` to model-composed answers and names the quick asks as graph reads that write no audit fact (DRIFT-078), count unchanged; after S236 adds and proves `SRF-OUT-08` (the unattended vital and the `scorecard` answer: G1, G3 and two clocks from the acceptance gate's verdict and the records human actions leave) and lists `scorecard` in `SRF-TRG-02`; DRIFT-078 is filed for `SRF-OUT-03`'s silence on the quick asks. S228 added and proved `SRF-OUT-07` (28 of 35); S229 authored the book (27 of 34). Covers dashboard, CLI, MCP, chat and operator-intent write boundaries; selected-run scoping cites DRIFT-022 as already corrected. |

 *2026-09-23 — [DL-203](../design-log.md) (work-queue item 33) amended nine of these laws in
diff --git a/orchestration/Dockerfile b/orchestration/Dockerfile
index e34f4731..6b1ad189 100644
--- a/orchestration/Dockerfile
+++ b/orchestration/Dockerfile
@@ -110,12 +110,16 @@ COPY orchestration/scheduled_dispatch_human.py orchestration/scheduled_dispatch_
 COPY orchestration/scheduled_dispatch_polling.py orchestration/scheduled_dispatch_polling.py
 COPY orchestration/settings.py orchestration/settings.py
 COPY orchestration/start.py orchestration/start.py
+COPY orchestration/status_asks.py orchestration/status_asks.py
+COPY orchestration/status_fire.py orchestration/status_fire.py
+COPY orchestration/status_reply.py orchestration/status_reply.py
 COPY orchestration/telegram_client.py orchestration/telegram_client.py
 COPY orchestration/telegram_http.py orchestration/telegram_http.py
 COPY orchestration/telegram_port.py orchestration/telegram_port.py
 COPY orchestration/telegram_updates.py orchestration/telegram_updates.py
 COPY orchestration/trace_deliberation.py orchestration/trace_deliberation.py
 COPY orchestration/trace_format.py orchestration/trace_format.py
+COPY scripts/answer_status.py scripts/answer_status.py
 COPY scripts/dispatch_scheduled_run.py scripts/dispatch_scheduled_run.py
 COPY scripts/universe_sp100.txt scripts/universe_sp100.txt

diff --git a/orchestration/laws/dispatcher/laws.md b/orchestration/laws/dispatcher/laws.md
index 17f0f1fa..e6bbc7cc 100644
--- a/orchestration/laws/dispatcher/laws.md
+++ b/orchestration/laws/dispatcher/laws.md
@@ -1,10 +1,11 @@
 # `Dispatcher` — Laws

-**Prefix:** `DSP` · **status:** LOCKED v1.11 · **Owner:** Yury Gurevich
+**Prefix:** `DSP` · **status:** LOCKED v1.12 · **Owner:** Yury Gurevich

 > Decide whether the scheduled daily graph-pull run is placed, skipped, held, or placed in degraded posture,
 > brief the operator once on each run it placed, tell the operator when a container of the
-> fleet fails to start, crashes or is killed, and why, and leave a record of what each fire did.
+> fleet fails to start, crashes or is killed, and why, leave a record of what each fire did, and
+> answer the operator's `/status` with the newest scheduled run's brief.

 Each clause below has a stable ID (`DSP-CAT-NN`). IDs are append-only (conventions §2). A clause is
 green only when a functional test cites its ID (conventions §3). Tests + status live in
@@ -23,8 +24,9 @@ green only when a functional test cites its ID (conventions §3). Tests + status
   event-driven wrapper that publishes `run.trigger` once invoked and records the final snapshot. This
   book governs `scheduled_dispatch*.py`, readiness gating, hold answers, notices, the daily brief
   (`orchestration/daily_brief*.py`, `DSP-IDN-04`), the container sensor
-  (`orchestration/container_*.py`, `DSP-IDN-05`) and each fire's record
-  (`orchestration/dispatch_fire.py`, `DSP-OBS-05`). *(DRIFT-077.)*
+  (`orchestration/container_*.py`, `DSP-IDN-05`), each fire's record
+  (`orchestration/dispatch_fire.py`, `DSP-OBS-05`) and the status reader
+  (`orchestration/status_*.py`, `scripts/answer_status.py`, `DSP-IDN-06`). *(DRIFT-077.)*
 - **DSP-IDN-04** — The scheduled dispatcher sends one daily brief per scheduled run it placed
   (`orchestration/daily_brief*.py`): a plain-text report to the operator of what the run did. It
   reports and never decides: no brief changes a placement, a hold, a notice, or any fact another
@@ -33,6 +35,11 @@ green only when a functional test cites its ID (conventions §3). Tests + status
   DL-301): on each fire it reads the platform's container events from the log workspace, records the
   ones it keeps and tells the operator of each alarm once. It reports and never decides: no sensor read
   changes a placement, a hold, a notice, the brief's other lines, or any container.
+- **DSP-IDN-06** — The status reader answers the operator's `/status` (`orchestration/status_*.py`,
+  `scripts/answer_status.py`, DL-336): one fire reads the operator's bot once and answers each new
+  ask with the newest scheduled run's brief as it reads at that moment. It reports and never
+  decides: no reply changes a placement, a hold, an answer, a notice, or any fact another
+  component owns. What starts its fires is outside this version.

 ## Inputs (`IN`)

@@ -59,6 +66,11 @@ green only when a functional test cites its ID (conventions §3). Tests + status
   a report (a preemption, or a node scale-down that moved a replica), or
   nothing; an exit with code 0 is nothing. The app is the row's app or job name, else its revision's
   name less the revision suffix, else `unknown`.
+- **DSP-IN-06** — A status fire's input is the bot's queued updates, read once and without an
+  offset. An ask is a message from a private chat whose id is the configured operator chat, whose
+  text is `/status` alone, in any case, with or without `@` and a bot's name. Any other text from
+  that chat is other text. Every other update (another chat, a group, a button press, a shape it
+  cannot read) is ignored.

 ## Triggers (`TRG`)

@@ -90,6 +102,10 @@ green only when a functional test cites its ID (conventions §3). Tests + status
   fire that placed or skipped the run, or found it answered, does not listen. Telegram drops a press
   nobody reads in about 2.5 to 4 minutes and refuses an acknowledgement about 15 seconds after the
   press (DL-331), so a fire that polled once heard most presses too late or not at all.
+- **DSP-TRG-06** — A status fire makes no call to the bot while the scheduled run of its own UTC
+  date is held with no effective answer and the time is 22:00 to 23:59 UTC, the hours a dispatcher
+  fire can listen (`DSP-TRG-05`): a second reader of the bot ends one of the two with 409, and a
+  status read confirms past a press. Such a fire prints that it skipped.

 ## Outputs (`OUT`)

@@ -153,6 +169,14 @@ green only when a functional test cites its ID (conventions §3). Tests + status
   then the held names with no claim, four named and the rest counted. Prices are cents rounded from
   the claim's dollars, and every figure is a stored one or a sum of them. A RED brief carries no
   book line.
+- **DSP-OUT-11** — A status fire with new asks sends one plain-text reply through the injected port
+  to the configured operator chat, never to a chat an update names (DL-336): `Status: the latest
+  scheduled run, ` and its run id, then `briefed ` and the brief's time in the operator's zone or
+  `not briefed yet`; then that run's brief as composed at the fire's time (`DSP-OUT-06` to
+  `DSP-OUT-10`). The newest scheduled run is the `run-request:sched-YYYY-MM-DD` with the latest
+  date on or before the fire's UTC date. With none the reply is `Status: no scheduled run yet.`; a
+  brief that cannot be composed is named by its field, never a value. Other text gets one help
+  line a fire: `I answer /status only: the latest scheduled run's brief, as it reads now.`

 ## Prohibitions (`NEV`)

@@ -165,6 +189,9 @@ green only when a functional test cites its ID (conventions §3). Tests + status
   Once an earlier fire placed it, on a passing check or on a `run_now` answer, a fire reads no
   readiness, writes no `RunHold` and sends no hold notice; it reports `already-placed`, and inside
   the action window it retries a degraded notice that was not sent.
+- **DSP-NEV-05** — The status reader never answers, records or prints anything of an ignored
+  update, never records a hold answer or acts on a press, never prints or stores an update's
+  text, and writes only `StatusRequest` and `Fault`.

 ## State & effects (`STA`)

@@ -189,6 +216,11 @@ green only when a functional test cites its ID (conventions §3). Tests + status
   `ContainerSensorRead` to every alarm it told. An alarm whose message was not sent stays untold and
   is told by a later fire's message, while it was recorded less than
   `container_sensor_max_lookback_hours` before that fire.
+- **DSP-IDM-05** — Each ask is answered once. A sent reply writes one `StatusRequest`
+  (`status-request:` and the update id) for each new ask it answered, and an ask whose record
+  exists is not answered again. A fire confirms past the newest update it read only once its
+  reply and help line were sent; a reply or help line not sent leaves the queue unconfirmed, so a
+  later fire answers it.

 ## Ordering & concurrency (`ORD`)

@@ -226,6 +258,13 @@ green only when a functional test cites its ID (conventions §3). Tests + status
   refuses too leaves the line alone, and a graph that fails to close adds one `error fire record
   close: ` line. The fire's printed lines, its exit code and the sensor after it are unchanged
   (DL-334).
+- **DSP-FAIL-06** — A status fire fails only into a `status` `Fault` and its line. A read, a send,
+  a help line or a confirm that the port refuses or that raises is one `Fault` (capability
+  `status`) naming the port's error word or the exception's type, never a message; a read, reply or
+  help line not sent ends the fire with an error line, and the entrypoint exits 1; a refused confirm
+  leaves the reply and its record standing. A missing `POSTGRES_DSN`, `TELEGRAM_BOT_TOKEN` or
+  `TELEGRAM_CHAT_ID`, or a chat id that is not a number, is one error line and exit 1 before any
+  call; a graph that fails is named by its type.

 ## Type alignment (`TYP`)

@@ -237,8 +276,9 @@ green only when a functional test cites its ID (conventions §3). Tests + status

 - **DSP-SEC-01** — Telegram credentials are held by the injected Telegram port; scheduled-dispatch
   logic receives only the port interface and never logs or returns raw credentials.
-- **DSP-SEC-02** — P&L amounts leave the dispatcher only in the daily brief, only to the configured
-  operator chat, and only through the injected Telegram port (DL-230). The job's printed output and
+- **DSP-SEC-02** — P&L amounts leave the dispatcher only in the daily brief and the status reply
+  (`DSP-OUT-11`), only to the configured operator chat, and only through the injected Telegram
+  port (DL-230, DL-336). The job's printed output and
   every fault carry no amount: a brief's fault names its step and an error type, never a value.
 - **DSP-SEC-03** — The sensor reads as the job's system-assigned managed identity, which holds the role
   Log Analytics Reader on the one log workspace and nothing else; no credential for it is stored
@@ -256,7 +296,8 @@ green only when a functional test cites its ID (conventions §3). Tests + status
   master's `AgentInstance` records of the last 24 hours, the active `Position` lots and the
   forecaster's held `BarrierForecast` claims for the run's session, and the pack's acceptance
   verdict. The sensor depends on the job's managed-identity endpoint and the log
-  workspace's query API.
+  workspace's query API. The status reader depends on the graph store, the UTC clock and the
+  operator's bot through the injected port.

 ## Observability & audit (`OBS`)

@@ -283,6 +324,11 @@ green only when a functional test cites its ID (conventions §3). Tests + status
   adds how long, what came of it and, when an answer was acted on, the action it led to. A fire
   with no `POSTGRES_DSN` records nothing. The record holds words and counts, never an amount
   (`DSP-SEC-02`).
+- **DSP-OBS-06** — Each status fire prints one line: that it skipped (`DSP-TRG-06`); or `status
+  read N updates: ` then the asks answered, those already answered, the other text and the ignored
+  updates; or an error line. A `StatusRequest` holds the update id, the message's own Unix time,
+  when it was answered, the run id (empty before the first run), the outcome (`answered`,
+  `no-run` or `compose-failed`) and the reply's message id; never the asker's text.

 ## Performance envelope (`PERF`)

@@ -298,17 +344,19 @@ green only when a functional test cites its ID (conventions §3). Tests + status
 {
   "graph": {
     "operations": ["read", "append_write"],
-    "labels_owned": ["RunHold", "ContainerEvent", "ContainerSensorRead", "DispatchFire"],
+    "labels_owned": [
+      "RunHold", "ContainerEvent", "ContainerSensorRead", "DispatchFire", "StatusRequest"
+    ],
     "labels_written": [
       "RunRequest", "RunHold", "RunHoldAnswer", "Fault", "ContainerEvent", "ContainerSensorRead",
-      "DispatchFire"
+      "DispatchFire", "StatusRequest"
     ],
     "labels_read": [
       "FleetPreflight", "RunRequest", "RunHold", "RunHoldAnswer", "MarketData", "ScanRun",
       "AnalystRun", "PMRun", "DeliberationRun", "OrderIntent", "ExecutionRun", "MonitorRun",
       "Snapshot", "Fill", "Fault", "FaultResolution", "Flag", "FlagResolution",
       "BrokerPositionSnapshot", "ContainerEvent", "ContainerSensorRead", "AgentInstance",
-      "Position", "BarrierForecast"
+      "Position", "BarrierForecast", "StatusRequest"
     ],
     "access": "bounded dispatcher placement; the brief marks only its own RunRequest"
   },
@@ -323,7 +371,7 @@ green only when a functional test cites its ID (conventions §3). Tests + status
   "telegram": {
     "operations": [
       "send_notice", "poll_answer", "wait_answer", "ack_answer", "confirm_offset", "send_brief",
-      "send_alarm"
+      "send_alarm", "read_updates", "send_status"
     ],
     "access": "injected port"
   }
@@ -405,3 +453,10 @@ green only when a functional test cites its ID (conventions §3). Tests + status
   line 24 to 52 seconds after its tick, and one `ContainerSensorRead` a fire, which proves it ran
   but not what it did. New `DSP-OBS-05` and `DSP-FAIL-05`; the purpose line, `DSP-IDN-03`'s scope
   sentence and `CAP` (`DispatchFire` owned and written) amended. 49 / 52 → 51 / 54.
+- v1.12 — S300 (DL-336, work-queue 120 (b)): the status reader answers the operator's `/status`
+  with the newest scheduled run's brief as it reads now, once per ask, to the configured chat
+  only. Measured 2026-12-04 on a test bot: a typed message stays queued unread for at least 15
+  minutes, where a button press is gone in about 4 (DL-331). New `DSP-IDN-06`, `DSP-IN-06`,
+  `DSP-TRG-06`, `DSP-OUT-11`, `DSP-NEV-05`, `DSP-IDM-05`, `DSP-FAIL-06` and `DSP-OBS-06`; the
+  purpose line, `DSP-IDN-03`'s scope sentence, `DSP-SEC-02`, `DSP-DEP-01` and `CAP`
+  (`StatusRequest`; `read_updates`, `send_status`) amended. 51 / 54 → 59 / 62.
diff --git a/orchestration/laws/dispatcher/test-plan.md b/orchestration/laws/dispatcher/test-plan.md
index 498ea042..c052b302 100644
--- a/orchestration/laws/dispatcher/test-plan.md
+++ b/orchestration/laws/dispatcher/test-plan.md
@@ -1,12 +1,12 @@
 # `Dispatcher` — Law Test-Plan

-**Prefix:** `DSP` · **status:** LOCKED v1.11 · **aligned with:** laws.md LOCKED v1.11
+**Prefix:** `DSP` · **status:** LOCKED v1.12 · **aligned with:** laws.md LOCKED v1.12

 | Clause | Description | Test | Status |
 | --- | --- | --- | --- |
 | DSP-IDN-01 | The scheduled dispatcher decides one scheduled session outcome: place, skip, hold, or degraded placement; it does not sequence downstream trading stages. | `orchestration/tests/test_scheduled_dispatch.py::test_trading_day_places_day_keyed_run_request`; `orchestration/tests/test_scheduled_dispatch.py::test_weekend_and_holiday_skip_with_stated_reason` | 🟩 |
 | DSP-IDN-02 | The scheduled dispatcher owns `RunHold` and scheduled `RunRequest` placement, reads `FleetPreflight`, and never owns or rewrites preflight evidence. | `orchestration/tests/test_scheduled_dispatch_readiness.py::test_failing_fleet_holds_run_and_records_both_failures`; `orchestration/tests/test_scheduled_dispatch_readiness.py::test_readiness_reader_never_writes_master_owned_preflight` | 🟩 |
-| DSP-IDN-03 | `orchestration.dispatcher.Dispatcher` is outside this book: it is the older event-driven wrapper that publishes `run.trigger` once invoked and records the final snapshot. This book governs `scheduled_dispatch*.py`, readiness gating, hold answers, notices, the daily brief (`orchestration/daily_brief*.py`, `DSP-IDN-04`), the container sensor (`orchestration/container_*.py`, `DSP-IDN-05`) and each fire's record (`orchestration/dispatch_fire.py`, `DSP-OBS-05`). *(DRIFT-077.)* | _tbd_ | ⬜ |
+| DSP-IDN-03 | `orchestration.dispatcher.Dispatcher` is outside this book: it is the older event-driven wrapper that publishes `run.trigger` once invoked and records the final snapshot. This book governs `scheduled_dispatch*.py`, readiness gating, hold answers, notices, the daily brief (`orchestration/daily_brief*.py`, `DSP-IDN-04`), the container sensor (`orchestration/container_*.py`, `DSP-IDN-05`), each fire's record (`orchestration/dispatch_fire.py`, `DSP-OBS-05`) and the status reader (`orchestration/status_*.py`, `scripts/answer_status.py`, `DSP-IDN-06`). *(DRIFT-077.)* | _tbd_ | ⬜ |
 | DSP-IDN-04 | The dispatcher sends one daily brief per scheduled run it placed (`daily_brief*.py`); it reports and never decides: no brief changes a placement, hold, notice, or another component's fact. | `orchestration/tests/test_daily_brief_dispatch.py::test_a1_a_finished_run_gets_its_brief`; `orchestration/tests/test_daily_brief_boundaries.py::test_a4_the_brief_survives_the_windows_early_return`; `orchestration/tests/test_daily_brief_boundaries.py::test_a5_no_brief_for_a_skipped_or_a_never_placed_run` | 🟩 |
 | DSP-IN-01 | `as_of` must be in the known NYSE calendar; beyond-window raises and non-session days skip before side effects. | `orchestration/tests/test_scheduled_dispatch.py::test_calendar_window_exceeded_raises_explicit_error`; `orchestration/tests/test_scheduled_dispatch.py::test_weekend_and_holiday_skip_with_stated_reason` | 🟩 |
 | DSP-IN-02 | Normal and override placement require a non-empty configured universe. | `orchestration/tests/test_scheduled_dispatch.py::test_empty_configured_universe_is_an_error`; `orchestration/tests/test_scheduled_dispatch_human_edges.py::test_place_override_rejects_empty_universe` | 🟩 |
@@ -35,8 +35,8 @@
 | DSP-FAIL-03 | Composing or sending a brief can fail only into a fault: an exception, a send the port reports failed, or a brief module the image lacks becomes one `Fault` and the fire goes on; a brief never changes the placement outcome and never crashes the fire. | `orchestration/tests/test_daily_brief_dispatch.py::test_a6_a_failed_send_changes_nothing_else_and_the_next_fire_retries`; `orchestration/tests/test_daily_brief_boundaries.py::test_a7_a_malformed_snapshot_is_a_fault_and_nothing_else`; `orchestration/tests/test_daily_brief_boundaries.py::test_a_missing_brief_module_is_a_fault_and_the_fire_places`; `orchestration/tests/test_daily_brief_boundaries.py::test_a_fault_the_graph_refuses_still_never_stops_the_fire`; `orchestration/tests/test_daily_brief_facts_edges.py::test_unreadable_facts_are_named_data_errors_not_guesses`; `orchestration/tests/test_telegram_refusal_faults.py::test_a_refused_brief_is_a_fault_that_names_the_refusal` | 🟩 |
 | DSP-TYP-01 | `ScheduledDispatchResult` action space is `placed`, `already-placed`, `skipped`, or `held`, with readiness details only when relevant. | `tests/test_dispatch_fire_lines.py::test_the_result_names_one_of_four_actions_and_readiness_only_when_held` | 🟩 |
 | DSP-SEC-01 | Telegram credentials remain inside the injected Telegram port and are never logged or returned by scheduled-dispatch logic. | `tests/test_dispatcher_credential.py::test_the_bot_credential_never_leaves_the_port_on_any_path`; `orchestration/tests/test_container_vocabulary.py::test_a28_send_alarm_posts_only_chat_and_plain_text` | 🟩 |
-| DSP-SEC-02 | P&L amounts leave the dispatcher only in the daily brief, only to the configured operator chat, and only through the injected Telegram port (DL-230); the job's printed output and every fault carry no amount, a brief's fault naming its step and an error type, never a value. | `tests/test_dispatch_brief_script.py::test_a10_no_amount_leaves_through_the_job_log_or_a_fault`; `orchestration/tests/test_daily_brief_dispatch.py::test_a6_a_failed_send_changes_nothing_else_and_the_next_fire_retries`; `orchestration/tests/test_daily_brief_boundaries.py::test_a7_a_malformed_snapshot_is_a_fault_and_nothing_else`; `orchestration/tests/test_telegram_brief.py::test_send_brief_posts_plain_text_to_the_configured_chat_only`; `orchestration/tests/test_telegram_brief.py::test_a_refused_brief_leaves_the_ports_error_word_and_never_its_text`; `tests/test_dispatcher_credential.py::test_the_bot_credential_never_leaves_the_port_on_any_path` | 🟩 |
-| DSP-DEP-01 | The scheduled dispatcher depends on graph, UTC clock, provider calendar, universe source and Telegram for optional notices, answers and brief. Brief reads include its run chain to Snapshot, Fill, Fault and Flag with resolutions, master-owned AgentInstance records of the last 24 hours, active Position lots and the session's held BarrierForecast claims, and pack acceptance. Sensor depends on managed identity and the log query API. | partial: `orchestration/tests/test_dispatcher_capability.py::test_every_fire_stays_inside_the_declared_capability` holds the graph reads, writes and Telegram operations of real fires against `CAP`; no test proves the UTC clock, provider calendar or universe-source dependencies; partial AgentInstance reads: `orchestration/tests/test_llm_brief_candidates.py::test_a22_llm_line_groups_replicas_and_filters_old_or_undated`; `orchestration/tests/test_llm_brief_candidates.py::test_a24_real_fire_carries_the_candidate_line`; clock/calendar/universe dependencies remain unproven | ⬜ |
+| DSP-SEC-02 | P&L amounts leave the dispatcher only in the daily brief and the status reply, only to the configured operator chat, and only through the injected Telegram port (DL-230); the job's printed output and every fault carry no amount, a brief's fault naming its step and an error type, never a value. | `tests/test_dispatch_brief_script.py::test_a10_no_amount_leaves_through_the_job_log_or_a_fault`; `orchestration/tests/test_daily_brief_dispatch.py::test_a6_a_failed_send_changes_nothing_else_and_the_next_fire_retries`; `orchestration/tests/test_daily_brief_boundaries.py::test_a7_a_malformed_snapshot_is_a_fault_and_nothing_else`; `orchestration/tests/test_telegram_brief.py::test_send_brief_posts_plain_text_to_the_configured_chat_only`; `orchestration/tests/test_telegram_brief.py::test_a_refused_brief_leaves_the_ports_error_word_and_never_its_text`; `tests/test_dispatcher_credential.py::test_the_bot_credential_never_leaves_the_port_on_any_path`; `orchestration/tests/test_status_fire.py::test_a_briefed_run_says_when_and_the_line_carries_no_amount` | 🟩 |
+| DSP-DEP-01 | The scheduled dispatcher depends on graph, UTC clock, provider calendar, universe source and Telegram for optional notices, answers and brief. Brief reads include its run chain to Snapshot, Fill, Fault and Flag with resolutions, master-owned AgentInstance records of the last 24 hours, active Position lots and the session's held BarrierForecast claims, and pack acceptance. Sensor depends on managed identity and the log query API. The status reader depends on the graph, the UTC clock and the operator's bot through the port. | partial: `orchestration/tests/test_dispatcher_capability.py::test_every_fire_stays_inside_the_declared_capability` and `orchestration/tests/test_status_capability.py::test_every_status_fire_stays_inside_the_declared_capability` hold the graph reads, writes and Telegram operations of real fires against `CAP`; no test proves the UTC clock, provider calendar or universe-source dependencies; partial AgentInstance reads: `orchestration/tests/test_llm_brief_candidates.py::test_a22_llm_line_groups_replicas_and_filters_old_or_undated`; `orchestration/tests/test_llm_brief_candidates.py::test_a24_real_fire_carries_the_candidate_line`; clock/calendar/universe dependencies remain unproven | ⬜ |
 | DSP-OBS-01 | Holds, releases, answers, notices, degraded causes, and Telegram faults are reconstructable from graph facts and returned results. | `orchestration/tests/test_scheduled_dispatch_notices.py::test_c2_new_hold_sends_one_notice_and_marks_the_hold`; `orchestration/tests/test_scheduled_dispatch_notices.py::test_c6_run_now_places_despite_a_failing_preflight`; `orchestration/tests/test_scheduled_dispatch_degraded_notices.py::test_degraded_run_sends_one_informational_notice_and_no_hold`; `orchestration/tests/test_scheduled_dispatch_polling.py::test_c12_telegram_outage_records_a_fault_without_stopping_dispatch` | 🟩 |
 | DSP-OBS-02 | Human notice deadlines name Melbourne time first and include UTC fallback. | `orchestration/tests/test_act_by_local_time.py::test_act_by_reads_melbourne_first_and_follows_daylight_saving`; `orchestration/tests/test_act_by_local_time.py::test_act_by_falls_back_to_utc_without_usable_zone_data`; `orchestration/tests/test_act_by_local_time.py::test_a_new_hold_notice_carries_the_local_deadline` | 🟩 |
 | DSP-PERF-01 | Human override placement is bounded to the 22:30-23:10 UTC action window. | `orchestration/tests/test_scheduled_dispatch_polling.py::test_late_run_now_is_recorded_but_never_placed`; `orchestration/tests/test_scheduled_dispatch_once.py::test_a_held_run_released_at_the_2310_fire_is_placed_and_at_2320_is_not`; `orchestration/tests/test_daily_brief_boundaries.py::test_a4_the_brief_survives_the_windows_early_return` | 🟩 |
@@ -58,3 +58,11 @@
 | DSP-PERF-02 | While a fire listens, a press is acknowledged within seconds of reaching the bot, inside Telegram's limit of about 15 s, and a `run_now` pressed by `_ACT_BY` starts the run in that fire. | `orchestration/tests/test_hold_listener.py::test_a_press_is_recorded_acknowledged_and_acted_on_at_once` | 🟩 |
 | DSP-OBS-05 | Every fire leaves one `DispatchFire` record of what it did, after its dispatch and any listening and before the sensor: keyed by its start in UTC to the second; the run id, `as_of`, tick, start and end, the action its line names or `failed` for exit code 1, the line's reason or an error word, the failure count and exit code, and for a listening fire how long, what came of it and the action an answer led to. No `POSTGRES_DSN`, no record; no amount. | `tests/test_dispatch_fire_script.py::test_every_fire_leaves_one_record_of_what_it_did`; `tests/test_dispatch_fire_script.py::test_a_held_fire_records_what_its_listening_heard`; `tests/test_dispatch_fire_script.py::test_a_failed_fire_is_recorded_with_its_error_word_only`; `tests/test_dispatch_fire_script.py::test_the_record_comes_after_the_dispatch_and_before_the_sensor`; `orchestration/tests/test_dispatch_fire.py::test_the_pack_vocabulary_declares_exactly_what_a_record_can_hold`; `orchestration/tests/test_dispatch_fire.py::test_the_key_and_the_times_are_utc_to_the_second`; `tests/test_container_sensor_script.py::test_unconfigured_weekend_stdout_is_unchanged` | 🟩 |
 | DSP-FAIL-05 | A fire's record fails only into a `Fault` and one line: a graph that cannot be built prints `error fire record not written: <type>`; a refused write is one `Fault` (`dispatch_fire`) and the same line; a refused `Fault` leaves the line; a failed close adds one line. The fire's lines, exit code and sensor are unchanged. | `tests/test_dispatch_fire_script.py::test_a_record_the_graph_refuses_is_one_fault_and_the_fire_is_unchanged`; `orchestration/tests/test_dispatch_fire.py::test_no_graph_means_no_record_and_no_line`; `orchestration/tests/test_dispatch_fire.py::test_a_graph_that_cannot_be_built_or_refuses_everything_leaves_one_line` | 🟩 |
+| DSP-IDN-06 | The status reader answers the operator's `/status`: one fire reads the bot once and answers each new ask with the newest scheduled run's brief as it reads then; it reports and never decides. | `tests/test_answer_status_script.py::test_a_fire_prints_its_one_line_and_exits_0`; `tests/test_answer_status_script.py::test_the_dispatcher_image_carries_everything_the_status_script_imports` | 🟩 |
+| DSP-IN-06 | A status fire reads the queued updates once without an offset; an ask is a private message from the configured chat whose text is `/status` alone (any case, `@` and a bot's name allowed); other text from that chat is other text; every other update is ignored. | `orchestration/tests/test_status_asks.py::test_only_the_operators_own_private_chat_can_ask`; `orchestration/tests/test_status_asks.py::test_an_ask_is_the_one_word_in_any_case_with_or_without_the_bots_name`; `orchestration/tests/test_status_asks.py::test_a_malformed_update_is_ignored_and_never_counted_as_an_ask`; `orchestration/tests/test_telegram_client_status.py::test_a_read_returns_every_update_and_confirms_nothing` | 🟩 |
+| DSP-TRG-06 | A status fire makes no call to the bot while its own UTC date's scheduled run is held with no effective answer, 22:00 to 23:59 UTC; it prints that it skipped. | `orchestration/tests/test_status_fire_failures.py::test_a_held_unanswered_run_keeps_the_fire_off_the_bot`; `orchestration/tests/test_status_fire_failures.py::test_outside_those_hours_or_once_answered_the_fire_reads_the_bot` | 🟩 |
+| DSP-OUT-11 | New asks get one plain-text reply to the configured chat only: the newest scheduled run (latest `sched-` date on or before the fire's), briefed when or not yet, then its brief composed now; none yet, or a brief that cannot compose, is said; other text gets one help line. | `orchestration/tests/test_status_fire.py::test_an_ask_gets_the_newest_runs_brief_and_one_record`; `orchestration/tests/test_status_fire.py::test_a_briefed_run_says_when_and_the_line_carries_no_amount`; `orchestration/tests/test_status_fire.py::test_other_text_from_the_operator_gets_the_one_help_line`; `orchestration/tests/test_status_fire.py::test_before_the_first_run_the_reply_says_so`; `orchestration/tests/test_telegram_client_status.py::test_a_status_reply_goes_to_the_configured_chat_only`; `orchestration/tests/test_status_reply.py::test_the_newest_run_is_the_latest_scheduled_session_not_after_today`; `orchestration/tests/test_status_reply.py::test_a_brief_that_cannot_be_composed_is_named_by_its_field` | 🟩 |
+| DSP-NEV-05 | The status reader never answers, records or prints an ignored update, never records a hold answer or acts on a press, never prints or stores an update's text, and writes only `StatusRequest` and `Fault`. | `orchestration/tests/test_status_fire.py::test_a_stranger_or_a_press_is_never_answered_or_recorded`; `orchestration/tests/test_status_capability.py::test_every_status_fire_stays_inside_the_declared_capability` | 🟩 |
+| DSP-IDM-05 | Each ask is answered once: a sent reply writes one `StatusRequest` (`status-request:<update id>`) per new ask; a recorded ask is not answered again; the fire confirms only after its reply and help line were sent. | `orchestration/tests/test_status_fire.py::test_an_ask_already_recorded_is_not_answered_again`; `orchestration/tests/test_status_fire.py::test_several_asks_in_one_read_get_one_reply_and_a_record_each`; `orchestration/tests/test_status_fire_failures.py::test_a_reply_not_sent_records_and_confirms_nothing_so_the_next_fire_answers` | 🟩 |
+| DSP-FAIL-06 | A status fire fails only into a `status` `Fault` (the port's word or the exception's type) and its line; a failed read, reply or help line is an error line and exit 1; a refused confirm leaves the answer; missing environment or a bad chat id is one line and exit 1 before any call. | `orchestration/tests/test_status_fire_failures.py::test_a_refused_read_is_a_status_fault_and_an_error_line`; `orchestration/tests/test_status_fire_failures.py::test_a_help_line_not_sent_leaves_the_queue_unconfirmed`; `orchestration/tests/test_status_fire_failures.py::test_a_refused_confirm_is_a_fault_and_the_answer_stands`; `orchestration/tests/test_status_fire_failures.py::test_a_port_that_raises_is_a_fault_naming_the_type_never_the_message`; `tests/test_answer_status_script.py::test_the_script_runs_directly_and_names_what_it_lacks`; `tests/test_answer_status_script.py::test_a_chat_id_that_is_not_a_number_is_refused`; `tests/test_answer_status_script.py::test_an_error_line_goes_to_stderr_with_exit_1`; `tests/test_answer_status_script.py::test_a_graph_that_fails_is_its_type_only` | 🟩 |
+| DSP-OBS-06 | Each status fire prints one line (skipped; or what it read, answered, already answered, other text, ignored; or an error), and each `StatusRequest` holds the update id, the message's time, when answered, the run id, the outcome and the reply's message id. | `orchestration/tests/test_status_fire.py::test_an_ask_gets_the_newest_runs_brief_and_one_record`; `orchestration/tests/test_status_fire.py::test_an_empty_queue_sends_and_confirms_nothing`; `tests/test_answer_status_script.py::test_a_fire_prints_its_one_line_and_exits_0` | 🟩 |
diff --git a/orchestration/packs/trading_graph_vocabulary.json b/orchestration/packs/trading_graph_vocabulary.json
index 1663efb2..9ce55632 100644
--- a/orchestration/packs/trading_graph_vocabulary.json
+++ b/orchestration/packs/trading_graph_vocabulary.json
@@ -85,7 +85,8 @@
     "_Reachability",
     "ContainerEvent",
     "ContainerSensorRead",
-    "DispatchFire"
+    "DispatchFire",
+    "StatusRequest"
   ],
   "edge_types": [
     "ADVISES",
@@ -686,6 +687,14 @@
       "started_at",
       "status",
       "tick"
+    ],
+    "StatusRequest": [
+      "answered_at",
+      "asked_at",
+      "outcome",
+      "reply_message_id",
+      "run_id",
+      "update_id"
     ]
   },
   "_owners_note": "Empty deliberately. The 8 agents that declare labels_owned mix write-sets with read-sets (reporter) and a wildcard (supervisor 'all'), so the declarations are not yet accurate enough to enforce. Reconciling them is the named next step - the mechanism (Vocabulary.check_node writer=) is built and tested."
diff --git a/orchestration/status_asks.py b/orchestration/status_asks.py
new file mode 100644
index 00000000..1468ed6f
--- /dev/null
+++ b/orchestration/status_asks.py
@@ -0,0 +1,75 @@
+"""What one read of the operator's bot holds: their `/status` asks, and the rest.
+
+Agent: orchestration
+Role: sort Telegram updates into the operator's asks, the operator's other text, and
+      everything else, which is never answered (DSP-IN-06).
+External I/O: none.
+"""
+
+from __future__ import annotations
+
+from collections.abc import Mapping
+from dataclasses import dataclass
+
+STATUS = "/status"
+
+
+@dataclass(frozen=True)
+class Ask:
+    """One `/status` from the operator's own chat."""
+
+    update_id: int
+    asked_at: int  # the message's own Unix time, as Telegram stamped it
+
+
+@dataclass(frozen=True)
+class StatusRead:
+    """One read, sorted: the newest update id, the asks, other text, and the rest."""
+
+    last_update_id: int
+    asks: tuple[Ask, ...]
+    other_text: int
+    ignored: int
+
+
+def sort_updates(updates: list[object], *, chat_id: int) -> StatusRead:
+    """Return what *updates* hold for the operator whose private chat is *chat_id*."""
+    asks: list[Ask] = []
+    last, other, ignored = 0, 0, 0
+    for update in updates:
+        if not isinstance(update, Mapping) or type(update.get("update_id")) is not int:
+            ignored += 1
+            continue
+        update_id = int(update["update_id"])
+        last = max(last, update_id)
+        message = update.get("message")
+        if not isinstance(message, Mapping) or not _from_operator(message, chat_id):
+            ignored += 1
+        elif _is_status(message.get("text")):
+            asks.append(Ask(update_id, _date(message)))
+        else:
+            other += 1
+    return StatusRead(last, tuple(asks), other, ignored)
+
+
+def _from_operator(message: Mapping[str, object], chat_id: int) -> bool:
+    chat = message.get("chat")
+    return (
+        isinstance(chat, Mapping)
+        and chat.get("type") == "private"
+        and type(chat.get("id")) is int
+        and chat.get("id") == chat_id
+    )
+
+
+def _is_status(text: object) -> bool:
+    """`/status`, any case, alone; `/status@SomeBot` is the same ask."""
+    if not isinstance(text, str):
+        return False
+    words = text.split()
+    return len(words) == 1 and words[0].split("@", 1)[0].lower() == STATUS
+
+
+def _date(message: Mapping[str, object]) -> int:
+    stamped = message.get("date")
+    return stamped if type(stamped) is int else 0
diff --git a/orchestration/status_fire.py b/orchestration/status_fire.py
new file mode 100644
index 00000000..9c39c165
--- /dev/null
+++ b/orchestration/status_fire.py
@@ -0,0 +1,138 @@
+"""One status fire: read the operator's bot once and answer each new `/status` once.
+
+Agent: orchestration
+Role: stay off the bot while the dispatcher listens for a held run (DSP-TRG-06); answer
+      every new ask with one reply to the configured chat (DSP-OUT-11), record each ask
+      (DSP-IDM-05, DSP-OBS-06), and confirm only what was handled (DSP-FAIL-06).
+External I/O: calls the injected Telegram port; reads/writes the injected GraphStore.
+"""
+
+from __future__ import annotations
+
+from typing import TYPE_CHECKING
+
+from kernel import CollectingFaultSink, GraphFaultSink
+from kernel.errors import fault_boundary
+from orchestration.fleet_readiness import is_active_run_hold
+from orchestration.hold_answers import effective_answer
+from orchestration.scheduled_dispatch import scheduled_run_id
+from orchestration.status_asks import sort_updates
+from orchestration.status_reply import status_reply
+
+if TYPE_CHECKING:
+    from collections.abc import Callable
+    from datetime import datetime
+
+    from kernel import GraphStore
+    from orchestration.status_asks import Ask
+    from orchestration.status_reply import Reply
+    from orchestration.telegram_port import StatusPort
+
+LABEL = "StatusRequest"
+HELP = "I answer /status only: the latest scheduled run's brief, as it reads now."
+# The dispatcher cron's hours (UTC): only then can a fire of it listen (DSP-TRG-05).
+_DISPATCHER_HOURS = (22, 23)
+
+
+def answer_status(
+    graph: GraphStore,
+    telegram: StatusPort,
+    *,
+    chat_id: int,
+    now: datetime,
+    timezone: str,
+) -> str:
+    """Run one status fire at *now*; return its one printed line (DSP-OBS-06)."""
+    if dispatcher_may_listen(graph, now):
+        return "status skipped: the dispatcher is listening for a held run"
+    updates = _call(graph, telegram, telegram.read_updates)
+    if updates is None:
+        return _error("read failed", telegram)
+    read = sort_updates(updates, chat_id=chat_id)
+    fresh = [ask for ask in read.asks if graph.get_node(LABEL, _key(ask)) is None]
+    if fresh:
+        reply = status_reply(graph, now=now, timezone=timezone)
+        sent = _send(graph, telegram, reply.text)
+        if sent is None:
+            return _error("reply not sent", telegram)
+        for ask in fresh:
+            _record(graph, ask, reply, sent, now)
+    if read.other_text and _send(graph, telegram, HELP) is None:
+        return _error("help not sent", telegram)
+    last = read.last_update_id
+    if last:
+        _call(graph, telegram, lambda: telegram.confirm(up_to_update_id=last))
+    return (
+        f"status read {len(updates)} updates: {len(fresh)} asks answered, "
+        f"{len(read.asks) - len(fresh)} already answered, "
+        f"{read.other_text} other text, {read.ignored} ignored"
+    )
+
+
+def dispatcher_may_listen(graph: GraphStore, now: datetime) -> bool:
+    """Today's run held and unanswered, inside the dispatcher's hours (DSP-TRG-05)."""
+    if now.hour not in _DISPATCHER_HOURS:
+        return False
+    run_id = scheduled_run_id(now.date())
+    held = any(
+        node.props.get("run_id") == run_id and is_active_run_hold(node)
+        for node in graph.list_nodes("RunHold")
+    )
+    return held and effective_answer(graph, run_id=run_id) is None
+
+
+def _key(ask: Ask) -> str:
+    return f"status-request:{ask.update_id}"
+
+
+def _record(
+    graph: GraphStore, ask: Ask, reply: Reply, sent: int, now: datetime
+) -> None:
+    graph.merge_node(
+        LABEL,
+        _key(ask),
+        {
+            "update_id": ask.update_id,
+            "asked_at": ask.asked_at,
+            "answered_at": now.isoformat(timespec="seconds"),
+            "run_id": reply.run_id or "",
+            "outcome": reply.outcome,
+            "reply_message_id": sent,
+        },
+    )
+
+
+def _send(graph: GraphStore, telegram: StatusPort, text: str) -> int | None:
+    return _call(graph, telegram, lambda: telegram.send_status(text=text))
+
+
+def _error(what: str, telegram: StatusPort) -> str:
+    return f"error status {what}: {telegram.last_error or 'telegram_refused'}"
+
+
+def _call[T](
+    graph: GraphStore, telegram: StatusPort, call: Callable[[], T | None]
+) -> T | None:
+    """Return the call's result, or None after one `status` Fault (DSP-FAIL-06)."""
+    try:
+        result = call()
+    except Exception as exc:
+        # The type only, faulted outside the handler: no message chains in (DSP-SEC-01).
+        telegram.last_error = type(exc).__name__
+        result = None
+    if result is None or result is False:
+        _fault(graph, telegram.last_error or "telegram_refused")
+        return None
+    return result
+
+
+def _fault(graph: GraphStore, word: str) -> None:
+    sink = GraphFaultSink(graph, CollectingFaultSink())
+    with fault_boundary(
+        sink,
+        agent="orchestration",
+        module="orchestration.status_fire",
+        capability="status",
+        reraise=False,
+    ):
+        raise RuntimeError(word)  # a word, never a reply body or the token (DSP-SEC-01)
diff --git a/orchestration/status_reply.py b/orchestration/status_reply.py
new file mode 100644
index 00000000..34e736a6
--- /dev/null
+++ b/orchestration/status_reply.py
@@ -0,0 +1,70 @@
+"""The reply to the operator's `/status`: the newest scheduled run's brief, as of now.
+
+Agent: orchestration
+Role: name the newest scheduled run, whether its brief went out, and its brief as it
+      reads now (DSP-OUT-11); send and write nothing.
+External I/O: reads the injected GraphStore.
+"""
+
+from __future__ import annotations
+
+from dataclasses import dataclass
+from datetime import date
+from typing import TYPE_CHECKING
+
+from contracts.provider import RUN_REQUEST_LABEL
+from orchestration.daily_brief import BRIEF_SENT_AT, preview_brief
+from orchestration.daily_brief_fills import parse_instant
+from orchestration.daily_brief_text import BriefDataError, local_stamp
+
+if TYPE_CHECKING:
+    from datetime import datetime
+
+    from kernel import GraphStore
+
+_PREFIX = "run-request:sched-"
+NO_RUN = "Status: no scheduled run yet."
+
+
+@dataclass(frozen=True)
+class Reply:
+    """The text to send, and the run it is about (none before the first run)."""
+
+    text: str
+    run_id: str | None
+    outcome: str  # "answered", "no-run" or "compose-failed"
+
+
+def status_reply(graph: GraphStore, *, now: datetime, timezone: str) -> Reply:
+    """Return the reply for an ask at *now*, in the operator's *timezone*."""
+    newest = newest_run_id(graph, now.date())
+    if newest is None:
+        return Reply(NO_RUN, None, "no-run")
+    request = graph.get_node(RUN_REQUEST_LABEL, f"run-request:{newest}")
+    sent = parse_instant(request.props.get(BRIEF_SENT_AT)) if request else None
+    state = f"briefed {local_stamp(sent, timezone)}" if sent else "not briefed yet"
+    head = f"Status: the latest scheduled run, {newest}, {state}."
+    try:
+        brief = preview_brief(graph, newest, now=now, timezone=timezone)
+    except BriefDataError as exc:  # the message names a field, never its value
+        return Reply(
+            f"{head}\nIts brief could not be composed ({exc}).",
+            newest,
+            "compose-failed",
+        )
+    return Reply(f"{head}\n{brief}" if brief else head, newest, "answered")
+
+
+def newest_run_id(graph: GraphStore, today: date) -> str | None:
+    """The scheduled run with the latest session on or before *today*, if any."""
+    days = []
+    for node in graph.list_nodes(RUN_REQUEST_LABEL):
+        if not node.key.startswith(_PREFIX):
+            continue
+        try:
+            day = date.fromisoformat(node.key.removeprefix(_PREFIX))
+        except ValueError:
+            continue
+        if day <= today:
+            days.append(day)
+    return f"sched-{max(days).isoformat()}" if days else None
diff --git a/orchestration/telegram_client.py b/orchestration/telegram_client.py
index c4bd4f5e..5bb5ac05 100644
--- a/orchestration/telegram_client.py
+++ b/orchestration/telegram_client.py
@@ -1,7 +1,7 @@
 """Bounded Telegram notices and callback polling for dispatcher holds.

 Agent: orchestration
-Role: send held-run notices and read only legal callback answers.
+Role: send held-run notices, read legal callback answers, and serve `/status`.
 External I/O: Telegram HTTPS through an injected sender.
 """

@@ -97,6 +97,19 @@ class TelegramClient:
         answers = (parse_answer(update) for update in updates)
         return tuple(answer for answer in answers if answer is not None)

+    def read_updates(self) -> list[object] | None:
+        """Return every queued update as sent; confirm nothing (DSP-IN-06)."""
+        response = self._request("getUpdates", {})
+        updates = response.get("result") if response else None
+        if not isinstance(updates, list):
+            self.last_error = self.last_error or "telegram_response_invalid"
+            return None
+        return updates
+
+    def send_status(self, *, text: str) -> int | None:
+        """Send a status reply as plain text to the configured chat (DSP-OUT-11)."""
+        return self._send({"text": text})
+
     def wait_for_updates(self, *, timeout_seconds: int) -> WaitedUpdates | None:
         """Long-poll for up to *timeout_seconds*; confirm nothing (DSP-TRG-05)."""
         payload: dict[str, object] = {"timeout": timeout_seconds}
diff --git a/orchestration/telegram_port.py b/orchestration/telegram_port.py
index bd9f7470..eabaf3c2 100644
--- a/orchestration/telegram_port.py
+++ b/orchestration/telegram_port.py
@@ -1,7 +1,7 @@
 """Minimal Telegram operations required by the scheduled dispatcher.

 Agent: orchestration
-Role: type the injected Telegram boundary.
+Role: type the injected Telegram boundary: the dispatcher's, and a status fire's.
 External I/O: none.
 """

@@ -51,3 +51,21 @@ class ListeningTelegramPort(TelegramPort, Protocol):
     def wait_for_updates(self, *, timeout_seconds: int) -> WaitedUpdates | None:
         """Wait up to *timeout_seconds* for updates; confirm none (DSP-TRG-05)."""
         ...  # pragma: no cover - protocol declaration only.
+
+
+class StatusPort(Protocol):
+    """The three bot operations a status fire uses, and the port's last error word."""
+
+    last_error: str
+
+    def read_updates(self) -> list[object] | None:
+        """Return every queued update; confirm nothing."""
+        ...  # pragma: no cover - protocol declaration only.
+
+    def send_status(self, *, text: str) -> int | None:
+        """Send *text* to the configured operator chat; return its message id."""
+        ...  # pragma: no cover - protocol declaration only.
+
+    def confirm(self, *, up_to_update_id: int) -> bool:
+        """Advance the bot's update cursor past *up_to_update_id*."""
+        ...  # pragma: no cover - protocol declaration only.
diff --git a/pyproject.toml b/pyproject.toml
index 522177db..4a5da6f5 100644
--- a/pyproject.toml
+++ b/pyproject.toml
@@ -1,6 +1,6 @@
 [project]
 name = "trading-agents"
-version = "0.134.00"
+version = "0.135.00"
 description = "An operator-controlled, single-user, agent-based trading system. Domain logic lives only in agents; the kernel is plumbing; contracts are the shared boundary."
 requires-python = ">=3.13"
 dependencies = [
diff --git a/scripts/answer_status.py b/scripts/answer_status.py
new file mode 100644
index 00000000..cd0e4628
--- /dev/null
+++ b/scripts/answer_status.py
@@ -0,0 +1,89 @@
+"""Status entrypoint: answer the operator's `/status` once per ask (DSP-IDN-06).
+
+Agent: tooling
+Role: load environment, require PostgreSQL and the operator's bot, run one status fire
+      and print its line (DSP-OBS-06).
+External I/O: environment, PostgreSQL graph, Telegram through the client, stdout/stderr.
+
+Run it:
+  PYTHONPATH=. python scripts/answer_status.py
+"""
+
+from __future__ import annotations
+
+import argparse
+import os
+import sys
+from datetime import UTC, datetime
+from pathlib import Path
+from typing import TYPE_CHECKING
+
+_ROOT = Path(__file__).resolve().parents[1]
+if str(_ROOT) not in sys.path:
+    sys.path.insert(0, str(_ROOT))
+
+from dotenv import load_dotenv  # noqa: E402
+
+from orchestration.settings import OrchestratorSettings  # noqa: E402
+from orchestration.status_fire import answer_status  # noqa: E402
+from orchestration.telegram_client import TelegramClient  # noqa: E402
+
+if TYPE_CHECKING:
+    from kernel import GraphStore
+
+_REQUIRED = ("POSTGRES_DSN", "TELEGRAM_BOT_TOKEN", "TELEGRAM_CHAT_ID")
+
+
+def main(argv: list[str] | None = None) -> int:
+    """Run one status fire; exit 0 on its line, 1 on an error line."""
+    parser = argparse.ArgumentParser(description="answer the operator's /status")
+    parser.add_argument(
+        "--env-file", default=".env", help="optional .env to load first"
+    )
+    args = parser.parse_args(argv)
+    if hasattr(sys.stdout, "reconfigure"):
+        sys.stdout.reconfigure(encoding="utf-8")
+    load_dotenv(Path(args.env_file), override=False)
+    missing = [name for name in _REQUIRED if not os.environ.get(name, "").strip()]
+    if missing:
+        return _fail(f"error status: {', '.join(missing)} required")
+    chat = os.environ["TELEGRAM_CHAT_ID"].strip()
+    if not chat.lstrip("-").isdigit():
+        return _fail("error status: TELEGRAM_CHAT_ID is not a chat id")
+    try:
+        graph = _live_graph()
+        try:
+            line = answer_status(
+                graph,
+                TelegramClient(
+                    api_token=os.environ["TELEGRAM_BOT_TOKEN"].strip(), chat_id=chat
+                ),
+                chat_id=int(chat),
+                now=datetime.now(tz=UTC),
+                timezone=OrchestratorSettings().operator_timezone,
+            )
+        finally:
+            close = getattr(graph, "close", None)
+            if callable(close):
+                close()
+    except Exception as exc:  # the type only: a message could carry a value
+        return _fail(f"error status failed: {type(exc).__name__}")
+    if line.startswith("error"):
+        return _fail(line)
+    print(line)
+    return 0
+
+
+def _fail(line: str) -> int:
+    print(line, file=sys.stderr)
+    return 1
+
+
+def _live_graph() -> GraphStore:
+    from kernel.graph_env import build_graph_from_env
+
+    return build_graph_from_env()
+
+
+if __name__ == "__main__":
+    raise SystemExit(main())
diff --git a/surfaces/dashboard/image_paths.py b/surfaces/dashboard/image_paths.py
index 23145432..59ab849d 100644
--- a/surfaces/dashboard/image_paths.py
+++ b/surfaces/dashboard/image_paths.py
@@ -14,6 +14,7 @@ IMAGE_BUILD_PATHS = (
     "kernel/**",
     "contracts/**",
     "orchestration/**",
+    "scripts/answer_status.py",
     "scripts/dispatch_scheduled_run.py",
     "scripts/universe_sp100.txt",
     "pyproject.toml",
diff --git a/uv.lock b/uv.lock
index 5d3d78af..eed0641e 100644
--- a/uv.lock
+++ b/uv.lock
@@ -3715,7 +3715,7 @@ wheels = [

 [[package]]
 name = "trading-agents"
-version = "0.134.0"
+version = "0.135.0"
 source = { virtual = "." }
 dependencies = [
     { name = "cryptography" },
```

---

## Appendix C — the 31 breaks, as exact replacements

Each break replaces the first text with the second in the file named, once (⏎ marks a line break); the named test must then fail. Restore with `git checkout -- <file>` before the next. The planner's script (`s300_breaks.py`, kit `wq120b-2026-12-04/`) applies exactly these, byte for byte; after each it runs the eight test files of the break run (the seven new test files with tests, and `surfaces/tests/test_image_paths.py`) and prints every test that failed.

| # | File | Replace | With | Must fail |
| --- | --- | --- | --- | --- |
| B1 | `orchestration/status_asks.py` | `and chat.get("type") == "private"` | nothing | A1 |
| B2 | `orchestration/status_asks.py` | `and chat.get("id") == chat_id` | nothing | A1 |
| B3 | `orchestration/status_asks.py` | `return len(words) == 1 and words[0].split("@", 1)[0].lower() == STATUS` | `return bool(words) and words[0].split("@", 1)[0].lower() == STATUS` | A2 |
| B4 | `orchestration/status_asks.py` | `return len(words) == 1 and words[0].split("@", 1)[0].lower() == STATUS` | `return len(words) == 1 and words[0].lower() == STATUS` | A2 |
| B5 | `orchestration/status_asks.py` | `if not isinstance(update, Mapping) or type(update.get("update_id")) is not int:` | `if not isinstance(update, Mapping) or not isinstance(update.get("update_id"), int):` | A3 |
| B6 | `orchestration/status_fire.py` | `if now.hour not in _DISPATCHER_HOURS:` | `if True:` | X1 |
| B7 | `orchestration/status_fire.py` | `return held and effective_answer(graph, run_id=run_id) is None` | `return held` | X2 |
| B8 | `orchestration/status_fire.py` | `fresh = [ask for ask in read.asks if graph.get_node(LABEL, _key(ask)) is None]` | `fresh = list(read.asks)` | F3 |
| B9 | `orchestration/status_fire.py` | `for ask in fresh: ⏎             _record(graph, ask, reply, sent, now)` | `for ask in fresh[:1]: ⏎             _record(graph, ask, reply, sent, now)` | F4 |
| B10 | `orchestration/status_fire.py` | `return _error("reply not sent", telegram)` | `pass` | X4 |
| B11 | `orchestration/status_fire.py` | `if read.other_text and _send(graph, telegram, HELP) is None:` | `if read.ignored and _send(graph, telegram, HELP) is None:` | F6 |
| B12 | `orchestration/status_fire.py` | `telegram.last_error = type(exc).__name__ ⏎         result = None` | `telegram.last_error = type(exc).__name__ ⏎         _fault(graph, telegram.last_error) ⏎         return None` | X7 |
| B13 | `orchestration/status_fire.py` | `capability="status",` | `capability="telegram",` | X3 |
| B14 | `orchestration/status_fire.py` | `if result is None or result is False:` | `if result is None:` | X6 |
| B15 | `orchestration/status_fire.py` | `if last:` | `if last and not fresh:` | F1 |
| B16 | `orchestration/status_fire.py` | `return _error("help not sent", telegram)` | `pass` | X5 |
| B17 | `orchestration/status_fire.py` | `"asked_at": ask.asked_at,` | `"asked_at": 0,` | F1 |
| B18 | `orchestration/status_fire.py` | `if updates is None: ⏎         return _error("read failed", telegram)` | `if updates is None: ⏎         updates = []` | X3 |
| B19 | `orchestration/status_reply.py` | `if day <= today:` | `if True:` | R1 |
| B20 | `orchestration/status_reply.py` | `return f"sched-{max(days).isoformat()}" if days else None` | `return f"sched-{min(days).isoformat()}" if days else None` | R1 |
| B21 | `orchestration/status_reply.py` | `state = f"briefed {local_stamp(sent, timezone)}" if sent else "not briefed yet"` | `state = "briefed" if sent else "not briefed yet"` | F2 |
| B22 | `orchestration/status_reply.py` | `f"{head}\nIts brief could not be composed ({exc}).",` | `f"{head}\nIts brief could not be composed.",` | R2 |
| B23 | `orchestration/status_reply.py` | `return Reply(f"{head}\n{brief}" if brief else head, newest, "answered")` | `return Reply(head, newest, "answered")` | F1 |
| B24 | `orchestration/telegram_client.py` | `response = self._request("getUpdates", {}) ⏎         updates = response.get("result") if response else None` | `response = self._request("getUpdates", {"offset": -1}) ⏎         updates = response.get("result") if response else None` | C1 |
| B25 | `orchestration/telegram_client.py` | `return self._send({"text": text}) ⏎  ⏎     def wait_for_updates` | `return self._send({"text": text, "parse_mode": "Markdown"}) ⏎  ⏎     def wait_for_updates` | C3 |
| B26 | `scripts/answer_status.py` | `if not chat.lstrip("-").isdigit():` | `if False:` | E2 |
| B27 | `scripts/answer_status.py` | `def _fail(line: str) -> int: ⏎     print(line, file=sys.stderr)` | `def _fail(line: str) -> int: ⏎     print(line)` | E4 |
| B28 | `orchestration/Dockerfile` | `COPY orchestration/status_reply.py orchestration/status_reply.py` | nothing | E6 |
| B29 | `orchestration/laws/dispatcher/laws.md` | `"send_alarm", "read_updates", "send_status"` | `"send_alarm", "read_updates"` | K1 |
| B30 | `.github/workflows/build-images.yml` | `- "scripts/answer_status.py"` | nothing | `test_image_paths_are_the_build_workflow_trigger_verbatim` |
| B31 | `surfaces/dashboard/image_paths.py` | `"scripts/answer_status.py",` | nothing | `test_every_dockerfile_copy_source_triggers_an_image_build` |
