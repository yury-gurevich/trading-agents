# `Portfolio Manager` — Laws

**Prefix:** `PM` · **status:** LOCKED v1.13 · **Owner:** Yury Gurevich

> Size and risk-check analyst recommendations into concrete order intents — or reject them
> with a documented reason. Never touch the broker.

Each clause has a stable ID (`PM-CAT-NN`). IDs are append-only (conventions §2). A clause is
green only when a functional test cites its ID (conventions §3). Tests + status live in
`test-plan.md`.

---

## Identity & purpose (`IDN`)

- **PM-IDN-01** — The portfolio manager's sole job is recommendation → sized order intent.
  It checks each recommendation against the current portfolio state (cash, open positions,
  sector exposure) and the regime's risk envelope (sector cap, reward/risk floor), then sizes
  each approved recommendation to whole shares using the estimated entry price. It never
  submits orders to the broker, never calls a market-data API directly, and never promotes
  the execution stage.
- **PM-IDN-02** — The portfolio manager exclusively owns the `PMRun`, `OrderIntent`,
  `Rejection`, and `OrderIntentResult` graph labels. No other agent writes to these labels.

---

## Inputs (`IN`)

- **PM-IN-01** — `evaluate_orders` accepts a `RecommendationSet` (from `contracts/analyst.py`):
  `run_id`, `recommendations`, `rejections`, `explanation`, `provenance`. All fields must pass
  Pydantic validation before any sizing begins.
- **PM-IN-02** — In pub/sub mode the PM subscribes to `analysis.recommendations.ready`; it
  resolves the claim-check reference to a `RecommendationSet` before calling `evaluate_orders`.
  The event is authoritative; unknown extra fields are ignored.
- **PM-IN-03** — An empty `RecommendationSet` (zero recommendations) → empty `OrderIntentSet`
  with reason `"no_recommendations"`. No provider calls are made; no graph nodes are written.
- **PM-IN-04** — `explain_decision` accepts a `RecommendationSet`; returns an `Explanation`
  of the sizing and risk logic. No provider call, no graph write.
- **PM-IN-05** — A run weighs its held book at the marks of its own `BrokerPositionSnapshot` (the
  latest one carrying the run's id): each held ticker has **one** value, the snapshot's
  `market_value_cents` when the snapshot lists it, however many active `Position` nodes hold that
  ticker. A held ticker the snapshot does not list is valued at its nodes' adoption marks
  (`broker_market_value_cents`), and a node without one at quantity × `opened_price_cents`. A run with
  no snapshot of its own reads the snapshot of the run it resumes, following
  `RunRequest.source_run_id` (a resume of a resume chains) for a bounded number of hops; only when no
  run in that lineage has a snapshot does the PM seed from `starting_cash`, and a lineage that loops
  ends at the bound, seeded, never raising. A run never reads another lineage's snapshot. An
  evaluation with no run id weighs at the latest snapshot's marks by the same per-ticker rule. These
  held values feed buy headroom and both deployed-capital concentration caps (`PM-NEV-06`,
  `PM-NEV-08`); money is exact, `Decimal` from integer cents.

---

## Triggers (`TRG`)

- **PM-TRG-01** — RPC capability `evaluate_orders`: invoked on demand by any caller in
  `allowed_callers`. Pull mode; returns an `OrderIntentSet` synchronously.
- **PM-TRG-02** — Two event-driven paths, neither one a timer. **Pub/sub:** an
  `analysis.recommendations.ready` event auto-invokes `evaluate_orders`; the result is written via
  claim-check and `portfolio.orders.ready` is published. **Graph-pull** (DL-08/08b, the path the
  fleet runs): an `AnalystRun` with no `EVALUATED_BY` edge is a request. The poll evaluates it from
  the graph alone, with no bus call, reading its `RecommendationSet` and the `MarketData` and
  `RegimeContext` of its lineage. It writes the `PMRun` and links
  `AnalystRun -EVALUATED_BY-> PMRun`, so each `AnalystRun` is evaluated once. The poll finds its
  pending work **by key and edge alone** and **fetches props only for `AnalystRun`s without that
  edge** (DL-246). *(DRIFT-086; was: pub/sub only, called "the primary production trigger path".)*
- **PM-TRG-03** — The PM never self-triggers. Idle (no inbound request or event) → zero
  provider calls, zero graph writes.

---

## Outputs (`OUT`)

- **PM-OUT-01** — `evaluate_orders` always returns an `OrderIntentSet`: `run_id`, `approved`
  (tuple of `OrderIntent`), `rejected` (tuple of `RejectedOrder`), `explanation`, `provenance`. Every recommendation is accounted for in one of the two tuples
  (or in the empty-result path).
- **PM-OUT-02** — Each approved `OrderIntent` carries: `ticker`, `action`, `quantity ≥ 1`
  (whole shares), `est_price` (Decimal — exact money type), `stop_pct`, `target_pct`,
  `pm_run_id`, and `provenance`.
- **PM-OUT-03** — Each `RejectedOrder` carries the original recommendation plus a `reason`
  string that names the gate that blocked it (`"max_positions"`, `"sector_concentration"`,
  `"sector_name_count"`, `"reward_risk_below_min"`, `"provider_degraded"`, etc.). The list is
  illustrative; these are the strings the PM emits. Silence is always attributed. *(DRIFT-037.)*
- **PM-OUT-04** — If the provider is unavailable, all recommendations are rejected with reason
  `"provider_unavailable"` and a fault is recorded. An empty `OrderIntentSet` is returned.
- **PM-OUT-05** — In pub/sub mode the outbound `portfolio.orders.ready` event carries only a
  claim-check reference; the `OrderIntentSet` payload lives in the graph.
- **PM-OUT-06** — The PM records **no portfolio-state snapshot** of its own. A run's output is its
  `OrderIntentSet`. The cash and positions it was checked against are read from the run's
  `BrokerPositionSnapshot` (`PM-IN-05`), never from a live broker query. *(DRIFT-039; was: a
  `portfolio_state_snapshot` of post-evaluation cash, positions and sector weights, which was never
  built.)*

---

## Prohibitions (`NEV`)

- **PM-NEV-01** — Never sends orders to the broker directly. The PM's output is an
  `OrderIntentSet` — a plan, not an execution. Only the execution agent bridges to the broker.
- **PM-NEV-02** — Never calls a market-data API directly. Estimated entry prices are obtained
  from the provider's `get_market_data` capability via the bus.
- **PM-NEV-03** — Never promotes the execution stage (`promote_stage` is the execution
  agent's gated capability, not the PM's).
- **PM-NEV-04** — Never approves a recommendation that has not passed every configured risk
  gate. Partial gate bypasses are not possible — all gates are applied before approval.
- **PM-NEV-05** — Never outputs fractional shares. `quantity` is always a whole-number
  integer ≥ `min_order_quantity` (default 1). Fractional math is truncated, not rounded.
- **PM-NEV-06** — Never opens more than `max_names_per_sector` distinct **issuers** in any one
  sector label, independent of the dollar cap. The label is whatever classification the sector
  source supplies; it is **not** guaranteed to be GICS level 1, and the cap must be set for the
  granularity actually received — finer labels scatter one bet across more buckets and make a fixed
  count cap weaker, not stronger. This is a **label-bucket cap, not the correlation penalty**:
  correlation is measured, not labelled, and is enforced by `PM-NEV-08`. `0` disables the gate;
  already-held issuers in the label count toward the limit. The paired sector dollar cap
  (`max_sector_pct`) measures held-plus-in-run sector exposure against **deployed capital**, not
  total equity; per-position sizing remains equity-denominated.
- **PM-NEV-07** — Never counts two share classes of one issuer as two names or two exposures.
  Every concentration gate — position count, sector-label count, sector weight, correlated-cluster
  weight — aggregates by issuer key before it counts or weighs. The issuer key comes from the
  trading pack's issuer map; a ticker absent from the map is its own issuer, which is the correct
  default for a single-class name and is **not** a not-evaluated outcome. The map's completeness is
  a pack-data concern, not an agent one.
- **PM-NEV-08** — Never approves an order that would push the weight of one **correlated cluster**
  above `max_correlated_cluster_pct`. A cluster is the candidate issuer plus every examined held
  issuer weighted by its pairwise return correlation over `correlation_lookback_days`: contribution
  is zero at or below `correlation_threshold` (the ramp floor), one at or above
  `correlation_ceiling`, and linear between. A ceiling at or below the floor degrades to a disclosed
  binary test at the floor rather than failing or silently assigning full value. Correlation is
  computed from bars the run already carries; the PM never fetches market data to obtain it
  (`PM-NEV-02`). This clause is the correlation penalty; the label-bucket count of `PM-NEV-06` is
  not. The cluster weight is measured against **deployed capital**, not total equity.
- **PM-NEV-09** — Never records a concentration gate it could not evaluate as passed. When the
  sector label is missing, fewer than `min_correlation_bars` overlapping bars exist for every
  usable correlation pair, or deployment is below the derived floor needed for a deployed-book
  ratio, the gate emits an explicit **not-evaluated** outcome naming the input or floor condition.
  A deployment-floor outcome names the actual deployment and derived floor; it is not a passing
  concentration verdict, but ADR-0026 permits a small book to continue under sizing and name-count
  controls rather than deadlocking at zero deployment. An absent outcome and a passing outcome are
  never the same value. Every not-evaluated outcome appears in `gate_report` (`PM-OBS-01`) so a
  reader can tell a gate that passed from a gate that never ran.

---

## State & effects (`STA`)

- **PM-STA-01** — `PortfolioState` is maintained in-process (cash, positions dict, sector
  weights). It is not persisted between process restarts; it is reconstructed from the graph
  on startup.
- **PM-STA-02** — Every `evaluate_orders` call writes a `PMRun` node, one `OrderIntent` node
  per approved order, and one `Rejection` node per rejected recommendation. All writes are
  append-only; no prior record is modified.
- **PM-STA-03** — The in-process `PortfolioState` is mutated during a run to reflect
  tentatively approved intents (so position cap and sector cap are enforced across candidates
  within the same run). The mutation is not visible to concurrent requests; the PM is
  single-tenant within a container.
- **PM-STA-04** — A run's final record is its `OrderIntentSet`. The pub/sub path writes it on an
  `OrderIntentResult` node (`orders`), and the graph-pull path writes it on its `PMRun`
  (`order_intent_set`). Neither records a portfolio-state snapshot. *(DRIFT-039; was: the
  `OrderIntentResult` captures the final `portfolio_state_snapshot`.)*

---

## Determinism & idempotency (`IDM`)

- **PM-IDM-01** — Given identical `RecommendationSet`, `MarketData`, and starting
  `PortfolioState`, the sizing and gate logic is fully deterministic: same input → same
  `OrderIntentSet`.
- **PM-IDM-02** — `run_id` is taken from the input `RecommendationSet` and threaded through.
  Re-running appends a new `PMRun` record (append-only); the caller is responsible for not
  duplicating triggers.

---

## Ordering & concurrency (`ORD`)

- **PM-ORD-01** — Recommendations are evaluated in iteration order; the position cap and
  sector cap enforce ordering effects (first-approved takes priority). The same
  `RecommendationSet` with the same ordering always produces the same `OrderIntentSet`.
- **PM-ORD-02** — Concurrent `evaluate_orders` requests would share the in-process
  `PortfolioState` and are **not safe** under true parallelism. The PM is designed for
  single-threaded, single-container operation.

---

## Failure, recovery & rollback (`FAIL`)

- **PM-FAIL-01** — Provider unavailable (no price data or regime) → all recommendations
  rejected with `"provider_unavailable"`; fault recorded; no exception propagates to caller.
- **PM-FAIL-02** — Per-recommendation evaluation exception → that recommendation is rejected
  with `"evaluation_error"`; remaining recommendations proceed normally.
- **PM-FAIL-03** — Graph write failure → fault recorded; the `OrderIntentSet` computed in
  memory is still returned to the caller. Safe to retry: a repeated write appends a second
  `PMRun` record (append-only).

---

## Type alignment (`TYP`)

- **PM-TYP-01** — `OrderIntent.est_price` is a `Decimal` (exact money type, 8 decimal places
  max). Never a `float`. This prevents rounding errors in downstream sizing math.
- **PM-TYP-02** — `OrderIntent.quantity` is a positive `int ≥ 1`; `stop_pct` and `target_pct`
  are `float ∈ [0.0, 1.0]`; stop is always strictly less than target.
- **PM-TYP-03** — The PM's payload types carry, at minimum, the fields its own clauses require.
  They are *defined* in `contracts/portfolio_manager.py`, but **the clause, not the file, is the
  authority on what must be present** — "matches the file" is unfalsifiable, because the file would
  then be both the claim and the oracle. `OrderIntentSet` carries `run_id`, `approved`, `rejected`,
  `explanation`, `provenance` (`PM-OUT-01`). `OrderIntent` carries
  `ticker`, `action`, `quantity`, `est_price`, `stop_pct`, `target_pct`, `pm_run_id`, `provenance`,
  and `gate_report` (`PM-OUT-02`). `RejectedOrder` carries the originating recommendation, a
  `reason`, and `gate_report` (`PM-OUT-03`). `GateOutcome` carries the gate name, the value, the
  threshold, the detail, and an outcome that can express **passed, failed, and not-evaluated as
  three distinct values** (`PM-NEV-09`) — a two-state boolean cannot satisfy this clause.
  `CONTRACT.version` names the current schema. No clause promises that it moves when a payload
  field is added, removed or renamed (DRIFT-060). `gate_report` is additive and defaults to empty
  for older payloads.

---

## Security & privilege (`SEC`)

- **PM-SEC-01** — The PM holds no credentials and makes no external API calls. Its blast
  radius if compromised is mis-sized or policy-violating order intents flowing to execution —
  it cannot submit broker orders directly.
- **PM-SEC-02** — Only callers in the declared `allowed_callers` list (analyst, dispatcher,
  operator, supervisor) may invoke `evaluate_orders`. The bus enforces `caller_authorized`
  at receipt.
- **PM-SEC-03** — The PM is quarantinable: removing its `analysis.recommendations.ready`
  subscription stalls the pipeline at the sizing gate without corrupting persisted state.

---

## Dependencies (`DEP`)

- **PM-DEP-01** — `DEP-BUS`: requires request/reply (provider calls) and subscribe/publish
  (`analysis.recommendations.ready` / `portfolio.orders.ready`).
- **PM-DEP-02** — `DEP-POSTGRES`: requires graph append-write access for `PMRun`, `OrderIntent`,
  `Rejection`, `OrderIntentResult`; claim-check read for `analysis.recommendations.ready`.
- **PM-DEP-03** — `DEP-FEED` (via provider): the provider's `get_market_data` and
  `get_regime` capabilities must be reachable for price estimates and the sector/RR gate.
  Provider degradation causes a full rejection pass, not a crash.

---

## Observability & audit (`OBS`)

- **PM-OBS-01** — Every graph-pull `PMRun` is reconstructable from the graph. It carries the run's
  whole `OrderIntentSet` as `order_intent_set`: each approved intent with its estimated price and
  `gate_report` outcomes (gate name, value, threshold, pass/fail, detail), each rejected order with
  its originating recommendation, `reason` and `gate_report`, and the explanation and provenance.
  Beside it are `approved_count`, `rejected_count`, `source_analyst_run_id`, `created_at` and, when
  its `MarketData` is linked, `request_run_id`: the id of the run it serves, the `RunRequest`'s, where
  its own key is the PM's. Each rejected recommendation is also a `Rejection` node with its
  `gate_report`. The PM writes **no**
  pre- or post-run portfolio snapshot: the book a run was weighed against is the run's
  `BrokerPositionSnapshot` (`PM-IN-05`). *(DRIFT-039.)*
- **PM-OBS-02** — Faults (provider degradation, per-evaluation errors) are routed to the
  central fault channel. Every rejection has an attributed reason; no silence, no mystery.
- **PM-OBS-03** — A concentration gate that *did* evaluate reports the size of the comparison
  behind its verdict. The correlated-cluster outcome names how many held issuers were examined, the
  ramp floor and ceiling, each issuer with a positive contribution with both measured correlation
  and applied rounded weight, the total applied weight, the strongest zero-weight comparisons, and
  the smallest pairwise overlap any of those comparisons used. `PM-NEV-09` separates *not
  evaluated* from *passed*; this clause separates *evaluated and found nothing* from *evaluated
  nothing*, which is the pair a cluster of one collapses without it. The census is evidence, not a
  summary: it is rendered into the same `detail` that reaches the deliberator.
- **PM-OBS-04** — Every evaluated PM gate that renders a `PASSED` or `FAILED` verdict discloses,
  **for the candidate it evaluated**, whether the opposite verdict was reachable from the evidence
  that candidate's gate had. The disclosure is per candidate: the clause does not claim that a gate
  can render the opposite verdict for some candidate in its population (DRIFT-065). A gate whose verdict is
  structurally fixed by the input stop/target policy percentages says so in `detail`, names the
  base percentages and applied mode, and remains a tripwire if those inputs change. A data-varying
  gate must not be labelled structurally fixed; it keeps its measured value, threshold, and
  comparison detail as the evidence a reader can use to see what would have changed the verdict.
  `NOT_EVALUATED` remains the only honest state when no usable evidence exists (`PM-NEV-09`).
- **PM-OBS-05** — The reward-risk gate compares measured target evidence against measured stop
  risk when analyst stop/target evidence is present. Its detail discloses the target basis,
  favourable-excursion percent, horizon, sample count, measured value, threshold, and whether the
  comparison was informative or disclosure-only. Different measured upside profiles can produce
  different `reward_risk` values. The default is disclosure-only: the gate rejects measured upside
  below the configured fraction of stop risk only when a positive floor is configured. Legacy
  payloads without measured target evidence may still disclose a structurally fixed stop/target
  policy comparison under `PM-OBS-04`; measured target evidence must not be labelled structurally
  fixed.

---

## Performance envelope (`PERF`)

- **PM-PERF-01** — The PM's latency budget is dominated by one provider round-trip (price
  - regime). The risk-gate math and sizing computation are pure in-process Python and add
  negligible latency for typical candidate sets (≤ 5 items from the analyst).

---

## Capability declaration (`CAP`)

```json
{
  "messaging": {
    "operations": ["request_reply", "subscribe", "publish", "claim_check_read"],
    "topics": {
      "subscribe": ["analysis.recommendations.ready"],
      "publish": ["portfolio.orders.ready"]
    },
    "delivery": "at_least_once",
    "schema_version": "1.0"
  },
  "graph": {
    "operations": ["append_write", "claim_check_read"],
    "labels": ["PMRun", "OrderIntent", "Rejection", "OrderIntentResult"],
    "access": "write_own_labels_only"
  }
}
```

**Allowed callers for `evaluate_orders`:** `analyst`, `dispatcher`, `supervisor`, `operator`
**Allowed callers for `explain_decision`:** `dispatcher`, `supervisor`, `operator`, `researcher`

---

## Parameters (`PARAM`)

| Name | Value | Type | Tunable | Rationale |
| --- | --- | --- | --- | --- |
| `starting_cash` | `100000.00` | `Decimal ≥ 0, ≤ 1,000,000,000` (USD) | YES | Paper account size; all position limits are derived as fractions of this |
| `max_position_pct` | `0.10` | `float ≥ 0.0, ≤ 1.0` | YES | Single-name cap at 10 % of portfolio; caps concentration risk |
| `max_positions` | `10` | `int ≥ 1, ≤ 500` | YES | Maximum concurrent open positions; caps correlation exposure |
| `cash_buffer_pct` | `0.05` | `float ≥ 0.0, ≤ 0.95` | YES | Reserve fraction of cash never deployed; covers fees and slippage |
| `min_order_quantity` | `1` | `int ≥ 1, ≤ 1,000,000` (shares) | YES | Minimum order size; prevents sub-1-share intents |
| `price_lookback_days` | `7` | `int ≥ 0, ≤ 14` (days) | YES | How far back to look for a valid close price from the provider |
| `min_reward_risk_ratio` | `0` | `float ≥ 0.0, ≤ 10.0` | YES | Disclosure-only default; records measured target/stop ratio in every gate report and rejects only when a positive floor is configured (ADR-0027 Correction 2 / EXP-011) |
| `max_sector_pct` | `0.30` | `float ≥ 0.0, ≤ 1.0` | YES | Maximum deployed-book weight in any single sector label, counted over held **and** in-run issuers |
| `max_names_per_sector` | `3` | `int ≥ 0, ≤ 500` | YES | Max distinct issuers per sector label; a label-bucket cap, **not** the correlation penalty (`PM-NEV-08`); set it for the granularity the sector source actually returns; 0 disables |
| `correlation_lookback_days` | `120` | `int ≥ 20, ≤ 250` (days) | YES | Bars used for the pairwise return correlation — long enough to be stable, short enough to track the current regime; runs already carry ~200 bars, so this costs no fetch |
| `correlation_threshold` | `0.50` | `float ≥ 0.0, ≤ 1.0` | YES | Correlation-ramp floor: a held issuer at or below it contributes nothing to the cluster |
| `correlation_ceiling` | `0.90` | `float ≥ 0.0, ≤ 1.0` | YES | Correlation-ramp ceiling: a held issuer at or above it contributes its full value to the cluster |
| `max_correlated_cluster_pct` | `0.25` | `float ≥ 0.0, ≤ 1.0` | YES | Max deployed-book weight in one correlated cluster; tighter than `max_sector_pct` because a measured cluster is a truer bet boundary than a label |
| `min_correlation_bars` | `60` | `int ≥ 20, ≤ 250` (bars) | YES | Minimum overlapping bars for a usable estimate; below it the pair is **not evaluated** (`PM-NEV-09`), never silently passed |

*`issuer_map` (ticker → issuer key) is **pack data, not a setting**: owned by the trading pack
(ADR-0012) and loaded outside the settings model, so it has no row above. It collapses share
classes of one issuer to one key; absence means single-class, which is the common case.*

---

## Divergence register

| ID | Law says | PRD / code says | Decision needed |
| --- | --- | --- | --- |
| D-PM-1 | `PM-NEV-06` counts distinct **issuers**; `PM-NEV-07` aggregates share classes. | No issuer mapping exists anywhere in the repo; GOOG and GOOGL consume two of three slots as if they were two independent bets. | **DECIDED (ADR-0023)** — issuer map ships as trading-pack data. Central: DRIFT-042. |
| D-PM-2 | `PM-NEV-08` enforces a measured correlation cap against the held book. | The PM receives tickers, quantities, sector labels, cash and portfolio value — and nothing else. `beta` is computed by the scanner and never forwarded. There is no correlation input of any kind. | **DECIDED (ADR-0023)** — computed from the ~200 bars each run already carries; no new feed. Central: DRIFT-043. |
| D-PM-3 | `PM-NEV-09` forbids recording an unevaluable gate as passed. | `concentration.py:55-57` returns an empty outcome tuple when a ticker has no sector label, and an empty tuple is indistinguishable from a passed gate. | **DECIDED (ADR-0023)** — explicit not-evaluated outcome. Central: DRIFT-044. |
| D-PM-4 | `max_sector_pct` caps portfolio weight in a sector label. | `SectorBook.__init__` seeds `_names` from held positions but never `_deployed`, so the dollar cap sees only the current batch. Masked today because the name count binds first. | **DECIDED (ADR-0023)** — must land with the name-count fix or the dollar cap silently becomes the weak gate. Central: DRIFT-045. |
| D-PM-5 | `PM-TYP-03` requires `GateOutcome` to express passed, failed and not-evaluated as three distinct values. | `contracts/portfolio_manager.py` declares `passed: bool` — two states. The clause is unexpressible in the contract that carries its evidence, and no test fails. | **DECIDED (DL-121)** — contract gains a third state in the same sprint as `PM-NEV-09`. Central: DRIFT-046. |

---

## Changelog

- v1 — drafted (ideal-design) and **LOCKED (S70)**. (The earlier "v0 — not yet locked" footer was
  stale; reconciled in the DL-19 cage audit — see drift-register DRIFT-010.)
- v1.1 — amendment: added PM-NEV-06 (per-sector name-count cap, `max_names_per_sector`) — the
  name-correlation penalty the dollar cap missed; closes the gap the deliberation firewall
  surfaced (EXP-004..006) and the live book exposed (4 correlated semis). Cited test:
  `test_sector_name_count.py`.
- v1.2 — amendment: added additive `OrderIntent.gate_report` with explicit PM risk-gate
  outcomes for deliberation evidence completeness (DL-41 / S114). Cited tests:
  `test_portfolio_manager_audit.py::test_order_intent_emits_pm_gate_report` and
  `tests/test_veto_context.py::test_context_completeness_renders_every_enforced_gate_with_outcome`.
- v1.3 — amendment (ADR-0023 / DL-121, 2026-08-20). **Two claims in `PM-NEV-06` were measured
  false and are withdrawn**: the labels are not GICS level 1 (the source returns 30
  industry-granularity labels, and 11 was assumed), and the count cap is **not** the
  name-correlation penalty (the mega-cap cluster scatters across five labels, so the cap admits
  3 × 5 = 15 correlated names before firing once). The duty those claims asserted does not
  disappear — it moves to new clauses that start ⬜ unproven, so the amendment adds asserted truth
  rather than removing it. Added `PM-NEV-07` (aggregate by issuer before counting), `PM-NEV-08`
  (measured correlated-cluster cap — this is the correlation penalty), `PM-NEV-09` (a gate that
  could not evaluate says so, never a silent pass). **`PM-TYP-03` rewritten** from *"matches
  `contracts/portfolio_manager.py` exactly"* — unfalsifiable, since the file was both claim and
  oracle — to an enumeration of the fields each payload must carry, including a `GateOutcome`
  able to express **not-evaluated** as a third value. New PARAM rows:
  `correlation_lookback_days`, `correlation_threshold`, `max_correlated_cluster_pct`,
  `min_correlation_bars`, `issuer_map` (NO — pack data). All new clauses are ⬜ until a functional
  test cites them; no green was moved by this amendment.

- v1.4 — amendment (DL-155 / S197, 2026-09-05). Added `PM-OBS-03` (an evaluated gate reports its
  census). The clause exists because the deliberator vetoed two orders on the reading that the
  correlation gate had not run — `cluster_issuers=AVGO` and `cluster_issuers=BAC,USB` say what the
  cluster *is* and nothing about what was compared to build it, so *examined 8, none above 0.70*
  and *examined nothing* rendered identically. The judge read the evidence correctly; the evidence
  was incomplete. No existing clause was weakened: `PM-NEV-09` already forbade recording an
  unevaluable gate as passed, and this adds the census an evaluable one owes. Cited tests:
  `test_correlation_census.py::test_census_names_the_issuers_it_examined_and_the_ones_it_ruled_out`
  and `::test_a_census_of_nothing_says_so_rather_than_rendering_as_a_clean_pass`.
- v1.5 — amendment (DL-169 / S208, 2026-09-15). Added `PM-OBS-04`: evaluated gate verdicts disclose
  whether the opposite answer was reachable. The reward-risk gate keeps its verdict and threshold
  but marks structurally determined stop/target policy comparisons in `detail`, and the
  correlated-cluster gate skips only unusable pairs while preserving a whole-gate `NOT_EVALUATED`
  outcome when no usable pair remains. Cited tests:
  `test_reward_risk.py::test_a_structurally_fixed_gate_discloses_that_it_could_not_differ`,
  `test_correlation_concentration.py::test_one_unusable_pair_does_not_disable_the_whole_gate`,
  `::test_every_pair_unusable_still_reports_not_evaluated`,
  `test_gate_reachability.py::test_a_gate_whose_value_varies_is_not_marked_structurally_fixed`,
  and `test_correlation_census.py::test_skipped_pair_names_the_issuer_and_its_overlap`.
- v1.6 — amendment (DL-171 / S210, 2026-09-16). Stated the deployed-capital denominator for
  sector-dollar and correlated-cluster concentration ratios, while preserving equity-denominated
  sizing. Added the deployment-below-derived-floor `NOT_EVALUATED` trigger to `PM-NEV-09`; the
  floor is derived from live caps and name/position limits, is disclosed in `detail`, and does not
  become a new tunable. Cited tests:
  `test_concentration_deployed_sector.py::test_sector_gate_uses_deployed_book_denominator`,
  `::test_below_derived_sector_floor_is_not_evaluated`,
  `::test_sizing_still_uses_equity_denominator`,
  `::test_floor_is_derived_from_live_tunables`,
  `::test_zero_denominator_helper_does_not_emit_failed_zero_value`,
  `test_concentration_deployed_correlation.py::test_cluster_gate_uses_deployed_book_denominator`,
  `::test_current_book_is_above_the_derived_floors`, and
  `test_concentration_no_shock.py`.
- v1.7 — amendment (DL-172 / S211, 2026-09-17). Added `PM-OBS-05` and lowered
  `min_reward_risk_ratio` from 1.5 to 0 because reward-risk now compares measured target evidence
  against the stop risk that S211 leaves unchanged, but ADR-0027 Correction 2 / EXP-011 found the
  built target_pct ÷ stop_pct ratio does not predict returns. The default therefore records and
  discloses the measured ratio without rejecting; any positive floor re-enables rejection and needs
  evidence first. Measured reward-risk detail names the target basis and favourable-excursion
  sample inputs and is not labelled structurally determined. Cited tests:
  `test_reward_risk_measured_excursion.py::test_reward_risk_varies_across_measured_excursion_profiles`,
  `::test_default_reward_risk_floor_is_disclosure_only`,
  `::test_low_measured_reward_risk_passes_by_default_as_disclosure`,
  `::test_positive_reward_risk_floor_still_rejects_below_floor`,
  `::test_positive_reward_risk_floor_is_informative_not_structural`, and
  `::test_reward_risk_floor_is_read_from_the_tunable_value`.
- v1.8 — amendment (DL-189 / S220, 2026-09-21). `PM-NEV-08` changes the correlated cluster from
  binary membership at 0.70 to ADR-0030's `0.50..0.90` linear contribution ramp; the new
  `correlation_ceiling` PARAM row declares its full-weight endpoint. `PM-OBS-03` now requires the
  applied rounded contribution per issuer and total weight in the same gate detail. EXP-008 found
  the binary line sampling-noise-sensitive and replayed the ramp with zero retroactive rejections.
  Cited tests: `test_correlation_ramp.py::test_ceiling_correlation_counts_a_held_issuer_in_full`,
  `::test_cluster_ratio_is_recomputable_from_rendered_weights`,
  `::test_staples_near_misses_are_weighted_without_failing_the_cap`, and
  `::test_degenerate_ramp_is_binary_at_the_floor_and_declared`.
- v1.9 — amendment (DL-203 / work-queue item 33, 2026-09-23). `PARAM` only: `issuer_map` leaves
  the table for a note beneath it. It is pack data loaded outside the settings model (ADR-0012), and
  a `PARAM` row names a settings field — the row was one of the 57 divergences DRIFT-052 held as
  warnings. What the map means and who owns it are unchanged; no clause moves.
- v1.10 — amendment (DL-242 / S240, 2026-09-28). Added `PM-IN-05`: where a held name's value comes
  from and which snapshot a run reads. `PM-IDN-01` already required checks against the **current**
  portfolio, but the book never said where a held value came from, and the code read the adoption-day
  `broker_market_value_cents` before the run's own snapshot mark and summed it per `Position` node
  (DRIFT-079: `sched-2026-09-25` weighed 25 names at $23,680 against its snapshot's $24,333). A run
  placed by a resume found no snapshot under its own id and sized on `starting_cash`. No existing
  clause is weakened and no gate, denominator or tunable moves: only the held values fed into them.
  Cited tests: `test_held_book_marks.py::test_a_held_name_is_weighed_at_the_runs_snapshot_mark`,
  `::test_a_ticker_held_by_two_nodes_is_weighed_once`,
  `::test_the_fallbacks_are_the_adoption_mark_then_the_cost_basis`,
  `::test_a_stale_snapshot_still_lends_the_marks_it_read`,
  `::test_the_sector_cap_decides_on_the_snapshot_mark`, `test_resumed_book.py` (six tests),
  `tests/test_pm_resumed_book.py::test_a_child_placed_by_resume_run_reads_its_sources_snapshot`, and
  `tests/test_replay_fidelity_book.py::test_drift_079_the_pm_reads_a_held_name_at_the_runs_snapshot_mark`.
- v1.11 — amendment (S251 / DL-259, DL-260, 2026-10-01). Clauses say what the code does; no behaviour
  change. `PM-OUT-03`'s examples are the strings the PM emits: `sector_concentration` and
  `reward_risk_below_min`, not `sector_cap` and `reward_risk_below_floor` (DRIFT-037). `PM-OBS-04`
  is per evaluated candidate (DRIFT-065). `PM-OBS-01`, `PM-OUT-06` and `PM-STA-04` claim only what
  `PMRun` and `OrderIntentResult` carry; the never-built `portfolio_state_snapshot` promise is
  withdrawn, and the run's pre-trade book is its `BrokerPositionSnapshot` (DRIFT-039). `PM-STA-04`
  ⬜ → 🟩 on `test_pm_run_record.py` and the pub/sub deserialisation test. `PM-TRG-02` names the
  graph-pull trigger and its key-and-edge bound (DRIFT-086). `PM-TYP-03`: `CONTRACT.version` names the
  current schema (DRIFT-060). `PM-OUT-01` and `PM-TYP-03` no longer list `portfolio_state_snapshot` as
  an `OrderIntentSet` field: the contract never had it (DRIFT-098, found by the builder's law
  reading and closed by the planner at merge). 32 / 51 → 33 / 51.
- v1.12 — amendment (S259 / DL-276, 2026-10-08). `PARAM` only: the Type cells of `starting_cash`,
  `max_position_pct`, `max_positions`, `cash_buffer_pct`, `min_order_quantity` and
  `price_lookback_days` state the bounds the settings enforce; S258 had recorded them as excused.
  No clause, default or code bound changes; 33 / 51 unchanged.
- v1.13 — amendment (S309 / DL-350, 2026-12-25). `PM-OBS-01` names `request_run_id`, the id of the run a
  `PMRun` serves. Why: a `PMRun`'s own id names no `RunRequest`, and it had been
  read as if it did (DRIFT-120). No clause added; 33 / 51 unchanged.
