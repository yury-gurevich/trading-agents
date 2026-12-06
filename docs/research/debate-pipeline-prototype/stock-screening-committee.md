# A stock-screening committee on DSPy 3 — the operator's example, as received

**Part of:** [R010](INDEX.md) · **Received:** 2026-12-06 from the operator, as
`stock_screening_committee.py` · **Status:** reference for work-queue 110's later steps and 97 (d);
nothing built from it.

> *"This is an example of deliberation code. This is for the time when we get on with DSPy
> tuning/adopting."* (operator, 2026-12-06)

The code below is as received: content unchanged, fenced so that no tool here reads it as a module.
It does not run as is: its data layer raises `NotImplementedError` by design, and it names models the
fleet does not use.

## Where each part belongs here

The planner's reading, 2026-12-06. Like R010's first prototype, it is a shape to adapt, not to copy
(operator, 2026-10-07).

| In the example | Where it belongs here | What adapting it means |
| --- | --- | --- |
| **"The LLM never computes numbers"**: deterministic Python builds the snapshot, the committee only argues over it | Already the rule here: every figure is computed in code, and a model's arithmetic is not a fact ([R010](INDEX.md)) | Nothing to adopt; it confirms the direction of work-queue 98 and 107 (facts and arithmetic in the packet) |
| **`evidence_ids` on every snapshot, `cited_evidence` on every case**, and a reward that fails a case citing an id not in the snapshot | Work-queue 97: the truth check, where every value a turn reads must equal the packet; S246 records each turn's readings (`DLIB-OUT-06`) | Our readings cite a metric name and value, not an id. An id per packet fact would make the check exact for facts that have no name, such as a headline or a gate line. Candidate for 97 (a)'s assessor and for the typed turn (DL-264 step 3) |
| **Typed outputs**: `conviction` and `severity` as `Literal["low", "medium", "high"]`, `ranking` as a `Literal` | DL-264 step 3 (the challenger's points carry a severity and a scope) and step 4 (the judge's typed ruling); work-queue 107 and 110 | The same mechanism. A `Literal` output renders as *"must exactly match one of"* (measured in DSPy 3.3.1, DL-250) |
| **`RiskReview`**: a fourth role reading liquidity, concentration, regime fit and data quality | DL-264 step 2: risk figures for the order and the book are computed in code and shown to all three roles | Not a fourth model. Concentration and data quality are already gates and packet lines; the book, the batch and the ticker's past fills join the packet under work-queue 98 (being specced as S303, 2026-12-06). A model reviewing risk would reread what code can state |
| **The judge on a stronger model** through `dspy.context(lm=...)` | Each role already runs on the model the master hands it, with fallbacks (`DLIB-DEP-05`, `DLIB-FAIL-05`) | Already possible through the pack; the choice of the judge's model is a cost decision |
| **One `dspy.Module` whose `forward()` runs the committee** | DL-264 step 7: one offline program composing the three predictors, for evaluation and GEPA (work-queue 97 d) | The same shape, offline only. In production each role runs in its own container, and the manager's loop is `forward()` |
| **`dspy.Refine` with a reward function**: up to three tries until the reward is 1.0 | Work-queue 110: DSPy runs the turn in the deliberator's process ([ADR-0032](../../decisions/0032-dspy-runs-the-llm-roles-at-run-time.md)) | A candidate for enforcing a turn's grounding at run time. Every retry is a paid call: N = 3 can triple a turn's cost, so it needs a budget stated first and a measured failure rate to justify it |
| **GEPA** with a metric that returns a score and feedback in words; train on past windows, validate on later ones | Work-queue 97 (d), and 75 (the judge's examples must include `uphold` and `overturn`) | The shape DL-250 proposed: feedback from the answer key in words. The gold here would be the order's realised outcome (DL-240's settled claims and fills), split walk-forward. A budget is stated before any run (S173 Part B stopped at $58.05 for one round) |
| **A ReAct evidence agent** with tools that fetch fundamentals, prices, graph context and news | Not taken as written | A debate role never fetches (`DLIB-NEV-04`), and no role gets outside access (DL-250 amendment 2): the replay corpus must replay, and fetched text in a prompt is an injection surface. If a packet is thin, the fix is in the packet's code |
| **A ranking**: shortlist, watchlist or reject, with no trading language | Not for the live debate | Here a model may stop a buy and nothing else ([ADR-0029](../../decisions/0029-a-revise-is-a-finding-an-overturn-is-a-block.md); `DLIB-NEV-01`). A committee that selects names would originate them. It could be an arm of the edge search, offline, never the live path |

## The code, as received

```python
"""
Stock-screening deliberation committee built on DSPy v3.

Pattern: deterministic Python produces candidate snapshots (factors, evidence),
then a DSPy committee (bull / bear / risk / judge) deliberates and ranks each
stock as shortlist / watchlist / reject. The LLM never computes numbers.

Research infrastructure only — not investment advice.

Requires: pip install dspy
"""

import contextlib
from typing import Literal

import dspy

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------

dspy.configure(lm=dspy.LM("openai/gpt-4o-mini", temperature=0.3))

JUDGE_LM = dspy.LM("openai/gpt-4o", temperature=0.2)  # strong model judges


# ---------------------------------------------------------------------------
# Deterministic data layer (replace bodies with your own data stack)
# ---------------------------------------------------------------------------

def screen_universe(mandate: str) -> list[dict]:
    """Deterministic factor screen (pandas / SQL / Neo4j). LLM never sees this logic.

    Each snapshot must carry:
      ticker, as_of_date, snapshot_id,
      factors: {mom_6m, vol_1y, max_dd_1y, fcf_yield, pe, rev_growth, ...},
      evidence_ids: list[str],        # ids backing every number in the snapshot
      data_quality_flags: list[str]   # e.g. ["stale_filings", "thin_volume"]
    """
    raise NotImplementedError("wire to your factor pipeline")


def get_fundamentals(ticker: str, as_of_date: str) -> dict:
    """Point-in-time fundamentals for one ticker."""
    raise NotImplementedError


def get_price_features(ticker: str, as_of_date: str) -> dict:
    """Momentum / volatility / drawdown, computed in Python."""
    raise NotImplementedError


def get_graph_context(ticker: str, as_of_date: str) -> str:
    """Neo4j context: sector, peers, supply-chain relationships."""
    raise NotImplementedError


def get_news_summary(ticker: str, as_of_date: str) -> str:
    """Recent news/events summary for one ticker."""
    raise NotImplementedError


# ---------------------------------------------------------------------------
# Signatures — as_of_date + evidence_ids ride along everywhere
# ---------------------------------------------------------------------------

class BullCase(dspy.Signature):
    """Argue the strongest evidence-based case for shortlisting this stock.
    Every claim must cite an evidence id from the snapshot."""

    ticker: str = dspy.InputField()
    as_of_date: str = dspy.InputField()
    snapshot: dict = dspy.InputField()
    evidence_ids: list[str] = dspy.InputField()

    thesis: str = dspy.OutputField()
    cited_evidence: list[str] = dspy.OutputField(desc="evidence ids backing each claim")
    conviction: Literal["low", "medium", "high"] = dspy.OutputField()


class BearCase(dspy.Signature):
    """Argue the strongest downside case: valuation, deterioration, crowding, catalysts."""

    ticker: str = dspy.InputField()
    as_of_date: str = dspy.InputField()
    snapshot: dict = dspy.InputField()
    evidence_ids: list[str] = dspy.InputField()

    counter_thesis: str = dspy.OutputField()
    cited_evidence: list[str] = dspy.OutputField()
    severity: Literal["low", "medium", "high"] = dspy.OutputField()


class RiskReview(dspy.Signature):
    """Assess portfolio risks: liquidity, concentration, regime fit, data quality."""

    ticker: str = dspy.InputField()
    as_of_date: str = dspy.InputField()
    snapshot: dict = dspy.InputField()
    data_quality_flags: list[str] = dspy.InputField()

    risks: list[str] = dspy.OutputField()
    data_adequate: bool = dspy.OutputField()


class CommitteeVerdict(dspy.Signature):
    """Weigh the bull, bear, and risk cases and rank this stock.
    Do not recommend buying or selling — rank only."""

    ticker: str = dspy.InputField()
    bull_thesis: str = dspy.InputField()
    bear_thesis: str = dspy.InputField()
    risks: list[str] = dspy.InputField()
    data_adequate: bool = dspy.InputField()

    ranking: Literal["shortlist", "watchlist", "reject"] = dspy.OutputField()
    rationale: str = dspy.OutputField()


# ---------------------------------------------------------------------------
# Committee module
# ---------------------------------------------------------------------------

class StockScreeningCommittee(dspy.Module):
    def __init__(self, judge_lm: dspy.LM | None = None):
        self.bull = dspy.ChainOfThought(BullCase)
        self.bear = dspy.ChainOfThought(BearCase)
        self.risk = dspy.ChainOfThought(RiskReview)
        self.judge = dspy.ChainOfThought(CommitteeVerdict)
        self.judge_lm = judge_lm

    def forward(self, snapshot: dict) -> dspy.Prediction:
        common = dict(
            ticker=snapshot["ticker"],
            as_of_date=snapshot["as_of_date"],
            snapshot=snapshot,
            evidence_ids=snapshot["evidence_ids"],
        )

        bull = self.bull(**common)
        bear = self.bear(**common)
        risk = self.risk(
            ticker=snapshot["ticker"],
            as_of_date=snapshot["as_of_date"],
            snapshot=snapshot,
            data_quality_flags=snapshot["data_quality_flags"],
        )

        ctx = dspy.context(lm=self.judge_lm) if self.judge_lm else contextlib.nullcontext()
        with ctx:
            verdict = self.judge(
                ticker=snapshot["ticker"],
                bull_thesis=bull.thesis,
                bear_thesis=bear.counter_thesis,
                risks=risk.risks,
                data_adequate=risk.data_adequate,
            )

        return dspy.Prediction(bull=bull, bear=bear, risk=risk, verdict=verdict)


# ---------------------------------------------------------------------------
# Refine guard on the committee (reward enforces evidence + no trade language)
# ---------------------------------------------------------------------------

def verdict_reward(args, pred) -> float:
    snap = args["snapshot"]
    ok_ids = set(snap["evidence_ids"])

    cited = getattr(pred.bull, "cited_evidence", []) + getattr(pred.bear, "cited_evidence", [])
    claims_cited = all(c in ok_ids for c in cited)

    no_trade_language = not {"buy", "sell"} & set(pred.verdict.rationale.lower().split())

    flags_data = (not snap["data_quality_flags"]) or pred.verdict.ranking == "reject"

    return 1.0 if (claims_cited and no_trade_language and flags_data) else 0.0


def guarded_committee(judge_lm: dspy.LM | None = None) -> dspy.Refine:
    return dspy.Refine(
        module=StockScreeningCommittee(judge_lm=judge_lm),
        N=3,
        reward_fn=verdict_reward,
        threshold=1.0,
    )


# ---------------------------------------------------------------------------
# Optional ReAct evidence agent for thin snapshots
# ---------------------------------------------------------------------------

def evidence_agent() -> dspy.ReAct:
    return dspy.ReAct(
        "ticker, as_of_date, question -> evidence_summary",
        tools=[get_fundamentals, get_price_features, get_graph_context, get_news_summary],
        max_iters=6,
    )


# ---------------------------------------------------------------------------
# Offline GEPA optimization (walk-forward discipline)
# ---------------------------------------------------------------------------

def screening_metric(gold, pred, trace=None):
    """gold carries realized forward outcomes from the SAME historical window only.
    Forward returns appear in training examples, never at inference."""
    score = 0.6 * gold.excess_ret_3m + 0.4 * gold.vol_adj_ret - gold.max_dd_penalty

    feedback = []
    if gold.ranking == "shortlist" and gold.excess_ret_3m < 0:
        feedback.append("Shortlisted a stock that underperformed — tighten valuation checks.")
    if gold.ranking == "reject" and gold.excess_ret_3m > 0.05:
        feedback.append("Rejected a strong performer — bear case may be overweighted.")

    return {
        "score": score,
        "feedback": "; ".join(feedback) or "calibrated decision",
    }


def optimize(trainset, valset) -> dspy.Module:
    """Compile on past windows, validate on later ones."""
    gepa = dspy.GEPA(
        metric=screening_metric,
        auto="light",
        reflection_lm=dspy.LM("openai/gpt-4o", temperature=1.0),
    )
    return gepa.compile(program=StockScreeningCommittee(), trainset=trainset, valset=valset)


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    snapshots = screen_universe("quality momentum, mid-cap")
    committee = guarded_committee(judge_lm=JUDGE_LM)

    for snap in snapshots:
        result = committee(snapshot=snap)
        print(
            f"{snap['ticker']:6s} {result.verdict.ranking:10s} "
            f"conviction={result.bull.conviction:6s} | {result.verdict.rationale[:100]}"
        )
```
