<!-- Agent: planning | Role: sprint spec for Codex -->
# Sprint 306 — The code names every package it imports, so DSPy 3.5 lands with the debate's prompt unchanged

**Phase:** Etalon-first continuous improvement (DL-19)
**Branch:** `sprint-306-the-code-names-every-package-it-imports`
**Status:** MERGED 2026-12-09 — `0.138.01`, fast-forwarded to `99fcfb3a` (GATE PROVEN), tag `v0.138.01`; built by Codex (`3fa747c7`, closeout `99fcfb3a`), 15 / 15 breaks red against its tests; the planner's tests 54 passed in place of the builder's; 4 of 4 Appendix B blobs as the spec names them; the planner's `make ci` exit 0, all 16 steps (5,690 passed, 100.00 %, audit clean: the builder's sandbox had blocked it); CodeQL 151 against 151, 0 errors; Dependabot closed #97 itself; F1 PASS ((a) every import declared on merged `main`; (b) the deliberator image's own `uv 0.4.29` sync and S254's boundary probe; (c) 15 of 15 on `49892779`: the merge's own build failed every image's scan on the DHI base's glibc, CVE-2026-136270, accepted until 2026-12-19 by `chore-trivy-libc6-output-charset`, [DL-339](../design-log.md) amendment 1); DEPLOYED 2026-12-09 on the operator's word: images `s306` from `main` at `49892779` (run 48288083388, 15 of 15); the 16 apps and both jobs retagged 22:08 to 22:15 AEDT (11:08 to 11:15 UTC), 18 of 18 `Succeeded` and equal to the snapshot taken before it but for the tag; `DeployRecord` written; rollback `s305`; F2 owed (the first `sched-` run on `s306` and its first debated order)
**Version:** `0.138.00` → **`0.138.01`** (fix: the code names every package it imports, so DSPy 3.5 lands)
**Effort:** S
**Decisions:** [DL-344](../design-log.md) (nine decisions, each with what it ruled out) · [DL-343](../design-log.md) (Dependabot's frozen dependency graph, unchanged by this sprint) · work-queue 148

> **Why a fix.** No new capability: the suite already promises to run in CI's environment, and a
> dependency update took away a package it imported without naming. The same update moves the
> package the live debate runs on (DSPy). Full cycle: `uv.lock` changes and a Python file is added.

---

## 🔴 MUST RULE — read the laws for every element you touch, BEFORE you write any code

**This is a gate, not advice. Do not open an editor until step 5 is done.**

| Location | What lives there | How to treat it |
| --- | --- | --- |
| `agents/deliberator/laws/laws.md` | The deliberator's **locked constitution** | **LOCKED. Read-only.** `DLIB-OUT-06` (each turn records its reasoning exactly as written; its test-plan row proves that with the golden tests) is the clause this sprint leans on; it changes nothing. `DLIB-DEP-03` is `DEP-LLM` for external model calls and fail-open behaviour: it does not hold the image's exclusions |
| `agents/deliberator/laws/test-plan.md` | Proven (🟩) vs unproven (⬜) per clause | Read the two rows above |
| `docs/laws/*.md` | Conventions, ledger, INDEX, drift register | `drift-register.md` is the one file you may append to |

Binding sections here: **`DEP`**, **`OUT`**.

### The rule

1. **Before writing code**, read every law file in the map below — whole file, first time.
2. Read the deliberator's `test-plan.md` alongside its `laws.md`.
3. Read [`docs/laws/conventions.md`](../laws/conventions.md) and
   [`docs/laws/drift-register.md`](../laws/drift-register.md).
4. **Answer the law-cycle question below.**
5. **Write the Law reading record** (bottom of this file) **before** your first change.
6. **If a law contradicts this spec, STOP and report.**
7. **If a law is silent** where you needed a decision, record it and add a `drift-register.md` row.
8. A test that proves a law clause cites it in its docstring (conventions §3). This sprint's tests
   prove tooling, not a clause: their docstrings carry the Test plan's IDs (`P1`, `U1`, ...).

### The law-cycle question — answered

> **Does this sprint change any file in `contracts/`, or add a guarantee an agent did not previously
> make?**

**No.** No `contracts/` file changes and no agent gains a guarantee. The deliberator's image keeps
its exclusions (DL-344 D8): `agents/deliberator/Dockerfile` holds them and S254's
`tests/test_dspy_images.py` and `tests/dspy_boundary_probe.py` prove them. No locked clause states
them: `DLIB-DEP-03` reads *"`DEP-LLM` for external model calls and fail-open behaviour"*, its
test-plan row gray; `tests/test_dspy_images.py`'s docstring citing it is older than this sprint
and stays as it is. The prompt text stays DSPy's, byte for byte (`DLIB-OUT-06`, whose test-plan
row names the golden tests, green once the golden names DSPy 3.5). The new checker is tooling.
No law file changes.

*Corrected 2026-12-09 19:45 AEDT, when Codex stopped at the law gate: the first version gave the
image's exclusions to `DLIB-DEP-03` (DL-344, amendment 1).*

### Element → law map

| Element you will touch | Law file(s) to read first | Why it binds |
| --- | --- | --- |
| `pyproject.toml`, `uv.lock` (Appendix B) | `agents/deliberator/Dockerfile`, `tests/test_dspy_images.py` (no locked clause) | the deliberator image installs the `optimizer` extra and excludes `diskcache` and `litellm` by name (S254); Appendix B changes neither |
| `tests/fixtures/deliberation_guided_golden.json` (Appendix B) | the same; `docs/laws/conventions.md` | `DLIB-OUT-06`: its test-plan row's golden tests prove the turn's text is DSPy's; the golden is its writer's output (`scripts/render_guided_turn_golden.py`), never edited by hand |
| `scripts/declared_imports.py` (Appendix B) | `docs/laws/conventions.md` | tooling; module header, size |
| `tests/test_declared_imports.py` (yours) | `docs/laws/conventions.md` | tooling tests; IDs in docstrings |

⚠️ **The debate's prompt does not change.** Every string the golden holds but `dspy_version` stays
byte-identical. If any other golden byte differs after Appendix B, STOP and report.

---

## Goal

At merge, `main` runs on DSPy 3.5 and Dependabot's other eleven development updates, CI's own
install (`uv sync --frozen`: the project's dependencies and the dev group) runs the whole suite
green, and `pyproject.toml` names every third-party package the code trees import, in the table CI
installs whenever CI runs that import. A test fails, naming the package and the files, the day any
import comes to rest on another package's dependencies again.

## Why (context)

Dependabot's PR #97 (`cbcc887a`, the `python-development` group, 12 updates) failed `test` on both
runs: pytest stopped at collecting `tests/test_operator_responses_wire.py` on `No module named
'httpx'`. Nothing names `httpx`; DSPy 3.4 brought it through LiteLLM and OpenAI, and DSPy 3.5
depends on neither. Read as a class, five packages rest on someone else's dependencies today. Until
this lands, every DSPy update is blocked, and the next package that drops a dependency breaks the
gate on an unrelated pull request.

### Measured, 2026-12-09 — read these before designing

| Claim | Value | How it was measured |
| --- | --- | --- |
| #97's checks | `quality` pass, `security` pass, `test` fail (×2) | *[measured 2026-12-09]* `gh pr checks 97`; `gh run view 48068553429 --log-failed`: `ModuleNotFoundError: No module named 'httpx'` |
| DSPy 3.5.0's own dependencies | 15, neither `litellm` nor `openai` | *[measured]* the `dspy` entry of Dependabot's `uv.lock` |
| Dependabot's lock against `main`'s | 20 packages leave, 0 arrive, 21 move; 185 → 165 | *[measured]* kit `lockdiff_main_vs_dependabot.txt` (`lockdiff.py`) |
| Files in the code trees that import any of the 20 | 0 | *[measured]* `git grep` of each import name over `kernel contracts agents orchestration surfaces scripts tests` |
| The suite on Dependabot's lock, installed as CI installs | 3 failed, 5,661 passed, 9 skipped, 1 error; coverage 100.00 % | *[measured]* `uv sync --frozen` then `pytest -m "not llm_qualification and not live" --continue-on-collection-errors`, kit `devonly_suite_on_dependabot_lock.txt` |
| What failed | `httpx` (collection); `test_a12_entrypoint_builds_and_uses_role_chain` (`openai package is not installed`); two golden tests (`dspy_version` 3.4.0 against 3.5.0) | *[measured]* the same file |
| The golden rewritten by its writer under DSPy 3.5 | 1 line differs: `dspy_version` | *[measured]* `scripts/render_guided_turn_golden.py` as its docstring says; `git diff` |
| `PROMPT_RECIPE_HASH` | `b49316f2…` (3.4.0) → `b118b954…` (3.5.0) | *[measured]* imported on `main` and on the prototype; DSPy's version is one of its inputs, the modules are unchanged |
| The deliberator image's own sync, its own `uv 0.4.29`, on Dependabot's lock | exit 0; `dspy` 3.5.0, `openai` 2.49.0, `httpx` 0.28.1 installed; `diskcache`, `litellm` not | *[measured]* `uvx --from uv==0.4.29 uv sync` with the Dockerfile's flags into a scratch env, kit `deliberator_image_sync_uv0429.txt` |
| S254's boundary probe in that environment | `served 2; client calls 2; ledger rows 2; own engines 2; cache files 0; history 0; sockets refused`, exit 0 | *[measured]* `tests/dspy_boundary_probe.py` with `DSPY_CACHEDIR` set to an empty folder |
| Packages imported and not named where they must be | 5: `python-dotenv` (37 files), `requests` (3), `httpx` (1), `azure-core` (1), `openai` (1, a test) | *[measured]* the prototype's checker on `main`'s `pyproject.toml` (Closeout of the planner's prototype) |
| A local module whose name is a third-party package's | none | *[measured]* basenames of `git ls-files "*.py"` against the imported names |
| The re-lock after the five declarations | differs from Dependabot's in the root entry only; 165 packages, same versions | *[measured]* `uv lock`, kit `lockdiff_dependabot_vs_relock.txt` |
| Images that change | all 15: every Dockerfile installs `--extra runtime` (`celery` 5.6.3 → 5.7.0, which `kernel/__init__.py` imports at every agent's start) | *[measured]* `git ls-files "*Dockerfile*" \| xargs grep "uv sync"` |

---

## Scope — and what is deliberately NOT here

1. **The branch starts on Dependabot's lock.** The planner's first commit on the branch is `uv.lock`
   exactly as #97 has it (`cbcc887a`); nothing else. On it, as CI installs, the suite fails as measured.
2. **Appendix B** (the planner's, applied with `git apply`): `pyproject.toml` names the five packages
   and carries `0.138.01`; `uv.lock` follows (the root entry only); the golden names DSPy 3.5.0;
   `scripts/declared_imports.py` is the checker.
3. **Your tests**, `tests/test_declared_imports.py`, nine, under the names the Test plan gives: two
   over the real repository and seven over synthetic files. Red first, on the branch's first commit.

### Out of scope (do NOT build this sprint)

- **A seventeenth `make ci` step.** pytest runs the checker (DL-344 D4).
- **Imports made through `importlib`** (DL-344 D6).
- **The deliberator's Dockerfile and `tests/test_dspy_images.py`**: `--no-install-package litellm` stays
  (DL-344 D8).
- **The golden writer's recorded command** (`LITELLM_LOCAL_MODEL_COST_MAP=True`) stays (DL-344 D7).
- **pytest-asyncio 1.5's new warning** that `asyncio_default_fixture_loop_scope` is unset: a warning,
  not a failure; not this sprint.
- **Dependabot's other open PR** (#98, `arch` 9.0.0, a major bump): its own decision.
- **No `laws.md` edit, no ADR reversal.**

### The road not taken (LAW-06)

- **Merge #97 after pushing the fix onto Dependabot's branch.** Rejected: outside the
  branch-and-`gate-ran` convention, and whether that merge refreshes DL-343's frozen graph is unmeasured.
- **Hold DSPy below 3.5.** Rejected: it keeps a 20-package tree the image already excludes, and only
  postpones the same five undeclared imports.
- **`pytest.importorskip("httpx")` in the wire test.** Rejected: the test would stop running in CI
  without a word.
- **Install the `llm` extra in CI's sync.** Rejected: it changes the gate's install for one test and
  brings Anthropic's SDK into CI.
- **Read installed metadata (`packages_distributions()`) instead of a table.** Rejected: the main
  checkout has every extra and CI has none, so the two would disagree about the same tree.

---

## The design decisions — made, and recorded in DL-344

Nine decisions, D1 to D9, with what each ruled out. The ones that shape your tests:

- **D3 — two rules, a name table.** (1) Every third-party import in the trees resolves to a
  distribution `pyproject.toml` names somewhere. (2) An import CI runs — at module level (an
  `if TYPE_CHECKING:` block counts: mypy reads it) or anywhere in a test file (a `tests/` directory,
  a `test_*.py` file, a `conftest.py`) — must be named in `[project]` dependencies or the `dev`
  group, the two tables `uv sync --frozen` installs. An import inside a `def` of a non-test file runs
  only when called. An import name maps to a distribution through `DISTRIBUTION_OF` (the longest
  dotted prefix), otherwise its top-level name in PEP 503 form. Standard-library names,
  `__future__`, relative imports, the five first-party packages, `scripts`, `tests` and the stem of
  any file in scope are not third-party.
- **D5 — scope**: `kernel contracts agents orchestration surfaces scripts tests` and the root
  `conftest.py`, read with `git ls-files`; a listing with no Python file raises.

---

## Blast radius — measured 2026-12-09

| What | Detail |
| --- | --- |
| Files changed | `uv.lock` (the planner's base commit, then Appendix B); `pyproject.toml` 267 → 275 lines; `tests/fixtures/deliberation_guided_golden.json` (1 line); `scripts/declared_imports.py` **new, 171 lines**; `tests/test_declared_imports.py` **new, yours** |
| Agents affected | none in code; every image's packages move (`celery` and its four, `dspy` in the deliberator's, `numpy` in the forecaster's) |
| Contract change? | no |
| Graph vocabulary change? | no |
| New env keys / tunables | none |
| Deploy implication | image-only retag of the 16 apps and both jobs, on the operator's word |
| Rollback | retag the apps and `status-cron` to `s305` and `dispatcher-cron` to `s305` (never while the fleet is stopped: it sleeps 22:50 to 23:30 UTC). Nothing else to undo: no graph write, no pack, no setting |

---

## Steps, in order

1. **Read the laws** (MUST RULE above) and write the Law reading record.
2. **Write the nine tests** of the Test plan in `tests/test_declared_imports.py` and run them, with the
   two golden test files, on the branch's first commit: red as Traps describes. Paste the output.
3. **Apply Appendix B** with `git apply`; `git hash-object` on its 4 files must print its blob ids.
4. **Green**: the nine tests and the two golden test files pass.
5. **Plant the 15 breaks of Appendix C** one at a time; each must turn the named test red.
6. **`make ci`**, redirected to a file, never piped.
7. **Fill the handback sections** at the bottom of this file.

---

## Test plan

Your tests, in `tests/test_declared_imports.py`, under exactly these names (Appendix C judges the
breaks by them). `import scripts.declared_imports as di` style is yours; `ROOT` is the repository root.

| # | Test | Plants | Must prove |
| --- | --- | --- | --- |
| P1 | 🎯 `test_the_repository_declares_every_import_it_makes` | the real `pyproject.toml` and `di.tracked_sources(ROOT)` | `di.findings(...) == []`; and the first path segment of the files read is exactly `{"kernel", "contracts", "agents", "orchestration", "surfaces", "scripts", "tests", "conftest.py"}` (a literal set, not `di.SCOPE`) |
| P2 | `test_each_declaration_s306_adds_is_load_bearing` | the real `pyproject.toml` with one of the five requirement lines removed (parametrized: `python-dotenv`, `azure-core`, `httpx`, `openai` — the dev group's line, `requests`) | exactly one finding, for that package: `named nowhere in pyproject.toml`, or for `openai` `CI imports it, but only extra llm names it` |
| U1 | `test_tables_are_read_by_canonical_name_and_skip_group_includes` | a synthetic `pyproject.toml` with `Pydantic_Settings`, `psycopg[binary]`, an `{include-group = ...}` entry and a second group | `di.named` keys are PEP 503 canonical, an extra's brackets are dropped, the include entry is skipped, each name maps to its tables (`project`, `extra <x>`, `group <g>`) |
| U2 | `test_an_import_maps_to_its_distribution` | `azure.keyvault.secrets`, `azure.core.exceptions`, `azure.servicebus.management`, `dotenv`, `prometheus_client.parser`, `Some_Pkg.sub` | `di.distribution` gives `azure-keyvault-secrets`, `azure-core`, `azure-servicebus`, `python-dotenv`, `prometheus-client`, `some-pkg` |
| U3 | `test_where_an_import_sits_decides_whether_ci_runs_it` | one non-test file with a module-level import, an `if TYPE_CHECKING:` import and an import inside an `async def`; a test file with an import inside a `def`; the paths `conftest.py`, `x/test_a.py`, `scripts/tests_helper.py` | `di.imports` marks the first two and the test file's `runs_in_ci`, not the `async def` one; `di.is_test_file` true, true, false |
| U4 | `test_findings_name_each_rule` | the synthetic `pyproject.toml`; one file per case: an extra-only import at module level, the same inside a `def`, the same inside a test file's `def`, an unnamed import inside a `def`, `from azure.core import x`, an import of a package only a non-dev group names, imports of packages the project or the dev group name | one finding with the right reason and the file named, or none, case by case |
| U5 | `test_local_stdlib_future_and_relative_imports_are_not_third_party` | `scripts/vocab.py` with `from __future__ import annotations` and `import os`; files importing `vocab`, `kernel.x`, `from . import y`, `from .r import s`, `conftest`, `from scripts import z`; a `conftest.py` | `di.findings(...) == []` |
| U6 | `test_an_empty_file_list_is_an_error_not_a_pass` | `di.tracked_sources(tmp_path)` (not a repository) | raises `RuntimeError` matching `listed no Python file` |
| U7 | `test_main_prints_and_exits_on_findings` | `di.ROOT` and `di.tracked_sources` monkeypatched | `di.main()` returns 1 and the output ends `1 undeclared`; then 0 and exactly `every import is declared` |

---

## Success factors

- [x] The branch's first commit is Dependabot's `uv.lock` alone (the planner's), and your red run is on it.
- [x] Appendix B's 4 files carry its blob ids.
- [x] The nine tests pass, and so do `tests/test_deliberation_guided.py` and `tests/test_guided_offline_scripts.py`.
- [x] 15 of 15 breaks of Appendix C red, each on its named test, each restored.
- [x] `python -m scripts.declared_imports` prints `every import is declared`, exit 0.
- [x] Design decisions recorded (DL-344, the planner's).
- [x] Law-cycle question answered No, with the reason.
- [x] Every touched module < 200 lines.
- [ ] `make ci` exit 0, 100.00 % coverage.

---

## Traps

🪤 **Your venv is ahead of the branch's first commit, on purpose.** The planner synced `../ta-s306`'s
`.venv` to Appendix B's lock, so it holds `httpx` and `openai` already. On the first commit the wire
test and `test_a12` therefore pass in your venv though CI would fail them: the red you can see there
is the checker's (its module does not exist yet: a collection error) and the golden's (2 failed).
That is the expected red. Never run `uv sync` or `uv lock`, and run pytest with `uv run --no-sync`.
🪤 **P2 removes a line by its exact text.** The `openai` line it removes is the dev group's
(`    "openai>=2.49.0",` on a line of its own); the `llm` extra's is inline and must stay.
🪤 **P2 must assert exactly one finding.** Filtering the findings and comparing with themselves
(`[x for x in lines if x.startswith(...)] == lines`) passes when there is none: the planner's first
P2 did, and break B7 stayed green against it.
🪤 **P1 cannot see a relative import read as third-party** (B11): every relative import in the repo
names a sibling module whose stem is already first-party. U5's `from .r import s` is what catches it.
🪤 **A finding lists at most three files** (`e.g. a, b, c`) but counts all of them.
🪤 **`git hash-object` on Windows**: the files are LF; do not let an editor turn them CRLF.
🪤 **A green suite proves little here**: only the checker is new code. The breaks are the proof.

---

## Guardrails (every sprint)

- No agent imports another agent; kernel imports nothing above it (`import-linter`).
- Every module < 200 lines (warn at 150). `scripts/declared_imports.py` is 171 after Appendix B; do
  not grow it. Your test file under 200 (the planner's is 150).
- Module docstring declares `Agent:` / `Role:` / `External I/O:` (tests follow the same habit).
- No `# noqa`.
- `make ci` **every step** green, **100.00 % coverage floor**. **Never measure the gate through a
  pipe.** Redirect to a file and read the file.
- The version is Appendix B's; `uv.lock` stays exactly Appendix B's.
- Secrets never through the worktree; `../ta-s306` has **no `.env`**.

---

## Sequencing after merge (the planner's)

1. The planner's tests in place of yours; the breaks against yours; the planner's own `make ci`;
   push; **`make gate-ran`** from `../ta-s306`, its SHA checked against `git rev-parse HEAD`.
2. CodeQL: the branch's open alerts against 151 (kit `wq97c-2026-12-08/handback/codeql_open_sprint305.txt`).
3. Fast-forward `main`, tag `v0.138.01`; repair the main checkout's venv
   (`uv sync --inexact --locked --all-extras`, dry run first).
4. **F1**, on merged `main`, $0: (a) `uv run python -m scripts.declared_imports` prints
   `every import is declared`; (b) the deliberator image's own sync with `uv 0.4.29` into a scratch
   env, then `tests/dspy_boundary_probe.py` there prints the line measured above; (c) the image build
   on the merge commit, 15 of 15.
5. **Deploy on the operator's word**: images `s306` from `v0.138.01`, an image-only retag of the 16
   apps, `dispatcher-cron` and `status-cron`, a `DeployRecord`; never inside 22:30 to 23:40 UTC.
6. **F2**: the first scheduled run on `s306` reaches ACCEPTANCE PASS; the first debated order on it
   fails none open, its three `system_prompt_hash` equal the night before's, and its
   `prompt_recipe_hash` is merged `main`'s.
7. Dependabot closes #97 by itself once `main` holds its updates; confirm it.

---

## Handover — paste this to Codex

```text
You are building Sprint 306 in the worktree ../ta-s306, on the branch
sprint-306-the-code-names-every-package-it-imports. Never work on main.

Read docs/sprints/sprint-306-the-code-names-every-package-it-imports.md, whole, before anything
else. It is the spec, and its bottom sections are your handback. Every decision is made:
Appendix B is the whole production change (4 files: pyproject.toml, uv.lock, the guided turn's
golden, scripts/declared_imports.py), and you write nine tests in tests/test_declared_imports.py.

The branch's first commit (the planner's) is Dependabot's uv.lock alone. Your venv was synced by
the planner to Appendix B's lock and is ahead of that commit on purpose (Traps).

In order:
1. Read agents/deliberator/laws/laws.md and test-plan.md (DLIB-OUT-06; the image's
   exclusions are no clause's: agents/deliberator/Dockerfile and tests/test_dspy_images.py),
   docs/laws/conventions.md and docs/laws/drift-register.md, and DL-344 in docs/design-log.md.
   Fill the Law reading record in the spec BEFORE any change. The law-cycle answer: No; no
   contracts change, no agent guarantee, no law file changes.
2. Write the nine tests of the Test plan, under exactly its names, in
   tests/test_declared_imports.py. Run
     uv run --no-sync pytest tests/test_declared_imports.py tests/test_deliberation_guided.py tests/test_guided_offline_scripts.py --no-cov -q -p no:cacheprovider --continue-on-collection-errors
   with PYTHON_DOTENV_DISABLED=1 on the branch's first commit, and paste the output into the
   Closeout. Expected: 2 failed, 28 passed, 1 error: the error is your test file failing to import
   scripts.declared_imports (it does not exist yet); the two failures are the golden tests
   (dspy_version 3.4.0 against 3.5.0).
3. Apply Appendix B: save its diff block to a file outside the repository's tracked files and run
   git apply on it. Then git hash-object on the 4 files must print the 4 blob ids Appendix B gives.
4. Run the command of step 2 again: every test passes (the planner's prototype: 54 passed, 24 of them
   its own nine tests' cases). Then
     uv run --no-sync python -m scripts.declared_imports
   must print "every import is declared", exit 0.
5. Plant the 15 breaks of Appendix C one at a time. Each must go red on the test named for it.
   Restore each with git checkout of that file before the next (commit your work first).
6. Run uv run --no-sync ruff format on your test file, then make ci redirected to a file, and read
   the file. If a step cannot run in your sandbox (the dependency audit needs a network), say
   "not done" for that step and paste its lines.
7. Fill Test plan results, Closeout and Return notes; set Status to BUILT here and in this sprint's
   row of docs/sprints/README.md (the row's status cell must lead with BUILT). Commit on the branch.

DO NOT: run uv lock or uv sync; edit pyproject.toml, uv.lock, the golden or
scripts/declared_imports.py beyond Appendix B; regenerate the golden; make any network call;
change any file Appendix B does not name except tests/test_declared_imports.py, this spec and
docs/sprints/README.md; change any existing test; add a design-log entry; edit docs/STATE.md,
docs/work-queue.md or docs/design-log.md; add a noqa; paste a whole make ci log into the spec;
measure make ci through a pipe.

Traps: on the first commit your venv already holds httpx and openai, so the red you see is the
checker's (no module yet) and the golden's, not the wire test's; P1 compares the first path
segments with a literal set, never with di.SCOPE; P2's openai line is the dev group's, on its own
line, and P2 asserts exactly one finding (a filtered list compared with itself passes on none); a finding names at most three files; the files are LF; ruff format is a pre-commit hook;
every module under 200 lines.

Two tiers of trouble. A wrong path, count or command in this spec whose intent is plain: correct
it, go on, and record it in the Return notes. A blob id that does not match after a clean git
apply, a golden byte other than dspy_version that differs, a law that contradicts the spec, an
existing test that fails, or a break that stays green: STOP and report. State anything not done
as "not done" or "verified failing". Never write a Result for work you have not done.

Handback checklist, each answered in the Closeout:
 1. Law reading record filled before the first change; the law-cycle answer with its reason.
 2. Red output of step 2 pasted.
 3. The 4 blob ids after git apply, as printed.
 4. Green output of step 4 pasted, and the checker's line.
 5. git diff --stat against the branch's first commit: exactly Appendix B's 4 files,
    tests/test_declared_imports.py, this spec and docs/sprints/README.md.
 6. The 15 breaks, one line each: the test that went red, and restored.
 7. The line count of tests/test_declared_imports.py.
 8. make ci: the file's path, the exit code, each step's verdict line, the pytest totals and
    coverage; every step not run named "not done".
 9. The tree the proofs ran in, and that it holds no .env.
10. Status BUILT in the spec and in the README row; the SHA committed.
```

---

## Handback contract — MANDATORY

1. Fill the **Law reading record** *before* your first code change.
2. Fill the **Test plan results** table. A test you chose not to write needs a reason, not a blank.
3. Fill **Closeout — evidence** with real pasted output.
4. Fill **Return notes**.
5. Set **Status:** to `BUILT`.
6. State anything not met plainly as "verified failing" or "not done" (LAW-02). **Never write a
   `Result:` for work you have not done.**

An incomplete handback is returned, not repaired (DL-48).

---

## Law reading record — fill BEFORE writing code

| Element | Law file(s) read | Clauses that bind it | Did reading change your approach? |
| --- | --- | --- | --- |
| `pyproject.toml`, `uv.lock` | deliberator `laws.md`; `test-plan.md` OUT-06 / DEP-03 rows; `agents/deliberator/Dockerfile`; `tests/test_dspy_images.py` | No exclusion clause: image configuration and S254 tests; `DLIB-DEP-03` remains gray | Amendment 1 resolves the earlier stop; preserve image and tests unchanged |
| guided golden | same laws and test plan; `docs/laws/conventions.md`; `docs/laws/drift-register.md` | `DLIB-OUT-06`, conventions 3 / 7 | Apply only Appendix B; verify all other golden bytes unchanged |
| checker and nine tests | conventions and drift register; DL-344 including amendment 1 | Tooling: P1/P2/U1-U7, module header and size | No new agent guarantee; literal scope assertion and non-vacuous findings |

**Law-cycle question — does this sprint change `contracts/` or add a new guarantee?** No. No contracts change, no agent guarantee, no law file changes. Checker is tooling; image exclusions and prompt text stay unchanged. Reading recorded before code on base `c2324a0f`, branch `sprint-306-the-code-names-every-package-it-imports`, clean tree and no `.env`; local `origin/main` is the amended planner base `54e3448a`.

**Contradictions found between a law and this spec:** None after DL-344 amendment 1. Earlier attribution of exclusions to `DLIB-DEP-03` was corrected by the planner before this restarted build.

**Laws found silent where a decision was needed:** None newly requiring a decision. Image exclusions are configuration, expressly outside the locked clauses; DL-344 D8 and amendment 1 settle their preservation.

**Clauses that were ⬜ and are now proven:** None; `DLIB-DEP-03` remains gray. Existing golden tests retain `DLIB-OUT-06` proof.

---

## Test plan results — fill at handback

| Plan # | Final test name | File | Status | Clause(s) cited |
| --- | --- | --- | --- | --- |
| P1 | `test_the_repository_declares_every_import_it_makes` | `tests/test_declared_imports.py` | PASS (focused run, 25 total cases) | P1; tooling, no law clause |
| P2 | `test_each_declaration_s306_adds_is_load_bearing` | `tests/test_declared_imports.py` | PASS (focused run, 25 total cases) | P2; tooling, no law clause |
| U1 | `test_tables_are_read_by_canonical_name_and_skip_group_includes` | `tests/test_declared_imports.py` | PASS (focused run, 25 total cases) | U1; tooling, no law clause |
| U2 | `test_an_import_maps_to_its_distribution` | `tests/test_declared_imports.py` | PASS (focused run, 25 total cases) | U2; tooling, no law clause |
| U3 | `test_where_an_import_sits_decides_whether_ci_runs_it` | `tests/test_declared_imports.py` | PASS (focused run, 25 total cases) | U3; tooling, no law clause |
| U4 | `test_findings_name_each_rule` | `tests/test_declared_imports.py` | PASS (focused run, 25 total cases) | U4; tooling, no law clause |
| U5 | `test_local_stdlib_future_and_relative_imports_are_not_third_party` | `tests/test_declared_imports.py` | PASS (focused run, 25 total cases) | U5; tooling, no law clause |
| U6 | `test_an_empty_file_list_is_an_error_not_a_pass` | `tests/test_declared_imports.py` | PASS (focused run, 25 total cases) | U6; tooling, no law clause |
| U7 | `test_main_prints_and_exits_on_findings` | `tests/test_declared_imports.py` | PASS (focused run, 25 total cases) | U7; tooling, no law clause |

**Tests added beyond the plan:** None. Nine named tests, 25 parametrized cases (project and dev acceptance are separate U4 cases).

---

## Closeout — evidence

**Status:** BUILT 2026-12-09 (the builder's); MERGED 2026-12-09 by the planner, see the header and *Planner's verification* at the end. In the builder's run: full CI verified failing at the blocked audit, exit 2; no all-green claim.

**Tree the proofs ran in (and `.env` present?):** `C:/Users/yury_/Downloads/project/ta-s306`; branch `sprint-306-the-code-names-every-package-it-imports`; `Test-Path .env` prints `False`. Base `c2324a0f`; implementation/proof commit `3fa747c7c3f8213d1d69e3e62155c0ab971f8610` (all applicable hooks passed). No push or merge.

**Result:** Focused run 55 passed; checker exit 0; all four production blobs exact; 15/15 breaks red and restored. Full CI verified failing at the prohibited dependency audit (exit 2); steps 1-13 passed, including 5,690 tests and 100.00% coverage. Steps 15-16 passed separately after Make stopped.

**Files changed:** Exactly the four Appendix B files, `tests/test_declared_imports.py`, this spec and `docs/sprints/README.md`. Actual diff stat against `c2324a0f` is below.

**Design decisions:** recorded as [`DL-344`](../design-log.md) by the planner.

**Proof — the red run first:**

```text
Base c2324a0f; PYTHON_DOTENV_DISABLED=1; exit 1.
C:\Users\yury_\Downloads\project\ta-s306\.venv\Lib\site-packages\pytest_asyncio\plugin.py:306: PytestDeprecationWarning: The configuration option "asyncio_default_fixture_loop_scope" is unset.
The event loop scope for asynchronous fixtures will default to the fixture scope. Future versions of pytest-asyncio will default the loop scope for asynchronous fixtures to "function" scope. Set the default fixture loop scope explicitly in order to avoid unexpected behavior in the future. Valid fixture loop scopes are: "function", "class", "module", "package", "session". Set it to "fixture-scope" to keep the current behavior.

  warnings.warn(PytestDeprecationWarning(_DEFAULT_FIXTURE_LOOP_SCOPE_UNSET))
F.........................F...                                           [100%]
=================================== ERRORS ====================================
_______________ ERROR collecting tests/test_declared_imports.py _______________
ImportError while importing test module 'C:\Users\yury_\Downloads\project\ta-s306\tests\test_declared_imports.py'.
Hint: make sure your test modules/packages have valid Python names.
Traceback:
..\..\..\miniconda3\Lib\importlib\__init__.py:88: in import_module
    return _bootstrap._gcd_import(name[level:], package, level)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
tests\test_declared_imports.py:13: in <module>
    import scripts.declared_imports as di
E   ModuleNotFoundError: No module named 'scripts.declared_imports'
================================== FAILURES ===================================
________ test_the_golden_was_written_by_dspy_and_covers_the_spec_table ________
tests\test_deliberation_guided.py:50: in test_the_golden_was_written_by_dspy_and_covers_the_spec_table
    assert GOLDEN["dspy_version"] == dspy.__version__
E   AssertionError: assert '3.4.0' == '3.5.0'
E
E     - 3.5.0
E     ?   ^
E     + 3.4.0
E     ?   ^
______________ test_the_golden_writer_produces_the_goldens_shape ______________
tests\test_guided_offline_scripts.py:57: in test_the_golden_writer_produces_the_goldens_shape
    assert json.loads(path.read_text("utf-8")) == build_golden() == GOLDEN
E   AssertionError: assert {'generator':...## ]]\n', ...} == {'generator':...## ]]\n', ...}
E
E     Omitting 7 identical items, use -vv to show
E     Differing items:
E     {'dspy_version': '3.5.0'} != {'dspy_version': '3.4.0'}
E     Use -v to get more diff
============================== warnings summary ===============================
.venv\Lib\site-packages\anyio\pytest_plugin.py:14
  C:\Users\yury_\Downloads\project\ta-s306\.venv\Lib\site-packages\anyio\pytest_plugin.py:14: PytestRemovedIn10Warning: _pytest.python.CallSpec2 has been renamed to CallSpec.
  The CallSpec2 alias will be removed in pytest 10.
  Update imports to use CallSpec instead.
  See https://docs.pytest.org/en/stable/deprecations.html#callspec2-renamed
    from _pytest.python import CallSpec2

-- Docs: https://docs.pytest.org/en/stable/how-to/capture-warnings.html
=========================== short test summary info ===========================
ERROR tests/test_declared_imports.py
FAILED tests/test_deliberation_guided.py::test_the_golden_was_written_by_dspy_and_covers_the_spec_table
FAILED tests/test_guided_offline_scripts.py::test_the_golden_writer_produces_the_goldens_shape
2 failed, 28 passed, 1 warning, 1 error in 9.89s
```

**Proof — the green run:**

```text
Focused command from Handover step 2; exit 0.
C:\Users\yury_\Downloads\project\ta-s306\.venv\Lib\site-packages\pytest_asyncio\plugin.py:306: PytestDeprecationWarning: The configuration option "asyncio_default_fixture_loop_scope" is unset.
The event loop scope for asynchronous fixtures will default to the fixture scope. Future versions of pytest-asyncio will default the loop scope for asynchronous fixtures to "function" scope. Set the default fixture loop scope explicitly in order to avoid unexpected behavior in the future. Valid fixture loop scopes are: "function", "class", "module", "package", "session". Set it to "fixture-scope" to keep the current behavior.

  warnings.warn(PytestDeprecationWarning(_DEFAULT_FIXTURE_LOOP_SCOPE_UNSET))
.......................................................                  [100%]
============================== warnings summary ===============================
.venv\Lib\site-packages\anyio\pytest_plugin.py:14
  C:\Users\yury_\Downloads\project\ta-s306\.venv\Lib\site-packages\anyio\pytest_plugin.py:14: PytestRemovedIn10Warning: _pytest.python.CallSpec2 has been renamed to CallSpec.
  The CallSpec2 alias will be removed in pytest 10.
  Update imports to use CallSpec instead.
  See https://docs.pytest.org/en/stable/deprecations.html#callspec2-renamed
    from _pytest.python import CallSpec2

-- Docs: https://docs.pytest.org/en/stable/how-to/capture-warnings.html
55 passed, 1 warning in 43.96s

uv run --no-sync python -m scripts.declared_imports
every import is declared
CHECKER_EXIT=0
```

**Appendix B blob proof after clean git apply:**

```text
2b99c1bf2589d9bd80b093c0f3c4ee38ae79f79a
52323e5dfb608c91770ced5a6ffb661a5ee8a110
981489ab1039d6c0f5504ad145260941b8cc46e7
fd2fa5f5f236f739d2649c310886433e18f4e3a6
```

Order: pyproject.toml, uv.lock, guided golden, checker. Golden diff is only dspy_version 3.4.0 to 3.5.0.

**Guards planted:** Appendix C, on committed implementation `3fa747c7`; each named test run alone with `uv run --no-sync pytest tests/test_declared_imports.py::<name> --no-cov -q -p no:cacheprovider`.

```text
B1: test_the_repository_declares_every_import_it_makes RED exit 1; restored by git checkout
B2: test_the_repository_declares_every_import_it_makes RED exit 1; restored by git checkout
B3: test_the_repository_declares_every_import_it_makes RED exit 1; restored by git checkout
B4: test_the_repository_declares_every_import_it_makes RED exit 1; restored by git checkout
B5: test_the_repository_declares_every_import_it_makes RED exit 1; restored by git checkout
B6: test_the_repository_declares_every_import_it_makes RED exit 1, test_an_import_maps_to_its_distribution RED exit 1; restored by git checkout
B7: test_each_declaration_s306_adds_is_load_bearing RED exit 1, test_findings_name_each_rule RED exit 1; restored by git checkout
B8: test_where_an_import_sits_decides_whether_ci_runs_it RED exit 1, test_findings_name_each_rule RED exit 1; restored by git checkout
B9: test_where_an_import_sits_decides_whether_ci_runs_it RED exit 1; restored by git checkout
B10: test_the_repository_declares_every_import_it_makes RED exit 1; restored by git checkout
B11: test_local_stdlib_future_and_relative_imports_are_not_third_party RED exit 1; restored by git checkout
B12: test_an_empty_file_list_is_an_error_not_a_pass RED exit 1; restored by git checkout
B13: test_the_repository_declares_every_import_it_makes RED exit 1, test_local_stdlib_future_and_relative_imports_are_not_third_party RED exit 1; restored by git checkout
B14: test_tables_are_read_by_canonical_name_and_skip_group_includes RED exit 1; restored by git checkout
B15: test_the_repository_declares_every_import_it_makes RED exit 1, test_findings_name_each_rule RED exit 1; restored by git checkout
15/15 breaks red and restored
```

**Module line counts:** `tests/test_declared_imports.py`: 196; `scripts/declared_imports.py`: 171. Both below 200; test file formatted with `uv run --no-sync ruff format tests/test_declared_imports.py`; ruff check passed.

**`make ci`:** `C:/Users/yury_/AppData/Local/Temp/codex-s306-20261209/make-ci.txt`, exit **2** (captured immediately in `make-ci.exit.txt`; no pipe). Full file inspected: no pytest failures or collection errors. Invoked with `PYTHON_DOTENV_DISABLED=1`, `UV_NO_SYNC=1`, `UV_OFFLINE=1`, `PYTHONUTF8=1` and the external proof guard on `PYTHONPATH`. `GIT_ALLOW_PROTOCOL=file` and npm offline mode also set.

| Step | Verdict | Evidence |
| --- | --- | --- |
| 1 ruff | PASS, exit 0 | Silent; Make advanced to format |
| 2 format | PASS, exit 0 | `1923 files already formatted` |
| 3 mypy | PASS, exit 0 | `Success: no issues found in 1346 source files` |
| 4 import-linter | PASS, exit 0 | `Contracts: 5 kept, 0 broken.` |
| 5 module size | PASS, exit 0 | Warnings and frozen legacy ceilings only; Make advanced to headers |
| 6 module header | PASS, exit 0 | Silent; Make advanced to law coverage |
| 7 law coverage | PASS, exit 0 | Silent; Make advanced to PARAM sync |
| 8 PARAM/settings sync | PASS, exit 0 | Existing envelope warnings; Make advanced to sprint status |
| 9 sprint status | PASS, exit 0 | `docs_seen=312 SPEC=10 BUILT=1 MERGED=301 UNMAPPED=0 MISSING=0` |
| 10 tracker size | PASS, exit 0 | `[OK] docs/laws/drift-register.md: 137,251 of 160,000 bytes (85 %)`; all trackers OK |
| 11 Markdown links | PASS, exit 0 | Silent; Make advanced to version scheme |
| 12 version scheme | PASS, exit 0 | Silent; Make advanced to pytest |
| 13 pytest | PASS, exit 0 | 5,690 passed, 9 skipped; 100.00% coverage |
| 14 dependency audit | **not done** | Guard blocked before script entry: network prohibited; recipe exit 86, Make exit 2 |
| 15 detect-secrets | **not done within `make ci`**; standalone PASS, exit 0 | `Detect secrets...........................................................Passed` |
| 16 untracked secrets | **not done within `make ci`**; standalone PASS, exit 0 | `detect-secrets (untracked): no untracked files to scan` |

Actual gate totals and blocked-step lines:

```text
TOTAL                                                           23058      0   4926      0  100.00%
Required test coverage of 100.0% reached. Total coverage: 100.00%
========= 5690 passed, 9 skipped, 2471 warnings in 549.38s (0:09:09) ==========
uv run python scripts/check_dependency_audit.py
S306 OFFLINE GUARD: dependency audit not done: network prohibited; blocked before script entry
make: *** [Makefile:60: ci] Error 86
```

Steps 15-16 run separately after that stop, under the same environment:

```text
uv run pre-commit run detect-secrets --all-files
Detect secrets...........................................................Passed
DETECT_SECRETS_EXIT=0
uv run python scripts/check_untracked_secrets.py
detect-secrets (untracked): no untracked files to scan
UNTRACKED_SECRETS_EXIT=0
```

Their logs are `detect-secrets.txt` and `untracked-secrets.txt` in the same external directory. Before the gate, harmless stand-ins named `check_dependency_audit.py` and `pip_audit.py`, invoked by Make with the real Makefile and an external probe target, both stopped before their sentinel bodies. Probe output:

```text
PROBE_AUDIT_EXIT=2
S306 OFFLINE GUARD: dependency audit not done: network prohibited; blocked before script entry
make: *** [C:/Users/yury_/AppData/Local/Temp/codex-s306-20261209/probe.mk:2: probe-audit] Error 86
PROBE_MODULE_EXIT=2
S306 OFFLINE GUARD: pip-audit not done: network prohibited; blocked before module entry
make: *** [C:/Users/yury_/AppData/Local/Temp/codex-s306-20261209/probe.mk:4: probe-module] Error 86
```

This proves interception of the audit entry points under Make. The external guard also refuses non-loopback Python socket/DNS operations; it is not a claim of operating-system isolation for arbitrary executables. No live network command, push or remote proof was run.

**Scope proof — `git diff --stat c2324a0f` (exactly seven permitted files):**

```text
 docs/sprints/README.md                                             |   2 +-
 docs/sprints/sprint-306-the-code-names-every-package-it-imports.md | 236 +++++++++++++++++++++++++++++++++++++++++++++++++++++++++--------
 pyproject.toml                                                     |  10 ++-
 scripts/declared_imports.py                                        | 171 +++++++++++++++++++++++++++++++++++++++++++++++
 tests/fixtures/deliberation_guided_golden.json                     |   2 +-
 tests/test_declared_imports.py                                     | 196 ++++++++++++++++++++++++++++++++++++++++++++++++++++++
 uv.lock                                                            |  12 +++-
 7 files changed, 597 insertions(+), 32 deletions(-)
```

All four Appendix B hashes were rechecked after the 15 restorations and match the printed blob proof above. `git show --stat c2324a0f` confirmed the base changes `uv.lock` alone. Final handback commit SHA is reported in the builder's chat reply; the committed implementation SHA is `3fa747c7c3f8213d1d69e3e62155c0ab971f8610`.

**`make gate-ran`:** the planner's, after the push.

**Not met / verified failing:** Overall `make ci` verified failing (exit 2); dependency audit not done because network is prohibited. Steps 15-16 not done inside the stopped Make invocation, but both passed separately. Remote gate, push, merge, F1, F2, CodeQL comparison and deployment not done; planner follow-through.

---

## Return notes

- Restarted after planner amendment 1 on base `c2324a0f`, leaving the venv unchanged. No further law contradiction found. No law, image, existing test, tracker or design-log changes.
- Nine tests produce 25 cases rather than the prototype's 24 because U4 checks project and dev acceptance separately; the focused run is therefore 55 passed rather than 54. No test names or intended checks changed.
- Saved patch, logs, guard and mutation driver outside the worktree under `C:/Users/yury_/AppData/Local/Temp/codex-s306-20261209`. No `uv lock`, `uv sync`, golden regeneration or network command.
- The first implementation commit attempt failed because trailing-whitespace removed spaces from the pasted red output; re-staged the spec and all applicable hooks passed on retry. Production blob hashes remained exact.

---

## Closeout of the planner's prototype — measured 2026-12-09

Prototype `../proto-s306`, local branch `proto-s306` (never pushed), on `main` `121fe2e8`: base
`24732e50` (Dependabot's `uv.lock`, blob `430eb6cb`, the same blob as #97's `cbcc887a`), production
`b3d7ff12` (Appendix B), the planner's tests `217c2aca`. Its `.venv` was synced with `uv sync --frozen`
(dev group only, as CI). Kit OneDrive `s306-2026-12-09/`.

- **The checker on `main`'s `pyproject.toml`** (`python -m scripts.declared_imports`, the prototype's
  production files with `pyproject.toml` restored to `main`'s): exit 1,

  ```text
  azure-core: named nowhere in pyproject.toml (1 files, e.g. agents/master/key_vault.py)
  httpx: named nowhere in pyproject.toml (1 files, e.g. tests/test_operator_responses_wire.py)
  openai: CI imports it, but only extra llm names it (1 files, e.g. tests/test_operator_responses_wire.py)
  python-dotenv: named nowhere in pyproject.toml (37 files, e.g. conftest.py, scripts/accept.py, scripts/answer_status.py)
  requests: named nowhere in pyproject.toml (3 files, e.g. scripts/replay_dataset_sources.py, scripts/sp500_context.py, scripts/sp500_wiki.py)
  5 undeclared
  ```

  and on `b3d7ff12`: `every import is declared`, exit 0.
- **Red** on the base `24732e50`, the planner's tests in place, the venv as above: **2 failed, 28
  passed, 1 error** — the error the test file's import of `scripts.declared_imports`; the failures
  the two golden tests (`dspy_version` 3.4.0 against 3.5.0) (kit `red_on_base_24732e50.txt`).
- **Green** on `217c2aca`: the three files **54 passed** (24 of them the planner's) (kit `green_on_proto_217c2aca.txt`).
- **Breaks: 15 of 15 red** on `217c2aca`, each on its named test, the tree clean after (kit
  `s306_breaks_final.txt`). Two misses on the first run were the planner's: P2 passed vacuously
  with no finding (now it asserts exactly one), and B11 named P1, which cannot see it (now U5 alone).
- **`make ci`** on `217c2aca` (kit `proto_make_ci_217c2aca.txt`): **exit 0, all 16 steps; 5,689 passed, 9 skipped, 100.00 %**; the dependency
  audit clean but the one accepted advisory; detect-secrets and the untracked scan passed.
- **An earlier `make ci`** (on the first production commit) failed at detect-secrets alone: its
  keyword rule read the name table's Key Vault row, a dict entry whose key ends in the word for
  secrets, as a secret. The table is now pairs, which the rule does not read so; no pragma, no
  baseline entry.
- **The image and the probe**, the prompt hashes and the lock: the Measured table above.

---

## Appendix B — the change, measured on the planner's prototype

4 files. Apply the block below with `git apply` on the branch's first commit; then `git hash-object` on each file must print:

```text
2b99c1bf2589d9bd80b093c0f3c4ee38ae79f79a  pyproject.toml
52323e5dfb608c91770ced5a6ffb661a5ee8a110  uv.lock
981489ab1039d6c0f5504ad145260941b8cc46e7  tests/fixtures/deliberation_guided_golden.json
fd2fa5f5f236f739d2649c310886433e18f4e3a6  scripts/declared_imports.py
```

The block (`git diff` from the branch's first commit, Dependabot's lock, to the prototype's production commit, the golden last; four backticks fence it). Its empty lines inside a hunk are context lines whose one space the repository's whitespace hook removes; `git apply` reads an empty line as an empty context line (measured: this block, so stripped, applies to the first commit and gives the four blobs):

````diff
diff --git a/pyproject.toml b/pyproject.toml
index 679fba94..2b99c1bf 100644
--- a/pyproject.toml
+++ b/pyproject.toml
@@ -1,6 +1,6 @@
 [project]
 name = "trading-agents"
-version = "0.138.00"
+version = "0.138.01"
 description = "An operator-controlled, single-user, agent-based trading system. Domain logic lives only in agents; the kernel is plumbing; contracts are the shared boundary."
 requires-python = ">=3.13"
 dependencies = [
@@ -8,6 +8,7 @@ dependencies = [
     "msgpack>=1.2.1",
     "pydantic>=2.7",
     "pydantic-settings>=2.14.2",
+    "python-dotenv>=1.2.2",
 ]

 [project.scripts]
@@ -35,10 +36,12 @@ barrier = ["arch>=8.0.0"]
 llm = ["anthropic>=0.120.2", "openai>=2.49.0"]
 # Azure Service Bus pub/sub backend (P14). Install to activate AzureServiceBusBus.
 # azure-keyvault-secrets + azure-identity: master Key Vault accessor (P15 S75).
+# azure-core: the master imports its exceptions directly (S306).
 azure = [
     "azure-servicebus>=7.12",
     "azure-keyvault-secrets>=4.8",
     "azure-identity>=1.16",
+    "azure-core>=1.41.0",
 ]
 # DSPy runs the deliberator's debater turns at run time (ADR-0032, S254). Only
 # agents/deliberator/Dockerfile installs this extra, and it leaves `diskcache` and
@@ -67,6 +70,11 @@ dev = [
     "mutmut>=3.6.0",
     "numpy>=2.4",
     "dspy>=3.4.0",
+    # Imported by a test or by a script the tests import: named, so that no
+    # other package's release can take them away (S306, DL-344).
+    "httpx>=0.28.1",
+    "openai>=2.49.0",
+    "requests>=2.34.2",
 ]

 [tool.uv]
diff --git a/uv.lock b/uv.lock
index 430eb6cb..52323e5d 100644
--- a/uv.lock
+++ b/uv.lock
@@ -3161,17 +3161,19 @@ wheels = [

 [[package]]
 name = "trading-agents"
-version = "0.138.0"
+version = "0.138.1"
 source = { virtual = "." }
 dependencies = [
     { name = "cryptography" },
     { name = "msgpack" },
     { name = "pydantic" },
     { name = "pydantic-settings" },
+    { name = "python-dotenv" },
 ]

 [package.optional-dependencies]
 azure = [
+    { name = "azure-core" },
     { name = "azure-identity" },
     { name = "azure-keyvault-secrets" },
     { name = "azure-servicebus" },
@@ -3212,11 +3214,13 @@ dev = [
     { name = "celery" },
     { name = "detect-secrets" },
     { name = "dspy" },
+    { name = "httpx" },
     { name = "import-linter" },
     { name = "mcp" },
     { name = "mutmut" },
     { name = "mypy" },
     { name = "numpy" },
+    { name = "openai" },
     { name = "pip-audit" },
     { name = "pre-commit" },
     { name = "prometheus-client" },
@@ -3224,6 +3228,7 @@ dev = [
     { name = "pytest" },
     { name = "pytest-asyncio" },
     { name = "pytest-cov" },
+    { name = "requests" },
     { name = "ruff" },
 ]

@@ -3233,6 +3238,7 @@ requires-dist = [
     { name = "anthropic", marker = "extra == 'llm'", specifier = ">=0.120.2" },
     { name = "arch", marker = "extra == 'barrier'", specifier = ">=8.0.0" },
     { name = "arch", marker = "extra == 'forecaster'", specifier = ">=8.0.0" },
+    { name = "azure-core", marker = "extra == 'azure'", specifier = ">=1.41.0" },
     { name = "azure-identity", marker = "extra == 'azure'", specifier = ">=1.16" },
     { name = "azure-keyvault-secrets", marker = "extra == 'azure'", specifier = ">=4.8" },
     { name = "azure-servicebus", marker = "extra == 'azure'", specifier = ">=7.12" },
@@ -3247,6 +3253,7 @@ requires-dist = [
     { name = "psycopg", extras = ["binary"], marker = "extra == 'runtime'", specifier = ">=3.3.4" },
     { name = "pydantic", specifier = ">=2.7" },
     { name = "pydantic-settings", specifier = ">=2.14.2" },
+    { name = "python-dotenv", specifier = ">=1.2.2" },
     { name = "redis", marker = "extra == 'runtime'", specifier = ">=8.0.1" },
     { name = "torch", marker = "extra == 'forecaster'", specifier = ">=2.13.0", index = "https://download.pytorch.org/whl/cpu" },
     { name = "transformers", marker = "extra == 'forecaster'", specifier = ">=5.14.1" },
@@ -3259,11 +3266,13 @@ dev = [
     { name = "celery", specifier = ">=5.4" },
     { name = "detect-secrets", specifier = ">=1.5" },
     { name = "dspy", specifier = ">=3.4.0" },
+    { name = "httpx", specifier = ">=0.28.1" },
     { name = "import-linter", specifier = ">=2.13" },
     { name = "mcp", specifier = ">=2.0.0" },
     { name = "mutmut", specifier = ">=3.6.0" },
     { name = "mypy", specifier = ">=2.3.0" },
     { name = "numpy", specifier = ">=2.4" },
+    { name = "openai", specifier = ">=2.49.0" },
     { name = "pip-audit", specifier = ">=2.10.1" },
     { name = "pre-commit", specifier = ">=4.6.1" },
     { name = "prometheus-client", specifier = ">=0.26.0" },
@@ -3271,6 +3280,7 @@ dev = [
     { name = "pytest", specifier = ">=9.1.1" },
     { name = "pytest-asyncio", specifier = ">=0.23" },
     { name = "pytest-cov", specifier = ">=5" },
+    { name = "requests", specifier = ">=2.34.2" },
     { name = "ruff", specifier = ">=0.16.0" },
 ]

diff --git a/scripts/declared_imports.py b/scripts/declared_imports.py
new file mode 100644
index 00000000..fd2fa5f5
--- /dev/null
+++ b/scripts/declared_imports.py
@@ -0,0 +1,171 @@
+"""Every package the code imports is named in pyproject.toml (S306, DL-344).
+
+Agent: tooling
+Role: find each third-party import that resolves only because another package
+      depends on it, and each one CI runs that only an extra names.
+External I/O: reads pyproject.toml and the tracked Python files (git ls-files);
+writes findings to stdout. Run: uv run python -m scripts.declared_imports
+
+CI installs the project's dependencies and the dev group (`uv sync --frozen`).
+A package present only as another's dependency leaves with that package's next
+release, as `httpx` did when DSPy 3.5 dropped LiteLLM and OpenAI. Read
+statically, so every venv gets one answer; `importlib` imports are not seen.
+"""
+
+from __future__ import annotations
+
+import ast
+import re
+import sys
+import tomllib
+from pathlib import Path
+from typing import TYPE_CHECKING, NamedTuple
+
+from scripts.worktree_git import git
+
+if TYPE_CHECKING:
+    from collections.abc import Mapping
+
+ROOT = Path(__file__).resolve().parents[1]
+FIRST_PARTY = ("kernel", "contracts", "agents", "orchestration", "surfaces")
+#: The trees `make ci` holds to its size limit, and the conftest pytest loads.
+SCOPE = (*FIRST_PARTY, "scripts", "tests", "conftest.py")
+#: Import names whose distribution is called otherwise; the longest prefix wins.
+_RENAMED = (
+    ("azure.core", "azure-core"),
+    ("azure.identity", "azure-identity"),
+    ("azure.keyvault.secrets", "azure-keyvault-secrets"),
+    ("azure.servicebus", "azure-servicebus"),
+    ("dotenv", "python-dotenv"),
+    ("prometheus_client", "prometheus-client"),
+    ("pydantic_settings", "pydantic-settings"),
+)
+DISTRIBUTION_OF = dict(_RENAMED)
+#: The tables `uv sync --frozen` installs in CI.
+CI_TABLES = frozenset({"project", "group dev"})
+_NAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]*")
+
+
+class Import(NamedTuple):
+    """One import statement: where it is, what it names, whether CI runs it."""
+
+    path: str
+    module: str
+    runs_in_ci: bool
+
+
+def canonical(name: str) -> str:
+    """Normalise a distribution name as packaging does (PEP 503)."""
+    return re.sub(r"[-_.]+", "-", name).lower()
+
+
+def named(pyproject: str) -> dict[str, frozenset[str]]:
+    """Map each distribution pyproject.toml names to the tables naming it."""
+    data = tomllib.loads(pyproject)
+    project, groups = data["project"], data.get("dependency-groups", {})
+    tables = {"project": project["dependencies"]}
+    tables |= {
+        f"extra {k}": v for k, v in project.get("optional-dependencies", {}).items()
+    }
+    tables |= {f"group {k}": v for k, v in groups.items()}
+    found: dict[str, set[str]] = {}
+    for table, reqs in tables.items():
+        for req in reqs:
+            match = _NAME.match(req) if isinstance(req, str) else None
+            if match:
+                found.setdefault(canonical(match.group()), set()).add(table)
+    return {name: frozenset(where) for name, where in found.items()}
+
+
+def distribution(module: str) -> str:
+    """The distribution an import name comes from."""
+    parts = module.split(".")
+    for size in range(len(parts), 0, -1):
+        if (prefix := ".".join(parts[:size])) in DISTRIBUTION_OF:
+            return DISTRIBUTION_OF[prefix]
+    return canonical(parts[0])
+
+
+def is_test_file(path: str) -> bool:
+    """A file pytest collects or loads: CI runs every line of it."""
+    *dirs, name = Path(path).parts
+    return "tests" in dirs or name.startswith("test_") or name == "conftest.py"
+
+
+def imports(path: str, source: str) -> list[Import]:
+    """Every absolute import in one file; one inside a def runs only when called."""
+    tree = ast.parse(source, filename=path)
+    defs = (
+        n
+        for n in ast.walk(tree)
+        if isinstance(n, ast.FunctionDef | ast.AsyncFunctionDef)
+    )
+    deferred = {id(node) for fn in defs for node in ast.walk(fn)}
+    test_file = is_test_file(path)
+    found: list[Import] = []
+    for node in ast.walk(tree):
+        if isinstance(node, ast.Import):
+            modules = [alias.name for alias in node.names]
+        elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
+            modules = [node.module]
+        else:
+            continue
+        runs = test_file or id(node) not in deferred
+        found.extend(Import(path, module, runs) for module in modules)
+    return found
+
+
+def _verdict(
+    where: frozenset[str], items: list[Import]
+) -> tuple[str, list[str]] | None:
+    """Why a distribution fails, and the files that show it; None when it passes."""
+    if not where:
+        return "named nowhere in pyproject.toml", sorted({i.path for i in items})
+    in_ci = sorted({i.path for i in items if i.runs_in_ci})
+    if in_ci and not where & CI_TABLES:
+        return f"CI imports it, but only {', '.join(sorted(where))} names it", in_ci
+    return None
+
+
+def findings(pyproject: str, sources: Mapping[str, str]) -> list[str]:
+    """One line per distribution imported but not named where it must be."""
+    tables = named(pyproject)
+    local = {*FIRST_PARTY, "scripts", "tests", *(Path(p).stem for p in sources)}
+    by_dist: dict[str, list[Import]] = {}
+    for path, source in sources.items():
+        for item in imports(path, source):
+            top = item.module.split(".")[0]
+            if top in sys.stdlib_module_names or top in local or top == "__future__":
+                continue
+            by_dist.setdefault(distribution(item.module), []).append(item)
+    lines = []
+    for dist, items in sorted(by_dist.items()):
+        verdict = _verdict(tables.get(dist, frozenset()), items)
+        if verdict:
+            reason, paths = verdict
+            shown = ", ".join(paths[:3])
+            lines.append(f"{dist}: {reason} ({len(paths)} files, e.g. {shown})")
+    return lines
+
+
+def tracked_sources(root: Path) -> dict[str, str]:
+    """The tracked Python files in scope, by repository path; none is an error."""
+    listed = git("ls-files", "--", *SCOPE, cwd=root).split()
+    listed = [path for path in listed if path.endswith(".py")]
+    if not listed:
+        raise RuntimeError(f"git ls-files listed no Python file under {root}")
+    return {path: (root / path).read_text(encoding="utf-8") for path in listed}
+
+
+def main() -> int:
+    """Print each finding; exit 1 when there is any."""
+    pyproject = (ROOT / "pyproject.toml").read_text(encoding="utf-8")
+    lines = findings(pyproject, tracked_sources(ROOT))
+    for line in lines:
+        print(line)
+    print(f"{len(lines)} undeclared" if lines else "every import is declared")
+    return 1 if lines else 0
+
+
+if __name__ == "__main__":  # pragma: no cover - CLI entrypoint
+    sys.exit(main())
diff --git a/tests/fixtures/deliberation_guided_golden.json b/tests/fixtures/deliberation_guided_golden.json
index 8e613b2f..981489ab 100644
--- a/tests/fixtures/deliberation_guided_golden.json
+++ b/tests/fixtures/deliberation_guided_golden.json
@@ -1,7 +1,7 @@
 {
   "generator": "scripts/render_guided_turn_golden.py",
   "command": "LITELLM_LOCAL_MODEL_COST_MAP=True PYTHONPATH=. uv run --frozen --extra optimizer python scripts/render_guided_turn_golden.py",
-  "dspy_version": "3.4.0",
+  "dspy_version": "3.5.0",
   "prefix": "Your input fields are:\n1. `decision` (str): the decision under test\n2. `context` (str): the evidence packet for this decision; every value you read comes from here\n3. `transcript` (str): the debate so far\nYour output fields are:\n1. `reasoning` (GuidedReasoning): \n2. `argument` (str): step 3: your turn, at most ~5 sentences, built only from your readings and gaps\nAll interactions will be structured in the following way, with the appropriate values filled in.\n\n[[ ## decision ## ]]\n{decision}\n\n[[ ## context ## ]]\n{context}\n\n[[ ## transcript ## ]]\n{transcript}\n\n[[ ## reasoning ## ]]\n{reasoning}        # note: the value you produce must adhere to the JSON schema: {\"type\": \"object\", \"$defs\": {\"EvidenceReading\": {\"type\": \"object\", \"properties\": {\"bears_on\": {\"type\": \"string\", \"description\": \"how it bears on the decision under test\", \"enum\": [\"supports\", \"against\", \"neutral\"], \"title\": \"Bears On\"}, \"meaning_here\": {\"type\": \"string\", \"description\": \"one clause: what this measures in THIS system, not in general finance\", \"title\": \"Meaning Here\"}, \"metric\": {\"type\": \"string\", \"description\": \"the exact name as it appears in the evidence packet\", \"title\": \"Metric\"}, \"value\": {\"type\": \"string\", \"description\": \"the value copied exactly as the packet writes it\", \"title\": \"Value\"}}, \"required\": [\"metric\", \"value\", \"meaning_here\", \"bears_on\"], \"title\": \"EvidenceReading\"}}, \"description\": \"Read before you argue: each later step may use only what the earlier steps established.\", \"properties\": {\"gaps\": {\"type\": \"array\", \"description\": \"step 2: evidence the packet lacks, marks unavailable, or leaves unit/scope unknown\", \"items\": {\"type\": \"string\"}, \"title\": \"Gaps\"}, \"readings\": {\"type\": \"array\", \"description\": \"step 1: every value your argument relies on, read from the packet\", \"items\": {\"$ref\": \"#/$defs/EvidenceReading\"}, \"title\": \"Readings\"}}, \"required\": [\"readings\", \"gaps\"], \"title\": \"GuidedReasoning\"}\n\n[[ ## argument ## ]]\n{argument}\n\n[[ ## completed ## ]]\n",
   "requirements": "Respond with the corresponding output fields, starting with the field `[[ ## reasoning ## ]]` (must be formatted as a valid Python GuidedReasoning), then `[[ ## argument ## ]]`, and then ending with the marker for `[[ ## completed ## ]]`.",
   "system": [
````

---

## Appendix C — the 15 breaks, as exact replacements

Plant each on the tree after Appendix B, one at a time; `\n` is a line break. Each must turn every test named in its row red (`tests/test_declared_imports.py::<name>`, run alone). Restore the file before the next.

| Break | File | Exact old text | Exact new text | Must turn red |
| --- | --- | --- | --- | --- |
| B1 python-dotenv undeclared | `pyproject.toml` | `    "python-dotenv>=1.2.2",\n` | *(the line removed)* | `test_the_repository_declares_every_import_it_makes` |
| B2 azure-core undeclared | `pyproject.toml` | `    "azure-core>=1.41.0",\n` | *(the line removed)* | `test_the_repository_declares_every_import_it_makes` |
| B3 httpx undeclared | `pyproject.toml` | `    "httpx>=0.28.1",\n` | *(the line removed)* | `test_the_repository_declares_every_import_it_makes` |
| B4 openai left to the llm extra | `pyproject.toml` | `    "openai>=2.49.0",\n` | *(the line removed)* | `test_the_repository_declares_every_import_it_makes` |
| B5 requests undeclared | `pyproject.toml` | `    "requests>=2.34.2",\n` | *(the line removed)* | `test_the_repository_declares_every_import_it_makes` |
| B6 dotenv row dropped from the name table | `scripts/declared_imports.py` | `    ("dotenv", "python-dotenv"),\n` | *(the line removed)* | `test_the_repository_declares_every_import_it_makes`<br>`test_an_import_maps_to_its_distribution` |
| B7 an extra counted as installed in CI | `scripts/declared_imports.py` | `CI_TABLES = frozenset({"project", "group dev"})` | `CI_TABLES = frozenset({"project", "group dev", "extra llm"})` | `test_each_declaration_s306_adds_is_load_bearing`<br>`test_findings_name_each_rule` |
| B8 a test file's def import counted as lazy | `scripts/declared_imports.py` | `runs = test_file or id(node) not in deferred` | `runs = id(node) not in deferred` | `test_where_an_import_sits_decides_whether_ci_runs_it`<br>`test_findings_name_each_rule` |
| B9 conftest not a test file | `scripts/declared_imports.py` | `name.startswith("test_") or name == "conftest.py"` | `name.startswith("test_")` | `test_where_an_import_sits_decides_whether_ci_runs_it` |
| B10 conftest out of scope | `scripts/declared_imports.py` | `SCOPE = (*FIRST_PARTY, "scripts", "tests", "conftest.py")` | `SCOPE = (*FIRST_PARTY, "scripts", "tests")` | `test_the_repository_declares_every_import_it_makes` |
| B11 relative imports read as third-party | `scripts/declared_imports.py` | `isinstance(node, ast.ImportFrom) and node.level == 0 and node.module` | `isinstance(node, ast.ImportFrom) and node.module` | `test_local_stdlib_future_and_relative_imports_are_not_third_party` |
| B12 an empty file list passes | `scripts/declared_imports.py` | `    if not listed:\n        raise RuntimeError(` | `    if False:\n        raise RuntimeError(` | `test_an_empty_file_list_is_an_error_not_a_pass` |
| B13 stdlib read as third-party | `scripts/declared_imports.py` | `if top in sys.stdlib_module_names or top in local` | `if top in local` | `test_the_repository_declares_every_import_it_makes`<br>`test_local_stdlib_future_and_relative_imports_are_not_third_party` |
| B14 names not lower-cased | `scripts/declared_imports.py` | `return re.sub(r"[-_.]+", "-", name).lower()` | `return re.sub(r"[-_.]+", "-", name)` | `test_tables_are_read_by_canonical_name_and_skip_group_includes` |
| B15 an extra-only import inside a def flagged | `scripts/declared_imports.py` | `if in_ci and not where & CI_TABLES:` | `if not where & CI_TABLES:` | `test_the_repository_declares_every_import_it_makes`<br>`test_findings_name_each_rule` |

## Planner's verification — 2026-12-09

Kit OneDrive `s306-2026-12-09/handback/`.

- **Blobs:** each of the 4 Appendix B files on `3fa747c7` has the blob Appendix B names; the branch changes those four, `tests/test_declared_imports.py`, this spec and the sprint README, nothing else.
- **Breaks:** the kit's `s306_breaks.py` against the builder's tests: 15 of 15 red, each on its named tests, the tree clean after (`breaks_vs_builder.txt`).
- **The planner's tests in place:** the prototype's `tests/test_declared_imports.py` in place of the builder's: the step-2 command 54 passed on the builder's code; the builder's file restored after.
- **`make ci`:** exit 0, all 16 steps; 5,690 passed, 9 skipped, 100.00 %; the dependency audit clean but the one accepted advisory (`PYSEC-2026-2447`, diskcache); detect-secrets and the untracked scan passed (`planner_make_ci.txt`).
- **Gate:** `make gate-ran` from `../ta-s306`: GATE PROVEN for `99fcfb3a5b131c2f56b819e8c09238d048c903ef`.
- **CodeQL:** 151 open on the branch against S305's 151, read after the analyses had finished: the same alerts by number and by rule and path; 0 errors (`codeql_open_sprint306.txt`, now the baseline).
- **`main`:** fast-forwarded `54e3448a` → `99fcfb3a`, tag `v0.138.01`; the main checkout's venv synced (`uv sync --inexact --locked --all-extras`), DSPy 3.5 in it. Dependabot closed #97 itself at 09:56 UTC (20:56 AEDT) once `main` held its updates; its 30 filelock alerts stay open ([DL-343](../design-log.md): the graph is still frozen).
- **F1:** (a) `scripts.declared_imports` on merged `main` in the main checkout's venv: `every import is declared`, exit 0. (b) The deliberator image's own sync, `uv 0.4.29` with its Dockerfile's flags, into a scratch venv, then S254's boundary probe there: `served 2; client calls 2; ledger rows 2; own engines 2; cache files 0; history 0; sockets refused`, exit 0, no `diskcache` or `litellm` installed (`f1_ab_99fcfb3a.txt`, `f1b_deliberator_sync_uv0429.txt`). (c) The image build on the merge, run 48275350634 on `99fcfb3a`: VERIFIED FAILING, 15 of 15 at Trivy, every image on one finding outside this sprint, CVE-2026-136270, glibc `2.41-12+deb13u5+dhi1` in `dhi.io/python:3.13` (`trivy_libc6_99fcfb3a.txt`). It escalates only through a setuid, setgid or file-capability program; the 15 images share the base layers, and the analyst image's 5,695 entries hold none of those; the images run as 65532 with no shell (`setuid_scan_analyst_latest.txt`, by `scan_setuid.py`). `chore-trivy-libc6-output-charset` accepted that one ID until 2026-12-19, with the OpenSSL pair ([DL-339](../design-log.md) amendment 1; `49892779`, GATE PROVEN, `main` fast-forwarded). `build-images.yml`'s path filter does not read `.trivyignore`, so that push built nothing; dispatched on `main` at `49892779` (run 48287666237, tagged with the SHA only): 15 of 15, each build, scan and entrypoint smoke `success`. PASS.
- **Deploy:** on the operator's word, outside 22:30 to 23:40 UTC: 0 lines moved in `orchestration/packs/` since `s305`'s `25b762a5`, and every `_B64` pack on the 18 targets decodes to the same repo file as at `s305` (the other 15 are the master's public key) (`deploy_packs_s306.txt`), so an image-only retag. Images `s306` from `main` at `49892779`, not from `v0.138.01`, whose `.trivyignore` lacks the glibc line; `49892779` is `v0.138.01` plus that line and the design log (run 48288083388, 15 of 15). The 16 apps, `dispatcher-cron` and `status-cron` retagged 11:08 to 11:15 UTC, 18 of 18 `Succeeded`, every app `Running`, each equal to the snapshot taken before it but for the image tag, KEDA rules included (`fleet_before_s306.json`, `fleet_after_s306.json`, `deploy_verify_s306.txt`, by `fleet_snap.py` and `fleet_verify.py`); `DeployRecord` `deploy:2026-12-09T11:16:10.312947+00:00:s306:49892779…` (`deploy_record_s306.txt`).
- **Then `s306a`:** `chore-build-images-on-trivyignore` (`626cbef4`, GATE PROVEN, [DL-339](../design-log.md) amendment 2) changed `build-images.yml`, which the board's deploy currency counts as code the fleet runs, so it read *behind* by that one file. On the operator's word: images `s306a` from `626cbef4` (run 48299410141, 15 of 15), the 18 targets retagged 12:15 to 12:22 UTC, 18 of 18 `Succeeded` and equal to the snapshot but for the tag, packs as at `s306`; `DeployRecord` `deploy:2026-12-09T12:23:10.926717+00:00:s306a:626cbef4…`; the board reads current (`deploy_packs_s306a.txt`, `deploy_verify_s306a.txt`, `deploy_record_s306a.txt`).
- **Not done:** F2 (the first `sched-` run on `s306a`, the same code, ACCEPTANCE PASS; its first debated order 0 failed open, the three `system_prompt_hash` unchanged, `prompt_recipe_hash` equal to merged `main`'s).
