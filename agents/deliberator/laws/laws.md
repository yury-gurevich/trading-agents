# `Deliberator` -- Laws

**Prefix:** `DLIB` · **status:** LOCKED v1.21 · **Owner:** Yury Gurevich

> Adversarially review PM-approved orders with a bounded proponent/opponent debate
> and a manager verdict before execution, subtracting unsafe orders only when the
> recorded verdict says so.

Each clause has a stable ID (`DLIB-CAT-NN`). IDs are append-only (conventions §2).
A clause is green only when a functional test cites its ID (conventions §3). Tests
and status live in `test-plan.md`. S153 declares this capability from DL-80 and
ADR-0020; declaring is not proving, so every clause starts gray.

## Identity & Purpose (`IDN`)

+ **DLIB-IDN-01** -- The deliberator's single job is adversarial review of
  PM-approved live orders between portfolio management and execution.
+ **DLIB-IDN-02** -- The deliberator writes `DeliberationRun` as its owned graph
  label and may write shared substrate `LLMCall` audit nodes under ADR-0020.
+ **DLIB-IDN-03** -- The deliberator is one image with three bounded identities:
  `deliberator-manager`, `deliberator-proponent`, and `deliberator-opponent`.

## Inputs (`IN`)

+ **DLIB-IN-01** -- The manager accepts `PMRun` graph nodes carrying an
  `OrderIntentSet`.
+ **DLIB-IN-02** -- Peers accept `DebateTurnRequest` payloads only from
  `deliberator-manager`.
+ **DLIB-IN-03** -- The manager verdict path accepts `VerdictRequest` payloads
  only from `deliberator-manager`.
+ **DLIB-IN-04** -- Malformed input records a fault and never produces an
  execution-stage mutation.

## Triggers (`TRG`)

+ **DLIB-TRG-01** -- The manager is graph-pull: it processes `PMRun` nodes with
  no outgoing `DELIBERATED_BY` edge. Pending `PMRun`s are found **by key and edge alone**, with
  **props fetched only for those nodes**; only a candidate carrying `order_intent_set` is returned
  as review work. Completed deliberation transcripts are never read to discover pending work.
+ **DLIB-TRG-02** -- The proponent and opponent are served request/reply
  instances.
+ **DLIB-TRG-03** -- The deliberator never self-triggers and never polls external
  feeds.

## Outputs (`OUT`)

+ **DLIB-OUT-01** -- Each processed `PMRun` gets exactly one append-only
  `DeliberationRun` linked by `PMRun -DELIBERATED_BY-> DeliberationRun`.
+ **DLIB-OUT-02** -- Each `DeliberationRun` records verdicts, vetoed tickers
  containing only `overturn` verdicts, per-ticker debate turns, role models,
  narrative, and creation time. A role's model is the one its `LLMCall` rows in
  the run name for the identity that served it, several joined in sorted order;
  a role with no row names its resolved setting. `llm_switches` holds, for each
  of the run's `LLMCall` rows that names `llm_passed_over` (`DLIB-FAIL-05`), one
  line `<calling agent> switched to <model> (passed over <its lines joined by
  "; ">)`, each distinct line once, in row order; it is empty when none does.
+ **DLIB-OUT-03** -- Each LLM call writes a shared `LLMCall` with
  `calling_agent`, model, hashes, token counts, latency, and timestamp.
+ **DLIB-OUT-04** -- `overturn` verdicts may only subtract existing
  PM-approved orders; `revise` and `uphold` verdicts leave the order set
  unchanged.
+ **DLIB-OUT-05** -- Each LLM call records the provider stop reason as compact
  audit metadata without storing prompt or completion payload text.
+ **DLIB-OUT-06** -- Each defender and challenger turn records the guided
  reasoning its completion carried -- readings of named values, each with its
  meaning in this system and how it bears on the decision, and gaps, written
  before its argument -- exactly as the model wrote it, or records why that
  reasoning could not be read. A reasoning that cannot be read never fails the
  turn or the order.
+ **DLIB-OUT-07** -- Each debated order's record carries the decision and the
  evidence packet the roles were given.

+ **DLIB-OUT-08** -- When the analyst's record carries its score arithmetic, each debated order's
  evidence packet states it: the rule, this order's numbers and the regime rule, computed only from
  recorded values, and only when that rule reproduces the recorded confidence. Otherwise the packet
  says in one line why it is withheld.
+ **DLIB-OUT-09** -- The judge's champion prompt tells it to rule on what
  distinguishes this order: a design property true of every order cannot decide
  the ruling unless this order's own case relies on it. Its examples demonstrate
  each of `uphold`, `revise` and `overturn`.
+ **DLIB-OUT-10** -- Each debated order's evidence packet also states, each value
  with its unit: the order's decision ATR and position identity, with the meanings
  its contract gives them; the VIX reading's status and date, and the earnings
  calendar's horizon with the ticker's date in it; the latest broker book recorded
  for the run its market data belongs to (the account's figures when fresh, every
  holding, and whether the ticker is held); every other order the PM run approved
  and every ticker it rejected, by reason; and the ticker's fills the graph
  recorded as filled before the PM run, with their realised P&L. These lines come
  before the score arithmetic, and a fact that cannot be read is one line saying
  why.
+ **DLIB-OUT-11** -- Each debated order's evidence packet marks every
  source-owned value map with its owner (the analyst, the scanner or Finnhub)
  and, after the facts and before the score arithmetic, states once the meaning
  in this system of each key those maps show, every meaning pinned by a test to
  the code that computes or serves the value (`DLIB-NEV-09`). A key with no
  recorded meaning is listed with one line that says so. Only the lines that
  carry those maps are read, so a headline cannot add a key.

## Prohibitions (`NEV`)

+ **DLIB-NEV-01** -- Never originates an order.
+ **DLIB-NEV-02** -- Never resizes an order.
+ **DLIB-NEV-03** -- Never talks to the broker.
+ **DLIB-NEV-04** -- Never fetches market data directly.
+ **DLIB-NEV-05** -- Never imports another agent or `orchestration`.
+ **DLIB-NEV-06** -- Never hides a failed debate or peer call as a clean veto.
+ **DLIB-NEV-07** -- Never records an empty debate turn as transcript evidence.
+ **DLIB-NEV-08** -- Never renders a `PASSED` or `FAILED` verdict for a
  comparison no agent enforces. Every rendered debate-context verdict names the
  check and enforcing agent that produced it; descriptive evidence is rendered
  without a verdict.
+ **DLIB-NEV-09** -- Never tells a debate role how this system's code behaves
  unless a test pins that statement to the code it describes.

+ **DLIB-NEV-10** -- Never lets a library that builds or parses a role's prompt
  reach a model vendor except through the agent's own LLM client.
+ **DLIB-NEV-11** -- Never sends a vendor a model of another known vendor's
  family: building the role's client refuses it.

## State & Effects (`STA`)

+ **DLIB-STA-01** -- The manager is stateless between polls; graph state is the
  source of work truth.
+ **DLIB-STA-02** -- Graph effects are append-only and idempotent by PM run id.
+ **DLIB-STA-03** -- Peer instances write only their shared `LLMCall` audit node
  for a served turn.

## Determinism & Idempotency (`IDM`)

+ **DLIB-IDM-01** -- Re-processing an already-deliberated `PMRun` is a no-op.
+ **DLIB-IDM-02** -- LLM outputs are non-deterministic but bounded by role,
  model, max rounds, prompt hashes, response hashes, and timestamps.
+ **DLIB-IDM-03** -- Manager writes use the PM run id as the deliberation id.
+ **DLIB-IDM-04** -- A served debate-turn request is settled when the peer takes it,
  before the model is called, and a peer takes one request at a time. One delivery is therefore
  served at most once, however long the turn takes. A turn whose peer stops mid-call, or whose
  reply cannot be published, is not served again by the bus: its order fails open on the
  manager's wait (`DLIB-NEV-06`, `DLIB-OBS-03`), and a reply that could not be published is
  recorded as a `Fault`.

## Ordering & Concurrency (`ORD`)

+ **DLIB-ORD-01** -- Within an order, the manager asks defender then challenger
  each round, preserving the running transcript.
+ **DLIB-ORD-02** -- Independent `PMRun` nodes may be processed independently.
+ **DLIB-ORD-03** -- Duplicate peer replies are ignored by idempotent manager
  write semantics.

## Failure, Recovery & Rollback (`FAIL`)

+ **DLIB-FAIL-01** -- Any LLM, peer-call, or unreadable judge-ruling failure
  is fail-open for the affected order and records an uphold verdict with a
  failure rationale. An LLM request is failed only once `DLIB-FAIL-05` has no
  candidate left to send it to.
+ **DLIB-FAIL-02** -- A graph-write failure records a fault; no compensating
  delete is attempted.
+ **DLIB-FAIL-03** -- After a crash, the manager retries any `PMRun` that still
  lacks a `DELIBERATED_BY` edge.
+ **DLIB-FAIL-04** -- A provider-declared truncated or refused completion, or a
  judge response that cannot be read as one of the declared rulings, is a
  failed LLM call with its stop or parse reason named.
+ **DLIB-FAIL-05** -- A request a vendor answers with an HTTP error status (400
  to 599) is sent to the role's next handed-over candidate, and the process stays
  on that candidate for every later request; a request refused by a candidate the
  process has already left is sent to the one in use, so each candidate is tried
  at most once a request. A time-out, a dropped connection, a truncated
  completion or an unreadable reply moves nothing. Each attempt is its own
  `LLMCall` row, under its candidate's model; the row of an attempt made after a
  refusal names, under `llm_passed_over`, each `<vendor/model/effort>:
  http_<status>` that refused the request before it.

## Type Alignment (`TYP`)

+ **DLIB-TYP-01** -- Deliberator bus payloads carry, at minimum, the fields its own clauses
  require; the clause, not `contracts/deliberator.py`, is the authority on what must be present.
  `DebateProposition` carries `decision` and `context` (`DLIB-IN-02`/`DLIB-IN-03`).
  `DebateTurnRecord` carries `role`, `round`, `text` (`DLIB-OUT-02`/`DLIB-NEV-07`), `reasoning`,
  and `reasoning_error` (`DLIB-OUT-06`).
  `DebateTurnRequest` carries `request_id`, `proposition`, `role`, `round_number`, and
  `transcript` (`DLIB-IN-02`/`DLIB-ORD-01`). `DebateTurnReply` carries `request_id`, `turn`, and
  `llm_call_key` (`DLIB-OUT-03`/`DLIB-OBS-02`). `VerdictRequest` carries `request_id`,
  `proposition`, and `transcript` (`DLIB-IN-03`). `VerdictReply` carries `request_id`, `ruling`,
  `rationale`, and `llm_call_key` (`DLIB-OUT-01`/`DLIB-TYP-03`/`DLIB-OBS-02`).
+ **DLIB-TYP-02** -- PM input is validated as `contracts.portfolio_manager.OrderIntentSet`.
+ **DLIB-TYP-03** -- Verdict rulings are limited to `uphold`, `overturn`, or
  `revise`.

## Security & Privilege (`SEC`)

+ **DLIB-SEC-01** -- Holds only its scoped graph, bus, and LLM credentials.
+ **DLIB-SEC-02** -- The Anthropic API key is never logged, stored in graph props,
  or returned in bus responses.
+ **DLIB-SEC-03** -- Peer capabilities accept only `deliberator-manager`.
+ **DLIB-SEC-04** -- Revoking the deliberator must leave trading fail-open rather
  than broker-blocked.

## Dependencies (`DEP`)

+ **DLIB-DEP-01** -- `DEP-POSTGRES` for reading PM lineage, the run's broker
  book and the debated ticker's fills, and writing audit graph nodes.
+ **DLIB-DEP-02** -- `DEP-BUS` for manager-to-peer request/reply.
+ **DLIB-DEP-03** -- `DEP-LLM` for external model calls and fail-open behaviour.
+ **DLIB-DEP-04** -- `DEP-CONFIG` for role, round, model, and credential settings.
+ **DLIB-DEP-05** -- Each role runs on the vendor, model and effort its settings
  hold after activation, so the ones the master handed it (DL-289), its
  fallbacks included, and never the values read before. An empty effort sends
  the vendor none.

## Observability & Audit (`OBS`)

+ **DLIB-OBS-01** -- The debate narrative and transcript are reconstructable from
  `DeliberationRun` alone.
+ **DLIB-OBS-02** -- LLM spend is attributable per calling agent through
  `LLMCall.calling_agent`.
+ **DLIB-OBS-03** -- Fail-open outcomes are visible in the recorded rationale.
+ **DLIB-OBS-04** -- Each `DeliberationRun` records the per-run count of
  orphaned peer replies observed while processing that `PMRun`.
+ **DLIB-OBS-05** -- Each `LLMCall` records the token counts the provider itself
  reported, and declares on the row whether those counts are vendor-measured or
  locally estimated. A completion the provider declared truncated or refused is
  still counted, because it was still generated and still billed.
+ **DLIB-OBS-06** -- Deliberation requests offer each role's frozen system prompt
  to the provider's prompt cache, and each `LLMCall` records the cached input
  tokens actually read and written, so a claimed discount is falsifiable.

+ **DLIB-OBS-07** -- Each `LLMCall` records a digest identifying the code that
  rendered its prompt, so whether a stored prompt hash is comparable to the
  current renderer is answerable without replaying the call. A call whose
  renderer was not recorded reads as unknown, never as the current one.
+ **DLIB-OBS-08** -- Every completion is its own `LLMCall` row. A completion under
  a request id that already has a row is recorded under that row's key with a `:repeat-N`
  suffix, N from 1. No row is overwritten, merged or left out.

## Performance Envelope (`PERF`)

+ **DLIB-PERF-01** -- `max_rounds` bounds peer turns before execution.
+ **DLIB-PERF-02** -- Peer wait time is bounded by `request_timeout_seconds`.

## Capability Declaration (`CAP`)

```json
{
  "graph": {
    "operations": ["append_write", "read"],
    "labels_owned": ["DeliberationRun"],
    "labels_shared": ["LLMCall"],
    "labels_read": ["PMRun"]
  },
  "messaging": {
    "operations": ["request", "serve"],
    "peers": ["deliberator-manager", "deliberator-proponent", "deliberator-opponent"]
  },
  "llm": {
    "operations": ["complete"],
    "audit_label": "LLMCall"
  }
}
```

## Parameters (`PARAM`)

| Name | Value | Type | Tunable | Rationale |
| --- | --- | --- | --- | --- |
| `role` | `manager` | enum | YES | Selects one of the three image identities |
| `instance_name` | empty | string | YES | Allows an explicit fleet app identity |
| `max_rounds` | `2` | int >= 1 <= 5 | YES | More than one live round while bounded |
| `llm_provider` | `anthropic` | string | YES | The vendor the role's first candidate is on; the master hands it over at activation, and a move to a fallback is recorded on the `LLMCall` row, so which model reviewed an order stays answerable (DL-289) |
| `llm_fallbacks` | empty | string | YES | The later candidates the master handed over, `vendor/model/effort` joined by commas; a vendor's error answer moves the process to the next (`DLIB-FAIL-05`); empty means none |
| `defender_model` | empty | string | YES | Proponent role model; empty resolves the provider default |
| `challenger_model` | empty | string | YES | Opponent role model; empty resolves the provider default |
| `judge_model` | empty | string | YES | Manager verdict model; empty resolves the provider default |
| `effort` | `""` | enum or empty | YES | Reasoning effort for deliberation calls; empty sends none (Anthropic's client uses max, OpenAI the vendor default), because a fixed default is refused by some vendor (gpt-5.5 answers HTTP 400 to max); the master hands each role its candidate's effort at activation (DL-289) |
| `max_tokens` | `16384` | int >= 64 <= 16384 | YES | Per-call response cap; S246 raised it for the guided readings written before each debater's argument (challenger max 3,026 output tokens before them, DL-252 D8); on gpt-5.5 reasoning counts against the cap, a defender reached 7,738 tokens in production and 11,556 in the typed turn, and the unused cap costs nothing (DL-274 D1) |
| `request_timeout_seconds` | `30.0` | float >= 1 <= 300 | YES | Bounds peer RPC wait; a turn at the cap can take about 190 seconds at the slowest measured output rate on gpt-5.5 (DL-274 D3) |
| `debate_concurrency` | `4` | int >= 1 <= 25 | YES | Manager fan-out over independent PM-approved orders, bounded by the vendor rate limit because each concurrent order holds one in-flight completion per peer role |
| `poll_interval_seconds` | `60` | int >= 1 <= 300 | YES | Bounds manager idle polling |
| `proponent_identity` | `deliberator-proponent` | string | YES | Manager peer target |
| `opponent_identity` | `deliberator-opponent` | string | YES | Manager peer target |

## Divergence Register

| ID | Law says | Code / contract says | Decision |
| --- | --- | --- | --- |
| -- | -- | -- | no known drift |

## Changelog

+ v1 -- S153 created from `docs/laws/_TEMPLATE.md`, declaring the DL-80/ADR-0020
  deliberator capability. All clauses start gray.
+ v1.1 -- S189 adds stop-reason audit evidence and forbids truncated, refused,
  or empty debate completions from entering the transcript as clean answers.
+ v1.2 -- S194 adds recorded per-run orphaned peer reply counts to
  `DeliberationRun`, so late reply evidence is queryable from the graph.
+ v1.3 -- S172 declares `debate_concurrency`, the manager's fan-out over
  independent PM-approved orders. PARAM row only: no new clause, because the
  existing DLIB-ORD clauses already govern per-order record order, and S172
  proves them under concurrency rather than changing what they promise.
+ v1.4 -- S199 adds `DLIB-OBS-05` (an `LLMCall` carries the provider's own token
  counts and says whether they are measured or estimated) and `DLIB-OBS-06` (the
  frozen role prompt is offered to the prompt cache and the cached tokens are
  recorded). Both close work-queue item 43, where the ledger wrote *word* counts
  excluding the system prompt and every published cost figure was derived from
  them. `DLIB-OBS-02` stays **gray**: it promises per-calling-agent spend
  attribution, and S199 corrects the *numbers* that clause would be read
  through without adding a functional deliberator test that proves the
  attribution itself. Correcting an input is not proving the claim.
+ v1.5 -- S200 adds `DLIB-OBS-07`: each `LLMCall` records a digest of the code
  that rendered its prompt, closing work-queue item 44 -- 62 of 285 stored turns
  replay to their hash (re-measured 2026-09-13), and nothing distinguished "the
  model wandered" from "the renderer changed" without replaying every row. The
  same sprint hashes the **system** prompt alongside the user prompt, which
  **CORRECTS DRIFT-056** by the route that row named (hash it, rather than narrow
  the clause) -- so `DLIB-IDM-02` moves gray to green, proven by a test asserting
  **every** bound it names, not just the repaired half, exactly as DRIFT-056
  demanded. `DLIB-OUT-03` drops the word *rough* from "rough token counts": S199
  made that word false the day it merged, and a clause describing the code as it
  was a day ago is drift (DRIFT-057).
+ v1.6 -- S205 rewrites `DLIB-TYP-01` from a file-as-oracle contract assertion into explicit
  required fields for debate proposition, turn, request, reply, and verdict payloads. No contract
  shape changes.
+ v1.7 -- S206 adds `DLIB-NEV-08`: rendered debate-context verdicts must name
  the check and enforcing agent that produced them, and descriptive stop-target
  evidence must not be rendered as a gate verdict.
+ v1.8 -- S214 narrows `vetoed_tickers` and order subtraction to `overturn`
  verdicts only. `revise` remains recorded but no longer blocks an order, and
  unreadable judge answers route through the existing loud fail-open path rather
  than borrowing the `revise` ruling. Proves `DLIB-OUT-04` and corrects
  DRIFT-066 without changing the `contracts/deliberator.py` ruling vocabulary.
+ v1.9 -- DL-203 / work-queue item 33 declares `llm_provider`, the vendor
  selector the role-model rows already resolve their defaults against. PARAM
  row only; no clause moves.
+ v1.10 -- S245 (DL-251) adds `DLIB-NEV-09`: a statement a role prompt makes
  about how this system's code behaves needs a test that pins it to that code.
  The book had never governed whether the prompts' facts were true, and one was
  false when S121 promoted it: the challenger and judge were told the staleness
  gate counts calendar days, which it has not done since S87, and the challenger
  was told to argue it (DRIFT-092). S245 removes that fact and the stale
  name-correlation example, rebuilds the champions byte for byte from pack-side
  sources, and pins the four surviving distinctions, their worked examples and
  the parameter names the prompts cite. One clause added and proven.
+ v1.11 -- S246 (DL-252) records how each debater read the evidence before it
  argued. The defender and challenger turns become DSPy `ChainOfThought` turns
  with a typed reasoning (readings, then gaps, then the argument), rendered and
  parsed by the runtime byte for byte as DSPy 3.3.1 does, without importing it,
  except that malformed JSON is refused by name rather than repaired. Amends
  `DLIB-TYP-01` (`DebateTurnRecord` also carries `reasoning` and
  `reasoning_error`) and adds `DLIB-OUT-06` (each debater turn records its
  guided reasoning exactly as written, or why it could not be read, and an
  unreadable one never fails the turn or the order) and `DLIB-OUT-07` (each
  debated order's record carries its decision and evidence packet, stored once
  per order). The `max_tokens` `PARAM` row follows its new default, 8,192, the
  tunable's own ceiling. The judge's prompt, message and parse are unchanged.
  Two clauses added and proven; `DLIB-TYP-01` stays proven with its
  required-fields test widened.
+ v1.12 -- S252 / DL-261 (2026-10-02). `DLIB-TRG-01` states the pending PM-run payload
  bound: key and edge alone, candidate props only, then the existing order-property filter.
  Why: the idle finder downloaded completed `DeliberationRun` transcripts through per-run walks.
  The payload case and orderless-candidate test prove the bound; existing manager tests prove the
  graph trigger. `TRG-01` moves gray to green, 26 / 59 -> 27 / 59; no other clause changes.

+ v1.13 -- S254 / ADR-0032 (2026-10-07). Adds and proves `DLIB-NEV-10`:
  prompt libraries reach model vendors only through the agent's own LLM client.
  Defender and challenger turns now execute DSPy through that client; their
  transmitted text and recorded outcomes are unchanged. One clause added and
  proven, 27 / 59 -> 28 / 60; no other clause changes.

+ v1.14 -- S255 / DL-269 (2026-10-07). Adds and proves `DLIB-OUT-08`: arithmetic from recorded
  settings is appended only after unrounded confidence and technical-score reproduction, otherwise
  one first-failure reason is appended. Old records add nothing. `DLIB-NEV-09` is obeyed, not amended,
  with source pins including the planner's corrected scale clause (DL-270 / DRIFT-103). One clause
  added and proven: 28 / 60 -> 29 / 61.
+ v1.15 -- S256 / DL-272 (2026-10-08). Adds `DLIB-IDM-04` (settle a served
  request before model work, one per pass; lost replies fault without redelivery) and
  `DLIB-OBS-08` (every completion is a separate append-only row, including repeated
  request ids). The old after-reply settlement let expired locks crash peers and hid
  their second paid completion. No other clause changes.
+ v1.16 -- S257 / DL-274 (2026-10-08). PARAM-only: `max_tokens` defaults to
  16,384 with the same ceiling, below Anthropic's 21,333 non-streaming limit;
  `request_timeout_seconds` may reach 300, still defaulting to 30. Measured
  gpt-5.5 reasoning needs the cap and can take about 190 seconds at it. No clause changes.
+ v1.17 -- S276 / DL-289 (2026-10-15). Adds and proves `DLIB-DEP-05` (a role
  runs on what the master handed it at activation) and `DLIB-NEV-11` (no model
  of another vendor's family is sent); amends and proves `DLIB-OUT-02` (role
  models are the ones that answered). PARAM: `effort` defaults to empty.
+ v1.18 -- S277 / DL-289 P3 (2026-10-15). Adds `DLIB-FAIL-05` (a request a
  vendor refuses is sent to the role's next handed-over candidate, and the
  process stays there); amends `DLIB-FAIL-01` (an LLM request fails only with no
  candidate left), `DLIB-OUT-02` (`llm_switches`) and `DLIB-DEP-05` (the
  fallbacks are handed over too). PARAM: `llm_fallbacks` added, `llm_provider`
  reworded.
+ v1.19 -- S291 / DL-326 (2026-11-22). Adds and proves `DLIB-OUT-09`. The packet
  stops rendering the disclosure-only reward-to-risk ratio as a passed gate, which
  `DLIB-NEV-08` forbade and its test could not see (DRIFT-118). One clause added
  and proven: 35 / 66 -> 36 / 67.
+ v1.20 -- S303 / DL-340 (2026-12-06). Adds and proves `DLIB-OUT-10`: the packet
  states the facts computed before the debate and withheld until now (work-queue
  98, DL-250 amendments 3 and 4): the book, the batch, the ticker's past fills,
  the order's ATR and position identity, the VIX reading's status and the earnings
  horizon. The boundary line that said the packet holds none of them is replaced.
  `DLIB-DEP-01`'s text names the two new reads (still unproven). The barrier
  forecast stays out (work-queue 99). One clause added and proven: 36 / 67 ->
  37 / 68.
+ v1.21 -- S305 / DL-342 (2026-12-08). Adds and proves `DLIB-OUT-11`: the packet
  states the meaning of every source-owned key it shows (work-queue 97 (c), DL-250
  step 3): the 59 analyst keys, the scanner's 5 and Finnhub's 11 measured in the
  49 stored live packets, each pinned by a test to the analyst, scanner or
  provider code (`DLIB-NEV-09`). The maps name their owner where they said
  `units-scope-unknown`, and the boundary line says where the meanings are. One
  clause added and proven: 37 / 68 -> 38 / 69.
