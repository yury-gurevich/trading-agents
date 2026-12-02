# `Surfaces` — Laws

**Prefix:** `SRF` · **status:** LOCKED v1.10 · **Owner:** Yury Gurevich

> Project graph-backed operating evidence to the human and route only bounded, audited operator intents.

Each clause below has a stable ID (`SRF-CAT-NN`). IDs are append-only (conventions §2). A clause is
green only when a functional test cites its ID (conventions §3). Tests + status live in
`test-plan.md`.

## Identity & purpose (`IDN`)

- **SRF-IDN-01** — Surfaces are the operator's product interface over stored evidence: CLI, MCP
  tools, dashboard routes, dashboard chat, and static dashboard assets. They explain and route
  bounded operator intent; they do not make trading decisions.
- **SRF-IDN-02** — Surfaces are read-only over trading facts except for named operator-intent write
  paths: dashboard hold answers, command audit/intents/LLM call audit, and supervisor-routed
  approvals, resumes, run commands, and stage promotions.

## Inputs (`IN`)

- **SRF-IN-01** — Run-scoped dashboard routes require an existing run id. Unknown runs return a clear
  404 instead of projecting another run.
- **SRF-IN-02** — Dashboard hold answers require POST, valid JSON object shape, a legal answer, and
  a live unanswered hold for the named run before appending a shared `RunHoldAnswer`.
- **SRF-IN-03** — Dashboard chat accepts only JSON requests with string message/run id fields and a
  boolean confirmation flag; unbound chat reports disconnection and malformed requests fail closed.
- **SRF-IN-04** — MCP tools accept only their declared tool names and argument shapes. Unknown tools
  and invalid argument types return plain errors rather than dispatching.

## Triggers (`TRG`)

- **SRF-TRG-01** — Dashboard GET routes and CLI read commands project evidence only on request.
  Dashboard POST routes are limited to chat and hold-answer handling.
- **SRF-TRG-02** — MCP requests are limited to the registered tool catalogue: `command`, `status`,
  `runs`, `incidents`, `explain`, `performance`, and `scorecard`.

## Outputs (`OUT`)

- **SRF-OUT-01** — The selected run scopes contextual dashboard panels and log windows. If a run is
  unknown, the route says so or falls back with an explicit `scope="latest"` marker where that is the
  documented log behaviour.
- **SRF-OUT-02** — "Open incidents" has one definition across surfaces and health: the same live
  incident predicate the supervisor health count uses.
- **SRF-OUT-03** — Dashboard chat answers that the operator model composes are grounded in the
  selected run and record auditable `CommandAudit`, `LLMCall`, and `Intent` facts for priced/operator
  review. The four deterministic **quick asks** (`system status`, `open incidents`, `vs the market`,
  `running unattended`) are graph reads. They make no model call and write none of those facts.
  `status`, `incidents` and `scorecard` are not scoped by the selected run (`performance` is,
  `SRF-OUT-07`). *(DRIFT-078; was: every chat answer.)*
- **SRF-OUT-04** — Operator-facing dashboard time labels are Melbourne local time in 24-hour format;
  the page receives `Australia/Melbourne` as its rendering zone.
- **SRF-OUT-05** — Operator-facing dashboard text and API display strings do not expose sprint ids,
  design-log ids, drift ids, or law ids as product language.
- **SRF-OUT-06** — The dashboard must not present an unwired control as active. Hold-answer controls
  appear only for active unanswered holds, and chat/resume assets carry the wired state expected by
  the route tests.
- **SRF-OUT-07** — The book-against-the-market vital and the `performance` answer print the
  reporter's stored scoreboard (`Snapshot.metrics["performance"]`, found through the run chain) for
  the selected run, or the latest run when none is named. They round and colour it and compute no
  return of their own. A run without a usable scoreboard reads unavailable and shows no number, never
  zero. The answer is a graph read: no agent request and no model call.
- **SRF-OUT-08** — The unattended vital and the `scorecard` answer report, over the configured window
  of scheduled sessions, G1 (the share whose run completed: `PASS` or `NO_TRADE`), G3 (the share of
  healthy sessions on which a human acted, deploys aside, with the share counting deploys beside it),
  and two clocks counted back from the latest session: *unattended* (complete, no human action but
  deploys) and *untouched* (complete, nothing human at all). When every session in the window holds, the
  clocks read earlier sessions too, up to `scorecard_clock_sessions`; G1 and G3 never do. Every number
  comes from graph facts. Each session's verdict is the acceptance gate's, never the surface's: the
  stored `brief_verdict` unless it is `UNPROVEN` (orders the broker had not yet resolved), else
  `accept_run`, whose settled words are judged at most once per process; an `UNPROVEN` word goes back to
  the gate on every read until it settles; a session with no `RunRequest` is `MISSED`. A reading
  intent (`status`, `explain`) or an explain call is never counted as an intervention, and the kinds the
  graph cannot see are listed with every answer. The window is dates: the selected run does not scope
  it, and `SRF-OUT-01` does not cover it. An empty window or an unreadable graph reads unavailable and
  shows no number. They make no model call and no agent request.
- **SRF-OUT-09** — The selected run's book panel (`/api/runs/{run}/book`, DL-311) shows the book on
  the run's session (its `RunRequest`'s `requested_at`) as the daily brief reads it: the brief's own
  book lines, then one row per held name with its ticker and quantity and, from its held claim, the
  close, stop and target in cents, whether the close is past the target, the three chances and the
  gain at the close. Names with a claim lead, ordered by their chance of the stop first, highest
  first and ties by ticker; a name with none follows, showing its ticker, its quantity and that it
  has no forecast. A run whose session is not a date, or with nothing held, shows no row. The panel
  reads only; it writes nothing and offers no control.
- **SRF-OUT-10** — The fleet panel's cron stage (DL-334) shows the dispatcher job's execution as
  Azure reports it and then, when the graph holds `DispatchFire` records for the run, how many
  fires the run had; the first fire that placed it, by its own action or the action an answer led
  to, or when none did the first that held it, at its start in the operator's zone (`SRF-OUT-04`);
  and how many fires failed. A failed fire turns a stage that did its job to needs-attention, and
  never hides a failed execution; when Azure cannot be read, a fire that placed the run shows the
  stage did its job. A run with no record reads as it did before, and a start that cannot be read
  is left out. The stage reads only.

## Prohibitions (`NEV`)

- **SRF-NEV-01** — Any surface action with broker or run-placement consequences requires explicit
  confirmation before dispatch. Resume controls must spell out the broker consequence before the
  confirmed dispatch.
- **SRF-NEV-02** — Surfaces never use internal project vocabulary as a headline or operator action
  label. Raw tags may appear only as evidence data in detail views.
- **SRF-NEV-03** — Surfaces never dispatch an unknown or unbounded command tool.

## State & effects (`STA`)

- **SRF-STA-01** — Surface writes are audited operator-intent facts or shared answer facts: dashboard
  hold answers write `RunHoldAnswer`; chat writes audit/intent/LLM evidence; confirmed supervisor
  dispatches may write the downstream facts their bounded intent owns.
- **SRF-STA-02** — Repeated chat turns append fresh audit, LLM, and intent facts; they do not mutate
  prior operator evidence.

## Determinism & idempotency (`IDM`)

- **SRF-IDM-01** — Repeating the same chat message appends a new priced exchange with a distinct
  audit id, preserving an auditable sequence rather than overwriting history.

## Ordering & concurrency (`ORD`)

- **SRF-ORD-01** — Run lists render newest requested run first.
- **SRF-ORD-02** — Resolution views derive from matching `FlagResolution` facts, so append-only flag
  records do not remain pending after an approved answer.

## Failure, recovery & rollback (`FAIL`)

- **SRF-FAIL-01** — Optional Azure, log, cost, or image evidence failures degrade the relevant
  projection while keeping dashboard routes HTTP-successful and explicit about unavailable evidence.
- **SRF-FAIL-02** — Chat, MCP, and operator-tool errors reach the operator in plain words, not raw
  SDK JSON or traceback-shaped internals.

## Type alignment (`TYP`)

- **SRF-TYP-01** — MCP and dashboard chat tool families are bounded to the declared catalogue and
  return JSON-serialisable dictionaries.
- **SRF-TYP-02** — Dashboard API routes return JSON payloads for known routes, 404 for unknown
  routes/runs, and 405 for unsupported methods.

## Security & privilege (`SEC`)

- **SRF-SEC-01** — Surfaces hold no broker authority. Broker-affecting consequences can only be
  reached through the bounded operator/supervisor command path and its confirmation gate.
- **SRF-SEC-02** — Surface adapters sanitise external read errors before returning them to MCP,
  dashboard, or CLI callers.

## Dependencies (`DEP`)

- **SRF-DEP-01** — Surfaces depend on the graph store for operating evidence, optional Azure/GitHub
  readers for infrastructure/deploy evidence, the message bus for operator/supervisor/reporter
  requests, and an optional dashboard chat LLM client.
- **SRF-DEP-02** — The dashboard remains useful when optional Azure/GitHub readers or chat binding
  are absent: read routes degrade, and chat reports disconnected.
- **SRF-DEP-03** — Dashboard chat uses the LLM provider declared in operator settings and no
  other. A missing key for that provider, an unknown provider, or its adapter's configuration
  failure, or an explicit model belonging to another provider's family leaves chat disconnected.
  For a model-family mismatch the dashboard's start-up output names that cause.
- **SRF-DEP-04** — The GitHub reader counts a successful image-build run as evidence that a tag
  was published only when one of the run's logs names the master image under that tag as a
  complete tag (`trading-agents-master:<tag>`; a longer tag that begins with it proves nothing).
  **Every attempt of the run is evidence**: the latest attempt's log archive is read first, then
  each earlier attempt's, newest first, until one names the tag, because after a re-run the run's
  own archive holds the re-run jobs alone. With a commit given, a run counts only when that
  commit is on `main`'s history, and a run that does not count is not read. An archive, a
  comparison or an attempt count that cannot be read is an error, never an absent tag; a row
  that names no attempt count has had one attempt. *(DRIFT-111, S267, DL-288.)*

## Observability & audit (`OBS`)

- **SRF-OBS-01** — Confirmed surface actions are reconstructable through graph facts or supervisor
  dispatch results: hold answers, flag approvals, resumes, run commands, and chat turns carry durable
  evidence.
- **SRF-OBS-02** — The context bundle contains per-container logs and image evidence when available,
  and names unavailable or partial evidence without inventing it.

## Performance envelope (`PERF`)

- **SRF-PERF-01** — Log and bundle reads are bounded by dashboard settings (`log_tail_default`,
  `log_tail_max`, `bundle_log_tail`) and invalid tail inputs fall back to the documented default.
- **SRF-PERF-02** — Dashboard projection, fleet, cost, self-heal, GitHub, and Azure reads are bounded
  by their declared timeout/cache settings.

## Capability declaration (`CAP`)

```json
{
  "graph": {
    "operations": ["read", "append_write_for_operator_intent"],
    "access": "read-mostly"
  },
  "messaging": {
    "operations": ["request"],
    "targets": ["operator", "supervisor", "reporter"]
  },
  "external_reads": {
    "operations": ["read"],
    "systems": ["Azure Resource Manager", "Log Analytics", "GitHub Actions"]
  },
  "llm": {
    "operations": ["complete"],
    "scope": "dashboard chat only, optional"
  }
}
```

## Parameters (`PARAM`)

| Name | Value | Type | Tunable | Rationale |
| --- | --- | --- | --- | --- |
| `azure_subscription_id` | `""` | `str` | YES | ARM subscription containing the standing trading fleet. |
| `azure_resource_group` | `"trading-agents"` | `str` | YES | Resource group used as the bounded dashboard read scope. |
| `azure_workspace_id` | `""` | `str` | YES | Log Analytics workspace queried for per-container evidence. |
| `azure_environment_name` | `"trading-agents-env"` | `str` | YES | Container Apps environment label rendered in Section I. |
| `azure_job_name` | `"dispatcher-cron"` | `str` | YES | Scheduled dispatcher job that starts each graph-pull run. |
| `azure_timeout_seconds` | `20.0` | `float > 0 <= 60` | YES | Bound every Azure REST read so the dashboard still degrades promptly. |
| `azure_credential_mode` | `"auto"` | `Literal["auto","default","cli","service_principal"]` | YES | Allow a read-only local operator to select the Azure CLI credential when the existing service principal lacks dashboard Reader roles. |
| `fleet_cache_ttl_seconds` | `30.0` | `float >= 0 <= 300` | YES | Avoid repeating replica reads during one page refresh. |
| `cost_cache_ttl_seconds` | `300.0` | `float >= 0 <= 3600` | YES | Cost Management is slow and should not be hit on every panel refresh. |
| `projection_cache_ttl_seconds` | `5.0` | `float >= 0 <= 30` | YES | Collapse rapid repeated graph projections while keeping the verdict seconds-fresh. |
| `self_heal_refetch_seconds` | `90.0` | `float > 0 <= 600` | YES | Back off transient dashboard self-heal refetches to reduce repeated read egress. |
| `github_repository` | `"yury-gurevich/trading-agents"` | `str` | YES | Repository whose main image-build workflow defines deploy currency. |
| `github_image_workflow` | `"build-images.yml"` | `str` | YES | Workflow that publishes the main fleet images compared with DeployRecord. |
| `github_timeout_seconds` | `10.0` | `float > 0 <= 30` | YES | Bound the single read-only GitHub build lookup. |
| `log_tail_default` | `200` | `int >= 1 <= 1000` | YES | Match the operator-requested useful default log excerpt. |
| `log_tail_max` | `500` | `int >= 1 <= 5000` | YES | Keep interactive Log Analytics reads and responses bounded. |
| `bundle_log_tail` | `40` | `int >= 1 <= 500` | YES | Give the repair bundle useful evidence without multiplying its size. |
| `master_window_start_utc` | `"22:00"` | `str` | YES | Matches `$MasterScaleStart` in `infra/deploy-agents.ps1` and is test-pinned. |
| `agent_window_start_utc` | `"22:30"` | `str` | YES | Matches `$AgentScaleStart` in `infra/deploy-agents.ps1` and is test-pinned. |
| `window_end_utc` | `"23:30"` | `str` | YES | Matches `$ScaleEnd` in `infra/deploy-agents.ps1` and is test-pinned. |
| `window_days_utc` | `"1-5"` | `str` | YES | The weekday field of the three scale windows in `infra/deploy-agents.ps1`, read as cron reads it, and is test-pinned. |
| `dispatcher_fire_utc` | `"22:30"` | `str` | YES | The dispatcher's first placing tick, `_ACTION_START`, and is test-pinned. The scorecard places a session whose `requested_at` is a bare date at this tick (DL-235). |
| `operator_timezone` | `"Australia/Melbourne"` | `str` | YES | The operator reads their own local 24-hour time, never UTC. |
| `readiness_failure_max_age_minutes` | `1440` | `int >= 10 <= 2880` | YES | Keep a failed fleet check visible until the next one replaces it. |
| `performance_behind_threshold_pts` | `1.0` | `float >= 0.1 <= 10` | YES | The vs-market vital turns red this far behind exposure-matched SPY: an assumed display line until the replay gives it a basis. |
| `scorecard_window_days` | `30` | `int >= 1 <= 90` | YES | PRD §10 measures G1 over a rolling 30 days. Each unbriefed run in the window is judged once per process, about 3 s, so 90 days caps the first read near three minutes. |
| `scorecard_g1_target` | `0.95` | `float > 0 <= 1` | YES | PRD §10 G1: at least 95 % of scheduled cycles complete. The vital is red below it. |
| `scorecard_g3_target` | `0.20` | `float > 0 <= 1` | YES | PRD §10 G3: intervention on fewer than 20 % of healthy trading days. The vital is amber at or above it. |
| `scorecard_clock_sessions` | `20` | `int >= 1 <= 60` | YES | P19's exit: 20 consecutive sessions with no human command but reading. |

## Divergence register

| ID | Law says | PRD / mission / code says | Decision needed |
| --- | --- | --- | --- |
| — | No new S229 surfaces divergence found. | DRIFT-022 is already corrected; S229 cites it as proof for selected-run scoping rather than reopening it. | Not applicable. |
| DRIFT-078 | `SRF-OUT-03`: chat answers are grounded in the selected run and record `CommandAudit`, `LLMCall` and `Intent` facts. | The deterministic quick asks (`status`, `incidents`, `performance`, and from S236 `scorecard`) answer without the operator and write none of those facts; `status`, `incidents` and `scorecard` are not scoped by the selected run. | CORRECTED (v1.3, S251): `SRF-OUT-03` narrowed to model-composed answers; the quick asks are named as graph reads that write no audit facts. |

## Changelog

- v1.10 — S298 / DL-334 (2026-12-02): new `SRF-OUT-10`, the fleet panel's cron stage reads the
  dispatcher's fire records for the run: how many fires, the one that placed it (or first held
  it) in the operator's time, and how many failed. 32 / 39 → 33 / 40.
- v1.9 — S287 / DL-311 (2026-10-21): new `SRF-OUT-09`, the selected run's book
  panel: the brief's own book lines and one row per held name, the likeliest to reach its stop
  first leading. The test-plan's status line, left at v1.6 by the PARAM-only v1.7 and v1.8, is
  aligned. 31 / 38 → 32 / 39.

- v1.8 — S274 / DL-300 (2026-10-14): PARAM only. master_window_start_utc is 22:00, the master's
  live wake (DL-294 amendment 1). No clause changes.

- v1.7 — S270 / DL-295 (2026-10-11): PARAM only. window_end_utc is 23:30 and the new
  window_days_utc is 1-5, the operator's wake window (DL-294). No clause changes.

- v1.6 — S267 / DL-288 (2026-10-11): new `SRF-DEP-04` declares tag proof from
  every attempt of a successful image-build run, latest first and earlier attempts
  newest first, stopping at the first complete-tag match. Main history and
  sanitised errors remain required; an omitted attempt count defaults to one.
  DRIFT-111 records the previous silence. No other clause changes.

- v1.5 — S263 / DL-284 (2026-10-09): `SRF-DEP-03` adds cross-provider model-family
  refusal to the disconnection causes and requires its reason on dashboard start-up output.
  Re-proven without importing a vendor SDK and with both providers' resolved model/effort values.
  No clause added; the dashboard remains useful with chat disconnected.

- v1.4 — S262 / DL-282 (2026-10-09): new `SRF-DEP-03` binds chat through the kernel's
  selected-provider factory; missing selected credentials, unknown provider or either adapter's
  configuration failure reads disconnected. One new clause; no graph or request-shape changes.

- v1.3 — S251 (DL-259, DL-260; DRIFT-078): `SRF-OUT-03` covers the answers the operator model
  composes, and names the four quick asks as graph reads that make no model call and write no audit
  fact, with which of them the selected run scopes. It stays 🟩, now also on
  `test_chat_quick_asks.py`. No behaviour change; 29 / 36 unchanged.
- v1.2 — S236: `SRF-TRG-02` lists the `scorecard` tool; `SRF-OUT-08` added for the unattended vital
  and the `scorecard` answer (G1, G3 and two clocks, from the acceptance gate's verdict and the records
  human actions leave); `PARAM` gains `scorecard_window_days`, `scorecard_g1_target`,
  `scorecard_g3_target` and `scorecard_clock_sessions`, and the `dispatcher_fire_utc` row names its
  second reader (DL-235). DRIFT-078 records `SRF-OUT-03`'s silence on the quick asks. Planner review
  at merge: an `UNPROVEN` word is re-judged until it settles, and the clocks may read past the window
  (DL-235 amendment).
- v1.1 — S228: `SRF-TRG-02` lists the `performance` tool; `SRF-OUT-07` added for the scoreboard vital
  and chat answer; `PARAM` gains `performance_behind_threshold_pts` (DL-220 decision 9).
- v1 — S229 authored surfaces law book for dashboard, CLI, MCP, chat, and operator-intent write
  boundaries. DRIFT-022 remains corrected and is cited by selected-run scoping clauses.
