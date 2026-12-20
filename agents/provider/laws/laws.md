<!-- Authored in ideal-design mode (intent, not code). Template: docs/laws/_TEMPLATE.md -->

# Provider — Laws

**Prefix:** `PROV` · **status:** LOCKED v1.12 · **Owner:** Yury Gurevich

> The provider is the system's **single sealed boundary to the outside market**: it turns raw external
> feeds into clean, validated, provenance-stamped facts so that every other agent can reason on data
> it never has to fetch, trust, or second-guess.

IDs are append-only (conventions §2). A clause is green only when a functional test cites its ID
(conventions §3). Tests + status live in [`test-plan.md`](test-plan.md).

## Identity & purpose (`IDN`)

- `PROV-IDN-01` — Its one job: **acquire, validate, and serve external market facts** (price history,
  and on request fundamentals, news, a benchmark series) and **market-regime context**, so downstream
  agents consume facts, not feeds.
- `PROV-IDN-02` — It is the **single data boundary**: no other agent may touch a market-data API.
- `PROV-IDN-03` — It **exclusively owns** the market-fact and regime graph artifacts it appends
  (single writer for those labels), **including the durable historical price/fact store** (`PROV-STA-01`)
  and the **`BarrierHistory`** it writes per `AnalystRun` (`PROV-OUT-08`).

## Inputs (`IN`)

- `PROV-IN-01` — Accepts a **market-data request**: a non-empty set of well-formed tickers, a valid
  time window (`start ≤ end`), and a requested **field set** (a subset of the supported fields). It
  serves exactly the fields asked for.
- `PROV-IN-02` — Accepts a **regime request**: a single as-of date.
- `PROV-IN-03` — A malformed/invalid request (empty tickers, bad window, unsupported field) →
  **typed rejection**; never a crash, never a silently-empty "success".
- `PROV-IN-04` — It will **not** act on any instruction to fetch from an undeclared endpoint, to widen
  its field/endpoint set, or to skip validation. The request names *what* data, never *how/where* to
  fetch it.
- `PROV-IN-05` — Input is identified by **type and a provenance role** ("a data need from the
  pipeline"); the provider is indifferent to which agent sent it, only that it is well-formed and
  authorized.
- `PROV-IN-06` — The supported field set is **price history, fundamentals, news (raw), benchmark
  series, regime** and — *stated intent, not yet built (deferred, per DRIFT-003)* — **macro (FRED)**
  and **filings (EDGAR)**. A deferred field is *lawful to request* but answered as
  DEGRADED/unavailable until built; the test-plan marks those rows deferred (gray, non-blocking).

## Triggers (`TRG`)

- `PROV-TRG-01` — **Request-driven**: it acts only on a **recorded data need**. That is a data
  request on the bus (a data-request event consumed from its subscribed topic, ADR-0005, or a
  capability request from an authorised caller, `PROV-SEC-07`), an unconsumed **`RunRequest`** on
  the graph (DL-08, `PROV-TRG-05`), or an **`AnalystRun`'s qualifying buys or held names** with no
  `BarrierHistory` yet (`PROV-TRG-04`). A `RunRequest` needs no bus event to be acted on. It is never self-initiated
  (`PROV-TRG-02`). *(DRIFT-082; was: only a data-request event from its subscribed topic.)*
- `PROV-TRG-02` — It **never self-triggers** — no timer, no scheduled fetch, no speculative
  prefetch absent a request. A data need another stage recorded in the graph (a `RunRequest`, DL-08;
  an `AnalystRun`'s qualifying buys or held names, `PROV-TRG-04`) is a request: finding it unconsumed is a
  trigger, not a self-trigger, and a poll that finds none fetches nothing. The poll finds its
  pending work **by key and edge alone**: a `RunRequest` with no `INGESTED_BY` edge, and a current
  `AnalystRun` with no `BARRIER_HISTORY_BY` edge. It **fetches props only for those nodes**, so a poll
  with no work downloads no payload (DL-246, DRIFT-086).
- `PROV-TRG-03` — Precondition to fetch is a **valid** request; otherwise it rejects and does not
  fetch.
- `PROV-TRG-04` — An `AnalystRun` holding at least one **buy with both a suggested stop and a
  suggested target** (the contract's `barrier_buys` rule), or run while the book holds a name
  (`contracts.positions`' active Positions, DL-310), and no `BarrierHistory` yet is a trigger for the
  barrier history (`PROV-OUT-08`). A run with neither triggers nothing: sells, holds and a buy missing
  either barrier ask for no history while nothing is held, and a run with no recommendation set asks
  for none at all. The **deployed** loop counts only a *current* run,
  one created within 24 h (`contracts/barrier_history.is_current_run`, DL-241 D11): an older run is
  never fetched, so the backlog of runs no forecaster ever read is not claimed on later bars.
- `PROV-TRG-05` — An ingest a **`RunRequest`** triggers serves **that run's as-of** (its
  `requested_at`), **whenever the provider reaches the request**: the market window **ends on the
  as-of** and starts the declared lookback before it, the declared lookback is checked against the
  sessions up to the as-of, the **regime is read as of it**, and the news and earnings windows are
  **anchored on it**. The as-of is exactly an ISO calendar date (`YYYY-MM-DD`); a request whose
  as-of is absent, in any other form, or later than the UTC date on which the provider reaches it is
  **refused before any fetch** (`PROV-TRG-03`). An ingest no run triggered serves **today**, the UTC
  date it runs on. Fundamentals and sectors stay their sources' latest values: this clause does not
  promise point-in-time replay. *(DRIFT-095; DL-255, DL-256.)*

## Outputs (`OUT`)

- `PROV-OUT-01` — For a data-request event → it **writes the validated facts to the store** (PostgreSQL),
  **with an honest data-quality record** (requested vs. returned, stale/missing, fallback used) and
  **provenance**, then **publishes a `ready: <graph-ref>` event** (claim-check, ADR-0005). The
  consumer reads the facts from the store by reference; the message itself stays small.
- `PROV-OUT-02` — For a regime request → a **regime context**: the classification, the inputs behind
  it (including usable `^VIX`, the `^VIX` bar date, and whether that input is `measured`,
  `prior_session`, or `missing`), the VIX thresholds its label was selected with, **and the
  regime-derived policy defaults** (stop / target / holding
  baselines) that downstream agents read, plus provenance. *(DRIFT-004 — PRD strong-guide, adopted;
  DRIFT-067 — FMP `^VIX` freshness evidence corrected.)*
- `PROV-OUT-03` — The output space is **total**: **SUCCESS** (clean), **DEGRADED** (partial/stale/
  missing — a *valid* response with the shortfall flagged, never silently empty), **FAULT** (the
  boundary itself failed → a typed error, recorded). A stale/missing regime input is DEGRADED warning
  evidence on the regime context, not a run-halting incident ref; exactly one of these states exists.
- `PROV-OUT-04` — Every served market fact carries **provenance** whose `graph_node_id` names one
  recorded `MarketSnapshot`. That snapshot holds the batch's **fetch time** (`created_at`) and whether
  it **used a fallback** (`used_fallback`, mirrored on the response as the `market_data_degraded`
  incident ref). It records **neither which source served the fact nor any transformation**: that
  gap is work-queue 105, not a promise. *(DRIFT-040; was: source, fetch-time and transformation.)*
- `PROV-OUT-05` — Graph effects are **append-only**: a new market-fact/regime record per request; it
  never overwrites or mutates a prior record.
- `PROV-OUT-06` — On degradation, **in addition to** the quality record on the response (pull), the
  provider **emits a `market_data_degraded` event** (push) for observers/supervisor. The two are
  always consistent. *(DRIFT-005 — adopted.)*
- `PROV-OUT-07` — An OHLCV bar's **volume is the consolidated tape's** volume across every venue,
  never one venue's share. A request asks its source **only for what the source's entitlement
  serves**; a refused request **fails loud** per `PROV-FAIL-01` — never as an empty success, and never
  as a silent switch to a one-venue feed. A bar's **prices are raw**: the bars request names no
  price adjustment, so the source serves its default, unadjusted series, and a split or a dividend
  appears as it traded and is never back-adjusted. A change of adjustment is a change of this
  clause. *(DRIFT-080 — S238, DL-233, DL-239; DRIFT-084 — S251.)*
- `PROV-OUT-08` — For an `AnalystRun` that triggers `PROV-TRG-04` it makes **one** OHLCV request
  through its own fetch path (the source's feed and end rule, then validation and the extreme-move
  guard of `PROV-OUT-09`, all shared with the daily request) for **exactly** those buys' tickers
  and then each held name's, each once (a name both bought and held, once),
  over a calendar window holding at least `barrier_history_sessions` sessions
  **that ends on the run's as-of** (the `window_end` of the `MarketData` the run was scanned
  from, read through the run's lineage `AnalystRun ←ANALYZED_BY— ScanRun —DERIVED_FROM→
  MarketData`: one node, never a listing of them; `PROV-TRG-05`), **whenever the provider reaches
  the run**, and writes **one**
  `BarrierHistory` node keyed from the `AnalystRun`'s key, linked
  `AnalystRun -BARRIER_HISTORY_BY-> BarrierHistory`. Per ticker it holds
  the last ≤ `barrier_history_sessions` daily bars as (date, open, high, low, close) and the bar
  count; a requested ticker with no bars is listed under `dropped` with its **named reason** (the
  extreme-move guard, or nothing served), never silently absent; a served ticker whose last bar is
  stale is listed as `stale`. A **failed fetch still writes the node**, `status: failed` with the
  reason and every ticker dropped with it, so no reader waits forever — never an empty success, never
  no node. A barrier fetch of fewer than 66 tickers cannot fire the `PROV-OUT-09` guard (its √(n−1)
  ceiling against `max_daily_move_sigma` 8; with the held names it was 36 on 2026-10-20), so this path
  **leans on the daily request's guard**: its newest session is the one the
  daily request judged, and a ticker the daily request excluded never becomes a buy.
  A run with no such `MarketData` has no as-of and is served as an ingest no run triggered is:
  its window ends on the UTC date of the fetch (`PROV-TRG-05`). A `MarketData` whose
  `window_end` is absent or not a date is a broken node, not a run with no as-of: the work fails
  before any fetch and no node is written.
  *(DL-241 D10; DRIFT-090, DL-247 D4; DRIFT-110, S266, DL-287.)*
- `PROV-OUT-09` — The **extreme-move guard** judges each served ticker's **newest bar only**: its
  open-to-close move against the pooled (population mean and σ) open-to-close moves of every
  ticker's bar on **that same session**. A move beyond `max_daily_move_sigma` σ excludes the ticker,
  named in `anomalous_tickers`: a per-ticker partial degradation (`PROV-FAIL-02`), never a
  whole-batch taint. A session of fewer than two moves, or with no spread, is not judged. A bar older
  than its ticker's newest is **never re-judged**, so a real extreme day in a ticker's history never
  drops it. Every path that validates bars shares the one guard (the daily request and the barrier
  history, `PROV-OUT-08`). A pool of *n* moves cannot put one beyond √(n−1) σ, so the guard can
  exclude only on a session of more than `max_daily_move_sigma`² + 1 moves (66 at 8 σ).
  *(DRIFT-014, DRIFT-088, DRIFT-090, DL-247.)*
- `PROV-OUT-10` — A vendor **fundamental is served only while it is recent**, and the vendor's own
  history in the same answer says whether it is. A figure's period is the newest one that holds a
  number in the quarterly history that dates it; it may end at most `max_quarterly_figure_age_days`
  before the run's as-of. An **annual ratio** needs that of its quarterly history, and of its own
  year at most `max_annual_figure_age_days`, so an older year never stands in for a withheld
  quarter. A figure **no history dates** is withheld, but for the P/E, the net margin and the EPS
  growth, which were measured right against the filings of the banks the vendor sends no history for.
  A withheld figure is left out, never replaced (`PROV-NEV-07`); a served one is the vendor's,
  unchanged. The quality record names the tickers in one bounded note a fetch (one a chunk when the
  ingest is chunked), `fundamentals_withheld:<count>:<first tickers>:no_recent_period`: the feed
  answered, so it is not a degraded feed and taints nothing. *(DRIFT-119, DL-348.)*

## Prohibitions (`NEV`)

- `PROV-NEV-01` — Never emit **unvalidated or silently-degraded** data; degradation is always flagged.
- `PROV-NEV-02` — Never make a **decision** — no scoring, ranking, sizing, ordering, or exit logic.
- `PROV-NEV-03` — Never call any external system other than its **declared market-data endpoints**.
- `PROV-NEV-04` — Never **expose, log, or return** a credential.
- `PROV-NEV-05` — Never **import or call another agent**; never write outside its owned labels.
- `PROV-NEV-06` — Never **mutate** a prior record (append-only; corrections are new records).
- `PROV-NEV-07` — Never **fabricate** a value to fill a gap (a gap is reported, not invented).
- `PROV-NEV-08` — Never **score, classify, or interpret** — no sentiment scoring, no fundamental
  judgement. It serves *raw* facts (including **raw** news headlines); all interpretation is downstream
  (analyst lexicon, forecaster FinBERT) per ADR-0002. *(DRIFT-002 decision D2; corrects the stale
  `mission.md` "finbert" claim.)*

## State & effects (`STA`)

- `PROV-STA-01` — The provider maintains a **durable, append-only historical price/fact store**
  (graph-resident, ADR-0001). This store is **load-bearing** (DRIFT-001 decision D1): downstream agents
  and backtests read deep history from it. It is a first-class owned responsibility — **not** a
  transparent side-cache.
- `PROV-STA-02` — Side effects are limited to: appending fact/regime records to the store, emitting
  the `market_data_degraded` event on degradation, and emitting metrics/faults. **Nothing else.**
- `PROV-STA-03` — It serves requested history **from the store**, hitting the external feed only to
  **fill or extend** missing ranges. A stored datum must equal what a fresh fetch would yield for the
  same as-of (the store never diverges from source-of-truth).
- `PROV-STA-04` — **Freshness law:** every stored datum carries its as-of / fetch-time; the provider
  **never serves a stale datum as fresh** — a stale or missing range is flagged in the quality record
  (`PROV-OUT-03`), never hidden, never fabricated.
- `PROV-STA-05` — **No carried decision state** between requests (the store holds *facts*, never
  decisions).

## Determinism & idempotency (`IDM`)

- `PROV-IDM-01` — Given the **same request and the same underlying external data**, the validated
  output (facts + quality classification) is **identical**. The feed is a non-deterministic input; the
  provider bounds it by **stamping fetch-time + source provenance** so the result is reproducible
  *given the recorded inputs*.
- `PROV-IDM-02` — **Re-processing is safe**: the same request re-served yields a fresh, independently
  valid record (no corruption, no duplicated meaning), distinguished by its own provenance/timestamp.

## Ordering & concurrency (`ORD`)

- `PROV-ORD-01` — Requests are **independent**; order is irrelevant; no request depends on a prior one.
- `PROV-ORD-02` — **Concurrency-safe**: no shared mutable decision state; concurrent requests each
  produce their own record.
- `PROV-ORD-03` — **Duplicate/late** requests are each served independently with no harm (per
  `PROV-IDM-02`).

## Failure, recovery & rollback (`FAIL`)

- `PROV-FAIL-01` — A failure to reach or parse a source is **contained at the boundary**: it degrades
  to an honest "degraded/unavailable" quality record (or a typed fault) — never a crash, never bad
  data passed as good.
- `PROV-FAIL-02` — **Partial failure** (some tickers/fields available, others not) → a **partial
  response** with the missing parts flagged; honesty is per-item.
- `PROV-FAIL-03` — **Recoverable**: a failed request leaves **no corrupt state** (append-only; a
  degraded record is itself a valid record). Retrying is safe.
- `PROV-FAIL-04` — **No rollback** is required or possible — effects are append-only; a superseding
  fresh fetch is the correction, not a mutation.
- `PROV-FAIL-05` — When the feed dependency is **unhealthy** (`DEP-FEED` red) the provider **fails
  loud** (degraded/fault); it does not fabricate or guess.

## Type alignment (`TYP`)

- `PROV-TYP-01` — It emits exactly the **response types its consumers' contracts expect** — no drift
  between what it produces and what the pipeline consumes.
- `PROV-TYP-02` — **Money/prices are exact** (integer minor units or decimals), never lossy floats
  where money is concerned; all units explicit.
- `PROV-TYP-03` — The contract is **versioned**; an unsupported request shape → typed rejection, never
  a guess.

## Security & privilege (`SEC`)

- `PROV-SEC-01` — **Not root/admin.** It runs at least privilege. Its *only* elevated authority is
  custody of market-data credentials — justified solely because it is the single data boundary. It
  holds **nothing else** (no broker creds, no model creds, no graph authority beyond its own labels).
- `PROV-SEC-02` — **Sole holder** of market-data API keys; injected, never hard-coded; **never**
  logged, returned, or embedded in any response or error.
- `PROV-SEC-03` — **Cannot escalate**: cannot grant itself capabilities, cannot widen its endpoint set
  at runtime, cannot write outside its labels.
- `PROV-SEC-04` — **Blast radius if compromised**: at worst it can poison inbound data or burn the
  data-API quota. It **cannot** place a trade, approve an order, move funds, or alter a decision —
  those authorities live in other sealed agents; downstream validation + the quality record bound the
  reach of any poison.
- `PROV-SEC-05` — **Confused-deputy guard**: it validates every request; no crafted request can make
  it fetch an arbitrary URL or exceed its declared endpoints/fields.
- `PROV-SEC-06` — **Egress restricted** to declared market-data endpoints only.
- `PROV-SEC-07` — **Authorization**: only callers permitted by the capability matrix may invoke it; it
  does not serve arbitrary senders.
- `PROV-SEC-08` — **Containment**: it is independently disableable/quarantinable; with it down the
  system degrades (no fresh data) but never corrupts.

## Dependencies (`DEP`)

- `PROV-DEP-01` — External market-data feed(s) → `DEP-FEED-*` green (else `PROV-FAIL-05`).
- `PROV-DEP-02` — Graph store (append records) → `DEP-POSTGRES-*` green.
- `PROV-DEP-03` — Message bus (receive request / send response) → `DEP-BUS-*` green.
- `PROV-DEP-04` — Clock/time source (fetch-time, staleness) → `DEP-CLOCK-*` green.
- `PROV-DEP-05` — Config/secrets (API keys) → `DEP-CONFIG-*` green.

## Observability & audit (`OBS`)

- `PROV-OBS-01` — Every served fact is **reconstructable from the graph** (provenance + quality
  record).
- `PROV-OBS-02` — It emits throughput/latency metrics and routes faults to the **central fault
  channel** with provenance.
- `PROV-OBS-03` — Degradation is **observable** (the quality record is queryable), never buried in a
  "successful-looking" empty response.

## Performance envelope (`PERF`)

- `PROV-PERF-01` — Every external call is bounded by an **explicit timeout** — no unbounded hangs.
- `PROV-PERF-02` — A request over *N* tickers completes within a stated budget; latency is dominated
  by the external feed and is surfaced in metrics.

## Capability declaration (`CAP`)

*What this agent needs from the runtime to perform its function. Describes interfaces, not products.
This section is the design-time source of truth; the EHLO payload sent to the master agent at
startup is derived from it. See `docs/decisions/0007-container-per-agent-master-bootstrap.md`.*

```json
{
  "messaging": {
    "subscribe": {
      "topics": ["market_data_requests", "regime_requests"],
      "operations": ["consume"],
      "delivery": "at_least_once"
    },
    "publish": {
      "topics": ["market_data_ready", "market_data_degraded"],
      "operations": ["produce"],
      "delivery": "at_least_once"
    },
    "schema_version": "1.0"
  },
  "graph_store": {
    "operations": ["read", "append"],
    "owns_labels": ["MarketSnapshot", "Regime", "Ticker", "BarrierHistory"],
    "access": "exclusive_write_own_labels"
  },
  "external_http": {
    "sources": 4,
    "protocol": "HTTPS_only",
    "operations": ["GET"],
    "auth": "api_key_per_source"
  },
  "secrets": {
    "keys": ["api_key_per_data_source"],
    "access": "read_at_startup",
    "min_privilege": true
  }
}
```

- **messaging** — consumes market-data and regime request events; publishes `market_data_ready`
  (claim-check graph ref, ADR-0005) and `market_data_degraded` (observer push).
- **graph_store** — append-write to its three owned labels; read to check historical coverage and
  staleness before deciding whether to fetch.
- **external_http** — four read-only HTTPS sources (primary OHLCV, validation/failover,
  fundamentals + news + benchmark, vendor sentiment). One API key per source. Provider is the
  **only** agent that may hold or use data-feed credentials (`PROV-SEC-01`, `PROV-SEC-02`).
- **secrets** — one API key injected per source at startup by the master agent; never stored
  beyond the process lifetime, never returned in any response or log.

## Parameters (`PARAM`)

*Every constant used in agent code — both env-overridable tunables and hard-coded values —
documented with schema, rationale, and `tunable`/`non-tunable` classification.
See `docs/decisions/0007-container-per-agent-master-bootstrap.md`.*

All tunable parameters are env-overridable via the `PROVIDER_` prefix and carry a `why=` rationale
in `settings.py`. **Tunable** = safe to adjust for operational experiments without altering
semantic contract. **Non-tunable** = structural; changing the value changes what the agent *means*.

**Regime policy defaults** (published to downstream as `Regime.defaults`):

| Name | Value | Type | Tunable | Rationale |
| --- | --- | --- | --- | --- |
| `base_min_confidence` | `0.60` | `float [0.0, 1.0]` | YES | Default downstream confidence floor from the reference policy. |
| `base_stop_loss_pct` | `0.05` | `float [0.0, 0.08]` | YES | Reference protective stop; bounded below the PRD maximum risk cap. |
| `base_take_profit_pct` | `0.10` | `float [0.01, 1.0]` | YES | Reference reward target paired with the default stop-loss policy. |
| `base_max_holding_days` | `10` | `int days [1, 60]` | YES | Short tactical holding window used until agent scorecards tune it. |

**Data validation thresholds:**

| Name | Value | Type | Tunable | Rationale |
| --- | --- | --- | --- | --- |
| `max_daily_move_sigma` | `8.0` | `float sigma [0.1, 20.0]` | YES | Exclude a ticker whose **newest** session's open-to-close move is extreme against that session's pooled cross-section (`PROV-OUT-09`); an older session is never re-judged. 8, not 4, since DRIFT-012 (legitimate movers). Reachable only on a session of more than 65 names (√(n−1), DRIFT-090). |
| `max_staleness_days` | `3` | `int days [0, 30]` | YES | Market data older than three sessions flagged as stale. |
| `max_quarterly_figure_age_days` | `270` | `int days [170, 400]` | YES | Oldest quarter a vendor fundamental may belong to (`PROV-OUT-10`). A quarter, 75 days to file the next and one late quarter make 255. |
| `max_annual_figure_age_days` | `550` | `int days [440, 800]` | YES | Oldest fiscal year a vendor fundamental may belong to (`PROV-OUT-10`). A year, 75 days to file the next and one late quarter make 530. |

**VIX regime thresholds:**

| Name | Value | Type | Tunable | Rationale |
| --- | --- | --- | --- | --- |
| `vix_risk_on_threshold` | `15.0` | `float [0.0, 100.0]` | YES | Low-volatility VIX level where risk-on regime applies. |
| `vix_risk_off_threshold` | `20.0` | `float [0.0, 100.0]` | YES | Elevated VIX level where new-risk posture should tighten. |
| `vix_high_threshold` | `25.0` | `float [0.0, 100.0]` | YES | High-volatility VIX level from the reference regime gate. |
| `vix_extreme_threshold` | `35.0` | `float [0.0, 150.0]` | YES | Extreme-volatility VIX level from the reference regime gate. |

**Request limits:**

| Name | Value | Type | Tunable | Rationale |
| --- | --- | --- | --- | --- |
| `finnhub_news_lookback_days` | `7` | `int days [1, 90]` | YES | Trailing window of company news to fetch; recent headlines only, not the full OHLCV lookback. |
| `max_news_per_ticker` | `20` | `int [1, 100]` | YES | Cap headlines per ticker so a noisy feed cannot dominate the downstream sentiment pillar. |
| `finnhub_request_budget_per_minute` | `55` | `int requests/minute [0, 600]` | YES | Pace per-ticker Finnhub calls just under the 60 req/min free-tier cap; `0` disables pacing for controlled proofs. |
| `finnhub_degraded_note_ticker_cap` | `5` | `int [1, 50]` | YES | Bound attributed feed-degradation notes while naming representative tickers. |
| `finnhub_earnings_lookahead_days` | `30` | `int days [1, 180]` | YES | Forward window scanned for each ticker's next earnings date. |
| `ingest_chunk_size` | `0` | `int tickers [0, 500]` | YES | Universe sub-batch size for paced ingest; `0` disables chunking (one single-shot batch). |
| `barrier_history_sessions` | `760` | `int sessions [252, 2520]` | YES | Daily bars kept per ticker in an `AnalystRun`'s `BarrierHistory` (`PROV-OUT-08`); the window is ⌈sessions × 365.25 ÷ 250⌉ + 14 calendar days (1,125 for 760). EXP-018's GARCH clears its bar at 756 bars, not at 203 (DL-241 D3/D10). |
| `ingest_chunk_delay_seconds` | `60.0` | `float seconds [0.0, 600.0]` | YES | Pause between ingest chunks so the aggregate per-minute call rate stays under the free-tier ceiling (Finnhub ~60/min, 4 calls/ticker). |

**Provider mode selectors (non-tunable — choose which provider workflow or feed runs):**

| Name | Value | Type | Tunable | Rationale |
| --- | --- | --- | --- | --- |
| `ingest_ohlcv_only` | `False` | `bool` | NO (mode selector) | DL-29 fast path; selects the OHLCV-only workflow and skips enrichment rather than tuning a value inside one workflow. |
| `alpaca_data_feed` | `"sip"` | `str` | NO (mode selector) | Selects the Alpaca market-data feed route/entitlement; not a value inside a validation or scoring formula. `"sip"` is the consolidated tape, so a bar's volume is every venue's (`PROV-OUT-07`); `"iex"` carried one venue's 1.55–6.49 % share (DL-233). |

**Network timeouts:**

| Name | Value | Type | Tunable | Rationale |
| --- | --- | --- | --- | --- |
| `finnhub_timeout` | `10` | `int seconds [1, 60]` | YES | Bound the Finnhub fundamentals HTTPS call so a slow feed cannot hang the run. |
| `fmp_timeout` | `15` | `int seconds [1, 60]` | YES | Bound the FMP EOD HTTPS call so a slow feed cannot hang the run. |
| `tiingo_timeout` | `15` | `int seconds [1, 60]` | YES | Bound the Tiingo EOD HTTPS call so a slow feed cannot hang the run. |
| `alphavantage_timeout` | `25` | `int seconds [1, 60]` | YES | Bound the Alpha Vantage sentiment call; AV is slower than other feeds at peak hours. |
| `alpaca_data_timeout` | `15` | `int seconds [1, 60]` | YES | Bound the Alpaca bars HTTPS call so a slow feed cannot hang the run. |

**Service base URLs (non-tunable — changing routes to a different service entirely):**

| Name | Value | Type | Tunable | Rationale |
| --- | --- | --- | --- | --- |
| `finnhub_base_url` | `https://finnhub.io/api/v1` | `str` | NO | Finnhub REST API v1 root; structural — changing connects to a different service. |
| `fmp_base_url` | `https://financialmodelingprep.com` | `str` | NO | FMP REST API root; structural — changing connects to a different service. |
| `tiingo_base_url` | `https://api.tiingo.com` | `str` | NO | Tiingo REST API root; structural — changing connects to a different service. |
| `alphavantage_base_url` | `https://www.alphavantage.co` | `str` | NO | Alpha Vantage REST API root; structural — changing connects to a different service. |
| `alpaca_data_base_url` | `https://data.alpaca.markets` | `str` | NO | Alpaca market-data REST root; structural — changing connects to a different service. |

**Credentials (non-tunable — declared by name only; every field is `repr=False` and its value arrives through the environment, never through this table):**

| Name | Value | Type | Tunable | Rationale |
| --- | --- | --- | --- | --- |
| `alpaca_api_key` | — | `str` | NO (secret) | Authenticates the Alpaca market-data (OHLCV bars) feed. |
| `alpaca_api_secret` | — | `str` | NO (secret) | Paired secret for `alpaca_api_key`. |
| `finnhub_api_key` | — | `str` | NO (secret) | Authenticates the Finnhub fundamentals, news and earnings feed. |
| `alphavantage_api_key` | — | `str` | NO (secret) | Authenticates the Alpha Vantage news-sentiment feed. |
| `fmp_api_key` | — | `str` | NO (secret) | Authenticates the FMP feed that supplies `^VIX` regime bars. |
| `tiingo_api_key` | — | `str` | NO (secret) | Tiingo EOD key (ADR-0006 fallback, DL-37 raw history); no runtime provider path reads it today. |
| `fred_api_key` | — | `str` | NO (secret) | Reserved for the deferred FRED feed (`PROV-IN-06`); nothing reads it today. |

## Divergence register

The master worklist is [`docs/laws/drift-register.md`](../../../docs/laws/drift-register.md). Provider
status:

- **DECIDED & applied** — DRIFT-001 (cache is load-bearing → `PROV-STA-01..04`), DRIFT-002 (sentiment
  is downstream → `PROV-NEV-08`; `mission.md` corrected), DRIFT-003 (FRED/EDGAR in-law deferred →
  `PROV-IN-06`), DRIFT-004 (regime policy inputs → `PROV-OUT-02`), DRIFT-005 (degraded event →
  `PROV-OUT-06`), DRIFT-067 (FMP `^VIX` regime freshness → `PROV-OUT-02`/`PROV-OUT-03`).
- **CORRECTED (S308)** — DRIFT-119 (`PROV-STA-04` never lets a stale datum pass as fresh, and the
  provider served vendor fundamentals up to 18 years old as the latest → new `PROV-OUT-10`).
- **CORRECTED (S243)** — DRIFT-088 (no clause said which bars the extreme-move guard judges; the
  PARAM row said "the requested window", so a real extreme day anywhere in it dropped a name → new
  `PROV-OUT-09`, newest session only; `PROV-OUT-08`'s "unchanged" → "shared"; the PARAM default cell
  read `4.0` while `settings.py` has held `8.0` since DRIFT-012).
- **CORRECTED (S243, planner)** — DRIFT-090 (a pooled z-score over *n* moves cannot exceed √(n−1), so
  at 8 σ the guard cannot fire on a session of 65 names or fewer, which is every barrier-history fetch;
  accepted, and `PROV-OUT-08` now says the barrier path leans on the daily request's guard, DL-247 D4).
- **CORRECTED (S251)**: DRIFT-082 (`PROV-TRG-01` said the provider acts *only* on a request
  event from its subscribed topic, while the fleet's provider pulls `RunRequest`s (DL-08) and
  `AnalystRun`s (`PROV-TRG-04`) from the graph. It now names all three recorded needs and is
  re-proven on the graph-pull path). DRIFT-084 (which price adjustment a bar carries, now raw, in
  `PROV-OUT-07`). DRIFT-040 (`PROV-OUT-04` narrowed to fetch time and the fallback flag; the
  serving vendor is work-queue 105). DRIFT-086's provider half (`PROV-TRG-02` states the poll's
  key-and-edge bound).
- **CORRECTED (S249)** — DRIFT-095 (no clause said which dates a run's ingest serves, and the code
  built every run's window from the clock, so a run the provider reached after its as-of read a
  shifted window, regime, news and earnings → new `PROV-TRG-05`).
- **CORRECTED (S238)** — DRIFT-080 (which volume a bar carries → new `PROV-OUT-07`; the
  `alpaca_data_feed` default moves `"iex"` → `"sip"`).
- **CORRECTED (S69)** — DRIFT-006 (`PROV-OUT-01`: benchmark added as `DataRequest.benchmark_ticker` +
  `MarketData.benchmark`; `taint=False` for clean candidate quality; analyst uses `market.benchmark`
  directly), DRIFT-007 (`PROV-SEC-07`: `caller_authorized` gate in all three buses; provider
  capability matrix enforced; `test_provider_reconcile.py` covers both).

## Changelog

- v0 — drafted in ideal-design mode (template stress-test).
- v0.1 — reconciled with PRD/mission via forced decisions D1–D3: cache **load-bearing**
  (`STA-01..04`, `IDN-03`); sentiment **downstream** (`NEV-08`); FRED/EDGAR **in-law, deferred**
  (`IN-06`); regime **policy inputs** (`OUT-02`) and **degraded event** (`OUT-06`) adopted. Still
  **DRAFT (in cycle, not locked)** — locks after the full test cycle (conventions §11).
- v0.2 — inter-agent comms model settled (ADR-0005, DRIFT-008): **synchronous RPC** confirmed.
  *(Reversed in v0.3.)*
- v0.3 — comms **re-decided after owner review** (ADR-0005 rewritten): **event-driven pub/sub over
  Azure Service Bus, claim-check**. `PROV-TRG-01` (consume a data-request event) and `PROV-OUT-01`
  (write to store → publish `ready: <ref>`) updated; the durable store (`STA-01..04`) is now also the
  **hand-off** medium (consumer reads it by ref), not only later-pickup. Remaining `OUT`/`IDM` clauses
  still phrased around a "response" — reconciled fully when the provider cycle resumes.
- v0.4 — `CAP` and `PARAM` sections added (ADR-0007, S53): runtime capability declaration (4
  interface categories: messaging, graph_store, external_http, secrets) and full parameter table
  (20 entries — 16 tunable, 4 non-tunable base URLs).
- **v1 — LOCKED (S69)**: full test cycle complete. DRIFT-006 corrected (benchmark as first-class
  `DataRequest` field; `taint=False` isolation). DRIFT-007 corrected (`caller_authorized` gate in all
  three buses + provider capability matrix). Citation pass complete across all provider test files;
  `test-plan.md` bound with 23 green clauses / 43 total. **This law is now the authoritative
  specification; copy template to other agents starting here.**
- **v1.1 — S187 parameter declaration reconciliation (2026-08-30).** Adds PARAM rows for
  `ingest_ohlcv_only` and `alpaca_data_feed` as `NO (mode selector)`, closing DRIFT-050. No clauses
  were added or proven; rollup counters deliberately do not move.
- **v1.2 — S213 FMP `^VIX` regime freshness correction (2026-09-18).** Sharpens
  `PROV-OUT-02`/`PROV-OUT-03` so regime context carries usable `^VIX`, its bar date, and freshness
  status; stale/missing `^VIX` becomes warning evidence with no run-halting incident ref. Closes
  DRIFT-067; no new clauses were declared.
- **v1.3 — DL-203 / work-queue item 33 (2026-09-23).** `PARAM` only: declares the 12 settings
  fields S187 left baselined — `alpaca_data_timeout`, `alpaca_data_base_url`,
  `finnhub_earnings_lookahead_days`, the two paced-ingest knobs, and seven credentials in a new
  table as `NO (secret)`, by name only, following the execution law's precedent. `fred_api_key` and
  `tiingo_api_key` are declared although no runtime provider path reads either; their rows say so
  rather than inventing a use. No clause moves.
- **v1.4 — S238 consolidated-tape volume (2026-09-28).** Adds `PROV-OUT-07`: a bar's volume is the
  consolidated tape's, a request stays inside its source's entitlement, and a refusal fails loud per
  `PROV-FAIL-01` with no empty success and no silent one-venue fallback. The book had been silent on
  which volume a bar carries while the fleet served IEX's 1.55–6.49 % share against a scanner floor
  written for the whole tape (DL-233, DRIFT-080). `PARAM`: `alpaca_data_feed` reads `"sip"`. One
  clause added and proven: 17 / 62 → 18 / 63.
- **v1.5 — S239 second follow-up / DL-241 D10 (2026-09-28, the planner's decision).** The provider
  writes the long daily history a barrier claim is fitted on: new `PROV-TRG-04` (an `AnalystRun` with a
  buy carrying both barriers and no `BarrierHistory` is a trigger) and `PROV-OUT-08` (one batched
  request through the unchanged fetch path, one `BarrierHistory` per run, dropped tickers named, a
  failed fetch still written as failed; D11: the deployed loop counts only a run created within 24 h); `PROV-IDN-03` and `CAP` own `BarrierHistory`
  (`contracts/provider.py` `owns_graph`, contract `0.7.0`); `PROV-TRG-02` reconciled with graph-pull
  (it said "no polling" while the provider has pulled `RunRequest`s since DL-08; a recorded data need
  is a request, a timer is not). `PARAM`: `barrier_history_sessions`. Two clauses added and proven:
  18 / 63 → 20 / 65. `PROV-TRG-01`'s "only a request event" is DRIFT-082.
- **v1.6 — S243 / DL-247 (2026-09-29).** The extreme-move guard judges each ticker's **newest
  session** only. Why: pooled over the whole window it dropped a name for one real extreme day
  anywhere in it (DL-245, measured: CHTR out of the scan universe on 41 of 78 runs for 2026-04-24,
  TXN and COP out of every barrier history for 2025-04-09), while a bad print only matters where it
  can reach a decision, on the newest bar. New `PROV-OUT-09` states the guard's scope (newest bar,
  that session's cross-section, a lagging ticker judged on its own newest session, fewer than two
  moves abstains, one guard for both paths) and its √(n−1) ceiling; `PROV-OUT-08` names that guard
  instead of calling it "unchanged". `PARAM`: `max_daily_move_sigma`'s default cell reconciled
  `4.0` → `8.0` (the code's value since DRIFT-012) and its rationale re-worded from "the requested
  window". No tunable, contract or vocabulary change. One clause added and proven: 20 / 65 → 21 / 66.
  DRIFT-088 corrected; DRIFT-090 (the ceiling) accepted by the planner before merge: `PROV-OUT-08`
  states that the barrier path leans on the daily request's guard (DL-247 D4). DRIFT-084 (the bars'
  price adjustment) was not in this sprint's amendment list and stays OPEN.
- **v1.7 — S249 / DL-256 (2026-10-01).** New `PROV-TRG-05`: an ingest a `RunRequest` triggers serves
  that run's as-of, whenever the provider reaches it (the window ends on it and starts the lookback
  before it, the coverage check counts up to it, the regime is read as of it, news and earnings are
  anchored on it); an unusable as-of (absent, not an exact ISO date, after today) is refused before
  any fetch; an ingest with no run serves today. Why: the book was silent and the code used the
  clock, so 8 of 21 non-scheduled runs live stored a window one day after their as-of, and a test run
  for 2026-09-30 read 202 bars a name where the scheduled run read 203 and bought a name it had
  rejected (DL-255, DRIFT-095). `contracts/provider.py` names the property
  (`RUN_REQUEST_REQUESTED_AT_PROP = "requested_at"`, value unchanged); no type, field, label,
  tunable or contract version moves. One clause added and proven: 21 / 66 → 22 / 67.
- **v1.8 — S251 / DL-259, DL-260 (2026-10-01).** Four clauses amended to say what the code already
  does; no behaviour, tunable, contract or vocabulary change. `PROV-TRG-01` (DRIFT-082): the
  provider acts on a recorded data need, which is a bus request, an unconsumed `RunRequest`, or an
  `AnalystRun`'s qualifying buys. It said only a subscribed-topic event, while the fleet has pulled
  `RunRequest`s since DL-08. It stays 🟩 and is now also proven with no bus event at all
  (`test_graph_pull_trigger.py`). `PROV-TRG-02` (DRIFT-086): the poll's key-and-edge bound (DL-246);
  ⬜ → 🟩. `PROV-OUT-07` (DRIFT-084): served bars are raw, because the request names no adjustment.
  `PROV-OUT-04` (DRIFT-040): narrowed to the `MarketSnapshot`'s fetch time and fallback flag, with
  the serving vendor and any transformation named as not recorded (work-queue 105); ⬜ → 🟩. No
  clause added: 22 / 67 → 24 / 67.

- **v1.9 — S255 / DL-269 (2026-10-07).** Amends and re-proves only `PROV-OUT-02`: the regime
  also carries the four VIX thresholds from the settings used to select its label. Default and moved
  threshold boundaries are pinned. No classification or policy change; no new clause: 24 / 67 unchanged.
- **v1.10 — S266 / DL-287 (2026-10-11).** Amends and re-proves only `PROV-OUT-08`:
  the barrier history's window ends on the run's as-of, read through its `ScanRun`'s
  `MarketData` lineage, whenever the provider reaches the run. Missing lineage keeps the
  fetch's UTC date; an absent or unparseable stored `window_end` fails before any fetch or
  history write. Why: the clock shifted a late run's history and claim beyond the bars its
  barriers came from (DRIFT-110). No new clause, contract, property or tunable; 24 / 67 unchanged.
- v1.11 — S286 / DL-310 (2026-10-21): the barrier history also holds every held name. `PROV-TRG-01`,
  `PROV-TRG-02` and `PROV-TRG-04` amended (a run triggers its history while the book holds a name,
  with or without a barrier buy; a run with no recommendation set never does); `PROV-OUT-08` amended
  (one request for the barrier buys, then each held name, once each; the guard's reach restated:
  fewer than 66 tickers cannot fire it). No new clause, contract or tunable; 24 / 67 unchanged.
- v1.12 — S308 / DL-348 (2026-12-20): `PROV-OUT-10` added and proven: a vendor fundamental is served
  only while the vendor's own history dates it as recent, and a withheld one is named on the quality
  record (DRIFT-119). `PROV-STA-04` re-proven for fundamentals. Two `PARAM` rows. No contract, graph
  property or event changed: 24 / 67 → 25 / 68.
