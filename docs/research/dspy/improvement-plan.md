# Making the debate's output better: the plan, the measures and the costs

**Part of:** [R009](INDEX.md) · **Written:** 2026-12-11 by the planner, for the operator's review ·
**Status:** Phases 0 and 1 RUN 2026-12-11 ([results](phase-0-1-results.md)); Phase 2 waits for the OpenAI top-up (the operator, 2026-12-11) · **Decision record:** [DL-345](../../design-log.md) ·
**Work-queue:** 149

> *"develop a plan and verification/measure methodology for improvement in DSPy performance/output.
> develop improvements vectors (prompt, tunables, experiment with dspy methods as described in their
> sample code that i sent you earlier, etc...) identify exact/approximate costings"* (operator,
> 2026-12-11)
>
> *"consider if a cheaper llm can be connected for some/all tests (testing code may not require
> "intelligent" response. it may just require "a response")"* (operator, 2026-12-11; answered in §4)

Every figure is marked. **[measured]** means read from the live graph, the code or a recorded run
on 2026-12-11 (kit OneDrive `trading-agents-data/f2-2026-12-11/`). **[estimated]** means arithmetic
on measured unit prices, with the assumption stated. Prices come from
`orchestration/packs/llm_pricing.json`. In US dollars per million tokens: `gpt-5.5` $5 in and $30
out, `claude-opus-5` $5 in and $25 out, `claude-sonnet-4-6` $3 in and $15 out. A cached read costs
0.1 times the input rate. Three newer Anthropic models are not in that file yet, at Anthropic's list
prices (cached 2026-11-03): `claude-haiku-5-5` $0.10 in and $0.50 out (prompts up to 100,000
tokens), `claude-sonnet-5-5` $2 and $10, `claude-opus-5-5` $4 and $20. Both vendors' batch APIs
charge half.

---

## 1. Where the debate stands

| Fact | Value | Source |
| --- | --- | --- |
| Rulings since 2026-09-16 | **83 of 83 `revise`**, over 36 nights: 40 by `gpt-5.5`, 43 by `claude-opus-5` | [measured] every `DeliberationRun` |
| Rulings before that (Aug to mid-Sep) | 154 `revise`, 26 `uphold`, 22 `overturn` of 202 real debates. *Corrected 2026-12-11:* 137 more `uphold` were the fail-open default, written with no debate ([results](phase-0-1-results.md)) | [measured] |
| What a `revise` changes | Nothing: execution drops only an `overturn` ([ADR-0029](../../decisions/0029-a-revise-is-a-finding-an-overturn-is-a-block.md)) | code `agents/execution/deliberation_gate.py` |
| What S291 changed | The *reasons*. Before it, 43 of the 43 rationales whose packet is stored named reward to risk, a property every order shares ([DL-326](../../design-log.md)). Since then 5 of 5 name evidence about the order itself. The ruling did not change. | [measured] |
| S291's F2 | **Verified failing** on its first bar ("the rulings are not all one value"): EMR, ACN, MSFT, ACN, MET, all `revise` | [measured] |
| How the judge is run | **Not by DSPy.** One `llm.complete` with a system prompt, and the reply is parsed as JSON (`kernel/deliberation.py::judge_verdict`). Only the two debaters run as `dspy.ChainOfThought` with typed readings (S246, S254). | code |
| The judge's examples | 11 examples: 7 rule `revise`, 2 `uphold`, 2 `overturn`. One rules `revise` on fixed-fraction sizing, which the prompt's own instruction calls a design note that "cannot decide the ruling". The prompt contradicts itself. | code `kernel/deliberation_judge_prompt.py` |
| The judge's `revise` bar | "a material weakness the gates do not answer, such as confidence that clears its floor only through one pillar, news or a recent move against the thesis, or an event inside the holding period". With a 10-day hold and a challenger paid to find one, almost every order has one. | code |
| Cost of one debated order, since S291 | `gpt-5.5`: $0.94 (n = 3). `claude-opus-5` at effort `max`: $1.11 (n = 2). 5 calls each. | [measured] `LLMCall` ledger |
| Cost of one judge call (~20,000-token packet and transcript) | `gpt-5.5`: $0.078. `claude-opus-5` `max`: $0.139. | [measured], n = 3 and 2 |
| How often an order is debated | 5 orders on 12 weekday nights since 2026-11-25, so **about $10 a month** live | [measured] |
| Recorded corpus | 422 debated orders; 285 keep their turns; 51 keep their packet; every packet can be rebuilt from its `PMRun` with today's code (S291 F1: 43 of 43) | [measured] |
| Outcome labels | **None exist.** No record says whether a ruling was right (DL-326: "not measured") | [measured] |

**What the debate surfaced that is real.** The two `revise` rulings of 2026-12-10 point at two gaps
that code can close without a model:

- ACN reports earnings on 2026-12-17, inside its hold. The scanner's `earnings_exclusion_days` is
  **5 calendar days** ([agents/scanner/settings.py](../../../agents/scanner/settings.py)). The hold
  `base_max_holding_days` is **10**
  ([agents/provider/settings.py](../../../agents/provider/settings.py)). So the scanner checks a
  window shorter than the hold.
- ACN and MET were each **sold during the 2026-12-10 session and bought back that night**. MET was
  sold at a loss. No rule waits before buying back a name just sold.

---

## 2. What "better" means: the measures

One scorecard is used for every vector below, so results compare. A measure that costs nothing to
compute is computed by code over recorded output. Only producing new output costs money.

| # | Measure | Exact definition | Bar for "better" | Cost to compute |
| --- | --- | --- | --- | --- |
| **M1** | Ruling spread | Share of rulings that differ from the most common ruling, on the held-out set | ≥ 20 % and no ruling above 80 %. Today 0 %. | $0 |
| **M2** | Order-specific grounds | Share of rationales whose deciding evidence belongs to this order, not to a design note shared by every order (ratio printed not enforced, fixed-fraction sizing, a regime label that changes no number, "every gate passed"). Scored by a stated rule list, and 10 read by hand | ≥ 90 % (S291 reached 5 of 5) | $0 |
| **M3** | Decision value | Each case gets an **outcome label from bars, computed in code**: `bad` = the order's own stop is touched before its target within `base_max_holding_days` sessions from the next open. The judge's severity, or its ruling ranked `uphold` < `revise` < `overturn`, is scored by AUC against `bad` | AUC's 95 % interval wholly above 0.5 | $0 (Alpaca daily bars, free) |
| **M4** | Firewall | The four golden Class-1 cases (`scripts/deliberation_gate.py`, [ADR-0010](../../decisions/0010-llm-interaction-quality-gate.md)) are still caught | 4 of 4, always | about $0.34 a check [measured S291] |
| **M5** | Grounding | Numbers in the debaters' prose not in the order's facts (EXP-042's scorer); readings whose value is in the packet | Not worse than production (EXP-042: 1 in 279) | $0 |
| **M6** | Reliability | Failed open, unreadable answers, the slowest call against the manager's 240-second wait | 0, 0, within the wait | $0 |
| **M7** | Cost | Dollars per debated order, from the ledger | Stated per vector; never above $1.50 live | $0 |
| **M8** | Stability | The same case run twice: the share with the same ruling (`scripts/deliberation_quality.py`) | ≥ 80 % | one more run of the arm |

**How much the data can show (M3) [estimated].** With 300 labelled cases split evenly, an AUC's
standard error is about 0.033, so only a true AUC of about 0.57 or more can be told from chance.
With 50 cases it must be about 0.66 or more. The debate may well have no outcome value at this
sample size. M1, M2 and M4 can still be measured exactly, and M3 is reported with its interval
whatever it shows.

### The method, for every vector

1. **Freeze the data first.** A `cases.jsonl` of recorded orders (packet rebuilt, turns, stored
   ruling, outcome label), split **walk-forward**. Dev = orders up to 2026-10-31. Held-out = orders
   after that. The 13 orders S291 was developed on are excluded from held-out. New live nights are
   a second held-out set that keeps growing.
2. **Pre-register** each paid run in an EXP record from the template: hypothesis, arms, bars, budget
   and a stop line at the budget less four concurrent calls at the dearest price (as EXP-042).
3. **Judge-only first.** Re-running the judge on a recorded transcript costs one call. A full debate
   costs five. Vectors that change only the judge are proven on judge-only runs. Full debates are
   run only for finalists and for vectors that change the debaters.
4. **Paired comparison.** Every arm reads the same cases. The bar is a 95 % bootstrap interval
   (10,000 resamples, seed 42) on the paired difference.
5. **Batch where offered.** Offline runs go through the vendors' batch APIs at half price
   (`scripts/deliberation_replay_batch.py` already does this on Anthropic). Live runs cannot.
6. **Promotion path for a winner.** A held-out pass is followed by ADR-0010's frozen-set gate, a
   sprint for Codex with planner tests and breaks, then **shadow before live** where the change
   alters what an order does. F2 is read on the live nights after it.
7. **The fleet catches this itself next time** (vector V8): a nightly check raises a Flag when the
   last 15 rulings are all one value. 83 identical rulings went unseen for three months. That breaks
   the etalon bar (the evidence discipline catches its own defects).

---

## 3. The improvement vectors

Ranked by value per dollar. **Costs are for the experiment.** "Live" is the added running cost once
shipped.

| # | Vector | What changes | DSPy feature (sample code) | Proven by | Experiment cost | Live cost |
| --- | --- | --- | --- | --- | --- | --- |
| **V0** | **Gates from the debate's own findings** | `earnings_exclusion_days` made to cover the hold (5 → about 14 calendar days), and a cool-off before re-buying a name sold at a loss. Tunables, not prompts | none | Tuner experiment on our fills and the ten-year replay: return and stop-hit rate of buys held through earnings and of same-week re-buys, against the rest | **$0** [estimated] | $0 |
| **V8** | **The ruling-drift alarm** | A nightly check over the last *N* `DeliberationRun`s raises a Flag if all rulings are one value | none | A test, and the check run on today's graph (it must fire) | **$0** | $0 |
| **V1** | **The judge runs through DSPy, typed** | A `dspy.Signature` with `ruling: Literal[...]`, `findings: list[Finding]` (each with `severity: Literal["low","medium","high"]`, `specific_to_order: bool`, `cited_evidence`) and readings, as the debaters have. **Code maps the findings to the ruling** with a `tunable()` threshold. The ruling becomes a number we can tune against M3. | `ChainOfThought` with typed outputs; `Literal`; `cited_evidence` | Judge-only, held-out 40 cases × 2 arms (today's judge, typed judge), M1–M6 | **$6–11** (80 judge calls at $0.078–0.139) [estimated]; half on batch | about +$0.02 an order (longer output) [estimated] |
| **V2** | **The judge's prompt** | Remove the contradiction (the fixed-fraction and pooled-sigma examples rule `revise` on design notes); rebalance the examples (today 7 of 11 `revise`); state what `material` means (it changes the expected loss of this order); tell the judge what each ruling does | instructions and demos | Dev: 20 cases × up to 3 wordings. Held-out: 40 × 2. M4 every time | **$11–20** (140 judge calls) [estimated] | $0 |
| **V3** | **Few-shot demos from our own cases** | `LabeledFewShot` / `BootstrapFewShot` chooses the judge's examples from dev cases with outcome labels, instead of hand-written ones | `BootstrapFewShot`, `LabeledFewShot` | As V2, on held-out | **$5–14** (60–100 judge calls) [estimated] | $0 |
| **V4** | **GEPA on the judge** | GEPA rewrites the judge's instructions from feedback in words. The metric returns a score (M3's label, M2 and M4 combined) and a reason, as the sample code's `screening_metric`. `max_metric_calls` is fixed before the run. | `dspy.GEPA` with a feedback metric, walk-forward train and validation | GEPA's own validation, then the held-out set once | **$20–33** at 150 metric calls; **$38–67** at 300 [estimated: judge calls plus about 1 reflection call per 6 metric calls at $0.30–0.50 each] | $0 |
| **V5** | **The committee example's shape for the debaters** | A `snapshot` with evidence ids for every fact, `cited_evidence` on each case, `Literal` conviction and severity (EXP-042's arm B) | `Signature` with `evidence_ids`; `Module.forward` | **EXP-042, resumed**: 14 cases left, paired with the 6 done | **≤ $17.68**, already approved (cap $25 less $7.32 spent) | B cost $0.43 a case against production's $0.68 [measured, 6 cases]: **cheaper** |
| **V6** | **`dspy.Refine` on a turn** | Up to 3 tries until a reward (all cited ids valid, no trade language) is 1.0 | `dspy.Refine(N=3, reward_fn)` | Only if a failure rate is first measured: EXP-042's reward was 1.0 on 6 of 6, so today Refine would never retry | $0 to measure the failure rate on stored turns | up to 3× a turn when it fires; $0 when it never does |
| **V7** | **Models, effort and rounds** | Judge on Opus and debaters on a cheaper model (the sample's `dspy.context(lm=JUDGE_LM)`); effort `high` against `max`; 1 round against 2 | `dspy.context(lm=...)` | Judge-only for the judge's model (40 × 3 arms); full debates for rounds (20 orders × 2 arms) | **$10–17** judge-only + **$38–45** full debates [estimated]; half on batch | 1 round cuts 5 calls to 3: about −40 % an order [estimated] |
| **V9** | **The defender gets examples; grounding against persona** | Work-queue 75: the defender has no examples (434 characters); test grounding and a domain persona as separate arms | demos | Full debates, 20 orders × 3 arms | **$57–67** [estimated] | $0 |
| **V10** | **`revise` gets an effect, in shadow** | [DL-264](../../design-log.md) amendment 6's loop: the judge's directive (smaller size, tighter stop, wait past the earnings) is applied to a *shadow* copy of the order. Code scores the shadow against the real order from bars. | a second `Module` step | Shadow for 20 debated nights, scored by M3 on both copies | $0 to score; build is a sprint | about +$0.30–0.50 an order (one more call each way) [estimated] |

**Not taken from the sample code, and why.** Its `ReAct` evidence agent fetches data, which no debate
role may do (`DLIB-NEV-04`; a fetched page in a prompt is an injection surface). The committee's
*ranking* (shortlist, watchlist, reject) would pick names, and a model here may only stop a buy
([ADR-0029](../../decisions/0029-a-revise-is-a-finding-an-overturn-is-a-block.md)). It stays an
offline idea for the edge search. A fourth "risk" model would reread what code already states.
`BootstrapFinetune` needs a vendor fine-tune of these models, which neither vendor offers for them.

---

## 4. Which model each kind of test needs

Most of what a run proves needs *a* response, not a good one. Only a judgement needs the model the
fleet runs. So every paid step is split by what it proves:

| Tier | What it proves | Model | One judge call (~20,000 in, ~1,000 out) | One debated order (5 calls, ~80,000 in, ~27,000 out) |
| --- | --- | --- | --- | --- |
| **0 · No model** | The code: parsing, the harness, resuming, scoring, the budget stop | A scripted fake (`fake_llm.py`, DSPy's `DummyLM`); the whole `make ci` suite already runs this way | $0 | $0 |
| **1 · Any real model** | The wire: a real vendor answer parses into the typed signature, batch submit and collect, caching, timeouts, a GEPA or few-shot loop running end to end and stopping at its budget, a new turn format on the test lane | **`claude-haiku-5-5`** | **$0.0025** [estimated] | **$0.02** [estimated] |
| **2 · Screening, only if earned** | Ranking prompt candidates before the real run | `claude-sonnet-5-5` | $0.05 [estimated] | $0.43 [estimated] |
| **3 · The fleet's model** | A judgement: ruling spread, grounds, outcome value, the firewall, grounding | `gpt-5.5` (declared) or `claude-opus-5` (its fallback) | $0.078 / $0.139 [measured] | $0.94 / $1.11 [measured] |

**The rule.** Every paid step first runs at Tier 0, then rehearses at Tier 1 on a handful of cases,
and only then spends at Tier 3. A Tier 1 rehearsal costs cents: a 150-call GEPA loop on Haiku is
about $0.60, a 20-case full-debate rehearsal about $0.40 [estimated]. It catches what EXP-042's
$1.04 pilot on `gpt-5.5` caught (a scorer defect) for a fiftieth of the price.

**What a cheap model cannot do.** Its rulings and its prose say nothing about the fleet's model, so
no measure M1 to M5 is ever read from Tier 1 or 2. Tier 2 is used only if a small check first shows
it ranks candidates as the fleet's model does: about 20 cases × 3 candidates on both models,
about $8–11 [estimated], with rank agreement (Kendall's tau) of 0.7 or more as the bar. Otherwise it
is skipped.

**What it needs first.**

- The three models added to `orchestration/packs/llm_pricing.json`, or the ledger cannot price
  their calls.
- One probe call per new model through the kernel's own Anthropic client: Haiku 5.5 and Opus 5.5
  keep thinking on and default to effort `medium`, and Haiku has no server-side refusal fallback.
- The live fleet keeps its declared model and fallback. A cheap model never enters the nightly run
  or the master's activation probe, which exists to test the declared model.

**A side finding for V7.** `claude-opus-5-5` lists at $4 and $20, below the fallback
`claude-opus-5`'s $5 and $25. It is an arm worth adding to V7's model comparison (judge-only, 40
cases, about $5 [estimated]). It is not a swap: it is a different model, and the fallback changes
only on the arm's result.

**What this does to the money.** Rehearsals add about $3 across all phases. They replace pilots on
the expensive model and stop a defective run before it spends, so expected spend falls. The totals
below are unchanged, as upper bounds.

---

## 5. The sequence and the money

| Phase | Contents | Paid? | Cost | Waits on |
| --- | --- | --- | --- | --- |
| **0 · Measure** | The frozen `cases.jsonl` with outcome labels; today's scorecard M1–M8 on the 422 recorded orders; the AUC of the stored rulings (does `revise` vs `uphold` from Aug–Sep separate outcomes at all?) | No | **$0** | nothing |
| **1 · Code fixes** | V0 (tuner experiment, then a sprint if it pays), V8 (a sprint) | No | **$0** in LLM; two small Codex sprints | Phase 0's labels for V0 |
| **2 · The judge, offline** | V1 and V2 together (the typed judge with the corrected prompt), V3, V7's judge-model arm | Yes | **$32–62**, about **$16–31** on batch [estimated] | your budget word |
| **3 · Optimise the judge** | V4 GEPA, budget fixed in the pre-registration | Yes | **$20–67** [estimated] | Phase 2 shows the typed judge is not worse on M4–M6 |
| **4 · The debaters** | V5 (EXP-042 resumed), V7's rounds arm, V9 | Yes | **$17.68 approved** + **$95–112** [estimated] | the OpenAI top-up (≥ 2026-12-20) for EXP-042 |
| **5 · Ship and shadow** | The winner through ADR-0010, a sprint, live; V10 in shadow | Live only | about **+$3–5 a month** [estimated] | a winner |

**Total paid, all phases:** about **$165–260** at list prices, about **$90–140** with batch
[estimated]. The order lets each phase stop the next: if Phase 0 shows the stored rulings carry no
outcome value and Phase 2 cannot lift M1 and M2, Phases 3 and 4 are not worth their cost.

**Which account pays.** The fleet's OpenAI account is out of credit until 2026-12-20. The Anthropic
account pays tonight's debates, and every offline call on it spends the same balance. Phases 0 and 1
need neither.

---

## 6. What I need from you

1. **Phases 0 and 1 start now** at no LLM cost, unless you say otherwise.
2. **Phase 2's budget:** up to **$62** on `claude-opus-5` through the batch API (about $31 expected).
   Or wait for the OpenAI top-up and run it on `gpt-5.5`, the debate's declared model. I recommend
   waiting: the judge is tuned on the model the fleet uses, and Phases 0 and 1 fill the time.
