# Sprint 309 — A degraded night does what its notice says

**Phase:** Etalon-first continuous improvement (DL-19)
**Branch:** `sprint-309-a-degraded-night-does-what-its-notice-says`
**Status:** MERGED 2026-12-28 — `0.139.03`, fast-forwarded to `42717bfb` (GATE PROVEN), tag `v0.139.03`; built by Codex (`346deaa8`, closeout `42717bfb`), 24 / 24 breaks red against its tests; the planner's tests 35 passed in place of the builder's; the 45 Appendix B files equal the prototype's; the dependency audit, which the builder's sandbox could not run, clean; CodeQL 151 against 151, 0 errors; F1 PASS (offline: a held night sends its sell at once and no buy, debate or no debate; the `operator` app starts on `claude-opus-5` when OpenAI answers 429); DEPLOYED 2026-12-28 on the operator's word: images `s309` from `v0.139.03` (run 52266270058, 15 of 15); the `llm-candidates` step first, then the 16 apps and both jobs, 09:30 to 09:35 UTC, 18 of 18 `Succeeded` and equal to the snapshot but for the tag and the master's two packs; `DeployRecord` written; rollback `s308` and the two packs of `v0.139.01`; F2 read 2026-12-29 on `sched-2026-12-28`: every condition met but the unattended session, owed on `sched-2026-12-29`
**Version:** `0.139.02` → **`0.139.03`** (fix: `EXEC-NEV-07` promises it and the code does not deliver it)
**Effort:** M
**Decisions:** [DL-350](../design-log.md) and its amendment 1 · DRIFT-120 · work-queue 152 (and the first step of 83)

> **Why a fix.** `EXEC-NEV-07` already says a degraded night places no buy, and Telegram says so to the
> operator. Nine buys went out on five such nights. The sprint makes the rule work, narrows it to the
> nights the operator chose, and stops one refused chat key from degrading every night. Full cycle:
> Python and packs change.
>
> **Corrected 2026-12-26: go on from step 2 of the handover; the law reading record stands.** The builder
> stopped at the law-reading gate, rightly: the operator book's new text named another agent, against
> [conventions §5](../laws/conventions.md). Appendix B is regenerated with **six** new blob ids, all law
> text: the `laws.md` of operator, execution and portfolio manager, operator's `test-plan.md`,
> `docs/laws/INDEX.md` and `docs/laws/ledger.md`. The other 39 files, the six tests, Appendix C and every
> expected count are unchanged ([DL-350](../design-log.md) amendment 2). Four books already name other
> agents in text this sprint does not touch (execution, portfolio manager, deliberator, provider): that is
> older drift, not a contradiction with this spec, and no reason to stop.

---

## 🔴 MUST RULE — read the laws for every element you touch, BEFORE you write any code

**This is a gate, not advice. Do not open an editor until step 5 is done.**

| Location | What lives there | How to treat it |
| --- | --- | --- |
| `agents/execution/laws/laws.md` | Execution's **locked constitution** (v1.16) | **LOCKED.** The amendment to v1.17 is given in full in Appendix B; apply it, never edit it |
| `agents/portfolio_manager/laws/laws.md`, `agents/operator/laws/laws.md`, `orchestration/laws/dispatcher/laws.md` | The other three books this sprint amends | The same: v1.13, v1.11 and v1.17 are in Appendix B |
| The four `test-plan.md` beside them | Proven (🟩) vs unproven (⬜) per clause | Their new rows name your tests: keep the names and the files |
| `docs/laws/*.md` | Conventions, ledger, INDEX, drift register | Their changes are in Appendix B; `drift-register.md` is the one file you may append to |

Binding sections here: **`NEV`**, **`OUT`**, **`OBS`**, **`DEP`**.

### The rule

1. **Before writing code**, read every law file in the map below — whole file, first time.
2. Read each `test-plan.md` alongside its `laws.md`.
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

**Yes.** `contracts/run_posture.py` gains one property name and one reader (no message model changes).
No clause is added; five are amended, all in Appendix B:

| Book | Clause | What changes |
| --- | --- | --- |
| execution v1.17 | `EXEC-NEV-07` | the run is the one its `PMRun` names; only a run placed with its buys held places none, debate or no debate. ⬜ → 🟩, 44 → **45 / 70** |
| portfolio manager v1.13 | `PM-OBS-01` | the `PMRun` names `request_run_id`, the run it serves |
| dispatcher v1.17 | `DSP-OUT-04`, `DSP-OUT-05` | a degraded `RunRequest` records `buys_held`; the notice says what it records |
| operator v1.11 | `OPR-DEP-01` | the vendor is the one the activation configuration names, and the running agent never moves to another. Who chooses it is `MST-OUT-05`'s, unchanged |

### Element → law map

| Element you will touch | Law file(s) to read first | Why it binds |
| --- | --- | --- |
| `agents/execution/deliberation_gate.py`, `deliberation_faults.py` | execution `laws.md` + `test-plan.md` | `EXEC-NEV-07`, `EXEC-NEV-06` (the debate gate it must not weaken), `EXEC-OUT-09` |
| `agents/portfolio_manager/poll.py` | portfolio manager `laws.md` + `test-plan.md` | `PM-OBS-01` |
| `orchestration/scheduled_dispatch.py`, `scheduled_dispatch_human.py`, `telegram_client.py`, `telegram_port.py`, `packs/trading_run_postures.*` | dispatcher `laws.md` + `test-plan.md` | `DSP-OUT-01` (a normal placement is unchanged), `DSP-OUT-04`, `DSP-OUT-05` |
| `orchestration/packs/trading_fill_outcomes.py`, `trading_deliberation_view.py`, `orchestration/resume.py` | the same | `DSP-OUT-06` (the verdict is the pack's acceptance) |
| `orchestration/packs/trading_llm.json`, `trading_credential_tests.json`, `agents/operator/settings.py` | master and operator `laws.md` + `test-plan.md` | `MST-OUT-05`, `MST-FAIL-08`, `MST-NEV-06`, `MST-NEV-07`, `OPR-DEP-01` |
| `surfaces/queries/fleet_check.py`, `surfaces/dashboard/static/verdict.js` | surfaces `laws.md` + `test-plan.md` | the banner repeats the dispatcher's declaration; it decides nothing |

⚠️ **The one invariant: no unreviewed buy, and no buy the operator was told would not go out.** A run
that is free to buy still waits for its debate (`EXEC-NEV-06`). When a run does not say whether its buys
are held, they are held.

---

## Goal

On a degraded night the fleet does what the operator was told. If an app that takes part in the debate
has failed, no buy goes out, whether or not a debate arrived, and the notice says so. If only the chat
app has failed, the run buys after its debate as on any night, and the notice says that. And one
refused vendor no longer takes the chat app down, so it no longer degrades the night.

## Why (context)

The rule was written in S227 and never worked. Execution looks for the run's `RunRequest` under the
PM's own run id, a key nothing in production writes, and it looks only when no debate exists. The tests
seeded the `RunRequest` under the PM's id, so they passed. Nobody saw it, because acceptance asks
whether the run finished, not whether it did what the notice said.

### Measured, 2026-12-25 — read these before designing

Live graph read-only, and the production code run offline. Kit OneDrive `wq152-2026-12-25/`.

| Claim | Value | How it was measured |
| --- | --- | --- |
| The guard never matches | **0 of 145** `PMRun`s; no `ExecutionRun` has ever recorded `held_degraded` | *[measured 2026-12-25]* `guard_lookup_live.py` |
| What went out on nights told *"No new buys tonight"* | **9 buys on 5 of 11 nights** (`sched-2026-12-10` to `-24`), about $8,134, paper, all filled, every one debated | *[measured 2026-12-25]* `degraded_nights_live.py` |
| Why those nights were degraded | the `operator` app alone, each time: its OpenAI key answers 429 | the same |
| With the debate missing | the buy is dropped by `EXEC-NEV-06`, but only after 900 s, and the sell beside it waits too | *[measured 2026-12-25]* `guard_repro.py`, offline |
| A walk from the `PMRun` up to its run would work, and costs too much | one `RunRequest` four edges up on 67 of 67 `PMRun`s; but the walk reads `MarketData`, about 2.4 MB each, on every poll of the 900 s grace | *[measured 2026-12-25]* live graph |
| The chat app's fallback needs no new code | with the role and probe paths declared, the master hands it `anthropic/claude-opus-5/max` when OpenAI answers 429; it is refused only when both refuse | *[measured 2026-12-25]* `operator_fallback_repro.py`, offline |

**The operator chose, 2026-12-25: only a night whose debate cannot run holds its buys.**

---

## Scope — and what is deliberately NOT here

1. **The failing tests first**, in the six files of the Test plan.
2. **The run says whether its buys are held** (Appendix B): the posture pack marks each app, the
   dispatcher writes `buys_held` on a degraded `RunRequest`, and the notice, the dashboard banner and
   the next-run note say it.
3. **Execution obeys it** (Appendix B): the PM writes the run's id on its `PMRun`, execution reads that
   run and asks before it looks for a debate; a resumed run names itself.
4. **Acceptance checks it** (Appendix B): on a held run, `buys_while_held` must be 0; and only a held
   run is forgiven a missing debate.
5. **The chat app joins the declared candidates** (Appendix B), pack edits only.
6. **The law cycle, the version, and the existing tests that stated the old rule** (Appendix B).

### Out of scope (do NOT build this sprint)

- **`/pause` and `/resume`.** S310.
- **The scorecard's definitions.** An `Escalation` still breaks the unattended clock.
- **Any change to the debate, its posture or its grace.**
- **Serving the chat with a real model in the fleet.** The app keeps its fake client.
- **No contract message, graph label or event, no ADR reversal.**

### The road not taken (LAW-06)

All in [DL-350](../design-log.md) and its amendment 1. The three a builder might reach for: walking the
graph from the `PMRun` (the cost above); execution reading the pack or `degraded_by` itself (an agent
knows no pack; the dispatcher decides once and writes it down); and holding the buys when the run
cannot be found (the debate gate already drops an unreviewed buy, and a lookup miss would stop the book).

---

## The design decisions — made, and recorded in DL-350

1. **D1 — `buys_held` is written once, by the dispatcher, on the `RunRequest`.** The guard, the notice
   and acceptance all read that record.
2. **D2 — silence holds.** An app with no row, a row that does not say, and a degraded run with no
   record all hold the buys. Only an explicit `false` frees them.
3. **D3 — the `PMRun` carries `request_run_id`,** left out when no `MarketData` is linked.
4. **D4 — a held run holds even when its debate arrived.** The operator was told no buy goes out.
5. **D5 — a held night's breach fails acceptance.** That is how the next one is caught by the system.
6. **D6 — a resumed run is judged on its own request,** not on the night it was resumed from.
7. **D7 — the chat app starts on the first vendor that works and never moves while it runs.**
8. **D8 — `0.139.03`, a fix.**

---

## Blast radius — measured 2026-12-25

| What | Detail |
| --- | --- |
| Files changed | 45 (Appendix B): 31 of code, packs, laws and version (`agents/execution/deliberation_faults.py`, `agents/execution/deliberation_gate.py`, `agents/execution/laws/laws.md`, `agents/execution/laws/test-plan.md`, `agents/operator/laws/laws.md`, `agents/operator/laws/test-plan.md`, `agents/operator/settings.py`, `agents/portfolio_manager/laws/laws.md`, `agents/portfolio_manager/laws/test-plan.md`, `agents/portfolio_manager/poll.py`, `contracts/run_posture.py`, `docs/laws/INDEX.md`, `docs/laws/drift-register.md`, `docs/laws/ledger.md`, `orchestration/laws/dispatcher/laws.md`, `orchestration/laws/dispatcher/test-plan.md`, `orchestration/packs/trading_credential_tests.json`, `orchestration/packs/trading_deliberation_view.py`, `orchestration/packs/trading_fill_outcomes.py`, `orchestration/packs/trading_llm.json`, `orchestration/packs/trading_run_postures.json`, `orchestration/packs/trading_run_postures.py`, `orchestration/resume.py`, `orchestration/scheduled_dispatch.py`, `orchestration/scheduled_dispatch_human.py`, `orchestration/telegram_client.py`, `orchestration/telegram_port.py`, `pyproject.toml`, `surfaces/dashboard/static/verdict.js`, `surfaces/queries/fleet_check.py`, `uv.lock`) and 14 existing test files; plus 6 new test files |
| Agents affected | `portfolio_manager` (one property written), `execution` (the guard), `operator` (settings text; its vendor is chosen by the master), the dispatcher, the dashboard. The master's code is unchanged; two of its packs change |
| Contract change? | `contracts/run_posture.py`: a property name and a reader; no message model |
| Graph vocabulary change? | no: `RunRequest` and `PMRun` properties are not enforced |
| New env keys / tunables | none declared by us; the master hands the chat app its vendor, model, effort and fallbacks |
| Fidelity count | **restarts**: `contracts/` and `agents/portfolio_manager/` are in `DECISION_PATHS` (`scripts/replay_fidelity_git.py`). No buy or sell decision changes on a normal night |
| Deploy implication | image retag of the whole fleet, then the `llm-candidates` step (the chat app's keys and both packs on the master); on the operator's word, outside the run window |
| Rollback | back to `s308` and the two old packs sent again. The new properties are ignored by the old code |

---

## Steps, in order

1. **Read the laws** (MUST RULE above) and write the Law reading record.
2. **Write the six new test files first** and watch them fail. Paste the red output.
3. **Apply Appendix B** with `git apply`; check the blob ids.
4. **Run the tests green.** Paste the output.
5. **Prove the guards can fail** — Appendix C's twenty-four breaks, each red, each restored.
6. **`make ci` green** — every step, **redirected to a file, never piped**.
7. **Fill the handback sections** at the bottom of this file.

---

## Test plan

Six new files, yours to write, with exactly these names. All must collect on the unchanged code: reach
`buys_are_held` through `deliberation_gate` and `failures_hold_buys` through `import_module(...)`, as
attributes, never by a `from ... import` of a name that does not exist yet.

**`orchestration/tests/test_degraded_night.py`** — whole nights. The dispatcher places the run
(`dispatch_with_human_answer`, a `FleetPreflight` seeded by `preflight`, `FakeTelegram`), then
`cascade_once` runs every agent with `PaperBroker` and the provider on `orchestration.tests.helpers.source`
(`max_staleness_days=7`). No node is seeded under a hand-written id: that is the point. As-of is
**today** (the fixture's bars end on the day the test runs), the calendar calls every day a session, the
universe is AAPL and MSFT. The debate's `FakeLLMClient` answers `DECISION UNDER TEST` with
`{"ruling": "uphold", "rationale": "ok"}`; no debate means `deliberation_llm=None`. *Chat* is a failure
of `operator` alone, *debate* one of `deliberator-manager`.

| # | Test | Plants | Must prove |
| --- | --- | --- | --- |
| N1 | 🪤 `test_a_normal_night_buys_in_this_fixture` (`EXEC-NEV-07`) | no failure, a debate | the control: `applied`, AAPL and MSFT bought, no notice, no `buys_while_held` observed. Without it N2 proves nothing |
| N2 | 🎯 `test_a_night_whose_debate_cannot_run_sends_no_buy` (`EXEC-NEV-07`, `DSP-OUT-04`, `DSP-OUT-05`), two cases | *debate*; with and without a debate arriving | told held; `held_degraded`, no buy; `buys_while_held` observed 0 and not a breach |
| N3 | 🎯 `test_a_night_without_the_operator_app_buys_after_its_debate` (the same) | *chat*, a debate | the run is degraded, told free; `applied`, AAPL and MSFT bought |
| N4 | `test_a_missing_debate_is_a_skip_only_when_the_buys_were_held` (`DSP-OUT-06`) | *debate*, then *chat*, no debate | the deliberation stage reads `skipped - degraded run`, then not reached |
| N5 | 🎯 `test_acceptance_fails_a_held_night_that_sent_a_buy` (`DSP-OUT-06`, `EXEC-NEV-07`) | *debate*, then a buy `Fill` merged at `<PMRun key>:AAPL:buy` | `buys_while_held` is a breach and the verdict is `FAIL` |
| N6 | `test_a_resumed_run_is_judged_on_its_own_request` (`EXEC-NEV-07`) | a held night resumed from `execution` | the clone's `request_run_id` is the child's run id; the source's buys are held, the clone's are not |

**`agents/execution/tests/test_buys_held_gate.py`** — the guard alone, on one `PMRun` holding a buy
(AAPL) and a sell (MSFT), created now, `binding` with 900 s, the `RunRequest` at
`run-request:sched-2026-12-21`.

| # | Test | Plants | Must prove |
| --- | --- | --- | --- |
| G1 | 🎯 `test_a_run_placed_with_its_buys_held_sends_the_sell_at_once` (`EXEC-NEV-07`), three cases | degraded with `buys_held` true, absent, `None` | pending at once; `held_degraded`; only MSFT sent |
| G2 | 🎯 `test_a_debate_that_arrived_does_not_free_a_held_run` (`EXEC-NEV-07`) | held, a debate that vetoed nothing | `held_degraded`; only MSFT sent |
| G3 | `test_a_held_run_with_nothing_to_buy_is_not_a_held_night` (`EXEC-NEV-07`, `EXEC-OUT-09`) | held, the sell alone | `not_required`; MSFT sent |
| G4 | 🪤 `test_a_degraded_run_whose_buys_are_free_waits_for_its_debate` (`EXEC-NEV-06`, `EXEC-NEV-07`) | `buys_held` false, no debate | nothing pending |
| G5 | `test_a_degraded_run_whose_buys_are_free_sends_what_the_debate_leaves` (`EXEC-NEV-07`) | `buys_held` false, a debate that vetoes nothing, then AAPL | both sent; then only MSFT |
| G6 | 🪤 `test_without_a_held_run_the_buy_waits_for_the_debate` (`EXEC-NEV-06`), three cases | a normal run; a held run the `PMRun` does not name; no `RunRequest` | nothing pending |

**`orchestration/tests/test_degraded_buys_declared.py`** — what the dispatcher writes and says.

| # | Test | Plants | Must prove |
| --- | --- | --- | --- |
| D1 | 🎯 `test_the_run_records_whether_its_buys_are_held` (`DSP-OUT-04`), five cases | `operator`; each deliberator; `operator` with a deliberator | `buys_held` false for the first, true for the rest |
| D2 | 🪤 `test_a_normal_run_records_nothing_about_its_buys` (`DSP-OUT-01`, `DSP-OUT-04`) | a passing check | no `buys_held` property |
| D3 | `test_an_agent_the_pack_does_not_free_holds_the_buys` (`DSP-OUT-04`) | a pack with a silent row and a `false` row (`resources.files` replaced) | both are degradable; free alone frees; free with silent holds; an unlisted app holds |
| D4 | `test_the_notice_says_what_the_run_will_do` (`DSP-OUT-05`), two cases | `TelegramClient` with a recording sender | the text ends with `No new buys tonight; sync, stops and the monitor run.` or `Buys, exits and stops run as usual.`, and carries no buttons |

**The other three:**

| # | Test, in file | Plants | Must prove |
| --- | --- | --- | --- |
| P1 | 🎯 `test_a_pm_run_names_the_run_its_market_data_was_ingested_for` (`PM-OBS-01`), `agents/portfolio_manager/tests/test_pm_run_names_its_run.py` | `_seed_analyst_run` of `test_pm_poll.py` with market data | `request_run_id` is the `MarketData`'s `run_id` and not the `PMRun`'s key |
| P2 | `test_a_pm_run_with_no_market_data_names_no_run` (`PM-OBS-01`), the same file | without market data | the property is absent, not empty |
| U1 | 🎯 `test_the_alert_says_what_the_run_will_do` (`DSP-OUT-04`), three cases, `surfaces/tests/test_fleet_check_buys.py` | a failed `FleetPreflight` for `operator`; a deliberator; both | state `degraded`; headline `Tonight's run trades as usual — the fleet check is failing`, or the present no-new-buys one; `buys_held` beside it; the summary starts with the headline |
| U2 | `test_the_next_fire_note_reads_the_same_field` (`DSP-OUT-04`), the same file | the text of `verdict.js` | `readinessSuffix` tests `readiness.buys_held === false` and holds both suffixes, and the held one for a run that is not degraded |
| O1 | 🎯 `test_the_operator_starts_on_the_first_vendor_that_works` (`MST-OUT-05`, `MST-FAIL-08`, `OPR-DEP-01`), two cases, `tests/test_operator_candidates.py` | `world(first=200)`, then `world(first=429)` | both candidates probed; the chosen vendor's key handed over, OpenAI's only when it answered; no `Escalation`; no fleet failure; `OperatorSettings` built from the reply's config resolves to the chosen vendor, model and effort |
| O2 | `test_both_vendors_refused_still_refuses_the_operator` (`MST-NEV-06`, `MST-FAIL-08`), the same file | both refuse | `ActivationRefused`, one `Escalation`, the fleet check names `operator` |

**Existing tests that stated the old rule: 14 files, edited in Appendix B, not by you.** They seeded the
`RunRequest` under the PM's id, called the notice without `buys_held`, or used the chat app as the
example of a role with one vendor (that example is now a role the test leaves undeclared).

**The red run, the planner's tests on the unchanged code** (26 failed, 9 passed; your tests should fail and pass by the same names):

```text
FAILED agents/execution/tests/test_buys_held_gate.py::test_a_run_placed_with_its_buys_held_sends_the_sell_at_once  (3 cases)
FAILED agents/execution/tests/test_buys_held_gate.py::test_a_debate_that_arrived_does_not_free_a_held_run
FAILED agents/portfolio_manager/tests/test_pm_run_names_its_run.py::test_a_pm_run_names_the_run_its_market_data_was_ingested_for
FAILED orchestration/tests/test_degraded_buys_declared.py::test_the_run_records_whether_its_buys_are_held  (5 cases)
FAILED orchestration/tests/test_degraded_buys_declared.py::test_an_agent_the_pack_does_not_free_holds_the_buys
FAILED orchestration/tests/test_degraded_buys_declared.py::test_the_notice_says_what_the_run_will_do  (2 cases)
FAILED orchestration/tests/test_degraded_night.py::test_a_night_whose_debate_cannot_run_sends_no_buy  (2 cases)
FAILED orchestration/tests/test_degraded_night.py::test_a_night_without_the_operator_app_buys_after_its_debate
FAILED orchestration/tests/test_degraded_night.py::test_a_missing_debate_is_a_skip_only_when_the_buys_were_held
FAILED orchestration/tests/test_degraded_night.py::test_acceptance_fails_a_held_night_that_sent_a_buy
FAILED orchestration/tests/test_degraded_night.py::test_a_resumed_run_is_judged_on_its_own_request
FAILED surfaces/tests/test_fleet_check_buys.py::test_the_alert_says_what_the_run_will_do  (3 cases)
FAILED surfaces/tests/test_fleet_check_buys.py::test_the_next_fire_note_reads_the_same_field
FAILED tests/test_operator_candidates.py::test_the_operator_starts_on_the_first_vendor_that_works  (2 cases)
FAILED tests/test_operator_candidates.py::test_both_vendors_refused_still_refuses_the_operator
PASSED agents/execution/tests/test_buys_held_gate.py::test_a_held_run_with_nothing_to_buy_is_not_a_held_night
PASSED agents/execution/tests/test_buys_held_gate.py::test_a_degraded_run_whose_buys_are_free_waits_for_its_debate
PASSED agents/execution/tests/test_buys_held_gate.py::test_a_degraded_run_whose_buys_are_free_sends_what_the_debate_leaves
PASSED agents/execution/tests/test_buys_held_gate.py::test_without_a_held_run_the_buy_waits_for_the_debate  (3 cases)
PASSED agents/portfolio_manager/tests/test_pm_run_names_its_run.py::test_a_pm_run_with_no_market_data_names_no_run
PASSED orchestration/tests/test_degraded_buys_declared.py::test_a_normal_run_records_nothing_about_its_buys
PASSED orchestration/tests/test_degraded_night.py::test_a_normal_night_buys_in_this_fixture
```

The nine that pass hold what must not change. A `KeyError: 'buys_held'` is the unchanged code not saying
whether the buys are held; it is the failure looked for.

---

## Success factors

- [x] The red run on the unchanged code matches the one above (output pasted).
- [x] Every Appendix B file equals its blob id after `git apply`.
- [x] The six new files green, and every existing test green with no edit of yours.
- [x] Law cycle: `EXEC-NEV-07` proven, execution v1.17, 45 / 70; the other three books as in Appendix B.
- [x] Appendix C's twenty-four breaks each red on their named test, each restored.
- [x] Every touched module < 200 lines.
- [x] `make ci` exit 0, 100.00 % coverage (a step the sandbox cannot run named "not done"): the sandbox could not run the audit; the remote gate ran every step on `42717bfb`, green.

---

## Traps

🪤 **A `PMRun`'s id is not the run's id.** `pm-run-...` is the PM's; `sched-...` is the run's. Seeding a
`RunRequest` under the PM's id is the mistake that hid this fault for three months.
🪤 **The whole-night fixture buys only on today's bars.** With a fixed date it buys nothing and N2 passes
for the wrong reason; N1 is there to catch that.
🪤 **`agents/master/tests` may not import `agents.operator`** (import-linter), so O1 and O2 live in `tests/`.
🪤 **The chat app's default settings equal the second candidate.** The 429 case alone would pass with
every key misnamed; the 200 case catches it.
🪤 **`FakeTelegram.degraded_sent` holds `buys_held` only after Appendix B.** On the unchanged code N2, N3
fail there with a `KeyError`: that is a red, not a broken test.

---

## Guardrails (every sprint)

- No agent imports another agent; kernel imports nothing above it (`import-linter`).
- Every module < 200 lines (warn at 150). 📌 After Appendix B: `resume.py` **195**,
  `scheduled_dispatch.py` **191**, `scheduled_dispatch_human.py` **177**, `deliberation_gate.py` **171**,
  `telegram_client.py` **149**. Do not grow them.
- Module docstring declares `Agent:` / `Role:` / `External I/O:`.
- `make ci` **every step** green, **100.00 %**. **Never measure the gate through a pipe.**
- The version bump is Appendix B's; no `uv lock`, no `uv sync`.
- Secrets never through the worktree — the worktree has **no `.env`**, and nothing here needs one.

---

## Sequencing after merge (the planner's)

1. The planner's tests in place of the builder's; Appendix C's breaks against the builder's tests; push;
   **`make gate-ran`** from `../ta-s309` (check the SHA); CodeQL set-diff after the branch's CI;
   fast-forward `main`; tag `v0.139.03`.
2. **F1, $0:** on merged `main`, `guard_repro.py` and `operator_fallback_repro.py` from the kit, brought
   to the new names: a held night sends its sell at once and no buy; the chat app starts on Anthropic
   when OpenAI answers 429.
3. **Deploy, on the operator's word:** images from merged `main`, retag of the whole fleet, then
   `llm-candidates`; read back. Outside the run window. Rollback in the Blast radius row.
4. **F2, the first `sched-` run after it:** the fleet check passes with OpenAI still refused; the chat
   app's `AgentInstance` records `llm_candidate` `anthropic/claude-opus-5/max`; no `Escalation`; the
   `RunRequest` is not degraded; the `PMRun`'s `request_run_id` is the `sched-` id; ACCEPTANCE PASS; the
   scorecard counts the session unattended. Work-queue 152 closes here.
5. **Not proven live by F2: a held night.** The next one needs both vendors to refuse a debating app.
   When it comes, acceptance itself checks it.

---

## Handover — paste this to Codex

```text
You are building Sprint 309 in the worktree ../ta-s309, on the branch
sprint-309-a-degraded-night-does-what-its-notice-says. Never work on main.

Read docs/sprints/sprint-309-a-degraded-night-does-what-its-notice-says.md, whole, before anything
else. It is the spec, and its bottom sections are your handback. Every decision is made: Appendix B is
the whole production change (45 files, the law text, the version and the edits to existing tests
included), and you write the six new test files.

In order:
1. Read the laws.md and test-plan.md of agents/execution, agents/portfolio_manager, agents/operator,
   agents/master and orchestration/laws/dispatcher, surfaces/laws, docs/laws/conventions.md,
   docs/laws/drift-register.md, and DL-350 with its amendment 1 in docs/design-log.md. Fill the Law
   reading record in the spec BEFORE any change. The law-cycle answer: Yes, contracts/run_posture.py
   changes and five clauses are amended; none is added; all of it is written in full in Appendix B.
2. Write the six new test files as the Test plan describes, with exactly those file and test names,
   each docstring citing the clauses named for it:
     agents/execution/tests/test_buys_held_gate.py
     agents/portfolio_manager/tests/test_pm_run_names_its_run.py
     orchestration/tests/test_degraded_buys_declared.py
     orchestration/tests/test_degraded_night.py
     surfaces/tests/test_fleet_check_buys.py
     tests/test_operator_candidates.py
   On the unchanged code, with PYTHON_DOTENV_DISABLED=1, run
     uv run --no-sync pytest <the six files> --no-cov -q -p no:cacheprovider
   and paste the output into the Closeout. Expected: 26 failed, 9 passed. No file may fail to collect.
3. Apply Appendix B: save its diff block to a file outside the repository's tracked files and run
   git apply on it. Then git hash-object on the 45 files must print the blob ids Appendix B gives.
4. Run, with PYTHON_DOTENV_DISABLED=1, the six files again (expected: 35 passed with the planner's; your cases may count differently), then
     uv run --no-sync pytest agents/execution agents/portfolio_manager agents/master agents/operator orchestration surfaces tests/test_fallback_delivery.py --no-cov -q -p no:cacheprovider
   Expected: 0 failed.
5. Plant the 24 breaks of Appendix C one at a time. Each must go red on the test named for it.
   Restore each with git checkout of that file before the next (commit your work first).
6. Run uv run --no-sync ruff format on your test files, then make ci redirected to a file, and read
   the file. If a step cannot run in your sandbox (the dependency audit needs a network), say
   "not done" for that step and paste its lines.
7. Fill Test plan results, Closeout and Return notes; set Status to BUILT here and in this sprint's
   row of docs/sprints/README.md (the row's status cell must lead with BUILT). Commit on the branch.

DO NOT: run uv lock or uv sync; change the version beyond Appendix B; make any network call; read
the live graph; change any file Appendix B does not name except the six new test files, this spec and
docs/sprints/README.md; edit any existing test beyond Appendix B; add a design-log entry; edit
docs/STATE.md, docs/work-queue.md or docs/design-log.md; add a noqa; paste a whole make ci log into
the spec; measure make ci through a pipe.

Traps: a PMRun's id is the PM's, not the run's, so never seed a RunRequest under it; the whole-night
fixture buys only when as-of is today, and N1 is the control that proves it; a name that does not
exist yet is reached as an attribute, or the file will not collect on the unchanged code; O1 and O2
live in tests/, because agents.master may not import agents.operator; apply the diff, never retype it;
ruff format is a pre-commit hook; every module under 200 lines.

Two tiers of trouble. A wrong path, count or command in this spec whose intent is plain: correct
it, go on, and record it in the Return notes. A blob id that does not match after a clean git
apply, a law that contradicts the spec, an existing test that fails, or a break that stays green:
STOP and report. State anything not done as "not done" or "verified failing". Never write a Result
for work you have not done.

Handback checklist, each answered in the Closeout:
 1. Law reading record filled before the first change; the law-cycle answer with its reason.
 2. Red output of step 2 pasted.
 3. The 45 blob ids after git apply, as printed.
 4. Green output of step 4 pasted.
 5. git diff --stat against the base: exactly Appendix B's 45 files, the six new test files, this
    spec and docs/sprints/README.md.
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
| Execution held-buy gate and evidence | `agents/execution/laws/laws.md`, `test-plan.md` (v1.16) | `EXEC-NEV-06`, `EXEC-NEV-07`, `EXEC-OUT-09` | The buy-hold guard must preserve the binding debate gate and record its status. |
| PM run identity | `agents/portfolio_manager/laws/laws.md`, `test-plan.md` (v1.12) | `PM-OBS-01` | Use the request id carried by the linked market data. |
| Run placement, notices, acceptance and resume | `orchestration/laws/dispatcher/laws.md`, `test-plan.md` (v1.16) | `DSP-OUT-01`, `DSP-OUT-04`, `DSP-OUT-05`, `DSP-OUT-06` | Keep normal placement free of degraded properties and read the pack's acceptance verdict. |
| LLM candidates and credential probes | `agents/master/laws/laws.md`, `test-plan.md` (v1.12) | `MST-OUT-05`, `MST-FAIL-08`, `MST-NEV-06`, `MST-NEV-07` | Master already owns candidate selection and the key handover. |
| Operator startup and runtime provider | `agents/operator/laws/laws.md`, `test-plan.md` (v1.10) | `OPR-DEP-01`, law conventions §5 | DL-350 amendment 2 resolves the conflict. The operator uses the provider in its activation configuration throughout the run. |
| Dashboard readiness and next fire | `surfaces/laws/laws.md`, `test-plan.md` (v1.10) | `SRF-NEV-02`, `SRF-DEP-01`, `DSP-OUT-04` | Project readiness evidence in plain language. |

Read [law conventions](../laws/conventions.md), [DRIFT-120](../laws/drift-register.md) and
[DL-350 with amendment 1](../design-log.md) before this record and before any source or test change.

**Law-cycle question — does this sprint change `contracts/` or add a new guarantee?** Yes.
Appendix B specifies a property name and reader in `contracts/run_posture.py`. It amends
`EXEC-NEV-07`, `PM-OBS-01`, `DSP-OUT-04`, `DSP-OUT-05`, and `OPR-DEP-01`. It adds no clause.

**Contradictions found between a law and this spec:** Verified by reading. [Law conventions §5](../laws/conventions.md#5-the-independence-rule)
forbids an agent's locked book from naming another agent or describing its behavior and assigns
choreography to [the flow document](../laws/flow.md). Appendix B adds to `OPR-DEP-01` that the
declared provider is “the one the master hands over at activation, from the pack's candidates.”
That sentence both names master and specifies its behavior. `MST-OUT-05` already defines the
selection and handover guarantee. The build stopped for this conflict. **Resolved by DL-350 amendment 2 (2026-12-26).**
The regenerated Appendix B describes the operator's activation configuration and fixed runtime
provider. The six updated law-document blob ids are the ones this build must match.

**Laws found silent where a decision was needed:** No additional decision identified. DL-350
amendment 1 specifies the request id, buy-hold policy and acceptance behavior.

**Clauses that were ⬜ and are now proven:** `EXEC-NEV-07` has passing tests in the focused
and neighboring suites. Appendix B records execution v1.17 and 45 / 70 proven clauses.

---

## Test plan results — fill at handback

| Plan # | Final test name | File | Status | Clause(s) cited |
| --- | --- | --- | --- | --- |
| N1 | `test_a_normal_night_buys_in_this_fixture` | `orchestration/tests/test_degraded_night.py` | Pass | `EXEC-NEV-07` |
| N2 | `test_a_night_whose_debate_cannot_run_sends_no_buy` | `orchestration/tests/test_degraded_night.py` | Pass | `EXEC-NEV-07`, `DSP-OUT-04`, `DSP-OUT-05` |
| N3 | `test_a_night_without_the_operator_app_buys_after_its_debate` | `orchestration/tests/test_degraded_night.py` | Pass | `EXEC-NEV-07`, `DSP-OUT-04`, `DSP-OUT-05` |
| N4 | `test_a_missing_debate_is_a_skip_only_when_the_buys_were_held` | `orchestration/tests/test_degraded_night.py` | Pass | `DSP-OUT-06` |
| N5 | `test_acceptance_fails_a_held_night_that_sent_a_buy` | `orchestration/tests/test_degraded_night.py` | Pass | `DSP-OUT-06`, `EXEC-NEV-07` |
| N6 | `test_a_resumed_run_is_judged_on_its_own_request` | `orchestration/tests/test_degraded_night.py` | Pass | `EXEC-NEV-07` |
| G1 | `test_a_run_placed_with_its_buys_held_sends_the_sell_at_once` | `agents/execution/tests/test_buys_held_gate.py` | Pass | `EXEC-NEV-07` |
| G2 | `test_a_debate_that_arrived_does_not_free_a_held_run` | `agents/execution/tests/test_buys_held_gate.py` | Pass | `EXEC-NEV-07` |
| G3 | `test_a_held_run_with_nothing_to_buy_is_not_a_held_night` | `agents/execution/tests/test_buys_held_gate.py` | Pass | `EXEC-NEV-07`, `EXEC-OUT-09` |
| G4 | `test_a_degraded_run_whose_buys_are_free_waits_for_its_debate` | `agents/execution/tests/test_buys_held_gate.py` | Pass | `EXEC-NEV-06`, `EXEC-NEV-07` |
| G5 | `test_a_degraded_run_whose_buys_are_free_sends_what_the_debate_leaves` | `agents/execution/tests/test_buys_held_gate.py` | Pass | `EXEC-NEV-07` |
| G6 | `test_without_a_held_run_the_buy_waits_for_the_debate` | `agents/execution/tests/test_buys_held_gate.py` | Pass | `EXEC-NEV-06` |
| D1 | `test_the_run_records_whether_its_buys_are_held` | `orchestration/tests/test_degraded_buys_declared.py` | Pass | `DSP-OUT-04` |
| D2 | `test_a_normal_run_records_nothing_about_its_buys` | `orchestration/tests/test_degraded_buys_declared.py` | Pass | `DSP-OUT-01`, `DSP-OUT-04` |
| D3 | `test_an_agent_the_pack_does_not_free_holds_the_buys` | `orchestration/tests/test_degraded_buys_declared.py` | Pass | `DSP-OUT-04` |
| D4 | `test_the_notice_says_what_the_run_will_do` | `orchestration/tests/test_degraded_buys_declared.py` | Pass | `DSP-OUT-05` |
| P1 | `test_a_pm_run_names_the_run_its_market_data_was_ingested_for` | `agents/portfolio_manager/tests/test_pm_run_names_its_run.py` | Pass | `PM-OBS-01` |
| P2 | `test_a_pm_run_with_no_market_data_names_no_run` | `agents/portfolio_manager/tests/test_pm_run_names_its_run.py` | Pass | `PM-OBS-01` |
| U1 | `test_the_alert_says_what_the_run_will_do` | `surfaces/tests/test_fleet_check_buys.py` | Pass | `DSP-OUT-04` |
| U2 | `test_the_next_fire_note_reads_the_same_field` | `surfaces/tests/test_fleet_check_buys.py` | Pass | `DSP-OUT-04` |
| O1 | `test_the_operator_starts_on_the_first_vendor_that_works` | `tests/test_operator_candidates.py` | Pass | `MST-OUT-05`, `MST-FAIL-08`, `OPR-DEP-01` |
| O2 | `test_both_vendors_refused_still_refuses_the_operator` | `tests/test_operator_candidates.py` | Pass | `MST-NEV-06`, `MST-FAIL-08` |

**Tests added beyond the plan:** None.

---

## Closeout — evidence

**Status:** BUILT in this handover and the README row. The local dependency audit is not done.

**Tree the proofs ran in (and `.env` present?):** `../ta-s309`, branch
`sprint-309-a-degraded-night-does-what-its-notice-says`. Base `4b4568bd`.
The tree held no `.env`. The pytest runs used `PYTHON_DOTENV_DISABLED=1`.

**Result:** Built `0.139.03` at commit `346deaa8b96948721070375dc6225712e7b5d204`. The law reading preceded the tests,
with the prior conflict resolved by DL-350 amendment 2. On the unchanged base the six files
gave 26 expected failures and 9 passes. The corrected build gave 35 passes and the neighboring
suite gave 2,108 passes. All 45 Appendix B blobs matched. All 24 planted breaks went red and
were restored.

**Files changed:** Exactly 53 paths relative to base `4b4568bd`. They comprise the 45 Appendix B
paths, the six new tests, this spec and the sprint README.

```text
 agents/execution/deliberation_faults.py                               |   4 +-
 agents/execution/deliberation_gate.py                                 |  27 ++--
 agents/execution/laws/laws.md                                         |  18 ++-
 agents/execution/laws/test-plan.md                                    |   2 +-
 agents/execution/tests/test_buys_held_gate.py                         | 130 ++++++++++++++++
 agents/execution/tests/test_deliberation_posture_degraded.py          |  16 +-
 agents/master/tests/candidate_testkit.py                              |   6 +-
 agents/master/tests/test_candidate_activation.py                      |   4 +-
 agents/master/tests/test_candidate_declaration.py                     |   5 +
 agents/master/tests/test_candidate_expansion.py                       |   6 +-
 agents/master/tests/test_candidate_fleet.py                           |   3 +-
 agents/master/tests/test_fallback_declaration.py                      |   9 +-
 agents/master/tests/test_fallback_handover.py                         |   5 +-
 agents/operator/laws/laws.md                                          |  14 +-
 agents/operator/laws/test-plan.md                                     |   2 +-
 agents/operator/settings.py                                           |   2 +-
 agents/portfolio_manager/laws/laws.md                                 |  11 +-
 agents/portfolio_manager/laws/test-plan.md                            |   2 +-
 agents/portfolio_manager/poll.py                                      |  10 +-
 agents/portfolio_manager/tests/test_pm_run_names_its_run.py           |  31 ++++
 agents/portfolio_manager/tests/test_pm_run_record.py                  |   1 +
 contracts/run_posture.py                                              |  10 ++
 docs/laws/INDEX.md                                                    |   8 +-
 docs/laws/drift-register.md                                           |   2 +-
 docs/laws/ledger.md                                                   |   8 +-
 docs/sprints/README.md                                                |   2 +-
 docs/sprints/sprint-309-a-degraded-night-does-what-its-notice-says.md | 566 +++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++----
 orchestration/laws/dispatcher/laws.md                                 |  15 +-
 orchestration/laws/dispatcher/test-plan.md                            |   4 +-
 orchestration/packs/trading_credential_tests.json                     |   6 +-
 orchestration/packs/trading_deliberation_view.py                      |   6 +-
 orchestration/packs/trading_fill_outcomes.py                          |  29 +++-
 orchestration/packs/trading_llm.json                                  |   8 +-
 orchestration/packs/trading_run_postures.json                         |   6 +-
 orchestration/packs/trading_run_postures.py                           |  30 +++-
 orchestration/resume.py                                               |   1 +
 orchestration/scheduled_dispatch.py                                   |  18 ++-
 orchestration/scheduled_dispatch_human.py                             |   6 +-
 orchestration/telegram_client.py                                      |  10 +-
 orchestration/telegram_port.py                                        |   4 +-
 orchestration/tests/scheduled_dispatch_human_helpers.py               |   6 +-
 orchestration/tests/test_degraded_buys_declared.py                    | 117 ++++++++++++++
 orchestration/tests/test_degraded_night.py                            | 181 ++++++++++++++++++++++
 orchestration/tests/test_scheduled_dispatch_degraded_notices.py       |   3 +
 orchestration/tests/test_scheduled_dispatch_human_edges.py            |   2 +-
 orchestration/tests/test_telegram_refusals.py                         |   4 +-
 pyproject.toml                                                        |   2 +-
 surfaces/dashboard/static/verdict.js                                  |   3 +-
 surfaces/queries/fleet_check.py                                       |  11 +-
 surfaces/tests/test_fleet_check_buys.py                               |  61 ++++++++
 tests/test_fallback_delivery.py                                       |  14 +-
 tests/test_operator_candidates.py                                     |  57 +++++++
 uv.lock                                                               |   2 +-
 53 files changed, 1371 insertions(+), 139 deletions(-)
```

**Design decisions:** recorded as [`DL-350`](../design-log.md) by the planner; nothing new.

**Proof — the red run first:** The six final tests on unchanged production code at
`4b4568bd`, with `PYTHON_DOTENV_DISABLED=1`, exited 1. All 35 cases collected.

```text
C:\Users\yury_\Downloads\project\ta-s309\.venv\Lib\site-packages\pytest_asyncio\plugin.py:306: PytestDeprecationWarning: The configuration option "asyncio_default_fixture_loop_scope" is unset.
The event loop scope for asynchronous fixtures will default to the fixture scope. Future versions of pytest-asyncio will default the loop scope for asynchronous fixtures to "function" scope. Set the default fixture loop scope explicitly in order to avoid unexpected behavior in the future. Valid fixture loop scopes are: "function", "class", "module", "package", "session". Set it to "fixture-scope" to keep the current behavior.

  warnings.warn(PytestDeprecationWarning(_DEFAULT_FIXTURE_LOOP_SCOPE_UNSET))
FFFF......F.FFFFF.FFF.FFFFFFFFFFFFF                                      [100%]
================================== FAILURES ===================================
______ test_a_run_placed_with_its_buys_held_sends_the_sell_at_once[true] ______
agents\execution\tests\test_buys_held_gate.py:79: in test_a_run_placed_with_its_buys_held_sends_the_sell_at_once
    assert [
E   AssertionError: assert [] == ['pm-run-fixture']
E
E     Right contains one more item: 'pm-run-fixture'
E     Use -v to get more diff
_____ test_a_run_placed_with_its_buys_held_sends_the_sell_at_once[absent] _____
agents\execution\tests\test_buys_held_gate.py:79: in test_a_run_placed_with_its_buys_held_sends_the_sell_at_once
    assert [
E   AssertionError: assert [] == ['pm-run-fixture']
E
E     Right contains one more item: 'pm-run-fixture'
E     Use -v to get more diff
______ test_a_run_placed_with_its_buys_held_sends_the_sell_at_once[null] ______
agents\execution\tests\test_buys_held_gate.py:79: in test_a_run_placed_with_its_buys_held_sends_the_sell_at_once
    assert [
E   AssertionError: assert [] == ['pm-run-fixture']
E
E     Right contains one more item: 'pm-run-fixture'
E     Use -v to get more diff
_____________ test_a_debate_that_arrived_does_not_free_a_held_run _____________
agents\execution\tests\test_buys_held_gate.py:90: in test_a_debate_that_arrived_does_not_free_a_held_run
    assert _execute(graph, pm) == ("held_degraded", {("MSFT", "sell")})
E   AssertionError: assert ('applied', {...FT', 'sell')}) == ('held_degrad...FT', 'sell')})
E
E     At index 0 diff: 'applied' != 'held_degraded'
E     Use -v to get more diff
________ test_a_pm_run_names_the_run_its_market_data_was_ingested_for _________
agents\portfolio_manager\tests\test_pm_run_names_its_run.py:20: in test_a_pm_run_names_the_run_its_market_data_was_ingested_for
    assert pm.props["request_run_id"] == market.props["run_id"]
           ^^^^^^^^^^^^^^^^^^^^^^^^^^
E   KeyError: 'request_run_id'
________ test_the_run_records_whether_its_buys_are_held[agents0-False] ________
orchestration\tests\test_degraded_buys_declared.py:57: in test_the_run_records_whether_its_buys_are_held
    assert run.props["buys_held"] is held
           ^^^^^^^^^^^^^^^^^^^^^^
E   KeyError: 'buys_held'
________ test_the_run_records_whether_its_buys_are_held[agents1-True] _________
orchestration\tests\test_degraded_buys_declared.py:57: in test_the_run_records_whether_its_buys_are_held
    assert run.props["buys_held"] is held
           ^^^^^^^^^^^^^^^^^^^^^^
E   KeyError: 'buys_held'
________ test_the_run_records_whether_its_buys_are_held[agents2-True] _________
orchestration\tests\test_degraded_buys_declared.py:57: in test_the_run_records_whether_its_buys_are_held
    assert run.props["buys_held"] is held
           ^^^^^^^^^^^^^^^^^^^^^^
E   KeyError: 'buys_held'
________ test_the_run_records_whether_its_buys_are_held[agents3-True] _________
orchestration\tests\test_degraded_buys_declared.py:57: in test_the_run_records_whether_its_buys_are_held
    assert run.props["buys_held"] is held
           ^^^^^^^^^^^^^^^^^^^^^^
E   KeyError: 'buys_held'
________ test_the_run_records_whether_its_buys_are_held[agents4-True] _________
orchestration\tests\test_degraded_buys_declared.py:57: in test_the_run_records_whether_its_buys_are_held
    assert run.props["buys_held"] is held
           ^^^^^^^^^^^^^^^^^^^^^^
E   KeyError: 'buys_held'
_____________ test_an_agent_the_pack_does_not_free_holds_the_buys _____________
orchestration\tests\test_degraded_buys_declared.py:86: in test_an_agent_the_pack_does_not_free_holds_the_buys
    assert pack.failures_hold_buys((_failure("free"),)) is False
           ^^^^^^^^^^^^^^^^^^^^^^^
E   AttributeError: module 'orchestration.packs.trading_run_postures' has no attribute 'failures_hold_buys'
_ test_the_notice_says_what_the_run_will_do[True-No new buys tonight; sync, stops and the monitor run.] _
orchestration\tests\test_degraded_buys_declared.py:110: in test_the_notice_says_what_the_run_will_do
    telegram.send_degraded_notice(
E   TypeError: TelegramClient.send_degraded_notice() got an unexpected keyword argument 'buys_held'
_ test_the_notice_says_what_the_run_will_do[False-Buys, exits and stops run as usual.] _
orchestration\tests\test_degraded_buys_declared.py:110: in test_the_notice_says_what_the_run_will_do
    telegram.send_degraded_notice(
E   TypeError: TelegramClient.send_degraded_notice() got an unexpected keyword argument 'buys_held'
_________ test_a_night_whose_debate_cannot_run_sends_no_buy[arrived] __________
orchestration\tests\test_degraded_night.py:120: in test_a_night_whose_debate_cannot_run_sends_no_buy
    assert notice["buys_held"] is True
           ^^^^^^^^^^^^^^^^^^^
E   KeyError: 'buys_held'
_________ test_a_night_whose_debate_cannot_run_sends_no_buy[missing] __________
orchestration\tests\test_degraded_night.py:120: in test_a_night_whose_debate_cannot_run_sends_no_buy
    assert notice["buys_held"] is True
           ^^^^^^^^^^^^^^^^^^^
E   KeyError: 'buys_held'
_________ test_a_night_without_the_operator_app_buys_after_its_debate _________
orchestration\tests\test_degraded_night.py:139: in test_a_night_without_the_operator_app_buys_after_its_debate
    assert notice["buys_held"] is False
           ^^^^^^^^^^^^^^^^^^^
E   KeyError: 'buys_held'
________ test_a_missing_debate_is_a_skip_only_when_the_buys_were_held _________
orchestration\tests\test_degraded_night.py:152: in test_a_missing_debate_is_a_skip_only_when_the_buys_were_held
    assert not _stage(free, free_id, "deliberation").reached
E   AssertionError: assert not True
E    +  where True = StageView(name='deliberation', trigger='PMRun(pm)', observed={'reviewed': 0, 'debates': 0, 'skipped_degraded': 1}, reached=True, checks=(), outputs=('skipped - degraded run',)).reached
E    +    where StageView(name='deliberation', trigger='PMRun(pm)', observed={'reviewed': 0, 'debates': 0, 'skipped_degraded': 1}, reached=True, checks=(), outputs=('skipped - degraded run',)) = _stage(<kernel.graph_memory.InMemoryGraphStore object at 0x00000298D4D6F700>, 'sched-2026-12-28', 'deliberation')
_____________ test_acceptance_fails_a_held_night_that_sent_a_buy ______________
orchestration\tests\test_degraded_night.py:167: in test_acceptance_fails_a_held_night_that_sent_a_buy
    assert _stage(graph, run_id, "execution").observed["buys_while_held"] == 1
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
E   KeyError: 'buys_while_held'
_______________ test_a_resumed_run_is_judged_on_its_own_request _______________
orchestration\tests\test_degraded_night.py:179: in test_a_resumed_run_is_judged_on_its_own_request
    assert clone.props["request_run_id"] == result.child_run_id
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
E   KeyError: 'request_run_id'
_ test_the_alert_says_what_the_run_will_do[agents0-False-Tonight's run trades as usual \u2014 the fleet check is failing] _
surfaces\tests\test_fleet_check_buys.py:44: in test_the_alert_says_what_the_run_will_do
    assert alert["headline"] == headline
E   assert "Tonight's ru... check passes" == "Tonight's ru...ck is failing"
E
E     - Tonight's run trades as usual — the fleet check is failing
E     + Tonight's run will place no new buys unless the next fleet check passes
_ test_the_alert_says_what_the_run_will_do[agents1-True-Tonight's run will place no new buys unless the next fleet check passes] _
surfaces\tests\test_fleet_check_buys.py:45: in test_the_alert_says_what_the_run_will_do
    assert alert["buys_held"] is held
           ^^^^^^^^^^^^^^^^^^
E   KeyError: 'buys_held'
_ test_the_alert_says_what_the_run_will_do[agents2-True-Tonight's run will place no new buys unless the next fleet check passes] _
surfaces\tests\test_fleet_check_buys.py:45: in test_the_alert_says_what_the_run_will_do
    assert alert["buys_held"] is held
           ^^^^^^^^^^^^^^^^^^
E   KeyError: 'buys_held'
________________ test_the_next_fire_note_reads_the_same_field _________________
surfaces\tests\test_fleet_check_buys.py:58: in test_the_next_fire_note_reads_the_same_field
    assert 'if (readiness.state !== "degraded") return " — will be held";' in body
E   assert 'if (readiness.state !== "degraded") return " — will be held";' in '\n    if (!readiness) return "";\n    return readiness.state === "degraded" ? " — no new buys" : " — will be held";'
_ test_the_operator_starts_on_the_first_vendor_that_works[200-openai/gpt-5.5/high] _
tests\test_operator_candidates.py:25: in test_the_operator_starts_on_the_first_vendor_that_works
    assert fixture.labels() == [FIRST, SECOND]
E   AssertionError: assert [] == ['openai/gpt-...e-opus-5/max']
E
E     Right contains 2 more items, first extra item: 'openai/gpt-5.5/high'
E     Use -v to get more diff
_ test_the_operator_starts_on_the_first_vendor_that_works[429-anthropic/claude-opus-5/max] _
tests\test_operator_candidates.py:25: in test_the_operator_starts_on_the_first_vendor_that_works
    assert fixture.labels() == [FIRST, SECOND]
E   AssertionError: assert [] == ['openai/gpt-...e-opus-5/max']
E
E     Right contains 2 more items, first extra item: 'openai/gpt-5.5/high'
E     Use -v to get more diff
____________ test_both_vendors_refused_still_refuses_the_operator _____________
tests\test_operator_candidates.py:50: in test_both_vendors_refused_still_refuses_the_operator
    with pytest.raises(ActivationRefused):
         ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
E   Failed: DID NOT RAISE ActivationRefused
============================== warnings summary ===============================
.venv\Lib\site-packages\anyio\pytest_plugin.py:14
  C:\Users\yury_\Downloads\project\ta-s309\.venv\Lib\site-packages\anyio\pytest_plugin.py:14: PytestRemovedIn10Warning: _pytest.python.CallSpec2 has been renamed to CallSpec.
  The CallSpec2 alias will be removed in pytest 10.
  Update imports to use CallSpec instead.
  See https://docs.pytest.org/en/stable/deprecations.html#callspec2-renamed
    from _pytest.python import CallSpec2

-- Docs: https://docs.pytest.org/en/stable/how-to/capture-warnings.html
=========================== short test summary info ===========================
FAILED agents/execution/tests/test_buys_held_gate.py::test_a_run_placed_with_its_buys_held_sends_the_sell_at_once[true]
FAILED agents/execution/tests/test_buys_held_gate.py::test_a_run_placed_with_its_buys_held_sends_the_sell_at_once[absent]
FAILED agents/execution/tests/test_buys_held_gate.py::test_a_run_placed_with_its_buys_held_sends_the_sell_at_once[null]
FAILED agents/execution/tests/test_buys_held_gate.py::test_a_debate_that_arrived_does_not_free_a_held_run
FAILED agents/portfolio_manager/tests/test_pm_run_names_its_run.py::test_a_pm_run_names_the_run_its_market_data_was_ingested_for
FAILED orchestration/tests/test_degraded_buys_declared.py::test_the_run_records_whether_its_buys_are_held[agents0-False]
FAILED orchestration/tests/test_degraded_buys_declared.py::test_the_run_records_whether_its_buys_are_held[agents1-True]
FAILED orchestration/tests/test_degraded_buys_declared.py::test_the_run_records_whether_its_buys_are_held[agents2-True]
FAILED orchestration/tests/test_degraded_buys_declared.py::test_the_run_records_whether_its_buys_are_held[agents3-True]
FAILED orchestration/tests/test_degraded_buys_declared.py::test_the_run_records_whether_its_buys_are_held[agents4-True]
FAILED orchestration/tests/test_degraded_buys_declared.py::test_an_agent_the_pack_does_not_free_holds_the_buys
FAILED orchestration/tests/test_degraded_buys_declared.py::test_the_notice_says_what_the_run_will_do[True-No new buys tonight; sync, stops and the monitor run.]
FAILED orchestration/tests/test_degraded_buys_declared.py::test_the_notice_says_what_the_run_will_do[False-Buys, exits and stops run as usual.]
FAILED orchestration/tests/test_degraded_night.py::test_a_night_whose_debate_cannot_run_sends_no_buy[arrived]
FAILED orchestration/tests/test_degraded_night.py::test_a_night_whose_debate_cannot_run_sends_no_buy[missing]
FAILED orchestration/tests/test_degraded_night.py::test_a_night_without_the_operator_app_buys_after_its_debate
FAILED orchestration/tests/test_degraded_night.py::test_a_missing_debate_is_a_skip_only_when_the_buys_were_held
FAILED orchestration/tests/test_degraded_night.py::test_acceptance_fails_a_held_night_that_sent_a_buy
FAILED orchestration/tests/test_degraded_night.py::test_a_resumed_run_is_judged_on_its_own_request
FAILED surfaces/tests/test_fleet_check_buys.py::test_the_alert_says_what_the_run_will_do[agents0-False-Tonight's run trades as usual \u2014 the fleet check is failing]
FAILED surfaces/tests/test_fleet_check_buys.py::test_the_alert_says_what_the_run_will_do[agents1-True-Tonight's run will place no new buys unless the next fleet check passes]
FAILED surfaces/tests/test_fleet_check_buys.py::test_the_alert_says_what_the_run_will_do[agents2-True-Tonight's run will place no new buys unless the next fleet check passes]
FAILED surfaces/tests/test_fleet_check_buys.py::test_the_next_fire_note_reads_the_same_field
FAILED tests/test_operator_candidates.py::test_the_operator_starts_on_the_first_vendor_that_works[200-openai/gpt-5.5/high]
FAILED tests/test_operator_candidates.py::test_the_operator_starts_on_the_first_vendor_that_works[429-anthropic/claude-opus-5/max]
FAILED tests/test_operator_candidates.py::test_both_vendors_refused_still_refuses_the_operator
26 failed, 9 passed, 1 warning in 5.06s
```

**Appendix B:** `git apply --check` and `git apply` exited 0. The 45 paths and hashes below
are the `git hash-object` output paired with its inputs. All matched the corrected Appendix B.

```text
8790bf0b68fa5a16038d1292b3d926a27c87228e  agents/execution/deliberation_faults.py
e6c4c34a032832e68b2f2ac96c6c0de9a7d97e64  agents/execution/deliberation_gate.py
e975084a8aaa207b67cb2ef4714b76ec3c4d41b3  agents/execution/laws/laws.md
7372131e5404e0e149dfd66bfe5992f728ab5227  agents/execution/laws/test-plan.md
0900c86a6528c585761eafcea35991a246d4cace  agents/execution/tests/test_deliberation_posture_degraded.py
9ee69d56e9c89c4e8be934b04fb6de6e486a7997  agents/master/tests/candidate_testkit.py
4e1888df37446f2dc6f916f4f6ff3d21bebcf715  agents/master/tests/test_candidate_activation.py
60d4c40f403612e694f6060316f9ea7f156367a0  agents/master/tests/test_candidate_declaration.py
9d039920879beb83a36e3c21bcd2580d0a556293  agents/master/tests/test_candidate_expansion.py
aaccfdc7cc2de5f800138cf1084d93d8209e01e6  agents/master/tests/test_candidate_fleet.py
d35ad28638298c6e2dde21adca7793650789da20  agents/master/tests/test_fallback_declaration.py
854ae32ff8e04c2f165dfdd4c2434b4aa2c6935a  agents/master/tests/test_fallback_handover.py
dec708d96b8fd2653605875fca46ff8191a664bd  agents/operator/laws/laws.md
951ce36454f743f86401c9f7f699dfdc99a420ae  agents/operator/laws/test-plan.md
71bade8da22a688b1b15f79fbab55852955ec4d8  agents/operator/settings.py
c3ac0cdd67abc5bd9bd09da77fb55d040dd20620  agents/portfolio_manager/laws/laws.md
5548b30007cdf9adccecc9aeda1043d4fc0ae476  agents/portfolio_manager/laws/test-plan.md
a51198ff20b86346bb7f852903e6bbff180f47c1  agents/portfolio_manager/poll.py
4042ce9780f7c7f257faed8903d9ef39d142f900  agents/portfolio_manager/tests/test_pm_run_record.py
6c8731614571277ab078b60a9c27ed4fc8a1cd57  contracts/run_posture.py
97153757db04074df2b25b92059581b891c54ca5  docs/laws/INDEX.md
30677772c590c2ee3d3d687f99137907d33e0b9c  docs/laws/drift-register.md
74a445d471b2b55597c5aaf2150c88fabf0c647a  docs/laws/ledger.md
602a1018b84c1ec80db25575e5b4a4cf81ede102  orchestration/laws/dispatcher/laws.md
2fcb956e064c7a7429a211c80003f2fee49ce035  orchestration/laws/dispatcher/test-plan.md
d9f565189946c8be91d70c2eeff184ce0f68d636  orchestration/packs/trading_credential_tests.json
1f7ef76e63bea20db2f93f4ae7ecc628726fcd87  orchestration/packs/trading_deliberation_view.py
a5d4c62dd71908f0653b67e7dbf9c4b2082633ef  orchestration/packs/trading_fill_outcomes.py
52fa4b09290d2b4ff4ec800ce6094f323702d415  orchestration/packs/trading_llm.json
75d2d4206c5bda1a853cdce4b1a5c189a0fc34d4  orchestration/packs/trading_run_postures.json
783fe101222faf97cf00fb7c747c03ec59f44aa1  orchestration/packs/trading_run_postures.py
93b8e67c8abffa4724f9b04bee7956cfb511e1cf  orchestration/resume.py
ca40c74df9ac52b9c2bb9fe1765b39a10b81fc1d  orchestration/scheduled_dispatch.py
1eeab8cbf213c1ecb2142ca894677de268204f60  orchestration/scheduled_dispatch_human.py
8774d129ace3e47ee530b46dc2cb6d6419d155af  orchestration/telegram_client.py
f96237a581150cf9bb40b2bd47b56c5adb7d2c4c  orchestration/telegram_port.py
951f8ac3e83ebf75fdaf0243e337955c70605bd7  orchestration/tests/scheduled_dispatch_human_helpers.py
76cde001dff3b8ef71928f5a873005add1027342  orchestration/tests/test_scheduled_dispatch_degraded_notices.py
a37d282d38680ef79daa9f53c7303da13b8bf7ea  orchestration/tests/test_scheduled_dispatch_human_edges.py
c63b9c118407ef6b285c99c28fcbd3d8113638d0  orchestration/tests/test_telegram_refusals.py
ada06e3a45f54419d63b97b4fd4ecd51e472ffa1  pyproject.toml
5bc5b303beddf29299713faaabab245ec2358f60  surfaces/dashboard/static/verdict.js
60901bb41a92030fa0885d52dcdee6d031de4613  surfaces/queries/fleet_check.py
db6ae270b174a0596cb17eeb4e25995283d86291  tests/test_fallback_delivery.py
f2e0bf7cf506e5b429673b557a900b495d361297  uv.lock
```

**Proof — the green run:** Both commands used `PYTHON_DOTENV_DISABLED=1` and exited 0.

Six new files.

```text
C:\Users\yury_\Downloads\project\ta-s309\.venv\Lib\site-packages\pytest_asyncio\plugin.py:306: PytestDeprecationWarning: The configuration option "asyncio_default_fixture_loop_scope" is unset.
The event loop scope for asynchronous fixtures will default to the fixture scope. Future versions of pytest-asyncio will default the loop scope for asynchronous fixtures to "function" scope. Set the default fixture loop scope explicitly in order to avoid unexpected behavior in the future. Valid fixture loop scopes are: "function", "class", "module", "package", "session". Set it to "fixture-scope" to keep the current behavior.

  warnings.warn(PytestDeprecationWarning(_DEFAULT_FIXTURE_LOOP_SCOPE_UNSET))
...................................                                      [100%]
============================== warnings summary ===============================
.venv\Lib\site-packages\anyio\pytest_plugin.py:14
  C:\Users\yury_\Downloads\project\ta-s309\.venv\Lib\site-packages\anyio\pytest_plugin.py:14: PytestRemovedIn10Warning: _pytest.python.CallSpec2 has been renamed to CallSpec.
  The CallSpec2 alias will be removed in pytest 10.
  Update imports to use CallSpec instead.
  See https://docs.pytest.org/en/stable/deprecations.html#callspec2-renamed
    from _pytest.python import CallSpec2

-- Docs: https://docs.pytest.org/en/stable/how-to/capture-warnings.html
35 passed, 1 warning in 4.16s
```

Neighboring agents, orchestration, surfaces and fallback delivery.

```text
C:\Users\yury_\Downloads\project\ta-s309\.venv\Lib\site-packages\pytest_asyncio\plugin.py:306: PytestDeprecationWarning: The configuration option "asyncio_default_fixture_loop_scope" is unset.
The event loop scope for asynchronous fixtures will default to the fixture scope. Future versions of pytest-asyncio will default the loop scope for asynchronous fixtures to "function" scope. Set the default fixture loop scope explicitly in order to avoid unexpected behavior in the future. Valid fixture loop scopes are: "function", "class", "module", "package", "session". Set it to "fixture-scope" to keep the current behavior.

  warnings.warn(PytestDeprecationWarning(_DEFAULT_FIXTURE_LOOP_SCOPE_UNSET))
........................................................................ [  3%]
........................................................................ [  6%]
........................................................................ [ 10%]
........................................................................ [ 13%]
........................................................................ [ 17%]
........................................................................ [ 20%]
........................................................................ [ 23%]
........................................................................ [ 27%]
........................................................................ [ 30%]
........................................................................ [ 34%]
........................................................................ [ 37%]
........................................................................ [ 40%]
........................................................................ [ 44%]
........................................................................ [ 47%]
........................................................................ [ 51%]
........................................................................ [ 54%]
........................................................................ [ 58%]
........................................................................ [ 61%]
........................................................................ [ 64%]
........................................................................ [ 68%]
........................................................................ [ 71%]
........................................................................ [ 75%]
........................................................................ [ 78%]
........................................................................ [ 81%]
........................................................................ [ 85%]
........................................................................ [ 88%]
........................................................................ [ 92%]
........................................................................ [ 95%]
........................................................................ [ 99%]
....................                                                     [100%]
============================== warnings summary ===============================
.venv\Lib\site-packages\anyio\pytest_plugin.py:14
  C:\Users\yury_\Downloads\project\ta-s309\.venv\Lib\site-packages\anyio\pytest_plugin.py:14: PytestRemovedIn10Warning: _pytest.python.CallSpec2 has been renamed to CallSpec.
  The CallSpec2 alias will be removed in pytest 10.
  Update imports to use CallSpec instead.
  See https://docs.pytest.org/en/stable/deprecations.html#callspec2-renamed
    from _pytest.python import CallSpec2

-- Docs: https://docs.pytest.org/en/stable/how-to/capture-warnings.html
2108 passed, 1 warning in 59.69s
```

**Guards planted:** 24 of 24 failed on the named test at build commit `346deaa8b96948721070375dc6225712e7b5d204`.
Each file was restored with `git checkout` and byte-checked. The tree was clean afterward.

```text
B1  orchestration/tests/test_degraded_night.py::test_a_night_whose_debate_cannot_run_sends_no_buy  2 failed, 1 warning in 15.44s; restored
B2  orchestration/tests/test_degraded_night.py::test_a_night_whose_debate_cannot_run_sends_no_buy  2 failed, 1 warning in 6.48s; restored
B3  agents/execution/tests/test_buys_held_gate.py::test_a_debate_that_arrived_does_not_free_a_held_run  1 failed, 1 warning in 2.72s; restored
B4  agents/execution/tests/test_buys_held_gate.py::test_a_held_run_with_nothing_to_buy_is_not_a_held_night  1 failed, 1 warning in 2.45s; restored
B5  orchestration/tests/test_degraded_night.py::test_a_night_without_the_operator_app_buys_after_its_debate  1 failed, 1 warning in 5.87s; restored
B6  agents/execution/tests/test_buys_held_gate.py::test_a_run_placed_with_its_buys_held_sends_the_sell_at_once  2 failed, 1 passed, 1 warning in 2.53s; restored
B7  agents/execution/tests/test_buys_held_gate.py::test_without_a_held_run_the_buy_waits_for_the_debate  1 failed, 2 passed, 1 warning in 2.35s; restored
B8  agents/portfolio_manager/tests/test_pm_run_names_its_run.py::test_a_pm_run_names_the_run_its_market_data_was_ingested_for  1 failed, 1 warning in 2.63s; restored
B9  agents/portfolio_manager/tests/test_pm_run_names_its_run.py::test_a_pm_run_with_no_market_data_names_no_run  1 failed, 1 warning in 2.71s; restored
B10  orchestration/tests/test_degraded_night.py::test_a_resumed_run_is_judged_on_its_own_request  1 failed, 1 warning in 7.70s; restored
B11  orchestration/tests/test_degraded_buys_declared.py::test_the_run_records_whether_its_buys_are_held  1 failed, 4 passed, 1 warning in 3.26s; restored
B12  orchestration/tests/test_degraded_buys_declared.py::test_an_agent_the_pack_does_not_free_holds_the_buys  1 failed, 1 warning in 3.24s; restored
B13  orchestration/tests/test_degraded_buys_declared.py::test_the_run_records_whether_its_buys_are_held  1 failed, 4 passed, 1 warning in 2.46s; restored
B14  orchestration/tests/test_degraded_night.py::test_a_night_without_the_operator_app_buys_after_its_debate  1 failed, 1 warning in 5.55s; restored
B15  orchestration/tests/test_degraded_night.py::test_a_night_without_the_operator_app_buys_after_its_debate  1 failed, 1 warning in 6.56s; restored
B16  orchestration/tests/test_degraded_buys_declared.py::test_the_notice_says_what_the_run_will_do  1 failed, 1 passed, 1 warning in 2.88s; restored
B17  orchestration/tests/test_degraded_night.py::test_a_missing_debate_is_a_skip_only_when_the_buys_were_held  1 failed, 1 warning in 7.33s; restored
B18  orchestration/tests/test_degraded_night.py::test_acceptance_fails_a_held_night_that_sent_a_buy  1 failed, 1 warning in 5.80s; restored
B19  orchestration/tests/test_degraded_night.py::test_acceptance_fails_a_held_night_that_sent_a_buy  1 failed, 1 warning in 5.78s; restored
B20  surfaces/tests/test_fleet_check_buys.py::test_the_alert_says_what_the_run_will_do  1 failed, 2 passed, 1 warning in 3.30s; restored
B21  surfaces/tests/test_fleet_check_buys.py::test_the_alert_says_what_the_run_will_do  3 failed, 1 warning in 3.01s; restored
B22  surfaces/tests/test_fleet_check_buys.py::test_the_next_fire_note_reads_the_same_field  1 failed, 1 warning in 2.71s; restored
B23  tests/test_operator_candidates.py::test_the_operator_starts_on_the_first_vendor_that_works  1 failed, 1 passed, 1 warning in 2.49s; restored
B24  tests/test_operator_candidates.py::test_the_operator_starts_on_the_first_vendor_that_works  1 failed, 1 passed, 1 warning in 2.50s; restored
```

**Module line counts:** All changed Python modules are under 200 lines. The longest is
`orchestration/resume.py` at 195 lines. `ruff format` after the mutations left all
six new test files unchanged.

```text
130  agents/execution/tests/test_buys_held_gate.py
 31  agents/portfolio_manager/tests/test_pm_run_names_its_run.py
117  orchestration/tests/test_degraded_buys_declared.py
181  orchestration/tests/test_degraded_night.py
 61  surfaces/tests/test_fleet_check_buys.py
 57  tests/test_operator_candidates.py
```

**`make ci`:** Redirected to `C:\Users\yury_\AppData\Local\Temp\ta-s309-346deaa8-make-ci.txt`, exit 2. Steps 1–13 passed. Make stopped at the blocked audit.
Steps 15–16 passed in separate offline invocations.

| Step | Check | Verdict |
| --- | --- | --- |
| 1 | Ruff lint | PASS. Exit 0, no diagnostics. |
| 2 | Ruff format | PASS. 1938 files already formatted |
| 3 | Mypy | PASS. Success: no issues found in 1359 source files |
| 4 | Import-linter | PASS. Contracts: 5 kept, 0 broken. |
| 5 | Module size | PASS. Module size warnings and legacy ceilings reported. No size block. |
| 6 | Module headers | PASS. Exit 0, no diagnostics. |
| 7 | Law coverage | PASS. Exit 0, no diagnostics. |
| 8 | PARAM/settings sync | PASS. 2 advisory envelope warnings. |
| 9 | Sprint status | PASS. docs_seen=315 SPEC=11 BUILT=0 MERGED=304 UNMAPPED=0 MISSING=0 |
| 10 | Tracker size | PASS. 7 trackers within their limits. |
| 11 | Markdown links | PASS. Exit 0, no diagnostics. |
| 12 | Version scheme | PASS. Exit 0, no diagnostics. |
| 13 | Pytest and coverage | PASS. Full test totals and coverage below. |
| 14 | Dependency audit | not done. The offline guard stopped the audit before execution. |
| 15 | Detect secrets | not done in Make after step 14. Standalone command passed. |
| 16 | Untracked secrets | not done in Make after step 14. Standalone command passed. |

Pytest and coverage output.

```text
Required test coverage of 100.0% reached. Total coverage: 100.00%
========= 5923 passed, 8 skipped, 2471 warnings in 885.18s (0:14:45) ==========
```

Dependency audit and standalone security output.

```text
uv run python scripts/check_dependency_audit.py
S309 dependency audit not done: external network disabled by sprint handover.
make: *** [Makefile:60: ci] Error 86

uv run --no-sync pre-commit run detect-secrets --all-files
Detect secrets...........................................................Passed
exit 0

uv run --no-sync python scripts/check_untracked_secrets.py
detect-secrets (untracked): no untracked files to scan
exit 0
```

**`make gate-ran`:** the planner's, after the push.

**Not met / verified failing:** The network-dependent audit is not done. `make ci` exited 2
at that step. The push, remote gate, merge, deployment and live proof are not done.

---

## Return notes

- Resumed under DL-350 amendment 2 at `4b4568bd`. The amended Appendix B's six refreshed law-document
  hashes and the other 39 hashes matched.
- The first post-patch run exposed two fixture API mistakes in the new tests. The notice test now
  uses the client's `api_token` argument and the operator test reads the typed preflight failure's
  `agent_type`. I reversed Appendix B, reran the corrected tests against unchanged production code
  (26 failed, 9 passed), then reapplied the same patch and rechecked all 45 hashes.
- Formatted the six tests before the pre-mutation commit to satisfy the Ruff format hook. The
  post-mutation format command reported all six files already formatted.
- The dependency audit requires network access. A harmless Make-launched probe established
  that the offline guard stops its entry point. The audit is not done. The two security
  commands after it passed outside Make.

---

## Closeout of the planner's prototype — measured 2026-12-25, law text corrected 2026-12-26

Prototype `../proto-s309`, local branch `proto-s309` (never pushed), on `main` `92cba201`: `31fcc57a`, then
`2c01ad1b`, which changes the text of six law files and nothing else.
Kit OneDrive `wq152-2026-12-25/`.

- **Red**, the planner's six files on the unchanged code: **26 failed, 9 passed** (kit `s309_red.txt`).
- **Green** on `2c01ad1b`: the same six files, **35 passed**.
- **`make ci`** on `31fcc57a` (kit `proto_make_ci_31fcc57a.txt`): **exit 0**, all 16 steps, 5,923 passed, 8 skipped, 100.00 %, 15 minutes.
- **On `2c01ad1b`**, not the whole gate again: ruff, format, import-linter, law coverage, PARAM sync, sprint status,
  tracker size, markdown links, version scheme and untracked secrets exit 0; 478 tests passed (the six
  files, the operator and PM suites, and the tests of the law checks).
- **Breaks: 24 of 24 red** on `31fcc57a`, each on its named test, the tree clean after (kit
  `s309_breaks_proto.txt`).
- **Found by the gate, and mended before this spec:** the chat app's test imported `agents.operator`
  from `agents/master/tests` (import-linter), so it lives in `tests/`.
- **Dry run** in `../ta-s309` of this spec's own block, cut out of the file: `git apply` exit 0, 0 of 45 blob ids differ, 35 passed, tree clean after.

---

## Appendix B — the change, measured on the planner's prototype

45 files. Apply the block below with `git apply`; then `git hash-object` on each file must print:

```text
8790bf0b68fa5a16038d1292b3d926a27c87228e  agents/execution/deliberation_faults.py
e6c4c34a032832e68b2f2ac96c6c0de9a7d97e64  agents/execution/deliberation_gate.py
e975084a8aaa207b67cb2ef4714b76ec3c4d41b3  agents/execution/laws/laws.md
7372131e5404e0e149dfd66bfe5992f728ab5227  agents/execution/laws/test-plan.md
0900c86a6528c585761eafcea35991a246d4cace  agents/execution/tests/test_deliberation_posture_degraded.py
9ee69d56e9c89c4e8be934b04fb6de6e486a7997  agents/master/tests/candidate_testkit.py
4e1888df37446f2dc6f916f4f6ff3d21bebcf715  agents/master/tests/test_candidate_activation.py
60d4c40f403612e694f6060316f9ea7f156367a0  agents/master/tests/test_candidate_declaration.py
9d039920879beb83a36e3c21bcd2580d0a556293  agents/master/tests/test_candidate_expansion.py
aaccfdc7cc2de5f800138cf1084d93d8209e01e6  agents/master/tests/test_candidate_fleet.py
d35ad28638298c6e2dde21adca7793650789da20  agents/master/tests/test_fallback_declaration.py
854ae32ff8e04c2f165dfdd4c2434b4aa2c6935a  agents/master/tests/test_fallback_handover.py
dec708d96b8fd2653605875fca46ff8191a664bd  agents/operator/laws/laws.md
951ce36454f743f86401c9f7f699dfdc99a420ae  agents/operator/laws/test-plan.md
71bade8da22a688b1b15f79fbab55852955ec4d8  agents/operator/settings.py
c3ac0cdd67abc5bd9bd09da77fb55d040dd20620  agents/portfolio_manager/laws/laws.md
5548b30007cdf9adccecc9aeda1043d4fc0ae476  agents/portfolio_manager/laws/test-plan.md
a51198ff20b86346bb7f852903e6bbff180f47c1  agents/portfolio_manager/poll.py
4042ce9780f7c7f257faed8903d9ef39d142f900  agents/portfolio_manager/tests/test_pm_run_record.py
6c8731614571277ab078b60a9c27ed4fc8a1cd57  contracts/run_posture.py
97153757db04074df2b25b92059581b891c54ca5  docs/laws/INDEX.md
30677772c590c2ee3d3d687f99137907d33e0b9c  docs/laws/drift-register.md
74a445d471b2b55597c5aaf2150c88fabf0c647a  docs/laws/ledger.md
602a1018b84c1ec80db25575e5b4a4cf81ede102  orchestration/laws/dispatcher/laws.md
2fcb956e064c7a7429a211c80003f2fee49ce035  orchestration/laws/dispatcher/test-plan.md
d9f565189946c8be91d70c2eeff184ce0f68d636  orchestration/packs/trading_credential_tests.json
1f7ef76e63bea20db2f93f4ae7ecc628726fcd87  orchestration/packs/trading_deliberation_view.py
a5d4c62dd71908f0653b67e7dbf9c4b2082633ef  orchestration/packs/trading_fill_outcomes.py
52fa4b09290d2b4ff4ec800ce6094f323702d415  orchestration/packs/trading_llm.json
75d2d4206c5bda1a853cdce4b1a5c189a0fc34d4  orchestration/packs/trading_run_postures.json
783fe101222faf97cf00fb7c747c03ec59f44aa1  orchestration/packs/trading_run_postures.py
93b8e67c8abffa4724f9b04bee7956cfb511e1cf  orchestration/resume.py
ca40c74df9ac52b9c2bb9fe1765b39a10b81fc1d  orchestration/scheduled_dispatch.py
1eeab8cbf213c1ecb2142ca894677de268204f60  orchestration/scheduled_dispatch_human.py
8774d129ace3e47ee530b46dc2cb6d6419d155af  orchestration/telegram_client.py
f96237a581150cf9bb40b2bd47b56c5adb7d2c4c  orchestration/telegram_port.py
951f8ac3e83ebf75fdaf0243e337955c70605bd7  orchestration/tests/scheduled_dispatch_human_helpers.py
76cde001dff3b8ef71928f5a873005add1027342  orchestration/tests/test_scheduled_dispatch_degraded_notices.py
a37d282d38680ef79daa9f53c7303da13b8bf7ea  orchestration/tests/test_scheduled_dispatch_human_edges.py
c63b9c118407ef6b285c99c28fcbd3d8113638d0  orchestration/tests/test_telegram_refusals.py
ada06e3a45f54419d63b97b4fd4ecd51e472ffa1  pyproject.toml
5bc5b303beddf29299713faaabab245ec2358f60  surfaces/dashboard/static/verdict.js
60901bb41a92030fa0885d52dcdee6d031de4613  surfaces/queries/fleet_check.py
db6ae270b174a0596cb17eeb4e25995283d86291  tests/test_fallback_delivery.py
f2e0bf7cf506e5b429673b557a900b495d361297  uv.lock
```

The block (`git diff` from `main` `92cba201` to the prototype's `2c01ad1b`, these 45 files only; four backticks fence it, because the docs hold code blocks):

````diff
diff --git a/agents/execution/deliberation_faults.py b/agents/execution/deliberation_faults.py
index 0a7b3296479556ae2b81ebf7e3cf479ef6836936..8790bf0b68fa5a16038d1292b3d926a27c87228e 100644
--- a/agents/execution/deliberation_faults.py
+++ b/agents/execution/deliberation_faults.py
@@ -72,8 +72,8 @@ def record_degraded_hold(
             error_type="DeliberationHeldDegraded",
             message=(
                 f"{pm_run_id}: posture=degraded submitted {submitted} order(s) "
-                f"and held {blocked_count} buy order(s); no DeliberationRun "
-                "is expected for this run"
+                f"and held {blocked_count} buy order(s): the run was placed "
+                "with its buys held"
             ),
             context={
                 "pm_run_id": pm_run_id,
diff --git a/agents/execution/deliberation_gate.py b/agents/execution/deliberation_gate.py
index a86d4de6d904cf416fb4a1c87eeca965995b4895..e6c4c34a032832e68b2f2ac96c6c0de9a7d97e64 100644
--- a/agents/execution/deliberation_gate.py
+++ b/agents/execution/deliberation_gate.py
@@ -23,7 +23,8 @@ from datetime import datetime
 from typing import TYPE_CHECKING, Literal

 from contracts.portfolio_manager import OrderIntentSet
-from contracts.run_posture import RUN_POSTURE_DEGRADED, run_posture
+from contracts.position_sync import RUN_REQUEST_LABEL, run_request_key
+from contracts.run_posture import holds_buys

 if TYPE_CHECKING:
     from agents.execution.settings import ExecutionSettings
@@ -34,8 +35,9 @@ DELIBERATED_EDGE = "DELIBERATED_BY"
 #: `applied` a real veto was present; `applied_failed_open` a DeliberationRun
 #: exists but one or more ticker reviews failed open; `not_required` nothing to
 #: veto or sells only; `waiting` a buy is held inside the grace window;
-#: `held_degraded` a degraded run holds buys without waiting; `proceeded_unvetoed`
-#: the grace expired and the run submitted without a veto.
+#: `held_degraded` the run was placed with its buys held, so they are dropped without
+#: waiting, whether or not a debate arrived; `proceeded_unvetoed` the grace expired and
+#: the run submitted without a veto.
 DeliberationStatus = Literal[
     "applied",
     "applied_failed_open",
@@ -76,6 +78,8 @@ def deliberation_status(
     grace_seconds: int,
 ) -> DeliberationStatus:
     """Classify this PMRun against its veto, without side effects."""
+    if has_buy(order_set) and buys_are_held(graph, pm_run):
+        return "held_degraded"
     delib = linked_deliberation(graph, pm_run)
     if delib is not None:
         if _failed_open_tickers(delib):
@@ -83,8 +87,6 @@ def deliberation_status(
         return "applied"
     if not has_buy(order_set):
         return "not_required"
-    if is_degraded_run(graph, order_set):
-        return "held_degraded"
     age = _age_seconds(pm_run, now=now)
     if age is None or age >= grace_seconds:
         return "proceeded_unvetoed"
@@ -116,10 +118,17 @@ def _failed_open_tickers(delib: Node) -> tuple[str, ...]:
     return tuple(item for item in raw if isinstance(item, str))


-def is_degraded_run(graph: GraphStore, order_set: OrderIntentSet) -> bool:
-    """Return whether the PMRun's RunRequest declares the degraded posture."""
-    run = graph.get_node("RunRequest", f"run-request:{order_set.run_id}")
-    return run_posture(run.props if run else None) == RUN_POSTURE_DEGRADED
+def buys_are_held(graph: GraphStore, pm_run: Node) -> bool:
+    """Return whether the run this PMRun serves was placed with its buys held.
+
+    The order set's own ``run_id`` is the PM's and names no ``RunRequest``; the PMRun
+    carries the run's id beside it (EXEC-NEV-07, DL-350).
+    """
+    run_id = pm_run.props.get("request_run_id")
+    if not isinstance(run_id, str):
+        return False
+    run = graph.get_node(RUN_REQUEST_LABEL, run_request_key(run_id))
+    return holds_buys(run.props if run else None)


 def _age_seconds(pm_run: Node, *, now: datetime) -> float | None:
diff --git a/agents/execution/laws/laws.md b/agents/execution/laws/laws.md
index b6456dce56263385744be6b81c1d4236c9a28559..e975084a8aaa207b67cb2ef4714b76ec3c4d41b3 100644
--- a/agents/execution/laws/laws.md
+++ b/agents/execution/laws/laws.md
@@ -1,6 +1,6 @@
 # `Execution` — Laws

-**Prefix:** `EXEC` · **status:** LOCKED v1.16 · **Owner:** Yury Gurevich
+**Prefix:** `EXEC` · **status:** LOCKED v1.17 · **Owner:** Yury Gurevich

 > Be the single, auditable, idempotent broker boundary. Execute only what the portfolio
 > manager has approved and the stage gate allows.
@@ -153,11 +153,14 @@ green only when a functional test cites its ID (conventions §3). Tests + status
   are skipped with evidence instead of reaching the broker. Exits are never delayed or dropped by
   deliberation posture, and an arrived veto is still honoured exactly as an upstream block.
   *(Declares capability decided in S185 / DL-128; preserves ADR-0017 and ADR-0022.)*
-- **EXEC-NEV-07** — When the linked `RunRequest` declares `run_posture="degraded"`, execution
-  never submits a buy intent and never waits for deliberation before holding that buy. Exits and
+- **EXEC-NEV-07** — When the run a `PMRun` serves was placed with its buys held, execution never
+  submits a buy intent, whether or not its debate arrived, and never waits for deliberation before
+  holding that buy. That run is the `RunRequest` the `PMRun` names in `request_run_id`; its buys are
+  held when it declares `run_posture="degraded"` and does not record `buys_held` as `false`. A
+  degraded run that does record it trades as a normal run does, under `EXEC-NEV-06`. Exits and
   protective-stop placement are never delayed, skipped, or weakened by the degraded posture. The
-  missing deliberation review is recorded as expected degraded evidence, not as an invisible
-  omission. *(Declares capability decided in S227 / DL-217; preserves ADR-0022.)*
+  held buys are recorded as expected degraded evidence, not as an invisible omission. *(Declares
+  capability decided in S227 / DL-217, amended S309 / DL-350; preserves ADR-0022.)*

 ---

@@ -572,3 +575,8 @@ green only when a functional test cites its ID (conventions §3). Tests + status
   recent window, the waiting Fills). New PARAM row `broker_recent_order_days`. Why: the listing
   was the newest 500 of an account at 353 orders and three more a day. No drop, cancel, stop or
   reconciliation decision changes; 43 / 68 -> 45 / 70.
+- **v1.17 — S309 / DL-350 (2026-12-25).** `EXEC-NEV-07` amended and proven again: the run is found by
+  the id its `PMRun` carries, and only a run placed with its buys held holds them
+  (operator, 2026-12-25). Why: the guard looked for the `RunRequest` under the `PMRun`'s own id, a key
+  production never writes, so it matched 0 of 145 `PMRun`s and 9 buys went out on 5 of the 11
+  degraded nights the operator had been told would place none (DRIFT-120). 44 / 70 -> 45 / 70.
diff --git a/agents/execution/laws/test-plan.md b/agents/execution/laws/test-plan.md
index 1cd80b968dccea17500b8142d51a1597fe09a39a..7372131e5404e0e149dfd66bfe5992f728ab5227 100644
--- a/agents/execution/laws/test-plan.md
+++ b/agents/execution/laws/test-plan.md
@@ -49,7 +49,7 @@ Status: ⬜ gray (no passing test) · 🟩 green (≥1 passing test cites the ID
 | EXEC-NEV-04 | promote_stage without evidence gate passes → blocked. | gate | `test_promote_stage.py::test_promote_stage_blocked_without_evidence` | 🟩 |
 | EXEC-NEV-05 | Credentials never appear in any response or graph node. | security | _tbd_ | ⬜ |
 | EXEC-NEV-06 | Binding posture never opens buy exposure without an arrived DeliberationRun after grace; exits are never delayed or dropped by posture, and arrived vetoes stay honoured. | boundary | `test_deliberation_posture.py::test_binding_posture_blocks_unvetoed_buy_and_records_error`; `::test_binding_posture_does_not_block_sell_only_run`; `test_deliberation_posture_degraded.py::test_normal_run_still_waits_then_blocks_buy_after_grace`; `test_deliberation_posture.py::test_arrived_veto_is_honored_identically_under_both_postures` | 🟩 |
-| EXEC-NEV-07 | Degraded RunRequests never submit buys or wait for deliberation before holding them, and degraded posture never delays exits or protective stops. | boundary | Demoted 2026-12-25 (DRIFT-120): these tests seed a `RunRequest` key production never writes. `test_deliberation_posture_degraded.py::test_degraded_run_drops_buys_without_waiting_and_submits_sell`; `::test_degraded_run_still_places_protective_stops` | ⬜ |
+| EXEC-NEV-07 | A run placed with its buys held never submits a buy, debate or no debate, and never waits before holding it; a degraded run recorded as free to buy trades under its debate; degraded posture never delays exits or protective stops. | boundary | `orchestration/tests/test_degraded_night.py::test_a_night_whose_debate_cannot_run_sends_no_buy`; `::test_a_night_without_the_operator_app_buys_after_its_debate`; `::test_a_resumed_run_is_judged_on_its_own_request` (whole nights on the ids the production writers use, with `::test_a_normal_night_buys_in_this_fixture` as the control); `test_buys_held_gate.py::test_a_run_placed_with_its_buys_held_sends_the_sell_at_once`; `::test_a_debate_that_arrived_does_not_free_a_held_run`; `::test_a_held_run_with_nothing_to_buy_is_not_a_held_night`; `::test_a_degraded_run_whose_buys_are_free_waits_for_its_debate`; `::test_a_degraded_run_whose_buys_are_free_sends_what_the_debate_leaves`; `::test_without_a_held_run_the_buy_waits_for_the_debate`; `test_deliberation_posture_degraded.py::test_degraded_run_drops_buys_without_waiting_and_submits_sell`; `::test_degraded_run_still_places_protective_stops` | 🟩 |

 ## State & effects

diff --git a/agents/execution/tests/test_deliberation_posture_degraded.py b/agents/execution/tests/test_deliberation_posture_degraded.py
index c57206403234ec6b02a1f6b1fe1ba6c0a6642c6d..0900c86a6528c585761eafcea35991a246d4cace 100644
--- a/agents/execution/tests/test_deliberation_posture_degraded.py
+++ b/agents/execution/tests/test_deliberation_posture_degraded.py
@@ -27,6 +27,9 @@ from contracts.broker_stops import active_broker_stop_refs
 from contracts.common import Money
 from kernel import InMemoryGraphStore

+#: The dispatcher's run id; a PMRun's own id is another one, as production writes them.
+_RUN = "sched-2026-12-21"
+

 def _created_at(*, seconds_ago: int = 0) -> str:
     """Return a PMRun creation time measured from the moment a test runs.
@@ -48,9 +51,9 @@ def test_degraded_run_drops_buys_without_waiting_and_submits_sell() -> None:
     graph = InMemoryGraphStore()
     graph.merge_node(
         "RunRequest",
-        f"run-request:{payload.run_id}",
+        f"run-request:{_RUN}",
         {
-            "run_id": payload.run_id,
+            "run_id": _RUN,
             "run_posture": "degraded",
             "degraded_by": [
                 "unrecoverable:deliberator-manager:anthropic:unrecoverable:http_400"
@@ -58,7 +61,9 @@ def test_degraded_run_drops_buys_without_waiting_and_submits_sell() -> None:
         },
     )
     node = _seed_pm_run(graph, payload)
-    graph.merge_node("PMRun", node.key, {"created_at": _created_at()})
+    node = graph.merge_node(
+        "PMRun", node.key, {"created_at": _created_at(), "request_run_id": _RUN}
+    )
     settings = ExecutionSettings(
         deliberation_posture="binding", deliberation_grace_seconds=900
     )
@@ -121,10 +126,11 @@ def test_degraded_run_still_places_protective_stops() -> None:
     graph = InMemoryGraphStore()
     graph.merge_node(
         "RunRequest",
-        f"run-request:{payload.run_id}",
-        {"run_id": payload.run_id, "run_posture": "degraded", "degraded_by": ["x"]},
+        f"run-request:{_RUN}",
+        {"run_id": _RUN, "run_posture": "degraded", "degraded_by": ["x"]},
     )
     node = _seed_pm_run(graph, payload)
+    node = graph.merge_node("PMRun", node.key, {"request_run_id": _RUN})
     broker_position(graph, "held:AAPL", "AAPL", 4, opened_price_cents=10000)
     broker = PaperBroker()
     broker.submit("seed:AAPL", "AAPL", "buy", 4, Money(amount=Decimal("100.00")))
diff --git a/agents/master/tests/candidate_testkit.py b/agents/master/tests/candidate_testkit.py
index 9f5234641cf2ce1f6b23212fdba24d8a5d1811d1..9ee69d56e9c89c4e8be934b04fb6de6e486a7997 100644
--- a/agents/master/tests/candidate_testkit.py
+++ b/agents/master/tests/candidate_testkit.py
@@ -8,7 +8,7 @@ External I/O: committed pack reads; every transport and secret is injected.
 from __future__ import annotations

 import json
-from dataclasses import dataclass
+from dataclasses import dataclass, replace
 from datetime import UTC, datetime
 from pathlib import Path
 from typing import TYPE_CHECKING
@@ -86,7 +86,9 @@ def world(
     first: int | Exception = 200,
     second: int | Exception = 200,
     provider: str = "openai",
+    nonchoosing: str = "",
 ) -> CandidateWorld:
+    """Build a master on the real packs; ``nonchoosing`` leaves that role undeclared."""
     requests: list[HttpProbeRequest] = []

     def transport(request: HttpProbeRequest) -> int:
@@ -109,6 +111,8 @@ def world(
         dsn_select_1=lambda _dsn, _timeout: True,
     )
     plan = load_llm_plan(str(PACKS / "trading_llm.json"))
+    roles = {name: role for name, role in plan.roles.items() if name != nonchoosing}
+    plan = replace(plan, roles=roles)
     secrets = load_secret_map(str(PACKS / "trading_secrets.json"))
     tests, selected = select_llm_provider(provider, tests, secrets, roles=plan.roles)
     assert selected is not None
diff --git a/agents/master/tests/test_candidate_activation.py b/agents/master/tests/test_candidate_activation.py
index 5fe9552ec8c683c8759248923faf8da4435fccf3..4e1888df37446f2dc6f916f4f6ff3d21bebcf715 100644
--- a/agents/master/tests/test_candidate_activation.py
+++ b/agents/master/tests/test_candidate_activation.py
@@ -78,8 +78,8 @@ def test_a3_declared_providers_candidates_go_first() -> None:


 def test_a7_nonchoosing_type_keeps_its_single_vendor() -> None:
-    """MST-NEV-07: the operator retains its single declared probe and key."""
-    fixture = world()
+    """MST-NEV-07: an undeclared role retains its single declared probe and key."""
+    fixture = world(nonchoosing="operator")
     reply = fixture.activate("operator")
     assert fixture.labels() == []
     assert len(fixture.requests) == 1
diff --git a/agents/master/tests/test_candidate_declaration.py b/agents/master/tests/test_candidate_declaration.py
index 57550e2c8c5ce3745442071dab2c1e25ea6c0d9b..60d4c40f403612e694f6060316f9ea7f156367a0 100644
--- a/agents/master/tests/test_candidate_declaration.py
+++ b/agents/master/tests/test_candidate_declaration.py
@@ -25,6 +25,7 @@ def test_a8_real_declaration_parses_and_orders() -> None:
         "deliberator-manager",
         "deliberator-proponent",
         "deliberator-opponent",
+        "operator",
     }
     for agent_type, model_key in (
         ("deliberator-manager", "DELIBERATOR_JUDGE_MODEL"),
@@ -35,6 +36,10 @@ def test_a8_real_declaration_parses_and_orders() -> None:
         assert role.vendor_key == "DELIBERATOR_LLM_PROVIDER"
         assert role.model_key == model_key
         assert role.effort_key == "DELIBERATOR_EFFORT"
+    operator = plan.roles["operator"]
+    assert operator.vendor_key == "OPERATOR_LLM_PROVIDER"
+    assert operator.model_key == "OPERATOR_MODEL"
+    assert operator.effort_key == "OPERATOR_EFFORT"
     raw = json.loads((PACKS / "trading_llm.json").read_text("utf-8"))
     raw["candidates"].extend(
         [
diff --git a/agents/master/tests/test_candidate_expansion.py b/agents/master/tests/test_candidate_expansion.py
index 9cac2d33f1d16240386a0f7458f2c62f062bd7b8..9d039920879beb83a36e3c21bcd2580d0a556293 100644
--- a/agents/master/tests/test_candidate_expansion.py
+++ b/agents/master/tests/test_candidate_expansion.py
@@ -54,8 +54,8 @@ def test_a10_expansion_refuses_unrunnable_roles(breakage: str) -> None:


 def test_a11_expansion_preserves_roles_keys_and_nonchoosing_probe() -> None:
-    """MST-OUT-05 / MST-NEV-07: roles keep both keys; the operator keeps one."""
-    fixture = world()
+    """MST-OUT-05 / MST-NEV-07: roles keep both keys; an undeclared role keeps one."""
+    fixture = world(nonchoosing="operator")
     candidates = [test for test in fixture.tests if test.candidate is not None]
     assert len(candidates) == 6
     for role in (
@@ -73,7 +73,7 @@ def test_a11_expansion_preserves_roles_keys_and_nonchoosing_probe() -> None:
         assert {"OPENAI_API_KEY", "ANTHROPIC_API_KEY"} <= keys
     operator = [test for test in fixture.tests if test.agent_types == ("operator",)]
     assert [test.name for test in operator] == ["openai"]
-    assert not operator[0].takes_candidate
+    assert operator[0].candidate is None
     assert "ANTHROPIC_API_KEY" not in {env for _, env in fixture.secrets["operator"]}
     assert (
         expand_llm_candidates(None, "openai", fixture.tests, fixture.secrets)
diff --git a/agents/master/tests/test_candidate_fleet.py b/agents/master/tests/test_candidate_fleet.py
index 8cb073af91346f75add6966a3da48c2d30be3e3c..aaccfdc7cc2de5f800138cf1084d93d8209e01e6 100644
--- a/agents/master/tests/test_candidate_fleet.py
+++ b/agents/master/tests/test_candidate_fleet.py
@@ -46,7 +46,7 @@ def test_a5_every_candidate_refused_refuses_activation() -> None:
     (check,) = fixture.graph.list_nodes("FleetPreflight")
     assert list(check.props["llm_passed_over"]) == []
     failures = list(check.props["failures"])
-    assert len(failures) == 6
+    assert len(failures) == 8
     assert any("openai:gpt-5.5:high" in str(value) for value in failures)
     assert any("anthropic:claude-opus-5:max" in str(value) for value in failures)

@@ -67,6 +67,7 @@ def test_a6_passed_over_candidate_does_not_fail_fleet() -> None:
             "deliberator-manager",
             "deliberator-opponent",
             "deliberator-proponent",
+            "operator",
         )
     ]
     assert fixture.sink.faults == []
diff --git a/agents/master/tests/test_fallback_declaration.py b/agents/master/tests/test_fallback_declaration.py
index 1878b44c7af07b8c0a946853385f45ac6bc45ce8..d35ad28638298c6e2dde21adca7793650789da20 100644
--- a/agents/master/tests/test_fallback_declaration.py
+++ b/agents/master/tests/test_fallback_declaration.py
@@ -16,9 +16,12 @@ from agents.master.tests.candidate_testkit import PACKS
 def test_a17_every_role_names_its_fallbacks_key() -> None:
     """MST-OUT-05 / MST-NEV-08: every choosing role names the required fourth key."""
     plan = load_llm_plan(str(PACKS / "trading_llm.json"))
-    assert len(plan.roles) == 3
-    for role in plan.roles.values():
-        assert role.fallbacks_key == "DELIBERATOR_LLM_FALLBACKS"
+    assert {name: role.fallbacks_key for name, role in plan.roles.items()} == {
+        "deliberator-manager": "DELIBERATOR_LLM_FALLBACKS",
+        "deliberator-proponent": "DELIBERATOR_LLM_FALLBACKS",
+        "deliberator-opponent": "DELIBERATOR_LLM_FALLBACKS",
+        "operator": "OPERATOR_LLM_FALLBACKS",
+    }


 @pytest.mark.parametrize(
diff --git a/agents/master/tests/test_fallback_handover.py b/agents/master/tests/test_fallback_handover.py
index 64a4cc4234625f44670cfb09a6672ec49ea26830..854ae32ff8e04c2f165dfdd4c2434b4aa2c6935a 100644
--- a/agents/master/tests/test_fallback_handover.py
+++ b/agents/master/tests/test_fallback_handover.py
@@ -58,6 +58,7 @@ def test_a15_refused_fallback_fails_no_fleet_check() -> None:
             "deliberator-manager",
             "deliberator-opponent",
             "deliberator-proponent",
+            "operator",
         )
     ]
     assert fixture.sink.faults == []
@@ -78,8 +79,8 @@ def test_a16_no_fallback_after_last_or_unproven_choice(first: int, second: int)


 def test_a18_nonchoosing_type_keeps_its_one_vendor() -> None:
-    """MST-NEV-07: the operator gains no fallback config, key or recorded property."""
-    fixture = world()
+    """MST-NEV-07: an undeclared role gains no fallback config, key or record."""
+    fixture = world(nonchoosing="operator")
     reply = fixture.activate("operator")
     assert "DELIBERATOR_LLM_FALLBACKS" not in reply.config
     assert "OPENAI_API_KEY" in reply.config
diff --git a/agents/operator/laws/laws.md b/agents/operator/laws/laws.md
index b5e217601fc01ef80175963c3745e3fc145e9dfa..dec708d96b8fd2653605875fca46ff8191a664bd 100644
--- a/agents/operator/laws/laws.md
+++ b/agents/operator/laws/laws.md
@@ -1,6 +1,6 @@
 # `Operator` — Laws

-**Prefix:** `OPR` · **status:** LOCKED v1.10 · **Owner:** Yury Gurevich
+**Prefix:** `OPR` · **status:** LOCKED v1.11 · **Owner:** Yury Gurevich

 > Translate the operator's human-language commands into typed, policy-bound intents;
 > explain system state from stored evidence; refuse or escalate anything ambiguous or unsafe.
@@ -168,8 +168,9 @@ green only when a functional test cites its ID (conventions §3). Tests + status
 ## Dependencies (`DEP`)

 - **OPR-DEP-01** — `DEP-LLM` — the declared LLM provider (or injected FakeLLMClient);
-  sole external call. Provider selection never falls back to another vendor; an empty model
-  and an empty effort resolve that provider's defaults, while explicit values are passed as set.
+  sole external call. The declared provider is the one the agent's activation configuration names;
+  the running agent keeps it and never moves to another vendor, whatever its own refuses. An empty
+  model and an empty effort resolve that provider's defaults, while explicit values are passed as set.
   An explicit model whose name belongs to another provider's family is refused before any call.
 - **OPR-DEP-02** — `DEP-POSTGRES` — graph for `CommandAudit`, `Intent`, `LLMCall` writes and
   evidence reads for `explain`.
@@ -218,7 +219,7 @@ green only when a functional test cites its ID (conventions §3). Tests + status

 | Name | Value | Type | Tunable | Rationale |
 | --- | --- | --- | --- | --- |
-| `llm_provider` | `"anthropic"` | `str` | YES | Operator-declared provider; selection is an operator act, never an automatic fallback |
+| `llm_provider` | `"anthropic"` | `str` | YES | Declared provider, read from the activation configuration; the agent never moves to another during a run |
 | `model` | `""` | `str` | YES | Empty resolves `default_model_for(llm_provider)` (`claude-opus-5` or `gpt-5.5`); an explicit model wins; every call records the resolved value |
 | `effort` | `""` | `""\|none\|low\|medium\|high\|xhigh\|max` | YES | Empty resolves the provider's deepest operator effort (`max` on Anthropic, `xhigh` on OpenAI); explicit values pass as set for the vendor's model to accept or refuse, without translating the effort ladder |
 | `max_tokens` | `4096` | `int ≥ 64 ≤ 4096` | YES | Caps thinking plus structured output together; too tight and the parse refuses before emitting a tool call |
@@ -233,6 +234,11 @@ green only when a functional test cites its ID (conventions §3). Tests + status

 ## Changelog

+- v1.11 — S309 / DL-350 (2026-12-25): `OPR-DEP-01` and the `llm_provider` row reworded: the
+  vendor is the one the activation configuration names, so it may differ from one start to the next,
+  and the running agent never moves to another. Why: with one vendor fixed for good, a refused key
+  kept the app down from 2026-12-10 to 12-24 while the other vendor's key passed. No clause added; 20 / 51 unchanged.
+
 - v1.10 — S269 / DL-292 (2026-10-11): rewords OPR-FAIL-02

 - v1.9 — S268 / DL-290 (2026-10-11): rewords OPR-FAIL-02
diff --git a/agents/operator/laws/test-plan.md b/agents/operator/laws/test-plan.md
index fc140eee402ead53fcf1b7d921e9325e26544c9f..951ce36454f743f86401c9f7f699dfdc99a420ae 100644
--- a/agents/operator/laws/test-plan.md
+++ b/agents/operator/laws/test-plan.md
@@ -44,7 +44,7 @@
 | OPR-SEC-03 | ⬜ | — |
 | OPR-SEC-04 | ⬜ | — |
 | OPR-SEC-05 | ⬜ | — |
-| OPR-DEP-01 | 🟩 | Declared provider or injected fake is the sole external call, never a fallback; empty model and effort resolve the provider defaults, explicit values pass as set, and another provider's model family is refused before any call: `tests/test_operator_llm_factory.py::test_b4_factory_builds_exactly_selected_vendor`; `test_b4_selected_failure_never_builds_other_vendor`; `test_b4_unknown_provider_refuses`; `test_provider_model.py::test_b1_model_follows_provider_and_override`; `tests/test_operator_provider_guards.py::test_b1_effort_follows_provider`; `test_b2_unknown_provider_effort`; `test_b3_mismatched_model_builds_nothing`; `test_b4_unknown_model_family_is_vendors_to_judge`; `tests/test_operator_responses_wire.py::test_a8_captured_wire_replay`; `tests/test_openai_operator_security.py::test_b6_openai_key_never_escapes_operator`; existing Anthropic constructor proof remains applicable to that selection |
+| OPR-DEP-01 | 🟩 | The provider the activation configuration names, or an injected fake, is the sole external call and never moves during a run (`tests/test_operator_candidates.py::test_the_operator_starts_on_the_first_vendor_that_works`); empty model and effort resolve the provider defaults, explicit values pass as set, and another provider's model family is refused before any call: `tests/test_operator_llm_factory.py::test_b4_factory_builds_exactly_selected_vendor`; `test_b4_selected_failure_never_builds_other_vendor`; `test_b4_unknown_provider_refuses`; `test_provider_model.py::test_b1_model_follows_provider_and_override`; `tests/test_operator_provider_guards.py::test_b1_effort_follows_provider`; `test_b2_unknown_provider_effort`; `test_b3_mismatched_model_builds_nothing`; `test_b4_unknown_model_family_is_vendors_to_judge`; `tests/test_operator_responses_wire.py::test_a8_captured_wire_replay`; `tests/test_openai_operator_security.py::test_b6_openai_key_never_escapes_operator`; existing Anthropic constructor proof remains applicable to that selection |
 | OPR-DEP-02 | ⬜ | — |
 | OPR-DEP-03 | ⬜ | — |
 | OPR-OBS-01 | ⬜ | — |
diff --git a/agents/operator/settings.py b/agents/operator/settings.py
index 92d42e6e382d1a0b5c94fb79fe1269e01ccb4d77..71bade8da22a688b1b15f79fbab55852955ec4d8 100644
--- a/agents/operator/settings.py
+++ b/agents/operator/settings.py
@@ -20,7 +20,7 @@ class OperatorSettings(AgentSettings):

     llm_provider: str = tunable(
         "anthropic",
-        why="Operator-declared LLM vendor; never an automatic fallback.",
+        why="Declared LLM vendor; the agent never moves to another during a run.",
     )
     model: str = tunable(
         "",
diff --git a/agents/portfolio_manager/laws/laws.md b/agents/portfolio_manager/laws/laws.md
index 903d5d19a3e49d644aadc00b30c3cbf6e38d424f..c3ac0cdd67abc5bd9bd09da77fb55d040dd20620 100644
--- a/agents/portfolio_manager/laws/laws.md
+++ b/agents/portfolio_manager/laws/laws.md
@@ -1,6 +1,6 @@
 # `Portfolio Manager` — Laws

-**Prefix:** `PM` · **status:** LOCKED v1.12 · **Owner:** Yury Gurevich
+**Prefix:** `PM` · **status:** LOCKED v1.13 · **Owner:** Yury Gurevich

 > Size and risk-check analyst recommendations into concrete order intents — or reject them
 > with a documented reason. Never touch the broker.
@@ -247,8 +247,10 @@ green only when a functional test cites its ID (conventions §3). Tests + status
   whole `OrderIntentSet` as `order_intent_set`: each approved intent with its estimated price and
   `gate_report` outcomes (gate name, value, threshold, pass/fail, detail), each rejected order with
   its originating recommendation, `reason` and `gate_report`, and the explanation and provenance.
-  Beside it are `approved_count`, `rejected_count`, `source_analyst_run_id` and `created_at`. Each
-  rejected recommendation is also a `Rejection` node with its `gate_report`. The PM writes **no**
+  Beside it are `approved_count`, `rejected_count`, `source_analyst_run_id`, `created_at` and, when
+  its `MarketData` is linked, `request_run_id`: the id of the run it serves, the `RunRequest`'s, where
+  its own key is the PM's. Each rejected recommendation is also a `Rejection` node with its
+  `gate_report`. The PM writes **no**
   pre- or post-run portfolio snapshot: the book a run was weighed against is the run's
   `BrokerPositionSnapshot` (`PM-IN-05`). *(DRIFT-039.)*
 - **PM-OBS-02** — Faults (provider degradation, per-evaluation errors) are routed to the
@@ -468,3 +470,6 @@ classes of one issuer to one key; absence means single-class, which is the commo
   `max_position_pct`, `max_positions`, `cash_buffer_pct`, `min_order_quantity` and
   `price_lookback_days` state the bounds the settings enforce; S258 had recorded them as excused.
   No clause, default or code bound changes; 33 / 51 unchanged.
+- v1.13 — amendment (S309 / DL-350, 2026-12-25). `PM-OBS-01` names `request_run_id`, the id of the run a
+  `PMRun` serves. Why: a `PMRun`'s own id names no `RunRequest`, and it had been
+  read as if it did (DRIFT-120). No clause added; 33 / 51 unchanged.
diff --git a/agents/portfolio_manager/laws/test-plan.md b/agents/portfolio_manager/laws/test-plan.md
index 5f2a960ef58ee869078cf146a45a26e47615a347..5548b30007cdf9adccecc9aeda1043d4fc0ae476 100644
--- a/agents/portfolio_manager/laws/test-plan.md
+++ b/agents/portfolio_manager/laws/test-plan.md
@@ -107,7 +107,7 @@ Status: ⬜ gray (no passing test) · 🟩 green (≥1 passing test cites the ID

 | Law | What the test must prove | Scenario | Test | Status |
 | --- | --- | --- | --- | --- |
-| PM-OBS-01 | The graph-pull PMRun carries the whole OrderIntentSet as order_intent_set (approved intents with estimated prices and gate_report) beside its counts, source AnalystRun and creation time, and no portfolio snapshot. | audit | `test_pm_run_record.py::test_a_pm_run_carries_its_order_intent_set_and_no_portfolio_snapshot` (S251; replaces the S169-sweep row that cited the pub/sub `OrderIntentResult` for a snapshot the code never wrote, DRIFT-039) | 🟩 |
+| PM-OBS-01 | The graph-pull PMRun carries the whole OrderIntentSet as order_intent_set (approved intents with estimated prices and gate_report) beside its counts, source AnalystRun, creation time and the id of the run it serves, and no portfolio snapshot. | audit | `test_pm_run_names_its_run.py::test_a_pm_run_names_the_run_its_market_data_was_ingested_for`; `::test_a_pm_run_with_no_market_data_names_no_run`; `test_pm_run_record.py::test_a_pm_run_carries_its_order_intent_set_and_no_portfolio_snapshot` (S251; replaces the S169-sweep row that cited the pub/sub `OrderIntentResult` for a snapshot the code never wrote, DRIFT-039) | 🟩 |
 | PM-OBS-01 | PMRun reconstructs each rejected order's originating recommendation, reason and gate outcomes inside order_intent_set. | audit | Demoted S156: `test_portfolio_manager_agent.py::test_evaluate_orders_sizes_order_and_stores_money_as_cents` proves OrderIntent money/gate_report storage only, not full PMRun reconstructability. | ⬜ |
 | PM-OBS-01 | Rejection nodes persist rejected-path gate_report evidence for graph reconstruction. | audit | `test_rejection_store.py::test_store_writes_queryable_rejection_gate_report` | 🟩 |
 | PM-OBS-02 | Faults routed to central channel; every rejection has a reason. | observable | `test_portfolio_manager_agent.py::test_degraded_provider_rejects_honestly_and_records_fault` | 🟩 |
diff --git a/agents/portfolio_manager/poll.py b/agents/portfolio_manager/poll.py
index f030cc9c268af486d9d2c35c17d8cbd79d76a5dd..a51198ff20b86346bb7f852903e6bbff180f47c1 100644
--- a/agents/portfolio_manager/poll.py
+++ b/agents/portfolio_manager/poll.py
@@ -73,10 +73,12 @@ def evaluate_analyst_node(
         issuer_map=issuer_map,
     )
     # Persist the full OrderIntentSet on the PMRun so execution can pull it from the
-    # graph (DL-08b) instead of receiving it as a bus payload.
-    pm_run = graph.merge_node(
-        "PMRun", result.run_id, {"order_intent_set": result.model_dump(mode="json")}
-    )
+    # graph (DL-08b) instead of receiving it as a bus payload, beside the id of the
+    # RunRequest it serves: `result.run_id` is the PM's own (DL-350).
+    props: dict[str, object] = {"order_intent_set": result.model_dump(mode="json")}
+    if source_run_id:
+        props["request_run_id"] = source_run_id
+    pm_run = graph.merge_node("PMRun", result.run_id, props)
     graph.add_edge(node, pm_run, EVALUATED_EDGE)


diff --git a/agents/portfolio_manager/tests/test_pm_run_record.py b/agents/portfolio_manager/tests/test_pm_run_record.py
index 37bbcb88fdecfdc399434761fe78e5bd3af6fada..4042ce9780f7c7f257faed8903d9ef39d142f900 100644
--- a/agents/portfolio_manager/tests/test_pm_run_record.py
+++ b/agents/portfolio_manager/tests/test_pm_run_record.py
@@ -20,6 +20,7 @@ _RUN_PROPS = {
     "approved_count",
     "rejected_count",
     "source_analyst_run_id",
+    "request_run_id",
     "created_at",
 }

diff --git a/contracts/run_posture.py b/contracts/run_posture.py
index d9b5d452866d3990d94fdccffc7e5bb064d50233..6c8731614571277ab078b60a9c27ed4fc8a1cd57 100644
--- a/contracts/run_posture.py
+++ b/contracts/run_posture.py
@@ -17,9 +17,19 @@ RunPosture = Literal["normal", "degraded"]
 RUN_POSTURE_NORMAL: Final[RunPosture] = "normal"
 RUN_POSTURE_DEGRADED: Final[RunPosture] = "degraded"

+#: The RunRequest property that says whether a degraded run's buys are held.
+BUYS_HELD_KEY: Final = "buys_held"
+

 def run_posture(props: Mapping[str, object] | None) -> RunPosture:
     """Read a RunRequest posture, treating legacy absent values as normal."""
     if props is not None and props.get("run_posture") == RUN_POSTURE_DEGRADED:
         return RUN_POSTURE_DEGRADED
     return RUN_POSTURE_NORMAL
+
+
+def holds_buys(props: Mapping[str, object] | None) -> bool:
+    """Return whether a run places no buy: degraded, and not recorded as free to."""
+    if props is None or run_posture(props) != RUN_POSTURE_DEGRADED:
+        return False
+    return props.get(BUYS_HELD_KEY) is not False
diff --git a/docs/laws/INDEX.md b/docs/laws/INDEX.md
index 337ac76529da1497ec3674c5eff0ba30714ff149..97153757db04074df2b25b92059581b891c54ca5 100644
--- a/docs/laws/INDEX.md
+++ b/docs/laws/INDEX.md
@@ -41,18 +41,18 @@ Each agent's law files live at `agents/<name>/laws/`:
 | provider | ✅ LOCKED v1.12 (S308, DL-348) | 25 / 68 | S308 (DL-348) adds and proves `PROV-OUT-10` (a vendor fundamental is served only while the vendor's own history dates it as recent; a withheld one is named on the quality record; DRIFT-119). Before: S286 (DL-310) amends `PROV-TRG-01/02/04` and `PROV-OUT-08`: the barrier history also holds every held name; 24 / 67 unchanged. Before: S266 (DL-287) amends and re-proves `PROV-OUT-08`: barrier history ends on the run's as-of by lineage whenever the provider reaches it, missing lineage serves the fetch's UTC date, and a broken stored date fails before any fetch or history write (DRIFT-110); count unchanged; S255 (DL-269) amends and re-proves `PROV-OUT-02`: the regime records its four label thresholds; count unchanged; S251 amends `PROV-TRG-01` (every recorded data need, re-proven on graph-pull; DRIFT-082), `PROV-TRG-02` (the poll's key-and-edge bound, now green; DRIFT-086), `PROV-OUT-07` (served bars are raw; DRIFT-084) and narrows `PROV-OUT-04` (fetch time and fallback flag, now green; DRIFT-040); S249 adds and proves `PROV-TRG-05` (a `RunRequest`'s ingest serves the run's as-of whenever the provider reaches it; an unusable as-of is refused before any fetch; no run serves today; DRIFT-095); S243 adds and proves `PROV-OUT-09` (the extreme-move guard judges each ticker's newest session only; its √(n−1) ceiling stated) and amends `PROV-OUT-08`; S239 adds and proves `PROV-TRG-04` / `PROV-OUT-08` (the `BarrierHistory` per `AnalystRun`) and reconciles `PROV-TRG-02` with graph-pull; S238 adds and proves `PROV-OUT-07` (consolidated-tape volume, entitlement-respecting requests, loud refusal; DRIFT-080); DL-203 reconciles `PARAM` only; S213 adds FMP `^VIX` regime freshness evidence and proves `PROV-OUT-03` without adding clauses; S187 adds PARAM rows only; counters are clauses proven / clauses declared; S204 gives every clause a row and makes rowless clauses a hard gate |
 | analyst | ✅ LOCKED v1.12 (S284, DL-308) | 31 / 54 | S284 (DL-308) adds and proves `ANLZ-OUT-11`: the lexicon sentiment pillar scores only headlines that name the ticker's company. S279 (DL-302) adds and proves `ANLZ-PERF-02`: the held-stop read shares one lazy Fill read across the book and retains each lineage width; no decision changes. S259 (DL-276) reconciles `PARAM` only: the bounds of `scaled_stop_atr_multiplier` follow the code, no clause changes; S255 (DL-269) adds and proves `ANLZ-OUT-10`: each scored recommendation records its constants and actual mean order; S253 adds and proves `ANLZ-IN-05` (a candidate under `required_history_bars` is scored; only fewer than `min_history_bars` rejects; DRIFT-096); S251 adds and proves `ANLZ-OUT-09` (the held-position stop check; DRIFT-074) and names the graph-pull trigger in `ANLZ-TRG-02` (DRIFT-086); DL-203 reconciles `PARAM` only; S211 adds and proves `ANLZ-OBS-06` for decision-time favourable-excursion target evidence and missing-estimate rejection; S205 rewrites `ANLZ-TYP-01` into required fields without moving the count; S198 declares and proves `ANLZ-OBS-05`; S156 citation check plus S186's `ANLZ-OBS-04`; counters are clauses proven / clauses declared; S204 gives every clause a row and makes rowless clauses a hard gate |
 | scanner | ✅ LOCKED v1.5 (S259, DL-276) | 18 / 41 | S259 (DL-276) reconciles `PARAM` only: the upper bound of `min_average_volume` follows the code, no clause changes; S251 names the graph-pull trigger in `SCAN-TRG-02` (DRIFT-085) and narrows `SCAN-TYP-01`'s version sentence (DRIFT-060); DL-203 reconciles `PARAM` only; S205 rewrites `SCAN-TYP-01` into required fields and closes DRIFT-047 without moving the count; S183's `SCAN-OUT-06`/`SCAN-OUT-07`; counters are clauses proven / clauses declared; S204 gives every clause a row and makes rowless clauses a hard gate |
-| portfolio_manager | ✅ LOCKED v1 (S70), amended **v1.12** (S259, DL-276) | 33 / 51 | S259 (DL-276) reconciles `PARAM` only: the bounds of six rows follow the code, no clause changes; S251 narrows `PM-OBS-01`/`PM-OUT-06`/`PM-STA-04` (no PM snapshot; DRIFT-039), `PM-OBS-04` (per candidate; DRIFT-065), uses emitted strings in `PM-OUT-03` (DRIFT-037), names graph-pull in `PM-TRG-02` (DRIFT-086), narrows `PM-TYP-03`'s version sentence (DRIFT-060); files DRIFT-098; S240 adds and proves `PM-IN-05`: held names weighed once per ticker at the run's own snapshot marks, a resumed run at the snapshot of the run it resumes (DRIFT-079 closed); DL-203 reconciles `PARAM` only; S220 amends and re-proves `PM-NEV-08` / `PM-OBS-03`: correlated issuers contribute on the ADR-0030 `0.50..0.90` ramp and gate detail renders applied weights; S211 adds and proves `PM-OBS-05`: reward-risk compares measured target evidence against stop risk and can reject measured upside below measured downside at the configured floor; S210 amends `PM-NEV-06`/`PM-NEV-08`/`PM-NEV-09` so concentration ratios use deployed capital and deployment-floor evidence is explicit without moving the count; S208 declares and proves `PM-OBS-04`; S197 declared and proved `PM-OBS-03`; S184 made PM-NEV-07/08/09 green and closed the v1.3 widened PM-NEV-06 and PM-TYP-03 rows; S204 gives every clause a row and makes rowless clauses a hard gate |
+| portfolio_manager | ✅ LOCKED v1 (S70), amended **v1.13** (S309, DL-350) | 33 / 51 | S309 (DL-350) has `PM-OBS-01` name `request_run_id`, the run a `PMRun` serves; S259 (DL-276) reconciles `PARAM` only: the bounds of six rows follow the code, no clause changes; S251 narrows `PM-OBS-01`/`PM-OUT-06`/`PM-STA-04` (no PM snapshot; DRIFT-039), `PM-OBS-04` (per candidate; DRIFT-065), uses emitted strings in `PM-OUT-03` (DRIFT-037), names graph-pull in `PM-TRG-02` (DRIFT-086), narrows `PM-TYP-03`'s version sentence (DRIFT-060); files DRIFT-098; S240 adds and proves `PM-IN-05`: held names weighed once per ticker at the run's own snapshot marks, a resumed run at the snapshot of the run it resumes (DRIFT-079 closed); DL-203 reconciles `PARAM` only; S220 amends and re-proves `PM-NEV-08` / `PM-OBS-03`: correlated issuers contribute on the ADR-0030 `0.50..0.90` ramp and gate detail renders applied weights; S211 adds and proves `PM-OBS-05`: reward-risk compares measured target evidence against stop risk and can reject measured upside below measured downside at the configured floor; S210 amends `PM-NEV-06`/`PM-NEV-08`/`PM-NEV-09` so concentration ratios use deployed capital and deployment-floor evidence is explicit without moving the count; S208 declares and proves `PM-OBS-04`; S197 declared and proved `PM-OBS-03`; S184 made PM-NEV-07/08/09 green and closed the v1.3 widened PM-NEV-06 and PM-TYP-03 rows; S204 gives every clause a row and makes rowless clauses a hard gate |
 | deliberator | ✅ LOCKED v1.21 (S305, DL-342) | 38 / 69 | S305 (DL-342) adds and proves DLIB-OUT-11, the packet states the meaning of every source-owned key it shows, each pinned to its code (work-queue 97 (c)). S303 (DL-340) adds and proves DLIB-OUT-10, the packet states the book, the batch, the ticker's past fills, the order's ATR and position identity, the VIX status and the earnings horizon (work-queue 98). S291 (DL-326) adds and proves DLIB-OUT-09, the judge rules on what distinguishes the order, and corrects DRIFT-118. S277 (DL-289 amendment 4) adds and proves DLIB-FAIL-05, refusal-only sticky switching with one model-attributed row per attempt; re-proves DLIB-FAIL-01, DLIB-OUT-02 (always-written llm_switches) and DLIB-DEP-05 (handed-over fallback construction). S276 (DL-289 amendment 1) adds and proves DLIB-DEP-05 and DLIB-NEV-11; amended DLIB-OUT-02 re-proven for the models that answered; effort defaults to empty. Before that S257 (DL-274) reconciles `PARAM` only: `max_tokens` defaults to 16,384 with the same upper bound and `request_timeout_seconds` may reach 300, no clause changes; S256 (DL-272) adds and proves `DLIB-IDM-04` (settle-on-take and visible reply faults), `DLIB-OBS-08` (every completion, including a repeat, is its own row), and proves spend attribution `DLIB-OBS-02`; S255 (DL-269) adds and proves `DLIB-OUT-08`: recorded arithmetic reproduces before rendering, with first-failure withholding and old-packet parity; DRIFT-102/103 corrected; S254 / ADR-0032 adds and proves `DLIB-NEV-10`: prompt libraries reach vendors only through the agent's own client; before that S252 / DL-261: `DLIB-TRG-01` now proven for the key-and-edge candidate bound and order-property filter, 27 / 59. S246 adds and proves `DLIB-OUT-06` (each debater turn records its guided reasoning exactly as written, or why it could not be read, never failing the turn or the order) and `DLIB-OUT-07` (each debated order's record carries its decision and evidence packet), and amends `DLIB-TYP-01`; S245 adds and proves `DLIB-NEV-09` (every fact a role prompt states about our code is pinned to that code; the false calendar-day staleness fact removed, DRIFT-092); DL-203 reconciles `PARAM` only; S222 moves the vendor adapters to `kernel/` and proves `DLIB-SEC-02` key containment; S214 narrows `vetoed_tickers` to `overturn` verdicts only, routes unreadable judge answers through loud fail-open, and proves `DLIB-OUT-04`; S206 adds and proves `DLIB-NEV-08`; S205 rewrites and proves `DLIB-TYP-01`; S200 adds `DLIB-OBS-07` and turns `DLIB-IDM-02` green by hashing the system prompt too; S199 adds `DLIB-OBS-05`/`DLIB-OBS-06`; S172 proves concurrent-order record order and pending-reply handling; S194 added `DLIB-OBS-04`; S189 added stop-reason audit evidence; S167 added `DLIB-OBS-03` proof |
-| execution | ✅ LOCKED **v1.16** (S283, DL-306) | 44 / 70 | `EXEC-NEV-07` demoted 2026-12-25 (DRIFT-120, DL-350). S283 (DL-306) adds and proves `EXEC-OBS-08` (no broker read is cut at a page limit; run-start reconciliation reads every order the graph waits on, by id where no listing shows it) and `EXEC-PERF-03` (a run-start broker read is bounded by the book), with PARAM row `broker_recent_order_days`. S280 (DL-303) amends and proves `EXEC-OUT-07` (an order the broker ended after filling part of it is a fill of that part, its rest told once) and adds and proves `EXEC-TYP-04` (`Fill.broker_filled_quantity`, read by every reader of an executed size); `EXEC-OBS-06` matches on the filled quantity. S279 (DL-302) adds and proves `EXEC-PERF-02`: the drop sweep reads each label once, sees written drops and contains one failed-read fault; the stop plan shares one lazy Fill read; no decision changes. S258 (DL-276) reconciles `PARAM` only: the bounds of `slippage_bps`, `min_promotion_runs`, `min_approval_rate` and `alpaca_timeout` follow the code, no clause changes; S252 / DL-261: `EXEC-TRG-07` bounds sync requests; new proven `EXEC-TRG-08` names graph-pull submit and its candidate/grace rule; DRIFT-100 corrected, 40 / 66. S251 adds and proves `EXEC-IDN-04` (the divergence-family Flag exception, `owns_graph` widened; DRIFT-094), names the contract's fields in `EXEC-OUT-01/02/04/05` (DRIFT-061) and narrows `EXEC-TYP-03`'s version sentence (DRIFT-060); S248 adds/proves `EXEC-OBS-07`: a broker-position divergence is flagged per episode, `critical` only when it survived a run, whatever the ticker's history; S230 adds/proves `EXEC-OBS-06`: the broker stop is the PM-decided stop, read through the shared resolver, and a mismatched live stop is replaced in place with `replaced_at`/`replaces` markers; S227 adds/proves `EXEC-NEV-07`: degraded `RunRequest`s hold buys without deliberation wait while exits and protective stops continue; DL-203 reconciles `PARAM` only; S209 amends `EXEC-OBS-05` so the stale-order sweep compares stop identity, not liveness views, without moving the count; S205 rewrites `EXEC-TYP-03` into required fields and records DRIFT-060/DRIFT-061; S190 adds/proves `EXEC-OBS-05`, the missing `EXEC-OBS-03` liveness limb, and `EXEC-STA-05`; counters are clauses proven / clauses declared; S204 gives every clause a row and makes rowless clauses a hard gate |
+| execution | ✅ LOCKED **v1.17** (S309, DL-350) | 45 / 70 | S309 (DL-350) amends `EXEC-NEV-07` and proves it on the ids production writes: a run placed with its buys held sends none, debate or no debate (DRIFT-120 corrected). S283 (DL-306) adds and proves `EXEC-OBS-08` (no broker read is cut at a page limit; run-start reconciliation reads every order the graph waits on, by id where no listing shows it) and `EXEC-PERF-03` (a run-start broker read is bounded by the book), with PARAM row `broker_recent_order_days`. S280 (DL-303) amends and proves `EXEC-OUT-07` (an order the broker ended after filling part of it is a fill of that part, its rest told once) and adds and proves `EXEC-TYP-04` (`Fill.broker_filled_quantity`, read by every reader of an executed size); `EXEC-OBS-06` matches on the filled quantity. S279 (DL-302) adds and proves `EXEC-PERF-02`: the drop sweep reads each label once, sees written drops and contains one failed-read fault; the stop plan shares one lazy Fill read; no decision changes. S258 (DL-276) reconciles `PARAM` only: the bounds of `slippage_bps`, `min_promotion_runs`, `min_approval_rate` and `alpaca_timeout` follow the code, no clause changes; S252 / DL-261: `EXEC-TRG-07` bounds sync requests; new proven `EXEC-TRG-08` names graph-pull submit and its candidate/grace rule; DRIFT-100 corrected, 40 / 66. S251 adds and proves `EXEC-IDN-04` (the divergence-family Flag exception, `owns_graph` widened; DRIFT-094), names the contract's fields in `EXEC-OUT-01/02/04/05` (DRIFT-061) and narrows `EXEC-TYP-03`'s version sentence (DRIFT-060); S248 adds/proves `EXEC-OBS-07`: a broker-position divergence is flagged per episode, `critical` only when it survived a run, whatever the ticker's history; S230 adds/proves `EXEC-OBS-06`: the broker stop is the PM-decided stop, read through the shared resolver, and a mismatched live stop is replaced in place with `replaced_at`/`replaces` markers; S227 adds/proves `EXEC-NEV-07`: degraded `RunRequest`s hold buys without deliberation wait while exits and protective stops continue; DL-203 reconciles `PARAM` only; S209 amends `EXEC-OBS-05` so the stale-order sweep compares stop identity, not liveness views, without moving the count; S205 rewrites `EXEC-TYP-03` into required fields and records DRIFT-060/DRIFT-061; S190 adds/proves `EXEC-OBS-05`, the missing `EXEC-OBS-03` liveness limb, and `EXEC-STA-05`; counters are clauses proven / clauses declared; S204 gives every clause a row and makes rowless clauses a hard gate |
 | monitor | ✅ LOCKED v1.4 (S279, DL-302) | 22 / 47 | S279 (DL-302) adds and proves `MON-PERF-03`: the end-of-run evaluation shares one lazy Fill read across the book and retains each decided width; no decision changes. S252 / DL-261: `MON-TRG-02` bounds both work kinds, sync from requests and their linked snapshot; DRIFT-097 corrected, 21 / 46 unchanged. S251 names the graph-pull triggers in `MON-TRG-02` (DRIFT-086) and files DRIFT-097 for the unbounded sync poll; S205 rewrites and proves `MON-TYP-01`; counters are clauses proven / clauses declared; S204 gives every clause a row and makes rowless clauses a hard gate |
 | reporter | ✅ LOCKED v1.5 (S253, DL-262, DL-263) | 26 / 43 | S253 rewrites `RPT-OUT-02` (book counts from the broker's fills in the run's window, outcomes since the inception; DRIFT-099), amends `RPT-IN-01` and `RPT-NEV-03` (DRIFT-101), and adds and proves `RPT-IDM-04`; S251 names the run's own benchmark lineage in `RPT-OUT-07` (DRIFT-087) and the graph-pull trigger in `RPT-TRG-02` (DRIFT-086); v1.3 (DL-224) latest-per-date snapshot; S226 adds benchmark-relative `performance_metrics`, as-of bounded graph reads, contained performance failure, and backward-compatible snapshots; S205 rewrites `RPT-TYP-01`; S156 removed orphan `RPT-OBS-03`; S204 gives every clause a row and makes rowless clauses a hard gate |
 | forecaster | ✅ LOCKED v1.14 (S292, work-queue 142) | 30 / 57 | S292 (DRIFT-117) amends `FORE-IDN-01`: the return leg scores with the injected model or the fixed fake, and a return `Model` node names the scorer; partial proof, 30 / 57 unchanged. The forecaster image chore (DRIFT-116) amends `FORE-IDN-01` and `FORE-PERF-01`: the sentiment leg scores with the injected model or the neutral fake, FinBERT is an offline research scorer, the image installs the `barrier` extra only, a sentiment `Model` node names the scorer; partial proofs, 30 / 57 unchanged. S288 / DL-312: each claim states, from the paths its probabilities were counted on, its expected return, the tenth close's 5th percentile and each barrier's median session, and its settlement the realised return (`FORE-OUT-11`); the scorecard's return scores (`FORE-OUT-12`); 28 / 55 → 30 / 57. Before: S286 / DL-310: a barrier claim on every held name, its live stop and declared target from the claim's close (`FORE-OUT-09`), held claims scored apart (`FORE-OUT-10`), one history read per run and open-claims-only settlement (`FORE-PERF-04`); 25 / 52 → 28 / 55. Before: S252 / DL-261: `FORE-TRG-01` bounds both current-run finders before props are read; local calls stay unbounded; 25 / 52 unchanged. S251 names the four legs (`FORE-IDN-01`), one node per prediction (`FORE-OBS-01`; DRIFT-081) and the shadow scorecards' subject (`FORE-IDM-03`; DRIFT-083); S243 amends and re-proves `FORE-FAIL-04` (a designed refusal is a `warning`, a missing input an `error`); S241 adds and proves `FORE-OUT-08`, `FORE-IDM-05`, `FORE-FAIL-05` (the settlement of each barrier claim and `barrier_scorecard`) and amends `FORE-IDN-02`/`TRG-01`/`OUT-03`; the S239 second follow-up (D10) re-words the barrier clauses for the provider-written history; the S239 follow-up amends `FORE-TRG-01`/`FORE-TRG-02` (graph-pull trigger; the deployed loop fires `forecast_barrier` only); S239 amends `FORE-IDN-02` and adds `FORE-IN-07`, `FORE-OUT-07`, `FORE-IDM-04`, `FORE-FAIL-04` (the barrier claim); DL-203 reconciled `PARAM`; S205 proved `FORE-TYP-01`; counters are clauses proven / clauses declared |
-| operator | ✅ LOCKED v1.10 (S269, DL-292) | 20 / 51 | S269 (DL-292) rewords and re-proves `OPR-FAIL-02`: only text, a number or a boolean is a value; `null`, lists and objects are omitted from required and optional parameters, so missing required values are refused with the existing sentence and audit, while scalar text and blank-text behavior are unchanged; DRIFT-112 corrected; no clause added; before that S268 (DL-290) rewords and re-proves `OPR-FAIL-02`: an intent of no known family, or lacking a parameter its family requires under any accepted name, is refused before its audit, which reads `refused`, and no `Intent` is written; the prompt states each family's parameter names; DRIFT-109 corrected; no clause added; before that S265 (DL-286) rewords and re-proves `OPR-FAIL-01`: failed requests are audited on both capabilities, one operator fault and one plain reason, no grammar or error text in graph; malformed JSON is a fault-free refusal; DRIFT-107/108 corrected; no clause added; before that S264 (DL-285) re-proves `OPR-STA-03` for vendor stop reasons and billed counts on both reply paths and adds/proves `OPR-FAIL-04` for audited, fault-free cut-offs with one sentence and explicit grammar preserved; DRIFT-106 corrected; before that S263 (DL-284) amends and re-proves `OPR-DEP-01` for provider effort resolution and pre-call model-family refusal; PARAM effort and CAP reconciled; before that S262 (DL-282) amends and re-proves `OPR-DEP-01` for the selected vendor, model resolution and no fallback; PARAM reconciled; before that S256 (DL-272) rewrites and proves `OPR-IDM-02`: duplicate commands share the audit and intent, but every model call has its own ledger row; DRIFT-104 corrected; S222 proves `OPR-SEC-01` key containment and `OPR-DEP-01` Anthropic-only dependency; S205 rewrites and proves `OPR-TYP-01`; counters are clauses proven / clauses declared |
+| operator | ✅ LOCKED v1.11 (S309, DL-350) | 20 / 51 | S309 (DL-350) rewords `OPR-DEP-01`: the vendor is the one the activation configuration names, and the running agent never moves to another. S269 (DL-292) rewords and re-proves `OPR-FAIL-02`: only text, a number or a boolean is a value; `null`, lists and objects are omitted from required and optional parameters, so missing required values are refused with the existing sentence and audit, while scalar text and blank-text behavior are unchanged; DRIFT-112 corrected; no clause added; before that S268 (DL-290) rewords and re-proves `OPR-FAIL-02`: an intent of no known family, or lacking a parameter its family requires under any accepted name, is refused before its audit, which reads `refused`, and no `Intent` is written; the prompt states each family's parameter names; DRIFT-109 corrected; no clause added; before that S265 (DL-286) rewords and re-proves `OPR-FAIL-01`: failed requests are audited on both capabilities, one operator fault and one plain reason, no grammar or error text in graph; malformed JSON is a fault-free refusal; DRIFT-107/108 corrected; no clause added; before that S264 (DL-285) re-proves `OPR-STA-03` for vendor stop reasons and billed counts on both reply paths and adds/proves `OPR-FAIL-04` for audited, fault-free cut-offs with one sentence and explicit grammar preserved; DRIFT-106 corrected; before that S263 (DL-284) amends and re-proves `OPR-DEP-01` for provider effort resolution and pre-call model-family refusal; PARAM effort and CAP reconciled; before that S262 (DL-282) amends and re-proves `OPR-DEP-01` for the selected vendor, model resolution and no fallback; PARAM reconciled; before that S256 (DL-272) rewrites and proves `OPR-IDM-02`: duplicate commands share the audit and intent, but every model call has its own ledger row; DRIFT-104 corrected; S222 proves `OPR-SEC-01` key containment and `OPR-DEP-01` Anthropic-only dependency; S205 rewrites and proves `OPR-TYP-01`; counters are clauses proven / clauses declared |
 | supervisor | ✅ LOCKED v1.3 (S251, DL-260) | 23 / 48 | S251 declares the divergence-family exception in `SUP-IDN-02` (DRIFT-094) and proves `SUP-OBS-02` (DRIFT-076); v1.2 (DL-225) `last_successful_run`; S205 rewrites and proves `SUP-TYP-01`; S179 proves append-only `FaultResolution` retirement (`SUP-OBS-03`); counters are clauses proven / clauses declared |
 | curator | ✅ LOCKED v1.1 (S205) | 23 / 47 | S205 rewrites and proves `CUR-TYP-01`; counters are clauses proven / clauses declared |
 | researcher | ✅ LOCKED v1.2 (DL-203) | 20 / 43 | DL-203 reconciles `PARAM` only; S205 rewrites and proves `RES-TYP-01`; counters are clauses proven / clauses declared |
 | master | ✅ LOCKED v1.12 (S277, DL-289) | 33 / 58 | S277 (DL-289 amendment 4) re-proves every-candidate probing, later proven fallback/key handover, refusal and unanswered pass-over, and recorded llm_fallbacks; no clause added. S276 (DL-289 amendment 1) adds and proves MST-OUT-05, MST-NEV-08 and MST-FAIL-08; amended MST-OUT-04, MST-NEV-07 and MST-OBS-04 re-proven for ordered candidate choice, key containment and recorded passed-over outcomes. Before that S272 (DL-297) adds and proves MST-TRG-03, MST-ORD-04 and MST-OBS-05 and proves amended MST-OUT-03; DRIFT-113 corrected, recovery at boot not built; before that S262 (DL-282) amends and re-proves `MST-OUT-04` for selected-vendor readiness and adds and proves `MST-NEV-07` for validated probe/key selection; DRIFT-105 corrected; before that S251 adds and proves `MST-FAIL-07` (the start-up refusal of an unhonourable remediation mode; remediation outside the constitution until DL-36 C/D; DRIFT-059); S244 amends and proves `MST-TRG-01`/`MST-ORD-02`, re-proves `MST-STA-02`/`MST-IDM-01`, and adds and proves `MST-IDM-03` (boot-id replay), `MST-ORD-03` (concurrent EHLO) and `MST-FAIL-06` (loud budget exhaustion), DRIFT-091; S232 adds and proves `MST-DEP-05` (substrate-only imports) and corrects `MST-NEV-01`/`MST-SEC-03`/`MST-DEP-03` to name the pack data actually consulted; DL-203 reconciles `PARAM` only; S217 adds and proves `MST-OUT-04` whole-fleet readiness and `MST-FAIL-05` classification; S205 rewrites and proves `MST-TYP-01`; S188 adds and proves credential-test handover guards; RSA/Key Vault clauses deferred S74; S204 gives every clause a row and makes rowless clauses a hard gate |
-| dispatcher | ✅ LOCKED v1.16 (S307, S304, S302, DL-347, DL-341, DL-338) | 70 / 73 | S307 (DL-347) adds and proves DSP-IDM-06 (a crash loop whose cause the master has escalated is told once a run, under that cause; every other alarm at once as before), and amends DSP-IDN-05, DSP-OUT-07, DSP-OUT-08, DSP-IDM-04, DSP-DEP-01, DSP-OBS-03 and CAP (`Escalation` read). S304 (DL-341) amends DSP-SEC-05: every ARM call is labelled `application/json` (unlabelled, ARM refused all 16 stops 415 on 2026-12-07). S302 (DL-338) adds and proves DSP-IDN-07, DSP-TRG-08, DSP-NEV-06, DSP-FAIL-07, DSP-SEC-05, DSP-DEP-03 and DSP-OBS-07 (the fleet's apps are stopped once the night's run has its Snapshot and started again after the window, as the job's identity holding read, start and stop on the resource group only; a failure is one Fault and never changes the fire), and amends the purpose line, DSP-IDN-03, DSP-SEC-03, DSP-DEP-01, DSP-OBS-05 and CAP. S301 (DL-337) adds and proves DSP-TRG-07 (status fires are the job `status-cron`, every five minutes all day, at most 240 s), DSP-SEC-04 (the job holds the graph and the bot only) and DSP-DEP-02 (every deploy path keeps it). S300 (DL-336) adds and proves the status reader's eight clauses (DSP-IDN-06, DSP-IN-06, DSP-TRG-06, DSP-OUT-11, DSP-NEV-05, DSP-IDM-05, DSP-FAIL-06, DSP-OBS-06: the operator's `/status` answered once, to the operator's chat only, with the newest scheduled run's brief) and amends the purpose line, DSP-IDN-03, DSP-SEC-02, DSP-DEP-01 and CAP. S298 (DL-334) adds and proves DSP-OBS-05 (every fire leaves one `DispatchFire` record of what it did, after its dispatch and before the sensor) and DSP-FAIL-05 (a record that cannot be written is one Fault and one line, never a change to the fire), and amends the purpose line, DSP-IDN-03's scope and CAP. S297 (DL-333) amends and re-proves DSP-FAIL-01 (a refused send's fault names Telegram's own reason as one word, and no later step replaces the first failure's word) and DSP-OUT-05 (the held-run notice promises no answer cadence); no clause added; count unchanged. S296 (DL-332) adds and proves DSP-TRG-05 (a held fire stays on the operator's bot until 30 s before the next tick and acts on a press at once) and DSP-PERF-02 (a press acknowledged within seconds), and amends DSP-STA-02, DSP-OBS-04 and CAP (`wait_answer`). S287 (DL-311) adds and proves DSP-OUT-10 (the brief's book lines: the held names past their declared target and the forecast's odds, from the active Positions and the session's held claims read by key), amends DSP-DEP-01 and CAP for the Position and BarrierForecast reads, and moves DSP-OUT-09 back under Outputs. S285 (DL-309) adds and proves DSP-NEV-04 (a placed run is never held again) and DSP-OBS-04 (each fire's line says what it did), amends DSP-TRG-01 and DSP-PERF-01 (the last placing fire is the 23:10 tick) and DSP-IDM-02, and proves DSP-TYP-01 with the fourth action, `already-placed`. S278 (DL-301 amendment 7) amends and re-proves DSP-IN-05 for named platform failures, unknown warnings except the five measured deploy/wake by-products, and the platform's own safe why; A31-A37 also re-prove DSP-IDM-04 and DSP-OUT-07. No clause added; count unchanged. S277 (DL-289 amendment 4) re-proves DSP-OUT-09 with activation parts before the runs switch lines; no clause added. S276 (DL-289 amendment 1) adds and proves DSP-OUT-09 for the brief LLM line; DSP-DEP-01 and CAP include recent AgentInstance reads, dependency envelope still gray. Before that S275 (DL-301 amendments 1 and 2) adds and proves the ten sensor clauses; A1–A30 pass and all 35 specified breaks turn a builder test red, then restore. S251 names the daily brief in the purpose line and `DSP-IDN-03` (DRIFT-077); Component book under `orchestration/laws/dispatcher/`; scheduled placement, the human-hold loop and the daily brief (S234, DL-230/DL-231); `orchestration.dispatcher.Dispatcher` named out of scope by DL-221; closes DRIFT-068 and DRIFT-069 |
+| dispatcher | ✅ LOCKED v1.17 (S309, S307, S304, S302, DL-350, DL-347, DL-341, DL-338) | 70 / 73 | S309 (DL-350) amends DSP-OUT-04 and DSP-OUT-05: a degraded `RunRequest` records whether its buys are held, and the notice says so. S307 (DL-347) adds and proves DSP-IDM-06 (a crash loop whose cause the master has escalated is told once a run, under that cause; every other alarm at once as before), and amends DSP-IDN-05, DSP-OUT-07, DSP-OUT-08, DSP-IDM-04, DSP-DEP-01, DSP-OBS-03 and CAP (`Escalation` read). S304 (DL-341) amends DSP-SEC-05: every ARM call is labelled `application/json` (unlabelled, ARM refused all 16 stops 415 on 2026-12-07). S302 (DL-338) adds and proves DSP-IDN-07, DSP-TRG-08, DSP-NEV-06, DSP-FAIL-07, DSP-SEC-05, DSP-DEP-03 and DSP-OBS-07 (the fleet's apps are stopped once the night's run has its Snapshot and started again after the window, as the job's identity holding read, start and stop on the resource group only; a failure is one Fault and never changes the fire), and amends the purpose line, DSP-IDN-03, DSP-SEC-03, DSP-DEP-01, DSP-OBS-05 and CAP. S301 (DL-337) adds and proves DSP-TRG-07 (status fires are the job `status-cron`, every five minutes all day, at most 240 s), DSP-SEC-04 (the job holds the graph and the bot only) and DSP-DEP-02 (every deploy path keeps it). S300 (DL-336) adds and proves the status reader's eight clauses (DSP-IDN-06, DSP-IN-06, DSP-TRG-06, DSP-OUT-11, DSP-NEV-05, DSP-IDM-05, DSP-FAIL-06, DSP-OBS-06: the operator's `/status` answered once, to the operator's chat only, with the newest scheduled run's brief) and amends the purpose line, DSP-IDN-03, DSP-SEC-02, DSP-DEP-01 and CAP. S298 (DL-334) adds and proves DSP-OBS-05 (every fire leaves one `DispatchFire` record of what it did, after its dispatch and before the sensor) and DSP-FAIL-05 (a record that cannot be written is one Fault and one line, never a change to the fire), and amends the purpose line, DSP-IDN-03's scope and CAP. S297 (DL-333) amends and re-proves DSP-FAIL-01 (a refused send's fault names Telegram's own reason as one word, and no later step replaces the first failure's word) and DSP-OUT-05 (the held-run notice promises no answer cadence); no clause added; count unchanged. S296 (DL-332) adds and proves DSP-TRG-05 (a held fire stays on the operator's bot until 30 s before the next tick and acts on a press at once) and DSP-PERF-02 (a press acknowledged within seconds), and amends DSP-STA-02, DSP-OBS-04 and CAP (`wait_answer`). S287 (DL-311) adds and proves DSP-OUT-10 (the brief's book lines: the held names past their declared target and the forecast's odds, from the active Positions and the session's held claims read by key), amends DSP-DEP-01 and CAP for the Position and BarrierForecast reads, and moves DSP-OUT-09 back under Outputs. S285 (DL-309) adds and proves DSP-NEV-04 (a placed run is never held again) and DSP-OBS-04 (each fire's line says what it did), amends DSP-TRG-01 and DSP-PERF-01 (the last placing fire is the 23:10 tick) and DSP-IDM-02, and proves DSP-TYP-01 with the fourth action, `already-placed`. S278 (DL-301 amendment 7) amends and re-proves DSP-IN-05 for named platform failures, unknown warnings except the five measured deploy/wake by-products, and the platform's own safe why; A31-A37 also re-prove DSP-IDM-04 and DSP-OUT-07. No clause added; count unchanged. S277 (DL-289 amendment 4) re-proves DSP-OUT-09 with activation parts before the runs switch lines; no clause added. S276 (DL-289 amendment 1) adds and proves DSP-OUT-09 for the brief LLM line; DSP-DEP-01 and CAP include recent AgentInstance reads, dependency envelope still gray. Before that S275 (DL-301 amendments 1 and 2) adds and proves the ten sensor clauses; A1–A30 pass and all 35 specified breaks turn a builder test red, then restore. S251 names the daily brief in the purpose line and `DSP-IDN-03` (DRIFT-077); Component book under `orchestration/laws/dispatcher/`; scheduled placement, the human-hold loop and the daily brief (S234, DL-230/DL-231); `orchestration.dispatcher.Dispatcher` named out of scope by DL-221; closes DRIFT-068 and DRIFT-069 |
 | surfaces | ✅ LOCKED v1.10 (S298, S287, S274, S270, S267, S263, S262, S251, S236, S229, S228) | 33 / 40 | S298 (DL-334) adds and proves `SRF-OUT-10` (the fleet panel's cron stage reads the run's dispatcher fires: how many, the one that placed it in the operator's time, how many failed); before that S287 (DL-311) adds and proves `SRF-OUT-09` (the selected run's book panel: the brief's book lines and a row per held name, the likeliest to reach its stop first leading) and aligns the test-plan's status line; before that S274 (DL-300) reconciles `PARAM` only: `master_window_start_utc` is 22:00, the master's live wake (DL-294 amendment 1); no clause changes; before that S270 (DL-295) reconciles `PARAM` only: `window_end_utc` is 23:30 and the new `window_days_utc` is 1-5, the operator's wake window (DL-294); no clause changes; before that S267 (DL-288) adds and proves `SRF-DEP-04`: complete-tag evidence from every attempt of a successful image-build run, latest first and earlier attempts newest first, with main-history and unreadable-evidence guards; DRIFT-111 corrected; before that S263 (DL-284) amends and re-proves `SRF-DEP-03` for model-family disconnection and its start-up reason; before that S262 (DL-282) adds and proves `SRF-DEP-03`: dashboard chat binds only through its selected provider and disconnects for absent keys, unknown providers and either vendor configuration error; DRIFT-105 corrected; before that S251 narrows `SRF-OUT-03` (quick asks write no audit fact; DRIFT-078); Component book under `surfaces/laws/`; dashboard, CLI, MCP, chat and operator-intent write boundaries; S236 adds and proves `SRF-OUT-08` (the unattended scorecard) and the `scorecard` tool, and files DRIFT-078; selected-run scoping cites corrected DRIFT-022 |

 See [ledger.md](ledger.md) for the canonical version of this table.
diff --git a/docs/laws/drift-register.md b/docs/laws/drift-register.md
index bbde9f7301fb8671104893f3519880c64c3f649f..30677772c590c2ee3d3d687f99137907d33e0b9c 100644
--- a/docs/laws/drift-register.md
+++ b/docs/laws/drift-register.md
@@ -132,7 +132,7 @@ vs a later decision) · `code-drift` (code diverged from intent) · `gap` (inten
 | DRIFT-073 | `EXEC-PARAM broker_stop_fallback_stop_pct` / `EXEC-OBS-03` | The fallback stop is for positions *"with no PM stop lineage"* (the `PARAM` row); a stop is placed at the width the PM decided. | From **2026-09-05** (DL-156 flipped the stop mode to `scaled`) every buy's stop was placed at the **5 %** fallback although its lineage carried a decided `stop_pct`. Broker-adopted `Position`s carry the monitor's `default_stop_pct` (0.05, `degraded: True`) and S225 measured 55 / 55 stops placed from such keys; execution recorded `stop_pct_source=position`, which was true and hid that the Position's own width was the fallback. Measured 2026-09-25 (DL-222): all **25** live stops at 5.00–5.02 %, **9** of them off their decided width (tighten AMZN/BAC/BMY/MDLZ/SCHW/USB, widen CSCO/DOW/META). The analyst's held-stop inputs and the monitor's watchdog read the same 5 %. | code-drift | **CORRECTED (S230, execution laws v1.9, 2026-09-25).** `contracts/stop_width.py` resolves the width from the one exact lineage buy (source `lineage`, else `fallback`), read by all three readers; `EXEC-OBS-06` replaces a mismatched `new` live stop in place with `replaced_at`/`replaces` markers and refuses (warning fault, old stop kept) an `accepted` order, a move to or above the price, or a broker refusal. The `PARAM` rationale now says when the fallback applies. The live stops move on the first run after deploy (operator approval; list re-measured on the day). |
 | DRIFT-093 | `EXEC-OBS-07` (new, v1.10); no clause before it | A divergence's severity follows persistence: `warn` at first sight, `critical` only when it survived a run (adoption failed), every time the ticker diverges (S178's intent). | No clause declared the flag lifecycle; S178's tests cited `EXEC-TRG-07`, which is about the snapshot. The code asked whether a `warn` Flag **existed** for `broker-position-divergence:{kind}:{ticker}`, not whether one was open, and Flags are append-only, so each ticker's `warn` and `critical` keys could each be used once. *[measured by the planner, DL-253]* 40 of 53 live subjects held a spent `warn` (their next divergence `critical` on sight: MDLZ 09-30, BAC 09-29) and 12 held both (their next divergence raises **nothing**, even when it persists); reproduced on `InMemoryGraphStore` with no `.env`. | law gap (silence) + code-drift | **CORRECTED (S248, execution laws v1.10, 2026-10-01; [DL-254](../design-log.md)).** New `EXEC-OBS-07`. The subject names its episode (`…:{kind}:{ticker}:{first-sight snapshot key}`); severity is read from the open episode found in memory (one read of `Flag`, one of `FlagResolution`); an open S178-format Flag is the open episode; the writer never writes a key it has read. Readers unchanged; no migration. Unit-proven (`agents/execution/tests/test_reconciliation_flag_episodes.py`, `test_reconciliation_flag_upgrade.py`); F1 (the 53 live subjects replayed in memory) and F2 (the first run after the retag) are the planner's. |
 | DRIFT-094 | supervisor `SUP-IDN-02` / execution CAP `write_own_labels_only` | `SUP-IDN-02`: *"The supervisor exclusively writes these graph labels (single-writer rule): `Message`, `Agent`, `Flag`, `Fault`, `FlagResolution`."* Execution's CAP lists neither label and says `write_own_labels_only`; `contracts/execution.py` `owns_graph` lists neither, `contracts/supervisor.py` lists both. | Execution writes divergence `Flag`s at run start (S120, DRIFT-020) and `FlagResolution`s (S178), and `agents/execution/reconciliation_flags.py` says in a comment that the keys are supervisor-owned. Nothing stops it at runtime: the vocabulary pack's `owners` map is empty on purpose (`_owners_note`), so `GuardedGraphStore`'s ownership check never fires. Found by S248's law reading (2026-10-01); no row recorded it. S248 changed how execution chooses the subject and severity, not whether it writes either label. | law/code contradiction (pre-existing) | **CORRECTED (S251, execution laws v1.11 + supervisor laws v1.3, 2026-10-01; ruling A, option (a), [DL-259](../design-log.md) / [DL-260](../design-log.md) D6).** Declared in both books: new `EXEC-IDN-04` (execution writes the divergence family and no other `Flag`/`FlagResolution`), and `SUP-IDN-02` names the one exception by family, never by agent. Execution's CAP labels and `contracts/execution.py` `owns_graph` gain both labels; nothing else in `contracts/` moved, and nothing reads `owns_graph` at runtime. `tests/test_boundary_map.py::test_each_graph_label_has_one_writer` now allows exactly that pair, shared by exactly those two contracts. Proven by `agents/execution/tests/test_divergence_flag_ownership.py::test_every_label_the_divergence_writer_writes_is_declared`. The vocabulary pack's `owners` map is untouched (still empty). *Was: OPEN (S248, 2026-10-01): declare the exception in both books, the CAP block and `owns_graph`, or route the writes through a supervisor capability.* |
-| DRIFT-120 | `EXEC-NEV-07` | On a run whose `RunRequest` is degraded, execution never submits a buy and never waits for the debate before holding it. | *[measured 2026-12-25]* The guard reads `run-request:<PM run id>`, a key production never writes: it matches 0 of 145 `PMRun`s and `held_degraded` was never recorded. It is also asked only when no `DeliberationRun` exists. 9 debated buys went out on 5 of the 11 degraded nights. S227's tests seed the `RunRequest` under the PM's id, so they pass ([DL-350](../design-log.md)). | code-drift | **OPEN** — work-queue 152 (S309); the operator chooses which nights hold buys. No unreviewed buy is possible meanwhile (`EXEC-NEV-06`). |
+| DRIFT-120 | `EXEC-NEV-07` | On a run whose `RunRequest` is degraded, execution never submits a buy and never waits for the debate before holding it. | *[measured 2026-12-25]* The guard reads `run-request:<PM run id>`, a key production never writes: it matches 0 of 145 `PMRun`s and `held_degraded` was never recorded. It is also asked only when no `DeliberationRun` exists. 9 debated buys went out on 5 of the 11 degraded nights. S227's tests seed the `RunRequest` under the PM's id, so they pass ([DL-350](../design-log.md)). | code-drift | **CORRECTED (S309, execution laws v1.17, 2026-12-25; [DL-350](../design-log.md)).** The `PMRun` carries the id of the run it serves, the guard reads that run's `RunRequest` and asks before it looks for a debate, and only a run whose failed agents do the debating holds its buys (the operator's choice). `orchestration/tests/test_degraded_night.py` runs whole nights on the ids the production writers use. |
 | DRIFT-100 | `EXEC-TRG-08` (new, v1.12); no graph-pull submit clause before it | The deployed submission trigger and its pending-work payload bound are declared in the execution constitution. | Whole-book S252 reading: `EXEC-TRG-01/02` name RPC and pub/sub only (`TRG-02` still calls pub/sub primary); the deployed loop finds PMRun nodes without EXECUTED_BY and applies the deliberation grace predicate. | law gap (silence) | **CORRECTED (S252, execution laws v1.12, 2026-10-02; [DL-261](../design-log.md)).** New `EXEC-TRG-08`: graph submit once from unexecuted candidates not waiting for deliberation, found by key and edge, props fetched only for candidates. The payload case, grace-boundary test and existing submit-anchor test prove it. No broker or policy changes; `EXEC-TRG-02`'s out-of-scope primary-path qualifier is reported and unchanged. |

 ## Portfolio Manager (`PM`)
diff --git a/docs/laws/ledger.md b/docs/laws/ledger.md
index 447eb54dc44712376f280e833aa52d911e26cd2b..74a445d471b2b55597c5aaf2150c88fabf0c647a 100644
--- a/docs/laws/ledger.md
+++ b/docs/laws/ledger.md
@@ -39,17 +39,17 @@ and torn down to zero. Historical Neo4j rows remain valid evidence for the pre-S
 | scanner | ✅ v1.5 (LOCKED) | 18 / 41 | 🟨 partial — **18 of 41 clauses proven**: S259 (DL-276) reconciles `PARAM` only (the upper bound of `min_average_volume` follows the code; no clause moves); S251 (DL-260) names the graph-pull trigger in `SCAN-TRG-02` (a `MarketData` with no `SCANNED_BY` edge, found by key and edge; DRIFT-085) and narrows `SCAN-TYP-01`'s version sentence (DRIFT-060), count unchanged; S205 rewrites `SCAN-TYP-01` into required fields and closes DRIFT-047 without moving the count; S183 added and proved `SCAN-OUT-06`/`SCAN-OUT-07`; S204 gives every clause a row and promotes missing rows to a hard gate |
 | analyst | ✅ v1.12 (LOCKED) | 31 / 54 | 🟨 partial — **31 of 54 clauses proven** after S284 (DL-308) adds and proves `ANLZ-OUT-11`: the lexicon sentiment pillar scores only headlines that name the ticker's company, no pillar below two; before that S279 (DL-302) adds and proves `ANLZ-PERF-02`: the held-stop read shares one lazy Fill read across the book and retains each lineage width, no decision changes; before that S259 (DL-276) reconciles `PARAM` only (the bounds of `scaled_stop_atr_multiplier` follow the code; no clause moves) and S255 (DL-269) adds and proves `ANLZ-OUT-10`: each scored recommendation records its constants and actual mean order; before that S253 (DL-263) adds and proves `ANLZ-IN-05`: a candidate under `required_history_bars` is scored on the indicators its bars allow, each missing core indicator visible as `<metric>_missing_bars`, and only fewer than `min_history_bars` rejects (DRIFT-096); before that S251 (DL-260) adds and proves `ANLZ-OUT-09`: a held position's stop check reads the shared stop-width resolver, a close at or below the decided stop is a forced `stop` sell, a live broker stop owns the exit, an unreadable book is a fault (DRIFT-074); `ANLZ-TRG-02` names the graph-pull trigger (DRIFT-086); before that S211 adds and proves `ANLZ-OBS-06`: decision-time favourable-excursion target evidence is measured from prior settled windows, serialized, and missing evidence rejects instead of falling back to a constant target; S205 rewrites `ANLZ-TYP-01` into required fields without moving the count; S198 adds and proves `ANLZ-OBS-05`; S186 adds and proves `ANLZ-OBS-04`; S204 gives every clause a row and promotes missing rows to a hard gate · S152 declared 3 new clauses (43→46) · S169-sweep demoted `ANLZ-OBS-01` |
 | forecaster | ✅ v1.14 (LOCKED) | 30 / 57 | 🟨 partial — **30 of 57 clauses proven**; S292 (work-queue 142, DRIFT-117) amends `FORE-IDN-01` to say the return leg scores with the injected model or the fixed fake and a return `Model` node names the scorer, a partial proof, count unchanged; before that, the forecaster image chore (work-queue 141 A, DRIFT-116) amends `FORE-IDN-01` and `FORE-PERF-01` to say the sentiment leg scores with the injected model or the neutral fake and FinBERT is an offline research scorer, with partial proofs on both (the image installs the `barrier` extra only; a sentiment `Model` node names the scorer); before that, after S288 (DL-312): each claim states its return and its settlement what happened (`FORE-OUT-11`), the scorecard's return scores (`FORE-OUT-12`), both new and green; before that, 28 / 55 after S286 (DL-310): a barrier claim on every held name (`FORE-OUT-09`, `FORE-OUT-10`, `FORE-PERF-04` new and green); before that, 25 / 52 after S252 (DL-261): `FORE-TRG-01` bounds both current-run finders before props are read; local calls stay unbounded; 25 / 52 unchanged; v1.9 (S251, DL-260) names the four legs in `FORE-IDN-01`, one recorded node per prediction in `FORE-OBS-01` (DRIFT-081) and the three shadow scorecards in `FORE-IDM-03` (DRIFT-083), all still gray, count unchanged; v1.8 (S243, DL-247) amends and re-proves `FORE-FAIL-04`: a designed "no claim" records a `warning`, a missing or broken input an `error` (DRIFT-089), count unchanged; after S241 (DL-243) adds and proves `FORE-OUT-08` (each claim settled once by EXP-018's rule from a provider-written `MarketData`; `barrier_scorecard` over EXP-018's fixed climatology), `FORE-IDM-05` (settled once, one pass per run) and `FORE-FAIL-05` (void with a named reason, never a false outcome), and amends and re-proves `FORE-IDN-02`/`TRG-01`/`OUT-03`; v1.6 (S239, DL-241 D10) re-words `FORE-IN-07`/`TRG-01`/`OUT-07`/`IDM-04`/`FAIL-04`/`NEV-04` for the provider-written history, count unchanged; before that the S239 follow-up amends and re-proves `FORE-TRG-01`/`FORE-TRG-02` (the deployed graph-pull loop fires `forecast_barrier` only; count unchanged); S239 amends `FORE-IDN-02` and adds `FORE-IN-07`, `FORE-OUT-07`, `FORE-IDM-04`, `FORE-FAIL-04` (the barrier claim), each proven; 27 have a gray row |
-| portfolio_manager | ✅ v1 (LOCKED, amended **v1.12**) | 33 / 51 | 🟨 partial — **33 of 51 clauses proven** after S259 (DL-276) reconciles `PARAM` only (the bounds of six rows follow the code; no clause moves) and S251 (DL-260) narrows `PM-OBS-01`/`PM-OUT-06`/`PM-STA-04` to what `PMRun` and `OrderIntentResult` carry (the `portfolio_state_snapshot` promise withdrawn, DRIFT-039; `PM-STA-04` now green), makes `PM-OBS-04` per candidate (DRIFT-065), uses the emitted reason strings in `PM-OUT-03` (DRIFT-037), names the graph-pull trigger in `PM-TRG-02` (DRIFT-086) and narrows `PM-TYP-03`'s version sentence (DRIFT-060); DRIFT-098 filed for `PM-OUT-01`/`PM-TYP-03`; before that S240 adds and proves `PM-IN-05`: a run weighs each held ticker once at its own snapshot mark (adoption mark, then cost, as fallbacks) and a resumed run reads the snapshot of the run it resumes, closing DRIFT-079; `PM-IDN-01` stays gray (current-state conjunct proven, the whole-purpose boundary proof still owed); S220 amends and re-proves `PM-NEV-08` / `PM-OBS-03`: correlated issuers contribute on the ADR-0030 `0.50..0.90` ramp and gate detail renders the applied weights; S211 adds and proves `PM-OBS-05`: reward-risk now compares measured target evidence against stop risk, varies across measured profiles, and rejects measured upside below measured downside at the configured floor; S210 amends `PM-NEV-06`/`PM-NEV-08`/`PM-NEV-09` so concentration ratios use deployed capital and deployment-floor evidence is explicit without moving the count; S208 declares and proves `PM-OBS-04`; S197 declared and proved `PM-OBS-03`; S184 made PM-NEV-07/08/09 green and closed the v1.3 widened PM-NEV-06 and PM-TYP-03 rows |
+| portfolio_manager | ✅ v1 (LOCKED, amended **v1.13**) | 33 / 51 | 🟨 partial — **33 of 51 clauses proven**; S309 (DL-350) has `PM-OBS-01` name `request_run_id`, the run a `PMRun` serves; before that S259 (DL-276) reconciles `PARAM` only (the bounds of six rows follow the code; no clause moves) and S251 (DL-260) narrows `PM-OBS-01`/`PM-OUT-06`/`PM-STA-04` to what `PMRun` and `OrderIntentResult` carry (the `portfolio_state_snapshot` promise withdrawn, DRIFT-039; `PM-STA-04` now green), makes `PM-OBS-04` per candidate (DRIFT-065), uses the emitted reason strings in `PM-OUT-03` (DRIFT-037), names the graph-pull trigger in `PM-TRG-02` (DRIFT-086) and narrows `PM-TYP-03`'s version sentence (DRIFT-060); DRIFT-098 filed for `PM-OUT-01`/`PM-TYP-03`; before that S240 adds and proves `PM-IN-05`: a run weighs each held ticker once at its own snapshot mark (adoption mark, then cost, as fallbacks) and a resumed run reads the snapshot of the run it resumes, closing DRIFT-079; `PM-IDN-01` stays gray (current-state conjunct proven, the whole-purpose boundary proof still owed); S220 amends and re-proves `PM-NEV-08` / `PM-OBS-03`: correlated issuers contribute on the ADR-0030 `0.50..0.90` ramp and gate detail renders the applied weights; S211 adds and proves `PM-OBS-05`: reward-risk now compares measured target evidence against stop risk, varies across measured profiles, and rejects measured upside below measured downside at the configured floor; S210 amends `PM-NEV-06`/`PM-NEV-08`/`PM-NEV-09` so concentration ratios use deployed capital and deployment-floor evidence is explicit without moving the count; S208 declares and proves `PM-OBS-04`; S197 declared and proved `PM-OBS-03`; S184 made PM-NEV-07/08/09 green and closed the v1.3 widened PM-NEV-06 and PM-TYP-03 rows |
 | deliberator | ✅ v1.21 (LOCKED) | 38 / 69 | S305 (DL-342) adds and proves DLIB-OUT-11, the packet states the meaning of every source-owned key it shows, each pinned to its code (work-queue 97 (c)). S303 (DL-340) adds and proves DLIB-OUT-10, the packet states the book, the batch, the ticker's past fills, the order's ATR and position identity, the VIX status and the earnings horizon (work-queue 98). S291 (DL-326) adds and proves DLIB-OUT-09, the judge rules on what distinguishes the order, and corrects DRIFT-118. S277 (DL-289 amendment 4) adds and proves DLIB-FAIL-05, refusal-only sticky switching with one model-attributed row per attempt; re-proves DLIB-FAIL-01, DLIB-OUT-02 (always-written llm_switches) and DLIB-DEP-05 (handed-over fallback construction). S276 (DL-289 amendment 1) adds and proves DLIB-DEP-05 and DLIB-NEV-11; amended DLIB-OUT-02 re-proven for the models that answered; effort defaults to empty. 🟨 partial — **35 of 66 clauses proven** after S257 (DL-274) reconciles `PARAM` only (the output cap 16,384, the peer wait up to 300 seconds; no clause moves) and S256 (DL-272) adds and proves `DLIB-IDM-04` (settle-on-take and visible reply faults), `DLIB-OBS-08` (every completion is its own row), and proves spend attribution `DLIB-OBS-02`; S255 (DL-269) adds and proves `DLIB-OUT-08`: recorded arithmetic reproduces before rendering, with first-failure withholding and old-packet parity; DRIFT-102/103 corrected; before that S254 / ADR-0032: `DLIB-NEV-10` proves prompt libraries use only the agent's own client; before that S252 (DL-261): `DLIB-TRG-01` now proven for the key-and-edge candidate bound and order-property filter, 27 / 59; before that S246 (DL-252) adds and proves `DLIB-OUT-06` (each defender and challenger turn records its guided reasoning, readings then gaps before the argument, exactly as written or why it could not be read, and an unreadable one never fails the turn or the order) and `DLIB-OUT-07` (each debated order's record carries its decision and evidence packet), and amends `DLIB-TYP-01` (`DebateTurnRecord.reasoning`, `.reasoning_error`); before that S245 (DL-251) adds and proves `DLIB-NEV-09`: every fact the challenger and judge prompts state about our code is pinned by a test that reads that code, the false calendar-day staleness fact and the stale name-correlation example are gone (DRIFT-092), and the champions rebuild byte for byte from pack-side sources; before that S222 moves its vendor adapters to `kernel/` and proves `DLIB-SEC-02` with a key-containment sentinel; S214 narrows `vetoed_tickers` to `overturn` verdicts only, routes unreadable judge answers through loud fail-open, and proves `DLIB-OUT-04`; S206 adds and proves `DLIB-NEV-08`: rendered debate-context verdicts name their enforcing check and agent, while descriptive stop-target regime evidence has no verdict; S205 rewrites and proves `DLIB-TYP-01`; S200 adds `DLIB-OBS-07` and promotes `DLIB-IDM-02`; S199 adds `DLIB-OBS-05`/`DLIB-OBS-06`; S172 proves concurrent-order record order and pending-reply handling; S194 adds `DLIB-OBS-04`; S189 added stop-reason audit evidence; S167 proves queryable fail-open causes |
-| execution | ✅ v1.16 (LOCKED) | 44 / 70 | 🟨 partial — **44 of 70 clauses proven**: `EXEC-NEV-07` demoted 2026-12-25 (DRIFT-120, DL-350: its guard matches no real run); 45 after S283 (DL-306) adds and proves `EXEC-OBS-08` (no broker read is cut at a page limit; run-start reconciliation reads every order the graph waits on, by id where no listing shows it) and `EXEC-PERF-03` (a run-start broker read is bounded by the book: open orders, the recent window, the waiting Fills), with PARAM row `broker_recent_order_days`; before that S280 (DL-303) amends and proves `EXEC-OUT-07` (a partly filled ended order is a fill of its part, its rest told once) and adds and proves `EXEC-TYP-04` (`Fill.broker_filled_quantity`, read by every reader of an executed size), `EXEC-OBS-06` matching on the filled quantity; before that S279 (DL-302) adds and proves `EXEC-PERF-02`: the drop sweep reads each label once, sees written drops and contains one failed-read fault, and the stop plan shares one lazy Fill read, no decision changes; before that S258 (DL-276) reconciles `PARAM` only (the bounds of four rows follow the code; no clause moves) and S252 (DL-261): `EXEC-TRG-07` bounds sync requests; new proven `EXEC-TRG-08` names graph-pull submit and its candidate/grace rule; DRIFT-100 corrected, 40 / 66; before that S251 (DL-260) adds and proves `EXEC-IDN-04`: execution writes divergence-family `Flag`/`FlagResolution` nodes and no others, both labels now in `owns_graph` as the one declared shared pair (DRIFT-094); `EXEC-OUT-01`/`-02`/`-04`/`-05` name the contract's fields (DRIFT-061); `EXEC-TYP-03`'s version sentence (DRIFT-060); before that S248 adds/proves `EXEC-OBS-07`: a broker-position divergence is flagged per episode (`warn` at first sight under a subject naming the first-sight snapshot, `critical` only if still present at the next run-start reconciliation, a new episode at `warn` whatever the ticker's history, one unresolved Flag per live divergence); S230 adds/proves `EXEC-OBS-06`: the broker stop's width comes through the shared stop-width resolver (PM lineage first, fallback only without it) and a live stop resting off its decided price is replaced in place, never cancelled and re-placed; S227 adds/proves `EXEC-NEV-07`: degraded `RunRequest`s hold buys without deliberation wait while exits and protective stops continue; S209 amends `EXEC-OBS-05` so the stale-order sweep compares stop identity, not liveness views, without moving the count; S205 rewrites `EXEC-TYP-03` into required fields and records DRIFT-060/DRIFT-061; S190 added/proved `EXEC-OBS-05`, the missing `EXEC-OBS-03` liveness limb, and `EXEC-STA-05`; S204 gives every clause a row and promotes missing rows to a hard gate |
+| execution | ✅ v1.17 (LOCKED) | 45 / 70 | 🟨 partial — **45 of 70 clauses proven**: S309 (DL-350) amends `EXEC-NEV-07` and proves it on the ids production writes (a run placed with its buys held sends none, debate or no debate; DRIFT-120 corrected); before that S283 (DL-306) adds and proves `EXEC-OBS-08` (no broker read is cut at a page limit; run-start reconciliation reads every order the graph waits on, by id where no listing shows it) and `EXEC-PERF-03` (a run-start broker read is bounded by the book: open orders, the recent window, the waiting Fills), with PARAM row `broker_recent_order_days`; before that S280 (DL-303) amends and proves `EXEC-OUT-07` (a partly filled ended order is a fill of its part, its rest told once) and adds and proves `EXEC-TYP-04` (`Fill.broker_filled_quantity`, read by every reader of an executed size), `EXEC-OBS-06` matching on the filled quantity; before that S279 (DL-302) adds and proves `EXEC-PERF-02`: the drop sweep reads each label once, sees written drops and contains one failed-read fault, and the stop plan shares one lazy Fill read, no decision changes; before that S258 (DL-276) reconciles `PARAM` only (the bounds of four rows follow the code; no clause moves) and S252 (DL-261): `EXEC-TRG-07` bounds sync requests; new proven `EXEC-TRG-08` names graph-pull submit and its candidate/grace rule; DRIFT-100 corrected, 40 / 66; before that S251 (DL-260) adds and proves `EXEC-IDN-04`: execution writes divergence-family `Flag`/`FlagResolution` nodes and no others, both labels now in `owns_graph` as the one declared shared pair (DRIFT-094); `EXEC-OUT-01`/`-02`/`-04`/`-05` name the contract's fields (DRIFT-061); `EXEC-TYP-03`'s version sentence (DRIFT-060); before that S248 adds/proves `EXEC-OBS-07`: a broker-position divergence is flagged per episode (`warn` at first sight under a subject naming the first-sight snapshot, `critical` only if still present at the next run-start reconciliation, a new episode at `warn` whatever the ticker's history, one unresolved Flag per live divergence); S230 adds/proves `EXEC-OBS-06`: the broker stop's width comes through the shared stop-width resolver (PM lineage first, fallback only without it) and a live stop resting off its decided price is replaced in place, never cancelled and re-placed; S227 adds/proves `EXEC-NEV-07`: degraded `RunRequest`s hold buys without deliberation wait while exits and protective stops continue; S209 amends `EXEC-OBS-05` so the stale-order sweep compares stop identity, not liveness views, without moving the count; S205 rewrites `EXEC-TYP-03` into required fields and records DRIFT-060/DRIFT-061; S190 added/proved `EXEC-OBS-05`, the missing `EXEC-OBS-03` liveness limb, and `EXEC-STA-05`; S204 gives every clause a row and promotes missing rows to a hard gate |
 | monitor | ✅ v1.4 (LOCKED) | 22 / 47 | 🟨 partial — **22 of 47 clauses proven** after S279 (DL-302) adds and proves `MON-PERF-03`: the end-of-run evaluation shares one lazy Fill read across the book and retains each decided width, no decision changes; before that S252 (DL-261): `MON-TRG-02` bounds both work kinds, sync from requests and their linked snapshot; DRIFT-097 corrected, 21 / 46 unchanged; S251 (DL-260) names the graph-pull triggers in `MON-TRG-02` with the key-and-edge bound for `ExecutionRun` work only (DRIFT-086; the sync poll is DRIFT-097), count unchanged; after S205 rewrites and proves `MON-TYP-01`; S204 gives every clause a row and promotes missing rows to a hard gate |
 | reporter | ✅ v1.5 (LOCKED) | 26 / 43 | 🟨 partial — **26 of 43 clauses proven** after S253 (DL-262, DL-263) rewrites `RPT-OUT-02` (the book counts are the broker's filled `Fill`s in the run's window, the outcomes cumulative since the inception; DRIFT-099), amends `RPT-IN-01` and `RPT-NEV-03` (an undefined metric is absent; DRIFT-101), and adds and proves `RPT-IDM-04` (no fill refreshed after the run is read; a re-report reproduces the book); S251 (DL-260) says `RPT-OUT-07`'s benchmark is the run's own `MarketData` by lineage, a missing one `missing benchmark` (DRIFT-087), and names the graph-pull trigger in `RPT-TRG-02` (DRIFT-086), count unchanged; v1.3 (work-queue 88, DL-224) was never reflected here and is now; after S226 adds benchmark-relative performance metrics, as-of bounded graph reads, contained performance failure, and backward-compatible `performance_metrics`; S205 rewrites `RPT-TYP-01` into required fields; S204 gives every clause a row and promotes missing rows to a hard gate |
 | researcher | ✅ v1.2 (LOCKED) | 20 / 43 | 🟨 partial — **20 of 43 clauses proven** after S205 rewrites and proves `RES-TYP-01`; 23 have a gray row |
 | curator | ✅ v1.1 (LOCKED) | 23 / 47 | 🟨 partial — **23 of 47 clauses proven** after S205 rewrites and proves `CUR-TYP-01`; 24 have a gray row |
-| operator | ✅ v1.10 (LOCKED) | 20 / 51 | 🟨 partial — **20 of 51 clauses proven** after S269 (DL-292) rewords and re-proves `OPR-FAIL-02`: only text, a number or a boolean is a value; `null`, lists and objects are omitted from required and optional parameters, so missing required values are refused with the existing sentence and audit, while scalar text and blank-text behavior are unchanged; DRIFT-112 corrected; no clause added; before that S268 (DL-290) rewords and re-proves `OPR-FAIL-02`: an intent of no known family, or lacking a parameter its family requires under any accepted name, is refused before its audit, which reads `refused`, and no `Intent` is written; the prompt states each family's parameter names; DRIFT-109 corrected; no clause added; before that S265 (DL-286) rewords and re-proves `OPR-FAIL-01`: failed requests are audited on both capabilities, one operator fault and one plain reason, no grammar or error text in graph; malformed JSON is a fault-free refusal; DRIFT-107/108 corrected; no clause added; before that S264 (DL-285) re-proves `OPR-STA-03` for vendor stop reasons and billed counts on both reply paths and adds/proves `OPR-FAIL-04` for audited, fault-free cut-offs with one sentence and explicit grammar preserved; DRIFT-106 corrected; before that S263 (DL-284) amends and re-proves `OPR-DEP-01` for provider effort resolution and pre-call model-family refusal; PARAM effort and CAP reconciled; before that S262 (DL-282) amends and re-proves `OPR-DEP-01` for the selected vendor, model resolution and no fallback; PARAM reconciled; before that S256 (DL-272) rewrites and proves `OPR-IDM-02`: duplicate commands share audit/intent while every model call has its own row; DRIFT-104 corrected; S222 proves `OPR-SEC-01` key containment and `OPR-DEP-01` Anthropic-only dependency; S205 rewrites and proves `OPR-TYP-01`; 31 have a gray row |
+| operator | ✅ v1.11 (LOCKED) | 20 / 51 | 🟨 partial — **20 of 51 clauses proven**; S309 (DL-350) rewords `OPR-DEP-01`: the vendor is the one the activation configuration names, and the running agent never moves to another; before that S269 (DL-292) rewords and re-proves `OPR-FAIL-02`: only text, a number or a boolean is a value; `null`, lists and objects are omitted from required and optional parameters, so missing required values are refused with the existing sentence and audit, while scalar text and blank-text behavior are unchanged; DRIFT-112 corrected; no clause added; before that S268 (DL-290) rewords and re-proves `OPR-FAIL-02`: an intent of no known family, or lacking a parameter its family requires under any accepted name, is refused before its audit, which reads `refused`, and no `Intent` is written; the prompt states each family's parameter names; DRIFT-109 corrected; no clause added; before that S265 (DL-286) rewords and re-proves `OPR-FAIL-01`: failed requests are audited on both capabilities, one operator fault and one plain reason, no grammar or error text in graph; malformed JSON is a fault-free refusal; DRIFT-107/108 corrected; no clause added; before that S264 (DL-285) re-proves `OPR-STA-03` for vendor stop reasons and billed counts on both reply paths and adds/proves `OPR-FAIL-04` for audited, fault-free cut-offs with one sentence and explicit grammar preserved; DRIFT-106 corrected; before that S263 (DL-284) amends and re-proves `OPR-DEP-01` for provider effort resolution and pre-call model-family refusal; PARAM effort and CAP reconciled; before that S262 (DL-282) amends and re-proves `OPR-DEP-01` for the selected vendor, model resolution and no fallback; PARAM reconciled; before that S256 (DL-272) rewrites and proves `OPR-IDM-02`: duplicate commands share audit/intent while every model call has its own row; DRIFT-104 corrected; S222 proves `OPR-SEC-01` key containment and `OPR-DEP-01` Anthropic-only dependency; S205 rewrites and proves `OPR-TYP-01`; 31 have a gray row |
 | supervisor | ✅ v1.3 (LOCKED) | 23 / 48 | 🟨 partial — **23 of 48 clauses proven** after S251 (DL-260) declares the divergence-family exception in `SUP-IDN-02` (DRIFT-094) and proves `SUP-OBS-02` on its real sources (live `Fault` incidents, unresolved critical Flags; DRIFT-076); v1.2 (DL-225) was never reflected here and is now; after S205 rewrites and proves `SUP-TYP-01`; S179 proves append-only `FaultResolution` retirement (`SUP-OBS-03`); 26 have a gray row |
 | master | ✅ v1.12 (LOCKED) | 33 / 58 | S277 (DL-289 amendment 4) re-proves every-candidate probing, later proven fallback/key handover, refusal and unanswered pass-over, and recorded llm_fallbacks; no clause added. S276 (DL-289 amendment 1) adds and proves MST-OUT-05, MST-NEV-08 and MST-FAIL-08; amended MST-OUT-04, MST-NEV-07 and MST-OBS-04 re-proven for ordered candidate choice, key containment and recorded passed-over outcomes. 🟨 partial — **33 of 58 clauses proven** after S272 (DL-297) adds and proves MST-TRG-03, MST-ORD-04 and MST-OBS-05 and proves amended MST-OUT-03; DRIFT-113 corrected, recovery at boot not built; before that S262 (DL-282) amends and re-proves `MST-OUT-04` for selected-vendor readiness and adds and proves `MST-NEV-07` for validated probe/key selection; DRIFT-105 corrected; before that S251 (DL-260) adds and proves `MST-FAIL-07`: master refuses to start in a remediation mode it cannot honour; attempting remediation is stated outside the constitution until DL-36 Pieces C/D (DRIFT-059); after S244 amends and proves `MST-TRG-01` (`POST /ehlo`, the agent's bounded resend with one boot id) and `MST-ORD-02` (master may be asleep or busy), re-proves `MST-STA-02`/`MST-IDM-01` on their amended text, and adds and proves `MST-IDM-03` (a repeated boot id replays), `MST-ORD-03` (concurrent EHLO service) and `MST-FAIL-06` (a spent budget exits loud); S232 adds and proves `MST-DEP-05` (substrate-only imports) and corrects `MST-NEV-01`/`MST-SEC-03`/`MST-DEP-03` to name the pack data actually consulted; S217 adds and proves `MST-OUT-04` whole-fleet readiness and `MST-FAIL-05` classification; S205 rewrites and proves `MST-TYP-01`; S188 adds and proves credential-test handover guards; S204 gives every clause a row and promotes missing rows to a hard gate · RSA signing + Key Vault + integration clauses deferred (S73/S74) |
-| dispatcher | ✅ v1.16 (LOCKED) | 70 / 73 | S307 (DL-347) adds and proves DSP-IDM-06 (a crash loop whose cause the master has escalated is told once a run, under that cause; every other alarm at once as before), and amends DSP-IDN-05, DSP-OUT-07, DSP-OUT-08, DSP-IDM-04, DSP-DEP-01, DSP-OBS-03 and CAP (`Escalation` read). S304 (DL-341) amends DSP-SEC-05: every ARM call is labelled `application/json` (unlabelled, ARM refused all 16 stops 415 on 2026-12-07). S302 (DL-338) adds and proves DSP-IDN-07, DSP-TRG-08, DSP-NEV-06, DSP-FAIL-07, DSP-SEC-05, DSP-DEP-03 and DSP-OBS-07 (the fleet's apps are stopped once the night's run has its Snapshot and started again after the window, as the job's identity holding read, start and stop on the resource group only; a failure is one Fault and never changes the fire), and amends the purpose line, DSP-IDN-03, DSP-SEC-03, DSP-DEP-01, DSP-OBS-05 and CAP. S301 (DL-337) adds and proves DSP-TRG-07 (status fires are the job `status-cron`, every five minutes all day, at most 240 s), DSP-SEC-04 (the job holds the graph and the bot only) and DSP-DEP-02 (every deploy path keeps it). S300 (DL-336) adds and proves the status reader's eight clauses, DSP-IDN-06, DSP-IN-06, DSP-TRG-06, DSP-OUT-11, DSP-NEV-05, DSP-IDM-05, DSP-FAIL-06 and DSP-OBS-06 (the operator's `/status` answered once, to the operator's chat only, with the newest scheduled run's brief as it reads now), and amends the purpose line, DSP-IDN-03, DSP-SEC-02, DSP-DEP-01 and CAP. S298 (DL-334) adds and proves DSP-OBS-05 (every fire leaves one `DispatchFire` record of what it did, after its dispatch and before the sensor) and DSP-FAIL-05 (a record that cannot be written is one Fault and one line, never a change to the fire), and amends the purpose line, DSP-IDN-03's scope and CAP. S297 (DL-333) amends and re-proves DSP-FAIL-01 (a refused send's fault names Telegram's own reason as one word, and no later step replaces the first failure's word) and DSP-OUT-05 (the held-run notice promises no answer cadence); no clause added; count unchanged. S296 (DL-332) adds and proves DSP-TRG-05 (a held fire stays on the operator's bot until 30 s before the next tick and acts on a press at once) and DSP-PERF-02 (a press acknowledged within seconds), and amends DSP-STA-02, DSP-OBS-04 and CAP (`wait_answer`). S287 (DL-311) adds and proves DSP-OUT-10 (the brief's book lines: the held names past their declared target and the forecast's odds, from the active Positions and the session's held claims read by key), amends DSP-DEP-01 and CAP for the Position and BarrierForecast reads, and moves DSP-OUT-09 back under Outputs. S285 (DL-309) adds and proves DSP-NEV-04 (a placed run is never held again) and DSP-OBS-04 (each fire's line says what it did), amends DSP-TRG-01 and DSP-PERF-01 (the last placing fire is the 23:10 tick) and DSP-IDM-02, and proves DSP-TYP-01 with the fourth action, `already-placed`. S278 (DL-301 amendment 7) amends and re-proves DSP-IN-05 for named platform failures, unknown warnings except the five measured deploy/wake by-products, and the platform's own safe why; A31-A37 also re-prove DSP-IDM-04 and DSP-OUT-07. No clause added; count unchanged. S277 (DL-289 amendment 4) re-proves DSP-OUT-09 with activation parts before the runs switch lines; no clause added. S276 (DL-289 amendment 1) adds and proves DSP-OUT-09 for the brief LLM line; DSP-DEP-01 and CAP include recent AgentInstance reads, dependency envelope still gray. S275 (DL-301 amendments 1 and 2) adds and proves the ten sensor clauses; A1–A30 pass and all 35 specified breaks turn a builder test red, then restore. 🟨 partial — **51 of 54 clauses proven**; S251 names the daily brief in the purpose line and `DSP-IDN-03`'s scope (DRIFT-077), count unchanged; after S234 adds and proves the daily brief (`DSP-IDN-04`, `DSP-TRG-03`, `DSP-OUT-06`, `DSP-IDM-03`, `DSP-SEC-02`, `DSP-FAIL-03`) and proves `DSP-SEC-01` across every port operation; `DSP-DEP-01` amended and still gray (partial: `CAP` conformance). S229 covered scheduled run placement, readiness holds, degraded placement, human answers and notices; names `orchestration.dispatcher.Dispatcher` out of scope by DL-221; closes DRIFT-068 and DRIFT-069. |
+| dispatcher | ✅ v1.17 (LOCKED) | 70 / 73 | S309 (DL-350) amends DSP-OUT-04 and DSP-OUT-05: a degraded `RunRequest` records whether its buys are held, and the notice says so. S307 (DL-347) adds and proves DSP-IDM-06 (a crash loop whose cause the master has escalated is told once a run, under that cause; every other alarm at once as before), and amends DSP-IDN-05, DSP-OUT-07, DSP-OUT-08, DSP-IDM-04, DSP-DEP-01, DSP-OBS-03 and CAP (`Escalation` read). S304 (DL-341) amends DSP-SEC-05: every ARM call is labelled `application/json` (unlabelled, ARM refused all 16 stops 415 on 2026-12-07). S302 (DL-338) adds and proves DSP-IDN-07, DSP-TRG-08, DSP-NEV-06, DSP-FAIL-07, DSP-SEC-05, DSP-DEP-03 and DSP-OBS-07 (the fleet's apps are stopped once the night's run has its Snapshot and started again after the window, as the job's identity holding read, start and stop on the resource group only; a failure is one Fault and never changes the fire), and amends the purpose line, DSP-IDN-03, DSP-SEC-03, DSP-DEP-01, DSP-OBS-05 and CAP. S301 (DL-337) adds and proves DSP-TRG-07 (status fires are the job `status-cron`, every five minutes all day, at most 240 s), DSP-SEC-04 (the job holds the graph and the bot only) and DSP-DEP-02 (every deploy path keeps it). S300 (DL-336) adds and proves the status reader's eight clauses, DSP-IDN-06, DSP-IN-06, DSP-TRG-06, DSP-OUT-11, DSP-NEV-05, DSP-IDM-05, DSP-FAIL-06 and DSP-OBS-06 (the operator's `/status` answered once, to the operator's chat only, with the newest scheduled run's brief as it reads now), and amends the purpose line, DSP-IDN-03, DSP-SEC-02, DSP-DEP-01 and CAP. S298 (DL-334) adds and proves DSP-OBS-05 (every fire leaves one `DispatchFire` record of what it did, after its dispatch and before the sensor) and DSP-FAIL-05 (a record that cannot be written is one Fault and one line, never a change to the fire), and amends the purpose line, DSP-IDN-03's scope and CAP. S297 (DL-333) amends and re-proves DSP-FAIL-01 (a refused send's fault names Telegram's own reason as one word, and no later step replaces the first failure's word) and DSP-OUT-05 (the held-run notice promises no answer cadence); no clause added; count unchanged. S296 (DL-332) adds and proves DSP-TRG-05 (a held fire stays on the operator's bot until 30 s before the next tick and acts on a press at once) and DSP-PERF-02 (a press acknowledged within seconds), and amends DSP-STA-02, DSP-OBS-04 and CAP (`wait_answer`). S287 (DL-311) adds and proves DSP-OUT-10 (the brief's book lines: the held names past their declared target and the forecast's odds, from the active Positions and the session's held claims read by key), amends DSP-DEP-01 and CAP for the Position and BarrierForecast reads, and moves DSP-OUT-09 back under Outputs. S285 (DL-309) adds and proves DSP-NEV-04 (a placed run is never held again) and DSP-OBS-04 (each fire's line says what it did), amends DSP-TRG-01 and DSP-PERF-01 (the last placing fire is the 23:10 tick) and DSP-IDM-02, and proves DSP-TYP-01 with the fourth action, `already-placed`. S278 (DL-301 amendment 7) amends and re-proves DSP-IN-05 for named platform failures, unknown warnings except the five measured deploy/wake by-products, and the platform's own safe why; A31-A37 also re-prove DSP-IDM-04 and DSP-OUT-07. No clause added; count unchanged. S277 (DL-289 amendment 4) re-proves DSP-OUT-09 with activation parts before the runs switch lines; no clause added. S276 (DL-289 amendment 1) adds and proves DSP-OUT-09 for the brief LLM line; DSP-DEP-01 and CAP include recent AgentInstance reads, dependency envelope still gray. S275 (DL-301 amendments 1 and 2) adds and proves the ten sensor clauses; A1–A30 pass and all 35 specified breaks turn a builder test red, then restore. 🟨 partial — **51 of 54 clauses proven**; S251 names the daily brief in the purpose line and `DSP-IDN-03`'s scope (DRIFT-077), count unchanged; after S234 adds and proves the daily brief (`DSP-IDN-04`, `DSP-TRG-03`, `DSP-OUT-06`, `DSP-IDM-03`, `DSP-SEC-02`, `DSP-FAIL-03`) and proves `DSP-SEC-01` across every port operation; `DSP-DEP-01` amended and still gray (partial: `CAP` conformance). S229 covered scheduled run placement, readiness holds, degraded placement, human answers and notices; names `orchestration.dispatcher.Dispatcher` out of scope by DL-221; closes DRIFT-068 and DRIFT-069. |
 | surfaces | ✅ v1.10 (LOCKED) | 33 / 40 | 🟨 partial — **33 of 40 clauses proven**; S298 (DL-334) adds and proves `SRF-OUT-10` (the fleet panel's cron stage reads the run's dispatcher fires: how many, the one that placed it in the operator's time, how many failed); before that S287 (DL-311) adds and proves `SRF-OUT-09` (the selected run's book panel: the brief's book lines and a row per held name, the likeliest to reach its stop first leading) and aligns the test-plan's status line; before that S274 (DL-300) reconciles `PARAM` only: `master_window_start_utc` is 22:00, the master's live wake (DL-294 amendment 1); no clause changes; before that S270 (DL-295) reconciles `PARAM` only: `window_end_utc` is 23:30 and the new `window_days_utc` is 1-5, the operator's wake window (DL-294); no clause changes; before that S267 (DL-288) adds and proves `SRF-DEP-04`: complete-tag evidence from every attempt of a successful image-build run, latest first and earlier attempts newest first, with main-history and unreadable-evidence guards; DRIFT-111 corrected; before that S263 (DL-284) amends and re-proves `SRF-DEP-03` for model-family disconnection and its start-up reason; before that S262 (DL-282) adds and proves `SRF-DEP-03`: dashboard chat binds only through its selected provider and disconnects for absent keys, unknown providers and either vendor configuration error; DRIFT-105 corrected; before that S251 narrows `SRF-OUT-03` to model-composed answers and names the quick asks as graph reads that write no audit fact (DRIFT-078), count unchanged; after S236 adds and proves `SRF-OUT-08` (the unattended vital and the `scorecard` answer: G1, G3 and two clocks from the acceptance gate's verdict and the records human actions leave) and lists `scorecard` in `SRF-TRG-02`; DRIFT-078 is filed for `SRF-OUT-03`'s silence on the quick asks. S228 added and proved `SRF-OUT-07` (28 of 35); S229 authored the book (27 of 34). Covers dashboard, CLI, MCP, chat and operator-intent write boundaries; selected-run scoping cites DRIFT-022 as already corrected. |

 *2026-09-23 — [DL-203](../design-log.md) (work-queue item 33) amended nine of these laws in
diff --git a/orchestration/laws/dispatcher/laws.md b/orchestration/laws/dispatcher/laws.md
index eba0c5693f73fdff8853824b5d348ed57d28eefd..602a1018b84c1ec80db25575e5b4a4cf81ede102 100644
--- a/orchestration/laws/dispatcher/laws.md
+++ b/orchestration/laws/dispatcher/laws.md
@@ -1,6 +1,6 @@
 # `Dispatcher` — Laws

-**Prefix:** `DSP` · **status:** LOCKED v1.16 · **Owner:** Yury Gurevich
+**Prefix:** `DSP` · **status:** LOCKED v1.17 · **Owner:** Yury Gurevich

 > Decide whether the scheduled daily graph-pull run is placed, skipped, held, or placed in degraded posture,
 > brief the operator once on each run it placed, tell the operator when a container of the
@@ -139,12 +139,15 @@ green only when a functional test cites its ID (conventions §3). Tests + status
 - **DSP-OUT-02** — A skipped run returns a stated reason and writes no `RunRequest` or `RunHold`.
 - **DSP-OUT-03** — A readiness hold writes one active `RunHold` with run id, as-of date,
   readiness state, preflight key, and failures; repeated failing fires reuse the active hold.
-- **DSP-OUT-04** — A degraded placement writes `run_posture="degraded"` and `degraded_by` on the
-  `RunRequest`, releases any active hold, and leaves normal placements byte-compatible.
+- **DSP-OUT-04** — A degraded placement writes `run_posture="degraded"`, `degraded_by` and `buys_held`
+  on the `RunRequest`, releases any active hold, and leaves normal placements byte-compatible.
+  `buys_held` is `false` only when the pack's posture table declares `holds_buys` `false` for every
+  failed agent; an agent the table does not list, or whose row does not say, holds the buys.
 - **DSP-OUT-05** — A newly held run sends one operator notice with exactly the two legal answer
   buttons. Its text names the failed checks, the act-by time, and that an answer after it is
   recorded but starts no run; it promises no answer cadence (DL-333). A degraded placement sends
-  one informational notice and no answer buttons.
+  one informational notice and no answer buttons, and it says what the `RunRequest` records: that
+  the run places no new buys, or that buys, exits and stops run as usual.
 - **DSP-OUT-06** — A brief is plain text, with the fire's time in the operator's zone (UTC only
   without zone data). It carries the pack's acceptance verdict (`accept_run`) and a `degraded` mark
   for a degraded run; the equity the run's `Snapshot` stored and its change since the previous
@@ -579,3 +582,7 @@ green only when a functional test cites its ID (conventions §3). Tests + status
   295 s after the app's latest `Escalation`. New `DSP-IDM-06`; `DSP-IDN-05`, `DSP-OUT-07`,
   `DSP-OUT-08`, `DSP-IDM-04`, `DSP-DEP-01`, `DSP-OBS-03` and `CAP` (`Escalation` read) amended.
   69 / 72 → 70 / 73.
+- v1.17 — S309 (DL-350, work-queue 152): a degraded night does what its notice says. Measured
+  2026-12-25: 11 runs were ever placed degraded, each for the `operator` app alone; each notice said
+  *No new buys tonight* and 9 buys went out on 5 of them. The operator chose that only a night whose
+  debate cannot run holds its buys. `DSP-OUT-04` and `DSP-OUT-05` amended; no clause added, 70 / 73.
diff --git a/orchestration/laws/dispatcher/test-plan.md b/orchestration/laws/dispatcher/test-plan.md
index 7517610c542eae8c897f06e217b6eedf12bf1ec7..2fcb956e064c7a7429a211c80003f2fee49ce035 100644
--- a/orchestration/laws/dispatcher/test-plan.md
+++ b/orchestration/laws/dispatcher/test-plan.md
@@ -18,8 +18,8 @@
 | DSP-OUT-01 | Normal placement writes one day-keyed `RunRequest` with tickers and no degraded-posture properties. | `orchestration/tests/test_scheduled_dispatch.py::test_trading_day_places_day_keyed_run_request`; `orchestration/tests/test_scheduled_dispatch_degraded_readiness.py::test_passing_check_places_normal_run_without_posture_property` | 🟩 |
 | DSP-OUT-02 | Skips return a stated reason and write no `RunRequest` or `RunHold`. | `orchestration/tests/test_scheduled_dispatch.py::test_weekend_and_holiday_skip_with_stated_reason`; `orchestration/tests/test_scheduled_dispatch_notices.py::test_c7_skip_today_writes_no_run_and_formats_operator_skip` | 🟩 |
 | DSP-OUT-03 | Readiness hold writes one active `RunHold` with run id, as-of date, readiness state, preflight key, and failures; repeated failing fires reuse it. | `orchestration/tests/test_scheduled_dispatch_readiness.py::test_failing_fleet_holds_run_and_records_both_failures`; `orchestration/tests/test_scheduled_dispatch_readiness.py::test_failing_refire_merges_one_hold` | 🟩 |
-| DSP-OUT-04 | Degraded placement writes posture evidence, releases any active hold, and leaves normal placements byte-compatible. | `orchestration/tests/test_scheduled_dispatch_degraded_readiness.py::test_llm_only_failing_check_places_degraded_run_and_releases_hold`; `orchestration/tests/test_scheduled_dispatch_degraded_readiness.py::test_passing_check_places_normal_run_without_posture_property` | 🟩 |
-| DSP-OUT-05 | Held-run notice is sent once with exactly two legal answer buttons, names the act-by time and what a late answer does, and promises no cadence; degraded notice is once and informational. | `orchestration/tests/test_scheduled_dispatch_notices.py::test_c2_new_hold_sends_one_notice_and_marks_the_hold`; `orchestration/tests/test_scheduled_dispatch_notices.py::test_c3_notice_has_act_by_and_exactly_two_callback_buttons`; `orchestration/tests/test_scheduled_dispatch_notices.py::test_c4_second_fire_on_one_hold_sends_no_second_notice`; `orchestration/tests/test_scheduled_dispatch_degraded_notices.py::test_degraded_run_sends_one_informational_notice_and_no_hold`; `orchestration/tests/test_scheduled_dispatch_degraded_notices.py::test_degraded_notice_has_no_callback_buttons`; `orchestration/tests/test_telegram_refusal_faults.py::test_the_hold_notice_names_the_act_by_time_and_promises_no_cadence` | 🟩 |
+| DSP-OUT-04 | Degraded placement writes posture evidence and whether its buys are held, releases any active hold, and leaves normal placements byte-compatible; only a row that says so frees the buys. | `orchestration/tests/test_degraded_buys_declared.py::test_the_run_records_whether_its_buys_are_held`; `orchestration/tests/test_degraded_buys_declared.py::test_a_normal_run_records_nothing_about_its_buys`; `orchestration/tests/test_degraded_buys_declared.py::test_an_agent_the_pack_does_not_free_holds_the_buys`; `surfaces/tests/test_fleet_check_buys.py::test_the_alert_says_what_the_run_will_do`; `orchestration/tests/test_scheduled_dispatch_degraded_readiness.py::test_llm_only_failing_check_places_degraded_run_and_releases_hold`; `orchestration/tests/test_scheduled_dispatch_degraded_readiness.py::test_passing_check_places_normal_run_without_posture_property` | 🟩 |
+| DSP-OUT-05 | Held-run notice is sent once with exactly two legal answer buttons, names the act-by time and what a late answer does, and promises no cadence; degraded notice is once and informational, and says whether the run's buys are held. | `orchestration/tests/test_degraded_buys_declared.py::test_the_notice_says_what_the_run_will_do`; `orchestration/tests/test_scheduled_dispatch_notices.py::test_c2_new_hold_sends_one_notice_and_marks_the_hold`; `orchestration/tests/test_scheduled_dispatch_notices.py::test_c3_notice_has_act_by_and_exactly_two_callback_buttons`; `orchestration/tests/test_scheduled_dispatch_notices.py::test_c4_second_fire_on_one_hold_sends_no_second_notice`; `orchestration/tests/test_scheduled_dispatch_degraded_notices.py::test_degraded_run_sends_one_informational_notice_and_no_hold`; `orchestration/tests/test_scheduled_dispatch_degraded_notices.py::test_degraded_notice_has_no_callback_buttons`; `orchestration/tests/test_telegram_refusal_faults.py::test_the_hold_notice_names_the_act_by_time_and_promises_no_cadence` | 🟩 |
 | DSP-OUT-06 | A brief is plain text with the fire's time in the operator's zone (UTC only without zone data): `accept_run`'s verdict and a `degraded` mark; the `Snapshot`'s stored equity and its change since the previous scheduled run with a `Snapshot` (by `PMRun.created_at`), or that there is no figure; the `headline_summary` benchmark clause; the run's orders; fills known (`broker_status_refreshed_at`) since that run, a resting stop's fill as stopped out; the health-derived open incidents and critical flags. Every figure read as stored, never recomputed. A RED brief says the run did not finish, names the last stage finished, and carries its orders and needs-you. | `orchestration/tests/test_daily_brief_dispatch.py::test_a1_a_finished_run_gets_its_brief`; `orchestration/tests/test_daily_brief_facts.py::test_a8_only_fills_that_became_known_since_the_previous_brief`; `orchestration/tests/test_daily_brief_facts.py::test_orders_are_this_runs_fills_including_a_resumed_runs`; `orchestration/tests/test_daily_brief_facts.py::test_the_reference_is_the_previous_scheduled_run_by_pm_time`; `orchestration/tests/test_daily_brief_facts.py::test_no_reference_figure_reads_no_earlier_figure`; `orchestration/tests/test_daily_brief_facts_edges.py::test_a12_needs_you_is_what_health_counts_and_degraded_says_so`; `orchestration/tests/test_daily_brief_facts_edges.py::test_this_runs_missing_figure_prints_no_amount`; `orchestration/tests/test_daily_brief_facts_edges.py::test_the_scoreboard_is_the_reporters_clause_as_stored`; `orchestration/tests/test_daily_brief_facts_edges.py::test_a_red_brief_names_the_stage_and_what_the_run_ordered`; `orchestration/tests/test_daily_brief_text.py::test_the_measured_run_reads_exactly_as_specified`; `orchestration/tests/test_daily_brief_text.py::test_a9_money_is_integer_cents_with_separators_and_a_signed_change`; `orchestration/tests/test_daily_brief_text.py::test_a9_orders_and_fills_read_as_the_broker_holds_them`; `orchestration/tests/test_daily_brief_text.py::test_the_header_colour_is_the_verdicts`; `orchestration/tests/test_daily_brief_text.py::test_needs_you_counts_read_as_words`; `orchestration/tests/test_daily_brief_text.py::test_the_time_is_the_operators_and_utc_without_zone_data`; `tests/test_brief_preview.py::test_a13_the_preview_prints_the_brief_and_sends_and_writes_nothing` | 🟩 |
 | DSP-NEV-01 | The scheduled dispatcher never writes master-owned `FleetPreflight` evidence. | `orchestration/tests/test_scheduled_dispatch_readiness.py::test_readiness_reader_never_writes_master_owned_preflight` | 🟩 |
 | DSP-NEV-02 | The scheduled dispatcher never talks to the broker, never chooses beyond universe membership, and never decides buy/sell/size/veto. | _tbd_ | ⬜ |
diff --git a/orchestration/packs/trading_credential_tests.json b/orchestration/packs/trading_credential_tests.json
index 312d5db43dbebf26f3731625148cfd4815dc3073..d9f565189946c8be91d70c2eeff184ce0f68d636 100644
--- a/orchestration/packs/trading_credential_tests.json
+++ b/orchestration/packs/trading_credential_tests.json
@@ -79,8 +79,9 @@
         "max_completion_tokens": 256,
         "messages": [{ "role": "user", "content": "." }]
       },
+      "candidate_paths": { "model": ["model"], "effort": ["reasoning_effort"] },
       "expected_statuses": [200],
-      "credential_failure_statuses": [400, 401, 403, 429],
+      "credential_failure_statuses": [400, 401, 403, 404, 429],
       "required": true,
       "cost": "cheap"
     },
@@ -99,8 +100,9 @@
         "max_tokens": 1,
         "messages": [{ "role": "user", "content": "." }]
       },
+      "candidate_paths": { "model": ["model"], "effort": ["output_config", "effort"] },
       "expected_statuses": [200],
-      "credential_failure_statuses": [400, 401, 403, 429],
+      "credential_failure_statuses": [400, 401, 403, 404, 429],
       "required": true,
       "cost": "cheap"
     }
diff --git a/orchestration/packs/trading_deliberation_view.py b/orchestration/packs/trading_deliberation_view.py
index a2f9b71dcb12b7b93a3ad9fa4e48411f443d143f..1f7ef76e63bea20db2f93f4ae7ecc628726fcd87 100644
--- a/orchestration/packs/trading_deliberation_view.py
+++ b/orchestration/packs/trading_deliberation_view.py
@@ -11,7 +11,7 @@ from collections.abc import Mapping
 from typing import TYPE_CHECKING

 from contracts.portfolio_manager import OrderIntentSet
-from contracts.run_posture import RUN_POSTURE_DEGRADED, run_posture
+from contracts.run_posture import holds_buys
 from orchestration.observatory import Check, StageView
 from orchestration.packs.trading_deliberation_attribution import advisory_attribution

@@ -23,8 +23,8 @@ EXECUTED_EDGE = "EXECUTED_BY"


 def skipped_degraded(run_request: Node | None) -> StageView | None:
-    """Render degraded-run deliberation absence as an intentional skip."""
-    if run_request is None or run_posture(run_request.props) != RUN_POSTURE_DEGRADED:
+    """Render the missing debate of a run whose buys are held as an intentional skip."""
+    if run_request is None or not holds_buys(run_request.props):
         return None
     return StageView(
         "deliberation",
diff --git a/orchestration/packs/trading_fill_outcomes.py b/orchestration/packs/trading_fill_outcomes.py
index cc4e2dc2fbafd1d030415a1ae1dc0232a6f24cf9..a5d4c62dd71908f0653b67e7dbf9c4b2082633ef 100644
--- a/orchestration/packs/trading_fill_outcomes.py
+++ b/orchestration/packs/trading_fill_outcomes.py
@@ -18,6 +18,8 @@ from __future__ import annotations
 from dataclasses import dataclass
 from typing import TYPE_CHECKING

+from contracts.position_sync import RUN_REQUEST_LABEL, run_request_key
+from contracts.run_posture import holds_buys
 from orchestration.observatory import Check, StageView

 if TYPE_CHECKING:
@@ -79,7 +81,11 @@ def execution_view(graph: GraphStore, node: Node) -> StageView:
         "unfilled": outcomes.unfilled,
         "statuses": ", ".join(outcomes.statuses),
     }
-    checks = (Check("submitted", "required"),)
+    checks: tuple[Check, ...] = (Check("submitted", "required"),)
+    buys = _buys_on_a_held_run(graph, node)
+    if buys is not None:
+        observed["buys_while_held"] = buys
+        checks += (Check("buys_while_held", "ceiling", 0.0),)
     return StageView(
         "execution",
         "OrderIntentSet(pm)",
@@ -90,11 +96,26 @@ def execution_view(graph: GraphStore, node: Node) -> StageView:
     )


-def _run_fills(graph: GraphStore, execution_run: Node) -> tuple[Node, ...]:
-    """Return the Fill nodes for the PM run this ExecutionRun executed."""
-    pm_run = next(
+def _buys_on_a_held_run(graph: GraphStore, execution_run: Node) -> int | None:
+    """Count the buys a run sent though it was placed with its buys held, else None."""
+    pm_run = _pm_run(graph, execution_run)
+    run_id = None if pm_run is None else pm_run.props.get("request_run_id")
+    run = graph.get_node(RUN_REQUEST_LABEL, run_request_key(str(run_id)))
+    if run is None or not holds_buys(run.props):
+        return None
+    fills = _run_fills(graph, execution_run)
+    return sum(1 for fill in fills if fill.props.get("side") == "buy")
+
+
+def _pm_run(graph: GraphStore, execution_run: Node) -> Node | None:
+    return next(
         iter(graph.ancestors(execution_run, max_depth=1, edge_types={_PM_EDGE})), None
     )
+
+
+def _run_fills(graph: GraphStore, execution_run: Node) -> tuple[Node, ...]:
+    """Return the Fill nodes for the PM run this ExecutionRun executed."""
+    pm_run = _pm_run(graph, execution_run)
     if pm_run is None:
         return ()
     source = str(pm_run.props.get("linked_from_key", pm_run.key))
diff --git a/orchestration/packs/trading_llm.json b/orchestration/packs/trading_llm.json
index a8ca0714f993c15610792c5de76b19c925d10d72..52fa4b09290d2b4ff4ec800ce6094f323702d415 100644
--- a/orchestration/packs/trading_llm.json
+++ b/orchestration/packs/trading_llm.json
@@ -1,5 +1,5 @@
 {
-  "_comment": "The fleet's LLM declaration (DL-282, DL-289). candidates: the ordered ways an LLM role may run, each a vendor, a model and an effort, the preferred first. The master probes an agent type in roles with each candidate in order at every activation and hands it the first that works; the vendor of the first candidate is the declared provider, written by infra/deploy-agents.ps1 and scripts/switch_llm_config.py into each app key under apps (master first), and the master puts that vendor's candidates first. The master probes every candidate and hands over each later one that also works as a fallback, which the role moves to when a vendor refuses a request during the night. roles: the configuration keys each choosing agent type is handed its candidate and its fallbacks in.",
+  "_comment": "The fleet's LLM declaration (DL-282, DL-289). candidates: the ordered ways an LLM role may run, each a vendor, a model and an effort, the preferred first. The master probes an agent type in roles with each candidate in order at every activation and hands it the first that works; the vendor of the first candidate is the declared provider, written by infra/deploy-agents.ps1 and scripts/switch_llm_config.py into each app key under apps (master first), and the master puts that vendor's candidates first. The master probes every candidate and hands over each later one that also works as a fallback, which the role moves to when a vendor refuses a request during the night. roles: the configuration keys each choosing agent type is handed its candidate and its fallbacks in. The operator is handed its fallbacks too, and does not move to one during a run (OPR-DEP-01).",
   "candidates": [
     { "vendor": "openai", "model": "gpt-5.5", "effort": "high" },
     { "vendor": "anthropic", "model": "claude-opus-5", "effort": "max" }
@@ -29,6 +29,12 @@
       "model": "DELIBERATOR_CHALLENGER_MODEL",
       "effort": "DELIBERATOR_EFFORT",
       "fallbacks": "DELIBERATOR_LLM_FALLBACKS"
+    },
+    "operator": {
+      "vendor": "OPERATOR_LLM_PROVIDER",
+      "model": "OPERATOR_MODEL",
+      "effort": "OPERATOR_EFFORT",
+      "fallbacks": "OPERATOR_LLM_FALLBACKS"
     }
   }
 }
diff --git a/orchestration/packs/trading_run_postures.json b/orchestration/packs/trading_run_postures.json
index 7f1df5f86a03c225411a0b6807207b18379d6fa1..75d2d4206c5bda1a853cdce4b1a5c189a0fc34d4 100644
--- a/orchestration/packs/trading_run_postures.json
+++ b/orchestration/packs/trading_run_postures.json
@@ -4,19 +4,23 @@
       "degradable_agents": [
         {
           "agent_type": "deliberator-manager",
+          "holds_buys": true,
           "reason": "The deliberation veto gates buys only; exits and broker protection do not need this agent."
         },
         {
           "agent_type": "deliberator-opponent",
+          "holds_buys": true,
           "reason": "The deliberation veto gates buys only; exits and broker protection do not need this agent."
         },
         {
           "agent_type": "deliberator-proponent",
+          "holds_buys": true,
           "reason": "The deliberation veto gates buys only; exits and broker protection do not need this agent."
         },
         {
           "agent_type": "operator",
-          "reason": "Operator chat and explanations are not pipeline stages for sync, exits, stops, or monitoring."
+          "holds_buys": false,
+          "reason": "Operator chat and explanations are not pipeline stages: buys, exits, stops and monitoring do not need this agent."
         }
       ]
     }
diff --git a/orchestration/packs/trading_run_postures.py b/orchestration/packs/trading_run_postures.py
index 98f843f18001c70c9b4660f9035e266103ceaeaa..783fe101222faf97cf00fb7c747c03ec59f44aa1 100644
--- a/orchestration/packs/trading_run_postures.py
+++ b/orchestration/packs/trading_run_postures.py
@@ -9,20 +9,40 @@ from __future__ import annotations

 import json
 from importlib import resources
-from typing import cast
+from typing import TYPE_CHECKING, cast
+
+if TYPE_CHECKING:
+    from collections.abc import Iterable, Mapping


 def degradable_agent_types() -> frozenset[str]:
     """Return agent types the trading pack permits a degraded run to omit."""
+    return frozenset(_agent_rows())
+
+
+def failures_hold_buys(failures: Iterable[str]) -> bool:
+    """Return whether a failed agent is one whose loss holds the run's buys.
+
+    Only a row that says ``"holds_buys": false`` frees them: an agent with no row, or
+    whose row does not say, holds them.
+    """
+    rows = _agent_rows()
+    return any(
+        rows.get(agent, {}).get("holds_buys") is not False
+        for agent in (failure.split(":", 2)[1] for failure in failures)
+    )
+
+
+def _agent_rows() -> dict[str, Mapping[str, object]]:
     raw = resources.files(__package__).joinpath("trading_run_postures.json").read_text()
     data = json.loads(raw)
     postures = cast("dict[str, object]", data.get("postures", {}))
     degraded = cast("dict[str, object]", postures.get("degraded", {}))
     rows = degraded.get("degradable_agents", ())
     if not isinstance(rows, list):
-        return frozenset()
-    return frozenset(
-        str(row["agent_type"])
+        return {}
+    return {
+        str(row["agent_type"]): row
         for row in rows
         if isinstance(row, dict) and isinstance(row.get("agent_type"), str)
-    )
+    }
diff --git a/orchestration/resume.py b/orchestration/resume.py
index f9ed99811d8c40e1016dab43a5e402708fa043b7..93b8e67c8abffa4724f9b04bee7956cfb511e1cf 100644
--- a/orchestration/resume.py
+++ b/orchestration/resume.py
@@ -136,6 +136,7 @@ def _linked_props(
         provenance.update({"run_id": clone_key, "graph_node_id": f"PMRun:{clone_key}"})
         order_set["provenance"] = provenance
         props["order_intent_set"] = order_set
+        props["request_run_id"] = child_id
     elif artifact.chain_key == "ExecutionRun":
         props["source_pm_run_id"] = clones["PMRun"].key
     elif artifact.chain_key == "MonitorRun":
diff --git a/orchestration/scheduled_dispatch.py b/orchestration/scheduled_dispatch.py
index 3b2e28664f44e5751e28fe54406b5d616159ec01..ca40c74df9ac52b9c2bb9fe1765b39a10b81fc1d 100644
--- a/orchestration/scheduled_dispatch.py
+++ b/orchestration/scheduled_dispatch.py
@@ -17,9 +17,17 @@ from agents.provider.domain.market_calendar import (
 )
 from agents.scanner.universe import FileUniverse
 from contracts.provider import RUN_REQUEST_LABEL
-from contracts.run_posture import RUN_POSTURE_DEGRADED, RUN_POSTURE_NORMAL, RunPosture
+from contracts.run_posture import (
+    BUYS_HELD_KEY,
+    RUN_POSTURE_DEGRADED,
+    RUN_POSTURE_NORMAL,
+    RunPosture,
+)
 from orchestration.fleet_readiness import fleet_readiness
-from orchestration.packs.trading_run_postures import degradable_agent_types
+from orchestration.packs.trading_run_postures import (
+    degradable_agent_types,
+    failures_hold_buys,
+)
 from orchestration.scheduled_dispatch_gate import hold_unready_run
 from orchestration.settings import OrchestratorSettings
 from orchestration.start import place_run_request
@@ -166,7 +174,11 @@ def place_scheduled_run(
         graph.merge_node(
             RUN_REQUEST_LABEL,
             node.key,
-            {"run_posture": run_posture, "degraded_by": list(readiness.failures)},
+            {
+                "run_posture": run_posture,
+                "degraded_by": list(readiness.failures),
+                BUYS_HELD_KEY: failures_hold_buys(readiness.failures),
+            },
         )
     return ScheduledDispatchResult(
         "placed",
diff --git a/orchestration/scheduled_dispatch_human.py b/orchestration/scheduled_dispatch_human.py
index 04626c5a9f0b08572aa85c8794fb242b1c1de742..1eeab8cbf213c1ecb2142ca894677de268204f60 100644
--- a/orchestration/scheduled_dispatch_human.py
+++ b/orchestration/scheduled_dispatch_human.py
@@ -10,7 +10,7 @@ from __future__ import annotations
 from typing import TYPE_CHECKING

 from contracts.provider import RUN_REQUEST_LABEL
-from contracts.run_posture import RUN_POSTURE_DEGRADED
+from contracts.run_posture import RUN_POSTURE_DEGRADED, holds_buys
 from orchestration.daily_brief_guard import brief_safely
 from orchestration.fleet_readiness import is_active_run_hold
 from orchestration.hold_answers import effective_answer
@@ -155,7 +155,9 @@ def _notify_degraded_run(
         graph,
         telegram,
         lambda: telegram.send_degraded_notice(
-            run_id=result.run_id, failures=result.failures
+            run_id=result.run_id,
+            failures=result.failures,
+            buys_held=holds_buys(run.props),
         ),
         None,
     )
diff --git a/orchestration/telegram_client.py b/orchestration/telegram_client.py
index 5bb5ac0582d036aaf197b8742d8c866d49780e88..8774d129ace3e47ee530b46dc2cb6d6419d155af 100644
--- a/orchestration/telegram_client.py
+++ b/orchestration/telegram_client.py
@@ -19,6 +19,8 @@ from orchestration.telegram_updates import (
 )

 Sender = Callable[[str, dict[str, object], float], object]
+_BUYS_HELD = "No new buys tonight; sync, stops and the monitor run."
+_BUYS_FREE = "Buys, exits and stops run as usual."


 class TelegramClient:
@@ -60,14 +62,12 @@ class TelegramClient:
         return self._send({"text": text, "reply_markup": reply_markup})

     def send_degraded_notice(
-        self, *, run_id: str, failures: tuple[str, ...]
+        self, *, run_id: str, failures: tuple[str, ...], buys_held: bool
     ) -> int | None:
         """Send one degraded-run notice without answer buttons."""
         failures_text = "; ".join(failures) or "no failure detail recorded"
-        text = (
-            f"Run {run_id} is degraded. Checks: {failures_text}. "
-            "No new buys tonight; sync, stops and the monitor run."
-        )
+        outcome = _BUYS_HELD if buys_held else _BUYS_FREE
+        text = f"Run {run_id} is degraded. Checks: {failures_text}. {outcome}"
         return self._send({"text": text})

     def send_brief(self, *, text: str) -> int | None:
diff --git a/orchestration/telegram_port.py b/orchestration/telegram_port.py
index eabaf3c22ace13b313b1c539c910a573fd159bd4..f96237a581150cf9bb40b2bd47b56c5adb7d2c4c 100644
--- a/orchestration/telegram_port.py
+++ b/orchestration/telegram_port.py
@@ -23,9 +23,9 @@ class TelegramPort(Protocol):
         ...  # pragma: no cover - protocol declaration only.

     def send_degraded_notice(
-        self, *, run_id: str, failures: tuple[str, ...]
+        self, *, run_id: str, failures: tuple[str, ...], buys_held: bool
     ) -> int | None:
-        """Send a no-buttons notice for one degraded run."""
+        """Send a no-buttons notice for one degraded run: whether its buys are held."""
         ...  # pragma: no cover - protocol declaration only.

     def send_brief(self, *, text: str) -> int | None:
diff --git a/orchestration/tests/scheduled_dispatch_human_helpers.py b/orchestration/tests/scheduled_dispatch_human_helpers.py
index 486b022ed322b1146ef9f7b813354387c91966ce..951f8ac3e83ebf75fdaf0243e337955c70605bd7 100644
--- a/orchestration/tests/scheduled_dispatch_human_helpers.py
+++ b/orchestration/tests/scheduled_dispatch_human_helpers.py
@@ -53,10 +53,12 @@ class FakeTelegram:
         return len(self.sent)

     def send_degraded_notice(
-        self, *, run_id: str, failures: tuple[str, ...]
+        self, *, run_id: str, failures: tuple[str, ...], buys_held: bool
     ) -> int | None:
         self._raise_if_needed()
-        self.degraded_sent.append({"run_id": run_id, "failures": failures})
+        self.degraded_sent.append(
+            {"run_id": run_id, "failures": failures, "buys_held": buys_held}
+        )
         if self.degraded_returns_none:
             return None
         return len(self.degraded_sent)
diff --git a/orchestration/tests/test_scheduled_dispatch_degraded_notices.py b/orchestration/tests/test_scheduled_dispatch_degraded_notices.py
index 4635381164d71609ca6827f3a02d9df0743b52bf..76cde001dff3b8ef71928f5a873005add1027342 100644
--- a/orchestration/tests/test_scheduled_dispatch_degraded_notices.py
+++ b/orchestration/tests/test_scheduled_dispatch_degraded_notices.py
@@ -40,6 +40,7 @@ def test_degraded_run_sends_one_informational_notice_and_no_hold() -> None:
     assert telegram.degraded_sent[0] == {
         "run_id": "sched-2026-07-08",
         "failures": _LLM_ONLY_FAILURES,
+        "buys_held": True,
     }
     run = graph.get_node(RUN_REQUEST_LABEL, "run-request:sched-2026-07-08")
     assert run is not None
@@ -78,6 +79,7 @@ def test_degraded_notice_has_no_callback_buttons() -> None:
         client.send_degraded_notice(
             run_id="sched-2026-07-08",
             failures=("unrecoverable:operator:anthropic:unrecoverable:http_400",),
+            buys_held=True,
         )
         == 42
     )
@@ -100,6 +102,7 @@ def test_degraded_notice_records_missing_message_id() -> None:
         client.send_degraded_notice(
             run_id="sched-2026-07-08",
             failures=("unrecoverable:operator:anthropic:unrecoverable:http_400",),
+            buys_held=True,
         )
         is None
     )
diff --git a/orchestration/tests/test_scheduled_dispatch_human_edges.py b/orchestration/tests/test_scheduled_dispatch_human_edges.py
index 1a79b56e49a328b5d22d9b7eb7400e7df0aa3c10..a37d282d38680ef79daa9f53c7303da13b8bf7ea 100644
--- a/orchestration/tests/test_scheduled_dispatch_human_edges.py
+++ b/orchestration/tests/test_scheduled_dispatch_human_edges.py
@@ -44,7 +44,7 @@ class _TelegramWithError:
         return None

     def send_degraded_notice(
-        self, *, run_id: str, failures: tuple[str, ...]
+        self, *, run_id: str, failures: tuple[str, ...], buys_held: bool
     ) -> int | None:
         return None

diff --git a/orchestration/tests/test_telegram_refusals.py b/orchestration/tests/test_telegram_refusals.py
index f9973546df8c9db8e3700af5d7e18e5a8eb11f8e..c63b9c118407ef6b285c99c28fcbd3d8113638d0 100644
--- a/orchestration/tests/test_telegram_refusals.py
+++ b/orchestration/tests/test_telegram_refusals.py
@@ -27,7 +27,9 @@ SENDS: dict[str, Callable[[TelegramClient], int | None]] = {
     "hold": lambda client: client.send_hold_notice(
         run_id=RUN, failures=("a",), act_by="x"
     ),
-    "degraded": lambda client: client.send_degraded_notice(run_id=RUN, failures=("a",)),
+    "degraded": lambda client: client.send_degraded_notice(
+        run_id=RUN, failures=("a",), buys_held=True
+    ),
     "brief": lambda client: client.send_brief(text="b"),
     "alarm": lambda client: client.send_alarm(text="c"),
 }
diff --git a/pyproject.toml b/pyproject.toml
index d371eb60f4b2ec18f55f583ddc2b2357aceb01dc..ada06e3a45f54419d63b97b4fd4ecd51e472ffa1 100644
--- a/pyproject.toml
+++ b/pyproject.toml
@@ -1,6 +1,6 @@
 [project]
 name = "trading-agents"
-version = "0.139.02"
+version = "0.139.03"
 description = "An operator-controlled, single-user, agent-based trading system. Domain logic lives only in agents; the kernel is plumbing; contracts are the shared boundary."
 requires-python = ">=3.13"
 dependencies = [
diff --git a/surfaces/dashboard/static/verdict.js b/surfaces/dashboard/static/verdict.js
index 2ec257374b3e711885f82ba4d8643e5ec9f1942c..5bc5b303beddf29299713faaabab245ec2358f60 100644
--- a/surfaces/dashboard/static/verdict.js
+++ b/surfaces/dashboard/static/verdict.js
@@ -55,7 +55,8 @@

   function readinessSuffix(readiness) {
     if (!readiness) return "";
-    return readiness.state === "degraded" ? " — no new buys" : " — will be held";
+    if (readiness.state !== "degraded") return " — will be held";
+    return readiness.buys_held === false ? " — trades as usual" : " — no new buys";
   }

   /* The fleet check describes tonight's run, so it is a page banner, not the run verdict. */
diff --git a/surfaces/queries/fleet_check.py b/surfaces/queries/fleet_check.py
index 91e848505cde7f8a168c85146ac25bdff934f81b..60901bb41a92030fa0885d52dcdee6d031de4613 100644
--- a/surfaces/queries/fleet_check.py
+++ b/surfaces/queries/fleet_check.py
@@ -10,7 +10,10 @@ from __future__ import annotations
 from typing import TYPE_CHECKING

 from orchestration.fleet_readiness import fleet_readiness, is_active_run_hold
-from orchestration.packs.trading_run_postures import degradable_agent_types
+from orchestration.packs.trading_run_postures import (
+    degradable_agent_types,
+    failures_hold_buys,
+)

 if TYPE_CHECKING:
     from datetime import datetime
@@ -21,6 +24,7 @@ _HELD = "Tonight's run is held \N{EM DASH} the fleet check is failing"
 _HELD_UNKNOWN = "Tonight's run is held \N{EM DASH} no recent fleet check"
 _FAILING = "Tonight's run will be held unless the next fleet check passes"
 _DEGRADED = "Tonight's run will place no new buys unless the next fleet check passes"
+_DEGRADED_BUYS = "Tonight's run trades as usual \N{EM DASH} the fleet check is failing"

 #: How long a failed fleet check stays true. The master checks only inside its
 #: daily scale window (20:25-00:30 UTC), so the last result stands until the next
@@ -55,7 +59,10 @@ def readiness_override(
     if readiness.state == "failing":
         return _alert("failing", _FAILING, readiness.failures, readiness.checked_at)
     if readiness.state == "degraded":
-        return _alert("degraded", _DEGRADED, readiness.failures, readiness.checked_at)
+        held = failures_hold_buys(readiness.failures)
+        headline = _DEGRADED if held else _DEGRADED_BUYS
+        alert = _alert("degraded", headline, readiness.failures, readiness.checked_at)
+        return alert | {"buys_held": held}
     return None


diff --git a/tests/test_fallback_delivery.py b/tests/test_fallback_delivery.py
index 0da46b757b73cef5a9a689f9ca5b5bbc0ade5957..db6ae270b174a0596cb17eeb4e25995283d86291 100644
--- a/tests/test_fallback_delivery.py
+++ b/tests/test_fallback_delivery.py
@@ -53,12 +53,10 @@ def test_a24_vocabulary_declares_every_fallback_property_in_sorted_lists() -> No
         assert prop in names
         assert names == sorted(names)
     declaration = json.loads((PACKS / "trading_llm.json").read_text("utf-8"))
-    assert set(declaration["roles"]) == {
-        "deliberator-manager",
-        "deliberator-proponent",
-        "deliberator-opponent",
+    fallbacks = {name: keys["fallbacks"] for name, keys in declaration["roles"].items()}
+    assert fallbacks == {
+        "deliberator-manager": "DELIBERATOR_LLM_FALLBACKS",
+        "deliberator-proponent": "DELIBERATOR_LLM_FALLBACKS",
+        "deliberator-opponent": "DELIBERATOR_LLM_FALLBACKS",
+        "operator": "OPERATOR_LLM_FALLBACKS",
     }
-    assert all(
-        role["fallbacks"] == "DELIBERATOR_LLM_FALLBACKS"
-        for role in declaration["roles"].values()
-    )
diff --git a/uv.lock b/uv.lock
index 64b7bcc2a1d600cffed7e0008cede1aa5519af78..f2e0bf7cf506e5b429673b557a900b495d361297 100644
--- a/uv.lock
+++ b/uv.lock
@@ -3230,7 +3230,7 @@ wheels = [

 [[package]]
 name = "trading-agents"
-version = "0.139.2"
+version = "0.139.3"
 source = { virtual = "." }
 dependencies = [
     { name = "cryptography" },
````

## Appendix C — the 24 breaks, as exact replacements

Each old text occurs exactly once in its file after Appendix B. `⏎` is a line break. The test's file is
its letter's in the Test plan: *N* `test_degraded_night.py`, *G* `test_buys_held_gate.py`, *D*
`test_degraded_buys_declared.py`, *P* `test_pm_run_names_its_run.py`, *U* `test_fleet_check_buys.py`, *O*
`test_operator_candidates.py`.

| # | File | Replace | With | Must go red |
| --- | --- | --- | --- | --- |
| B1 | `agents/execution/deliberation_gate.py` | `if has_buy(order_set) and buys_are_held(graph, pm_run):` | `if False:` | *N* `test_a_night_whose_debate_cannot_run_sends_no_buy` |
| B2 | `agents/execution/deliberation_gate.py` | `run_id = pm_run.props.get("request_run_id")` | `run_id = pm_run.key` | *N* `test_a_night_whose_debate_cannot_run_sends_no_buy` |
| B3 | `agents/execution/deliberation_gate.py` | `if has_buy(order_set) and buys_are_held(graph, pm_run):` | `if has_buy(order_set) and not linked_deliberation(graph, pm_run) and buys_are_held(graph, pm_run):` | *G* `test_a_debate_that_arrived_does_not_free_a_held_run` |
| B4 | `agents/execution/deliberation_gate.py` | `if has_buy(order_set) and buys_are_held(graph, pm_run):` | `if buys_are_held(graph, pm_run):` | *G* `test_a_held_run_with_nothing_to_buy_is_not_a_held_night` |
| B5 | `contracts/run_posture.py` | `return props.get(BUYS_HELD_KEY) is not False` | `return True` | *N* `test_a_night_without_the_operator_app_buys_after_its_debate` |
| B6 | `contracts/run_posture.py` | `return props.get(BUYS_HELD_KEY) is not False` | `return props.get(BUYS_HELD_KEY) is True` | *G* `test_a_run_placed_with_its_buys_held_sends_the_sell_at_once` |
| B7 | `contracts/run_posture.py` | `if props is None or run_posture(props) != RUN_POSTURE_DEGRADED:` | `if props is None:` | *G* `test_without_a_held_run_the_buy_waits_for_the_debate` |
| B8 | `agents/portfolio_manager/poll.py` | `props["request_run_id"] = source_run_id` | `props["request_run_id"] = result.run_id` | *P* `test_a_pm_run_names_the_run_its_market_data_was_ingested_for` |
| B9 | `agents/portfolio_manager/poll.py` | `if source_run_id:⏎` | `if True:⏎` | *P* `test_a_pm_run_with_no_market_data_names_no_run` |
| B10 | `orchestration/resume.py` | `props["request_run_id"] = child_id⏎` | *(nothing: delete it)* | *N* `test_a_resumed_run_is_judged_on_its_own_request` |
| B11 | `orchestration/scheduled_dispatch.py` | `BUYS_HELD_KEY: failures_hold_buys(readiness.failures),` | `BUYS_HELD_KEY: True,` | *D* `test_the_run_records_whether_its_buys_are_held` |
| B12 | `orchestration/packs/trading_run_postures.py` | `rows.get(agent, {}).get("holds_buys") is not False` | `rows.get(agent, {}).get("holds_buys") is True` | *D* `test_an_agent_the_pack_does_not_free_holds_the_buys` |
| B13 | `orchestration/packs/trading_run_postures.py` | `return any(` | `return all(` | *D* `test_the_run_records_whether_its_buys_are_held` |
| B14 | `orchestration/packs/trading_run_postures.json` | `"holds_buys": false,` | `"holds_buys": true,` | *N* `test_a_night_without_the_operator_app_buys_after_its_debate` |
| B15 | `orchestration/scheduled_dispatch_human.py` | `buys_held=holds_buys(run.props),` | `buys_held=True,` | *N* `test_a_night_without_the_operator_app_buys_after_its_debate` |
| B16 | `orchestration/telegram_client.py` | `_BUYS_HELD if buys_held else _BUYS_FREE` | `_BUYS_HELD` | *D* `test_the_notice_says_what_the_run_will_do` |
| B17 | `orchestration/packs/trading_deliberation_view.py` | `not holds_buys(run_request.props)` | `run_request.props.get("run_posture") != "degraded"` | *N* `test_a_missing_debate_is_a_skip_only_when_the_buys_were_held` |
| B18 | `orchestration/packs/trading_fill_outcomes.py` | `Check("buys_while_held", "ceiling", 0.0)` | `Check("buys_while_held", "ceiling", 9.0)` | *N* `test_acceptance_fails_a_held_night_that_sent_a_buy` |
| B19 | `orchestration/packs/trading_fill_outcomes.py` | `fill.props.get("side") == "buy"` | `fill.props.get("side") == "sell"` | *N* `test_acceptance_fails_a_held_night_that_sent_a_buy` |
| B20 | `surfaces/queries/fleet_check.py` | `headline = _DEGRADED if held else _DEGRADED_BUYS` | `headline = _DEGRADED` | *U* `test_the_alert_says_what_the_run_will_do` |
| B21 | `surfaces/queries/fleet_check.py` | `{"buys_held": held}` | `{}` | *U* `test_the_alert_says_what_the_run_will_do` |
| B22 | `surfaces/dashboard/static/verdict.js` | `readiness.buys_held === false ? " — trades as usual" : " — no new buys"` | `" — no new buys"` | *U* `test_the_next_fire_note_reads_the_same_field` |
| B23 | `orchestration/packs/trading_llm.json` | `"vendor": "OPERATOR_LLM_PROVIDER"` | `"vendor": "OPERATOR_PROVIDER"` | *O* `test_the_operator_starts_on_the_first_vendor_that_works` |
| B24 | `orchestration/packs/trading_llm.json` | `"effort": "OPERATOR_EFFORT"` | `"effort": "OPERATOR_LLM_EFFORT"` | *O* `test_the_operator_starts_on_the_first_vendor_that_works` |
