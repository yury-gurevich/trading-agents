# Sprint 308 — A vendor figure is served only while its period is recent

**Phase:** Etalon-first continuous improvement (DL-19)
**Branch:** `sprint-308-a-vendor-figure-is-served-only-while-its-period-is-recent`
**Status:** MERGED 2026-12-21 — `0.139.01`, fast-forwarded to `09e42822` (GATE PROVEN), tag `v0.139.01`; built by Codex (`f87c8cc3`, closeout `09e42822`), 23 / 23 breaks red against its tests; the planner's tests 350 passed in place of the builder's; 12 of 12 Appendix B blobs as the spec names them; the dependency audit, which the builder's sandbox could not run, clean; CodeQL 151 against 151, 0 errors; F1 PASS (the 503 saved answers: 70 names lose 192 figures, equal to the prototype's; a live call: AAPL whole, AFL, JPM and PM named in one note); DEPLOYED 2026-12-21 on the operator's word: images `s308` from `v0.139.01` (run 50729014866, 15 of 15); the 16 apps and both jobs retagged 04:36 to 04:42 UTC, 18 of 18 `Succeeded` and equal to the snapshot taken before it but for the tag; `DeployRecord` written; rollback `s307`; F2 PASS 2026-12-25 on `sched-2026-12-21`
**Version:** `0.139.00` → **`0.139.01`** (fix: `PROV-STA-04` promises it and the code does not deliver it)
**Effort:** S
**Decisions:** [DL-348](../design-log.md) (seven decisions, each with what it ruled out) · DRIFT-119 · work-queue 150

> **Why a fix.** `PROV-STA-04` already says the provider never serves a stale datum as fresh. It has
> served price-to-book ratios from 2008 as this quarter's. The new clause, `PROV-OUT-10`, says which
> figures, how they are dated and what is said of a withheld one. Full cycle: a Python module is added
> and four change.

---

## 🔴 MUST RULE — read the laws for every element you touch, BEFORE you write any code

**This is a gate, not advice. Do not open an editor until step 5 is done.**

| Location | What lives there | How to treat it |
| --- | --- | --- |
| `agents/provider/laws/laws.md` | The provider's **locked constitution** (v1.11) | **LOCKED.** This sprint's amendment to v1.12 is given in full in Appendix B; apply it, never edit it |
| `agents/provider/laws/test-plan.md` | Proven (🟩) vs unproven (⬜) per clause | Its new and amended rows name your tests: keep the names and the files |
| `docs/laws/*.md` | Conventions, ledger, INDEX, drift register | DRIFT-119 is in Appendix B; `drift-register.md` is the one file you may append to |

Binding sections here: **`OUT`**, **`STA`**, **`NEV`**, **`FAIL`**, **`PARAM`**.

### The rule

1. **Before writing code**, read every law file in the map below — whole file, first time.
2. Read the provider's `test-plan.md` alongside its `laws.md`.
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

**Yes — one new clause, no contracts change.** `PROV-OUT-10` (a vendor fundamental is served only
while the vendor's own history dates it as recent; an undated one is withheld but for three measured
kinds; a withheld one is named on the quality record). `PROV-STA-04` is re-proven for fundamentals.
Two `PARAM` rows. v1.12, 24 / 67 → **25 / 68**. All of it is in Appendix B.

### Element → law map

| Element you will touch | Law file(s) to read first | Why it binds |
| --- | --- | --- |
| `agents/provider/fundamentals_dating.py` (new) | provider `laws.md` + `test-plan.md`; `docs/laws/conventions.md` | `PROV-OUT-10`, `PROV-STA-04`, `PROV-NEV-07` (withheld, never replaced), `PROV-NEV-08` (no judgement of the value) |
| `agents/provider/fundamentals.py`, `composite.py`, `settings.py` | the same; `PARAM` | `PROV-OUT-10` (as-of, limits, note), `PROV-TRG-05` (the window ends on the run's as-of) |
| `agents/provider/ingest_chunked.py` | the same | `PROV-OUT-10` (the note survives the merge) |

⚠️ **The one invariant: a figure that is served is the vendor's number, unchanged.** This sprint leaves
figures out. It never corrects, replaces or estimates one.

---

## Goal

The provider serves a vendor fundamental only when the vendor's own history, in the same answer, shows
the figure belongs to a recent period. A figure that is too old, or that nothing dates, is left out,
and the quality record names the tickers it was left out for.

## Why (context)

The analyst scores eleven Finnhub figures and the debaters read them. When a company's equity turns
negative the vendor has no new price-to-book, debt-to-equity or return on equity, and goes on sending
the last one it had as the latest. The same happens when it stops filling a statement line. The figure
itself says nothing of its age; the vendor's history, in the same answer, does, and no code reads it.

### Measured, 2026-12-20 — read these before designing

The vendor's whole answer for each of the 503 index names, and filed revenues from the SEC's public
frames. Kit OneDrive `wq150-2026-12-20/`; seven of the answers, cut to the fields read, are committed
as `tests/fixtures/finnhub_metric_2026_12_20.json`.

| Claim | Value | How it was measured |
| --- | --- | --- |
| A served balance-sheet figure or ROE is the newest point of its own history | on every name that has a history: current ratio 482 of 482, price-to-book 500 of 500, debt-to-equity 500 of 500, ROE 500 of 500 | *[measured 2026-12-20]* `ages.py` |
| How old they are | last quarter's, 81 days; late ones 142 to 176, 264 and 354; then 629 days to 18 years | *[measured 2026-12-20]* `ages.py`, `between.py` |
| The worst | AZO price-to-book 2008-11-22; AFL current ratio 2008-06-30; PM price-to-book 1,369 from 2012-03-31; OKE net margin and growth from 2012-12-31 | *[measured 2026-12-20]* `ages.py` |
| Revenue growth with no sales history behind it | 17 names, all banks or card lenders; 16 carry a growth figure; 10 of the 11 comparable are more than 10 points from every filed figure (JPM 109.0 % against 13.2) | *[measured 2026-12-20]* `growth.py` |
| The other figures with no history (net margin and EPS growth of the same names) | right: in the filed scoring band on 8 of 9 and 14 of 15 | *[measured 2026-12-20]* `banks.py` |
| What the rule withholds | **70 of 503 names, 192 figures**; no name is left with fewer than three | *[measured 2026-12-20]* `effect.py`, the prototype's code on the 503 answers |
| What it does to the fundamental pillar | −9.2 to +12.5 of 100, at most 0.0375 of the composite | *[measured 2026-12-20]* the same, the analyst's own scorer |
| What it would have done to 29 real nights | 1,225 recommendations, 67 buys: 126 move, on 6 names, 2 of them buys; **no buy lost** | *[measured 2026-12-20]* `replay.py`, the recorded recommendations, live graph read-only |
| Two refusals it would have turned | MET, 0.596 on 2026-12-15 and 12-18, to about 0.604 | *[ESTIMATE]* a refused candidate's sub-scores are not recorded, so the 2026-12-20 figures stand in |

**A side effect, accepted ([DL-348](../design-log.md) D6).** The analyst skips a missing figure, so a
company with negative equity scores higher without its old ratios (SBAC +12.5 of 100, MCD +8.6, PM
+7.9). Whether negative equity should count against a name is a scoring rule, not this sprint's.

---

## Scope — and what is deliberately NOT here

1. **The failing tests first**, in the two files of the Test plan.
2. **`agents/provider/fundamentals_dating.py`** (Appendix B): which history dates each figure, the two
   limits, the reader that splits served from withheld, and the note.
3. **The four call sites** (Appendix B): the Finnhub source reads through it with the window's end as
   the as-of; the live source takes both limits from the settings; the chunked ingest keeps the note.
4. **The law cycle and the version** (Appendix B).

### Out of scope (do NOT build this sprint)

- **A second source for any figure.** The SEC's filings stay deferred (`PROV-IN-06`).
- **Any change to the analyst's scoring or to the debate.** Both read what the provider serves.
- **The 19 growth figures that differ from filings although their history is recent.** Nothing in the
  answer tells them apart (DL-348, *Left open*).
- **No contract, graph label, property or event, no ADR reversal.**

### The road not taken (LAW-06)

The seven decisions and what each ruled out are in [DL-348](../design-log.md). The three a builder
might reach for: dropping fields by sector (the insurers' current ratio is old, not meaningless), a cap
on growth (272 % is real for one name), and a `*_degraded` note (the dashboard would show a degraded
feed every night for a gap that is the vendor's).

---

## The design decisions — made, and recorded in DL-348

1. **D1 — the vendor's own history, in the same answer, dates the figure.** No new call.
2. **D2 — 270 days for a quarter, 550 for a fiscal year,** two bounded tunables.
3. **D3 — an annual ratio also needs a recent quarterly one,** or a withheld quarter comes back as the
   year that ended the same day.
4. **D4 — an undated figure is withheld, but for the P/E, the net margin and the EPS growth.**
5. **D5 — withheld means left out and named,** in one bounded note a fetch that is not a degraded feed.
   The debate packet's data-quality line prints it; accepted, and F2 reads what the roles make of it.
6. **D6 — the higher score of a negative-equity company is accepted and stated.**
7. **D7 — `0.139.01`, a fix.**

---

## Blast radius — measured 2026-12-20

| What | Detail |
| --- | --- |
| Files changed | 12 (Appendix B): `agents/provider/composite.py`, `agents/provider/fundamentals.py`, `agents/provider/fundamentals_dating.py`, `agents/provider/ingest_chunked.py`, `agents/provider/laws/laws.md`, `agents/provider/laws/test-plan.md`, `agents/provider/settings.py`, `docs/laws/INDEX.md`, `docs/laws/drift-register.md`, `docs/laws/ledger.md`, `pyproject.toml`, `uv.lock`; plus 2 new test files |
| Agents affected | `provider` alone changes; the analyst and the deliberator read fewer figures for about 70 names, and every debated order's data-quality line, empty on the last 20 nights *[measured 2026-12-20, live graph]*, carries the note |
| Contract change? | no |
| Graph vocabulary change? | no: the note is one more string in the quality record's `notes` |
| New env keys / tunables | two tunables with defaults in code; nothing to set in the pack |
| Fidelity count | not restarted: no file in `DECISION_PATHS` (`scripts/replay_fidelity_git.py`) changes |
| Deploy implication | image-only retag, on the operator's word |
| Rollback | back to `s307`. Nothing beyond the retag: the runs already stored keep their own figures |

---

## Steps, in order

1. **Read the laws** (MUST RULE above) and write the Law reading record.
2. **Write the tests first** and watch them fail. Paste the red output.
3. **Apply Appendix B** with `git apply`; check the twelve blob ids.
4. **Run the tests green.** Paste the output.
5. **Prove the guards can fail** — Appendix C's twenty-three breaks, each red, each restored.
6. **`make ci` green** — every step, **redirected to a file, never piped**.
7. **Fill the handback sections** at the bottom of this file.

---

## Test plan

The fixture `tests/fixtures/finnhub_metric_2026_12_20.json` is on `main` already. It maps a ticker to
its answer (`metric`, `series`), as the vendor sent it on 2026-12-20, cut to the eleven figures and the
two newest points of each history that dates them. `AS_OF` is 2026-12-20. *The five book figures* are
`roeTTM`, `pbQuarterly`, `pbAnnual`, `totalDebt/totalEquityQuarterly`, `totalDebt/totalEquityAnnual`.

**`agents/provider/tests/test_fundamentals_dating.py`** — `RecentFigures.read` on one answer:

| # | Test | Plants | Must prove |
| --- | --- | --- | --- |
| A1 | 🎯 `test_a_negative_equity_companys_last_positive_figures_are_withheld` (`PROV-OUT-10`) | PM | its price-to-book is above 1,368 in the answer; exactly the five book figures are withheld |
| A2 | `test_an_insurers_2008_current_ratio_is_withheld` (`PROV-OUT-10`) | AFL | exactly `currentRatioQuarterly` is withheld |
| A3 | `test_a_banks_undated_revenue_growth_is_withheld` (`PROV-OUT-10`) | JPM | its growth is above 108 in the answer; exactly `revenueGrowthTTMYoy` is withheld |
| A4 | `test_figures_of_a_statement_that_stopped_in_2012_are_withheld` (`PROV-OUT-10`) | OKE | exactly `netProfitMarginTTM` and `revenueGrowthTTMYoy` are withheld |
| A5 | 🪤 `test_an_annual_ratio_does_not_stand_in_for_a_withheld_quarter` (`PROV-OUT-10`) | VRSK | its newest annual `pb` is within the annual limit, and still the five book figures are withheld |
| A6 | `test_an_old_annual_ratio_is_withheld_beside_a_recent_quarter` (`PROV-OUT-10`) | CRH | exactly `pbAnnual` and `totalDebt/totalEquityAnnual` are withheld |
| A7 | 🪤 `test_recent_figures_are_served_unchanged` (`PROV-OUT-10`, `PROV-NEV-07`) | AAPL | all eleven figures, equal to what `_parse_metrics` reads |
| A8 | `test_the_as_of_dates_a_figure_not_the_clock` (`PROV-OUT-10`) | PM, as of 2012-06-30 | nothing is withheld |
| A9 | `test_the_limit_is_inclusive_and_the_newest_period_counts` (`PROV-OUT-10`), one case per figure | one figure whose quarterly history is 2001-03-31 then a date 270, then 271, days before `AS_OF` (an annual history, where one is needed, is of `AS_OF`) | served at 270, withheld at 271 |
| A10 | `test_the_annual_limit_is_inclusive` (`PROV-OUT-10`), the two annual figures | a recent quarter; a year 550, then 551, days old | served at 550, withheld at 551 |
| A11 | 🪤 `test_an_undated_figure_is_withheld_but_for_the_four_measured` (`PROV-OUT-10`, `PROV-FAIL-01`), five cases | all eleven figures with `series` as: none; a list; `{"quarterly": None}`; names that map to a string; points that are a string, hold `None`, hold `True`, or have an unreadable period | exactly `peBasicExclExtraTTM`, `peTTM`, `netProfitMarginTTM`, `epsGrowthTTMYoy` are served, and that set is `_SERVED_UNDATED` |
| A12 | `test_an_answer_that_is_not_an_object_serves_nothing` (`PROV-FAIL-01`) | `[1, 2]` | an empty map and no note |
| A13 | `test_every_figure_has_a_history_that_dates_it` (`PROV-OUT-10`) | — | `_HISTORY`'s keys are `_FUNDAMENTAL_KEYS` |

**`agents/provider/tests/test_fundamentals_withheld.py`** — through `FinnhubDataSource` with `_download`
replaced (as `test_finnhub_resilience.py` does) and through `ProviderAgent`. Window 2026-12-16 to
2026-12-18 unless said. `BAD` raises `RuntimeError`; `OLD` answers `{"metric": {"roeTTM": 9.0}}`. Import
`FigureAgeLimits` inside W7 only, so the file collects on the unchanged code.

| # | Test | Plants | Must prove |
| --- | --- | --- | --- |
| W1 | 🎯 `test_the_withheld_tickers_are_named_once_and_bounded` (`PROV-OUT-10`) | AAPL, AFL, JPM, PM; a cap of 2 | all four tickers are served; the one note is `fundamentals_withheld:3:AFL,JPM:no_recent_period`; a second drain is empty |
| W2 | `test_a_ticker_left_with_no_figure_is_named` (`PROV-OUT-10`, `PROV-FAIL-02`) | `OLD`, `BAD` | nothing served; two notes, `fundamentals_degraded:1:BAD:RuntimeError` then `fundamentals_withheld:1:OLD:no_recent_period` |
| W3 | 🪤 `test_the_windows_end_is_the_as_of` (`PROV-OUT-10`) | PM for 2012-06-01 to 2012-06-30, then for 2012-06-30 to 2013-06-30 | price-to-book served with no note, then withheld |
| W4 | `test_recent_answers_leave_no_note` (`PROV-OUT-10`) | AAPL | no note |
| W5 | 🎯 `test_the_response_carries_the_note_and_is_not_degraded` (`PROV-OUT-10`, `PROV-STA-04`) | AAPL, AFL, PM with one clean bar each on 2026-12-18, `ohlcv` and `fundamentals` asked for | the response's notes are exactly `("fundamentals_withheld:2:AFL,PM:no_recent_period",)`; `used_fallback` is false; the note is not a degraded-feed note; PM has no `pbQuarterly` and its `peTTM` is the answer's |
| W6 | `test_the_chunked_ingest_keeps_the_note` (`PROV-OUT-10`) | two parts, AAPL and AFL with PM, merged by `_merge_parts` | the merged notes are that one note |
| W7 | `test_the_settings_set_the_limits` (`PROV-OUT-10`) | settings of 200 and 500 through `market_source_from_settings` | the Finnhub source holds them; the settings' and `FigureAgeLimits`' defaults are 270 and 550 |

**Existing files.** None is edited. `_parse_metrics` is unchanged, so the tests that pin it stand, and
so does the deliberator's glossary (*passed through unchanged as the vendor serves it*).

**The red run, the planner's tests on the unchanged code** (your tests should print the same totals):

```text
FAILED agents/provider/tests/test_fundamentals_withheld.py::test_the_withheld_tickers_are_named_once_and_bounded
FAILED agents/provider/tests/test_fundamentals_withheld.py::test_a_ticker_left_with_no_figure_is_named
FAILED agents/provider/tests/test_fundamentals_withheld.py::test_the_windows_end_is_the_as_of
FAILED agents/provider/tests/test_fundamentals_withheld.py::test_the_response_carries_the_note_and_is_not_degraded
FAILED agents/provider/tests/test_fundamentals_withheld.py::test_the_chunked_ingest_keeps_the_note
FAILED agents/provider/tests/test_fundamentals_withheld.py::test_the_settings_set_the_limits
6 failed, 1 passed, 1 warning in 4.65s
```

The seventh, `test_recent_answers_leave_no_note`, passes on both sides: it holds what must not change.

---

## Success factors

- [x] W1, W2, W3, W5, W6 and W7 red on the unchanged code, all green after Appendix B (both outputs pasted).
- [x] The twelve files equal Appendix B's blob ids after `git apply`.
- [x] Every existing test passes unedited.
- [x] Law cycle: `PROV-OUT-10` proven, v1.12, 25 / 68 (Appendix B).
- [x] Appendix C's twenty-three breaks each red on their named test, each restored.
- [x] Every touched module < 200 lines.
- [ ] `make ci` exit 0, 100.00 % coverage (a step the sandbox cannot run named "not done").

---

## Traps

🪤 **The provider's as-of is `window.end`, never today.** A test that uses the clock passes today and
fails in nine months; give every date.
🪤 **Two figures of one ratio can carry the same date.** VRSK's quarter and its year both end
2025-12-31: dating the annual figure by its own history alone serves the number just withheld (A5).
🪤 **`fundamentals.py` is 186 lines after Appendix B.** Do not grow it.
🪤 **`FakeDataSource` serves what it is given.** Only `FinnhubDataSource` dates a figure, so W5 and W6
compose the real one with a replaced `_download`.

---

## Guardrails (every sprint)

- No agent imports another agent; kernel imports nothing above it (`import-linter`).
- Every module < 200 lines (warn at 150). 📌 `fundamentals_dating.py` **117**, `fundamentals.py`
  **186**, `ingest_chunked.py` **164**.
- Module docstring declares `Agent:` / `Role:` / `External I/O:`.
- `make ci` **every step** green, **100.00 %**. **Never measure the gate through a pipe.**
- The version bump is Appendix B's; no `uv lock`, no `uv sync`.
- Secrets never through the worktree — the worktree has **no `.env`**, and nothing here needs one.

---

## Sequencing after merge (the planner's)

1. The planner's tests in place of the builder's; Appendix C's breaks against the builder's tests; push;
   **`make gate-ran`** from `../ta-s308` (check the SHA); CodeQL set-diff after the branch's CI;
   fast-forward `main`; tag `v0.139.01`.
2. **F1, $0:** on merged `main`, kit `effect.py` on the 503 saved answers prints 70 names and 192
   figures; and the live Finnhub source, asked for AAPL, AFL, JPM and PM, serves AAPL whole and names
   the other three.
3. **Deploy, on the operator's word:** images from merged `main`, image-only retag, read back equal to
   the snapshot before it but for the tag. Rollback in the Blast radius row.
4. **F2, the first `sched-` run after it:** the run's `MarketData` notes hold one
   `fundamentals_withheld:` note and no new `*_degraded` one; PM has no `pbQuarterly`; ACCEPTANCE PASS.
   The first debated order after it: no role rests its case on the note (if one does, a follow-up row).
   Work-queue 150 closes here.

---

## Handover — paste this to Codex

```text
You are building Sprint 308 in the worktree ../ta-s308, on the branch
sprint-308-a-vendor-figure-is-served-only-while-its-period-is-recent. Never work on main.

Read docs/sprints/sprint-308-a-vendor-figure-is-served-only-while-its-period-is-recent.md, whole,
before anything else. It is the spec, and its bottom sections are your handback. Every decision is
made: Appendix B is the whole production change (12 files, the law text and the version included),
and you write the tests.

In order:
1. Read agents/provider/laws/laws.md and test-plan.md, docs/laws/conventions.md and
   docs/laws/drift-register.md, and DL-348 in docs/design-log.md. Fill the Law reading record in
   the spec BEFORE any change. The law-cycle answer: Yes, one new clause, PROV-OUT-10, and
   PROV-STA-04 re-proven; no contracts change; all of it written in full in Appendix B (v1.12, 25 / 68).
2. Write agents/provider/tests/test_fundamentals_dating.py (A1 to A13) and
   agents/provider/tests/test_fundamentals_withheld.py (W1 to W7) as the Test plan describes, with
   exactly those test names, each docstring citing the clause named for it. The fixture
   tests/fixtures/finnhub_metric_2026_12_20.json is committed: read it, do not edit it. On the
   unchanged code, with PYTHON_DOTENV_DISABLED=1, run
     uv run --no-sync pytest agents/provider/tests/test_fundamentals_withheld.py --no-cov -q -p no:cacheprovider
   and paste the output into the Closeout. Expected: 6 failed, 1 passed. Then run
   agents/provider/tests/test_fundamentals_dating.py the same way: it cannot be collected
   (No module named 'agents.provider.fundamentals_dating'); paste that line too.
3. Apply Appendix B: save its diff block to a file outside the repository's tracked files and run
   git apply on it. Then git hash-object on the 12 files must print the 12 blob ids Appendix B gives.
4. Run, with PYTHON_DOTENV_DISABLED=1,
     uv run --no-sync pytest agents/provider tests/test_glossary_pins_analyst.py --no-cov -q -p no:cacheprovider
   Expected: 350 passed, 2 skipped with the planner's tests (35 of them); yours may count its cases
   differently, and nothing may fail.
5. Plant the 23 breaks of Appendix C one at a time. Each must go red on the test named for it.
   Restore each with git checkout of that file before the next (commit your work first).
6. Run uv run --no-sync ruff format on the test files, then make ci redirected to a file, and read
   the file. If a step cannot run in your sandbox (the dependency audit needs a network), say
   "not done" for that step and paste its lines.
7. Fill Test plan results, Closeout and Return notes; set Status to BUILT here and in this sprint's
   row of docs/sprints/README.md (the row's status cell must lead with BUILT). Commit on the branch.

DO NOT: run uv lock or uv sync; change the version beyond Appendix B; make any network call; read
the live graph or call Finnhub or the SEC; change any file Appendix B does not name except the two
new test files, this spec and docs/sprints/README.md; edit the fixture or any existing test; add a
design-log entry; edit docs/STATE.md, docs/work-queue.md or docs/design-log.md; add a noqa; paste a
whole make ci log into the spec; measure make ci through a pipe.

Traps: the as-of is the window's end, never today, so give every date; an annual ratio can carry the
same date and number as its withheld quarter (A5, VRSK); FakeDataSource dates nothing, so W5 and W6
compose the real FinnhubDataSource with _download replaced; import FigureAgeLimits inside W7 only, or
the file will not collect on the unchanged code; fundamentals.py is 186 lines, do not grow it; apply
the diff, never retype it; ruff format is a pre-commit hook; every module under 200 lines.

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
 5. git diff --stat against the base: exactly Appendix B's 12 files, the two new test files, this
    spec and docs/sprints/README.md.
 6. The 23 breaks, one line each: the test that went red, and restored.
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
| `fundamentals_dating.py` | Provider laws v1.11 and test plan, law conventions, drift register, DL-348 | `PROV-OUT-10` (Appendix B), `PROV-STA-04`, `PROV-NEV-07`, `PROV-NEV-08`, `PROV-FAIL-01` | The vendor's period decides eligibility and its number passes through unchanged. |
| `fundamentals.py`, `composite.py`, `settings.py` | Same sources | `PROV-OUT-10`, `PROV-TRG-05`, `PROV-FAIL-01/02`, PARAM | Use the request window's end to enforce both declared limits and record omissions separately from fetch failures. |
| `ingest_chunked.py` | Same sources | `PROV-OUT-10`, `PROV-OUT-01`, `PROV-STA-04` | Preserve the withheld-figure note on the merged quality record. |

**Law-cycle question — does this sprint change `contracts/` or add a new guarantee?** Yes. One new guarantee, `PROV-OUT-10`, defines when vendor fundamentals are withheld and how the record names affected tickers. `PROV-STA-04` is re-proven for fundamentals. No contracts change. Appendix B supplies v1.12 and the planned 25 / 68 rollup.

**Contradictions found between a law and this spec:** None. `PROV-TRG-05` describes the vendor's latest values and disclaims point-in-time replay. The window end is used to assess the value received in the answer.

**Laws found silent where a decision was needed:** The freshness law left the period source, cutoffs, undated exceptions and disclosure unspecified. DL-348 decides them and Appendix B records DRIFT-119.

**Clauses that were ⬜ and are now proven:** `PROV-OUT-10` is new and proven. W5 re-proves the already-green `PROV-STA-04` for fundamentals.

---

## Test plan results — fill at handback

| Plan # | Final test name | File | Status | Clause(s) cited |
| --- | --- | --- | --- | --- |
| A1 | `test_a_negative_equity_companys_last_positive_figures_are_withheld` | `test_fundamentals_dating.py` | Passed | `PROV-OUT-10` |
| A2 | `test_an_insurers_2008_current_ratio_is_withheld` | `test_fundamentals_dating.py` | Passed | `PROV-OUT-10` |
| A3 | `test_a_banks_undated_revenue_growth_is_withheld` | `test_fundamentals_dating.py` | Passed | `PROV-OUT-10` |
| A4 | `test_figures_of_a_statement_that_stopped_in_2012_are_withheld` | `test_fundamentals_dating.py` | Passed | `PROV-OUT-10` |
| A5 | `test_an_annual_ratio_does_not_stand_in_for_a_withheld_quarter` | `test_fundamentals_dating.py` | Passed | `PROV-OUT-10` |
| A6 | `test_an_old_annual_ratio_is_withheld_beside_a_recent_quarter` | `test_fundamentals_dating.py` | Passed | `PROV-OUT-10` |
| A7 | `test_recent_figures_are_served_unchanged` | `test_fundamentals_dating.py` | Passed | `PROV-OUT-10`, `PROV-NEV-07` |
| A8 | `test_the_as_of_dates_a_figure_not_the_clock` | `test_fundamentals_dating.py` | Passed | `PROV-OUT-10` |
| A9 | `test_the_limit_is_inclusive_and_the_newest_period_counts` | `test_fundamentals_dating.py` | Passed (11 cases) | `PROV-OUT-10` |
| A10 | `test_the_annual_limit_is_inclusive` | `test_fundamentals_dating.py` | Passed (2 cases) | `PROV-OUT-10` |
| A11 | `test_an_undated_figure_is_withheld_but_for_the_four_measured` | `test_fundamentals_dating.py` | Passed (5 cases) | `PROV-OUT-10`, `PROV-FAIL-01` |
| A12 | `test_an_answer_that_is_not_an_object_serves_nothing` | `test_fundamentals_dating.py` | Passed | `PROV-FAIL-01` |
| A13 | `test_every_figure_has_a_history_that_dates_it` | `test_fundamentals_dating.py` | Passed | `PROV-OUT-10` |
| W1 | `test_the_withheld_tickers_are_named_once_and_bounded` | `test_fundamentals_withheld.py` | Passed | `PROV-OUT-10` |
| W2 | `test_a_ticker_left_with_no_figure_is_named` | `test_fundamentals_withheld.py` | Passed | `PROV-OUT-10`, `PROV-FAIL-02` |
| W3 | `test_the_windows_end_is_the_as_of` | `test_fundamentals_withheld.py` | Passed | `PROV-OUT-10` |
| W4 | `test_recent_answers_leave_no_note` | `test_fundamentals_withheld.py` | Passed | `PROV-OUT-10` |
| W5 | `test_the_response_carries_the_note_and_is_not_degraded` | `test_fundamentals_withheld.py` | Passed | `PROV-OUT-10`, `PROV-STA-04` |
| W6 | `test_the_chunked_ingest_keeps_the_note` | `test_fundamentals_withheld.py` | Passed | `PROV-OUT-10` |
| W7 | `test_the_settings_set_the_limits` | `test_fundamentals_withheld.py` | Passed | `PROV-OUT-10` |

**Tests added beyond the plan:** None. The plan has 35 cases.

---

## Closeout — evidence

**Status:** BUILT in this spec and in the Sprint 308 row of [README.md](README.md). Build and
mutation checkpoint `f87c8cc33cceaba6e35fa9183a88eb12d515e619`.

**Tree the proofs ran in (and `.env` present?):** `C:\Users\yury_\Downloads\project\ta-s308`, branch
`sprint-308-a-vendor-figure-is-served-only-while-its-period-is-recent`, base `fe846fae5c7f9af5b6013dd32a07b6586dcac5bd`. Root `.env` absent. Pytest ran with
`PYTHON_DOTENV_DISABLED=1`.

**Result:** Finnhub fundamentals retain the vendor's values when their histories qualify.
The 270-day quarter and 550-day fiscal year limits are inclusive. Withheld tickers appear in a
bounded quality note that survives the chunk merge. Provider laws are v1.12, with 25 of 68 clauses
proven. Package version is `0.139.01`.

**Files changed:** The 12 Appendix B files, two new test files, this spec and the sprint README.
`git diff --stat fe846fae` printed:

```text
 agents/provider/composite.py                       |   5 +
 agents/provider/fundamentals.py                    |  23 ++-
 agents/provider/fundamentals_dating.py             | 117 +++++++++++
 agents/provider/ingest_chunked.py                  |  10 +-
 agents/provider/laws/laws.md                       |  21 +-
 agents/provider/laws/test-plan.md                  |   3 +-
 agents/provider/settings.py                        |  20 ++
 agents/provider/tests/test_fundamentals_dating.py  | 197 ++++++++++++++++++
 .../provider/tests/test_fundamentals_withheld.py   | 171 ++++++++++++++++
 docs/laws/INDEX.md                                 |   2 +-
 docs/laws/drift-register.md                        |   1 +
 docs/laws/ledger.md                                |   2 +-
 docs/sprints/README.md                             |   2 +-
 ...re-is-served-only-while-its-period-is-recent.md | 228 ++++++++++++++++++---
 pyproject.toml                                     |   2 +-
 uv.lock                                            |   2 +-
 16 files changed, 761 insertions(+), 45 deletions(-)
```

`git apply` exit 0. The 12 blob IDs from `git hash-object`:

```text
82e48e2facbaccb4c32a6f23f473f3c3216419f1  agents/provider/composite.py
be7e029595545ca6f06a758cf26d88ad9c93f7aa  agents/provider/fundamentals.py
05f7d95c2cf45e6dfe3ebd896af723a4dd9b698c  agents/provider/fundamentals_dating.py
3f1a28568213dc0fdc4108f5ddf7bf3e98cbeede  agents/provider/ingest_chunked.py
34873ba845c221f70c125ba2a631c5a3a2026ce1  agents/provider/laws/laws.md
32d42af94fb15f248de2e873cd1bf8c1b1dc54dd  agents/provider/laws/test-plan.md
4f6e90f488d5a1aa88a3de535c135bfbd5946bc5  agents/provider/settings.py
dc5790bca0706d943887538019bfa0a37dd5c901  docs/laws/INDEX.md
0a960217891eb8437d49dcc095fe81a3b3ea529b  docs/laws/drift-register.md
b2bf6897d5bfd27c4723084a7434adb86364973a  docs/laws/ledger.md
07a88a9bd96c4b339b366780a21d4d83b5d10973  pyproject.toml
1957505f61dc7821ec6f7edcd6909fdb7ec3fe12  uv.lock
```

**Design decisions:** recorded as [`DL-348`](../design-log.md) by the planner; nothing new.

**Proof — the red run first:**

Withheld tests (exit 1) and dating collection (exit 2).

```text
FAILED agents/provider/tests/test_fundamentals_withheld.py::test_the_withheld_tickers_are_named_once_and_bounded
FAILED agents/provider/tests/test_fundamentals_withheld.py::test_a_ticker_left_with_no_figure_is_named
FAILED agents/provider/tests/test_fundamentals_withheld.py::test_the_windows_end_is_the_as_of
FAILED agents/provider/tests/test_fundamentals_withheld.py::test_the_response_carries_the_note_and_is_not_degraded
FAILED agents/provider/tests/test_fundamentals_withheld.py::test_the_chunked_ingest_keeps_the_note
FAILED agents/provider/tests/test_fundamentals_withheld.py::test_the_settings_set_the_limits
6 failed, 1 passed, 1 warning in 1.96s
E   ModuleNotFoundError: No module named 'agents.provider.fundamentals_dating'
```

**Proof — the green run:** Provider and glossary tests (exit 0).

```text
SKIPPED [1] agents\provider\tests\test_sources.py:159: FINNHUB_TEST_NETWORK=1 is not set
SKIPPED [1] agents\provider\tests\test_stooq.py:66: STOOQ_TEST_NETWORK=1 is not set
350 passed, 2 skipped, 1 warning in 5.50s
```

**Guards planted:** Each break failed on its named test. Git checkout restored the file after each run and byte comparison passed.

```text
B1 test_a_negative_equity_companys_last_positive_figures_are_withheld: red (pytest exit 1), restored
B2 test_a_banks_undated_revenue_growth_is_withheld: red (pytest exit 1), restored
B3 test_an_undated_figure_is_withheld_but_for_the_four_measured: red (pytest exit 1), restored
B4 test_an_annual_ratio_does_not_stand_in_for_a_withheld_quarter: red (pytest exit 1), restored
B5 test_an_old_annual_ratio_is_withheld_beside_a_recent_quarter: red (pytest exit 1), restored
B6 test_the_limit_is_inclusive_and_the_newest_period_counts: red (pytest exit 1), restored
B7 test_the_annual_limit_is_inclusive: red (pytest exit 1), restored
B8 test_the_limit_is_inclusive_and_the_newest_period_counts: red (pytest exit 1), restored
B9 test_the_limit_is_inclusive_and_the_newest_period_counts: red (pytest exit 1), restored
B10 test_figures_of_a_statement_that_stopped_in_2012_are_withheld: red (pytest exit 1), restored
B11 test_figures_of_a_statement_that_stopped_in_2012_are_withheld: red (pytest exit 1), restored
B12 test_an_insurers_2008_current_ratio_is_withheld: red (pytest exit 1), restored
B13 test_the_windows_end_is_the_as_of: red (pytest exit 1), restored
B14 test_the_chunked_ingest_keeps_the_note: red (pytest exit 1), restored
B15 test_the_withheld_tickers_are_named_once_and_bounded: red (pytest exit 1), restored
B16 test_the_settings_set_the_limits: red (pytest exit 1), restored
B17 test_the_response_carries_the_note_and_is_not_degraded: red (pytest exit 1), restored
B18 test_an_undated_figure_is_withheld_but_for_the_four_measured: red (pytest exit 1), restored
B19 test_the_withheld_tickers_are_named_once_and_bounded: red (pytest exit 1), restored
B20 test_the_settings_set_the_limits: red (pytest exit 1), restored
B21 test_the_withheld_tickers_are_named_once_and_bounded: red (pytest exit 1), restored
B22 test_the_settings_set_the_limits: red (pytest exit 1), restored
B23 test_every_figure_has_a_history_that_dates_it: red (pytest exit 1), restored
```

**Module line counts:**

```text
128  agents/provider/composite.py
186  agents/provider/fundamentals.py
117  agents/provider/fundamentals_dating.py
164  agents/provider/ingest_chunked.py
116  agents/provider/settings.py
197  agents/provider/tests/test_fundamentals_dating.py
171  agents/provider/tests/test_fundamentals_withheld.py
```

**`make ci`:** Exit 2. Log at `C:\Users\yury_\AppData\Local\Temp\ta-s308-proof-fe846fae\make-ci.txt`.

The Make-launched probes verified the external Python socket and audit guard. The audit stopped before requests. The two checks after it passed separately.

```text
01. Ruff lint — passed
    uv run ruff check . --output-format=github
02. Ruff format — passed
    uv run ruff format --check .
    1931 files already formatted
03. mypy — passed
    uv run mypy kernel contracts agents orchestration surfaces
    pyproject.toml: note: unused section(s): module = ['azure.core', 'azure.identity.*', 'azure.keyvault', 'celery.*', 'redis', 'redis.*']
    Success: no issues found in 1354 source files
04. import-linter — passed
    uv run lint-imports
    Contracts declare schemas only — never import agents or runtime layers KEPT
    Contracts: 5 kept, 0 broken.
05. Module size — passed
    uv run python scripts/check_module_size.py kernel contracts agents orchestration surfaces tests scripts
    [LEGACY] scripts/vocabulary_resolution.py: 268 lines (ceiling 268)
    [WARN] scripts/vocabulary_signatures.py: 152 lines (warn 150, hard block 200)
06. Module headers — passed
    uv run python scripts/check_module_header.py kernel contracts agents orchestration surfaces scripts
07. Law coverage — passed
    uv run python scripts/check_law_coverage.py
08. PARAM/settings sync — passed
    uv run python scripts/check_param_law_sync.py
    [WARN] portfolio_manager.max_position_pct declared_default=0.10 envelope=(0.01, 0.05) source=FCA COLL 5.2 — UCITS investment powers and limits
    [WARN] portfolio_manager.max_positions declared_default=10 envelope=(30.0, 60.0) source=Evans and Archer, forty years later
09. Sprint status — passed
    uv run python scripts/check_sprint_status.py
    docs/sprints/sprint-99-control-plane-serve-forecaster-curator-researcher.md: MERGED | **Status:** MERGED — shipped (handover refreshed 2026-07-03 for the 0.50.00 codebase; supersedes the pre-S104 draft)
    docs_seen=314 SPEC=11 BUILT=0 MERGED=303 UNMAPPED=0 MISSING=0
10. Tracker size — passed
    uv run python scripts/check_tracker_size.py
    [OK] docs/laws/functionality-checks.md: 96,131 of 160,000 bytes (60 %)
    [OK] docs/laws/drift-register.md: 138,048 of 160,000 bytes (86 %)
11. Markdown links — passed
    uv run python scripts/check_markdown_links.py
12. Version scheme — passed
    uv run python scripts/check_version_scheme.py
13. pytest — passed
    uv run pytest
    Required test coverage of 100.0% reached. Total coverage: 100.00%
    ========= 5884 passed, 8 skipped, 2471 warnings in 644.05s (0:10:44) ==========
14. Dependency audit — not done
    uv run python scripts/check_dependency_audit.py
    S308 no-network guard: dependency audit not done (network calls forbidden).
    make: *** [Makefile:60: ci] Error 73
15. Detect-secrets — not reached by make ci, passed separately (exit 0)
    Detect secrets...........................................................Passed
16. Untracked secrets — not reached by make ci, passed separately (exit 0)
    detect-secrets (untracked): no untracked files to scan
```

**`make gate-ran`:** the planner's, after the push.

**Not met / verified failing:** Overall `make ci` is verified failing at step 14. Dependency audit, push, remote gates, merge, deployment, F1 and F2 are not done.

---

## Return notes

- The checkpoint commit required formatted Python. Ruff formatted the two new tests before
  that commit, and the prescribed post-mutation formatter reported `2 files left unchanged`.
- The dependency audit was stopped to honor the no-network handover. The two later checks
  ran on their own under the same offline environment. Full CI remains incomplete.
- All 12 blobs match Appendix B and all 23 planned breaks failed on their named tests.
  The builder proof ran on the checkpoint recorded above. The handback commit records the
  evidence and the README status.

---

## Closeout of the planner's prototype — measured 2026-12-20

Prototype `../proto-s308`, local branch `proto-s308` (never pushed), on `main` `7d12ee08`, commit
`28608878`, then `e73353c6`, which changes one sentence of `laws.md` (a note a fetch) and nothing else.
Kit OneDrive `wq150-2026-12-20/`.

- **Red**, the planner's tests on the unchanged code: W1, W2, W3, W5, W6 and W7, **6 failed, 1 passed**;
  A1 to A13 not collected (`No module named 'agents.provider.fundamentals_dating'`) (kit `red.txt`).
- **Green** on `28608878`: the provider's suite with `test_glossary_pins_analyst.py`, **350 passed,
  2 skipped** (the two network tests), 35 of them the planner's new cases.
- **`make ci`, first run**, on `28608878` (kit `proto_make_ci_28608878.txt`): **exit 2, 1 failed, 5,883
  passed**. `test_normal_run_still_waits_then_blocks_buy_after_grace` read its clock when it was
  collected, and the suite, beside other work, took 22 minutes against a grace of 15. The fault was on
  `main`, not in this change; fixed there first (`ae4f835d`, test-only).
- **`make ci`, second run**, on `30a0d3c7`, which is `e73353c6` and that fix (kit
  `proto_make_ci_30a0d3c7.txt`): **exit 0, all 16 steps; 5,884
  passed, 8 skipped, 100.00 %** (16 min 41 s, run alone).
- **Breaks: 23 of 23 red** on `28608878`, each on its named test, the tree clean after (kit
  `s308_breaks_proto.txt`).
- **On `e73353c6`**: law coverage, PARAM sync, markdown links and version scheme exit 0.
- **On the 503 real answers** (kit `effect.py`, `effect.txt`): 70 names lose 192 figures, none is left
  with fewer than three; the note reads
  `fundamentals_withheld:70:ABBV,ACGL,AFL,AIG,AIZ:no_recent_period`.
- **On 29 real nights** (kit `replay.py`, `replay.txt`): 126 of 1,225 recommendations move, no buy of 67
  falls under the threshold.
- **Dry run** in `../ta-s308` (its venv synced by the planner with `uv sync --frozen --all-extras`, no `.env`): Appendix B's block, cut
  from this spec as assembled, `git apply` exit 0; **0 of 12** blobs differ; with the planner's tests in
  place, **350 passed, 2 skipped**; the tree clean after (kit `dry_run_from_spec.txt`).

---

## Appendix B — the change, measured on the planner's prototype

12 files. Apply the block below with `git apply`; then `git hash-object` on each file must print:

```text
82e48e2facbaccb4c32a6f23f473f3c3216419f1  agents/provider/composite.py
be7e029595545ca6f06a758cf26d88ad9c93f7aa  agents/provider/fundamentals.py
05f7d95c2cf45e6dfe3ebd896af723a4dd9b698c  agents/provider/fundamentals_dating.py
3f1a28568213dc0fdc4108f5ddf7bf3e98cbeede  agents/provider/ingest_chunked.py
34873ba845c221f70c125ba2a631c5a3a2026ce1  agents/provider/laws/laws.md
32d42af94fb15f248de2e873cd1bf8c1b1dc54dd  agents/provider/laws/test-plan.md
4f6e90f488d5a1aa88a3de535c135bfbd5946bc5  agents/provider/settings.py
dc5790bca0706d943887538019bfa0a37dd5c901  docs/laws/INDEX.md
0a960217891eb8437d49dcc095fe81a3b3ea529b  docs/laws/drift-register.md
b2bf6897d5bfd27c4723084a7434adb86364973a  docs/laws/ledger.md
07a88a9bd96c4b339b366780a21d4d83b5d10973  pyproject.toml
1957505f61dc7821ec6f7edcd6909fdb7ec3fe12  uv.lock
```

The block (`git diff` from `main` `7d12ee08` to the prototype's `e73353c6`, these 12 files only; four backticks fence it, because the docs hold code blocks):

````diff
diff --git a/agents/provider/composite.py b/agents/provider/composite.py
index 980563586947228fbd8eafc6f5c01ed91751b713..82e48e2facbaccb4c32a6f23f473f3c3216419f1 100644
--- a/agents/provider/composite.py
+++ b/agents/provider/composite.py
@@ -91,6 +91,7 @@ def market_source_from_settings(settings: ProviderSettings) -> CompositeDataSour
     from agents.provider.av_sentiment import AlphaVantageSentimentSource
     from agents.provider.fmp_vix import FMPVixSource
     from agents.provider.fundamentals import FinnhubDataSource
+    from agents.provider.fundamentals_dating import FigureAgeLimits

     return CompositeDataSource(
         price_source=AlpacaDataSource(
@@ -109,6 +110,10 @@ def market_source_from_settings(settings: ProviderSettings) -> CompositeDataSour
             earnings_lookahead_days=settings.finnhub_earnings_lookahead_days,
             request_budget_per_minute=settings.finnhub_request_budget_per_minute,
             degraded_note_ticker_cap=settings.finnhub_degraded_note_ticker_cap,
+            figure_ages=FigureAgeLimits(
+                quarterly=settings.max_quarterly_figure_age_days,
+                annual=settings.max_annual_figure_age_days,
+            ),
         ),
         sentiment_source=AlphaVantageSentimentSource(
             api_key=settings.alphavantage_api_key,
diff --git a/agents/provider/fundamentals.py b/agents/provider/fundamentals.py
index 9a7547f468d9d52f8b9dba2fde8849d03374bf14..be7e029595545ca6f06a758cf26d88ad9c93f7aa 100644
--- a/agents/provider/fundamentals.py
+++ b/agents/provider/fundamentals.py
@@ -12,8 +12,8 @@ from typing import TYPE_CHECKING

 from agents.provider.finnhub_http import FinnhubHttpClient
 from agents.provider.finnhub_resilience import FeedFailureCollector
+from agents.provider.fundamentals_dating import FigureAgeLimits, RecentFigures
 from agents.provider.fundamentals_parse import (
-    _parse_metrics,
     _parse_news,
     _parse_next_earnings,
     _parse_sector,
@@ -42,6 +42,7 @@ class FinnhubDataSource:
         earnings_lookahead_days: int = 30,
         request_budget_per_minute: int = 55,
         degraded_note_ticker_cap: int = 5,
+        figure_ages: FigureAgeLimits | None = None,
         clock: Callable[[], float] | None = None,
         sleep: Callable[[float], None] | None = None,
     ) -> None:
@@ -58,6 +59,7 @@ class FinnhubDataSource:
         self._max_news_per_ticker = max_news_per_ticker
         self._earnings_lookahead_days = earnings_lookahead_days
         self._degraded_note_ticker_cap = degraded_note_ticker_cap
+        self._figure_ages = figure_ages or FigureAgeLimits()
         self._degraded_notes: list[str] = []

     def fetch_ohlcv(
@@ -75,18 +77,20 @@ class FinnhubDataSource:
     def fetch_fundamentals(
         self,
         tickers: tuple[str, ...],
-        window: Window,  # noqa: ARG002 - port signature; metric endpoint is point-in-time.
+        window: Window,
     ) -> dict[str, dict[str, float]]:
-        """Fetch key metrics per ticker; skip tickers with no usable metric."""
+        """Fetch key metrics per ticker; withhold a figure with no recent period."""
         out: dict[str, dict[str, float]] = {}
         failures = self._failures("fundamentals")
+        figures = RecentFigures(window.end, self._figure_ages)
         for ticker in tickers:
             metrics = failures.capture(
-                ticker, lambda t: _parse_metrics(self._download(t))
+                ticker, lambda t: figures.read(t, self._download(t))
             )
             if metrics:
                 out[ticker] = metrics
-        self._record_failures(failures)
+        self._record(failures.note())
+        self._record(figures.note(self._degraded_note_ticker_cap))
         return out

     def fetch_news(
@@ -109,7 +113,7 @@ class FinnhubDataSource:
             )
             if headlines:
                 out[ticker] = headlines
-        self._record_failures(failures)
+        self._record(failures.note())
         return out

     def fetch_sentiment(
@@ -129,7 +133,7 @@ class FinnhubDataSource:
             )
             if sector is not None:
                 out[ticker] = sector
-        self._record_failures(failures)
+        self._record(failures.note())
         return out

     def fetch_earnings(
@@ -149,7 +153,7 @@ class FinnhubDataSource:
             )
             if next_date is not None:
                 out[ticker] = next_date
-        self._record_failures(failures)
+        self._record(failures.note())
         return out

     def consume_degraded_feed_notes(self) -> tuple[str, ...]:
@@ -158,8 +162,7 @@ class FinnhubDataSource:
         self._degraded_notes.clear()
         return notes

-    def _record_failures(self, failures: FeedFailureCollector) -> None:
-        note = failures.note()
+    def _record(self, note: str | None) -> None:
         if note is not None:
             self._degraded_notes.append(note)

diff --git a/agents/provider/fundamentals_dating.py b/agents/provider/fundamentals_dating.py
new file mode 100644
index 0000000000000000000000000000000000000000..05f7d95c2cf45e6dfe3ebd896af723a4dd9b698c
--- /dev/null
+++ b/agents/provider/fundamentals_dating.py
@@ -0,0 +1,117 @@
+"""Withhold the vendor figures that are too old, or that nothing dates.
+
+Agent: provider
+Role: date each Finnhub metric by the vendor's own history in the same answer and
+      serve it only while that history is recent (PROV-OUT-10).
+External I/O: none.
+"""
+
+from __future__ import annotations
+
+import json
+from dataclasses import dataclass
+from typing import TYPE_CHECKING
+
+from agents.provider.fundamentals_parse import _parse_iso_date, _parse_metrics
+
+if TYPE_CHECKING:
+    from datetime import date
+
+#: The vendor histories that date each figure, as (frequency, series); all of them
+#: must be recent. An annual ratio also needs its quarterly one: the analyst reads it
+#: only in the quarterly ratio's place, where an old year must not stand in.
+_HISTORY: dict[str, tuple[tuple[str, str], ...]] = {
+    "peBasicExclExtraTTM": (("quarterly", "peTTM"),),
+    "peTTM": (("quarterly", "peTTM"),),
+    "roeTTM": (("quarterly", "roeTTM"),),
+    "netProfitMarginTTM": (("quarterly", "netMargin"),),
+    "currentRatioQuarterly": (("quarterly", "currentRatio"),),
+    "pbQuarterly": (("quarterly", "pb"),),
+    "pbAnnual": (("quarterly", "pb"), ("annual", "pb")),
+    "totalDebt/totalEquityQuarterly": (("quarterly", "totalDebtToEquity"),),
+    "totalDebt/totalEquityAnnual": (
+        ("quarterly", "totalDebtToEquity"),
+        ("annual", "totalDebtToEquity"),
+    ),
+    "epsGrowthTTMYoy": (("quarterly", "eps"),),
+    "revenueGrowthTTMYoy": (("quarterly", "salesPerShare"),),
+}
+#: Served even when the vendor sends no history for them: the banks' were measured
+#: right against their filings (DL-348). Any other undated figure is withheld.
+_SERVED_UNDATED = frozenset(
+    {"peBasicExclExtraTTM", "peTTM", "netProfitMarginTTM", "epsGrowthTTMYoy"}
+)
+_WITHHELD_HEAD = "fundamentals_withheld"
+
+
+@dataclass(frozen=True)
+class FigureAgeLimits:
+    """The oldest period a figure may belong to, in days before the as-of."""
+
+    quarterly: int = 270
+    annual: int = 550
+
+
+class RecentFigures:
+    """Read metric answers as of one date; remember who had a figure withheld."""
+
+    def __init__(self, as_of: date, limits: FigureAgeLimits) -> None:
+        """Create a reader for one batch."""
+        self._as_of = as_of
+        self._limits = limits
+        self._withheld: list[str] = []
+
+    def read(self, ticker: str, raw_json: str) -> dict[str, float]:
+        """Return the figures of one answer whose period is recent."""
+        metrics = _parse_metrics(raw_json)
+        payload = json.loads(raw_json)
+        series = payload.get("series") if isinstance(payload, dict) else None
+        served = {k: v for k, v in metrics.items() if self._is_recent(k, series)}
+        if len(served) < len(metrics):
+            self._withheld.append(ticker)
+        return served
+
+    def note(self, ticker_cap: int) -> str | None:
+        """Name the tickers with a withheld figure, bounded; None when there is none.
+
+        Shape: ``fundamentals_withheld:<count>:<first-N-tickers>:no_recent_period``. It
+        is not a ``*_degraded`` note: the feed answered, and the gap is the vendor's.
+        """
+        if not self._withheld:
+            return None
+        shown = ",".join(self._withheld[: max(1, ticker_cap)])
+        return f"{_WITHHELD_HEAD}:{len(self._withheld)}:{shown}:no_recent_period"
+
+    def _is_recent(self, key: str, series: object) -> bool:
+        for frequency, name in _HISTORY[key]:
+            newest = _newest_period(series, frequency, name)
+            if newest is None:
+                return key in _SERVED_UNDATED
+            annual = frequency == "annual"
+            limit = self._limits.annual if annual else self._limits.quarterly
+            if (self._as_of - newest).days > limit:
+                return False
+        return True
+
+
+def is_withheld_note(note: str) -> bool:
+    """Whether *note* names tickers with a withheld figure."""
+    return note.split(":", 1)[0] == _WITHHELD_HEAD
+
+
+def _newest_period(series: object, frequency: str, name: str) -> date | None:
+    """Return the latest period of one vendor series; None when nothing dates it."""
+    by_name = series.get(frequency) if isinstance(series, dict) else None
+    points = by_name.get(name) if isinstance(by_name, dict) else None
+    periods = [_period(point) for point in points] if isinstance(points, list) else []
+    return max((period for period in periods if period is not None), default=None)
+
+
+def _period(point: object) -> date | None:
+    """Return the period of one history point that holds a number, else None."""
+    if not isinstance(point, dict):
+        return None
+    value = point.get("v")
+    if isinstance(value, bool) or not isinstance(value, (int, float)):
+        return None
+    return _parse_iso_date(point.get("period"))
diff --git a/agents/provider/ingest_chunked.py b/agents/provider/ingest_chunked.py
index 8da7c3e1ebe2d2ccf8b3defa8a7e21a19ee27d3f..3f1a28568213dc0fdc4108f5ddf7bf3e98cbeede 100644
--- a/agents/provider/ingest_chunked.py
+++ b/agents/provider/ingest_chunked.py
@@ -17,6 +17,7 @@ from itertools import chain
 from typing import TYPE_CHECKING

 from agents.provider.domain.integrity import validate_bars
+from agents.provider.fundamentals_dating import is_withheld_note
 from agents.provider.ingest import (
     MARKET_FIELDS,
     _run_window,
@@ -44,17 +45,18 @@ def _chunks(universe: tuple[str, ...], size: int) -> tuple[tuple[str, ...], ...]


 def _optional_notes(parts: tuple[MarketData, ...]) -> tuple[str, ...]:
-    """Per-chunk optional-field fault notes (`*_degraded`) — kept across the merge.
+    """Per-chunk optional-field notes (`*_degraded`, withheld) — kept across the merge.

-    These are real fetch faults. OHLCV-side notes are NOT kept here: they are recomputed
-    on the full batch (per-chunk validation saw only partial data — DL-17).
+    These are fetch faults and withheld figures (PROV-OUT-10). OHLCV-side notes are NOT
+    kept here: they are recomputed on the full batch (per-chunk validation saw only
+    partial data — DL-17).
     """
     return tuple(
         dict.fromkeys(
             note
             for part in parts
             for note in part.quality.notes
-            if is_degraded_feed_note(note)
+            if is_degraded_feed_note(note) or is_withheld_note(note)
         )
     )

diff --git a/agents/provider/laws/laws.md b/agents/provider/laws/laws.md
index ea54e3863cddf7a429ee52c0c920a9ac10f78f74..34873ba845c221f70c125ba2a631c5a3a2026ce1 100644
--- a/agents/provider/laws/laws.md
+++ b/agents/provider/laws/laws.md
@@ -2,7 +2,7 @@

 # Provider — Laws

-**Prefix:** `PROV` · **status:** LOCKED v1.11 · **Owner:** Yury Gurevich
+**Prefix:** `PROV` · **status:** LOCKED v1.12 · **Owner:** Yury Gurevich

 > The provider is the system's **single sealed boundary to the outside market**: it turns raw external
 > feeds into clean, validated, provenance-stamped facts so that every other agent can reason on data
@@ -143,6 +143,17 @@ IDs are append-only (conventions §2). A clause is green only when a functional
   history, `PROV-OUT-08`). A pool of *n* moves cannot put one beyond √(n−1) σ, so the guard can
   exclude only on a session of more than `max_daily_move_sigma`² + 1 moves (66 at 8 σ).
   *(DRIFT-014, DRIFT-088, DRIFT-090, DL-247.)*
+- `PROV-OUT-10` — A vendor **fundamental is served only while it is recent**, and the vendor's own
+  history in the same answer says whether it is. A figure's period is the newest one that holds a
+  number in the quarterly history that dates it; it may end at most `max_quarterly_figure_age_days`
+  before the run's as-of. An **annual ratio** needs that of its quarterly history, and of its own
+  year at most `max_annual_figure_age_days`, so an older year never stands in for a withheld
+  quarter. A figure **no history dates** is withheld, but for the P/E, the net margin and the EPS
+  growth, which were measured right against the filings of the banks the vendor sends no history for.
+  A withheld figure is left out, never replaced (`PROV-NEV-07`); a served one is the vendor's,
+  unchanged. The quality record names the tickers in one bounded note a fetch (one a chunk when the
+  ingest is chunked), `fundamentals_withheld:<count>:<first tickers>:no_recent_period`: the feed
+  answered, so it is not a degraded feed and taints nothing. *(DRIFT-119, DL-348.)*

 ## Prohibitions (`NEV`)

@@ -334,6 +345,8 @@ semantic contract. **Non-tunable** = structural; changing the value changes what
 | --- | --- | --- | --- | --- |
 | `max_daily_move_sigma` | `8.0` | `float sigma [0.1, 20.0]` | YES | Exclude a ticker whose **newest** session's open-to-close move is extreme against that session's pooled cross-section (`PROV-OUT-09`); an older session is never re-judged. 8, not 4, since DRIFT-012 (legitimate movers). Reachable only on a session of more than 65 names (√(n−1), DRIFT-090). |
 | `max_staleness_days` | `3` | `int days [0, 30]` | YES | Market data older than three sessions flagged as stale. |
+| `max_quarterly_figure_age_days` | `270` | `int days [170, 400]` | YES | Oldest quarter a vendor fundamental may belong to (`PROV-OUT-10`). A quarter, 75 days to file the next and one late quarter make 255. |
+| `max_annual_figure_age_days` | `550` | `int days [440, 800]` | YES | Oldest fiscal year a vendor fundamental may belong to (`PROV-OUT-10`). A year, 75 days to file the next and one late quarter make 530. |

 **VIX regime thresholds:**

@@ -405,6 +418,8 @@ status:
   is downstream → `PROV-NEV-08`; `mission.md` corrected), DRIFT-003 (FRED/EDGAR in-law deferred →
   `PROV-IN-06`), DRIFT-004 (regime policy inputs → `PROV-OUT-02`), DRIFT-005 (degraded event →
   `PROV-OUT-06`), DRIFT-067 (FMP `^VIX` regime freshness → `PROV-OUT-02`/`PROV-OUT-03`).
+- **CORRECTED (S308)** — DRIFT-119 (`PROV-STA-04` never lets a stale datum pass as fresh, and the
+  provider served vendor fundamentals up to 18 years old as the latest → new `PROV-OUT-10`).
 - **CORRECTED (S243)** — DRIFT-088 (no clause said which bars the extreme-move guard judges; the
   PARAM row said "the requested window", so a real extreme day anywhere in it dropped a name → new
   `PROV-OUT-09`, newest session only; `PROV-OUT-08`'s "unchanged" → "shared"; the PARAM default cell
@@ -527,3 +542,7 @@ status:
   with or without a barrier buy; a run with no recommendation set never does); `PROV-OUT-08` amended
   (one request for the barrier buys, then each held name, once each; the guard's reach restated:
   fewer than 66 tickers cannot fire it). No new clause, contract or tunable; 24 / 67 unchanged.
+- v1.12 — S308 / DL-348 (2026-12-20): `PROV-OUT-10` added and proven: a vendor fundamental is served
+  only while the vendor's own history dates it as recent, and a withheld one is named on the quality
+  record (DRIFT-119). `PROV-STA-04` re-proven for fundamentals. Two `PARAM` rows. No contract, graph
+  property or event changed: 24 / 67 → 25 / 68.
diff --git a/agents/provider/laws/test-plan.md b/agents/provider/laws/test-plan.md
index ccf7b80e038b3975d90060d08ebb6bbf6983e6c8..32d42af94fb15f248de2e873cd1bf8c1b1dc54dd 100644
--- a/agents/provider/laws/test-plan.md
+++ b/agents/provider/laws/test-plan.md
@@ -98,7 +98,7 @@ Status: ⬜ gray (no passing test) · 🟩 green (≥1 passing test cites the ID
 | --- | --- | --- | --- | --- |
 | PROV-STA-01 | The store durably retains deep history; a later request reads it back without re-fetching. | store | `test_provider_pubsub.py::test_market_data_claim_check_node_is_in_graph` | 🟩 |
 | PROV-STA-03 | History is served from the store; the feed is hit only to fill/extend a missing range; stored == fresh for the same as-of. | store | _tbd_ | ⬜ |
-| PROV-STA-04 | A stale/missing range is flagged in the quality record; a stale datum is never served as fresh. | freshness | `test_domain.py::test_integrity_rejects_invalid_bars_and_reports_stale_tickers` | 🟩 |
+| PROV-STA-04 | A stale/missing range is flagged in the quality record; a stale datum is never served as fresh. | freshness | `test_domain.py::test_integrity_rejects_invalid_bars_and_reports_stale_tickers; test_fundamentals_withheld.py::test_the_response_carries_the_note_and_is_not_degraded` | 🟩 |
 | PROV-IN-06 | A deferred field (FRED/EDGAR) is lawful to request but answered DEGRADED/unavailable until built. | deferred | _tbd_ | ⬜ (deferred, non-blocking) |
 | PROV-OUT-02 | A regime response carries the regime-derived policy defaults (stop/target/holding). | happy | `test_provider_agent.py::test_get_regime_maps_vix_to_policy_and_graph` | 🟩 |
 | PROV-OUT-06 | A degraded fetch emits `market_data_degraded` consistently with the response's quality record. | degraded | _tbd_ | ⬜ |
@@ -116,6 +116,7 @@ Status: ⬜ gray (no passing test) · 🟩 green (≥1 passing test cites the ID
 | PROV-TRG-04 | An `AnalystRun` with a buy carrying both barriers, or run while the book holds a name, and no `BarrierHistory` triggers the barrier history; with nothing held, sells, holds and a buy missing a barrier trigger nothing, and no recommendation set never does; the loop carries both work kinds. | trigger | `test_barrier_history.py::test_only_buys_with_both_barriers_get_a_history_from_one_fetch; test_barrier_history.py::test_a_run_without_a_qualifying_buy_gets_no_history; test_barrier_history.py::test_the_provider_loop_carries_both_work_kinds; tests/test_barrier_current_run.py::test_the_provider_writes_history_for_a_current_run_only; tests/test_barrier_current_run.py::test_the_provider_deployed_work_list_uses_the_wall_clock; test_barrier_history_held.py::test_the_history_holds_the_buys_then_each_held_name_once; test_barrier_history_held.py::test_a_run_with_no_buy_gets_a_history_while_the_book_holds_a_name` | 🟩 |
 | PROV-OUT-08 | One OHLCV request through the fetch path (feed and end rule, validation, the `PROV-OUT-09` guard) shared with the daily request, for exactly the qualifying tickers (the barrier buys, then each held name, once each) over a calendar window holding `barrier_history_sessions` sessions and ending on the run's as-of (`MarketData.window_end` read through `ANALYZED_BY` then `DERIVED_FROM`, one node per hop), whenever the provider reaches the run; no lineage ends on the fetch's UTC date, but an absent or unparseable stored `window_end` raises before any fetch and writes no history; one linked `BarrierHistory` with ≤ 760 bars and the count per ticker; dropped tickers named; stale ones marked; a failed fetch still writes a failed node. | happy + partial + fault + past as-of + resume + no lineage + broken date | `test_barrier_history.py::test_only_buys_with_both_barriers_get_a_history_from_one_fetch; test_barrier_history_failures.py::test_a_dropped_ticker_carries_its_named_reason; test_newest_session_guard.py::test_a_real_history_day_never_drops_a_buy_from_its_barrier_history; test_barrier_history_failures.py::test_a_failed_fetch_still_writes_a_failed_node; test_barrier_history_failures.py::test_an_exception_in_the_fetch_path_still_writes_a_failed_node; test_barrier_history.py::test_the_history_passes_the_packs_vocabulary_guard; agents/forecaster/tests/test_barrier_route.py::test_a_failed_fetch_never_leaves_the_forecaster_waiting; test_barrier_window_as_of.py::test_a_runs_barrier_history_ends_on_its_as_of_without_reading_the_clock; test_barrier_window_as_of.py::test_the_as_of_is_read_by_edge_never_by_key; test_barrier_window_as_of.py::test_a_run_with_no_market_data_is_served_today; test_barrier_window_as_of.py::test_an_unreadable_window_end_fails_before_any_fetch; orchestration/tests/test_barrier_claim_as_of.py::test_a_past_runs_claim_is_stated_on_its_own_last_bar; orchestration/tests/test_barrier_claim_as_of.py::test_the_deployed_work_list_serves_the_runs_as_of; orchestration/tests/test_barrier_claim_as_of.py::test_a_resumed_analysis_uses_its_source_runs_as_of; test_barrier_history_held.py::test_the_history_holds_the_buys_then_each_held_name_once` | 🟩 |
 | PROV-OUT-09 | The extreme-move guard judges each ticker's newest bar only, against the pooled moves of every ticker's bar on that same session; beyond `max_daily_move_sigma` σ the ticker is excluded, named in `anomalous_tickers`, a per-ticker partial degradation, never a whole-batch taint; fewer than two moves or no spread is not judged; an older bar is never re-judged; one guard for the daily request and the barrier history; a pool of n moves cannot exceed √(n−1) σ, so it excludes only on a session of more than `max_daily_move_sigma`² + 1 moves. | history day + newest bar + both paths + lagging ticker + abstain + ceiling | `test_newest_session_guard.py::test_a_real_old_extreme_day_keeps_the_name; test_newest_session_guard.py::test_a_bad_newest_bar_is_still_dropped_by_name; test_newest_session_guard.py::test_the_daily_ingest_keeps_a_name_with_a_real_crash_mid_window; test_newest_session_guard.py::test_a_real_history_day_never_drops_a_buy_from_its_barrier_history; test_newest_session_guard.py::test_a_lagging_ticker_is_judged_on_its_own_newest_session; test_newest_session_guard.py::test_a_session_of_one_move_abstains; test_newest_session_guard.py::test_a_session_of_65_names_or_fewer_cannot_pass_8_sigma; test_barrier_history_failures.py::test_a_dropped_ticker_carries_its_named_reason; test_provider_agent.py::test_integrity_anomaly_is_reported_without_crashing` | 🟩 |
+| PROV-OUT-10 | A vendor fundamental is served only while the history that dates it, in the same answer, is recent as of the run: a quarter at most `max_quarterly_figure_age_days` old, and for an annual ratio also its own year at most `max_annual_figure_age_days`; an undated figure is withheld but for the P/E, the net margin and the EPS growth; a served figure is unchanged; the withheld tickers are named in one bounded note that is no degraded feed, through the single-shot and the chunked ingest. | negative equity + insurer + bank + stopped statement + annual fallback + boundary + undated + as-of + note + chunks + settings | `test_fundamentals_dating.py::test_a_negative_equity_companys_last_positive_figures_are_withheld; test_fundamentals_dating.py::test_an_insurers_2008_current_ratio_is_withheld; test_fundamentals_dating.py::test_a_banks_undated_revenue_growth_is_withheld; test_fundamentals_dating.py::test_figures_of_a_statement_that_stopped_in_2012_are_withheld; test_fundamentals_dating.py::test_an_annual_ratio_does_not_stand_in_for_a_withheld_quarter; test_fundamentals_dating.py::test_an_old_annual_ratio_is_withheld_beside_a_recent_quarter; test_fundamentals_dating.py::test_recent_figures_are_served_unchanged; test_fundamentals_dating.py::test_the_as_of_dates_a_figure_not_the_clock; test_fundamentals_dating.py::test_the_limit_is_inclusive_and_the_newest_period_counts; test_fundamentals_dating.py::test_the_annual_limit_is_inclusive; test_fundamentals_dating.py::test_an_undated_figure_is_withheld_but_for_the_four_measured; test_fundamentals_dating.py::test_every_figure_has_a_history_that_dates_it; test_fundamentals_withheld.py::test_the_withheld_tickers_are_named_once_and_bounded; test_fundamentals_withheld.py::test_a_ticker_left_with_no_figure_is_named; test_fundamentals_withheld.py::test_the_windows_end_is_the_as_of; test_fundamentals_withheld.py::test_recent_answers_leave_no_note; test_fundamentals_withheld.py::test_the_response_carries_the_note_and_is_not_degraded; test_fundamentals_withheld.py::test_the_chunked_ingest_keeps_the_note; test_fundamentals_withheld.py::test_the_settings_set_the_limits` | 🟩 |
 | PROV-OUT-03 | Exactly one of SUCCESS, DEGRADED, or FAULT is produced for every request; existing split rows do not prove the total/exclusive space. | total-space | _tbd_ | ⬜ |
 | PROV-NEV-02 | Provider must never score, rank, size, order, or decide. | boundary | _tbd_ | ⬜ |
 | PROV-STA-02 | Provider side effects are limited to fact/regime appends, degradation events, metrics, and faults. | boundary | _tbd_ | ⬜ |
diff --git a/agents/provider/settings.py b/agents/provider/settings.py
index 04026989b4c7b50a391273dbee600abfcc6e2b44..4f6e90f488d5a1aa88a3de535c135bfbd5946bc5 100644
--- a/agents/provider/settings.py
+++ b/agents/provider/settings.py
@@ -60,6 +60,26 @@ class ProviderSettings(ProviderFeedSettings):
         le=30,
         unit="sessions",
     )
+    max_quarterly_figure_age_days: int = tunable(
+        270,
+        why=(
+            "Oldest quarter a vendor fundamental may belong to: a quarter, 75 days to "
+            "file the next and one late quarter make 255 (PROV-OUT-10, DL-348)."
+        ),
+        ge=170,
+        le=400,
+        unit="days",
+    )
+    max_annual_figure_age_days: int = tunable(
+        550,
+        why=(
+            "Oldest fiscal year a vendor fundamental may belong to: a year, 75 days to "
+            "file the next and one late quarter make 530 (PROV-OUT-10, DL-348)."
+        ),
+        ge=440,
+        le=800,
+        unit="days",
+    )
     barrier_history_sessions: int = tunable(
         760,
         why=(
diff --git a/docs/laws/INDEX.md b/docs/laws/INDEX.md
index 58f6807a849224000e172c5b3909aeae668d604e..dc5790bca0706d943887538019bfa0a37dd5c901 100644
--- a/docs/laws/INDEX.md
+++ b/docs/laws/INDEX.md
@@ -38,7 +38,7 @@ Each agent's law files live at `agents/<name>/laws/`:

 | Agent | `laws.md` | Green clauses | Notes |
 | --- | --- | --- | --- |
-| provider | ✅ LOCKED v1.11 (S286, DL-310) | 24 / 67 | S286 (DL-310) amends `PROV-TRG-01/02/04` and `PROV-OUT-08`: the barrier history also holds every held name; 24 / 67 unchanged. Before: S266 (DL-287) amends and re-proves `PROV-OUT-08`: barrier history ends on the run's as-of by lineage whenever the provider reaches it, missing lineage serves the fetch's UTC date, and a broken stored date fails before any fetch or history write (DRIFT-110); count unchanged; S255 (DL-269) amends and re-proves `PROV-OUT-02`: the regime records its four label thresholds; count unchanged; S251 amends `PROV-TRG-01` (every recorded data need, re-proven on graph-pull; DRIFT-082), `PROV-TRG-02` (the poll's key-and-edge bound, now green; DRIFT-086), `PROV-OUT-07` (served bars are raw; DRIFT-084) and narrows `PROV-OUT-04` (fetch time and fallback flag, now green; DRIFT-040); S249 adds and proves `PROV-TRG-05` (a `RunRequest`'s ingest serves the run's as-of whenever the provider reaches it; an unusable as-of is refused before any fetch; no run serves today; DRIFT-095); S243 adds and proves `PROV-OUT-09` (the extreme-move guard judges each ticker's newest session only; its √(n−1) ceiling stated) and amends `PROV-OUT-08`; S239 adds and proves `PROV-TRG-04` / `PROV-OUT-08` (the `BarrierHistory` per `AnalystRun`) and reconciles `PROV-TRG-02` with graph-pull; S238 adds and proves `PROV-OUT-07` (consolidated-tape volume, entitlement-respecting requests, loud refusal; DRIFT-080); DL-203 reconciles `PARAM` only; S213 adds FMP `^VIX` regime freshness evidence and proves `PROV-OUT-03` without adding clauses; S187 adds PARAM rows only; counters are clauses proven / clauses declared; S204 gives every clause a row and makes rowless clauses a hard gate |
+| provider | ✅ LOCKED v1.12 (S308, DL-348) | 25 / 68 | S308 (DL-348) adds and proves `PROV-OUT-10` (a vendor fundamental is served only while the vendor's own history dates it as recent; a withheld one is named on the quality record; DRIFT-119). Before: S286 (DL-310) amends `PROV-TRG-01/02/04` and `PROV-OUT-08`: the barrier history also holds every held name; 24 / 67 unchanged. Before: S266 (DL-287) amends and re-proves `PROV-OUT-08`: barrier history ends on the run's as-of by lineage whenever the provider reaches it, missing lineage serves the fetch's UTC date, and a broken stored date fails before any fetch or history write (DRIFT-110); count unchanged; S255 (DL-269) amends and re-proves `PROV-OUT-02`: the regime records its four label thresholds; count unchanged; S251 amends `PROV-TRG-01` (every recorded data need, re-proven on graph-pull; DRIFT-082), `PROV-TRG-02` (the poll's key-and-edge bound, now green; DRIFT-086), `PROV-OUT-07` (served bars are raw; DRIFT-084) and narrows `PROV-OUT-04` (fetch time and fallback flag, now green; DRIFT-040); S249 adds and proves `PROV-TRG-05` (a `RunRequest`'s ingest serves the run's as-of whenever the provider reaches it; an unusable as-of is refused before any fetch; no run serves today; DRIFT-095); S243 adds and proves `PROV-OUT-09` (the extreme-move guard judges each ticker's newest session only; its √(n−1) ceiling stated) and amends `PROV-OUT-08`; S239 adds and proves `PROV-TRG-04` / `PROV-OUT-08` (the `BarrierHistory` per `AnalystRun`) and reconciles `PROV-TRG-02` with graph-pull; S238 adds and proves `PROV-OUT-07` (consolidated-tape volume, entitlement-respecting requests, loud refusal; DRIFT-080); DL-203 reconciles `PARAM` only; S213 adds FMP `^VIX` regime freshness evidence and proves `PROV-OUT-03` without adding clauses; S187 adds PARAM rows only; counters are clauses proven / clauses declared; S204 gives every clause a row and makes rowless clauses a hard gate |
 | analyst | ✅ LOCKED v1.12 (S284, DL-308) | 31 / 54 | S284 (DL-308) adds and proves `ANLZ-OUT-11`: the lexicon sentiment pillar scores only headlines that name the ticker's company. S279 (DL-302) adds and proves `ANLZ-PERF-02`: the held-stop read shares one lazy Fill read across the book and retains each lineage width; no decision changes. S259 (DL-276) reconciles `PARAM` only: the bounds of `scaled_stop_atr_multiplier` follow the code, no clause changes; S255 (DL-269) adds and proves `ANLZ-OUT-10`: each scored recommendation records its constants and actual mean order; S253 adds and proves `ANLZ-IN-05` (a candidate under `required_history_bars` is scored; only fewer than `min_history_bars` rejects; DRIFT-096); S251 adds and proves `ANLZ-OUT-09` (the held-position stop check; DRIFT-074) and names the graph-pull trigger in `ANLZ-TRG-02` (DRIFT-086); DL-203 reconciles `PARAM` only; S211 adds and proves `ANLZ-OBS-06` for decision-time favourable-excursion target evidence and missing-estimate rejection; S205 rewrites `ANLZ-TYP-01` into required fields without moving the count; S198 declares and proves `ANLZ-OBS-05`; S156 citation check plus S186's `ANLZ-OBS-04`; counters are clauses proven / clauses declared; S204 gives every clause a row and makes rowless clauses a hard gate |
 | scanner | ✅ LOCKED v1.5 (S259, DL-276) | 18 / 41 | S259 (DL-276) reconciles `PARAM` only: the upper bound of `min_average_volume` follows the code, no clause changes; S251 names the graph-pull trigger in `SCAN-TRG-02` (DRIFT-085) and narrows `SCAN-TYP-01`'s version sentence (DRIFT-060); DL-203 reconciles `PARAM` only; S205 rewrites `SCAN-TYP-01` into required fields and closes DRIFT-047 without moving the count; S183's `SCAN-OUT-06`/`SCAN-OUT-07`; counters are clauses proven / clauses declared; S204 gives every clause a row and makes rowless clauses a hard gate |
 | portfolio_manager | ✅ LOCKED v1 (S70), amended **v1.12** (S259, DL-276) | 33 / 51 | S259 (DL-276) reconciles `PARAM` only: the bounds of six rows follow the code, no clause changes; S251 narrows `PM-OBS-01`/`PM-OUT-06`/`PM-STA-04` (no PM snapshot; DRIFT-039), `PM-OBS-04` (per candidate; DRIFT-065), uses emitted strings in `PM-OUT-03` (DRIFT-037), names graph-pull in `PM-TRG-02` (DRIFT-086), narrows `PM-TYP-03`'s version sentence (DRIFT-060); files DRIFT-098; S240 adds and proves `PM-IN-05`: held names weighed once per ticker at the run's own snapshot marks, a resumed run at the snapshot of the run it resumes (DRIFT-079 closed); DL-203 reconciles `PARAM` only; S220 amends and re-proves `PM-NEV-08` / `PM-OBS-03`: correlated issuers contribute on the ADR-0030 `0.50..0.90` ramp and gate detail renders applied weights; S211 adds and proves `PM-OBS-05`: reward-risk compares measured target evidence against stop risk and can reject measured upside below measured downside at the configured floor; S210 amends `PM-NEV-06`/`PM-NEV-08`/`PM-NEV-09` so concentration ratios use deployed capital and deployment-floor evidence is explicit without moving the count; S208 declares and proves `PM-OBS-04`; S197 declared and proved `PM-OBS-03`; S184 made PM-NEV-07/08/09 green and closed the v1.3 widened PM-NEV-06 and PM-TYP-03 rows; S204 gives every clause a row and makes rowless clauses a hard gate |
diff --git a/docs/laws/drift-register.md b/docs/laws/drift-register.md
index 8a24adf94c1a8da9a255f4402a077e6a730af127..0a960217891eb8437d49dcc095fe81a3b3ea529b 100644
--- a/docs/laws/drift-register.md
+++ b/docs/laws/drift-register.md
@@ -207,6 +207,7 @@ clause is **false in code**, not merely untested — the rest were demoted in ea
 | DRIFT-116 | `FORE-IDN-01` (the sentiment leg is "FinBERT-class"), `FORE-PERF-01` ("FinBERT model is injected") | The sentiment leg scores headlines with an injected FinBERT. | *[read 2026-10-26]* No caller injects a model: `agents/forecaster/entrypoint.py::build_served_bus` and `orchestration/local_pipeline.py:85` build `ForecasterAgent` without one, so the leg runs `FakeSentimentModel` (neutral 0.5 for every headline); `FinBERTModel` is built only in its own tests. The deployed loop never fires the leg (`FORE-TRG-01`); the local pipeline does, and its `Model` node records `ref` `ProsusAI/finbert` for the fake's readings. | stale-law | **CORRECTED — [chore-forecaster-image-without-torch](../sprints/chore-forecaster-image-without-torch.md), option A authorized 2026-10-26, built 2026-11-12 on its branch: laws v1.13, barrier-only image selection and sentiment records name the scorer. Merge and image closure proof are separate closeout gates.** Was: OPEN — [work-queue 141](../work-queue.md). |
 | DRIFT-117 | `FORE-IDN-01` (the return model, `forecast_return`, LightGBM) | The return leg's `Model` node names the model that produced its readings. | *[read 2026-11-12, Codex's return note on the forecaster image chore, confirmed from source]* `ForecasterAgent` falls back to `FakeReturnModel` when no return model is injected, and `agents/forecaster/agent.py:119` records `settings.return_model_ref` (default `lightgbm-gbdt`) whatever model scored, so the local pipeline labels the fake's return readings `lightgbm-gbdt`. The deployed loop never fires the leg (`FORE-TRG-01`). The sentiment leg's twin, DRIFT-116, was corrected by the chore; the spec left this one deliberately untouched. | stale-record | **CORRECTED** by S292 (DL-327, laws v1.14): `ReturnModel` declares `ref` (`FakeReturnModel` `fixed-fake-return`, `LightGBMModel` `lightgbm-gbdt`) and `agent.py` writes the scorer's own; `test_return_model_record_names_the_scorer` reads the node with and without an injected model. |
 | DRIFT-118 | `DLIB-NEV-08` | Never renders a `PASSED` verdict for a comparison no agent enforces. | *[measured 2026-11-22]* Since the reward-to-risk floor went to 0 (ADR-0027 Correction 2, 2026-09-17) every packet printed `PM gate outcome: name=reward_risk … threshold_reward_risk_ratio=0 -> PASSED (… comparison=DISCLOSURE_ONLY)`. `test_no_rendered_verdict_lacks_an_enforcing_check` accepts any PM gate's name, so it stayed green. All 43 debates with a stored packet (2026-10-01 to 2026-11-20) were ruled `revise` with a rationale naming that figure ([DL-326](../design-log.md)). | code-drift | **CORRECTED** by S291: the ratio prints as a disclosed figure with no threshold and no verdict, and a test reads the exact line. |
+| DRIFT-119 | `PROV-STA-04`, `PROV-NEV-01` | The provider never serves a stale datum as fresh and never emits unvalidated data. | *[measured 2026-12-20, the vendor's answer for each of the 503 index names]* 70 names carried 192 figures that were years old or that nothing in the answer dates, served as the latest: AZO's price-to-book is November 2008's, AFL's current ratio June 2008's, PM's price-to-book of 1,369 March 2012's; 16 banks' revenue growth has no sales history behind it and is wrong in 10 of the 11 that could be compared with their filings (JPM 109 % against 13 %). No code read the period the vendor sends with each figure ([DL-348](../design-log.md)). | code-drift | **CORRECTED** by S308: new `PROV-OUT-10`, the figure is withheld and its ticker named on the quality record. |

 ## Other agents

diff --git a/docs/laws/ledger.md b/docs/laws/ledger.md
index f0995f69436bac544db5d88b2ac7d0311f578481..b2bf6897d5bfd27c4723084a7434adb86364973a 100644
--- a/docs/laws/ledger.md
+++ b/docs/laws/ledger.md
@@ -35,7 +35,7 @@ and torn down to zero. Historical Neo4j rows remain valid evidence for the pre-S

 | Agent | Laws authored? | Clauses green / total | Status |
 | --- | --- | --- | --- |
-| provider | ✅ v1.11 (LOCKED) | 24 / 67 | 🟨 partial — **24 of 67 clauses proven** after S286 (DL-310) amends `PROV-TRG-04` and `PROV-OUT-08` (the barrier history holds every held name) and S266 (DL-287) amends and re-proves `PROV-OUT-08`: the barrier history ends on the run's as-of by lineage whenever the provider reaches it, missing lineage serves the fetch's UTC date, and a broken stored date raises before any fetch or history write (DRIFT-110); count unchanged; before that S255 (DL-269) amends and re-proves `PROV-OUT-02`: the regime records its four label thresholds; count unchanged; before that S251 (DL-260) amends four clauses to the code: `PROV-TRG-01` names every recorded data need (a bus request, an unconsumed `RunRequest`, an `AnalystRun`'s qualifying buys) and is re-proven with no bus event (DRIFT-082); `PROV-TRG-02` states the poll's key-and-edge bound and turns green (DRIFT-086); `PROV-OUT-07` says served bars are raw (DRIFT-084); `PROV-OUT-04` is narrowed to fetch time and the fallback flag and turns green (DRIFT-040, the vendor gap is work-queue 105); before that S249 (DL-256) adds and proves `PROV-TRG-05`: an ingest a `RunRequest` triggers serves that run's as-of whenever the provider reaches it (window, coverage check, regime, news and earnings anchors), an unusable as-of is refused before any fetch, and an ingest with no run serves today (DRIFT-095); before that S243 (DL-247) adds and proves `PROV-OUT-09`: the extreme-move guard judges each ticker's newest session only, against that session's cross-section, so a real extreme day in a name's history never drops it (DRIFT-088), and states the guard's √(n−1) ceiling (DRIFT-090, CORRECTED: the barrier path leans on the daily request's guard, DL-247 D4); `PROV-OUT-08` amended and re-proven; before that S239 (DL-241 D10) adds and proves `PROV-TRG-04` / `PROV-OUT-08` (the `BarrierHistory` per `AnalystRun`, one batched fetch, dropped tickers named, a failed fetch still written); before that S238 adds and proves `PROV-OUT-07`: a bar's volume is the consolidated tape's (the Alpaca feed defaults to SIP), a SIP request never ends inside the plan's 15-minute recent-data window, and a refusal fails loud with no IEX fallback (DRIFT-080); S213 sharpens and proves `PROV-OUT-03` for FMP `^VIX` freshness without adding clauses; S187 added PARAM rows only; S204 gives every clause a row and promotes missing rows to a hard gate; S169-sweep demoted `PROV-OUT-04` |
+| provider | ✅ v1.12 (LOCKED) | 25 / 68 | 🟨 partial — **25 of 68 clauses proven** after S308 (DL-348) adds and proves `PROV-OUT-10`: a vendor fundamental is served only while the vendor's own history dates it as recent, and the tickers with a withheld figure are named on the quality record (DRIFT-119); before that S286 (DL-310) amends `PROV-TRG-04` and `PROV-OUT-08` (the barrier history holds every held name) and S266 (DL-287) amends and re-proves `PROV-OUT-08`: the barrier history ends on the run's as-of by lineage whenever the provider reaches it, missing lineage serves the fetch's UTC date, and a broken stored date raises before any fetch or history write (DRIFT-110); count unchanged; before that S255 (DL-269) amends and re-proves `PROV-OUT-02`: the regime records its four label thresholds; count unchanged; before that S251 (DL-260) amends four clauses to the code: `PROV-TRG-01` names every recorded data need (a bus request, an unconsumed `RunRequest`, an `AnalystRun`'s qualifying buys) and is re-proven with no bus event (DRIFT-082); `PROV-TRG-02` states the poll's key-and-edge bound and turns green (DRIFT-086); `PROV-OUT-07` says served bars are raw (DRIFT-084); `PROV-OUT-04` is narrowed to fetch time and the fallback flag and turns green (DRIFT-040, the vendor gap is work-queue 105); before that S249 (DL-256) adds and proves `PROV-TRG-05`: an ingest a `RunRequest` triggers serves that run's as-of whenever the provider reaches it (window, coverage check, regime, news and earnings anchors), an unusable as-of is refused before any fetch, and an ingest with no run serves today (DRIFT-095); before that S243 (DL-247) adds and proves `PROV-OUT-09`: the extreme-move guard judges each ticker's newest session only, against that session's cross-section, so a real extreme day in a name's history never drops it (DRIFT-088), and states the guard's √(n−1) ceiling (DRIFT-090, CORRECTED: the barrier path leans on the daily request's guard, DL-247 D4); `PROV-OUT-08` amended and re-proven; before that S239 (DL-241 D10) adds and proves `PROV-TRG-04` / `PROV-OUT-08` (the `BarrierHistory` per `AnalystRun`, one batched fetch, dropped tickers named, a failed fetch still written); before that S238 adds and proves `PROV-OUT-07`: a bar's volume is the consolidated tape's (the Alpaca feed defaults to SIP), a SIP request never ends inside the plan's 15-minute recent-data window, and a refusal fails loud with no IEX fallback (DRIFT-080); S213 sharpens and proves `PROV-OUT-03` for FMP `^VIX` freshness without adding clauses; S187 added PARAM rows only; S204 gives every clause a row and promotes missing rows to a hard gate; S169-sweep demoted `PROV-OUT-04` |
 | scanner | ✅ v1.5 (LOCKED) | 18 / 41 | 🟨 partial — **18 of 41 clauses proven**: S259 (DL-276) reconciles `PARAM` only (the upper bound of `min_average_volume` follows the code; no clause moves); S251 (DL-260) names the graph-pull trigger in `SCAN-TRG-02` (a `MarketData` with no `SCANNED_BY` edge, found by key and edge; DRIFT-085) and narrows `SCAN-TYP-01`'s version sentence (DRIFT-060), count unchanged; S205 rewrites `SCAN-TYP-01` into required fields and closes DRIFT-047 without moving the count; S183 added and proved `SCAN-OUT-06`/`SCAN-OUT-07`; S204 gives every clause a row and promotes missing rows to a hard gate |
 | analyst | ✅ v1.12 (LOCKED) | 31 / 54 | 🟨 partial — **31 of 54 clauses proven** after S284 (DL-308) adds and proves `ANLZ-OUT-11`: the lexicon sentiment pillar scores only headlines that name the ticker's company, no pillar below two; before that S279 (DL-302) adds and proves `ANLZ-PERF-02`: the held-stop read shares one lazy Fill read across the book and retains each lineage width, no decision changes; before that S259 (DL-276) reconciles `PARAM` only (the bounds of `scaled_stop_atr_multiplier` follow the code; no clause moves) and S255 (DL-269) adds and proves `ANLZ-OUT-10`: each scored recommendation records its constants and actual mean order; before that S253 (DL-263) adds and proves `ANLZ-IN-05`: a candidate under `required_history_bars` is scored on the indicators its bars allow, each missing core indicator visible as `<metric>_missing_bars`, and only fewer than `min_history_bars` rejects (DRIFT-096); before that S251 (DL-260) adds and proves `ANLZ-OUT-09`: a held position's stop check reads the shared stop-width resolver, a close at or below the decided stop is a forced `stop` sell, a live broker stop owns the exit, an unreadable book is a fault (DRIFT-074); `ANLZ-TRG-02` names the graph-pull trigger (DRIFT-086); before that S211 adds and proves `ANLZ-OBS-06`: decision-time favourable-excursion target evidence is measured from prior settled windows, serialized, and missing evidence rejects instead of falling back to a constant target; S205 rewrites `ANLZ-TYP-01` into required fields without moving the count; S198 adds and proves `ANLZ-OBS-05`; S186 adds and proves `ANLZ-OBS-04`; S204 gives every clause a row and promotes missing rows to a hard gate · S152 declared 3 new clauses (43→46) · S169-sweep demoted `ANLZ-OBS-01` |
 | forecaster | ✅ v1.14 (LOCKED) | 30 / 57 | 🟨 partial — **30 of 57 clauses proven**; S292 (work-queue 142, DRIFT-117) amends `FORE-IDN-01` to say the return leg scores with the injected model or the fixed fake and a return `Model` node names the scorer, a partial proof, count unchanged; before that, the forecaster image chore (work-queue 141 A, DRIFT-116) amends `FORE-IDN-01` and `FORE-PERF-01` to say the sentiment leg scores with the injected model or the neutral fake and FinBERT is an offline research scorer, with partial proofs on both (the image installs the `barrier` extra only; a sentiment `Model` node names the scorer); before that, after S288 (DL-312): each claim states its return and its settlement what happened (`FORE-OUT-11`), the scorecard's return scores (`FORE-OUT-12`), both new and green; before that, 28 / 55 after S286 (DL-310): a barrier claim on every held name (`FORE-OUT-09`, `FORE-OUT-10`, `FORE-PERF-04` new and green); before that, 25 / 52 after S252 (DL-261): `FORE-TRG-01` bounds both current-run finders before props are read; local calls stay unbounded; 25 / 52 unchanged; v1.9 (S251, DL-260) names the four legs in `FORE-IDN-01`, one recorded node per prediction in `FORE-OBS-01` (DRIFT-081) and the three shadow scorecards in `FORE-IDM-03` (DRIFT-083), all still gray, count unchanged; v1.8 (S243, DL-247) amends and re-proves `FORE-FAIL-04`: a designed "no claim" records a `warning`, a missing or broken input an `error` (DRIFT-089), count unchanged; after S241 (DL-243) adds and proves `FORE-OUT-08` (each claim settled once by EXP-018's rule from a provider-written `MarketData`; `barrier_scorecard` over EXP-018's fixed climatology), `FORE-IDM-05` (settled once, one pass per run) and `FORE-FAIL-05` (void with a named reason, never a false outcome), and amends and re-proves `FORE-IDN-02`/`TRG-01`/`OUT-03`; v1.6 (S239, DL-241 D10) re-words `FORE-IN-07`/`TRG-01`/`OUT-07`/`IDM-04`/`FAIL-04`/`NEV-04` for the provider-written history, count unchanged; before that the S239 follow-up amends and re-proves `FORE-TRG-01`/`FORE-TRG-02` (the deployed graph-pull loop fires `forecast_barrier` only; count unchanged); S239 amends `FORE-IDN-02` and adds `FORE-IN-07`, `FORE-OUT-07`, `FORE-IDM-04`, `FORE-FAIL-04` (the barrier claim), each proven; 27 have a gray row |
diff --git a/pyproject.toml b/pyproject.toml
index d8d699931ca54c0c60bcac68c19a764916d89748..07a88a9bd96c4b339b366780a21d4d83b5d10973 100644
--- a/pyproject.toml
+++ b/pyproject.toml
@@ -1,6 +1,6 @@
 [project]
 name = "trading-agents"
-version = "0.139.00"
+version = "0.139.01"
 description = "An operator-controlled, single-user, agent-based trading system. Domain logic lives only in agents; the kernel is plumbing; contracts are the shared boundary."
 requires-python = ">=3.13"
 dependencies = [
diff --git a/uv.lock b/uv.lock
index 47357686586ba2f12200528eec0b5dce7d1c7960..1957505f61dc7821ec6f7edcd6909fdb7ec3fe12 100644
--- a/uv.lock
+++ b/uv.lock
@@ -3161,7 +3161,7 @@ wheels = [

 [[package]]
 name = "trading-agents"
-version = "0.139.0"
+version = "0.139.1"
 source = { virtual = "." }
 dependencies = [
     { name = "cryptography" },
````

## Appendix C — the 23 breaks, as exact replacements

Each old text occurs exactly once in its file after Appendix B. `⏎` is a line break. The files are in
`agents/provider/`; the tests marked *W* are in `test_fundamentals_withheld.py`, the others in
`test_fundamentals_dating.py`.

| # | File | Replace | With | Must go red |
| --- | --- | --- | --- | --- |
| B1 | `fundamentals_dating.py` | `if (self._as_of - newest).days > limit:` | `if False:` | `test_a_negative_equity_companys_last_positive_figures_are_withheld` |
| B2 | `fundamentals_dating.py` | `return key in _SERVED_UNDATED` | `return True` | `test_a_banks_undated_revenue_growth_is_withheld` |
| B3 | `fundamentals_dating.py` | `return key in _SERVED_UNDATED` | `return False` | `test_an_undated_figure_is_withheld_but_for_the_four_measured` |
| B4 | `fundamentals_dating.py` | `"pbAnnual": (("quarterly", "pb"), ("annual", "pb")),` | `"pbAnnual": (("annual", "pb"),),` | `test_an_annual_ratio_does_not_stand_in_for_a_withheld_quarter` |
| B5 | `fundamentals_dating.py` | `"pbAnnual": (("quarterly", "pb"), ("annual", "pb")),` | `"pbAnnual": (("quarterly", "pb"),),` | `test_an_old_annual_ratio_is_withheld_beside_a_recent_quarter` |
| B6 | `fundamentals_dating.py` | `if (self._as_of - newest).days > limit:` | `if (self._as_of - newest).days >= limit:` | `test_the_limit_is_inclusive_and_the_newest_period_counts` |
| B7 | `fundamentals_dating.py` | `limit = self._limits.annual if annual else self._limits.quarterly` | `limit = self._limits.quarterly` | `test_the_annual_limit_is_inclusive` |
| B8 | `fundamentals_dating.py` | `limit = self._limits.annual if annual else self._limits.quarterly` | `limit = self._limits.annual` | `test_the_limit_is_inclusive_and_the_newest_period_counts` |
| B9 | `fundamentals_dating.py` | `return max((period for period` | `return min((period for period` | `test_the_limit_is_inclusive_and_the_newest_period_counts` |
| B10 | `fundamentals_dating.py` | `(("quarterly", "netMargin"),)` | `(("quarterly", "peTTM"),)` | `test_figures_of_a_statement_that_stopped_in_2012_are_withheld` |
| B11 | `fundamentals_dating.py` | `(("quarterly", "salesPerShare"),)` | `(("quarterly", "eps"),)` | `test_figures_of_a_statement_that_stopped_in_2012_are_withheld` |
| B12 | `fundamentals_dating.py` | `(("quarterly", "currentRatio"),)` | `(("quarterly", "pb"),)` | `test_an_insurers_2008_current_ratio_is_withheld` |
| B13 | `fundamentals.py` | `RecentFigures(window.end, self._figure_ages)` | `RecentFigures(window.start, self._figure_ages)` | `test_the_windows_end_is_the_as_of` *W* |
| B14 | `ingest_chunked.py` | `if is_degraded_feed_note(note) or is_withheld_note(note)` | `if is_degraded_feed_note(note)` | `test_the_chunked_ingest_keeps_the_note` *W* |
| B15 | `fundamentals.py` | `self._record(figures.note(self._degraded_note_ticker_cap))` | `pass` | `test_the_withheld_tickers_are_named_once_and_bounded` *W* |
| B16 | `composite.py` | `quarterly=settings.max_quarterly_figure_age_days` | `quarterly=270` | `test_the_settings_set_the_limits` *W* |
| B17 | `fundamentals_dating.py` | `_WITHHELD_HEAD = "fundamentals_withheld"` | `_WITHHELD_HEAD = "fundamentals_degraded"` | `test_the_response_carries_the_note_and_is_not_degraded` *W* |
| B18 | `fundamentals_dating.py` | `if isinstance(value, bool) or not isinstance(value, (int, float)):` | `if False:` | `test_an_undated_figure_is_withheld_but_for_the_four_measured` |
| B19 | `fundamentals_dating.py` | `self._withheld[: max(1, ticker_cap)]` | `self._withheld` | `test_the_withheld_tickers_are_named_once_and_bounded` *W* |
| B20 | `settings.py` | `270,⏎` | `271,⏎` | `test_the_settings_set_the_limits` *W* |
| B21 | `fundamentals_dating.py` | `if len(served) < len(metrics):` | `if not served:` | `test_the_withheld_tickers_are_named_once_and_bounded` *W* |
| B22 | `fundamentals.py` | `figure_ages or FigureAgeLimits()` | `FigureAgeLimits()` | `test_the_settings_set_the_limits` *W* |
| B23 | `fundamentals_dating.py` | `"epsGrowthTTMYoy": (("quarterly", "eps"),),⏎` | *(nothing: delete it)* | `test_every_figure_has_a_history_that_dates_it` |

---

## Planner's verification — 2026-12-21

Kit OneDrive `wq150-2026-12-20/handback/`.

- **Blobs:** each of the 12 Appendix B files on `09e42822` has the blob this spec names (read with `git rev-parse HEAD:<path>` against the spec on `fe846fae`). The branch changes those twelve, the two new test files, this spec and the sprint README, nothing else; no existing test and not the fixture. In this spec the builder changed only its own sections, the Status line and the success factors. No file of the branch has CRLF line ends.
- **Breaks:** the kit's `s308_breaks.py` against the builder's tests: 23 of 23 red, each on its named test, the tree clean after (`breaks_builder.txt`).
- **The planner's tests in place** of the builder's, with the provider's suite and `tests/test_glossary_pins_analyst.py`: 350 passed, 2 skipped (the two network tests); the builder's files restored after (`planner_tests.txt`).
- **The step the builder could not run:** `scripts/check_dependency_audit.py` in `../ta-s308`, exit 0, only the four accepted advisories (`audit.txt`). The planner did not repeat the rest of `make ci`: the remote gate ran all 16 steps on the same commit.
- **Gate:** `make gate-ran` from `../ta-s308`, `HEAD` checked first: GATE PROVEN for `09e42822` (CI, CodeQL, Security Findings, attempt 1; `gate.txt`).
- **CodeQL:** 151 open on the branch against S307's 151, the same alert numbers, rule, severity and path; 0 errors (`codeql_open_sprint308.txt`, now the baseline).
- **`main`:** fast-forwarded `fe846fae` → `09e42822`, tag `v0.139.01`.
- **F1 (a), $0:** the kit's `effect.py` pointed at the merged code (`effect_merged.py`), on the 503 answers saved 2026-12-20: *70 names lose 192 figures; no score left: []*, its whole output equal to the prototype's `effect.txt` (`f1_effect.txt`).
- **F1 (b), $0:** the live Finnhub source on the merged code, built by `market_source_from_settings` from `main`'s `.env` (limits 270 and 550), asked for AAPL, AFL, JPM and PM as of 2026-12-21 (`f1_live.py`, `f1_live.txt`): AAPL 11 figures, whole; AFL 10, without `currentRatioQuarterly`; JPM 9, without `currentRatioQuarterly` and `revenueGrowthTTMYoy`; PM 6, without the five book figures; one note, `fundamentals_withheld:3:AFL,JPM,PM:no_recent_period`, and no `*_degraded` one.
- **Deploy**, on the operator's word (*"deploy"*, 2026-12-21). Nothing under `orchestration/` or `infra/` moved since `s307`'s `08a2140f`, and every injected pack on the 18 targets decodes to the repository's file, so an image-only retag. Images `s308` from `v0.139.01` (run 50729014866, 15 of 15). The master first, then the fifteen, then `dispatcher-cron` and `status-cron`, 04:36:27 to 04:42:40 UTC, 18 of 18 `Succeeded`; all 18 targets equal to the snapshot taken before it but for the tag, the KEDA rule on 16 of 16, both crons unchanged, the latest revision ready on 16 of 16 (`deploy_verify_s308.txt`). `DeployRecord` `deploy:2026-12-21T04:43:53.359271+00:00:s308:09e42822…`. 0 `Fault`s dated 2026-12-21. The retag started the `operator` app, and its OpenAI key was refused again: seven `Escalation`s, 04:39:36 to 04:43:37 UTC, each naming `openai` (the account still has no credit). So S307's F2 (a) read of 2026-12-21 22:00 UTC should now tell the `operator` app twice, once for Saturday's run and once for today's, which the restarts of 22:30 join, since a run is a UTC date.
- **Not done:** F2, the first `sched-` run on `s308` (one withheld note, no new `*_degraded` one, PM without `pbQuarterly`, ACCEPTANCE PASS; the first debated order after it: no role rests its case on the note).
- **F2, 2026-12-25: PASS** on `sched-2026-12-21`: one `fundamentals_withheld` note, none `*_degraded`, PM without `pbQuarterly`, ACCEPTANCE PASS; GM and MET debated, no role names the note. The row is in [functionality-checks](../laws/functionality-checks.md). Work-queue 150 closed.
