# Sprints — handover to the coding agent

This folder holds **self-contained sprint plans**. Each is a handover a cold-start
coding agent can execute end to end without further context.

## Roles

- **Planning agent (owner of this folder, the PRD, the build plan, and STATE).**
  Decides *what* to build next and *why*, writes the sprint handover, reviews the
  result, and updates `docs/STATE.md` + `docs/build-plan.md` progress. Does not
  write production code.
- **Coding agent.** Executes exactly one active sprint plan: writes the code and
  tests, keeps the quality gate green, and hands back a short report. Stays within
  the sprint's scope; anything out of scope goes back to the planning agent.

## How a sprint runs

1. Planning agent writes `sprint-NN-<slug>.md` here and marks it active in STATE.
2. Coding agent branches `sprint-NN-<slug>`, implements the steps, gets the gate
   green, pushes, and reports back (files changed, coverage %, decisions/notes).
3. Planning agent reviews, merges to `main`, and updates STATE + build-plan status.

## Non-negotiable guardrails (every sprint)

These hold regardless of the sprint's specifics:

- **The one rule.** No agent imports another agent. The kernel imports nothing from
  `contracts`/`agents`. Agents talk only via typed messages. `import-linter` enforces.
- **Small files.** Every module < 200 lines (warn at 150). Split, don't grow.
- **Coding-agent header.** Every module's docstring declares `Agent:` and `Role:`
  (and `External I/O:` where relevant). Enforced by `scripts/check_module_header.py`.
- **No magic numbers.** Any value influencing processing or a forecast is declared
  with `kernel.tunable(..., why="...")` — justified and bounded — never a bare literal.
- **Faults, not silent failure.** Wrap fallible work in `kernel.fault_boundary`;
  errors are redirected with provenance, never swallowed.
- **Green before handback.** `make ci` must pass (ruff, format, mypy, import-linter,
  size + header guards, pytest at/above the coverage floor). Never lower the floor;
  raise it if measured coverage climbs.
- **Stay in scope.** Build only what the active sprint plan lists. Flag anything else.

## Validation (the gate)

```bash
make ci          # full local gate, mirrors GitHub CI
# or individually:
uv run ruff check . && uv run ruff format --check .
uv run mypy kernel contracts agents orchestration surfaces
uv run lint-imports
uv run python scripts/check_module_size.py kernel contracts agents orchestration surfaces tests
uv run python scripts/check_module_header.py kernel contracts agents scripts
uv run pytest
```

## Index

A MERGED row outside the newest twelve carries no goal (—): its sprint's document holds it
(OPS-TRIM, the [housekeeping charter](../../ops/departments/housekeeping/charter.md)).

| Sprint | Goal | Status |
| --- | --- | --- |
| [sprint-01](sprint-01-kernel-runtime.md) | — | **MERGED** |
| [sprint-02](sprint-02-persistence.md) | — | **MERGED** (superseded by ADR-0001) |
| [sprint-03](sprint-03-neo4j-store.md) | — | **MERGED** |
| [sprint-04](sprint-04-provider-agent.md) | — | **MERGED** |
| [sprint-05](sprint-05-scanner-agent.md) | — | **MERGED** |
| [sprint-06](sprint-06-analyst-agent.md) | — | **MERGED** |
| [sprint-07](sprint-07-distributed-bus.md) | — | **MERGED** |
| [sprint-08](sprint-08-observability-adapter.md) | — | **MERGED** |
| [sprint-09](sprint-09-portfolio-manager.md) | — | **MERGED** |
| [sprint-10](sprint-10-hardening.md) | — | **MERGED** |
| [sprint-11](sprint-11-execution.md) | — | **MERGED** |
| [sprint-12](sprint-12-monitor.md) | — | **MERGED** |
| [sprint-13](sprint-13-reporter.md) | — | **MERGED** |
| [sprint-14](sprint-14-dispatcher.md) | — | **MERGED** |
| [sprint-15](sprint-15-supervisor.md) | — | **MERGED** |
| [sprint-16](sprint-16-operator.md) | — | **MERGED** |
| [sprint-17](sprint-17-supervisor-gate.md) | — | **MERGED** |
| [sprint-18](sprint-18-surfaces-cli.md) | — | **MERGED** |
| [sprint-19](sprint-19-list-nodes-lifecycle.md) | — | **MERGED** |
| [sprint-20](sprint-20-narrative-approve.md) | — | **MERGED** |
| [sprint-21](sprint-21-incidents-explain-p6-exit.md) | — | **MERGED** |
| [sprint-22](sprint-22-mcp-tool-binding.md) | — | **MERGED** |
| [sprint-23](sprint-23-p7-researcher.md) | — | **MERGED** |
| [sprint-24](sprint-24-p8-stage-gate.md) | — | **MERGED** |
| [sprint-25](sprint-25-p8-market-pack.md) | — | **MERGED** |
| [sprint-26](sprint-26-p9-observability.md) | — | **MERGED** |
| [sprint-27](sprint-27-p10-curator-datasets.md) | — | **MERGED** |
| [sprint-28](sprint-28-p10-training-trigger.md) | — | **MERGED** |
| [sprint-29](sprint-29-p10-predictor-registry.md) | — | **MERGED** |
| [sprint-30](sprint-30-p11-analyst-technical-core.md) | — | **MERGED** |
| [sprint-31](sprint-31-p11-analyst-oscillators.md) | — | **MERGED** |
| [sprint-32](sprint-32-p11-analyst-volume-event.md) | — | **MERGED** |
| [sprint-33](sprint-33-p11-analyst-patterns.md) | — | **MERGED** |
| [sprint-34](sprint-34-provider-fundamentals.md) | — | **MERGED** |
| [sprint-35](sprint-35-analyst-fundamental-scoring.md) | — | **MERGED** |
| [sprint-36](sprint-36-provider-news-feed.md) | — | **MERGED** |
| [sprint-37](sprint-37-analyst-sentiment-pillar.md) | — | **MERGED** |
| [sprint-38](sprint-38-analyst-relative-strength.md) | — | **MERGED** |
| [sprint-39](sprint-39-analyst-signal-diversity.md) | — | **MERGED** |
| [sprint-40](sprint-40-pm-reward-risk.md) | — | **MERGED** |
| [sprint-41](sprint-41-reporter-trade-outcomes.md) | — | **MERGED** |
| [sprint-43](sprint-43-monitor-realized-pnl.md) | — | **MERGED** — merged to `main` in `3750bcf4` (item 22 review, 2026-09-23) |
| [sprint-44](sprint-44-provider-tiingo-feed.md) | — | **MERGED** |
| [sprint-45](sprint-45-execution-alpaca-broker.md) | — | **MERGED** |
| [sprint-46](sprint-46-analyst-sentiment-reading.md) | — | **MERGED** |
| [sprint-47](sprint-47-provider-sentiment-feed.md) | — | **MERGED** |
| [sprint-48](sprint-48-analyst-provider-sentiment-reading.md) | — | **MERGED** |
| [sprint-49](sprint-49-forecaster-finbert-runtime.md) | — | **MERGED** |
| [sprint-50](sprint-50-scanner-beta-cap.md) | — | **MERGED** |
| [sprint-51](sprint-51-provider-sector-feed.md) | — | **MERGED** |
| [sprint-52](sprint-52-pm-sector-cap.md) | — | **MERGED** |
| [sprint-42](sprint-42-provider-earnings-feed.md) | — | **MERGED** |
| sprint-53 (no doc; see [ADR-0007](../decisions/0007-container-per-agent-master-bootstrap.md)) | Provider laws: `CAP` + `PARAM` sections (ADR-0007 backfill) added to `agents/provider/laws/laws.md` — runtime capability declaration + 20-entry parameter table; the pattern for the 11 remaining agent law backfills | **shipped** |
| [sprint-54](sprint-54-scanner-earnings-exclusion.md) | — | **MERGED** |
| [sprint-43](sprint-43-monitor-realized-pnl.md) | — | **MERGED** |
| [sprint-55](sprint-55-reporter-realized-pnl-repoint.md) | — | **MERGED** |
| [sprint-56](sprint-56-analyst-lm-master-dictionary.md) | — | **MERGED** |
| [sprint-57](sprint-57-forecaster-sentiment-scorecard.md) | — | **MERGED** |
| [sprint-58](sprint-58-forecaster-lightgbm-shadow.md) | — | **MERGED** |
| [sprint-59](sprint-59-forecaster-lgbm-training-scorecard.md) | — | **MERGED** |
| [sprint-60](sprint-60-p14-kernel-pubsub.md) | — | **MERGED** |
| [sprint-61](sprint-61-p14-claim-check.md) | — | **MERGED** |
| [sprint-62](sprint-62-p14-provider-pubsub.md) | — | **MERGED** |
| [sprint-63](sprint-63-p14-scanner-analyst-pubsub.md) | — | **MERGED** |
| [sprint-64](sprint-64-p14-pm-execution-pubsub.md) | — | **MERGED** |
| [sprint-65](sprint-65-p14-monitor-reporter-pubsub.md) | — | **MERGED** |
| [sprint-66](sprint-66-p14-dispatcher-trigger-emitter.md) | — | **MERGED** |
| [sprint-67](sprint-67-p14-azure-servicebus-backend.md) | — | **MERGED** |
| [sprint-68](sprint-68-analyst-alpha158-pillar.md) | — | **MERGED** |
| [sprint-69](sprint-69-provider-law-cycle.md) | — | **MERGED** |
| [sprint-70](sprint-70-per-agent-law-backfill.md) | — | **MERGED** |
| [sprint-71](sprint-71-per-agent-law-backfill.md) | — | **MERGED** |
| [sprint-72](sprint-72-system-prompt-tunable.md) | — | **MERGED** |
| [sprint-73](sprint-73-p15-master-agent.md) | — | **MERGED** |
| [sprint-74](sprint-74-p15-rsa-entrypoints.md) | — | **MERGED** |
| [sprint-75](sprint-75-p15-key-vault.md) | — | **MERGED** |
| [sprint-76](sprint-76-p15-ghcr-deploy.md) | — | **MERGED** |
| [sprint-77](sprint-77-credential-naming.md) | — | **MERGED** |
| [sprint-78](sprint-78-provider-ingestor.md) | — | **MERGED** |
| [sprint-79](sprint-79-agent-work-loops.md) | — | **MERGED** |
| [sprint-80](sprint-80-analyst-graph-pull.md) | — | **MERGED** |
| [sprint-81](sprint-81-pm-graph-pull.md) | — | **MERGED** |
| [sprint-82](sprint-82-execution-monitor-reporter-graph-pull.md) | — | **MERGED** |
| [sprint-83](sprint-83-graph-pull-orchestration.md) | — | **MERGED** |
| [sprint-84](sprint-84-platform-pack-grant-policy.md) | — | **MERGED** |
| [sprint-85](sprint-85-platform-pack-secret-map.md) | — | **MERGED** |
| [sprint-86](sprint-86-deploy-pack-policy-wiring.md) | — | **MERGED** |
| [sprint-87](sprint-87-staleness-trading-sessions.md) | — | **MERGED** |
| [sprint-88](sprint-88-filter-verdicts-collection.md) | — | **MERGED** |
| [sprint-89](sprint-89-filter-quality-scorecard.md) | — | **MERGED** |
| [sprint-90](sprint-90-ci1-parameter-catalogue.md) | P16 CI-1: parameter catalogue on the graph (ADR-0013) | **SPEC** — deferred (etalon-first); never built (item 22 review, 2026-09-23); the cell read: **deferred** (spec; etalon-first) |
| [sprint-91](sprint-91-ci2-run-metrics.md) | P16 CI-2: `RunMetrics` recorded on the graph | **SPEC** — deferred (etalon-first); never built (item 22 review, 2026-09-23); the cell read: **deferred** (spec; etalon-first) |
| [sprint-92](sprint-92-ci3-parameter-set.md) | P16 CI-3: `ParameterSet` (configurable-not-settable) | **SPEC** — deferred (etalon-first); never built (item 22 review, 2026-09-23); the cell read: **deferred** (spec; etalon-first) |
| [sprint-93](sprint-93-ci4-experiment-compare.md) | P16 CI-4: experiment + champion/challenger compare | **SPEC** — deferred (etalon-first); never built (item 22 review, 2026-09-23); the cell read: **deferred** (spec; etalon-first) |
| [sprint-94](sprint-94-ci5-gate-promote.md) | P16 CI-5: quality gate + promote (absorbs ADR-0010) | **SPEC** — deferred (etalon-first); never built (item 22 review, 2026-09-23); the cell read: **deferred** (spec; etalon-first) |
| [sprint-95](sprint-95-ci6-optimiser.md) | P16 CI-6: optimiser (parameter sweep; ingest target first) | **SPEC** — deferred (etalon-first); never built (item 22 review, 2026-09-23); the cell read: **deferred** (spec; etalon-first) |
| [sprint-96](sprint-96-deliberation-understanding-veto.md) | — | **MERGED** (Part A 0.40.00 + Part B 0.41.00 + transcript 0.42.00) |
| [sprint-97](sprint-97-serve-loop-primitive.md) | — | **MERGED** (0.43.00) |
| [sprint-98](sprint-98-control-plane-serve-supervisor-operator.md) | — | **MERGED** (0.44.00) |
| [sprint-99](sprint-99-control-plane-serve-forecaster-curator-researcher.md) | — | **MERGED** (0.51.00) |
| [sprint-100](sprint-100-servicebus-receiver.md) | — | **MERGED** (0.61.00) |
| [sprint-101](sprint-101-permanent-graph-store.md) | Permanent graph store — **ABSORBED by S116–S118** (ADR-0014: the permanent spine is Neon Postgres; never executed as written) | **SPEC** — never executed as written — absorbed by S116–S118 (ADR-0014) (item 22 review, 2026-09-23); the cell read: **absorbed** |
| [sprint-102](sprint-102-fleet-run-through.md) | — | **MERGED** (0.62.00) |
| [sprint-103](sprint-103-dispatcher-cron.md) | — | **MERGED** (0.63.00) |
| [sprint-104](sprint-104-credential-tested-activation.md) | — | **MERGED** (0.45.00) |
| [sprint-105](sprint-105-master-secret-cache.md) | — | **MERGED** (0.46.00) |
| [sprint-106](sprint-106-remediation-planner.md) | — | **MERGED** (0.47.00) |
| [sprint-107](sprint-107-remediation-execution.md) | — | **MERGED** (0.49.00) |
| [sprint-108](sprint-108-vault-seeder.md) | — | **MERGED** (0.50.00) |
| [sprint-109](sprint-109-heterogeneous-deliberation-models.md) | — | **MERGED** (0.52.00; live-Opus check deferred) |
| [sprint-110](sprint-110-signal-evaluation-battery.md) | — | **MERGED** (0.53.00) |
| [sprint-111](sprint-111-rolling-retrain.md) | — | **MERGED** (0.54.00; merged) |
| [sprint-112](sprint-112-researcher-backtest-evidence.md) | — | **MERGED** (0.55.00) |
| [sprint-114](sprint-114-complete-deliberation-evidence.md) | — | **MERGED** (0.56.00) |
| [sprint-113](sprint-113-governed-factor-proposal.md) | — | **MERGED** (0.57.00) |
| [sprint-115](sprint-115-factor-shadow-signal.md) | — | **MERGED** (0.58.00) |
| [sprint-116](sprint-116-postgres-graphstore.md) | — | **MERGED** (0.59.00) |
| [sprint-117](sprint-117-postgres-fleet-swap.md) | — | **MERGED** (0.60.00) |
| [sprint-118](sprint-118-neo4j-ripout.md) | — | **MERGED** (0.60.01) |
| [sprint-119](sprint-119-dspy-deliberation-roles.md) | — | **MERGED** (0.64.00) |
| [sprint-121](sprint-121-judge-promotion-challenger-recompile.md) | — | **MERGED** (0.65.01) |
| [sprint-120](sprint-120-broker-reconciliation.md) | — | **MERGED** (0.65.00) |
| [sprint-122](sprint-122-dashboard-run-view.md) | — | **MERGED** (0.66.00) |
| [sprint-123](sprint-123-dashboard-fleet-infra.md) | — | **MERGED** (0.67.00; merged `2ad656e`) |
| [sprint-124](sprint-124-dashboard-verdict.md) | — | **MERGED** (0.68.00; merged `b9ed20e`) |
| [sprint-125](sprint-125-operator-chat.md) | — | **MERGED** (0.69.00; merged `9420b78`) |
| [sprint-126](sprint-126-resume-and-tripwire.md) | — | **MERGED** (0.70.00, merged `297354b`) |
| [sprint-127](sprint-127-fixpack.md) | — | **MERGED** (0.71.00, merged `32c73cc`) |
| [s127-fixpack-backlog](s127-fixpack-backlog.md) | The running backlog S127 and S129 were packaged from — 12 rows, every one marked FIXED | **MERGED** — a backlog, not a spec: all 12 rows FIXED through S127 and S129 |
| [sprint-128](sprint-128-feed-resilience.md) | — | **MERGED** 0.71.01 — live check PASSED 2026-07-19 (paced 99/99 zero degraded notes in 7 min; unpaced per-ticker `:429` attribution, majority kept; Neon durability read-back) |
| [sprint-129](sprint-129-fixpack.md) | — | **MERGED** 0.71.02 — merged `3be1ee8` 2026-07-19 (planning review re-ran the gate: 1597 passed / 100 %; CI + CodeQL green; Trivy gate red by design on 22 pre-existing base-image CVEs → row H / S130) |
| [sprint-130](sprint-130-base-image.md) | — | **MERGED** 0.71.03 — merged `8aefe2a` 2026-07-19 (all 14 `s130-test` images built/pushed and Trivy-green in run `29681635979`; post-merge `build-images` on main GREEN; fleet deployed at `:s130` same day) |
| [sprint-131](sprint-131-blast-radius.md) | — | **MERGED** — merged to `main` in `0ca74596` (item 22 review, 2026-09-23) |
| [sprint-132](sprint-132-mutation-testing.md) | — | **MERGED** — merged to `main` in `15c23d6f` (item 22 review, 2026-09-23) |
| [sprint-133](sprint-133-servicebus-sas.md) | — | **MERGED** — merged to `main` in `160641f3` (item 22 review, 2026-09-23) |
| [sprint-134](sprint-134-assertion-hardening.md) | — | **MERGED** — merged to `main` in `d8312605` (item 22 review, 2026-09-23) |
| [chore-wsl2-dev-env](chore-wsl2-dev-env.md) | WSL2 development environment — keep PowerShell, add a WSL2 dev loop and LF normalisation | **SPEC** — never executed; merge `7127e720` carried only its packaging and LAW-06 records |
| [sprint-135](sprint-135-unified-decision-run.md) | — | **MERGED** 0.74.00 — merged `1b858e7`, fleet `:s136` |
| [sprint-136](sprint-136-realized-pnl-and-gate-integrity.md) | — | **MERGED** 0.75.00 — merged `b435183`, fleet `:s141` |
| [sprint-137](sprint-137-exit-authority.md) | — | **MERGED** 0.76.00 — merged `29a36f4`, fleet `:s141` |
| [sprint-138](sprint-138-broker-native-stops.md) | — | **MERGED** — merged to `main` in `ca57fff0` (item 22 review, 2026-09-23) |
| [sprint-143](sprint-143-graph-vocabulary.md) | — | **MERGED** 0.79.00 — merged `798bfd4`, `make ci` 1841 passed / 100.00% |
| [sprint-144](sprint-144-vocabulary-live.md) | — | **MERGED + ENABLED** 0.84.04 - guard armed on the fleet 2026-07-31 (`:s152`, `GRAPH_VOCABULARY_B64` set and read back byte-identical on all 14 targets). Three undeclared edge signatures were found and closed first |
| [sprint-145](sprint-145-exit-replay-append-safe.md) | — | **MERGED** 0.80.02 — merged `2c49f88`, `make ci` 1856 passed / 100.00% |
| [sprint-146](sprint-146-unprotected-position.md) | — | **MERGED** 0.80.03 — merged `7b06662`, `make ci` 1877 passed / 100.00%, remote CI + Security Findings green |
| [sprint-147](sprint-147-fresh-book-before-decision.md) | — | **MERGED** 0.81.00 — merged `2989acb`, `v0.81.00` |
| [sprint-148](sprint-148-decision-valid-one-session.md) | — | **MERGED** 0.82.00 — merged `314fb8b`, `v0.82.00` |
| [sprint-149](sprint-149-volatility-scaled-tolerance.md) | — | **MERGED** 0.83.00 — merged `eee68d1`, `v0.83.00` |
| [sprint-150](sprint-150-volatility-scaled-stops.md) | — | **MERGED** 0.84.00 — merged, `v0.84.00` |
| [sprint-151](sprint-151-drop-sweep-append-safe.md) | — | **MERGED + DEPLOYED** 0.84.01 - merged `8f57f5f`, `v0.84.01` |
| [sprint-152](sprint-152-law-amendment-cycle.md) | — | **MERGED** - merged `4524da5` |
| [sprint-153](sprint-153-deliberator-agent.md) | — | **MERGED** 0.85.00 — merged `f32581a`, `v0.85.00` |
| [sprint-155](sprint-155-bounded-retry-and-fault-containment.md) | — | **MERGED** 0.85.01 - merged `4091d6c`, `v0.85.01` |
| [chore-deploy-pack-off-the-command-line](chore-deploy-pack-off-the-command-line.md) | 🔴 **The `:s155` deploy failed on all 15 agents and the script said `Fleet deployed` and exited 0.** | **MERGED** 0.85.05 — merged `976d27e` |
| [sprint-154](sprint-154-fill-refresh-terminal.md) | — | **MERGED** 0.84.05 - merged `676362a`, `v0.84.05` |
| [chore-exec-fail-03-coverage](chore-exec-fail-03-coverage.md) | 🟠 **A clause was flipped green by shrinking it to fit the test.** | **MERGED** 0.85.06 — `EXEC-FAIL-03` 🟩, execution **30 → 31 / 57**. All three conjuncts observed failing on planted defects (DL-70) |
| [sprint-156](sprint-156-law-coverage-is-checkable.md) | — | **MERGED** 0.86.00 — merged `23ae35f`, `v0.86.00` |
| [sprint-158](sprint-158-fail-open-must-be-loud.md) | — | **MERGED** 0.86.01 — merged `8be1570`, `v0.86.01` |
| [sprint-159](sprint-159-tests-never-transact.md) | — | **MERGED** 0.86.03 — merged `56a157b`, residue closed in `a8cb973` / `0.86.04`. Closes hardening row T |
| [sprint-160](sprint-160-shadow-book.md) | — | **MERGED** `2865c5e` / `0.87.00` |

**S160 revision 2 (2026-08-06).** Revision 1 was stopped at the law-first gate and the stop was correct: no locked agent constitution owns a `RecommendationOutcome` label — `RPT-IDN-02` enumerates exactly `Snapshot`, `TradeNarrative`, `ReportSnapshotResult`, and `RPT-NEV-02` restricts the reporter to its own labels (both verified independently). **The spec was wrong, not the law.** Revision 1 told the implementer to *decide which agent owns the label* while assuming some agent should; none should, because the outcome should never have been persisted — every input is already an immutable fact, so the forward return is a computation, not an observation, and a stored copy can only drift from its own inputs (the mistake ADR-0015 §1 recorded when the monitor wrote `pnl_cents`). Revision 2 ships it as a **read-only derivation that writes nothing**, the pattern `accept.py`, `trace_run.py` and `observatory.py` already use — verified: **zero** `merge_node`/`add_edge` calls between them. Items 2 and 6 rewritten, tests B1/B3 dropped, B4 promoted to the sprint-defining assertion (*the derivation writes nothing*, watched failing on a planted write). **DRIFT-034 stays open on purpose** — routing around the gap does not close it, and the next artifact that genuinely must persist will hit the same wall.
| [sprint-161](sprint-161-pm-knows-what-it-paid.md) | — | **MERGED** `802b1c6` / `0.88.00` |
| [sprint-162](sprint-162-rejections-name-every-gate.md) | — | **MERGED** 0.89.00 — merged `ecde86d`, `v0.89.00` |
| [sprint-163](sprint-163-an-exit-cancels-its-own-stop.md) | — | **MERGED** 0.89.01 — merged `a46449e`, `v0.89.01` |
| [sprint-164](sprint-164-a-cancelled-stop-can-be-replaced.md) | — | **MERGED** 0.89.02 — merged `f3b2fcf`, `v0.89.02` |
| [sprint-165](sprint-165-score-every-name-not-five.md) | — | **MERGED** 0.89.03 — merged `34ca6ae`, `v0.89.03` |
| [chore-deploy-s158](chore-deploy-s158.md) | Retag the fleet `:s155` → `:s158` so the deliberation acceptance checks can see their own facts — **`up`, not an image-only retag**: S158 added three properties to a property-enforced label, so image and vocabulary pack had to move as one unit | **MERGED** — executed 2026-08-04. 16/16 apps + job on tag, pack read back byte-identical `dab0623b…` on all 17 targets |
| [chore-flatten-and-resize](chore-flatten-and-resize.md) | Clear the deadlock: raise the analyst's `exit_confidence_floor` above the highest held confidence so all 10 positions exit through the **designed ADR-0017 rail**, then resize to small parcels across many slots. **Config-only — no code, no branch, no version bump** | **MERGED** — executed 2026-08-07 on `:s164` after S163 + S164 unblocked it. All 10 emitted `sell`, `submitted=10 rejected=0` |
| [chore-teardown-leaves-no-orphans](chore-teardown-leaves-no-orphans.md) | 🔴 **A teardown that under-deletes exits 0.** | **MERGED** 0.89.04 — merged `9d6243c`, gate proven on `70426300…`. Tooling only, nothing deployed |
| [chore-split-modules-before-the-block](chore-split-modules-before-the-block.md) | Split the three modules S162 trimmed to fit rather than split — `gate_report.py` 198, `trading_observatory_views.py` 198, `risk.py` 193 against a 200-line hard block | **MERGED** 0.89.05 — all three split into seven modules, every one under the 150-line warn line |
| [chore-one-sector-rejection](chore-one-sector-rejection.md) | Delete `SectorBook.rejection`, an exact duplicate of the sector gate-to-reason mapping called only by tests | **MERGED** 0.89.06 — the reason strings now exist in one place. 🚨 Dead production code at **100 % coverage** |
| [sprint-166](sprint-166-the-veto-gates-buys.md) | — | **MERGED** — `v0.89.07`, 2026-08-08. A buy-carrying PMRun is held unconsumed for a bounded grace (`deliberation_grace_seconds`, default 900) |
| [sprint-167](sprint-167-a-fault-count-cannot-lie.md) | — | **MERGED** — `v0.89.08`, 2026-08-08 |
| [sprint-169](sprint-169-one-switch-and-a-deploy-that-keeps-it.md) | — | **MERGED `0.90.10`** (2026-08-14) — an unset model resolves its default from the provider and `role_models` records the **resolved** name |
| [sprint-170](sprint-170-one-llm-adapter-in-the-plumbing.md) | 🚨 **The LLM layer is half in the substrate.** The port (`kernel/llm.py`) and the `LLMCall` ledger (`kernel/llm_ledger.py`) are kernel and both agents route through them — but the vendor adapters and provider selection are not, and are duplicated: two `AnthropicLLMClient` classes differing in **one method** (free-text vs tool-use). So S168's OpenAI fallback exists **only for the deliberator**; the operator can call Anthropic and nothing else while that key is usage-limited until 2026-09-01, and `surfaces/dashboard/chat_binding.py` imports the agent's adapter directly | **SPEC** — target `0.90.03` (retargeted 2026-08-11). One adapter set + factory in `kernel/`, the operator gains the same provider switch and an `openai-api-key` grant, the surface stops reaching into an agent. Opens [DL-101](../design-log.md) |
| [sprint-171](sprint-171-a-reply-must-answer-its-own-request.md) | — | **MERGED** 0.90.01 — merged `9a22102`, `v0.90.01` |
| [sprint-171-HANDOVER](sprint-171-HANDOVER.md) | — | **MERGED** — companion to S171, which merged (0.90.01) |
| [chore-openai-cutover](chore-openai-cutover.md) | **S168's provider switch cannot take effect yet.** | **MERGED** 2026-08-08 — merged `8b30624` |
| [sprint-172](sprint-172-independent-debates-run-independently.md) | — | **MERGED** — `5bf72c9` (cited by its README row) is on `main` (item 22 review, 2026-09-23) |
| [sprint-173](sprint-173-a-verdict-must-be-reproducible.md) | — | **MERGED** — `f875f525` on `main` (fix(s173): a round is split by payload bytes, because one 74 MB POST d) (item 22 review, 2026-09-23) |
| [sprint-174](sprint-174-an-indicator-gets-the-history-it-declares.md) | — | **MERGED** `0.90.07`, 2026-08-12 — merged `0916a1b` (residue fixes through `68c3db6`). Spec packaged 2026-08-12 |
| [sprint-175](sprint-175-the-veto-says-only-what-it-can-prove.md) | — | **MERGED** `0.90.08`, 2026-08-13 — merged `b90c09f`. Spec packaged 2026-08-13 |
| [sprint-176](sprint-176-a-partial-fill-must-be-able-to-finish.md) | — | **MERGED** `0.90.09`, 2026-08-13 — merged `57f540f`. Spec packaged 2026-08-13 |
| [sprint-177](sprint-177-every-number-names-its-unit.md) | — | **MERGED** `0.90.12`, 2026-08-15 — merged `bc2a1ee`. Spec packaged 2026-08-15 |
| [sprint-178](sprint-178-the-health-signal-must-be-able-to-go-green.md) | — | **MERGED** `0.90.13`, 2026-08-18 — merged `fd802c2`. Spec packaged 2026-08-15 |
| [sprint-179](sprint-179-a-fault-must-be-able-to-stop-being-an-incident.md) | — | **MERGED** `0.90.14`, 2026-08-18 — merged `4c8eeb0`, gate proven |
| [sprint-180](sprint-180-a-deploy-record-must-name-the-commit-that-was-built.md) | — | **MERGED** `0.94.07`, 2026-09-04 — merged `5359667` (CodeQL follow-up `fc2c799`, `GATE PROVEN` for `2d1e7ec`). Spec packaged 2026-08-18 |
| [sprint-181](sprint-181-an-untracked-order-is-reported-once.md) | — | **MERGED** `0.90.15`, 2026-08-19 — merged `7ffc730`. Spec packaged 2026-08-19 from the `sched-2026-08-18` diagnosis |
| [sprint-182](sprint-182-a-new-position-is-protected-on-the-run-that-opens-it.md) | — | **MERGED** `0.90.16`, 2026-08-20 — merged `2fc0672`. Spec packaged 2026-08-20 |
| [sprint-183](sprint-183-a-gate-that-did-not-run-says-so.md) | — | **MERGED** `0.91.02`, 2026-08-22 — merged `4187770`. Spec packaged 2026-08-20 from [DL-119](../design-log.md) |
| [sprint-184](sprint-184-one-issuer-is-one-bet.md) | — | **MERGED** `0.91.00`, 2026-08-20 — merged `18c41b1` |
| [sprint-185](sprint-185-the-veto-posture-is-declared-not-arithmetic.md) | — | **MERGED** — `5bea06d` (cited by its README row) is on `main` (item 22 review, 2026-09-23) |
| [sprint-186](sprint-186-a-headline-about-twenty-companies-is-not-news-about-one.md) | — | **MERGED** `0.92.01`, 2026-08-24 — merged `4b0daaf`. Spec packaged 2026-08-22 from work-queue item 26 |
| [sprint-187](sprint-187-a-parameter-is-declared-once.md) | — | **MERGED** `0.92.02`, 2026-08-30 — merged `7d36771`. Spec packaged 2026-08-22 from work-queue item 29 |
| [sprint-188](sprint-188-a-credential-is-tested-before-it-is-handed-over.md) | — | **MERGED** `0.93.00`, 2026-08-30 — merged `5dec736` (branch tip `108475c`, tagged `v0.93.00`) |
| [sprint-189](sprint-189-an-empty-answer-says-why-it-is-empty.md) | — | **MERGED** `0.94.00`, 2026-08-31 — merged `aedb8d4`. Spec packaged 2026-08-30 from work-queue item 35, after measuring it |
| [sprint-190](sprint-190-one-liveness-question-one-answer.md) | — | **MERGED** `0.94.02`, 2026-08-31 — merged `193e71b`. Spec packaged 2026-08-31 from work-queue items 32 + 20 + 12 |
| [sprint-191](sprint-191-a-quiet-night-gets-the-same-verdict-twice.md) | — | **MERGED** `0.94.03`, 2026-09-01 — merged `97e9fb5`. Spec packaged 2026-09-01 from work-queue item 38 |
| [sprint-192](sprint-192-a-reply-that-arrives-late-is-still-an-answer.md) | 🚨 **S172's concurrency loses peer replies and two-thirds of its speedup.** Measured live 2026-09-01 ([DL-140](../design-log.md)) at `debate_concurrency=4` over 15 orders: **13 of 15** debated, **2 failed open** (`no deliberator peer reply received`), **6 peer replies dead-lettered**, and concurrency came out **~1.5x, not 4x**. 🟩 The run was clean — 69 `LLMCall` rows all `claude-opus-5`, all `stop_reason=end_turn`, mean latency **16.4 s** against a 120 s timeout — so no call was slow and the fault is in reply routing or peer capacity. 🚨 **The sprint's job is diagnosis, not a fix:** three explanations are live and need different remedies — late replies dead-lettered after `expecting()` drops the id on timeout; peer KEDA lag queueing the first burst; or manager-side serialisation on a shared receiver pulling one message per slice. 🪤 **Do not start by rewriting the inbox** — its sibling-stashing test passes. 🪤 **A quiet run is not a fixed run:** assert `real_debate_count == 15`, never the absence of warnings, or `DLIB-NEV-06` is violated by the fix itself | **SPEC** — packaged 2026-09-01 straight off the measurement, branched from `sprint-172-k4-on-s190` rather than `main`. `DL-142` to be filed with it. Target next available PATCH at merge, deliberately unpinned |
| [sprint-193](sprint-193-a-shim-that-never-runs-is-not-a-shim.md) | — | **MERGED** `0.94.04`, 2026-09-02 — merged `a9603d7` |
| [sprint-194](sprint-194-a-number-nobody-records-is-a-number-nobody-has.md) | — | **MERGED** `0.94.05`, 2026-09-02 — merged `e0a144f` |
| [sprint-195](sprint-195-the-beta-cap-gates-on-a-benchmark-it-actually-has.md) | — | **MERGED** `0.94.09`, 2026-09-04 — merged `6b82092` + image fix `92597aa`, `GATE PROVEN` for `92597aa` |
| [sprint-196](sprint-196-a-filter-that-can-answer-says-so.md) | — | **MERGED** `0.94.10`, 2026-09-04 — merged `41b9785`, `GATE PROVEN`, deployed `s196`. Live-proven: `skipped: NONE` |
| [sprint-197](sprint-197-a-gate-says-what-it-examined.md) | — | **MERGED** `0.95.03`, 2026-09-05 — merged `dc79d05`, deployed `s198`. New clause `PM-OBS-03`, PM laws **v1.4** |
| [sprint-198](sprint-198-a-stop-we-never-measured.md) | — | **MERGED** `0.96.00`, 2026-09-05 — merged `b2fc22b`, deployed `s198`. `ANALYST_STOP_TARGET_MODE=scaled`, new clause `ANLZ-OBS-05` |
| [sprint-199](sprint-199-a-token-count-comes-from-the-vendor.md) | — | **MERGED** — `2e9355ac` on `main` (fix(s199): a recorded LLM cost is the provider's own number, and says) (item 22 review, 2026-09-23) |
| [sprint-200](sprint-200-a-prompt-says-which-code-rendered-it.md) | — | **MERGED** — `7761735a` on `main` (fix(s200): a recorded prompt names the code that rendered it, and the) (item 22 review, 2026-09-23) |
| [sprint-201](sprint-201-a-verifier-is-not-blind-where-its-subject-is.md) | — | **MERGED** — `7c4f11b3` on `main` (fix(s201): a teardown's self-check is not blind where the teardown is) (item 22 review, 2026-09-23) |
| [sprint-202](sprint-202-a-probe-that-cannot-fail-is-not-an-entry-condition.md) | — | **MERGED** — `c1ff150e` on `main` (feat(s202): a credential probe that cannot fail is not an entry condit) (item 22 review, 2026-09-23) |
| [sprint-203](sprint-203-a-check-that-cannot-fail-says-so.md) | — | MERGED `e890f93`, deployed `s203` |
| [sprint-204](sprint-204-every-clause-declares-how-it-is-proven.md) | — | MERGED `24d61f0` |
| [sprint-205](sprint-205-a-type-clause-names-the-fields-it-requires.md) | — | **MERGED** — `af75079` (cited by its own MERGED line) is on `main` (item 22 review, 2026-09-23) |
| [sprint-206](sprint-206-a-rendered-verdict-names-the-check-that-produced-it.md) | — | MERGED (`0.98.04`) |
| [sprint-207](sprint-207-a-bound-cites-the-evidence-that-set-it.md) | — | **MERGED** — `d0b4cee` (cited by its own MERGED line) is on `main` (item 22 review, 2026-09-23) |
| [sprint-208](sprint-208-a-risk-gate-says-what-it-can-reject.md) | — | MERGED `d43280e` · DEPLOYED `s208` |
| [sprint-209](sprint-209-a-stop-that-fired-is-not-a-mismatch.md) | — | MERGED `032cd8e` · DEPLOYED `s209` · live proof met |
| [sprint-210](sprint-210-a-concentration-gate-divides-by-the-book-it-measures.md) | — | MERGED `1d515d8` · DEPLOYED `s210` · live check discharged |
| [sprint-211](sprint-211-reward-risk-compares-two-measured-quantities.md) | — | MERGED `7d3ff51` · DEPLOYED `s211` · live check discharged |
| [sprint-212](sprint-212-a-trace-says-why-nothing-was-submitted.md) | — | MERGED `b275d87` · no deploy (tooling) · live check discharged |
| [sprint-213](sprint-213-a-regime-says-what-vix-it-measured.md) | — | MERGED `028382d` · DEPLOYED `s215` · live `vix_status` owed |
| [sprint-214](sprint-214-a-revise-is-a-finding-an-overturn-is-a-block.md) | — | MERGED `1a6f342` · DEPLOYED `s214` · fills pending |
| [sprint-215](sprint-215-a-build-is-evidence-for-its-commit-and-its-tag.md) | — | MERGED `5ef4a4c` · no deploy (tooling) · live check discharged |
| [sprint-216](sprint-216-every-text-file-is-lf.md) | — | MERGED `9e39e40` · no deploy (repo hygiene) |
| [sprint-217](sprint-217-the-master-checks-the-whole-fleet.md) | — | MERGED `f252dca` · DEPLOYED `s219` |
| [sprint-218](sprint-218-a-broken-fleet-gets-no-run.md) | — | MERGED `69f3601` · DEPLOYED `s219` |
| [sprint-219](sprint-219-the-human-is-told-and-can-answer.md) | — | MERGED `25bd053` · DEPLOYED `s219` · notice path unfired |
| [sprint-220](sprint-220-a-correlated-issuer-counts-in-proportion.md) | — | MERGED `f3993d6` · tag `v0.103.00` · full `up` + live proof owed |
| [sprint-221](sprint-221-a-rule-the-repo-states-is-a-rule-the-gate-enforces.md) | — | MERGED `863574e` · tag `v0.103.01` · no deploy |
| [sprint-222](sprint-222-one-llm-adapter-lives-in-the-kernel.md) | — | MERGED `7d5528e` · tag `v0.103.02` · no deploy |
| [sprint-223](sprint-223-an-envelope-says-what-it-checked.md) | — | **MERGED** — `b18014e7` on `main` (fix(s223): an envelope names the value it checked and cannot exceed it) (item 22 review, 2026-09-23) |
| [sprint-224](sprint-224-a-spec-says-whether-it-was-built.md) | — | MERGED `c33985b` · tag `v0.106.00` · no deploy |
| [chore-an-accepted-advisory-re-checks-itself](chore-an-accepted-advisory-re-checks-itself.md) | **The one accepted CVE had no expiry and nothing re-checked it — and the CI ignore had never suppressed anything, because CI audits `uv sync --frozen` and the package arrives via an extra it does not install.** | MERGED `750ac98` · tag `v0.107.00` · no deploy |
| [sprint-225](sprint-225-a-stop-says-which-lineage-protected-it.md) | — | MERGED `fe26574e` · tag `v0.108.00` · **deployed `s225`** (full `up`) |
| [sprint-226](sprint-226-a-run-says-whether-the-book-beat-the-index.md) | — | MERGED `e8959675` · tag `v0.110.00` · not deployed |
| [sprint-227](sprint-227-an-llm-outage-holds-the-buys-not-the-run.md) | — | MERGED `a4ab16d5` · tag `v0.111.00` · deployed `s227` (`3b960066`, with the DL-218 image fix) |
| [sprint-228](sprint-228-the-operator-sees-whether-the-book-beats-the-index.md) | — | MERGED `d07be9e8` · tag `v0.112.00` · no deploy |
| [sprint-229](sprint-229-every-component-that-decides-answers-to-a-law-book.md) | — | MERGED `a372b48f` · tag `v0.111.02` · no deploy (docs, law books, gate scripts, test docstrings) |
| [sprint-230](sprint-230-a-stop-rests-where-the-pm-decided.md) | — | MERGED `b96f7a70` · tag `v0.111.03` · deployed `s230` 2026-09-25 (live replace check proven) |
| [sprint-231](sprint-231-the-replay-universe-is-the-index-as-it-stood.md) | — | MERGED `5132e7d6` · tag `v0.113.00` · 2026-09-26 · coverage 99.68 %, identity 🔴 on 2 lines (E17.2b owed) |
| [sprint-232](sprint-232-the-substrate-imports-nothing-from-the-pack.md) | — | MERGED `f685260e` · tag `v0.114.01` · deployed `s232` 2026-09-26 · live boot 🟩 |
| [sprint-233](sprint-233-a-replay-line-holds-one-issuers-prices.md) | — | MERGED `b13e3ba7` · tag `v0.113.01` · 2026-09-26 · live build 🟩 99.99 %, identity checked |
| [sprint-234](sprint-234-the-operator-hears-once-a-day-what-the-run-did.md) | — | MERGED `76e226d5` · tag `v0.114.00` · deployed `s234` 2026-09-26 · first brief sent on `sched-2026-09-28` |
| [sprint-235](sprint-235-the-pipeline-replays-a-day-it-has-not-seen.md) | — | MERGED `21e940af` · tag `v0.116.00` · 2026-09-27 · live rebuild 🟩, ten-year smoke replay (not a verdict) |
| [sprint-236](sprint-236-the-dashboard-says-how-long-it-ran-without-a-human.md) | — | MERGED `c0cedfb9` · tag `v0.115.00` · 2026-09-27 · live read 🟩, matched by an independent recomputation |
| [sprint-237](sprint-237-on-the-fleets-own-inputs-the-replay-decides-what-the-fleet-decided.md) | — | MERGED `14e02002` · tag `v0.117.00` · 2026-09-27 · live check: the replay equals live on the six latest sessions |
| [sprint-238](sprint-238-a-bar-carries-the-whole-tapes-volume.md) | — | MERGED `a5c43112` · tag `v0.117.03` · 2026-09-28 · F1–F3 🟩 live (SIP, 0 volume drops, cap binds at 25) |
| [sprint-239](sprint-239-the-forecaster-states-how-likely-a-buy-reaches-its-target.md) | — | MERGED `0.118.00` (`3eb68b0d`, tag `v0.118.00`) and DEPLOYED `s239` (full `up`), 2026-09-28 |
| [sprint-240](sprint-240-the-pm-weighs-its-book-at-the-runs-own-marks.md) | — | MERGED `0.117.05`, fast-forwarded to `dc90a352`, tag `v0.117.05`, 2026-09-28 |
| [sprint-241](sprint-241-each-barrier-claim-is-settled-and-scored.md) | — | MERGED 2026-09-29 — `e6891411`, tag `v0.119.00`, on `main` |
| [sprint-242](sprint-242-a-poll-downloads-only-the-work-it-takes.md) | — | MERGED 2026-09-29 — `f704907c`, tag `v0.119.01`, GATE PROVEN `f704907c` |
| [sprint-243](sprint-243-a-real-day-in-history-never-drops-a-name.md) | — | MERGED 2026-09-29 — `7e157697`, 0.119.02, tag `v0.119.02`, GATE PROVEN `9391b12b`, Windows `make ci` 3,648 passed / 100.00 % |
| [sprint-244](sprint-244-every-agent-activates-on-a-busy-or-sleeping-master.md) | — | MERGED 2026-09-29 — `a6fbae1e`, 0.119.03, tag `v0.119.03`, GATE PROVEN `a6fbae1e`, Windows `make ci` 3,687 passed / 100.00 % |
| [sprint-245](sprint-245-every-fact-the-referee-is-told-is-pinned-to-the-code.md) | — | MERGED 2026-09-30 — `0.119.05`, fast-forwarded to `d1ba474f`, tag `v0.119.05`, GATE PROVEN `d1ba474f` |
| [sprint-246](sprint-246-every-debate-turn-records-how-it-read-the-evidence.md) | — | MERGED 2026-09-30 — `0.120.00`, fast-forwarded to `0ac9f96b`, tag `v0.120.00`, GATE PROVEN `0ac9f96b` |
| [sprint-248](sprint-248-a-divergence-is-critical-only-when-it-survived-a-run.md) | — | MERGED 2026-10-01 — `0.120.02`, fast-forwarded to `09699ad0`, tag `v0.120.02`, GATE PROVEN `09699ad0` (CI, CodeQL, Security Findings) |
| [sprint-249](sprint-249-a-runs-market-window-ends-on-its-as-of.md) | — | MERGED 2026-10-01 — `0.120.03`, fast-forwarded to `f3956bac`, tag `v0.120.03`, GATE PROVEN `f3956bac` (CI, CodeQL, Security Findings) |
| [sprint-250](sprint-250-a-replays-excess-return-comes-with-an-interval-and-a-verdict.md) | — | MERGED 2026-10-01 — `0.121.00`, fast-forwarded to `96b03d52`, tag `v0.121.00`, GATE PROVEN `96b03d52` (CI, CodeQL, Security Findings) |
| [sprint-251](sprint-251-every-open-drift-row-is-decided.md) | — | MERGED 2026-10-02 — `0.121.01`, fast-forwarded to `d526faf4`, tag `v0.121.01`, GATE PROVEN `d526faf4` (CI, CodeQL, Security Findings) |
| [sprint-252](sprint-252-every-finder-fetches-only-its-pending-work.md) | — | MERGED 2026-10-02 — `0.121.03`, fast-forwarded to `dd22b348`, tag `v0.121.03`, GATE PROVEN `dd22b348` (CI, CodeQL, Security Findings) |
| [sprint-253](sprint-253-a-runs-snapshot-counts-what-the-broker-filled.md) | — | MERGED 2026-10-02 — `0.121.02`, fast-forwarded to `4152ebd2`, tag `v0.121.02`, GATE PROVEN `4152ebd2` (CI, CodeQL, Security Findings) |
| [chore-three-scripts-leave-the-size-baseline](chore-three-scripts-leave-the-size-baseline.md) | **Three frozen scripts sit within six lines of the 200-line block and none has left the baseline since it froze (2026-09-23).** | MERGED 2026-10-08 — no bump, fast-forwarded to `7bbf8737`, GATE PROVEN `7bbf8737` (CI, CodeQL, Security Findings) |
| [sprint-254](sprint-254-each-debater-turn-is-run-by-dspy-and-the-prompt-does-not-change.md) | — | MERGED 2026-10-07 — `0.122.00`, fast-forwarded to `228e16c1`, tag `v0.122.00`, GATE PROVEN `228e16c1` (CI, CodeQL, Security Findings) |
| [sprint-255](sprint-255-the-packet-states-the-score-arithmetic.md) | — | MERGED 2026-10-08 — `0.123.00`, fast-forwarded to `fec365a1`, tag `v0.123.00`, GATE PROVEN `fec365a1` (CI, CodeQL, Security Findings) |
| [sprint-256](sprint-256-a-served-request-is-settled-when-it-is-taken.md) | — | MERGED 2026-10-08 — `0.123.01`, fast-forwarded to `b3f1ee1f`, tag `v0.123.01`, GATE PROVEN `b3f1ee1f` (CI, CodeQL, Security Findings) |
| [sprint-257](sprint-257-a-debaters-turn-may-write-16384-output-tokens.md) | — | MERGED 2026-10-08 — `0.123.02`, fast-forwarded to `b0831f64`, tag `v0.123.02`, GATE PROVEN `b0831f64` (CI, CodeQL, Security Findings) |
| [sprint-258](sprint-258-a-law-rows-numbers-are-compared-with-the-code.md) | — | MERGED 2026-10-08 — `0.123.03`, fast-forwarded to `b9ea3038`, tag `v0.123.03`, GATE PROVEN `b9ea3038` (CI, CodeQL, Security Findings) |
| [sprint-259](sprint-259-the-eight-excused-law-rows-state-the-codes-bounds.md) | — | MERGED 2026-10-08 — `0.123.04`, fast-forwarded to `49146e40`, tag `v0.123.04`, GATE PROVEN `49146e40` (CI, CodeQL, Security Findings) |
| [sprint-260](sprint-260-debates-at-once-lose-no-reply-and-the-repo-can-show-it.md) | — | MERGED 2026-10-09 — `0.124.00`, fast-forwarded to `19239d25`, tag `v0.124.00`, GATE PROVEN `19239d25` (CI, CodeQL, Security Findings) |
| [sprint-262](sprint-262-the-llm-vendor-is-one-declared-value-and-one-command-applies-it.md) | — | MERGED 2026-10-09 — `0.125.00`, fast-forwarded to `d01b71b3`, tag `v0.125.00`, GATE PROVEN |
| [sprint-263](sprint-263-the-operators-chat-makes-its-tool-call-on-openai.md) | — | MERGED 2026-10-09 — `0.125.01`, fast-forwarded to `9df7dacd`, tag `v0.125.01`, GATE PROVEN |
| [sprint-264](sprint-264-a-cut-off-reply-is-recorded-and-the-chat-says-so.md) | — | MERGED 2026-10-10 — `0.125.02`, fast-forwarded to `cc050bba`, tag `v0.125.02`, GATE PROVEN |
| [sprint-265](sprint-265-a-failed-chat-request-is-audited-and-says-why.md) | — | MERGED 2026-10-11 — `0.125.03`, fast-forwarded to `c32398fc`, tag `v0.125.03`, GATE PROVEN |
| [sprint-266](sprint-266-a-runs-barrier-history-ends-on-its-as-of.md) | — | MERGED 2026-10-11 — `0.125.04`, fast-forwarded to `b1580076`, tag `v0.125.04`, GATE PROVEN |
| [sprint-267](sprint-267-a-tag-is-proven-from-any-attempt-of-its-build.md) | — | MERGED 2026-10-11 — `0.125.05`, fast-forwarded to `475dba3c`, tag `v0.125.05`, GATE PROVEN |
| [sprint-268](sprint-268-an-intent-that-lacks-what-its-family-needs-is-refused.md) | — | MERGED 2026-10-11 — `0.125.06`, fast-forwarded to `e9f4f4a8`, tag `v0.125.06`, GATE PROVEN |
| [sprint-261](sprint-261-a-tracker-over-its-byte-limit-fails-make-ci.md) | — | MERGED 2026-10-11 — no version bump, fast-forwarded to `be7594cb`, GATE PROVEN `be7594cb` (CI, CodeQL, Security Findings) |
| [sprint-269](sprint-269-a-null-parameter-is-no-value.md) | — | MERGED 2026-10-11 — `0.125.07`, fast-forwarded to `4b536d7e`, tag `v0.125.07`, GATE PROVEN |
| [sprint-270](sprint-270-the-deploy-defaults-are-the-live-wake-window.md) | — | MERGED 2026-10-12 — `0.125.08`, fast-forwarded to `5d242a8e`, tag `v0.125.08`, GATE PROVEN |
| [sprint-271](sprint-271-a-full-up-creates-the-master-with-its-probes.md) | — | MERGED 2026-10-13 — no version bump, fast-forwarded to `9eb1325f`, GATE PROVEN (CI, CodeQL, Security Findings) |
| [sprint-272](sprint-272-a-container-ends-cleanly-on-the-stop-signal.md) | — | MERGED 2026-10-14 — `0.125.09`, fast-forwarded to `497293b8`, tag `v0.125.09`, GATE PROVEN `497293b8` (CI, CodeQL, Security Findings) |
| [sprint-273](sprint-273-the-secrets-scan-reads-every-file-as-utf-8.md) | — | MERGED 2026-10-14 — no version bump, fast-forwarded to `25a0129d`, GATE PROVEN (CI, CodeQL, Security Findings) |
| [sprint-274](sprint-274-a-full-up-keeps-the-masters-live-start.md) | — | MERGED 2026-10-14 — `0.125.10`, fast-forwarded to `17655eea`, tag `v0.125.10`, GATE PROVEN (CI, CodeQL, Security Findings) |
| [sprint-275](sprint-275-the-operator-hears-when-a-container-fails.md) | — | MERGED 2026-10-14 — `0.126.00`, fast-forwarded to `82909a54`, tag `v0.126.00`, GATE PROVEN `82909a54` (CI, CodeQL, Security Findings) |
| [sprint-276](sprint-276-a-debater-runs-on-the-first-llm-that-works.md) | — | MERGED 2026-10-15 — `0.127.00`, fast-forwarded to `fe6da5ac`, tag `v0.127.00`, GATE PROVEN `fe6da5ac` |
| [sprint-277](sprint-277-a-refused-request-is-answered-by-the-next-llm.md) | — | MERGED 2026-10-15 — `0.128.00`, fast-forwarded with S278 to `9781b4e1` (S277's own commit `6a5742c8`, tag `v0.128.00`), GATE PROVEN `6a5742c8` (CI, CodeQL, Security Findings) |
| [sprint-278](sprint-278-a-failure-the-platform-logs-is-an-alarm.md) | — | MERGED 2026-10-15 — `0.128.01`, fast-forwarded to `9781b4e1` (tag `v0.128.01`), GATE PROVEN `9781b4e1` (CI, CodeQL, Security Findings) |
| [sprint-279](sprint-279-a-pass-reads-each-label-once.md) | — | MERGED 2026-10-15 — `0.128.02`, fast-forwarded to `eae68f28` (tag `v0.128.02`), GATE PROVEN `eae68f28` (CI, CodeQL, Security Findings) |
| [sprint-280](sprint-280-a-partly-filled-order-is-a-fill-of-its-part.md) | — | MERGED 2026-10-16 — `0.128.03`, fast-forwarded to `85752f1a`, tag `v0.128.03`, GATE PROVEN `85752f1a` (CI, CodeQL, Security Findings) |
| [sprint-281](sprint-281-a-replay-arm-declares-how-its-positions-exit.md) | — | MERGED 2026-10-16 — fast-forwarded to `f4e621af`, no bump, no tag, GATE PROVEN `f4e621af` (CI, CodeQL, Security Findings) |
| [sprint-282](sprint-282-each-exit-arm-is-scored-against-stops-only-on-the-same-days.md) | — | MERGED 2026-10-16 — fast-forwarded to `50d29eee`, no bump, no tag, GATE PROVEN `50d29eee` (CI, CodeQL, Security Findings); F1 passed at no cost (the twelve pilot arms score byte for byte as the prototype); no deploy (scripts only) |
| [sprint-283](sprint-283-no-broker-read-is-cut-at-a-page.md) | — | MERGED 2026-10-17 — `0.128.04`, fast-forwarded to `b8ba4b32`, tag `v0.128.04`, GATE PROVEN `71396ec3` and `b8ba4b32` (CI, CodeQL, Security Findings); F1 passed at no cost (the same writes as `main`, broker answers 693 → 104 KB); **deployed as `s283` 2026-10-17** on the operator's word (image-only retag, rollback `s280`); **F2 PASSED** (four limbs 2026-10-20, the stop limb 2026-11-13); work-queue 134 closed |
| [sprint-284](sprint-284-a-headline-counts-only-for-the-company-it-names.md) | — | MERGED 2026-10-20 — `0.128.06`, fast-forwarded to `f7e7ac21`, tag `v0.128.06`, GATE PROVEN `f7e7ac21` (CI, CodeQL, Security Findings); F1 passed at no cost (nine nights byte for byte the prototype's: CL on 10-12 and 10-19, nothing else); **deployed as `s284` 2026-10-20** on the operator's word (image-only retag, rollback `s283`; restarts the fidelity count); F2 PASS 2026-10-21 |
| [sprint-285](sprint-285-the-dispatcher-keeps-the-deadline-it-tells.md) | — | MERGED 2026-10-21 — `0.128.07`, fast-forwarded to `f01edfc6`, tag `v0.128.07`, GATE PROVEN; F1 passed; dispatcher law v1.7; deployed as `s285` 2026-10-21 (image-only retag, rollback `s284`) |
| [sprint-286](sprint-286-each-held-name-is-forecast-each-night.md) | — | MERGED 2026-10-21 — `0.129.00`, fast-forwarded to `d4b10c75`, tag `v0.129.00`, GATE PROVEN; F1 passed; one planner test change (A12); **deployed as `s286` 2026-10-21** (vocabulary step, then an image-only retag; rollback `s285`); F2 passed 2026-10-22 |
| [sprint-287](sprint-287-the-brief-shows-the-books-odds.md) | **The brief says nothing of the book: 13 of 34 held names closed past their declared target on 2026-10-20 and nothing shows it (work-queue 92, DL-311).** After its fills the brief says how many held names are past their target, their gain now and at their stops, and the held forecast's odds for the book; the dashboard shows the same lines and a row per name. | MERGED 2026-10-21 — `0.130.00`, fast-forwarded to `40ef6bfd`, tag `v0.130.00`, GATE PROVEN; F1 passed; dispatcher law v1.8, surfaces v1.9; **deployed as `s287` 2026-10-21** (image-only retag, rollback `s286`); F2 passed 2026-10-22 |
| [sprint-288](sprint-288-each-claim-states-its-return.md) | **A barrier claim states the chance of each outcome and nothing of the return: DL-240 reads each name as *"the chance … and the return in each case"*, and the PM's sizing over distributions needs it (work-queue 92, DL-312).** Each claim, a buy's or a held name's, states from its own paths the expected return to its first barrier or tenth close, the tenth close's 5th percentile and each barrier's median session; its settlement records the realised return; the scorecard reports declared against realised. | MERGED 2026-10-21 — `0.131.00`, fast-forwarded to `83c4da27`, tag `v0.131.00`, GATE PROVEN; F1 passed; forecaster law v1.12 (30 / 57); **deployed as `s288` 2026-10-21** (vocabulary step, then an image-only retag; rollback `s287`); F2 PASSED (the claims limb 2026-10-22, the settlement limb 2026-10-23) |
| [sprint-289](sprint-289-exp-015-has-the-tooling-its-pre-registration-fixes.md) | **EXP-015 was pre-registered on 2026-09-27 and has no code: it is the one large measurement that does not wait for the fidelity PASS (work-queue 90, DL-313).** Three stages: `panel` offers each session as the replay does and scores every survivor by the analyst's own `technical_score`; `walk-forward` fits the three models on seven purged annual folds and runs the shuffled-target control; `holdout` touches 2025 on once, only after a recorded walk-forward whose control passed. Prototype: 24 planner tests pass; 36 planted breaks | MERGED 2026-10-22 — no bump, fast-forwarded to `1c91c21e` (the planner's one-line NaN test after CodeQL), GATE PROVEN; F1 passed; 36 / 36 breaks red against the builder's tests; no deploy; run 2026-10-23: EXP-015 FAIL, nothing built |
| [chore-forecaster-image-without-torch](chore-forecaster-image-without-torch.md) | **The forecaster image carries torch and transformers for a FinBERT no fleet path runs, and the local pipeline labels the neutral fake's readings `ProsusAI/finbert` (work-queue 141 A, DRIFT-116).** The image installs a `barrier` extra (`arch` only); the sentiment record names the model that scored; laws v1.13 and ADR-0002 say FinBERT is offline only. | **MERGED** 0.131.06 (`3956050c`, tag `v0.131.06`, GATE PROVEN) — built by Codex, proven by the planner (F1: slim env 291 MB, heavy imports absent, GARCH fit converges; `make ci` exit 0); deployed as `s289a` 2026-11-12, forecaster image 344 → 117 MB compressed; **F2 PASSED 2026-11-13** on `sched-2026-11-12` |
| [sprint-290](sprint-290-a-full-up-keeps-three-debates-at-once.md) | **Three debates at once and the manager's wait of 240 seconds are live settings; the pack says 1 and 120, so a full `up` puts both back (work-queue 113, DL-325).** The pack declares 3 and 240 on `deliberator-manager`; six tests fix each number and the one-request-a-pass condition. Prototype: the script's own `Up` equals the live apps on 20 of 20 lines; 15 planted breaks red. | MERGED 2026-11-18 — `0.131.07`, fast-forwarded to `f1665f6e`, tag `v0.131.07`, GATE PROVEN; built by Codex, 15 / 15 breaks red against its tests; F1 passed (the script's `Up` equals the live apps, 20 of 20 lines); **deployed as `s290` 2026-11-18** by a full `up` (rollback `s289a`), every app read back unchanged; F2's last limb on a night with more than one debated buy |
| [sprint-291](sprint-291-the-judge-rules-on-what-distinguishes-the-order.md) | **The judge has ruled `revise` on 65 of 65 orders since 2026-09-18, and the packet shows a ratio nothing enforces as a passed gate (work-queue 118, DL-326).** The packet prints it as a figure; the judge rules on what distinguishes the order and sees each ruling shown. Prototype: 15 planted breaks red; paid proof PASS on 5 held-out debates, $6.54. | MERGED 2026-11-25 — `0.131.08`, fast-forwarded to `c0e19409`, tag `v0.131.08`, GATE PROVEN; built by Codex, 15 / 15 breaks red against its tests; F1 passed (43 of 43 stored packets); firewall on `claude-opus-5` 4 / 4; **deployed as `s291` 2026-11-25** by an image-only retag (rollback `s290`), every app read back unchanged; F2 VERIFIED FAILING 2026-12-11 on its first bar (work-queue 118) |
| [sprint-292](sprint-292-a-return-record-names-its-scorer-and-one-file-names-the-vendor.md) | **A return record names a model that did not score, and the tunables pack names an LLM vendor the fleet does not run (work-queue 142 and 109, DRIFT-117, DL-327).** The return leg records the scorer's own `ref`; the pack's three `DELIBERATOR_LLM_PROVIDER` lines leave it; laws v1.14. Prototype: 7 new test cases red first, 15 planted breaks red; a full `up` sends the same 20 lines before and after. | MERGED 2026-11-26 — `0.131.09`, fast-forwarded to `0e2a155c`, tag `v0.131.09`, GATE PROVEN; built by Codex, 15 / 15 breaks red against its tests; CodeQL 138 = 138; F1 passed (`Up` equals the live apps, 20 of 20 lines; the return record names `fixed-fake-return`); no deploy |
| [sprint-293](sprint-293-a-test-run-reaches-only-the-test-account-and-its-own-graph.md) | **A test run is a run of the live fleet, and two were declined because a run cancels the orders the last one left pending (work-queue 136, DL-307, DL-328).** One process runs the nine run-path agents' own work on the second paper account and a Neon branch of its own, with fake models in the debate, and refuses any start that could reach the fleet. Prototype: 75 tests, 25 planted breaks red, `make ci` exit 0. | MERGED 2026-11-27 — `0.132.00`, fast-forwarded to `21b33b82`, tag `v0.132.00`, GATE PROVEN; built by Codex, 25 / 25 breaks red against its tests; CodeQL 138 = 138; F1 passed (one real lane run, the fleet unchanged; the in-window refusal 11-27 22:22 UTC); no deploy |
| [sprint-294](sprint-294-the-local-demonstrator-reaches-nothing-outside-its-process.md) | **`run_local.py --real` writes to the live graph and `--veto` loads the fleet's secrets, though the test lane is the run on real data since S293 (work-queue 144, DL-329).** Six flags leave; every remaining flag runs in memory with each outward door shut; every pointer names the lane. Prototype: 15 of 19 new test cases red first, 21 planted breaks red. | MERGED 2026-11-28 — `0.132.01`, fast-forwarded to `054d1141`, tag `v0.132.01`, GATE PROVEN; built by Codex, 21 / 21 breaks red against its tests; CodeQL 138 = 138; F1 passed (`--real` refused by the parser; the demo loads no `.env` and opens no socket; the live graph 0 `local-` runs); no deploy |
| [sprint-295](sprint-295-a-held-run-reaches-the-operator-and-the-answer-comes-back.md) | **The one place the fleet asks the operator, a held run's Telegram notice and its two buttons, has never run for real: 0 holds and 0 answers on the live graph (work-queue 120 (a), DL-330).** A drill runs the dispatcher's own fire on an in-memory graph for two past sessions and asks through a test bot of the operator's own; the press must be recorded and acted on. Prototype: 30 test cases, 21 planted breaks red, `make ci` exit 0. | MERGED 2026-11-28 — `0.133.00`, fast-forwarded to `9d7e2bf3`, tag `v0.133.00`, GATE PROVEN; built by Codex, 21 / 21 breaks red against its tests; CodeQL 138 = 138; F1: (a) and (c) PASS, (b) VERIFIED FAILING on a fleet defect, a Telegram press expires unfetched in minutes while the fleet reads every 10 (work-queue 146); no deploy |
| [sprint-296](sprint-296-a-held-run-hears-the-operators-press-at-once.md) | **A press on a held run's notice is lost unless the fleet reads it within about three minutes, and every press it reads writes a Fault (work-queue 146, DL-331, DL-332).** A fire that leaves the run held stays on the bot until 30 s before the next fire and records, acknowledges and acts on a press at once; the drill listens the same way. Prototype: 31 cases, 19 planted breaks red, `make ci` exit 0. | MERGED 2026-11-29 — `0.133.01`, fast-forwarded to `c0664c1f`, tag `v0.133.01`, GATE PROVEN; built by Codex, 19 / 19 breaks red against its tests; CodeQL 139 against 138, the one added a protocol body's note, 0 errors; F1 PASS 2026-12-03 (drill 2 of 2, faults 0); the job on `s298`; F2 PASS 2026-12-04 |
| [sprint-297](sprint-297-a-telegram-refusal-is-named-by-telegrams-own-reason.md) | **A held run's notice that Telegram refuses leaves a Fault saying `telegram_message_id_missing`, not that Telegram refused or why (work-queue 145, DL-333).** The sender hands back Telegram's refusal and every send names it as one identifier word; the notice stops promising a ten-minute cadence. Prototype: 24 cases, 12 planted breaks red, `make ci` exit 0. | MERGED 2026-12-02 — `0.133.02`, fast-forwarded to `ed068667`, tag `v0.133.02`, GATE PROVEN; built by Codex, 12 / 12 breaks red against its tests; CodeQL 139 = 139, 0 errors; F1 PASS (the probe on merged `main` reads Telegram's reasons); work-queue 145 closed; no deploy |
| [sprint-298](sprint-298-every-dispatcher-fire-leaves-a-record.md) | **A dispatcher fire that places nothing, or fails, leaves nothing in the graph; what it did lives only in its line in Log Analytics (work-queue 131, DL-334).** Every fire writes one `DispatchFire` record of what it did, keyed by its start in UTC; the dashboard's cron stage names the run's fires, the one that placed it in the operator's time, and how many failed. Prototype: 23 cases, 25 planted breaks red, `make ci` exit 0. | MERGED 2026-12-03 — `0.134.00`, fast-forwarded to `db3570ef`, tag `v0.134.00`, GATE PROVEN; built by Codex, 25 / 25 breaks red against its tests; CodeQL 140 against 139, the one added a false-positive warning, 0 errors; F1 PASS; deployed 2026-12-03 (the job on `s298`); F2 PASS 2026-12-04 |
| [sprint-299](sprint-299-state-is-held-to-200-lines-by-the-gate.md) | **The charter holds `STATE.md` to 200 lines, but `make ci`'s tracker step reads only KB, so it still counts STATE's bytes (work-queue 147, DL-335).** The step reads a limit in lines beside KB, a line counted as the module size check counts one, due from 75 %; the charter's STATE row reads `200 lines` (v0.7); a self-test case proves a line limit can fail. | MERGED 2026-12-03 — fast-forwarded to `603d8bd2`, no bump, GATE PROVEN; built by Codex, 12 / 12 breaks red against its tests; the planner's `make ci` exit 0; CodeQL 139 open, nothing new, 0 errors; F1 PASS; no deploy |
| [sprint-300](sprint-300-the-operators-status-is-answered-with-the-latest-brief.md) | **The operator cannot ask the fleet anything from the phone: Telegram is read only for a held run's two buttons (work-queue 120 (b), DL-336).** A typed `/status` from the operator's own private chat is answered once, to the configured chat, with the newest scheduled run's brief as it reads now and when it went out; each ask is one `StatusRequest`; no call to the bot while a held run may be listening; a failure is one `status` Fault. The job that fires it every five minutes is S301. | MERGED 2026-12-04 — `0.135.00`, fast-forwarded to `5dffb319`, tag `v0.135.00`, GATE PROVEN; built by Codex, 31 / 31 breaks red against its tests; the planner's tests 51 passed in place of the builder's; the planner's `make ci` exit 0, all 16 steps (5,551 passed, 100.00 %, audit clean); CodeQL 142 against 139, the three added note-level `py/ineffectual-statement` on the new `StatusPort` Protocol bodies, 0 errors; F1 PASS on the test bot; not deployed: the vocabulary deploy rides S301 |
| [sprint-301](sprint-301-the-operators-status-is-answered-within-five-minutes.md) | **S300's status reader is built, but nothing runs it: the only scheduled job fires on weekday nights for the run (work-queue 120 (b), DL-337).** A Container Apps job `status-cron` runs `scripts/answer_status.py` on the dispatcher's image every five minutes, all day (the operator's choice), one fire at a time, at most 240 s, holding the graph credential and the bot only; every deploy path that keeps the dispatcher job keeps this one, and the env guard stops refusing a target that does not exist yet. | MERGED 2026-12-04 — fast-forwarded to `449916b5`, GATE PROVEN; no bump, no tag; built by Codex, 20 / 20 breaks red against its tests; the planner's tests 88 passed in place of the builder's; 8 of 8 production blobs equal the prototype's; the planner's `make ci` exit 0, all 16 steps (5,561 passed, 100.00 %, audit clean: the builder's sandbox had blocked it); CodeQL 142 against 142, 0 new; F1 PASS (the stand-in deploy run on merged `main` prints what the prototype's printed, line for line); DEPLOYED 2026-12-04 on the operator's word: images `s301` built from `eef99652` (15 of 15), `status-cron` created 20:18 AEDT on `s301`, the vocabulary set on 16 apps and both jobs; F2 (a) PASS: the first fire, 20:22 AEDT, answered the operator's two waiting `/status` (F2 (b) a day's executions and (c) a week's cost still owed) |
| [sprint-302](sprint-302-the-fleet-sleeps-once-the-nights-run-is-done.md) | **For about 44 minutes a weekday night, from the run's end (about 22:50 UTC) to the scale-in (about 23:34), 16 apps idle: about two thirds of the Container Apps bill (work-queue 131 (a), DL-338).** Once the night's run has its `Snapshot`, the dispatcher's next fire stops the fleet's apps, the master last, and the first fire from 23:30 starts them again, the master first; the job calls ARM as its own identity with one role that reads, starts and stops container apps on the resource group; a failure is one `fleet_sleep` `Fault` and an error line, never a changed fire; the fire's record says what it did. | MERGED 2026-12-05 — `0.136.00`, fast-forwarded to `8dceb445`, tag `v0.136.00`, GATE PROVEN; built by Codex (`8fe405b7`, closeout `8dceb445`), 28 / 28 breaks red against its tests; the planner's tests 71 passed in place of the builder's; 16 of 16 production blobs equal the prototype's; the planner's `make ci` exit 0, all 16 steps (5,628 passed, 100.00 %, audit clean: the builder's sandbox had blocked it); CodeQL 144 against 142, the two added note-level `py/ineffectual-statement` on the new `FleetPort` Protocol bodies, 0 errors; F1 PASS (the stand-in deploy run on merged `main` prints what the prototype's printed, line for line but the temp file's name and the role JSON's key order, which an unordered hashtable varies run to run on the same tree); DEPLOYED 2026-12-05 on the operator's word, 18:10 to 18:30 AEDT: the build was first red 15 of 15 at the Trivy step on two new OpenSSL QUIC CVEs in the DHI base, accepted until 2026-12-19 by `chore-trivy-openssl-quic` (`77cdf2fd`, GATE PROVEN, no bump, [DL-339](../design-log.md)); images `s302` built from `77cdf2fd` (run 47493572558, 15 of 15); `vocabulary` [OK] on 16 apps and both jobs; `fleet-sleep` [OK] (the role holds read, start and stop only, assigned on the group, `FLEET_SLEEP_SCOPE` and `FLEET_SLEEP_APPS` the 16 apps, master first, read back); `dispatcher-cron` alone on `s302`, its cron, timeout, retry and resources unchanged; the 16 apps stay on `s291`, `status-cron` on `s301`; F2 VERIFIED FAILING on that night, `sched-2026-12-07`: ARM refused all 16 stops 415 (the fix is S304, DL-341) |
| [sprint-303](sprint-303-the-debate-packet-states-the-book-the-batch-and-the-tickers-past-trades.md) | **The debate packet tells the roles it holds no holdings, open positions or sibling orders, so a challenger cannot know the book holds 40 names, that the batch approved nothing else, or that the system was stopped out of this ticker last month (work-queue 98, DL-340).** Every debated order's packet states the run's broker book, every other order the PM run approved and every rejection by reason, the ticker's fills recorded as filled before the PM run with their realised P&L, the order's ATR and position identity with their contract meanings, the VIX status and the earnings horizon; before the score arithmetic; a fact that cannot be read is one line saying why. | MERGED 2026-12-07 — `0.137.00`, fast-forwarded to `3278513a`, tag `v0.137.00`, GATE PROVEN; built by Codex (`33f32449`, closeout `3278513a`), 23 / 23 breaks red against its tests; the planner's tests 21 passed in place of the builder's; 10 of 10 production blobs equal the prototype's; the planner's `make ci` exit 0, all 16 steps (5,636 passed, 100.00 %, audit clean: the builder's sandbox had blocked it); CodeQL 147 against 144, the three added warning-level `py/implicit-string-concatenation-in-list` in the builder's `tests/test_veto_context_batch.py` (expected strings split on purpose), 0 errors; F1 PASS (EMR and ACN re-rendered from the live graph on merged `main` equal the prototype's byte for byte); DEPLOYED 2026-12-07 on the operator's word: images `s303` built from `v0.137.00` (run 47784717103, 15 of 15); the 16 apps and both jobs retagged 08:56 to 09:03 UTC, 18 of 18 `Succeeded` and equal to the snapshot taken before it but for the tag (the four injected packs already equal to the repo's on every target, so no pack moved); `DeployRecord` written; F2 PASS 2026-12-08 (MSFT, `sched-2026-12-07`: the stored packet equals `main`'s rendering, the recipe hash is `main`'s, the system prompt hashes unchanged, 0 failed open) |
| [sprint-304](sprint-304-the-fleets-stop-and-start-are-labelled-json.md) | **S302's fleet sleep never slept: on its first night, `sched-2026-12-07`, ARM refused all 16 stops 415, because urllib labels the POST's empty body a form (work-queue 131 (a), DL-341).** Every ARM call the sleep makes is labelled `application/json`, measured 202 where the request as built gets 415; a test reads the label through urllib's own HTTPS handler; `DSP-SEC-05` names it (dispatcher law v1.15). | MERGED 2026-12-08 — `0.137.01`, fast-forwarded to `a6afe7fa`, tag `v0.137.01`, GATE PROVEN; built by Codex (`8cf6792d`, closeout `a6afe7fa`), 8 / 8 breaks red against its tests; the planner's test 52 passed in place of the builder's (with the two other fleet test files); 7 of 7 Appendix B blobs equal the prototype's; the planner's `make ci` exit 0, all 16 steps (5,638 passed, 100.00 %, audit clean: the builder's sandbox had blocked it); CodeQL 147 against 147, the same alerts, 0 errors; F1 PASS (`ArmFleet` on merged `main` starts the running `reporter`: `True`, where `main` before raised `FleetCallError 415`); DEPLOYED 2026-12-08 on the operator's word: images `s304` built from `v0.137.01` (run 48004303458, 15 of 15); `dispatcher-cron` alone retagged `s303` → `s304` at about 06:44 UTC (17:44 AEDT), `Succeeded`, equal to its snapshot but the image; the 16 apps and `status-cron` stay on `s303`; no `DeployRecord` (only the job moved; a whole-fleet record would be false); rollback `s303`, never while the fleet is stopped; F2 PASS 2026-12-10 |
| [sprint-305](sprint-305-the-debate-packet-states-what-every-source-owned-key-means.md) | **The packet's maps say `source-owned-units-scope-unknown`, so a role can read `pe=30` as a P/E of 30 and cannot tell the analyst's `relative_strength` (percentage points against the benchmark) from the scanner's (a fraction of the ticker's own return) (work-queue 97 (c), DL-342).** Every debated order's packet marks each value map with its owner and, after the past fills and before the score arithmetic, states once what each key those maps show means — its unit, its scale and, for a 0-100 sub-score, its bands — each statement pinned by a test to the analyst, scanner or provider code; a key with no meaning says so (`DLIB-OUT-11`, deliberator law v1.21). | MERGED 2026-12-09 — `0.138.00`, fast-forwarded to `25b762a5` (the builder's `a462ad43` with `main`'s docs commit `8c30ddc0` merged in; both GATE PROVEN), tag `v0.138.00`; built by Codex (`7bc252ca`, closeout `a84e4f99`, `a462ad43`), 13 / 13 breaks red against its tests; the planner's tests 52 passed in place of the builder's; 17 of 17 Appendix B blobs equal the prototype's; the planner's `make ci` exit 0, all 16 steps (5,665 passed, 100.00 %, audit clean: the builder's sandbox had blocked it); CodeQL 151 against 147, the four added warning-level `py/implicit-string-concatenation-in-list` in the builder's `tests/test_glossary_packet.py` and `tests/veto_context_glossary_fixtures.py` (expected strings split on purpose), 0 errors; F1 PASS (MSFT and EMR re-rendered from the live graph on merged `main` equal the prototype's byte for byte, 74 and 69 keys glossed, none without a meaning); DEPLOYED 2026-12-09 on the operator's word given in advance ([DL-342](../design-log.md) amendment 1): images `s305` built from `v0.138.00` (run 48067657773, 15 of 15); the 16 apps and both jobs retagged 00:14 to 00:21 AEDT (13:14 to 13:21 UTC 2026-12-08), 18 of 18 `Succeeded` and equal to the snapshot taken before it but for the tag (every injected pack already equal to the repo's; 0 pack lines moved since `3278513a`); `DeployRecord` written; rollback apps and `status-cron` `s303`, `dispatcher-cron` `s304` (never while the fleet is stopped); F2 PASS 2026-12-11 |
| [sprint-306](sprint-306-the-code-names-every-package-it-imports.md) | **Dependabot's #97 (DSPy 3.5 and eleven other development updates) failed CI at collection on `No module named 'httpx'`: nothing names `httpx`, and DSPy 3.5 no longer brings it (work-queue 148, DL-344).** `pyproject.toml` names the five packages the code imported without naming them, the golden names DSPy 3.5 (its only changed line), and `scripts/declared_imports.py`, run by pytest, fails naming any import that rests on another package's dependencies. | MERGED 2026-12-09 — `0.138.01`, fast-forwarded to `99fcfb3a` (GATE PROVEN), tag `v0.138.01`; built by Codex (`3fa747c7`, closeout `99fcfb3a`), 15 / 15 breaks red against its tests; the planner's tests 54 passed in place of the builder's; 4 of 4 Appendix B blobs as the spec names them; the planner's `make ci` exit 0, all 16 steps (5,690 passed, 100.00 %, audit clean: the builder's sandbox had blocked it); CodeQL 151 against 151, 0 errors; Dependabot closed #97 itself; F1 PASS ((a) every import declared on merged `main`; (b) the deliberator image's own `uv 0.4.29` sync and S254's boundary probe; (c) 15 of 15 on `49892779`: the merge's own build failed every image's scan on the DHI base's glibc, CVE-2026-136270, accepted until 2026-12-19 by `chore-trivy-libc6-output-charset`, [DL-339](../design-log.md) amendment 1); DEPLOYED 2026-12-09 on the operator's word: images `s306` from `main` at `49892779` (run 48288083388, 15 of 15); the 16 apps and both jobs retagged 22:08 to 22:15 AEDT (11:08 to 11:15 UTC), 18 of 18 `Succeeded` and equal to the snapshot taken before it but for the tag; `DeployRecord` written; rollback `s305`; F2 PASS 2026-12-11 |
| [sprint-307](sprint-307-a-crash-loop-the-master-has-escalated-is-told-once-a-run.md) | **Since 2026-12-10 the `operator` app's refused OpenAI key has sent the operator two to four alarm messages a night, none naming the cause: each restart is a new alarm (work-queue 151, DL-347).** An alarm that an open `Escalation` explains (its app, ten minutes, its kind, its last line) is worded by its cause and told once a run; its repeats join the read that told it; every other alarm is told at once as before, and the brief names the cause apart from other failures. | MERGED 2026-12-19 — `0.139.00`, fast-forwarded to `08a2140f` (GATE PROVEN), tag `v0.139.00`; built by Codex (`841026fe`, closeout `08a2140f`), 24 / 24 breaks red against its tests; the planner's tests 28 passed in place of the builder's; 12 of 12 Appendix B blobs equal the prototype's; the dependency audit, which the builder's sandbox could not run, clean; CodeQL 151 against 151, 0 errors; F1 PASS (26 messages become 10, 0 alarms left untold); DEPLOYED 2026-12-19 on the operator's word: images `s307` from `v0.139.00` (run 50461317486, 15 of 15), `dispatcher-cron` and `status-cron` retagged 07:46 to 07:47 UTC and, on the operator's second word, the 16 apps 09:22 to 09:25 UTC; `DeployRecord` written; rollback `s306a`; F2 (a) and (b) PASS 2026-12-25 on the four nights of 2026-12-21 to 12-24 UTC |
| [sprint-308](sprint-308-a-vendor-figure-is-served-only-while-its-period-is-recent.md) | **The provider serves years-old vendor figures as the latest: PM's price-to-book is 1,369 from March 2012, AFL's current ratio is June 2008's, and 16 banks and card lenders carry a revenue growth that nothing in the answer supports (work-queue 150, DL-348).** A figure is served only while the vendor's own history, in the same answer, dates it within 270 days (a quarter) or 550 (a year); one too old or undated is left out and named in one `fundamentals_withheld` note; a served figure is the vendor's number, unchanged. `PROV-OUT-10`, provider law v1.12. | MERGED 2026-12-21 — `0.139.01`, fast-forwarded to `09e42822` (GATE PROVEN), tag `v0.139.01`; built by Codex (`f87c8cc3`, closeout `09e42822`), 23 / 23 breaks red against its tests; the planner's tests 350 passed in place of the builder's; 12 of 12 Appendix B blobs as the spec names them; the dependency audit, which the builder's sandbox could not run, clean; CodeQL 151 against 151, 0 errors; F1 PASS (the 503 saved answers: 70 names lose 192 figures, equal to the prototype's; a live call: AAPL whole, AFL, JPM and PM named in one note); DEPLOYED 2026-12-21 on the operator's word: images `s308` from `v0.139.01` (run 50729014866, 15 of 15); the 16 apps and both jobs retagged 04:36 to 04:42 UTC, 18 of 18 `Succeeded` and equal to the snapshot taken before it but for the tag; `DeployRecord` written; rollback `s307`; F2 PASS 2026-12-25 on `sched-2026-12-21` |
| [sprint-309](sprint-309-a-degraded-night-does-what-its-notice-says.md) | **On 11 nights Telegram said *"No new buys tonight"* and on 5 of them 9 buys went out: the guard looks for the run under the PM's own id, which matches no real run, and only when the debate is missing (work-queue 152, DL-350).** The dispatcher records on a degraded run whether its buys are held (the operator: only when the debate cannot run); execution obeys that record, debate or no debate; the notice, the banner and acceptance read it. The `operator` app starts on the first declared vendor that works, so one refused key no longer degrades the night. `EXEC-NEV-07`, execution law v1.17. | MERGED 2026-12-28 — `0.139.03`, fast-forwarded to `42717bfb` (GATE PROVEN), tag `v0.139.03`; built by Codex (`346deaa8`, closeout `42717bfb`), 24 / 24 breaks red against its tests; the planner's tests 35 passed in place of the builder's; the 45 Appendix B files equal the prototype's; the dependency audit, which the builder's sandbox could not run, clean; CodeQL 151 against 151, 0 errors; F1 PASS (offline: a held night sends its sell at once and no buy, debate or no debate; the `operator` app starts on `claude-opus-5` when OpenAI answers 429); DEPLOYED 2026-12-28 on the operator's word: images `s309` from `v0.139.03` (run 52266270058, 15 of 15); the `llm-candidates` step first, then the 16 apps and both jobs, 09:30 to 09:35 UTC, 18 of 18 `Succeeded` and equal to the snapshot but for the tag and the master's two packs; `DeployRecord` written; rollback `s308` and the two packs of `v0.139.01`; F2 read 2026-12-29 on `sched-2026-12-28`: every condition met but the unattended session, owed on `sched-2026-12-29` |
