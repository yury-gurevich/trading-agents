# Sprint 305 — The debate packet states what every source-owned key means

**Phase:** Etalon-first continuous improvement (DL-19)
**Branch:** `sprint-305-the-debate-packet-states-what-every-source-owned-key-means`
**Status:** MERGED 2026-12-09 — `0.138.00`, fast-forwarded to `25b762a5` (the builder's `a462ad43` with `main`'s docs commit `8c30ddc0` merged in; both GATE PROVEN), tag `v0.138.00`; built by Codex (`7bc252ca`, closeout `a84e4f99`, `a462ad43`), 13 / 13 breaks red against its tests; the planner's tests 52 passed in place of the builder's; 17 of 17 Appendix B blobs equal the prototype's; the planner's `make ci` exit 0, all 16 steps (5,665 passed, 100.00 %, audit clean: the builder's sandbox had blocked it); CodeQL 151 against 147, the four added warning-level `py/implicit-string-concatenation-in-list` in the builder's `tests/test_glossary_packet.py` and `tests/veto_context_glossary_fixtures.py` (expected strings split on purpose), 0 errors; F1 PASS (MSFT and EMR re-rendered from the live graph on merged `main` equal the prototype's byte for byte, 74 and 69 keys glossed, none without a meaning); DEPLOYED 2026-12-09 on the operator's word given in advance ([DL-342](../design-log.md) amendment 1): images `s305` built from `v0.138.00` (run 48067657773, 15 of 15); the 16 apps and both jobs retagged 00:14 to 00:21 AEDT (13:14 to 13:21 UTC 2026-12-08), 18 of 18 `Succeeded` and equal to the snapshot taken before it but for the tag (every injected pack already equal to the repo's; 0 pack lines moved since `3278513a`); `DeployRecord` written; rollback apps and `status-cron` `s303`, `dispatcher-cron` `s304` (never while the fleet is stopped); F2 owed (the first debated order on `s305`)
**Version:** `0.137.01` → **`0.138.00`** (feat: the deliberator's evidence packet gains the meaning of every source-owned key it shows)
**Effort:** M
**Decisions:** [DL-342](../design-log.md) (nine decisions, each with what it ruled out) · [DL-250](../design-log.md) amendment 2 (no debate role gets the internet; terms are defined in the prompt) · [DL-186](../design-log.md) (the traps in the names) · work-queue 97 (c)

> **Why a feat.** Every debated order's evidence packet, which the defender, the challenger and the
> judge all read, marks each value map with its owner and gains one line per key those maps show,
> saying what the key means in this system; the deliberator's law gains a clause. Full cycle: Python
> modules are added. Nothing outside the deliberator changes at run time.

---

## 🔴 MUST RULE — read the laws for every element you touch, BEFORE you write any code

**This is a gate, not advice. Do not open an editor until step 5 is done.**

| Location | What lives there | How to treat it |
| --- | --- | --- |
| `agents/deliberator/laws/laws.md` | The deliberator's **locked constitution** (v1.20) | **LOCKED.** This sprint's amendment to v1.21 is given in full in Appendix B; apply it, never edit it |
| `agents/deliberator/laws/test-plan.md` | Proven (🟩) vs unproven (⬜) per clause | The new row and the widened `DLIB-NEV-09` row name your tests: keep the names |
| `docs/laws/*.md` | Conventions, ledger, INDEX, drift register | `drift-register.md` is the one file you may append to |

Binding sections here: **`OUT`**, **`NEV`**.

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

**Yes — one new clause, no contracts change.** `DLIB-OUT-11` (each debated order's packet marks every
source-owned value map with its owner and, after the facts and before the score arithmetic, states
once the meaning of each key those maps show, every meaning pinned by a test to the code that
computes or serves the value; a key with no recorded meaning is one line saying so; only the lines
that carry a map are read). The `DLIB-NEV-09` row of the test plan names the new pin tests. The
amendment to v1.21, both test-plan rows and both rollups (37 / 68 → 38 / 69) are in Appendix B.

### Element → law map

| Element you will touch | Law file(s) to read first | Why it binds |
| --- | --- | --- |
| `agents/deliberator/glossary*.py` (five new) | deliberator `laws.md` + `test-plan.md`; `docs/laws/conventions.md` | `DLIB-OUT-11` (the glossary), `DLIB-NEV-09` (a meaning only where a test pins it to its code) |
| `agents/deliberator/context.py`, `context_values.py`, `context_market.py` | the same; `DLIB-OUT-08` (the arithmetic stays last), `DLIB-OUT-10` (the facts before it) | `DLIB-OUT-11` (the owner marks, the block's place, the boundary line) |
| `agents/deliberator/prompt_recipe.py` | the same; `DLIB-NEV-10` | every module that builds the prompt is in the recipe |
| `tests/test_prompt_recipe.py` | none beyond the above | its walk now reads import statements, so a module that exports only data is seen |
| `docs/laws/INDEX.md`, `docs/laws/ledger.md` | none (rollups) | 38 / 69 |

⚠️ **Every line the packet holds today stays byte for byte, except the boundary line and the four
map prefixes.** The glossary goes after the past fills and before the score arithmetic. Every
existing deliberator test passes unchanged but four, named in the Test plan (V1, T4, L1, Q1), and
`tests/test_prompt_recipe.py`, which Appendix B changes. If your change would alter another, stop and
report.

---

## Goal

Every debated order's evidence packet says whose each value map is — the analyst's
(`analyst-owned{…}`), the scanner's (`scanner-owned{…}`) or Finnhub's (`finnhub-owned{…}`) — and,
after the facts and before the score arithmetic, states once what each key those maps show means in
this system: its unit, its scale, and for a 0-100 sub-score the bands that produce it and which way
they point. Every statement is copied from the code that computes the value, and a test reads that
code back. A key with no recorded meaning is one line saying so. The boundary line that tells the
roles the keys' units and scope are unknown is replaced by one that says where their meanings are.

## Why (context)

DL-250 amendment 2 decided that no debate role gets the internet and every term is defined in the
prompt; work-queue 97 (c) is that glossary. DL-186 measured what the roles misread without it: `pe=30`
is a 0-100 sub-score, not the ratio; two different metrics are both called `relative_strength`; the
`_pct` keys come on different scales; the contrarian bands are unstated. S303 put the remaining
computed facts in with their units; this is the last piece of DL-250's *"ALL OF IT"* bar the
barrier forecast.

### Measured, 2026-12-08 — read these before designing

| Claim | Value | How it was measured |
| --- | --- | --- |
| The keys | 49 stored packets (2026-08-07 to 2026-12-07) show 75 (owner, key) pairs: analyst `quant_metrics` 59; scanner candidate `metrics` and verdict `features` the same 5; provider `fundamentals` 11, Finnhub fields; 74 distinct names (`relative_strength` is both the analyst's and the scanner's) | *[measured]* the live graph, read-only, kit `measure_keys.txt` |
| The two `relative_strength`s | the analyst's: ticker return minus benchmark return, in percentage points (6.0 on 110/100 against 104/100); the scanner's: the ticker's own return, a fraction (0.10 on 110/100) | *[measured]* `compute_relative_strength`, `scanner.domain.filters._features`, run on known series |
| Three scales under `_pct` | `atr_pct`, `sma_distance_pct`, `ema_spread_pct`, `nw_deviation_pct` are percent points; `favorable_excursion_pct` is a fraction (3/102 on a known series) | *[measured]* the analyst's functions on known series |
| Four scores read a value the packet does not show | `stochastic_k_score` (%D), `macd_histogram_score` (the MACD line), `obv_score` (OBV's signal line), `geometric_pattern_score` (the pattern's name) | *[measured, read]* `technical_rules*.py` |
| The bands are code constants | every cut-point and score in `technical_rules*.py`, `relative_strength.py` and `fundamental_rules._FUNDAMENTAL_RULES`; the periods are `AnalystSettings` tunables, so the glossary states the bands and not the periods | *[measured, read]* |
| What it looks like | MSFT (`pm-run-4d2e8db1c6db4b1f84a088780fd47086`): 14,383 → 25,503 characters, 74 keys glossed, none without a meaning; every stored line byte-identical but the boundary line and the owner marks | *[measured]* the prototype on the live graph, kit `render_msft.txt` |
| Input tokens | MSFT 4,745 → 7,715 a packet (+2,970); 5 calls a debate, so about +15,000 input tokens a debated order, part cached in round 2 | *[measured]* `o200k_base` (an estimate of `gpt-5.5`'s tokenizer), kit `packet_tokens.txt`, `debate_llm_calls.txt` |
| The recipe test's blind spot | dropping `glossary_technical` from `PROMPT_MODULES` stayed green on `main`'s walk, which follows only functions and classes; reading import statements leaves the same difference as before, exactly `kernel.deliberation_verdicts` and `kernel.llm` | *[measured]* kit `s305_breaks_before_closure_fix.txt` |

---

## Scope — and what is deliberately NOT here

1. **The tests first** (five new test files and two support modules; four existing tests amended),
   seen red on the unchanged code.
2. **Five new modules** in `agents/deliberator/`: `glossary_bands.py` (the band tables as data and
   `band_text`), `glossary_technical.py` (the technical keys), `glossary_analyst.py` (every analyst
   key), `glossary_sources.py` (the scanner's and Finnhub's keys), `glossary.py` (`OWNERS`,
   `MEANINGS`, `GLOSSARY_HEADER`, `NO_MEANING`, `glossary_lines`).
3. **`context_values.py`**: `owned_map(owner, entries)`; `source_metric_map(values, owner)`;
   `quant_metrics` marks its map `analyst`; the new `SOURCE_VALUE_BOUNDARY`.
4. **`context.py`**: the scanner's maps marked `scanner`; the glossary after the last fact and before
   the arithmetic. **`context_market.py`**: the fundamentals marked `finnhub`.
5. **`prompt_recipe.py`**: the five modules in `PROMPT_MODULES`. **`tests/test_prompt_recipe.py`**: its
   walk reads import statements.
6. **`tests/fixtures/glossary_live_keys.json`**: the 75 measured pairs.
7. **Law cycle to v1.21**; test plan; both rollups. **The version**: `0.138.00` in `pyproject.toml`,
   and the package's one line in `uv.lock`, by hand.

### Out of scope (do NOT build this sprint)

- **Renaming any key** (work-queue 97 (b)). The producers keep their names; the glossary explains them.
- **The barrier forecast** (work-queue 99), **risk figures for the order and the book**, **GEPA**
  (97 (d)).
- **No change to `contracts/`, the analyst, the scanner or the provider.** The meanings are copied
  into the deliberator and pinned by tests that read the producers' code (DL-342 D1).
- **No change to the role prompts, the judge or the debate's flow.** Only the packet grows.
- **S255's arithmetic line** (*"a 0-100 band score in which 50 is neutral"*) stays as it is (DL-342's
  finding: 50 is the signal-selection zero, pinned by S255).
- **No deploy.** The planner deploys after merge, on the operator's word.

### The road not taken (LAW-06)

- **Importing the producers' tables at run time.** Rejected: agents never import agents.
- **A glossary in `contracts/`.** Rejected: a fidelity decision path, and the meanings are the reader's.
- **Each producer publishing its meanings on the bus.** Rejected: a contract change in three agents to
  carry text.
- **The glossary in the role system prompts, where it would be cached.** Rejected: the three system
  prompts are hashed, compiled artefacts, and the keys shown vary by order.
- **A meaning beside each value inside the maps.** Rejected: the maps stop being the producers' own,
  and the scanner's two maps repeat keys.
- **All 75 keys every time.** Rejected: it defines keys the packet does not show.
- **Stating the periods** (14-day RSI and the like). Rejected: they are tunables, and the sentence would
  go stale unseen.
- **`provider-owned` for the fundamentals.** Rejected: the provider passes Finnhub's fields through and
  defines none of them.

---

## The design decisions — made, and recorded in DL-342

1. **The glossary is data in the deliberator, copied from the producers' code; every statement is
   pinned by a test that reads that code** (`DLIB-NEV-09`).
2. **Each map names its owner** (`analyst-owned{`, `scanner-owned{`, `finnhub-owned{`); the boundary
   line says where the meanings are.
3. **One block after the past fills and before the score arithmetic:** the header, then one line
   `owner.key: meaning` per key shown, owners analyst, scanner, Finnhub, keys A to Z; a key with no
   meaning gets `NO_MEANING`.
4. **Only the four lines that carry a map are read** (`Analyst recommendation for`, `Scanner candidate
   for`, `Scanner verdict for`, `Fundamentals for`).
5. **Bands and units stated; periods not.** The four pillar keys point at the score arithmetic.
6. **The live key set is pinned** by `tests/fixtures/glossary_live_keys.json`.
7. **The recipe test reads import statements.**
8. **`DLIB-OUT-11` added and proven; v1.21, 38 / 69; `0.138.00`.**
9. **The deploy is the operator's word.**

---

## Blast radius — measured 2026-12-08

| What | Detail |
| --- | --- |
| Files changed | 5 new modules (`glossary.py` 60 lines, `glossary_analyst.py` 104, `glossary_bands.py` 148, `glossary_sources.py` 46, `glossary_technical.py` 111); `context.py` (→ 168), `context_values.py` (→ 81), `context_market.py`, `prompt_recipe.py` (→ 94), `tests/test_prompt_recipe.py` (→ 188), `tests/fixtures/glossary_live_keys.json`, the deliberator's `laws.md` and `test-plan.md`, `docs/laws/INDEX.md`, `docs/laws/ledger.md`, `pyproject.toml`, `uv.lock`: Appendix B's 17 files. Tests: five new files and two support modules, four amended |
| Agents affected | the deliberator only: the manager builds the packet; the two debaters and the judge read it |
| Contract change? | no |
| Graph vocabulary change? | no (no new read, no write) |
| New env keys / tunables | none |
| Prompt recipe | `prompt_recipe_hash` changes (five modules join `PROMPT_MODULES`, and three context modules change); the three role prompts' `system_prompt_hash` do not |
| Deploy implication | after merge, the planner, on the operator's word: images from merged `main`, an image-only retag |
| Rollback | retag back to the previous image; no data to undo |

---

## Steps, in order

1. **Read the laws** (MUST RULE above) and write the Law reading record.
2. **Write the tests** of the Test plan and run, on the unchanged code, with
   `PYTHON_DOTENV_DISABLED=1`:
   `uv run --no-sync pytest tests/test_glossary_packet.py tests/test_glossary_pins_technical.py tests/test_glossary_pins_units.py tests/test_glossary_pins_analyst.py tests/test_glossary_pins_scanner.py tests/test_score_arithmetic.py tests/test_veto_context_batch.py tests/test_veto_context_value_labels.py orchestration/tests/test_veto_stage.py tests/test_prompt_recipe.py --no-cov -q -p no:cacheprovider --continue-on-collection-errors`.
   Expected: **3 failed, 17 passed, 6 errors** (the errors are the collection of the five new files
   and `tests/test_veto_context_batch.py`: each imports a module that does not exist yet; the three
   failures are V1, L1 and Q1).
3. **Apply Appendix B** with `git apply`; `git hash-object` on its 17 files must print its blob ids.
4. **The same command again**: **52 passed**.
5. **Plant the 13 breaks of Appendix C**, one at a time; each must go red on its named tests.
6. **`make ci`**, redirected to a file, never piped.
7. **Fill the handback sections** at the bottom of this file.

---

## Test plan

Two support modules, no tests of their own:

- **`tests/glossary_probes.py`** (module docstring `Agent: tooling`): `START = date(2026, 1, 5)` (a
  Monday); `first_match(bands, default, value)`, the score the glossary's words give (the first band
  whose test holds, `lt` `<`, `le` `<=`, `gt` `>`); `probes(bands)`, every cut, 1e-6 either side of
  it, and 1e6 beyond both ends; `dated(closes, *, ticker="AAPL", start=START, spread=1.0,
  volumes=None)`, one `OHLCVBar` a calendar day, high and low `spread` either side, volume 1,000
  unless given; `technical_metrics()`, the analyst's own `score_technical` on S255's 250-bar fixture
  series (`tests/score_arithmetic_analyst_support.bars`, sorted by date) with `AnalystSettings()`,
  returning the bars and the metrics; `fixture_metrics()`, every `quant_metrics` value of
  `scored_order(AnalystSettings())`.
- **`tests/veto_context_glossary_fixtures.py`**: `OLD_SOURCE_BOUNDARY` (today's line) and
  `NEW_SOURCE_BOUNDARY` (Appendix B's, written out, not imported); `with_glossary(packet, *, analyst)`,
  a frozen pre-S305 packet as S305 renders it: the boundary replaced, the four prefixes
  `quant_metrics=`, `metrics=`, `features=` and `Fundamentals for AAPL: ` moved from
  `source-owned-units-scope-unknown{` to their owner, and, appended, the header and the frozen lines:
  `analyst.composite_score`, `analyst.history_bars`, `analyst.relative_strength` (only when
  `analyst=True`), then `scanner.beta`, `scanner.return_5d`, `finnhub.pe`, `finnhub.roe` — the last
  three with the no-meaning text. **Write every expected string out in full; never import it from the
  module under test.**

| # | Test | File | Must prove |
| --- | --- | --- | --- |
| P1 | 🎯 `test_every_owned_key_has_one_meaning_between_the_fills_and_the_arithmetic` | `tests/test_glossary_packet.py` | on S255's recorded order (`tests.score_arithmetic_support.recorded_order`, `packet`): the header right after the `Past fills in <ticker>` line; `arithmetic_lines(...)` last; between them exactly one line per key of the owner-marked maps above (not counting a `News for` line), owners in `OWNERS` order then A to Z, each `owner.key: ` + `MEANINGS[owner].get(key, NO_MEANING)`; at least one analyst key with a meaning — `DLIB-OUT-11` |
| P2 | `test_the_maps_name_their_owner_and_every_owner_is_glossed` | the same | on S255's full lineage (`linked_graph(graph, full=True)`, AAPL): `SOURCE_VALUE_BOUNDARY` equals the fixture's `NEW_SOURCE_BOUNDARY` and is the packet's third line; `quant_metrics=analyst-owned{`, `; metrics=scanner-owned{`, `; features=scanner-owned{`, `Fundamentals for AAPL: finnhub-owned{`; no `source-owned-units-scope-unknown`; the three owners all present; the lines after the header exactly as P1 builds them — `DLIB-OUT-11`, `DLIB-NEV-09` |
| P3 | `test_a_key_with_no_meaning_says_so_and_a_key_in_two_maps_is_defined_once` | the same | `glossary_lines` of a `Scanner candidate` and a `Scanner verdict` line that share `beta` and `return_5d`: the header, `scanner.beta`'s meaning, `scanner.return_5d: ` + `NO_MEANING` — three lines — `DLIB-OUT-11` |
| P4 | `test_a_headline_cannot_add_a_key_and_no_map_means_no_glossary` | the same | `[]` for a `News for X: analyst-owned{rsi=99} \| quiet day` line, for a line with no map, and for `Analyst recommendation for X: quant_metrics={}` — `DLIB-OUT-11` |
| P5 | `test_the_keys_measured_live_are_exactly_the_keys_defined` | the same | the fixture's keys, owner by owner, equal `MEANINGS`' keys; 75 in all — `DLIB-OUT-11` |
| N1 | 🎯 `test_every_stated_band_is_the_analysts_score` (parametrized on the 10 keys of `SINGLE_INPUT_BANDS`, sorted) | `tests/test_glossary_pins_technical.py` | at every probe the analyst's own scorer (`score_atr`, `score_bollinger`, `score_choppiness`, `score_ema_crossover`, `score_kernel`, `score_relative_strength`, `score_rsi`, `score_rsi2`, `score_sma_distance`, `score_williams`) equals `first_match`; the text starts `0-100 sub-score: ` and holds ` if <raw key> ` — `DLIB-NEV-09`, `DLIB-OUT-11` |
| N2 | `test_each_band_scores_the_raw_key_it_names` | the same | on `technical_metrics()`, each band key but `rs_score` equals its scorer applied to the raw key the table names — `DLIB-NEV-09` |
| N3 | `test_the_scores_that_read_a_value_not_shown` | the same | known answers: `score_stochastic` (10,10) 80, (10,30) 65, (90,90) 20, (90,70) 35, (50,50) 50; `score_macd` (1,1) 75, (−1,1) 60, (−1,−1) 25, (1,−1) 45, (0,0) 45; `score_obv` (2,1) 70, (1,1) 35, (0,1) 35; `score_golden_cross` True 75, False 25; `score_turnaround` True 75, False 50; the bullish set equals `technical_rules_pattern._BULLISH_PATTERNS`, each 65 at confidence 0.5, `double_top` 35; and the phrases of Appendix B's text for each of the six keys — `DLIB-NEV-09` |
| N4 | `test_each_raw_value_is_the_named_indicator_in_its_stated_unit` | the same | on `technical_metrics()`, each of the 15 raw technical keys equals the analyst's named function with `AnalystSettings()`' periods: `atr_pct` = `atr` / last close × 100; `rsi`, `rsi2`; `bollinger_position`; `sma_distance_pct`; `ema_spread_pct`; `macd_histogram` = MACD line − signal; `stochastic_k` = %K; `williams_r`; `choppiness`; `obv`; `golden_cross` 1 or 0; `nw_deviation_pct`; `geometric_pattern` = the pattern's confidence; `turnaround` 1 or 0; and the phrases `in percent points of the last close (3.5 means 3.5 %)` and `the MACD line minus its signal line, in usd per share` — `DLIB-NEV-09` |
| U1 | `test_the_percent_point_and_range_claims_hold_on_known_series` | `tests/test_glossary_pins_units.py` | on known series: RSI 100 on a rise, 0 on a fall; `sma_distance` 9/101 × 100 on nine 100s and a 110; EMA spread 0 when flat; Bollinger 1 and 0 at its clamps; Williams 0 and −100; stochastic (100, 100) on a rise; Nadaraya-Watson equal to its Gaussian-weighted known answer (bandwidth 8, lookback 20); choppiness of a trend below a zigzag's, both within 0-100; OBV (9, 5.5) on five bars; a golden cross; the turnaround on Friday-to-Monday bars (True, False, False with a later bar, None with two); the three pattern confidence caps at most 1; ten phrases of Appendix B's text — `DLIB-NEV-09` |
| A1 | `test_the_fundamental_bands_are_the_analysts_table` | `tests/test_glossary_pins_analyst.py` | `FUNDAMENTAL_RULES` equals `fundamental_rules._FUNDAMENTAL_RULES`; P/E 41.92 scores 30; a negative P/E scores nothing; `pe`'s whole line; `roe` ends `else 55 if the value > 5; else 25.` — `DLIB-NEV-09` |
| A2 | `test_each_finnhub_field_is_passed_through_and_read_in_order` | the same | `FINNHUB`'s keys equal `fundamentals_parse._FUNDAMENTAL_KEYS`; `_parse_metrics` returns exactly the 11 served values and drops another; for each rule a later key is read only when the earlier ones are absent; `only when` in a key's text exactly when it is not its rule's first — `DLIB-NEV-09` |
| A3 | `test_the_pillars_are_zero_to_one_and_stated_by_the_arithmetic` | the same | the arithmetic's first line states `technical_score = `, `fundamental_score = `, `composite_score = `, `confidence = `; each fixture value within 0-1; each text ends `score arithmetic at the end of this packet states.` — `DLIB-NEV-09` |
| A4 | `test_sentiment_is_the_weighted_net_tone_over_one_hundred` | the same | `batch_headline_weights` and `subject_sentiment` on two tickers' headlines: raw (100 × 1 + 0 × 0.5) / 1.5 and the seven counts; an AAPL-only headline kept and one filtered; `score_candidate` on one positive and one negative headline: `sentiment_score` 0.5; the phrases — `DLIB-NEV-09` |
| A5 | `test_the_counts_count_what_they_say` | the same | `history_bars` = the fixture's bars; `indicators_available` = the technical sub-scores but `rs_score`; `fundamentals_available` = the fundamental sub-scores present — `DLIB-NEV-09` |
| A6 | `test_the_relative_strength_is_a_spread_in_percentage_points` | the same | `compute_relative_strength` of 100 → 110 against 100 → 104 over 20 bars is 6.0; the phrases — `DLIB-NEV-09` |
| A7 | `test_the_excursion_is_a_floored_median_fraction` | the same | `trailing_favorable_excursion` on closes 100 to 105 (horizon 2, 3 windows): 3/102 from 3 samples; a falling series 0.0; before the first bar `None`; the horizon and window keys equal `AnalystSettings`' — `DLIB-NEV-09` |
| S1 | `test_each_scanner_feature_is_what_the_glossary_says` | `tests/test_glossary_pins_scanner.py` | `scanner.domain.filters._features` with `ScannerSettings(beta_min_observations=2)`: `latest_close` 110, `average_volume` 35, `relative_strength` 0.10, `beta` = `statistics.covariance` / `variance` of the returns on the shared dates, `days_to_earnings` 3, and −2 for a past date; the phrases — `DLIB-NEV-09` |
| S2 | 🎯 `test_every_meaning_the_glossary_states_has_a_pin` | the same | a registry `PINS`, owner → key → the test function that pins it, covering every key of `MEANINGS` and no other; every pin is a `test_` function of its module — `DLIB-NEV-09`, `DLIB-OUT-11` |
| V1 | `tests/test_score_arithmetic.py::test_old_and_missing_recommendations_keep_the_main_packet` (amended) | — | the two frozen main packets compare to `with_glossary(with_block(...), analyst=True)` and `analyst=False`; the docstring cites `DLIB-OUT-08 / DLIB-OUT-10 / DLIB-OUT-11` |
| T4 | `tests/test_veto_context_batch.py::test_the_block_sits_before_the_arithmetic_and_the_boundary_names_it` (amended) | — | `GLOSSARY_HEADER` imported at the module's top; the arithmetic last; the header right after the seven lines; every line between them starts `analyst.`, `scanner.` or `finnhub.`; the docstring adds `DLIB-OUT-11` |
| L1 | `tests/test_veto_context_value_labels.py::test_full_context_names_available_value_units_and_boundaries` (amended) | — | the three prefix assertions read `quant_metrics=analyst-owned{composite_score=0.61`, `features=scanner-owned{beta=1.1, return_5d=0.08}`, `Fundamentals for AAPL: finnhub-owned{` |
| Q1 | `orchestration/tests/test_veto_stage.py::test_veto_context_renders_quant_signals_to_all_three_roles` (amended) | — | each role's context holds `quant_metrics=analyst-owned{` and `analyst.composite_score: the analyst's blend`; the docstring `DLIB-OUT-11: analyst metrics and their meanings reach all three roles.` |
| R1 | `tests/test_prompt_recipe.py::test_the_deliberator_declares_every_module_that_builds_its_prompt` (Appendix B) | — | catches a glossary module missing from `PROMPT_MODULES` (break B10) |

---

## Success factors

- [x] Appendix B's 17 files carry its blob ids.
- [x] 19 new tests (N1 parametrized ten ways) and four amended, red on the unchanged code (3 failed,
  17 passed, 6 collection errors), green after (52 passed).
- [x] Each of the 13 breaks of Appendix C planted, seen red on its named tests, restored.
- [x] Law deliberator v1.21, its test plan and both rollups as Appendix B gives; `check_law_coverage` passes.
- [x] No Python module outside Appendix B changed; no existing test changed but V1, T4, L1 and Q1.
- [x] The Law reading record filled before the first change.
- [ ] `make ci` exit 0, 100.00 % coverage, redirected to a file.

---

## Traps

🪤 **Write every expected string out.** A test that imports the sentence it checks from the module
under test proves nothing; the phrases are pinned by typing them.
🪤 **S255's fixture packets have no arithmetic, so the glossary ends them** (V1's `with_glossary`
appends it); a packet with arithmetic has the glossary just before it (P1, T4). Both are right.
🪤 **`relative_strength` is two metrics.** The analyst's is in percentage points and measured against
the benchmark; the scanner's is a fraction of the ticker's own return. A test that checks one against
the other's text must fail (B12).
🪤 **`rs_score` is a band key but not an indicator** (`indicators_available` counts the others), and
it reads `relative_strength`, which `score_technical` does not compute (N2 skips it).
🪤 **`_features` needs `beta_min_observations=2`** on a six-bar series, or `beta` is absent.
🪤 **The turnaround reads weekdays.** `START` is a Monday; build Friday-to-Monday bars from
`START + 4 days`.
🪤 **`tests/test_prompt_recipe.py` is Appendix B's.** Do not edit it by hand.
🪤 **Module size.** `orchestration/tests/test_veto_stage.py` is 194 lines and Q1 adds one; keep every
file under 200.
🪤 **Never run `uv lock`.** Appendix B changes the package's one version line in `uv.lock` by hand.
🪤 **Apply Appendix B with `git apply`; never retype it.**

---

## Guardrails (every sprint)

- No agent imports another agent; kernel imports nothing above it (`import-linter`). Tests may import
  any agent.
- Every module < 200 lines (warn at 150). 📌 The planner's files: `tests/test_glossary_pins_analyst.py`
  **180**, `tests/test_glossary_pins_technical.py` **177**, `tests/test_glossary_pins_scanner.py`
  **154**, `tests/test_glossary_packet.py` **118**, `tests/test_glossary_pins_units.py` **85**,
  `tests/glossary_probes.py` **73**, `tests/veto_context_glossary_fixtures.py` **56**.
- Module docstring declares `Agent:` / `Role:` / `External I/O:`.
- `make ci` **every step** green, **100.00 %**. **Never measure the gate through a pipe.**
- The version bump is Appendix B's; no `uv lock`, no `uv sync`.
- Secrets never through the worktree — the worktree has **no `.env`**, and nothing here needs one.

---

## Sequencing after merge (the planner's)

1. Run the planner's tests in place of the builder's; 13 breaks against the builder's tests; the
   planner's own `make ci`; push; **`make gate-ran`** from `../ta-s305` (check the SHA); CodeQL
   set-diff against 147 after the branch's CI; fast-forward `main`; tag `v0.138.00`.
2. **F1, $0:** on merged `main`, kit `wq97c-2026-12-08/render_live.py` re-renders MSFT
   (`pm-run-4d2e8db1c6db4b1f84a088780fd47086`) and EMR (`pm-run-cdc789377e744df0ad35d6a954257885`)
   from the live graph (read-only, no LLM call): the output equals the prototype's byte for byte (kit
   `render_msft.txt`, `render_emr.txt`); MSFT's stored lines all present but the boundary line and the
   owner marks; no key without a meaning.
3. **Deploy, on the operator's word:** images from merged `main`, an image-only retag.
4. **F2, the first debated order after the deploy:** the stored packet's maps are owner-marked and its
   glossary lines equal `glossary_lines` of its own facts; no `no meaning recorded` line (or each one
   named as a new key); every LLM call carries a `prompt_recipe_hash` computed on merged `main`, and the
   three `system_prompt_hash` values are unchanged; no order fails open; input tokens a call against
   the night before (about +3,000 estimated).

---

## Handover — paste this to Codex

```text
You are building Sprint 305 in the worktree ../ta-s305, on the branch
sprint-305-the-debate-packet-states-what-every-source-owned-key-means. Never work on main.

Read docs/sprints/sprint-305-the-debate-packet-states-what-every-source-owned-key-means.md, whole,
before anything else. It is the spec, and its bottom sections are your handback. Every decision is
made: Appendix B is the whole production change (17 files: five new glossary modules, three context
modules, the recipe and its test, the live-key fixture, the law cycle and the version), and you write
five test files and two support modules and amend four tests.

In order:
1. Read agents/deliberator/laws/laws.md and test-plan.md, docs/laws/conventions.md and
   docs/laws/drift-register.md, and DL-342 in docs/design-log.md. Fill the Law reading record in the
   spec BEFORE any change. The law-cycle answer: Yes, one new clause (DLIB-OUT-11), written in full
   in Appendix B; no contracts change.
2. Write tests/glossary_probes.py, tests/veto_context_glossary_fixtures.py and the five test files
   with exactly the 19 test names of the Test plan (P1 to P5, N1 to N4, U1, A1 to A7, S1, S2), each
   docstring citing the clauses the table gives; amend V1, T4, L1 and Q1 as described. Read the
   glossary's exact sentences from Appendix B's diff, and write each expected string out in full.
   Run
     uv run --no-sync pytest tests/test_glossary_packet.py tests/test_glossary_pins_technical.py tests/test_glossary_pins_units.py tests/test_glossary_pins_analyst.py tests/test_glossary_pins_scanner.py tests/test_score_arithmetic.py tests/test_veto_context_batch.py tests/test_veto_context_value_labels.py orchestration/tests/test_veto_stage.py tests/test_prompt_recipe.py --no-cov -q -p no:cacheprovider --continue-on-collection-errors
   with PYTHON_DOTENV_DISABLED=1 on the unchanged code, and paste the output into the Closeout.
   Expected: 3 failed, 17 passed, 6 errors.
3. Apply Appendix B: save its diff block to a file outside the repository's tracked files and run
   git apply on it. Then git hash-object on the 17 files must print the 17 blob ids Appendix B gives.
4. Run the same pytest command again: 52 passed.
5. Plant the 13 breaks of Appendix C one at a time. Each must go red on the tests named for it.
   Restore each with git checkout of that file before the next (commit your work first).
6. Run uv run --no-sync ruff format on the test files, then make ci redirected to a file, and read
   the file. If a step cannot run in your sandbox (the dependency audit needs a network), say
   "not done" for that step and paste its lines.
7. Fill Test plan results, Closeout and Return notes; set Status to BUILT here and in this sprint's
   row of docs/sprints/README.md (the row's status cell must lead with BUILT). Commit on the branch.

DO NOT: run uv lock or uv sync; change the version beyond Appendix B; make any network call or read
any live graph; change any file Appendix B does not name except the seven new test files,
tests/test_score_arithmetic.py, tests/test_veto_context_batch.py,
tests/test_veto_context_value_labels.py, orchestration/tests/test_veto_stage.py, this spec and
docs/sprints/README.md; change any existing test but V1, T4, L1 and Q1; edit
tests/test_prompt_recipe.py by hand; add a design-log entry; edit docs/STATE.md, docs/work-queue.md or
docs/design-log.md; add a noqa; paste a whole make ci log into the spec; measure make ci through a
pipe.

Traps: write every expected string out, never import it from the module under test; S255's fixture
packets have no arithmetic, so the glossary ends them (V1) while a packet with arithmetic has it just
before the arithmetic (P1, T4); relative_strength is two metrics, the analyst's in percentage points
against the benchmark and the scanner's a fraction of the ticker's own return; rs_score is a band key
but not an indicator; _features needs ScannerSettings(beta_min_observations=2) on a short series; the
turnaround reads weekdays (START is a Monday); test_veto_stage.py is 194 lines, keep it under 200;
apply the diff, never retype it; ruff format is a pre-commit hook; every module under 200 lines.

Two tiers of trouble. A wrong path, count or command in this spec whose intent is plain: correct
it, go on, and record it in the Return notes. A blob id that does not match after a clean git
apply, a law that contradicts the spec, an existing test that fails, or a break that stays green:
STOP and report. State anything not done as "not done" or "verified failing". Never write a Result
for work you have not done.

Handback checklist, each answered in the Closeout:
 1. Law reading record filled before the first change; the law-cycle answer with its reason.
 2. Red output of step 2 pasted.
 3. The 17 blob ids after git apply, as printed.
 4. Green output of step 4 pasted.
 5. git diff --stat against the base: exactly Appendix B's 17 files, the eleven test files, this
    spec and docs/sprints/README.md.
 6. The 13 breaks, one line each: the tests that went red, and restored.
 7. The line counts of the eleven test files.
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
| Glossary modules and pin tests | `agents/deliberator/laws/laws.md` v1.20 and `test-plan.md`, whole; `docs/laws/conventions.md` and `drift-register.md`, whole; DL-342 D1-D9 | DLIB-OUT-11 (Appendix B amendment), DLIB-NEV-09 | No: literal expectations and producer-code pins; no production import across agents. |
| Context, owner maps and ordering | Same reading | DLIB-OUT-08, DLIB-OUT-10, DLIB-OUT-11 | No: facts preserved, glossary before arithmetic; only V1, T4, L1 and Q1 amended. |
| Recipe and law rollups | Same reading | DLIB-NEV-10, DLIB-OBS-07; conventions sections 3, 4, 7a | No: apply Appendix B exactly; import walk must see data modules. |

Recorded 2026-12-08 before test/source edits. Tree `C:/Users/yury_/Downloads/project/ta-s305`, branch `sprint-305-the-debate-packet-states-what-every-source-owned-key-means`, clean base and local `origin/main` both `35599e1f2027b87a715262f26afe985878b9fcc0`; no `.env`. No network, live graph, sync, lock regeneration, push, merge or deploy. The brief's explicit file whitelist supersedes general tracker-update guidance.

**Law-cycle question — does this sprint change `contracts/` or add a new guarantee?**

Yes: new DLIB-OUT-11 guarantees owner marks and one pinned meaning per displayed key, after facts and before arithmetic, including unknown-key disclosure and headline exclusion. Appendix B supplies the v1.21 amendment; no contracts change.

**Contradictions found between a law and this spec:**

None found.

**Laws found silent where a decision was needed:**

None beyond the new guarantee explicitly settled by DL-342 and Appendix B.

**Clauses that were ⬜ and are now proven:**

DLIB-OUT-11 added and proven by the focused suite and full pytest. DLIB-NEV-09 remains proven, widened with the source pins. No clause was promoted at reading time; this result was added at handback.

---

## Test plan results — fill at handback

| Plan # | Final test name | File | Status | Clause(s) cited |
| --- | --- | --- | --- | --- |
| P1 | `test_every_owned_key_has_one_meaning_between_the_fills_and_the_arithmetic` | `tests/test_glossary_packet.py` | PASSED | DLIB-OUT-11 |
| P2 | `test_the_maps_name_their_owner_and_every_owner_is_glossed` | `tests/test_glossary_packet.py` | PASSED | DLIB-OUT-11 / DLIB-NEV-09 |
| P3 | `test_a_key_with_no_meaning_says_so_and_a_key_in_two_maps_is_defined_once` | `tests/test_glossary_packet.py` | PASSED | DLIB-OUT-11 |
| P4 | `test_a_headline_cannot_add_a_key_and_no_map_means_no_glossary` | `tests/test_glossary_packet.py` | PASSED | DLIB-OUT-11 |
| P5 | `test_the_keys_measured_live_are_exactly_the_keys_defined` | `tests/test_glossary_packet.py` | PASSED | DLIB-OUT-11 |
| N1 | `test_every_stated_band_is_the_analysts_score` | `tests/test_glossary_pins_technical.py` | PASSED (10 parameter cases) | DLIB-NEV-09 / DLIB-OUT-11 |
| N2 | `test_each_band_scores_the_raw_key_it_names` | `tests/test_glossary_pins_technical.py` | PASSED | DLIB-NEV-09 |
| N3 | `test_the_scores_that_read_a_value_not_shown` | `tests/test_glossary_pins_technical.py` | PASSED | DLIB-NEV-09 |
| N4 | `test_each_raw_value_is_the_named_indicator_in_its_stated_unit` | `tests/test_glossary_pins_technical.py` | PASSED | DLIB-NEV-09 |
| U1 | `test_the_percent_point_and_range_claims_hold_on_known_series` | `tests/test_glossary_pins_units.py` | PASSED | DLIB-NEV-09 |
| A1 | `test_the_fundamental_bands_are_the_analysts_table` | `tests/test_glossary_pins_analyst.py` | PASSED | DLIB-NEV-09 |
| A2 | `test_each_finnhub_field_is_passed_through_and_read_in_order` | `tests/test_glossary_pins_analyst.py` | PASSED | DLIB-NEV-09 |
| A3 | `test_the_pillars_are_zero_to_one_and_stated_by_the_arithmetic` | `tests/test_glossary_pins_analyst.py` | PASSED | DLIB-NEV-09 |
| A4 | `test_sentiment_is_the_weighted_net_tone_over_one_hundred` | `tests/test_glossary_pins_analyst.py` | PASSED | DLIB-NEV-09 |
| A5 | `test_the_counts_count_what_they_say` | `tests/test_glossary_pins_analyst.py` | PASSED | DLIB-NEV-09 |
| A6 | `test_the_relative_strength_is_a_spread_in_percentage_points` | `tests/test_glossary_pins_analyst.py` | PASSED | DLIB-NEV-09 |
| A7 | `test_the_excursion_is_a_floored_median_fraction` | `tests/test_glossary_pins_analyst.py` | PASSED | DLIB-NEV-09 |
| S1 | `test_each_scanner_feature_is_what_the_glossary_says` | `tests/test_glossary_pins_scanner.py` | PASSED | DLIB-NEV-09 |
| S2 | `test_every_meaning_the_glossary_states_has_a_pin` | `tests/test_glossary_pins_scanner.py` | PASSED | DLIB-NEV-09 / DLIB-OUT-11 |
| V1 | `test_old_and_missing_recommendations_keep_the_main_packet` | `tests/test_score_arithmetic.py` | PASSED | DLIB-OUT-08 / DLIB-OUT-10 / DLIB-OUT-11 |
| T4 | `test_the_block_sits_before_the_arithmetic_and_the_boundary_names_it` | `tests/test_veto_context_batch.py` | PASSED | DLIB-OUT-10 / DLIB-OUT-08 / DLIB-OUT-11 |
| L1 | `test_full_context_names_available_value_units_and_boundaries` | `tests/test_veto_context_value_labels.py` | PASSED | Existing test; three prefix assertions amended as prescribed |
| Q1 | `test_veto_context_renders_quant_signals_to_all_three_roles` | `orchestration/tests/test_veto_stage.py` | PASSED | DLIB-OUT-11 |
| R1 | `test_the_deliberator_declares_every_module_that_builds_its_prompt` | `tests/test_prompt_recipe.py` | PASSED | DLIB-OBS-07 (existing recipe proof) |

**Tests added beyond the plan:** None; exactly 19 named new tests, N1 in ten cases.

---

## Closeout — evidence

**Status:** BUILT 2026-12-08 (the builder's); MERGED 2026-12-09 by the planner, see the header and *Planner's verification* at the end. In the builder's run: full CI verified failing at the blocked audit, exit 2; no all-green claim.

**Committed BUILT handback SHA:** `a84e4f995ab2755e9166006f0a785de1a69307ad` (the commit containing BUILT status, results and evidence; this follow-up records its SHA). Implementation and mutation checkpoint: `7bc252cafc753c4fefb67c81f6dea0a1ab77f606`.

**Tree the proofs ran in (and `.env` present?):** `C:/Users/yury_/Downloads/project/ta-s305`, required sprint branch, base `35599e1f2027b87a715262f26afe985878b9fcc0`; `.env` absent before and after proofs. No live graph or external vendor called.

**Result:** Exact Appendix B applied, all 17 blob ids matched before and after mutations; 19 named new tests and four prescribed amendments; red 3 failed / 17 passed / 6 errors, then green 52 passed; all 13 breaks red on every named test and restored. Full pytest: 5,665 passed, 9 skipped, 100.00% coverage. `make ci` exit 2 at audit blocked before execution.

**Files changed:** 30 paths: Appendix B's 17, the eleven test/support files, this spec and README. No contracts or producer changes.

`git diff --stat 35599e1f2027b87a715262f26afe985878b9fcc0` (measured before this output was pasted):

```text
 agents/deliberator/context.py                      |  23 +-
 agents/deliberator/context_market.py               |   2 +-
 agents/deliberator/context_values.py               |  24 +-
 agents/deliberator/glossary.py                     |  60 +++++
 agents/deliberator/glossary_analyst.py             | 104 ++++++++
 agents/deliberator/glossary_bands.py               | 148 ++++++++++++
 agents/deliberator/glossary_sources.py             |  46 ++++
 agents/deliberator/glossary_technical.py           | 111 +++++++++
 agents/deliberator/laws/laws.md                    |  16 +-
 agents/deliberator/laws/test-plan.md               |   5 +-
 agents/deliberator/prompt_recipe.py                |  21 +-
 docs/laws/INDEX.md                                 |   2 +-
 docs/laws/ledger.md                                |   2 +-
 docs/sprints/README.md                             |   2 +-
 ...ket-states-what-every-source-owned-key-means.md | 267 +++++++++++++++++++--
 orchestration/tests/test_veto_stage.py             |   5 +-
 pyproject.toml                                     |   2 +-
 tests/fixtures/glossary_live_keys.json             |  86 +++++++
 tests/glossary_probes.py                           | 116 +++++++++
 tests/test_glossary_packet.py                      | 125 ++++++++++
 tests/test_glossary_pins_analyst.py                | 190 +++++++++++++++
 tests/test_glossary_pins_scanner.py                | 172 +++++++++++++
 tests/test_glossary_pins_technical.py              | 180 ++++++++++++++
 tests/test_glossary_pins_units.py                  |  86 +++++++
 tests/test_prompt_recipe.py                        |  31 +--
 tests/test_score_arithmetic.py                     |  11 +-
 tests/test_veto_context_batch.py                   |  11 +-
 tests/test_veto_context_value_labels.py            |  10 +-
 tests/veto_context_glossary_fixtures.py            |  58 +++++
 uv.lock                                            |   2 +-
 30 files changed, 1834 insertions(+), 84 deletions(-)
```

Line counts of the eleven test/support files after formatting:

```text
116 tests/glossary_probes.py
125 tests/test_glossary_packet.py
190 tests/test_glossary_pins_analyst.py
172 tests/test_glossary_pins_scanner.py
180 tests/test_glossary_pins_technical.py
 86 tests/test_glossary_pins_units.py
 58 tests/veto_context_glossary_fixtures.py
 81 tests/test_score_arithmetic.py
149 tests/test_veto_context_batch.py
 60 tests/test_veto_context_value_labels.py
194 orchestration/tests/test_veto_stage.py
```

**Design decisions:** recorded as [DL-342](../design-log.md) by the planner.

**Law-first evidence:** Law reading record was the first edit, before tests or production changes. Yes: DLIB-OUT-11, no contracts change; Appendix B supplies v1.21 and 38 / 69. Pre-commit law coverage passed, as did the full gate's law-coverage step.

**Proof — the red run first:**

Command: step 2 exactly; `PYTHON_DOTENV_DISABLED=1`, `UV_NO_SYNC=1`, `UV_OFFLINE=1`, `PYTHONUTF8=1`. Exit 1, unchanged production code.

```text
..FF....F...........                                                     [100%]
=================================== ERRORS ====================================
_______________ ERROR collecting tests/test_glossary_packet.py ________________
ImportError while importing test module 'C:\Users\yury_\Downloads\project\ta-s305\tests\test_glossary_packet.py'.
Hint: make sure your test modules/packages have valid Python names.
Traceback:
..\..\..\miniconda3\Lib\importlib\__init__.py:88: in import_module
    return _bootstrap._gcd_import(name[level:], package, level)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
tests\test_glossary_packet.py:19: in <module>
    from agents.deliberator.glossary import (
E   ModuleNotFoundError: No module named 'agents.deliberator.glossary'
___________ ERROR collecting tests/test_glossary_pins_technical.py ____________
ImportError while importing test module 'C:\Users\yury_\Downloads\project\ta-s305\tests\test_glossary_pins_technical.py'.
Hint: make sure your test modules/packages have valid Python names.
Traceback:
..\..\..\miniconda3\Lib\importlib\__init__.py:88: in import_module
    return _bootstrap._gcd_import(name[level:], package, level)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
tests\test_glossary_pins_technical.py:25: in <module>
    from agents.deliberator.glossary_bands import SINGLE_INPUT_BANDS
E   ModuleNotFoundError: No module named 'agents.deliberator.glossary_bands'
_____________ ERROR collecting tests/test_glossary_pins_units.py ______________
ImportError while importing test module 'C:\Users\yury_\Downloads\project\ta-s305\tests\test_glossary_pins_units.py'.
Hint: make sure your test modules/packages have valid Python names.
Traceback:
..\..\..\miniconda3\Lib\importlib\__init__.py:88: in import_module
    return _bootstrap._gcd_import(name[level:], package, level)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
tests\test_glossary_pins_units.py:22: in <module>
    from agents.deliberator.glossary_technical import TECHNICAL
E   ModuleNotFoundError: No module named 'agents.deliberator.glossary_technical'
____________ ERROR collecting tests/test_glossary_pins_analyst.py _____________
ImportError while importing test module 'C:\Users\yury_\Downloads\project\ta-s305\tests\test_glossary_pins_analyst.py'.
Hint: make sure your test modules/packages have valid Python names.
Traceback:
..\..\..\miniconda3\Lib\importlib\__init__.py:88: in import_module
    return _bootstrap._gcd_import(name[level:], package, level)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
tests\test_glossary_pins_analyst.py:26: in <module>
    from agents.deliberator.glossary_analyst import ANALYST
E   ModuleNotFoundError: No module named 'agents.deliberator.glossary_analyst'
____________ ERROR collecting tests/test_glossary_pins_scanner.py _____________
ImportError while importing test module 'C:\Users\yury_\Downloads\project\ta-s305\tests\test_glossary_pins_scanner.py'.
Hint: make sure your test modules/packages have valid Python names.
Traceback:
..\..\..\miniconda3\Lib\importlib\__init__.py:88: in import_module
    return _bootstrap._gcd_import(name[level:], package, level)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
tests\test_glossary_pins_scanner.py:15: in <module>
    from tests import test_glossary_pins_analyst as a, test_glossary_pins_technical as n
tests\test_glossary_pins_analyst.py:26: in <module>
    from agents.deliberator.glossary_analyst import ANALYST
E   ModuleNotFoundError: No module named 'agents.deliberator.glossary_analyst'
______________ ERROR collecting tests/test_veto_context_batch.py ______________
ImportError while importing test module 'C:\Users\yury_\Downloads\project\ta-s305\tests\test_veto_context_batch.py'.
Hint: make sure your test modules/packages have valid Python names.
Traceback:
..\..\..\miniconda3\Lib\importlib\__init__.py:88: in import_module
    return _bootstrap._gcd_import(name[level:], package, level)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
tests\test_veto_context_batch.py:21: in <module>
    from agents.deliberator.glossary import GLOSSARY_HEADER
E   ModuleNotFoundError: No module named 'agents.deliberator.glossary'
================================== FAILURES ===================================
__________ test_old_and_missing_recommendations_keep_the_main_packet __________
tests\test_score_arithmetic.py:76: in test_old_and_missing_recommendations_keep_the_main_packet
    assert packet(old, context) == with_glossary(with_block(main["recommendation"]), analyst=True)
E   AssertionError: assert 'Run pm: PM-a...n the PM run.' == 'Run pm: PM-a... are unknown.'
E
E     Skipping 291 identical leading characters in diff, use -v to show
E     - ionaries: each map names its owner (analyst-owned, scanner-owned, finnhub-owned) and keeps that owner's key names; the meaning of every key is stated after the past fills, before the score arithmetic.
E     + ionaries: keys keep producer/vendor names; units/scope are unknown unless the key names them.
E       PM order: action=buy; ticker=AAPL; quantity_shares=7; est_price_usd=116.00; stop_pct=3.00%; target_pct=8.00%; rationale=PM sized by risk budget
E       PM gate outcome: name=sizing value_portfolio_ratio=0.0812 threshold...
E
E     ...Full output truncated (50 lines hidden), use '-vv' to show
________ test_full_context_names_available_value_units_and_boundaries _________
tests\test_veto_context_value_labels.py:38: in test_full_context_names_available_value_units_and_boundaries
    assert "quant_metrics=analyst-owned{composite_score=0.61" in (
E   AssertionError: assert 'quant_metrics=analyst-owned{composite_score=0.61' in 'Run pm: PM-approved order under challenger-veto review.\nPortfolio/batch context: the broker book recorded for this r...: none\nRejected in PM run pm by reason (count=0): none\nPast fills in AAPL: unavailable; no created_at on the PM run.'
_________ test_veto_context_renders_quant_signals_to_all_three_roles __________
orchestration\tests\test_veto_stage.py:160: in test_veto_context_renders_quant_signals_to_all_three_roles
    assert "quant_metrics=analyst-owned{" in context
E   AssertionError: assert 'quant_metrics=analyst-owned{' in '[[ ## decision ## ]]\nbuy MSFT (qty 96)\n\n[[ ## context ## ]]\nRun pm-run-8bc0fc5b6a3c4ca4aa0558a5d039cb9d: PM-appro...lid Python GuidedReasoning), then `[[ ## argument ## ]]`, and then ending with the marker for `[[ ## completed ## ]]`.'
=========================== short test summary info ===========================
ERROR tests/test_glossary_packet.py
ERROR tests/test_glossary_pins_technical.py
ERROR tests/test_glossary_pins_units.py
ERROR tests/test_glossary_pins_analyst.py
ERROR tests/test_glossary_pins_scanner.py
ERROR tests/test_veto_context_batch.py
FAILED tests/test_score_arithmetic.py::test_old_and_missing_recommendations_keep_the_main_packet
FAILED tests/test_veto_context_value_labels.py::test_full_context_names_available_value_units_and_boundaries
FAILED orchestration/tests/test_veto_stage.py::test_veto_context_renders_quant_signals_to_all_three_roles
3 failed, 17 passed, 6 errors in 7.99s
```

**Proof — Appendix B's blob ids:**

`git apply --check` and `git apply` exited 0; `git hash-object` output, 0 of 17 mismatches:

```text
af9fa53fd6432b2db83322372904ba37c44cbe84  agents/deliberator/context.py
7b4ba6685bd78477a8bfd21ab57635c53a37abb0  agents/deliberator/context_market.py
7434af79ad23d8375e680b5c227517bd023b3fed  agents/deliberator/context_values.py
87cca55f0584e17990beb082ecb887b5ec3e1737  agents/deliberator/glossary.py
b99cc5db0885c6adf1c1335ccaae95ec28ce694b  agents/deliberator/glossary_analyst.py
6f58a892b05937180d30501c7b75aa07d3934157  agents/deliberator/glossary_bands.py
1f6e8f1aa9ab7053cfc36f986d08fdd5bdfe0c05  agents/deliberator/glossary_sources.py
6d2e159c46698a7e1e36bf9651da60fb6187ad35  agents/deliberator/glossary_technical.py
cb28643ddb43ee8670419bef0f1d0b578317a5d3  agents/deliberator/laws/laws.md
5e6f7d8e3b76081340b2c33ea9f7965093a3d642  agents/deliberator/laws/test-plan.md
613a2701dd08569b3b29890a430c35e69c866475  agents/deliberator/prompt_recipe.py
79a906efb9798340c7c568d2d0a98c467156e08f  docs/laws/INDEX.md
eb3f8fc46f956906fa1c444da85928816a578b9c  docs/laws/ledger.md
679fba94fed300a7ec9b4c36c100c1eeaecb12ed  pyproject.toml
63ad554a73a52951207e0354cee7bb4ec9d6b599  tests/fixtures/glossary_live_keys.json
dc5ccf30e976690fff51813f3c5ab55a03418bd7  tests/test_prompt_recipe.py
ce68bd712712b4be2645bd847ea999d59783bde4  uv.lock
```

**Proof — green:**

Same command and environment as red, exit 0:

```text
....................................................                     [100%]
52 passed in 7.91s
```

Formatting prerequisite for the pre-commit hook was run before the mutation checkpoint; the same focused suite then passed 52 tests in 7.60s. The prescribed post-mutation format will also run.

**Proof — the 13 breaks:**

Checkpoint committed first. Each exact Appendix C replacement was planted alone; each named test has a JUnit failure in the external proof directory. Every file restored with `git checkout -- <file>` before the next; clean tree after all 13.

```text
B1: test_every_stated_band_is_the_analysts_score[rsi_score]; restored; RED
B2: test_every_stated_band_is_the_analysts_score[rsi2_score]; restored; RED
B3: test_the_fundamental_bands_are_the_analysts_table; restored; RED
B4: test_each_scanner_feature_is_what_the_glossary_says, test_the_keys_measured_live_are_exactly_the_keys_defined; restored; RED
B5: test_the_maps_name_their_owner_and_every_owner_is_glossed; restored; RED
B6: test_every_owned_key_has_one_meaning_between_the_fills_and_the_arithmetic, test_the_block_sits_before_the_arithmetic_and_the_boundary_names_it; restored; RED
B7: test_a_headline_cannot_add_a_key_and_no_map_means_no_glossary; restored; RED
B8: test_a_key_with_no_meaning_says_so_and_a_key_in_two_maps_is_defined_once, test_old_and_missing_recommendations_keep_the_main_packet; restored; RED
B9: test_each_raw_value_is_the_named_indicator_in_its_stated_unit; restored; RED
B10: test_the_deliberator_declares_every_module_that_builds_its_prompt; restored; RED
B11: test_every_meaning_the_glossary_states_has_a_pin, test_the_keys_measured_live_are_exactly_the_keys_defined; restored; RED
B12: test_the_relative_strength_is_a_spread_in_percentage_points; restored; RED
B13: test_old_and_missing_recommendations_keep_the_main_packet; restored; RED
13 of 13 breaks red; every named test failed; all restored; tree clean.
```

**Proof — `make ci`:**

Full log: `C:/Users/yury_/AppData/Local/Temp/s305-proof/make-ci.txt`; captured exit: **2** (`make-ci-exit.txt`). Redirected directly to a file; no pipe. Environment: `PYTHON_DOTENV_DISABLED=1`, `UV_NO_SYNC=1`, `UV_OFFLINE=1`, `PYTHONUTF8=1`, external `PYTHONPATH` socket/audit guard. Harmless probes through a Makefile including the real Makefile blocked both audit entry points (error 86) and external Python DNS before I/O; `guard-probes.txt`. Loopback is permitted for the suite's local server tests. No live graph or external vendor credentials were supplied.

| Step | Recipe | Verdict |
| --- | --- | --- |
| 1 | `uv run ruff check . --output-format=github` | PASSED (make advanced to the next recipe command) |
| 2 | `uv run ruff format --check .` | PASSED (make advanced to the next recipe command) |
| 3 | `uv run mypy kernel contracts agents orchestration surfaces` | PASSED (make advanced to the next recipe command) |
| 4 | `uv run lint-imports` | PASSED (make advanced to the next recipe command) |
| 5 | `uv run python scripts/check_module_size.py kernel contracts agents orchestration surfaces tests scripts` | PASSED (make advanced to the next recipe command) |
| 6 | `uv run python scripts/check_module_header.py kernel contracts agents orchestration surfaces scripts` | PASSED (make advanced to the next recipe command) |
| 7 | `uv run python scripts/check_law_coverage.py` | PASSED (make advanced to the next recipe command) |
| 8 | `uv run python scripts/check_param_law_sync.py` | PASSED (make advanced to the next recipe command) |
| 9 | `uv run python scripts/check_sprint_status.py` | PASSED (make advanced to the next recipe command) |
| 10 | `uv run python scripts/check_tracker_size.py` | PASSED (make advanced to the next recipe command) |
| 11 | `uv run python scripts/check_markdown_links.py` | PASSED (make advanced to the next recipe command) |
| 12 | `uv run python scripts/check_version_scheme.py` | PASSED (make advanced to the next recipe command) |
| 13 | `uv run pytest` | PASSED (make advanced to the next recipe command) |
| 14 | `uv run python scripts/check_dependency_audit.py` | NOT DONE (blocked before execution, error 86) |
| 15 | `uv run pre-commit run detect-secrets --all-files` | PASSED separately after the audit stopped make; exit 0 |
| 16 | `uv run python scripts/check_untracked_secrets.py` | PASSED separately after the audit stopped make; exit 0 |

Actual selected output (silent checks passed because make advanced):

```text
1921 files already formatted
Success: no issues found in 1346 source files
Contracts: 5 kept, 0 broken.
docs_seen=311 SPEC=11 BUILT=0 MERGED=300 UNMAPPED=0 MISSING=0
TOTAL                                                           23058      0   4926      0  100.00%
Required test coverage of 100.0% reached. Total coverage: 100.00%
========= 5665 passed, 9 skipped, 2470 warnings in 514.52s (0:08:34) ==========
NOT DONE: dependency audit blocked before execution; Sprint 305 forbids network.
make: *** [Makefile:60: ci] Error 86
```

After updating this handback and the README, sprint-status consistency, tracker size, Markdown links and `git diff --check` were rechecked successfully.

Steps 15 and 16, run independently with the same environment after make stopped, `security.txt`:

```text
Detect secrets...........................................................Passed
detect-secrets (untracked): no untracked files to scan
```

**Not met / verified failing:** Dependency audit **not done**: network forbidden, blocked before execution. Overall `make ci` **verified failing**, exit 2. Push, remote gates, merge, CodeQL comparison, live re-render and deployment **not done**, assigned to the planner and/or forbidden by this handover. No lock regeneration or sync.

---

## Return notes

- No semantic path/count/command correction was needed; all 17 blobs and the prescribed red/green counts matched. Test source was formatted before the checkpoint because the commit hook checks format, and again after the breaks (11 unchanged).
- Literal sentiment and excursion expectations live in `tests/glossary_probes.py`, an authorized support module, keeping the analyst pin module under 200 lines. No expected sentence is imported from production.
- The network audit remains not done; all other 15 gate steps passed (the last two independently after make stopped). The planner must run the audit and exact-SHA remote gates before merging, and owns the specified post-merge live proofs and deploy.
- No `.env`, live graph, vendor request, network-backed audit, push, merge, deploy, `uv lock` or `uv sync`. The suite uses loopback HTTP server tests locally. Appendix B unchanged; source hashes still exact.

---

## Closeout of the planner's prototype — measured 2026-12-08

Prototype `../proto-s305`, local branch `proto-s305` (never pushed), built on `main` `c143e111`;
commit `09fa4b1c`. Kit OneDrive `wq97c-2026-12-08/`.

- **Red**, the command of step 2 on the unchanged code (`main` `c143e111`'s 17 Appendix B files, the
  planner's test files in place): **3 failed, 17 passed, 6 errors** — the five new test files and
  `tests/test_veto_context_batch.py` cannot be collected (`ModuleNotFoundError` for
  `agents.deliberator.glossary*`), V1, L1 and Q1 fail, the rest pass (kit `red_on_unchanged.txt`).
- **Green**, the same command on `09fa4b1c`: **52 passed** (kit `green_on_prototype.txt`).
- **`make ci`** on `09fa4b1c`'s tree (redirected to kit `proto_make_ci.txt`): **exit 0, all 16 steps;
  5,665 passed, 9 skipped, 100.00 %**; the dependency audit clean but the one accepted advisory;
  detect-secrets and the untracked scan passed.
- **Breaks: 13 of 13 red** on `09fa4b1c`, each on its named tests, the tree clean after (kit
  `s305_breaks.txt`). Before the recipe test read import statements, B10 stayed green (kit
  `s305_breaks_before_closure_fix.txt`): that is how its blind spot was found (DL-342 D7).
- **On the live graph, read-only, no LLM call** (kit `render_live.py`, run on `09fa4b1c`): MSFT
  (`pm-run-4d2e8db1c6db4b1f84a088780fd47086`, stored by `s303`) 14,383 → 25,503 characters, every
  stored line byte-identical but the boundary line and the owner marks, the glossary at line 38 of
  115 right before the score arithmetic, 74 keys, none without a meaning (kit `render_msft.txt`);
  EMR (`pm-run-cdc789377e744df0ad35d6a954257885`, stored before S303) 10,199 → 23,349 (kit
  `render_emr.txt`; its stored lines lack S303's as well). Tokens, `o200k_base`: MSFT 4,745 → 7,715,
  EMR 2,958 → 7,152, ACN 3,246 → 7,515 (kit `packet_tokens.txt`; EMR's and ACN's include S303's lines).
- **The 75 keys** of the 49 stored packets (kit `measure_keys.txt`) are exactly the keys the glossary
  defines (P5).
- **Dry run** in `../ta-s305` (`main` `0f2e56b6`, its venv synced by the planner with
  `uv sync --frozen`): Appendix B cut from this spec applies with `git apply`, 0 of 17 blobs differ;
  with the planner's tests copied in, the step-2 command 52 passed; 13 of 13 breaks red (kit
  `dry_run_305.txt`, `s305_breaks_dry_run.txt`); the tree reset clean after, no `.env`.

---

## Appendix B — the change, measured on the planner's prototype

17 files. Apply the block below with `git apply`; then `git hash-object` on each file must print:

```text
af9fa53fd6432b2db83322372904ba37c44cbe84  agents/deliberator/context.py
7b4ba6685bd78477a8bfd21ab57635c53a37abb0  agents/deliberator/context_market.py
7434af79ad23d8375e680b5c227517bd023b3fed  agents/deliberator/context_values.py
87cca55f0584e17990beb082ecb887b5ec3e1737  agents/deliberator/glossary.py
b99cc5db0885c6adf1c1335ccaae95ec28ce694b  agents/deliberator/glossary_analyst.py
6f58a892b05937180d30501c7b75aa07d3934157  agents/deliberator/glossary_bands.py
1f6e8f1aa9ab7053cfc36f986d08fdd5bdfe0c05  agents/deliberator/glossary_sources.py
6d2e159c46698a7e1e36bf9651da60fb6187ad35  agents/deliberator/glossary_technical.py
cb28643ddb43ee8670419bef0f1d0b578317a5d3  agents/deliberator/laws/laws.md
5e6f7d8e3b76081340b2c33ea9f7965093a3d642  agents/deliberator/laws/test-plan.md
613a2701dd08569b3b29890a430c35e69c866475  agents/deliberator/prompt_recipe.py
79a906efb9798340c7c568d2d0a98c467156e08f  docs/laws/INDEX.md
eb3f8fc46f956906fa1c444da85928816a578b9c  docs/laws/ledger.md
679fba94fed300a7ec9b4c36c100c1eeaecb12ed  pyproject.toml
63ad554a73a52951207e0354cee7bb4ec9d6b599  tests/fixtures/glossary_live_keys.json
dc5ccf30e976690fff51813f3c5ab55a03418bd7  tests/test_prompt_recipe.py
ce68bd712712b4be2645bd847ea999d59783bde4  uv.lock
```

The block (`git diff` from `main` `c143e111` to the prototype's `09fa4b1c`, these 17 files only; four backticks fence it, because the docs hold code blocks):

````diff
diff --git a/agents/deliberator/context.py b/agents/deliberator/context.py
index b509562d..af9fa53f 100644
--- a/agents/deliberator/context.py
+++ b/agents/deliberator/context.py
@@ -27,6 +27,7 @@ from agents.deliberator.context_values import (
     explain,
     source_metric_map,
 )
+from agents.deliberator.glossary import glossary_lines
 from contracts.analyst import Recommendation, RecommendationSet
 from contracts.provider import MarketData
 from contracts.scanner import Candidate, CandidateSet, FilterVerdict
@@ -60,17 +61,15 @@ def build_veto_context(
         graph, pm_node, order_set, intent
     )
     run_id = None if market_node is None else str(market_node.props["run_id"])
-    return "\n".join(
-        (
-            *lines,
-            *order_fact_lines(intent),
-            *calendar_lines(market, regime, intent.ticker),
-            *book_lines(graph, run_id, intent.ticker),
-            *batch_lines(order_set, intent),
-            *fill_lines(graph, intent.ticker, pm_node.props.get("created_at")),
-            *arithmetic,
-        )
+    facts = (
+        *lines,
+        *order_fact_lines(intent),
+        *calendar_lines(market, regime, intent.ticker),
+        *book_lines(graph, run_id, intent.ticker),
+        *batch_lines(order_set, intent),
+        *fill_lines(graph, intent.ticker, pm_node.props.get("created_at")),
     )
+    return "\n".join((*facts, *glossary_lines(facts), *arithmetic))


 def _lineage_lines(
@@ -142,7 +141,7 @@ def _scanner_lines(candidates: CandidateSet, ticker: str) -> list[str]:
             f"Scanner verdict for {ticker}: decision={verdict.decision}; "
             f"filter_fired={verdict.filter_fired}; bypassed={verdict.bypassed}; "
             f"skipped_filters={list(verdict.skipped_filters)}; "
-            f"features={source_metric_map(verdict.features)}"
+            f"features={source_metric_map(verdict.features, 'scanner')}"
         )
     return lines

@@ -153,7 +152,7 @@ def _candidate_line(candidate: Candidate) -> str:
         f"scanner_score={candidate.score:.3f}; "
         f"survived_filters={list(candidate.survived_filters)}; "
         f"skipped_filters={list(candidate.skipped_filters)}; "
-        f"metrics={source_metric_map(candidate.metrics)}"
+        f"metrics={source_metric_map(candidate.metrics, 'scanner')}"
     )


diff --git a/agents/deliberator/context_market.py b/agents/deliberator/context_market.py
index afd5f0e6..7b4ba668 100644
--- a/agents/deliberator/context_market.py
+++ b/agents/deliberator/context_market.py
@@ -36,7 +36,7 @@ def market_lines(market: MarketData, ticker: str) -> list[str]:
             f"volume_shares={bar.volume}"
         )
     if ticker in market.fundamentals:
-        metrics = source_metric_map(market.fundamentals[ticker])
+        metrics = source_metric_map(market.fundamentals[ticker], "finnhub")
         lines.append(f"Fundamentals for {ticker}: {metrics}")
     if ticker in market.sentiment:
         lines.append(
diff --git a/agents/deliberator/context_values.py b/agents/deliberator/context_values.py
index b599ee88..7434af79 100644
--- a/agents/deliberator/context_values.py
+++ b/agents/deliberator/context_values.py
@@ -2,7 +2,7 @@

 Agent: deliberator
 Role: render packet numbers with explicit unit/scope labels where this agent owns
-      the label, and with an honest source-owned boundary where it does not.
+      the label, and as owner-marked maps where it does not.
 External I/O: none.
 """

@@ -17,8 +17,9 @@ if TYPE_CHECKING:
     from contracts.common import Explanation

 SOURCE_VALUE_BOUNDARY = (
-    "Source-owned metric dictionaries: keys keep producer/vendor names; "
-    "units/scope are unknown unless the key names them."
+    "Source-owned metric dictionaries: each map names its owner (analyst-owned, "
+    "scanner-owned, finnhub-owned) and keeps that owner's key names; the meaning "
+    "of every key is stated after the past fills, before the score arithmetic."
 )

 _GATE_VALUE_LABELS = {
@@ -63,19 +64,18 @@ def percent(value: float | None) -> str:


 def quant_metrics(rec: Recommendation) -> str:
-    """Render analyst-owned quant metrics without inventing missing units."""
+    """Render the analyst's quant metrics as an analyst-owned map."""
     if not rec.quant_metrics:
         return "{}"
-    return _source_owned_map(
-        (metric.name, metric.value) for metric in rec.quant_metrics
-    )
+    return owned_map("analyst", ((m.name, m.value) for m in rec.quant_metrics))


-def source_metric_map(values: dict[str, float]) -> str:
-    """Render an open-name value map with an explicit source-owned boundary."""
-    return _source_owned_map((key, values[key]) for key in sorted(values))
+def source_metric_map(values: dict[str, float], owner: str) -> str:
+    """Render an open-name value map marked with its owner, keys A to Z."""
+    return owned_map(owner, ((key, values[key]) for key in sorted(values)))


-def _source_owned_map(entries: Iterable[tuple[str, float]]) -> str:
+def owned_map(owner: str, entries: Iterable[tuple[str, float]]) -> str:
+    """Render a value map marked with the owner whose key names it keeps."""
     body = ", ".join(f"{key}={value:.4g}" for key, value in entries)
-    return f"source-owned-units-scope-unknown{{{body}}}"
+    return f"{owner}-owned{{{body}}}"
diff --git a/agents/deliberator/glossary.py b/agents/deliberator/glossary.py
new file mode 100644
index 00000000..87cca55f
--- /dev/null
+++ b/agents/deliberator/glossary.py
@@ -0,0 +1,60 @@
+"""The packet's glossary: the meaning of every source-owned key it shows.
+
+Agent: deliberator
+Role: after the packet's facts and before the score arithmetic, list each key of
+      the owner-marked maps rendered above with its meaning in this system, or
+      say that it has none (DLIB-OUT-11).
+External I/O: none.
+"""
+
+from __future__ import annotations
+
+import re
+from typing import TYPE_CHECKING
+
+from agents.deliberator.glossary_analyst import ANALYST
+from agents.deliberator.glossary_sources import FINNHUB, SCANNER
+
+if TYPE_CHECKING:
+    from collections.abc import Iterable
+
+#: Map owners in the order the glossary lists them.
+OWNERS = ("analyst", "scanner", "finnhub")
+MEANINGS: dict[str, dict[str, str]] = {
+    "analyst": ANALYST,
+    "scanner": SCANNER,
+    "finnhub": FINNHUB,
+}
+GLOSSARY_HEADER = (
+    "Meanings of the source-owned keys above, the rule for every order (from the "
+    "code that computes each value, the same for every reviewer):"
+)
+NO_MEANING = "no meaning recorded; its units and scope are unknown."
+# Only the four lines that carry an owner-marked map are read: a headline is text
+# from a vendor and must not add a key.
+_MAP_LINE = re.compile(
+    r"^(?:Analyst recommendation|Scanner candidate|Scanner verdict|Fundamentals) for "
+)
+_MAP = re.compile(r"\b(analyst|scanner|finnhub)-owned\{([^}]*)\}")
+
+
+def glossary_lines(lines: Iterable[str]) -> list[str]:
+    """One line per key of every owner-marked map above, owner by owner, A to Z."""
+    seen: dict[str, set[str]] = {owner: set() for owner in OWNERS}
+    for line in lines:
+        if not _MAP_LINE.match(line):
+            continue
+        for owner, body in _MAP.findall(line):
+            seen[owner].update(
+                pair.split("=", 1)[0] for pair in body.split(", ") if pair
+            )
+    keyed = [(owner, key) for owner in OWNERS for key in sorted(seen[owner])]
+    if not keyed:
+        return []
+    return [
+        GLOSSARY_HEADER,
+        *(
+            f"{owner}.{key}: {MEANINGS[owner].get(key, NO_MEANING)}"
+            for owner, key in keyed
+        ),
+    ]
diff --git a/agents/deliberator/glossary_analyst.py b/agents/deliberator/glossary_analyst.py
new file mode 100644
index 00000000..b99cc5db
--- /dev/null
+++ b/agents/deliberator/glossary_analyst.py
@@ -0,0 +1,104 @@
+"""The meanings of the analyst's non-technical keys, as the glossary states them.
+
+Agent: deliberator
+Role: say what each pillar, fundamental sub-score, count, excursion and sentiment
+      key in quant_metrics is in this system; tests pin every sentence to the
+      analyst code (DLIB-NEV-09).
+External I/O: none.
+"""
+
+from __future__ import annotations
+
+from agents.deliberator.glossary_bands import FUNDAMENTAL_RULES, band_text
+from agents.deliberator.glossary_technical import TECHNICAL
+
+_ARITHMETIC = "computed as the score arithmetic at the end of this packet states."
+
+_PILLARS = {
+    "composite_score": f"the analyst's blend of its pillars, 0-1, {_ARITHMETIC}",
+    "confidence": f"the analyst's confidence, 0-1, {_ARITHMETIC}",
+    "fundamental_score": f"the analyst's fundamental pillar, 0-1, {_ARITHMETIC}",
+    "technical_score": f"the analyst's technical pillar, 0-1, {_ARITHMETIC}",
+    "sentiment_score": (
+        "the analyst's news-sentiment pillar, 0-1: the weighted mean over the scored "
+        "headlines of 50 + 50 x (positive - negative) / (positive + negative) "
+        "lexicon words, divided by 100 (0.5 is neutral)."
+    ),
+}
+
+_COUNTS = {
+    "fundamentals_available": (
+        "how many of the fundamental sub-scores were present and averaged into "
+        "fundamental_score."
+    ),
+    "history_bars": "how many daily bars the analyst scored this ticker on.",
+    "indicators_available": (
+        "how many technical sub-scores were averaged into technical_score "
+        "(rs_score is not one of them)."
+    ),
+    "favorable_excursion_pct": (
+        "the median, over the last favorable_excursion_sample_count windows of "
+        "favorable_excursion_horizon_days bars ending by the decision day, of the "
+        "window's highest high over its starting close minus 1, floored at 0; a "
+        "fraction (0.047 means 4.7 %)."
+    ),
+    "favorable_excursion_horizon_days": (
+        "the length in bars of each window favorable_excursion_pct reads."
+    ),
+    "favorable_excursion_lookback_windows": (
+        "the most windows favorable_excursion_pct may read."
+    ),
+    "favorable_excursion_sample_count": (
+        "how many windows favorable_excursion_pct read (0 when none could be formed)."
+    ),
+}
+
+_SENTIMENT = {
+    "sentiment_served_headlines": (
+        "how many headlines the provider served for this ticker."
+    ),
+    "sentiment_own_headlines": (
+        "how many served headlines the analyst kept as being about this company "
+        "(all of them when sentiment_subject_filtered is 0)."
+    ),
+    "sentiment_subject_filtered": (
+        "1 when the analyst kept only headlines about this company; 0 when its "
+        "company table does not list the ticker and every served headline was kept."
+    ),
+    "sentiment_articles": (
+        "how many kept headlines carried at least one lexicon word and were scored."
+    ),
+    "sentiment_positive_words": (
+        "positive lexicon words counted over the scored headlines; one headline "
+        "can carry several."
+    ),
+    "sentiment_negative_words": (
+        "negative lexicon words counted over the scored headlines; one headline "
+        "can carry several."
+    ),
+    "sentiment_batch_weighted_articles": (
+        "the sum of the scored headlines' weights, where a headline served for n "
+        "tickers of the batch weighs 1/n; it divides sentiment_score's mean."
+    ),
+}
+
+
+def _fundamental() -> dict[str, str]:
+    meanings = {}
+    for name, keys, positive, bands, default in FUNDAMENTAL_RULES:
+        source = keys[0] + "".join(f" ({key} when it is absent)" for key in keys[1:])
+        absent = "; absent when the value is 0 or below" if positive else ""
+        meanings[name] = (
+            f"0-100 sub-score of finnhub {source}, not the ratio itself: "
+            f"{band_text('the value', bands, default)}{absent}."
+        )
+    return meanings
+
+
+ANALYST: dict[str, str] = {
+    **TECHNICAL,
+    **_PILLARS,
+    **_COUNTS,
+    **_SENTIMENT,
+    **_fundamental(),
+}
diff --git a/agents/deliberator/glossary_bands.py b/agents/deliberator/glossary_bands.py
new file mode 100644
index 00000000..6f58a892
--- /dev/null
+++ b/agents/deliberator/glossary_bands.py
@@ -0,0 +1,148 @@
+"""The band tables the packet's glossary states, as data.
+
+Agent: deliberator
+Role: hold each 0-100 sub-score's bands, copied from the analyst code that scores
+      them, and say them in words; tests pin every band to that code (DLIB-NEV-09).
+External I/O: none.
+"""
+
+from __future__ import annotations
+
+#: One band: ``(op, threshold, score)``; the first band whose test holds wins.
+Band = tuple[str, float, float]
+#: A fundamental rule: ``(sub-score, Finnhub keys in the order the first present
+#: one is read, skipped when the value is 0 or below, bands, default score)``.
+FundamentalRule = tuple[str, tuple[str, ...], bool, tuple[Band, ...], float]
+
+_OPS = {"lt": "<", "le": "<=", "gt": ">"}
+
+#: Sub-scores the analyst computes from their own raw key alone:
+#: sub-score key -> (raw key, bands, default, which way the bands point).
+SINGLE_INPUT_BANDS: dict[str, tuple[str, tuple[Band, ...], float, str]] = {
+    "atr_pct_score": (
+        "atr_pct",
+        (("lt", 2.0, 70.0), ("lt", 4.0, 55.0)),
+        35.0,
+        "lower volatility scores higher",
+    ),
+    "bollinger_position_score": (
+        "bollinger_position",
+        (("lt", 0.3, 75.0), ("lt", 0.7, 50.0)),
+        30.0,
+        "nearer the lower band scores higher",
+    ),
+    "choppiness_score": (
+        "choppiness",
+        (("lt", 38.2, 75.0), ("gt", 61.8, 30.0)),
+        50.0,
+        "a trending reading scores higher than a choppy one",
+    ),
+    "ema_spread_pct_score": (
+        "ema_spread_pct",
+        (("gt", 1.0, 75.0), ("gt", 0.0, 60.0), ("gt", -1.0, 40.0)),
+        25.0,
+        "a wider positive spread scores higher",
+    ),
+    "nw_deviation_pct_score": (
+        "nw_deviation_pct",
+        (("lt", -1.0, 70.0), ("gt", 1.0, 30.0)),
+        50.0,
+        "contrarian: below the smoothed line scores higher",
+    ),
+    "rs_score": (
+        "relative_strength",
+        (("gt", 5.0, 80.0), ("gt", 0.0, 60.0), ("gt", -5.0, 40.0)),
+        20.0,
+        "beating the benchmark by more scores higher",
+    ),
+    "rsi_score": (
+        "rsi",
+        (("lt", 30.0, 80.0), ("lt", 50.0, 65.0), ("lt", 70.0, 50.0)),
+        25.0,
+        "contrarian: a lower (oversold) RSI scores higher",
+    ),
+    "rsi2_score": (
+        "rsi2",
+        (("lt", 10.0, 80.0), ("gt", 90.0, 20.0)),
+        50.0,
+        "contrarian: oversold scores higher, overbought lower",
+    ),
+    "sma_distance_pct_score": (
+        "sma_distance_pct",
+        (("gt", 5.0, 75.0), ("gt", 0.0, 60.0), ("gt", -5.0, 40.0)),
+        20.0,
+        "further above the long SMA scores higher",
+    ),
+    "williams_r_score": (
+        "williams_r",
+        (("lt", -80.0, 75.0), ("gt", -20.0, 25.0)),
+        50.0,
+        "contrarian: oversold scores higher, overbought lower",
+    ),
+}
+
+#: The analyst's fundamental rule table, row for row.
+FUNDAMENTAL_RULES: tuple[FundamentalRule, ...] = (
+    (
+        "pe",
+        ("peBasicExclExtraTTM", "peTTM"),
+        True,
+        (("lt", 10.0, 80.0), ("le", 25.0, 60.0)),
+        30.0,
+    ),
+    ("roe", ("roeTTM",), False, (("gt", 15.0, 80.0), ("gt", 5.0, 55.0)), 25.0),
+    (
+        "net_margin",
+        ("netProfitMarginTTM",),
+        False,
+        (("gt", 20.0, 80.0), ("gt", 10.0, 55.0)),
+        30.0,
+    ),
+    (
+        "current_ratio",
+        ("currentRatioQuarterly",),
+        True,
+        (("gt", 1.5, 70.0), ("gt", 1.0, 50.0)),
+        25.0,
+    ),
+    (
+        "pb",
+        ("pbQuarterly", "pbAnnual"),
+        True,
+        (("lt", 1.5, 80.0), ("le", 3.0, 60.0), ("le", 5.0, 40.0)),
+        20.0,
+    ),
+    (
+        "debt_equity",
+        ("totalDebt/totalEquityQuarterly", "totalDebt/totalEquityAnnual"),
+        False,
+        (("lt", 0.5, 80.0), ("lt", 1.0, 65.0), ("lt", 2.0, 45.0)),
+        20.0,
+    ),
+    (
+        "eps_growth",
+        ("epsGrowthTTMYoy",),
+        False,
+        (("gt", 20.0, 85.0), ("gt", 5.0, 65.0), ("gt", -5.0, 45.0)),
+        20.0,
+    ),
+    (
+        "revenue_growth",
+        ("revenueGrowthTTMYoy",),
+        False,
+        (("gt", 15.0, 80.0), ("gt", 5.0, 60.0), ("gt", -5.0, 45.0)),
+        25.0,
+    ),
+)
+
+
+def band_text(subject: str, bands: tuple[Band, ...], default: float) -> str:
+    """Say a band table in words: ``80 if rsi < 30; else 65 if rsi < 50; else 25``."""
+    parts = [
+        f"{_n(score)} if {subject} {_OPS[op]} {_n(cut)}" for op, cut, score in bands
+    ]
+    return "; else ".join(parts) + f"; else {_n(default)}"
+
+
+def _n(value: float) -> str:
+    return f"{value:g}"
diff --git a/agents/deliberator/glossary_sources.py b/agents/deliberator/glossary_sources.py
new file mode 100644
index 00000000..1f6e8f1a
--- /dev/null
+++ b/agents/deliberator/glossary_sources.py
@@ -0,0 +1,46 @@
+"""The meanings of the scanner's and Finnhub's keys, as the glossary states them.
+
+Agent: deliberator
+Role: say what each scanner feature and each Finnhub field in the packet is in
+      this system; tests pin every sentence to the scanner, provider and analyst
+      code (DLIB-NEV-09).
+External I/O: none.
+"""
+
+from __future__ import annotations
+
+from agents.deliberator.glossary_bands import FUNDAMENTAL_RULES
+
+SCANNER: dict[str, str] = {
+    "average_volume": "mean daily volume over the bars the scanner read, in shares.",
+    "beta": (
+        "covariance of the ticker's daily close-to-close returns with the "
+        "benchmark's, over the variance of the benchmark's, on the dates both have "
+        "in the bars the scanner read."
+    ),
+    "days_to_earnings": (
+        "calendar days from the scan date to the ticker's next known earnings date; "
+        "negative when that date is past."
+    ),
+    "latest_close": "the last close the scanner read, in usd.",
+    "relative_strength": (
+        "the ticker's own return from the first to the last bar the scanner read, "
+        "as a fraction (0.15 means 15 %); not measured against the benchmark, "
+        "unlike the analyst's relative_strength."
+    ),
+}
+
+
+def _finnhub() -> dict[str, str]:
+    meanings = {}
+    for name, keys, _, _, _ in FUNDAMENTAL_RULES:
+        for index, key in enumerate(keys):
+            when = f" only when {', '.join(keys[:index])} is absent" if index else ""
+            meanings[key] = (
+                "a Finnhub metric field, passed through unchanged as the vendor "
+                f"serves it; the analyst's {name} sub-score reads it{when}."
+            )
+    return meanings
+
+
+FINNHUB: dict[str, str] = _finnhub()
diff --git a/agents/deliberator/glossary_technical.py b/agents/deliberator/glossary_technical.py
new file mode 100644
index 00000000..6d2e159c
--- /dev/null
+++ b/agents/deliberator/glossary_technical.py
@@ -0,0 +1,111 @@
+"""The meanings of the analyst's technical keys, as the packet's glossary states them.
+
+Agent: deliberator
+Role: say what each technical value and sub-score in quant_metrics is in this
+      system; tests pin every sentence to the analyst code (DLIB-NEV-09).
+External I/O: none.
+"""
+
+from __future__ import annotations
+
+from agents.deliberator.glossary_bands import SINGLE_INPUT_BANDS, band_text
+
+_RAW = {
+    "atr_pct": (
+        "average true range over the analyst's ATR period, in percent points of "
+        "the last close (3.5 means 3.5 %)."
+    ),
+    "bollinger_position": (
+        "where the last close sits between its lower (0) and upper (1) Bollinger "
+        "band, held to 0-1."
+    ),
+    "choppiness": (
+        "Choppiness Index of the daily bars, about 0-100; low reads as trending, "
+        "high as choppy."
+    ),
+    "ema_spread_pct": (
+        "the short EMA of the daily closes minus the long EMA, in percent points of "
+        "the long EMA."
+    ),
+    "geometric_pattern": (
+        "the confidence, 0-1, of the first chart pattern found in the analyst's "
+        "pattern lookback; the pattern's name is not in this packet."
+    ),
+    "golden_cross": (
+        "1 when the short-period SMA of the closes is above the long-period SMA, "
+        "else 0."
+    ),
+    "macd_histogram": (
+        "the MACD line minus its signal line, in usd per share (price units, "
+        "not percent)."
+    ),
+    "nw_deviation_pct": (
+        "the last close's distance from a Gaussian-kernel (Nadaraya-Watson) "
+        "smoothed line of the closes, in percent points of that line."
+    ),
+    "obv": (
+        "on-balance volume: each up close adds that day's volume and each down "
+        "close subtracts it, summed from 0 over the bars the analyst read; shares."
+    ),
+    "relative_strength": (
+        "the ticker's trailing return minus the benchmark's over the analyst's "
+        "relative-strength window, in percentage points (5 means it beat the "
+        "benchmark by 5 points); not the scanner's relative_strength."
+    ),
+    "rsi": (
+        "relative strength index of the daily closes over the analyst's RSI "
+        "period, 0-100."
+    ),
+    "rsi2": (
+        "relative strength index of the daily closes over the analyst's short RSI "
+        "period, 0-100."
+    ),
+    "sma_distance_pct": (
+        "the last close's distance from its long-period SMA, in percent points of "
+        "the SMA."
+    ),
+    "stochastic_k": "stochastic %K over the analyst's stochastic period, 0-100.",
+    "turnaround": (
+        "1 when the last bar is a Monday that closed below the latest Friday among "
+        "the 4 bars before it, else 0."
+    ),
+    "williams_r": (
+        "Williams %R over the analyst's Williams period, from -100 (at the period's "
+        "low) to 0 (at its high)."
+    ),
+}
+
+_OTHER_SCORES = {
+    "geometric_pattern_score": (
+        "0-100 sub-score: 50 + 30 x geometric_pattern for a bullish pattern (double "
+        "bottom, inverse head and shoulders, ascending triangle), 50 - 30 x "
+        "geometric_pattern for any other pattern."
+    ),
+    "golden_cross_score": "0-100 sub-score: 75 if golden_cross is 1; else 25.",
+    "macd_histogram_score": (
+        "0-100 sub-score: 75 if the MACD line and macd_histogram are both above 0; "
+        "else 60 if macd_histogram > 0; else 25 if both are below 0; else 45. The "
+        "MACD line itself is not in this packet."
+    ),
+    "obv_score": (
+        "0-100 sub-score: 70 if obv is above its signal line (the mean of its last "
+        "values over the analyst's OBV signal period); else 35. The signal line is "
+        "not in this packet."
+    ),
+    "stochastic_k_score": (
+        "0-100 sub-score: 80 if %K and %D are both below 20; else 65 if %K < 20; "
+        "else 20 if both are above 80; else 35 if %K > 80; else 50. %D is not in "
+        "this packet; contrarian: oversold scores higher."
+    ),
+    "turnaround_score": "0-100 sub-score: 75 if turnaround is 1; else 50.",
+}
+
+
+def _banded() -> dict[str, str]:
+    return {
+        key: f"0-100 sub-score: {band_text(raw, bands, default)}; {direction}."
+        for key, (raw, bands, default, direction) in SINGLE_INPUT_BANDS.items()
+    }
+
+
+TECHNICAL: dict[str, str] = {**_RAW, **_OTHER_SCORES, **_banded()}
diff --git a/agents/deliberator/laws/laws.md b/agents/deliberator/laws/laws.md
index 2d5d7d2b..cb28643d 100644
--- a/agents/deliberator/laws/laws.md
+++ b/agents/deliberator/laws/laws.md
@@ -1,6 +1,6 @@
 # `Deliberator` -- Laws

-**Prefix:** `DLIB` · **status:** LOCKED v1.20 · **Owner:** Yury Gurevich
+**Prefix:** `DLIB` · **status:** LOCKED v1.21 · **Owner:** Yury Gurevich

 > Adversarially review PM-approved orders with a bounded proponent/opponent debate
 > and a manager verdict before execution, subtracting unsafe orders only when the
@@ -88,6 +88,13 @@ ADR-0020; declaring is not proving, so every clause starts gray.
   recorded as filled before the PM run, with their realised P&L. These lines come
   before the score arithmetic, and a fact that cannot be read is one line saying
   why.
++ **DLIB-OUT-11** -- Each debated order's evidence packet marks every
+  source-owned value map with its owner (the analyst, the scanner or Finnhub)
+  and, after the facts and before the score arithmetic, states once the meaning
+  in this system of each key those maps show, every meaning pinned by a test to
+  the code that computes or serves the value (`DLIB-NEV-09`). A key with no
+  recorded meaning is listed with one line that says so. Only the lines that
+  carry those maps are read, so a headline cannot add a key.

 ## Prohibitions (`NEV`)

@@ -393,3 +400,10 @@ ADR-0020; declaring is not proving, so every clause starts gray.
   `DLIB-DEP-01`'s text names the two new reads (still unproven). The barrier
   forecast stays out (work-queue 99). One clause added and proven: 36 / 67 ->
   37 / 68.
++ v1.21 -- S305 / DL-342 (2026-12-08). Adds and proves `DLIB-OUT-11`: the packet
+  states the meaning of every source-owned key it shows (work-queue 97 (c), DL-250
+  step 3): the 59 analyst keys, the scanner's 5 and Finnhub's 11 measured in the
+  49 stored live packets, each pinned by a test to the analyst, scanner or
+  provider code (`DLIB-NEV-09`). The maps name their owner where they said
+  `units-scope-unknown`, and the boundary line says where the meanings are. One
+  clause added and proven: 37 / 68 -> 38 / 69.
diff --git a/agents/deliberator/laws/test-plan.md b/agents/deliberator/laws/test-plan.md
index 45e0ca1e..5e6f7d8e 100644
--- a/agents/deliberator/laws/test-plan.md
+++ b/agents/deliberator/laws/test-plan.md
@@ -1,6 +1,6 @@
 # Deliberator Law Test Plan

-**Prefix:** `DLIB` · **status:** LOCKED v1.20 · **aligned with:** laws.md LOCKED v1.20
+**Prefix:** `DLIB` · **status:** LOCKED v1.21 · **aligned with:** laws.md LOCKED v1.21

 Every clause starts gray in S153. Rows are present so no new law is invisible.

@@ -26,6 +26,7 @@ Every clause starts gray in S153. Rows are present so no new law is invisible.
 | DLIB-OUT-08 | New arithmetic records add the rule, order numbers and regime rule only when reproduced from recorded values; otherwise one reason is withheld; old records add nothing. | nine whole blocks + unchanged prefix + old packets + first-failure guards + real scoring | `tests/test_score_arithmetic.py::test_nine_orders_render_the_measured_text`; `tests/test_score_arithmetic.py::test_arithmetic_is_appended_without_changing_an_earlier_line`; `tests/test_score_arithmetic.py::test_old_and_missing_recommendations_keep_the_main_packet`; `tests/test_score_arithmetic_guards.py::test_each_failed_condition_withholds_one_line`; `tests/test_score_arithmetic_guards.py::test_first_failed_condition_wins_and_old_records_add_nothing`; `tests/test_score_arithmetic_guards.py::test_small_unrounded_differences_are_within_the_tolerance`; `tests/test_score_arithmetic_guards.py::test_partial_lineage_withholds_without_moving_existing_lines` | 🟩 |
 | DLIB-OUT-09 | The judge's champion prompt rules on what distinguishes this order; a shared design property cannot decide it unless this order's own case relies on it; its examples demonstrate each ruling. | functional | `tests/test_judge_rules_on_the_order.py::test_the_judge_is_told_to_rule_on_this_order`; `tests/test_judge_rules_on_the_order.py::test_every_ruling_is_demonstrated`; `tests/test_judge_rules_on_the_order.py::test_each_contrast_case_shows_its_ruling` | 🟩 |
 | DLIB-OUT-10 | The packet states the order's ATR and position identity with their contract meanings, the VIX status and the earnings horizon, the run's latest broker book, the batch's other orders and rejections, and the ticker's fills recorded before the PM run; before the arithmetic; an unreadable fact is one line saying why. | functional, every limb and every unavailable branch | `tests/test_veto_context_book.py::test_the_runs_latest_book_is_rendered_with_every_holding`; `tests/test_veto_context_book.py::test_a_stale_account_states_its_reason_and_no_figures`; `tests/test_veto_context_book.py::test_a_missing_book_says_why`; `tests/test_veto_context_book.py::test_only_fills_recorded_as_filled_before_the_pm_run_are_rendered`; `tests/test_veto_context_book.py::test_fills_without_a_pm_time_are_unavailable`; `tests/test_veto_context_batch.py::test_the_batch_lists_every_other_order_and_every_rejection`; `tests/test_veto_context_batch.py::test_order_facts_carry_the_contracts_own_meanings`; `tests/test_veto_context_batch.py::test_the_vix_status_and_earnings_horizon_are_stated`; `tests/test_veto_context_batch.py::test_the_block_sits_before_the_arithmetic_and_the_boundary_names_it`; `tests/test_score_arithmetic.py::test_old_and_missing_recommendations_keep_the_main_packet` | 🟩 |
+| DLIB-OUT-11 | Every source-owned map names its owner, and after the facts and before the arithmetic the packet states once the meaning of each key those maps show, each pinned to its code; an undefined key says so; a headline adds no key. | functional, every owner, the no-meaning line, the headline guard, the live key set, the registry of pins | `tests/test_glossary_packet.py::test_every_owned_key_has_one_meaning_between_the_fills_and_the_arithmetic`; `tests/test_glossary_packet.py::test_the_maps_name_their_owner_and_every_owner_is_glossed`; `tests/test_glossary_packet.py::test_a_key_with_no_meaning_says_so_and_a_key_in_two_maps_is_defined_once`; `tests/test_glossary_packet.py::test_a_headline_cannot_add_a_key_and_no_map_means_no_glossary`; `tests/test_glossary_packet.py::test_the_keys_measured_live_are_exactly_the_keys_defined`; `tests/test_glossary_pins_scanner.py::test_every_meaning_the_glossary_states_has_a_pin`; `orchestration/tests/test_veto_stage.py::test_veto_context_renders_quant_signals_to_all_three_roles`; `tests/test_score_arithmetic.py::test_old_and_missing_recommendations_keep_the_main_packet` | 🟩 |
 | DLIB-NEV-01 | Never originates an order. | functional | _tbd_ | ⬜ |
 | DLIB-NEV-02 | Never resizes an order. | functional | _tbd_ | ⬜ |
 | DLIB-NEV-03 | Never talks to broker. | functional | _tbd_ | ⬜ |
@@ -34,7 +35,7 @@ Every clause starts gray in S153. Rows are present so no new law is invisible.
 | DLIB-NEV-06 | Never hides failed debate or peer call as clean veto. | functional | `test_fail_open_reason.py::test_manager_fail_open_records_visible_rationale`; `test_manager_preflight.py::test_unreachable_peer_preflight_leaves_pmrun_unconsumed`; `test_manager_preflight.py::test_one_bad_peer_preflight_records_no_half_debate`; `tests/test_deliberator_reply_inbox.py::test_reply_inbox_stashes_pending_sibling_without_dead_letter`; `test_judge_non_answer_fail_open.py::test_judge_non_answer_fails_open_instead_of_revise`; `tests/test_deliberation_fail_open_execution.py::test_unparseable_judge_reaches_execution_as_failed_open_fault` | 🟩 |
 | DLIB-NEV-07 | Never records an empty debate turn as transcript evidence. | functional | `test_stop_reason_fail_open.py::test_one_stopped_turn_fails_only_that_order_and_records_reason` | 🟩 |
 | DLIB-NEV-08 | Never renders a `PASSED` or `FAILED` verdict for a comparison no agent enforces; every rendered debate-context verdict names its check and enforcing agent, while descriptive evidence has no verdict. | functional | `tests/test_veto_context_verdict_attribution.py::test_no_rendered_verdict_lacks_an_enforcing_check`; `tests/test_reward_risk_is_a_disclosed_figure.py::test_a_disclosed_ratio_is_not_a_passed_gate`; `tests/test_veto_context_verdict_attribution.py::test_scaled_mode_renders_no_failed_for_a_preserved_ratio`; `tests/test_veto_context_verdict_attribution.py::test_stop_basis_renders_zero_stop_ratio_as_unavailable`; `tests/test_veto_context_verdict_attribution.py::test_stop_basis_degrades_without_evidence`; `tests/test_veto_context_verdict_attribution.py::test_confidence_floor_names_its_enforcer` | 🟩 |
-| DLIB-NEV-09 | Never tells a debate role how this system's code behaves unless a test pins that statement to the code it describes. | functional | `tests/test_deliberation_prompt_facts.py::test_every_stated_fact_has_a_pin` (the registry: every distinction and Class-1 example has a pin); the pins `tests/test_deliberation_prompt_facts.py::test_pooled_sigma_is_one_sessions_cross_section`; `tests/test_deliberation_prompt_facts.py::test_sizing_is_a_fixed_fraction_not_volatility_adjusted`; `tests/test_deliberation_prompt_facts.py::test_a_high_beta_buy_gets_the_same_size_as_a_low_beta_one`; `tests/test_deliberation_prompt_facts.py::test_alpha158_contributes_nothing`; `tests/test_deliberation_prompt_facts.py::test_lightgbm_does_not_feed_the_live_decision`; `tests/test_deliberation_prompt_truth.py::test_every_parameter_a_role_is_shown_is_a_live_setting`; the removed falsehoods stay out: `tests/test_deliberation_prompt_truth.py::test_no_false_fact_reaches_a_role`; `tests/test_deliberation_prompt_truth.py::test_the_golden_names_only_live_cases`; the champions are their sources, rebuilt: `tests/test_deliberation_prompt_pipeline.py::test_the_champion_is_its_sources_rebuilt`; `tests/test_deliberation_prompt_truth.py::test_no_script_builds_from_the_promoted_champions` | 🟩 |
+| DLIB-NEV-09 | Never tells a debate role how this system's code behaves unless a test pins that statement to the code it describes. | functional | `tests/test_deliberation_prompt_facts.py::test_every_stated_fact_has_a_pin` (the registry: every distinction and Class-1 example has a pin); the pins `tests/test_deliberation_prompt_facts.py::test_pooled_sigma_is_one_sessions_cross_section`; `tests/test_deliberation_prompt_facts.py::test_sizing_is_a_fixed_fraction_not_volatility_adjusted`; `tests/test_deliberation_prompt_facts.py::test_a_high_beta_buy_gets_the_same_size_as_a_low_beta_one`; `tests/test_deliberation_prompt_facts.py::test_alpha158_contributes_nothing`; `tests/test_deliberation_prompt_facts.py::test_lightgbm_does_not_feed_the_live_decision`; `tests/test_deliberation_prompt_truth.py::test_every_parameter_a_role_is_shown_is_a_live_setting`; the removed falsehoods stay out: `tests/test_deliberation_prompt_truth.py::test_no_false_fact_reaches_a_role`; `tests/test_deliberation_prompt_truth.py::test_the_golden_names_only_live_cases`; the champions are their sources, rebuilt: `tests/test_deliberation_prompt_pipeline.py::test_the_champion_is_its_sources_rebuilt`; `tests/test_deliberation_prompt_truth.py::test_no_script_builds_from_the_promoted_champions`; the S305 glossary pins: `tests/test_glossary_pins_technical.py::test_every_stated_band_is_the_analysts_score`; `tests/test_glossary_pins_technical.py::test_each_band_scores_the_raw_key_it_names`; `tests/test_glossary_pins_technical.py::test_the_scores_that_read_a_value_not_shown`; `tests/test_glossary_pins_technical.py::test_each_raw_value_is_the_named_indicator_in_its_stated_unit`; `tests/test_glossary_pins_units.py::test_the_percent_point_and_range_claims_hold_on_known_series`; `tests/test_glossary_pins_analyst.py::test_the_fundamental_bands_are_the_analysts_table`; `tests/test_glossary_pins_analyst.py::test_each_finnhub_field_is_passed_through_and_read_in_order`; `tests/test_glossary_pins_analyst.py::test_the_pillars_are_zero_to_one_and_stated_by_the_arithmetic`; `tests/test_glossary_pins_analyst.py::test_sentiment_is_the_weighted_net_tone_over_one_hundred`; `tests/test_glossary_pins_analyst.py::test_the_counts_count_what_they_say`; `tests/test_glossary_pins_analyst.py::test_the_relative_strength_is_a_spread_in_percentage_points`; `tests/test_glossary_pins_analyst.py::test_the_excursion_is_a_floored_median_fraction`; `tests/test_glossary_pins_scanner.py::test_each_scanner_feature_is_what_the_glossary_says`; `tests/test_glossary_pins_scanner.py::test_every_meaning_the_glossary_states_has_a_pin` | 🟩 |
 | DLIB-NEV-10 | Never lets a library that builds or parses a role's prompt reach a model vendor except through the agent's own LLM client. | functional | `tests/test_dspy_boundary.py::test_dspy_uses_only_the_agents_engine_with_sockets_refused` | 🟩 |
 | DLIB-STA-01 | Manager is stateless between polls. | functional | _tbd_ | ⬜ |
 | DLIB-STA-02 | Graph effects append-only and idempotent by PM run id. | functional | _tbd_ | ⬜ |
diff --git a/agents/deliberator/prompt_recipe.py b/agents/deliberator/prompt_recipe.py
index f74e8bf9..613a2701 100644
--- a/agents/deliberator/prompt_recipe.py
+++ b/agents/deliberator/prompt_recipe.py
@@ -40,6 +40,11 @@ from agents.deliberator import (
     context_pm,
     context_stop,
     context_values,
+    glossary,
+    glossary_analyst,
+    glossary_bands,
+    glossary_sources,
+    glossary_technical,
     guided_turn,
 )
 from kernel import (
@@ -55,11 +60,12 @@ from kernel.prompt_recipe import recipe_digest

 #: Every module whose source can change the text of a deliberation prompt.
 #: `kernel.deliberation` renders the judge's turn and `kernel.deliberation_prompts`
-#: holds the champion role prompts; the eight `context*` modules build the
-#: CONTEXT / EVIDENCE block interpolated into it. S246's debaters are asked
-#: through `guided_turn` and DSPy's program/engine; the installed DSPy version
-#: is part of this recipe. `kernel.deliberation_guided_render` and
-#: `kernel.deliberation_guided` shapes the turn text every later prompt quotes.
+#: holds the champion role prompts; the eight `context*` modules and the five
+#: `glossary*` modules build the CONTEXT / EVIDENCE block interpolated into it.
+#: S246's debaters are asked through `guided_turn` and DSPy's program/engine;
+#: the installed DSPy version is part of this recipe.
+#: `kernel.deliberation_guided_render` and `kernel.deliberation_guided` shape
+#: the turn text every later prompt quotes.
 PROMPT_MODULES = (
     context,
     context_arithmetic,
@@ -69,6 +75,11 @@ PROMPT_MODULES = (
     context_pm,
     context_stop,
     context_values,
+    glossary,
+    glossary_analyst,
+    glossary_bands,
+    glossary_sources,
+    glossary_technical,
     guided_turn,
     deliberation,
     deliberation_guided,
diff --git a/docs/laws/INDEX.md b/docs/laws/INDEX.md
index 8e873887..79a906ef 100644
--- a/docs/laws/INDEX.md
+++ b/docs/laws/INDEX.md
@@ -42,7 +42,7 @@ Each agent's law files live at `agents/<name>/laws/`:
 | analyst | ✅ LOCKED v1.12 (S284, DL-308) | 31 / 54 | S284 (DL-308) adds and proves `ANLZ-OUT-11`: the lexicon sentiment pillar scores only headlines that name the ticker's company. S279 (DL-302) adds and proves `ANLZ-PERF-02`: the held-stop read shares one lazy Fill read across the book and retains each lineage width; no decision changes. S259 (DL-276) reconciles `PARAM` only: the bounds of `scaled_stop_atr_multiplier` follow the code, no clause changes; S255 (DL-269) adds and proves `ANLZ-OUT-10`: each scored recommendation records its constants and actual mean order; S253 adds and proves `ANLZ-IN-05` (a candidate under `required_history_bars` is scored; only fewer than `min_history_bars` rejects; DRIFT-096); S251 adds and proves `ANLZ-OUT-09` (the held-position stop check; DRIFT-074) and names the graph-pull trigger in `ANLZ-TRG-02` (DRIFT-086); DL-203 reconciles `PARAM` only; S211 adds and proves `ANLZ-OBS-06` for decision-time favourable-excursion target evidence and missing-estimate rejection; S205 rewrites `ANLZ-TYP-01` into required fields without moving the count; S198 declares and proves `ANLZ-OBS-05`; S156 citation check plus S186's `ANLZ-OBS-04`; counters are clauses proven / clauses declared; S204 gives every clause a row and makes rowless clauses a hard gate |
 | scanner | ✅ LOCKED v1.5 (S259, DL-276) | 18 / 41 | S259 (DL-276) reconciles `PARAM` only: the upper bound of `min_average_volume` follows the code, no clause changes; S251 names the graph-pull trigger in `SCAN-TRG-02` (DRIFT-085) and narrows `SCAN-TYP-01`'s version sentence (DRIFT-060); DL-203 reconciles `PARAM` only; S205 rewrites `SCAN-TYP-01` into required fields and closes DRIFT-047 without moving the count; S183's `SCAN-OUT-06`/`SCAN-OUT-07`; counters are clauses proven / clauses declared; S204 gives every clause a row and makes rowless clauses a hard gate |
 | portfolio_manager | ✅ LOCKED v1 (S70), amended **v1.12** (S259, DL-276) | 33 / 51 | S259 (DL-276) reconciles `PARAM` only: the bounds of six rows follow the code, no clause changes; S251 narrows `PM-OBS-01`/`PM-OUT-06`/`PM-STA-04` (no PM snapshot; DRIFT-039), `PM-OBS-04` (per candidate; DRIFT-065), uses emitted strings in `PM-OUT-03` (DRIFT-037), names graph-pull in `PM-TRG-02` (DRIFT-086), narrows `PM-TYP-03`'s version sentence (DRIFT-060); files DRIFT-098; S240 adds and proves `PM-IN-05`: held names weighed once per ticker at the run's own snapshot marks, a resumed run at the snapshot of the run it resumes (DRIFT-079 closed); DL-203 reconciles `PARAM` only; S220 amends and re-proves `PM-NEV-08` / `PM-OBS-03`: correlated issuers contribute on the ADR-0030 `0.50..0.90` ramp and gate detail renders applied weights; S211 adds and proves `PM-OBS-05`: reward-risk compares measured target evidence against stop risk and can reject measured upside below measured downside at the configured floor; S210 amends `PM-NEV-06`/`PM-NEV-08`/`PM-NEV-09` so concentration ratios use deployed capital and deployment-floor evidence is explicit without moving the count; S208 declares and proves `PM-OBS-04`; S197 declared and proved `PM-OBS-03`; S184 made PM-NEV-07/08/09 green and closed the v1.3 widened PM-NEV-06 and PM-TYP-03 rows; S204 gives every clause a row and makes rowless clauses a hard gate |
-| deliberator | ✅ LOCKED v1.20 (S303, DL-340) | 37 / 68 | S303 (DL-340) adds and proves DLIB-OUT-10, the packet states the book, the batch, the ticker's past fills, the order's ATR and position identity, the VIX status and the earnings horizon (work-queue 98). S291 (DL-326) adds and proves DLIB-OUT-09, the judge rules on what distinguishes the order, and corrects DRIFT-118. S277 (DL-289 amendment 4) adds and proves DLIB-FAIL-05, refusal-only sticky switching with one model-attributed row per attempt; re-proves DLIB-FAIL-01, DLIB-OUT-02 (always-written llm_switches) and DLIB-DEP-05 (handed-over fallback construction). S276 (DL-289 amendment 1) adds and proves DLIB-DEP-05 and DLIB-NEV-11; amended DLIB-OUT-02 re-proven for the models that answered; effort defaults to empty. Before that S257 (DL-274) reconciles `PARAM` only: `max_tokens` defaults to 16,384 with the same upper bound and `request_timeout_seconds` may reach 300, no clause changes; S256 (DL-272) adds and proves `DLIB-IDM-04` (settle-on-take and visible reply faults), `DLIB-OBS-08` (every completion, including a repeat, is its own row), and proves spend attribution `DLIB-OBS-02`; S255 (DL-269) adds and proves `DLIB-OUT-08`: recorded arithmetic reproduces before rendering, with first-failure withholding and old-packet parity; DRIFT-102/103 corrected; S254 / ADR-0032 adds and proves `DLIB-NEV-10`: prompt libraries reach vendors only through the agent's own client; before that S252 / DL-261: `DLIB-TRG-01` now proven for the key-and-edge candidate bound and order-property filter, 27 / 59. S246 adds and proves `DLIB-OUT-06` (each debater turn records its guided reasoning exactly as written, or why it could not be read, never failing the turn or the order) and `DLIB-OUT-07` (each debated order's record carries its decision and evidence packet), and amends `DLIB-TYP-01`; S245 adds and proves `DLIB-NEV-09` (every fact a role prompt states about our code is pinned to that code; the false calendar-day staleness fact removed, DRIFT-092); DL-203 reconciles `PARAM` only; S222 moves the vendor adapters to `kernel/` and proves `DLIB-SEC-02` key containment; S214 narrows `vetoed_tickers` to `overturn` verdicts only, routes unreadable judge answers through loud fail-open, and proves `DLIB-OUT-04`; S206 adds and proves `DLIB-NEV-08`; S205 rewrites and proves `DLIB-TYP-01`; S200 adds `DLIB-OBS-07` and turns `DLIB-IDM-02` green by hashing the system prompt too; S199 adds `DLIB-OBS-05`/`DLIB-OBS-06`; S172 proves concurrent-order record order and pending-reply handling; S194 added `DLIB-OBS-04`; S189 added stop-reason audit evidence; S167 added `DLIB-OBS-03` proof |
+| deliberator | ✅ LOCKED v1.21 (S305, DL-342) | 38 / 69 | S305 (DL-342) adds and proves DLIB-OUT-11, the packet states the meaning of every source-owned key it shows, each pinned to its code (work-queue 97 (c)). S303 (DL-340) adds and proves DLIB-OUT-10, the packet states the book, the batch, the ticker's past fills, the order's ATR and position identity, the VIX status and the earnings horizon (work-queue 98). S291 (DL-326) adds and proves DLIB-OUT-09, the judge rules on what distinguishes the order, and corrects DRIFT-118. S277 (DL-289 amendment 4) adds and proves DLIB-FAIL-05, refusal-only sticky switching with one model-attributed row per attempt; re-proves DLIB-FAIL-01, DLIB-OUT-02 (always-written llm_switches) and DLIB-DEP-05 (handed-over fallback construction). S276 (DL-289 amendment 1) adds and proves DLIB-DEP-05 and DLIB-NEV-11; amended DLIB-OUT-02 re-proven for the models that answered; effort defaults to empty. Before that S257 (DL-274) reconciles `PARAM` only: `max_tokens` defaults to 16,384 with the same upper bound and `request_timeout_seconds` may reach 300, no clause changes; S256 (DL-272) adds and proves `DLIB-IDM-04` (settle-on-take and visible reply faults), `DLIB-OBS-08` (every completion, including a repeat, is its own row), and proves spend attribution `DLIB-OBS-02`; S255 (DL-269) adds and proves `DLIB-OUT-08`: recorded arithmetic reproduces before rendering, with first-failure withholding and old-packet parity; DRIFT-102/103 corrected; S254 / ADR-0032 adds and proves `DLIB-NEV-10`: prompt libraries reach vendors only through the agent's own client; before that S252 / DL-261: `DLIB-TRG-01` now proven for the key-and-edge candidate bound and order-property filter, 27 / 59. S246 adds and proves `DLIB-OUT-06` (each debater turn records its guided reasoning exactly as written, or why it could not be read, never failing the turn or the order) and `DLIB-OUT-07` (each debated order's record carries its decision and evidence packet), and amends `DLIB-TYP-01`; S245 adds and proves `DLIB-NEV-09` (every fact a role prompt states about our code is pinned to that code; the false calendar-day staleness fact removed, DRIFT-092); DL-203 reconciles `PARAM` only; S222 moves the vendor adapters to `kernel/` and proves `DLIB-SEC-02` key containment; S214 narrows `vetoed_tickers` to `overturn` verdicts only, routes unreadable judge answers through loud fail-open, and proves `DLIB-OUT-04`; S206 adds and proves `DLIB-NEV-08`; S205 rewrites and proves `DLIB-TYP-01`; S200 adds `DLIB-OBS-07` and turns `DLIB-IDM-02` green by hashing the system prompt too; S199 adds `DLIB-OBS-05`/`DLIB-OBS-06`; S172 proves concurrent-order record order and pending-reply handling; S194 added `DLIB-OBS-04`; S189 added stop-reason audit evidence; S167 added `DLIB-OBS-03` proof |
 | execution | ✅ LOCKED **v1.16** (S283, DL-306) | 45 / 70 | S283 (DL-306) adds and proves `EXEC-OBS-08` (no broker read is cut at a page limit; run-start reconciliation reads every order the graph waits on, by id where no listing shows it) and `EXEC-PERF-03` (a run-start broker read is bounded by the book), with PARAM row `broker_recent_order_days`. S280 (DL-303) amends and proves `EXEC-OUT-07` (an order the broker ended after filling part of it is a fill of that part, its rest told once) and adds and proves `EXEC-TYP-04` (`Fill.broker_filled_quantity`, read by every reader of an executed size); `EXEC-OBS-06` matches on the filled quantity. S279 (DL-302) adds and proves `EXEC-PERF-02`: the drop sweep reads each label once, sees written drops and contains one failed-read fault; the stop plan shares one lazy Fill read; no decision changes. S258 (DL-276) reconciles `PARAM` only: the bounds of `slippage_bps`, `min_promotion_runs`, `min_approval_rate` and `alpaca_timeout` follow the code, no clause changes; S252 / DL-261: `EXEC-TRG-07` bounds sync requests; new proven `EXEC-TRG-08` names graph-pull submit and its candidate/grace rule; DRIFT-100 corrected, 40 / 66. S251 adds and proves `EXEC-IDN-04` (the divergence-family Flag exception, `owns_graph` widened; DRIFT-094), names the contract's fields in `EXEC-OUT-01/02/04/05` (DRIFT-061) and narrows `EXEC-TYP-03`'s version sentence (DRIFT-060); S248 adds/proves `EXEC-OBS-07`: a broker-position divergence is flagged per episode, `critical` only when it survived a run, whatever the ticker's history; S230 adds/proves `EXEC-OBS-06`: the broker stop is the PM-decided stop, read through the shared resolver, and a mismatched live stop is replaced in place with `replaced_at`/`replaces` markers; S227 adds/proves `EXEC-NEV-07`: degraded `RunRequest`s hold buys without deliberation wait while exits and protective stops continue; DL-203 reconciles `PARAM` only; S209 amends `EXEC-OBS-05` so the stale-order sweep compares stop identity, not liveness views, without moving the count; S205 rewrites `EXEC-TYP-03` into required fields and records DRIFT-060/DRIFT-061; S190 adds/proves `EXEC-OBS-05`, the missing `EXEC-OBS-03` liveness limb, and `EXEC-STA-05`; counters are clauses proven / clauses declared; S204 gives every clause a row and makes rowless clauses a hard gate |
 | monitor | ✅ LOCKED v1.4 (S279, DL-302) | 22 / 47 | S279 (DL-302) adds and proves `MON-PERF-03`: the end-of-run evaluation shares one lazy Fill read across the book and retains each decided width; no decision changes. S252 / DL-261: `MON-TRG-02` bounds both work kinds, sync from requests and their linked snapshot; DRIFT-097 corrected, 21 / 46 unchanged. S251 names the graph-pull triggers in `MON-TRG-02` (DRIFT-086) and files DRIFT-097 for the unbounded sync poll; S205 rewrites and proves `MON-TYP-01`; counters are clauses proven / clauses declared; S204 gives every clause a row and makes rowless clauses a hard gate |
 | reporter | ✅ LOCKED v1.5 (S253, DL-262, DL-263) | 26 / 43 | S253 rewrites `RPT-OUT-02` (book counts from the broker's fills in the run's window, outcomes since the inception; DRIFT-099), amends `RPT-IN-01` and `RPT-NEV-03` (DRIFT-101), and adds and proves `RPT-IDM-04`; S251 names the run's own benchmark lineage in `RPT-OUT-07` (DRIFT-087) and the graph-pull trigger in `RPT-TRG-02` (DRIFT-086); v1.3 (DL-224) latest-per-date snapshot; S226 adds benchmark-relative `performance_metrics`, as-of bounded graph reads, contained performance failure, and backward-compatible snapshots; S205 rewrites `RPT-TYP-01`; S156 removed orphan `RPT-OBS-03`; S204 gives every clause a row and makes rowless clauses a hard gate |
diff --git a/docs/laws/ledger.md b/docs/laws/ledger.md
index 63557159..eb3f8fc4 100644
--- a/docs/laws/ledger.md
+++ b/docs/laws/ledger.md
@@ -40,7 +40,7 @@ and torn down to zero. Historical Neo4j rows remain valid evidence for the pre-S
 | analyst | ✅ v1.12 (LOCKED) | 31 / 54 | 🟨 partial — **31 of 54 clauses proven** after S284 (DL-308) adds and proves `ANLZ-OUT-11`: the lexicon sentiment pillar scores only headlines that name the ticker's company, no pillar below two; before that S279 (DL-302) adds and proves `ANLZ-PERF-02`: the held-stop read shares one lazy Fill read across the book and retains each lineage width, no decision changes; before that S259 (DL-276) reconciles `PARAM` only (the bounds of `scaled_stop_atr_multiplier` follow the code; no clause moves) and S255 (DL-269) adds and proves `ANLZ-OUT-10`: each scored recommendation records its constants and actual mean order; before that S253 (DL-263) adds and proves `ANLZ-IN-05`: a candidate under `required_history_bars` is scored on the indicators its bars allow, each missing core indicator visible as `<metric>_missing_bars`, and only fewer than `min_history_bars` rejects (DRIFT-096); before that S251 (DL-260) adds and proves `ANLZ-OUT-09`: a held position's stop check reads the shared stop-width resolver, a close at or below the decided stop is a forced `stop` sell, a live broker stop owns the exit, an unreadable book is a fault (DRIFT-074); `ANLZ-TRG-02` names the graph-pull trigger (DRIFT-086); before that S211 adds and proves `ANLZ-OBS-06`: decision-time favourable-excursion target evidence is measured from prior settled windows, serialized, and missing evidence rejects instead of falling back to a constant target; S205 rewrites `ANLZ-TYP-01` into required fields without moving the count; S198 adds and proves `ANLZ-OBS-05`; S186 adds and proves `ANLZ-OBS-04`; S204 gives every clause a row and promotes missing rows to a hard gate · S152 declared 3 new clauses (43→46) · S169-sweep demoted `ANLZ-OBS-01` |
 | forecaster | ✅ v1.14 (LOCKED) | 30 / 57 | 🟨 partial — **30 of 57 clauses proven**; S292 (work-queue 142, DRIFT-117) amends `FORE-IDN-01` to say the return leg scores with the injected model or the fixed fake and a return `Model` node names the scorer, a partial proof, count unchanged; before that, the forecaster image chore (work-queue 141 A, DRIFT-116) amends `FORE-IDN-01` and `FORE-PERF-01` to say the sentiment leg scores with the injected model or the neutral fake and FinBERT is an offline research scorer, with partial proofs on both (the image installs the `barrier` extra only; a sentiment `Model` node names the scorer); before that, after S288 (DL-312): each claim states its return and its settlement what happened (`FORE-OUT-11`), the scorecard's return scores (`FORE-OUT-12`), both new and green; before that, 28 / 55 after S286 (DL-310): a barrier claim on every held name (`FORE-OUT-09`, `FORE-OUT-10`, `FORE-PERF-04` new and green); before that, 25 / 52 after S252 (DL-261): `FORE-TRG-01` bounds both current-run finders before props are read; local calls stay unbounded; 25 / 52 unchanged; v1.9 (S251, DL-260) names the four legs in `FORE-IDN-01`, one recorded node per prediction in `FORE-OBS-01` (DRIFT-081) and the three shadow scorecards in `FORE-IDM-03` (DRIFT-083), all still gray, count unchanged; v1.8 (S243, DL-247) amends and re-proves `FORE-FAIL-04`: a designed "no claim" records a `warning`, a missing or broken input an `error` (DRIFT-089), count unchanged; after S241 (DL-243) adds and proves `FORE-OUT-08` (each claim settled once by EXP-018's rule from a provider-written `MarketData`; `barrier_scorecard` over EXP-018's fixed climatology), `FORE-IDM-05` (settled once, one pass per run) and `FORE-FAIL-05` (void with a named reason, never a false outcome), and amends and re-proves `FORE-IDN-02`/`TRG-01`/`OUT-03`; v1.6 (S239, DL-241 D10) re-words `FORE-IN-07`/`TRG-01`/`OUT-07`/`IDM-04`/`FAIL-04`/`NEV-04` for the provider-written history, count unchanged; before that the S239 follow-up amends and re-proves `FORE-TRG-01`/`FORE-TRG-02` (the deployed graph-pull loop fires `forecast_barrier` only; count unchanged); S239 amends `FORE-IDN-02` and adds `FORE-IN-07`, `FORE-OUT-07`, `FORE-IDM-04`, `FORE-FAIL-04` (the barrier claim), each proven; 27 have a gray row |
 | portfolio_manager | ✅ v1 (LOCKED, amended **v1.12**) | 33 / 51 | 🟨 partial — **33 of 51 clauses proven** after S259 (DL-276) reconciles `PARAM` only (the bounds of six rows follow the code; no clause moves) and S251 (DL-260) narrows `PM-OBS-01`/`PM-OUT-06`/`PM-STA-04` to what `PMRun` and `OrderIntentResult` carry (the `portfolio_state_snapshot` promise withdrawn, DRIFT-039; `PM-STA-04` now green), makes `PM-OBS-04` per candidate (DRIFT-065), uses the emitted reason strings in `PM-OUT-03` (DRIFT-037), names the graph-pull trigger in `PM-TRG-02` (DRIFT-086) and narrows `PM-TYP-03`'s version sentence (DRIFT-060); DRIFT-098 filed for `PM-OUT-01`/`PM-TYP-03`; before that S240 adds and proves `PM-IN-05`: a run weighs each held ticker once at its own snapshot mark (adoption mark, then cost, as fallbacks) and a resumed run reads the snapshot of the run it resumes, closing DRIFT-079; `PM-IDN-01` stays gray (current-state conjunct proven, the whole-purpose boundary proof still owed); S220 amends and re-proves `PM-NEV-08` / `PM-OBS-03`: correlated issuers contribute on the ADR-0030 `0.50..0.90` ramp and gate detail renders the applied weights; S211 adds and proves `PM-OBS-05`: reward-risk now compares measured target evidence against stop risk, varies across measured profiles, and rejects measured upside below measured downside at the configured floor; S210 amends `PM-NEV-06`/`PM-NEV-08`/`PM-NEV-09` so concentration ratios use deployed capital and deployment-floor evidence is explicit without moving the count; S208 declares and proves `PM-OBS-04`; S197 declared and proved `PM-OBS-03`; S184 made PM-NEV-07/08/09 green and closed the v1.3 widened PM-NEV-06 and PM-TYP-03 rows |
-| deliberator | ✅ v1.20 (LOCKED) | 37 / 68 | S303 (DL-340) adds and proves DLIB-OUT-10, the packet states the book, the batch, the ticker's past fills, the order's ATR and position identity, the VIX status and the earnings horizon (work-queue 98). S291 (DL-326) adds and proves DLIB-OUT-09, the judge rules on what distinguishes the order, and corrects DRIFT-118. S277 (DL-289 amendment 4) adds and proves DLIB-FAIL-05, refusal-only sticky switching with one model-attributed row per attempt; re-proves DLIB-FAIL-01, DLIB-OUT-02 (always-written llm_switches) and DLIB-DEP-05 (handed-over fallback construction). S276 (DL-289 amendment 1) adds and proves DLIB-DEP-05 and DLIB-NEV-11; amended DLIB-OUT-02 re-proven for the models that answered; effort defaults to empty. 🟨 partial — **35 of 66 clauses proven** after S257 (DL-274) reconciles `PARAM` only (the output cap 16,384, the peer wait up to 300 seconds; no clause moves) and S256 (DL-272) adds and proves `DLIB-IDM-04` (settle-on-take and visible reply faults), `DLIB-OBS-08` (every completion is its own row), and proves spend attribution `DLIB-OBS-02`; S255 (DL-269) adds and proves `DLIB-OUT-08`: recorded arithmetic reproduces before rendering, with first-failure withholding and old-packet parity; DRIFT-102/103 corrected; before that S254 / ADR-0032: `DLIB-NEV-10` proves prompt libraries use only the agent's own client; before that S252 (DL-261): `DLIB-TRG-01` now proven for the key-and-edge candidate bound and order-property filter, 27 / 59; before that S246 (DL-252) adds and proves `DLIB-OUT-06` (each defender and challenger turn records its guided reasoning, readings then gaps before the argument, exactly as written or why it could not be read, and an unreadable one never fails the turn or the order) and `DLIB-OUT-07` (each debated order's record carries its decision and evidence packet), and amends `DLIB-TYP-01` (`DebateTurnRecord.reasoning`, `.reasoning_error`); before that S245 (DL-251) adds and proves `DLIB-NEV-09`: every fact the challenger and judge prompts state about our code is pinned by a test that reads that code, the false calendar-day staleness fact and the stale name-correlation example are gone (DRIFT-092), and the champions rebuild byte for byte from pack-side sources; before that S222 moves its vendor adapters to `kernel/` and proves `DLIB-SEC-02` with a key-containment sentinel; S214 narrows `vetoed_tickers` to `overturn` verdicts only, routes unreadable judge answers through loud fail-open, and proves `DLIB-OUT-04`; S206 adds and proves `DLIB-NEV-08`: rendered debate-context verdicts name their enforcing check and agent, while descriptive stop-target regime evidence has no verdict; S205 rewrites and proves `DLIB-TYP-01`; S200 adds `DLIB-OBS-07` and promotes `DLIB-IDM-02`; S199 adds `DLIB-OBS-05`/`DLIB-OBS-06`; S172 proves concurrent-order record order and pending-reply handling; S194 adds `DLIB-OBS-04`; S189 added stop-reason audit evidence; S167 proves queryable fail-open causes |
+| deliberator | ✅ v1.21 (LOCKED) | 38 / 69 | S305 (DL-342) adds and proves DLIB-OUT-11, the packet states the meaning of every source-owned key it shows, each pinned to its code (work-queue 97 (c)). S303 (DL-340) adds and proves DLIB-OUT-10, the packet states the book, the batch, the ticker's past fills, the order's ATR and position identity, the VIX status and the earnings horizon (work-queue 98). S291 (DL-326) adds and proves DLIB-OUT-09, the judge rules on what distinguishes the order, and corrects DRIFT-118. S277 (DL-289 amendment 4) adds and proves DLIB-FAIL-05, refusal-only sticky switching with one model-attributed row per attempt; re-proves DLIB-FAIL-01, DLIB-OUT-02 (always-written llm_switches) and DLIB-DEP-05 (handed-over fallback construction). S276 (DL-289 amendment 1) adds and proves DLIB-DEP-05 and DLIB-NEV-11; amended DLIB-OUT-02 re-proven for the models that answered; effort defaults to empty. 🟨 partial — **35 of 66 clauses proven** after S257 (DL-274) reconciles `PARAM` only (the output cap 16,384, the peer wait up to 300 seconds; no clause moves) and S256 (DL-272) adds and proves `DLIB-IDM-04` (settle-on-take and visible reply faults), `DLIB-OBS-08` (every completion is its own row), and proves spend attribution `DLIB-OBS-02`; S255 (DL-269) adds and proves `DLIB-OUT-08`: recorded arithmetic reproduces before rendering, with first-failure withholding and old-packet parity; DRIFT-102/103 corrected; before that S254 / ADR-0032: `DLIB-NEV-10` proves prompt libraries use only the agent's own client; before that S252 (DL-261): `DLIB-TRG-01` now proven for the key-and-edge candidate bound and order-property filter, 27 / 59; before that S246 (DL-252) adds and proves `DLIB-OUT-06` (each defender and challenger turn records its guided reasoning, readings then gaps before the argument, exactly as written or why it could not be read, and an unreadable one never fails the turn or the order) and `DLIB-OUT-07` (each debated order's record carries its decision and evidence packet), and amends `DLIB-TYP-01` (`DebateTurnRecord.reasoning`, `.reasoning_error`); before that S245 (DL-251) adds and proves `DLIB-NEV-09`: every fact the challenger and judge prompts state about our code is pinned by a test that reads that code, the false calendar-day staleness fact and the stale name-correlation example are gone (DRIFT-092), and the champions rebuild byte for byte from pack-side sources; before that S222 moves its vendor adapters to `kernel/` and proves `DLIB-SEC-02` with a key-containment sentinel; S214 narrows `vetoed_tickers` to `overturn` verdicts only, routes unreadable judge answers through loud fail-open, and proves `DLIB-OUT-04`; S206 adds and proves `DLIB-NEV-08`: rendered debate-context verdicts name their enforcing check and agent, while descriptive stop-target regime evidence has no verdict; S205 rewrites and proves `DLIB-TYP-01`; S200 adds `DLIB-OBS-07` and promotes `DLIB-IDM-02`; S199 adds `DLIB-OBS-05`/`DLIB-OBS-06`; S172 proves concurrent-order record order and pending-reply handling; S194 adds `DLIB-OBS-04`; S189 added stop-reason audit evidence; S167 proves queryable fail-open causes |
 | execution | ✅ v1.16 (LOCKED) | 45 / 70 | 🟨 partial — **45 of 70 clauses proven** after S283 (DL-306) adds and proves `EXEC-OBS-08` (no broker read is cut at a page limit; run-start reconciliation reads every order the graph waits on, by id where no listing shows it) and `EXEC-PERF-03` (a run-start broker read is bounded by the book: open orders, the recent window, the waiting Fills), with PARAM row `broker_recent_order_days`; before that S280 (DL-303) amends and proves `EXEC-OUT-07` (a partly filled ended order is a fill of its part, its rest told once) and adds and proves `EXEC-TYP-04` (`Fill.broker_filled_quantity`, read by every reader of an executed size), `EXEC-OBS-06` matching on the filled quantity; before that S279 (DL-302) adds and proves `EXEC-PERF-02`: the drop sweep reads each label once, sees written drops and contains one failed-read fault, and the stop plan shares one lazy Fill read, no decision changes; before that S258 (DL-276) reconciles `PARAM` only (the bounds of four rows follow the code; no clause moves) and S252 (DL-261): `EXEC-TRG-07` bounds sync requests; new proven `EXEC-TRG-08` names graph-pull submit and its candidate/grace rule; DRIFT-100 corrected, 40 / 66; before that S251 (DL-260) adds and proves `EXEC-IDN-04`: execution writes divergence-family `Flag`/`FlagResolution` nodes and no others, both labels now in `owns_graph` as the one declared shared pair (DRIFT-094); `EXEC-OUT-01`/`-02`/`-04`/`-05` name the contract's fields (DRIFT-061); `EXEC-TYP-03`'s version sentence (DRIFT-060); before that S248 adds/proves `EXEC-OBS-07`: a broker-position divergence is flagged per episode (`warn` at first sight under a subject naming the first-sight snapshot, `critical` only if still present at the next run-start reconciliation, a new episode at `warn` whatever the ticker's history, one unresolved Flag per live divergence); S230 adds/proves `EXEC-OBS-06`: the broker stop's width comes through the shared stop-width resolver (PM lineage first, fallback only without it) and a live stop resting off its decided price is replaced in place, never cancelled and re-placed; S227 adds/proves `EXEC-NEV-07`: degraded `RunRequest`s hold buys without deliberation wait while exits and protective stops continue; S209 amends `EXEC-OBS-05` so the stale-order sweep compares stop identity, not liveness views, without moving the count; S205 rewrites `EXEC-TYP-03` into required fields and records DRIFT-060/DRIFT-061; S190 added/proved `EXEC-OBS-05`, the missing `EXEC-OBS-03` liveness limb, and `EXEC-STA-05`; S204 gives every clause a row and promotes missing rows to a hard gate |
 | monitor | ✅ v1.4 (LOCKED) | 22 / 47 | 🟨 partial — **22 of 47 clauses proven** after S279 (DL-302) adds and proves `MON-PERF-03`: the end-of-run evaluation shares one lazy Fill read across the book and retains each decided width, no decision changes; before that S252 (DL-261): `MON-TRG-02` bounds both work kinds, sync from requests and their linked snapshot; DRIFT-097 corrected, 21 / 46 unchanged; S251 (DL-260) names the graph-pull triggers in `MON-TRG-02` with the key-and-edge bound for `ExecutionRun` work only (DRIFT-086; the sync poll is DRIFT-097), count unchanged; after S205 rewrites and proves `MON-TYP-01`; S204 gives every clause a row and promotes missing rows to a hard gate |
 | reporter | ✅ v1.5 (LOCKED) | 26 / 43 | 🟨 partial — **26 of 43 clauses proven** after S253 (DL-262, DL-263) rewrites `RPT-OUT-02` (the book counts are the broker's filled `Fill`s in the run's window, the outcomes cumulative since the inception; DRIFT-099), amends `RPT-IN-01` and `RPT-NEV-03` (an undefined metric is absent; DRIFT-101), and adds and proves `RPT-IDM-04` (no fill refreshed after the run is read; a re-report reproduces the book); S251 (DL-260) says `RPT-OUT-07`'s benchmark is the run's own `MarketData` by lineage, a missing one `missing benchmark` (DRIFT-087), and names the graph-pull trigger in `RPT-TRG-02` (DRIFT-086), count unchanged; v1.3 (work-queue 88, DL-224) was never reflected here and is now; after S226 adds benchmark-relative performance metrics, as-of bounded graph reads, contained performance failure, and backward-compatible `performance_metrics`; S205 rewrites `RPT-TYP-01` into required fields; S204 gives every clause a row and promotes missing rows to a hard gate |
diff --git a/pyproject.toml b/pyproject.toml
index 86a8ab99..679fba94 100644
--- a/pyproject.toml
+++ b/pyproject.toml
@@ -1,6 +1,6 @@
 [project]
 name = "trading-agents"
-version = "0.137.01"
+version = "0.138.00"
 description = "An operator-controlled, single-user, agent-based trading system. Domain logic lives only in agents; the kernel is plumbing; contracts are the shared boundary."
 requires-python = ">=3.13"
 dependencies = [
diff --git a/tests/fixtures/glossary_live_keys.json b/tests/fixtures/glossary_live_keys.json
new file mode 100644
index 00000000..63ad554a
--- /dev/null
+++ b/tests/fixtures/glossary_live_keys.json
@@ -0,0 +1,86 @@
+{
+ "measured": "2026-12-08, the live graph, the 49 stored debate packets of 2026-08-07 to 2026-12-07 (kit wq97c-2026-12-08/measure_keys.py)",
+ "keys": {
+  "analyst": [
+   "atr_pct",
+   "atr_pct_score",
+   "bollinger_position",
+   "bollinger_position_score",
+   "choppiness",
+   "choppiness_score",
+   "composite_score",
+   "confidence",
+   "current_ratio",
+   "debt_equity",
+   "ema_spread_pct",
+   "ema_spread_pct_score",
+   "eps_growth",
+   "favorable_excursion_horizon_days",
+   "favorable_excursion_lookback_windows",
+   "favorable_excursion_pct",
+   "favorable_excursion_sample_count",
+   "fundamental_score",
+   "fundamentals_available",
+   "geometric_pattern",
+   "geometric_pattern_score",
+   "golden_cross",
+   "golden_cross_score",
+   "history_bars",
+   "indicators_available",
+   "macd_histogram",
+   "macd_histogram_score",
+   "net_margin",
+   "nw_deviation_pct",
+   "nw_deviation_pct_score",
+   "obv",
+   "obv_score",
+   "pb",
+   "pe",
+   "relative_strength",
+   "revenue_growth",
+   "roe",
+   "rs_score",
+   "rsi",
+   "rsi2",
+   "rsi2_score",
+   "rsi_score",
+   "sentiment_articles",
+   "sentiment_batch_weighted_articles",
+   "sentiment_negative_words",
+   "sentiment_own_headlines",
+   "sentiment_positive_words",
+   "sentiment_score",
+   "sentiment_served_headlines",
+   "sentiment_subject_filtered",
+   "sma_distance_pct",
+   "sma_distance_pct_score",
+   "stochastic_k",
+   "stochastic_k_score",
+   "technical_score",
+   "turnaround",
+   "turnaround_score",
+   "williams_r",
+   "williams_r_score"
+  ],
+  "scanner": [
+   "average_volume",
+   "beta",
+   "days_to_earnings",
+   "latest_close",
+   "relative_strength"
+  ],
+  "finnhub": [
+   "currentRatioQuarterly",
+   "epsGrowthTTMYoy",
+   "netProfitMarginTTM",
+   "pbAnnual",
+   "pbQuarterly",
+   "peBasicExclExtraTTM",
+   "peTTM",
+   "revenueGrowthTTMYoy",
+   "roeTTM",
+   "totalDebt/totalEquityAnnual",
+   "totalDebt/totalEquityQuarterly"
+  ]
+ }
+}
diff --git a/tests/test_prompt_recipe.py b/tests/test_prompt_recipe.py
index 834a11d7..dc5ccf30 100644
--- a/tests/test_prompt_recipe.py
+++ b/tests/test_prompt_recipe.py
@@ -8,15 +8,13 @@ External I/O: writes one temporary module to tmp_path.

 from __future__ import annotations

-import sys
+import ast
+import importlib
+from pathlib import Path
 from types import ModuleType
-from typing import TYPE_CHECKING

 from kernel.prompt_recipe import RECIPE_UNKNOWN, recipe_digest

-if TYPE_CHECKING:
-    from pathlib import Path
-

 def _module(name: str, source: str, tmp_path: Path) -> ModuleType:
     path = tmp_path / f"{name}.py"
@@ -165,6 +163,8 @@ def _first_party_closure(roots: tuple[str, ...]) -> set[str]:
     `contracts/` is excluded on purpose: it carries typed payload shapes, not
     prompt text, and folding it in would make the digest move on every unrelated
     contract edit — turning a precise signal into noise that nobody reads.
+    S305 reads each module's import statements, not its attributes: a module
+    that exports only data (the glossary's dicts) was invisible to the old walk.
     """
     seen: set[str] = set()
     queue = list(roots)
@@ -172,14 +172,17 @@ def _first_party_closure(roots: tuple[str, ...]) -> set[str]:
         name = queue.pop()
         if name in seen:
             continue
-        module = sys.modules.get(name)
-        if module is None:
-            continue
         seen.add(name)
-        for attr in vars(module).values():
-            child = getattr(attr, "__module__", None) or getattr(attr, "__name__", None)
-            if isinstance(child, str) and child.startswith(
-                ("agents.deliberator.", "kernel.")
-            ):
-                queue.append(child)
+        module = importlib.import_module(name)
+        tree = ast.parse(Path(str(module.__file__)).read_text(encoding="utf-8"))
+        for node in ast.walk(tree):
+            if isinstance(node, ast.ImportFrom) and node.module and not node.level:
+                parent = importlib.import_module(node.module)
+                named = (getattr(parent, alias.name, None) for alias in node.names)
+                queue.extend(
+                    child.__name__
+                    for child in (parent, *named)
+                    if isinstance(child, ModuleType)
+                    and child.__name__.startswith(("agents.deliberator.", "kernel."))
+                )
     return {name for name in seen if not name.endswith("prompt_recipe")}
diff --git a/uv.lock b/uv.lock
index 6ddd359e..ce68bd71 100644
--- a/uv.lock
+++ b/uv.lock
@@ -3715,7 +3715,7 @@ wheels = [

 [[package]]
 name = "trading-agents"
-version = "0.137.1"
+version = "0.138.0"
 source = { virtual = "." }
 dependencies = [
     { name = "cryptography" },
````

---

## Appendix C — the 13 breaks, as exact replacements

Each break replaces the first text with the second in the file named, once (⏎ marks a line break; a cell's leading spaces are part of the text, as the file has them; `nothing` deletes the text); every named test must then fail. Restore with `git checkout -- <file>` before the next. The planner's script (`s305_breaks.py`, kit `wq97c-2026-12-08/`) applies exactly these, byte for byte, and runs the named tests after each.

| # | Break | File | Replace | With | Must fail |
| --- | --- | --- | --- | --- | --- |
| B1 | band cut moved | `agents/deliberator/glossary_bands.py` | `(("lt", 30.0, 80.0), ("lt", 50.0, 65.0), ("lt", 70.0, 50.0)),` | `(("lt", 35.0, 80.0), ("lt", 50.0, 65.0), ("lt", 70.0, 50.0)),` | N1 `[rsi_score]` |
| B2 | op flipped at a cut | `agents/deliberator/glossary_bands.py` | `(("lt", 10.0, 80.0), ("gt", 90.0, 20.0)),` | `(("le", 10.0, 80.0), ("gt", 90.0, 20.0)),` | N1 `[rsi2_score]` |
| B3 | fundamental default changed | `agents/deliberator/glossary_bands.py` | `("roe", ("roeTTM",), False, (("gt", 15.0, 80.0), ("gt", 5.0, 55.0)), 25.0),` | `("roe", ("roeTTM",), False, (("gt", 15.0, 80.0), ("gt", 5.0, 55.0)), 30.0),` | A1 |
| B4 | scanner key dropped | `agents/deliberator/glossary_sources.py` | `    "latest_close": "the last close the scanner read, in usd.", ⏎` | nothing | S1, P5 |
| B5 | fundamentals marked analyst-owned | `agents/deliberator/context_market.py` | `source_metric_map(market.fundamentals[ticker], "finnhub")` | `source_metric_map(market.fundamentals[ticker], "analyst")` | P2 |
| B6 | glossary after the arithmetic | `agents/deliberator/context.py` | `"\n".join((*facts, *glossary_lines(facts), *arithmetic))` | `"\n".join((*facts, *arithmetic, *glossary_lines(facts)))` | P1, T4 |
| B7 | headline filter removed | `agents/deliberator/glossary.py` | `        if not _MAP_LINE.match(line): ⏎             continue ⏎` | nothing | P4 |
| B8 | no-meaning line dropped | `agents/deliberator/glossary.py` | `MEANINGS[owner].get(key, NO_MEANING)` | `MEANINGS[owner].get(key, "")` | P3, V1 |
| B9 | atr_pct unit stated as a fraction | `agents/deliberator/glossary_technical.py` | `average true range over the analyst's ATR period, in percent points of ` | `average true range over the analyst's ATR period, as a fraction of ` | N4 |
| B10 | glossary module dropped from the recipe | `agents/deliberator/prompt_recipe.py` | `    glossary_technical, ⏎     guided_turn, ⏎     deliberation, ⏎` | `    guided_turn, ⏎     deliberation, ⏎` | R1 |
| B11 | analyst key defined with no pin | `agents/deliberator/glossary_analyst.py` | `    "history_bars": "how many daily bars the analyst scored this ticker on.", ⏎` | `    "history_bars": "how many daily bars the analyst scored this ticker on.", ⏎     "history_days": "how many calendar days the bars span.", ⏎` | S2, P5 |
| B12 | analyst relative_strength given the scanner's unit | `agents/deliberator/glossary_technical.py` | `relative-strength window, in percentage points (5 means it beat the ` | `relative-strength window, as a fraction (0.05 means it beat the ` | A6 |
| B13 | owner order changed | `agents/deliberator/glossary.py` | `OWNERS = ("analyst", "scanner", "finnhub")` | `OWNERS = ("analyst", "finnhub", "scanner")` | V1 |

---

## Planner's verification — 2026-12-09

Kit OneDrive `wq97c-2026-12-08/handback/`.

- **Blobs:** each of the 17 Appendix B files on `a462ad43` equals the prototype's (`appendix_b_blobs.txt`); the branch changes the prototype's 28 files plus this spec and the sprint README, nothing else.
- **Breaks:** `s305_breaks.py` against the builder's tests: 13 of 13 red, each on its named tests, the tree clean after (`breaks_vs_builder.txt`).
- **The planner's tests in place:** the prototype's eleven test and support files in place of the builder's: the step-2 command 52 passed on the builder's code; the builder's files restored after (`planner_tests_in_place.txt`).
- **`make ci`:** exit 0, all 16 steps; 5,665 passed, 9 skipped, 100.00 %; the dependency audit clean but the one accepted advisory; detect-secrets and the untracked scan passed (`planner_make_ci.txt`).
- **Gate:** `make gate-ran` from `../ta-s305`: GATE PROVEN for `a462ad43ddd4fa56431144aa612387ffe800d443`; `main` held `8c30ddc0` (docs) above the branch's base, so it was merged into the branch and the merge proven too: GATE PROVEN for `25b762a5a14e272b5497723f1480d11e5c862655` (CI, CodeQL, Security Findings, attempt 1 each).
- **CodeQL:** 151 open on the branch against S304's 147, read after the analyses had finished, the same on both SHAs: the four added are warning-level `py/implicit-string-concatenation-in-list` (alerts 323 to 326) where the builder split long expected strings on purpose, the class accepted for S303; 0 errors (`codeql_open_sprint305.txt`, now the baseline).
- **`main`:** fast-forwarded `8c30ddc0` → `25b762a5`, tag `v0.138.00`; the main checkout's venv needed no change (`uv sync --inexact --locked --all-extras --dry-run`: no changes).
- **F1:** kit `render_live.py` from the main checkout on merged `main`, read-only, no LLM call: MSFT (`pm-run-4d2e8db1c6db4b1f84a088780fd47086`) 14,383 → 25,503 characters, every stored line the same but the boundary line, the owner marks `analyst`, `finnhub`, `scanner`, the glossary at line 38 of 115 right before the score arithmetic, 74 keys, none without a meaning; EMR (`pm-run-cdc789377e744df0ad35d6a954257885`) 69 keys, none without a meaning. Both outputs equal the prototype's byte for byte. PASS (`f1_msft_25b762a5.txt`, `f1_emr_25b762a5.txt`).
- **Deploy:** on the operator's word given in advance ([DL-342](../design-log.md) amendment 1), outside 22:30 to 23:40 UTC: 0 lines moved in `orchestration/packs/` since `s303`'s `3278513a`, and every `_B64` pack on the 18 targets decodes to the repo's file (the vocabulary, credential tests, LLM, grants, secret map and issuer map; the other 15 are the master's public key) (`deploy_packs_s305.txt`), so an image-only retag; images `s305` from `v0.138.00` (run 48067657773, 15 of 15); the 16 apps, `dispatcher-cron` and `status-cron` retagged 13:14 to 13:21 UTC, 18 of 18 `Succeeded`, every app `Running`, and each equal to the snapshot taken before it but for the image tag, KEDA rules included (`fleet_before_s305.json`, `fleet_after_s305.json`, `deploy_verify_s305.txt`); `DeployRecord` `deploy:2026-12-08T13:23:27.600646+00:00:s305:25b762a5…` (`deploy_record_s305.txt`). `s305` carries S304's dispatcher unchanged, so S304's F2 reads on the `s305` job.
- **Not done:** F2 (the first debated order on `s305`: the stored packet's maps owner-marked, its glossary equal to `glossary_lines` of its own facts, no `no meaning recorded` line or each named as a new key, `prompt_recipe_hash` from merged `main`, the three `system_prompt_hash` unchanged, no order failed open, input tokens a call about +3,000 against the night before).
