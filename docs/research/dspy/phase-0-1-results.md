# The debate's scorecard, and the two gates its rulings asked for: Phase 0 and Phase 1 results

**Part of:** [R009](INDEX.md) · **Run:** 2026-12-11 by the planner, $0, no LLM call · **Plan:**
[improvement-plan.md](improvement-plan.md) · **Decision record:** [DL-345](../../design-log.md)
amendment 1 · **Work-queue:** 149 · **Kit:** OneDrive `trading-agents-data/dspy-phase0-2026-12-11/`
(`build_cases.py`, `scorecard.py`, `v0_earnings.py`, `v0_rebuy.py`, `v0_cooloff.py`, each script's
output beside it; the case file carries SIP-derived prices, so it stays out of this public repo)

> *"Phase 2's budget => wait, start Phase 0 and 1"* (operator, 2026-12-11)

Every figure here is **[measured]**: read from the live graph, the paper account or the panel on
2026-12-11 by the scripts named above.

> ⚠️ **Corrected 2026-12-14 ([DL-345](../../design-log.md) amendment 8).** The "285 real debates" below
> are **178 distinct real orders**, 66 repeats of the same ticker and day, and **41 orders of two load
> tests** (`verify-*`, 2026-08-19 and 2026-09-01). On the 178 the ruling's AUC against a stop-out is
> **0.534 [0.491, 0.575]** (55 bad, 114 not): still not told from chance, so the conclusion stands. The
> sentence that overturned orders hit their stop *less* often is **withdrawn**: 19 of the 22 were load
> tests. The figures below are left as published; the three tables that change are restated
> under [the corrected case set](#the-corrected-case-set-2026-12-14). M2 and M4 to M7 were not re-read.

---

## Headline

1. **The rulings have never told a good buy from a bad one.** Over 276 debated buys with an outcome,
   the ruling's AUC against a stop-out is **0.492 [0.449, 0.535]**. Bought anyway, the orders the
   judge *overturned* hit their stop *less* often (18 %) than those it told to `revise` (32 %).
   The analyst's own confidence does no better (0.529 [0.451, 0.606]). So the packet may carry no
   information about a ten-session stop-out, and a judge reading it cannot be tuned to find some.
2. **A correction to DL-345.** The judge never ruled `uphold` half the time. Of the 163 `uphold`
   rulings counted before 2026-09-16, **137 were not rulings**: they are the fail-open default,
   written with no debate when the model could not be reached (132 in August, 5 in September). Real
   rulings: 237 `revise`, 26 `uphold`, 22 `overturn` of 285. The judge has said `revise` to
   **83 %** of every order it ever read, and to 100 % since 2026-09-16.
3. **Neither gate the rulings asked for pays.** Widening the scanner's earnings window to cover the
   hold, and a cool-off before buying back a name just stopped out, both fail their bars on ten years
   of the 500 largest US companies. Holding through earnings means more stop-outs but no lower
   return; a name just stopped out does *better* on average afterwards. No sprint follows from either.

---

## The case set (the plan's method, step 1)

| | Count |
| --- | --- |
| Debated orders recorded | 422 |
| Not a real debate (failed open: no turns; the ruling is the `uphold` default) | 137 |
| **Real debates** (the case set) | **285**: 279 buys, 6 sells |
| Packet rebuilt from its `PMRun` with `main`'s code | 285 of 285 |
| Packet stored | 51 (2 equal to today's render; the format changed since for the other 49) |
| Split, walk-forward | dev: runs to 2026-09-30, 234 · held-out: from 2026-10-01, 51 |
| Outcome label (buys) | bad 84 · good 45 · timeout 147 · not resolved yet 3 · a day touching both 0 |

**The label.** Bought at the open after the run's New York date; `bad` when the low reaches the
order's own `stop_pct` before the high reaches its `target_pct` within ten sessions, `good` the other
way round, `timeout` neither. Alpaca SIP daily bars, split-adjusted.

**A change to the plan's split.** The plan put held-out after 2026-10-31. That leaves 19 cases, so the
line moved to 2026-09-30, which gives 51. The cost: S291's prompt was written on October and November
orders, so held-out favours today's judge. That bias works against a challenger, never for it.

---

## Phase 0: the scorecard today

| # | Measure | Today | Bar | Note |
| --- | --- | --- | --- | --- |
| M1 | Ruling spread | **0 %** held-out (51 of 51 `revise`); 24 % before 2026-09-16 | ≥ 20 % | the last real `uphold` 2026-09-15 (WFC), `overturn` 2026-09-01 (XOM) |
| M2 | Order-specific grounds | **5 of 5** since S291; October 12 %, November 0 % | ≥ 90 % | a rule list of shared design notes on the rationale's opening clause; the hand read of ten held-out rationales finds 2 order-specific, the rule 1, agreeing on 9 of 10 |
| M3 | Decision value (AUC, ruling vs stop-out) | **0.492 [0.449, 0.535]**, n = 84 bad / 192 not | interval wholly above 0.5 | before 2026-09-16, when rulings varied: 0.487 [0.416, 0.551] |
| M4 | Firewall | 4 of 4 at S291's gate | 4 of 4 | needs a paid run to re-read |
| M5 | Grounding | 135 of 16,697 numbers in the debaters' prose not in their packet (**0.81 %**) | not worse | read only on the 51 stored packets; a rebuilt packet differs in format and reads 7.6 % |
| M6 | Reliability | failed open 132 of 302 in August, 5 of 69 in September, **0 since**; slowest call 152 s | 0; within 240 s | debaters' p95 65–71 s, judge's 31 s |
| M7 | Cost per debated order | **about 4× since S291**: $0.20–0.23 before (n = 239), $0.83–1.11 since (n = 5) | ≤ $1.50 | judge call $0.02–0.03 then, $0.10–0.14 now; which change grew the calls is not measured |
| M8 | Stability | not read | ≥ 80 % | needs a paid rerun |

**What each ruling was followed by** (buys with an outcome; the mean is the bracket's return: the stop,
the target, or the close of the tenth session):

| Ruling | Orders | Stop first | Target first | Neither | Mean return |
| --- | --- | --- | --- | --- | --- |
| `uphold` | 25 | 24 % | 0 % | 76 % | +1.19 % |
| `revise` | 229 | 32 % | 19 % | 49 % | −0.43 % |
| `overturn` | 22 | 18 % | 9 % | 73 % | +0.24 % |

**What the data can show.** 84 stop-outs among 276 outcomes: the intervals above are about ±0.045
wide, so an AUC of about 0.55 or more would show. (Checked 2026-12-12 for repeated names and nights: resampling whole nights gives
[0.439, 0.528], whole tickers [0.443, 0.538]; the conclusion is unchanged.) None of the three scores the plan names (the ruling, the analyst's confidence, the composite
score) nor the order's stop-to-target ratio (0.520 [0.461, 0.581]) gets there.

### The corrected case set (2026-12-14)

Recomputed from the same case file ($0; `auc.py`, `auc.txt`, kit OneDrive
`trading-agents-data/dspy-lab-2026-12-14/`). Intervals resample the orders.

| Cases | Orders | Bad / not | Ruling against a stop-out, AUC |
| --- | --- | --- | --- |
| As published | 285 | 84 / 192 | 0.492 [0.444, 0.538] |
| The load tests alone | 41 | 9 / 32 | 0.417 [0.241, 0.616] |
| Without the load tests | 244 | 75 / 160 | 0.520 [0.475, 0.561] |
| **Distinct real orders** | **178** | **55 / 114** | **0.534 [0.491, 0.575]** |

| Ruling, on the 178 | Ruled | Buys with an outcome | Stop first | Target first | Neither |
| --- | --- | --- | --- | --- | --- |
| `uphold` | 15 | 14 | 14 % | 0 % | 86 % |
| `revise` | 160 (90 %) | 152 | 34 % | 28 % | 38 % |
| `overturn` | 3 | 3 | 33 % | 0 % | 67 % |

---

## Phase 1: V0, the two gates the rulings named

**V0a: should the scanner's earnings window cover the hold?** The bar was written in the script
before the run. Universe: EXP-041's panel, the 500 largest US companies by dollar volume, delisted
kept, 2017-01 to 2026-10. Every company-session is an entry (1.32 million). The bracket is the fleet's
median: stop −5 %, target +10 %; the variant +6 %. A window is worth a sprint only if its kept entries
beat today's 5 days in both halves with t ≥ 2 in each, the t taken over months.

| | Discovery 2017–2021 | Confirmation 2022–2026 |
| --- | --- | --- |
| Held through a release: stop-first rate | 44.2 % against 32.4 % without (whole panel) | |
| Held through a release: mean return | +0.470 % against +0.342 % without (whole panel) | |
| Window 7 days vs 5 | +0.007 % per entry, t = +1.80 | −0.009 %, t = **−2.09** |
| Window 10 days vs 5 | +0.016 %, t = +1.75 | −0.017 %, t = −1.88 |
| Window 14 days vs 5 (covers the hold) | +0.029 %, t = +1.78 | −0.022 %, t = −1.38 |
| Window 21 days vs 5 | +0.034 %, t = +1.23 | −0.036 %, t = −1.21 |

**Fails.** No window clears the bar in either half, and the signs flip between halves. With the +6 %
target, discovery clears t ≥ 2 at 7, 10 and 14 days but confirmation is negative at every window.
Earnings inside the hold raise the chance of a stop-out, as the judge says. They do not lower the
return, because the target is hit more often too.

**V0b: a cool-off before buying back a name just sold.** The paper account first, then the panel.

- *The paper account* (`v0_rebuy.py`; 214 orders, partial fills merged; 94 closed round trips).
  Re-buys within 7 days of a sale: 24, mean −5.65 %, 92 % losing. After a *losing* sale: 16, mean
  −6.52 %, **16 of 16 losing**. Every other buy: 70, mean −3.45 %, 77 % losing. Seven of the 16 came
  on one day (2026-08-11), so the sample is thin. It was enough to justify the replay.
- *The panel* (`v0_cooloff.py`, bar fixed before the run: re-buys worse in both halves with t ≤ −2).
  A re-buy is an entry within five sessions of a stop-out of the same name. 40 % of entries qualify.

| | Re-buys: mean, stop-first | Others: mean, stop-first | Monthly difference |
| --- | --- | --- | --- |
| Discovery | +0.490 %, 41.9 % | +0.404 %, 25.8 % | **+0.317 %, t = +2.70** |
| Confirmation | +0.333 %, 44.8 % | +0.212 %, 31.9 % | **+0.455 %, t = +3.81** |

**Fails, in the opposite direction.** Across the market, buying a name just stopped out does better
afterwards: short-term reversal. It is stopped out again more often, which is what the paper account
saw. A cool-off would trade a higher mean for fewer stop-outs.

**V8, the ruling-drift alarm.** Still to build. It is the one Phase 1 item that pays whatever the
debate's value: a judge stuck on `overturn` would block every buy and nothing would say so. It goes
to Codex as a sprint.

---

## What this does to the plan

The plan's stop rule (§5) has two halves: *the stored rulings carry no outcome value*, and *Phase 2
cannot lift M1 and M2*. **The first is now measured true.** The planner's recommendation for
Phase 2, when the OpenAI top-up lands:

1. **Read M3 first, on the dev set, judge-only.** One typed judge with the corrected prompt over the
   228 dev buys: about 230 calls on `gpt-5.5`, about **$18, $9 on batch** [estimated from the $0.078
   judge call].
2. **If its AUC interval still includes 0.5, stop the judge track.** Phases 3 and 4 (GEPA, the
   debaters, about $130–200) are then not worth their cost. The debate stays a cheap safety check
   with the V8 alarm, or it is retired. Retiring it is the operator's call.
3. **If M3 moves,** run Phase 2 in full as planned.

Making the rulings vary (M1) is worth nothing on its own. A ruling that varies at random would pass M1
and still help no order.

**Not measured.** Whether a different outcome (a ten-session return against the market, or a
drawdown) would give the rulings value. Whether the packet the judge reads could predict a stop-out
with more cases. How a debate on today's packet would have ruled on the August and September orders.
