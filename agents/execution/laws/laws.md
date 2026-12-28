# `Execution` — Laws

**Prefix:** `EXEC` · **status:** LOCKED v1.17 · **Owner:** Yury Gurevich

> Be the single, auditable, idempotent broker boundary. Execute only what the portfolio
> manager has approved and the stage gate allows.

Each clause has a stable ID (`EXEC-CAT-NN`). IDs are append-only (conventions §2). A clause is
green only when a functional test cites its ID (conventions §3). Tests + status live in
`test-plan.md`.

---

## Identity & purpose (`IDN`)

- **EXEC-IDN-01** — The execution agent is the sole broker interface. Its job is to convert
  approved `OrderIntent` records into idempotent broker submissions, capture `Fill` records,
  and provide reconciliation and stage-transition primitives. It never decides what to trade,
  never overrides quantities, and never skips the idempotency key.
- **EXEC-IDN-02** — The execution agent exclusively owns the `Fill`, `Reconciliation`,
  `StageTransition`, and `ExecutionResultEvent` graph labels. No other agent writes to these
  labels.
- **EXEC-IDN-03** — The execution agent also exclusively owns the broker-boundary evidence
  labels `BrokerStopOrder` (ADR-0015 §3 resting protective stops), `BrokerPositionSnapshot`
  (the run-start holdings snapshot, DL-44) and `BrokerOrderStatus` (append-only broker
  order-status reads). No other agent writes to these labels. *(Declares capability decided in
  ADR-0015 §3 and DL-44; see changelog v1.1.)*
- **EXEC-IDN-04** — The execution agent also writes, **not exclusively**, `Flag` and
  `FlagResolution` nodes of **one family only**: the broker-position divergence Flags of run-start
  reconciliation (`EXEC-OBS-07`), whose `subject_ref` begins `broker-position-divergence:`, and the
  `FlagResolution`s that close them. It writes no other `Flag` or `FlagResolution`. Any other flag it
  raises goes through the `flag_for_human` capability. Both labels are in the contract's
  `owns_graph`, shared with the governance role, whose book declares this one exception to its
  single-writer rule. *(DRIFT-094. Declared rather than routed, so run-start reconciliation never
  waits on another agent, `EXEC-TRG-07`.)*

---

## Inputs (`IN`)

- **EXEC-IN-01** — `submit` accepts an `OrderIntentSet` (from `contracts/portfolio_manager.py`):
  `run_id`, `approved`, `rejected`, `pm_run_id`, `provenance`. Only the `approved` tuple is
  submitted; `rejected` entries are recorded for provenance only.
- **EXEC-IN-02** — `execute_close` accepts a `CloseDecisionSet` (from monitor): a set of
  position-close decisions with ticker, quantity, and reason. Every entry must have a
  non-empty `close_reason`.
- **EXEC-IN-03** — In pub/sub mode the execution agent subscribes to `portfolio.orders.ready`;
  it resolves the claim-check reference to an `OrderIntentSet` before calling `submit`. The
  event is authoritative; unknown extra fields are ignored.
- **EXEC-IN-04** — `promote_stage` requires `confirmed=True` in the `PromoteStageRequest` to
  take effect. A request with `confirmed=False` is a dry-run: it returns what the transition
  _would_ do without writing a `StageTransition` node or mutating the live stage.

---

## Triggers (`TRG`)

- **EXEC-TRG-01** — RPC `submit`: invoked on demand by the portfolio manager or dispatcher.
  Checks the stage gate and submits approved intents to the broker.
- **EXEC-TRG-02** — Pub/sub: `portfolio.orders.ready` event auto-invokes `submit`; fills are
  written and `execution.fills.ready` is published with the `pm_run_id` threaded through.
  This is the primary production trigger path.
- **EXEC-TRG-03** — RPC `execute_close`: invoked on demand by the monitor to close open
  positions. Goes through the same stage gate as `submit`.
- **EXEC-TRG-04** — RPC `reconcile`: invoked on demand by the supervisor to reconcile
  in-process fill records against the broker's reported fills.
- **EXEC-TRG-05** — RPC `stage_status`: read-only; returns the current stage without side
  effects. Safe to call from any authorised caller.
- **EXEC-TRG-06** — RPC `promote_stage`: invoked on demand by the supervisor to advance the
  execution stage. Requires `confirmed=True`; writes a `StageTransition` node.
- **EXEC-TRG-07** — Run-start reconciliation (`position_sync`): on an unconsumed `RunRequest`
  the execution agent reconciles holdings against the broker and writes exactly one
  `BrokerPositionSnapshot` for the run **before** downstream scoring is released. The snapshot
  is the run's foundation: any cleanup performed alongside it is separately contained and may
  never prevent it (DL-79). Unconsumed `RunRequest`s are found **by key and edge alone**
  (no outgoing `REFRESHES` edge), with **props fetched only for those requests**.
  *(Declares capability decided in DL-44; see changelog v1.1.)*
- **EXEC-TRG-08** — Graph-pull `submit`: a `PMRun` with no outgoing `EXECUTED_BY` edge that
  is not waiting for its deliberation (`deliberation_grace_seconds`) is submitted from the graph,
  once, and linked to its `ExecutionRun`. Pending `PMRun`s are found **by key and edge alone**,
  with **props fetched only for those nodes**; the existing deliberation-wait predicate decides
  readiness on those candidates. Exits and degraded buy holds keep `EXEC-NEV-06/07`'s immediate
  handling. *(Declares the deployed trigger absent from this book; DRIFT-100, DL-261.)*

---

## Outputs (`OUT`)

- **EXEC-OUT-01** — `submit` always returns an `ExecutionResult`: `run_id`, `stage`, `fills`
  (tuple of `Fill`), `submitted` count, `rejected` count (stage-gate rejections, not
  portfolio rejections), `dropped` and `skipped` counts (`EXEC-OUT-07`), and `provenance`. It has no
  `pm_run_id` field. *(DRIFT-061; was: `pm_run_id` instead of `dropped`/`skipped`.)*
- **EXEC-OUT-02** — Each `Fill` carries: `ticker`, `side`, `quantity`, `price` (Decimal money),
  `broker_order_id`, `status`. The idempotency key (`client_order_id`, `EXEC-NEV-03`) is sent on the
  broker call and is not a `Fill` field. A timestamp and the stage are not `Fill` fields either; the
  result's `stage` carries the stage. *(DRIFT-061; was: also `client_order_id`, `timestamp`,
  `stage`.)*
- **EXEC-OUT-03** — If the current stage is not in `{"paper", "broker_shadow"}`, every intent
  is rejected with reason `"live_gate_rejected"` and zero fills are submitted. The
  `ExecutionResult` still returns with `submitted=0`.
- **EXEC-OUT-04** — `reconcile` returns a `ReconcileResult`: `matched`, `discrepancies`
  (unmatched fills), `provenance`. A `Reconciliation` node is written. *(DRIFT-061; was: also
  `run_id`.)*
- **EXEC-OUT-05** — `promote_stage` returns a `PromoteStageResult`: `accepted`, `previous_stage`,
  `current_stage`, `reason`, `provenance`. Only a confirmed, accepted promotion writes a
  `StageTransition` node; a request that is not accepted writes none and says why in `reason`.
  *(DRIFT-061; was: `from_stage`, `to_stage`, `evidence_summary`, `dry_run`.)*
- **EXEC-OUT-06** — `execution.fills.ready` pub/sub event carries only a claim-check
  reference, not the `ExecutionResult` payload. `pm_run_id` is included in the event envelope
  for downstream routing.
- **EXEC-OUT-07** — A decision that did not fill in the session it was decided for is
  **dropped**, and `dropped` is an outcome distinct from `rejected` (broker or stage refusal)
  and `skipped` (never submitted). Drop evidence is append-safe: `Fill.drop_reason` and
  `Fill.dropped_at` plus an append-only `BrokerOrderStatus` drop fact. The broker's normalised
  account of the order stays in `Fill.broker_status` and a **raw terminal reason is never
  written into it** — two vocabularies in that one property is what stalled the fleet on
  2026-07-30. A decision whose order the broker ended (`expired`, `canceled`) after filling
  **part** of it is **not** dropped: its `Fill` settles `filled` for the part that filled
  (`EXEC-TYP-04`), no drop evidence is written for it, and the unfilled rest is told once as an
  `UnfilledRemainder` warning fault naming the ticker, filled of ordered and the broker's end word.
  *(Declares capability decided in ADR-0018; shape settled by S151/DL-79; the partly filled
  order by S280 / DL-303.)*
- **EXEC-OUT-08** — Every submitted order records its price-tolerance evidence durably: the
  selected mode, the decided price, the **applied** tolerance and limit price, and the
  **counterfactual** mode, tolerance and limit price for the band that was not used. The
  counterfactual is evidence only and never reaches the broker. *(Declares capability decided
  in ADR-0013 champion–challenger; shipped off by default in S149.)*
- **EXEC-OUT-09** — Every graph-pull `ExecutionRun` records the deliberation posture that was
  in force (`advisory` or `binding`), the deliberation status that occurred
  (`applied`, `applied_failed_open`, `not_required`, `waiting`, or
  `proceeded_unvetoed`, or `held_degraded`), and the count of buy intents blocked by that posture. The status answers
  what happened to the review; the posture answers the operator policy that decided what to do
  about it. *(Declares capability decided in S185 / DL-128.)*

---

## Prohibitions (`NEV`)

- **EXEC-NEV-01** — Never decides what to trade. The execution agent only executes intents
  approved by the portfolio manager; it has no scoring, sizing, or selection logic.
- **EXEC-NEV-02** — Never overrides the quantity or side from an `OrderIntent`. The
  `Fill.quantity` matches the `OrderIntent.quantity` exactly (subject to broker partial fill).
- **EXEC-NEV-03** — Never skips the idempotency key (`client_order_id`) on any submission.
  Every broker call carries a unique, stable key derived from the `OrderIntent.intent_id`;
  a duplicate submission is caught by the broker, not silently doubled.
- **EXEC-NEV-04** — Never auto-promotes beyond `"broker_shadow"` without `confirmed=True`
  plus evidence-gate passage (min_promotion_runs and min_approval_rate satisfied). The
  stage-gate escalation path requires explicit operator/supervisor action.
- **EXEC-NEV-05** — Never logs or returns the Alpaca API key, secret, or base URL in any
  capability response, graph node, or fault record. Credentials are settings only.
- **EXEC-NEV-06** — Under `deliberation_posture="binding"`, execution never opens buy exposure
  from a PMRun whose `DeliberationRun` did not arrive after the bounded grace; those buy intents
  are skipped with evidence instead of reaching the broker. Exits are never delayed or dropped by
  deliberation posture, and an arrived veto is still honoured exactly as an upstream block.
  *(Declares capability decided in S185 / DL-128; preserves ADR-0017 and ADR-0022.)*
- **EXEC-NEV-07** — When the run a `PMRun` serves was placed with its buys held, execution never
  submits a buy intent, whether or not its debate arrived, and never waits for deliberation before
  holding that buy. That run is the `RunRequest` the `PMRun` names in `request_run_id`; its buys are
  held when it declares `run_posture="degraded"` and does not record `buys_held` as `false`. A
  degraded run that does record it trades as a normal run does, under `EXEC-NEV-06`. Exits and
  protective-stop placement are never delayed, skipped, or weakened by the degraded posture. The
  held buys are recorded as expected degraded evidence, not as an invisible omission. *(Declares
  capability decided in S227 / DL-217, amended S309 / DL-350; preserves ADR-0022.)*

---

## State & effects (`STA`)

- **EXEC-STA-01** — Fill records are held in an in-process `_recorded` dict (keyed by
  `client_order_id`) for reconciliation. The graph is the durable record; the in-process
  dict is a working cache rebuilt on startup from the graph.
- **EXEC-STA-02** — Stage is graph-authoritative. The execution agent reads the current stage
  from the graph on every capability call; it does not cache stage in process memory between
  calls. Stage transitions are atomic graph writes.
- **EXEC-STA-03** — All graph writes are append-only. `Fill`, `Reconciliation`,
  `StageTransition`, and `ExecutionResultEvent` nodes are never modified after creation.
- **EXEC-STA-04** — A `StageTransition` node is the only record of a stage promotion. It
  includes `from_stage`, `to_stage`, `promoted_by`, `promoted_at`, and `evidence_summary`.
- **EXEC-STA-05** — **Broker-status refresh terminates.** `Fill.status` is written once at
  submit and, under the append-only store, can never change; the broker's account lives in
  `Fill.broker_status`. A `Fill` whose `broker_status` is **terminal** (`filled` or `rejected`)
  is settled: it is not re-read from the broker and no further `BrokerOrderStatus` fact is
  appended for it. `partial` is **not** terminal and continues to refresh. Selecting settled
  fills as pending work is unbounded write growth, not idempotence. *(Declares the boundary
  implied by ADR-0014 and left open by DL-44; closed by S154.)*
- **EXEC-STA-06** — A realized-PnL conclusion the agent **cannot** resolve is durable, not
  repeated: `Fill.pnl_unresolved_at` is written once, and the accompanying fault is emitted on
  that pass only. A marked fill is never re-evaluated for realized PnL, and the marker never
  asserts a PnL figure. *(Declares the evidence shape decided in the S154 spec and DL-81.)*

---

## Determinism & idempotency (`IDM`)

- **EXEC-IDM-01** — Submitting the same `OrderIntentSet` twice produces the same broker
  behaviour: the second submission is rejected by the broker (duplicate `client_order_id`).
  The execution agent records both attempts; the second is flagged as `"duplicate"`.
- **EXEC-IDM-02** — `client_order_id` is derived deterministically from
  `OrderIntent.intent_id`; it is stable across retries and process restarts.

---

## Ordering & concurrency (`ORD`)

- **EXEC-ORD-01** — `OrderIntent` entries within a single `submit` call are submitted
  sequentially; no parallel broker calls within one `submit`. The order of submission matches
  the order of `approved` in the `OrderIntentSet`.
- **EXEC-ORD-02** — Concurrent `submit` calls from different callers are not safe (shared
  `_recorded` dict). The execution agent is designed for single-container, single-threaded
  operation.

---

## Failure, recovery & rollback (`FAIL`)

- **EXEC-FAIL-01** — Broker timeout or rejection for a single order → `Fill` with
  `status="rejected"` is recorded; the next order in the set continues. No exception
  propagates to the caller; the `ExecutionResult` reflects the partial outcome.
- **EXEC-FAIL-02** — Broker total unavailability → all `OrderIntent` entries result in
  `Fill(status="rejected")`; `ExecutionResult.submitted=0`; fault recorded.
- **EXEC-FAIL-03** — Graph write failure → fault recorded; fills already held in-process
  are safe (idempotency key prevents re-submission to broker). Safe to retry: a repeated
  graph write appends a new record.
- **EXEC-FAIL-04** — Process restart → in-process `_recorded` dict is rebuilt from the
  `Fill` nodes in the graph. No fills are lost; idempotency is maintained via the graph.

---

## Type alignment (`TYP`)

- **EXEC-TYP-01** — `Fill.price` is a `Decimal` (exact money type). Never a `float`.
  Broker-returned price strings are parsed to `Decimal` before persisting.
- **EXEC-TYP-02** — `Fill.status` is one of the literal string union
  `{"filled", "partial", "rejected", "pending"}`; no other values are written.
- **EXEC-TYP-03** — The execution payload types carry, at minimum, the fields its own clauses can
  currently require from `contracts.execution`; the clause, not `contracts/execution.py`, is the
  authority on what must be present. `ExecutionResult` carries `run_id`, `stage`, `fills`,
  `submitted`, `rejected`, `dropped`, `skipped`, and `provenance` (`EXEC-OUT-01`/`EXEC-OUT-03`).
  `Fill` carries `ticker`, `side`, `quantity`, `price`, `broker_order_id`, and `status`
  (`EXEC-OUT-02`/`EXEC-TYP-01`/`EXEC-TYP-02`). `ReconcileResult` carries `matched`,
  `discrepancies`, and `provenance` (`EXEC-OUT-04`). `StageStatus` carries `stage`, `idempotent`,
  and `reason` (`EXEC-STA-02`). `PromoteStageResult` carries `accepted`, `previous_stage`,
  `current_stage`, `reason`, and `provenance` (`EXEC-OUT-05`). `CONTRACT.version` names the current
  schema. No clause promises that it moves when a payload field is added, removed or renamed
  (DRIFT-060). Since v1.11 the output clauses name exactly these fields (DRIFT-061).
- **EXEC-TYP-04** — `Fill.quantity` is the quantity ordered; `Fill.broker_filled_quantity` is the
  whole number of shares the broker filled, from 1 to `Fill.quantity`, written once with
  `broker_status` `filled` and read from the broker's own filled quantity where it gives one.
  Every reader of a Fill's executed size (the stop-width match, an entry stop's lot, a Position
  drawn from a Fill, the brief's fills, a sell's realized PnL) reads the filled quantity where it
  is written, else `Fill.quantity`. *(S280 / DL-303.)*

---

## Security & privilege (`SEC`)

- **EXEC-SEC-01** — Alpaca API key and secret live in `ExecutionSettings` (Pydantic secret
  fields). They are never included in graph nodes, log lines, capability responses, or fault
  records.
- **EXEC-SEC-02** — The blast radius of a compromised execution agent is direct unauthorized
  order submission to the broker. This makes the execution agent the highest-privilege
  component; it must be isolated behind the `allowed_callers` gate.
- **EXEC-SEC-03** — Only callers in `allowed_callers` for `submit` (portfolio_manager,
  dispatcher, supervisor) may trigger broker submissions. `promote_stage` is restricted to
  supervisor and operator.
- **EXEC-SEC-04** — The stage gate is the primary blast-radius limiter. Paper stage limits
  exposure to the paper broker only. Promotion to any live stage requires explicit multi-step
  approval (min_promotion_runs + min_approval_rate + confirmed=True).
- **EXEC-SEC-05** — The execution agent is quarantinable: removing its
  `portfolio.orders.ready` subscription freezes the pipeline at the broker boundary without
  corrupting any in-flight data.

---

## Dependencies (`DEP`)

- **EXEC-DEP-01** — `DEP-BUS`: requires subscribe/publish (`portfolio.orders.ready` /
  `execution.fills.ready`) and claim-check resolve for the inbound intent.
- **EXEC-DEP-02** — `DEP-POSTGRES`: requires graph append-write for `Fill`, `Reconciliation`,
  `StageTransition`, `ExecutionResultEvent`; read for stage-authoritative lookup.
- **EXEC-DEP-03** — `DEP-BROKER` (Alpaca paper API): the execution agent's core I/O boundary.
  Alpaca timeout is bounded by `alpaca_timeout` (default 15 s). Broker unavailability causes
  fill failures, not a crash.
- **EXEC-DEP-04** — `DEP-POSTGRES`: graph append-write for the broker-boundary evidence labels
  `BrokerStopOrder`, `BrokerPositionSnapshot` and `BrokerOrderStatus`; read for stop liveness
  and holdings reconciliation. `DEP-BROKER` additionally requires order cancellation,
  stop-order placement and in-place stop replacement, not submission alone. *(Declares capability
  decided in ADR-0015 §3, ADR-0018 and DL-44; replacement added by S230 / DL-223.)*

---

## Observability & audit (`OBS`)

- **EXEC-OBS-01** — Every fill, every reconciliation outcome, and every stage transition is
  fully reconstructable from the graph. `ExecutionResultEvent` nodes cross-reference the
  originating `pm_run_id` and `intent_id` for end-to-end provenance.
- **EXEC-OBS-02** — Broker rejections, timeouts, and stage-gate rejections are all routed to
  the central fault channel. No broker interaction is silent: all outcomes (filled, partial,
  rejected) are recorded.
- **EXEC-OBS-03** — The protective-stop lifecycle is fully reconstructable: placement is an
  immutable `BrokerStopOrder` fact, cancellation is a `cancelled_at` marker (never a deletion),
  and the broker remains truth for liveness. A held position that ends a run with **no live
  broker stop** is surfaced as an `UnprotectedPosition` fault and retried on the next run — a
  refusal is never recorded once and then forgotten. *(Declares capability decided in
  ADR-0015 §3; the silence it forbids is the defect S146 fixed.)*
- **EXEC-OBS-04** — Deliberation fail-open evidence is severity-aligned with the recorded
  posture: an unreviewed submission under `advisory` is a warning with a recorded reason and
  posture, while the same absence under `binding` is an error. Acceptance can therefore
  distinguish an expected advisory outage from a binding policy breach without muting the
  evidence. *(Declares capability decided in S185 / DL-128.)*
- **EXEC-OBS-05** — Liveness of an execution broker fact is asked in exactly one place. A
  `BrokerStopOrder` whose order has reached a terminal broker state is not live regardless of
  `cancelled_at`; a resting-stop `Fill` is not an open order; and the stale-order sweep asks the
  broker and graph the same stop-identity question rather than comparing liveness views. *(Declares
  the S190 / DL-139 correction for DRIFT-055 and the S209 / DL-170 correction for DRIFT-064.)*
- **EXEC-OBS-06** — The protective stop resting at the broker is the stop the PM decided. Its width
  is read through the one shared stop-width resolver: a broker-adopted position takes the `stop_pct`
  of the one filled production buy that equals it exactly in the quantity the broker filled
  (`EXEC-TYP-04`) and in broker price, and with no
  exact match it takes the fallback; every stop fact records its `stop_pct_source` (`lineage`,
  `position` or `fallback`). A live stop whose price differs from the decided price by one cent or
  more is **replaced in place**, never cancelled and re-placed, so the position is never without a
  live stop: the old `BrokerStopOrder` fact gains `replaced_at` / `replaced_by` markers (never a
  deletion) and the new fact records `replaces`. A replacement is refused, with a warning fault and
  the old stop left live, when the broker order is not `new`, when the decided stop is at or above the
  current price, or when the broker refuses it; a refused or failed replacement is retried on the
  next run. *(Declares capability decided in S230 / DL-223; closes the defect DL-222 measured.)*
- **EXEC-OBS-07** — A broker-position divergence found by run-start reconciliation is flagged
  **per episode**. An episode opens with a `warn` Flag at the run-start reconciliation that first
  sees the divergence, under a subject that names the episode: the divergence's kind and ticker and
  that first-sight snapshot. It becomes `critical` only when the same divergence is still present at
  the **next** run-start reconciliation, and its `warn` is then closed as superseded. It closes, by an
  appended `FlagResolution` and never by changing or deleting a Flag, when the divergence is no longer
  present. A divergence seen again after its episode closed opens a **new** episode at `warn`,
  whatever that ticker's history. A live divergence always has exactly one unresolved Flag, and an
  absent one has none. *(Declares the behaviour S178 built and never declared; repaired by S248 /
  DL-254 after DL-253 measured each ticker's keys spent once, for ever.)*
- **EXEC-OBS-08** — No broker read is cut at a page limit. Run-start reconciliation reads the
  broker's account of every order the graph still waits on — each `Fill` not yet settled
  (`EXEC-STA-05`) — whatever the number of orders the account holds: an order no listing shows is
  read by its broker id, or by its idempotency key when the `Fill` has no broker id, and an order
  the broker answers it does not hold is left out. The drop sweep and the stop realignment read
  every open order and every order submitted within `broker_recent_order_days`, the realignment
  also the stops it would move. The on-demand `reconcile` reads every order the broker knows, a
  page at a time. A broker that cannot narrow its read lists every order. *(Declares the fix
  decided in DL-306; work-queue 134: the newest-500 listing passes 500 orders around early
  December 2026, after which an old resting stop that triggered or expired was never read.)*

---

## Performance envelope (`PERF`)

- **EXEC-PERF-01** — Each broker order submission is bounded by `alpaca_timeout` (default
  15 s). Sequential submission of a typical 5-order set completes within 75 s in the worst
  case. No external I/O beyond the broker is performed during `submit`.
- **EXEC-PERF-02** — A pass reads a whole graph label once, never once per item it walks. One
  run-start drop sweep reads `Fill` and `BrokerStopOrder` at most once each, whatever the number of
  broker orders, and neither when the broker lists no order; a drop it writes is seen by every later
  order in the same sweep, as a fresh read would see it. One stop-threshold plan reads `Fill` at most
  once for every active position's decided width, and not at all when no position is
  broker-adopted. A failed read in the sweep is one contained fault and no order is touched.
  *(Declares the bound decided in DL-302; measured 126.3 MB of 136 MB per run start before it.)*
- **EXEC-PERF-03** — A run-start broker read is bounded by the book, not by the account's history:
  one listing of open orders, one of the orders submitted within `broker_recent_order_days`, and
  one order read for each waiting `Fill` neither listing shows; an order is returned once however
  many of those name it. Run-start reconciliation reads `Fill` once for both its waiting orders and
  its refresh. *(Declares the bound decided in DL-306; measured 313 KB for 353 orders per read,
  up to four reads a night, before it.)*

---

## Capability declaration (`CAP`)

```json
{
  "messaging": {
    "operations": ["subscribe", "publish", "claim_check_read"],
    "topics": {
      "subscribe": ["portfolio.orders.ready"],
      "publish": ["execution.fills.ready"]
    },
    "delivery": "at_least_once",
    "schema_version": "1.0"
  },
  "graph": {
    "operations": ["append_write", "read"],
    "labels": [
      "Fill",
      "Reconciliation",
      "StageTransition",
      "ExecutionResultEvent",
      "BrokerStopOrder",
      "BrokerPositionSnapshot",
      "BrokerOrderStatus",
      "Flag",
      "FlagResolution"
    ],
    "access": "write_own_labels_only; Flag and FlagResolution for the divergence family only (EXEC-IDN-04)"
  },
  "broker": {
    "operations": [
      "submit_order",
      "list_fills",
      "list_positions",
      "place_stop_order",
      "replace_order",
      "cancel_order"
    ],
    "provider": "alpaca",
    "schema_version": "alpaca_v2",
    "auth": "api_key_secret_from_settings"
  }
}
```

**Allowed callers for `submit`:** `portfolio_manager`, `dispatcher`, `supervisor`
**Allowed callers for `execute_close`:** `monitor`, `supervisor`
**Allowed callers for `reconcile`:** `supervisor`, `operator`
**Allowed callers for `stage_status`:** `supervisor`, `operator`, `dispatcher`, `researcher`
**Allowed callers for `promote_stage`:** `supervisor`, `operator`

---

## Parameters (`PARAM`)

| Name | Value | Type | Tunable | Rationale |
| --- | --- | --- | --- | --- |
| `stage` | `"paper"` | `str` — config-file only | NO (config) | Stage is set by the operator in the config file, not in code; promotion requires `promote_stage` |
| `slippage_bps` | `0` | `int ≥ 0, ≤ 1000` (basis points) | YES | Simulated slippage on paper fills; 0 = no adjustment |
| `min_promotion_runs` | `10` | `int ≥ 3, ≤ 200` | YES | Minimum completed runs before promotion past "broker_shadow" is allowed |
| `min_approval_rate` | `0.70` | `float ≥ 0.0, ≤ 1.0` | YES | Minimum fraction of approved (non-gate-rejected) fills over min_promotion_runs |
| `alpaca_api_key` | — | `SecretStr` | NO (secret) | Alpaca paper API key; never logged or returned |
| `alpaca_secret_key` | — | `SecretStr` | NO (secret) | Alpaca paper secret key; never logged or returned |
| `alpaca_base_url` | `"https://paper-api.alpaca.markets"` | `str` | YES (environment) | Alpaca base URL; switch to live URL only when stage=live* and operator-approved |
| `alpaca_timeout` | `15` | `int ≥ 1, ≤ 60` (seconds) | YES | Per-order broker call timeout; bounded latency budget per submission |
| `broker_recent_order_days` | `10` | `int ≥ 4, ≤ 60` (days) | YES | How far back a run start lists orders by submission (`EXEC-OBS-08`, `EXEC-PERF-03`). Longer than the longest gap between two weekday runs (four days over a holiday weekend), so an order with no `Fill` that ended between runs is still seen; a waiting `Fill`'s order is read by id whatever its age |
| `order_price_tolerance_mode` | `"flat"` | `Literal["flat","scaled"]` — config | NO (mode selector) | ADR-0013 champion–challenger selector; `flat` is the champion. Not a tunable — switching it changes which formula runs, not a value within one |
| `order_price_tolerance_bps` | `50` | `int ≥ 0, ≤ 500` (bps) | YES | Bounds entry and discretionary-exit orders near the PM's decided price so after-close decisions do not trade at an unevaluated open (ADR-0018) |
| `scaled_order_price_tolerance_atr_multiplier` | `0.50` | `float ≥ 0.0, ≤ 2.0` (ratio) | YES | Challenger band near half of decision-time daily ATR; observed overnight gaps cluster at 0.3–0.6× ATR |
| `scaled_order_price_tolerance_floor_bps` | `25` | `int ≥ 0, ≤ 500` (bps) | YES | Stops the scaled challenger becoming so narrow that quiet names cannot trade at all |
| `scaled_order_price_tolerance_ceiling_bps` | `250` | `int ≥ 0, ≤ 500` (bps) | YES | Keeps the challenger narrow enough that ADR-0018 still rejects a materially unevaluated open |
| `deliberation_grace_seconds` | `900` | `int ≥ 0, ≤ 3600` (seconds) | YES | How long a buy-carrying PMRun waits for its DeliberationRun before submitting under the declared posture; exits never wait (S147 / ADR-0017) |
| `deliberation_posture` | `"binding"` | `Literal["advisory","binding"]` — config | NO (mode selector) | S185 operator policy selector; `advisory` records expected fail-open as warning, `binding` refuses buy exposure when no `DeliberationRun` arrives. **Default flipped to `binding` 2026-09-20 (operator, work-queue item 6b, DL-185)** once all three flip conditions were met non-vacuously. Not a tunable — switching it changes which policy runs, not a value inside one |
| `broker_stop_fallback_stop_pct` | `0.05` | `float > 0.0, ≤ 1.0` (fraction) | YES | Downside floor for a held position with no PM stop lineage that records no stop width of its own (ADR-0015 §3). A position with lineage never uses it (`EXEC-OBS-06`); an adopted position with no lineage keeps the width recorded at adoption, the monitor-reconciliation paper-stage floor this matches |

---

## Divergence register

| ID | Law says | PRD / code says | Decision needed |
| --- | --- | --- | --- |
| DRIFT-100 | No clause named graph-pull submit; `EXEC-TRG-02` called pub/sub primary | The deployed loop selects unexecuted PMRun nodes and applies the existing deliberation grace predicate | CORRECTED (S252, DL-261): new `EXEC-TRG-08` declares the trigger and candidate payload bound; the out-of-scope pub/sub qualifier is unchanged |

---

## Changelog

- v0 — drafted (ideal-design, S70). Not yet locked.
- **v1.1 — S152 law-amendment cycle (2026-08-01).** Declares capabilities that ADRs decided and
  later sprints built, where only the constitutional declaration was skipped. **No behaviour
  changed and no production source was edited**; every clause below is new (IDs are append-only,
  conventions §2) and starts ⬜ unproven — the green totals deliberately do **not** move.
  Closes DRIFT-024…029.
  - `EXEC-IDN-03` — owns `BrokerStopOrder`, `BrokerPositionSnapshot`, `BrokerOrderStatus`.
    *Why:* ADR-0015 §3 + DL-44 decided these; `EXEC-IDN-02` listed only the original four.
    (DRIFT-024, DRIFT-025)
  - `EXEC-TRG-07` — run-start `position_sync` writes one `BrokerPositionSnapshot` before
    downstream scoring. *Why:* DL-44 decided broker-truth-for-holdings; S120 built it and S147
    gated the analyst on it, undeclared. (DRIFT-025)
  - `EXEC-OUT-07` — `dropped` as an outcome distinct from `rejected`/`skipped`, with the
    append-safe evidence shape. *Why:* ADR-0018 decided the drop; S151/DL-79 settled the shape
    after the collision stalled the fleet. (DRIFT-026)
  - `EXEC-OUT-08` — durable applied + counterfactual tolerance evidence on submitted orders.
    *Why:* ADR-0013 decided champion–challenger; S149 shipped it off by default. (DRIFT-027)
  - `EXEC-STA-05` — broker-status refresh terminates on a terminal `broker_status`; `partial`
    still refreshes. *Why:* implied by ADR-0014's append-only model and left open by DL-44;
    S154 closed it. (DRIFT-029)
  - `EXEC-STA-06` — an unresolvable realized-PnL conclusion is recorded once via
    `Fill.pnl_unresolved_at`. *Why:* decided in the S154 spec and DL-81. (DRIFT-029)
  - `EXEC-OBS-03` — protective-stop lifecycle reconstructable; `UnprotectedPosition` surfaced
    and retried. *Why:* ADR-0015 §3; the silence is what S146 fixed. (DRIFT-024)
  - `EXEC-DEP-04` — graph append-write for the three new labels; broker cancel + stop placement.
    *Why:* the dependency surface the above capabilities actually use. (DRIFT-024/025/026)
  - `CAP` block — graph `labels` and broker `operations` widened to match the clauses above.
  - `PARAM` — declares `order_price_tolerance_mode` (a **mode selector, not a tunable**),
    `order_price_tolerance_bps`, the three `scaled_order_price_tolerance_*` bounds, and
    `broker_stop_fallback_stop_pct`. Values and bounds copied from the `tunable()` declarations
    in `agents/execution/settings.py`, not restated from memory.
- **v1.2 — S185 deliberation posture declaration (2026-08-22).** Declares the operator-selected
  deliberation posture that S185 made explicit after DL-104/DL-116 left it as timing arithmetic.
  Adds `EXEC-OUT-09` (posture/status/block evidence on `ExecutionRun`), `EXEC-NEV-06` (binding
  no-verdict buy exposure is blocked while exits and arrived vetoes keep their boundaries), and
  `EXEC-OBS-04` (fault/acceptance severity follows posture). Adds the `deliberation_posture`
  `PARAM` row as **NO (mode selector)**, not a tunable. Closes DRIFT-048; DRIFT-049 remains open
  for the older missing `deliberation_grace_seconds` PARAM row.
- **v1.3 — S187 parameter declaration reconciliation (2026-08-30).** Adds the missing
  `deliberation_grace_seconds` PARAM row from the existing `tunable()` declaration, correcting
  DRIFT-049. No clauses were added or proven; rollup counters deliberately do not move.
- **v1.4 — S190 broker fact liveness (2026-08-31).** Adds `EXEC-OBS-05`: execution broker-fact
  liveness is derived in one contract module, fired `BrokerStopOrder` facts stop reading live,
  resting-stop Fills stop counting as open orders, and the stale-order sweep compares live broker
  stops to live graph stops. Also proves the previously gray `EXEC-STA-05` row and adds missing
  `EXEC-OBS-03` liveness-limb tests, correcting DRIFT-055.
- **v1.5 — S205 required contract fields (2026-09-15).** Rewrites `EXEC-TYP-03` from a
  file-as-oracle contract assertion into explicit required fields for execution payloads and current
  `CONTRACT.version` identity. No contract shape changes. DRIFT-060 records the unbuilt
  version-move gate; DRIFT-061 records output-law fields that no current execution contract carries.
- **v1.6 — S209 stop identity mismatch amendment (2026-09-16).** Amends only the final
  `EXEC-OBS-05` stale-order-sweep limb: the sweep compares broker and graph stop identity, not
  liveness, so a stop that fired before the same run's broker-status refresh is not reported as a
  `BrokerStopIdentityMismatch`. Adds fired-stop and graph-only mismatch guards, records DRIFT-064,
  and leaves the green rollup unchanged.
- **v1.7 — DL-203 / work-queue item 33 (2026-09-23).** `PARAM` only: removes `close_quantity`
  and `close_reference_price`. They were the one-share / $1.00 close fixtures retired in 0.73.01
  (ADR-0015, DL-58) — a close sells the quantity actually held — so the law was still declaring two
  settings that no longer exist. No clause moves.
- **v1.8 — S227 degraded run posture (2026-09-24).** Adds `EXEC-NEV-07`: a degraded
  `RunRequest` holds every buy without waiting for deliberation while exits and protective stops
  continue immediately. Amends `EXEC-OUT-09` with the `held_degraded` deliberation status. Proves
  the new clause without adding any `ExecutionRun` vocabulary property, and preserves the ADR-0022
  exit boundary.
- **v1.9 — S230 a stop rests where the PM decided (2026-09-25).** Adds `EXEC-OBS-06`: the broker
  stop's width is read through the shared stop-width resolver (PM lineage first, the fallback only
  without it, the source recorded on every stop fact), and a live stop resting one cent or more off
  its decided price is replaced in place, never cancelled and re-placed, with `replaced_at` /
  `replaced_by` / `replaces` markers and three refusal guards (not `new`; at or above the price; broker
  refusal). Widens `EXEC-DEP-04` and the CAP `broker.operations` with order replacement, and rewords the
  `broker_stop_fallback_stop_pct` rationale so it says when the fallback applies — the value and bounds
  are unchanged. *Why:* DL-222 measured all 25 live stops at the 5 % fallback while the PM had decided
  3.90–7.29 % for every buy since 2026-09-05; recorded as DRIFT-073. No `Fill` vocabulary property
  added.
- **v1.10 — S248 a divergence is critical only when it survived a run (2026-10-01).** Adds
  `EXEC-OBS-07`: a broker-position divergence is flagged per episode — `warn` at first sight, under a
  subject naming the first-sight snapshot; `critical` only if still present at the next run-start
  reconciliation; closed by an appended `FlagResolution`; a new episode at `warn` whatever the
  ticker's history; exactly one unresolved Flag per live divergence. *Why:* S178 built "severity
  follows persistence" with no clause, and its tests cited `EXEC-TRG-07`, which is about the
  snapshot. The subject had no episode, so each ticker's `warn` and `critical` keys could be used
  once: DL-253 measured 40 tickers whose next divergence would be `critical` on sight (MDLZ 09-30
  and BAC 09-29 were) and 12 whose next would raise nothing. Recorded as DRIFT-093; the
  contradiction with the supervisor book's single-writer rule for `Flag` found on the way is
  DRIFT-094 and is not decided here. No `contracts/`, label or property change; `EXEC-TRG-07` is
  unchanged.
- **v1.11 — S251, the law says what execution writes and returns (2026-10-01; DL-259, DL-260).** New
  `EXEC-IDN-04` declares the one exception DRIFT-094 found: execution writes divergence-family `Flag`
  and `FlagResolution` nodes, and no others. `contracts/execution.py` `owns_graph` and the CAP
  labels gain both (the sprint's one code edit; nothing reads `owns_graph` at runtime).
  `tests/test_boundary_map.py` now allows exactly that shared pair. Proven by
  `test_divergence_flag_ownership.py` (every label the writer writes is declared; every such node is
  of the family). `EXEC-OUT-01`, `-02`, `-04` and `-05` name the fields `contracts.execution`
  carries (DRIFT-061) and stay 🟩, now also citing the required-field test. `EXEC-TYP-03`:
  `CONTRACT.version` names the current schema (DRIFT-060). No behaviour change. One clause added
  and proven: 38 / 64 → 39 / 65.
- **v1.12 — S252 / DL-261 (2026-10-02).** `EXEC-TRG-07` finds unconsumed `RunRequest`s
  by key and missing `REFRESHES` edge, fetching candidate props only. New `EXEC-TRG-08` names
  graph-pull submit, which the whole v1.11 book did not name: unexecuted PM runs, existing grace
  wait, graph submit once and its `ExecutionRun` edge, candidate props only. Why: both idle
  finders listed their entire labels and the submit trigger was constitutional silence (DRIFT-100,
  corrected). Payload/grace tests and the existing submit-anchor test prove the new clause;
  39 / 65 -> 40 / 66. No broker, posture, grace, exit or protective-stop policy changes.
- **v1.13 — S258 / DL-276 (2026-10-08).** PARAM only: reconciles the bounds of `slippage_bps`, `min_promotion_runs`, `min_approval_rate` and `alpaca_timeout` with settings; no clause, default or code bound changes.
- **v1.14 — S279 / DL-302 (2026-10-15).** New `EXEC-PERF-02`: the drop sweep reads `Fill` and
  `BrokerStopOrder` once per sweep and the stop-threshold plan reads `Fill` once per plan, where both
  read the whole label once per item. Why: 348 broker orders made each run start list 346 Fills 348
  times. No drop, cancel, stop or reconciliation decision changes; 40 / 66 -> 41 / 67.
- **v1.15 — S280 / DL-303 (2026-10-16).** `EXEC-OUT-07` amended and proven for the first time: an
  order the broker ended after filling part of it is a fill of that part, never a dropped
  decision, and its rest is told once. New `EXEC-TYP-04`: `Fill.broker_filled_quantity`, and every
  reader of an executed size reads it. `EXEC-OBS-06` matches an adopted position on the quantity
  the broker filled. Why: UNH's 1 of 2 on 2026-10-15 was written dropped and its share adopted
  on the fallback stop. 41 / 67 -> 43 / 68.
- **v1.16 — S283 / DL-306 (2026-10-17).** New `EXEC-OBS-08`: no broker read is cut at a page
  limit; run-start reconciliation reads every order the graph waits on, by id where no listing
  shows it. New `EXEC-PERF-03`: a run-start broker read is bounded by the book (open orders, the
  recent window, the waiting Fills). New PARAM row `broker_recent_order_days`. Why: the listing
  was the newest 500 of an account at 353 orders and three more a day. No drop, cancel, stop or
  reconciliation decision changes; 43 / 68 -> 45 / 70.
- **v1.17 — S309 / DL-350 (2026-12-25).** `EXEC-NEV-07` amended and proven again: the run is found by
  the id its `PMRun` carries, and only a run placed with its buys held holds them
  (operator, 2026-12-25). Why: the guard looked for the `RunRequest` under the `PMRun`'s own id, a key
  production never writes, so it matched 0 of 145 `PMRun`s and 9 buys went out on 5 of the 11
  degraded nights the operator had been told would place none (DRIFT-120). 44 / 70 -> 45 / 70.
