# Sprints index — phases, goals, and what shipped

**How to use:** find the phase you care about in the table below. For the full
chronological sprint list with goal summaries, see [README.md](README.md). For
the overall progress bar, see [../build-plan.md](../build-plan.md).

---

## Phase map

| Phase | Sprints | Theme | Status |
| --- | --- | --- | --- |
| **P1** | S01–S07, S22 | Kernel runtime, first 3 agents (provider/scanner/analyst), Celery bus, MCP tool binding | **complete** |
| **P2** | S08 | Observability adapter (metrics SDK) | **complete** |
| **P3** | S09, S11–S13 | PM, execution, monitor, reporter (full pipeline slice) | **complete** |
| **P4** | S14–S15 | Dispatcher daily loop + supervisor message lineage | **complete** |
| **P5** | S16–S17 | Operator intent parsing + supervisor capability gate | **complete** |
| **P6** | S18–S21 | Surfaces CLI (resolve_flag, lifecycle queries, approve, incidents, explain) | **complete** |
| **P7** | S23 | Researcher agent: bounded parameter proposals | **complete** |
| **P8** | S24–S25 | Stage gate: evidence-based promotion, StageTransition nodes | **complete** |
| **P9** | S26 | MeteredFaultSink wiring + observability proof | **complete** |
| **P10** | S27–S29 | Curator: dataset assembly, training trigger, predictor registry | **complete** |
| **P11** | S30–S35, S38–S42, S44–S45, S50–S55 | Analyst deterministic port: 15 technical + fundamental + relative-strength pillars; scanner beta/earnings; PM risk/sector gates; reporter %-metrics + $ repoint; provider feeds (Tiingo, Alpaca, Finnhub, FMP, sectors, earnings) | **complete** |
| **P12** | S36–S37, S46–S49, S56–S57 | Sentiment champion–challenger trinity: LM lexicon (champion) + provider/AV (challenger) + FinBERT (advisory); sentiment scorecard harness | **complete** |
| **P14** | S60–S67 | Kernel pub/sub + claim-check + Azure Service Bus backend (all 8 agents dual-mode) | **complete** |
| **Law cycle** | S69 | Provider law cycle: DRIFT-006/007 corrected; 23/43 clauses green; laws LOCKED v1; template locked for agent backfill | **complete** |
| **Q1** | S58–S59 | Qlib Phase Q1: LightGBM price/return shadow signal + training + IC scorecard | **complete** |
| **Q2** | S68 | Qlib Phase Q2: Alpha158 22-field pillar (off by default, weight=0.00) | **complete** |
| **Q1b** | S110 | Qlib workflow adoption (R001 addendum 2026-07-04): signal evaluation battery — rank IC, per-date IC mean/std/IR, quantile spread + monotonicity, multi-horizon decay, stability; OOS-only CLI. Live Tiingo check (DL-37); baseline best at h=20 (IC-IR 0.27) | **complete** — shipped 0.53.00 (2026-07-04, merged `0818679`) |
| **Q1c** | S111 | Qlib workflow adoption: rolling retrain + IC-decay trigger — decay measured against the S110 baseline, challenger must beat incumbent on the same window, operator holds `--apply`; + committed resumable Tiingo exporter | **complete** — shipped 0.54.00 (2026-07-04, merged `45f6c34`) |
| **Q3** | S112 | Qlib workflow adoption: researcher backtest evidence — self-built no-lookahead walk-forward harness (pyqlib 3.13-incompatible), `BacktestEvidence` optional contract field (researcher 0.2.0), bounded signal-catalogue CLI; the Q5 prerequisite | **complete** — shipped 0.55.00 (2026-07-05, merged `feb7f87`); Q5 governed factor mining unblocked |
| **Deliberation quality (DL-41)** | S114 | 🔴 **Priority** — complete the challenger-veto evidence: render every enforced gate as value **+ explicit pass/fail outcome**, and thread the **PM risk gates** (`max_sector_pct` concentration, sizing, held positions) that are computed but currently unrendered; PM emits gate outcomes (additive contract), `veto_context.py` split, completeness test. Deterministic evidence fix, not a prompt change (DSPy = DL-42, later). | **complete** — shipped 0.56.00 (2026-07-05, merged `6d9e9d0`); live Aura check proved every gate rendered with explicit outcome |
| **Q5 (part A)** | S113 | Qlib workflow adoption: governed factor proposal — bounded factor catalogue + LLM proposes an in-catalogue factor (enum-guarded, fail-open, LLM only in composition root) → S112 walk-forward scores it → `FactorProposal` with `BacktestEvidence` into the review queue. LLM never drives; researcher `external_io=()` intact. Shadow→promote is S115 (part B). | **complete** — shipped 0.57.00 (2026-07-06, merged `3ec2d9e`); live check: GPT-5.5 selected in-catalogue `momentum lookback=60`, off-menu selection failed open |
| **Q5 (part B)** | S115 | Qlib workflow adoption: factor shadow signal — approved factor → live forecaster shadow emitter (duplicated catalogue math, parity test, OFF by default per Q2 precedent), additive `forecast_factor` capability, generic scorecard by `model_id`, operator run-book for promote/kill on existing P10/stage rails. Closes the Q5 governed factor-mining loop. | **complete** — shipped 0.58.00 (2026-07-07, merged `ab66caf`); live check: 2 factor ShadowPredictions on Aura, scorecard populated, default-off wrote 0 nodes |
| **DL-43 (step 1)** | S116 | Postgres migration: `PostgresGraphStore` adapter (psycopg 3) over the 6-method port, **alembic-managed schema** (`infra/migrations/`), backend parity suite across InMemory/Neo4j/Postgres, temporary dual env selector (`POSTGRES_DSN` wins; Neo4j fallback retired by S118), FK-ordered teardown script. Live check on the provisioned Neon free (Sydney) instance. | **complete** — shipped 0.59.00 (2026-07-07, merged `5f11b93`); Neon live: alembic applied, suite 7 passed, slice + teardown to 0 |
| **DL-43 (step 2)** | S117 | Postgres fleet swap: `POSTGRES_DSN` into Key Vault via the S108 tested-before-insert seeder, composition defaults flipped to Postgres (temporary `NEO4J_URI` rollback removed by S118), `alembic upgrade head` as deploy step, `DEP-POSTGRES` probe, **ADR-0001 superseded** (Postgres system of record; Neo4j analysis workbench; ADR-0008 amended). Live: seeder read-back + in-process fleet slice on Neon + teardown. | **complete** — shipped 0.60.00 (2026-07-07, merged `d6776ec`); Key Vault read-back equal, Neon served-slice durable, teardown to 0, `make ci` 1383 passed / 6 skipped / 100% |
| **DL-43 (step 3)** | S118 | Neo4j runtime rip-out: kernel adapter + tests + `neo4j` dep deleted, `NEO4J_URI`-only env → clear ADR-0014 startup error, `aura.ps1`/`compare_aura.py`/`neo4j_crud.py` retired, workbench-only compose profile kept (ADR-0008 scope), docs/laws sweep, Aura retirement runbook (operator deletes after 7-day grace). Rollback becomes git revert + redeploy. | **complete** — shipped 0.60.01 (2026-07-07, merged `ce53230`); fresh sync removed `neo4j`, no runtime imports, Neon durable write + teardown to 0, `make ci` 1374 passed / 5 skipped / 100%; **Aura `bce05bd6` deleted by operator 2026-07-07 — DL-43 fully closed** |
| **Deliberation quality (DL-42)** | S119 | DSPy-compile the deliberation role prompts (defender/challenger/judge) behind the ADR-0010 `PromptOptimizer` port — second real instance after S107. Artifact-file opt-in via env (byte-identical default), metric = Class-1 grounded pass-rate + `score_understanding` + n=3 verdict stability, golden firewall as hard veto; per-role gating; promotion operator-held. | **complete** — shipped 0.64.00 (2026-07-08, merged `353d983`); judge artifact 94%/94% + stability 100% (champion 78%/83% + 75%), challenger artifact regressed 61%, defender flat; firewall PASS ×4; no default flipped — resolution packaged as S121 |
| **Deliberation quality (DL-42, resolution)** | S121 | First ADR-0010 prompt **promotion**: compiled judge (`2026-07-08-s119-v4`) becomes `JUDGE_SYSTEM`, golden re-freeze mandatory; one bounded challenger recompile gated against the promoted-judge baseline; defender untouched. Operator-directed 2026-07-08. | **complete** — shipped 0.65.01 (2026-07-08, merged `5c5dd1c`); judge promoted, golden re-frozen to 5 robust cases, challenger v5 adopted after `100%/100%` vs champion `94%/94%`, final-default firewall PASS |
| **Operations dashboard (DL-47)** | S122–S129 shipped/fixed — ARC COMPLETE + fixpacks | The PRD's product surface #1: `surfaces/dashboard/` read-model service + static frontend. S122 = run selector + Section III trading-run logical verdicts (observatory-sourced) + flags/positions/recovery ladder; S123 = fleet lifecycle + infra + per-container logs (Log Analytics) + A$ cost meters; S124 = glance-first master verdict + `NO_TRADE` acceptance verdict + operator-language sweep (redline r2, reqs 13–15); S125 = tier-1 operator-agent chat through the existing bounded dispatch, with run grounding, explicit confirmation, honest disconnection, and priced audit records; S126 = resume-from-stage (supersession, never deletion — child RunRequest + `RESUMES` lineage) + DL-46 deploy-currency judgement (`DeployRecord` + current/behind/unverified) + tri-state bus health; S127 = fixpack for flag acknowledgement, approve routing, template-based deploy currency, warning links, and optional Azure skip; S129 = quant-evidence persistence into Recommendation/veto context plus dashboard read-cache egress reduction. Design spec: `docs/design/dashboard-mockup.html`. | **shipped** — S122 merged `820b8c9`, S123 merged `2ad656e`, S124 merged `b9ed20e` (0.68.00); S125 merged `9420b78` (0.69.00); S126 merged `297354b` (0.70.00); S127 merged `32c73cc` (0.71.00); S129 merged `3be1ee8` (0.71.02, 2026-07-19) |
| **Production hardening (DL-44)** | S120 | Broker reconciliation after the first unattended run exposed graph↔broker divergence (CSCO double-buy): additive `positions()` on the Broker port, execution-owned run-start `BrokerPositionSnapshot` + loud divergence Flag, monitor adopts broker truth (`reconciled-from-broker` provenance), pending-Fill status refresh, teardown discipline amended. Live check = the repair. | **complete** — shipped 0.65.00 (2026-07-08, merged `6c0c0e9`); live check read-only/idempotent (prior in-development repair had already written the production Positions; divergence Flag retained as record); DRIFT-020 |
| **Feed resilience (DRIFT-021)** | S128 | Per-request Finnhub pacing (55/min tunable budget), per-ticker fault attribution in all four enrichment feeds (DRIFT-014 pattern — one 429 costs one ticker, not the feed), durable attributed notes on the graph quality trace; live proof used the real rate limit as fault injector. | **complete** — shipped 0.71.01 (2026-07-19, merged `09120b3`); live check PASSED (paced 99/99 zero degraded notes in 7 min; unpaced per-ticker `:429` attribution with majority kept; Neon durability read-back); DRIFT-021 CORRECTED; fleet deployed at `:s128` same day |
| **Supply-chain hardening (R005 / backlog H)** | S130 | Base-image CVE remediation: Trivy keeps HIGH/CRITICAL enforcement with `ignore-unfixed: true`, `.trivyignore` stays empty, and all 14 images moved to two-stage Docker Hardened Images (`dhi.io/python:3.13-dev` build, `dhi.io/python:3.13` runtime) with direct Python entrypoints. | **complete** — shipped 0.71.03 (2026-07-19, merged `8aefe2a`); manual run `29681635979` built/pushed all 14 `s130-test` GHCR images and passed every Trivy gate; post-merge `build-images` on main GREEN; fleet deployed at `:s130` same day |
| **Blast-radius hardening (DEP-POSTGRES / DEP-BUS / backlog I+J)** | S131, S133 | Per-agent Postgres runtime identities: 15 `ta_<agent>` roles, per-role Key Vault DSNs, secret-backed Container Apps delivery, revocation canary, plus dispatcher import-closure image slim. Service Bus part 2 adds measured entity-level topic SAS rules, per-target Key Vault bundles, scoped Container Apps secretRefs, master bus-env removal, and Send/Listen least-authority + revocation proof. | **handoff** — S131 shipped 0.71.04; S133 handoff 0.71.07 on `sprint-133-servicebus-sas`, with 33 Service Bus rules / 13 targets / 26 Key Vault secret names and live canary proof |
| **Test-quality hardening (backlog G)** | S132 | Manual `mutmut` over deterministic decision engines: analyst/PM/scanner/execution gates, acceptance, and veto context; survivor/no-test rows dispositioned instead of becoming a CI gate. | **handoff** — 0.71.05 branch `sprint-132-mutation-testing` pushed unmerged; kill rate improved from 78.47% to 79.87%, report bundle committed under `docs/reports/sprint-132-mutation-testing/` |
| **Law cycle** | S70 | Per-agent law backfill: scanner/analyst/PM/execution laws authored → cited → LOCKED v1 | **complete** |
| **Law cycle** | S71 | Per-agent law backfill cont.: monitor/reporter/forecaster/operator/supervisor/curator/researcher | **complete** |
| **ADR-0010** | S72 | `system_prompt` tunable on operator + forecaster (ADR-0010 immediate close) | **complete** |
| **ADR-0010 (LLM quality)** | S109 | Heterogeneous deliberation: Defender/Challenger on GPT-5.5, the debate Judge on Opus (`claude-opus-4-8`); dedicated `DELIBERATION_JUDGE_*` env (operator model untouched); veto now debates a grounded proposition (fixes S96). Not the EXP-004 scorer judge. | **complete** — shipped 0.52.00 (2026-07-03); **re-run 0.55.01 (2026-07-05)** cleared the deferred proofs: live-Opus check + golden re-freeze + firewall PASS, plus a reasoning-budget harness fix (empty `gpt-5` challenger) |
| **P15** | S73–S83 | Multi-agent container split: master bootstrap + Dockerfiles + RSA signing + Key Vault + GHCR build pipeline + credential naming + provider ingestor + graph-pull work loops (S79 provider→scanner; S80 scanner→analyst; S81 analyst→PM; S82 execution+monitor+reporter closes DL-08; S83 dispatcher RunRequest trigger makes provider graph-pull + end-to-end demonstrator) | **in progress** — paused under etalon-first (DL-34) |
| **Platform/pack + etalon** (post-P14) | S84–S89, S96 | ADR-0012 substrate/pack extraction — grants + secrets out of the master image (S84–S86, DL-12); staleness gate counts trading sessions (S87, DL-10); DL-09 filter verdicts + quality scorecard (S88–S89); deliberation understanding + challenger-veto (S96, DL-31). Continuous etalon-first work — live status in `../STATE.md`, not a numbered phase. | **shipped** |
| **P12/P13** | tbd | DSPy `PromptOptimizer` port + golden eval set + per-(task×model) compiled prompt artifact | **queued** |
| **P16** | S90–S95 | Continuous-improvement system (ADR-0013): CI-1 parameter catalogue · CI-2 RunMetrics on graph · CI-3 ParameterSet (configurable-not-settable) · CI-4 experiment+compare · CI-5 gate+promote (absorbs ADR-0010) · CI-6 optimiser (sweep; ingest target first) | **queued** — specs written (S90–S95), deferred behind a perfect etalon (DL-19) |
| **Fleet Activation / Credential Validation** (DL-30/DL-35/DL-36) | S97–S108 | Close the distributed-platform gap: `serve_loop` primitive (S97) → control-plane agents served in-process (S98–S99, retires every `idle_loop()`) → Azure Service Bus receiver + parity (S100) → permanent graph spine (S101) → 13-container run-through + distributed acceptance (S102) → dispatcher cron (S103). Then the DL-36 credential arc **(A/B/C/D complete)**: tested activation + escalation on failure (S104) → master secret cache (S105) → LLM bounded-catalogue remediation planner (S106) → **eval-gated auto-remediation execution (S107, Piece D)** — DSPy behind ADR-0010's `PromptOptimizer` port gates the selector (its first harness instance), then safe executors run the `test→execute→production→documentation` loop with one automatic shot, plus the `_instance_counter` concurrency fix + composition-root wiring. Then **`.env`→Key Vault seeder, tested-before-insert (S108)** — only working credentials ever enter the vault (DL-36, one step upstream; fail-closed). In-process before distributed; reverses the etalon-first pause for the fleet workstream (DL-35), then hardens activation handoff (DL-36). | **COMPLETE (2026-07-08, through 0.63.00)** — S97–100, S102, S103 + S104–108 shipped; S101 absorbed by S116–S118 (permanent spine = Neon Postgres, ADR-0014). S102 proved the fleet distributed (13 Container Apps, 12-agent activation, distributed `ACCEPTANCE PASS`, five control-plane round-trips, ledger Layer 2 🟩, DRIFT-016..019); **S103 made it self-driving**: `dispatcher-cron` Job (22:30 UTC) + KEDA scale-to-zero windows, calendar-gated day-keyed `RunRequest`, double-fire deduped, non-session skip proven, fleet standing at 0 replicas. The DL-35 end state is live in paper mode |

---

## Queued / parked sprints

Only sprints that are not merged are listed here. A merged sprint's record is its row in [README.md](README.md) ([housekeeping charter](../../ops/departments/housekeeping/charter.md), OPS-TRIM).

| Sprint | Goal | Blocked by |
| --- | --- | --- |
| S127 (fixpack) | Batch confirmed rows 4/9/10/11/12 in [s127-fixpack-backlog.md](s127-fixpack-backlog.md) | **Shipped** (0.71.00, merged `32c73cc`) |
| S43 (monitor realized PnL) | Monitor real `pnl_cents` → reporter re-point to $ | S55 already re-pointed; revisit when live broker wired |
| P12/P13 DSPy harness | `PromptOptimizer` port + golden eval set + DSPy first impl | Plumbing complete first (build-plan P11/P14 exit) |
| [chore-wsl2-dev-env](chore-wsl2-dev-env.md) | Move the dev loop to WSL2 (native-ext4 `mutmut`/`pytest`, CI/prod parity); keep `.ps1` under `pwsh`, no rewrite; `.gitattributes` LF normalisation | Sprint queue empty (after S134 0.71.06 + S133 0.71.07) — renormalisation must not overlap an in-flight branch |
| [sprint-170](sprint-170-one-llm-adapter-in-the-plumbing.md) | 🚨 **The LLM layer is half in the substrate.** The port (`kernel/llm.py`) and the `LLMCall` ledger (`kernel/llm_ledger.py`) are kernel and both agents route through them — but the vendor adapters and provider selection are not, and are duplicated: two `AnthropicLLMClient` classes differing in **one method** (free-text vs tool-use). So S168's OpenAI fallback exists **only for the deliberator**; the operator can call Anthropic and nothing else while that key is usage-limited until 2026-09-01, and `surfaces/dashboard/chat_binding.py` imports the agent's adapter directly | **SPEC** — target: next available PATCH at merge, deliberately unpinned. One adapter set + factory in `kernel/`, the operator gains the same provider switch and an `openai-api-key` grant, the surface stops reaching into an agent. Opens [DL-101](../design-log.md) |
| [sprint-192](sprint-192-a-reply-that-arrives-late-is-still-an-answer.md) | 🚨 **S172's concurrency loses peer replies and two-thirds of its speedup.** Measured live 2026-09-01 ([DL-140](../design-log.md)) at `debate_concurrency=4` over 15 orders: **13 of 15** debated, **2 failed open** (`no deliberator peer reply received`), **6 peer replies dead-lettered**, and concurrency came out **~1.5x, not 4x**. 🟩 The run was clean — 69 `LLMCall` rows all `claude-opus-5`, all `stop_reason=end_turn`, mean latency **16.4 s** against a 120 s timeout — so no call was slow and the fault is in reply routing or peer capacity. 🚨 **The sprint's job is diagnosis, not a fix:** three explanations are live and need different remedies — late replies dead-lettered after `expecting()` drops the id on timeout; peer KEDA lag queueing the first burst; or manager-side serialisation on a shared receiver pulling one message per slice. 🪤 **Do not start by rewriting the inbox** — its sibling-stashing test passes. 🪤 **A quiet run is not a fixed run:** assert `real_debate_count == 15`, never the absence of warnings, or `DLIB-NEV-06` is violated by the fix itself | **SPEC** — packaged 2026-09-01 straight off the measurement, branched from `sprint-172-k4-on-s190` rather than `main`. `DL-142` to be filed with it. Target next available PATCH at merge, deliberately unpinned |
| [sprint-300](sprint-300-the-operators-status-is-answered-with-the-latest-brief.md) | The operator's `/status` from the phone is answered with the newest run's brief (work-queue 120 (b), DL-336); the job that fires it is S301 | MERGED 2026-12-04 as `0.135.00` (`5dffb319`, GATE PROVEN), F1 PASS; S301 is the job that fires it |
| [sprint-301](sprint-301-the-operators-status-is-answered-within-five-minutes.md) | The operator's `/status` is answered within five minutes, all day: the job `status-cron` (work-queue 120 (b), DL-337) | MERGED 2026-12-04 (`449916b5`, GATE PROVEN, no bump), F1 PASS; DEPLOYED 2026-12-04, F2 (a) PASS |
| [sprint-302](sprint-302-the-fleet-sleeps-once-the-nights-run-is-done.md) | The fleet sleeps once the night's run is done, and is started again after its window (work-queue 131 (a), DL-338) | MERGED 2026-12-05 (`8dceb445`, GATE PROVEN, `0.136.00`), F1 PASS; DEPLOYED 2026-12-05 (the job on `s302`); **F2 VERIFIED FAILING** on `sched-2026-12-07` (ARM refused all 16 stops 415; the fix is S304) |
| [sprint-303](sprint-303-the-debate-packet-states-the-book-the-batch-and-the-tickers-past-trades.md) | The debate packet states the book, the batch and the ticker's past trades (work-queue 98, DL-340) | MERGED 2026-12-07 (`3278513a`, GATE PROVEN, `0.137.00`), F1 PASS; DEPLOYED 2026-12-07 as `s303`; F2 PASS 2026-12-08 (MSFT, `sched-2026-12-07`) |
| [sprint-304](sprint-304-the-fleets-stop-and-start-are-labelled-json.md) | The fleet's stop and start are labelled JSON, so Azure accepts them (work-queue 131 (a), DL-341) | MERGED 2026-12-08 (`a6afe7fa`, GATE PROVEN, `0.137.01`), F1 PASS; DEPLOYED 2026-12-08 (`dispatcher-cron` alone on `s304`); F2 owed 2026-12-08 22:50 UTC |
| [sprint-305](sprint-305-the-debate-packet-states-what-every-source-owned-key-means.md) | The debate packet states what every source-owned key means (work-queue 97 (c), DL-342) | Nothing; Codex builds it in `../ta-s305` |

---

## Adding a sprint

1. **Start from [`_TEMPLATE.md`](_TEMPLATE.md)** — copy it to `sprint-NN-<slug>.md` and fill it
   top-down. It merges S164's law rigour (the 🔴 MUST RULE, the element→law map, the law reading
   record, the handback contract) with the S177–S184 additions (measured-vs-assumed evidence,
   design decisions recorded before code, blast radius, traps, a paste-to-Codex handover block).
   🚨 **It also carries the law-cycle question**, which exists because S183's spec omitted it:
   a sprint that changes `contracts/` or adds a new guarantee owes a clause in the same unit of work.
   🪤 **Do not pin a version number** — name the *kind* (`fix` → PATCH, `feat` → MINOR) and let the
   merge pick the digits.

   *Next number:* **S189**. 🪤 The rest of this item is a **history note frozen at 2026-07-29** and
   its "next number" was stale by 24 sprints — read it for what shipped, never for what is next.

1. ~~Next number: **S160**~~. **S157 is reserved** for the law-clause row backfill (the 101 clauses with
   no test-plan row, hardening row O) and is not yet written; S158 SHIPPED and S159 is packaged.
   The rest of this item is a **history note frozen at 2026-07-29** — read it for what shipped, not
   for what is next; live direction is [../STATE.md](../STATE.md).
   (S143 SHIPPED `798bfd4`/0.79.00 — graph vocabulary guard, DL-66;
   S144 / 0.80.00 — the guard made deployable and its pack proven complete, DL-68; S145 SHIPPED
   `2c49f88`/0.80.02 — exit replay append-safe, DL-71; **S146 SHIPPED** `7b06662`/0.80.03 — the
   unprotected ABT position and the DL-73 retraction; **S147 SHIPPED** `2989acb`/0.81.00 —
   head-of-run position sync, DRIFT-025; **S148 SHIPPED** `314fb8b`/0.82.00 — ADR-0018 fill-it-or-
   drop-it, DRIFT-026, **deployed `:s148` 2026-07-30 and its drop sweep stalled the next run**;
   **S149 SHIPPED** `eee68d1`/0.83.00 — volatility-scaled tolerance challenger, off by default,
   DRIFT-027; **S150 SHIPPED** `ca97797`/0.84.00 — volatility-scaled stop challenger, off by
   default, DRIFT-028, DL-78; **S151 SHIPPED** `8f57f5f`/0.84.01 — append-safe drop evidence,
   **deployed `:s151` 2026-07-31, stalled run resumed 2/8 -> 8/8 `ACCEPTANCE PASS`**;
   **`chore-vocabulary-property-completeness` SHIPPED** `7f05829`/0.84.03 — the vocabulary
   guard's property dimension proven a superset for the 2 enforced labels, an S144
   prerequisite). P12 scorecard-run stays queued until ~2 weeks of clean-news nights
   accumulate. **Next named work: the one law-amendment cycle**
   ([sprint-152](sprint-152-law-amendment-cycle.md)) covering DRIFT-024/025/026/027/028 rather
   than a sixth register row, and **[S153](sprint-153-deliberator-agent.md) — the deliberator
   agent**, because the LLM veto has never run in production ([DL-80](../design-log.md))
   and every order so far reached the broker unvetoed. **S144 is CLOSED** — the write guard
   was enabled on the fleet 2026-07-31 (`:s152`, 0.84.04) after three undeclared edge
   signatures were found and fixed first. Still open: whether to declare properties for the
   other 51 labels, the 46 `add_edge` sites the static scan cannot resolve, and reconciling
   the 8 `labels_owned` declarations to enable `owners` enforcement.
   **[S154](sprint-154-fill-refresh-terminal.md) is queued ahead of both** (fix outranks
   capability): `refresh_pending_fills` selects on the write-once `Fill.status`, so 39
   broker-settled fills are re-refreshed every run — 2,742 `BrokerOrderStatus` nodes across 59
   fills, up to 73 for one — and one unresolvable ABT sell fill re-emits the same fault nightly.
   Found by tracing the clean `sched-2026-07-31` run; invisible to the acceptance gate.
2. Create `sprint-NN-<slug>.md` from [`_TEMPLATE.md`](_TEMPLATE.md) (not by copying another sprint —
   the recent ones dropped the law sections).
3. Add a row to the `README.md` index table immediately.
4. Update the phase map above when the sprint belongs to a defined phase.
5. Set STATUS in [../../docs/STATE.md](../STATE.md) to the active sprint.
