<!-- Agent: planning | Role: sprint handover -->
# Sprint 299 — STATE.md is held to 200 lines by the gate, not to 40 KB

**Phase:** Etalon-first continuous improvement (DL-19)
**Branch:** `sprint-299-state-is-held-to-200-lines-by-the-gate`
**Status:** MERGED 2026-12-03 — fast-forwarded to `603d8bd2`, no bump, no tag, GATE PROVEN; F1 PASS; no deploy
**Version:** *no bump* (tooling only: no package behaviour changes)
**Effort:** S
**Decisions:** [DL-335](../design-log.md) (this sprint's eight decisions, made and measured) · [work-queue 147](../work-queue.md)

> **Why this bump kind.** None. The change is a `make ci` script, its self-test case, its tests and
> the housekeeping charter; nothing the package ships behaves differently (S261, which built this gate,
> took no bump either). Python files change, so it still runs the full cycle: branch, `make ci`,
> `make gate-ran`.

---

## 🔴 MUST RULE — read the laws for every element you touch, BEFORE you write any code

**This is a gate, not advice. Do not open an editor until step 1 is done.**

| Location | What lives there | How to treat it |
| --- | --- | --- |
| `ops/departments/housekeeping/charter.md` | The housekeeping department's operational law (OPS-TRIM: the tracker limits the gate reads) | **Appendix B amends it to v0.7** (one table row, three sentences, one changelog row). Apply it; do not write your own |
| `docs/laws/conventions.md` | Module headers, test docstrings | Binds every new file and every test docstring |
| `docs/laws/drift-register.md` | Where a law found wrong or silent is recorded | The one law-adjacent file you may append to; this sprint expects no row |

No agent's `laws.md` binds this sprint: `scripts/` and `tests/` are tooling, and no agent, contract or
graph label is touched.

### The rule

1. **Before writing code**, read `ops/departments/housekeeping/charter.md` (OPS-TRIM whole, and its
   Changelog), [`docs/laws/conventions.md`](../laws/conventions.md),
   [`docs/laws/drift-register.md`](../laws/drift-register.md), and DL-335 in `docs/design-log.md`.
2. **Answer the law-cycle question** (answered below; confirm it) and **write the Law reading record**
   (at the bottom) before your first change.
3. **If a law contradicts this spec, STOP and report.**
4. **If a law is silent** where you needed a decision, record it and add a `drift-register.md` row.

### The law-cycle question — answered

> **Does this sprint change any file in `contracts/`, or add a guarantee an agent did not previously
> make?**

**No.** No `contracts/` change and no agent guarantee. The charter's own rule changes (a limit may be
counted in lines; `STATE.md`'s is 200 lines), and Appendix B carries that amendment with its changelog
row (v0.6 → v0.7). No agent ledger or rollup moves.

### Element → law map

| Element you will touch | Law file(s) to read first | Why it binds |
| --- | --- | --- |
| `scripts/check_tracker_size.py` | the charter's OPS-TRIM; conventions | OPS-TRIM: the gate reads the table and holds no limit of its own; a row it cannot read fails the gate |
| `ops/departments/housekeeping/charter.md` | the charter itself | OPS-TRIM's table and its "A row is read as" sentence are the rule the gate enforces |
| `scripts/gate_selftest_docs_cases.py` | conventions | every gate has a planted case that must fail |
| `tests/test_check_tracker_size.py`, `tests/tracker_size_fixtures.py`, new `tests/test_check_tracker_size_lines.py` | conventions | module headers; docstrings name the case (`T10`, `L1`, ...) |

⚠️ **The table stays fail-closed.** A limit cell that is neither `N KB` nor `N lines` (a whole number
above 0) must still fail the whole table before any `[OK]` line. If your change would let a cell pass
that the charter's sentence does not name, stop and report.

---

## Goal

`make ci`'s tracker step reads a limit in lines as well as in KB, and the charter's row for
`docs/STATE.md` reads `200 lines`. At merge, the step prints
`[OK] docs/STATE.md: 112 of 200 lines (56 %)` (or the day's count) and fails `STATE.md` at 201 lines,
whatever its bytes; it reports a line limit as due from 75 % (150 of 200), where the module size check
warns. The other six trackers are read, reported and failed in bytes exactly as today.

## Why (context)

The operator, 2026-12-03: *"State.md is managed as any other files = by the number of lines that is
200. Not by bytes"*. The charter (v0.6) already says so in prose, but the gate reads only `N KB` and
test T12 pins the table, so `STATE.md`'s 40 KB row had to stay, and the gate still reports and fails
`STATE.md` on bytes. A trim was run that day on the byte reading (90 % of 40 KB at 130 lines). Until
the gate counts lines, the rule the operator set and the rule `make ci` enforces are two rules.

### Measured, 2026-12-03 — read these before designing

| Claim | Value | How it was measured |
| --- | --- | --- |
| The gate reads only KB | `_LIMIT_CELL = re.compile(r"(\d+) KB")`, fullmatch; any other cell raises `CharterError` | *[measured 2026-12-03, read whole]* `scripts/check_tracker_size.py` (115 lines on `main` `b50ba023`) |
| T10, T11, T12 pin byte integers | `{"docs/a.md": 2000, ...}`; T12 pins all seven real rows, `"docs/STATE.md": 40000` | *[measured, read whole]* `tests/test_check_tracker_size.py` (165 lines) |
| The module check's line | `len(path.read_text(encoding="utf-8").splitlines())`; `WARN_LIMIT = 150`, `FAIL_LIMIT = 200` | *[measured, read]* `scripts/check_module_size.py:24-25, 51-53` |
| `STATE.md` today | 112 lines, 25,410 bytes | *[measured 2026-12-03]* `wc -l`, `wc -c` on `main` |
| The gate on `main` today | `[OK] docs/STATE.md: 25,410 of 40,000 bytes (63 %)`; all seven OK | *[measured]* `main`'s `scripts/check_tracker_size.py`, run with the prototype's venv from the main checkout |
| The prototype on the real repo | `[OK] docs/STATE.md: 112 of 200 lines (56 %)`; the six others unchanged | *[measured]* the same command in `../ta-s299-proto` |
| Who else reads the 40 KB | only the charter (row and two sentences) and T12 | *[measured]* `grep -rn "40 KB\|40,000" --include=*.md --include=*.py .` outside the design log, sprint docs and archives: the charter, the work-queue row, a functionality-check row of S261 and the maintenance ledger (history, untouched) |
| The gate self-test | one tracker case on `main`, in KB; the diff adds one | *[measured]* `make gate-selftest` on the prototype prints `42/42 passed` with the new case |
| Is the tracker script in an image? | No: `orchestration/Dockerfile` copies `scripts/dispatch_scheduled_run.py` and `scripts/universe_sp100.txt` only | *[measured]* `grep -n "scripts/" orchestration/Dockerfile agents/*/Dockerfile` |

---

## Scope — and what is deliberately NOT here

1. **The failing tests first** (Test plan): eight new cases `L1`–`L8` in
   `tests/test_check_tracker_size_lines.py`, five more bad rows in `tests/tracker_size_fixtures.py`, and
   T10, T11, T12 amended to the new `Limit` values. Run red on the unchanged production files.
2. **Apply Appendix B**: `scripts/check_tracker_size.py` (a `Limit(size, unit)`, `N lines` read beside
   `N KB`, `stored_lines`, per-unit warning), `scripts/gate_selftest_docs_cases.py` (the
   `tracker-size-lines` can-fail case), and the charter v0.7.
3. **Prove the twelve breaks of Appendix C** red on the named tests.

### Out of scope (do NOT build this sprint)

- **The other six trackers' limits.** They stay in bytes (DL-335 D5).
- **A gate on STATE's header line.** The three-clause header rule stays prose (DL-335 D4, named residue).
- **The module size check.** Untouched; this sprint only counts a line the way it does.
- **`docs/STATE.md`, `docs/work-queue.md`, `docs/design-log.md`.** The planner's; do not edit.
- **No ADR reversal.**

### The road not taken (LAW-06)

- **Both a byte and a line limit on STATE.** Rejected: the operator said *"Not by bytes"*.
- **All seven trackers in lines.** Rejected: the six are long-rowed (the sprints README is 368 lines in
  58 KB); the charter's reason for bytes still holds for them.
- **Counting newlines (`wc -l`).** Rejected: misses an unterminated last line, so "200 lines" would mean
  one thing for a module and another for a tracker.
- **A fixed warning at 150 lines.** Rejected: a number of the script's own; 75 % gives 150 for 200 and
  stays right for any other line limit.
- **Accepting `200 line`, `200 Lines` or `200lines`.** Rejected: second spellings no one reads; the table
  stays fail-closed.

---

## The design decisions — made, and recorded in DL-335

D1 the cell reads `N KB` or `N lines`, nothing else; `read_limits` returns `Limit(size, unit)` · D2 a
line is counted as the module size check counts one, undecodable bytes replaced · D3 a line limit is due
from 75 %, a KB limit from 90 % · D4 STATE's row is `200 lines`, no byte limit beside it · D5 the other
six stay in bytes · D6 the line report reads as the byte one with `lines` · D7 a second self-test case ·
D8 no bump, full cycle. Read DL-335 for each one's reason and what it ruled out.

---

## Blast radius — measured 2026-12-03

| What | Detail |
| --- | --- |
| Files changed | `scripts/check_tracker_size.py` (115 → **136**), `scripts/gate_selftest_docs_cases.py` (45 → **60**), `ops/departments/housekeeping/charter.md`; tests: `tests/test_check_tracker_size.py` (165 → **166**), `tests/tracker_size_fixtures.py` (71 → **76**), new `tests/test_check_tracker_size_lines.py` (**107**) |
| Agents affected | none |
| Contract change? | no |
| Graph vocabulary change? | no |
| New env keys / tunables | none |
| Deploy implication | none: no image copies these files |
| Rollback | `git revert` of the merge commit; nothing outside the repository changes |

---

## Steps, in order

1. **Read the laws** (MUST RULE above) and write the Law reading record.
2. **Write the tests** of the Test plan and run them on the unchanged production files. Expected:
   **11 failed, 10 passed**. Paste the output.
3. **Apply Appendix B** with `git apply`; check the three blob ids.
4. **Run the same tests: 21 passed.**
5. **Prove the twelve breaks** of Appendix C, one at a time, each restored.
6. **`make ci` green** — every step, **redirected to a file, never piped**.
7. **Fill the handback sections** at the bottom of this file.

---

## Test plan

All in the repository's `tests/` folder. The command for steps 2 and 4:

```text
uv run --no-sync pytest tests/test_check_tracker_size.py tests/test_check_tracker_size_lines.py --no-cov -q -p no:cacheprovider
```

### Amend: `tests/tracker_size_fixtures.py`

Append these five strings to `BAD_ROWS`, after `"| \`docs/bad.md\` |"`, in this order (T7 then
fails each one closed; B1 and B2 depend on the first and fourth):

```text
"| `docs/bad.md` | 200 line |"
"| `docs/bad.md` | 200 Lines |"
"| `docs/bad.md` | 0 lines |"
"| `docs/bad.md` | 200lines |"
"| `docs/bad.md` | 200 lines 40 KB |"
```

### Amend: `tests/test_check_tracker_size.py` (T1–T9, T13 untouched)

| # | Test (name unchanged) | Change |
| --- | --- | --- |
| T10 | `test_padded_cells_and_aligned_rule_rows_read` | expects `{"docs/a.md": checker.Limit(2000, "bytes"), "docs/b.md": checker.Limit(1000, "bytes")}` |
| T11 | `test_only_ops_trim_limit_table_is_read` | expects `{"docs/a.md": checker.Limit(2000, "bytes")}` |
| T12 | `test_repository_charter_tracks_seven_existing_files` | expects `"docs/STATE.md": checker.Limit(200, "lines")` and the six others as `checker.Limit(<the same bytes>, "bytes")`; docstring: `T12: the real charter's seven limits, STATE.md's in lines, name real files.` |

### New: `tests/test_check_tracker_size_lines.py`

Module header per conventions (`Agent: tests`, a `Role:`, `External I/O: temporary files only.`).
Use the fixtures' `load_checker`, `plant` and `CHARTER`. Each docstring starts with its case id.
Exactly these names; the break script judges by them.

| # | Test name | Plants (charter row(s) → file bytes) | Must prove (exact) |
| --- | --- | --- | --- |
| L1 🎯 | `test_state_is_held_by_lines_not_bytes` | `docs/a.md` `200 lines` → `(b"x" * 399 + b"\n") * 130` (52,000 bytes, over the old 40 KB) | `main` returns 0; stdout is exactly `[OK] docs/a.md: 130 of 200 lines (65 %)\n` |
| L2 | `test_one_line_over_fails_and_exact_limit_warns` | `docs/over.md` `200 lines` → `b"x\n" * 201`; `docs/at.md` `200 lines` → `b"x\n" * 200` | returns 1; stdout contains `[FAIL] docs/over.md: 201 of 200 lines, over by 1.`, `do not raise the limit`, and `[WARN] docs/at.md: 200 of 200 lines (100 %)\n` |
| L3 | `test_line_limit_warns_from_seventy_five_percent` | `docs/low.md` `200 lines` → 149 lines; `docs/due.md` `200 lines` → 150 lines | returns 0; stdout is exactly `[OK] docs/low.md: 149 of 200 lines (74 %)\n[WARN] docs/due.md: 150 of 200 lines (75 %)\n` |
| L4 | `test_line_ends_and_a_last_line_without_one` | `docs/a.md` `3 lines` → `b"x" * 50000 + b"\r\ntwo\nthree"` | `checker.stored_lines(path) == 3`; returns 0; stdout is exactly `[WARN] docs/a.md: 3 of 3 lines (100 %)\n` |
| L5 | `test_lines_count_as_the_module_size_check_counts` | one file, rewritten with each of `"a\nb\n"`, `"a\r\nb\r\n"`, `"a\nb"`, `"\n\n\n"`, `"a\n\n"`, `""`, `"a\u2028b\n"` (UTF-8) | for each, `checker.stored_lines(path) == importlib.import_module("scripts.check_module_size")._line_count(path)` |
| L6 | `test_kb_and_lines_rows_read_side_by_side` | `docs/a.md` `200 lines` → `b"x\n" * 10`; `docs/b.md` `2 KB` → `b"x" * 500` | `read_limits` returns `{"docs/a.md": Limit(200, "lines"), "docs/b.md": Limit(2000, "bytes")}`; `main` returns 0; stdout is exactly `[OK] docs/a.md: 10 of 200 lines (5 %)\n[OK] docs/b.md: 500 of 2,000 bytes (25 %)\n` |
| L7 | `test_undecodable_tracker_is_counted_not_crashed` | `docs/a.md` `2 lines` → `b"\xff\xfe\n" * 3` | returns 1, no exception; stdout contains `[FAIL] docs/a.md: 3 of 2 lines, over by 1.` |
| L8 | `test_missing_tracker_with_a_line_limit_fails` | `docs/gone.md` `200 lines`, no file | returns 1; stdout contains `[FAIL] docs/gone.md: named in` |

Write `"a\u2028b\n"` with the escape, never the character itself: ruff's `RUF001` refuses a literal
LINE SEPARATOR, and some editors insert one silently (it happened on the prototype).

---

## Success factors

- [x] On the real repository, `uv run --no-sync python scripts/check_tracker_size.py` prints
      `[OK] docs/STATE.md: <n> of 200 lines (<p> %)` and the six other trackers' lines in bytes, exit 0.
- [ ] A tracker over a line limit fails the step and the gate self-test proves it (`tracker-size-lines`
      rejected, `42/42 passed`).
- [x] The byte reports are unchanged: T1–T6, T8, T9, T13 pass with no edit.
- [x] Red 11 failed, 10 passed before Appendix B; green 21 passed after it.
- [x] Twelve breaks red on the named tests, each restored.
- [x] Every touched module under 200 lines.
- [ ] `make ci` exit 0, 100.00 % coverage.

---

## Traps

🪤 **Do not run `uv lock` or `uv sync`, in any form.** No version bump: `pyproject.toml` and `uv.lock`
do not change.

🪤 **T7 passes on the unchanged tree with the five new bad rows**, because the old checker rejects them
too. That is expected; the red count (11 failed, 10 passed) includes it. B1 and B2 are what prove the
new rows matter.

🪤 **The line separator in L5.** Write `"a\u2028b\n"` as an escape. A literal U+2028 fails ruff (`RUF001`).

🪤 **`importlib.import_module("scripts.check_module_size")` in L5** reaches a private `_line_count`. That
is the point (the two counts are the same function's answer); ruff does not object.

🪤 **Apply the diff; do not retype.** The blob ids catch a single different byte. The charter's lines are
long; an editor that re-wraps Markdown will change them.

🪤 **`ruff format` runs as a pre-commit hook.** Run `uv run --no-sync ruff format` on the test files
before committing. No `# noqa`.

🪤 **B12 is judged by `make gate-selftest`**, not by pytest (about a minute). It prints
`FAIL  can-fail: tracker-size-lines — gate exited 0 on a planted violation` while broken.

🪤 **Paste step lines and verdicts into the Closeout, not the whole `make ci` log.**

---

## Guardrails (every sprint)

- No agent imports another agent; kernel imports nothing above it (`import-linter`).
- Every module < 200 lines (warn at 150), tests included. No new `# noqa`.
  📌 Prototype sizes: `scripts/check_tracker_size.py` **136**, `scripts/gate_selftest_docs_cases.py` **60**,
  `tests/test_check_tracker_size.py` **166** (over the 150 warning already at 165; do not grow it beyond the
  amendments), `tests/tracker_size_fixtures.py` **76**, `tests/test_check_tracker_size_lines.py` **107**.
- Module docstring declares `Agent:` / `Role:` / `External I/O:`.
- No magic numbers: the percentages live in `WARN_PERCENT`, named in Appendix B.
- `make ci` **every step** green, **100.00 % coverage floor**. **Never measure the gate through a
  pipe.** Redirect to a file and read the file.
- No version bump; `pyproject.toml` and `uv.lock` untouched.
- Secrets never through the worktree. The worktree has **no `.env`** and this sprint needs none.
  **State which tree you ran in.**

---

## Sequencing after merge (the planner's)

1. The planner re-measures: the three blobs against Appendix B; the planner's three test files run in
   place of the builder's; the break script against the builder's tests (12 breaks); the branch pushed;
   **`make gate-ran` exits 0** from `../ta-s299`, its SHA checked against `git rev-parse HEAD`; the open
   CodeQL alerts set-diffed against the baseline of 140, **after the branch's CI has finished**.
2. Merge to `main` (fast-forward if it can), no tag (no bump). **Post-merge CodeQL** and CI checked on
   `main`.
3. **F1, from the main checkout, $0:** `scripts/check_tracker_size.py` prints `STATE.md` in lines and the
   six others in bytes, exit 0; `make gate-selftest` prints `42/42 passed` with `tracker-size-lines`
   rejected. A row in `docs/laws/functionality-checks.md`.
4. **No deploy**: no image copies these files.
5. Work-queue 147 closes at F1. The planner's memory note on STATE's limit drops its "until wq 147" clause.

---

## Handover — paste this to Codex

```text
You are building Sprint 299 in the worktree ../ta-s299, on the branch
sprint-299-state-is-held-to-200-lines-by-the-gate. Never work on main.

Read docs/sprints/sprint-299-state-is-held-to-200-lines-by-the-gate.md, whole, before anything
else. It is the spec, and its bottom sections are your handback. Every decision is made: Appendix B
is the whole production change (three files, the charter amendment included), and you write one new
test file and amend two.

In order:
1. Read ops/departments/housekeeping/charter.md (OPS-TRIM and its Changelog), docs/laws/conventions.md,
   docs/laws/drift-register.md, and DL-335 in docs/design-log.md. Fill the Law reading record in the
   spec BEFORE any change. The law-cycle answer: No (no contracts/ change, no agent guarantee; the
   charter's amendment is in Appendix B).
2. Write the tests of the Test plan: append the five BAD_ROWS to tests/tracker_size_fixtures.py; amend
   T10, T11 and T12 in tests/test_check_tracker_size.py; create tests/test_check_tracker_size_lines.py
   with L1-L8. Exactly the test names given. Run
     uv run --no-sync pytest tests/test_check_tracker_size.py tests/test_check_tracker_size_lines.py --no-cov -q -p no:cacheprovider
   on the unchanged production files and paste the output into the Closeout. Expected: 11 failed, 10 passed.
3. Apply Appendix B: save its diff block to a file outside the repository's tracked files and run
   git apply on it. Then git hash-object on the three files must print the three blob ids Appendix B
   gives.
4. Run the same pytest command again: 21 passed.
5. Plant the 12 breaks of Appendix C one at a time. B1-B11 must go red on the test named for each
   (pytest command above); B12 must make `make gate-selftest` print a FAIL line for
   can-fail: tracker-size-lines. Restore each with git checkout of that file before the next (commit
   your work first, or keep a copy, so the restore returns your built file).
6. Run uv run --no-sync ruff format on the test files, then make ci redirected to a file, and read
   the file. If a step cannot run in your sandbox (the dependency audit needs a network), say
   "not done" for that step and paste its lines.
7. Fill Test plan results, Closeout and Return notes; set Status to BUILT here and in this sprint's
   row of docs/sprints/README.md (the row's status cell must lead with BUILT). Commit on the branch
   if your sandbox lets you write the repository's git directory; if not, leave the tree
   uncommitted and say so.

DO NOT: run uv lock or uv sync; change pyproject.toml or uv.lock; run any script outside pytest,
make ci and make gate-selftest; make any network call; run any az command; change any file Appendix B
does not name except the three test files, this spec and docs/sprints/README.md; edit
scripts/check_module_size.py; add a design-log entry; edit docs/STATE.md, docs/work-queue.md or
docs/design-log.md; add entries to .secrets.baseline; add a noqa; paste a whole make ci log into the
spec; measure make ci through a pipe.

Traps: T7 already passes on the unchanged tree with the new bad rows, which the expected red count
includes; write "a\u2028b\n" in L5 as an escape (a literal LINE SEPARATOR fails ruff RUF001); the
charter's lines are long, so apply the diff, never retype; every module under 200 lines, tests
included; ruff format is a pre-commit hook; B12 is judged by make gate-selftest, not pytest.

Two tiers of trouble. A wrong path, count or command in this spec whose intent is plain: correct
it, go on, and record it in the Return notes. A blob id that does not match after a clean git
apply, a law that contradicts the spec, an existing test that fails, or a break that stays green:
STOP and report. State anything not done as "not done" or "verified failing". Never write a Result
for work you have not done.

Handback checklist, each answered in the Closeout:
 1. Law reading record filled before the first change; the law-cycle answer with its reason.
 2. Red output of step 2 pasted.
 3. The three blob ids after git apply, as printed.
 4. Green output of step 4 pasted.
 5. git diff --stat against the base: exactly Appendix B's three files, the three test files, this
    spec and docs/sprints/README.md.
 6. The 12 breaks, one line each: the test (or self-test case) that went red, and restored.
 7. The line counts of the two changed scripts and the three test files.
 8. make ci: the file's path, the exit code, each step's verdict line, the tracker step's seven
    lines, the pytest totals and coverage; every step not run named "not done".
 9. The tree the proofs ran in, and that it holds no .env.
10. Status BUILT in the spec and in the README row; committed or not, and the SHA if committed.
```

---

## Handback contract — MANDATORY

1. Fill the **Law reading record** *before* your first change.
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
| Tracker checker and charter amendment | housekeeping charter v0.6, OPS-TRIM whole and Changelog; conventions whole | OPS-TRIM; conventions sections 3, 4, 7, 9 | No; apply Appendix B verbatim, including v0.7. |
| Self-test and three test files | conventions; drift-register read; DL-335 D1-D8 read | Module headers; case IDs T10-T12 / L1-L8; OPS-TRIM | No; decisions and rejected options already recorded in DL-335. |

**Law-cycle question — does this sprint change `contracts/` or add a new guarantee?** No. No contracts change and no agent guarantee; Appendix B amends the housekeeping charter itself to v0.7.

**Contradictions found between a law and this spec:** None. OPS-TRIM already declares STATE limited by lines; its transitional byte row is the amendment Appendix B expressly replaces. No additional law conflict found.

**Laws found silent where a decision was needed:** None; DL-335 D1-D8 decide the required behavior.

**Clauses that were ⬜ and are now proven:** None; tooling only, no agent ledger or rollup moves. This record was filled before test or production edits.

---

## Test plan results — fill at handback

| Plan # | Final test name | File | Status | Clause(s) cited |
| --- | --- | --- | --- | --- |
| T1-T9, T13 | Existing names unchanged | `tests/test_check_tracker_size.py` | Passed in red and green runs; T7 exercises five appended BAD_ROWS | T1-T9, T13; tooling only |
| T10 | `test_padded_cells_and_aligned_rule_rows_read` | `tests/test_check_tracker_size.py` | Red before Appendix B; green after | T10 |
| T11 | `test_only_ops_trim_limit_table_is_read` | `tests/test_check_tracker_size.py` | Red before Appendix B; green after | T11 |
| T12 | `test_repository_charter_tracks_seven_existing_files` | `tests/test_check_tracker_size.py` | Red before Appendix B; green after | T12 |
| L1 | `test_state_is_held_by_lines_not_bytes` | `tests/test_check_tracker_size_lines.py` | Red before Appendix B; green after | L1, OPS-TRIM |
| L2 | `test_one_line_over_fails_and_exact_limit_warns` | `tests/test_check_tracker_size_lines.py` | Red before Appendix B; green after | L2, OPS-TRIM |
| L3 | `test_line_limit_warns_from_seventy_five_percent` | `tests/test_check_tracker_size_lines.py` | Red before Appendix B; green after | L3, OPS-TRIM |
| L4 | `test_line_ends_and_a_last_line_without_one` | `tests/test_check_tracker_size_lines.py` | Red before Appendix B; green after | L4, OPS-TRIM |
| L5 | `test_lines_count_as_the_module_size_check_counts` | `tests/test_check_tracker_size_lines.py` | Red before Appendix B; green after | L5, OPS-TRIM |
| L6 | `test_kb_and_lines_rows_read_side_by_side` | `tests/test_check_tracker_size_lines.py` | Red before Appendix B; green after | L6, OPS-TRIM |
| L7 | `test_undecodable_tracker_is_counted_not_crashed` | `tests/test_check_tracker_size_lines.py` | Red before Appendix B; green after | L7, OPS-TRIM |
| L8 | `test_missing_tracker_with_a_line_limit_fails` | `tests/test_check_tracker_size_lines.py` | Red before Appendix B; green after | L8, OPS-TRIM |

**Tests added beyond the plan:** None.

---

## Closeout — evidence

**Status:** BUILT

**Tree the proofs ran in (and `.env` present?):** `C:\Users\yury_\Downloads\project\ta-s299`, branch `sprint-299-state-is-held-to-200-lines-by-the-gate`, base `9074ed26a4156a6d4195475e8558a2ebc2310809`. `.env` absent (Test-Path returned False before edits). No network, sync, push, merge or deploy authorized.

**Result:** Appendix B applied with git apply; all three blobs matched. Focused tests: 11 failed / 10 passed before production edits, 21 passed after. B1-B12 red on the named checks and restored. Full suite: 5,520 passed, 8 skipped, 100.00% coverage. make ci verified failing (exit 2 at the blocked audit); later security recipes not done. Full evidence below.

**Law-reading sequence / law-cycle:** The Law reading record above was filled before the first test or production change. No contracts change and no new agent guarantee; Appendix B includes the charter amendment.

**Three blobs after clean git apply, as printed (charter, checker, self-test cases):**

```text
7e8b02ccb80c545492c80afdbca79d949f335c63
ea0148e5158c64919361869444dd9e47e98267e1
c5b95570670927671cfa871bb3c9daafcba755f0
```

**Final scope / `.env`:** Exactly eight allowed paths differ from base `9074ed26a4156a6d4195475e8558a2ebc2310809`. Root Test-Path returned False, and recursive rg found no `.env` outside excluded tool/cache directories. Forbidden tracked paths have no diff. Proof outputs, the applied patch and the proof-only guard live outside the repository in `../s299-proof/`. CI ran before the final evidence prose was filled; production and test content remained unchanged.

**Commit:** Build committed on the required branch as `913fa4adcdf4d688d69a3e12e1c4bb71ce72cb53` (exit 0), with all applicable hooks passed. Hook output: `../s299-proof/build-commit-retry.txt`. This is the observed build SHA; the final handback metadata update follows it. Status is BUILT both above and in the README row. Detect-secrets passed as a commit hook; its make ci recipe remains not done. Untracked-secrets in make ci remains not done.
**Files changed:** Against base 9074ed26a4156a6d4195475e8558a2ebc2310809, exactly the eight permitted files.

```text
 docs/sprints/README.md                                            |   2 +-
 docs/sprints/sprint-299-state-is-held-to-200-lines-by-the-gate.md | 267 +++++++++++++++++++++++++++++++++++++++++++++++++++++++++++-------
 ops/departments/housekeeping/charter.md                           |  18 +++--
 scripts/check_tracker_size.py                                     |  51 +++++++++----
 scripts/gate_selftest_docs_cases.py                               |  15 ++++
 tests/test_check_tracker_size.py                                  |  24 +++---
 tests/test_check_tracker_size_lines.py                            | 112 ++++++++++++++++++++++++++++
 tests/tracker_size_fixtures.py                                    |   5 ++
 8 files changed, 435 insertions(+), 59 deletions(-)
```

**Design decisions:** recorded as [`DL-335`](../design-log.md) by the planner.

**Proof — the red run first:**

```text
.........FFF.FFFFFFFF                                                    [100%]
================================== FAILURES ===================================
________________ test_padded_cells_and_aligned_rule_rows_read _________________
tests\test_check_tracker_size.py:130: in test_padded_cells_and_aligned_rule_rows_read
    "docs/a.md": checker.Limit(2000, "bytes"),
                 ^^^^^^^^^^^^^
E   AttributeError: module 'scripts.check_tracker_size' has no attribute 'Limit'
___________________ test_only_ops_trim_limit_table_is_read ____________________
tests\test_check_tracker_size.py:140: in test_only_ops_trim_limit_table_is_read
    "docs/a.md": checker.Limit(2000, "bytes")
                 ^^^^^^^^^^^^^
E   AttributeError: module 'scripts.check_tracker_size' has no attribute 'Limit'
_____________ test_repository_charter_tracks_seven_existing_files _____________
tests\test_check_tracker_size.py:150: in test_repository_charter_tracks_seven_existing_files
    "docs/STATE.md": checker.Limit(200, "lines"),
                     ^^^^^^^^^^^^^
E   AttributeError: module 'scripts.check_tracker_size' has no attribute 'Limit'
____________________ test_state_is_held_by_lines_not_bytes ____________________
tests\test_check_tracker_size_lines.py:19: in test_state_is_held_by_lines_not_bytes
    assert checker.main([str(tmp_path)]) == 0
E   AssertionError: assert 1 == 0
E    +  where 1 = <function main at 0x00000124AE9B8AE0>(['C:\\Users\\yury_\\AppData\\Local\\Temp\\pytest-of-yury_\\pytest-418\\test_state_is_held_by_lines_no0'])
E    +    where <function main at 0x00000124AE9B8AE0> = <module 'scripts.check_tracker_size' from 'C:\\Users\\yury_\\Downloads\\project\\ta-s299\\scripts\\check_tracker_size.py'>.main
---------------------------- Captured stdout call -----------------------------
[FAIL] ops/departments/housekeeping/charter.md: cannot read the limit row: | `docs/a.md` | 200 lines |
_______________ test_one_line_over_fails_and_exact_limit_warns ________________
tests\test_check_tracker_size_lines.py:33: in test_one_line_over_fails_and_exact_limit_warns
    assert "[FAIL] docs/over.md: 201 of 200 lines, over by 1." in output
E   AssertionError: assert '[FAIL] docs/over.md: 201 of 200 lines, over by 1.' in '[FAIL] ops/departments/housekeeping/charter.md: cannot read the limit row: | `docs/over.md` | 200 lines |\n'
_______________ test_line_limit_warns_from_seventy_five_percent _______________
tests\test_check_tracker_size_lines.py:46: in test_line_limit_warns_from_seventy_five_percent
    assert checker.main([str(tmp_path)]) == 0
E   AssertionError: assert 1 == 0
E    +  where 1 = <function main at 0x00000124AE9B8AE0>(['C:\\Users\\yury_\\AppData\\Local\\Temp\\pytest-of-yury_\\pytest-418\\test_line_limit_warns_from_sev0'])
E    +    where <function main at 0x00000124AE9B8AE0> = <module 'scripts.check_tracker_size' from 'C:\\Users\\yury_\\Downloads\\project\\ta-s299\\scripts\\check_tracker_size.py'>.main
---------------------------- Captured stdout call -----------------------------
[FAIL] ops/departments/housekeeping/charter.md: cannot read the limit row: | `docs/low.md` | 200 lines |
_________________ test_line_ends_and_a_last_line_without_one __________________
tests\test_check_tracker_size_lines.py:57: in test_line_ends_and_a_last_line_without_one
    assert checker.stored_lines(tmp_path / "docs/a.md") == 3
           ^^^^^^^^^^^^^^^^^^^^
E   AttributeError: module 'scripts.check_tracker_size' has no attribute 'stored_lines'. Did you mean: 'stored_size'?
______________ test_lines_count_as_the_module_size_check_counts _______________
tests\test_check_tracker_size_lines.py:69: in test_lines_count_as_the_module_size_check_counts
    assert checker.stored_lines(path) == module_checker._line_count(path)
           ^^^^^^^^^^^^^^^^^^^^
E   AttributeError: module 'scripts.check_tracker_size' has no attribute 'stored_lines'. Did you mean: 'stored_size'?
__________________ test_kb_and_lines_rows_read_side_by_side ___________________
tests\test_check_tracker_size_lines.py:80: in test_kb_and_lines_rows_read_side_by_side
    assert checker.read_limits((tmp_path / CHARTER).read_text()) == {
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
scripts\check_tracker_size.py:68: in read_limits
    raise CharterError(f"cannot read the limit row: {line.strip()[:80]}")
E   scripts.check_tracker_size.CharterError: cannot read the limit row: | `docs/a.md` | 200 lines |
_______________ test_undecodable_tracker_is_counted_not_crashed _______________
tests\test_check_tracker_size_lines.py:96: in test_undecodable_tracker_is_counted_not_crashed
    assert "[FAIL] docs/a.md: 3 of 2 lines, over by 1." in capsys.readouterr().out
E   AssertionError: assert '[FAIL] docs/a.md: 3 of 2 lines, over by 1.' in '[FAIL] ops/departments/housekeeping/charter.md: cannot read the limit row: | `docs/a.md` | 2 lines |\n'
E    +  where '[FAIL] ops/departments/housekeeping/charter.md: cannot read the limit row: | `docs/a.md` | 2 lines |\n' = CaptureResult(out='[FAIL] ops/departments/housekeeping/charter.md: cannot read the limit row: | `docs/a.md` | 2 lines |\n', err='').out
E    +    where CaptureResult(out='[FAIL] ops/departments/housekeeping/charter.md: cannot read the limit row: | `docs/a.md` | 2 lines |\n', err='') = readouterr()
E    +      where readouterr = <_pytest.capture.CaptureFixture object at 0x00000124AE935C10>.readouterr
________________ test_missing_tracker_with_a_line_limit_fails _________________
tests\test_check_tracker_size_lines.py:104: in test_missing_tracker_with_a_line_limit_fails
    assert "[FAIL] docs/gone.md: named in" in capsys.readouterr().out
E   AssertionError: assert '[FAIL] docs/gone.md: named in' in '[FAIL] ops/departments/housekeeping/charter.md: cannot read the limit row: | `docs/gone.md` | 200 lines |\n'
E    +  where '[FAIL] ops/departments/housekeeping/charter.md: cannot read the limit row: | `docs/gone.md` | 200 lines |\n' = CaptureResult(out='[FAIL] ops/departments/housekeeping/charter.md: cannot read the limit row: | `docs/gone.md` | 200 lines |\n', err='').out
E    +    where CaptureResult(out='[FAIL] ops/departments/housekeeping/charter.md: cannot read the limit row: | `docs/gone.md` | 200 lines |\n', err='') = readouterr()
E    +      where readouterr = <_pytest.capture.CaptureFixture object at 0x00000124AE935910>.readouterr
=========================== short test summary info ===========================
FAILED tests/test_check_tracker_size.py::test_padded_cells_and_aligned_rule_rows_read
FAILED tests/test_check_tracker_size.py::test_only_ops_trim_limit_table_is_read
FAILED tests/test_check_tracker_size.py::test_repository_charter_tracks_seven_existing_files
FAILED tests/test_check_tracker_size_lines.py::test_state_is_held_by_lines_not_bytes
FAILED tests/test_check_tracker_size_lines.py::test_one_line_over_fails_and_exact_limit_warns
FAILED tests/test_check_tracker_size_lines.py::test_line_limit_warns_from_seventy_five_percent
FAILED tests/test_check_tracker_size_lines.py::test_line_ends_and_a_last_line_without_one
FAILED tests/test_check_tracker_size_lines.py::test_lines_count_as_the_module_size_check_counts
FAILED tests/test_check_tracker_size_lines.py::test_kb_and_lines_rows_read_side_by_side
FAILED tests/test_check_tracker_size_lines.py::test_undecodable_tracker_is_counted_not_crashed
FAILED tests/test_check_tracker_size_lines.py::test_missing_tracker_with_a_line_limit_fails
11 failed, 10 passed in 3.86s
RED_EXIT=1
```

**Proof — the green run:**

```text
.....................                                                    [100%]
21 passed in 2.41s
GREEN_EXIT=0
```

**Guards planted:** All twelve; each restored using git checkout from the staged built copy.

```text
B1: test_unreadable_rows_fail_without_partial_reports red (exit 1); restored with git checkout.
B2: test_unreadable_rows_fail_without_partial_reports red (exit 1); restored with git checkout.
B3: test_line_limit_warns_from_seventy_five_percent red (exit 1); restored with git checkout.
B4: test_ninety_percent_warns_without_failing red (exit 1); restored with git checkout.
B5: test_state_is_held_by_lines_not_bytes red (exit 1); restored with git checkout.
B6: test_line_ends_and_a_last_line_without_one red (exit 1); restored with git checkout.
B7: test_undecodable_tracker_is_counted_not_crashed red (exit 1); restored with git checkout.
B8: test_state_is_held_by_lines_not_bytes red (exit 1); restored with git checkout.
B9: test_one_line_over_fails_and_exact_limit_warns red (exit 1); restored with git checkout.
B10: test_repository_charter_tracks_seven_existing_files red (exit 1); restored with git checkout.
B11: test_state_is_held_by_lines_not_bytes red (exit 1); restored with git checkout.
B12: can-fail: tracker-size-lines red (make exit 2); restored with git checkout.
```

**Module line counts:** After ruff format: checker 136; self-test docs cases 60; tracker fixtures 76; original test module 167; new line test module 112. All below 200.

**`make ci`:** VERIFIED FAILING, exit 2. Redirected directly (no pipeline) to `C:\Users\yury_\Downloads\project\s299-proof\make-ci.txt`; exit saved in `make-ci.exit.txt`. Read after completion (2,397 lines; command/verdict extract in `ci-verdict-lines.txt`). The dependency audit was blocked before lookup, so its audit is **not done**. The two later recipes were **not done** because make stopped. Silent successful steps have no printed verdict: their exit 0 is established by make proceeding to the next recipe; the table states those observed verdicts explicitly.

| Step | Verdict | Evidence |
| --- | --- | --- |
| 1 ruff | PASS (exit 0) | next recipe ran; no findings |
| 2 format | PASS (exit 0) | `1883 files already formatted` |
| 3 mypy | PASS (exit 0) | `Success: no issues found in 1326 source files` |
| 4 import-linter | PASS (exit 0) | `Contracts: 5 kept, 0 broken.` |
| 5 module size | PASS (exit 0) | warnings and existing legacy ceilings only; next recipe ran |
| 6 module header | PASS (exit 0) | next recipe ran; no findings |
| 7 law coverage | PASS (exit 0) | next recipe ran; no findings |
| 8 PARAM/settings sync | PASS (exit 0) | two existing envelope warnings; next recipe ran |
| 9 sprint status | PASS (exit 0) | `docs_seen=305 SPEC=10 BUILT=1 MERGED=294 UNMAPPED=0 MISSING=0` |
| 10 tracker size | PASS (exit 0) | all seven OK lines pasted below |
| 11 markdown links | PASS (exit 0) | next recipe ran; no findings |
| 12 version scheme | PASS (exit 0) | next recipe ran; no findings |
| 13 pytest | PASS (exit 0) | `5520 passed, 8 skipped, 2470 warnings`; 100.00% |
| 14 dependency audit | **not done** | guard exit 125; no live lookup; make exit 2 |
| 15 detect-secrets | **not done** in make ci | not reached after step 14 |
| 16 untracked secrets | **not done** in make ci | not reached after step 14 |

Raw command/verdict lines (silent successful recipes are deliberately not given invented output):

```text
uv run ruff check . --output-format=github
uv run ruff format --check .
uv run mypy kernel contracts agents orchestration surfaces
Success: no issues found in 1326 source files
uv run lint-imports
Contracts: 5 kept, 0 broken.
uv run python scripts/check_module_size.py kernel contracts agents orchestration surfaces tests scripts
uv run python scripts/check_module_header.py kernel contracts agents orchestration surfaces scripts
uv run python scripts/check_law_coverage.py
uv run python scripts/check_param_law_sync.py
uv run python scripts/check_sprint_status.py
docs_seen=305 SPEC=10 BUILT=1 MERGED=294 UNMAPPED=0 MISSING=0
uv run python scripts/check_tracker_size.py
[OK] docs/STATE.md: 114 of 200 lines (57 %)
[OK] docs/work-queue.md: 48,950 of 64,000 bytes (76 %)
[OK] docs/sprints/README.md: 58,546 of 96,000 bytes (60 %)
[OK] docs/sprints/INDEX.md: 24,062 of 48,000 bytes (50 %)
[OK] docs/design-log.md: 458,165 of 512,000 bytes (89 %)
[OK] docs/laws/functionality-checks.md: 126,259 of 160,000 bytes (78 %)
[OK] docs/laws/drift-register.md: 137,251 of 160,000 bytes (85 %)
uv run python scripts/check_markdown_links.py
uv run python scripts/check_version_scheme.py
uv run pytest
TOTAL                                                           22541      0   4818      0  100.00%
Required test coverage of 100.0% reached. Total coverage: 100.00%
========= 5520 passed, 8 skipped, 2470 warnings in 624.24s (0:10:24) ==========
uv run python scripts/check_dependency_audit.py
not done: dependency audit (Sprint 299 forbids network)
make: *** [Makefile:60: ci] Error 125
```

Restored self-test (`restored-gate-selftest.txt`, make exit 2):

```text
PASS  can-fail: tracker-size-lines — rejected (exit 1)
FAIL  can-fail: pip-audit-cve — gate failed without proving: urllib3
PASS  cleanup: no-probe-path-left — the tree holds none
gate self-test: 41/42 passed
```

The live audit case is **not done** under the network prohibition; full 42/42 is **not done**. B12 separately printed:

```text
FAIL  can-fail: tracker-size-lines — gate exited 0 on a planted violation — it does not catch this
gate self-test: 40/42 passed
```

**`make gate-ran`:** the planner's, after the push.

**Not met / verified failing:** make ci verified failing (exit 2); dependency audit not done; make ci detect-secrets and untracked-secrets not done. Full 42/42 self-test not done (41/42 with the live audit blocked). Remote, merge, deploy and post-merge checks not done.

---

## Return notes

- The law record was written before test or production edits. Law-cycle answer No: no contracts change or agent guarantee; charter v0.7 is Appendix B.
- Production blobs printed immediately after clean git apply (and again after restoring all twelve breaks):

  ```text
  7e8b02ccb80c545492c80afdbca79d949f335c63
  ea0148e5158c64919361869444dd9e47e98267e1
  c5b95570670927671cfa871bb3c9daafcba755f0
  ```

- First commit attempt: verified failing at markdownlint MD056 because the test-result table had four cells instead of five. Corrected the handback rows; retry committed successfully with all applicable hooks passed, including detect-secrets. No tests or production changed in this correction.
- The prototype line estimates are not requirements: the formatted builder files measure 167 lines for the amended test module and 112 for the new one; both are below 200.
- An external proof-only sitecustomize guard blocks live dependency-audit entry points before lookup and denies external Python socket operations. Harmless make prerequisites running audit --help and pip-audit --version each proved interception (exit 125; make exit 2). UV_NO_SYNC=1, UV_OFFLINE=1 and PYTHON_DOTENV_DISABLED=1 are set. No repository guard file or Makefile edit was introduced.
- Full 42/42 gate-selftest is not done: the live pip-audit-cve lookup is blocked by the no-network requirement. The twelve Sprint 299 mutation requirements are separately proven.
- Push, remote gates, make gate-ran, merge, deployment and post-merge F1: not done; planner-owned and/or prohibited network. No pyproject, lock, secrets baseline, STATE, work queue or design-log edit.

---

## Planner review — 2026-12-03

**Review of the handback (`603d8bd2`, built by Codex; build commit `913fa4ad`).** The three production
blobs equal Appendix B's, in the tree and in the commit; the diff touches exactly Appendix B's three
files, the three test files, this spec and the sprint README; no `.secrets.baseline`, `pyproject.toml`,
`uv.lock` or `Makefile` change; no CRLF file. The builder's tests differ from the prototype's only in
docstrings and line wrapping; every docstring keeps its case id. The planner's three test files in place
of the builder's: 21 passed, the tree restored clean after (kit `wq147-2026-12-03/`
`planner_tests_on_builder_603d8bd2.txt`). The 12 breaks of Appendix C against the builder's tests: 12 of
12 red on the named test, B12 failing only `tracker-size-lines` (the live `pip-audit-cve` case passed
with a network), the tree clean after (`breaks_builder_603d8bd2.txt`). The test module the builder
amended measures 167 lines, not the prototype's 166 (one assertion wrapped by `ruff format`): under the
200 block, recorded.

**What the builder could not run, run here.** Its `make ci` stopped at the dependency audit, which its
own guard blocked (no network). The planner's `make ci` on `603d8bd2` in `../ta-s299` (no `.env`,
redirected to a file): **exit 0, all 16 steps**; 5,520 passed, 8 skipped, 100.00 %; `No unaccepted
vulnerabilities; 1 accepted advisory re-checked`; detect-secrets passed; no untracked files
(`planner_make_ci_603d8bd2.txt`).

**No rebase needed:** `main` had not moved since the spec (`9074ed26` = the branch's base). The remote
gate: **GATE PROVEN `603d8bd2`** (CI, CodeQL, Security Findings, attempt 1), run from `../ta-s299` with
that `HEAD` (`gate_ran_603d8bd2.txt`). CodeQL on the branch, read after its CI had finished: 139 open,
0 errors, nothing added by rule and path against the 140 of S298's baseline; the one not open is alert
314, dismissed on `main` (`codeql_open_sprint299.txt`). `main` fast-forwarded to `603d8bd2`; no tag (no
bump).

**F1 PASS** (2026-12-03, merged `main` `603d8bd2`, $0, from the main checkout with its venv's Python):
`scripts/check_tracker_size.py` prints `[OK] docs/STATE.md: 114 of 200 lines (57 %)` and the six other
trackers in bytes, exit 0 (`f1_tracker_603d8bd2.txt`); `scripts/gate_selftest.py` prints
`gate self-test: 42/42 passed` with `PASS  can-fail: tracker-size-lines — rejected (exit 1)`
(`f1_gate_selftest_603d8bd2.txt`). Work-queue 147 closes. No deploy: no image copies these files.

---

## Closeout of the planner's prototype — measured 2026-12-03

Prototype `../ta-s299-proto`, local branch `proto-s299` (never pushed), from `main` `b50ba023`;
final commit `aeca2859`. Kit OneDrive `wq147-2026-12-03/`.

- **Red**, the planner's three test files on the unchanged production files (`main`'s checker and
  charter): **11 failed, 10 passed** (kit `red_on_unchanged.txt`): T10, T11, T12 and L1-L8. T7 passes
  there with the five new bad rows, as the Traps say.
- **Green**, the same command after the change: **21 passed**.
- **On the real repository**: `[OK] docs/STATE.md: 112 of 200 lines (56 %)`; the six others in bytes,
  as on `main`.
- **`make gate-selftest`**: `42/42 passed`; `PASS  can-fail: tracker-size-lines — rejected (exit 1)`
  (kit `proto_gate_selftest.txt`).
- **`make ci`** on `aeca2859` (`UV_NO_SYNC=1`, `PYTHON_DOTENV_DISABLED=1`, redirected to kit
  `proto_make_ci.txt`): exit 0; 5,520 passed, 8 skipped, 100.00 %; dependency audit `No unaccepted
  vulnerabilities; 1 accepted advisory re-checked`; detect-secrets passed.
- **Breaks: 12 of 12 red** on the named test, the tree clean after (kit `s299_breaks_on_prototype.txt`,
  script `breaks_s299.py`).
- **The first `make ci` run failed at ruff, on the planner's own tests**: T12's new docstring was 93
  characters (E501), and a literal LINE SEPARATOR had entered L5 (RUF001). Both fixed in `aeca2859`;
  hence the trap.

---

## Appendix B — the change, measured on the planner's prototype

Three files. Apply the block below with `git apply`; then `git hash-object` on each file must print:

```text
7e8b02ccb80c545492c80afdbca79d949f335c63  ops/departments/housekeeping/charter.md
ea0148e5158c64919361869444dd9e47e98267e1  scripts/check_tracker_size.py
c5b95570670927671cfa871bb3c9daafcba755f0  scripts/gate_selftest_docs_cases.py
```

The block (`git diff` from `main` `b50ba023` to the prototype's `aeca2859`, these three files only):

```diff
diff --git a/ops/departments/housekeeping/charter.md b/ops/departments/housekeeping/charter.md
index 2d77861f..7e8b02cc 100644
--- a/ops/departments/housekeeping/charter.md
+++ b/ops/departments/housekeeping/charter.md
@@ -3,7 +3,7 @@ department: housekeeping
 tier: x cross-cutting
 owner: operator + AI housekeeping loop  (→ candidate "Librarian" agent)
 status: draft
-version: 0.6
+version: 0.7
 implements_with: [.gitignore, ops/maintenance/ledger.md, "del-folder convention (../trading-agent-del/)"]
 ---

@@ -80,11 +80,12 @@ commits of the 30 days before: `docs/STATE.md` was touched by 258 of them, `docs
 221, `docs/design-log.md` by 203, `docs/sprints/README.md` by 151 and `docs/sprints/INDEX.md` by 143.
 `STATE.md` kept its limit of 200 lines at 76 KB, with one header line of 6 KB; the work queue was
 242 KB in 272 lines, 71 % of it rows already closed. **A limit counted in lines does not hold a file
-that grows sideways, so these limits are in bytes.**
+that grows sideways, so these limits are in bytes,** except `STATE.md`'s, which is counted in
+lines as every other file is (v0.7).

 | Tracker | Limit | What leaves at a trim | Where it goes |
 | --- | --- | --- | --- |
-| `docs/STATE.md` | 40 KB | a *Now* entry on which nothing is owed; narrative older than the current leg; anything in the header beyond stamp, version and one headline | `docs/state-archive/`, the next numbered file |
+| `docs/STATE.md` | 200 lines | a *Now* entry on which nothing is owed; narrative older than the current leg; anything in the header beyond stamp, version and one headline | `docs/state-archive/`, the next numbered file |
 | `docs/work-queue.md` | 64 KB | a row that is closed or folded; the dated recount paragraphs above the table | `docs/work-queue-archive/` |
 | `docs/sprints/README.md` | 96 KB | for a MERGED sprint outside the newest twelve rows: its goal cell (it reads —) and its status cell beyond the first clause (v0.5, work-queue 143) | nowhere: the sprint's own document holds both, and git holds the row as it was |
 | `docs/sprints/INDEX.md` | 48 KB | a row of the queued table whose sprint is MERGED and has a README row | nowhere: the README row is the record |
@@ -94,9 +95,9 @@ that grows sideways, so these limits are in bytes.**

 **`docs/STATE.md` is limited by lines, as every other file is: 200 lines, not bytes** (operator,
 2026-12-03: *"State.md is managed as any other files = by the number of lines that is 200. Not by
-bytes"*). Its trim is due when it nears 200 lines, never on its byte reading. Its 40 KB row stays in the
-table above only until the gate counts lines (work-queue 147): the gate reads the table, and a test
-pins its rows, so removing the row alone would turn `main` red.
+bytes"*). Its trim is due when it nears 200 lines, never on its byte reading. The gate counts it in lines
+(work-queue 147, S299) and reports it due for the trim from 150 lines, where the module size check
+warns.

 **A KB here is 1,000 bytes**, counted on the file as git stores it (line ends as LF): 40 KB is 40,000.

@@ -113,7 +114,9 @@ limit. `STATE.md` is trimmed by whoever is writing it that session, because deci
 owed there is not housekeeping. `make ci` checks the limits (`scripts/check_tracker_size.py`, S261). It reads the table above and holds
 no number of its own: a tracker over its limit fails the gate, and so does a row of that table it
 cannot read. A row is read as the tracker's path in backticks in its first cell and a whole number
-of KB in its second; from 90 % of its limit a tracker is reported as due for the next trim.
+of KB or of lines in its second (`64 KB`, `200 lines`); a line is counted as the module size check
+counts one. A tracker is reported as due for the next trim from 90 % of a limit in KB and from 75 %
+of a limit in lines (150 of 200).

 ## OPS-PNR · Points of no return

@@ -178,6 +181,7 @@ become a specific agent.")
 | Version | Date | Change |
 | --- | --- | --- |
 | 0.1 | 2026-06-24 | initial draft — registers the root / INDEX / README / git-size housekeeping process; names the future Librarian agent |
+| 0.7 | 2026-12-03 | the gate reads a limit in lines as well as in KB, and `docs/STATE.md`'s row reads 200 lines; a limit in lines is due for the trim from 75 % (work-queue 147, S299) |
 | 0.6 | 2026-12-03 | `docs/STATE.md`'s limit is 200 lines, as for every other file, not bytes (operator); its byte row stays until the gate counts lines (work-queue 147) |
 | 0.5 | 2026-12-03 | the sprints README: a MERGED row outside the newest twelve keeps only its link and its status's first clause, since the sprint's document holds the goal (work-queue 143, option (b); the lead-sentence rule had nothing left to cut at 94 %) |
 | 0.4 | 2026-10-11 | G-SIZE is checked by `make ci` (S261): the gate reads the limits from the table under OPS-TRIM |
diff --git a/scripts/check_tracker_size.py b/scripts/check_tracker_size.py
index d2fc19a7..ea0148e5 100644
--- a/scripts/check_tracker_size.py
+++ b/scripts/check_tracker_size.py
@@ -1,4 +1,4 @@
-"""Check that every live tracker is within the byte limit its charter declares.
+"""Check that every live tracker is within the limit its charter declares.

 Agent: tooling
 Role: fail the gate when a tracker named under OPS-TRIM is over its limit.
@@ -8,7 +8,8 @@ reports to stdout.
 The limits live in one place, the table under `## OPS-TRIM` in the housekeeping
 charter. This script reads that table and holds no number of its own, so the
 rule the operator reads and the rule the gate enforces cannot drift apart. A
-table it cannot read in full is a failure, never an empty pass.
+table it cannot read in full is a failure, never an empty pass. A limit is a
+whole number of KB or of lines.
 """

 from __future__ import annotations
@@ -16,14 +17,15 @@ from __future__ import annotations
 import re
 import sys
 from pathlib import Path
+from typing import NamedTuple

 CHARTER = "ops/departments/housekeeping/charter.md"
 SECTION = "## OPS-TRIM"
 BYTES_PER_KB = 1000
-WARN_PERCENT = 90
+WARN_PERCENT = {"bytes": 90, "lines": 75}

 _PATH_CELL = re.compile(r"`([^`]+)`")
-_LIMIT_CELL = re.compile(r"(\d+) KB")
+_LIMIT_CELL = re.compile(r"(\d+) (KB|lines)")
 _RULE_CELL = re.compile(r":?-+:?")


@@ -31,6 +33,13 @@ class CharterError(ValueError):
     """The charter's limit table is absent or holds a row that cannot be read."""


+class Limit(NamedTuple):
+    """One tracker's limit: a size in its unit, `bytes` or `lines`."""
+
+    size: int
+    unit: str
+
+
 def _cells(line: str) -> list[str]:
     return [cell.strip() for cell in line.strip().strip("|").split("|")]

@@ -45,8 +54,14 @@ def _section(text: str) -> list[str]:
     return body[: ends[0]] if ends else body


-def read_limits(text: str) -> dict[str, int]:
-    """Return tracker path -> limit in bytes, from the table under OPS-TRIM."""
+def _limit(amount: str, unit: str) -> Limit:
+    if unit == "KB":
+        return Limit(int(amount) * BYTES_PER_KB, "bytes")
+    return Limit(int(amount), "lines")
+
+
+def read_limits(text: str) -> dict[str, Limit]:
+    """Return tracker path -> limit, from the table under OPS-TRIM."""
     body = _section(text)
     heads = [
         n
@@ -55,7 +70,7 @@ def read_limits(text: str) -> dict[str, int]:
     ]
     if len(heads) != 1:
         raise CharterError(f"expected one Tracker | Limit table, found {len(heads)}")
-    limits: dict[str, int] = {}
+    limits: dict[str, Limit] = {}
     for line in body[heads[0] + 1 :]:
         if not line.startswith("|"):
             break
@@ -68,7 +83,7 @@ def read_limits(text: str) -> dict[str, int]:
             raise CharterError(f"cannot read the limit row: {line.strip()[:80]}")
         if path.group(1) in limits:
             raise CharterError(f"{path.group(1)} is listed twice")
-        limits[path.group(1)] = int(limit.group(1)) * BYTES_PER_KB
+        limits[path.group(1)] = _limit(limit.group(1), limit.group(2))
     if not limits:
         raise CharterError("the Tracker | Limit table has no rows")
     return limits
@@ -79,22 +94,28 @@ def stored_size(path: Path) -> int:
     return len(path.read_bytes().replace(b"\r\n", b"\n"))


-def _report(root: Path, name: str, limit: int) -> bool:
+def stored_lines(path: Path) -> int:
+    """Count the file's lines as the module size check counts a module's."""
+    return len(path.read_bytes().decode("utf-8", errors="replace").splitlines())
+
+
+def _report(root: Path, name: str, limit: Limit) -> bool:
     """Print one tracker's verdict and return whether it fails the gate."""
     path = root / name
     if not path.is_file():
         sys.stdout.write(f"[FAIL] {name}: named in {CHARTER} and not found.\n")
         return True
-    size = stored_size(path)
-    if size > limit:
+    size = stored_size(path) if limit.unit == "bytes" else stored_lines(path)
+    of = f"{size:,} of {limit.size:,} {limit.unit}"
+    if size > limit.size:
         sys.stdout.write(
-            f"[FAIL] {name}: {size:,} of {limit:,} bytes, over by {size - limit:,}. "
+            f"[FAIL] {name}: {of}, over by {size - limit.size:,}. "
             f"Run the tracker trim ({CHARTER}, OPS-TRIM); do not raise the limit.\n"
         )
         return True
-    percent = size * 100 // limit
-    label = "WARN" if percent >= WARN_PERCENT else "OK"
-    sys.stdout.write(f"[{label}] {name}: {size:,} of {limit:,} bytes ({percent} %)\n")
+    percent = size * 100 // limit.size
+    label = "WARN" if percent >= WARN_PERCENT[limit.unit] else "OK"
+    sys.stdout.write(f"[{label}] {name}: {of} ({percent} %)\n")
     return False


diff --git a/scripts/gate_selftest_docs_cases.py b/scripts/gate_selftest_docs_cases.py
index d1c52392..c5b95570 100644
--- a/scripts/gate_selftest_docs_cases.py
+++ b/scripts/gate_selftest_docs_cases.py
@@ -19,6 +19,8 @@ _TRACKER_CHARTER = """## OPS-TRIM
 | --- | --- |
 | `docs/STATE.md` | 1 KB |
 """
+_LINES_ROOT = f"scripts/{PROBE_PREFIX}_tracker_lines"
+_LINES_CHARTER = _TRACKER_CHARTER.replace("1 KB", "2 lines")

 DOCS_FAILURE_CASES: tuple[FailureCase, ...] = (
     FailureCase(
@@ -42,4 +44,17 @@ DOCS_FAILURE_CASES: tuple[FailureCase, ...] = (
         ],
         must_output=("[FAIL] docs/STATE.md: 1,001 of 1,000 bytes", "over by 1"),
     ),
+    FailureCase(
+        name="tracker-size-lines",
+        why=(
+            "S299: a tracker over a limit its charter counts in lines must fail "
+            "the gate; STATE.md is held to 200 lines, not to bytes"
+        ),
+        files={
+            f"{_LINES_ROOT}/ops/departments/housekeeping/charter.md": _LINES_CHARTER,
+            f"{_LINES_ROOT}/docs/STATE.md": "line\n" * 3,
+        },
+        command=["uv", "run", "python", "scripts/check_tracker_size.py", _LINES_ROOT],
+        must_output=("[FAIL] docs/STATE.md: 3 of 2 lines", "over by 1"),
+    ),
 )
```

---

## Appendix C — the 12 breaks, as exact replacements

Each `old` occurs exactly once in the built file. Replace it with `new`, run the pytest command of the
Test plan (B12: `make gate-selftest`), and the named test must fail. Restore the file before the next.

**B1** · `scripts/check_tracker_size.py` · must turn red: `test_unreadable_rows_fail_without_partial_reports`

```text
old: r"(\d+) (KB|lines)"
new: r"(\d+) (KB|lines?)"
```

**B2** · `scripts/check_tracker_size.py` · must turn red: `test_unreadable_rows_fail_without_partial_reports`

```text
old: r"(\d+) (KB|lines)"
new: r"(\d+) ?(KB|lines)"
```

**B3** · `scripts/check_tracker_size.py` · must turn red: `test_line_limit_warns_from_seventy_five_percent`

```text
old: "lines": 75}
new: "lines": 90}
```

**B4** · `scripts/check_tracker_size.py` · must turn red: `test_ninety_percent_warns_without_failing`

```text
old: {"bytes": 90,
new: {"bytes": 75,
```

**B5** · `scripts/check_tracker_size.py` · must turn red: `test_state_is_held_by_lines_not_bytes`

```text
old: return Limit(int(amount), "lines")
new: return Limit(int(amount), "bytes")
```

**B6** · `scripts/check_tracker_size.py` · must turn red: `test_line_ends_and_a_last_line_without_one`

```text
old: return len(path.read_bytes().decode("utf-8", errors="replace").splitlines())
new: return path.read_bytes().count(b"\n")
```

**B7** · `scripts/check_tracker_size.py` · must turn red: `test_undecodable_tracker_is_counted_not_crashed`

```text
old: path.read_bytes().decode("utf-8", errors="replace").splitlines()
new: path.read_text(encoding="utf-8").splitlines()
```

**B8** · `scripts/check_tracker_size.py` · must turn red: `test_state_is_held_by_lines_not_bytes`

```text
old: size = stored_size(path) if limit.unit == "bytes" else stored_lines(path)
new: size = stored_size(path)
```

**B9** · `scripts/check_tracker_size.py` · must turn red: `test_one_line_over_fails_and_exact_limit_warns`

```text
old:     if size > limit.size:
new:     if size > limit.size and limit.unit == "bytes":
```

**B10** · `ops/departments/housekeeping/charter.md` · must turn red: `test_repository_charter_tracks_seven_existing_files`

```text
old: | `docs/STATE.md` | 200 lines |
new: | `docs/STATE.md` | 40 KB |
```

**B11** · `scripts/check_tracker_size.py` · must turn red: `test_state_is_held_by_lines_not_bytes`

```text
old: of = f"{size:,} of {limit.size:,} {limit.unit}"
new: of = f"{size:,} of {limit.size:,} bytes"
```

**B12** · `scripts/gate_selftest_docs_cases.py` · must turn red: `can-fail: tracker-size-lines`

```text
old: "line\n" * 3
new: "line\n" * 2
```
