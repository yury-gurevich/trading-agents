# Sprint 303 — The debate packet states the book, the batch and the ticker's past trades

**Phase:** Etalon-first continuous improvement (DL-19)
**Branch:** `sprint-303-the-debate-packet-states-the-book-the-batch-and-the-tickers-past-trades`
**Status:** MERGED 2026-12-07 — `0.137.00`, fast-forwarded to `3278513a`, tag `v0.137.00`, GATE PROVEN; built by Codex (`33f32449`, closeout `3278513a`), 23 / 23 breaks red against its tests; the planner's tests 21 passed in place of the builder's; 10 of 10 production blobs equal the prototype's; the planner's `make ci` exit 0, all 16 steps (5,636 passed, 100.00 %, audit clean: the builder's sandbox had blocked it); CodeQL 147 against 144, the three added warning-level `py/implicit-string-concatenation-in-list` in the builder's `tests/test_veto_context_batch.py` (expected strings split on purpose), 0 errors; F1 PASS (EMR and ACN re-rendered from the live graph on merged `main` equal the prototype's byte for byte); DEPLOYED 2026-12-07 on the operator's word: images `s303` built from `v0.137.00` (run 47784717103, 15 of 15); the 16 apps and both jobs retagged 08:56 to 09:03 UTC, 18 of 18 `Succeeded` and equal to the snapshot taken before it but for the tag (the four injected packs already equal to the repo's on every target, so no pack moved); `DeployRecord` written; F2 PASS 2026-12-08 (MSFT on `sched-2026-12-07`, [functionality-checks](../laws/functionality-checks.md))
**Version:** `0.136.01` → **`0.137.00`** (feat: the deliberator's evidence packet gains seven lines)
**Effort:** S
**Decisions:** [DL-340](../design-log.md) (nine decisions, each with what it ruled out) · [DL-250](../design-log.md) amendments 3 and 4 (*"Whatever can be calculated about a trade should be given to deliberators. ALL OF IT"*) · DL-264 amendment 7 · work-queue 98

> **Why a feat.** Every debated order's evidence packet, which the defender, the challenger and the
> judge all read, gains seven lines, and the deliberator's law gains a clause. Full cycle: Python
> modules are added. Nothing outside the deliberator changes.

---

## 🔴 MUST RULE — read the laws for every element you touch, BEFORE you write any code

**This is a gate, not advice. Do not open an editor until step 5 is done.**

| Location | What lives there | How to treat it |
| --- | --- | --- |
| `agents/deliberator/laws/laws.md` | The deliberator's **locked constitution** (v1.19) | **LOCKED.** This sprint's amendment to v1.20 is given in full in Appendix B; apply it, never edit it |
| `agents/deliberator/laws/test-plan.md` | Proven (🟩) vs unproven (⬜) per clause | The new row names your tests: keep the names |
| `docs/laws/*.md` | Conventions, ledger, INDEX, drift register | `drift-register.md` is the one file you may append to |

Binding sections here: **`OUT`**, **`NEV`**, **`DEP`**.

### The rule

1. **Before writing code**, read every law file in the map below — whole file, first time.
2. Read the deliberator's `test-plan.md` alongside its `laws.md`.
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

**Yes — one new clause, no contracts change.** `DLIB-OUT-10` (the packet states the order's ATR and
position identity, the VIX reading's status, the earnings horizon, the run's broker book, the
batch, and the ticker's past fills, before the score arithmetic; a fact that cannot be read is one
line saying why). `DLIB-DEP-01`'s text names the two new reads and stays unproven. The amendment to
v1.20, its test-plan row and both rollups (36 / 67 → 37 / 68) are in Appendix B.

### Element → law map

| Element you will touch | Law file(s) to read first | Why it binds |
| --- | --- | --- |
| `agents/deliberator/context_book.py` (new) | deliberator `laws.md` + `test-plan.md`; `docs/laws/conventions.md` | `DLIB-OUT-10` (the book, the fills), `DLIB-DEP-01` (the two reads) |
| `agents/deliberator/context_batch.py` (new) | the same | `DLIB-OUT-10` (the batch, the order's facts, the calendar), `DLIB-NEV-09` (a meaning only where the contract states it) |
| `agents/deliberator/context.py` | the same; `DLIB-OUT-08` (the arithmetic stays last), `DLIB-NEV-08` (no verdict on a fact) | `DLIB-OUT-10` (where the lines go, the boundary line) |
| `agents/deliberator/prompt_recipe.py` | the same; `DLIB-NEV-10` | every module that builds the prompt is in the recipe |
| `docs/laws/INDEX.md`, `docs/laws/ledger.md` | none (rollups) | 37 / 68 |

⚠️ **Every line the packet holds today stays byte for byte, except the boundary line.** The new
lines go after the regime lines and before the score arithmetic. Every existing deliberator test
passes unchanged but two, named in the Test plan (V1, V2). If your change would alter another, stop
and report.

---

## Goal

Every debated order's evidence packet states the facts the system computed before the debate and
has withheld until now: the order's decision ATR and position identity, with the meanings its
contract gives them; the VIX reading's status and date and the earnings calendar's horizon; the
broker book recorded for the run (the account's figures when fresh, every holding with its value,
unrealised P&L and weight, and whether the debated ticker is held); every other order the PM run
approved and every ticker it rejected, by reason; and the debated ticker's fills the graph recorded
as filled before the PM run, with their realised P&L. Each value carries its unit; a fact that
cannot be read is one line saying why. The boundary line that tells the roles the packet holds none
of this is replaced by one that names what it holds.

## Why (context)

DL-250 amendment 3 (the operator, 2026-09-30: *"Whatever can be calculated about a trade should be
given to deliberators. ALL OF IT"*) found facts computed before every debate and never shown, and
amendment 4 decided all of them go in now but the barrier forecast (work-queue 99). S255 delivered
the first piece, the score arithmetic. This is the second. Today the packet tells the roles
*"this packet contains no holdings, open positions, sibling orders, or dual-class exposure facts"*,
so a challenger arguing against a buy cannot know the book already holds 40 names, that the batch
approved nothing else, or that the system bought and was stopped out of this ticker last month.

### Measured, 2026-12-06 — read these before designing

| Claim | Value | How it was measured |
| --- | --- | --- |
| The packet today | 48 debates store their packet: 8,271 to 11,291 characters, median 10,714; 65 of 131 `DeliberationRun`s hold a real debate (2026-08-07 to 2026-12-04), 303 debated orders | *[measured]* the live graph, read-only |
| The book the PM weighs | the poll path builds the PM's portfolio from `run_snapshot(graph, <the market run's run_id>)`; each weekday night holds one `BrokerPositionSnapshot` under `sched-<date>` at about 22:30 UTC, before the PM run at about 22:40, and one under the `pm-run-…` id written by execution after the debate; 40 or 41 holdings, `account_status` fresh, 2026-12-01 to 12-04 | *[measured, read]* `agents/portfolio_manager/poll.py`, `graph_portfolio.py`, `run_snapshot.py`; *[measured]* the live graph |
| One snapshot per market run | 286 snapshots; no `sched-…` run holds more than one (one `pm-run-…` id holds 28, `run_id` absent on 2) | *[measured]* the live graph, 2026-12-06 |
| The batch | per debated run 1 to 18 orders approved (median 2), 0 to 44 rejected (median 28); 1,654 of 1,727 rejections `hold_recommendation`, then `sector_name_count` 34, `below_min_quantity` 20, `sizing` 18, `insufficient_cash` 1 | *[measured]* the live graph |
| Past fills | 285 of 303 debated orders had earlier fills in the same ticker (median 3, at most 13), 237 with a realised P&L | *[measured]* the live graph |
| 🪤 `Fill.status` is not the fill's state | it reads `pending` on all 204 rows whose `broker_status` is `filled`; 88 of those 204 carry no `submitted_at` (every stop exit); the one time every filled row carries is `broker_status_refreshed_at` | *[measured]* the live graph |
| The cost of the two new reads | 286 snapshots, 742,359 bytes of properties, read in 0.35 s; 423 fills, 442,446 bytes, 0.19 s; the whole ACN packet built in 2.14 s (from a laptop to the store); the PM's own `run_snapshot` reads every snapshot the same way | *[measured]* kit `measure_reads.txt` |
| What it looks like | EMR on `sched-2026-12-02`: the packet goes from 10,199 to 12,981 characters and now says the system bought 6 shares on 2026-10-02 at 160.49 usd and sold them on 2026-11-20 at 152.69, realised −46.80, before buying again that night; ACN on `sched-2026-12-04`: 11,291 → 13,924; in both every stored line is byte-identical but the boundary line | *[measured]* the prototype on the live graph, kit `render_emr_cb9b562b.txt`, `render_acn_cb9b562b.txt` |
| Input tokens | about +2.6 KB a packet, roughly 650 input tokens a call | *[ASSUMED]* 4 characters a token |

---

## Scope — and what is deliberately NOT here

1. **The tests first** (two new test files and a shared fixtures module; two existing tests
   amended), seen red on the unchanged code.
2. **`agents/deliberator/context_book.py`**: `book_lines` (the latest `BrokerPositionSnapshot`
   whose `run_id` is the market run's: the account line, the holdings line, the ticker's line) and
   `fill_lines` (the ticker's `Fill`s with `broker_status` `filled`, no `drop_reason`, recorded
   before the PM run's `created_at`, oldest first, the count and the realised total).
3. **`agents/deliberator/context_batch.py`**: `order_fact_lines` (the order's `decision_atr_pct` and
   `position_ref`, each with its `OrderIntent` field description), `batch_lines` (every other
   approved order; every rejection, by reason) and `calendar_lines` (the VIX status and date; the
   earnings horizon and the ticker's date in it).
4. **`agents/deliberator/context.py`**: the seven lines after the regime lines and before the
   arithmetic; the boundary line replaced; the lineage walk returns its pieces instead of joining.
5. **`agents/deliberator/prompt_recipe.py`**: both new modules in `PROMPT_MODULES`.
6. **Law cycle to v1.20**; test plan; both rollups.
7. **The version**: `0.137.00` in `pyproject.toml`, and the package's one line in `uv.lock`, by hand.

### Out of scope (do NOT build this sprint)

- **The meanings of the source-owned keys.** The 73 keys other agents own get their definitions,
  each pinned to its code (`DLIB-NEV-09`), in S304 (work-queue 97 (c)).
- **The barrier forecast** (work-queue 99, `FORE-NEV-02`), **risk figures for the order and the
  book** (DL-264 step 2's third piece) and **dual-class exposure** (no reader yet).
- **No change to `contracts/` or to the PM.** The book rule is restated in the deliberator (DL-340 D2).
- **No change to the role prompts, the judge or the debate's flow.** Only the packet grows.
- **No deploy.** The planner deploys after merge, on the operator's word.

### The road not taken (LAW-06)

- **One sprint with the glossary.** Rejected: twice the review surface, and the glossary's pins are
  a different kind of work.
- **Moving `run_snapshot` into `contracts/` so both agents share it.** Rejected: `contracts/` and the
  PM are fidelity decision paths (`scripts/replay_fidelity_git.py::DECISION_PATHS`), for no
  behaviour gained.
- **Following a resumed run's hops to its book.** Rejected: a resumed run's book then reads
  *unavailable*, which is true and rare *[assumed, not measured]*.
- **`Fill.status` or `submitted_at` as the fill's state and time.** Rejected: `pending` on 204 of 204
  filled rows; absent on 88 of 204.
- **A sentence per fact on how the system uses it** (*"the PM sized against this book"*). Rejected:
  `DLIB-NEV-09` would need each pinned; that is S304's glossary.
- **A cap on holdings, rejections or fills.** Rejected: *"ALL OF IT"*; at most 41 holdings, 44
  rejections and 13 fills measured.

---

## The design decisions — made, and recorded in DL-340

1. **Work-queue 98 is its own sprint; 97 (c), the glossary, follows as S304.**
2. **The deliberator only.** The book is the latest `BrokerPositionSnapshot` whose `run_id` is the
   market run's, the rule the PM's `run_snapshot` applies before it follows a resume.
3. **A past fill is a `Fill` whose `broker_status` is `filled`, with no `drop_reason`, recorded
   before the PM run** (`broker_status_refreshed_at` < `PMRun.created_at`); with no `created_at` the
   line says the fills are unavailable.
4. **The new lines come after the regime lines and before the score arithmetic, which stays last.**
   The boundary line is replaced by one that names them.
5. **Facts, each unit in its label; a meaning only where a contract states it.** The order's two
   fields carry their `OrderIntent` field descriptions, read from the contract at render time.
6. **All of it, uncapped.**
7. **The barrier forecast stays out.**
8. **`DLIB-OUT-10` added and proven; `DLIB-DEP-01`'s text widened; v1.20, 37 / 68; `0.137.00`.**
9. **The deploy is the operator's word, and it moves S291's F2** (the judge then reads a longer
   packet).

---

## Blast radius — measured 2026-12-06

| What | Detail |
| --- | --- |
| Files changed | 2 new modules (`context_book.py` 152 lines, `context_batch.py` 78); `agents/deliberator/context.py` (→ 169), `agents/deliberator/prompt_recipe.py`, the deliberator's `laws.md` and `test-plan.md`, `docs/laws/INDEX.md`, `docs/laws/ledger.md`, `pyproject.toml`, `uv.lock`: Appendix B's 10 files. Tests: two new files and a fixtures module, two amended |
| Agents affected | the deliberator only: the manager builds the packet; the two debaters and the judge read it |
| Contract change? | no |
| Graph vocabulary change? | no (two new reads, no write) |
| New env keys / tunables | none |
| Prompt recipe | `prompt_recipe_hash` changes (two modules join `PROMPT_MODULES`, and `context.py` changes); the three role prompts' `system_prompt_hash` do not |
| Deploy implication | after merge, the planner, on the operator's word: images from merged `main`, an image-only retag |
| Rollback | retag back to the previous image; no data to undo |

---

## Steps, in order

1. **Read the laws** (MUST RULE above) and write the Law reading record.
2. **Write the tests** of the Test plan and run, on the unchanged code, with
   `PYTHON_DOTENV_DISABLED=1`:
   `uv run --no-sync pytest tests/test_veto_context_book.py tests/test_veto_context_batch.py tests/test_score_arithmetic.py tests/test_veto_context_value_labels.py tests/test_prompt_recipe.py --no-cov -q -p no:cacheprovider --continue-on-collection-errors`.
   Expected: **7 failed, 10 passed, 1 error** (the error is `tests/test_veto_context_batch.py`'s
   collection: it imports a module that does not exist yet).
3. **Apply Appendix B** with `git apply`; `git hash-object` on its 10 files must print its blob ids.
4. **The same command again**: **21 passed**.
5. **Plant the 23 breaks of Appendix C**, one at a time; each must go red on its named test.
6. **`make ci`**, redirected to a file, never piped.
7. **Fill the handback sections** at the bottom of this file.

---

## Test plan

The shared records live in `tests/veto_context_book_fixtures.py` (no test of its own), beside
S255's `tests/veto_context_fixtures.py`: `PM_AT` and `BOOK_AT`; `OLD_BOUNDARY` and `NEW_BOUNDARY`;
`FIXTURE_BLOCK`, the seven lines S255's fixture packets gain (no book, no PM time, so each says
why); `with_block(main_packet)`, a frozen pre-S303 packet as S303 renders it; `timed_graph(graph,
at=PM_AT)`, S255's full lineage with the PM run stamped; `snapshot(graph, run_id, at, holdings,
**account)`; `holding(ticker, quantity, entry, value)` in cents; `fill(graph, key, **props)`, an
`AAPL` `Fill` with `status` `pending` unless overridden.

| # | Test | File | Must prove |
| --- | --- | --- | --- |
| K1 | 🎯 `test_the_runs_latest_book_is_rendered_with_every_holding` | `tests/test_veto_context_book.py` | of three snapshots (an earlier one of the market run, the latest, another run's) the latest of the market run is read; its account line in usd with `holding_count` and `holdings_market_value_usd`; every holding with quantity, value, unrealised P&L and weight of equity; a holding that is not a mapping is skipped; the ticker's own line — `DLIB-OUT-10` |
| K2 | `test_a_stale_account_states_its_reason_and_no_figures` | the same | `account_status=stale` names its reason and the count; no `account_equity_usd` anywhere; weight `n/a`; `AAPL in that book: not held.` — `DLIB-OUT-10` |
| K3 | `test_a_missing_book_says_why` | the same | no snapshot for the run: one line naming the run; no market lineage: the book, the VIX reading and the earnings calendar each one line saying why — `DLIB-OUT-10` |
| K4 | 🎯 `test_only_fills_recorded_as_filled_before_the_pm_run_are_rendered` | the same | of eight `Fill`s only the three `filled`, not dropped, `AAPL`, recorded before the PM run, oldest first; the broker's price before the order's; a realised P&L only when not invalidated; `fills=3`, `sells_with_realized_pnl=1`, the total — `DLIB-OUT-10` |
| K5 | `test_fills_without_a_pm_time_are_unavailable` | the same | no `created_at` on the PM run: one line saying so, even with a filled row; none at all: `fills=0 … none` — `DLIB-OUT-10` |
| T1 | `test_the_batch_lists_every_other_order_and_every_rejection` | `tests/test_veto_context_batch.py` | the debated order left out of the approved list; every rejection, grouped by reason, reasons and tickers sorted — `DLIB-OUT-10` |
| T2 | `test_order_facts_carry_the_contracts_own_meanings` | the same | each meaning equals the `OrderIntent` field's own description; a sell's ATR and position identity rendered with them — `DLIB-OUT-10`, `DLIB-NEV-09` |
| T3 | `test_the_vix_status_and_earnings_horizon_are_stated` | the same | `vix_status`, `vix_as_of`, `regime_as_of`; the horizon with the ticker's date, and a ticker with no date in it — `DLIB-OUT-10` |
| T4 | 🎯 `test_the_block_sits_before_the_arithmetic_and_the_boundary_names_it` | the same | on S255's full recorded order: line 2 is the new boundary; the seven lines in order right after the `stop_target_regime basis:` line; everything after them is exactly `arithmetic_lines(...)` — `DLIB-OUT-10`, `DLIB-OUT-08` |
| V1 | `tests/test_score_arithmetic.py::test_old_and_missing_recommendations_keep_the_main_packet` (amended) | — | the two frozen main packets now compare to `with_block(...)` of themselves; the docstring cites `DLIB-OUT-08 / DLIB-OUT-10` |
| V2 | `tests/test_veto_context_value_labels.py::test_full_context_names_available_value_units_and_boundaries` (amended) | — | its boundary assertion reads the new line's opening, `Portfolio/batch context: the broker book recorded for this run` |
| R1 | `tests/test_prompt_recipe.py::test_the_deliberator_declares_every_module_that_builds_its_prompt` (existing, unchanged) | — | catches a new module missing from `PROMPT_MODULES` (break B23) |

---

## Success factors

- [x] Appendix B's 10 files carry its blob ids.
- [x] 9 new tests and two amended, red on the unchanged code (7 failed, 10 passed, 1 collection
  error), green after (21 passed).
- [x] Each of the 23 breaks of Appendix C planted, seen red on its named test, restored.
- [x] Law deliberator v1.20, its test plan and both rollups as Appendix B gives; `check_law_coverage` passes.
- [x] No Python module outside Appendix B changed; no existing test changed but V1 and V2.
- [x] The Law reading record filled before the first change.
- [ ] `make ci` exit 0, 100.00 % coverage, redirected to a file.

---

## Traps

🪤 **S255's fixture packets have no arithmetic, so the seven lines end them.** A packet with
arithmetic has the lines before it (T4); the frozen packets of V1 have them last (`with_block`).
Both are right.
🪤 **The book follows the market run's `run_id` (`sched-…`), never the PM run's (`pm-run-…`).**
Execution writes a snapshot under the PM run's id after the debate; reading it would show the
debate a book the PM never saw (B20).
🪤 **`Fill.status` is not the fill's state.** Use `broker_status`; time it by
`broker_status_refreshed_at` (B3, B5).
🪤 **The two meanings are read from the contract at render time,** `OrderIntent.model_fields[...]
.description`; never copy the text into the module (T2, B15).
🪤 **Both new modules belong in `PROMPT_MODULES`.** The recipe test reads every module that builds
the prompt (R1, B23).
🪤 **Module size.** `context.py` is 169 lines and `context_book.py` 152 (both over the warning,
under the block); do not grow them.
🪤 **Never run `uv lock`.** Appendix B changes the package's one version line in `uv.lock` by hand.
🪤 **Apply Appendix B with `git apply`; never retype it.**

---

## Guardrails (every sprint)

- No agent imports another agent; kernel imports nothing above it (`import-linter`).
- Every module < 200 lines (warn at 150). 📌 `tests/test_veto_context_book.py` **184**,
  `tests/test_veto_context_batch.py` **142**, `tests/veto_context_book_fixtures.py` **95**,
  `tests/test_score_arithmetic.py` **76**, `tests/test_veto_context_value_labels.py` **64**.
- Module docstring declares `Agent:` / `Role:` / `External I/O:`.
- `make ci` **every step** green, **100.00 %**. **Never measure the gate through a pipe.**
- The version bump is Appendix B's; no `uv lock`, no `uv sync`.
- Secrets never through the worktree — the worktree has **no `.env`**, and nothing here needs one.

---

## Sequencing after merge (the planner's)

1. Run the planner's tests in place of the builder's; 23 breaks against the builder's tests; the
   planner's own `make ci`; push; **`make gate-ran`** from `../ta-s303` (check the SHA); CodeQL
   set-diff against 144 after the branch's CI; fast-forward `main`; tag `v0.137.00`.
2. **F1, $0:** on merged `main`, kit `wq98-2026-12-06/render_live.py` re-renders the two orders
   debated since `s291`, `pm-run-cdc789377e744df0ad35d6a954257885` `EMR` and
   `pm-run-1c42e5cf8a7344a6892efb4d1b590a0b` `ACN`, from the live graph (read-only, no LLM call):
   every stored line present but the boundary line, and the output equals the prototype's byte for
   byte (kit `render_emr_cb9b562b.txt`, `render_acn_cb9b562b.txt`).
3. **Deploy, on the operator's word** (it moves S291's F2, DL-340 D9): images from merged `main`,
   an image-only retag.
4. **F2, the first debated order after the deploy:** the stored packet holds the seven lines, and
   the planner checks each value against the graph; every LLM call carries a `prompt_recipe_hash`
   computed on merged `main`, and the three `system_prompt_hash` values are unchanged; no order fails
   open; the input tokens a call against the night before (about +650 assumed).

---

## Handover — paste this to Codex

```text
You are building Sprint 303 in the worktree ../ta-s303, on the branch
sprint-303-the-debate-packet-states-the-book-the-batch-and-the-tickers-past-trades. Never work on main.

Read docs/sprints/sprint-303-the-debate-packet-states-the-book-the-batch-and-the-tickers-past-trades.md,
whole, before anything else. It is the spec, and its bottom sections are your handback. Every
decision is made: Appendix B is the whole production change (10 files, the law cycle and the
version included), and you write two test files and a fixtures module and amend two tests.

In order:
1. Read agents/deliberator/laws/laws.md and test-plan.md, docs/laws/conventions.md and
   docs/laws/drift-register.md, and DL-340 in docs/design-log.md. Fill the Law reading record in the
   spec BEFORE any change. The law-cycle answer: Yes, one new clause (DLIB-OUT-10), written in full
   in Appendix B; DLIB-DEP-01's text widened; no contracts change.
2. Write tests/veto_context_book_fixtures.py and the two test files with exactly the 9 test names of
   the Test plan (K1 to K5, T1 to T4), each docstring citing the clauses the table gives; amend V1
   and V2 as described. Run
     uv run --no-sync pytest tests/test_veto_context_book.py tests/test_veto_context_batch.py tests/test_score_arithmetic.py tests/test_veto_context_value_labels.py tests/test_prompt_recipe.py --no-cov -q -p no:cacheprovider --continue-on-collection-errors
   with PYTHON_DOTENV_DISABLED=1 on the unchanged code, and paste the output into the Closeout.
   Expected: 7 failed, 10 passed, 1 error.
3. Apply Appendix B: save its diff block to a file outside the repository's tracked files and run
   git apply on it. Then git hash-object on the 10 files must print the 10 blob ids Appendix B gives.
4. Run the same pytest command again: 21 passed.
5. Plant the 23 breaks of Appendix C one at a time. Each must go red on the test named for it.
   Restore each with git checkout of that file before the next (commit your work first).
6. Run uv run --no-sync ruff format on the test files, then make ci redirected to a file, and read
   the file. If a step cannot run in your sandbox (the dependency audit needs a network), say
   "not done" for that step and paste its lines.
7. Fill Test plan results, Closeout and Return notes; set Status to BUILT here and in this sprint's
   row of docs/sprints/README.md (the row's status cell must lead with BUILT). Commit on the branch.

DO NOT: run uv lock or uv sync; change the version beyond Appendix B; make any network call or read
any live graph; change any file Appendix B does not name except the three new test files,
tests/test_score_arithmetic.py, tests/test_veto_context_value_labels.py, this spec and
docs/sprints/README.md; change any existing test but V1 and V2; add a design-log entry; edit
docs/STATE.md, docs/work-queue.md or docs/design-log.md; add a noqa; paste a whole make ci log into
the spec; measure make ci through a pipe.

Traps: S255's fixture packets have no arithmetic, so the seven lines end them (V1) while a packet
with arithmetic has them before it (T4); the book follows the market run's run_id, never the PM
run's; Fill.status is not the fill's state, broker_status is; the two meanings are read from the
contract, never copied; both new modules belong in PROMPT_MODULES; context.py is 169 lines and
context_book.py 152, do not grow them; apply the diff, never retype it; ruff format is a pre-commit
hook; every module under 200 lines.

Two tiers of trouble. A wrong path, count or command in this spec whose intent is plain: correct
it, go on, and record it in the Return notes. A blob id that does not match after a clean git
apply, a law that contradicts the spec, an existing test that fails, or a break that stays green:
STOP and report. State anything not done as "not done" or "verified failing". Never write a Result
for work you have not done.

Handback checklist, each answered in the Closeout:
 1. Law reading record filled before the first change; the law-cycle answer with its reason.
 2. Red output of step 2 pasted.
 3. The 10 blob ids after git apply, as printed.
 4. Green output of step 4 pasted.
 5. git diff --stat against the base: exactly Appendix B's 10 files, the five test files, this spec
    and docs/sprints/README.md.
 6. The 23 breaks, one line each: the test that went red, and restored.
 7. The line counts of the five test files.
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
| Book and past fills | `agents/deliberator/laws/laws.md` v1.19, whole; `test-plan.md`, whole; `docs/laws/conventions.md`, whole; `docs/laws/drift-register.md`, whole; DL-340 D1–D9 | New `DLIB-OUT-10`; widened `DLIB-DEP-01`; `DLIB-NEV-08` | No: follow Appendix B exactly; use market-run identity and broker fill state/time. |
| Batch, order facts and calendar | Same readings, completed before this record and before code | `DLIB-OUT-10`, `DLIB-NEV-09` | No: read meanings from `OrderIntent.model_fields` at render time. |
| Packet integration and prompt recipe | Same readings | `DLIB-OUT-08`, `DLIB-OUT-10`, `DLIB-NEV-08/09/10`, `DLIB-OBS-07` | No: arithmetic stays last; both new modules enter the recipe. |
| Law amendment and rollups | Same readings; `docs/laws/INDEX.md` | Conventions §§2–4, 7, 7a; `DLIB-OUT-10`, `DLIB-DEP-01` | No: apply the authorized v1.20 amendment and 37 / 68 rollups only. |

**Law-cycle question — does this sprint change `contracts/` or add a new guarantee?**

Yes: one new guarantee, `DLIB-OUT-10`, stated in full in Appendix B. `DLIB-DEP-01` names the two new reads and stays unproven. No contracts change.

**Contradictions found between a law and this spec:**

None found. The sprint explicitly authorizes its locked-law amendment and tests-first sequence.

**Laws found silent where a decision was needed:**

The new packet guarantee is absent from v1.19; DL-340 D8 and Appendix B resolve it with `DLIB-OUT-10`. No undecided silence or additional drift row.

**Clauses that were ⬜ and are now proven:**

`DLIB-OUT-10` is new and now proven by K1–K5, T1–T4 and V1. `DLIB-DEP-01` remains ⬜; no previously gray clause was promoted. This line was updated at handback; the reading record preceded the first code change.

---

## Test plan results — fill at handback

| Plan # | Final test name | File | Status | Clause(s) cited |
| --- | --- | --- | --- | --- |
| K1 | `test_the_runs_latest_book_is_rendered_with_every_holding` | `tests/test_veto_context_book.py` | PASS | `DLIB-OUT-10` |
| K2 | `test_a_stale_account_states_its_reason_and_no_figures` | `tests/test_veto_context_book.py` | PASS | `DLIB-OUT-10` |
| K3 | `test_a_missing_book_says_why` | `tests/test_veto_context_book.py` | PASS | `DLIB-OUT-10` |
| K4 | `test_only_fills_recorded_as_filled_before_the_pm_run_are_rendered` | `tests/test_veto_context_book.py` | PASS | `DLIB-OUT-10` |
| K5 | `test_fills_without_a_pm_time_are_unavailable` | `tests/test_veto_context_book.py` | PASS | `DLIB-OUT-10` |
| T1 | `test_the_batch_lists_every_other_order_and_every_rejection` | `tests/test_veto_context_batch.py` | PASS | `DLIB-OUT-10` |
| T2 | `test_order_facts_carry_the_contracts_own_meanings` | `tests/test_veto_context_batch.py` | PASS | `DLIB-OUT-10 / DLIB-NEV-09` |
| T3 | `test_the_vix_status_and_earnings_horizon_are_stated` | `tests/test_veto_context_batch.py` | PASS | `DLIB-OUT-10` |
| T4 | `test_the_block_sits_before_the_arithmetic_and_the_boundary_names_it` | `tests/test_veto_context_batch.py` | PASS | `DLIB-OUT-10 / DLIB-OUT-08` |
| V1 | `test_old_and_missing_recommendations_keep_the_main_packet` | `tests/test_score_arithmetic.py` | PASS | DLIB-OUT-08 / DLIB-OUT-10 |
| V2 | `test_full_context_names_available_value_units_and_boundaries` | `tests/test_veto_context_value_labels.py` | PASS | unchanged: no clause docstring in existing test |
| R1 | `test_the_deliberator_declares_every_module_that_builds_its_prompt` | `tests/test_prompt_recipe.py` | PASS | unchanged: no clause citation in existing test docstring |

**Tests added beyond the plan:**

None. Nine new tests, the shared fixtures module, and only V1/V2 amended.

---

## Closeout — evidence

**Status:**

BUILT, 2026-12-07 (the builder's); MERGED 2026-12-07 by the planner, see the header and *Planner's verification* below. In the builder's run: dependency audit not done; the overall `make ci` is verified failing (exit 2 at the blocked audit).

**Committed BUILT handback SHA:**

`57355b88feeda37be72011165c76ff0122d828af`. All commit hooks passed. This subsequent documentation-only commit records that SHA; production and tests are unchanged from proof baseline `33f32449`.

**Tree the proofs ran in (and `.env` present?):**

```text
Tree: C:\Users\yury_\Downloads\project\ta-s303; .env present: False
Recursive filename search: rg --files --hidden --no-ignore -g .env -g !.git .
No matches; exit 1.
```

The red/green runs, 23 mutations and full CI all ran here on the named sprint branch. Only synthetic in-memory graph inputs; no live graph read.

**Result:**

All ten production blobs match Appendix B. The prescribed red run is 7 failed, 10 passed, 1 error; green is 21 passed. All 23 breaks failed on the named test and were restored with `git checkout -- <file>` to baseline commit `33f32449`. CI steps 1–13 passed, including 5,636 tests and 100.00 % coverage; dependency audit not done. Steps 15–16 passed separately after the blocked audit. No complete green CI claim.

**Files changed:**

Against base `c7e61c1406a620c22a6e2d6d0c129b9eea19f14a`: exactly Appendix B's ten files, the five test files, this spec and `docs/sprints/README.md` (17 files).

<!-- s303-stat-start -->

```text
 agents/deliberator/context.py                                                                  |  62 +++++++---
 agents/deliberator/context_batch.py                                                            |  78 ++++++++++++
 agents/deliberator/context_book.py                                                             | 152 +++++++++++++++++++++++
 agents/deliberator/laws/laws.md                                                                |  24 +++-
 agents/deliberator/laws/test-plan.md                                                           |   3 +-
 agents/deliberator/prompt_recipe.py                                                            |   6 +-
 docs/laws/INDEX.md                                                                             |   2 +-
 docs/laws/ledger.md                                                                            |   2 +-
 docs/sprints/README.md                                                                         |   2 +-
 .../sprint-303-the-debate-packet-states-the-book-the-batch-and-the-tickers-past-trades.md      | 307 +++++++++++++++++++++++++++++++++++++++++++++--
 pyproject.toml                                                                                 |   2 +-
 tests/test_score_arithmetic.py                                                                 |   7 +-
 tests/test_veto_context_batch.py                                                               | 142 ++++++++++++++++++++++
 tests/test_veto_context_book.py                                                                | 184 ++++++++++++++++++++++++++++
 tests/test_veto_context_value_labels.py                                                        |   2 +-
 tests/veto_context_book_fixtures.py                                                            |  95 +++++++++++++++
 uv.lock                                                                                        |   2 +-
 17 files changed, 1026 insertions(+), 46 deletions(-)
```

<!-- s303-stat-end -->

Five test files, stored line counts after ruff format:

```text
184  tests/test_veto_context_book.py
142  tests/test_veto_context_batch.py
95  tests/veto_context_book_fixtures.py
76  tests/test_score_arithmetic.py
64  tests/test_veto_context_value_labels.py
```

**Design decisions:** recorded as [DL-340](../design-log.md) by the planner.

**Law-first evidence:**

Read the deliberator laws v1.19 and test plan, conventions and drift register whole, and DL-340 D1–D9. The Law reading record was the first worktree change, before test or production edits. Law cycle: Yes, new `DLIB-OUT-10`; `DLIB-DEP-01` widened and still unproven; no contracts change. The v1.20 amendment and 37 / 68 rollups are the exact Appendix B blobs; law coverage passed.

**Proof — the red run first:**

Production unchanged from base `c7e61c1406a620c22a6e2d6d0c129b9eea19f14a`; prescribed command with `PYTHON_DOTENV_DISABLED=1`, `UV_NO_SYNC=1`, `UV_OFFLINE=1`; pytest exit 1.

```text
FFFFF..FF........                                                        [100%]
=================================== ERRORS ====================================
______________ ERROR collecting tests/test_veto_context_batch.py ______________
ImportError while importing test module 'C:\Users\yury_\Downloads\project\ta-s303\tests\test_veto_context_batch.py'.
Hint: make sure your test modules/packages have valid Python names.
Traceback:
..\..\..\miniconda3\Lib\importlib\__init__.py:88: in import_module
    return _bootstrap._gcd_import(name[level:], package, level)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
tests\test_veto_context_batch.py:16: in <module>
    from agents.deliberator.context_batch import batch_lines, calendar_lines, order_fact_lines
E   ModuleNotFoundError: No module named 'agents.deliberator.context_batch'
================================== FAILURES ===================================
__________ test_the_runs_latest_book_is_rendered_with_every_holding ___________
tests\test_veto_context_book.py:32: in test_the_runs_latest_book_is_rendered_with_every_holding
    assert (
E   AssertionError: assert 'Broker book recorded for run market at 2026-07-03T22:30:00+00:00: account_status=fresh; account_equity_usd=2000.00; account_cash_usd=1190.00; account_buying_power_usd=2380.00; holding_count=2; holdings_market_value_usd=810.00' in 'Run pm: PM-approved order under challenger-veto review.\nPortfolio/batch context: unavailable; this packet contains n...counterfactual_mode=scaled; applied_reward_risk_ratio=2.67; flat_reward_risk_ratio=2.67; scaled_reward_risk_ratio=2.67'
____________ test_a_stale_account_states_its_reason_and_no_figures ____________
tests\test_veto_context_book.py:60: in test_a_stale_account_states_its_reason_and_no_figures
    assert "account_status=stale; account_stale_reason=broker_timeout; holding_count=1" in context
E   AssertionError: assert 'account_status=stale; account_stale_reason=broker_timeout; holding_count=1' in 'Run pm: PM-approved order under challenger-veto review.\nPortfolio/batch context: unavailable; this packet contains n...counterfactual_mode=scaled; applied_reward_risk_ratio=2.67; flat_reward_risk_ratio=2.67; scaled_reward_risk_ratio=2.67'
________________________ test_a_missing_book_says_why _________________________
tests\test_veto_context_book.py:74: in test_a_missing_book_says_why
    assert "Broker book: unavailable; no BrokerPositionSnapshot recorded for market." in context
E   AssertionError: assert 'Broker book: unavailable; no BrokerPositionSnapshot recorded for market.' in 'Run pm: PM-approved order under challenger-veto review.\nPortfolio/batch context: unavailable; this packet contains n...counterfactual_mode=scaled; applied_reward_risk_ratio=2.67; flat_reward_risk_ratio=2.67; scaled_reward_risk_ratio=2.67'
______ test_only_fills_recorded_as_filled_before_the_pm_run_are_rendered ______
tests\test_veto_context_book.py:107: in test_only_fills_recorded_as_filled_before_the_pm_run_are_rendered
    line = next(line for line in context.splitlines() if line.startswith("Past fills"))
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
E   StopIteration
________________ test_fills_without_a_pm_time_are_unavailable _________________
tests\test_veto_context_book.py:126: in test_fills_without_a_pm_time_are_unavailable
    assert "Past fills in AAPL: unavailable; no created_at on the PM run." in context
E   AssertionError: assert 'Past fills in AAPL: unavailable; no created_at on the PM run.' in 'Run pm: PM-approved order under challenger-veto review.\nPortfolio/batch context: unavailable; this packet contains n...counterfactual_mode=scaled; applied_reward_risk_ratio=2.67; flat_reward_risk_ratio=2.67; scaled_reward_risk_ratio=2.67'
__________ test_old_and_missing_recommendations_keep_the_main_packet __________
tests\test_score_arithmetic.py:75: in test_old_and_missing_recommendations_keep_the_main_packet
    assert packet(old, context) == with_block(main["recommendation"])
E   AssertionError: assert 'Run pm: PM-a...sk_ratio=2.67' == 'Run pm: PM-a...n the PM run.'
E
E     Skipping 71 identical leading characters in diff, use -v to show
E     -  context: the broker book recorded for this run, the other orders of this PM run and this ticker's past fills are rendered below, before the score arithmetic; dual-class exposure is not rendered.
E     +  context: unavailable; this packet contains no holdings, open positions, sibling orders, or dual-class exposure facts. Reviewers must not infer them beyond the explicit PM gate outcomes rendered below.
E       Source-owned metric dictionaries: keys keep producer/vendor names; units/scope are unknown unless the key name...
E
E     ...Full output truncated (32 lines hidden), use '-vv' to show
________ test_full_context_names_available_value_units_and_boundaries _________
tests\test_veto_context_value_labels.py:58: in test_full_context_names_available_value_units_and_boundaries
    assert "Portfolio/batch context: the broker book recorded for this run" in context
E   AssertionError: assert 'Portfolio/batch context: the broker book recorded for this run' in 'Run pm: PM-approved order under challenger-veto review.\nPortfolio/batch context: unavailable; this packet contains n...counterfactual_mode=scaled; applied_reward_risk_ratio=2.67; flat_reward_risk_ratio=2.67; scaled_reward_risk_ratio=2.67'
=========================== short test summary info ===========================
ERROR tests/test_veto_context_batch.py
FAILED tests/test_veto_context_book.py::test_the_runs_latest_book_is_rendered_with_every_holding
FAILED tests/test_veto_context_book.py::test_a_stale_account_states_its_reason_and_no_figures
FAILED tests/test_veto_context_book.py::test_a_missing_book_says_why - Assert...
FAILED tests/test_veto_context_book.py::test_only_fills_recorded_as_filled_before_the_pm_run_are_rendered
FAILED tests/test_veto_context_book.py::test_fills_without_a_pm_time_are_unavailable
FAILED tests/test_score_arithmetic.py::test_old_and_missing_recommendations_keep_the_main_packet
FAILED tests/test_veto_context_value_labels.py::test_full_context_names_available_value_units_and_boundaries
7 failed, 10 passed, 1 error in 19.15s
```

**Proof — Appendix B's blob ids:**

```text
b509562de07a08657800cf251716d930da6af7a0  agents/deliberator/context.py
d63ea2ba2df90c8690722f250e29f2a094359d40  agents/deliberator/context_batch.py
e146337d22762753e05549d294611805e8395d90  agents/deliberator/context_book.py
2d5d7d2b3386bab15f0fdec751fd9d1d2dd19542  agents/deliberator/laws/laws.md
45e0ca1ecd42b4bb253f22b69fa46a0501f6efb7  agents/deliberator/laws/test-plan.md
f74e8bf9bf1a51cf9df064761afe21657f589f51  agents/deliberator/prompt_recipe.py
e964710b1721d55d60995371ac4ef452a62d6fda  docs/laws/INDEX.md
28a9024e786e3eb9f007fbf8d11db8026343b574  docs/laws/ledger.md
25ba2fbc5c50f0136c09cf883051b3f451db8690  pyproject.toml
9723feaf4435e4d542ffb2405c7545bba09d761e  uv.lock
```

**Proof — green:**

```text
.....................                                                    [100%]
21 passed in 3.35s
```

**Proof — the 23 breaks:**

Each line is from the runner's output; full individual pytest outputs are in `../s303-evidence/B1.txt` through `B23.txt`.

```text
B1: tests/test_veto_context_book.py::test_the_runs_latest_book_is_rendered_with_every_holding exit=1; restored
B2: tests/test_veto_context_book.py::test_the_runs_latest_book_is_rendered_with_every_holding exit=1; restored
B3: tests/test_veto_context_book.py::test_only_fills_recorded_as_filled_before_the_pm_run_are_rendered exit=1; restored
B4: tests/test_veto_context_book.py::test_only_fills_recorded_as_filled_before_the_pm_run_are_rendered exit=1; restored
B5: tests/test_veto_context_book.py::test_only_fills_recorded_as_filled_before_the_pm_run_are_rendered exit=1; restored
B6: tests/test_veto_context_book.py::test_only_fills_recorded_as_filled_before_the_pm_run_are_rendered exit=1; restored
B7: tests/test_veto_context_book.py::test_only_fills_recorded_as_filled_before_the_pm_run_are_rendered exit=1; restored
B8: tests/test_veto_context_book.py::test_a_stale_account_states_its_reason_and_no_figures exit=1; restored
B9: tests/test_veto_context_book.py::test_the_runs_latest_book_is_rendered_with_every_holding exit=1; restored
B10: tests/test_veto_context_book.py::test_the_runs_latest_book_is_rendered_with_every_holding exit=1; restored
B11: tests/test_veto_context_book.py::test_the_runs_latest_book_is_rendered_with_every_holding exit=1; restored
B12: tests/test_veto_context_book.py::test_only_fills_recorded_as_filled_before_the_pm_run_are_rendered exit=1; restored
B13: tests/test_veto_context_batch.py::test_the_batch_lists_every_other_order_and_every_rejection exit=1; restored
B14: tests/test_veto_context_batch.py::test_the_batch_lists_every_other_order_and_every_rejection exit=1; restored
B15: tests/test_veto_context_batch.py::test_order_facts_carry_the_contracts_own_meanings exit=1; restored
B16: tests/test_veto_context_batch.py::test_the_vix_status_and_earnings_horizon_are_stated exit=1; restored
B17: tests/test_veto_context_batch.py::test_the_vix_status_and_earnings_horizon_are_stated exit=1; restored
B18: tests/test_veto_context_batch.py::test_the_block_sits_before_the_arithmetic_and_the_boundary_names_it exit=1; restored
B19: tests/test_score_arithmetic.py::test_old_and_missing_recommendations_keep_the_main_packet exit=1; restored
B20: tests/test_veto_context_book.py::test_the_runs_latest_book_is_rendered_with_every_holding exit=1; restored
B21: tests/test_veto_context_book.py::test_only_fills_recorded_as_filled_before_the_pm_run_are_rendered exit=1; restored
B22: tests/test_score_arithmetic.py::test_old_and_missing_recommendations_keep_the_main_packet exit=1; restored
B23: tests/test_prompt_recipe.py::test_the_deliberator_declares_every_module_that_builds_its_prompt exit=1; restored
23 / 23 breaks red and restored
```

**Proof — `make ci`:**

File: `C:/Users/yury_/Downloads/project/s303-evidence/make-ci.txt`; exit **2**, saved in `make-ci-exit.txt`. Command: `make ci > ../s303-evidence/make-ci.txt 2>&1`; read the file afterward, never measured through a pipe. `PYTHON_DOTENV_DISABLED=1`, `UV_NO_SYNC=1`, `UV_OFFLINE=1`, `PYTHONUTF8=1`; inherited model API keys removed from this process environment.

```text
01 ruff: PASS (GitHub output formatter was silent; Make advanced to step 2).
02 format: PASS — 1909 files already formatted
03 mypy: PASS — Success: no issues found in 1341 source files
04 import-linter: PASS — Contracts: 5 kept, 0 broken.
05 module size: PASS (warnings/legacy ratchets only; Make advanced to step 6).
[WARN] agents/deliberator/context.py: 169 lines (warn 150, hard block 200)
[WARN] agents/deliberator/context_book.py: 152 lines (warn 150, hard block 200)
06 module header: PASS (silent; Make advanced to step 7).
07 law coverage: PASS (silent; Make advanced to step 8).
08 PARAM/settings sync: PASS (two existing envelope warnings; Make advanced to step 9).
09 sprint status: PASS — docs_seen=309 SPEC=11 BUILT=0 MERGED=298 UNMAPPED=0 MISSING=0
10 tracker size: PASS (no blocks; existing design-log warning at 95 %).
11 markdown links: PASS (silent; Make advanced to step 12).
12 version scheme: PASS (silent; Make advanced to step 13).
13 pytest: PASS
========= 5636 passed, 9 skipped, 2470 warnings in 523.91s (0:08:43) ==========
14 dependency audit: not done (blocked before entry; Make exit 2).
uv run python scripts/check_dependency_audit.py
dependency audit: not done (Sprint 303 forbids network); blocked before audit entry
make: *** [Makefile:60: ci] Error 86
15 detect-secrets: not done inside make ci; separate retry PASS, exit 0.
16 untracked secrets: not done inside make ci; separate run PASS, exit 0.

TOTAL                                                           22989      0   4912      0  100.00%
Required test coverage of 100.0% reached. Total coverage: 100.00%
SKIPPED [1] tests\test_bus_azure_config.py:21: Service Bus dotenv isolation proof requires local .env
SKIPPED [1] tests\test_bus_celery.py:181: CELERY_BROKER_URL is not set
SKIPPED [1] tests\test_deliberator_servicebus_peer.py:36: A1 proof requires .env present; CI has no local secrets file
SKIPPED [1] tests\test_gate_selftest_leaves_nothing.py:57: a link needs a privilege here
SKIPPED [1] tests\test_graph_postgres.py:137: POSTGRES_TEST_DSN is not set
SKIPPED [1] tests\test_graph_postgres_keys.py:90: POSTGRES_TEST_DSN is not set
SKIPPED [1] agents\forecaster\tests\test_barrier_garch_oracle.py:179: could not import 'scipy.signal': No module named 'scipy'
SKIPPED [1] agents\provider\tests\test_sources.py:159: FINNHUB_TEST_NETWORK=1 is not set
SKIPPED [1] agents\provider\tests\test_stooq.py:66: STOOQ_TEST_NETWORK=1 is not set
```

The guard is outside the worktree, loaded through `PYTHONPATH`. Before CI, harmless script and module probes under Make both printed the block message and exited 86 (Make exit 2):

```text
uv run python ../s303-evidence/check_dependency_audit.py
dependency audit: not done (Sprint 303 forbids network); blocked before audit entry
make: *** [..\s303-evidence\probe.mk:2: probe-script] Error 86
uv run python -m pip_audit
dependency audit: not done (Sprint 303 forbids network); blocked before audit entry
make: *** [..\s303-evidence\probe.mk:4: probe-module] Error 86
```

The first separate secrets run was verified failing: the guard matched the audit script among scan filename arguments. The guard was narrowed to the Python entry point; harmless re-probes still block both audit entries while allowing an audit filename as an argument:

```text
Detect secrets...........................................................Failed
- hook id: detect-secrets
- exit code: 86

dependency audit: not done (Sprint 303 forbids network); blocked before audit entry

uv run python ../s303-evidence/check_dependency_audit.py
dependency audit: not done (Sprint 303 forbids network); blocked before audit entry
make: *** [..\s303-evidence\probe.mk:2: probe-script] Error 86
uv run python -m pip_audit
dependency audit: not done (Sprint 303 forbids network); blocked before audit entry
make: *** [..\s303-evidence\probe.mk:4: probe-module] Error 86
PASS: audit filename argument is not an audit entry point
```

Steps 15–16, not reached inside the stopped `make ci`, passed separately with the corrected guard (both exit 0):

```text
Detect secrets...........................................................Passed
detect-secrets (untracked): no untracked files to scan
```

After setting BUILT in both locations, documentation checks were rerun:

```text
check_sprint_status.py: exit 0
docs/sprints/sprint-303-the-debate-packet-states-the-book-the-batch-and-the-tickers-past-trades.md: BUILT | **Status:** BUILT — local proof complete except dependency audit (network forbidden)
docs_seen=309 SPEC=10 BUILT=1 MERGED=298 UNMAPPED=0 MISSING=0
check_tracker_size.py: exit 0
[OK] docs/sprints/README.md: 64,574 of 96,000 bytes (67 %)
check_markdown_links.py: exit 0 (no diagnostics)
```

**Not met / verified failing:**

Dependency audit: **not done**, blocked before entry because this sprint forbids network. Overall `make ci`: **verified failing**, exit 2 at that guard. Steps 15–16 inside that invocation: **not done**; separate executions passed. Nine environment/opt-in tests skipped (**not done**), with their reasons pasted above; one more than the prototype because SciPy is unavailable. Push, remote gates, planner verification, merge, deployment and live F1/F2: **not done**. No `uv lock` or `uv sync` run.

---

## Return notes

- Appendix B was extracted to `../s303-evidence/appendix-b.patch` and applied with `git apply`; all ten blobs still match after hooks and mutation restoration. No production decision was changed or retyped.
- Corrected the guardrail's prototype counts (165 / 113 / 81 / 76 / 64) to the builder's measured 184 / 142 / 95 / 76 / 64; all remain below 200. No test names were added beyond the nine specified.
- Ruff format ran before the mutation baseline commit because it is a mandatory commit hook, and again at step 6 (five files unchanged). The first commit hook removed two trailing spaces from pasted pytest output; restaged and committed with all hooks passing. No production blob changed.
- The dependency audit remains owed on a network-enabled run. The external guard's harmless Make probes prove interception of these Python audit entry paths; they do not prove isolation of arbitrary non-Python child processes. No network or live graph command was invoked.
- The first standalone secrets scan was verified failing because the external guard matched an audit filename in scan arguments. Narrowed the guard to the Python entry point, repeated harmless audit and argument probes, then reran both secrets checks successfully. No repository file changed for this correction; the full CI log and its exit 2 remain the original observed result.
- The full-suite count is 5,636 passed / 9 skipped, rather than the prototype's 5,637 / 8: `agents/forecaster/tests/test_barrier_garch_oracle.py:179` skipped because `scipy.signal` is unavailable (`No module named 'scipy'`). That optional oracle check is not done here; no sync or installation was attempted. Overall coverage is still 100.00 %.
- The scope excludes `docs/local/STATE.md` and other tracker/design-log changes despite older generic guidance; only the allowed seventeen paths differ from the base. The planner's push, remote checks, F1, merge and operator-directed deployment/F2 remain not done.
- A subsequent documentation-only commit records the BUILT handback commit's SHA, avoiding a self-referential commit hash. Production and tests are unchanged by that evidence update.

---

## Closeout of the planner's prototype — measured 2026-12-06

Prototype `../proto-s303`, local branch `proto-s303` (never pushed), first built on `main`
`7a4b1de2` (`fa03ce9b`), then rebased onto `main` `3d9cac30` (the filelock chore, `0.136.01`); final
commit `cb9b562b`, the same change as `fa03ce9b` but the two version lines. Kit OneDrive
`wq98-2026-12-06/`.

- **Red**, the command of step 2 on the unchanged code (`main` `3d9cac30`, the planner's five test
  files copied in, then removed): **7 failed, 10 passed, 1 error** — the five K tests and V1 and V2
  fail, `tests/test_veto_context_batch.py` cannot be collected (`ModuleNotFoundError` for
  `agents.deliberator.context_batch`), and the rest pass (kit `red_on_unchanged_continued.txt`;
  without `--continue-on-collection-errors` the run stops at the one error, kit
  `red_on_unchanged.txt`).
- **Green**, the same command on `cb9b562b`: **21 passed** (kit `green_on_prototype.txt`).
- **`make ci`** on `cb9b562b`'s tree (redirected to kit `proto_make_ci_cb9b562b.txt`): **exit 0, all 16
  steps; 5,637 passed, 8 skipped, 100.00 %**; dependency audit clean but the one accepted advisory;
  detect-secrets and the untracked scan passed.
- **Breaks: 23 of 23 red** on `cb9b562b`, each on its named test, the tree clean after (kit
  `s303_breaks_cb9b562b.txt`; the same on `fa03ce9b`, `s303_breaks_fa03ce9b.txt`).
- **On the live graph, read-only, no LLM call** (kit `render_live.py`, run on `cb9b562b`): the two
  orders debated since `s291` re-render with every stored line byte-identical but the boundary line
  and the seven new lines added: EMR (`sched-2026-12-02`) 10,199 → 12,981 characters, ACN
  (`sched-2026-12-04`) 11,291 → 13,924 (kit `render_emr_cb9b562b.txt`, `render_acn_cb9b562b.txt`).
  The two new reads: 286 snapshots in 0.35 s, 423 fills in 0.19 s (kit `measure_reads.txt`).
- **Dry run** in `../ta-s303`: (`main` `3d9cac30`, its venv synced by the planner with `uv sync --frozen`):
  Appendix B's block, cut from this spec as assembled (trailing whitespace stripped, as the hook
  leaves it), `git apply` exit 0; **0 of 10** blobs differ (kit `appendix_b_from_spec.patch`); with the
  planner's test files in place **21 passed**; the tree clean after (kit `dry_run_303.txt`).
- **Found on the way, and part of the change:**
  - S255's tests pin the score arithmetic as the packet's last lines; the new lines go before it,
    so those tests pass unchanged and only the frozen main-packet test (V1) and one boundary
    assertion (V2) change.
  - `Fill.status` reads `pending` on every broker-filled row, and stop exits carry no
    `submitted_at`; the fills are selected by `broker_status` and timed by
    `broker_status_refreshed_at`.
  - The handover's 13,915 characters for ACN had no stored output behind it; the prototype renders
    13,924, and the measurement is kept in the kit.
  - The prototype's `make ci` on `fa03ce9b` was red only at the dependency audit: 30 filelock
    advisories published 2026-12-04, which turned `main` red too; fixed first by
    `fix: filelock 4.3.3` (`3d9cac30`, `0.136.01`, GATE PROVEN), and the prototype rebased onto it.

---

## Appendix B — the change, measured on the planner's prototype

10 files. Apply the block below with `git apply`; then `git hash-object` on each file must print:

```text
b509562de07a08657800cf251716d930da6af7a0  agents/deliberator/context.py
d63ea2ba2df90c8690722f250e29f2a094359d40  agents/deliberator/context_batch.py
e146337d22762753e05549d294611805e8395d90  agents/deliberator/context_book.py
2d5d7d2b3386bab15f0fdec751fd9d1d2dd19542  agents/deliberator/laws/laws.md
45e0ca1ecd42b4bb253f22b69fa46a0501f6efb7  agents/deliberator/laws/test-plan.md
f74e8bf9bf1a51cf9df064761afe21657f589f51  agents/deliberator/prompt_recipe.py
e964710b1721d55d60995371ac4ef452a62d6fda  docs/laws/INDEX.md
28a9024e786e3eb9f007fbf8d11db8026343b574  docs/laws/ledger.md
25ba2fbc5c50f0136c09cf883051b3f451db8690  pyproject.toml
9723feaf4435e4d542ffb2405c7545bba09d761e  uv.lock
```

The block (`git diff` from `main` `3d9cac30` to the prototype's `cb9b562b`, these 10 files only; four backticks fence it, because the docs hold code blocks):

````diff
diff --git a/agents/deliberator/context.py b/agents/deliberator/context.py
index fc98d28c..b509562d 100644
--- a/agents/deliberator/context.py
+++ b/agents/deliberator/context.py
@@ -10,6 +10,12 @@ from __future__ import annotations
 from typing import TYPE_CHECKING

 from agents.deliberator.context_arithmetic import arithmetic_lines
+from agents.deliberator.context_batch import (
+    batch_lines,
+    calendar_lines,
+    order_fact_lines,
+)
+from agents.deliberator.context_book import book_lines, fill_lines
 from agents.deliberator.context_market import market_lines, regime_context
 from agents.deliberator.context_pm import (
     order_lines,
@@ -29,15 +35,20 @@ if TYPE_CHECKING:
     from collections.abc import Iterable

     from contracts.portfolio_manager import OrderIntent, OrderIntentSet
+    from contracts.provider import RegimeContext
     from kernel import GraphStore, Node

+    _Lineage = tuple[
+        list[str], list[str], Node | None, MarketData | None, RegimeContext | None
+    ]
+
 _ANALYZED_EDGE = "ANALYZED_BY"
 _DERIVED_FROM = "DERIVED_FROM"
 _EVALUATED_EDGE = "EVALUATED_BY"
 _PORTFOLIO_BATCH_BOUNDARY = (
-    "Portfolio/batch context: unavailable; this packet contains no holdings, "
-    "open positions, sibling orders, or dual-class exposure facts. Reviewers must "
-    "not infer them beyond the explicit PM gate outcomes rendered below."
+    "Portfolio/batch context: the broker book recorded for this run, the other "
+    "orders of this PM run and this ticker's past fills are rendered below, before "
+    "the score arithmetic; dual-class exposure is not rendered."
 )


@@ -45,6 +56,26 @@ def build_veto_context(
     graph: GraphStore, pm_node: Node, order_set: OrderIntentSet, intent: OrderIntent
 ) -> str:
     """Render all available upstream evidence for one PM-approved order."""
+    lines, arithmetic, market_node, market, regime = _lineage_lines(
+        graph, pm_node, order_set, intent
+    )
+    run_id = None if market_node is None else str(market_node.props["run_id"])
+    return "\n".join(
+        (
+            *lines,
+            *order_fact_lines(intent),
+            *calendar_lines(market, regime, intent.ticker),
+            *book_lines(graph, run_id, intent.ticker),
+            *batch_lines(order_set, intent),
+            *fill_lines(graph, intent.ticker, pm_node.props.get("created_at")),
+            *arithmetic,
+        )
+    )
+
+
+def _lineage_lines(
+    graph: GraphStore, pm_node: Node, order_set: OrderIntentSet, intent: OrderIntent
+) -> _Lineage:
     lines = [
         f"Run {order_set.run_id}: PM-approved order under challenger-veto review.",
         _PORTFOLIO_BATCH_BOUNDARY,
@@ -56,38 +87,29 @@ def build_veto_context(
         graph.ancestors(pm_node, max_depth=1, edge_types={_EVALUATED_EDGE})
     )
     if analyst is None:
-        return "\n".join((*lines, "Lineage: no AnalystRun linked to this PMRun."))
+        lines.append("Lineage: no AnalystRun linked to this PMRun.")
+        return lines, [], None, None, None
     recs = RecommendationSet.model_validate(analyst.props["recommendation_set"])
     rec = _recommendation(recs, intent.ticker)
     lines.extend(_analyst_lines(recs, intent.ticker))
     scan = _first(graph.ancestors(analyst, max_depth=1, edge_types={_ANALYZED_EDGE}))
     if scan is None:
-        return "\n".join(
-            (
-                *lines,
-                "Lineage: no ScanRun linked to this AnalystRun.",
-                *arithmetic_lines(rec, None, intent.ticker),
-            )
-        )
+        lines.append("Lineage: no ScanRun linked to this AnalystRun.")
+        return lines, arithmetic_lines(rec, None, intent.ticker), None, None, None
     candidates = CandidateSet.model_validate(scan.props["candidate_set"])
     lines.extend(_scanner_lines(candidates, intent.ticker))
     market_node = _first(
         graph.descendants(scan, max_depth=1, edge_types={_DERIVED_FROM})
     )
     if market_node is None:
-        return "\n".join(
-            (
-                *lines,
-                "Lineage: no MarketData linked to this ScanRun.",
-                *arithmetic_lines(rec, None, intent.ticker),
-            )
-        )
+        lines.append("Lineage: no MarketData linked to this ScanRun.")
+        return lines, arithmetic_lines(rec, None, intent.ticker), None, None, None
     market = MarketData.model_validate(market_node.props["snapshot"])
     lines.extend(market_lines(market, intent.ticker))
     regime = regime_context(graph, market_node)
     lines.extend(regime_gate_lines(regime, rec, intent))
-    lines.extend(arithmetic_lines(rec, regime, intent.ticker))
-    return "\n".join(lines)
+    arithmetic = arithmetic_lines(rec, regime, intent.ticker)
+    return lines, arithmetic, market_node, market, regime


 def _analyst_lines(recs: RecommendationSet, ticker: str) -> list[str]:
diff --git a/agents/deliberator/context_batch.py b/agents/deliberator/context_batch.py
new file mode 100644
index 00000000..d63ea2ba
--- /dev/null
+++ b/agents/deliberator/context_batch.py
@@ -0,0 +1,78 @@
+"""The batch, the order's own facts and the calendar, for deliberation evidence.
+
+Agent: deliberator
+Role: render the PM run's other orders, the order's ATR and position identity,
+      the VIX reading's status and the earnings calendar's horizon (DLIB-OUT-10).
+External I/O: none.
+"""
+
+from __future__ import annotations
+
+from typing import TYPE_CHECKING
+
+from contracts.portfolio_manager import OrderIntent
+
+if TYPE_CHECKING:
+    from contracts.portfolio_manager import OrderIntentSet
+    from contracts.provider import MarketData, RegimeContext
+
+
+def order_fact_lines(intent: OrderIntent) -> list[str]:
+    """Render two order fields the order line omits, with their contract meaning."""
+    fields = OrderIntent.model_fields
+    atr = intent.decision_atr_pct
+    return [
+        f"Order facts for {intent.ticker}: "
+        f"decision_atr_pct={'n/a' if atr is None else f'{atr:.4g}'} "
+        f"({fields['decision_atr_pct'].description}); "
+        f"position_ref={intent.position_ref or 'none'} "
+        f"({fields['position_ref'].description})"
+    ]
+
+
+def batch_lines(order_set: OrderIntentSet, intent: OrderIntent) -> list[str]:
+    """Render every other order the PM run approved and every ticker it rejected."""
+    others = [item for item in order_set.approved if item != intent]
+    approved = "; ".join(
+        f"{item.ticker} {item.action} {item.quantity} shares @ "
+        f"{item.est_price.amount} {item.est_price.currency.lower()}"
+        for item in others
+    )
+    by_reason: dict[str, list[str]] = {}
+    for item in order_set.rejected:
+        by_reason.setdefault(item.reason, []).append(item.ticker)
+    rejected = "; ".join(
+        f"{reason}={sorted(tickers)}" for reason, tickers in sorted(by_reason.items())
+    )
+    return [
+        f"Other orders approved in PM run {order_set.run_id} "
+        f"(count={len(others)}): {approved or 'none'}",
+        f"Rejected in PM run {order_set.run_id} by reason "
+        f"(count={len(order_set.rejected)}): {rejected or 'none'}",
+    ]
+
+
+def calendar_lines(
+    market: MarketData | None, regime: RegimeContext | None, ticker: str
+) -> list[str]:
+    """Render the VIX reading's status and the earnings calendar's horizon."""
+    if regime is None:
+        vix = "VIX reading: unavailable (no RegimeContext linked to MarketData)."
+    else:
+        vix = (
+            f"VIX reading: vix_status={regime.vix_status}; "
+            f"vix_as_of={regime.vix_as_of or 'n/a'}; "
+            f"regime_as_of={regime.as_of.date()}"
+        )
+    return [vix, _earnings_line(market, ticker)]
+
+
+def _earnings_line(market: MarketData | None, ticker: str) -> str:
+    if market is None:
+        return "Earnings calendar: unavailable (no MarketData linked to this run)."
+    horizon = market.earnings_horizon_days
+    if horizon is None:
+        return "Earnings calendar: earnings_horizon_days=n/a (no coverage recorded)."
+    date = market.earnings.get(ticker)
+    found = f"next_earnings={date}" if date else "no date for this ticker in it"
+    return f"Earnings calendar: earnings_horizon_days={horizon}; {ticker}: {found}."
diff --git a/agents/deliberator/context_book.py b/agents/deliberator/context_book.py
new file mode 100644
index 00000000..e146337d
--- /dev/null
+++ b/agents/deliberator/context_book.py
@@ -0,0 +1,152 @@
+"""The broker book and the ticker's past fills, for deliberation evidence.
+
+Agent: deliberator
+Role: render the broker snapshot recorded for the run and the debated ticker's
+      fills known before the PM run, each value with its unit (DLIB-OUT-10).
+External I/O: none (reads the injected GraphStore).
+"""
+
+from __future__ import annotations
+
+from collections.abc import Mapping
+from typing import TYPE_CHECKING
+
+if TYPE_CHECKING:
+    from collections.abc import Iterable
+
+    from kernel import GraphStore, Node
+
+SNAPSHOT_LABEL = "BrokerPositionSnapshot"
+FILL_LABEL = "Fill"
+FILLED = "filled"
+
+
+def book_lines(graph: GraphStore, run_id: str | None, ticker: str) -> list[str]:
+    """Render the latest broker snapshot recorded under ``run_id``."""
+    if run_id is None:
+        return ["Broker book: unavailable; no MarketData lineage names the run."]
+    snapshot = _latest(
+        node
+        for node in graph.list_nodes(SNAPSHOT_LABEL)
+        if node.props.get("run_id") == run_id
+    )
+    if snapshot is None:
+        return [f"Broker book: unavailable; no {SNAPSHOT_LABEL} recorded for {run_id}."]
+    props = snapshot.props
+    holdings = [item for item in props.get("holdings", ()) if isinstance(item, Mapping)]
+    equity = props.get("account_equity_cents")
+    return [
+        _account_line(run_id, props, holdings),
+        "Holdings in that book (ticker: quantity_shares, market_value_usd, "
+        "unrealized_pnl_usd, weight_of_equity_pct): "
+        + ("; ".join(_holding(item, equity) for item in holdings) or "none"),
+        _ticker_line(ticker, holdings),
+    ]
+
+
+def fill_lines(graph: GraphStore, ticker: str, cutoff: object) -> list[str]:
+    """Render the ticker's fills the graph recorded as filled before ``cutoff``."""
+    if not isinstance(cutoff, str) or not cutoff:
+        return [f"Past fills in {ticker}: unavailable; no created_at on the PM run."]
+    fills = sorted(
+        (
+            node
+            for node in graph.list_nodes(FILL_LABEL)
+            if node.props.get("ticker") == ticker
+            and node.props.get("broker_status") == FILLED
+            and not node.props.get("drop_reason")
+            and str(node.props.get("broker_status_refreshed_at", "")) < cutoff
+        ),
+        key=lambda node: (str(node.props["broker_status_refreshed_at"]), node.key),
+    )
+    pnls = [cents for node in fills if (cents := _pnl(node)) is not None]
+    head = (
+        f"Past fills in {ticker} recorded as filled before this PM run "
+        f"(fills={len(fills)}; sells_with_realized_pnl={len(pnls)}; "
+        f"realized_pnl_usd_total={_signed(sum(pnls))}): "
+    )
+    return [head + ("; ".join(_fill(node) for node in fills) or "none")]
+
+
+def _account_line(
+    run_id: str, props: Mapping[str, object], holdings: list[Mapping[str, object]]
+) -> str:
+    status = props.get("account_status")
+    line = (
+        f"Broker book recorded for run {run_id} at {props.get('created_at', 'n/a')}: "
+        f"account_status={status}"
+    )
+    if status != "fresh":
+        reason = props.get("account_stale_reason") or props.get("stale_reason")
+        return f"{line}; account_stale_reason={reason}; holding_count={len(holdings)}"
+    deployed = sum(_int(item, "market_value_cents") for item in holdings)
+    return (
+        f"{line}; account_equity_usd={_usd(props.get('account_equity_cents'))}; "
+        f"account_cash_usd={_usd(props.get('account_cash_cents'))}; "
+        f"account_buying_power_usd={_usd(props.get('account_buying_power_cents'))}; "
+        f"holding_count={len(holdings)}; holdings_market_value_usd={_usd(deployed)}"
+    )
+
+
+def _ticker_line(ticker: str, holdings: list[Mapping[str, object]]) -> str:
+    held = next((item for item in holdings if item.get("ticker") == ticker), None)
+    if held is None:
+        return f"{ticker} in that book: not held."
+    quantity = _int(held, "quantity")
+    entry = _int(held, "avg_entry_cents")
+    value = _int(held, "market_value_cents")
+    return (
+        f"{ticker} in that book: quantity_shares={quantity}; "
+        f"avg_entry_usd={_usd(entry)}; market_value_usd={_usd(value)}; "
+        f"unrealized_pnl_usd={_signed(value - quantity * entry)}."
+    )
+
+
+def _holding(item: Mapping[str, object], equity: object) -> str:
+    quantity = _int(item, "quantity")
+    value = _int(item, "market_value_cents")
+    unrealized = value - quantity * _int(item, "avg_entry_cents")
+    weight = (
+        f"{value / equity:.2%}" if isinstance(equity, int) and equity > 0 else "n/a"
+    )
+    return (
+        f"{item.get('ticker')}: {quantity}, {_usd(value)}, {_signed(unrealized)}, "
+        f"{weight}"
+    )
+
+
+def _fill(node: Node) -> str:
+    props = node.props
+    day = str(props["broker_status_refreshed_at"])[:10]
+    text = (
+        f"recorded {day}: {props.get('side')} {props.get('quantity')} shares @ "
+        f"{_usd(props.get('broker_price_cents', props.get('price_cents')))} usd"
+    )
+    pnl = _pnl(node)
+    return text if pnl is None else f"{text} realized_pnl_usd={_signed(pnl)}"
+
+
+def _pnl(node: Node) -> int | None:
+    value = node.props.get("realized_pnl_cents")
+    if "pnl_invalidated_at" in node.props or isinstance(value, bool):
+        return None
+    return value if isinstance(value, int) else None
+
+
+def _latest(nodes: Iterable[Node]) -> Node | None:
+    return max(
+        nodes, key=lambda node: str(node.props.get("created_at", "")), default=None
+    )
+
+
+def _int(item: Mapping[str, object], key: str) -> int:
+    value = item.get(key, 0)
+    return value if isinstance(value, int) and not isinstance(value, bool) else 0
+
+
+def _usd(cents: object) -> str:
+    return f"{cents / 100:.2f}" if isinstance(cents, int) else "n/a"
+
+
+def _signed(cents: int) -> str:
+    return f"{cents / 100:+.2f}"
diff --git a/agents/deliberator/laws/laws.md b/agents/deliberator/laws/laws.md
index 22ba8999..2d5d7d2b 100644
--- a/agents/deliberator/laws/laws.md
+++ b/agents/deliberator/laws/laws.md
@@ -1,6 +1,6 @@
 # `Deliberator` -- Laws

-**Prefix:** `DLIB` · **status:** LOCKED v1.19 · **Owner:** Yury Gurevich
+**Prefix:** `DLIB` · **status:** LOCKED v1.20 · **Owner:** Yury Gurevich

 > Adversarially review PM-approved orders with a bounded proponent/opponent debate
 > and a manager verdict before execution, subtracting unsafe orders only when the
@@ -78,6 +78,16 @@ ADR-0020; declaring is not proving, so every clause starts gray.
   distinguishes this order: a design property true of every order cannot decide
   the ruling unless this order's own case relies on it. Its examples demonstrate
   each of `uphold`, `revise` and `overturn`.
++ **DLIB-OUT-10** -- Each debated order's evidence packet also states, each value
+  with its unit: the order's decision ATR and position identity, with the meanings
+  its contract gives them; the VIX reading's status and date, and the earnings
+  calendar's horizon with the ticker's date in it; the latest broker book recorded
+  for the run its market data belongs to (the account's figures when fresh, every
+  holding, and whether the ticker is held); every other order the PM run approved
+  and every ticker it rejected, by reason; and the ticker's fills the graph
+  recorded as filled before the PM run, with their realised P&L. These lines come
+  before the score arithmetic, and a fact that cannot be read is one line saying
+  why.

 ## Prohibitions (`NEV`)

@@ -179,8 +189,8 @@ ADR-0020; declaring is not proving, so every clause starts gray.

 ## Dependencies (`DEP`)

-+ **DLIB-DEP-01** -- `DEP-POSTGRES` for reading PM lineage and writing audit
-  graph nodes.
++ **DLIB-DEP-01** -- `DEP-POSTGRES` for reading PM lineage, the run's broker
+  book and the debated ticker's fills, and writing audit graph nodes.
 + **DLIB-DEP-02** -- `DEP-BUS` for manager-to-peer request/reply.
 + **DLIB-DEP-03** -- `DEP-LLM` for external model calls and fail-open behaviour.
 + **DLIB-DEP-04** -- `DEP-CONFIG` for role, round, model, and credential settings.
@@ -375,3 +385,11 @@ ADR-0020; declaring is not proving, so every clause starts gray.
   stops rendering the disclosure-only reward-to-risk ratio as a passed gate, which
   `DLIB-NEV-08` forbade and its test could not see (DRIFT-118). One clause added
   and proven: 35 / 66 -> 36 / 67.
++ v1.20 -- S303 / DL-340 (2026-12-06). Adds and proves `DLIB-OUT-10`: the packet
+  states the facts computed before the debate and withheld until now (work-queue
+  98, DL-250 amendments 3 and 4): the book, the batch, the ticker's past fills,
+  the order's ATR and position identity, the VIX reading's status and the earnings
+  horizon. The boundary line that said the packet holds none of them is replaced.
+  `DLIB-DEP-01`'s text names the two new reads (still unproven). The barrier
+  forecast stays out (work-queue 99). One clause added and proven: 36 / 67 ->
+  37 / 68.
diff --git a/agents/deliberator/laws/test-plan.md b/agents/deliberator/laws/test-plan.md
index 3c01cc3c..45e0ca1e 100644
--- a/agents/deliberator/laws/test-plan.md
+++ b/agents/deliberator/laws/test-plan.md
@@ -1,6 +1,6 @@
 # Deliberator Law Test Plan

-**Prefix:** `DLIB` · **status:** LOCKED v1.19 · **aligned with:** laws.md LOCKED v1.19
+**Prefix:** `DLIB` · **status:** LOCKED v1.20 · **aligned with:** laws.md LOCKED v1.20

 Every clause starts gray in S153. Rows are present so no new law is invisible.

@@ -25,6 +25,7 @@ Every clause starts gray in S153. Rows are present so no new law is invisible.
 | DLIB-OUT-07 | Each debated order's record carries the decision and the evidence packet the roles were given. | functional | `test_guided_record.py::test_the_record_keeps_every_reading_and_the_packet_it_read`; `tests/test_guided_record_compat.py::test_every_reader_reads_an_old_record_as_it_reads_a_new_one` | 🟩 |
 | DLIB-OUT-08 | New arithmetic records add the rule, order numbers and regime rule only when reproduced from recorded values; otherwise one reason is withheld; old records add nothing. | nine whole blocks + unchanged prefix + old packets + first-failure guards + real scoring | `tests/test_score_arithmetic.py::test_nine_orders_render_the_measured_text`; `tests/test_score_arithmetic.py::test_arithmetic_is_appended_without_changing_an_earlier_line`; `tests/test_score_arithmetic.py::test_old_and_missing_recommendations_keep_the_main_packet`; `tests/test_score_arithmetic_guards.py::test_each_failed_condition_withholds_one_line`; `tests/test_score_arithmetic_guards.py::test_first_failed_condition_wins_and_old_records_add_nothing`; `tests/test_score_arithmetic_guards.py::test_small_unrounded_differences_are_within_the_tolerance`; `tests/test_score_arithmetic_guards.py::test_partial_lineage_withholds_without_moving_existing_lines` | 🟩 |
 | DLIB-OUT-09 | The judge's champion prompt rules on what distinguishes this order; a shared design property cannot decide it unless this order's own case relies on it; its examples demonstrate each ruling. | functional | `tests/test_judge_rules_on_the_order.py::test_the_judge_is_told_to_rule_on_this_order`; `tests/test_judge_rules_on_the_order.py::test_every_ruling_is_demonstrated`; `tests/test_judge_rules_on_the_order.py::test_each_contrast_case_shows_its_ruling` | 🟩 |
+| DLIB-OUT-10 | The packet states the order's ATR and position identity with their contract meanings, the VIX status and the earnings horizon, the run's latest broker book, the batch's other orders and rejections, and the ticker's fills recorded before the PM run; before the arithmetic; an unreadable fact is one line saying why. | functional, every limb and every unavailable branch | `tests/test_veto_context_book.py::test_the_runs_latest_book_is_rendered_with_every_holding`; `tests/test_veto_context_book.py::test_a_stale_account_states_its_reason_and_no_figures`; `tests/test_veto_context_book.py::test_a_missing_book_says_why`; `tests/test_veto_context_book.py::test_only_fills_recorded_as_filled_before_the_pm_run_are_rendered`; `tests/test_veto_context_book.py::test_fills_without_a_pm_time_are_unavailable`; `tests/test_veto_context_batch.py::test_the_batch_lists_every_other_order_and_every_rejection`; `tests/test_veto_context_batch.py::test_order_facts_carry_the_contracts_own_meanings`; `tests/test_veto_context_batch.py::test_the_vix_status_and_earnings_horizon_are_stated`; `tests/test_veto_context_batch.py::test_the_block_sits_before_the_arithmetic_and_the_boundary_names_it`; `tests/test_score_arithmetic.py::test_old_and_missing_recommendations_keep_the_main_packet` | 🟩 |
 | DLIB-NEV-01 | Never originates an order. | functional | _tbd_ | ⬜ |
 | DLIB-NEV-02 | Never resizes an order. | functional | _tbd_ | ⬜ |
 | DLIB-NEV-03 | Never talks to broker. | functional | _tbd_ | ⬜ |
diff --git a/agents/deliberator/prompt_recipe.py b/agents/deliberator/prompt_recipe.py
index f0f6337d..f74e8bf9 100644
--- a/agents/deliberator/prompt_recipe.py
+++ b/agents/deliberator/prompt_recipe.py
@@ -34,6 +34,8 @@ import dspy  # type: ignore[import-untyped]
 from agents.deliberator import (
     context,
     context_arithmetic,
+    context_batch,
+    context_book,
     context_market,
     context_pm,
     context_stop,
@@ -53,7 +55,7 @@ from kernel.prompt_recipe import recipe_digest

 #: Every module whose source can change the text of a deliberation prompt.
 #: `kernel.deliberation` renders the judge's turn and `kernel.deliberation_prompts`
-#: holds the champion role prompts; the six `context*` modules build the
+#: holds the champion role prompts; the eight `context*` modules build the
 #: CONTEXT / EVIDENCE block interpolated into it. S246's debaters are asked
 #: through `guided_turn` and DSPy's program/engine; the installed DSPy version
 #: is part of this recipe. `kernel.deliberation_guided_render` and
@@ -61,6 +63,8 @@ from kernel.prompt_recipe import recipe_digest
 PROMPT_MODULES = (
     context,
     context_arithmetic,
+    context_batch,
+    context_book,
     context_market,
     context_pm,
     context_stop,
diff --git a/docs/laws/INDEX.md b/docs/laws/INDEX.md
index 5e2ecef0..e964710b 100644
--- a/docs/laws/INDEX.md
+++ b/docs/laws/INDEX.md
@@ -42,7 +42,7 @@ Each agent's law files live at `agents/<name>/laws/`:
 | analyst | ✅ LOCKED v1.12 (S284, DL-308) | 31 / 54 | S284 (DL-308) adds and proves `ANLZ-OUT-11`: the lexicon sentiment pillar scores only headlines that name the ticker's company. S279 (DL-302) adds and proves `ANLZ-PERF-02`: the held-stop read shares one lazy Fill read across the book and retains each lineage width; no decision changes. S259 (DL-276) reconciles `PARAM` only: the bounds of `scaled_stop_atr_multiplier` follow the code, no clause changes; S255 (DL-269) adds and proves `ANLZ-OUT-10`: each scored recommendation records its constants and actual mean order; S253 adds and proves `ANLZ-IN-05` (a candidate under `required_history_bars` is scored; only fewer than `min_history_bars` rejects; DRIFT-096); S251 adds and proves `ANLZ-OUT-09` (the held-position stop check; DRIFT-074) and names the graph-pull trigger in `ANLZ-TRG-02` (DRIFT-086); DL-203 reconciles `PARAM` only; S211 adds and proves `ANLZ-OBS-06` for decision-time favourable-excursion target evidence and missing-estimate rejection; S205 rewrites `ANLZ-TYP-01` into required fields without moving the count; S198 declares and proves `ANLZ-OBS-05`; S156 citation check plus S186's `ANLZ-OBS-04`; counters are clauses proven / clauses declared; S204 gives every clause a row and makes rowless clauses a hard gate |
 | scanner | ✅ LOCKED v1.5 (S259, DL-276) | 18 / 41 | S259 (DL-276) reconciles `PARAM` only: the upper bound of `min_average_volume` follows the code, no clause changes; S251 names the graph-pull trigger in `SCAN-TRG-02` (DRIFT-085) and narrows `SCAN-TYP-01`'s version sentence (DRIFT-060); DL-203 reconciles `PARAM` only; S205 rewrites `SCAN-TYP-01` into required fields and closes DRIFT-047 without moving the count; S183's `SCAN-OUT-06`/`SCAN-OUT-07`; counters are clauses proven / clauses declared; S204 gives every clause a row and makes rowless clauses a hard gate |
 | portfolio_manager | ✅ LOCKED v1 (S70), amended **v1.12** (S259, DL-276) | 33 / 51 | S259 (DL-276) reconciles `PARAM` only: the bounds of six rows follow the code, no clause changes; S251 narrows `PM-OBS-01`/`PM-OUT-06`/`PM-STA-04` (no PM snapshot; DRIFT-039), `PM-OBS-04` (per candidate; DRIFT-065), uses emitted strings in `PM-OUT-03` (DRIFT-037), names graph-pull in `PM-TRG-02` (DRIFT-086), narrows `PM-TYP-03`'s version sentence (DRIFT-060); files DRIFT-098; S240 adds and proves `PM-IN-05`: held names weighed once per ticker at the run's own snapshot marks, a resumed run at the snapshot of the run it resumes (DRIFT-079 closed); DL-203 reconciles `PARAM` only; S220 amends and re-proves `PM-NEV-08` / `PM-OBS-03`: correlated issuers contribute on the ADR-0030 `0.50..0.90` ramp and gate detail renders applied weights; S211 adds and proves `PM-OBS-05`: reward-risk compares measured target evidence against stop risk and can reject measured upside below measured downside at the configured floor; S210 amends `PM-NEV-06`/`PM-NEV-08`/`PM-NEV-09` so concentration ratios use deployed capital and deployment-floor evidence is explicit without moving the count; S208 declares and proves `PM-OBS-04`; S197 declared and proved `PM-OBS-03`; S184 made PM-NEV-07/08/09 green and closed the v1.3 widened PM-NEV-06 and PM-TYP-03 rows; S204 gives every clause a row and makes rowless clauses a hard gate |
-| deliberator | ✅ LOCKED v1.19 (S291, DL-326) | 36 / 67 | S291 (DL-326) adds and proves DLIB-OUT-09, the judge rules on what distinguishes the order, and corrects DRIFT-118. S277 (DL-289 amendment 4) adds and proves DLIB-FAIL-05, refusal-only sticky switching with one model-attributed row per attempt; re-proves DLIB-FAIL-01, DLIB-OUT-02 (always-written llm_switches) and DLIB-DEP-05 (handed-over fallback construction). S276 (DL-289 amendment 1) adds and proves DLIB-DEP-05 and DLIB-NEV-11; amended DLIB-OUT-02 re-proven for the models that answered; effort defaults to empty. Before that S257 (DL-274) reconciles `PARAM` only: `max_tokens` defaults to 16,384 with the same upper bound and `request_timeout_seconds` may reach 300, no clause changes; S256 (DL-272) adds and proves `DLIB-IDM-04` (settle-on-take and visible reply faults), `DLIB-OBS-08` (every completion, including a repeat, is its own row), and proves spend attribution `DLIB-OBS-02`; S255 (DL-269) adds and proves `DLIB-OUT-08`: recorded arithmetic reproduces before rendering, with first-failure withholding and old-packet parity; DRIFT-102/103 corrected; S254 / ADR-0032 adds and proves `DLIB-NEV-10`: prompt libraries reach vendors only through the agent's own client; before that S252 / DL-261: `DLIB-TRG-01` now proven for the key-and-edge candidate bound and order-property filter, 27 / 59. S246 adds and proves `DLIB-OUT-06` (each debater turn records its guided reasoning exactly as written, or why it could not be read, never failing the turn or the order) and `DLIB-OUT-07` (each debated order's record carries its decision and evidence packet), and amends `DLIB-TYP-01`; S245 adds and proves `DLIB-NEV-09` (every fact a role prompt states about our code is pinned to that code; the false calendar-day staleness fact removed, DRIFT-092); DL-203 reconciles `PARAM` only; S222 moves the vendor adapters to `kernel/` and proves `DLIB-SEC-02` key containment; S214 narrows `vetoed_tickers` to `overturn` verdicts only, routes unreadable judge answers through loud fail-open, and proves `DLIB-OUT-04`; S206 adds and proves `DLIB-NEV-08`; S205 rewrites and proves `DLIB-TYP-01`; S200 adds `DLIB-OBS-07` and turns `DLIB-IDM-02` green by hashing the system prompt too; S199 adds `DLIB-OBS-05`/`DLIB-OBS-06`; S172 proves concurrent-order record order and pending-reply handling; S194 added `DLIB-OBS-04`; S189 added stop-reason audit evidence; S167 added `DLIB-OBS-03` proof |
+| deliberator | ✅ LOCKED v1.20 (S303, DL-340) | 37 / 68 | S303 (DL-340) adds and proves DLIB-OUT-10, the packet states the book, the batch, the ticker's past fills, the order's ATR and position identity, the VIX status and the earnings horizon (work-queue 98). S291 (DL-326) adds and proves DLIB-OUT-09, the judge rules on what distinguishes the order, and corrects DRIFT-118. S277 (DL-289 amendment 4) adds and proves DLIB-FAIL-05, refusal-only sticky switching with one model-attributed row per attempt; re-proves DLIB-FAIL-01, DLIB-OUT-02 (always-written llm_switches) and DLIB-DEP-05 (handed-over fallback construction). S276 (DL-289 amendment 1) adds and proves DLIB-DEP-05 and DLIB-NEV-11; amended DLIB-OUT-02 re-proven for the models that answered; effort defaults to empty. Before that S257 (DL-274) reconciles `PARAM` only: `max_tokens` defaults to 16,384 with the same upper bound and `request_timeout_seconds` may reach 300, no clause changes; S256 (DL-272) adds and proves `DLIB-IDM-04` (settle-on-take and visible reply faults), `DLIB-OBS-08` (every completion, including a repeat, is its own row), and proves spend attribution `DLIB-OBS-02`; S255 (DL-269) adds and proves `DLIB-OUT-08`: recorded arithmetic reproduces before rendering, with first-failure withholding and old-packet parity; DRIFT-102/103 corrected; S254 / ADR-0032 adds and proves `DLIB-NEV-10`: prompt libraries reach vendors only through the agent's own client; before that S252 / DL-261: `DLIB-TRG-01` now proven for the key-and-edge candidate bound and order-property filter, 27 / 59. S246 adds and proves `DLIB-OUT-06` (each debater turn records its guided reasoning exactly as written, or why it could not be read, never failing the turn or the order) and `DLIB-OUT-07` (each debated order's record carries its decision and evidence packet), and amends `DLIB-TYP-01`; S245 adds and proves `DLIB-NEV-09` (every fact a role prompt states about our code is pinned to that code; the false calendar-day staleness fact removed, DRIFT-092); DL-203 reconciles `PARAM` only; S222 moves the vendor adapters to `kernel/` and proves `DLIB-SEC-02` key containment; S214 narrows `vetoed_tickers` to `overturn` verdicts only, routes unreadable judge answers through loud fail-open, and proves `DLIB-OUT-04`; S206 adds and proves `DLIB-NEV-08`; S205 rewrites and proves `DLIB-TYP-01`; S200 adds `DLIB-OBS-07` and turns `DLIB-IDM-02` green by hashing the system prompt too; S199 adds `DLIB-OBS-05`/`DLIB-OBS-06`; S172 proves concurrent-order record order and pending-reply handling; S194 added `DLIB-OBS-04`; S189 added stop-reason audit evidence; S167 added `DLIB-OBS-03` proof |
 | execution | ✅ LOCKED **v1.16** (S283, DL-306) | 45 / 70 | S283 (DL-306) adds and proves `EXEC-OBS-08` (no broker read is cut at a page limit; run-start reconciliation reads every order the graph waits on, by id where no listing shows it) and `EXEC-PERF-03` (a run-start broker read is bounded by the book), with PARAM row `broker_recent_order_days`. S280 (DL-303) amends and proves `EXEC-OUT-07` (an order the broker ended after filling part of it is a fill of that part, its rest told once) and adds and proves `EXEC-TYP-04` (`Fill.broker_filled_quantity`, read by every reader of an executed size); `EXEC-OBS-06` matches on the filled quantity. S279 (DL-302) adds and proves `EXEC-PERF-02`: the drop sweep reads each label once, sees written drops and contains one failed-read fault; the stop plan shares one lazy Fill read; no decision changes. S258 (DL-276) reconciles `PARAM` only: the bounds of `slippage_bps`, `min_promotion_runs`, `min_approval_rate` and `alpaca_timeout` follow the code, no clause changes; S252 / DL-261: `EXEC-TRG-07` bounds sync requests; new proven `EXEC-TRG-08` names graph-pull submit and its candidate/grace rule; DRIFT-100 corrected, 40 / 66. S251 adds and proves `EXEC-IDN-04` (the divergence-family Flag exception, `owns_graph` widened; DRIFT-094), names the contract's fields in `EXEC-OUT-01/02/04/05` (DRIFT-061) and narrows `EXEC-TYP-03`'s version sentence (DRIFT-060); S248 adds/proves `EXEC-OBS-07`: a broker-position divergence is flagged per episode, `critical` only when it survived a run, whatever the ticker's history; S230 adds/proves `EXEC-OBS-06`: the broker stop is the PM-decided stop, read through the shared resolver, and a mismatched live stop is replaced in place with `replaced_at`/`replaces` markers; S227 adds/proves `EXEC-NEV-07`: degraded `RunRequest`s hold buys without deliberation wait while exits and protective stops continue; DL-203 reconciles `PARAM` only; S209 amends `EXEC-OBS-05` so the stale-order sweep compares stop identity, not liveness views, without moving the count; S205 rewrites `EXEC-TYP-03` into required fields and records DRIFT-060/DRIFT-061; S190 adds/proves `EXEC-OBS-05`, the missing `EXEC-OBS-03` liveness limb, and `EXEC-STA-05`; counters are clauses proven / clauses declared; S204 gives every clause a row and makes rowless clauses a hard gate |
 | monitor | ✅ LOCKED v1.4 (S279, DL-302) | 22 / 47 | S279 (DL-302) adds and proves `MON-PERF-03`: the end-of-run evaluation shares one lazy Fill read across the book and retains each decided width; no decision changes. S252 / DL-261: `MON-TRG-02` bounds both work kinds, sync from requests and their linked snapshot; DRIFT-097 corrected, 21 / 46 unchanged. S251 names the graph-pull triggers in `MON-TRG-02` (DRIFT-086) and files DRIFT-097 for the unbounded sync poll; S205 rewrites and proves `MON-TYP-01`; counters are clauses proven / clauses declared; S204 gives every clause a row and makes rowless clauses a hard gate |
 | reporter | ✅ LOCKED v1.5 (S253, DL-262, DL-263) | 26 / 43 | S253 rewrites `RPT-OUT-02` (book counts from the broker's fills in the run's window, outcomes since the inception; DRIFT-099), amends `RPT-IN-01` and `RPT-NEV-03` (DRIFT-101), and adds and proves `RPT-IDM-04`; S251 names the run's own benchmark lineage in `RPT-OUT-07` (DRIFT-087) and the graph-pull trigger in `RPT-TRG-02` (DRIFT-086); v1.3 (DL-224) latest-per-date snapshot; S226 adds benchmark-relative `performance_metrics`, as-of bounded graph reads, contained performance failure, and backward-compatible snapshots; S205 rewrites `RPT-TYP-01`; S156 removed orphan `RPT-OBS-03`; S204 gives every clause a row and makes rowless clauses a hard gate |
diff --git a/docs/laws/ledger.md b/docs/laws/ledger.md
index 6abad822..28a9024e 100644
--- a/docs/laws/ledger.md
+++ b/docs/laws/ledger.md
@@ -40,7 +40,7 @@ and torn down to zero. Historical Neo4j rows remain valid evidence for the pre-S
 | analyst | ✅ v1.12 (LOCKED) | 31 / 54 | 🟨 partial — **31 of 54 clauses proven** after S284 (DL-308) adds and proves `ANLZ-OUT-11`: the lexicon sentiment pillar scores only headlines that name the ticker's company, no pillar below two; before that S279 (DL-302) adds and proves `ANLZ-PERF-02`: the held-stop read shares one lazy Fill read across the book and retains each lineage width, no decision changes; before that S259 (DL-276) reconciles `PARAM` only (the bounds of `scaled_stop_atr_multiplier` follow the code; no clause moves) and S255 (DL-269) adds and proves `ANLZ-OUT-10`: each scored recommendation records its constants and actual mean order; before that S253 (DL-263) adds and proves `ANLZ-IN-05`: a candidate under `required_history_bars` is scored on the indicators its bars allow, each missing core indicator visible as `<metric>_missing_bars`, and only fewer than `min_history_bars` rejects (DRIFT-096); before that S251 (DL-260) adds and proves `ANLZ-OUT-09`: a held position's stop check reads the shared stop-width resolver, a close at or below the decided stop is a forced `stop` sell, a live broker stop owns the exit, an unreadable book is a fault (DRIFT-074); `ANLZ-TRG-02` names the graph-pull trigger (DRIFT-086); before that S211 adds and proves `ANLZ-OBS-06`: decision-time favourable-excursion target evidence is measured from prior settled windows, serialized, and missing evidence rejects instead of falling back to a constant target; S205 rewrites `ANLZ-TYP-01` into required fields without moving the count; S198 adds and proves `ANLZ-OBS-05`; S186 adds and proves `ANLZ-OBS-04`; S204 gives every clause a row and promotes missing rows to a hard gate · S152 declared 3 new clauses (43→46) · S169-sweep demoted `ANLZ-OBS-01` |
 | forecaster | ✅ v1.14 (LOCKED) | 30 / 57 | 🟨 partial — **30 of 57 clauses proven**; S292 (work-queue 142, DRIFT-117) amends `FORE-IDN-01` to say the return leg scores with the injected model or the fixed fake and a return `Model` node names the scorer, a partial proof, count unchanged; before that, the forecaster image chore (work-queue 141 A, DRIFT-116) amends `FORE-IDN-01` and `FORE-PERF-01` to say the sentiment leg scores with the injected model or the neutral fake and FinBERT is an offline research scorer, with partial proofs on both (the image installs the `barrier` extra only; a sentiment `Model` node names the scorer); before that, after S288 (DL-312): each claim states its return and its settlement what happened (`FORE-OUT-11`), the scorecard's return scores (`FORE-OUT-12`), both new and green; before that, 28 / 55 after S286 (DL-310): a barrier claim on every held name (`FORE-OUT-09`, `FORE-OUT-10`, `FORE-PERF-04` new and green); before that, 25 / 52 after S252 (DL-261): `FORE-TRG-01` bounds both current-run finders before props are read; local calls stay unbounded; 25 / 52 unchanged; v1.9 (S251, DL-260) names the four legs in `FORE-IDN-01`, one recorded node per prediction in `FORE-OBS-01` (DRIFT-081) and the three shadow scorecards in `FORE-IDM-03` (DRIFT-083), all still gray, count unchanged; v1.8 (S243, DL-247) amends and re-proves `FORE-FAIL-04`: a designed "no claim" records a `warning`, a missing or broken input an `error` (DRIFT-089), count unchanged; after S241 (DL-243) adds and proves `FORE-OUT-08` (each claim settled once by EXP-018's rule from a provider-written `MarketData`; `barrier_scorecard` over EXP-018's fixed climatology), `FORE-IDM-05` (settled once, one pass per run) and `FORE-FAIL-05` (void with a named reason, never a false outcome), and amends and re-proves `FORE-IDN-02`/`TRG-01`/`OUT-03`; v1.6 (S239, DL-241 D10) re-words `FORE-IN-07`/`TRG-01`/`OUT-07`/`IDM-04`/`FAIL-04`/`NEV-04` for the provider-written history, count unchanged; before that the S239 follow-up amends and re-proves `FORE-TRG-01`/`FORE-TRG-02` (the deployed graph-pull loop fires `forecast_barrier` only; count unchanged); S239 amends `FORE-IDN-02` and adds `FORE-IN-07`, `FORE-OUT-07`, `FORE-IDM-04`, `FORE-FAIL-04` (the barrier claim), each proven; 27 have a gray row |
 | portfolio_manager | ✅ v1 (LOCKED, amended **v1.12**) | 33 / 51 | 🟨 partial — **33 of 51 clauses proven** after S259 (DL-276) reconciles `PARAM` only (the bounds of six rows follow the code; no clause moves) and S251 (DL-260) narrows `PM-OBS-01`/`PM-OUT-06`/`PM-STA-04` to what `PMRun` and `OrderIntentResult` carry (the `portfolio_state_snapshot` promise withdrawn, DRIFT-039; `PM-STA-04` now green), makes `PM-OBS-04` per candidate (DRIFT-065), uses the emitted reason strings in `PM-OUT-03` (DRIFT-037), names the graph-pull trigger in `PM-TRG-02` (DRIFT-086) and narrows `PM-TYP-03`'s version sentence (DRIFT-060); DRIFT-098 filed for `PM-OUT-01`/`PM-TYP-03`; before that S240 adds and proves `PM-IN-05`: a run weighs each held ticker once at its own snapshot mark (adoption mark, then cost, as fallbacks) and a resumed run reads the snapshot of the run it resumes, closing DRIFT-079; `PM-IDN-01` stays gray (current-state conjunct proven, the whole-purpose boundary proof still owed); S220 amends and re-proves `PM-NEV-08` / `PM-OBS-03`: correlated issuers contribute on the ADR-0030 `0.50..0.90` ramp and gate detail renders the applied weights; S211 adds and proves `PM-OBS-05`: reward-risk now compares measured target evidence against stop risk, varies across measured profiles, and rejects measured upside below measured downside at the configured floor; S210 amends `PM-NEV-06`/`PM-NEV-08`/`PM-NEV-09` so concentration ratios use deployed capital and deployment-floor evidence is explicit without moving the count; S208 declares and proves `PM-OBS-04`; S197 declared and proved `PM-OBS-03`; S184 made PM-NEV-07/08/09 green and closed the v1.3 widened PM-NEV-06 and PM-TYP-03 rows |
-| deliberator | ✅ v1.19 (LOCKED) | 36 / 67 | S291 (DL-326) adds and proves DLIB-OUT-09, the judge rules on what distinguishes the order, and corrects DRIFT-118. S277 (DL-289 amendment 4) adds and proves DLIB-FAIL-05, refusal-only sticky switching with one model-attributed row per attempt; re-proves DLIB-FAIL-01, DLIB-OUT-02 (always-written llm_switches) and DLIB-DEP-05 (handed-over fallback construction). S276 (DL-289 amendment 1) adds and proves DLIB-DEP-05 and DLIB-NEV-11; amended DLIB-OUT-02 re-proven for the models that answered; effort defaults to empty. 🟨 partial — **35 of 66 clauses proven** after S257 (DL-274) reconciles `PARAM` only (the output cap 16,384, the peer wait up to 300 seconds; no clause moves) and S256 (DL-272) adds and proves `DLIB-IDM-04` (settle-on-take and visible reply faults), `DLIB-OBS-08` (every completion is its own row), and proves spend attribution `DLIB-OBS-02`; S255 (DL-269) adds and proves `DLIB-OUT-08`: recorded arithmetic reproduces before rendering, with first-failure withholding and old-packet parity; DRIFT-102/103 corrected; before that S254 / ADR-0032: `DLIB-NEV-10` proves prompt libraries use only the agent's own client; before that S252 (DL-261): `DLIB-TRG-01` now proven for the key-and-edge candidate bound and order-property filter, 27 / 59; before that S246 (DL-252) adds and proves `DLIB-OUT-06` (each defender and challenger turn records its guided reasoning, readings then gaps before the argument, exactly as written or why it could not be read, and an unreadable one never fails the turn or the order) and `DLIB-OUT-07` (each debated order's record carries its decision and evidence packet), and amends `DLIB-TYP-01` (`DebateTurnRecord.reasoning`, `.reasoning_error`); before that S245 (DL-251) adds and proves `DLIB-NEV-09`: every fact the challenger and judge prompts state about our code is pinned by a test that reads that code, the false calendar-day staleness fact and the stale name-correlation example are gone (DRIFT-092), and the champions rebuild byte for byte from pack-side sources; before that S222 moves its vendor adapters to `kernel/` and proves `DLIB-SEC-02` with a key-containment sentinel; S214 narrows `vetoed_tickers` to `overturn` verdicts only, routes unreadable judge answers through loud fail-open, and proves `DLIB-OUT-04`; S206 adds and proves `DLIB-NEV-08`: rendered debate-context verdicts name their enforcing check and agent, while descriptive stop-target regime evidence has no verdict; S205 rewrites and proves `DLIB-TYP-01`; S200 adds `DLIB-OBS-07` and promotes `DLIB-IDM-02`; S199 adds `DLIB-OBS-05`/`DLIB-OBS-06`; S172 proves concurrent-order record order and pending-reply handling; S194 adds `DLIB-OBS-04`; S189 added stop-reason audit evidence; S167 proves queryable fail-open causes |
+| deliberator | ✅ v1.20 (LOCKED) | 37 / 68 | S303 (DL-340) adds and proves DLIB-OUT-10, the packet states the book, the batch, the ticker's past fills, the order's ATR and position identity, the VIX status and the earnings horizon (work-queue 98). S291 (DL-326) adds and proves DLIB-OUT-09, the judge rules on what distinguishes the order, and corrects DRIFT-118. S277 (DL-289 amendment 4) adds and proves DLIB-FAIL-05, refusal-only sticky switching with one model-attributed row per attempt; re-proves DLIB-FAIL-01, DLIB-OUT-02 (always-written llm_switches) and DLIB-DEP-05 (handed-over fallback construction). S276 (DL-289 amendment 1) adds and proves DLIB-DEP-05 and DLIB-NEV-11; amended DLIB-OUT-02 re-proven for the models that answered; effort defaults to empty. 🟨 partial — **35 of 66 clauses proven** after S257 (DL-274) reconciles `PARAM` only (the output cap 16,384, the peer wait up to 300 seconds; no clause moves) and S256 (DL-272) adds and proves `DLIB-IDM-04` (settle-on-take and visible reply faults), `DLIB-OBS-08` (every completion is its own row), and proves spend attribution `DLIB-OBS-02`; S255 (DL-269) adds and proves `DLIB-OUT-08`: recorded arithmetic reproduces before rendering, with first-failure withholding and old-packet parity; DRIFT-102/103 corrected; before that S254 / ADR-0032: `DLIB-NEV-10` proves prompt libraries use only the agent's own client; before that S252 (DL-261): `DLIB-TRG-01` now proven for the key-and-edge candidate bound and order-property filter, 27 / 59; before that S246 (DL-252) adds and proves `DLIB-OUT-06` (each defender and challenger turn records its guided reasoning, readings then gaps before the argument, exactly as written or why it could not be read, and an unreadable one never fails the turn or the order) and `DLIB-OUT-07` (each debated order's record carries its decision and evidence packet), and amends `DLIB-TYP-01` (`DebateTurnRecord.reasoning`, `.reasoning_error`); before that S245 (DL-251) adds and proves `DLIB-NEV-09`: every fact the challenger and judge prompts state about our code is pinned by a test that reads that code, the false calendar-day staleness fact and the stale name-correlation example are gone (DRIFT-092), and the champions rebuild byte for byte from pack-side sources; before that S222 moves its vendor adapters to `kernel/` and proves `DLIB-SEC-02` with a key-containment sentinel; S214 narrows `vetoed_tickers` to `overturn` verdicts only, routes unreadable judge answers through loud fail-open, and proves `DLIB-OUT-04`; S206 adds and proves `DLIB-NEV-08`: rendered debate-context verdicts name their enforcing check and agent, while descriptive stop-target regime evidence has no verdict; S205 rewrites and proves `DLIB-TYP-01`; S200 adds `DLIB-OBS-07` and promotes `DLIB-IDM-02`; S199 adds `DLIB-OBS-05`/`DLIB-OBS-06`; S172 proves concurrent-order record order and pending-reply handling; S194 adds `DLIB-OBS-04`; S189 added stop-reason audit evidence; S167 proves queryable fail-open causes |
 | execution | ✅ v1.16 (LOCKED) | 45 / 70 | 🟨 partial — **45 of 70 clauses proven** after S283 (DL-306) adds and proves `EXEC-OBS-08` (no broker read is cut at a page limit; run-start reconciliation reads every order the graph waits on, by id where no listing shows it) and `EXEC-PERF-03` (a run-start broker read is bounded by the book: open orders, the recent window, the waiting Fills), with PARAM row `broker_recent_order_days`; before that S280 (DL-303) amends and proves `EXEC-OUT-07` (a partly filled ended order is a fill of its part, its rest told once) and adds and proves `EXEC-TYP-04` (`Fill.broker_filled_quantity`, read by every reader of an executed size), `EXEC-OBS-06` matching on the filled quantity; before that S279 (DL-302) adds and proves `EXEC-PERF-02`: the drop sweep reads each label once, sees written drops and contains one failed-read fault, and the stop plan shares one lazy Fill read, no decision changes; before that S258 (DL-276) reconciles `PARAM` only (the bounds of four rows follow the code; no clause moves) and S252 (DL-261): `EXEC-TRG-07` bounds sync requests; new proven `EXEC-TRG-08` names graph-pull submit and its candidate/grace rule; DRIFT-100 corrected, 40 / 66; before that S251 (DL-260) adds and proves `EXEC-IDN-04`: execution writes divergence-family `Flag`/`FlagResolution` nodes and no others, both labels now in `owns_graph` as the one declared shared pair (DRIFT-094); `EXEC-OUT-01`/`-02`/`-04`/`-05` name the contract's fields (DRIFT-061); `EXEC-TYP-03`'s version sentence (DRIFT-060); before that S248 adds/proves `EXEC-OBS-07`: a broker-position divergence is flagged per episode (`warn` at first sight under a subject naming the first-sight snapshot, `critical` only if still present at the next run-start reconciliation, a new episode at `warn` whatever the ticker's history, one unresolved Flag per live divergence); S230 adds/proves `EXEC-OBS-06`: the broker stop's width comes through the shared stop-width resolver (PM lineage first, fallback only without it) and a live stop resting off its decided price is replaced in place, never cancelled and re-placed; S227 adds/proves `EXEC-NEV-07`: degraded `RunRequest`s hold buys without deliberation wait while exits and protective stops continue; S209 amends `EXEC-OBS-05` so the stale-order sweep compares stop identity, not liveness views, without moving the count; S205 rewrites `EXEC-TYP-03` into required fields and records DRIFT-060/DRIFT-061; S190 added/proved `EXEC-OBS-05`, the missing `EXEC-OBS-03` liveness limb, and `EXEC-STA-05`; S204 gives every clause a row and promotes missing rows to a hard gate |
 | monitor | ✅ v1.4 (LOCKED) | 22 / 47 | 🟨 partial — **22 of 47 clauses proven** after S279 (DL-302) adds and proves `MON-PERF-03`: the end-of-run evaluation shares one lazy Fill read across the book and retains each decided width, no decision changes; before that S252 (DL-261): `MON-TRG-02` bounds both work kinds, sync from requests and their linked snapshot; DRIFT-097 corrected, 21 / 46 unchanged; S251 (DL-260) names the graph-pull triggers in `MON-TRG-02` with the key-and-edge bound for `ExecutionRun` work only (DRIFT-086; the sync poll is DRIFT-097), count unchanged; after S205 rewrites and proves `MON-TYP-01`; S204 gives every clause a row and promotes missing rows to a hard gate |
 | reporter | ✅ v1.5 (LOCKED) | 26 / 43 | 🟨 partial — **26 of 43 clauses proven** after S253 (DL-262, DL-263) rewrites `RPT-OUT-02` (the book counts are the broker's filled `Fill`s in the run's window, the outcomes cumulative since the inception; DRIFT-099), amends `RPT-IN-01` and `RPT-NEV-03` (an undefined metric is absent; DRIFT-101), and adds and proves `RPT-IDM-04` (no fill refreshed after the run is read; a re-report reproduces the book); S251 (DL-260) says `RPT-OUT-07`'s benchmark is the run's own `MarketData` by lineage, a missing one `missing benchmark` (DRIFT-087), and names the graph-pull trigger in `RPT-TRG-02` (DRIFT-086), count unchanged; v1.3 (work-queue 88, DL-224) was never reflected here and is now; after S226 adds benchmark-relative performance metrics, as-of bounded graph reads, contained performance failure, and backward-compatible `performance_metrics`; S205 rewrites `RPT-TYP-01` into required fields; S204 gives every clause a row and promotes missing rows to a hard gate |
diff --git a/pyproject.toml b/pyproject.toml
index b14f0a5e..25ba2fbc 100644
--- a/pyproject.toml
+++ b/pyproject.toml
@@ -1,6 +1,6 @@
 [project]
 name = "trading-agents"
-version = "0.136.01"
+version = "0.137.00"
 description = "An operator-controlled, single-user, agent-based trading system. Domain logic lives only in agents; the kernel is plumbing; contracts are the shared boundary."
 requires-python = ">=3.13"
 dependencies = [
diff --git a/uv.lock b/uv.lock
index 1d25e07b..9723feaf 100644
--- a/uv.lock
+++ b/uv.lock
@@ -3715,7 +3715,7 @@ wheels = [

 [[package]]
 name = "trading-agents"
-version = "0.136.1"
+version = "0.137.0"
 source = { virtual = "." }
 dependencies = [
     { name = "cryptography" },
````

---

## Appendix C — the 23 breaks, as exact replacements

Each break replaces the first text with the second in the file named, once (⏎ marks a line break; a cell's leading spaces are part of the text, as the file has them); the named test must then fail. Restore with `git checkout -- <file>` before the next. The planner's script (`s303_breaks.py`, kit `wq98-2026-12-06/`) applies exactly these, byte for byte, and runs the named test after each.

| # | File | Replace | With | Must fail |
| --- | --- | --- | --- | --- |
| B1 | `agents/deliberator/context_book.py` | `if node.props.get("run_id") == run_id` | `if node.props.get("run_id") != run_id` | K1 |
| B2 | `agents/deliberator/context_book.py` | `    return max(` | `    return min(` | K1 |
| B3 | `agents/deliberator/context_book.py` | `            and node.props.get("broker_status") == FILLED` | nothing | K4 |
| B4 | `agents/deliberator/context_book.py` | `            and not node.props.get("drop_reason")` | nothing | K4 |
| B5 | `agents/deliberator/context_book.py` | `str(node.props.get("broker_status_refreshed_at", "")) < cutoff` | `bool(cutoff)` | K4 |
| B6 | `agents/deliberator/context_book.py` | `if node.props.get("ticker") == ticker` | `if node.props.get("ticker") != "-"` | K4 |
| B7 | `agents/deliberator/context_book.py` | `if "pnl_invalidated_at" in node.props or isinstance(value, bool):` | `if isinstance(value, bool):` | K4 |
| B8 | `agents/deliberator/context_book.py` | `if status != "fresh":` | `if status == "missing":` | K2 |
| B9 | `agents/deliberator/context_book.py` | `held = next((item for item in holdings if item.get("ticker") == ticker), None)` | `held = next((item for item in holdings if item.get("ticker") != ticker), None)` | K1 |
| B10 | `agents/deliberator/context_book.py` | `unrealized = value - quantity * _int(item, "avg_entry_cents")` | `unrealized = value` | K1 |
| B11 | `agents/deliberator/context_book.py` | `f"{value / equity:.2%}"` | `f"{equity / value:.2%}"` | K1 |
| B12 | `agents/deliberator/context_book.py` | `props.get('broker_price_cents', props.get('price_cents'))` | `props.get('price_cents')` | K4 |
| B13 | `agents/deliberator/context_batch.py` | `others = [item for item in order_set.approved if item != intent]` | `others = list(order_set.approved)` | T1 |
| B14 | `agents/deliberator/context_batch.py` | `f"{reason}={sorted(tickers)}"` | `f"{reason}={tickers}"` | T1 |
| B15 | `agents/deliberator/context_batch.py` | `({fields['position_ref'].description})` | `(the position)` | T2 |
| B16 | `agents/deliberator/context_batch.py` | `vix_as_of={regime.vix_as_of or 'n/a'}` | `vix_as_of={regime.as_of.date()}` | T3 |
| B17 | `agents/deliberator/context_batch.py` | `date = market.earnings.get(ticker)` | `date = None` | T3 |
| B18 | `agents/deliberator/context.py` | `            *fill_lines(graph, intent.ticker, pm_node.props.get("created_at")), ⏎             *arithmetic,` | `            *arithmetic, ⏎             *fill_lines(graph, intent.ticker, pm_node.props.get("created_at")),` | T4 |
| B19 | `agents/deliberator/context.py` | `"orders of this PM run and this ticker's past fills are rendered below, before "` | `"orders of this PM run are rendered below, before "` | V1 |
| B20 | `agents/deliberator/context.py` | `run_id = None if market_node is None else str(market_node.props["run_id"])` | `run_id = order_set.run_id` | K1 |
| B21 | `agents/deliberator/context.py` | `*fill_lines(graph, intent.ticker, pm_node.props.get("created_at")),` | `*fill_lines(graph, intent.ticker, "9999"),` | K4 |
| B22 | `agents/deliberator/context.py` | `_PORTFOLIO_BATCH_BOUNDARY, ⏎         SOURCE_VALUE_BOUNDARY,` | `SOURCE_VALUE_BOUNDARY,` | V1 |
| B23 | `agents/deliberator/prompt_recipe.py` | `PROMPT_MODULES = ( ⏎     context, ⏎     context_arithmetic, ⏎     context_batch, ⏎     context_book,` | `PROMPT_MODULES = ( ⏎     context, ⏎     context_arithmetic, ⏎     context_batch,` | R1 |

## Planner's verification — 2026-12-07

Kit OneDrive `wq98-2026-12-06/handback/`.

- **Blobs:** each of the 10 production files on `3278513a` equals `proto-s303` `cb9b562b`; only the five test files and two docs differ.
- **Breaks:** `s303_breaks.py` against the builder's tests: 23 of 23 red, each on its named test, the tree clean after (`breaks_builder_tests_3278513a.txt`).
- **The planner's tests in place:** the prototype's five test files in place of the builder's, run with `tests/test_prompt_recipe.py`: 21 passed on the builder's code; the builder's files restored after (`planner_tests_in_place_3278513a.txt`).
- **`make ci`:** exit 0, all 16 steps; 5,636 passed, 9 skipped (the worktree's venv has no SciPy: the builder's skip), 100.00 %; the dependency audit clean but the one accepted advisory; detect-secrets and the untracked scan passed (`make_ci_3278513a.txt`).
- **Gate:** `make gate-ran` from `../ta-s303`: GATE PROVEN for `3278513a7ea625d9c080f805d37b210e22e756c0` (CI, CodeQL, Security Findings, attempt 1).
- **CodeQL:** 147 open on the branch against 144, read after both analyses had uploaded; the three added are warning-level `py/implicit-string-concatenation-in-list` (alerts 320 to 322) in the builder's `tests/test_veto_context_batch.py`, expected strings split across lines on purpose (the class S285 accepted); 0 errors, none gone (`codeql_open_sprint303.txt`, now the baseline).
- **F1:** kit `render_live.py` from the main checkout on merged `main`, the live graph read-only, no LLM call: `pm-run-cdc789377e744df0ad35d6a954257885` EMR 10,199 → 12,981 characters and `pm-run-1c42e5cf8a7344a6892efb4d1b590a0b` ACN 11,291 → 13,924, each output byte-identical to the prototype's (`render_emr_cb9b562b.txt`, `render_acn_cb9b562b.txt`); in each the one stored line removed is the old boundary line. PASS (`f1_render_emr_3278513a.txt`, `f1_render_acn_3278513a.txt`).
- **`main`:** fast-forwarded `c7e61c14` → `3278513a`, tag `v0.137.00`; the main checkout's venv needed no change (`uv sync --inexact --locked --all-extras --dry-run`: no changes).
- **Deploy:** on the operator's *"go ahead, deploy"*, 2026-12-07. Before it, every injected pack on the 18 targets decoded equal to the repo's at `3278513a` (vocabulary on all 18, the master's credential and LLM packs, the PM's issuer map), and the tunables pack's only change since `s291` drops three lines no deploy has sent since S262: an image-only retag. Images `s303` from `v0.137.00` (run 47784717103, 15 of 15); the 16 apps and `dispatcher-cron`, `status-cron` retagged 08:56 to 09:03 UTC, 18 of 18 `Succeeded`; read back, all 18 equal to the snapshot but for the tag, KEDA `min=0` and one rule on all 16 apps; `DeployRecord` `deploy:2026-12-07T09:04:02.524260+00:00:s303:3278513a…`. Rollback: apps `s291`, `dispatcher-cron` `s302`, `status-cron` `s301`. S291's F2 reads on, on `s303` packets ([DL-340](../design-log.md) amendment 1). Kit `handback/deploy_*.txt`.
- **Not done:** F2 (the first debated order on `s303`).
