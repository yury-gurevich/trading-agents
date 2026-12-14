# Research index — external tools and libraries under evaluation

**How to use:** before investigating a third-party tool or library, check the "Answers" column.
If your question is there, the research is already done — read the linked document for
findings and the integration plan instead of re-deriving them. If the status is ✅ Adopted,
look in the "Outcome" column for the ADR or sprint it produced.

| # | Title | Date | Status | Answers | Outcome | Tags |
| --- | --- | --- | --- | --- | --- | --- |
| [R001](qlib-integration/) | Microsoft Qlib — integration vision + workflow addendum | 2026-06-19 | ✅ Adopted | Can this project benefit from qlib? Which agents, which components, which *workflows*, in what order? | **All planned phases shipped** — Q1 (S58–S59), Q2 (S68), Q1b (S110), Q1c (S111), Q3 (S112), **Q5 A+B (S113 0.57.00 + S115 0.58.00: the governed factor-mining loop is CLOSED, Moonshot #3)**. Only Q4 remains, parked behind its 60-day live-data prerequisite | `qlib` `forecaster` `analyst` `portfolio_manager` `researcher` `ml` `backtesting` |
| [R002](db-placement/) | DB placement — substrate registry vs trading-pack provenance + **Postgres migration plan** | 2026-06-23 | 🚧 In progress | What DB does the substrate need? What does AuraDB Free cover? Which graph/vector alternatives? **How do we move the spine to PostgreSQL?** | **DL-43 (2026-07-06):** Postgres = system of record, Neo4j = ad-hoc analysis workbench; plan in `postgres-migration-plan.md`; S116–S118 defined (S116 after S115); ADR-0001 supersede at S117 | `postgres` `pgvector` `neo4j` `substrate` `spine` `graph` `vector` `platform` |
| [R003](textgrad/) | TextGrad — textual-gradient optimization for continuous improvement | 2026-07-03 | 🗄️ Archived | What is TextGrad vs DSPy? Should it join the optimizer stack now? What would make it worth adopting later? | Not adopted — stays the ADR-0010 bake-off candidate behind the `PromptOptimizer` port; revisit triggers named in the doc | `textgrad` `dspy` `prompt-optimization` `adr-0010` `continuous-improvement` |
| [R004](a2a-boundary/) | A2A (Agent2Agent) — interop standard, boundary only | 2026-07-04 | 🗄️ Archived | How closely do we follow A2A standards/best practice? Should A2A replace any internal mechanism? When/how would compatibility be added? | Not adopted internally (permanent on current architecture — convergent principles, stronger enforcement). Future: A2A front-door adapter in `surfaces/` (MCP-surface pattern) behind named triggers | `a2a` `interop` `surfaces` `mcp` `adr-0012` `platform` |
| [R005](base-image/) | Container base image for the 14 agent images — Debian slim vs Alpine vs distroless vs Chainguard vs Docker Hardened Images | 2026-07-19 | ✅ Adopted | Why is the Trivy gate red on `python:3.13-slim`? What is the industry-standard free low-CVE base in 2026? | **Adopted in S130 (0.71.03, merged `8aefe2a` 2026-07-19):** Trivy `ignore-unfixed: true` + all 14 images on two-stage `dhi.io/python:3.13` (DHI, Apache 2.0); actionable findings 22 → 0; `.trivyignore` stays empty; backlog row H Done. Alpine + Chainguard-free ruled out | `docker` `base-image` `trivy` `cve` `supply-chain` `dhi` |
| [R006](code-quality-tooling/) | Code-quality & test-effectiveness tooling — PyExamine + the unused test-effectiveness methods | 2026-07-22 | 🗄️ Archived | Should we adopt PyExamine? Which of coverage / mutation / defect-detection-rate / pseudo-tested / flakiness do we not use, and do we need them? | **Nothing adopted.** PyExamine overlaps an already-*enforcing* gate (import-linter + 200-line cap + ruff/mypy) and would flag our deliberate cross-agent duplication as a smell. Drift-register classification shows **no recorded production defect was a decision-engine logic defect** — so the one carried-forward action is a retrospective **defect-detection-rate** analysis (no tooling); pseudo-tested parked, flakiness skipped | `code-smells` `test-effectiveness` `mutation-testing` `pyexamine` `tooling` `signal-to-noise` |
| [R007](ontology-guardrails/) | Ontology guardrails (RDFS / OWL) for the agent loop | 2026-07-27 | 🗄️ Archived | Should the agent loop be tethered to a formal ontology (W3C RDFS/OWL), per Coyle's *Why Agentic Systems Need Ontologies*? What would it add on top of the Pydantic layer we already have? | **Take "OWL constrains", refuse "RDFS infers"** — reasoner ruled out permanently (inference asserts unobserved facts; incompatible with LAW-02 and the append-only evidence store). Constraint half recommended in ~100 lines of first-party Python. Finding: `labels_owned` is declared in **8** law files and read by **no code** | `ontology` `rdfs` `owl` `knowledge-graph` `neuro-symbolic` `graph` `laws` `law-02` `adr-0014` |
| [R008](survivorship-free-universe/) | Survivorship-free S&P 500 universe — point-in-time membership + delisted bars (P17 E17.1) | 2026-09-25 | ✅ Measured | Can we source point-in-time S&P 500 membership and removed-name bars on our plans? Is ~90 % member-day coverage met? | [DL-226](../design-log.md): Wikipedia change log + Alpaca SIP, 95.3 % (≈99 % with renames); FMP/Finnhub ruled out | data, backtest, survivorship |
| [R009](dspy/) | DSPy — a full study (modules, optimisers, adapters, API reference), aimed at the three deliberators | 2026-09-30 | 📚 Studied | How does DSPy work end to end? What does this repo use of it, and what not? Do all three deliberators read and argue from quant and sentiment evidence? What does 3.4 change, and what would a GEPA run cost? | Measured baseline: the judge names a quant metric in 40 % of 229 rulings, and 38 % rest on process alone; S246 guides only the two debaters. 3.4 renders S246 byte-identically. Sequence proposed in `three-roles-goal.md`. **2026-10-07: [ADR-0032](../decisions/0032-dspy-runs-the-llm-roles-at-run-time.md) puts DSPy in the deliberator's process (S254); the DSPy-free runtime these notes describe is reversed. 2026-12-14: DSPy 3.5 is tested in the private `dspy-lab` project ([DL-345](../design-log.md) amendment 8)** | `dspy` `gepa` `deliberator` `prompt-optimization` `adr-0010` `dl-250` |
| [R010](debate-pipeline-prototype/) | A generic debate-pipeline prototype (proponent, opponent, a judge that issues directives, a revision loop) — what to take and what not | 2026-10-06 | 📚 Studied | What does a typical debate-pipeline sketch offer that ours lacks? Which parts fit our rules (the model may subtract, never originate) and which do not? | **2026-10-07 (operator): adapt it to our needs, do not copy it. Each part's adapted form is in the folder's INDEX; the order of work is [DL-264](../design-log.md) amendment 5.** First reading, 2026-10-06: two ideas carried to DL-264: a ruling whose directives someone must answer, and risk figures computed in code and shown in the packet. Not taken: a model that writes the plan, a judge that does the arithmetic, the generic parameter list. Nothing built. **2026-12-06: a second example filed, a DSPy 3 committee with `Refine` and walk-forward GEPA, for work-queue 110's later steps and 97 (d)** | `deliberator` `debate` `judge` `risk-metrics` `dl-264` |
| [R011](where-an-edge-can-exist/) | Where can an edge still exist for this project? What the field knows, and Microsoft's RD-Agent(Q) beside us | 2026-10-24 | 📚 Studied | Is there a promising path to a trading edge? What do people know that we do not? How does RD-Agent differ, and do its results change anything? | US large caps on public prices and news hold no edge after costs (our experiments; Chen and Welch 2026: 7 bp/month for non-micro anomalies after 2005; RD-Agent(Q) IC 0.016 on the NASDAQ 100). The one promising untested path: information slow to be priced (insider purchases, then filing changes), possibly in mid/small caps; a kill rule proposed. Feeds [DL-317](../design-log.md) | `edge` `anomalies` `rd-agent` `insider-trading` `lazy-prices` `dl-317` |
| [R012](idea-testing-foundation/) | How every idea is tested: where an edge can come from, the funnel, the catalogue | 2026-10-24 | 📚 Adopted as the method | What theory says an edge comes from? How do we test many ideas, strange ones included, without being fooled by luck? What is queued? | Five sources of edge; state first, discover with FDR control, confirm on untouched data, an economic bar; batches by data. [DL-319](../design-log.md), [EXP-029](experiments/EXP-029-do-calendar-and-natural-signals-move-the-us-market-over-a-century.md) | `method` `multiple-testing` `fdr` `anomalies` `dl-319` |

## Folder structure — read this before adding an entry

**Every research item is its own folder** under `docs/research/<slug>/`, containing:

- an **`INDEX.md`** — the folder's landing page (one-paragraph summary, status, links to the
  doc(s), what it answers, and the consuming decisions/outcome); and
- the **research document(s)** and any companion assets (diagrams, data extracts, sub-analyses).

A folder may hold a single doc (e.g. `db-placement/`, `qlib-integration/`) or a collection of
related files (e.g. `cloud-free-tiers/` — three provider catalogs). It always has an `INDEX.md`,
because the project rule is: *read a folder's `INDEX.md` before opening files inside it.*

| Folder | Kind | What's in it |
| --- | --- | --- |
| [qlib-integration/](qlib-integration/INDEX.md) | R001 | Microsoft Qlib integration vision. |
| [db-placement/](db-placement/INDEX.md) | R002 | Substrate vs trading-pack DB placement. |
| [base-image/](base-image/INDEX.md) | R005 | Base-image landscape + DHI migration recommendation. |
| [code-quality-tooling/](code-quality-tooling/INDEX.md) | R006 | PyExamine + test-effectiveness methods — nothing adopted; defect-detection-rate analysis carried forward. |
| [textgrad/](textgrad/INDEX.md) | R003 | TextGrad evaluated for continuous improvement — not adopted; ADR-0010 bake-off candidate. |
| [survivorship-free-universe/](survivorship-free-universe/INDEX.md) | R008 | E17.1 measurement: membership source, bar coverage, identity check, and what E17.2 must build. |
| [where-an-edge-can-exist/](where-an-edge-can-exist/INDEX.md) | R011 | Where an edge can still exist: the field's evidence, RD-Agent(Q) beside us, paths ranked, a test design with a kill rule. |
| [idea-testing-foundation/](idea-testing-foundation/INDEX.md) | R012 | The theory of edge sources, the testing funnel, the idea catalogue by batch. |
| [a2a-boundary/](a2a-boundary/INDEX.md) | R004 | A2A interop standard — convergent principles, no internal adoption; boundary adapter behind triggers. |
| [debate-pipeline-prototype/](debate-pipeline-prototype/INDEX.md) | R010 | The operator's prototype of a debate pipeline as received, and each part of it adapted to this system; and their DSPy 3 committee example (2026-12-06). |
| [cloud-free-tiers/](cloud-free-tiers/INDEX.md) | Reference | AWS/GCP/Azure always-free service catalogs (feeds R002 / DL-15). |
| [parameter-inventory/](parameter-inventory/INDEX.md) | Reference | Every `tunable()` (133 params, 18 files) with defaults/bounds/why — the decision-parameter surface; manual stand-in for CI-1. |
| [risk-parameter-bounds/](risk-parameter-bounds/INDEX.md) | Reference | External evidence (literature + UCITS) for what each risk-shaping parameter's min/max envelope should be; companion to parameter-inventory. Headline: risk per trade 0.05 % vs a standard 1-2 %. |
| [quant-methods/](quant-methods/INDEX.md) | Reference | What each quant signal *measures*, why it matters, how to read it + uncovered areas + deterministic params to raise prediction confidence. |
| [experiments/](experiments/INDEX.md) | Log | Research-probe experiments (purpose · process · delivery · interpretation). EXP-001 = do the LLMs understand our parameters (gpt-5.4 vs 5.5). |

R-numbered folders are formal research docs tracked in the table above; reference folders are
imported/supporting material without an R-number.

## Status legend

- 📋 Active — research complete; integration phases defined but not yet started
- 🚧 In progress — integration work underway in a sprint
- ✅ Adopted — led to an ADR or shipped sprint; outcome column names it
- 🗄️ Archived — evaluated and not proceeding; document preserved for context

## Adding a new research document

1. Next number is `R013`.
2. Create a **folder** `docs/research/<slug>/` (not a loose file). Put the document at
   `<slug>/<slug>.md`, opening with the standard header block:

   ```text
   # Research: <Tool/Topic> — <subtitle>

   **Status:** Research complete · **Date:** YYYY-MM-DD · **Author:** ...
   **Audience:** Product owner, planning agents, coding agents
   **Source:** <URL or citation>
   ```

3. Add an **`<slug>/INDEX.md`** landing page: one-paragraph summary, status, link to the doc(s),
   what it answers, and the consuming decision/outcome.
4. Add a row to the table above (link to the folder) **and** a row to the Folder-structure table —
   the "Answers" column is the most important field.
5. If research leads to an ADR, set status ✅ Adopted and link the ADR in "Outcome."
6. If research leads to a sprint, update "Outcome" with the sprint number and set status 🚧 In progress.
