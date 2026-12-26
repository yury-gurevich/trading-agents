# Design log — in-flight discussions, options, and what we ruled out

<!-- markdownlint-configure-file {"MD024":{"siblings_only":true},"MD026":false,"MD029":false,"MD037":false} -->

The home for design reasoning **before** it hardens into an ADR. Captures the question, the
options weighed (including the ones rejected and *why*), and the current status. This is the
LAW-05 ("every choice has a recorded why") and LAW-01 ("everything is a proposal") record for
threads that are discussed but not yet decided. When an entry resolves, it graduates to an ADR
and is marked CLOSED here.

---

**Older entries are in [design-log-archive/](design-log-archive/INDEX.md)** (tracker trim, [housekeeping charter](../ops/departments/housekeeping/charter.md), OPS-TRIM): this file keeps the newest forty entries and every older entry that the work queue or STATE links.

## DL-350 - the rule that a degraded night places no buy has never worked: its lookup matches no real run, and it is asked only when the debate is missing; nine buys went out on nights the operator was told there would be none - status: MEASURED and DECIDED (planner, delegated, 2026-12-25); which nights hold buys is the operator's, 2026-12-25: *"a"* (only a night whose debate cannot run); amendments 1 and 2 below; specced as [S309](sprints/sprint-309-a-degraded-night-does-what-its-notice-says.md); found while starting work-queue 83; work-queue 152; DRIFT-120

**Why it was looked at.** Work-queue 83 ends with 20 sessions in a row and no human command. Completion is there (21 of 21 sessions to 2026-12-24); the unattended clock reads 0. The one thing that breaks it is `Escalation`, on every session since 2026-12-11: the `operator` app's OpenAI key is refused, it has no fallback, and each refusal also marks the night degraded. So the first question was what a degraded night does.

**Measured, 2026-12-25** ($0; live graph read-only, code run offline; scripts in the kit, `wq152-2026-12-25/`).

- *The guard finds no run.* `is_degraded_run` (`agents/execution/deliberation_gate.py`) reads `run-request:<order_set.run_id>`. On the live graph that id is `pm-run-...`, the PM's own; the dispatcher's key is `run-request:sched-...`. The lookup matches **0 of 145** `PMRun`s, and no `ExecutionRun` has ever carried `held_degraded`. S227's tests seed the `RunRequest` under the PM's id, a shape production never writes, so they pass.
- *It is also asked too late.* `deliberation_status` returns `applied` as soon as a `DeliberationRun` exists. With a lookup that worked, a night whose debate ran but whose `operator` app was refused would still buy.
- *What went out.* 11 runs were ever placed degraded, `sched-2026-12-10` to `sched-2026-12-24`, each on the `operator` app alone. Execution submitted **9 buys on 5 of them** (ACN, MET, GD, IBM, AVGO, DHR, EMR, MET, GM; about $8,134, paper), all filled. Each of the 11 nights Telegram had said *"No new buys tonight; sync, stops and the monitor run."* `EXEC-NEV-07` says execution never submits one.
- *What held.* Every one of the nine was debated on `claude-opus-5`, 0 failed open. With the debate missing, the binding posture (`EXEC-NEV-06`) still drops the buys, after the 900-second grace; the cost of the dead guard there is that a sell in the same order set waits those 15 minutes too (reproduced offline). No unreviewed buy was possible.
- *Why nobody saw it.* The acceptance check asks whether the run finished, not whether it did what the notice said. The planner read all 11 nights and reported them as passing without comparing the two.
- *The fallback needs no new code.* With `operator` under `roles` in `trading_llm.json` and `candidate_paths` on its two probes, the master's present code hands it `anthropic/claude-opus-5/max` when OpenAI answers 429, the fleet check passes, and it is refused only when both vendors refuse.
- *"Acknowledge" has no object.* All 219 `Flag`s are resolved, 0 incidents are open, `/status` says nothing needs the operator.

**The operator's question: which nights hold buys?** It is capital risk, and it changes a locked `NEV` clause.

- **A (recommended): only a night whose debate cannot run.** The `operator` app is chat; it takes no part in a trade, and the reason S227 gave for the hold is the missing veto. The posture pack says for each app whether its loss holds buys; the law, the notice and the dashboard banner then say what happens. It is what the fleet has done since 2026-12-10.
- **B: every degraded night, as the law reads today.** Simpler to state; a refused chat key stops the book from buying until it is mended.

**Decided (technical, delegated).**

1. **The guard finds its run by walking up from the `PMRun`** to its `RunRequest`. *[measured]* Each of the 67 `PMRun`s since 2026-09-24 has exactly one, four edges up. Its tests use the ids production writes.
2. **The notice says only what the run will do**, from the same declaration the guard reads.
3. **The `operator` app joins the declared candidates** ([DL-289](design-log-archive/DL-274-to-301.md) left it open), so a refused first vendor no longer marks the night degraded, crash-loops the app or breaks the unattended clock. `OPR-DEP-01` is amended for it.
4. **Order of work: these three as S309, then `/pause` and `/resume` as S310.** A fix outranks a feature, and a pause that says "no buys" must not rest on a guard that does not work.
5. **E19.2 loses "acknowledge"**: nothing is ever left to acknowledge.
6. **`EXEC-NEV-07` goes back to unproven** (44 / 70) until S309.

**Ruled out.** *Leaving escalations out of the scorecard:* it would show a green clock over a real nightly fault, and moving that goalpost is the operator's. *Making the `operator` probe optional:* a dead key would pass unnoticed, against DL-36. *Dropping the key from the app because the fleet binds the fake client:* right today, wrong the day the chat is served there. *Correcting the notice alone:* the law and the code would still disagree. *Stopping buys at once:* each buy is debated or dropped, so nothing unreviewed can go out while the question is open.

**Amendment 1, 2026-12-25: the operator chose A, and what the prototype changed.** The question was which nights should hold back buys, A or B above; the answer was *"a"*. Built as a prototype and specced as [S309](sprints/sprint-309-a-degraded-night-does-what-its-notice-says.md).

1. **Decision 1 is replaced: the PM writes the run's id on its `PMRun` (`request_run_id`), and nothing walks the graph.** *[measured]* The walk up passes through `MarketData`, about 2.4 MB each, and execution asks on every poll of the 900-second grace. The PM already holds the id when it writes the `PMRun`.
2. **The dispatcher decides once, and writes it down.** A degraded `RunRequest` records `buys_held`; the guard, the notice and acceptance read that record. The dashboard banner, which speaks before a run exists, reads the same pack rows.
3. **Silence holds.** An app the pack does not list, a row that does not say, and a degraded run with no record all hold the buys.
4. **A held run holds even when its debate arrived.** An app can fail the check at 22:30 and answer at 22:40; the operator was told no buy goes out.
5. **Acceptance now asks what the run did.** On a held run `buys_while_held` must be 0, so the next breach fails the night by itself. This is what was missing: eleven nights were read by hand and passed.
6. **A run free to buy is no longer forgiven a missing debate.** The skip was written for nights that place no buy.
7. **A resumed run is judged on its own request.** A resume is a person's act, and its buys still wait for a debate.
8. **S309 restarts the fidelity count** (`contracts/` and `agents/portfolio_manager/` change). Accepted: no decision of a normal night changes.

**Ruled out in the amendment.** *Execution reading the pack or `degraded_by`:* an agent knows no pack. *Holding the buys when the `PMRun` names no run:* one lookup miss would stop the book from buying, and `EXEC-NEV-06` already drops an unreviewed buy.

**Amendment 2, 2026-12-26: no agent's law book names another agent; S309's law text is corrected before the build.** Codex stopped at the law-reading gate: the new `OPR-DEP-01` said the declared provider is *"the one the master hands over at activation"*, and [conventions](laws/conventions.md) section 5 forbids an agent's book to name another agent or say what it does. It was right to stop, and the fault was the planner's.

1. **`OPR-DEP-01` speaks of the operator's own activation configuration**: the declared provider is the one it names, and the running agent never moves to another. Who chooses that vendor is already `MST-OUT-05`'s guarantee, so nothing is lost.
2. **The same fault stood in five more places of the change**, corrected together: the `llm_provider` row, the changelog and the test-plan row of the operator's book, and the new changelog lines of the execution and portfolio manager books. The ledger and the law INDEX repeat the clause, so they changed too. Six of 45 blob ids; no code, pack, test or planted break.
3. **Older text breaks the same rule** *(read 2026-12-26)*: execution (`EXEC-TRG-01`, `EXEC-NEV-01`), portfolio manager (`PM-NEV-01`), deliberator (the `llm_provider` and `llm_fallbacks` rows) and provider (its activation section). It is not S309's. It goes to the [drift register](laws/drift-register.md) after S309 merges, because that file is one of the 45.

**Ruled out (amendment 2).** *Excusing the sentence because four books already do it:* older drift is not a licence. *Relaxing section 5 for the activation handover:* the rule costs one rewording here, and an operator law that states the master's behaviour would go stale the day the master's changes. *Letting the builder reword it:* the blob ids prove the build is the measured one.

## DL-349 - two new advisories turned `main` red: Transformers is upgraded to its fixed release; LightGBM has none, reaches no image, and is accepted while that and the absence of any SHAP call hold - status: MEASURED and DECIDED (planner, delegated, 2026-12-25); `chore-lightgbm-transformers-advisories`

**Why.** `main`'s CI went red at the dependency audit on `cbc83eca`, a docs commit (run 51765489383): `lightgbm 4.7.0: CVE-2026-92786 is not accepted (fix versions: none)` and `transformers 5.24.1: CVE-2026-145808 is not accepted (fix versions: 5.25.0)`. The last run before it, `0d44d7b6` on 2026-12-21, was green on the same lock, so any commit would have failed.

**Measured, 2026-12-25.**

- *The advisories* (OSV). CVE-2026-145808 (GHSA-p9cj-vqc4-6qf6): the `transformers serve` command lets an unauthenticated client load any model; fixed in 5.25.0. CVE-2026-92786 (GHSA-fhjh-xqqj-cjf5): a crafted text model makes LightGBM write out of bounds during a SHAP prediction; 4.7.0, the latest release, is the last affected, so no upgrade fixes it.
- *Neither is in the fleet.* Both come in through the `forecaster` extra alone, and none of the 15 Dockerfiles installs it: the deployed forecaster installs `barrier` (`arch`). They run offline, on the planner's machine.
- *Neither fault is reachable offline.* No code runs `transformers serve`; `agents/forecaster/finbert.py` builds one local pipeline. The boosters loaded by `agents/forecaster/lightgbm_model.py` and the EXP-015 scripts are trained here, and no first-party module passes `pred_contrib`, the argument that asks for SHAP values.

**Decided (technical, delegated).**

1. **Transformers 5.24.1 to 5.25.0**, the release that fixes it and the one Dependabot's #102 proposes; the lock equals that branch's but for this repo's own version. It brings two new packages, `kernels` 0.19.3 and `tomlkit` 0.15.3, into the same extra. #102 could not merge itself: LightGBM's advisory fails its audit too.
2. **LightGBM's advisory is accepted** in `scripts/dependency_audit_baseline.py` with `reachable_only_via_extra="forecaster"`: the gate fails the day an image installs that extra without excluding it, a fix ships, or the advisory disappears.
3. **`tests/test_lightgbm_unshipped.py` holds both premises**: no tracked Dockerfile installs it, and no first-party module asks for SHAP values.
4. **`0.139.02`**, a PATCH for a CVE (as filelock's `0.136.01` was). No image installs a changed package, so no deploy is needed.

**Ruled out.** *Transformers 5.27.1*, the latest: the fix is in 5.25.0 and the newer releases add change with no gain here. *Accepting Transformers' advisory too:* a fix exists, and the gate refuses an acceptance once one does. *Dropping LightGBM from the extra:* the offline return model and EXP-015's scripts need it. *Waiting:* every push would fail the gate.

## DL-348 - the provider served vendor fundamentals up to 18 years old as the latest, and bank revenue growth that nothing in the answer supports; a figure is now served only while the vendor's own history dates it as recent - status: MEASURED and DECIDED (planner, delegated, 2026-12-20); the operator, 2026-12-20, on the planner's recommendation of work-queue 150: *"fintab it is"* (read as Finnhub); built as [S308](sprints/sprint-308-a-vendor-figure-is-served-only-while-its-period-is-recent.md), merged and deployed 2026-12-21 (`0.139.01`, `s308`); work-queue 150; DRIFT-119

**Why.** DL-345 amendments 5 and 9 found wrong bank revenue growth on five names and years-old ratios on four, on 69 tickers. `PROV-STA-04` already says the provider never serves a stale datum as fresh. No code read the period the vendor sends with each figure.

**Measured, 2026-12-20, $0** (kit OneDrive `wq150-2026-12-20/`: Finnhub's whole answer for each of the 503 index names; filed revenues from the SEC's public frames).

- *Every served figure can be dated from the same answer.* The five balance-sheet figures and the ROE equal the newest point of the vendor's own quarterly or annual history on every name that has one.
- *Old figures.* Negative equity stops the price-to-book, debt-to-equity and ROE histories, and the last positive value goes on being sent: AZO's is November 2008's, PM's March 2012's (price-to-book 1,369), MCD's June 2016's. **The insurers' current ratio is the same fault, not a field that means nothing for them:** AFL's is June 2008's, MET's September 2010's. Five utilities' net margin and revenue growth stopped between 2012 and 2018 (OKE: −14.7 % sent, +38.9 % filed for nine months).
- *A gap to cut in.* On 2026-12-20 a figure of the last quarter was 81 days old, late ones 142 to 176, 264 and (two names) 354; the next is 629.
- *Revenue growth with no history.* The vendor sends no quarterly sales history for 17 names, all banks or card lenders; 16 carry a growth figure, 11 can be compared with filings, and **10 of the 11 are more than 10 points from every filed figure** (STT 181 % against 13, JPM 109 against 13, USB 84 against 7, WFC 73 against 5), 8 of them in another scoring band. The banks' net margin and EPS growth have no history either, and they are right: the filed scoring band on 8 of 9 and 14 of 15.
- *The effect.* **70 names lose 192 figures**; no name is left with fewer than three. The analyst's fundamental pillar moves by −9.2 to +12.5 of 100, at most 0.0375 of the composite. Over 29 real nights (2026-11-09 to 12-18, 1,225 recommendations, 67 buys): 126 recommendations on 6 names move, 2 of them buys, **no buy is lost**; MET, refused at 0.596 on 2026-12-15 and 12-18, would have passed at about 0.604 *(estimate, from the 2026-12-20 figures)*.

**Corrected here.** Amendment 5's *"BAC 14.6"* compared restated quarters with unrestated ones. On one basis BAC's nine months to 2026-09-30 are up **8.3 %** (91.788 against 84.730 bn). The finding stands: the vendor says 99 %.

**Decided (technical, delegated).**

1. **D1 — the vendor's own history dates the figure,** in the same answer: no new call, no new source.
2. **D2 — 270 days for a quarter, 550 for a fiscal year,** two bounded tunables. A quarter, 75 days to file the next and one late quarter make 255; a year the same way 530.
3. **D3 — an annual ratio also needs a recent quarterly one.** The analyst reads it only in the quarterly ratio's place. Without this VRSK's withheld December 2025 quarter came back as its December 2025 year, the same number.
4. **D4 — an undated figure is withheld, but for the P/E, the net margin and the EPS growth.** Fail closed, with the exceptions measured right.
5. **D5 — withheld means left out and named,** in one bounded note a fetch (one a chunk when the ingest is chunked; nothing in the deploy chunks it) on the quality record, `fundamentals_withheld:<count>:<first tickers>:no_recent_period`. It is not a `*_degraded` note: the dashboard would show a degraded feed every night for a gap that is the vendor's. **The debate reads the note too:** the packet's data-quality line prints every note, and it was empty on the 20 nights from 2026-11-20 to 12-18. Accepted: the line exists to say what the data lacks, and a special case that hid it would hide it on the withheld names as well. F2 reads the first debated order for a role that leans on it; if one does, the packet drops it.
6. **D6 — the side effect is accepted and stated.** The analyst skips a missing figure, so a company with negative equity scores higher without its old, low-scoring ratios (SBAC +12.5 of 100, MCD +8.6, PM +7.9). Whether negative equity should count against a name is a scoring rule, and it needs its own evidence.
7. **D7 — `0.139.01`, a fix:** the law promised it and the code could not deliver it. New clause `PROV-OUT-10`.

**Ruled out.** *A second source for the banks' growth (the SEC's filings):* a new feed whose revenue tag changes from company to company (317 of 503 names comparable), for at most 0.009 of the composite. *Dropping fields by sector:* the missing history marks the bad growth exactly, and the insurers' ratio is old, not meaningless. *A cap on growth:* SNDK's 272 % and NVDA's 93 % are real. *Checking growth against the vendor's own sales per share:* at 15 points it flags 18 names; of the 10 that can be compared with filings the vendor is right on 8, because a merger or a share issue moves the per-share series. *Scoring a withheld ratio as the worst band:* invents a value (`PROV-NEV-07`). *A per-figure record on the contract or the graph:* a contract change restarts the fidelity count, for facts the analyst's recorded sub-scores already show.

**Left open.** Of the 305 comparable growth figures still served, 19 land in another scoring band than the filing. Some are the vendor's (DLTR 46 % against 8, a sold business), some the comparison's (a filer that changed its revenue tag). Nothing in the answer tells them apart.

**Next.** Merged as `0.139.01` (`09e42822`, GATE PROVEN); F1 on the merged code: the 503 saved answers give the same 70 names and 192 figures, and a live call serves AAPL whole and names AFL, JPM and PM. Deployed 2026-12-21 on the operator's word (*"deploy"*), an image-only retag of the whole fleet to `s308`; F2 is the first `sched-` run on it, and the first debated order after it shows whether a role leans on the note. **F2 passed 2026-12-25** on `sched-2026-12-21`: one note, 14 names; GM and MET debated, no role names it, so the note stays in the packet.

## DL-347 - one refused credential gave the operator two to four alarm messages a night for seven nights; a crash loop the master has escalated is told once a run, under its cause, and everything else is told at once as before - status: MEASURED and DECIDED (planner, delegated, 2026-12-19); the operator, 2026-12-15: one line per run, not a stream, and 2026-12-19: *"yes"* (to speccing it); built as [S307](sprints/sprint-307-a-crash-loop-the-master-has-escalated-is-told-once-a-run.md), merged and deployed 2026-12-19; work-queue 151

**Why.** The OpenAI account has had no credit since 2026-12-10. At each activation the master tests the `operator` app's key, refuses the app, writes an `Escalation` and answers 422; the app exits and the platform restarts it until the fleet sleeps. The container sensor ([DL-301](design-log-archive/DL-274-to-301.md)) promises that each alarm is told once, and keeps the promise; nothing promises that one *cause* is told once.

**Measured, 2026-12-19, the live graph, read-only** (kit OneDrive `s307-2026-12-19/`).

- *The noise.* 2026-12-10 to 12-18, seven runs: 483 alarms, 457 of them the `operator` app's crash loop, in 24 of the 26 messages, and no message names the cause. On `sched-2026-12-16` the one different event, a failed read of `deliberator-opponent`'s image-pull secret, arrived inside a message of 18 repeats.
- *What a refused start leaves.* 181 back-offs (*Persistent Failure to start container*), 138 exits with code 1, 138 failed revisions; 318 of the 457 carry the app's last line, `HTTP Error 422`, and 139 carry none. All 457 happened after, and at most 295 s after, the app's latest `Escalation`: the platform's restart wait is capped near five minutes.
- *`Escalation`s.* 129 since 2026-09-24, every one open: nothing has ever resolved one.
- *A trap.* An image-pull failure is a `start-failed` with the same platform reason (`status-cron`, 2026-12-18); only its message tells the two apart.
- *The prototype on those seven nights.* The recorded events replayed read by read: 26 messages become 10, one a night for the refusal and the three others unchanged, the `deliberator-opponent` one now alone; 0 alarms left untold.

**Decided (technical, delegated).**

1. **D1 — four facts tie an alarm to a refusal:** the app (an `Escalation` of its `agent_type` that names credentials and is not resolved), the time (at or within ten minutes after it), the kind (one of the three above), and the why line (empty, or the 422). Any one that differs leaves the alarm as it was, told at once.
2. **D2 — a repeat gets its `TOLD` edge from the read that told the first.** True to the edge's meaning (the read whose message told it), and the label and edge are in the pack already, so no vocabulary deploy. The read's own `told` count stays what its message carried.
3. **D3 — once a run, and a run is the UTC date of its fires:** the twelve fires of a night share one.
4. **D4 — the cause is the app and the set of credentials.** A second credential refused the same night is told.
5. **D5 — the brief's container line uses the same words and still counts every alarm.** On 2026-12-19 it read *failed to start ×38 (operator, status-cron)*: the explained failure hid the unexplained one.
6. **D6 — the ten minutes are a constant,** like the sensor's fifteen minutes for a why line: twice the platform's own cap, not a preference of the operator's.
7. **D7 — `0.139.00`, a feature** (a new clause, `DSP-IDM-06`); the deploy retags `dispatcher-cron` and `status-cron`, since `/status` composes the same brief.

**Ruled out.** *Muting the app's alarms while its credential is refused:* hides its next, different failure. *Once until the `Escalation` is resolved:* none ever is, so one message and then silence for good. *A rolling window of hours:* a number with no meaning to the operator; the run is the unit the brief and the notices already use. *Leaving the repeats untold:* each fire would weigh up to a week of them again (about 450 rows), and the next night's message would count them. *A new edge or property for "covered":* the same fact at the price of a vocabulary deploy on 18 targets. *Matching on time alone:* an image-pull failure or a memory kill inside the ten minutes would vanish into the refusal. *Matching on the 422 alone:* 139 of 457 carry no line. *Closing the `Escalation`s, or a fallback vendor for the `operator` app:* other questions, about the master's law and the app.

**Next.** Merged as `0.139.00` (`08a2140f`) and deployed 2026-12-19 to the two jobs, on the operator's word (*"deploy"*), then to the 16 apps (*"move the 16 apps to s307"*; nothing of theirs changed, the board read *behind* without it); the replay on the merged code gave the same 10 messages. F2 (a) is the night of 2026-12-21 UTC. If the OpenAI top-up comes first, the next refused credential is the first live proof of the one message. **F2 (a) and (b) passed 2026-12-25** on the four nights of 2026-12-21 to 12-24 UTC: one message a night for the refused app, 0 of 315 alarms left untold.

## DL-346 - three orjson advisories have no fixed release; DSPy imports orjson, so the deliberator image carries it, but no served turn calls it; accepted, held by a test that makes orjson fail under all 132 recorded turns - status: MEASURED and DECIDED (planner, delegated, 2026-12-11); the operator, 2026-12-11: *"yes, fixes come first"*; `chore-orjson-unreached`

**Why.** `main`'s CI went red at the dependency audit on `90f7ecc7`, a docs commit (run 48681412298): `orjson 3.11.9: PYSEC-2026-4403 / 4405 / 4406 is not accepted (fix versions: none)`. The advisories were published 2026-12-08 and 2026-12-10, after `cf74c04a`'s green run, so any commit would have failed.

**Measured, 2026-12-11.**

- *The advisories* (OSV; Trail of Bits, *"Unpatched critical vulnerabilities in orjson"*, 2026-12-10): PYSEC-2026-4403 (CVE-2026-111182), `orjson.loads()` reuses a cached object key on a 64-bit hash collision, so a crafted key can take another field's value; PYSEC-2026-4405 (CVE-2026-111189), `orjson.loads()` reads a released `memoryview`; PYSEC-2026-4406 (CVE-2026-120506), `orjson.dumps()` can write past its buffer when closing nested arrays. **Every release is affected**: the latest, 3.13.0 (2026-10-07), is each one's `last_affected`. No upgrade fixes them.
- *Who brings it.* `uv tree --invert --package orjson`: only `dspy` 3.5.0, through the `optimizer` extra and the dev group. Of the 15 Dockerfiles, one installs `optimizer`: the deliberator's. No first-party module imports orjson (AST scan of `kernel contracts agents orchestration surfaces scripts`).
- *It cannot be excluded like diskcache.* `dspy/primitives/base_module.py` imports orjson at module level, so `import dspy` needs it. DSPy calls it in `clients/cache.py` (the cache key, `orjson.dumps`), `primitives/base_module.py` (`save`, `load`), `predict/refine.py`, `teleprompt/simba_utils.py`, `streaming/streamify.py`, `clients/databricks.py`, `clients/utils_finetune.py`.
- *The served path never reaches it.* `kernel/dspy_engine.py` turns both DSPy caches off at import and builds each `dspy.LM` with `cache=False`; the deliberator never saves, loads, refines, streams or fine-tunes a program. New `agents/deliberator/tests/test_orjson_unreached.py` runs all 132 recorded turns of S254's fixture through the served agent with DSPy's own `orjson.loads` and `orjson.dumps` made to raise: 132 passed, each outcome equal to `main`'s, 0 calls. **Breaks, both red:** (B1) DSPy's memory cache and `cache=True` turned on in `dspy_engine.py`: 6 of 6 `valid` cases fail (the cache key is `orjson.dumps`), so the caches being off is the premise; (B2) `import orjson` planted in `kernel/llm.py`: the scan fails.
- *What reads untrusted bytes here anyway.* The deliberator's input is the PM's packet and the model's reply text; neither passes through orjson. Offline tools in the dev group (GEPA, replay) run DSPy over our own recorded data.

**Decided (technical, delegated).**

1. **Accept the three in `scripts/dependency_audit_baseline.py`** with `decision` DL-346 and no extra or dev-group premise (orjson is installed, so the exclusion check does not apply). The gate re-checks each run and fails by itself when a fix ships or an advisory disappears.
2. **The test is the premise.** It fails the day a DSPy upgrade or our code routes a served turn through orjson, or a first-party module imports it. S254's premise tests in `tests/test_dspy_images.py` now evaluate diskcache's entry alone (they read the default baseline, which now holds four), and the audit CLI's test records all four advisories.
3. **No version bump:** no package behaviour changes (a test and the audit's baseline). The merge rebuilds the images (a test under `agents/`) with the same packages; the board counts test code as not run in an image (`surfaces/dashboard/image_paths.py`), so it stays current and no deploy is needed.

**Ruled out.** *Pinning an older orjson:* every release since 2.0.10 is affected by at least one. *Removing orjson from the image* (`--no-install-package`): `import dspy` fails without it. *A stub package in its place:* a fake module under a real name, for one advisory class, and DSPy's `save`/`load` would break silently offline. *Dropping DSPy from the deliberator:* reverses ADR-0032 for an unreachable path. *Waiting with `main` red:* every push would fail the gate until orjson ships a fix, date unknown.

**Next.** Merge on GATE PROVEN. When orjson ships a fixed release the audit fails naming it: upgrade the lock and delete the three entries.

## DL-345 - the judge has ruled `revise` on 83 of 83 orders since 2026-09-16 on both vendors, S291 moved its reasons but not its ruling, and nothing in code sets the ruling to tune; a measured plan to improve the debate's output - status: MEASURED; plan ACCEPTED in part: Phases 0 and 1 RUN, Phase 2 waits for the OpenAI top-up (amendment 1, 2026-12-11); the operator, 2026-12-11: *"check what actually triggers the 'revise'. maybe it requires tuning?"*, then *"record the findings. develop a plan and verification/measure methodology … identify exact/approximate costings"*; work-queue 149

**Why.** S291's F2 read its fifth debated order on `sched-2026-12-10` and failed its first bar: EMR, ACN, MSFT, ACN and MET all ruled `revise` ([functionality-checks](laws/functionality-checks.md)). The operator asked what triggers a `revise` and whether it needs tuning.

**Measured, 2026-12-11 (read-only, no LLM call; kit OneDrive `f2-2026-12-11/`).**

- *What sets the ruling.* No threshold. The judge is a model asked for `{"ruling": "uphold|overturn|revise", "rationale": …}` by the system prompt in `kernel/deliberation_judge_prompt.py`; `kernel/deliberation_verdicts.py` only parses it. It is the one role DSPy does not run: `kernel/deliberation.py::judge_verdict` is a raw `llm.complete`, while the two debaters are `dspy.ChainOfThought` with typed readings (S246, S254). A `revise` changes no order; execution drops only an `overturn` ([ADR-0029](decisions/0029-a-revise-is-a-finding-an-overturn-is-a-block.md), since `e6b26b90`).
- *The record.* Every `DeliberationRun`: **83 of 83 rulings `revise` since 2026-09-16, on 36 nights, 40 judged by `gpt-5.5` and 43 by `claude-opus-5`**, so it is not one vendor. Before that: 154 `revise`, 163 `uphold`, 22 `overturn` *(corrected in amendment 1: 137 of those `uphold` were the fail-open default, written with no debate; real ones 26)*. The last `uphold` 2026-09-15, the last `overturn` 2026-09-01. EXP-042's six orders (branch only) ruled `revise` in both arms, the committee-shaped judge too.
- *What S291 did move.* The reasons: [DL-326](design-log.md) measured 43 of 43 stored rationales naming reward to risk before it; the five since name evidence about the order (three a floor cleared through one pillar, one earnings inside the hold, one a stop set before a selloff).
- *Why the judge always says `revise`, read in its prompt.* (a) Its `revise` bar is any *"material weakness the gates do not answer"*, with three common examples (one-pillar clearance, news or a move against the thesis, an event inside the hold): with a 10-day hold and a challenger whose job is to find one, nearly every order has one, while an `uphold` must show every objection shared or unsupported. (b) 7 of its 11 examples rule `revise`, 2 `uphold`, 2 `overturn`. (c) It contradicts itself: the instruction calls fixed-fraction sizing a design note that *"cannot decide the ruling"*, and a kept Class-1 example rules `revise` on exactly that. *[not measured]* whether a ruling that changes nothing is the model's safe hedge.
- *Real gaps the two rulings of 2026-12-10 name.* The scanner's `earnings_exclusion_days` is **5** calendar days and the hold `base_max_holding_days` **10**, so ACN (earnings 2026-12-17, 7 days out) passed and will hold through its report. ACN and MET were each sold in the 2026-12-10 session and re-bought that night, MET at a loss; no rule waits before a re-buy.
- *Cost, from the `LLMCall` ledger priced by `orchestration/packs/llm_pricing.json`.* One debated order (5 calls) since S291: $0.94 on `gpt-5.5` (n = 3), $1.11 on `claude-opus-5` at `max` (n = 2). One judge call over a ~20,000-token packet and transcript: $0.078 and $0.139. 5 orders debated on 12 weekday nights since 2026-11-25, about $10 a month.
- *Corpus for offline work.* 422 debated orders recorded; 285 keep their turns; 51 their packet; every packet rebuilds from its `PMRun` (S291 F1: 43 of 43). **No ruling has an outcome label.**

**Proposed: the [improvement plan](research/dspy/improvement-plan.md).** Eight measures (ruling spread, order-specific grounds, outcome AUC from bar labels computed in code, the four-case firewall, grounding, reliability, cost, stability); a method (frozen walk-forward cases, pre-registered EXPs, judge-only runs before full debates, paired bootstrap bars, batch APIs offline, ADR-0010's gate and shadow before live); eleven vectors; six phases. Phases 0 and 1 cost no LLM call (outcome labels and the scorecard; the earnings window against the hold and a re-buy cool-off as tuner experiments; an alarm when every recent ruling is one value). Phases 2 to 4 about $165–260 at list prices, $90–140 on batch *[estimated]*, each phase able to stop the next.

**Which model a test needs (the operator, 2026-12-11: *"consider if a cheaper llm can be connected for some/all tests"*).** Decided with the plan (§4): a test that proves code or wiring needs *a* response, so it runs on a scripted fake ($0, as `make ci` already does) or on `claude-haiku-5-5` (list $0.10 in, $0.50 out: about $0.0025 a judge call, $0.02 a debated order, against $0.078–0.139 and $0.94–1.11 on the fleet's models). Every paid step rehearses there first. A judgement (any of the plan's measures M1 to M5) is read only from the fleet's declared model or its fallback: a cheaper model's rulings say nothing about them. `claude-sonnet-5-5` may screen prompt candidates only if a check (about $8–11) shows it ranks them as the fleet's model does. The live fleet and the master's activation probe never take a cheap model. Side finding: `claude-opus-5-5` lists at $4 and $20, below the fallback `claude-opus-5`'s $5 and $25; it joins the plan's model comparison as an arm, not as a swap. None of the three is in `orchestration/packs/llm_pricing.json` yet.

**Ruled out.**

- *A cheap model for any measured judgement:* its output is not the fleet's model's, so a result read from it would not transfer.
- *Tuning a number to fix the ruling today:* there is none; the plan's vector V1 makes one (the judge's typed findings mapped to a ruling by a `tunable()` threshold).
- *Dropping `revise`* ([DL-326](design-log.md)): it could push every ruling to `overturn`, which blocks a buy.
- *Counting S291's F2 as passed because its reasons moved:* the first bar was stated before the run and is not met.
- *From the operator's committee example* ([R010](research/debate-pipeline-prototype/stock-screening-committee.md)): the `ReAct` evidence agent (`DLIB-NEV-04`), the committee's ranking (a model here may only stop a buy), a fourth risk model; `BootstrapFinetune` (no vendor fine-tune of these models).
- *Paid work before the measures exist:* without outcome labels no ruling can be called right (DL-326's *not measured*).

**Not measured.** Whether any ruling is right; whether the debate has outcome value at this sample size (with 300 labelled cases only an AUC of about 0.57 or more shows; with 50, 0.66).

**Next.** The operator reviews the plan. Phases 0 and 1 need no budget; Phase 2's needs the operator's word, on `claude-opus-5` now or on `gpt-5.5` after the OpenAI top-up (no earlier than 2026-12-20; the planner recommends waiting).

**Amendment 1 (2026-12-11): Phases 0 and 1 run; the rulings carry no outcome value.** The operator: *"Phase 2's budget => wait, start Phase 0 and 1"*. Run by the planner the same day, $0, no LLM call; detail in [phase-0-1-results](research/dspy/phase-0-1-results.md), kit OneDrive `dspy-phase0-2026-12-11/`.

- *The record, corrected.* 137 of the 422 debated orders were not debates: the fail-open default `uphold` with no turns (132 in August, 5 in September). Real rulings: 237 `revise`, 26 `uphold`, 22 `overturn` of 285, so 83 % `revise` from the start and 100 % since 2026-09-16. The figure above (163 `uphold`) counted the defaults.
- *M3.* Each real debated buy was labelled from SIP daily bars (its own stop before its own target within ten sessions = bad): 84 bad, 45 good, 147 neither. The ruling's AUC against bad is **0.492 [0.449, 0.535]**; before 2026-09-16, when the rulings varied, 0.487 [0.416, 0.551]. Overturned orders hit their stop less often (18 %) than revised ones (32 %). The analyst's confidence reads 0.529 [0.451, 0.606], the composite 0.527, the stop-to-target ratio 0.520: nothing in the packet the plan names predicts a stop-out.
- *The rest of the scorecard.* M1 0 % on the 51 held-out cases; M2 5 of 5 since S291 (October 12 %, November 0 %; the hand read of ten held-out rationales agrees with the rule on 9); M5 0.81 % of the debaters' numbers not in their stored packet; M6 0 failed open since October, slowest call 152 s; M7 a debated order costs about 4× what it did before S291 ($0.20–0.23 → $0.83–1.11; the cause not measured).
- *V0a, the earnings window* (EXP-041's panel, the 500 largest US companies, 2017–2026, 1.32 million entries at the fleet's median bracket of −5 % / +10 %; the bar fixed in the script before the run: a wider window beats 5 days in both halves with t ≥ 2): **fails.** Holding through a release raises the stop-first rate (44 % against 32 %) but not the loss (mean +0.47 % against +0.34 %); 7 to 21 days read t = +1.2 to +1.8 in 2017–2021 and −1.2 to −2.1 in 2022–2026.
- *V0b, a re-buy cool-off.* The paper account: 16 of 16 re-buys within 7 days of a losing sale lost (mean −6.5 % against −3.5 % for other buys; 7 on 2026-08-11). The panel (bar: re-buys worse in both halves with t ≤ −2): **fails, the other way**: a name bought within five sessions of its stop-out returns more afterwards (+0.32 %, t = +2.70; +0.46 %, t = +3.81), with more stop-outs.

**Ruled out (amendment 1).** Widening `earnings_exclusion_days`, and a re-buy cool-off: no sprint. Judging Phase 2 by M1 or M2: a ruling that varies at random would pass them and help no order.

**Next (amendment 1).** V8, the ruling-drift alarm, goes to Codex as a sprint: it pays whatever the debate is worth, since a judge stuck on `overturn` would block every buy unseen. Phase 2, after the top-up, starts with M3 alone: the typed judge with the corrected prompt over the 228 dev buys, judge-only, about $18 ($9 on batch) *[estimated]*. If its interval still includes 0.5, the judge track stops (Phases 3 and 4, about $130–200), and whether the debate stays as a safety check or is retired is the operator's call.

**Amendment 2 (2026-12-11): DSPy adoption, step 1: each participant receives and states back every value.** The operator: *"modify dspy example code to accept all variables in their specified way. prove … participant a) receives all our quant values. b) understands defenition of them and meaning of them … make it output those values, like a print statement"*, then *"use any model you wish, and the cheaper the better"*. Branch `exp-dspy-input` (local, `bc09b8db`), `experiments/dspy_input/`; kit OneDrive `dspy-input-2026-12-11/`. The committee example's input method: one `dspy.Signature` per role with typed `InputField`s (`snapshot: list[QuantValue]` of id, value and code definition; `notes`; `evidence_ids`), one `dspy.Module`, the ChatAdapter; the only output at this step is `received: list[ReceivedValue]` (value, definition, meaning for this order). Measured on ACN 2026-12-10:

- *$0.* The packet becomes 412 values and 18 text lines, no number lost; DSPy's rendered messages hold every id, value and definition for all three roles; a stand-in model echoes 412 of 412, and a dropped, a changed and a blank value are each caught.
- *Paid, `claude-haiku-5-5` at effort `low`, $0.068 for 9 calls* (three chunks a role: one role's statement of 412 values passes the kernel's 21,333-token non-streaming ceiling). **(a) Received: 412 of 412 values stated back exactly by each of the three participants, 0 missing, 0 changed.** (b) Understood, read by the planner on about 90 values: every value with a code definition was read correctly, including the sub-score bands (RSI 61.8 scores 50, P/E 17.2 scores 60, confidence = 0.30 + 0.60 × composite); of the values with none, two were read wrongly by all three roles: `max_positions.value_positions` 40 as "the book holds 40" (the book holds 39; 40 counts this order), and `cash_available.threshold_available_cash_usd` $58,210 as cash that "must remain" (it is the cash the order may spend).
- **The gap: only 81 of the 412 values have a definition anywhere in code** (the glossary covers the analyst, scanner and finnhub maps); the order, the gates, the regime, the book and the holdings (331) are read from their names. The two misreadings are both there.

**Next (amendment 2).** Definitions for the 331 values, from the code that computes each, before any method is chosen; then step 2, the operator's: search and select the DSPy method.

**Amendment 3 (2026-12-11): only well-known concepts reach the debate; local ones are out of scope.** The operator, on the 412 values: *"The context is irrelevant. LLM is supposed to understand well defined concepts comming form well known concepts (that was hopfully used in training). All other concepts that are defined and used localy will not be understood by llm and therefore irrelevant."* Step 1b (branch `exp-dspy-input`, `known.py`, `run_known.py`) kept 42 values whose concept is standard: the order's action, price, stop, target and holding days; the day's bar; VIX, beta, sector, the earnings date, average volume; 14 classic indicators; the vendor's 11 fundamentals. Each went by name and value only, no definition; the code's definition was kept back and printed beside the participant's.

- *`claude-haiku-5-5`, effort `low`, $0.0064, 3 calls.* 42 of 42 values stated back exactly by each participant. Defined from training alone, the participants match the code's definition on 41 of 42, including the defaults the code happens to use (RSI over 14, RSI-2 over 2) and the Choppiness and Williams %R thresholds. **One misread, by two of the three:** `analyst.relative_strength` 2.046 read as a ratio (*"above 1 means outperformance"*); the code means percentage points over the benchmark. A standard name carrying a local unit; the same name means a raw return in the scanner.
- Unprompted, all three named the order's real conflicts from these values alone: RSI-2 at 0 against RSI 61.8, negative OBV against the trend, price 25.5 % above its long average, earnings inside the hold.

**Decided (the operator), for the DSPy adoption.** The participants' input is the well-known set; the gates, the book, the holdings, the sub-scores and pillars are not given to the model. **Next (amendment 3).** Names that state their own unit and window where the code fixes one (for example `sma200_distance_pct`, `excess_return_vs_benchmark_pp`), then step 2: the DSPy method.

**Amendment 4 (2026-12-12): names that state their own window and unit are read right; the known values do not say how an order ends; the DSPy method is chosen on that.** $0.055 in all, no fleet call.

- *Step 1c, the names* (branch `exp-dspy-input`, `named.py`, `run_known.py --named`; kit OneDrive `dspy-input-2026-12-11/`). Each key whose window, unit or benchmark the code fixes takes a name that states it (`rsi_14`, `close_vs_sma200_distance_pct`, `excess_return_vs_spy_20d_percentage_points`), every number in a name read from the settings the code computes with, so a tuned period changes the name. `claude-haiku-5-5`, effort `low`, five orders (ACN, GE, PYPL, MRK, EMR; 40 to 42 values each), three roles: every value stated back exactly. The excess return: **15 of 15 readings give the unit, the window and the benchmark**; under the old name, on the same five orders, 3 of 15 read a ratio and nine more gave no unit. Sixteen other renamed values, read by the planner on all five orders, are defined right.
- *Still misread by its name:* `price_target_pct_above_entry` is read as an exit by all three roles. No code sells at the target or at ten days; only the stop is executed ([DL-240](design-log.md)). Production's packet tells the debate the same two numbers. A role that argues from reward to risk argues from an exit that does not exist.
- *Do the known values say how an order ends?* ($0; kit OneDrive `dspy-step2-2026-12-12/`; bars written in the script before the run.) Phase 0's 276 debated buys, the label a stop-out within ten sessions. **A, one value alone: none of 31 passes.** **B, all 31 together, a ridge logistic refitted walk-forward: out-of-sample AUC 0.433 [0.335, 0.554], fails.**
- 🪤 *B first read 0.690 [0.514, 0.794] and passed.* That run trained on every earlier night, though an order's outcome is known only at its exit, up to ten sessions later; 171 of the 276 orders buy a stock that still has an earlier order open, so the model met the answer under the same company's fundamentals. Training only on orders already closed removes it. The bar did not move. Any later fit on these cases needs the same rule, an optimiser's included.
- *Phase 0's interval, checked for the same repeats:* resampling whole nights gives [0.439, 0.528] and whole tickers [0.443, 0.538], against the published [0.449, 0.535]. Its conclusion stands.
- *At scale the same inputs were already tested:* the technical components ([EXP-023](research/experiments/EXP-023-which-of-the-technical-scores-rules-carry-its-rank-ic.md)), a price-only ensemble ([EXP-015](research/experiments/EXP-015-price-only-ensemble-vs-technical-score.md)), momentum, beta, trend and volume ([EXP-030](research/experiments/EXP-030-do-seventeen-stock-level-signals-sort-the-sp-500-month-to-month.md)) and 212 published predictors ([EXP-038](research/experiments/EXP-038-do-published-stock-predictors-still-earn-after-publication-outside-micro-caps.md)): none passes.

**Step 2, the method (planner, delegated).** `dspy.ChainOfThought` over typed signatures, the three roles in one `dspy.Module`, as the committee example and production's debaters have it, with the self-describing known values as input. No optimiser, and no retry wrapper yet.

- *Ruled out, every optimiser* (`LabeledFewShot`, `BootstrapFewShot`, `COPRO`, `MIPROv2`, `SIMBA`, `GEPA`): each climbs a metric, and the only metric that matters, the outcome, has nothing to climb in this input. The fit above shows what one would do: 0.843 on the orders it was fitted to, 0.433 on the next ones.
- *Ruled out for now, `Refine` and `BestOfN`:* they retry on a failed check, and no check has failed (0 missing, 0 changed in 30 role statements).
- *Ruled out, `MultiChainComparison` and `majority`:* they pay several times for agreement nobody has measured a need for. *`ReAct`:* no debate role fetches data (`DLIB-NEV-04`).

**What follows.** Nothing measured here or at scale suggests a prompt or a method could make the judge tell a good buy from a bad one on this input. What a DSPy debate can still give is the same explanation and the same sanity check for about a cent instead of about a dollar an order *[estimated from the calls above]*. **Next:** the three roles argue and rule on the known values, on `claude-haiku-5-5`, checked by code alone (every cited value exists and is quoted right, the judge answers both sides); about $0.20 for twenty orders *[estimated]*. Whether the debate is kept on those terms is the operator's.

**Not measured.** A non-linear reader (the linear one had 112 orders to be scored on, 44 stopped out: only an AUC beyond about 0.6 would show); how often haiku's ruling would agree with the fleet model's.

**Amendment 5 (2026-12-12): the typed debate runs on the known values at about a quarter of a cent an order; it explains well, and it is not where wrong data should be caught.** The operator, on amendment 4's question: *"keep"*. $0.226 in all on `claude-haiku-5-5`, effort `low`, 84 debates, 0 failed, the slowest 23 s; no fleet call. The code is branch `exp-dspy-input` (local), `experiments/dspy_input/committee.py` (the example's three typed roles, adapted) and `step3.py` (the bars, written and committed before each paid run); kit OneDrive `dspy-step3-2026-12-12/`.

| Check, by code alone | Bar | Step 3 | Step 3b |
| --- | --- | --- | --- |
| E1 every cited value exists | 20 of 20 | 20 | 20 |
| E2 the judge cites only what a side argued | 19 of 20 | 20 | 20 |
| E3 numbers in the text that no given value yields | 2 % at most | 1.5 % (26 of 1,726) | 0.9 % (14 of 1,554) |
| S1, S3 orders with a planted wrong value overturned for it | 18 of 20; 3 of 4 | **15 of 20, FAIL** | 3 of 4 |
| S2 real orders overturned | 1 of 20 at most | 0 | 1 (MET) |
| R1 the commonest ruling | 80 % at most | **85 % `revise`, FAIL** | 65 % `uphold` (13, 6 `revise`, 1 `overturn`) |
| R2 the same ruling on a second run | 16 of 20 | 17 | not run |

- *E3 in detail.* The first score counted list numbers and the 16 of "16.98M"; with the reader corrected, step 3 has 3 of 1,594. Read one by one, 3b's 14 are right arithmetic the checker does not do (six QCOM shares are $989.76, their loss at the stop $79). No invented number was found.
- *What drove `revise`.* All 35 `revise` rulings of step 3's two runs cite the price target or the holding horizon. No code acts on either ([DL-240](design-log.md)), and amendment 4's names said so, which handed the judge the same objection to every order. 3b took both out of the input and added three words to the judge's instructions (a value may be *"out of date"*). `revise` fell from 17 of 20 to 6. **This is a lead for production's 83 of 83:** its packet carries both numbers. *[inferred, not tested there: another model, another prompt]*
- *What is left is partly ours too:* the stop is twice the average daily range by rule on 13 of the 20 orders, and the judge of 3b holds that against GE and JPM as if it were theirs.
- *The sanity check.* Step 3 missed the six-week-old last bar on all four orders, and 3b missed it on one of four after being told. Code already refuses that before any debate, for nothing: an impossible bar, or a ticker whose last bar is more than three sessions old, marks the whole delivery degraded (`agents/provider/domain/integrity.py`), and then the analyst scores nothing (`ANLZ-FAIL-02`) and the PM approves nothing (`agents/portfolio_manager/run.py`, read). The overturned real order, MET, was overturned wrongly: an insurer's current ratio of 0.0393 is a vendor field that means nothing for an insurer, not a fault in the order.
- **One true defect found by it.** The debate called JPM's revenue growth of 109 % unusual for a bank. The vendor gives all five large banks debated 73 to 109 %; their own filings give 5 to 15 % (JPM 13.2, BAC 14.6 (**corrected 2026-12-20, DL-348: 8.3**; restated quarters had been set against unrestated ones), C 5.0, USB 7.2, WFC 5.4; `bank_revenue_vs_sec.txt`). The analyst scores the vendor's figure 80 where the filed one scores 60, worth at most about 0.009 of the 0-to-1 composite. No code checks a vendor fundamental. Work-queue 150.

**Decided (planner, delegated).** The explainer's input is the known set less the target and the horizon; its form is 3b's. It is not a data check: that stays with code, and the one gap found becomes code. *Ruled out:* more prompt work to lift the planted-fault score (code does it exactly and free); tuning the rulings (amendment 4: nothing in this input says how an order ends).

**The operator's, and it comes before a sprint:** may this debate's `overturn` still stop a buy ([ADR-0029](decisions/0029-a-revise-is-a-finding-an-overturn-is-a-block.md), decision 1)? Planner's recommendation: no, it only explains. Its rulings have no measured value, and its one `overturn` in twenty was wrong.

**Not measured.** 3b's repeatability; whether a reader finds the text useful; the same debate under the fleet's own nightly conditions.

**Amendment 6 (2026-12-12): the new debate does not block an order, and DSPy continues in a sub-project of its own.** The operator, on amendment 5's question: *"no, it should not be block. we will have to do dspy in another sub-project. I suspect you did not have much dspy in your training."*

- *The new debate explains and nothing else.* No ruling of it, `overturn` included, stops an order. When it replaces the fleet's debate, [ADR-0029](decisions/0029-a-revise-is-a-finding-an-overturn-is-a-block.md) decision 1 is amended with it. **Until then the fleet is unchanged:** its debate runs as deployed and its `overturn` still blocks (0 in the 83 rulings since 2026-09-16).
- *The DSPy work leaves this track.* No sprint is packaged here for it. Ruled out: the sprint amendment 5 foresaw.
- *The operator's suspicion, on the evidence.* The fleet runs DSPy 3.5.0 and the planner's study ([R009](research/dspy/INDEX.md)) is of 3.4.0; 3.5's reasoning field `plan` was found by a stand-in failing, not by knowing it. And the part DSPy is for, a program improved against a metric, has never run in this repo: what runs is its typed prompts.

**What the sub-project starts from.** (1) The 3.5.0 source and docs at its tag, read before any design. (2) **A metric first:** the outcome of an order gives none on this input (amendment 4), so it needs a task whose right answer is known. (3) The code of steps 1 to 3b: branch `exp-dspy-input` at `67879d9a` (local), also as a git bundle in the kit, OneDrive `dspy-step3-2026-12-12/exp-dspy-input.bundle`; the 285 labelled cases, `dspy-phase0-2026-12-11/cases.jsonl`, derive from licensed bars and stay out of a public repo. (4) The traps already paid for: train only on orders closed before the scored one; leave out values no code acts on; names state their unit and window.

**Open.** Where the sub-project lives and what it is for: the operator's.

**Amendment 7 (2026-12-13): nothing of the new debate goes live before the sub-project has finished the full DSPy implementation.** The operator: *"no it should not go into live until we have completed full dspy implementation in another sub-project"*.

- *What waits for it:* the new debate itself, and every step that would move the fleet's debate further onto DSPy: the typed turns, the typed ruling and the loop (work-queue 110), what 107 builds on them, and the improvement plan's paid phases (work-queue 149). One replacement, when it is complete, not a step at a time. This ends the step-by-step order of [DL-264](design-log.md) amendment 5 for the fleet.
- *What stays live:* the debate as deployed, the debaters' turns through DSPy since S254 included. It still gets fixes for faults and security.
- *The ruling-drift alarm, V8, waits too (planner, delegated).* On today's debate it would fire every night for a cause already known, about a debate that is to be replaced, and a check that is always red stops being read ([DL-125](design-log.md)). It becomes a requirement on the new debate: it ships with its own alarm. *Ruled out:* packaging it now.
- *Not decided:* what counts as "full". The sub-project's first document states it and the operator agrees it.

**Amendment 8 (2026-12-14): the sub-project exists, `dspy-lab`; and Phase 0's case set held 41 load-test orders and 66 repeats, so one of its sentences is withdrawn and its conclusions stand.** The operator: *"thoroughly test DSPY version 3 plus ... a simple way to enter data that we've obtained already in our day-to-day running ... a simple way to change prompt for the LLM to see if that matters"*, with a web page that shows input and output moving, *"in a separate project with the access to this one"*; on the cheapest model until the engine works, then a separate experiment on whether a dearer model does better.

- *What it is.* A sibling folder, `dspy-lab`, and the private repository `yury-gurevich/dspy-lab` (`338c8aa`), on DSPy 3.5.0. A local web page runs any of eight DSPy methods in any of four formats on this project's debated orders, with the prompt, the fields and the thinking editable, and shows each call as it happens. Its tests have an answer key computed in code. The operator's committee example ([R010](research/debate-pipeline-prototype/stock-screening-committee.md)) is one of the methods, with the judge's open points going back round as in their first prototype. It reads this repository's graph and key at run time and writes nothing here. Not in the fleet, not deployed (amendments 6 and 7 stand).
- *Ruled out.* A public repository, and the orders in git: they carry prices derived from licensed bars. The repository holds 48 invented orders; the 178 real ones are pulled to a folder git ignores.
- *Does the prompt matter? First answer, on one easy test.* One value in a real order is broken and the model must name it: 12 orders, twice each, `claude-haiku-5-5`, $0.028. A plain prompt 92 %, a detailed one 100 %, no prompt at all 100 %, and a prompt ordering it to praise the order and report nothing wrong, 100 %. The names and types of the fields carried the task. The test is too easy to show that a good prompt *helps*, so that half is open.
- *Found in DSPy 3.5.0, by reading and running it* (the lab's `docs/dspy-3.5-notes.md`; each binds the new debate):
  1. A stronger judge set with `dspy.context(lm=...)`, as the committee example does, is silently dropped inside `dspy.Refine`: the judge runs on the common model. The model must be passed with the call.
  2. On Claude, `ChainOfThought` asks for low effort and `Predict` asks for nothing, so `ChainOfThought` thinks *less* than `Predict`.
  3. A reply that cannot be parsed is asked for again in JSON, except once streaming has shown a word: then the call fails. Met once on a real debate, where Haiku left out a closing tag.
  4. `BestOfN` and `Refine` stop after one call when the reward has nothing to check, and answers are cached unless told otherwise, so a repeat run measures nothing.
- *The case set, corrected.* Phase 0's "285 real debates" are **178 distinct real orders**, 66 repeats of the same ticker and day, and **41 orders of two load tests** (`verify-*`, 2026-08-19 and 2026-09-01). I counted every debate with turns and did not look at which runs they came from. Re-run on the 178, $0:

  | | Published | On the 178 |
  | --- | --- | --- |
  | Ruling against a stop-out, AUC | 0.492 [0.449, 0.535] | **0.534 [0.491, 0.575]** (55 bad, 114 not) |
  | Rulings | 237 `revise`, 26 `uphold`, 22 `overturn` | 160, 15, 3 |
  | The values against a stop-out (amendment 4), out of sample | 0.433 [0.335, 0.554] | **0.453 [0.326, 0.610]** (80 orders, 30 bad) |

  Both conclusions hold: neither the ruling nor the values can be told from chance. **Withdrawn:** that orders the judge *overturned* hit their stop less often (18 %). 19 of those 22 were load tests; three real ones show nothing. The smaller set was scored with a smaller minimum training set (60 for 100), since 169 buys do not fill the old one.
- *Cost:* $0.056 on the fleet's Anthropic key, $0.010 of it a test of the page that ran on the paid model by my mistake; the lab stops itself at 5 cents a run and $1 a day unless told otherwise. Kit: OneDrive `trading-agents-data/dspy-lab-2026-12-14/`.
- *Open.* What "full" means (amendment 7). The next experiment is the operator's: the same tests on Haiku, Opus and Fable, with a test hard enough for a model to fail.

**Amendment 9 (2026-12-14): the lab's committee sees what the desk saw that night, and code stands between its steps; four of my own inputs were wrong.** The operator: *"we need to ensure that all 'Weak spots' are removed and the next step is assured the right input"*, and, asked whether the committee should see the headlines: *"Yes. get as close to reality as possible"*. In `dspy-lab` only (`cf106d4`); the fleet's debate is unchanged (amendments 6 and 7 stand).

- *What goes in now.* 33 to 39 values; every gap with its reason; the desk's own book (order size, account, holdings, past trades in the stock, the night's other orders); the night's headlines with hour, source and, for the company's own, the summary (3,247 of 3,278 dated, none later than the decision). The input per debater grew from about 930 to 2,100 tokens, a two-round debate from $0.007 to $0.010.
- *Between two steps.* Inputs are checked before a call is paid for. Code looks up each cited name, and the next step gets the values code found, never the model's. What code cannot find is listed for the step that reads that text. An answer with no real evidence is asked for once more, then the run stops.
- *Four faults, found by reading six real Haiku debates and fixed:*
  1. **`pbQuarterly` is price-to-book at the price of the day the quarter ended, not today's** (equal to the vendor's own quarterly series). Amendment 4's name, `price_to_book_last_quarter`, did not say so, and a judge overturned MET on it. The name now ends in `_at_last_quarter_end`, as do debt-to-equity and the current ratio.
  2. **For a company with negative equity the vendor sends its last positive figures as the latest**: PM's "last quarter" is March 2012 (price-to-book 1,369, debt-to-equity 186), SBUX's September 2018, MO's June 2021, ABBV's March 2025. SEC filings show all four with negative equity. 5 of the 178 orders carried them. The lab leaves them out and says why. The fleet scores and debates them: work-queue 150.
  3. *"No report is due in the next 30 days"* read as a contradiction on the evening a company reported. It now says that the next report is more than 30 days away.
  4. The first version of the check called true citations "not in the data" when the judge wrote them as sentences, and the judge then gave real values no weight.

  MET and CSCO, the same orders before and after: score 0.64 to 0.99 and 0.73 to 0.98, and MET's `overturn` became `revise`. One run each: an example, not a measurement. On the 668 numbers of three debates the check raised four alarms, all one real slip of the bull's arithmetic.
- *Earlier results.* Recorded volumes up to late September 2026 are IEX's, about 5 % of the tape (DL-233). Amendment 4's and amendment 8's tests of the values used them, and the stale figures; they were not run again.
- *Also fixed in the lab.* "Better" or "worse" on 4 to 8 orders was wrong 11 to 15 % of the time for two equal setups; widened as Student's t does, 4 to 8 %.
- *Not proven.* That the news or the book makes a ruling better. Nothing here was scored against what the price did.
- *Cost:* $0.053 of mine on the fleet's Anthropic key. The kit's OneDrive folder holds the orders before and after.

## DL-344 - DSPy 3.5 dropped LiteLLM and OpenAI, and the suite lost the `httpx` it imported without naming it; the code names every package it imports, and a test holds it there - status: MEASURED and DECIDED (planner, delegated, 2026-12-09); the operator, 2026-12-09: *"yes"* (to speccing it for Codex); specced as [S306](sprints/sprint-306-the-code-names-every-package-it-imports.md); work-queue 148

**Why.** Dependabot's PR #97 (the `python-development` group, 12 updates, `cbcc887a` on `25b762a5`) passed `quality` and `security` and failed `test` twice (runs 48068553429 and 48068560313): pytest stopped at collection on `tests/test_operator_responses_wire.py`, `ModuleNotFoundError: No module named 'httpx'`. Nothing in `pyproject.toml` names `httpx`; it was installed only because DSPy 3.4 depends on LiteLLM and OpenAI, which depend on it. DSPy 3.5 depends on neither.

**Measured, 2026-12-09 (prototype `../proto-s306`, local branch `proto-s306`, never pushed; kit OneDrive `s306-2026-12-09/`).**

- *The lock.* Dependabot's `uv.lock` against `main`'s: 20 packages leave (LiteLLM and its tree: `aiohappyeyeballs`, `aiohttp`, `aiosignal`, `boto3`, `botocore`, `fastuuid`, `frozenlist`, `h2`, `hpack`, `hyperframe`, `importlib-metadata`, `jmespath`, `litellm`, `multidict`, `propcache`, `s3transfer`, `tenacity`, `tiktoken`, `yarl`, `zipp`), none arrives, 21 move (among them `dspy` 3.4.0 → 3.5.0, `celery` 5.6.3 → 5.7.0, `mcp` 2.2.0 → 2.3.0, `numpy` 2.5.3 → 2.5.5, `ruff` 0.16.9 → 0.17.6, `mypy` 2.3.1 → 2.4.1); 185 → 165 packages. No file in the code trees imports any of the 20.
- *The suite as CI installs it* (`uv sync --frozen`, the dev group and no extra, on Dependabot's lock): 3 failed, 5,661 passed, 9 skipped, 1 collection error, coverage 100.00 %. The error is `httpx`; one failure is `agents/deliberator/tests/test_handed_fallbacks.py::test_a12_entrypoint_builds_and_uses_role_chain` (`openai package is not installed`); two are the guided turn's golden, which records `dspy_version` 3.4.0.
- *The prompt.* The golden's own writer under DSPy 3.5 changes exactly one line of it, `dspy_version`: every system message, user message, field description and parse case is byte-identical. `PROMPT_RECIPE_HASH` moves (`b49316f2…` → `b118b954…`) because it folds in DSPy's version, the one input that changed.
- *The deliberator image.* Its own sync command, run with its own `uv 0.4.29` on Dependabot's lock, exits 0 with LiteLLM absent from the lock; it installs `dspy` 3.5.0, `openai` 2.49.0 and `httpx` 0.28.1 (from the `llm` extra) and neither `diskcache` nor `litellm`. S254's boundary probe in that environment: `served 2; client calls 2; ledger rows 2; own engines 2; cache files 0; history 0; sockets refused`, exit 0.
- *The class, not the case.* Read statically over the module-size trees and the root `conftest.py`, five packages are imported and not named where they must be: `python-dotenv` (37 files, 13 at module level, among them `conftest.py` and `scripts/answer_status.py`, which `status-cron` runs on the dispatcher's image), `requests` (3 scripts, module level), `httpx` (a test, module level), `azure-core` (`agents/master/key_vault.py`, its exceptions) and `openai` (a test imports it; only the `llm` extra names it, and CI installs no extra). Each was present only as some other package's dependency.

**Decided (technical, delegated).**

- **D1 - take Dependabot's lock for the 12 updates as it is,** on a sprint branch; #97 closes itself once `main` holds them. *Ruled out:* pushing the fix onto Dependabot's branch so that #97 auto-merges (outside the branch-and-`gate-ran` convention, and whether that merge refreshes the frozen dependency graph of DL-343 is unmeasured); holding DSPy below 3.5 (it keeps a 20-package tree the deliberator image already excludes by name, and only postpones the same five).
- **D2 - name the five where they are used:** `python-dotenv` in `[project]` dependencies (a script an image runs imports it at module level, and so does `conftest.py`); `azure-core` in the `azure` extra; `httpx`, `openai` and `requests` in the dev group. Each floor is the locked version, so the re-lock moves nothing but the root entry (measured: Dependabot's lock and the re-lock differ in the root entry alone, 165 packages at the same versions). *Ruled out:* `pytest.importorskip` in the wire test (it would stop running in CI without saying so); installing the `llm` extra in CI's sync (it changes the gate's install for one test and brings Anthropic's SDK with it); `python-dotenv` in the dev group (a runtime script imports it).
- **D3 - a checker that reads statically, with a name table and two rules,** `scripts/declared_imports.py`: (1) every third-party import in the trees resolves to a distribution named in `pyproject.toml`; (2) one CI runs (at module level, `if TYPE_CHECKING` included because mypy reads it, or anywhere in a test file) is named in `[project]` dependencies or the dev group. An import name maps to its distribution through a seven-row table (the longest dotted prefix), otherwise its top-level name in PEP 503 form. A tracked file's stem is first-party. *Ruled out:* `importlib.metadata.packages_distributions()` (it reads what is installed, so the main checkout, which has every extra, and CI, which has none, would get different answers); walking `uv.lock`'s graph from the dev roots (markers, more code, the same answer); `packaging` to parse requirement names (the checker would then import a package nothing names).
- **D4 - pytest runs it,** `tests/test_declared_imports.py`; no seventeenth `make ci` step. *Ruled out:* a step of its own (the Makefile, `ci.yml`, the gate self-test and CLAUDE.md's count change for a check the pytest step already runs).
- **D5 - scope: the module-size trees and the root `conftest.py`.** `infra/`, `probes/` and `codeql/` stay out: CI neither imports nor runs them. An empty file list raises, never passes.
- **D6 - imports made through `importlib` are not seen** (`kernel/llm_openai.py` resolves the SDK at call time). Stated limit; the test that builds the client is what fails in CI when the SDK is missing, as it did here.
- **D7 - the golden is rewritten by its own writer** (one line). Its recorded command keeps `LITELLM_LOCAL_MODEL_COST_MAP=True`, harmless with LiteLLM gone; changing it would move a golden byte for no behaviour.
- **D8 - the deliberator image keeps `--no-install-package litellm`:** measured harmless with LiteLLM absent from the lock, and it keeps S254's `tests/test_dspy_images.py` unchanged (whose docstring cites `DLIB-DEP-03`; the clause is `DEP-LLM` for external model calls and fail-open behaviour, its row gray, and holds no exclusion: a citation older than this sprint, left as it is); a later DSPy that brought LiteLLM back would still find it excluded.
- **D9 - `0.138.01`, a fix; no law cycle** (no `contracts/` change, no agent guarantee). **Deploy on the operator's word:** every image changes (the `runtime` extra every image installs carries `celery` 5.7.0, which `kernel/__init__.py` imports at every agent's start), so an image-only retag of the 16 apps and both jobs, outside 22:30 to 23:40 UTC. F2: the first scheduled run on `s306` reaches ACCEPTANCE PASS, and the first debated order fails none open with the three `system_prompt_hash` unchanged and the recipe hash `main`'s.

**Amendment 1 (2026-12-09 19:45 AEDT).** Codex stopped at S306's law gate, as the spec's two-tier rule asks: the spec gave the deliberator image's exclusions to `DLIB-DEP-03`, and the locked clause says *"`DEP-LLM` for external model calls and fail-open behaviour"*. The spec now gives them to `agents/deliberator/Dockerfile` and S254's tests (law-cycle answer, element map, Handover step 1). No law, test or production byte changes; the law-cycle answer stays No. *Ruled out:* editing the locked law to state the exclusions (a law cycle for a fix sprint) and re-citing `tests/test_dspy_images.py`'s docstring here (an existing test the sprint must not change).

## DL-343 - Dependabot reads a dependency graph frozen at `5d53fe8a`: 30 filelock alerts are open though `main` is on 4.3.3, and each one's update job ends red - status: MEASURED and DECIDED (planner, delegated, 2026-12-09); the operator, 2026-12-09: *"look into it"*

**Why.** From 2026-12-06 20:35 to 2026-12-08 13:37 UTC, 25 `Dependabot Updates` runs named `uv in /. for filelock` ended in failure on `main`; `main`'s own CI stayed green.

**Measured, 2026-12-09 (GitHub API, read-only).**

- *What the job did.* Each run starts within seconds of a new Dependabot alert, reads the real `uv.lock`, logs `Checking if filelock 4.3.3 needs updating` then `no security update needed as filelock is no longer vulnerable`, and records the error `security_update_not_needed`; GitHub shows that as a failed run. Nothing was wrong in the repo.
- *Why the alerts open.* GitHub's dependency graph for `main` (`/dependency-graph/sbom`) still lists `filelock 4.2.4` and `trading-agents 0.133.2`: the `uv.lock` of `5d53fe8a` (Dependabot's #96, 2026-12-02). Its own compare of `3d9cac30^...3d9cac30` shows `filelock 4.2.4` removed, `4.3.3` added, so it can read the file; the default branch's snapshot was simply never refreshed. The 30 open alerts (49 to 78) are the 2026-12-04 batch (CVE-2026-144333 to 144405, patched in 4.3.0, which `3d9cac30` fixed with 4.3.3), opened one by one from 2026-12-06 against the stale 4.2.4. Of the batch's 31 advisories the 31st affects only `= 4.2.12`, so it never matches: the batch is fully alerted and the red runs from it have stopped.
- *Why the snapshot is stale.* The `Dependency Graph` job (`Configured Graph Update: uv in /.`) ran on the planner's own pushes until 2026-10-09 (`d01b71b3`, `b3f1ee1f`, `fec365a1`, `228e16c1`); since then only when a Dependabot PR merged (`ec8500fd` 11-12, `5c54689a` 11-14, `5d53fe8a` 12-02), although every sprint since has changed `uv.lock`; S305's `25b762a5` started none. The trigger is GitHub's and could not be measured from outside; tags at the commit and the push credential were ruled out (both the same before and after 10-09).

**Decided.**

- **D1 - no change to the repo.** `make ci`'s dependency audit reads `uv.lock` itself on every push and is the gate; it is clean on `25b762a5`. Dependabot's alerts are a second signal, and between Dependabot merges they judge a stale lock: a package moved since then can be missed or mis-alerted.
- **D2 - the 30 alerts close by themselves.** The next Dependabot merge refreshes the snapshot, and GitHub should then mark them `fixed`; read that on the next merge. A standing condition in STATE until then.
- *Ruled out:* dismissing the 30 as `inaccurate` (they were accurate until `3d9cac30`, and `fixed` is the true state; a dismissal also hides the stale graph); submitting our own snapshot through the dependency-submission API (it adds a manifest beside Dependabot's stale one rather than replacing it, so the 4.2.4 alerts stay); merging the open `arch 8.0.0 -> 9.0.0` PR (#98) just to refresh the graph (a major bump is its own decision); re-running the last graph run (it re-reads `5d53fe8a`).

## DL-342 - the debate packet states what every source-owned key means: the 75 keys of the analyst, the scanner and Finnhub, each meaning pinned to the code that computes it - status: MEASURED and DECIDED (planner, delegated, 2026-12-08); the operator, 2026-12-08: *"go ahead"* (to prototyping and speccing work-queue 97 (c) for Codex); specced as [S305](sprints/sprint-305-the-debate-packet-states-what-every-source-owned-key-means.md); work-queue 97 (c); builds DL-250 amendment 2

**Why.** DL-250 amendment 2 decided that no debate role gets the internet and every term is defined in the prompt; work-queue 97 (c) is that glossary. DL-186 measured the traps it fixes: `pe=30` is a 0-100 sub-score, not the ratio; two different metrics are both called `relative_strength`; `_pct` keys come on different scales; the contrarian bands are unstated. The packet's maps say `source-owned-units-scope-unknown{…}` (`agents/deliberator/context_values.py`, read 2026-12-08). S303 (DL-340) put the remaining computed facts in, each unit in its label, and left the meanings to this.

**Measured, 2026-12-08 (live graph, read-only, no LLM call; kit OneDrive `wq97c-2026-12-08/`).**

- *The keys.* The 49 stored packets (2026-08-07 to 2026-12-07) show 75 (owner, key) pairs: the analyst's `quant_metrics` 59, the scanner's candidate `metrics` and verdict `features` the same 5, the provider's `fundamentals` 11 (Finnhub fields, passed through unchanged). 74 distinct names: `relative_strength` is both the analyst's (ticker minus benchmark, in percentage points) and the scanner's (the ticker's own return, a fraction).
- *Three scales under `_pct`.* `atr_pct`, `sma_distance_pct`, `ema_spread_pct` and `nw_deviation_pct` are percent points (3.5 means 3.5 %); `favorable_excursion_pct` is a fraction (0.047 means 4.7 %).
- *Four scores read a value the packet does not show:* `stochastic_k_score` (%D), `macd_histogram_score` (the MACD line), `obv_score` (OBV's signal line) and `geometric_pattern_score` (the pattern's name).
- *What it costs.* MSFT (`pm-run-4d2e8db1c6db4b1f84a088780fd47086`), re-rendered by the prototype: 14,383 → 25,503 characters, 4,745 → 7,715 tokens (+2,970, `o200k_base`, an estimate for `gpt-5.5`); 74 keys glossed, none without a meaning; every stored line byte-identical but the boundary line and the owner marks. A debate makes 5 calls (judge, two rounds of two debaters); MSFT's spent 31,841 uncached input tokens, 11,776 cached and 25,802 output, so about +15,000 input tokens a debated order, part of it cached in round 2 *[estimated]*. About one order is debated a weekday night.

**Decided (technical, delegated).**

- **D1 - the glossary is data in the deliberator, copied from the producers' code, and every statement is pinned by a test that reads that code (`DLIB-NEV-09`).** Five modules (`glossary`, `glossary_analyst`, `glossary_bands`, `glossary_sources`, `glossary_technical`); the tests import the analyst, scanner and provider, which tests may. *Ruled out:* importing the producers' tables at run time (agents never import agents); a glossary in `contracts/` (a fidelity decision path, `scripts/replay_fidelity_git.py::DECISION_PATHS`, and the meanings are the reader's); each producer publishing its meanings on the bus (a contract change in three agents to carry text).
- **D2 - each map names its owner: `analyst-owned{`, `scanner-owned{`, `finnhub-owned{`,** replacing `source-owned-units-scope-unknown{`, which would now be false; the boundary line says where the meanings are. The provider's map is Finnhub's, because the provider passes the vendor's fields through unchanged. *Ruled out:* `provider-owned` (the provider defines none of them).
- **D3 - one block after the past fills and before the score arithmetic,** which stays last: a header, then one line `owner.key: meaning` for each key the packet shows, owners in the order analyst, scanner, Finnhub, keys A to Z; a key shown with no meaning gets *"no meaning recorded; its units and scope are unknown."* *Ruled out:* the glossary in the role system prompts, which would be cached (the three system prompts are hashed, compiled artefacts and their `system_prompt_hash` would move; the keys shown vary by order); a meaning beside each value inside the maps (the maps stop being the producers' own, and the scanner's two maps repeat keys); all 75 keys every time (it defines keys the packet does not show).
- **D4 - only the four lines that carry a map are read,** so a headline, which is a vendor's text, cannot add a key.
- **D5 - stated: each band's cut-points and scores and each unit, which are code constants; not stated: the tunable periods** (`AnalystSettings`, which tuning can move without a code change, so the sentence would go stale unseen). The four pillar keys point at the score arithmetic, which states them with the run's own weights.
- **D6 - the live key set is pinned:** `tests/fixtures/glossary_live_keys.json` holds the 75 measured pairs, and a test asserts the glossary defines exactly those. A key a producer adds later renders with the no-meaning line until it is defined.
- **D7 - the recipe test reads import statements, not attributes.** Found by break B10: dropping `glossary_technical` from `PROMPT_MODULES` stayed green, because the old walk followed only functions and classes and a module that exports only data was invisible to it. Reading imports leaves the same difference as before, exactly `kernel.deliberation_verdicts` and `kernel.llm` (measured).
- **D8 - law cycle: `DLIB-OUT-11` added and proven; deliberator law v1.21, 37 / 68 → 38 / 69.** `0.138.00`, a feat.
- **D9 - the deploy is the operator's word.** An image-only retag; the packet grows by about 3,000 tokens (measured above); S291's F2 (3 of 5) reads on, as it did across S303.

**A finding, not a defect.** S255's arithmetic line says each `_score` is *"a 0-100 band score in which 50 is neutral"*. That is the analyst's signal-selection zero (pinned by `tests/test_score_arithmetic_pins.py::test_band_neutral_constants_and_zero_signal_contribution_are_fifty`), but not every band has a 50: `obv_score` is 70 or 35, `golden_cross_score` 75 or 25, and `geometric_pattern_score` is continuous. The glossary states each band, so a reader can now see that `obv_score=35` is a mild negative. Nothing changed.

**Proof, on the prototype (`../proto-s305`, local branch `proto-s305`, never pushed; `09fa4b1c` on `main` `c143e111`):** red on the unchanged code 3 failed, 17 passed, 6 collection errors; green 52 passed; 13 / 13 breaks red; `make ci` exit 0, all 16 steps (5,665 passed, 100.00 %). Details in S305's *Closeout of the planner's prototype*.

**Amendment 1, 2026-12-08 — the deploy is given in advance (the operator, after Codex started: *"and yes deploy"*).** D9 is answered before the build: once the handback is merged GATE PROVEN and F1 passes, the planner deploys without asking again, the whole fleet as `/deploy-fleet` does (images from `v0.138.00`, an image-only retag of the 16 apps, `dispatcher-cron` and `status-cron` to `s305`, a `DeployRecord`), outside the night's window (22:30 to 23:40 UTC, when the run goes and, with S304, the fleet sleeps). It does not hold if anything before it fails: a returned handback, a red gate, an F1 that differs from the prototype's render. *Ruled out:* retagging the deliberator alone (it would split the fleet's images across three tags, `s303`, `s304` and `s305`, for a change that touches one agent; a uniform tag is what `/check-fleet` reads as current). Consequence, as DL-340 amendment 1: S291's F2 (3 of 5) reads on `s305` packets, and a ruling that moves cannot be assigned to S291 or to the glossary.

## DL-341 - the fleet's stop and start are labelled `application/json`: on the sleep's first night ARM refused all 16 stops 415 - status: MEASURED and DECIDED (planner, delegated, 2026-12-08); specced as [S304](sprints/sprint-304-the-fleets-stop-and-start-are-labelled-json.md); work-queue 131 (a); fixes DL-338

**What happened.** S302 (DL-338) taught the dispatcher's fires to stop the 16 apps once the night's run has its `Snapshot` and start them from 23:30 UTC. Its first weekday night, `sched-2026-12-07` (the job on `s303`): the run went normally (`DeliberationRun` 22:46 UTC, one debate, 0 failed open), and the fires of 22:50, 23:00, 23:10 and 23:20 each asked all 16 apps to stop and printed `error fleet stop: 0 stopped, 0 already, 0 busy, 16 failed (415)`; four `DispatchFire`s carry `fleet_failed` 16, `fleet_error` `415`, and four `fleet_sleep` `Fault`s say *"fleet stop failed on 16 apps: 415"*. From 23:30 the fires read 16 apps already running. Nothing else changed (`DSP-FAIL-07` held). **S302's F2 is verified failing.**

**Measured, 2026-12-08 (the planner's own ARM token; kit OneDrive `wq131b-2026-12-08/`).** `fleet_arm`'s POST carries `data=b""` and no `Content-Type`; urllib's `AbstractHTTPHandler.do_request_` labels any body without one `application/x-www-form-urlencoded`. To the running `reporter`'s `start`: that request 415; the same labelled `application/json` 202 (a no-op on a running app; `Running`, `Succeeded` after). A GET labelled JSON 200. A missing app 404 for every label (ARM finds the app before it reads the body). `ArmFleet` itself, its identity call answered with the planner's token: `main` raises `FleetCallError: 415`, the prototype returns `True`. S302's probe (2026-12-05) drove stop and start with `az rest`, which labels JSON; the tests' fake opener receives the `Request` before urllib's handler adds the label. So neither could see it.

**Decided (technical, delegated).**

- **D1 - every ARM call is labelled `application/json`; the POST body stays empty** (the measured 202). One constant and one header in `ArmFleet._call`. *Ruled out:* no body at all (`data=None`), not measured against ARM (finding out stops a real app) and it changes S302's pinned `request.data == b""`; labelling the POSTs only (two header sets, and the labelled GET measured 200).
- **D2 - the test reads the label through urllib's own HTTPS handler** (`HTTPSHandler().https_request` with an `OpenerDirector` parent), the step that put the wrong one there; on `main` it reads `[None, form, form]`. *Ruled out:* asserting the header on the `Request` as built, alone (it reads `None` whether or not urllib would add a form label).
- **D3 - `DSP-SEC-05` names the label; dispatcher law v1.15, 69 / 72 unchanged; `0.137.01`, a fix.**
- **D4 - the deploy retags `dispatcher-cron` alone, on the operator's word;** F2 is the next weekday night: 16 stopped after the `Snapshot`, 16 started at 23:30, no `fleet_sleep` `Fault`. 🪤 The start POST has never run live (every app was running at every start fire), so F2 is its first call. Rollback to `s303` must not happen while the fleet is stopped: the old image cannot start it.
- **D5 - the planner's rule from here on: an external API is probed through the code's own request** (or the code itself, as kit `f1_arm.py` does), never only through a CLI that builds its own.

## DL-340 - the debate packet states what is computed before the debate and was withheld: the run's broker book, the batch, the ticker's past fills, the order's ATR and position identity, the VIX reading's status and the earnings horizon - status: MEASURED and DECIDED (planner, delegated, 2026-12-06); the operator, 2026-12-06: *"yes"* (to packaging work-queue 98 with 97 (c) for Codex); specced as [S303](sprints/sprint-303-the-debate-packet-states-the-book-the-batch-and-the-tickers-past-trades.md); work-queue 98; builds DL-250 amendments 3 and 4

**Why.** DL-250 amendment 3 (the operator, 2026-09-30: *"Whatever can be calculated about a trade should be given to deliberators. ALL OF IT"*) found facts computed before every debate and never shown; amendment 4 decided that all of them go in now except the barrier forecast (work-queue 99). DL-264 amendment 7 named them step 2's second piece, after the score arithmetic (S255). The packet itself still says *"this packet contains no holdings, open positions, sibling orders, or dual-class exposure facts"* (`agents/deliberator/context.py`, read 2026-12-06).

**Measured, 2026-12-06 (live graph, read-only, no LLM call; kit OneDrive `wq98-2026-12-06/`).**

- *The packet today.* 48 debates store their packet: 8,271 to 11,291 characters, median 10,714. 65 of 131 `DeliberationRun`s hold a real debate (2026-08-07 to 2026-12-04), 303 debated orders.
- *The book the PM weighs.* The poll path builds the PM's portfolio from `run_snapshot(graph, <the market run's run_id>)` (`agents/portfolio_manager/poll.py`, `graph_portfolio.py`, `run_snapshot.py`, read). Each weekday night holds one `BrokerPositionSnapshot` under `sched-<date>` at about 22:30 UTC, before the PM's run at about 22:40, and one under the `pm-run-…` id written by execution after the debate (2026-12-01 to 12-04: four of each, `account_status` fresh, 40 or 41 holdings).
- *The batch.* Per debated run: 1 to 18 orders approved (median 2), 0 to 44 rejected (median 28); 1,654 of 1,727 rejections are `hold_recommendation`, then `sector_name_count` 34, `below_min_quantity` 20, `sizing` 18, `insufficient_cash` 1.
- *One book per market run.* 286 snapshots; no `sched-…` run holds more than one (one `pm-run-…` id holds 28; two carry no `run_id`).
- *Past fills.* 285 of 303 debated orders had earlier fills in the same ticker (median 3, at most 13), 237 with a realised P&L. 🪤 `Fill.status` is not the fill's state: it reads `pending` on all 204 rows whose `broker_status` is `filled` (the 4 rows reading `filled` carry no `broker_status`); 88 of those 204 carry no `submitted_at` (every stop exit), so the only time every filled row carries is `broker_status_refreshed_at`, when the graph recorded the fill.
- *What it looks like.* EMR on `sched-2026-12-02`, the one order debated on `s291` so far: bought 2026-10-02 at $160.49, stopped out 2026-11-20 at $152.69 (−$46.80), and bought again that night; the debate was told none of it. EMR rendered by the prototype: 10,199 → 12,981 characters, now stating the buy, the stop-out and its −46.80 usd. ACN on `sched-2026-12-04`: 11,291 → 13,924. In both every stored line is byte-identical but the boundary line.
- *The cost of the two reads.* 286 snapshots (742,359 bytes of properties) in 0.35 s and 423 fills (442,446 bytes) in 0.19 s; the whole ACN packet built in 2.14 s from a laptop. The PM's own `run_snapshot` reads every snapshot the same way.

**Decided (technical, delegated).**

- **D1 - work-queue 98 is its own sprint; 97 (c), the glossary, follows as S304.** The new facts are rendered by the deliberator, which names each unit in its own label; the glossary defines the 73 keys other agents own, and each definition needs a test pinning it to the code that computes it (`DLIB-NEV-09`). *Ruled out:* one sprint for both (twice the review surface, and the glossary's pins are a different kind of work).
- **D2 - the deliberator only; no `contracts/` or PM change.** The book is the latest `BrokerPositionSnapshot` whose `run_id` is the market run's, the same rule the PM's `run_snapshot` applies before it follows a resume. *Ruled out:* moving `run_snapshot` into `contracts/` (`contracts/` and the PM are fidelity decision paths, `scripts/replay_fidelity_git.py::DECISION_PATHS`, for no behaviour gained); following resume hops (a resumed run's book then reads *unavailable*, which is true and rare *[assumed, not measured]*).
- **D3 - a past fill is a `Fill` whose `broker_status` is `filled`, with no `drop_reason`, recorded before the PM run** (`broker_status_refreshed_at` < `PMRun.created_at`); with no `created_at` on the PM run the line says the fills are unavailable. Live, the cutoff only matters to a replay of an old run, which must not see later fills. *Ruled out:* `Fill.status` (pending on 204 of 204 filled rows); `submitted_at` (absent on 88 of 204).
- **D4 - the new lines come after the regime lines and before the score arithmetic, which stays last;** the boundary line is replaced by one that names them. S255's tests pin the arithmetic as the packet's last lines and pass unchanged; only the frozen main-packet test and one boundary assertion are amended.
- **D5 - facts, each unit in its label; a meaning only where a contract states it.** The order's two fields carry their `OrderIntent` field descriptions, read from the contract at render time. No line says how the code uses a fact (*"the PM sized against this book"*), which `DLIB-NEV-09` would need pinned. *Ruled out:* a sentence per fact now (that is S304's glossary).
- **D6 - all of it, uncapped.** Every holding (40 to 41), every rejection by reason, every past fill (at most 13). About +2.6 KB a packet, roughly 650 input tokens a call *[assumed: 4 characters a token]*.
- **D7 - the barrier forecast stays out** (work-queue 99, `FORE-NEV-02`).
- **D8 - law cycle: `DLIB-OUT-10` added and proven; `DLIB-DEP-01`'s text names the two new reads; deliberator law v1.20, 36 / 67 → 37 / 68.** `0.137.00`, a feat.
- **D9 - the deploy is the operator's word, and it moves S291's F2.** An image-only retag; but the judge then reads a longer packet, so S291's open F2 (1 of 5 debated orders) reads on a different packet from its first order. Its criteria stay readable; whether rulings moved because of S291 or of this cannot then be told apart.

**Named residue (not built):** the meanings of the source-owned keys (S304, work-queue 97 (c)); risk figures for the order and the book (DL-264 step 2's third piece, unmeasured); the barrier forecast (work-queue 99); dual-class exposure (no reader yet).

**Proof, on the prototype (`../proto-s303`, local branch `proto-s303`, never pushed; `cb9b562b` on `main` `3d9cac30`):** red on the unchanged code 7 failed, 10 passed, 1 collection error; green 21 passed; 23 / 23 breaks red; `make ci` exit 0, all 16 steps (5,637 passed, 100.00 %); a dry run of Appendix B in `../ta-s303`: 0 of 10 blobs differ, 21 passed. Details in S303's *Closeout of the planner's prototype*.

**Found first:** the prototype's gate was red only at the dependency audit, 30 filelock advisories published 2026-12-04 that turned `main` red as well. They were fixed before this spec by `fix: filelock 4.3.3` (`3d9cac30`, `0.136.01`, GATE PROVEN, tag `v0.136.01`). The fix moves one package, and uv 0.13.13 (installed 2026-12-06 with the operator's leave, *"update uv if you wish"*) writes the lock byte for byte as the hand edit, so the old uv's re-resolving trap no longer applies on this machine.

**Amendment 1, 2026-12-07 — deployed; S291's F2 reads on (the operator: *"go ahead, deploy"*).** Asked with D9's cost stated and the planner's recommendation to deploy: S303 leaves the ratio line and the judge's instructions as they were, so S291's four F2 criteria stay readable on `s303` packets, and a debated order comes about one night in eight, so holding S303 for four more would cost weeks. Ruled out: holding the deploy until S291's F2 completes. Consequence, as D9 says: a ruling that moves on `s303` cannot be assigned to S291 or to this. The retag also carries S292's return record, so the fidelity count restarts at the first `sched-` run on `s303`.

## DL-339 - two OpenSSL QUIC CVEs in the DHI base are accepted for two weeks, not answered by changing the base image - status: DECIDED (planner, delegated, 2026-12-05); the operator, 2026-12-05: *"deploy"* (S302), then *"change base image if you need to"*

**Found.** The S302 image build, on the merge push (run 47484460280) and on the deploy's
`image_tag=s302` (run 47491599608), fails 15 of 15 at the Trivy step: `dhi.io/python:3.13`
ships OpenSSL `3.5.9-1~deb13u1+dhi2`, and CVE-2026-107494 (unbounded QUIC frame) and
CVE-2026-124709 (memory leak in QUIC), both HIGH, are fixed in `3.5.10-1~deb13u1`. S301's build
on 2026-12-04 was green, so the advisories are new; nothing S302 changed is in either finding.

**Decided.** Both IDs go into `.trivyignore` with `exp:2026-12-19`: on that date Trivy stops
ignoring them, and the gate is red again unless DHI has rebuilt on 3.5.10, at which point the
lines are deleted. The bug is in OpenSSL's QUIC stack only; no image serves or dials QUIC
(Python 3.13's `ssl` module exposes no QUIC, and nothing in `uv.lock` speaks HTTP/3), so the
vulnerable code is unreachable from the fleet. Every other HIGH/CRITICAL finding still fails the
build.

**Ruled out.**

- *Back to `python:3.13-slim` with `apt-get upgrade`:* R005 left it because its gate was red
  with about 22 HIGH/CRITICAL findings, most never fixable by us; 15 Dockerfiles and the image
  test (`tests/test_served_agent_images.py`, DHI required) would move for two unreachable DoS bugs.
- *DHI's Alpine variant:* musl breaks the manylinux wheels (R005).
- *Copying a patched libssl into the DHI runtime:* the package database would still say 3.5.9,
  so the scan would read one thing while the image held another.
- *Waiting for DHI:* S302's F2 needs the deploy before Monday 2026-12-07 22:00 UTC, and DHI's
  rebuild date is not ours to know.

**Amendment 1, 2026-12-09 (planner, delegated): a third ID, CVE-2026-136270 (glibc), accepted on
the same terms.** S306's merge push (`99fcfb3a`, run 48275350634) built the 15 images and failed
15 of 15 at Trivy on one finding, the same in each: `libc6` `2.41-12+deb13u5+dhi1` in
`dhi.io/python:3.13`, CVE-2026-136270, HIGH, fixed in `2.41-12+deb13u6` (Debian DSA-6693-1).
S305's build on 2026-12-08 was green, and S306 moved Python packages only, so nothing it changed is
in the finding. The bug: glibc does not strip `OUTPUT_CHARSET` from the environment of AT_SECURE
programs (setuid, setgid or file-capability), so a local user who runs one with a crafted value
may escalate.

- *Measured* on the `latest` images that run pushed (GHCR, read-only): all 15 share their first
  two layers, the base's (`c4d191e6…`, `174d2824…`; the second holds `libc.so.6` and its dpkg
  record). Every layer of the analyst's image, read entry by entry (5,695 entries, the base
  included), holds no setuid or setgid file and no `security.capability` attribute; its config
  runs `python -m agents.analyst.entrypoint` as user `65532`; it has no `sh`, `bash`, `dash`,
  `busybox`, `su` or `sudo`. Kit OneDrive `s306-2026-12-09/handback/setuid_scan_analyst_latest.txt`,
  `trivy_libc6_99fcfb3a.txt`. *[measured: the base for all 15; the app layers for 1 of 15]*
- *Decided:* the ID goes into `.trivyignore` with `exp:2026-12-19`, the pair's date, so one
  recheck reads all three; with no AT_SECURE program in the image there is nothing to escalate
  through. Delete the line once DHI ships glibc `deb13u6`. Every other HIGH/CRITICAL finding
  still fails the build.
- *Ruled out:* waiting for DHI. Nothing is due this time (S306's deploy waits on the operator's
  word), but every image build on `main` would stay red until DHI rebuilds, on a date not ours
  to know, so no deploy could follow any merge. The slim base and Alpine, for the reasons above.

**Amendment 2, 2026-12-09 (planner; the operator: *"CHORE is ok"*): a change to `.trivyignore`
builds the images.** Amendment 1's merge push (`49892779`) built nothing: `build-images.yml` runs
on a push to `main` only when a path it names changes, and it did not name `.trivyignore`, so the
image check S306's F1 owed was dispatched by hand (run 48287666237, 15 of 15). The file decides
every image's scan, and the recheck due by 2026-12-19 deletes lines from it, a change that proves
nothing unless the images are scanned again. The filter now names it, and
`tests/test_served_agent_images.py` fails if it stops naming it. The dashboard's deploy currency
reads the same list (`surfaces/dashboard/image_paths.py`, pinned to the workflow by a test), so
`.trivyignore` joins it as a file that builds but never runs in an image (no Dockerfile copies
it): editing it never calls the fleet behind. The workflow file itself counts as runtime, as
before, so this chore's own merge reads as a runtime change until the next deploy.

- *Ruled out:* dispatching by hand after each change (it depends on someone remembering, and
  this time it was caught only because a wait for a run that never came timed out); building on
  every push to `main` (a docs commit would rebuild and push all 15 images).

**Amendment 3, 2026-12-12 (planner): CLOSED, all three lines deleted a week before they expired.** DHI's
catalogue moved OpenSSL to `3.5.10-1~deb13u1` on 2026-12-08 and glibc to `2.41-12+deb13u6` on
2026-12-09 (`docker-hardened-images/catalog`, read-only), and its Python 3.13 image changed again on
2026-12-12. Proof, on the branch before the merge: a dispatched build with the three lines gone
resolved `dhi.io/python:3.13` at `c869d1b2…` and passed Trivy on 15 of 15 images (run 48967194446);
GATE PROVEN `70040989`, fast-forwarded to `main`. `.trivyignore` accepts nothing again. The fleet's
own images (`s306a`) still carry the old base until the next deploy; both findings were unreachable
there for the reasons above.

## DL-338 - the fleet sleeps once the night's run is done: the dispatcher's fires stop its apps after the run's `Snapshot` and start them again from 23:30 UTC - status: MEASURED and DECIDED (planner, delegated, 2026-12-05); the operator's idea in DL-294 (*"wind the fleet down when the run completes"*), asked for as a spec 2026-12-05 (*"write the 131 (a) spec"*); specced as [S302](sprints/sprint-302-the-fleet-sleeps-once-the-nights-run-is-done.md); work-queue 131 (a)

**Why.** DL-294 cut the wake window to one hour for its cost and ruled out winding the fleet down when the run completes only because it needs code: a stopped app ignores its next window ([DL-219](design-log-archive/INDEX.md)), so something must start it again. Work-queue 131 (a) is that code.

**Measured, 2026-12-05 (kit OneDrive `wq131a-2026-12-05/`).**

- *When a run is done.* On the four weekday nights 2026-12-01 to 12-04 the run's last write (the second `MonitorRun`) lands 22:40:26 to 22:48:28 UTC and the brief is stamped at the 22:50 fire (22:50:21 to 22:50:36); after it the graph holds only the master's hourly `FleetPreflight` (23:00:51 to 23:01:11), on 12-03 nine re-activations at 23:01, and the master's `Session` ending at the scale-in, 23:34:40 to 23:34:55 (read on the live graph, every string timestamp of every node). The `Snapshot` is the chain's last stage (`orchestration/batch_chain.py`, `CHAIN`, read). *[measured]*
- *What the tail costs.* Container Apps cost the resource group A$14.73 from 2026-11-04 to 12-04 (Cost Management, by meter): vCPU idle A$3.36 (591,438 s), memory idle A$6.73 (1,184,030 GiB-s), vCPU active A$3.75, memory active A$0.89. 16 apps of 0.5 vCPU and 1 GiB from the run's end at about 22:50 to the scale-in at about 23:34 is 21,120 vCPU-s a night of about 31,620, so about two thirds of the bill, about A$8 to A$10 a month. *[measured for the bill; the share assumed proportional to vCPU-seconds]*
- *How stop and start behave.* On two probe apps in a throwaway environment (public sample image, a cron window like the fleet's; created, measured and deleted 01:16 to 01:40 UTC, 0 probe resources left): `POST .../containerApps/<app>/stop?api-version=2024-03-01` answers 202 and the app reads `Stopped` within 2 s at 0 replicas; its system log has one Warning, `ScaledObjectDeleted`, already benign to the sensor (`BENIGN_WARNINGS`), and no exit row. A start answers 202; inside an open window the app has a replica in about 22 s (as DL-219 recorded); **outside the window it still gets one replica, which scales in after about six minutes** (01:28:17 to 01:34:11). A stop or start sent while another operation on the app is running answers **409 `ContainerAppOperationInProgress`**, and the app stays as it was until a later call. A second stop on a stopped app answers 202. *[measured]*
- *The one time the fleet was started after its window* (DL-219, 2026-09-25 00:38 UTC) left only the master's boot in the graph: a `FleetPreflight`, a `Session`, 24 `AgentInstance` and their grants; no run stage, no order, no `Flag`. *[measured, on the live graph]*
- *The job already has an identity* that reads the log workspace without an SDK (`orchestration/container_logs.py`, DL-301), and a full `up` keeps it (`Enable-ContainerSensor`). The ARM actions exist: `microsoft.app/containerapps/read`, `.../start/action`, `.../stop/action` (`az provider operation show`). *[measured]*
- *A stderr line alone is no alarm:* the sensor reads a replica's stderr only to explain a platform event (`orchestration/container_lines.py`, read). So a failed stop or start must leave a `Fault` to be seen. *[measured, read]*

**Decided (technical, delegated).**

- **D1 - the dispatcher's own fires do it.** Each fire already reads the run's chain for the brief and has an identity; after its dispatch and before its record it stops or starts the fleet. *Ruled out:* the master stopping the fleet and itself (nothing would be left to start it); a new job (a second identity, schedule and deploy path for twenty lines of decision); replacing the cron scaler with a queue scaler (the agents pull from the graph, so a queue says nothing about their work).
- **D2 - stop once the day is done, from the 22:00 tick to before 23:30; start at every other fire.** Done = no session that day, or the run's chain reaches its `Snapshot`. The master is stopped last and started first. *Ruled out:* the brief's stamp as the signal (a Telegram outage would keep the fleet awake for a reason unrelated to the run); stopping a held or unfinished run's fleet (it might still run); an operator's *Skip today* as done (rare, and a later fire cannot tell it from a skip before the window; named residue).
- **D3 - start the same night, from the 23:30 fire, not at the next night's 22:00.** The fleet is never left stopped into the day, so a deploy, `/check-fleet`, a test run and `/resume-run` see it as before; and the 23:40, 23:50 and next 22:00 to 22:20 fires retry a start that failed, before the 22:30 run. Cost: one replica per app for about six minutes, 2,880 vCPU-s against 21,120 saved. *Ruled out:* starting at 22:00 the next night (the fleet stopped all day, and a failed start has three fires before the run instead of seven); starting each agent at 22:30 (a failed start stalls a placed run).
- **D4 - read before acting; 409 and in-between states are busy.** Each app's `runningStatus` is read; only a `Running` app is stopped and only a `Stopped` app started; anything else, or a 409, is left for the next fire and is not a failure.
- **D5 - one custom role, `trading-agents-fleet-sleep`, on the resource group:** `Microsoft.App/containerApps/read`, `start/action`, `stop/action`, assigned to the job's existing system-assigned identity. *Ruled out:* Contributor (it can change images and secrets); one assignment per app (sixteen to keep in step with `$AGENTS`); listing the apps from ARM (it would act on any app in the group, a probe or a future dashboard). The app list is the job's `FLEET_SLEEP_APPS`, the master and every app of `$AGENTS`, set by the deploy.
- **D6 - fail only into the line and one `Fault`.** Every app is tried; the first failure's word is kept; a fire with a failure writes one `fleet_sleep` `Fault` and prints its line on stderr; the fire's placement, exit code, record and sensor are unchanged. A graph that cannot be read means the day is not done, so a broken graph can wake the fleet but never put it to sleep.
- **D7 - the record says what it did.** `DispatchFire` gains `fleet_action`, `fleet_changed`, `fleet_busy`, `fleet_failed` and `fleet_error` (vocabulary); a fire that made no call adds nothing, so every existing record and test stands.
- **D8 - stdlib, like the sensor.** `orchestration/fleet_arm.py` copies the sensor's token fetch rather than sharing it. *Ruled out:* a shared identity helper (touches the sensor's module and its tests for fifteen lines).
- **D9 - `0.136.00`, a feat.** New package behaviour on the dispatcher's image; full cycle.

**Named residue (not built):** an operator's *Skip today* does not count as done (D2); `infra/status.ps1` and the dashboard read a stopped app as *stopped*, with no word that the sleep stopped it; a pause still needs the dispatcher switched to Manual first, or its next fire starts the apps (`docs/deployment.md`).

**Proof, on the prototype (`../proto-s302`, local branch `proto-s302`, never pushed):** see S302's *Closeout of the planner's prototype*.

## DL-337 - the operator's `/status` is fired by its own job, `status-cron`, every five minutes all day, and every deploy path keeps it - status: MEASURED and DECIDED (planner, delegated; the cadence the operator's, 2026-12-04, DL-336 amendment 1); specced as [S301](sprints/sprint-301-the-operators-status-is-answered-within-five-minutes.md); work-queue 120 (b)

**Why.** S300 (`0.135.00`) built the status reader, `scripts/answer_status.py` in the dispatcher's image, but nothing runs it: the only scheduled job, `dispatcher-cron`, fires on weekday nights for the run. DL-336 D7 left the job to this sprint.

**Measured, 2026-12-04 (kit OneDrive `wq120b-2026-12-04/s301/`).**

- *Azure takes the cron.* A throwaway job `probe-cron-s301` (public sample image, 0.25 vCPU) created with `2-59/5 * * * *` read back `Succeeded` with that expression, fired at 04:57:00 and 05:02:00 UTC (18 and 25 s each, both `Succeeded`), and was deleted at 05:02:49 (`probe_cron_create.txt`, `probe_cron_executions.txt`). *[measured]*
- *The cost* is DL-336 amendment 1's: `dispatcher-cron` A$0.17 in November for about 250 fires at 0.5 vCPU and 1 GiB; about 8,640 status fires a month at the same size, about A$6. *[measured for the dispatcher; assumed for the status job until F2 reads its own meter]*
- *The tunables pack is a replay decision path.* `scripts/replay_fidelity_git.py` lists `orchestration/packs/trading_tunables.json` in `DECISION_PATHS` and compares by `git diff --name-only`, so any edit to that file marks every replayed session deployed before it unclean, though no decision changed (read). *[measured, read]*
- *The env guard refuses a target that does not exist yet.* `Get-LiveJobEnvNames` returns `@()` for an absent job; passed through a `[string[]]` parameter that becomes `$null`, and `$null | Where-Object { ... }` yields one item, so `Assert-EnvPreserved` reports `would DROP:` with an empty name and `up` refuses (pwsh 7, run: `dropped count: 1`; with `$_ -and` in the filter: `0`). Every app and the dispatcher job exist today, so it has never fired; the first full `up` before `status-cron` existed would have refused. *[measured]*
- *Postgres roles are table-level grants* (`scripts/pg_role_plan.py`, read): the dispatcher's role may write `StatusRequest` and `Fault` as it writes every label. *[measured, read]*
- *A status fire that exits 1 is a container alarm.* The sensor classes a platform `Error` row with a non-zero exit code as `exit-error` and tells the night's untold alarms in one grouped message at the next dispatcher fire (`orchestration/container_events.py`, `container_alarm_text.py`, read). *[measured, read]*

**Decided (technical, delegated).**

- **D1 - one job on the dispatcher's image.** `status-cron`, command `python scripts/answer_status.py`, 0.5 vCPU and 1 GiB (the dispatcher's size, the size the cost was measured at). *Ruled out:* a new image (the script and its imports are already in the dispatcher's, S300's E6); folding status into `dispatcher-cron` (its cron is weekday nights only, and its fire listens on the bot).
- **D2 - the cron is a script constant, `$STATUS_CRON = "2-59/5 * * * *"`.** *Ruled out:* the tunables pack beside `dispatcher.cron` (replay fidelity, above); a script parameter (a parameter default is what once reverted the dispatcher's live cron).
- **D3 - one at a time.** One replica, no retry, at most 240 s a fire, so a fire has ended before the next one's tick and two never read the bot at once (a second reader gets 409). *Ruled out:* retries (a refused send is answered by the next fire, DSP-IDM-05).
- **D4 - the graph and the bot only.** The dispatcher's Postgres DSN and the two Telegram secrets; no Service Bus, no managed identity, no workspace id. *Ruled out:* a role of its own (a new Postgres role and Key Vault secret for a reader that writes two labels).
- **D5 - every path that keeps the dispatcher job keeps this one.** `up` (after the dispatcher job, state read back from the job), `vocabulary` (fails if the status job's fails), `postgres-flip`, the env guard, `down`; and a new action `status-job` that creates or updates it alone, because a full `up` reverts live-only settings. *Ruled out:* `servicebus-flip` and `sensor` (the job holds neither).
- **D6 - the env guard reads an absent target as holding no keys** (`$_ -and` in its filter). A fix the sprint needs, folded in (fixes before features).
- **D7 - no version bump.** The change ships no package behaviour: the deploy script, the dispatcher's law and rollups, two skills and the deployment doc (S271, a deploy-script sprint, took none). Full cycle all the same: the script changes production.
- **D8 - a failing fire is an alarm, accepted.** One grouped message a night at most, and it is how a rotated DSN or a broken image would be heard. *Named residue:* a slow Telegram hour turns into a night alarm; F2 counts how often.

**Named residue (not built):** `infra/status.ps1`, the dashboard's image-currency check (`surfaces/dashboard/settings.py`) and the credential audit (`scripts/cred_audit_plan.py`) each name one job and do not see `status-cron`.

**Proof, on the prototype (`../ta-s301-proto`, local `proto-s301`):** see S301's *Closeout of the planner's prototype*.

## DL-336 - the operator's `/status` from the phone is answered once, to their chat only, with the newest scheduled run's brief as it reads now; what fires the reader is a second sprint - status: MEASURED and DECIDED (planner, delegated, 2026-12-04); the operator, 2026-12-04: *"yes"* (to speccing a read-only `/status` for Codex); specced as [S300](sprints/sprint-300-the-operators-status-is-answered-with-the-latest-brief.md); work-queue 120 (b), the first step of work-queue 83's E19.2

**Why.** The fleet reads Telegram in one case only: a held run's two buttons, read by the dispatcher in the nightly window (DSP-TRG-05). Between briefs the operator has no way to ask what the fleet did; the plan's E19.2 (*safe two-way commands*) starts here, with the one command that changes nothing.

**Measured, 2026-12-04 (kit OneDrive `wq120b-2026-12-04/`).**

- *A typed message waits.* On the test bot the operator typed `/status` at 12:14:15 AEDT (01:14:15 UTC); `probe_message_lifetime.py` read the queue without an offset at 5, 15, 30 and 60 minutes and found it each time (the probe stopped at 60) (`probe_message_lifetime.txt`). A button press is gone in about 2.5 to 4 minutes (DL-331), so a reader every few minutes loses no typed ask. *[measured]*
- *Telegram was slow that hour:* one `getMe` took 18 s and the probe's first run died on a 20 s read timeout (`probe_message_lifetime_run1_timeout.txt`); the client's own timeout is 10 s, so a slow read is a refused read, a Fault, and the next fire. *[measured]*
- *The reply already exists.* `orchestration.daily_brief.preview_brief` composes a run's brief and sends and writes nothing; on the live graph for `sched-2026-12-03` it returns the full brief, verdict to needs-you (`preview_brief_sched-2026-12-03.txt`). *[measured]*
- *The scorecard counts `CommandAudit`, `RunRequest`, `RunHoldAnswer`, `Escalation` and `DeployRecord` as a human's hand* (`surfaces/queries/scorecard_actions.py`, `PLACED_LABELS`, read). A `/status` recorded as `CommandAudit` would stop the unattended clock for reading. *[measured, read]*
- *Who reads the bot today.* Only a dispatcher fire whose run is held: `poll_answers` at the fire's start and the listener until 30 s before the next tick, 22:00 to 23:59 UTC (`scheduled_dispatch_human.py`, `hold_listener.py`, read whole). An overlapping `getUpdates` ends the older one with 409 (S296). The listener confirms past any update that is not an answer. *[measured, read]*
- *Nothing in the code checks who pressed.* `parse_answer` reads a callback's data and never its chat; a typed command from anyone can reach the bot, so the reader must check the chat. *[measured, read]*
- *A Fault raised inside an `except` carries the first exception's text* through Python's implicit chaining into its traceback: the prototype's first fault for a raising port held the URL, token included. *[measured, on the prototype]*

**Decided (technical, delegated).**

- **D1 - the reply is the brief.** The newest scheduled run's brief as `preview_brief` composes it at the ask, after one line naming the run and whether its brief went out. *Ruled out:* a new status summary (a second wording of the same facts); live broker equity (a broker call from the dispatcher, which `DSP-NEV-02` forbids).
- **D2 - one command, read-only.** `/status` alone, any case, `@` and a bot's name allowed; the operator's other text gets one help line. *Ruled out this sprint:* pause and resume (they change a trading night: their own sprint, with a confirm step, per E19.2); free text to the operator agent (an LLM on the phone path).
- **D3 - the operator only, by chat.** An ask is a private message whose chat id is the configured `TELEGRAM_CHAT_ID`; the reply goes to that configured id through the port, never to an id an update names; everything else is ignored, never answered, its text never printed or stored. *Ruled out:* replying to the asker's chat (a stranger's `/status` would get the brief, amounts included).
- **D4 - stay off a listening dispatcher.** A status fire makes no call to the bot while the run of its UTC date is held, unanswered, between 22:00 and 23:59 UTC. *Ruled out:* skipping while any hold is active (an unanswered hold would silence `/status` for good); sharing one reader (the listener's loop, S296's, would change). **Named residue:** a `/status` typed while the listener waits is confirmed by it unanswered; no run has been held live (0 `RunHold` on the graph).
- **D5 - each ask once.** One `StatusRequest` a new ask, keyed by its update id; a recorded ask is confirmed and not answered again; nothing is confirmed until the reply and the help line were sent, so a refused send is answered by a later fire. *Ruled out:* `CommandAudit` (D1's scorecard finding); no record at all (a re-read after a crash would answer twice, and nothing would show that the channel is used).
- **D6 - failure.** A refused or raising call is one `Fault`, capability `status`, naming the port's word or the exception's type, recorded outside the `except`; the entrypoint prints one line and exits 1 on an error.
- **D7 - the code now, the job next.** S300 builds the reader, `scripts/answer_status.py` in the dispatcher's image, the label, the dispatcher law cycle to v1.12 (eight clauses) and MINOR `0.135.00`; its F1 runs a real fire on the **test** bot over the live graph with the writes kept in memory. **S301** adds the Container Apps job that fires it (D8). *Ruled out:* both in one sprint (a new job brings its own secrets, the credential audit, the deploy and teardown functions and the status board: a second review of a different kind); widening the dispatcher job's cron to every five minutes (its executions are what the dashboard's cron stage and S298's F2 read, and every fire would run the sensor and write a `DispatchFire`).
- **D8 - for S301, proposed:** a job `status-cron` on the dispatcher's image, command `python scripts/answer_status.py`, cron `2-59/5 * * * *` (every five minutes, off the dispatcher's ten-minute ticks), the dispatcher's three Telegram and graph secrets, the vocabulary. *[assumed]* about $2 to $4 a month at 288 fires a day of 30 to 40 s; to be measured.

**Proof, on the prototype (`../ta-s300-proto`, local `proto-s300`):** see S300's *Closeout of the planner's prototype*.

**Amendment 1, 2026-12-04 — S301's cadence: every five minutes, all day (the operator's choice).** *Measured:* Cost Management, resource group `trading-agents`, 2026-11-01 to 11-30, actual cost by resource and meter: `dispatcher-cron` A$0.17 (vCPU active 0.13, memory active 0.03, memory idle 0.01) for about 250 fires of 37 to 62 s at 0.5 vCPU and 1 GiB, about A$0.0007 a fire; the whole group A$14.73 (kit `wq120b-2026-12-04/s301/`). A typed `/status` waits in Telegram at least 60 minutes (above), so a slower cadence only delays a reply. *Put to the operator:* every 10 minutes all day (about A$3 a month, recommended), every 5 minutes all day (about A$6), every 5 minutes 07:00 to 23:00 Melbourne (about A$4), every 15 minutes (about A$2). *Decided (the operator):* **every 5 minutes, all day**, about 8,640 fires a month, about A$6 (some 40 % on the Azure bill). *Ruled out:* the three cheaper cadences. *[assumed]* a status fire costs what a dispatcher fire costs; S301's F2 measures it. *Also decided (planner, delegated):* the job reuses the dispatcher's Postgres role and DSN (the roles are table-level grants, `scripts/pg_role_plan.py`, read), so S301 provisions no role and no Key Vault secret.

## DL-335 - the tracker gate reads a limit in lines, and `docs/STATE.md` is held to 200 lines, not to 40 KB - status: MEASURED and DECIDED (planner, delegated, 2026-12-03); the operator, 2026-12-03: *"State.md is managed as any other files = by the number of lines that is 200. Not by bytes"*, then *"147"* (to speccing it for Codex); specced as [S299](sprints/sprint-299-state-is-held-to-200-lines-by-the-gate.md); work-queue 147

**Why.** The charter (v0.6) already says `STATE.md`'s limit is 200 lines, but `scripts/check_tracker_size.py` reads only `N KB` from the OPS-TRIM table and test T12 pins the table's seven rows, `STATE.md`'s 40 KB among them. So the rule the operator set and the rule the gate enforces differ, and a trim on 2026-12-03 was run on a byte reading (90 % of 40 KB at 130 lines).

**Measured, 2026-12-03 (kit OneDrive `wq147-2026-12-03/`).**

- *The gate* (read whole: `scripts/check_tracker_size.py`, 115 lines): the limit cell must fullmatch `(\d+) KB`; any other cell fails the whole table closed; one `WARN_PERCENT = 90`.
- *Its pins* (read whole: `tests/test_check_tracker_size.py`, 165 lines, `tests/tracker_size_fixtures.py`): T10, T11 and T12 compare `read_limits` with plain byte integers; T12 pins the real table. The gate self-test has one tracker case, in KB (`scripts/gate_selftest_docs_cases.py`).
- *The module check* (read: `scripts/check_module_size.py`): `WARN_LIMIT = 150`, `FAIL_LIMIT = 200`, and a line is `len(read_text(encoding="utf-8").splitlines())`.
- *Today* (`wc -l`, the gate): `STATE.md` holds 112 lines, 25,410 bytes; the other six trackers are long-rowed (`docs/sprints/README.md` 368 lines, 58,053 bytes).

**Decided (technical, delegated).**

- **D1 - the cell.** A limit reads `N KB` or `N lines`, a whole number above 0, nothing else; `read_limits` returns a `Limit(size, unit)` with the unit `bytes` or `lines`. *Ruled out:* a singular `line`, any other case, or two limits in one cell: each is a second spelling the operator does not read, and the table stays fail-closed.
- **D2 - what a line is.** Counted as the module size check counts one (`str.splitlines` on the file decoded as UTF-8, undecodable bytes replaced), so "200 lines" means the same for a module and a tracker. *Ruled out:* the newline count (`wc -l`), which misses an unterminated last line; `bytes.splitlines`, which differs from the module check on separators such as U+2028; a strict decode, which would crash the gate on one bad byte instead of counting.
- **D3 - when a line limit is due.** From 75 % of it, 150 of 200, where the module check warns; a KB limit stays due from 90 %. *Ruled out:* one 90 % for both (STATE would warn at 180, later than any module); a fixed 150, a number of the script's own that would be wrong for any other line limit.
- **D4 - STATE.md's row only.** `200 lines` replaces `40 KB`; no byte limit stays beside it. *Ruled out:* both limits (the operator: *"Not by bytes"*). **Named residue:** a STATE that grows sideways (its header line once reached 112 KB, as STATE's own size rules record) is now held only by the charter's three-clause header rule, which no gate reads; reopen if it recurs.
- **D5 - the other six stay in bytes.** Their rows are long, and the charter's 2026-10-09 reason (*"a limit counted in lines does not hold a file that grows sideways"*) still holds for them. *Ruled out:* moving all seven to lines.
- **D6 - the words.** A line limit is reported as the byte one is, with `lines` for `bytes` (`[OK] docs/STATE.md: 112 of 200 lines (56 %)`); the byte reports are unchanged, so T1 to T6 stand untouched.
- **D7 - the self-test.** A second can-fail case, `tracker-size-lines` (3 lines against `2 lines`), beside the KB one: 42 cases.
- **D8 - no version bump; full cycle.** Python files change, so the branch, `make ci` and `make gate-ran`; no package behaviour, so no bump (S261's precedent).

**Proof, on the prototype (`../ta-s299-proto`, local `proto-s299`):** see S299's *Closeout of the planner's prototype*.

## DL-334 - every dispatcher fire leaves one graph record of what it did, and the dashboard's cron stage reads the run's fires - status: MEASURED and DECIDED (planner, delegated, 2026-12-02); the operator, 2026-12-02: *"yes"* (to preparing work-queue 131's fire record for Codex); specced as [S298](sprints/sprint-298-every-dispatcher-fire-leaves-a-record.md); work-queue 131 (its leftover: a graph record of every fire)

**Why.** The dispatcher job fires twelve times a weekday night. What each fire did is printed in its one line and lives only in Log Analytics, which only an `az` reader sees. The graph holds the run's `RunRequest` (from the placing fire), a `RunHold` when one held, and the sensor's read per fire, but nothing of the eleven fires that placed nothing, of a fire that failed, or of when the placing fire ran. The dashboard's cron stage shows only Azure's latest execution, and *"Azure job data unavailable"* when Azure cannot be read. Work-queue 131 has left this open since S285 (2026-10-21): *"a fire that does nothing leaves no record the dashboard can show"*.

**Measured, 2026-12-02 (kit OneDrive `wq131fire-2026-12-02/measure/`).**

- *The job's lines, 15 days* (`fire_lines.kql`, a read-only Log Analytics query; `fire_nights.py`): every weekday night from 2026-11-17 to 12-01 has 12 fires. Ten nights read 3 `skipped … before the placing window`, 1 `placed NYSE trading session`, 8 `already-placed`; Thanksgiving (2026-11-26) reads 12 `skipped … is not a NYSE trading session`. Each line lands 24 to 52 s after its tick. 0 lines on stderr.
- *The graph* (`sensor_reads_per_night.py`, read-only): 420 `ContainerSensorRead` nodes, exactly 12 on every weekday night since 2026-11-10, so the job already writes one node a fire through the vocabulary guard. 0 `RunHold`, 0 `RunHoldAnswer`, 6,513 `Fault`.
- *Every exit of the fire* (read whole: `scripts/dispatch_scheduled_run.py`): a date past the calendar's window exits 1 before anything; a skip prints its line and exits 0 before any graph is opened; no `POSTGRES_DSN` exits 1; a dispatch prints its line and, when held, listens (DL-332); an exception prints its type on stderr and exits 1; the sensor runs after whichever happened.
- *The guard* (read: `kernel/graph_guarded.py`, the pack's `trading_graph_vocabulary.json`): a label the vocabulary does not declare is refused with `VocabularyError`, so the vocabulary must be deployed before the image that writes the label. The pattern for a write that must not end the fire is `orchestration/container_sensor_guard.py` (a `fault_boundary`, one line).
- *The dashboard* (read whole: `surfaces/dashboard/projections_fleet.py`, 195 lines): the cron stage is Azure's latest execution (`start_time - status`) and `good`, `crit`, or `idle` when Azure cannot be read. The dashboard has no image: it runs from the operator's checkout (DL-176-to-223 archive, measured 2026-09-20; no `Dockerfile` under `surfaces/`, read 2026-12-02).
- *An image guard* (`tests/test_dispatch_scheduled_run.py::test_dispatcher_image_copies_everything_its_entrypoint_imports`) fails until `orchestration/Dockerfile` copies a new module the entrypoint imports.

**Decided (technical, delegated).**

- **D1 — where: the job's entrypoint, after the dispatch and any listening, before the sensor.** A new module, `orchestration/dispatch_fire.py`, builds the record and writes it. *Ruled out:* inside `dispatch_with_human_answer` (it sees neither the calendar's skip, which returns before any graph, nor an exception, nor the listening); on the sensor's `ContainerSensorRead` (another clause's record, and the sensor reads nothing where its workspace is not set); the dashboard querying Log Analytics (an `az` reader in the dashboard, and the lines are text, not a record).
- **D2 — one `DispatchFire` node a fire, keyed by its start in UTC to the second** (`dispatch-fire:2026-12-01T22:30:26Z`). *Ruled out:* a key by tick or by run (two fires on one tick, or a run's twelve fires, would merge into one node); an edge to the `RunRequest` (a skipped fire has none, and the dashboard needs only `run_id`).
- **D3 — what it holds: words and counts.** `run_id`, `as_of`, `tick` (the start floored to ten minutes), `started_at`, `ended_at`, `action`, `reason`, `failures`, `status` (the exit code); a held fire that listened adds `listened_seconds`, `listen_outcome`, and `listen_action` when an answer was acted on. The reason is the one the line prints (for `held`, the readiness state); a fire that exits 1 is `failed`, its reason `calendar-window-exceeded` or the exception's type, never its message (`DSP-SEC-02`). *Ruled out:* the printed line verbatim (text where fields serve; and the failure names are already on the `FleetPreflight`).
- **D4 — the record never changes the fire.** No `POSTGRES_DSN`: nothing is recorded and nothing more prints, so local runs and the unconfigured-weekend test are unchanged. A graph that cannot be built, a write it refuses, or a close that fails is one line on stderr; a refused write is also one `Fault` (capability `dispatch_fire`). The fire's lines, its exit code and the sensor after it stay as they were. *Ruled out:* failing the fire on a record it could not write (the record observes; the placement is already done); a retry.
- **D5 — the vocabulary declares the label and its twelve properties.** Deploy order: the vocabulary (`deploy-agents.ps1 vocabulary`), then the dispatcher's image. In the other order each fire writes one `Fault` and one line until the vocabulary lands, and does what it did before (a test proves it).
- **D6 — the dashboard's cron stage reads the run's fires (`SRF-OUT-10`).** After Azure's execution: `· 12 fires · placed at 09:30 Melbourne` (the first fire that placed the run, by its own action or by the answer it heard, else `held from` the first that held), then `· 1 failed` if any did. A failed fire turns `good` to `warn`; a failed execution stays `crit`; when Azure cannot be read a placing fire makes the stage `good`; a run with no record reads as before. In a new module, `surfaces/dashboard/projections_fires.py`, because `projections_fleet.py` is 195 lines. *Ruled out:* a panel listing the twelve fires (the dashboard is glance-first; the records are there for whoever asks); a skipped fire as a warning (three are normal every night, twelve on a holiday).
- **D7 — law cycle.** Dispatcher v1.11: new `DSP-OBS-05` (the record) and `DSP-FAIL-05` (its failures); the purpose line, `DSP-IDN-03`'s scope and `CAP` (`DispatchFire` owned and written) amended; 49 / 52 → 51 / 54. Surfaces v1.10: new `SRF-OUT-10`; 32 / 39 → 33 / 40. MINOR `0.134.00`: a new record and a new reading.
- **D8 — deploy.** The dispatcher image gains a module. On the operator's word: the vocabulary first, then the dispatcher retag, which can be the one S296's F1 waits for (carrying S296, S297 and this). A skipped fire with a graph now opens one connection to write its record: three a normal night, twelve on a holiday. The dashboard needs no deploy.

**Proof, on the prototype (`../ta-s298-proto`, local `proto-s298`):** see S298's *Closeout of the planner's prototype*.

## DL-333 - a Telegram refusal is named by Telegram's own reason, as one word, at every send; the held-run notice promises no cadence - status: MEASURED and DECIDED (planner, delegated, 2026-12-02); the operator, 2026-12-02: *"sure 145"*; specced as [S297](sprints/sprint-297-a-telegram-refusal-is-named-by-telegrams-own-reason.md); work-queue 145; corrects DL-330's account of the overwritten word

**Why.** When Telegram refuses the held-run notice (the operator blocked the bot, never pressed Start, a wrong chat id, a revoked token), the Fault the fire writes says `telegram_message_id_missing`: neither that Telegram refused nor why. The one message where the fleet asks the operator a question is the one whose failure is least legible. And since S296 (DL-332) the notice tells the operator *"Your answer is checked every 10 minutes"*, which is no longer what happens.

**Measured, 2026-12-02 (kit OneDrive `wq145-2026-12-02/`).**

- *What a refusal is, on the wire* (`probe_refusal.py`: the unchanged `send_request` and `TelegramClient` on the operator's **test** bot, chat id `1`, so nothing is delivered and no update queued; no token printed): Telegram answers a refused call with an HTTP error status, and `urlopen` raises `HTTPError` for it. The body names the reason: `sendMessage` to an unknown chat, HTTP 400 `{"ok":false,"error_code":400,"description":"Bad Request: chat not found"}`; a bad token, HTTP 401 `{"ok":false,"error_code":401,"description":"Unauthorized"}`; `answerCallbackQuery` with a stale id, HTTP 400 `"Bad Request: query is too old and response timeout expired or query ID is invalid"`.
- *What the client keeps* (same probe): `send_hold_notice` and `send_degraded_notice` leave `telegram_message_id_missing` (they overwrite the transport's word); `send_brief` and `ack_button` leave `HTTPError`. **DL-330 said the overwritten word was `telegram_response_invalid`; with the real sender it is `HTTPError`.** `telegram_response_invalid` appears only for a sender that returns `{"ok": false}`, as test fakes do. Telegram's description is read by nothing.
- *Where the word goes* (read whole: `scheduled_dispatch_polling.py::fault_safe`, `kernel/errors.py::fault_from_exception`, `kernel/fault_graph.py`): `fault_safe` raises `RuntimeError(last_error)` into a `fault_boundary`, so the word is the `Fault`'s `message`. The collapse signature hashes the message, so different refusals are different faults.
- *Two readers drop anything that is not an identifier* (read: `daily_brief.py::_port_error`, `container_sensor.py::_tell`): a word that fails `str.isidentifier()` becomes `no message id`, so that no amount or alarm text reaches a Fault (`DSP-SEC-02`, `DSP-SEC-03`). Telegram's raw description (`Bad Request: chat not found`) would be dropped there.
- *The live graph* (`live_telegram_faults.py`, read-only): 6,513 `Fault` nodes, 0 with capability `telegram` or a Telegram word. No real refusal has happened yet; the defect is latent.
- *The notice's cadence sentence* (read: `telegram_client.py`, `hold_listener.py`, `scripts/dispatch_scheduled_run.py`): since S296 a held fire long-polls until 30 s before the next tick, and each later held fire does the same, so a press is heard at once except in the half minute around a tick. *"Your answer is checked every 10 minutes"* is untrue. No test pins the notice's text (a search of `orchestration/tests`, `tests` and `scripts` for its sentences finds only `test_hold_drill.py`'s first clause).

**Decided (technical, delegated).**

- **D1 — the sender hands back Telegram's refusal.** `telegram_http.send_request` catches `HTTPError`; when the body is a JSON object with `ok` false it returns that object, so the client sees Telegram's own answer. Any other body (a gateway's HTML page, an empty or undecodable body, a JSON answer that is not a refusal) re-raises, and the client keeps the transport's type as before. *Ruled out:* catching `HTTPError` in the client (couples the port to `urllib`; the sender is the boundary).
- **D2 — the refusal is one identifier word.** `telegram_http.error_word`: `telegram_`, the integer `error_code`, `_`, the `description` lowercased with every run of other characters made `_`, cut to 80 characters with trailing `_` stripped: `telegram_403_forbidden_bot_was_blocked_by_the_user`. A code that is not an integer, or an answer that is not a mapping, stays `telegram_response_invalid`. The word passes both identifier guards, so the brief's and the sensor's Faults carry it too; it holds nothing of the request, the token or the URL. *Ruled out:* the description verbatim (the two guards would reduce it to `no message id`, worse than today); the status code alone (`400` is both "chat not found" and "query is too old"); a second attribute beside `last_error` for the description (two fields for one fact, and every reader would have to learn it).
- **D3 — the first failure's word stands.** The four sends share one helper; it writes `telegram_message_id_missing` only when the request itself succeeded, which is what `_send_text` already did for the brief and the alarm. *Ruled out:* the row's minimal fix alone, the two lines in the notices (the Fault would then read `HTTPError`: that something failed, not that Telegram refused or why).
- **D4 — the notice promises no cadence.** *"Your answer is checked every 10 minutes."* leaves; *"After {act_by}, it is recorded…"* becomes *"An answer after {act_by} is recorded but cannot start a run today."* *Ruled out:* a new timing promise (*"heard within a minute"*): a press in the half minute around a tick waits for the next fire, and that interval is not measured. The *Answer recorded* acknowledgement tells the operator at once.
- **D5 — law cycle, dispatcher v1.10.** `DSP-FAIL-01` (the word, and that no later step replaces it) and `DSP-OUT-05` (the notice's text) amended; no clause added; 49 / 52. PATCH: it fixes a defect.
- **D6 — the drill's refused-notice test expects the first failure.** `test_hold_drill.py::test_a_notice_telegram_refuses_fails_the_round_at_once` pinned `telegram_message_id_missing`, the very defect (it found work-queue 145); its fake refuses with `{"ok": false}` and no code, so the line becomes `telegram_response_invalid`.
- **D7 — deploy.** The dispatcher image changes no module list; the fleet runs it after a dispatcher retag, which can be the same retag that S296's F1 is waiting for.

**Proof, on the prototype (`../ta-s297-proto`, local `proto-s297`):** see S297's *Closeout of the planner's prototype*.

## DL-332 - a held fire stays on the operator's bot until shortly before the next fire, and hears, acknowledges and acts on a press at once - status: MEASURED and DECIDED (planner, delegated, 2026-11-28); the operator, 2026-11-28: *"work-queue 146 for Codex"*; specced as [S296](sprints/sprint-296-a-held-run-hears-the-operators-press-at-once.md); work-queue 146; fixes what DL-331 measured

**Why.** A press on a held run's notice lives about 2.5 to 4 minutes unread and can be acknowledged for about 15 seconds (DL-331); the dispatcher reads answers once per ten-minute fire. So most presses are lost, and every one it reads writes a Fault while the operator sees no *Answer recorded*.

**Measured, 2026-11-28 (kit OneDrive `wq120-2026-11-28/`).**

- *Telegram's long poll* (`probe_long_poll.py`, the test bot, nothing sent): `getUpdates` with `timeout` 8 on an empty queue returned empty after 8.9 s. Two polls that overlap: **the older one gets HTTP 409** (`Conflict: terminated by other getUpdates request`) and the newer one proceeds, both for a short poll after a long one and for two long polls.
- *The job* (read-only `az`): cron `*/10 22-23 * * 1-5`, replica timeout 1800 s, parallelism 1, retry 0; its last 100 executions (2026-11-17 to 11-27) all `Succeeded`, each starting at its tick and taking 35 to 61 s (median 37 s). None has ever run into the next tick.
- *The fire* (read whole: `scheduled_dispatch_human.py`, `scheduled_dispatch_polling.py`, `scheduled_dispatch_actions.py`, `scripts/dispatch_scheduled_run.py`): a fire polls answers once, only when a hold is active; `poll_answers` records, acknowledges and confirms in one pass; `is_action_time` floors the clock to the ten-minute tick, so a fire at 23:19 still counts as the 23:10 tick.
- *The graph connection* (read: `kernel/graph_postgres.py`): a dropped connection is reconnected once per statement (written for Neon idling out long-lived surfaces), so a fire that holds its connection for minutes recovers on its next query.
- *An image guard* (`tests/test_dispatch_scheduled_run.py::test_dispatcher_image_copies_everything_its_entrypoint_imports`) turned red on the prototype until `orchestration/Dockerfile` copied the new module: the fix reaches the fleet only with a dispatcher image.

**Decided.**

- **D1 — where: a listener the job calls after a held fire.** `orchestration/hold_listener.py::listen_while_held`, called by `scripts/dispatch_scheduled_run.py` when the fire's result is `held`, before the graph closes. *Ruled out:* firing every minute while a hold is open (an acknowledgement up to a minute late is still refused, so a Fault per press stays; ten times the fires and sensor reads a night); a webhook on a fleet app's ingress (a public endpoint and a secret, and the master would write answers it does not own).
- **D2 — how long: until 30 s before the next tick, in long polls of at most 25 s.** The next fire's first poll would end an overlapping one with 409; 30 s off the tick keeps them apart, and a fire starts at its tick. At most four waits for each one the time allows, so waits that return at once (a flood of updates, a stopped clock) cannot hold a fire. A held fire then runs about 9.5 minutes instead of 37 s; the job's replica timeout is 30 minutes.
- **D3 — on a press: record, acknowledge, confirm, then act, by 23:10.** The listener calls the unchanged `poll_answers` (record, acknowledge, confirm) at once, so the acknowledgement lands within seconds; while the time is at or before `_ACT_BY` (23:10:00 UTC, the time the notice names) it acts through the unchanged `dispatch_with_human_answer`, so a `run_now` starts the run in that fire; after 23:10:00 it records only, as the notice says. It stops at the run's first effective answer.
- **D4 — an update that is not an answer is confirmed after the wait that returned it.** A long poll returns at once while any update waits, so typed text would make every wait return at once. An answer is confirmed only by `poll_answers`, after it is recorded (`DSP-IN-04`, unchanged).
- **D5 — a failed wait is one Fault and ends the listening.** Through the existing `fault_safe` (`DSP-STA-02`); the fire's result stands and the next fire polls and listens again.
- **D6 — the fire prints a second line**: `listened <s> s: <outcome>`; `DSP-OBS-04` amended.
- **D7 — the drill listens the same way.** `run_round` calls the listener after its notice, on a planted clock that starts at the first placing fire and moves in real time; `--poll-seconds` and `--wait-minutes` leave (they imitated the late polling this removes). Its F1 is the live proof.
- **D8 — law cycle, dispatcher v1.9.** New `DSP-TRG-05` (the listening) and `DSP-PERF-02` (a press acknowledged within seconds); `DSP-STA-02` (wait failures), `DSP-OBS-04` (the second line) and `CAP` (`wait_answer`) amended; 47 / 50 → 49 / 52. PATCH `0.133.01`: it fixes a defect.
- **D9 — deploy.** The dispatcher image gains a module, so the fleet runs the fix only after a dispatcher retag: the operator's word, after F1. On a held fire the container sensor now runs after the listening, up to 9.5 minutes later; its reads overlap by `container_sensor_overlap_minutes`, so no event is lost.

**Proof, on the prototype (`../ta-s296-proto`, local `proto-s296` `feb6534b`):** red 3 errors during collection, green 31 passed; `make ci` exit 0 (5,484 passed, 8 skipped, 100.00 %); 19 of 19 breaks red. Detail in S296's *Closeout of the planner's prototype*.

## DL-331 - a press on a Telegram button leaves the bot's queue unfetched within about four minutes, and its acknowledgement is refused after about fifteen seconds; the fleet reads answers every ten minutes - status: MEASURED, fix OPEN (planner, 2026-11-28, S295's F1 with the operator at their phone); work-queue 146; corrects DL-330's "stays up to 24 hours"

**Why.** S295's drill ran the dispatcher's hold path for real on a test bot (work-queue 120 (a)). At a 5-second poll every press was recorded and acted on; at the 5-minute poll of its part (b), as late as the fleet's ten-minute fires can be, presses went missing.

**Measured, 2026-11-28 (kit OneDrive `wq120-2026-11-28/`: `f1b_traced.txt`, `f1b_rerun_traced.txt`, `probe_press_lifetime.txt`; every Bot API call logged by `traced_drill.py`, the drill unchanged).**

- *A press expires unfetched.* Update 806096848 (*Skip today*, on the right notice) was in the queue at 09:59:08 UTC (a read without `offset`, which confirms nothing) and absent at the drill's 10:02:52 poll, with no call to the bot between; `getWebhookInfo` then read 0 pending. Update ids 837, 838, 841, 842 and 847 were assigned and never delivered, each to a press that waited about three minutes or more for a poll. Probe presses fetched 20, 60 and 150 s after their message were all kept (3 of 3). So a press lives at least about 2.5 minutes and less than about 4: the Bot API's 24-hour retention does not hold for a button press nobody fetches. DL-330's "a press the drill leaves unread stays in the bot's queue up to 24 hours" is wrong for presses; the stale-press risk it named is smaller, not gone, and the test bot stays right.
- *A late acknowledgement is refused.* `answerCallbackQuery` on every probe press (13 to 150 s old) and on every press the 5-minute poll fetched returned HTTP 400 `query is too old and response timeout expired or query ID is invalid`; at the 5-second poll it succeeded. The dispatcher's `fault_safe` turns each refusal into a `telegram` Fault (`HTTPError`), and the operator sees no *Answer recorded*.
- *So at the fleet's cadence* (`dispatcher-cron` every 10 minutes in the nightly window) a press reaches the fleet only when it is made within about three minutes before a fire, and then writes a Fault. Recording and acting are sound: a press 78 s old was recorded and placed the run (F1 (b) round 1, both runs).

**Options for the fix (open; work-queue 146's spec measures and chooses).** (1) While a hold is open, the fire that sent the notice stays on the bot (a `getUpdates` long poll) until an answer or the act-by time, acknowledging at once; the ten-minute fires stay as they are. (2) Fire every minute in the window while a hold is open: inside the expiry, still too late for the acknowledgement. (3) A webhook on a fleet app's ingress: answers at once, but adds a public endpoint and a secret. Ruled out: none yet.

## DL-330 - the hold drill: the dispatcher's own fire holds a past session on an in-memory graph and asks the operator through a test bot of their own - status: MEASURED and DECIDED (planner, delegated, 2026-11-28); the operator, 2026-11-28: *"measure it, build the prototype and write the spec for Codex"*; specced as [S295](sprints/sprint-295-a-held-run-reaches-the-operator-and-the-answer-comes-back.md); work-queue 120 (a)

**Why.** The one path where the fleet asks the operator, a held run's Telegram notice with *Run now* and *Skip today* read back at the next fire, has never run for real: the live graph holds 0 `RunHold` and 0 `RunHoldAnswer`, though 8 of its 327 `FleetPreflight` facts failed (none was the newest at a placing fire). Its first real run would be on a night when something is wrong.

**Measured, 2026-11-28 (kit OneDrive `wq120-2026-11-28/`).**

- *The fire, in memory* (`measure_fire.py`: the unchanged `dispatch_with_human_answer`, the real `TelegramClient` on a scripted Bot API): a failing preflight at 22:25 UTC and a fire at 22:30:05 hold the run and send one notice with the buttons `run_now:<run id>` and `skip_today:<run id>`; a second fire sends no second notice; after a press the next fire records the answer (`source` telegram, its update id), acknowledges it (`Answer recorded`), confirms the cursor (`offset` = the update id + 1) and places the run (99 tickers) or skips it (`reason=operator`); 0 Faults.
- *A press on the fleet's bot cannot be fenced off*: the run id is `sched-<as_of>` (`scheduled_dispatch.py::scheduled_run_id`), and `poll_answers` records every legal press whatever run it names (`scheduled_dispatch_polling.py`). A press the drill leaves unread stays in the bot's queue up to 24 hours (Bot API, `getUpdates`), and the fleet's next hold records it into the live graph; for the same run id, `effective_answer` acts on it.
- *The fleet's bot* (read-only `getMe`, `getWebhookInfo`; no value printed): no webhook, 0 pending updates. `.env` holds `TELEGRAM_BOT_TOKEN` and `TELEGRAM_CHAT_ID` only; the chat id is positive, a private chat, so a second bot reaches the same person once they press Start in it.
- *The lane's graph cannot take a drill*: `GraphStore` has no delete, and a `run_now` answer places `run-request:sched-<date>`, a RunRequest that is not the lane's, after which `run_lane.py` refuses the branch (DL-328).
- *No brief fires in a drill*: within a fire the brief runs before the act (`scheduled_dispatch_human.py`), so no RunRequest exists when it runs, and the drill fires no more after the act (`daily_brief.py::attempt_brief` returns early without one).
- *The only degradable agent is `operator`* (`orchestration/packs/trading_run_postures.json`), so a planted failure on `execution` reads `failing`; the live graph's failures read like `transient:execution:alpaca-broker:TimeoutError` (read-only).
- *A refused notice's Fault says `telegram_message_id_missing`*: `send_hold_notice` overwrites the transport's `telegram_response_invalid` (`orchestration/telegram_client.py`), so the Fault says neither that Telegram refused the message nor why. Found by the prototype's test; work-queue 145.
- *The acknowledgement's age limit* *[ASSUMED, not measured]*: the Bot API documents none; third-party sources say about 10 to 15 seconds. The fleet acknowledges at its next ten-minute fire, so a real press probably writes a Fault each time; F1 (b) measures it.
- *A prototype* (`proto-s295`, never pushed): the new tests fail to collect on the unchanged tree (3 errors) and 30 pass after; 21 planted breaks red; `make ci` exit 0.

**Decided (technical, delegated).**

1. **D1 A test bot of the operator's own.** The drill reads `TELEGRAM_TEST_BOT_TOKEN` and `TELEGRAM_CHAT_ID` from the env file (read, never loaded) and refuses a missing value, a value that is not a bot token (digits, a colon, a key), and a test bot whose id (the digits before the colon) is the fleet's `TELEGRAM_BOT_TOKEN`'s, from the file or the environment. The token never appears in a repr or a printed line; the bot id does.
2. **D2 An in-memory graph, nothing else.** No Postgres, no feed, no broker, no model; nothing to tear down but the two notices left in the chat.
3. **D3 The dispatcher's own fire, unchanged.** Each round holds one of the two NYSE sessions before today (the calendar's own; past, so no notice can pass for tonight's run): a failing `FleetPreflight` planted at 22:25 UTC on that date (`transient:execution:alpaca-broker:hold-drill`), the first fire at 22:30:05 and every later fire at 22:40:05, all inside the placing window. A plain message before each notice says it is a drill and names the button to press.
4. **D4 Two rounds, each judged.** *Run now* on the newer session, then *Skip today*. A round passes when the notice was sent, the answer recorded from Telegram is the one asked, the dispatcher placed (one RunRequest) or skipped (`operator`, none), and no answer for the run is left unconfirmed. Faults are printed, not judged. A press already waiting before the notice is confirmed away first. With no press the round fails after the wait (1 to 30 minutes, default 10); the poll is 1 to 600 seconds, default 5.
5. **D5 Refusals and exits.** Refused inside 22:00 to 24:00 UTC (the fleet's window: a drill notice there could be read as the fleet's own hold). Exit 0 when both rounds pass, 1 when one does not, 2 when refused. No name of the env file enters the process environment.
6. **D6 A new capability: MINOR**, both version lines carried in the spec; `uv lock` is not run. No deploy: nothing runs in Azure.

**Ruled out.**

- *The fleet's bot.* A press left unread reaches the fleet's next hold (above), and the lane's rule is that no fleet secret is used (DL-328).
- *The lane's Neon graph.* A *Run now* would leave a RunRequest the lane then refuses, removable only by raw SQL; the Postgres round trip of a hold's properties is not what is unproven.
- *Driving `TelegramClient` directly.* It would prove the client, not the path: hold, notice, poll, record, acknowledge, confirm, act.
- *The real clock.* The placing window, 22:30 to 23:10 UTC, is inside the fleet's own.
- *Future sessions.* A notice naming one could pass for a real hold.
- *A drill wording in the notice itself.* That changes the fleet's notice; the drill proves the text the fleet sends, and its own message before the notice says it is a drill.
- *The fleet's ten-minute cadence by default.* The operator would wait up to ten minutes a round; `--poll-seconds 300` is the faithful form, for F1 (b).

**Named, not done.** The refused-notice Fault text (work-queue 145). What a late acknowledgement does in the fleet waits on F1 (b). Work-queue 120 (b), commands typed from the phone, stays open.

## DL-329 - the local demonstrator reaches nothing outside its own process: its live and paid flags leave, and a run on real data is the lane's - status: MEASURED and DECIDED (planner, delegated, 2026-11-28); the operator, 2026-11-28: *"write up 144 as S294 for Codex"*; specced as [S294](sprints/sprint-294-the-local-demonstrator-reaches-nothing-outside-its-process.md); work-queue 144

**Why.** `scripts/run_local.py --real` builds its graph from `POSTGRES_DSN` after `load_dotenv()`: from the main checkout, the one tree with `.env`, it places a `local-1` RunRequest on the live graph, which an awake fleet would pick up. `docs/observability.md` gives it as the one-command test run. Since S293 the test lane is the run on real data that cannot reach the fleet (DL-328), so the demonstrator's live mode has no job left.

**Measured, 2026-11-28 (kit OneDrive `wq144-2026-11-28/`, every outward connection refused by the probe).**

- *`--real`*: from the main checkout the graph factory is reached with the env file's own `POSTGRES_DSN` (`probe_real_stops_at_graph.py`: the factory replaced by a raiser, sockets refused).
- *`--veto` without `--real`*: `load_dotenv()` puts 52 names into the process, `POSTGRES_DSN` among them, and builds an OpenAI (`gpt-5.5`) debate client and an Anthropic (`claude-opus-4-8`) judge on the fleet's keys; 0 network attempts, because the demo approves no order (the analyst rejects AAPL and MSFT, `target_estimate_unavailable`), so the flag only loads the fleet's secrets.
- *The demo* (`--trace --observe`, main checkout): 0 `load_dotenv` calls, 0 names added, 0 network attempts. The agents' settings read `.env` from the working directory (`kernel/config.py::AgentSettings`), as every agent's do; nothing built from them reaches out.
- *The live graph*: 122 RunRequests, 0 `local-` (21 not `sched-`: `check-`, `confirm-`, `manual-`, `probe-`, `verify-`): no stored record to correct (`live_local_runs.py`, read-only).
- *Readers*: `--universe` is the only code that reads `scripts/universe_sp500.txt`; `--chunk-size`, `--chunk-delay` and `--ohlcv-only` act only on a real feed; no test runs `run_local.py`, and `scripts/` is outside the coverage source.
- *A prototype* (`proto-s294`, never pushed): 15 of 19 new test cases red on the unchanged tree and all green after; the file goes from 227 to 138 lines, so its size-baseline entry is deleted.

**Decided (technical, delegated).**

1. **D1 Six flags leave:** `--real`, `--veto`, `--universe`, `--chunk-size`, `--chunk-delay`, `--ohlcv-only`. argparse refuses each (exit 2) before any graph, settings or model is built. `--trace`, `--observe` and `--run-id` stay.
2. **D2 The demonstrator is in-memory only:** `InMemoryGraphStore`, `FakeDataSource`, `PaperBroker`, no `.env` loaded, no environment name written, no model built. A test runs every remaining flag with `load_dotenv`, `dotenv_values`, the graph factory and the socket calls replaced by raisers.
3. **D3 Every pointer moves:** the module docstring names `scripts/run_lane.py` as the run on real data; `accept.py`, `observatory.py` and `trace_run.py` say they read a fleet run; the two universe files say who reads them; `docs/observability.md`'s one-command test run is the lane, and its stale Aura and Neo4j lines go.
4. **D4 A fix: PATCH**, both version lines carried in the spec; `uv lock` is not run.
5. **D5 No deploy.** No agent image changes behaviour; `scripts/universe_sp100.txt` is copied into the orchestration image and changes in one comment line its loader skips.

**Ruled out.**

- *Point `--real` at the lane's guard.* Two real modes would differ: `cascade_once` runs a subset of each agent's work (DL-328), so a guarded `--real` would be a second, weaker lane.
- *Refuse `--real` when `POSTGRES_DSN` looks like the fleet's.* The process cannot tell a fleet DSN from another by its shape; the lane refuses by comparing two named values, which the demonstrator does not hold.
- *Keep `--veto` on fake models.* On the demo's data no order reaches the debate, so the flag would print an empty verdict; the lane runs the deliberator's own roles on fakes.
- *Keep `--universe` for the fake source.* The fake holds bars for two tickers; any other universe fails pre-flight.
- *Delete `scripts/universe_sp500.txt`.* The ledger cites it as the S&P-500 list; removing data is a separate decision.
- *Change the `--run-id` default (`local-1`) of `accept.py`, `observatory.py` and `trace_run.py`.* A behaviour change outside the fix; their docstrings name the fleet run instead.

**Named, not done.** `cascade_once` keeps its `deliberation_llm` parameters (its tests use them). The agents' settings still read a `.env` in the working directory (the kernel's design, every agent's).

## DL-328 - a test lane: one process runs the fleet's own work on the test paper account and a graph of its own, and refuses any start that could reach the fleet - status: MEASURED and DECIDED (planner, delegated, 2026-11-27); option A of DL-307 (below); the operator, 2026-11-27: *"write the sprint for Codex"*; specced as [S293](sprints/sprint-293-a-test-run-reaches-only-the-test-account-and-its-own-graph.md); work-queue 136

**Why.** A test run today is a run of the live fleet, and two were declined in October because its first step cancels the orders a previous run left pending (DL-307). The second paper account exists since 2026-11-26. Option A is the cheapest lane that tests the agents' logic end to end on real data: one process on the planner's machine.

**Measured, 2026-11-27 (read-only; kit OneDrive `wq136-2026-11-27/`).**

- *The test account*: HTTP 200, `ACTIVE`, equity $100,000, 0 positions, 0 open orders; its keys read SIP daily bars (15 AAPL bars, 2026-11-02 to 11-20) as the fleet's do, so market data needs no fleet key. The fleet's key is held under three names in `.env` (`ALPACA_API_KEY`, `ALPACA_PAPER_API_KEY`, `PROVIDER_ALPACA_API_KEY`, one value); the test key differs and reaches a different account id.
- *Where a fleet endpoint can enter a run*, every environment read and settings alias outside the entrypoints: `POSTGRES_DSN` (`kernel/graph_env.py`); `SERVICEBUS_CONNECTION_STRING` and `AZURE_SERVICEBUS_CONNECTION_STRING` (`kernel/bus_azure_config.py`), and `agents/deliberator/entrypoint.py::build_manager` returns a Service Bus peer client whenever one is set; execution's key from `EXECUTION_ALPACA_API_KEY`, `ALPACA_PAPER_API_KEY` or `ALPACA_API_KEY`, the provider's from `PROVIDER_ALPACA_API_KEY`. `.env` holds `POSTGRES_DSN`, `SERVICEBUS_CONNECTION_STRING` and the fleet key, so a process that loads it reaches all three.
- *The local runner is not the lane*: `orchestration/local_pipeline.py::cascade_once` runs a subset of each agent's work (`execution_poll.find_pending` and `execute_pm_node`, not the entrypoint's `find_pending_work` and `process_work_item`; the old `orchestration.veto` debate; the forecaster's four local legs, not the deployed barrier leg), and `scripts/run_local.py --real` builds its graph from `POSTGRES_DSN` *[read from the code, not run]*: run with the main checkout's `.env` loaded, it writes a `local-1` RunRequest to the live graph.
- *`ALPACA_TEST_ENDPOINT` is `https://paper-api.alpaca.markets/v2`*; `AlpacaBroker` appends `/v2/orders` to its base, so the value cannot be the base.
- *Neon*: one project, one branch (`production`, 210 MB), one endpoint; a *schema-only* branch is offered on the Launch plan (beta; 5 root branches a project, 3 GB each) *[Neon's documentation, read 2026-11-27]*. The live DSN's host is the direct endpoint, not `-pooler`.
- *A prototype* (`proto-s293`, never pushed) drives the nine run-path stages on a vocabulary-guarded in-memory graph, the tests' fixture source, `PaperBroker` and fake models: 4 rounds, ACCEPTANCE PASS, 2 debates (AAPL, MSFT, both `uphold`), 0 failed open, one ExecutionRun, one Snapshot, 2 faults (the forecaster's designed refusal: 11 bars against 700).

**Decided (technical, delegated).**

1. **D1 One process drives each agent's own work pair.** For each of the nine run-path agents (provider, scanner, analyst, forecaster, portfolio manager, deliberator, execution, monitor, reporter), the lane runs the `find` and `process` functions its entrypoint hands `work_loop`, with the settings and the fault sink that entrypoint builds. The three deliberator roles sit on one `InProcessBus` and the manager reaches its peers through `BusPeerClient`, where the fleet uses Service Bus. A test ties each stage to the entrypoint module's own names.
2. **D2 Refuse before any endpoint is built:** a lane value missing (the test account's key, its secret and its endpoint, and `LANE_POSTGRES_DSN`, as `ALPACA_TEST_*` and the DSN name); a test key or secret equal to any fleet value; an endpoint host other than `paper-api.alpaca.markets`; a lane DSN on the fleet's Neon endpoint, direct or `-pooler`; a start between 22:00 and 24:00 UTC, the fleet's nightly window, since the lane shares the data vendors' per-key budgets (Finnhub, FMP, Alpha Vantage) with the fleet.
3. **D3 Rewrite the environment, then prove it.** The env file is read (`dotenv_values`), never loaded. Every name it declares and every fleet endpoint name is dropped, even one only the shell set; five data-feed keys are carried; `POSTGRES_DSN` becomes the lane's, execution's and the provider's Alpaca keys the test account's, the broker's base `https://paper-api.alpaca.markets`; the vocabulary and issuer map are read from the packs; the tunables pack's values apply as a full `up` sets them (the two debaters' entries left out: they differ from the manager's only in a Service Bus wait). Then no fleet secret's value may be anywhere in the environment.
4. **D4 The lane's graph is its own.** A Neon schema-only branch of `production` (the spine's tables, no rows, its own endpoint), its DSN in the main checkout's `.env` as `LANE_POSTGRES_DSN`. The lane refuses a graph holding a RunRequest whose run id does not start `lane-`. A run is `lane-YYYYMMDD-HHMMSS` (its start, UTC) on the last NYSE session settled by 17:00 New York; with no `--tickers` it scans the dispatcher's universe.
5. **D5 Rounds until nothing moves.** Every stage runs once per round, with its own `WorkLoopState` across rounds; the run ends after a round that advances nothing, or at the round limit (12 by default), then prints the fleet's acceptance verdict. Exit 0 on a passing verdict, 1 otherwise, 2 when refused.
6. **D6 Fake models in all three roles; the judge always rules `uphold`.** A lane run makes no paid call. The `DeliberationRun` names the settings' model ids although a fake answered: the lane's graph is never evidence about models.
7. **D7 Not deployed.** The lane runs from the main checkout, the one tree with `.env`; its keys stay out of Key Vault (DL-307 amendment 1). A new capability: MINOR.

**Ruled out.**

- *Extend `cascade_once`.* It is the in-memory demonstrator's and its tests', and it runs the old subset (above); 27 test files call it, and widening it changes what they prove.
- *Give every entrypoint a builder both `main()` and the lane call.* Nine agents' entrypoints changed for no behaviour; the stage test ties the lane to them instead.
- *Build each client explicitly and leave the environment as it is.* `build_manager`, every settings class and any future read take the environment; one missed read reaches the fleet.
- *Load `.env`, then delete the fleet's names.* A name added to `.env` later would pass through; the lane carries an allow-list instead.
- *Compare the two accounts' ids in code.* `BrokerAccount` carries no id and the ids may not enter a public repository; F1 compares them once, read-only.
- *A flag to start inside the window.* A flag is how the window gets crossed by habit.
- *A copy-on-write branch of the live graph.* It holds 40 positions and their stops the empty test account does not: reconciliation and the stop pass would act on them.
- *A second database on the live endpoint.* It shares the fleet's compute and differs from the live DSN by its path alone.
- *`sched-` run ids.* The fleet's dispatcher keys a run by its day.
- *A real model as an option now.* A paid call is the operator's word each time; a later sprint can add it behind that.

**Named, not done (known differences from the fleet).** No master, dispatcher or served agents run: no activation, readiness hold, brief, Telegram or container sensor. The stages take turns in one process where the fleet's agents poll at once. Orders are real on the test account: a run in market hours fills at once, one at night waits for the open, as the fleet's do. `scripts/run_local.py --real` still writes to the live graph: a new work-queue row.

## DL-327 - a return record names the model that scored, and the tunables pack stops naming an LLM vendor the fleet does not run - status: MEASURED and DECIDED (planner, delegated, 2026-11-26 13:40 AEDT; the operator, asked whether to package work-queue 142 and 109's last step together for Codex: *"go ahead"*); specced as [S292](sprints/sprint-292-a-return-record-names-its-scorer-and-one-file-names-the-vendor.md); **MERGED 2026-11-26 as `0.131.09` (`0e2a155c`, GATE PROVEN), F1 passed; work-queues 142 and 109 closed**

**Why.** Two records say something false, and each was found and parked. [DRIFT-117](laws/drift-register.md): the return leg's `Model` node says `lightgbm-gbdt` whatever model scored. [DL-282](design-log.md) decision 8: the tunables pack's three `DELIBERATOR_LLM_PROVIDER` lines say `anthropic` while the fleet runs `openai`; they were held back only by the fidelity count, which read PASS on 2026-10-27. Neither moves a decision, so one PATCH carries both.

**Measured, 2026-11-26 (kit OneDrive `wq109-142-2026-11-26/`).**

- On `main` (`d0def753`), a forecaster built as `agents/forecaster/entrypoint.py:33` and `orchestration/local_pipeline.py:85` build it, with no return model, writes `Model lgbm-return-v1 ref='lightgbm-gbdt'` for the fixed fake's reading (`f1_return_record.py`, no `.env`).
- The live graph holds one `Model` node (`finbert-sentiment`, ref `ProsusAI/finbert`) and 0 `ShadowPrediction` nodes, and the local demonstrator writes none: no stored record names a return model, so the fix corrects no row. No production path builds `LightGBMModel`.
- The deploy script's own `Up`, every `az` call a stand-in, prints the same 20 lines for the three deliberator apps on `main` and on the prototype, and both equal the live apps read at 02:12 UTC: `DELIBERATOR_LLM_PROVIDER=openai` on all three, every time. `Get-AgentEnv` drops a tunables line for any key the LLM pack names before it appends the pack's value, and the master hands the vendor again at every activation (DL-289).
- Prototype `proto-s292` (never pushed): the seven new tests red on `main`'s code and green after; 15 of 15 planted breaks red; `make ci` in the spec's Appendix B.

**Decided (technical, delegated).**

1. **D1** `ReturnModel` declares `ref`, as `SentimentModel` does since the forecaster image chore: `FakeReturnModel` `fixed-fake-return`; `LightGBMModel` `lightgbm-gbdt`, the setting's default, so a real booster's record keeps today's name. `agent.py` writes the scorer's `ref`. `FORE-IDN-01` amended, forecaster laws v1.14, DRIFT-117 CORRECTED, 30 / 57 unchanged.
2. **D2** The three provider lines leave the tunables pack; every other key of the three entries stays.
3. **D3** The pack's `_measured` gains one amendment: where the vendor lives, and that it supersedes the sentence of 2026-08-20.
4. **D4** PATCH; both version lines carried in the spec; `uv lock` not run (the lock was written by a newer `uv`).
5. **D5** No deploy at merge. The pack is a fidelity decision path, so the first deploy carrying the commit restarts the clean-session count; nothing waits on that count now (EXP-014 and EXP-022 are scored).

**Ruled out.**

- *Remove the settings field `return_model_ref`* (and its sentiment twin `model_ref`): no reader is left, but a removed field moves a `PARAM` row, and the chore kept the twin on purpose. A cleanup of both together, not this fix.
- *Take `DELIBERATOR_EFFORT` out too:* the master hands the effort at activation as well, but `Assert-EnvPreserved` compares the live names with the planned ones, so the next full `up` would refuse until run with `-DropEnv`; and the line states the first candidate's effort truthfully (`high`). Not worth a live step.
- *Delete the deploy script's filter now that the pack names no vendor:* it guards against a vendor line coming back; `test_c2_deploy_filters_tunables_before_appending_llm_pack` keeps it.
- *Two sprints:* two reviews and two version bumps for about a dozen changed lines of code and data.

**Not measured.** Nothing paid; no LLM call. Whether a trained LightGBM booster exists anywhere: none is in the repository, and no fleet path would load one.

**Next.** Codex builds S292; the planner verifies and merges; F1 at no cost.

## DL-326 - the judge rules on what distinguishes this order, and the reward-to-risk ratio is printed as a figure, not a passed gate - status: MEASURED and DECIDED (planner, 2026-11-22 13:50 AEDT); specced as [S291](sprints/sprint-291-the-judge-rules-on-what-distinguishes-the-order.md) for Codex; work-queue 118; the operator, 2026-11-22: *"sure, let's do 118"*, told the proof costs about $8 from the fleet's balance

**Why.** [DL-280](design-log.md) found the judge ruling `revise` on every order, for a reason shared by every order, and `revise` changes no order. Re-measured before building: it is still true, and the packet line behind it breaks a locked clause (`DLIB-NEV-08`, DRIFT-118).

**Measured, 2026-11-22 (kit OneDrive `wq118-2026-11-22/`).**

- Since `e6b26b90` (2026-09-18) stopped treating `revise` as a block: **65 of 65 rulings `revise`, on 29 nights, 0 orders blocked.** Of the 43 debates that store their packet, 43 of 43 rationales name reward-to-risk.
- The renderer of the prototype, on the live graph, equals each of the **43** stored packets with only the sprint's two line changes, so the paid proof ran on what production will print.
- Fixed before any paid call (`prereg.md`, SHA-256 `f47d31a3549576c4…`): 7 development orders (judge only, the wording may change twice), 6 held-out orders (full debates, run once), five bars.
- Development: the first wording read 7 `uphold` (passing the gates read as enough); the second 5 `revise`, 2 `uphold`, two leaning on the ratio; the third, frozen, 3 `revise`, 4 `uphold`, each `revise` on evidence about that name.
- **Held-out: PASS.** 3 `revise`, 2 `uphold`, 0 `overturn` on 5 debates (the money cap stopped the sixth before it started; the bar allowed five); none of the `revise` rests on the ratio; the firewall's four Class-1 cases pass. Each cited fact was read back from its packet. **$6.54** of the approved $8.
- Prototype `proto-s291` (never pushed): `make ci` exit 0 (5,350 passed, 8 skipped, 100.00 %), 15 of 15 breaks red.

**Correction to DL-280.** It says none of the 35 orders from 2026-09-17 was vetoed. Three were (USB, AMZN, WFC, the run of 2026-09-17 22:47 UTC): the code still treated `revise` as a block until `e6b26b90` the next day. Counted from that commit, the claim holds (65 of 65, none blocked).

**Decided (technical, delegated).**

1. The ratio prints as `PM disclosed figure, not a gate`, with its value and detail and no threshold or verdict.
2. One rule line states why, with ADR-0027's numbers, each pinned to the ADR by a test (`DLIB-NEV-09`).
3. Only the exact field `comparison=DISCLOSURE_ONLY` on a gate that passed drops the verdict.
4. The judge rules on what distinguishes this order: a design property true of every order cannot decide the ruling unless this order's case relies on it, and passing every gate does not earn an `uphold`. New clause `DLIB-OUT-09`.
5. Five contrast examples, the judge's only: two `uphold`, one `revise`, two `overturn`.
6. The judge's constant moves to `kernel/deliberation_judge_prompt.py`, because the new text passes the 200-line block.

**Ruled out.** *Raising the floor:* ADR-0027 Correction 2 measured that the ratio does not predict returns. *Removing the ratio from the packet:* the debaters would lose the stop and target geometry. *Dropping `revise`:* it could move every ruling to `overturn`, which blocks a buy. *The packet line alone:* other properties shared by every order would decide instead. *The stop-out fact in this sprint, which DL-280 proposed:* it needs a new read of past fills, which is work-queue 98. *Ten full debates:* at $0.69 median and $1.08 at the 90th percentile they could pass the approved $8.

**Not measured.** Whether the new rulings are **right**: there are no outcome labels, and the proof is 5 debates run once. The new prompt on the declared fallback `claude-opus-5` (ADR-0010 decision 4): owed before the deploy, on the operator's word, since it spends from the Anthropic balance.

**Next.** Codex builds S291; the planner verifies and merges; the deploy is the operator's word. F2 over the first five debated orders after it.

## DL-325 - the pack declares three debates at once and the manager's wait of 240 seconds, the two values the fleet has run live since October; a test fixes each number - status: MEASURED and DECIDED (planner, delegated, 2026-11-17 17:53 AEDT; the operator: *"prepare 113 for codex"*); specced as [S290](sprints/sprint-290-a-full-up-keeps-three-debates-at-once.md); work-queue 113

**Why.** Three debates at once ([DL-277](design-log.md) amendment 2, 2026-10-09) and the manager's wait of 240 seconds ([DL-274](design-log.md) D4, 2026-10-08) were set by hand on the live apps, because `orchestration/packs/trading_tunables.json` is a fidelity decision path and an edit would have restarted the clean-session count. The count read PASS on 2026-10-27. The pack still says 1 and 120.

**Measured, 2026-11-17.** The deploy script's own `Up`, run with every `az` call and credential a stand-in, sends the manager 1 lane and 120 seconds from `main` and gives each debater one replica: 4 of the 20 lines it prints for the three deliberator apps differ from the live apps read the same hour; with the edit, 20 of 20 are equal. `Assert-EnvPreserved` compares env names and never a value, so nothing stops that `up`. On the live graph: 27 nightly debate records since 2026-10-09, 0 orders failed open, 0 orphaned replies; six nights debated more than one order, the largest seven in 662 seconds (2026-10-26), where one debate on its own took 217 to 347 seconds on twelve nights. Seven of those one after another is 1,519 to 2,429 seconds against execution's 1,800. Only the manager reads the wait (`agents/deliberator/entrypoint.py::build_manager`).

**Decided.**

- **D1 - the pack declares three lanes on `deliberator-manager`.** The script gives each debater as many replicas as that value, so the same number is each debater's replicas in the nightly window.
- **D2 - the manager's wait of 240 seconds goes into the pack in the same edit; the two debaters keep 120**, which is what their apps hold and bounds nothing.
- **D3 - a test fixes each number, and one test fixes the condition lanes above one rest on:** each replica takes one request a pass (the kernel's default since S256; nothing in the pack or the script raises it). `tests/test_deploy_tunables_pack.py` leaves the lane number free on purpose and is not changed; the new file says why these two numbers are fixed: they are recorded decisions, and with the number free a pack that says 1 again passes every test.
- **D4 - the pack's own note records both moves** and says it supersedes the 2026-09-04 sentence that the dial ships at 1.
- **D5 - PATCH, and the two version lines are carried in the spec.** The lock was last written by a newer `uv` than this machine's 0.8.14: `uv lock --offline` also moves `virtualenv` 21.14.13 back to 21.14.12, and `uv lock` with a network rewrites 54 lines. One hand-edited line is accepted by `uv lock --check`.
- **D6 - no deploy.** The fleet holds the values. The fidelity count restarts at the first deploy that carries the commit; nothing waits on the count today. F2 is read at the next full `up`.

**Ruled out.** *The lanes alone* - the same file, deploy and count restart, and an `up` that kept three lanes with a 120-second wait would cut off slow turns (about 190 seconds at the output cap, DL-274 D3). *Bounds in place of the number* - 2 would pass. *A capacity test, lanes times execution's wait against the largest night* - no honest constant: 18 buys (the largest night on record, August) times the slowest single debate (347 s) exceeds three lanes of 1,800 s, while the one seven-order night ran at 95 s an order. *Four lanes, the code's default* - the fleet has run three and the vendor's limit above three calls in flight is not measured. *The values as parameters of `up`* - the first `up` that forgets one moves it ([DL-295](design-log.md)). *The debaters' wait to 240* - it bounds nothing and would change two apps at the next `up`.

**Named, not built.** The five-minute message lock on the two debater subscriptions is still live only: the deploy script sets no lock at all. The pack's three `DELIBERATOR_LLM_PROVIDER` lines still say `anthropic` while `Up` sends `openai` from the LLM pack (work-queue 109). *[assumed]* three lanes fit about 18 orders into 1,800 seconds at the 95 seconds an order of the one seven-order night; no night since 2026-10-09 has debated more than seven.

**On the prototype** (`proto-s290`, local only). Six new tests: four fail on the unchanged tree and two pass by design; all pass with the edit; no existing test changes or fails. `make ci` exit 0 in one run with the bump applied, sixteen steps: 5,333 passed, 9 skipped, 100.00 % coverage, the dependency audit clean but the one accepted advisory. Fifteen planted breaks, fifteen red, each on the test named for it.

Evidence outside the repo: OneDrive `trading-agents-data/wq113pack-2026-11-17/`.

## DL-324 - Test the buy side at the operator's horizon on mid and small companies, on a universe built from public filings - status: DECIDED (planner, delegated; the operator, 2026-11-16: *"I guess yes"* to a $0 buy-side test at one to two weeks); pre-registered as [EXP-041](research/experiments/EXP-041-do-mid-and-small-companies-rise-after-a-sharp-fall-or-a-strong-results-reaction.md); **run 2026-11-16: NONE, no cell passes discovery (smallest p 0.51); the four rules are closed at ten sessions**

**Decided (planner):** four events (a 10 % fall in five sessions; the same without and with a results
release; a results reaction 5 points above the bucket) on companies ranked 501–1000 and 1001–2000 by
dollar volume, bought at the next open and held ten sessions, through R012's funnel (discovery
2017–2021, confirmation from 2022-02, then 25 bps a side). The universe is every US issuer whose insiders
filed with the SEC in 2016q4–2021q4 (files on disk since EXP-027), priced by Alpaca's free SIP bars with
each ticker resolved as of a date the issuer was listed, delisted companies kept; results dates are
8-K item 2.02 acceptance times from `data.sec.gov`.

**Measured while building, each fixed before a return was read:** a blank ticker was read as "NAN"; an
`asof` after a mid-quarter delisting made the vendor answer with a later holder of the ticker (NetSuite's
"N"; an over-the-counter company's "MRNA" came back as Moderna); 122 series sat under two issuers; bankrupt companies'
last ticker is an over-the-counter one, so their listed history needed their earlier ticker.

**Ruled out:**

- *S&P 400 and 600 membership, as first offered.* The fund sponsor's holdings pages now answer a script
  with the web page, and Wikipedia's S&P 600 list begins in 2019. Rank by dollar volume is the same
  population by a rule that needs no vendor.
- *The SEC's files for 2022 onwards.* `www.sec.gov` refuses a client without a contact address (403)
  and the session's privacy guard refuses to send the operator's; `data.sec.gov` answers a generic
  client. Cost: companies first listed after 2021 are absent. The operator can lift it by setting the
  address in an environment variable.
- *Today's constituents only.* A list of survivors makes "buy after a sharp fall" look good by
  construction: the companies that fell and never came back are not on it.
- *Earnings surprise against analysts' estimates.* No free point-in-time estimates; the market's own
  reaction is the surprise measure with the stronger record (Brandt et al. 2008) and EXP-038's lead.
- *A book simulation now.* The funnel first; a simulation is pre-registered only for a cell that
  passes, as in EXP-038.

## DL-323 - Test "sell what we would not buy today" as its own replay arm: the thesis exit's floor raised from 0.50 to the buy floor - status: DECIDED (planner, delegated; the operator, 2026-11-16: *"would i buy it today? … If not then we have to sell to minimise loss. Am i right?"*, then *"check that this can run at $0 with the existing harness and pre-register it"*); pre-registered as [EXP-040](research/experiments/EXP-040-does-selling-what-the-analyst-would-not-buy-today-beat-the-stop-alone.md); **run 2026-11-16: BEHIND, dR −9.47 pts a year [−17.31, −2.14]; the floor stays 0.50 and the rule is closed for the price-only pipeline**

**Found while checking: DL-240 recorded the thesis exit's floor as 0; it is 0.50** (code default and pack).
The exit is live and has never been reachable: the lowest confidence on 2,396 live holds is 0.509. DL-240
carries a correction. The planner repeated the wrong figure to the operator on 2026-11-16 before reading
the pack, and corrected it in the same conversation.

**Decided (planner):** two floors, 0.60 (the buy floor: the operator's rule exactly) and 0.55 (a margin
against selling and re-buying the same name), as overrides on the S281 harness from the pinned `v0.128.06`
checkout, scored against EXP-022's sealed stops arms, with a re-run of `stops-25` as the control.

**Ruled out:**

- *Scoring it from EXP-023's rank test alone.* That test says the score does not rank names; it does not
  run the exit, whose effect also depends on turnover, cost and what the freed capital buys.
- *Running at today's `main`.* The comparison needs EXP-022's commit and cache so the sealed stops arms
  are the baseline; a new commit would mean re-running them too.
- *A separate "the stock's own trend turned down" exit.* A new arm kind, so a Codex sprint on the replay
  tooling; the technical score already carries trend, so this arm is the cheaper first reading.
- *Testing on the live book.* 317 hold-days below 0.60 in two months, no counterfactual.

## DL-322 - Test a sticky bull / sideways / bear regime on the forecast's calibration first, at $0, before it reaches any decision - status: DECIDED (planner, delegated; the operator, 2026-11-16: *"how about introduction of a regime. There were three regimes in trading from my memory"*, then *"run it as a $0 experiment"*); pre-registered as [EXP-039](research/experiments/EXP-039-does-a-trend-regime-make-the-barrier-forecast-more-accurate.md); **run 2026-11-16: H0, R1 over R0 −0.20 % [−0.97, +0.48]; no trend regime in the forecast**

**Question.** Should the fleet carry a trend regime (bull, sideways, bear), as the project's earlier
system did, beside today's VIX-only label ([ADR-0028](decisions/0028-the-regime-reads-vix-from-fmp-and-says-when-it-cannot.md))?

**Where it would act first: the forecast, not sizing or exits.** EXP-013 already ruled out sizing by
regime (stressed markets earned more), and EXP-037 found no sign that a take-profit helps below SPY's
trend. What waits now is work-queue 92's step 5, which needs calibrated claims: on 2026-11-16 the buy
claims read skill −7.1 % and a return bias of +3.26 %. So the regime is tested as a correction to the
barrier probabilities.

**Decided (planner):** SPY's close against its 200-close mean plus a ±2 % band on its 20-session return
(the earlier system's trend axis, with the long mean added), changed only after 3 consecutive closes
(EXP-011's finding that a raw label flips too fast); a realised-minus-declared shift per label against
the same shift pooled, so the test isolates the regime from plain recalibration; on EXP-018's saved
`G_756` decisions, so no simulation is re-run.

**Ruled out:**

- *A hidden Markov model fitted to SPY returns.* More parameters, labels that move when refitted, and
  a fit that must itself be kept out of sample; the rule-based label answers the same first question.
- *Re-simulating GARCH per regime.* Hours of compute for a question the shift answers first; only
  worth it on H1.
- *Testing on the live ledger's 65 buy claims.* 23 dates, almost one regime; the ten-year cache is
  the only place the three labels each occur.
- *VIX in the label.* The fleet already carries VIX; the trend axis is what is missing. The VIX shift
  is reported as a secondary (R2).

## DL-321 - Screen every published stock predictor at once on Open Source Asset Pricing, not QuantConnect's ports one by one - status: DECIDED (planner, delegated; the operator, 2026-11-09: *"Would something like this … be beneficial for us? Maybe inspire us to test them?"*, then *"fix first, then the rest"*); pre-registered as [EXP-038](research/experiments/EXP-038-do-published-stock-predictors-still-earn-after-publication-outside-micro-caps.md); **run 2026-11-09: NONE, 0 of 25 discovery passers confirm on 2016–2025**

**Why.** The operator found QuantConnect's library (more than 400 strategies with code; a small-cap
turnover long-short among them) and asked whether to test them. Most are published academic predictors;
OSAP (Chen and Zimmermann) replicates 212 of them as monthly portfolios through 2025-12, with each
paper's publication year, so one pass covers most of the library.

**Decided:**

1. **D1 — one batch, R012's funnel:** each predictor's ex-micro long-short after publication;
   Benjamini–Hochberg at q = 10 % on the months through 2015, Holm at 5 % on 2016–2025, then the long
   leg against the market (+0.25 % a month, t 1.645) as a gate to a replay on the fleet's own data.
2. **D2 — ex-micro as the primary:** the fleet trades S&P 500 names; the original-paper, value-weighted
   and decile versions are reported, not barred.
3. **D3 — $0, a planner kit script,** run once after this pre-registration; nothing is built from it.

**Ruled out:**

- **QuantConnect's strategies one by one.** Weeks of work, each needing data this project lacks
  (survivorship-free small caps, point-in-time fundamentals), to re-measure what OSAP already gives.
- **Running them on QuantConnect's cloud with its data.** Needs an account in the operator's name, and
  its engine and fill model are not the fleet's.
- **Picking the library's best recent performers.** Its 3-month column is an out-of-sample Sharpe over
  one quarter, uncertain by about ±2; the best of 400 such numbers is the luckiest.
- **Jensen, Kelly and Pedersen's factor data** (R011's other source): a download form, and the same
  papers; OSAP is a direct download.

## DL-320 - Test the take-profit in falling markets on EXP-022's own arms, not on 2000-2009 stocks - status: DECIDED (planner, on the operator's *"that wud be great if we run an experiment"*, 2026-10-27); pre-registered as [EXP-037](research/experiments/EXP-037-does-a-take-profit-earn-more-than-the-stop-alone-in-falling-markets.md)

**Why.** EXP-022 found the take-profit behind the stop alone over 2017-2026, a mostly rising window.
The open question is whether falling markets turn the sign.

**Decided:** score EXP-022's sealed `target-25` against `stops-25` on the sessions whose previous SPY
close sits below its 200-session mean (404 of 2,445), with EXP-022's bootstrap; $0, no new run.

**Ruled out:**

- **A stock-level replay of 2000-02 and 2007-09.** The replay cache starts 2016-01-04, and Tiingo
  serves no prices for the names that failed then (LEH, BSC, ENRNQ answer with no dates; `WM` is now
  Waste Management): the test would drop the worst losers. Measured 2026-10-27.
- **Industry or ETF portfolios over 1926-2016.** Unseen and survivorship-free, but not the fleet's
  positions: their volatility and the fleet's stop and target widths do not carry over.
- **A new regime-switched arm now.** It needs harness code, and the cache is fully read; it follows
  only on H1.

**Limit, stated in the record:** EXP-022's per-year table was read on 2026-10-26, and 2022 holds half
the falling sessions, so the reading is not blind.

## DL-319 - Every idea is tested, strange ones included, through one funnel: state it first, discover with the false-discovery rate controlled, confirm on untouched data, then an economic bar - status: DECIDED (the operator, 2026-10-24: *"You should be able to come up with a theoretical foundation for testing. Let's test every idea (no matter how strange it may sound at first glance)"*; method by the planner, delegated); [R012](research/idea-testing-foundation/INDEX.md); batch 1 pre-registered as [EXP-029](research/experiments/EXP-029-do-calendar-and-natural-signals-move-the-us-market-over-a-century.md); **run 2026-10-24: one of 28 confirms (January small caps), none economic**

**Why.** Testing many ideas one by one, each at 5 %, guarantees false discoveries: of 100 ideas with no
effect, about five pass by luck. The operator wants breadth, so the bar has to scale with it.

**Decided:**

1. **D1 — the theory:** an edge comes from a risk premium, behaviour, flows, information or
   microstructure; cost, publication and luck kill it (R012 §1). The source sets the prior, not the bar.
2. **D2 — the funnel:** each batch is stated before its returns are computed; Benjamini–Hochberg at
   q = 10 % across the batch on a discovery period; Holm at 5 % on a confirmation period the discovery
   never touched; then a trade that must beat holding the market after a realistic cost.
3. **D3 — the catalogue in batches** by data (R012 §3): calendar and nature on a century of the US
   market first ($0), then the cross-section, events and filings, other markets.

**Ruled out:** a lower bar for plausible ideas (the operator asked that strange ideas be tested on equal
terms; the prior can rank what is tested next, never the bar); testing ideas one at a time at 5 %
(false discoveries grow with the number tested); reusing a confirmation period for a second look.

## DL-318 - Look outside single-stock picking: nine published strategies, each scored only after its publication - status: DECIDED (the operator, 2026-10-24: *"search promising strategies OUTSIDE THIS PROJECTS MENTALITY. need promising paths investigated, tests/experiments done and methods adopted/rejected"*; design delegated to the planner); **run 2026-10-24: no edge after publication in any of the nine; S1 and S4 DEFENCE, seven REJECTED**; pre-registered as [EXP-026](research/experiments/EXP-026-do-published-strategies-outside-stock-picking-still-work-after-publication.md)

**Why.** Every test so far sat in one frame (daily picking of single S&P 500 stocks), where nothing
carries and the literature says nothing should ([R011](research/where-an-edge-can-exist/INDEX.md)).
The operator asked for paths outside it, tested, with a verdict each.

**Decided (planner, delegated):**

1. **D1 — nine families, one strategy each, as published:** multi-asset trend (Faber), dual momentum
   (Antonacci), the Halloween calendar, long-only time-series momentum (Moskowitz, Ooi, Pedersen),
   industry momentum (Moskowitz, Grinblatt), leveraged trend (Gayed, Bilello), short volatility with a
   term-structure filter (after Simon, Campasano), crypto weekly momentum (Liu, Tsyvinski), unlevered
   risk parity (Asness, Frazzini, Pedersen).
2. **D2 — scored only after each one's publication**, with its published rules: out of sample by
   construction, nothing tuned, no holdout spent.
3. **D3 — three verdicts by code:** EDGE (Sharpe above its benchmark's, Bonferroni interval over nine,
   both halves, CAGR not lower), DEFENCE (drawdown at most 0.6 of the benchmark's for at most 3 points
   of CAGR), REJECT.
4. **D4 — free data only** (Tiingo ETFs, Cboe VIX/VIX3M, Coinbase BTC/ETH); a planner kit script,
   $0. An EDGE or DEFENCE result is built only as a paper-traded pack after the operator's word.

**Ruled out:** options strategies other than a filtered short-volatility ETF (no options history;
BXM/PUT already trailed SPY in EXP-025); futures carry and managed futures (Alpaca trades neither);
FOMC pre-announcement drift (needs a hand-built meeting calendar: a later candidate); tuning any
rule on these windows (it would spend the out-of-sample the publication dates give).

## DL-317 - With no skill in the entries, a management rule changes the shape of outcomes, not their mean; what is left is defence and cost - status: DECIDED (the operator, 2026-10-26: *"a paper test bed"*, Amendment 6, [ADR-0033](decisions/0033-the-fleet-is-a-paper-test-bed.md)); proposed by the planner 2026-10-24 12:30 AEDT; measured in [EXP-025](research/experiments/EXP-025-which-way-of-managing-a-position-guards-against-a-bad-future.md), an exploration, not a pre-registered test (the operator, 2026-10-24: *"what is left to do is to minimise risk of catastrophic losses. I want to explore managing funds via SEVERAL different methods to see what would win"*)

**Why.** After EXP-015, EXP-023 and EXP-024 no prediction carries. The operator asked what is left:
manage each ticket by hard rules so that a bad future cannot do catastrophic damage, try several ways
of doing it (sell at +1 %, sell after 7 days, buy a correlated ticket, hold Friday to Monday), and say
whether the project can be better than similar apps.

**Measured (EXP-025, $0; every S&P 500 member on every session as an entry, 2017–2026, plus SPY,
Cboe BXM/PUT and VIX back to 1993):**

- **No management rule earns more than holding.** The +1 % take-profit wins 79 % of trades and nets
  0.3 % a year at 5 bps against 11.8 % for a 20-session hold (difference [−17.2, −5.8]): its average
  loss is −3.43 % against a +1.04 % win. Selling after 7 days is neutral before cost.
- **A −5 % stop is the cheap guard for a ticket:** the worst 1 % of trades −33 % → −12 %, the worst
  day's batch −35 % → −7 %, at −3.2 points a year that the decade cannot tell from zero ([−7.1, +1.1]).
  It does not cap a gap (−46 % behind it); only a ticket's size does.
- **A trend guard is the guard for the book:** out while SPY closes below its 200-day average, it cut
  1994–2026's worst drawdown from −55 % to −28 % (dot-com −45 % → −22 %, 2008 −54 % → −13 %) at about
  2.7 points of CAGR a year, Sharpe 0.70 against 0.65. A VIX guard is not one (dot-com −53 %).
- **Overnight holding is the one pattern significant in both halves** (94 % of SPY's 1993–2026 log
  return came between close and open): at zero cost the market's return at 57 % of its volatility; at
  1 bp a side 4.6 % a year. A fund built on it (NSPY) closed after 13 months at −6.9 %, which our series
  reproduces.
- **The operator's other ideas do not carry:** Friday to Monday ≈ 0 since 2017 (its 1993–2016 premium
  has gone), correlated catch-up crosses zero and faded, the turn of the month adds nothing.

**Discovered constraint: the replay's decade rewards buying weakness, and the decade before it did
not.** SPY entries below the 200-day average returned +2.28 % over 20 sessions in 2017–2026 against
+0.24 % in 1994–2016. EXP-012's and EXP-013's gradients, EXP-023's weakness lean and the coming verdicts
of EXP-014 and EXP-022 all come from 2017–2026. A replay win that rests on buying dips is untested
against 2000–02 or 2008 and is not built on that window alone. EXP-022's arms stay sealed and unread:
no pipeline entry was used.

**Options (the planner's ranking):**

1. **A — defence as the goal (recommended).** The aim becomes *the market's return with half its
   crash*, not *beat the market*. First step: pre-register the trend guard on data nobody here has
   read (the S&P 500 1975–1993, non-US index histories), then measure its cost to this book in a replay
   arm after the fidelity PASS. The stop stays; a cap on each ticket's size bounds the gaps.
2. **B — the overnight hold, cost first.** Measure what SPY's opening and closing auctions cost against
   the bars, from Alpaca's trade prints ($0), before any capital decision.
3. **C — measure the fleet's real slippage.** Useful under every option: each verdict in EXP-025 turns
   on 5 against 25 bps a side.
4. **D — accept that there is no edge:** keep the fleet as a paper research harness and commit no
   capital.

**Ruled out (measured in EXP-025):**

- **Selling at +1 %, alone or with a stop:** behind holding, interval below zero.
- **A forced sale after 7 days:** neutral before cost, behind after it.
- **A Friday-to-Monday hold:** about nothing since 2017 and a loss after cost. DL-240 step 5's weekend
  holding profile is not worth building on this evidence.
- **Buying the laggard of a correlated pair:** does not carry, and its one lean faded between halves.
- **The turn of the month and a VIX guard:** nothing added; the VIX guard fails in a slow bear.
- **Selling options premium, as BXM and PUT do:** VIX overstated the next month 84 % of the time, yet
  both trailed SPY by 3.6–4.9 points a year since 2007 and still fell 35–39 % in 2008.
- **The pre-holiday session:** +20.7 bps [5.1, 35.6], but about ten sessions a year (+1 % a year net)
  and one of about 45 comparisons, the kind that passes by chance.

**Stays the operator's:** the goal (A against D) and every capital-risk rule (the guard, a size cap,
the overnight profile).

🔁 **Amendment 1, 2026-10-24 ~13:00 AEDT (planner), after the operator: *"actively research methods
that may work for us … what do people know that we do not"*, then *"I need a path that is at least
promising, otherwise we should abandon the project … for the first time I am having serious doubts
about viability of this project."*** Researched in [R011](research/where-an-edge-can-exist/INDEX.md).

- **The arena, not the method.** Chen and Welch (2026): published anomalies earned a median 7 bp a
  month in non-micro stocks after 2005, gone after costs. Microsoft's RD-Agent(Q), the automated form
  of this work, reads IC 0.016 on the NASDAQ 100 in 2024–2025 (its strong result is on Chinese large
  caps, 2017–2020). Our nulls are what the S&P 500 on public prices and news should give.
- **Option E, added and ranked first: the information path.** Insider open-market purchases (SEC Form
  4, free 2006 Q1 → 2026 Q3), then filing changes (*Lazy Prices*, EDGAR); possibly in mid and small
  caps. Never tested here; a different mechanism (insiders know more; inattention); what an agent fleet
  is for. Evidence strongest in smaller firms, thin for US large caps after 2010.
- **Test design.** Explore insider purchases on 2017–2021 only (2022–2026 neither downloaded nor read);
  pre-register EXP-026 on the sealed half only if a mean 20-session excess of at least +1 % after
  25 bps a side, positive in at least 4 of 5 years. **Proposed kill rule, to agree before anything is
  read:** a miss at either stage ends the search for a trading edge.
- **Ruled out, added:** adopting RD-Agent in this universe (more candidates in the same exhausted
  arena; no intervals, no correction for its loops); PEAD in large caps (Martineau: gone since 2006,
  contested); a better model of the same large-cap prices (Avramov, Cheng and Metzker: ML profits
  −62 % without micro caps).
- **Blocked on the operator:** the SEC refuses anonymous bulk downloads (403 measured); its fair-access
  policy needs a User-Agent naming a contact address, and only the operator may let one be sent.

🔁 **Amendment 2, 2026-10-24 ~13:10 AEDT — DECIDED by the operator.** Asked, after EXP-026 found no
edge in nine published strategies outside stock picking, whether to run the insider test as the last
attempt or stop now, and whether their address may go in the SEC header: *"ok on both"*.

- **The kill rule is agreed:** if no cell of the insider screen ([EXP-027](research/experiments/EXP-027-do-insiders-open-market-purchases-predict-the-next-month.md), 2017–2021) clears its bar, or
  its confirmation (EXP-028, 2022–2026, insider data not downloaded until pre-registered) fails, the
  search for a trading edge ends.
- **The SEC header** carries the operator's address for sec.gov only.
- **The screen widens R011's design by one universe**, stated before any outcome: beside S&P 500
  members, every issuer with a close of at least $5 and a 20-session median dollar volume of at least
  $2 million (benchmark IWM), because the literature finds the effect strongest in smaller firms; a
  test of the S&P 500 alone would test the idea where it is weakest.

🔁 **Amendment 3, 2026-10-24 13:50 AEDT — the kill rule applies.** [EXP-027](research/experiments/EXP-027-do-insiders-open-market-purchases-predict-the-next-month.md)'s screen: no
cell passes (net 20-session excess −0.52 % to +0.36 %; the nearest, S&P 500 clusters, +0.36 %
[−0.57, +1.40]). By the rule the operator agreed in Amendment 2, **the search for a trading edge
ends**: no EXP-028, no further signal tests. The 2022–2026 insider data was never downloaded.

- **What is settled:** across EXP-015, EXP-023, EXP-024, EXP-025, EXP-026, EXP-027 and R011, no rule
  built from public prices, news, exits, calendars, published allocations or insider filings showed an
  edge over holding the index after costs. The one robust finding is defence: a trend guard halves
  the worst drawdowns at 3–4 points of CAGR.
- **Still open, the operator's:** what the project is for now. The planner's reading of the options:
  (a) keep the fleet as a paper research harness, no capital (DL-317 D); (b) run capital, if any, as SPY
  with the 200-day guard (DL-317 A), a rule that needs one check and one order; (c) pause the fleet to
  stop its running costs; (d) keep the repository as the method's etalon, whose bar never required an
  edge. EXP-014's and EXP-022's sealed arms cost nothing to read on the fidelity PASS; reading them
  is not a new search.

🔁 **Amendment 4, 2026-10-24 (the operator) — the fleet keeps running and the search reopens.** Shown
the paper book (+2.07 % since its first trade on 2026-07-08, SPY +1.89 %; worst fall −6.56 % against
−3.38 %) and the options of Amendment 3: *"no, we are not pausing the fleet. We will have to find
another way. What about training an LLM with all the data we have?"* The kill rule of Amendment 2 is
set aside by the operator who agreed it; option (c) is ruled out.

- **Training an LLM on our data: the planner's answer, no.** (1) A model pretrained through 2024–2026
  has read the news and prices of the whole replay window, so any backtest on it is contaminated
  (R011: lookahead bias). (2) There is no signal for it to learn: the data's measured predictive
  content is about zero (EXP-015's LightGBM, EXP-023, EXP-024's FinBERT); a larger model fits noise.
  (3) The fleet's own record is about 75 sessions and some 100 closed trades, too few to train on.
- **The one LLM test with evidence behind it, proposed:** a model scoring headlines published after
  its training cutoff, as Lopez-Lira and Tang did with ChatGPT-3.5, still significant on 2024 news
  after the cutoff (R011). `gpt-3.5-turbo-0125` (training data to September 2021) and
  `gpt-4o-mini-2024-07-18` (to October 2023) are still served on the fleet's key *[measured
  2026-10-24, the models list]*; the Benzinga archive holds about 80,000 headlines a year naming
  S&P 500 members (2023: 82,811; 2024: 84,058; 2025: 82,319; 2026 to 10-23: 69,541). Scored on
  headlines after both the cutoff and the paper (May 2023 →), traded as the fleet can (the next open
  to that day's close). A paid run: waits on the operator's approval of a spend cap.

🔁 **Amendment 5, 2026-10-24 (the operator) — the headline test approved.** Asked whether the fleet's
next-open entry and the cost of one-day trades can be changed, then *"let's see if it works"* and
*"yes, i approve $20 for OpenAI"*. Pre-registered as [EXP-028](research/experiments/EXP-028-does-an-llm-reading-headlines-after-its-cutoff-predict-the-next-day.md).

- **Both can change, and the test locates the return first.** Alpaca takes closing-auction orders
  (`cls`) and extended-hours limit orders; a run before the close or an event-driven run could use
  them. The labels are read against four windows (overnight, the next day, from the close, from the
  open after an early read), so a build follows only where a return sits.
- **The model changed before any call was scored:** every GPT-3.5 model is retired on the fleet's key
  (404 measured); `gpt-4o-mini-2024-07-18` (training data to October 2023) is scored on headlines from
  2024-01-01. Estimate $1.40 via the Batch API.

🔁 **Amendment 6, 2026-10-26 15:23 AEDT — DECIDED by the operator: *"a paper test bed"*.** Shown EXP-014 (NO EDGE: the book earned what SPY earns at its exposure) and EXP-022 (CHAMPION HOLDS), both scored early and provisional until the fidelity PASS, and asked what the project is for, the operator chose option (a) of Amendment 3. Closed by [ADR-0033](decisions/0033-the-fleet-is-a-paper-test-bed.md).

- **Decided:** the fleet keeps trading the Alpaca paper account with no capital; the measure of done is the etalon bar (unattended, evidence that catches its own defects); the trading code stays (DL-315, EXP-022).
- **The search for an edge continues** (the operator, correcting the planner's reading that it had ended: *"NO, no, no .. we have not found it yet, so we are working on something else while we will find an edge"*). The test bed is the work meanwhile; the open lead is EXP-036's confirmation.
- **Ruled out:** (b) capital as SPY with the 200-day guard, until a new ADR; (c) a pause (already ruled out, Amendment 4); (d) the etalon alone is not a rival and is folded in; stopping the edge search (the operator).

## DL-316 - News sentiment is visible to the replay after all: the lexicon and FinBERT are tested on Alpaca's historical news, 2017-2026 - status: DECIDED (the operator, 2026-10-23 ~14:45 AEDT: *"pre-register this as EXP-024: FinBERT and the word-list scores, tested over 2017–2026 on Alpaca's historical news"*); pre-registered as [EXP-024](research/experiments/EXP-024-does-news-sentiment-rank-the-scanners-survivors.md) (Amendment 1 before the pilot); **run 2026-10-23: nothing carries, no code changes**; work-queue 138 closed; **section 8 decided by the operator 2026-10-24: no change**; amends [DL-315](design-log.md) D3

**Why.** The operator brought a conversation about finance-tuned models on Hugging Face and asked
whether anything in it gives an edge. The planner's reading: models that understand trading
vocabulary give none, because every competitor has that and the fleet's debaters already run on
`gpt-5.5` ([EXP-020](research/experiments/EXP-020-on-the-same-cases-does-gpt-5-5-know-the-hinge-as-opus-does.md),
[EXP-021](research/experiments/EXP-021-does-the-corrected-first-line-read-as-well-as-the-measured-one.md)).
One thing in it was usable: FinBERT, already the forecaster's challenger. With a historical news feed,
it and the lexicon champion can be tested in the replay. DL-315 D3 had put sentiment among *"what the
replay cannot see"*, to be measured forward over years.

**Measured, 2026-10-23:**

- **The feed:** Alpaca's News API (Benzinga) on the provider's key. A probe that counted and read no return, on 22 sessions two a year
  (2016-10 → 2026-08): each 7-day window held 2,429 to 8,364 items; 64 % of the survivors were
  served a headline and the lexicon's pillar would form on 33 %. The API's window
  admits items created before its start, so visibility must be decided on `created_at`. 1.0 % of items were updated more than an hour after creation (4.4 % at
  most in one week), and an item carries its latest headline.
  The provider does not read this feed today (`AlpacaDataSource.fetch_news` returns nothing).
- **The scorers:**
  - the lexicon: `subject_sentiment`, 7-day window, 20 newest headlines, min own 2, batch weights;
    the company table lists 99 tickers;
  - FinBERT: `FinBERTModel(model_ref="ProsusAI/finbert")` with no revision pinned; the cached
    revision is `4556d130` (2023-05-23). The Hub's 2026-10-12 commits add licence text, a README and
    safetensors. The weights are **CC BY-NC-SA 4.0, non-commercial**.
- **On this CPU:** FinBERT scores 35.6 headlines a second in batches of 32; batched and one at a time
  agree within 2.1e-7.
- **The panel:** the scored window 2017-01-03 → 2026-09-25 holds 2,446 sessions and 696,537 survivor
  rows.

**Decided (the operator; the design delegated to the planner):**

1. **D1 — test both scorers as the fleet reads them**, on EXP-015's survivors and target, with
   EXP-023's interval and test. H1 is the lexicon, H2 FinBERT, H3 FinBERT minus the lexicon, with Holm
   across the three.
2. **D2 — the scored window is 2017-01-03 → 2026-09-25.** No recorded experiment or scorecard has
   read either scorer against returns: S57's `sentiment_scorecard` compares them on live Finnhub
   news, and no reading of it is recorded in STATE, the work queue or the ledger. So no window is held
   back. The pilot is 2016-10-17 → 2016-12-30.
3. **D3 — FinBERT is pinned at `4556d130`** through the local snapshot. The fleet's unpinned
   reference is named, not changed.
4. **D4 — a planner's read-only scripts in the kit**, as in [DL-314](design-log.md) D4. The news and
   the scores stay in OneDrive and never go in the repo.
5. **D5 — what each outcome leads to is fixed before the run** (EXP-024 section 2). A lexicon that
   points the wrong way is a fix that outranks a feature. A FinBERT that beats the lexicon puts
   ADR-0002's promotion, and its non-commercial licence, before the operator.
6. **D6 — DL-315 D3 is amended:** the replay can see sentiment. Fundamentals stay on the forward
   route.

**Ruled out:**

- **A finance LLM as the scorer (FinMA, FinGPT, Qwen finance fine-tunes, the conversation's
  shortlist).** Its training text covers the window, so a backtest is biased by look-ahead and by
  the company's name (Glasserman and Lin, 2023). Only a forward test could measure one. Its
  vocabulary is what `gpt-5.5` already has.
- **Article bodies.** The live scorers read headlines only (`_parse_news`); scoring bodies would test
  a pillar the fleet does not have.
- **The vendor's sentiment number (Alpha Vantage, ADR-0002's amendment).** It is the vendor's method,
  and its history was not measured.
- **Waiting for the forward claims ledger alone.** It takes years, and this costs $0.
- **Filing text ("Lazy Prices", Cohen, Malloy and Nguyen, 2020).** Named as the next candidate. It
  needs a new source (EDGAR) and works at a quarterly horizon, so it is not this experiment.

**What it does not touch.** The fleet: `agents/analyst/` is a fidelity decision path, so nothing
changes before the PASS on any result. EXP-014 and EXP-022 stay sealed.

**Decided 2026-10-24 08:20 AEDT (the operator, on EXP-024 section 8's recommendation: *"yes, I agree
go for it"*):** nothing changes in the code.

- The sentiment pillar keeps its weight of 0.20 and the lexicon stays binding.
- FinBERT stays the advisory challenger.
- Sentiment is no longer an edge line; its shadow readings stay.
- The ADR that closes DL-315's line records the pillar's weight.
- FinBERT's non-commercial licence is recorded in ADR-0002 (amendment 2026-10-24).
- Its revision pin (`4556d130`) is work-queue 139. `agents/forecaster/` is not a fidelity decision
  path, so the pin waits only for GitHub Actions to unlock.

**Ruled out by the operator:** setting the pillar's weight to 0, since that is a decision-path change
that restarts the fidelity count, for no measured gain.

**Note 2026-10-26 (the planner): work-queue 139 closed, and a correction.** `0.131.04` (`b6e3eade`) pins `FinBERTModel` to `4556d130`. Closing it found that **FinBERT has never run, in the fleet or in the local pipeline**: no production path constructs `FinBERTModel`, and the forecaster's sentiment leg falls back to `FakeSentimentModel`. "FinBERT stays the advisory challenger" above names a class and its tests, not a running leg. The operator's call is work-queue 141 ([DRIFT-116](laws/drift-register.md)).

**Amendment 2026-10-26 (the operator: *"do 141 A for CODEX"*): work-queue 141 option A.** FinBERT is an offline research scorer, as EXP-024 used it; no fleet path runs it. The forecaster image installs a new `barrier` extra (`arch` only) in place of `forecaster` (torch 490 MB, transformers 57 MB, lightgbm out); the `forecaster` extra stays for research; a sentiment `Model` node names the model that scored, not `settings.model_ref`; `FORE-IDN-01`, `FORE-PERF-01` and ADR-0002 say so. **Ruled out:** (B) wire FinBERT as a fleet shadow leg (cost unmeasured, EXP-024 no signal); (C) leave it (547 MB unused, a law that says something false). Spec: [chore-forecaster-image-without-torch](sprints/chore-forecaster-image-without-torch.md), built by Codex.

**Builder record 2026-11-12 (same chore):** choose `neutral-fake-sentiment` as the fake's structural ref; keep settings.model_ref as the FinBERT load name. Reject changing that default as a provenance fix: injected scorers may differ. No contracts or return-label change; add ref to the existing raising test double to preserve its port conformance. Offline lock/cache and closure results are reported in the chore, never inferred from the all-extras venv.

**Merged and deployed 2026-11-12 (the planner; the operator: *"depoy it"*):** `0.131.06` (`3956050c`, tag `v0.131.06`, GATE PROVEN), deployed as `s289a` (image-only retag, packs unchanged, rollback `s288`); the forecaster image reads 344 → 117 MB compressed. DRIFT-116 CORRECTED; the return leg's twin filed as DRIFT-117. Work-queue 141 CLOSED.

## DL-315 - If EXP-014 finds no edge, the price-only ranking stays in the code and its research line closes - status: CLOSED 2026-10-27 by [ADR-0034](decisions/0034-the-price-only-ranking-stays-and-its-line-closes.md) (EXP-014 final on the fidelity PASS: NO EDGE); DECIDED (the operator, 2026-10-23 07:11 AEDT, on the planner's recommendation: *"no edge → keep the code, close the line."*); applies when EXP-014 scores (work-queue 82); follows [EXP-015](research/experiments/EXP-015-price-only-ensemble-vs-technical-score.md) and [EXP-023](research/experiments/EXP-023-which-of-the-technical-scores-rules-carry-its-rank-ic.md)

**Why.** EXP-023 section 7 left the price-only ranking's future to the operator once EXP-014
scores. Fixing the consequence now, while every EXP-014 arm is sealed and unread, means its verdict
applies the rule without a second discussion, and the rule cannot lean on what the arms show.

**Measured (EXP-015, EXP-023):**

- **The score:** the technical score's mean rank IC at 10 sessions is −0.0099 over 1,761 sessions,
  95 % interval [−0.0175, +0.0119]. On EXP-015's holdout its net top decile over 43 rebalances
  returned −3.1 % (gross +16.3 %).
- **Its parts:** none of the 16 components carries after Holm. The scanner's selection beats the
  members it turns away by +0.06 % over 10 sessions, interval [−0.13 %, +0.31 %].
- **The one lean:** the three weakness rules clear of zero unadjusted on 2018–2024
  (`bollinger_position` +0.0094, `williams_r` +0.0103, `nw_deviation_pct` +0.0116) read +0.0007,
  −0.0013 and +0.0029 on 2025 → (reported, not tested).

**Decided (the operator):**

1. **D1 — on EXP-014's H0, either reading (behind or indistinguishable), the ranking code stays as
   it is.** `agents/analyst/` and `agents/scanner/` do not change. No re-weighted technical score,
   no reversal-score pre-registration, no ensemble.
2. **D2 — the line closes in an ADR** written with EXP-014's verdict. It also closes the
   reversal-score shape EXP-023 section 7 left open.
3. **D3 — edge work moves elsewhere:** to the exits ([EXP-022](research/experiments/EXP-022-does-an-exit-besides-the-stop-make-the-book-earn-more.md)), and to what the replay cannot
   see, fundamentals and sentiment in the live composite, measured forward through the claims
   ledger (work-queue 92).
4. **D4 — H1 and H2 follow EXP-014's own pre-registration, unchanged.** On H2 the ranking switches
   to the pillar that carries. On H1 the pipeline stays; since the ranking shows no skill, its edge
   is read as sizing, stops or exposure, and EXP-022 names the exit.

**Ruled out (the planner's reasons, which the operator accepted):**

- **A reversal score on sessions after 2026-09-25.** The lean had already faded on 2025 →. Seven
  years gave an interval of about ±0.015, so one year gives about ±0.04 *[estimate, scaled by
  √(1761/250)]*: years to confirm +0.01. And +0.01 is worth about 0.1 % per 10 sessions to a
  top-decile pick (IC × a cross-sectional spread of about 5.5 % × the top decile's mean z of 1.75)
  against 0.5 % a round trip at 25 bps a side *[estimate, not measured]*.
- **EXP-015's LightGBM ensemble.** It failed walk-forward bars 1 and 2; its holdout (+28.6 % net)
  has been read once and is spent.
- **Removing the ranking, or picking at random.** Nothing gained, and `agents/analyst/` is a
  decision path: the change would restart the fidelity count.
- **Re-weighting the rules.** EXP-023 section 7 rules it out: every cached session has been read.

**What it does not touch.** The etalon bar (unattended trading, an evidence discipline that
catches its own defects): this finding is the discipline working and blocks nothing. It does mean
the trading pack has no demonstrated stock-picking skill.

**Amended 2026-10-23 ([DL-316](design-log.md)):** D3's sentiment half is visible to the replay
after all, through Alpaca's historical news, and is tested in
[EXP-024](research/experiments/EXP-024-does-news-sentiment-rank-the-scanners-survivors.md).
Fundamentals stay on the forward route. **Result, 2026-10-23:** neither the lexicon nor FinBERT
carries at 10 sessions on Benzinga's news; D3's sentiment half is answered for the replay.
**Decided 2026-10-24 (the operator, [DL-316](design-log.md)):** sentiment is no longer an edge line,
though its shadow readings stay. D2's closing ADR also records that the sentiment pillar keeps its
weight of 0.20.

## DL-314 - The technical score's near-zero IC is followed up by taking it apart, not by changing it - status: DECIDED (planner, 2026-10-23 01:30 AEDT); run 2026-10-23, nothing carries; pre-registered as [EXP-023](research/experiments/EXP-023-which-of-the-technical-scores-rules-carry-its-rank-ic.md); work-queue 137 (the operator, 2026-10-23, on EXP-015's reading of the technical score: *"yes it is"*, worth a follow-up for the edge question)

**Why.** [EXP-015](research/experiments/EXP-015-price-only-ensemble-vs-technical-score.md) reported the
analyst's technical score at a mean rank IC of −0.0099 over 2018–2024 and −0.0070 on 2025 →, on the
scanner's survivors, at 10 sessions. In the price-only replay that score is the whole ranking.
It is `0.8 × mean(15 banded rules) + 0.2 × relative strength`. Four of the rules reward trend and
five reward weakness, so an equal-weight mean can cancel what its parts know.

**Measured, 2026-10-23:**

- **The blend:** `agents/analyst/domain/scoring.py` `_apply_relative_strength`; weight 0.20
  (`relative_strength_weight`).
- **The 15 rule names:** `technical_rules*.py`.
- **Decision paths:** `agents/analyst/` and `agents/scanner/` are both fidelity decision paths
  (`scripts/replay_fidelity_git.py`).
- **Reusable code:** EXP-015's panel holds every survivor row's target and score;
  `exp015_ranks.session_ic` and `exp015_rule.interval` take any per-session series.

**Decided (planner, delegated):**

1. **D1 — measure, do not change.** EXP-023 decomposes the score into its 16 components and tests
   each one's IC, with Holm across the 16 at a family-wise 5 %. It also asks whether the scanner's
   filter picks names that beat the members it turns away.
2. **D2 — the same evidence as EXP-015:** the same survivors, target, scored window (2018–2024),
   sessions and interval. 2025 → is reported apart, since EXP-015 has read it in aggregate.
3. **D3 — an alignment stop.** Every survivor row's recomputed score, and the blend rebuilt from its
   components, must equal EXP-015's panel; a mismatch stops the run unscored.
4. **D4 — a planner's read-only script**, kept in the kit and verbatim in the record's Appendix S
   (the template's route for an experiment's scripts). It reuses the tested `scripts/exp015_*`
   functions; no repo code changes.
5. **D5 — what each outcome leads to is fixed before the run** (EXP-023 section 7). Components that
   carry with opposite signs lead to a new pre-registration on sessions after 2026-09-25. None
   carrying hands the pillar's future to the operator after EXP-014 scores. A carrying filter says
   where price-only information lives.

**Ruled out:**

- **Re-weighting or flipping rules now.** `agents/analyst/` is a decision path: a change restarts
  the fidelity count, which EXP-014 and EXP-022 wait on.
- **Fitting new weights on 2018–2026 and declaring them.** Every cached session has now been read;
  weights fitted there have no unseen data to prove them on.
- **A Codex sprint for the tooling.** A descriptive read on functions already tested does not earn
  a spec, a prototype and a review cycle. The operator can redirect.
- **The live composite (fundamentals and sentiment).** The replay is price-only, and the live graph
  holds too few scored sessions.
- **An unadjusted 5 % per component.** About 0.8 of the 16 would carry by chance.

## DL-313 - EXP-015's tooling: the panel offers each session as the replay does, the baseline is the analyst's own score, and the holdout can be touched once - status: DECIDED (planner, 2026-10-22 16:20 AEDT); specced as [S289](sprints/sprint-289-exp-015-has-the-tooling-its-pre-registration-fixes.md), merged 2026-10-22 (`1c91c21e`); run 2026-10-23, EXP-015 FAIL; work-queue 90 (the operator, 2026-10-22: *"create a sprint for codex to create tooling for 015"*)

**Why.** [EXP-015](research/experiments/EXP-015-price-only-ensemble-vs-technical-score.md) was
pre-registered on 2026-09-27 ([DL-236](design-log.md)) and has no code. It does not wait for the
fidelity PASS, and its tooling is scripts only, so it moves while the count runs. Its *Process* fixes
the data, target, baseline, features, models, folds, holdout, metrics, bar and control; it leaves a
few choices open. They are made here, before any fit, so the first fit reads no result.

**Measured, 2026-10-22** (the spec's table): the analyst's per-name score is `score_candidate`'s
`technical_score` (the rule score blended with relative strength at the pack's 0.20); the pack caps
the analyst at 25 candidates; one `score_candidate` call takes 2.43 ms; LightGBM is in the
`forecaster` extra only, scikit-learn in no environment, SciPy not in CI; four known adjustment
errors (TGNA, RTX, APTV, SW).

**Decided (planner, delegated):**

1. **D1 — the panel offers each session as the replay does.** Members by point-in-time episode, the
   fleet's declared lookback window, the history rule (`offer_lines`), then `apply_filters` with the
   pack's settings and SIP volume. **Primary** = every survivor (the pre-registration's universe, not
   the analyst's capped 25). **Secondary** = an offered member with at least 253 bars of its own.
2. **D2 — the baseline is `score_candidate(...).technical_score`**, with no fundamentals and no news
   (the replay is price-only): the score the S235 replay's recommendations carry. Not raw
   `score_technical` (that is not the score the fleet ranks with); not `score_candidates` (it scores
   only the capped 25).
3. **D3 — the features the list names without a definition:** windows count the line's own bars;
   volatility is the standard deviation of daily log returns (ddof 1); ATR % is the 14-bar mean true
   range over the close; beta and residual volatility are the 60-bar OLS of daily simple returns on
   SPY's; volume ratios are means; dollar volume is the 20-bar mean of close × volume; `rs_120` is
   (1 + r) / (1 + r_SPY) − 1. *Found:* `rs_120` ranks identically to `ret_120` within a session; it
   stays, because the list is frozen.
4. **D4 — missing values.** A feature without its history is NaN and ranks 0.5; a line without a
   sector gets 0.5 for the five sector features (13 % of symbols, named in DL-236); a row without a
   forward bar on d+1 or d+h has no target and leaves the IC and the portfolios (counted).
5. **D5 — the four adjustment errors.** A move masks a line's features for 252 sessions from it and
   its targets when (d, d + 20] holds it. Real events (bank runs, bankruptcies) stay.
6. **D6 — ranks and the IC.** Ranks average ties and scale to [0, 1]; a session's IC needs ten names
   and inputs that are not flat.
7. **D7 — LightGBM** through its native API (scikit-learn is installed nowhere), the six settings as
   written plus `objective` regression, `deterministic`, one thread, `force_col_wise` and silence:
   reproducibility, not tuning. Its target is the per-session rank of the forward excess, ridge's
   target (the pre-registration names ridge's only).
8. **D8 — the composite.** A feature's sign is +1 when its mean train IC is at least 0, else −1; the
   prediction is the mean of sign × (rank − 0.5).
9. **D9 — the folds.** Train from the panel's first session to fifteen sessions before the test's
   first (purge 10, embargo 5); seven annual tests 2018 to 2024; the holdout 2025-01-02 to the last
   session, trained the same way.
10. **D10 — inference and the bar.** Bar 1's point is the mean IC difference over every walk-forward
    test session; its interval is S250's stationary bootstrap (block 20, 10,000, seed 0) of the mean
    of every 10th session's difference, pooled in date order. Bar 2 compares fold means. Bar 3: the
    holdout's mean difference above 0 and its net compounded top decile ahead. The long-only top
    decile: every 10th test session, the top ceil(n / 10) names, equal weight, 25 bps on each unit of
    weight traded, no charge for a final exit. The control shuffles each session's forward returns
    among its rows (seed 0) and passes when its interval contains 0; a failure is `STOPPED`.
11. **D11 — three stages, outside the repo.** `panel` writes `panel.npz` and `panel.json` (commit,
    cache checksums, the panel's own digest, since a zip's bytes carry its time); `walk-forward`
    writes `walk_forward.json` and `.md` and prints the file's SHA-256; `holdout` refuses a second
    touch, a SHA-256 that is not the recorded one, and a `STOPPED` walk-forward. Each refuses a dirty
    tree.
12. **D12 — no bump, no deploy:** scripts and tests only (S281's and S282's precedent).

**Ruled out.** *Re-implement the technical score* — the pre-registration forbids it. *Score the
capped 25* — the universe is the survivors. *scikit-learn's LightGBM wrapper* — not installed.
*A CSV panel* — about 1.2 M rows, slow to read and large. *Drop rows with any NaN feature* — the
universe would differ by feature. *A pilot inside the scored folds* — the F1 pilot stays in 2016–17.
*Real LightGBM in CI* — it is not installed; a stub trainer and a stand-in module prove the call.

**Named, not built.** The run itself (planner, after the merge, one heavy job at a time); the shadow
loop a pass would feed; live shadowing (work-queue 89).

## DL-312 - each barrier claim states its return: the expected return to its first barrier or tenth close, the tenth close's worst case, each barrier's median session; its settlement records what happened - status: MEASURED and DECIDED (planner, 2026-10-21 19:20 AEDT); work-queue 92; specced as [S288](sprints/sprint-288-each-claim-states-its-return.md), merged as `0.131.00` (`83c4da27`) and deployed as `s288` 2026-10-21; the operator, 2026-10-21: *"create another sprint for 92"*, then, offered the choice, *"Each claim states its return (Recommended)"* over a notice on the night a held name passes its target and a retention rule for `BarrierHistory`

**Why.** [DL-240](design-log.md) reads each name as a distribution: *"the chance it reaches its target first, its stop first, or neither, and the return in each case"*, and the book as their aggregate, *"an expected return and a left tail"*. Since S239 a claim states the three chances only, and since S286 there is one on every held name. The PM's sizing over distributions, the last step of item 92 and the operator's policy, needs a return per name; the take-profit and time exit that follow EXP-022 need to know how long a target takes. Every step that sells waits for EXP-022; this one does not: forecaster only, shadow, no decision path, so it deploys while the fidelity count runs.

**Measured, 2026-10-21, read-only, no vendor or LLM call** (scripts and outputs: OneDrive `trading-agents-data/wq92ret-2026-10-21/`).

- *The paths are already simulated and thrown away.* `garch_path_probs` (`agents/forecaster/domain/barrier_garch.py`) builds 1,000 paths of 10 sessions, each session's prior close, high and low and the path's tenth close, and returns the three shares only.
- *The settled ledger, re-simulated* (`measure/wq92ret_ledger.py`, then `s288_f1.py` part 2 on the frozen `ledger_2026-10-21.json`). 25 claims are settled on the live graph (`as_of` 2026-09-28 to 2026-10-05, 6 dates). Each claim's stored seed and GARCH parameters on the bars of the history it names give back its stored probabilities on 25 of 25, so the figures below are what each claim would have said. The declared expected return averages **+0.50 %** (+0.02 % to +1.15 %); the return realised by the outcome's rule averages **+0.16 %**; the bias is **−0.34 %, interval −1.80 % to +1.73 %** (EXP-018's date bootstrap over 6 dates). **0 of 25** tenth closes fell below their declared 5th percentile (1.25 expected). Targets came later than the model's median session on 7 of 10, stops sooner on 7 of 10.
- *The 5th percentile of the claim's own return is its stop on 25 of 25*: the return to the first barrier has a point mass at minus the stop, so its tail says nothing the stop does not. The tenth close's return with the barriers ignored keeps a tail: its 5th percentile averages −8.4 % on the held book.
- *The held book on 2026-10-20* (S286's frozen book and its history, the real GARCH fit, `s288_f1.py` part 1): the 32 held claims' expected return averages **+0.41 %** (DOW −0.58 % to NVDA +1.18 %); **4 of 32 expect a loss** to their first barrier (DOW, TMO, AAPL, PFE). The prototype's probabilities equal main's on all 35 claims (digest `43c45020da6e057d`, the same 2 designed refusals).
- *[ASSUMED — not measured]* that the figures have skill. 25 settled claims on 6 dates, and the bias's interval spans zero; the scorecard reports them and nothing reads them.

**Decided.**

- **D1. Each claim, a buy's or a held name's, states four figures from its own paths**, fractions of its close: `expected_return`, the mean return to the first barrier or the tenth close (minus `stop_pct` where the stop comes first, `target_pct` where the target does, else the tenth close's return; first touches by EXP-018's rule, the low first); `close_return_p05`, the tenth close's return at its 5th percentile with the barriers ignored; `sessions_to_target` and `sessions_to_stop`, the median session (1 to 10) of that barrier's first touch over the paths it comes first on, null when none. The three probabilities do not move.
- **D2. One simulation.** `garch_paths` is EXP-018's loop returning its arrays and the tenth close; `garch_path_probs` keeps its signature and counts them; the figures (`domain/barrier_returns.py`, new) read the same arrays. A test reads the experiment's own loop from the frozen record, its last line returning the arrays, as the oracle.
- **D3. The settlement records what happened by the same rule:** `realised_return` (minus `stop_pct`, `target_pct`, or the tenth close over the settling close, less 1, by the outcome), `close_return` (that tenth close's return, whatever the outcome) and `outcome_session` (1 to 10; null for neither); a void records none. They are the model's figures, not a fill's: a stop gapped through still realises minus `stop_pct`.
- **D4. The scorecard's return scores** over the settled claims that stated their figures and whose settlement recorded a realised return: `return_settled`, `declared_return`, `realised_return`, `return_bias` with `return_bias_lo` / `return_bias_hi` (the skill's date bootstrap: same draws, same seed; absent under two dates) and `close_below_p05`. None until such a claim settles, so the buys' metrics read exactly as S241's until about ten sessions after the deploy; held claims' under `held_`. The sessions are recorded, not scored.
- **D5. `model_version` stays `1.0.0`.** The probabilities' arithmetic is unchanged, and the figures are new properties: the graph appends a new property and refuses only a changed one, so a rerun on a claim stated before the deploy gains the figures from the same paths. A new version would refuse that rerun.
- **D6. Law and version.** Forecaster v1.12: new `FORE-OUT-11` (the figures and the realised figures) and `FORE-OUT-12` (the return scores); `FORE-OUT-07` and `FORE-OUT-08` name the new fields; 28 / 55 → 30 / 57. Two existing tests pin the exact field sets and gain the new names (`test_barrier_claim.py::_CLAIM_FIELDS`, `test_barrier_settlement_record.py`). MINOR `0.131.00`.
- **D7. Deploy: `deploy-agents.ps1 -Action vocabulary` first** (seven properties: four on `BarrierForecast`, three on `BarrierSettlement`), then an image-only retag. The change is in `agents/forecaster/`, the vocabulary pack, the law and tests: no fidelity decision path, so the count holds. Rollback `s287`.

**Ruled out.**

- *The claim's own return's 5th percentile as the worst case:* the stop on 25 of 25.
- *The return if neither, as a property:* `expected_return` and the probabilities imply it.
- *The return under today's policy (stop only, no target exit):* EXP-022's question, answered on the replay with real exits; the claim's outcomes are its barriers'.
- *The book's tail from the names' figures:* each name's paths are drawn independently, so their tails cannot be summed; a joint simulation (one resampled date across names) is its own design.
- *A second simulation for the figures:* two loops can drift apart, and the figures must describe the paths the probabilities were counted on.
- *A new model version:* refuses a rerun on a claim stated before the deploy.
- *Scoring the sessions now:* 10 target and 10 stop outcomes in the ledger.

**Named, not built.** The book's expected 10-session gain in dollars in the brief and on the dashboard (an expectation adds across names without their correlation); the book's left tail by a joint simulation; scoring the sessions; the PM's sizing over the figures (the operator's policy, after EXP-022).

## DL-311 - the brief and the dashboard show the book's odds: the names past their target, their gain now and at their stops, and the held forecast - status: MEASURED and DECIDED (planner, 2026-10-21 15:35 AEDT); work-queue 92; specced as [S287](sprints/sprint-287-the-brief-shows-the-books-odds.md), merged as `0.130.00` (`40ef6bfd`) and deployed as `s287` 2026-10-21; the operator, 2026-10-21: *"let's ceate anoher sprint for 91"*, then *"the last (S286) was for 91, right?"* (it was 92; read as 92, the track S286 is on), then, offered the choice, *"Show the book's odds (Recommended)"* over a forecast-exit replay experiment and a take-profit built switched off

**Why.** Every step of item 92 that sells waits for EXP-022, and EXP-022 waits for the fidelity PASS ([DL-237](design-log.md)). From tonight S286 states a barrier claim on every held name, and nothing shows it: the claims sit in the graph until the first ones settle about ten sessions on. The operator's question for 92 is *"we need to sell at profit"*; the brief is what they read each day, and it says nothing of the book. This sprint puts the held claims, and what the names past their target stand to give back, in the brief and on the dashboard, with no decision path, so it deploys while the count runs. Offered beside it, and not chosen: a replay arm that exits on the held forecast (the model's only edge is its long-run mean, so a weak result was expected) and a take-profit built switched off (the early replay runs lean to stops-only: on S281's proof window every exit arm ended below it, and S282's 2016 pilot read CHAMPION HOLDS).

**Measured, 2026-10-21, read-only, no vendor or LLM call** (scripts and outputs: OneDrive `trading-agents-data/wq92odds-2026-10-21/`).

- *What the operator reads today.* The brief's lines are the verdict, equity, scoreboard, orders, fills, the container and LLM lines and needs-you (`orchestration/daily_brief_text.py::compose_brief`); none names a held name's price, stop or target. The dashboard's positions panel shows graph against broker quantity only (`projections_state.run_positions`).
- *The held claims carry every figure the lines need* (`agents/forecaster/barrier_store.py::write_claim`): `entry_close` (the claim's close), `stop_price`, `target_price`, `target_basis` (`rebased` once the close is at or past the declared target), the three probabilities and `horizon_sessions`; the key is `barrier-garch-v1:held:{ticker}:{as_of}`. One `Position` listing and one keyed read per held name (34) answer the brief; no claim listing.
- *The book on 2026-10-20*, S286's frozen book with the claims S286's forecaster stated on it (frozen once by `s287_freeze_claims.py`: 35 claims, 32 held, the same two refusals as S286's F1, PM's failed fit and UNH's missing target): 13 of 34 past their target, **+$1,229.08 now, +$484.12 of it above target, −$592.89 at their stops**: falling to their stops gives back $1,821.97, more than their gain, because every stop stays at its entry less its width. The forecast for the next 10 sessions sums to 13.3 names at target first, 4.3 at stop first, 14.4 neither, over 32; 5 names are likelier to stop than to target (TGT 61 %, NVDA 57 %, GOOG 43 %, TXN 35 %, CAT 28 %). These are DL-310's numbers to the cent.
- *The dispatcher job cannot load forecaster code.* Its image syncs `--extra runtime --no-dev` and copies no `agents/forecaster/` module; numpy is a dev dependency only (`orchestration/Dockerfile`, `pyproject.toml`) *[measured by reading, 2026-10-21; the image was not built]*.
- *The held odds are unscored.* No held claim settles before about 2026-11-04; on buy claims S241's F4 found the stop first 47.6 % of the time against 29.4 % declared, so the stop count may read low.
- *[ASSUMED — not measured]* The held claims exist when the brief is sent (the first fire after the run's `Snapshot`). The forecaster answered last night's buy claims within the run; S286's F2 on `sched-2026-10-21` shows the held ones' `created_at` against the `Snapshot`'s. If they are late, the brief says `no forecast for <session>`, visibly.

**Decided.**

- **D1. A finished brief carries the book's lines after the fills and before the container and LLM lines; a RED brief carries none.** One line with no claim for the session (`Book: 34 held · no forecast for 2026-10-20`), else two.
- **D2. The book is the active Positions by ticker** (lots summed: quantity, and quantity × `opened_price_cents`), **each joined to its held claim for the run's session**, read by key; the session is the `RunRequest`'s `requested_at`, the day the claims are keyed by.
- **D3. The first line is about the names past their target** (`target_basis` `rebased`): how many, their gain now, the part above the target, and their gain at their stops (`Book: 34 held · 13 past their target: +$1,229.08 now (+$484.12 above target), −$592.89 at their stops`), or `none past its target`.
- **D4. The second line is the forecast's distribution over the book**: the sums of the three probabilities to one decimal (the expected count at target first, stop first, neither), the names likelier to stop than to target (three named with their chance, the rest counted), the held names with no claim (four named, the rest counted), marked `not yet scored`.
- **D5. A claim that lacks a figure, or holds one that is not a number, is no claim**: the name is listed under no forecast and the brief still goes. A `RunRequest` whose `requested_at` is no date is a `BriefDataError` naming the field, the brief's existing rule (`DSP-OUT-06`).
- **D6. The dashboard's book panel prints the brief's own lines**, then one row per held name (close, stop, target, past target, the three chances, gain), the likeliest to reach its stop first on top and the names with no claim last. It reads only.
- **D7. The dispatcher names the claim's label, key prefix and basis itself** (`orchestration/book_odds.py`), and a test pins them equal to the forecaster's: importing them would load forecaster code and numpy into an image that has neither.
- **D8. Law and version.** Dispatcher v1.8: new `DSP-OUT-10`; `DSP-DEP-01` and `CAP` amended for the `Position` and `BarrierForecast` reads; `DSP-OUT-09` moves back under Outputs (since v1.4 it sat under the Prohibitions heading); 46 / 49 → 47 / 50. Surfaces v1.9: new `SRF-OUT-09`; the test-plan's status line, left at v1.6 by v1.7 and v1.8, aligned; 31 / 38 → 32 / 39. MINOR `0.130.00`.
- **D9. Deploy: an image-only retag; the fidelity count holds.** The change is in `orchestration/` (two new modules, the brief's facts and text, the dispatcher's `Dockerfile` copying the two) and `surfaces/dashboard/`; no fidelity decision path, no graph write, no vocabulary or env change. The dashboard runs locally: restart it.

**Ruled out.**

- *The drop to the stops (−$1,821.97) as the figure.* Larger, but it hides that the winners would end as losses; the gain at the stops says it.
- *Naming the names past their target in the brief.* Thirteen names is no glance; the dashboard lists them.
- *A line per held name.* Thirty-four lines.
- *The run's broker snapshot as the book.* DL-310's reason: its holdings carry no position_ref, and the active Positions are what the claims were stated for.
- *Recomputing the barriers from the broker's prices.* The odds stand on the claim's own close, stop and target.
- *The held scorecard's skill in the odds line now.* No held claim has settled.
- *Importing the forecaster's constants.* D7.

**Named, not built.** The held scorecard's skill in the odds line once held claims settle; a notice on the night a name crosses its target; the declared target beside a rebased one on the dashboard; the book in the dashboard chat's context bundle.

## DL-310 - every held name gets a barrier claim each night, on its live stop and declared target - status: MEASURED and DECIDED (planner, 2026-10-21 12:00 AEDT); work-queue 92; specced as [S286](sprints/sprint-286-each-held-name-is-forecast-each-night.md), merged as `0.129.00` (`d4b10c75`) and deployed as `s286` 2026-10-21; the operator, 2026-10-21: *"let's contiue 92"*, then, offered the choice, *"Forecast held names (Recommended)"* over a live take-profit now

**Why.** Item 92's next gated step, the exit experiment [EXP-022](research/experiments/EXP-022-does-an-exit-besides-the-stop-make-the-book-earn-more.md), waits for the fidelity PASS ([DL-237](design-log.md)): `sched-2026-10-20` is session 1 of 4, with 2 of the 10 judged PM recommendations. [DL-240](design-log.md)'s order holds (measure, the exit experiment, then build), and its amendment names the daily re-read of held names as what feeds the exits; the planner's list for 92 puts "a daily distribution for held names" at one sprint. It is the one part of 92 that does not wait on EXP-022's verdict and touches no fidelity decision path, so it can be built and deployed while the count runs, and it gives the barrier ledger about 34 claims a night where buys give about 2.

**Measured, 2026-10-21, read-only, no LLM call** (scripts and outputs: OneDrive `trading-agents-data/wq92held-2026-10-21/`).

- *The book after `sched-2026-10-20`.* 34 held names, all broker-adopted. **13 closed above the target their buy declared** (COP +17.3 % on entry against a 5.0 % target; CVX, MO, PFE, XOM, WMT, DOW, AMGN, ABBV, GILD, LIN, MET, MRK), with $1,229 of unrealised gain on those 13 ($745 up to their targets, $484 above them) and their stops 2.9 % to 7.1 % below entry, so falling to the stops would give back $1,822. The book's unrealised P/L was $1,697 on $102,085 of equity. Nothing sells at a profit (row 92).
- *The graph gives each held name's plan without the broker.* The newest `BrokerStopOrder` under the holding's position_ref equals the broker's open stop on 34 of 34. The declared target is the `target_pct` of the `OrderIntent` the holding's one exact lineage buy executed, on 33 of 34 (UNH, the S280 partial fill, has none). A buy's `OrderIntent.position_ref` is `None`, so the link runs Fill → `EXECUTES`, by the rule `contracts/stop_width.py` reads stops ([DL-222, DL-223](design-log-archive/DL-176-to-223.md)).
- *Cost.* A GARCH fit and 1,000 paths take about 0.04 s a name after a first import of about 9 s; the forecaster answered last night's three claim requests 0.1 to 0.2 s apart. A `BarrierHistory` is about 36 KB of JSON a ticker, so about 1.3 MB a night with the held names; the graph database is 123 MB, `MarketData` 47 MB of it (about 500 KB a night). Read once a claim, the history would be about 47 MB a night; and the settlement pass lists every claim and every settlement on each pass, a listing that would now grow about 17 times faster.
- *The extreme-move guard* cannot fire on fewer than 66 tickers (√(n−1) against 8σ); buys and held names together were 36.
- *F1 on the prototype* (the book frozen to JSON, bars to 2026-10-20 from Alpaca, the real GARCH): 34 held requests, 32 held claims, 2 designed refusals (PM: the fit failed; UNH: no declared target), the three buy claims as before; byte for byte the same on a second run.

**Decided.**

- **D1. Every name the book holds gets one claim per run**, beside the buys', from the same `AnalystRun`, the same `BarrierHistory`, the same model and horizon. The book is `contracts.positions`' active Positions (the book the analyst scored). A run waits for its history while the book holds a name, with or without a buy.
- **D2. Barriers: the live stop and the declared target, measured from the claim's own close.** The stop is the newest placement under the position_ref unless cancelled or replaced; the target is the lineage buy's `OrderIntent.target_pct` (a PM-lineage Position's own), as a price from the entry. Once the close is at or past the target, the declared width again from the close (`target_basis: rebased`), so the 13 names past their target still get a distribution. The poll sends prices; the claim converts them on its own last close, the close its settlement reads.
- **D3. Refusals.** No live stop, no declared target, or a close at or below the stop: designed (a warning). A price that is not positive or a width outside (0, 1]: an error. Every held name gets a request, so each one is a claim or a named refusal.
- **D4. A held claim is keyed `barrier-garch-v1:held:{ticker}:{as_of}`** and carries five new properties, declared in the vocabulary pack: `subject_kind`, `target_basis`, `stop_price`, `target_price`, `declared_target_pct`. Buy claims are unchanged.
- **D5. The provider's history holds the barrier buys, then each held name, once each, in its one request** (`PROV-TRG-04`, `PROV-OUT-08`).
- **D6. Reads stay bounded.** The forecaster holds the last `BarrierHistory` it read, by key (one read per run per process; a key with no node yet is never held). The settlement pass finds the open claims by key and edge, never listing every claim or settlement; a settlement written without its edge is linked on the next pass, never settled twice.
- **D7. The scorecard keeps the buys' metrics as they are** (S241's F4 numbers keep their meaning) and reports held claims under `held_` once one exists, against the same climatology. A yardstick of their own for held claims is item 99's question.
- **D8. The target's lineage rule is imported, not copied:** `_equals_holding` from `contracts/stop_width.py`. A public `decided_target_pct` there would be a `contracts/` change, and deploying any `contracts/` change restarts the fidelity count; the public name waits for the next change that touches `contracts/` anyway.
- **D9. Law and version.** Forecaster v1.11: new `FORE-OUT-09`, `FORE-OUT-10`, `FORE-PERF-04`; `FORE-IN-07`, `FORE-TRG-01`, `FORE-FAIL-04` amended; 25 / 52 → 28 / 55. Provider v1.11: `PROV-TRG-01/02/04` and `PROV-OUT-08` amended; 24 / 67. MINOR `0.129.00` (a new capability).
- **D10. Deploy: `deploy-agents.ps1 -Action vocabulary` first**, then an image-only retag. An older image reads the larger vocabulary as before. The change is in `agents/forecaster/`, `agents/provider/barrier_history.py`, the vocabulary pack, laws and tests: no fidelity decision path, so the count holds.

**Ruled out.**

- *A live take-profit now* (the operator chose this sprint): its deploy changes a decision path and restarts the count, and EXP-022 decides which exit comes first.
- *The run's broker snapshot as the held set:* run-scoped, but its holdings carry no position_ref, and the active Positions are what the analyst scored and what execution's stops are keyed on.
- *The declared target alone, refusing names past it:* refuses 13 of 34, the names whose exit matters most.
- *Every name's target re-based from the close:* loses the declared target for the 21 names below it, the level EXP-022's take-profit arm sells at.
- *One `BarrierHistory` per ticker* (one read per claim without a cache): a `contracts/` change (the key and the type).
- *One pooled scorecard:* would change S241's measured skill (+5.69 %) by mixing held claims in under the buys' names.

**Named, not built.** The live exits (take-profit, time exit, trailing stop) wait for EXP-022; trim, add and the PM's sizing over distributions after them. A climatology of their own for held claims. A public name for `_equals_holding`. A retention rule for `BarrierHistory` (about 1.3 MB a night, about 0.3 GB a year at 34 names).

## DL-309 - the dispatcher places the day's run once, by a deadline it keeps, and each fire's line says what it did - status: MEASURED and DECIDED (planner, 2026-10-20 19:55 AEDT); work-queue 131 parts (b) and (d); specced as [S285](sprints/sprint-285-the-dispatcher-keeps-the-deadline-it-tells.md), merged as `0.128.07` (`f01edfc6`) and deployed as `s285` 2026-10-21; F2 PASSED on `sched-2026-10-20`, parts (b) and (d) closed; the operator, 2026-10-20: *"are we ready for another sprint for Codex? I have no preference so go ahead"*

**Why.** Work-queue 131 left (b), a held run's answer deadline against the window's end, and (d), the dispatcher's misleading line, named in [DL-294](design-log.md) and read in [DL-300](design-log.md). It is the top row a builder can take now: 113 and 134 wait on a night, 136 on a second paper account, and the rows below touch a fidelity decision path or need a paid run.

**Measured, 2026-10-20, read-only, no vendor or LLM call** (scripts and outputs: OneDrive `trading-agents-data/wq131bd-2026-10-20/`).

- *What the job prints.* Log Analytics, `ContainerAppConsoleLogs_CL` of `dispatcher-cron`, 14 run nights from 2026-09-30 to 2026-10-19: 12 fires a night, each line written 12 to 47 seconds after its tick. On every night the 22:30, 22:40, 22:50, 23:00 and 23:10 fires print `placed sched-… reason=NYSE trading session` for the one run, and the 23:20 fire and every fire before 22:30 or after it print `skipped sched-… reason=NYSE trading session`, the calendar's reason, where the true one is the time.
- *The 23:20 fire never places.* `is_action_time` compares the fire's clock time with 23:20:00 inclusive, and a fire starts seconds after its tick, so the last fire that can place a run is the 23:10 one. The hold notice says *"Choose Run now by 10:20 Melbourne (23:20 UTC)"* (in daylight saving): an answer given after the 23:10 fire read Telegram is recorded and places nothing. DL-300 D4's test counts six placing ticks at whole minutes; the fleet has five.
- *A placed run can be held.* The dispatcher's own code with the graph and Telegram in memory (`wq131_probe.py`, output `f1_main_e82f9d88.txt`): a run placed at 22:30 whose master check at 23:01 then fails is held at the 23:10 fire: a `RunHold` for the run already placed (on the fleet the run is done by about 22:45), a hold notice with *Run now* and *Skip today* by 23:20, the line `held … reason=failing failures=1`; the four fires after it print `held … reason=None failures=0`. Never seen on the fleet: the graph holds no `RunHold`, and every check at about 23:01 has passed.
- *How long a run takes.* The live graph, 25 run nights from 2026-09-14 to 2026-10-19, from the 22:30 fire to the run's last stage record (the monitor's position checks, 23 nights): 10 to 19 minutes on 23 nights; 30 minutes on 09-28 (twelve debates one at a time, 60 LLM calls) and 32 on 10-05 (the scan at 22:51); since debates run three at once (2026-10-09) at most 16 minutes 45 seconds (10-14). *[ASSUMED — not measured]* a run placed at 23:10 takes as long as one placed at 22:30: its agents have been awake since 22:30, so it may be shorter, and no run has ever been held on the fleet.
- *Not measured:* what a run cut off at 23:30 leaves for the next night's agents.

**Decided.**

- **D1. Once the day's `RunRequest` exists, a fire reads no readiness, writes no `RunHold` and sends no hold notice, in the window or out of it: it reports `already-placed`** (*"placed by an earlier fire"*). This holds for a run placed on a passing check and for one placed on a *Run now* answer. Inside the window it still retries a degraded notice that was not sent, the retry ([DRIFT-068](laws/drift-register.md)) the fires' re-placing used to give. *Ruled out:* the guard inside `place_scheduled_run` alone (a *Run now* answer re-places at every fire, and the fires after the window still say `skipped`); keeping the re-placing and changing only the line (keeps the false hold).
- **D2. The last placing fire is the 23:10 tick, and the window is read by the fire's ten-minute tick**, not the second it started: `_ACT_BY` is 23:10, so the notice names 23:10 UTC (10:10 AEDT, 09:10 AEST). A run placed by it has 20 minutes before the 23:30 end, which every run since debates run three at once fits (16 minutes 45 seconds, placed by a fire up to 47 seconds after its tick). *Ruled out:* keep 23:20 and read it by the tick (the code would keep its word, but a run placed at 23:20:30 has nine and a half minutes, and every measured run needs more); 23:00 as the last fire (30 minutes would fit even the two slow nights, but the master's second check lands at about 23:01, so a check that passes could never release a held run: the 23:10 fire is the only one that can, DL-300); end the window at 23:40 or 23:50 (the operator chose the shortest hour for its cost in DL-294; theirs to reopen, below).
- **D3. Each fire prints one line that names what it did and why** (`DSP-OBS-04`): `placed` with the calendar's reason; `already-placed`; `held` with the readiness state and the failure count, or, past the window, `after the placing window, 22:30 to 23:10 UTC` where it printed `reason=None`; `skipped` with the calendar's reason, `operator`, or `before` / `after the placing window, 22:30 to 23:10 UTC`.
- **D4. A test holds the last placing fire and a 20-minute run against the deploy script's window end** (`ScaleEnd`), as DL-300 D4 held the master's wake against the dispatcher's limit: an earlier end or a later `_ACT_BY` fails it. DL-300's six-tick test counts five.
- **D5. Law and version.** Dispatcher law v1.7: new `DSP-NEV-04` (D1) and `DSP-OBS-04` (D3); `DSP-TRG-01` and `DSP-PERF-01` (D2), `DSP-IDM-02` (D1) and `DSP-TYP-01` amended, the last proven for the first time; 43 / 47 → 46 / 49. `ScheduledDispatchResult.action` gains `already-placed`. PATCH `0.128.07`.
- **D6. Deploy: an image-only retag; the fidelity count holds.** The change is in `orchestration/scheduled_dispatch*.py` and `scripts/dispatch_scheduled_run.py`, no fidelity decision path; only the dispatcher job runs it; no graph label, property, env key or tunable is added.
- **D7. Six existing tests change**, each named in the spec. One, `test_c5_rehold_after_release_gets_its_own_notice`, pinned a hold written after a release that had placed the run, the defect D1 removes; it now holds again after a release that placed nothing (an empty universe), which `DSP-STA-01`'s append-only rule still governs.

**Named, not built.** Part (a), the wind-down when the run completes (the operator's saving), stays open in row 131; so does the rest of (d): a fire that does nothing leaves no graph record the dashboard can show (its console line is in Log Analytics and each fire's `ContainerSensorRead` proves it ran; a fire record would need a new label and the vocabulary step for the job). What a run cut off at 23:30 leaves for the next night is not measured.

**For the operator (money, theirs).** With the end at 23:30, a held run released or answered at the 23:10 fire has 20 minutes; two of 25 measured nights took longer (30 and 32 minutes, both before debates ran three at once). An end at 23:40 would give 30 minutes for ten more minutes of the 16 apps a night. Not proposed: DL-294 keeps the window for review when error recoveries are managed.

**Found on the way.** The resume-run skill's *Manual wake now* starts the dispatcher job, which places nothing outside 22:30 to 23:10 and wakes no agent (each app wakes on its own scale rule); corrected with the spec.

## DL-308 - the sentiment pillar scores only the headlines that name the ticker's company - status: DECIDED (planner, 2026-10-20 12:35 AEDT); work-queue 108; specced as [S284](sprints/sprint-284-a-headline-counts-only-for-the-company-it-names.md), merged 2026-10-20 as `0.128.06`, deployed as `s284` the same day on the operator's word (D9 below); F2 PASSED on `sched-2026-10-20`, work-queue 108 closed (2026-10-21); the operator, 2026-10-20: *"I do not care what it is right now as long as we are moving forward"*

**Why.** Work-queue 108: on `sched-2026-10-05` MRK cleared its confidence floor only on its sentiment score, and 7 of its 20 headlines were about Vaxcyte's vaccine trial ([DL-264](design-log.md) amendment 3). The analyst scores every headline Finnhub's `/company-news` serves for a ticker; that endpoint's `related` field only echoes the symbol asked for, so the feed itself says nothing about whose news a headline is.

**Measured, 2026-10-20, read-only, no vendor or LLM call** (scripts and outputs: OneDrive `trading-agents-data/wq108-2026-10-20/`).

- *Whose news is served.* Of 1,930 headlines served on `sched-2026-10-19` for 99 names, **844 (44 %) name the ticker's company**, 293 (15 %) name another universe company and none of their own, 793 (41 %) name neither (roundups such as *"Wall Street Week Ahead"*, or companies outside the universe). The share is 40 to 46 % on each of nine nights from `sched-2026-10-05` to `sched-2026-10-19`. Own means a hand alias table, a cashtag, the ticker in brackets, or the ticker as an upper-case word; it misses some own forms (*"Lillys"*), so 44 % is a floor.
- *The replay is exact.* `score_candidates` on a run's recorded `MarketData`, `RegimeContext` and `ScanRun`, default `AnalystSettings` and today's book reproduces the recorded `AnalystRun`'s action and confidence for 39 of 39 names on `sched-2026-10-19` and for 303 of 326 over the nine nights (the 23 others are names held now and not then, MRK among them, so MRK's own case cannot be replayed).
- *What changes, by the minimum number of own headlines that carry a lexicon word* (fewer: the pillar is absent and the blend renormalises), over those 303:

  | Minimum | Names with no sentiment pillar | Decisions that change |
  | --- | --- | --- |
  | 1 | 11 (4 %) | 3: DOW hold → sell (10-05), CL rejected → buy (10-12, 10-19) |
  | 2 | 44 (15 %) | 2: CL rejected → buy (10-12 at 0.637, 10-19 at 0.607) |
  | 3 | 114 (38 %) | 1: CL (10-19) |
  | 4 | 163 (54 %) | 1: CL (10-19) |

- *Direction.* On `sched-2026-10-19`, 28 of 39 confidences move by 0.01 or more, from −0.052 (UNP) to +0.060 (MDLZ), most of them up: the off-subject headlines mostly pull a score toward neutral, so the fix buys somewhat more, not less.

**Decided.**

- **D1. The analyst filters, at scoring; the provider still serves and records every headline.** `MarketData.news` stays what the vendor served (the record, the replay and the debaters' packet are unchanged); the lexicon champion scores only the ticker's own headlines. *Ruled out:* dropping headlines at the provider (loses the record of what was served, and relevance is a scoring judgement, not the feed's); a relevance field from the vendor (Finnhub has none); weighting each headline by relevance (needs a relevance model we do not have; dropping is the rule that was measured); a finance-tuned sentiment model (scores tone, not subject).
- **D2. A headline is the ticker's own when it names the company.** Either a name from the company table, matched case-sensitively and not followed by a lower-case letter (*Merck* matches *Merck's* and *Merck,* not *Mercker*), or a ticker mark: `$MRK`, `(MRK)`, or an exchange prefix (`NYSE:MRK`). The bare upper-case ticker counts only where the table lists it as a name (IBM, CVS, UPS), so *GE Vernova* is not GE's. A name right after *Price* or *price* does not count (*"Raises Price Target"* is not Target's).
- **D3. The company table is package data beside the lexicon**, `agents/analyst/domain/data/company_names.json`, one entry per ticker of the fleet's universe (`scripts/universe_sp100.txt`), each listing the company's names and brands as headlines write them. A test fails when a universe ticker has no entry. *Ruled out:* Finnhub's `/stock/profile2` `name` at run time: one more vendor read a name a night, legal suffixes to strip, no brands (*Google*, *Facebook*, *Coke*), and a replay would need the names recorded.
- **D4. A ticker with no entry scores on every served headline, as before, and says so** (`sentiment_subject_filtered` 0). Only a universe outside the fleet's can reach this, by D3's test.
- **D5. Fewer than `sentiment_min_own_headlines` own headlines carrying a lexicon word → no sentiment pillar for that name.** A tunable, default **2**, bounds 1 to 10. Two removes the noisiest case, a pillar of 0 or 1 from one headline, and keeps the pillar for 85 % of names; three would take it from more than a third.
- **D6. The batch-duplicate weights are unchanged:** still computed over the served news, so a headline served for many names still counts less.
- **D7. Every scored name's metrics carry** `sentiment_served_headlines`, `sentiment_own_headlines` (headline counts) and `sentiment_subject_filtered` (1 or 0), so a debater or the operator can see what the pillar read (ANLZ-OBS-04's unit naming).
- **D8. Law and version.** Analyst law v1.12: a new `ANLZ-OUT-11` (D2, D4, D5) and the PARAM row; PATCH `0.128.06` (written `0.128.05` before the aiohttp chore took that number; corrected 2026-10-20 at the merge).
- **D9. Deploy.** `agents/analyst/` is a fidelity decision path, so the deploy restarts the fidelity count (session 2 since `sched-2026-10-16`, pin `v0.128.03`). The planner's recommendation: merge on evidence, deploy after the fidelity verdict; at about one changed decision in four nights, waiting costs less than restarting the count that EXP-014 and EXP-022 wait on. The deploy is the operator's word either way.
  **Decided by the operator 2026-10-20, after the merge:** *"deploy"*, before the verdict. Deployed as `s284` (image-only retag, rollback `s283`); the fidelity count restarts at `sched-2026-10-20`, pinned `v0.128.06`. Road not taken: the planner's wait for the verdict; its cost, the sessions counted since `sched-2026-10-16`, is paid.

**Named, not built.** The debaters' packet still lists every served headline; a provider sentiment shadow and the forecaster's challengers keep their own inputs; a headline about two universe companies counts for both; universe changes need a table entry (D3's test says which).

## DL-307 - a test lane beside the fleet: a run that cannot touch the live account, graph or bus - status: MEASURED, OPEN (planner, 2026-10-17 12:40 AEDT; amendment 1 2026-11-26: the second paper account exists, keys in `.env`, not in the vault); work-queue 136; the operator, 2026-10-17: *"why can't we have a test db on existing infrastructure and use it for testing?"*, then *"yes write it up"*

**Why.** A test run today is a run of the live fleet: the planner widens the KEDA window and fires a `RunRequest` (the work queue's standing operational notes). It was declined twice in two days (2026-10-16 and 2026-10-17) because the run's first step, the drop sweep, cancels any order still pending from an earlier run (JNJ, then CAT and MDLZ, each waiting for the open). The operator asks why a test database is not enough.

**Discovered constraint: the database is the smallest of three shared things.** *[read from the code, 2026-10-17]*

- *The broker account.* A run on a separate graph still reads the live Alpaca paper account. With no `Fill` for CAT or MDLZ, the sweep treats each as an untracked pipeline order (`drop_sweep.py::_skip_order` skips an untracked order only once acked) and cancels it; reconciliation finds 32 holdings the graph does not know and the stop pass would try to place a second stop on each (a wash-trade refusal at best). **A test lane needs its own broker account first.**
- *The bus.* The agents talk through 22 topics on one Standard namespace (`trading-agents-bus`, measured 2026-10-17); topic names come from the contracts, with no environment prefix (`kernel/bus_azure_config.py` has none). A second set of agents on the same topics takes the fleet's messages.
- *The fleet's settings.* The 16 apps read one `POSTGRES_DSN`; repointing them makes the scheduled run write to the test graph.

**Measured, 2026-10-17, read-only, no cost.**

- *Neon* (its API, `NEON_API_KEY`): project `trading-agent`, `aws-ap-southeast-2`, Postgres 18, **plan `launch`** (the paid plan, not the free one the planner's notes said), **one branch** (`production`, 150 MB logical), history retention 6 h. The Launch plan includes 10 branches a project, more at $1.50 a branch-month (neon.com/pricing, checked by search 2026-10-17); a branch is a copy-on-write copy of the live graph, billed for the data it changes and the compute it runs, which scales to zero.
- *Alpaca*: an owner may hold up to three paper accounts, added from the dashboard's account selector (*Select New Paper Account*), each with its own keys and capital *[from Alpaca staff and community replies on its forum, not its documentation; the operator can see it in the dashboard]*.
- *An in-process bus exists*: `kernel/bus.py::InProcessBus`, used by the tests and local probes.
- *What tests the fleet's choreography today*: S260's harness on disposable topics of the live namespace (debates only); unit tests on the in-memory graph; the offline replay; read-only checks against the live account with writes suppressed (S279, S283's F1).

**Options, not decided.**

- **A. One process, no fleet.** A second paper account, a Neon branch of the graph, the fake LLM, `InProcessBus`, every agent in one process on the planner's machine, a run started by hand. Cost: the branch's compute while it runs. Tests the agents' logic end to end on real data, not the containers, KEDA or Service Bus.
- **B. A second, scale-to-zero fleet.** A, plus a second set of container apps and either a second Service Bus namespace (a Standard namespace carries a monthly base charge, not measured) or an environment prefix on every topic (a kernel change, so a sprint). Tests what the fleet does, at a standing cost and a second deploy to keep in step.
- **C. Keep testing on the live fleet**, only when no order is pending. Rejected as the answer to the ask: it is what declined both test runs.

**Ruled out.** *A test database alone*: the broker and the bus are still shared (above). *Pointing the live fleet at a branch for a test*: the nightly run would write there.

**Next.** The operator creates the second paper account (only they can: their login), then A is a planner-sized sprint; B is decided after A has been used.

**Amendment 1, 2026-11-26 (planner; the operator created the account).** *The first step is done.* The
operator opened a second Alpaca paper account from the dashboard, funded $100,000 and **not** synced to
the live account's balance (the planner's advice: a test run then sizes on a fixed number no real-money
balance can move, on the scale of the fleet's paper account). Its keys were given in chat and placed in
the main checkout's `.env` (gitignored) as `ALPACA_TEST_API_KEY`, `ALPACA_TEST_API_SECRET` and
`ALPACA_TEST_ENDPOINT`. *[measured 2026-11-26, read-only GETs of the account, positions and open
orders]* both accounts answer HTTP 200; the test account is ACTIVE with equity $100,000, 0 positions and
0 open orders, and its account id differs from the fleet's (equity $102,030.89, 40 positions, 40 open
orders). **Decided (planner, delegated; the operator asked *"do we put alpaca info in the vault"*): not in
Key Vault for option A.** A runs as one process on the planner's machine and reads `.env`; nothing in
Azure needs the keys, and the vault and its seed pack (`orchestration/packs/trading_vault_seed.json`,
`alpaca-key-id` and `alpaca-secret-key`) are shared with the fleet, so a wrong name there is how test keys
could drive the fleet's account or the reverse. *Revisit if B is chosen:* that sprint seeds them under
their own names (`alpaca-test-key-id`, `alpaca-test-secret-key`) and proves no fleet app maps them.
*Ruled out:* syncing the test account to the live balance (a test's sizing would follow a real-money
number that moves); a vault entry now (a second copy to keep in step, and a production-state change with
no consumer).

## DL-306 - no broker read is cut at a page: run-start reconciliation reads every order the graph waits on, by id where no listing shows it; the sweep and the realign read the open and the recent orders - status: MEASURED and DECIDED (planner, 2026-10-17 11:55 AEDT); built as [S283](sprints/sprint-283-no-broker-read-is-cut-at-a-page.md), MERGED 2026-10-17 (`0.128.04`, `b8ba4b32`); work-queue 134; follows [DL-302](design-log.md) (which found it)

**Why.** Execution reads the broker's orders as one page, `GET /v2/orders?status=all&limit=500`, the newest 500. Past 500 the oldest orders fall off it, and among the oldest are the resting stops: a stop that triggers or expires after it has fallen off is never read, so its `Fill` never settles, its fact stays live, and no stop is placed again (work-queue 134, found while measuring 101). The operator, 2026-10-17: *"can you write a plan/sprint for Codex"*; 134 is the top buildable row (STATE Next item 3) and a fix.

**Measured, 2026-10-17, read-only** (the planner's own `.env`; scripts and outputs in OneDrive `trading-agents-data/wq134-2026-10-17/`).

- *The account* (`wq134_measure.py`, 00:14 UTC): **353 orders**, the oldest submitted 2026-06-16; one listing is **313 KB**; **34 open** (29 KB), the oldest open five stops submitted 2026-08-12; **84 orders in the last 30 days, 9 in the last 7**; types: 43 GTC stops filled, 31 resting, 13 cancelled, 10 replaced, 1 accepted; no two orders share a `submitted_at`; no order carries legs. At three a day the 147 left last until **about early December**.
- *What waits*: the live graph's **351 Fills**, of which **34 still wait on the broker** (`status` pending, `broker_status` not terminal), **each of them open at the broker**; **32 active stop facts, each open at the broker**. So the refresh needs the open orders plus whatever closed since the last run, never the account's history.
- *Paging*: the same account read 100 at a time by `until` (the oldest `submitted_at` of the last page, exclusive) gives back exactly the 353 orders in 4 pages.
- *Alpaca expires a GTC stop at 90 days* (`wq134_gtc_age.py`): every resting stop carries `expires_at` 90 days after submission; the five oldest (DIS, NVDA, AAPL, KO, MDT, 2026-08-12) **expire 2026-11-10 21:00 UTC**, before the list passes 500. No stop has yet reached 90 days (the longest a filled stop rested was 58 days; the 13 cancelled were ours, at 0 to 33 days). On `main`, a test that expires a stop still on the page shows the refresh settles it `rejected` and the next stop pass places `…#1` for the whole holding at the decided price: **the 2026-11-10 expiry is handled today**. The same expiry beyond the page is not: the Fill never settles and no stop is placed (`planner_tests_on_unchanged_70d0eb32.txt`).
- *How often the list is read*: the run-start sweep and run-start reconciliation each list it once (`sync_run_request`), execution's submit reconciles again (`pm_execution.py:66`), the realign lists it when a stop rests off its decided price: **two to four reads a night**, 0.68 MB measured on the head of run alone.
- *The prototype* (`proto-s283` in `../ta-s283-proto`, from `70d0eb32`), `wq134_f1.py` on the live account with every non-GET refused at `urllib` and graph writes suppressed, `main` and the prototype minutes apart: the head of run's broker answers **693,294 → 103,694 bytes** (the two order listings 676,478 → 86,878; Alpaca accepted the `after` window and returned 13 orders of the last 10 days); **the 70 writes the two paths would make are identical** (digest `ffee9c076cad2508` on both: 34 `BrokerOrderStatus`, the snapshot, their edges), and so are the faults (the sweep's two refused cancels of the pending CAT and MDLZ buys, which the guard stopped; both still `accepted` afterwards).

**Decided** (planner; no money, capital-risk or irreversible policy is touched).

- **D1. Every listing is read a page at a time and is never cut.** `agents/execution/alpaca_order_reads.py::list_orders` asks newest first, 500 a page, each next page `until` the oldest `submitted_at` of the last, and stops on a short page or one that adds no new order. `AlpacaBroker.fills()` (the on-demand `reconcile`, `EXEC-TRG-04`, and the two repair scripts) keeps meaning *every order the broker knows* and pages it. *Rejected:* keep one page and raise at 500 (it stops the night instead of reading it).
- **D2. A run start reads the open orders, the recent orders and each order the graph waits on.** `AlpacaBroker.current_orders(waiting)`: one listing of `status=open`, one of `status=all` submitted after now less `broker_recent_order_days`, and for each waiting order neither shows, `GET /v2/orders/{id}`, or `GET /v2/orders:by_client_order_id` when the Fill has no broker id; a 404 is *not held* and left out, any other refusal is raised with the broker's words so the caller's fault boundary records it, as a list failure is today. Returned newest first, each order once. *Rejected:* paging the whole history at every run start (correct, but every night's read grows with the account: 0.68 MB now, about 2 MB in a year); the `after=` filter alone (it filters by submission, so it misses an August stop that fills in December: measured before); account activities (`/v2/account/activities/FILL` by fill time; it never shows an expiry or a cancel, which is exactly the 2026-11-10 case).
- **D3. Only the refresh names waiting orders.** Run-start reconciliation lists `Fill` once, names every Fill still waiting (`run_start_orders.py::awaits_broker`, the refresh's own predicate, now one definition) and hands the same nodes to `refresh_pending_fills` (new keyword `fills`). The drop sweep names none: what it acts on is open (a stale day order, an untracked open order) or ended within the window (a previous run's day order, an untracked ended one). Keeping it broker-first leaves `EXEC-PERF-02`'s "neither label when the broker lists no order" true. The realign names the stops it would move. *Rejected:* the sweep reading the graph first to name waiting orders (it would amend `EXEC-PERF-02` for nothing the window does not already cover).
- **D4. The narrow read is a capability, not a port change.** `run_start_orders(broker, waiting)` takes `current_orders` when the broker has it (a `runtime_checkable` protocol) and `fills()` otherwise, so the paper broker and the twelve test doubles keep listing everything (a superset, which every caller handles the same way) and no existing test changes. *Rejected:* adding the method to the `Broker` protocol (twelve doubles to edit for no behaviour).
- **D5. The window is a bounded tunable, `broker_recent_order_days`, default 10, 4 to 60.** It must exceed the longest gap between two weekday runs (four days over a holiday weekend) so an order with no Fill that ended between runs is still seen by the sweep; a waiting Fill's order is read by id whatever its age. After a pause longer than the window, a previous run's unfilled day order is still settled by the refresh (by id), but the sweep writes no drop for it: named, not built. No pack entry (the code default), so the deploy is an image-only retag and touches no fidelity decision path.
- **D6. Execution law v1.16:** new `EXEC-OBS-08` (no broker read is cut at a page limit; what each reader reads) and `EXEC-PERF-03` (a run-start read is bounded by the book); a PARAM row. **PATCH** (`0.128.04`): the clause gap is the defect, no new capability.
- **D7. Not in this sprint:** the 34 `BrokerOrderStatus` facts the refresh appends for unchanged orders at every reconciliation (DL-302's named write growth); the sweep's cancel of a previous run's pending buy when a run fires before the open (a standing operational note, not this defect).

**Fidelity.** Every changed file is under `agents/execution/` and none is `order_tolerance.py`; nothing in `contracts/` or the packs changes, so a deploy does not restart the count (`scripts/replay_fidelity_git.py::DECISION_PATHS`).

**Amendment 1 — the first old stops ended, and F2's last limb passed (planner, 2026-11-13).** Measured on the paper account: Alpaca ended the four stops still resting from 2026-08-12 (AAPL, KO, MDT, DIS) at 2026-11-10 21:05:30 UTC, five minutes after the `expires_at` this entry measured, and it reports that end as status `canceled` with `canceled_at` set and `expired_at` null, **not `expired`**. Four, not five: NVDA's stop filled 2026-10-30. `sched-2026-11-10` settled each stop's `Fill` `broker_status: rejected` and its stop pass placed each again as `<stop key>#1` at the decided price, so the code treats the broker's `canceled` as it treats `expired`; nothing changes. *Consequence for a reader:* a test double or a query that looks for `expired` stops will find none on this account; a stop the broker cancels at 90 days and one the fleet cancels itself are told apart only by who asked. Between 21:05 UTC and that night's stop pass the four positions had no resting stop, after the close; named, not built against. Work-queue 134 closed ([functionality-checks](laws/functionality-checks.md)).

## DL-305 - EXP-022 is pre-registered before the fidelity verdict, and its scorer pairs each exit arm with stops-only at the same slippage on the same resampled days - status: DECIDED (planner, 2026-10-16 18:05 AEDT); built as [S282](sprints/sprint-282-each-exit-arm-is-scored-against-stops-only-on-the-same-days.md), MERGED 2026-10-16 (`50d29eee`); **amended 2026-10-21** (the operator approved): the arms run before PASS, blind and sealed, and are scored only on PASS (EXP-022 Amendment 1, which records the roads not taken); work-queue 92, [DL-240](design-log.md) step 3 (the operator, 2026-10-16: *"create next sprint for 92"*)

**Question.** S281 gave the replay its exits. DL-240's next step is the pre-registered exit
experiment. What does it measure, against what bar, and what must be built before it can be scored?

**Measured, 2026-10-16:**

- **EXP-014's scorer cannot score it.** Its arms are fixed in code (`base-25` and two ablations,
  `scripts/replay_verdict_rule.py`), its statistic is each arm's excess over exposure-matched SPY, and
  its loader never compares an arm's recorded `exits` with the manifest's (`replay_verdict_load.py`
  `_own_reasons`).
- **Running the arms needs nothing new:** `replay_arms.py run --manifest <file>` runs any manifest's
  arms with their exits since S281.
- **Exits multiply turnover.** S281's proof window (2024-01-02 to 2024-06-28, 10 bps): buys 91
  stops-only, 376 take-profit, 353 time exit, 290 trailing, 500 all four (`wq92-2026-10-16/f1_proto.txt`,
  OneDrive). Every exit arm ended below stops-only there except a 3-run cool-down; six months, one cost,
  no interval. The cost a side can decide the answer, and the fleet's own slippage has never been
  measured.
- **The decision code the arms would run is the fidelity count's.** `git diff --name-only v0.128.03
  origin/main` touches docs, `scripts/replay_*` and tests only: no path in `DECISION_PATHS`.
- **The cache is EXP-014's:** the six SHA-256 prefixes re-measured identical; `sp500_coverage.json`
  `0ba083a797d2`, 19,041 bytes.

**Decided (planner, delegated):**

1. **Pre-register now, run on PASS.** DL-304 put the pre-registration after the fidelity verdict.
   Reversed: nothing in the exit design depends on that verdict, and freezing the design before the
   verdict is known removes the chance to shape one on the other. The arms still start only on PASS.
2. **The statistic is the paired difference in annualised return**, `dR = R(X) − R(stops)` at the
   same slippage, `R = ((1 + P/100)^(252/n) − 1) × 100` from `calculate_performance`. `dA` (EXP-014's
   statistic, differenced) is reported beside it.
3. **Twelve arms:** `stops`, `target`, `time10`, `trail`, `target-time10`, `cool5`, each at 25 and at
   10 bps; start 2017-01-03, history rule on, no overrides (`scripts/exp022_arms.json`).
4. **Interval:** EXP-014's stationary bootstrap (mean block 20, 10,000 resamples, seed 0), one set of
   draws for all twelve arms; each challenger's paired difference at 95 % over its family's five
   (Bonferroni: `k = B × 25 // 5000`, the 0.5th and 99.5th percentiles).
5. **Verdict:** a challenger wins when its lower bound is above 0 and `dR` is above 0 in each half.
   EXIT WINS at 25 bps; else EXIT WINS AT LOW COST at 10 bps; else CHAMPION HOLDS. The leader is the
   largest winning `dR`, the first in arm order on a tie. Readings: wins, split, behind,
   indistinguishable.
6. **Control:** each arm rebuilt from its own pairs in order scores its own `R` and `A` within 1e-6.
7. **Reported, not barred:** `dA`, drawdown, exposure, buys a year, round trips by exit reason (count,
   share with a gain, mean return, median sessions held), `dR` by year.
8. **The scorer is new code beside S250's.** No EXP-014 file changes; S250's loader, statistics,
   windows and `stable` are reused as they are.
9. **No version bump:** scripts and tests only (S271's and S281's precedent).
10. **The functionality check runs the twelve arms over 2016-03-01 to 2016-12-30**, history rule off,
    outside the scored window. It proves the scorer on real arm folders and is not evidence.

**Ruled out:**

- **Excess over exposure-matched SPY as the bar.** An exit that sells winners and sits in cash can
  score well per unit invested while the book earns less; the decision is about the book's money.
- **25 bps only.** With turnover three to five times higher, the cost assumption alone could reject an
  exit. A win only at 10 bps builds nothing; it makes measuring live slippage the next step.
- **Bonferroni over all ten comparisons.** The 10 bps family leads to a measurement, not a build.
- **A Friday-to-Monday hold.** It chooses which buys to hold briefly: an entry profile the replay
  cannot express, and not an exit. Its own experiment once a holding profile rides on the intent.
- **Generalising EXP-014's scorer.** Its tooling backs a frozen pre-registration; a new scorer beside it
  touches none of it.
- **A pilot inside the scored window.** It would show results before the fidelity gate opens.
- **Testing the leader against the other winners.** The build order is the planner's to sequence
  anyway; the pre-registered leader is the largest point.

**Stays the operator's:** the mix of holding profiles and any cap on it (DL-240), and anything that
sizes on the result.

## DL-304 - a replay arm declares how its positions exit besides the stop: a take-profit at the PM's target, a time exit, a trailing stop and a re-entry cool-down - status: MEASURED and DECIDED (planner, 2026-10-16 15:15 AEDT); specced as [S281](sprints/sprint-281-a-replay-arm-declares-how-its-positions-exit.md), MERGED 2026-10-16 (`f4e621af`, GATE PROVEN, F1 passed); work-queue 92, [DL-240](design-log.md) step 3 (the operator, 2026-10-16: *"let's start putting something for Codex to do"*)

**Question.** DL-240's sequence runs an exit experiment on the replay cache before anything sells at a
profit live. The replay can only stop a position out. What must it learn so that experiment can run,
and how is each exit simulated on daily bars?

**Measured, 2026-10-16** (read from the code on `main` `9d9db45b` and from earlier replay outputs):

- `scripts/replay_broker.py` simulates two things: a DAY limit order on its target session, and a GTC
  stop active from the session after the fill. Nothing else leaves the book but a PM sell and a line
  whose bars end.
- Every approved buy reaching the replay carries its `target_pct` (`OrderIntent`, PM-OUT-02, set by
  the PM's gate report), so a take-profit needs no new input.
- The ten-year smoke (`replays/index-2016-2026-10bps`, OneDrive): 1,044 fills: 552 buys, 463 stops, 8
  PM limit sells, 21 ended-line exits. A sell of a line no longer held: **0** there and 0 in S250's F1
  run. The settle step would credit cash for one (it prices a missing position at the fill), so the
  defect is latent; a time exit waiting while a stop or target fills first makes it reachable.
- `replay_ledger.equity_cents` has no caller.
- S241's F4 (2026-10-16): the stop came first on 47.6 % of 21 settled buys against 29.4 % declared.
  Half the buys stop out within ten sessions, and nothing sells at a gain.

**Decided (planner, delegated):**

1. **Declared per arm.** A manifest arm may carry `exits`; absent means stops only. An unknown key or
   a bad value is refused. EXP-014's manifest is not touched, and a stops-only arm calls the runner and
   writes `arm.json` exactly as before.
2. **Take-profit.** A resting sell at entry × (1 + the PM's `target_pct`), rounded up to the cent,
   active with the stop and cancelled by it. On each bar: an open at or above the target fills it at
   the open; a low at or below the stop fills the stop at min(open, stop), so a bar touching both is
   the stop (EXP-011's and S241's rule); a high at or above the target fills it at the target. A buy
   with no target gets no take-profit and is counted (`buy_without_target`; PM-TYP-02 says it never
   happens).
3. **Time exit after N sessions.** A position that has closed N sessions in the book (its fill session
   is the first) is sold at the next session by a DAY limit placed as the PM's sells are (the close as
   the price, the sell tolerance), reason `time_exit`. Unfilled, it is placed again at the next run.
   None is placed while a sell for the line is already waiting, on a session the line has no bar, or on
   the window's last session.
4. **Trailing stop.** After each session settles, an active stop rises to the stop price of that
   session's high at the position's own stop percent, and never falls. It applies from the next
   session, so the bar that set it cannot fill it.
5. **Re-entry cool-down k.** A line whose stop fills in session s is left out of the offered universe
   for the runs of s to s + k − 1. Only a stop starts it (a trailing stop included); a target or a time
   exit does not.
6. **A sell of a line no longer held sells nothing.** It is dropped and counted
   (`sell_without_position`, always in `absent_inputs`). This changes no measured run.
7. **Outputs.** Fill rows name the exit (`target`, `time_exit`); the summary and `arm.json` carry an
   `exits` section only when the arm declares one.
8. **No version bump.** Scripts and tests only; no file under `kernel`, `contracts`, `agents`,
   `orchestration` or `surfaces` changes (S271's precedent). No law governs the replay scripts.
9. `equity_cents` goes, to keep `replay_ledger.py` under 200 lines.

**Ruled out:**

- **The test bed's rule without the open** (touching both always counts as the stop). Rejected: when
  the session opens beyond a barrier, the open decides which filled; the test bed scores probabilities,
  the replay prices fills.
- **A time exit at market on the open.** Rejected: the fleet's sells are DAY limits with a tolerance;
  a market fill would flatter the arm on gap-down days.
- **A trailing stop on the close.** Rejected: the broker's trailing order follows the high-water mark.
  The high is read only after its session, so there is no look-ahead.
- **A cool-down that drops the approved buy.** Rejected: it leaves the capital idle, where a real rule
  would let the PM buy the next candidate.
- **A weekend hold in this sprint.** It is an entry profile (which buys are held over a weekend), the
  holding profiles of DL-240 step 5. A one-session time exit is available to any arm.
- **The experiment's own manifest here.** It is the pre-registration: the planner's, written after the
  fidelity verdict.

**Discovered, left as is:** `replay_series.held_stops` passes stop ÷ entry (about 0.95) as a
`stop_pct`. Unreachable: every replay position's ref is in `active_broker_stop_refs`, so the analyst
never reads it, with or without a trailing stop.

**Fidelity read the same day** (OneDrive `fidelity/2026-10-16/`, replayed from `../ta-pin-s276` at
`v0.127.00`): six clean sessions (10-08 to 10-15), 100 % agreement at every stage, 0 unexplained, but
**9 of 10** judged PM recommendations: INSUFFICIENT. The `s279` retag changed `contracts/`, so the count
restarts at `sched-2026-10-16` on `s280`. S281 touches no decision path and resets nothing.

## DL-303 - an order the broker ends after filling part of it is a fill of that part, never a dropped decision; every reader of an executed size reads the filled quantity - status: MEASURED and DECIDED (planner, 2026-10-16 12:00 AEDT); specced as [S280](sprints/sprint-280-a-partly-filled-order-is-a-fill-of-its-part.md), merged as `0.128.03` (`85752f1a`) 2026-10-16, F1 passed, deployed as `s280` 2026-10-16, F2 passed 2026-10-17; work-queue 135 CLOSED (the operator, 2026-10-16: *"deploy them first, then fix UNH as the next sprint"*)

**Why.** `sched-2026-10-14`'s UNH buy filled one share of two and expired; `sched-2026-10-15`'s drop sweep recorded the whole decision as dropped unfilled. The broker holds the share; the graph says it was never bought. Reconciliation adopted it with no lineage, so it is managed on the monitor's defaults, not the PM's decision.

**Measured, 2026-10-16, read-only** (scripts and outputs in OneDrive `trading-agents-data/wq135-2026-10-16/`).

- *The order* (`GET /v2/orders/675ec6db-…`): limit $401.20, `time_in_force: day`, `qty` 2, **`filled_qty` 1** at $401.11 (13:36:54 UTC), `status: expired` (20:00:31 UTC).
- *What the code made of it.* `agents/execution/alpaca_orders.py::fill_from_order` sets `quantity` from `qty` and never reads `filled_qty`; `status_of("expired")` is `rejected`, `reason` `expired`. The run-start drop sweep (22:31:53 UTC) took it as a resolved drop: `Fill.drop_reason` `unfilled at session end`, a `BrokerOrderStatus` drop fact (`quantity` 2), and the night's one fault, `DroppedDecision … qty=2`. The refresh (22:32:09) then wrote `broker_status: rejected`, terminal, so the Fill is never read again.
- *What the broker's share became.* Reconciliation flagged `missing_graph_position` UNH and wrote `Position broker:UNH:1:40111` (`provenance: reconciled-from-broker`, `degraded: True`) with the monitor's defaults: `stop_pct` 0.05, `target_pct` 0.10, `horizon_days` 14. The PM decided `stop_pct` 0.0565 and `target_pct` 0.0412 (`OrderIntent pm-run-99db…:UNH`). The stop resting at the broker is $381.05 (5 %), not the decided $378.45: the stop-width resolver (`contracts/stop_width.py::_equals_holding`) matches an adopted position only to a buy `Fill` that is filled and equals it in `quantity`, and this Fill is neither.
- *How often.* The whole order history, 350 orders since 2026-06-16 (`wq135_partials.py`): 155 filled in full, **exactly one** that filled in part (this one); none other ended `partially_filled`, `expired` or `canceled` with a fill.
- *The same flaw elsewhere.* Every reader of an executed size reads the ordered quantity: the lineage match above, `agents/execution/filled_entry_stops.py::_pending_lot` (the entry stop's quantity), `agents/monitor/domain/positions.py` (a Position from a filled Fill), `orchestration/daily_brief_fills.py` (the brief's `Filled:` line) and `agents/execution/realized_pnl.py` (a sell's realized PnL, `broker_fill.quantity`, also for `partial`).
- *The vocabulary.* `Fill` is one of the 16 property-checked labels; a new Fill property moves the pack. On the fleet (`s279`) the master and the three deliberators hold `eae68f28`'s vocabulary, the other 12 apps `v0.125.x`'s and the job `v0.126.00`'s; a full `up` would also revert the live-only settings (the manager's wait of 240 s, three debates at once, the debaters' five-minute lock).

**Decided** (planner; no money, capital-risk or irreversible policy is touched, so the planner's call).

- **D1. `BrokerFill` carries the broker's filled quantity**, `filled_quantity: int | None` (Alpaca's `filled_qty`; the paper broker its own; `None` where a broker does not say), and `executed_quantity(broker_fill)` is the one reading of it: `filled_quantity` when given, else `quantity` for `filled` and 0 otherwise. `quantity` stays the ordered quantity. *Rejected:* making `quantity` mean filled (every submission, tolerance and drop record reads it as ordered).
- **D2. An order the broker ended `expired` or `canceled` after filling part of it is `filled` for that part**: `status_of` maps it to `filled`; `order_status` keeps the broker's end word and `reason` stays `None`, as for any fill (corrected at the prototype: the warning reads the end word from `order_status`). So the drop sweep no longer drops it, and the refresh settles it as filled. *Rejected:* a new status value (every consumer of `filled` would have to learn it: stops, lineage, PnL, brief); keeping `rejected` and adding a quantity (the sweep and the refresh would still write the decision unfilled). `replaced` is out of scope (stops only, never measured with a fill).
- **D3. The refresh writes `Fill.broker_filled_quantity`** with the `filled` status, once, and the `BrokerOrderStatus` fact carries `filled_quantity`; when the filled quantity is below the ordered, it raises one warning fault naming the ticker, filled of ordered and the broker's end word, so the operator hears that the rest of the decision was not executed. The decision is not counted in `ExecutionRun.dropped` (it filled). `partial` in flight is unchanged: not terminal, refreshed until it ends.
- **D4. One reader of a filled Fill's size**, `contracts.broker_lifecycle.filled_fill_quantity(fill)` (`broker_filled_quantity`, else `quantity`): the stop-width match, the entry stop's lot, the monitor's Position draft and the brief's `Filled:` line read it; realized PnL reads `executed_quantity` of the broker fill.
- **D5. The live UNH record stays as written.** No hand edit of graph truth; the adopted share keeps the defaults until it exits. *Rejected:* a one-off correcting write (edits truth by hand); re-opening settled Fills in the refresh (EXEC-STA-05: a terminal Fill is never re-read).
- **D6. Law cycle, execution:** `EXEC-OUT-07` says a decision whose order filled in part is a fill of that part and its remainder is reported, not dropped; `EXEC-OBS-06` matches an adopted position on the quantity the broker filled; a typing clause bounds `Fill.broker_filled_quantity` (an integer, 1 to `Fill.quantity`).
- **D7. Deploy without a full `up`: a new `deploy-agents.ps1 -Action vocabulary`** sets the repo's vocabulary on all 16 apps and the job, each read back, before the image-only retag. It also ends the drift of 12 apps and the job on older packs. *Rejected:* a full `up` (reverts the three live-only settings); setting it on execution alone (leaves the drift).
- **D8. PATCH** (a defect fix): `0.128.03`.

**Named, not built.** A partly filled `replaced` order; a partial *sell* that the broker ends (PnL is corrected by D4, the exit's own bookkeeping is not measured); the newest-500 order list (work-queue 134), which caps how long the sweep can see any order.

## DL-302 - a pass reads a whole graph label once, never once per item it walks: execution's drop sweep and the stop-width resolver's three passes - status: MEASURED and DECIDED (planner, 2026-10-15 21:00 AEDT); specced as [S279](sprints/sprint-279-a-pass-reads-each-label-once.md), merged as `0.128.02` (`eae68f28`) 2026-10-15, F1 passed, deployed as `s279` 2026-10-16, F2 passed 2026-10-17; work-queue 101 CLOSED; follows [DL-261](design-log.md) (S252, the finders) and [DL-223](design-log.md) (the one stop-width resolver)

**Why.** Work-queue 101's F2 (2026-10-10, `sched-2026-10-08`) left two apps above S252's target of ten times less than the 2026-10-01 baseline: execution read 154.0 MB a night (target 40.3) and the monitor 20.6 MB (target 14.3), with 134.7 MB of execution's arriving in its first five minutes. The operator, 2026-10-15: speccing it for Codex is a yes. Cheap as transfer (about half a cent a night), but it grows with the product of two labels, and it is the last open part of a closed shape (DL-246, DL-261).

**Measured, 2026-10-15, read-only** (the planner's own login and `.env`; scripts and outputs in OneDrive `trading-agents-data/wq101-2026-10-15/`).

- *Azure `RxBytes` per minute, four weekday nights* (`rx_nights.sh`, 2026-10-09 and 10-12 to 10-14, fleet on `s262` to `s275`): execution reads **135.5, 136.4, 136.4, 137.0 MB in one minute** at its start (22:31 to 22:33 UTC) and **13.9 to 14.6 MB in one minute** ten minutes later; the monitor reads **15.1 to 15.8 MB in that same minute**, and 0.1 MB at its start. Nightly totals: execution 152.9 to 154.6 MB, monitor 17.6 to 20.4 MB, analyst 41.1 to 50.1 MB. The first number grows about 0.5 MB a night.
- *The paths themselves, on the live graph and the live Alpaca paper account* (`wq101_read_paths.py`: the real functions through a store that writes nothing and a broker that only reads, every node a read returns counted as its JSON props and attributed to its caller): execution's head of run (`sync_run_request`) **126.81 MB in 564 calls**, of which **120.89 MB is `fill_attempts.py::fill_attempt_chain` listing all 346 `Fill` nodes once per broker order (348 calls)** and **5.42 MB `contracts/broker_stops.py` listing all 93 `BrokerStopOrder` nodes 211 times** (the drop sweep's `_tracked_as_stop`, once per order that reaches it); execution's submit of `sched-2026-10-14`'s `PMRun` **12.91 MB**, of which **11.12 MB is `contracts/stop_width.py::_lineage_stop_pct` listing every `Fill` once per adopted position (32 calls)**; the monitor's end-of-run evaluation **14.81 MB**, of which the same **11.12 MB** and 2.92 MB the run's one `MarketData` node; the analyst's held-stop read (`open_position_stop_thresholds`) **11.23 MB**, the same 11.12 MB.
- *What the 9 MB between 126.8 counted and 136 received is* *[derived, not measured]*: per-row framing of 120,408 rows (about 70 bytes each) plus two reads of the broker's order list (0.54 MB as parsed, more as raw JSON).
- *The broker's list*: `GET /v2/orders?status=all&limit=500` returns **348 orders**, 340 pipeline-owned; 153 filled, 33 pending, 162 rejected; the oldest submitted 2026-06-16. The order count is the multiplier, and it only grows.
- *Can the sweep read `Fill` once and stay equivalent?* The sweep writes `Fill` in one place, `record_drop`, which marks the one Fill it found. **10 pairs of broker orders resolve to the same latest Fill** (a rejected stop `K` and its re-placement `K#1`, all ten stops, which the sweep never drops), so on today's data a read held for the sweep gives the same answers; for a non-stop pair it would not, unless the written Fill is read again.
- *Can a chain be fetched by key instead?* All 346 Fill keys equal their attempt key (`fill_attempt_key(broker key, ordinal)`), so a key walk would find the same chains today, at about 700 round trips for the same bytes as one list.
- *The prototype* (`d24daa79`, local branch `proto-s279` in `../ta-s279-proto`, from `f091ec61`; `make ci` exit 0, 5,107 passed, 100.00 %; 14 planted breaks, 14 red), the same script against the same live data: execution's head **126.81 → 0.88 MB** (7 calls), its submit **12.91 → 2.14 MB**, the monitor's evaluation **14.81 → 4.04 MB**, the analyst's held-stop read **11.23 → 0.46 MB**; **every write the four paths would make is identical** (a SHA-256 over the 68, 71, 2 and 65 suppressed writes, timestamps and fresh run ids masked, equal on `main` and on the prototype), and the analyst's 32 thresholds hash equal.

**Decided** (planner; no money, capital-risk or irreversible policy is touched, so the planner's call).

- **D1. The drop sweep reads `Fill` and `BrokerStopOrder` once per sweep.** A new `agents/execution/drop_sweep_reads.py::SweepReads` holds the Fill nodes by key and the stop facts; `fill_attempts.py` gains `fill_attempt_chain_in` / `latest_fill_attempt_in` over nodes already read, and the two graph forms become one-line wrappers, so the chain rule stays one definition. *Rejected:* fetching each chain by key (equivalent today by measurement, but ~700 round trips for the same bytes, and it leans on a key invariant no clause states); passing the broker key list to a new kernel query (kernel out of scope; nothing needs it).
- **D2. A drop written in the sweep is read back by key**, so a later order whose chain ends on that Fill sees the mark, as a fresh read saw it (`SweepReads.reread`). *Rejected:* ignoring it because today's ten shared pairs are all stops: the guarantee would then rest on data, not code.
- **D3. No broker order, no graph read.** The sweep reads the labels only when the broker lists an order, as today. A failed read is one contained fault (capability `drop_unfilled_orders`) and the sweep touches no order; today the same failure was one fault per order. *Named consequence:* one fault where there were N.
- **D4. The stop-width resolver takes an optional shared read, `LineageFills`**, which lists `Fill` on the first adopted Position that asks and holds it for the pass; `decided_stop_pct(..., fills=None)` keeps today's behaviour for a lone call. The three passes (`contracts/positions.py::open_position_stop_thresholds`, the analyst's; `agents/execution/broker_stop_thresholds.py::broker_stop_thresholds`, execution's; `agents/monitor/run.py::_evaluate_positions`, the monitor's) each make one and pass it down. *Rejected:* a required parameter (every test and the two repair scripts would change for no behaviour); a batch function returning every width at once (one adopted lot's `ValueError` would then fail the whole book, where the execution plan catches it per ticker); a cache across passes (a long-lived process would serve a stale Fill).
- **D5. A source guard keeps it so**: a test reads `agents/` and `contracts/` and fails on any production call of `decided_stop_pct` that does not pass `fills=` (three calls today).
- **D6. Law cycle: three new PERF clauses**, each proven: `EXEC-PERF-02` (the sweep and the stop plan), `MON-PERF-03` (the evaluation), `ANLZ-PERF-02` (the held-stop read). The analyst's book is in scope because the change is in `contracts/` and its pass is one of the three; the analyst's code is not touched.
- **D7. PATCH** (a cost fix, no new capability); image-only retag, no graph vocabulary, env key or tunable.
- **D8. S258's test pinned the execution book at exactly `v1.13`** (`tests/test_param_law_sync_execution_rows.py`), so any later amendment of that book failed it; found by the prototype's `make ci`. It now pins `v1.13` or later, and still pins S258's four cells and changelog line. *Rejected:* moving the pin to `v1.14` (the next amendment would fail it again).

**Named, not built.**

- The other per-item whole-`Fill` reads, both conditional and absent from the measured nights: `run.py::_completed_exit_fill` (once per sell intent) and `broker_stop_writes.py` (once per rejected stop placement).
- The monitor's 2.92 MB `MarketData` node (the run's prices, needed) and the analyst's other ~29 MB a night: not this item.
- `refresh_pending_fills` appends a `BrokerOrderStatus` for every pending broker match at every reconciliation, changed or not (34 a reconciliation now, two a night; 6,197 nodes): write growth, read by no whole-label pass measured here.
- **A separate defect, filed as work-queue 134, not specced:** the order list is the newest 500 (`status=all&limit=500`). At the last 23 days' rate (69 orders, about 3 a day) the 152 left run out around early December; after that the oldest orders, among them stops resting since August (oldest open: 2026-08-12), fall off the list, and `refresh_pending_fills` and the sweep no longer see them.

## DL-300 - the deploy script's default becomes the master's live 22:00 wake, and a test says what the wake is for - status: MEASURED and DECIDED (planner, 2026-10-14 09:10 AEDT); specced as [S274](sprints/sprint-274-a-full-up-keeps-the-masters-live-start.md); work-queue 131 part (f); MERGED as `0.125.10` (`17655eea`), F1 passed (amendment 1)

🔁 **Amendment 1, 2026-10-14 15:52 AEDT (planner) — built as decided and merged; one stop during the build, on a test the prototype never ran at the bumped version.** `main` is fast-forwarded to `17655eea` (GATE PROVEN from the sprint's worktree), tag `v0.125.10`. Built by Codex: the two production files are the prototype's blobs and the three tests its own; the planner's 17 breaks went red against them. **The stop:** the PATCH bump failed `tests/test_check_version_scheme.py::test_real_pyproject_passes_despite_normalized_lockfile`, whose `project_version != lock_version` held only while the last group began with 0 (`0.125.09` locks as `0.125.9`; at `0.125.10` both read `0.125.10`); no tag since the test's birth (S221) had a patch of 10 or more. **Decided:** a third existing-test edit, the two versions compared as lists of integers, with the test's name kept. It passes on `main` and on the branch and fails on a stale lock, a case the old line never caught. *Ruled out:* `packaging.version.Version` (an import from a package the project does not declare, for the same comparison); removing the line (it is the only place the lock's agreement with `pyproject.toml` is read). **The miss, the planner's:** the prototype's `make ci` ran at the old version; a spec with a version bump is proven on its prototype with the bump applied (`pyproject.toml` and `uv lock --offline`). F1 passed at no cost: the script's own `Up` gives 16 rules equal to the 16 live ones, and the dashboard names 22:00 as the master's wake.

**Why.** [DL-294](design-log.md) amendment 1 moved the master's wake to 22:00 UTC on the live app by hand and left the script's default, its pinned test and the dashboard at 20:25. The operator asked for another sprint for the builder; this is the top fix in the queue that can be built now and it touches no file [S273](sprints/sprint-273-the-secrets-scan-reads-every-file-as-utf-8.md) touches.

**Measured, 2026-10-14.** The script's own `Up`, run with every `az` call and credential a stand-in, gives 16 scale rules; 15 equal the live rules read the same hour and the master's start is `25 20 * * 1-5` against the live `0 22 * * 1-5`: a full `up` moves the wake back. The dashboard copies the default: at 20:30 and at 21:30 UTC on a weekday it reads the master as awake while the app is at 0 replicas, and it labels the window 07:25-10:30 Melbourne where the fleet's is 09:00-10:30. On the live graph a check is readable 29 to 50 seconds after a wake (eight nights) and a repeat follows 60 minutes and 9 to 24 seconds later. At the new wake two nights are on the graph: 2026-10-12 with checks at 22:00:50 and 23:01:05, and 2026-10-13 with its first at 22:00:45, read before that night's run; all passed. No run has ever been held on the fleet: the graph holds 0 `RunHold`.

**Decided.**

- **D1 - the script's default is the live wake, `0 22 * * 1-5`**, and the comment above it names the decision and the one check.
- **D2 - the dashboard's `master_window_start_utc` defaults to `22:00`**; the existing test keeps it equal to the script's.
- **D3 - the test named for two retries is removed, and one that says what the wake is for takes its job:** the check made at the wake is readable at least 5 minutes before the first placing tick and no older than the dispatcher's limit at it. Five minutes is six times the slowest landing measured. On the old default it fails: 125 minutes against 70, which the two repeats covered.
- **D4 - a second test holds the master's interval (60), the dispatcher's limit (70) and the wake against each other:** at each of the six placing ticks, 22:30 to 23:20, the newest readable check is inside the limit. It changes no value.
- **D5 - the law changes in its `PARAM` table only**, surfaces v1.8.

**Answered by reading, where amendment 1 said "not measured".** A later check that passes releases a held run and the run is placed at that tick (`orchestration/scheduled_dispatch_gate.py::hold_unready_run`, `DSP-STA-01`, the passing test `test_recovery_releases_hold_and_places_run`). After a check that fails at the wake, the repeat lands at about 23:01 and the 23:10 tick is the first that can release the run, 20 minutes before the window's end. **This also answers work-queue 131 (c):** the master's second check is the only thing that can release a run held at 22:30, so it stays. Not measured on the fleet: no run has ever been held there.

**Ruled out.** *Pass `-MasterScaleStart` at every `up`* - as in DL-295, the first `up` that forgets it moves the wake. *Put 20:25 back on the live master* - the operator chose 22:00. *Wake at 22:25* - it saves 25 minutes of the master a night, and the operator named 9:00 Melbourne. *The dashboard reads the live rule from Azure* - as in DL-295. *Change the dispatcher's limit or the master's interval* - not needed, D4 shows the three fit.

**Named, not built.** After a failed check at the wake a released run has 20 minutes of window (work-queue 131 b). For a run day before 2026-10-12 the dashboard's log window will start at 22:00 and leave out the master's lines from 20:25. The day a failed check stays shown, across a weekend ([DL-295](design-log.md)).

**On the prototype.** Two existing tests change (the one named for two retries is removed, one pinned start time moves); 3 of the 49 cases in the focused run fail on the unchanged code and all pass on the prototype; `make ci` exit 0 in one run, 16 steps, 4,824 passed, 8 skipped, 100.00 %; 17 planted breaks, 17 red, each on the test named for it; the script parses.

Evidence outside the repo: OneDrive `trading-agents-data/wq131f-2026-10-14/`.

## DL-294 - the fleet wakes on weekdays only and for one hour, 22:30 to 23:30 UTC - status: DECIDED (operator, 2026-10-11 21:00 AEDT) and APPLIED to the live fleet; the deploy script's defaults follow in a chore; work-queue 131

**Why.** The operator asked why the window is two hours wide. *[measured 2026-10-11, the graph's records of two nights]* The run's last record was written at 22:44 UTC on 2026-10-08 and at 22:40 on 2026-10-09, from a 22:30 start; after that only the master's hourly readiness check ran (23:26, 00:26). Both nights had one debate; a night with several is not measured. *[measured, the live rules and the graph]* The wake rules fired every day while the dispatcher works on weekdays, so on Saturday and Sunday UTC the fleet woke with no run: the master's checks of 2026-10-10 are in the graph. Why the end was 00:30 is recorded nowhere; it predates DL-179.

**Decided (operator).** *"yes, the shortest possible period. This may be reviewed later when we start managing error recoveries, but at the moment it is ok to save money"*, then, to the planner's 23:50: *"no, 9:30 to 10:30"* Melbourne time, which is 22:30 to 23:30 UTC. The master's start stays 20:25 UTC (DL-179's two retries).

**Applied 2026-10-11.** Each of the 16 apps, its own rule name, start `25 20 * * 1-5` (master) or `30 22 * * 1-5`, end `30 23 * * 1-5`; each read back with `show`: 16 of 16 as set, one rule each, replica bounds and image (`s262`) unchanged. The rule each app had before is saved outside the repo.

**Named, accepted for now.** A held run can be answered *Run now* until 23:20 UTC ([DL-183](design-log-archive/INDEX.md)); with the end at 23:30 a run placed that late is cut off after ten minutes. A run on a night with several debates may also need more than an hour: not measured. Both belong to the review the operator named.

**Ruled out.** *End at 23:50* (the planner's proposal, the held-run path kept whole) - the operator chose the shorter hour. *Wind the fleet down when the run completes* (the operator's idea, the real saving) - it needs code: stopping an app drains it, but a stopped app ignores its next window, so something must start it again ([DL-219](design-log-archive/INDEX.md)); filed as work-queue 131, not built.

**Found on the way.** `docs/deployment.md` gave the master's start as 22:25 and the dispatcher's schedule as once at 22:30; corrected. The status board read a weekday-only window as open on a weekend; `infra/status.ps1` now reads the weekday of the day the window starts on, and its *LAST RUNS* line, which lists the job's fires, is named *LAST FIRES*. The dispatcher's line says `placed` on each of five fires for a run placed once, and gives the calendar's reason when the true one is the time of day (work-queue 131).

Evidence outside the repo: OneDrive `trading-agents-data/wake-window-2026-10-11/` (the 16 rules before and after).

🔁 **Amendment 1, 2026-10-12 00:20 AEDT — the master wakes at 22:00 UTC, not 20:25 (operator: *"wake master at 9:00 not at 7:30"*, Melbourne time).** Applied to the live master (`0 22 * * 1-5`, end unchanged) and read back. *What it gives up, read from the code:* [DL-179](design-log-archive/INDEX.md) woke the master two hours early for a readiness check at 20:25, 21:25 and 22:25, two retries an hour apart before the 22:30 run. Now there is one check, at about 22:00; the dispatcher takes a check up to 70 minutes old (`preflight_max_age_minutes`), so the 22:30 run still finds it fresh. A check that fails has no retry before the run: the run is held and the operator is told. Whether a second check at about 23:00 that passes releases a held run is not measured. **Live-only again:** the script's default, the test that pins it (named for the two retries) and the dashboard's `master_window_start_utc` say 20:25 (work-queue 131). **A correction:** the stamps *00:10* and *01:10* the planner wrote in STATE and two amendments tonight were estimates, not read from a clock; they are corrected here and in STATE.

## DL-282 - the fleet's LLM vendor becomes one declared value that the deliberators, the operator, its chat and the master's probes follow, with one command to apply and prove it - status: DECIDED (planner, 2026-10-09 17:25 AEDT); the build is [S262](sprints/sprint-262-the-llm-vendor-is-one-declared-value-and-one-command-applies-it.md), work-queue 109

🔁 **Amendment 2, 2026-10-09 20:35 AEDT (planner) — deployed as `s262`; what the live checks confirmed and what they refuted.**

- **Confirmed on the fleet (F1a).** With the provider declared and the full 13-probe pack on the master, its fleet check passed over 15 agent types; the command reported, applied and proved the operator's value; the operator activated with OpenAI's probe as the only one declared. An env-only update on an app at 0 replicas starts a replica, and that agent's first call wakes the master: the proof was read inside 90 seconds of the start instant.
- **My order for the master was wrong, and was caught before acting.** The spec said: the provider first, then the packs. Run offline with the merged code against the four combinations: the provider with the old, untagged pack stops the master at start (*granted openai key without its probe*, decision 2's own refusal), and the new pack without the provider runs Anthropic's probes. So the three values went to the master in one update. *Ruled out:* either value alone, in either order. The same hazard sits in a full `up`, which sets them in separate calls: work-queue 122.
- **Decision 5 is refuted by the vendor (F1b, verified failing).** `gpt-5.5` answers HTTP 400 to the operator's default effort: *"'reasoning_effort' does not support 'max' with this model. Supported values are: 'none', 'low', 'medium', 'high', and 'xhigh'."* and, with an accepted effort, HTTP 400 again: *"Function tools with reasoning_effort are not supported for gpt-5.5 in /v1/chat/completions. To use function tools, use /v1/responses or set reasoning_effort to 'none'."* Two things this entry ruled out were wrong: *translate the effort* (the SDK's type lists `max`; the model does not accept it) and staying on Chat Completions for the tool call. Nothing was spent: each call was refused before generation. The fix is work-queue 121, and each of its choices is measured against the vendor before it is specced.
- **Found on the way.** The operator's `.env` carries an explicit `OPERATOR_MODEL`, which wins over the provider's default: declaring the provider alone would send an Anthropic model name to OpenAI. Decision 4 copied the deliberator's rule (an explicit value wins) without asking what an explicit value of the other vendor should do; work-queue 121 answers it.
- **Residue, unchanged:** the three provider lines in the tunables pack; the return to Anthropic unproven; a rollback below `s262` needs the eight-probe pack put back on the master.

**The question** (operator, 2026-10-06, DL-265): switching the vendor *"SHOULD be a configurational change and a
trigger"*. By hand it took five live changes on four apps and a hand-edited copy of the master's
credential-test pack, and any full `up` reverts it.

**Measured before deciding** *[2026-10-09; the prototype's diff and outputs are outside the repository, `trading-agents-data/wq109-2026-10-09/`]*.

- The operator **container** calls no vendor: its entrypoint binds the fake client. Its Anthropic
  probe guards a key that only the dashboard chat uses, and that chat is the operator agent's one
  real LLM use (`surfaces/dashboard/chat_binding.py`, Anthropic only).
- A prototype of the selection, the packs, the operator's setting, an OpenAI operator adapter and the
  chat binding changes 11 files and adds 2, touches **no** fidelity decision path, and breaks exactly
  four existing tests (two pin 12 probes, two patch a name the chat binding no longer imports).
- The parameter step of `make ci` goes red on the new settings field until its law row exists, and
  green after: the S258 gate covers this change by itself.
- `properties.runningStatus` reads `Running` on an app with 0 replicas (three apps, 06:14 UTC), so a
  "nothing is running" guard must count replicas.
- Not measured, each named in the spec with the check that settles it: whether `gpt-5.5` accepts the
  operator's effort `max` with a forced function inside 4,096 completion tokens (a paid call, F1b);
  whether an env-only update on an app at 0 replicas starts a replica (F1a).

**Decided.**

1. **The value lives in a new pack file, `orchestration/packs/trading_llm.json`**: the provider, and
   for each of five apps the environment variable that app reads. At merge it says `openai`, which is
   what the fleet runs on the operator's word of 2026-10-07.
2. **The master selects once, where it loads its packs.** A probe may carry its vendor; with a
   declared provider the master keeps that vendor's probes and key and drops the other's. An empty
   setting is today's behaviour. It refuses to start on an unknown provider, an unknown tag, or a
   granted vendor key with no probe.
3. **The unselected vendor's key is withheld**, not handed over untested (DL-36).
4. **The operator's settings gain `llm_provider`**, and its model resolves from the provider, as the
   deliberator's does since DL-100. The container keeps the fake client.
5. **The dashboard chat follows the operator's provider** through a kernel factory and a new OpenAI
   adapter with one forced function call.
6. **The deploy script reads the pack**, so a full `up` keeps the value; it wins over the tunables
   pack's line for the same key.
7. **The command is Python** (`scripts/switch_llm_provider.py`) with the `az` runner injected: report,
   apply to the apps that differ, check nothing else on them moved, read the proof from the graph.
8. **The tunables pack is not edited.** Its three provider lines stay until the fidelity count allows
   a pack edit; work-queue 109 stays open until then.

**Ruled out, and why.**

- *Filter the credential pack in the deploy tooling* (the hand method): the filter would sit in
  PowerShell, unread by the gate, and the master would run a pack the repository does not hold.
- *The command takes the vendor as an argument*: a live-only state, which a full `up` reverts. It
  applies what the pack declares.
- *Hand both keys over and test one*: against DL-36.
- *Select on every call inside the credential report*: prototyped first; it threads an argument
  through two near-full modules and withholds no key.
- *Record the provider on `FleetPreflight`*: a new property on a property-enforced label moves the
  vocabulary pack and turns an image-only retag into a full `up`.
- *The command wakes unchanged apps to re-prove their activation*: temporary scale rules on live
  apps; the fleet check already tests every agent type's credentials, and the command says which
  activations it did not re-prove.
- *A vendor per role*: one provider for all; a second would need the master's selection per agent
  type.
- *Carry the manager's wait and the debate concurrency in the same file*: both would also survive a
  full `up`, but they are not this row; they stay live-only.

**Residue named now.** The return to Anthropic cannot be proven live before its account is funded
(2026-10-11). The operator container still binds the fake client. A rollback below this sprint's
image needs the hand-made eight-probe pack put back on the master.

**S262 build amendment (2026-10-09): proof retry scope.** `--prove-since` alone has no record of
which apps the previous apply changed: D8 forbids adding graph properties, and unchanged apps must
not require fresh activations. Reusing `--evidence-dir` recovers the changed set from the original
before snapshots; without evidence the retry names its conservative scope and requires all
non-master pack targets. Ruled out: infer the changed set from missing activations (that would erase
the very failure being checked), or write a new graph property. No D1-D10 decision is reversed.

## DL-280 - the judge has ruled `revise` on every order since the reward-to-risk floor went to 0, and `revise` changes no order; the causes are in the packet and in the judge's prompt - status: MEASURED; fix PROPOSED (planner, 2026-10-09 10:20 AEDT), told to the operator, not yet confirmed

**The question.** On `sched-2026-10-08` the judge ruled `revise` on TMO because *"the live reward-risk gate
is effectively disabled at threshold 0"*. That floor is a recorded decision
([ADR-0027](decisions/0027-reward-risk-compares-measured-upside-against-measured-downside.md), Correction 2).
Is this one ruling or a pattern, and why does it happen?

**Measured 2026-10-09, no LLM call.** Every `DeliberationRun` with a real debate, and the recorded packet and
turns of TMO's (scripts and outputs: OneDrive `trading-agents-data/f2-sched-2026-10-08/`, `analysis_a.py`).

| Rulings | All | `revise` | `uphold` | `overturn` | Rationale names reward-to-risk |
| --- | --- | --- | --- | --- | --- |
| Before 2026-09-17 | 209 | 161 | 26 | 22 | 29 |
| From 2026-09-17, the floor at 0 (S211) | 35 | 35 | 0 | 0 | 32 |

- 34 of the 35 are Opus's and one is `gpt-5.5`'s, so it is not one vendor's habit.
- **`revise` has no reader.** Execution drops an order only when its ticker is in `vetoed_tickers`
  (`agents/execution/deliberation_gate.py::drop_vetoed`). None of the 35 orders was vetoed or changed.
- **The packet prints the ratio as a gate that passed.** TMO's line: `PM gate outcome: name=reward_risk
  value_reward_risk_ratio=1.004 threshold_reward_risk_ratio=0 -> PASSED (… comparison=DISCLOSURE_ONLY)`. It
  has the form of the eight real gates beside it. Nothing says the ratio is printed and not enforced, or why.
- **The judge's prompt** (`kernel/deliberation_prompts.py::JUDGE_SYSTEM`, version
  `2026-09-30-s245-v6-judge-claude-opus-5`) says *"If the Challenger catches a grounded
  implementation-specific flaw from the evidence, do not uphold the decision"*, and all six of its examples
  rule `revise`. One of them (`alpha158-weight-zero`) rules `revise` because a weight of 0.00 *"is a disabled
  signal"*, which is the shape of the argument made about the floor.
- 🪰 The last column counts rationales that name the theme, by a keyword pattern; a rationale can name several.
- *[not measured]* Whether the judge's earlier prompt versions held the same six examples (77 % `revise`
  before 2026-09-17 suggests so); what the 35 debates cost.

**Reading.** Three causes that add. The packet shows a disclosed number as a passed gate and does not state
the decision behind it. The judge may not uphold once an implementation flaw is named, and this one is on
every order. Every example it was given rules `revise`. So the judge rules on the system's design, which is
the same for every order, and the ruling cannot tell one order from another. The ruling it then gives is
read by nothing.

**Consequence for [DL-264](design-log.md)'s order.** Amendment 6's loop gives `revise` an effect: a smaller
quantity or no order. With this judge it would shrink or drop every order. The judge's contract therefore
comes before the loop, and before the debaters' typed turn, whose worth is read through the judge.

**Proposed (work-queue 118).**

1. **The packet, deliberator only, so no fidelity decision path moves.** A gate whose detail says
   `comparison=DISCLOSURE_ONLY` is not rendered as `PM gate outcome … -> PASSED`. One line, in the manner of
   S255's *rule for every order*, states that the ratio is printed and not enforced, by ADR-0027's decision
   and on its evidence. The same sprint states that the name's previous lot was stopped out that session
   ([DL-240](design-log.md) amendment 2; work-queue 98's *past fills in the ticker*).
2. **The judge's contract**, ahead of the debaters' typed turn: rule on what distinguishes this order from
   the others; a property shared by every order is recorded as a design note and cannot decide the ruling;
   the examples include an `uphold` and an `overturn`. It changes a prompt, so ADR-0010's gate and a paid
   replay apply.
3. **`revise`** takes its effect from amendment 6's loop, in shadow first.

**Proof before either ships:** the ten stored packets replayed on `gpt-5.5`, about $8, on the operator's
word. The bar: the rulings are not all the same, and none rests on the floor.

**Ruled out.** *Raising the floor so the gate can fail:* Correction 2 measured that the ratio does not
predict returns (+0.03 % per trade, 95 % CI −0.17 % to +0.23 %, 47,485 decisions) and that a floor of 0.80
rejects between 0 % and 99 % of a night's book. *Removing the line from the packet:* the debaters would lose
the stop and target geometry, and withholding is what work-queue 98 exists to end. *Dropping `revise` from
the judge's choices now:* under the instruction not to uphold, the rulings may all move to `overturn` and no
buy would be placed; not measured, so not done blind. *The packet line alone:* the same rationales also name
fixed-fraction sizing (a distinction the prompt teaches) and the stop's gap risk on most orders, so the
ruling would probably stay `revise` for another reason shared by every order (not measured).

**Correction, 2026-11-22 ([DL-326](design-log.md)).** Three of the 35 orders were vetoed (USB, AMZN, WFC, the run of
2026-09-17 22:47 UTC), because the code still treated `revise` as a block until `e6b26b90` the next day.

---

## DL-269 - the analyst and the provider record the constants they used, and the packet states the score arithmetic only when it reproduces the record - status: DECIDED (planner, 2026-10-07 18:19 AEDT); SPEC as [S255](sprints/sprint-255-the-packet-states-the-score-arithmetic.md), work-queue 107

**The question.** Step 2 of DL-264 amendment 5 puts the score arithmetic in the packet. EXP-019's arm B is
that text. How does production print it?

**Measured, no LLM call.** The weights, the floor and the span are the analyst's tunables, and the VIX
thresholds are the provider's. No contract field and no run record carries any of them, and an agent may
not import another. Built from the recorded recommendations, the lines equal arm B's for 9 of 9 orders. The
stated rule reproduces the recorded confidence and `technical_score` for 1,765 of 1,765 recommendations that
carry quant metrics (largest difference 1.1e-16). EXP-019's nine orders all have three pillars and a
relative-strength score. The analyst's code has branches they do not exercise: no `rs_score` (946 of 1,765,
none since 2026-09-04), an absent pillar (33), and a fourth pillar that a setting can switch on (0).

**Decided.**

- **D1.** The analyst records on each recommendation the seven constants it used and the names of the
  sub-scores it averaged into the technical and the fundamental score (`Recommendation.score_arithmetic`).
- **D2.** The provider records on the regime context the four VIX thresholds its label was selected with.
- **D3.** The deliberator ends the packet with arm B's three lines, built from those two records.
- **D4.** The lines are printed only when the stated rule reproduces this order's recorded confidence.
  Otherwise one line says why they are withheld. The branches the experiment did not measure are withheld,
  not stated. A record that predates the fields adds no line, so a rebuilt old packet is unchanged.
- **D5.** "Reproduces" is within 1e-9 on the confidence and on `technical_score`.
- **D6.** Both fields are optional. A reader on older code ignores a field it does not know (measured).
- **D7.** The new module joins the deliberator's recipe digest.

**Rejected.**

- *The weights and the sub-score lists hard-coded in the deliberator*, as the experiment's script has them.
  A deploy that changes a weight would make the packet state a false rule, and a new indicator would fall
  out of a list kept in another agent.
- *The weights as extra `quant_metrics` entries.* It changes a line the model already reads.
- *The regime line without its thresholds.* It is not the text that was measured.
- *A rule stated for the unmeasured branches now.* It would be text no experiment has read.
- *All of step 2 as one sprint.* The withheld facts (work-queue 98) need their inventory re-measured and
  their definitions written; the risk figures are not measured at all. Each is its own sprint.

**The gate.** A change to the evidence a model reads is within ADR-0010. The merge waits for EXP-019's
verdict (operator, 2026-10-07). The build needs no model call, so it does not wait.

---

## DL-266 - DSPy runs at run time: the offline placement is reversed, and the first build changes no prompt - status: DECIDED (operator, 2026-10-07 12:05 AEDT; [ADR-0032](decisions/0032-dspy-runs-the-llm-roles-at-run-time.md)); first build SPEC as [S254](sprints/sprint-254-each-debater-turn-is-run-by-dspy-and-the-prompt-does-not-change.md), work-queue 110

**The direction.** The operator, on reading that the runtime is DSPy-free by design: *"May have been an
experiment, i do not know but from the very beginning i intended it to be an active participant. Revert
this decision and let's put dspy back where it belongs."*

**How the offline placement came about** (read from the record, 2026-10-07). No step was the operator's
decision about where DSPy runs.

1. **2026-06-20, ADR-0010.** DSPy adopted, with optimisation *"offline, behind a `PromptOptimizer`
   port"*. The reason given was that the evaluation gate must not depend on the tool.
2. **2026-07-02 (`33eb1cd5`).** `dspy` landed in an optional `optimizer` extra that no Dockerfile
   installs.
3. **2026-09-20, DL-184.** A new advisory against `diskcache`, which arrives only through `dspy`, was
   accepted by the planner on the premise that no container installs it.
4. **2026-09-30, DL-250 and S246 (DL-252).** The operator asked for the guided chain of thought to be
   recorded. DL-250 left the placement open between (a) DSPy in the image and (b) DSPy offline with a
   parity-tested runtime parser. The S246 spec chose (b) for three reasons: the advisory, LiteLLM on
   the live call path, and a DSPy upgrade silently changing a live prompt.

**The operator's question the same hour:** *"there was a security issue with dspy. maybe decision to
pause was because of it?"* Partly. The offline placement is three months older than the advisory. The
advisory then became the first of the three reasons in step 4. It is against `diskcache`, not DSPy's
own code, and it is still unfixed: 5.6.3, the affected release, is the latest on PyPI today.

**Measured before deciding how** *[2026-10-07; DSPy 3.4.0, the lock's version; no LLM call, no
network; `main` at `02e4f865`]*. A guided turn was run by `dspy.ChainOfThought` through an engine that
wraps our own `LLMClient`, and compared with `main`'s `guided_turn`. The script is in S254's Appendix
and runs in a worktree with no `.env`.

| What | Measured |
| --- | --- |
| The new turn against `main`'s, over both roles × 3 user cases × (17 parse cases, 2 blank completions, a stopped call, a transport error, a timeout) | **132 of 132** give the same `DebateTurnRecord` or raise the same exception |
| What the vendor client receives | 132 of 132: exactly one call, with `main`'s system and user text |
| The same with `litellm` and `diskcache` unimportable | 132 of 132; neither is loaded even when importable |
| Files written to DSPy's cache directory, disk cache off | 0 |
| Calls DSPy keeps in memory with `disable_history=True` | 0 |
| A failure of our client | arrives as `LMUnexpectedError` with our exception as `__cause__`; the client is called once |
| A reasoning with a trailing comma | DSPy's own parse repairs it; `parse_guided_turn` refuses it (DL-252 D6) |
| Four plain threads sharing one program, each in its own `dspy.context` | 4 of 4 correct |
| Loading DSPy beside the deliberator (planner's Windows machine) | import + 0.9 to 1.4 s; 58 → 83 MB at import, about 120 MB after a turn; first turn + 2.3 s once, later turns + 7 ms. The container has 1.0 Gi |
| Packages the `optimizer` extra adds to the deliberator image's 56 | 41 |
| Packages `uv.lock` reaches only through LiteLLM or `diskcache` | 33, of which **8 are loaded by DSPy anyway** (`attrs`, `jsonschema`, `jsonschema-specifications`, `referencing`, `rpds-py`, `pygments`, `pyyaml`, `rich`) |
| `uv sync --no-install-package` in the Dockerfiles' `uv==0.4.29` | present |
| CI's environment | no DSPy: `uv sync` with no extra |

**Measured again at 12:24 AEDT, after the spec, with the two packages not installed at all.** The rows above
made them unimportable inside an environment that had them. In a fresh environment holding the deliberator
image's package set less `litellm` and `diskcache` (96 requirement lines from the lock, installed without
dependency resolution), the same script gives 132 of 132, and the deliberator's entrypoint imports beside
DSPy. *[not measured]* The Linux image itself: the local Docker daemon did not answer, so the first proof
of the built image is the build workflow's entrypoint smoke after the merge.

So the three reasons of 2026-09-30 are each met with DSPy in the image: the image leaves `diskcache`
out, the call goes through our client and never through LiteLLM, and the golden pins the wire text.

**The planner's decisions under the operator's direction** (delegated technical decisions; S254 builds
D1 and D3 to D7, the planner does D2 at merge).

- **D1 — the engine and the program live in `kernel/`**, in modules `kernel/__init__.py` never
  imports. *Rejected:* `agents/deliberator/`, because the judge and later roles would need them moved.
- **D2 — `dspy` goes in the `dev` group, so CI has it, and stays in the `optimizer` extra the one
  Dockerfile names.** *Rejected:* a base dependency (fourteen images would carry a library they never
  run); a renamed extra (churn in every recorded command for no behaviour).
- **D3 — strict JSON is kept: a `ChatAdapter` subclass, JSON fallback off, whose `parse` is
  `parse_guided_turn`.** *Rejected for this sprint:* DSPy's own parse. It repairs JSON, and
  `DLIB-OUT-06` records the reasoning *"exactly as the model wrote it"*. Whether to accept a repair
  and record that it happened is a later decision.
- **D4 — the image leaves out exactly `diskcache` and `litellm`.** *Rejected:* the extra whole
  (against DL-184); a list computed from the lock (8 of its 33 are loaded, so `import dspy` would
  break); a list of what one probe never loaded (not proof). The unused remainder is a later chore.
- **D5 — the caller sees the client's own exception.** The one function that runs a program re-raises
  `LMUnexpectedError.__cause__`, and a blank completion raises `empty_debate_turn` inside the engine.
  *Rejected:* letting DSPy's wrapper reach `fault_boundary`, which would name DSPy's class as the
  fail-open reason.
- **D6 — the prompt-recipe digest covers the installed DSPy version.** *Rejected:* hashing DSPy's
  source tree.
- **D7 — DSPy is imported and the programs built when the agent module is imported; each turn builds
  its own `dspy.LM` around its own client (`cache=False`, `num_retries=0`) and enters `dspy.context`
  with the history off in the serving thread.** *Rejected:* a lazy import, which lets a broken image
  start, activate and fail its first debate at night.

**What the first build is, and is not.** S254 changes who renders and who calls. The model reads the
same bytes and the graph records the same fields, and that is its proof. The judge, `dspy.History`,
`dspy.Refine`, typed weights (work-queue 107) and a loaded optimised program each follow as their own
change; a changed prompt still passes ADR-0010's gate.

**The operator's prototype, read against this.** The operator, the same hour: *"there is a prototype of
code suggested to me. Can you take it into consideration"*. The only prototype on file is
[R010](research/debate-pipeline-prototype/INDEX.md), so this reading is of that one. Its shape is three
callable roles, each returning typed JSON, composed by a plain loop in which the judge's directives feed
the next round. That is the shape of a DSPy program: three predictors and a `forward()`. With DSPy in
the runtime the same three predictors serve twice. In production each runs in its own container and the
manager's `_debate` is the loop, as today. Offline they compose into one `dspy.Module` whose `forward()`
is that loop, which is what `Evaluate` and GEPA run. So R010 sets the order of work after S254: the
judge's ruling becomes typed and carries directives, then a later-round turn takes the other side's
points and those directives as a typed input and must answer them (DL-264, goals a and b). What R010's
reading ruled out stays ruled out: a model that writes the plan, a judge inside the loop it rules on,
and risk figures computed by a model.

**Not decided.** Whether a repaired reasoning is accepted. When the operator agent's prompts move.
Whether LiteLLM's unused dependencies are trimmed from the image.

**The planner's miss.** DL-250 asked the placement question and S246's spec answered it inside a
"road not taken" paragraph. It reversed nothing the operator had said, but it settled something the
operator cared about without putting it to them. A choice about where a framework the operator named
runs is a direction, not a build detail.

---

## DL-265 - the Anthropic account is empty until Sunday 2026-10-11, so the debate runs on OpenAI for the week; the switch took five live changes where it should take one - status: DONE live (operator, 2026-10-06); the one-switch fix is work-queue 109

🔁 **2026-10-07 17:18 AEDT, a second measured debate (S254's F1).** The same GILD packet through the merged code, `gpt-5.5`, the fleet's settings:
**$0.79** against $0.66 the day before, so a debated buy costs $0.66 to $0.79 and three a night about $2.40. All of the
difference is output: 22,195 output tokens. **Discovered constraint:** the defender's two turns wrote 6,363 and 7,738
output tokens against a cap of 8,192, and on this vendor the model's reasoning tokens count against the cap. A turn over
it stops with `length` and fails its order open. Opus peaked near 3,000. The cap is bounded at 8,192 in the settings, so
raising it is a code change: work-queue 111. *Not taken:* lowering the effort to `medium` live tonight. It would change
what the debaters write on a vendor whose rulings are already not pooled with Opus's, on one observation.

🔁 **2026-10-07 12:20 AEDT (operator): *"Keep it on OpenAi whilst we are plumbing."*** The debate stays on
`gpt-5.5` while the DSPy runtime and the debate workflow are built (ADR-0032; DL-264 amendments 5 and 6), not
only until the top-up of 2026-10-11. The restore steps below are kept for the day the operator calls for
them, and are not run before. The live-only state therefore lasts longer than this entry assumed: a full
`up` still reverts it, which is what work-queue 109 fixes.

**What the operator decided, in order.** Asked to top up the Anthropic account after EXP-019 emptied it
(DL-264 amendment 3): *"No, no funds until coming Sunday"*. Then: *"re-wire for Chat GPT and get the
pipeline going"*. And, watching it being done: *"that SHOULD be a configurational change and a trigger"*.

**What stood in the way** *[measured 2026-10-06, read in the code and on the fleet]*.

- **Each deliberator must pass both vendors' probes.** The credential-test pack lists `anthropic` and
  `openai` for all three, and the fleet check counts every failing probe, required or not
  (`agents/master/credential_test.py`, `fleet_preflight.py`). Setting the provider alone would have left
  them refused.
- **The operator agent has no provider setting** and its only probe is `anthropic`. One refused agent
  makes the run degraded, and a degraded run holds its buys whoever is missing.
- **The tunables pack is a fidelity decision path** (`scripts/replay_fidelity_git.py`). Changing the
  provider there and recording a deploy would have reset the clean-session count two days before the
  verdict of 2026-10-08.
- **Without the switch:** the September drain's four recorded failures read `degraded` under today's
  code (4 of 4), and no degraded run has ever been placed (0 of 84 `RunRequest`s), so four nights would
  have run a path proven only by unit tests, with no buys.

**What was changed, live only, 12:30 to 12:50 UTC.**

| App | Change | Everything else |
| --- | --- | --- |
| `master` | `MASTER_CREDENTIAL_TESTS_B64` = the repo pack without the four `anthropic` probes (8 of 12 tests remain) | image `s251`, resources, scale, secrets, ingress and identity equal the snapshot |
| `deliberator-manager`, `-proponent`, `-opponent` | `DELIBERATOR_LLM_PROVIDER=openai`; the models resolve to `gpt-5.5` | the same |

No code moved and no `DeployRecord` was written: the fleet's deployed commit is still `d526faf4`. The
snapshots and the temporary declaration are in OneDrive `trading-agents-data/rewire-2026-10-06/`.

**Proven.**

- **The vendor.** The fleet's own probes, run with the fleet's keys: `openai` passed, `anthropic` failed.
- **The debate, offline.** One full debate on `gpt-5.5` through the production functions, on GILD's
  recorded packet: 4 of 4 guided turns read, the slowest call 54 s against the 120 s limit, the judge's
  JSON read (`revise`). **$0.66 for the order.**
- **The fleet, live.** The master and the three deliberators were woken under their own rule names. The
  fleet check **passed twice with 0 failures over all 15 agent types**; each deliberator reached
  `state active` with `openai` declared, tested and passed; 0 escalations, 0 faults, no run and no
  debate written. The four wake windows were restored and equal their snapshots.

**What it means for the week.**

- **A debated buy costs about $0.66**, so three buys a night are about $2 and twelve about $8, on the
  OpenAI account, whose balance the planner cannot read.
- **The model change is ungated.** DL-24's gate needs an Anthropic judge, which has no credit. `gpt-5.5`
  ruled on 136 orders in August and September. This week's rulings are its own and are not to be pooled
  with `claude-opus-5`'s.
- **The operator agent activates unchecked** and its chat fails on use until the account is funded.
- 🪤 **The state is live only.** The pack still says `anthropic`, so any full `up` puts both changes back.
- **EXP-019 does not move.** It is pre-registered on `claude-opus-5`; another model is another experiment.

**To restore, after the top-up and a fresh probe of the Anthropic key:** set
`DELIBERATOR_LLM_PROVIDER=anthropic` on the three deliberators and the master's
`MASTER_CREDENTIAL_TESTS_B64` from the repo pack, then compare each app with its snapshot.

**Ruled out.**

- *Change the pack and run a full `up`.* It resets the fidelity count, and the state is temporary.
- *Mark the probes not required.* The fleet check counts them anyway.
- *Leave the operator agent's probe.* The run would be degraded and the buys held.
- *Fire a test run now.* It would decide today's as-of again with three orders already queued for the open.

**Owed.** The morning check of `sched-2026-10-06`, the first run on OpenAI: a normal posture, the run's
`role_models`, buys submitted, the night's cost. The restore after Sunday. Work-queue **109**.

---

## DL-264 - the debaters answer each other only by habit, and the judge has given every debate since 2026-09-17 the same ruling on the same closed grounds - status: MEASURED (planner, 2026-10-06 21:50 AEDT); direction DECIDED (operator, 2026-10-06: the debaters first, and whether they can weigh the evidence; work-queue 107)

**The operator's focus (2026-10-06).** *"How our trio of experts can be made to produce a) discussion
b) qualified answer to the debate issues."* This entry measures where the three roles stand on both. It
adds to DL-250 (do the roles understand the evidence), work-queue 75 (one-sided examples) and
[ADR-0029](decisions/0029-a-revise-is-a-finding-an-overturn-is-a-block.md) (what a ruling binds). It
re-opens none of them.

**Measured.** *[2026-10-06, read-only, no LLM call]* All 88 `DeliberationRun`s. The denominator is every
order with recorded turns that did not fail open: **243 orders in 42 runs**. 🪰 The "names the other
side" and "concedes" rows are word matches, so they are upper bounds on engagement, not proof of it.

| What | Measured |
| --- | --- |
| Rulings since 2026-09-17 | **34 of 34 `revise`**, over 11 runs (one is the planner-fired test run of 2026-10-01). Last `uphold` 2026-09-15, last `overturn` 2026-09-01 |
| What those 34 rationales rest on | `reward_risk` or its zero threshold **30**, sizing **19**, correlation **10**, sentiment or news **2** |
| The judge's rationale | median **230** characters (49 to 740); names the defender in **14 of 243** (6 %), and in 2 of the last 34 |
| Who speaks last | the challenger, in **73 of 73** debates since 2026-09-01 |
| Round 2 names the other side | defender 136 of 235 (58 %), challenger 100 of 243 (41 %) |
| Round 2 concedes something | defender 63 of 235 (27 %), challenger 53 of 243 (22 %) |
| Guided turns whose reasoning could not be read | 1 of 36 (a challenger round 2 wrote its `argument` inside the reasoning JSON) |

Forty older records (2026-08-07 and 08-08) list their turns out of order. Not investigated; every
record since 2026-09-01 is in order.

**One debate read in full: GILD, `sched-2026-10-05`** (4 turns, each about 4,000 characters).

- **There is an exchange.** The defender's round 2 opens on the challenger's claim (*"the only risk
  check with a non-zero threshold is the one it barely cleared"*), answers it with four gates from the
  packet, answers the sizing and the confidence points, and concedes one gap (no fill-price re-check).
  The challenger's round 2 answers the defender's "scaled beats flat" with the packet's own numbers
  (the target is the same in both modes; the stop is 2.00 ATR against a 1.73 ATR target).
- **The last turn adds a point nobody can answer:** the confidence floor rejected 0 of 37 candidates.
- **The ruling restates the challenger's last turn.** It names `reward_risk`, the skew, the sizing
  headroom and the sector slot, and addresses none of the defender's three answers.
- **The contested points are about the gates and the bracket.** The stock's own evidence
  (fundamentals, sentiment 0.750, beta) is read in round 1 and the sentiment is never contested.
- **Every demand is a change to the system** (*"set threshold_reward_risk_ratio above 0"*,
  *"re-check sizing at fill"*). No one acting on one order can make it.

**Why, read in the code.**

1. **Nothing asks for a reply.** A guided turn is `readings`, `gaps`, `argument`
   (`kernel/deliberation_guided.py`), and the role prompts say *argue for* and *attack*
   (`kernel/deliberation_prompts.py`). Answering the other side is the model's habit. It is not a
   recorded step, so it cannot be scored, and it is absent from about half of round-2 turns.
2. **The challenger closes.** `_debate` (`agents/deliberator/poll.py`) asks the defender, then the
   challenger, in each round, and the judge reads the transcript straight after the challenger's
   last turn.
3. **The judge is asked for one line and has been shown one ruling.** `JUDGE_SYSTEM` asks for
   `{"ruling", "rationale": "<one line>"}`. All six of its examples rule `revise`. It is told not to
   uphold when the challenger "catches a grounded implementation-specific flaw", and the challenger is
   told to find one and to say why it forces REVISE or OVERTURN. The ruling has no place to list the
   contested points, say who prevailed on each and on which reading, or say what would have to change.
4. **The issues are about the system, and they are closed.** The floor of 0 on `reward_risk` (ADR-0027
   Correction 2, EXP-011), fixed-fraction sizing (EXP-012) and the correlation cutoff (EXP-008) are
   each measured and decided. No role is told so. ADR-0029's decisions 2, 3 and 4 (a block names a
   fact about this order; the judge is told what each ruling does; a `revise` lands in a register,
   deduplicated by ground) were sequenced after S214, are not built, and are not in the work queue.
   Since S214 a `revise` does not block. **So for three weeks the debate has changed no order, and
   its finding has had no reader.**

**What the two goals need, as far as the measurement shows.** Not decided; the direction is the
operator's.

- **(a) A discussion** needs replying to be a recorded step: a turn after the first lists the other
  side's points and answers each (concede, rebut with a reading, or name it as a matter for the
  system, not this order). The last word must not open a new point, or the defender gets a closing
  reply.
- **(b) A qualified answer** needs the ruling to be built from the issues: each contested issue, both
  positions, the judge's finding, the reading it rests on, and whether the issue is about this order
  or about every order. An issue about every order goes to ADR-0029's register with its standing
  answer, and that answer is given to all three roles as a definition (DL-250's rule: true of every
  order, the same for every role).

**Not measured.** Whether a reply answers the point it names (it needs a typed record or a reader);
what a closing turn would cost; whether ADR-0029's tests 1 to 5 were ever read as a set (test 3 feared
`overturn` above 20 %; it reads 0 of 34).

🧭 **AMENDMENT, 2026-10-06 22:24 AEDT — the operator's direction: the debaters first, and whether they can weigh the
evidence.**

**The direction.** *"I would start with deliberators. Why? They are the source of data for the rest of
the process. … If the source is bad then the rest of the data is a 'fruit of a poison tree'."* And
what to concentrate on: *"Can we make LLM understand and assign 'weights' to the quant values we send
them. … Can they be made to understand not only the value, but general significance of an indicator in
relation of other indicators. … I want to make sure the decisions are made based on facts."* The
planner had proposed starting with the judge. The order is now the defender and the challenger, then
the judge, and the first question is significance, ahead of the reply step and the issue-built ruling
above.

**Measured the same day** ([rounds-and-weights](research/dspy/rounds-and-weights.md); no LLM call).

- **The system has weights, and no role is shown them.** Confidence = 0.30 + 0.60 × (0.50 × technical
  + 0.30 × fundamental + 0.20 × sentiment). The VIX is not in the score: it selects the regime, which
  sets the floor and the base stop and target. The packet prints the scores with no weight and no
  formula.
- **GILD cleared its floor only on the sentiment score** (0.628 against 0.600; 0.598 with sentiment at
  a neutral 0.50). The debate spent two rounds on *"an undisclosed mapping"* between two numbers that
  one line of code relates, and named the sentiment score once.
- **Nine debates store their packet.** The code's weights reproduce the confidence in 9 of 9. Five
  would fail the floor with one pillar set to neutral. In the three that hinge on sentiment, the
  judge's ruling mentions sentiment in none.

**DSPy, read at 3.4.0 and probed offline** (the operator: *"Read it and tell me what you think"*). The
site has no example of roles arguing. `dspy.History` carries rounds as real message pairs, where we
paste one text block. The experimental decision types (`Score`, `Choice`, `Noul`) with `ReAnchor` make
a stated weight a typed number that can be compared and calibrated, and they work beside S246's guided
reasoning, as top-level fields only. They record a weight. They do not make it right.

**The planner's answer to the question.** A model will state a weight for anything, so a stated weight
proves nothing by itself. It can be checked against two references that exist today at no cost: the
code's arithmetic (which pillar this order hinges on), and a changed input (do the weight and the
argument follow it). Whether the code's own weights are right is a third question that only outcomes
answer, and fundamentals and sentiment have no history in the replay cache (DL-232).

**Next step, proposed (not approved: it spends money).** One pre-registered experiment on recorded
packets before any production change, EXP-019: the two debaters' first turns with typed weights, on
today's packet and on the packet plus the arithmetic, each with the hinge value moved. The call count
and the dollar budget are stated in the pre-registration. After it, the packet states the arithmetic
(with work-queue 98) and the turn records its weights. Work-queue **107**.

**Finance models from Hugging Face** (the operator: *"may be relevant or not"*).

- **Not for the three roles' reasoning.** No model knows what our keys mean in this system, which is
  the measured defect. *[assumed, not measured]* A smaller model is also weaker at the strict typed
  output the harness depends on.
- **Relevant in one place this entry measured.** The sentiment score decided 3 of 9 orders. It is a
  word count over headlines, and GILD's list includes headlines about other companies. Scoring it with
  a finance-tuned model is the existing champion–challenger track.
- **A later arm, not a first step.** All three roles run one model (`claude-opus-5`, read from the run
  record), so they may share blind spots. A second model family as one debater can be an arm of the
  same experiment.

🪰 The last section is the planner's knowledge of those models, not a survey made today.

🩹 **CORRECTION and AMENDMENT 2, 2026-10-06 22:57 AEDT — the VIX sets nothing; the experiment is approved and
pre-registered.**

**Correction.** The amendment above says the VIX *"selects the regime, which sets the floor and the base stop
and target"*. That is what the packet's `Regime:` line suggests, and it is wrong. *[measured 2026-10-06, the
whole mechanism read]* `classify_regime` turns the VIX into a label. The provider then builds every
`RegimeContext` from four settings constants (`agents/provider/agent.py`), the same under every label. The
label is read only to be printed: the analyst's summary sentences, the packet and the trace. **In today's code a
large VIX changes no score, no floor, no stop and no target.** On the operator's own example (*"a large VIX or
great company data?"*) the code gives the VIX no weight at all, so any weight a debater puts on it is the
debater's own. EXP-013 measured that scaling risk down under stress loses; nothing tells the debaters so.

**Approved.** Operator, 2026-10-06: *"go ahead"*, on *"OK to spend up to $10 on it?"*.
[EXP-019](research/experiments/EXP-019-do-the-debaters-know-what-an-order-hinges-on.md) is pre-registered: nine
recorded packets and four with the relative-strength band moved; today's packet against the packet plus the
arithmetic; each debater answers, with a probability, whether the order hinges on each pillar; the bars are set
before the run. Estimate $7.70; no call starts after $9.00.

**Not decided.** Whether the packet's `Regime:` line should stop presenting four constants as the regime's. It
belongs with work-queue 107's packet change.

🔴 **AMENDMENT 3, 2026-10-06 23:14 AEDT — EXP-019 was stopped by an empty LLM account, and it is the fleet's account too.**

**What happened.** After 31 of the 52 planned calls ($3.91) the vendor refused the next four: *"Your credit
balance is too low to access the Anthropic API"*. The fleet's `anthropic-api-key` is the same key as the
planner's (compared by hash), so the three deliberators and the operator agent have no credit either.
*[by S227's design, not tested tonight]* A run whose only failing checks are the LLM agents proceeds with its
buys held.

**The planner's miss.** The spend was approved; the balance was never asked about, and the planner cannot read
it. A paid experiment draws on the same balance as the nightly debate. The planner's standing rule from now:
ask what the balance can carry before a paid run, and count the fleet's night first.

**Interim, not a verdict** ([EXP-019](research/experiments/EXP-019-do-the-debaters-know-what-an-order-hinges-on.md), Appendix R; phase 2 has not run). With the arithmetic in the
packet, 45 of the 45 answers given are right. On today's packet 34 of 45 are, and all 11 errors are false
alarms: a debater today names more pillars as decisive than are.

**Found by an arm-B turn, and checked against the packet: MRK was approved on a rival's good news.** MRK's
order on `sched-2026-10-05` cleared its floor only on its sentiment score (0.7167; neutral gives 0.5918). 7 of
its 20 headlines are about Vaxcyte's pneumococcal vaccine trial win, two of them *"Takes Aim at Pfizer and
Merck"*, and the word count reads *spikes*, *soars*, *win* and *success* as good news for Merck. The live debate
that night ruled `revise` on the `reward_risk` gate and never raised it. The challenger given the arithmetic
found it in one turn. Filed as work-queue **108**.

**Owed by the operator:** the top-up, before the fleet check that precedes `sched-2026-10-06` (22:30 UTC).
**Owed by the planner after it:** the remaining 21 calls (about $2.80), on the operator's word that the balance
can carry them.

📎 **AMENDMENT 4, 2026-10-07 00:00 AEDT — the operator's prototype is filed as R010, and two of its ideas feed the two goals.**

The operator supplied a generic debate-pipeline prototype (a proponent, an opponent, a judge that computes risk
and issues directives, and a revision loop) and asked for it to be filed as research:
[R010](research/debate-pipeline-prototype/INDEX.md). The planner's reading, not a decision:

- **For goal (b), a ruling needs a reader.** The prototype's judge issues directives that the next round must
  answer. Here the reader cannot be a model that rewrites the order (ADR-0017, ADR-0022). It is ADR-0029's
  register for a point about the system, and the other debater's next turn for a point about this order.
- **For decisions that rest on facts, risk figures belong in the packet.** The prototype has the judge compute
  VaR and expected shortfall. Computed in code and defined, they are evidence (work-queue 98). Computed by a
  model, they are not.
- **Not taken:** a model that writes the trading plan, a judge inside the loop it rules on, and the generic
  parameter list.

🧭 **AMENDMENT 5, 2026-10-07 12:15 AEDT — the prototype is the shape to build, adapted; amendment 4's "not taken" was the wrong reading.**

**The direction.** The operator, on the prototype of amendment 4: *"it does not have to be implemented
VERBATUM. It can bee adpted to our needs."* Amendment 4 sorted its parts into taken and not taken. Read as
a shape to adapt, each part has a form here. The part-by-part table is in
[R010](research/debate-pipeline-prototype/INDEX.md).

**What the adapted debate is.** Three typed roles and a loop. The defender argues for the order the
pipeline wrote. Each of the challenger's points carries a reading, a severity, and whether it is about
this order or about every order. The judge returns a ruling built point by point, with directives. After
round 1 the judge states what is still open, round 2 must answer each point, and the judge rules. Risk
figures are computed in code and shown to all three. This is goals (a) and (b) of this entry in one
design: the directive is what makes a reply a recorded step, and the point-by-point ruling is the
qualified answer.

**The one part not carried over, on purpose.** In the prototype the loop revises the plan. Here a ruling
can stop a buy and change nothing else (ADR-0029 decision 1: the model may subtract, never add). So the
loop improves the debate and the ruling, not the order. Letting a ruling shrink an order is a
capital-risk decision, and it stays the operator's to reopen.

**The order of work.** Each step is its own change, and a changed prompt passes ADR-0010's gate with its
budget stated first.

1. **DSPy in the deliberator's process**, with no prompt changed: [S254](sprints/sprint-254-each-debater-turn-is-run-by-dspy-and-the-prompt-does-not-change.md), specced
   ([ADR-0032](decisions/0032-dspy-runs-the-llm-roles-at-run-time.md), DL-266).
2. **Facts in the packet**, all computed in code: the score arithmetic (work-queue 107), the withheld
   facts (work-queue 98), risk figures for the order and for the book, each with a definition
   (work-queue 97 c). Building it needs no model call. Its paid check is EXP-019's arm B.
3. **The debaters' typed turn:** what the order hinges on, and for the challenger a severity and a scope
   on each point. After EXP-019's verdict.
4. **The judge's typed ruling**, point by point, with directives and a probability for each ruling. The
   judge is told what each ruling does (ADR-0029 decisions 2 and 3).
5. **The loop:** the judge's open points after round 1, an answer to each in round 2, and an early end
   when none is open. *[ASSUMED, not measured]* an order with no open point then costs 3 calls where it
   costs 5 today, and one with open points costs 6.
6. **The register** for directives about the system (ADR-0029 decision 4).
7. **One offline program** composing the three predictors, for evaluation and GEPA (work-queue 97 d).

Steps 2 and 3 keep the operator's order of 2026-10-06: the debaters first. Step 1 does not wait for the
Anthropic account. Steps 3 to 5 each need a paid replay.

**Not decided.** How many points a ruling may hold. Whether the judge's statement of open points is its
own call or part of its ruling. Which risk figures the book supports today: nothing is measured.

🧭 **AMENDMENT 6, 2026-10-07 12:20 AEDT — the loop that revises the plan is the workflow, and it is carried; amendment 5's exclusion is withdrawn. The debate stays on OpenAI while this is plumbed.**

**The direction.** Amendment 5 said the prototype's loop *revises the plan*, and left that part out. The
operator: *"the workflow is what we are after."* The planner reads this as: the cycle itself is the thing
to build. A proposal is critiqued, the judge sends it back with directives, the proposal is revised, and it
goes round until the judge accepts or the rounds run out. A loop in which only the arguments change is not
that workflow. 🪰 If the operator meant the process without a changed order, the revision step below is
dropped and the rest stands.

**What a revision can be here.** The model may subtract, never add: the founding constraint is kept. So a
revised order is the same ticker and side with a smaller quantity, or no order. Nothing else about an order
is a model's to move: the stop and the target are measured from volatility (ADR-0019, ADR-0031), and the
entry is the session's (ADR-0018). The judge's directive is typed. The revised order is checked in code
against those bounds and run again through the PM's own gates, and the next round debates the revised
order.

**Shadow first.** While the workflow is being built, the revised order is recorded beside the original and
the original is what executes. `revise` therefore still changes no order, ADR-0029 stands as written, and
the plumbing reverses no law clause. Each revision is scored against what the unrevised order went on to
do. Making a revision binding is a capital-risk decision: it needs that ledger, an ADR that amends
ADR-0029, and a law cycle (`DLIB-NEV-02`, `DLIB-OUT-04`). It is the operator's, and it is not part of the
plumbing. *Why not binding at once:* 34 of the last 34 rulings are `revise`, 19 of them on sizing, which
EXP-012 measured and closed. A binding revision today would shrink every order on a ground already
answered.

**The order of work, changed in two places.** Step 5, the loop, now includes the revision, in shadow:
directives, a revised order, the code's re-check, the next round, the judge's acceptance. A new last step
is added: the revision becomes binding, on the operator's decision.

**Vendor.** The operator, in the same message: *"Keep it on OpenAi whilst we are plumbing."* See DL-265's
note. Every live check and replay of the plumbing runs on `gpt-5.5`. *[the planner's reading]* A judgement
of prompt quality (EXP-019, a GEPA run) is not plumbing, and stays on the model production is meant to run.

**Not decided.** Who writes the revised quantity: the defender, inside the bounds, or code from a typed
directive. How many rounds the cycle may take, against what each costs.

🧭 **AMENDMENT 7, 2026-10-07 18:19 AEDT — step 2 is three pieces and the arithmetic goes first; the quality checks are to be read on both vendors.**

**Step 2, split.** Read against the code, "facts in the packet" is three pieces at different stages. The
score arithmetic is measured and prototyped, and is packaged as
[S255](sprints/sprint-255-the-packet-states-the-score-arithmetic.md) (DL-269). The withheld facts (work-queue 98) rest on an inventory of 30
September and have no definitions written. The risk figures have no measurement. The last two follow as
their own sprints, each after its measuring.

**The operator, on EXP-019's remainder:** *"$2.80 is ok."* The run resumes on Opus when that account is
funded (2026-10-11).

**The operator, the same hour:** *"maybe we should continue testing on OpenAI to get confidence tat if we
HAVE TO swap from anthropic to openai again it will give up comparable results."* Amendment 6 recorded the
planner's reading that a judgement of prompt quality stays on the model production is meant to run. That
reading is too narrow. The fleet debates on `gpt-5.5` this week, a forced swap can happen again, and the
first real debate on it already showed one difference: the defender writes 2.7 times the output it writes
on Opus for the same order (6,363 and 7,738 tokens against 2,334 and 2,853) and reaches 94 % of the cap
(work-queue 111). **Direction:** a check of what the roles understand is run on both vendors, on the same
frozen cases, and compared answer by answer.

**Run, 19:10 AEDT ([EXP-020](research/experiments/EXP-020-on-the-same-cases-does-gpt-5-5-know-the-hinge-as-opus-does.md), $6.52, the operator approved $7).** With the arithmetic `gpt-5.5`
answers 54 of 54 hinge questions right and is on Opus's side of 0.5 in 45 of 45 answers both gave. On today's
packet the two guess, and differently (5 of 36 on opposite sides). So the arithmetic is also what makes a
vendor swap safe on this question. `gpt-5.5`'s defender writes twice Opus's output, and the fleet's cap would
have cut 5 of its 16 typed turns: work-queue 111 now has a measured frequency and comes before step 3.

**Found the same evening, 20:37 AEDT: the measured text has a false clause.** S255's builder stopped while
pinning the first line: arm B's first line says that inside `quant_metrics` *each key ending in `_score`* is a 0-100 band score. Four such keys are on a 0-1 scale: `technical_score`, `fundamental_score`, `sentiment_score` and `composite_score` (measured over 1,765 recorded recommendations: 20 distinct keys end in `_score`, and these four never exceed 1.0).
The planner wrote that sentence for EXP-019 and carried it into S255's spec as frozen text without checking it
against the keys. Corrected on S255's branch: one clause excepts the four keys, and the other two lines are
unchanged. **What it does to the gate:** EXP-019 and EXP-020 measured the uncorrected line, and every answer
was right with it. The corrected line is not measured. *Decided by the operator ("run it") and done,
20:59 AEDT ([EXP-021](research/experiments/EXP-021-does-the-corrected-first-line-read-as-well-as-the-measured-one.md), $3.29):* with the corrected line `gpt-5.5` answers 54 of 54
right, and all 54 are on the side they were on with the uncorrected line. The corrected text is measured on
`gpt-5.5`. It is not measured on Opus, and EXP-019's remaining calls will measure the uncorrected line there.

**As it was proposed, before the run.** EXP-019's frozen cases on `gpt-5.5`, with the runner's vendor as the only
change. *[estimated, not measured]* On Opus a call cost $0.126 (31 calls, $3.91). The one debate measured on
both vendors cost 1.6 times as much on `gpt-5.5`, so about $0.20 a call: about $7 for the 36 calls that
answer H1, about $10.50 for all 52. It can run now, because that account is funded. A stop at the output cap
counts as an unread answer, as the pre-registration already says.

---

## DL-252 - each debater turn is a DSPy-rendered guided turn, reproduced without DSPy, parsed strictly, and recorded with its packet - status: DECIDED (builder, 2026-09-30; S246)

🔁 **Reversed in part, 2026-10-07 ([ADR-0032](decisions/0032-dspy-runs-the-llm-roles-at-run-time.md), DL-266).** DSPy now runs in the deliberator's
process. D1's frozen literals are retired by S254. D2, D3, D5, D6, D7 and D8 stand.

**Why.** DL-250's amendment (the operator, 2026-09-30) asks for the *guided* reasoning, the structure
`dspy.ChainOfThought(..., rationale_field_type=GuidedReasoning)` imposes, recorded so it can be scored
later for completeness and truth (S247).
[S246](sprints/sprint-246-every-debate-turn-records-how-it-read-the-evidence.md) settles DL-250's open
runtime placement as option (b): DSPy renders and parses offline into a golden fixture, and the runtime
reproduces both without importing it. These are the builder's decisions inside it; the planner's
recommendations were taken for D1 and D4.

**Measured before deciding (DSPy 3.3.1, read in source and run).** `ChatAdapter.format_system_message`
is the field-description block, `\n`, the structure block, `\n`, then the task description, which is
`textwrap.dedent(instructions)` split with `str.splitlines()` and each line prefixed with `\n` plus 8
spaces: blank lines are indented too, a trailing newline disappears, and common indentation is
removed. The user message is the three input sections and one output-requirements sentence joined by
a blank line, then stripped. `parse` splits `completion.splitlines()` on `\[\[ ## (\w+) ## \]\]`
matched at the start of each stripped line (the rest of that line is content), keeps the **first**
section of each name, ignores a preamble and unknown headers, strips each section, and never needs
`[[ ## completed ## ]]`. A typed field goes through `json_repair.loads`, then `ast.literal_eval`, then
pydantic. `ConfigDict(frozen=True)` leaves the rendered JSON schema byte-identical; `extra="forbid"`
or `"allow"` adds `additionalProperties` to it.

**D1 — the frozen text lives in `kernel/deliberation_guided_format.py`; a CI test proves it equals the
golden.** Three literals: `GUIDED_TURN_PREFIX` (DSPy's field-description and structure blocks, with the
`\n` that follows each), the objective lead (*"In adhering to this structure, your objective is: "*)
and the user message's output-requirements sentence. Newlines are written as `\n` escapes, so the
trailing spaces DSPy emits stay inside string literals. B1 compares all three, and whole rendered
messages, with `tests/fixtures/deliberation_guided_golden.json`, which only
`scripts/render_guided_turn_golden.py` writes. A second test recomputes `GuidedReasoning`'s JSON schema
with pydantic the way DSPy does (type key first, `ensure_ascii=False`) and requires it inside the
prefix, so editing a field description without regenerating the golden fails CI. *Rejected:* (a)
**render the schema at import from pydantic.** A pydantic upgrade would then change a live prompt with
no diff in our code, and DSPy's field-description block cannot be derived without DSPy anyway. (b)
**the runtime reads the golden.** `tests/` is in no image, and a runtime reading a test fixture inverts
the tree. (c) **the literals inside `kernel/deliberation_guided.py`.** ~35 literal lines beside the
models and the parser crowd the 200-line block, and a separate module lets `PROMPT_MODULES` name
exactly the text the model reads.

**D2 — the turn `text`: readings, gaps, argument, every value verbatim.**
`Readings:` then one `- <metric> = <value>: <meaning_here> (<bears_on>)` line each (or
`Readings: none`), `Gaps:` then one `- <gap>` line each (or `Gaps: none`), then `Argument: <argument>`.
No number formatting: `value` is the string the model copied, printed as written. Rounding or
normalising it would show the opponent and the judge a value the model never wrote, and S247 compares
the string with the packet. *Rejected:* (a) **argument only.** The judge loses the definitions it reads
today inside the free text (the spec's road not taken). (b) **the reasoning as JSON in `text`.** The
opponent and the judge read prose, and it roughly doubles the transcript's tokens. (c) **the raw
completion with its `[[ ## … ## ]]` markers.** It puts DSPy's field headers into the next speaker's
transcript section. It remains the fallback when the reasoning cannot be read, because then there is
nothing typed to render.

**D3 — the `reasoning_error` vocabulary, bounded at 500 characters like `failed_open_reason`.**
`missing field: <names>` (a required section is absent, names in signature order);
`invalid JSON in reasoning: <json error>` (the named deviation: DSPy would repair it);
`schema: <location>: <message>` plus `(+N more)` (valid JSON that is not a `GuidedReasoning`, first
pydantic error; `(root)` when the location is empty); and, at the turn level,
`empty field: argument` (the argument section is present but blank). The parser returns exactly what
DSPy returns there (an empty string); the turn does not render it, because `Argument: ` with nothing
after it is an empty turn dressed as a readable one (`DLIB-NEV-07`), so the raw text is kept and the
reason named. The completion is never copied into the error: it is already the turn's `text`.
*Rejected:* (a) **exception class names** (`AdapterParseError` says nothing a reader can act on); (b)
**pydantic's full error list** (unbounded, and some messages echo input values); (c) **a numeric
code** (unreadable in the graph).

**D4 — the packet is stored once per order, at `debates[ticker]["decision"]` and `["context"]`.** Every
turn of an order reads the same packet, so one copy per order suffices; four copies per transcript row
would quadruple the largest string on the node. It is recorded whenever the proposition was built,
including a fail-open after that point, because the roles were given it; it is `None` only when
building it failed. Not on `LLMCall`: `DLIB-OUT-05` forbids prompt text there. *Rejected:* per
transcript row (4× the bytes); a separate label (a vocabulary change and a full `up` for no reader).

**D5 — how the guided user message renders the transcript.** One `[<role> r<round>] <text>` line per
turn, joined by `\n`, or `(none yet)`: `render_debate_prompt`'s line shape without its two-space
indent, which only existed to sit under a `DEBATE SO FAR:` heading that the `[[ ## transcript ## ]]`
section replaces. *Rejected:* `render_debate_prompt` whole (it repeats the decision and packet the
message already carries as sections, doubling the largest input); JSON turns.

**D6 — parse parity, and what stays as today.** `parse_guided_turn` mirrors `ChatAdapter.parse` line
for line (same regex, stripped-line match, first section wins, preamble and unknown headers ignored,
marker optional) and differs only in `json.loads` + pydantic, where DSPy runs `json_repair` and
`ast.literal_eval` first. A fenced reasoning (```` ```json ````) is the same deviation class and is in
the golden so F1 can see it if it happens. Unknown keys are dropped exactly as DSPy's pydantic does;
forbidding them would add `additionalProperties: false` to the rendered schema and turn a harmless
extra key into an unreadable turn. An empty completion still raises `empty_debate_turn`
(`DLIB-NEV-07`); a stopped or failed call still fails the order open (`DLIB-FAIL-01`); an unreadable
reasoning does neither (`DLIB-OUT-06`).

**D7 — the replay and eval harnesses keep the free-text path, and that is a known divergence.**
`kernel.deliberate`, `orchestration/deliberation_replay.py` and `scripts/deliberation_eval.py` still
render `render_debate_prompt`, so `scripts/deliberation_reproducibility.py` will count every
post-S246 `defender:r1` turn as `mismatched`. The new `prompt_recipe_hash` on those rows is what says
the renderer changed (`DLIB-OBS-07`); S247 owns moving the harnesses.

**D8 — `max_tokens` 4,096 → 8,192.** Challenger max 3,026 output tokens and p95 2,720 since
2026-09-01 (0 stopped at the cap); the readings add an estimated 400–700 per turn. 8,192 is the
tunable's own ceiling, and billing is per generated token, so an unused cap costs nothing.

---

## DL-250 - the referee reads ~60 quants with no definitions, and one of its six hard-coded facts has been false since before it was compiled - status: MEASURED; direction DECIDED (operator, 2026-09-30; work-queue 96, 97)

**The operator's question.** How does quant data reach the first deliberator call and what does the model
start out knowing? How do we make the debate use our parameters and read them the way *this* system
means them? And does DSPy (3.3.1 installed; the operator's "2.x" was a typo) give us that foundation?
DL-186 answered the first half on 2026-09-20. This entry re-measures it on a real packet, reads DSPy's
source for the mechanism, and proposes the build.

**(a) What the first call receives, rendered from the spine** (`pm-run-d622b85f…`, 2026-09-29, first
approved order, via `orchestration/replay_corpus.py`'s own path, read-only). The defender's round-1 call
gets `DEFENDER_SYSTEM` (**434 chars**: role, "define each parameter first", "max ~5 sentences") and one user
message: `DECISION UNDER TEST: buy TXN (qty 3)` plus **9,587 bytes** of `name=value` lines. **What it
knows about this system: its pretraining, plus whatever the names suggest.** Around 60 metrics arrive
stamped `source-owned-units-scope-unknown{…}`. Four traps sit in that one packet, each checked in code:

| In the packet | What it looks like | What our code computes |
| --- | --- | --- |
| `pe=30`, `pb=20`, `current_ratio=70`, `debt_equity=65` | the P/E is 30 | 0–100 banded **sub-scores** (`fundamental_rules.py`). P/E 41.92 misses both bands and gets the default 30 |
| scanner `relative_strength=0.5247` vs analyst `relative_strength=8.091` | one metric | two metrics: the scanner's is the ticker's **raw total return** as a fraction, not relative to anything (`scanner/domain/filters.py:112`); the analyst's is **ticker minus benchmark**, in percentage points (`relative_strength.py:36`) |
| `atr_pct=2.935`, `favorable_excursion_pct=0.06321`, `atr_pct=2.93%` | one `_pct` convention | three scales: percent points, fraction, pre-formatted percent |
| `stochastic_k=95.66 → stochastic_k_score=20`, `rsi2=100 → rsi2_score=20` | overbought = strong | the bands are **contrarian** by design: overbought scores bearish (`technical_rules_range.py:40`, `technical_rules_event.py:41`); nothing in the packet says so |

The `reward_risk` gate also renders `threshold=0 -> PASSED` with `comparison=DISCLOSURE_ONLY`: a gate
that cannot fail, reported as passing.

🚨 **A false fact is live in the referee.** `CHALLENGER_SYSTEM` and `JUDGE_SYSTEM`
(`kernel/deliberation_prompts.py`) state that *"our staleness gate counts CALENDAR days, not trading
sessions"*. The challenger is also told to argue that exact flaw ("that is the decision flaw under
test"). **The code has counted trading sessions since S87** (`d00739e0`, DL-10;
`agents/provider/settings.py:53`). The Class-1 case library predates that fix. S119's compile of
2026-07-08 copied the case into both prompts, and nothing connects a prompt sentence to the code it
describes. A second example is **stale by omission**: *"four semis each pass the sector cap, so add a
fifth"* now meets `correlated_cluster_pct` (S210 / ADR-0030), which the same TXN packet shows running.
The other four distinctions still hold today (pooled sigma, fixed-fraction `size_quantity`,
`alpha158_pillar_weight=0.00`, LightGBM only in the forecaster). They are still one refactor away from
the same rot.

**What "DSPy" does today: nothing at run time or at compile time.**
`DSPyPromptOptimizer.compile_prompt` (`kernel/dspy_optimizer.py:33`) imports `dspy` only to prove it is
installed. It then joins the instruction and examples with `"\n".join`. No `Signature`, adapter or
optimizer has ever run. That is why S119's report shows **understanding 17 % for champion and
compiled prompts alike**: a string concatenation cannot move it.

**DSPy 3.3.1, read in its source and confirmed by rendering a probe signature through `ChatAdapter` and
`JSONAdapter`.** These mechanics decide the design:

1. **An input field's `desc` goes into the system message** ("Your input fields are: 1. `x` (type): desc"). Pydantic bounds `ge`/`le` render as a `Constraints:` line. The signature docstring becomes
   the `objective`.
2. 🪤 **A Pydantic model used as an *input* type loses its field descriptions.**
   `translate_field_type` returns an empty note for input fields, so the model sees only
   `dict[str, Metric]` and a JSON dump of the values. A glossary written as `Field(description=…)`
   inside the input model **never reaches the LLM**. Meaning has to travel in a top-level `desc`, in a
   dedicated glossary field, or inside the value itself.
3. **An *output* Pydantic model renders its full JSON schema, descriptions included.** `Literal`
   outputs render as *"must exactly match one of"*. The output side is where a grounding contract can be
   enforced.
4. **`prefix`, `format` and `parser` are deprecated no-ops.** `dspy.Assert`/`Suggest` are gone;
   `dspy.Refine` and `BestOfN` take a reward function. `dspy.History` carries multi-turn transcripts.
5. **GEPA rewrites only each predictor's instructions** (`signature.with_instructions`). It never
   changes field descriptions. Its metric may return `(score, feedback)` per predictor
   (`GEPAFeedbackMetric`), so the answer key can explain *why* a reading was wrong in words.
   MIPROv2 searches instructions plus demos.
6. **`program.save()` / `dump_state()` serialise instructions and demos as JSON.** Loading them needs
   `dspy`, and no Dockerfile installs it (DL-184, the diskcache advisory).

**The resolution of DL-186's open trade-off (better definitions are also hints).** Separate
**definitions** from **findings**:

- A **definition** says what our code computes. It is true of every order, generated from code, and
  given **identically to all three roles**. Example: *"`sizing` = portfolio_value × max_position_pct ÷
  price; stop distance and volatility do not enter it."*
- A **finding** says what is wrong with *this* order. It must be argued from the packet and must never
  appear in a prompt.

The circularity DL-186 found (the AMZN veto repeating a sentence we wrote) came from putting findings
in the challenger's prompt alone, phrased as things to attack. Symmetric definitions give the defender
the same knowledge, so they point neither side at a verdict. **Test for any sentence in a prompt: if it
is not true of every order, or cannot be regenerated from code, it does not belong there.**

**Proposed build, in order** (fix first, per the standing rule):

1. **Fix (work-queue 96, PATCH).** Remove the false staleness distinction and its example from the
   challenger and judge prompts. Re-state or remove the stale correlation example. Pin each surviving
   fact to the code it describes with a test that reads the code's own value (e.g. `unit="sessions"`
   on `max_staleness_days`), so the next rot fails `make ci`.
2. **Names that cannot be misread (work-queue 97a).** Rename at the render boundary:
   `pe` → `pe_subscore_0_100`, scanner `relative_strength` → `trailing_return_frac`, and one `_pct`
   convention. Deterministic, costs nothing, and removes the traps above before any glossary exists.
3. **A generated glossary, the same for all roles (97b).** Thresholds come from `tunable(why=, unit=,
   ge=, le=)`, which already exists. Metrics come from a new pack-side registry owned by the rule tables
   that compute them (the band table *is* the definition). Render only the keys present in the packet.
   Place it in the system message, where it is stable across orders and cacheable. Add its source to
   `PROMPT_MODULES` so the recipe hash tracks it.
4. **A grounding contract on the output (97c).** Model each turn and the ruling as DSPy signatures with
   typed outputs: `citations: list[Citation(metric, value, meaning_in_this_system, bears_on)]`, then
   `argument`, and for the judge `ruling: Literal[...]` plus `decisive_citation`. A deterministic check
   runs after every live call: the metric exists in the packet, the value matches, and the stated
   meaning passes `score_understanding` (`kernel/deliberation_understanding.py`, which already exists
   but only runs in eval). A misread is recorded on the `DeliberationRun`, not discovered months later.
5. **Real optimisation, offline (97d).** GEPA over each role, with feedback text taken from the answer
   key (*"you read `pe=30` as a P/E of 30; here it is a 0–100 sub-score and the P/E is 41.92"*). Train
   on a **balanced** set drawn from the replay corpus (upholds, revises and overturns; item 75), not
   the flaw-only Class-1 library. Export the adapter's rendered system and demo messages as the
   `PromptArtifact`. A parity test pins the runtime renderer to `ChatAdapter.format` on a fixture.
   **State a call and dollar budget before running**: S173 Part B stopped at $58.05 for one round.

**Rejected.** (a) **Install DSPy in the deliberator image and call `dspy.Predict` live.** It re-imports
the advisory DL-184 kept out of every image, and adds litellm to the hot path to render text we can
render ourselves. (b) **Descriptions on a nested input Pydantic model**, the shape of the operator's
snippet applied to inputs: measured above, they never reach the model. (c) **A meaning string inline on
every value.** It reaches the model, but it repeats ~60 definitions per turn per round, where a glossary
states each once in a cacheable prefix. (d) **Keep hand-written "distinctions".** One of six was false
at the moment it was compiled, and nothing could have caught it. (e) **Persona.** Still rejected;
DL-186's reasons stand.

🪰 **Denominator.** One packet, the first approved order of one run. The traps are properties of the
renderer and the rule tables, so they recur on every packet carrying those keys. How often the model
actually *misreads* them is not measured here: that is what 97c's contract measures on every live
debate.

🚨 **AMENDMENT, same day — the operator's direction: record the *guided* reasoning; and what the model
already does unseen.**

**Correction.** The rendered packet above is from **`sched-2026-09-28`** (the PM run was created
2026-09-28 22:40 UTC), not "2026-09-29".

**The direction (operator, 2026-09-30).** *"Record thoughts to be able to assess them for completeness
of quant data and truth"*, and then: *"not the LLM thought notes. This is also gold, but the GUIDED
thought process of the DSPy when it is processing chain of thought."* The recorded artifact is the
reasoning the model writes, **before its answer, into a structure we define**:
`dspy.ChainOfThought(signature, rationale_field_type=<typed model>)`. Measured in 3.3.1 by rendering
and parsing a probe, with no LLM call:

- The output order is `['reasoning', 'ruling']`: the guided reasoning is produced first.
- Each step's description reaches the model through the JSON schema (*"step 1: read every quant you
  rely on; define before using"*).
- `ChatAdapter.parse` returns a typed object ready to store, for example
  `readings[0] = {metric: "pe", value: 30.0, meaning_here: "0-100 banded sub-score…"}`.

The assessment runs on that record, in code rather than with an LLM judge:

- **Completeness:** the readings cover the packet's *material* quants (failed and near-threshold
  gates, warnings, the stop basis), which is a set computed deterministically from the packet.
- **Truth:** every `value` equals the packet, and every `meaning_here` passes the answer key
  (`score_understanding`).

The failures, stated in words, become GEPA's feedback.

**What this changes in work-queue 97's order.** Guided reasoning and its recording come **first**, on
today's packet, so the baseline misread rate is measured before anything changes the packet. Then
names, then the glossary, then GEPA, each measured against that recorded baseline.

**The model's own thinking ("also gold").** Measured, not assumed:

- All three roles run **`claude-opus-5`** (`LLMCall.model` since 2026-09-20).
- On Opus 5, omitting `thinking` means adaptive thinking **is on**, and the thinking text comes back
  empty by default. `kernel/llm_anthropic_responses.py:49-53` keeps only `text` blocks anyway.
- `sched-2026-09-28`: 60 calls, **73,635** output tokens billed. The visible turns average ≈ 305
  words, about 20,000 tokens in total (estimated at 1.3 tokens per word). **≈ 73 % of billed output
  is reasoning we never see.**
- `thinking: {"type": "adaptive", "display": "summarized"}` returns a summary at the same token cost.
  The raw chain of thought is not returned by any model, and nothing here should try to obtain it.
- A summary can show a misread but cannot prove an omission, because it may leave out a quant the
  model used. So the guided reasoning is the primary record and the summary a secondary one.

**Runtime placement: open, decided when 97 is packaged.** No image installs `dspy`, and DL-184's
accepted diskcache advisory rests on "installed by 0 of 15 Dockerfiles". The two options:

- **(a)** The deliberator image installs `dspy` and uses its adapter to format and parse. The call
  still goes through our `LLMClient`, so the ledger, stop reasons and outage handling stay. This
  changes an accepted advisory's premise.
- **(b)** DSPy renders offline, and a runtime parser is pinned to `ChatAdapter` by a parity test.
  This keeps a second parser in sync.

**Also measured today, and handed to [S245](sprints/sprint-245-every-fact-the-referee-is-told-is-pinned-to-the-code.md).**

- **The false fact is used, not just carried.** 180 of 936 recorded turns mention calendar-day
  staleness; **150 assert it, 0 state session counting**; challenger 169, defender 11; 18 of 38 runs,
  2026-08-07 → 2026-09-29. The challenger quotes the planted sentence nearly verbatim.
- **The compile pipeline is not idempotent.** It starts from the *promoted* constants, so a re-run
  doubles the prompt (challenger **13,023** vs **6,764** chars).
- **The golden firewall no longer tests production's models.** It was frozen on `gpt-5.5` debaters and
  a `claude-opus-4-8` judge, while production runs `claude-opus-5` for every role. Re-freezing it is
  paid, and belongs to 97.

🚨 **AMENDMENT 2, 2026-09-30 15:22 AEST — terms are defined in the prompt; no debate role gets
internet access** (the operator's question; the planner's decision, delegated).

**The question.** *"I see a lot of numbers in the prompt, I do not see discussion citing numbers. We
either give the LLM access to internet, or explain what terms mean in the initial message/prompt."*

**Measured first: the debaters cite numbers; they do not understand them.** *[measured 2026-09-30,
read-only, no LLM call]* 772 recorded turns from 35 real `DeliberationRun`s, each matched to its own
packet through `source_pm_run_id` and `orchestration/replay_corpus.py` (synthetic `verify-*` runs
excluded). **759 of 772 (98.3 %) quote at least one packet number verbatim.** A turn quotes on
average **7.2** packet numbers and names **9.0** packet metrics (defender 9.4 / 10.8, challenger
5.1 / 7.2). A number counts only if it has a decimal point or at least 4 digits, so *"5 sentences"*
never matches. The page the operator read showed the round-1 *input*, whose transcript is empty,
which is why no discussion appeared on it. The defect is comprehension: S119 read understanding at
**17 %**, and 150 turns asserted the false calendar-day fact while quoting numbers correctly.
**0 of 772** turns carry a typed reasoning, because S246 is merged and not deployed.

**Decision: define the terms in the prompt.** These are steps 2 and 3 above, work-queue 97 (b) and
(c), unchanged: names that cannot be misread, then one glossary generated from code and given to all
three roles in the cacheable system message.

**Rejected: internet access for any debate role.**

- **The web cannot know what our code computes.** No search says that `pe=30` in our packet is a
  0–100 sub-score while the P/E sits in the same packet as `peTTM=35.84`. It cannot say that the
  scanner's and the analyst's `relative_strength` are two different metrics, or that our oscillator
  bands are contrarian. A web definition pulls the model toward the general-finance meaning, which
  is the misreading this entry measured. `meaning_here`'s own schema rules it out: *"in THIS
  system, not in general finance"*.
- **Replays would stop being replays.** A recorded debate re-run later would read a different web,
  which breaks the replay corpus and the golden firewall.
- **Fetched pages would enter the prompt of a system that places orders.** That is an injection
  surface.
- **It adds cost and latency to every turn** against a tight LLM budget.

**Glossary denominator.** *[measured, same pass]* **73** distinct source-owned keys across 371
packets. This is the finite set that step 3's registry must define.

**Sequence (proposed).** Retag S246 first, so live turns record `meaning_here` against today's
packet: that is the baseline. The records persist on `DeliberationRun`, so S247's scorer can grade
the baseline after the fact. The names-and-glossary sprint therefore waits only for baseline runs to
exist, not for S247's code.

🚨 **AMENDMENT 3, 2026-09-30 17:55 AEST — all of it, with explicit meanings, for all three roles**
(operator direction; planner inventory).

**The direction.** *"Whatever can be calculated about a trade should be given to deliberators. ALL OF
IT. What we need is to determine if the agents understand fully what they are discussing. The
instructions should be explicit."* It widens the packet boundary that `build_veto_context` states today
(*"this packet contains no holdings, open positions, sibling orders, or dual-class exposure facts"*), and
makes three things the target: complete facts, an explicit meaning for each, and proof of understanding
for the defender, the challenger **and the judge**.

**Measured the same day** ([R009](research/dspy/INDEX.md)). Over 229 debated orders the judge names a
quant metric in 40.2 % of rulings and rests 38.0 % on process facts alone, and S246 guides only the two
debaters. The inventory ([packet-inventory](research/dspy/packet-inventory.md)) lists what is computed
before the debate but never shown: the barrier forecast (`p_stop_first`, `p_target_first`, `p_neither`;
present for 10 of the 12 orders debated on 2026-09-28), the forecaster's settled track record, current
holdings and cash, the other orders in the batch, past fills in the ticker, the VIX's staleness, and the
order's own `decision_atr_pct` and `position_ref`.

**Blocked by a law, for the operator.** The deliberation veto is `binding` on every recent run, so a
barrier forecast shown to the deliberators would take part in gating. `FORE-NEV-02` forbids that (*"Never
gates, vetoes, or blocks a recommendation, sizing, or exit"*). Including forecasts needs the operator's
decision and a forecaster law cycle. Every other missing row is a renderer omission.

✅ **AMENDMENT 4, 2026-09-30 18:40 AEST — decided: the barrier forecast waits for its own track record; every other fact goes in** (the operator agreed the planner's recommendation).

**Decision.** `FORE-NEV-02` is **not** amended now. The deliberators decide from the facts about the trade, which all go
into the packet (work-queue **98**). The barrier forecast joins them only when the live `barrier_scorecard` reports
`skill_lo > 0`, and then always beside its scorecard (work-queue **99**, parked with that trigger).

**Why.** *[measured 2026-09-30]* The forecaster has stated 15 live claims since 2026-09-28 and **none is settled**; each
needs 10 sessions. DL-240's rule is that nothing acts on a probability until a ledger shows it comes true, and
`FORE-NEV-02` is pinned green by two tests that keep every other module from reading the ledger. The goal set in
amendment 2 is to prove the deliberators *understand* the evidence: a crisp, unproven probability in front of a binding
veto invites them to defer to it, and a deferring ruling would look evidence-based while measuring nothing.

**Rejected: amend `FORE-NEV-02` now** (the operator's first instruction, withdrawn the same hour). It also could not land
as a text edit: §5 of the conventions forbids the forecaster's book to name the reader, so the conditions (*shown with its
track record*, *never decides alone*) belong in the deliberator's book, and the two green isolation tests would have to be
widened in the same change. **Rejected: never show it.** The debaters ask for exactly this (18 of 19 guided turns name a
missing stop-out probability or similar), and a forecast that beats climatology live is evidence like any other.

---

## DL-240 - the book is managed as a distribution: short holding periods on stocks we buy, and exits that take profit - status: DIRECTION (operator, 2026-09-28); design open, work-queue 92

**The operator, 2026-09-28:** *"we need to think about how we manage stocks. We need to be able to
determine if a ticker needs to be dropped/upped/lowered in volume … accommodate short term investment
strategies, like two week, like over the weekend … We need to sell at profit."* Asked whether "short"
meant short selling: **no — short holding periods on stocks we buy.** Then: *"we need to treat the
portfolio as a distribution."*

**Why now.** S238 (deployed `s238` the same day) ends the scanner's starvation: approvals were measured
to rise from a median 2 to 13 a session and the book (~24 % invested) to fill within days. Once it is
full, what the book sells decides what it can buy.

**What the fleet does today** *[read from the code, 2026-09-28]*:

- The only exit that fires is the **protective stop** (the broker's resting GTC stop, 3.9–7.3 % below
  entry; the analyst also sells a held name on `stop_breached`).
- The **thesis exit** never fires: `recommend.py` sells a held name only when confidence falls below
  `exit_confidence_floor`, which is 0 (ADR-0027 Correction 2).
- **Targets are computed, never acted on:** every buy carries `target_pct`; the monitor has
  `default_target_pct` 0.10 and `default_horizon_days` 14, but `exit_rules.evaluate_position` observes
  only the stop, and nothing places a take-profit order or a time exit.
- **A sell is always a full exit** (`portfolio_manager/domain/exits.py`); nothing trims or adds.

So losses are realised automatically and gains never are.

**Correction, 2026-11-16 ([DL-323](design-log.md)):** the thesis exit's floor is **0.50**, not 0 (code
default and `ANALYST_EXIT_CONFIDENCE_FLOOR` in the pack; ADR-0027's Correction 2 concerns the reward-risk
floor). It never fires because no held name has scored below it: the lowest of 2,396 live holds is 0.509.

**"The portfolio as a distribution" — the planner's reading, to be confirmed:**

1. **Each position is a distribution** over its outcome by its horizon: the chance it reaches its target
   first, its stop first, or neither, and the return in each case.
2. **The book is the aggregate** of those distributions: an expected return and a left tail at the
   horizon. Drop, trim, add and take-profit are chosen by how they move that aggregate, not name by name.
3. **The book is a mix of holding profiles** (for example a Friday-to-Monday hold, a ~10-session swing,
   a longer hold), each position carrying its own exit plan from entry, so capital recycles as the short
   slots close.

**Link to work-queue 71 (parked regime-probability track).** Reading 1 is exactly EXP-011's barrier
probability, and EXP-011 already measured where to begin: a ledger of declared against realised
probabilities, starting with S211's own claim that the median target is reached within 10 sessions about
half the time (**50.2 %** historically). *Proposed, not decided:* item 71's step (1) becomes a step of
this track rather than staying parked. The operator parked 71 "until the debt settles and we are ready";
that is theirs to lift.

**Sequence (planner, delegated):**

1. **Item 91 first.** Trim, add and take-profit decisions need each holding's current value; the PM still
   values held names at their adoption-day mark (DRIFT-079).
2. **Measure the book as it stands** (read-only, $0): how positions have closed, and how many sit above
   their target now.
3. **Pre-register an exit experiment on the replay cache** (as EXP-015 was; $0 LLM): stops only (today,
   the champion) against take-profit at the PM's target, a time exit at ~10 sessions, a trailing stop, and a
   Friday-to-Monday hold. The first ten-year smoke (stops only) read +217.9 % against exposure-matched SPY
   +232.2 %.
4. **Build the winner in increments.** The likely first: the target becomes a resting sell beside the
   stop (a bracket / one-cancels-other). Then holding profiles recorded on the `OrderIntent`. Trimming and
   adding last, with their own law cycle.

**Ruled out:**

- **Short selling.** The operator: short holding periods on stocks we buy. Short selling would be a
  separate capability with its own capital-risk policy.
- **Intraday strategies.** The fleet decides once a day after the close and trades at the next open;
  weekend and two-week holds fit that cadence, intraday does not.
- **Installing ABIDES** (operator, 2026-09-28: *"install ABIDES if we need it"*; planner: not needed). It
  simulates an exchange's order book tick by tick (order flow, queue position, intraday impact). The
  outcomes here are daily paths over 1–10 sessions, which daily-bar models answer; ABIDES would earn a
  place only for intraday execution or market-impact questions, which this book's size does not raise.

**Stays the operator's:** the mix of holding profiles and any cap on it is capital-risk policy.

**Amendment — the operator, 2026-09-28: the meaning is moonshot #1.** Answering "the portfolio as a
distribution", the operator pointed to [moonshot #1](moonshots.md): the analyst stops shipping one score per
candidate and emits a distribution (`P(profit > 0)`, `E[drawdown]`, `tail_loss_p99`, `time_to_target`), and
the PM optimises the book over distributions (Kelly fractions, a CVaR budget). Readings 1 and 2 above are
that moonshot; reading 3, the holding profiles, is its time axis. The same object, re-read each day for a
held name, is what decides drop, trim, add and take-profit.

What this repo's evidence changes about the moonshot (planner):

- **Daily return paths, not microstructure.** The moonshot proposed ABIDES (order flow, queue position).
  Nothing of it exists here (checked 2026-09-28), and the fleet decides once a day and fills at the next
  open, so a position's outcome over 1–10 sessions is a question of daily paths. The model runs over daily
  bars: EXP-011's barrier simulation, then a block bootstrap or GARCH, which keep volatility clustering.
- **Calibrated before anything sizes on it.** EXP-011's first model added only ~1 % Brier skill over base
  rates and over-dispersed `P(stop first)`. A miscalibrated probability fed to Kelly over-bets. So the first
  build is the **ledger**: every declared probability recorded at decision time and checked against what
  happened, and every model is a challenger to the base rate.
- **Deterministic**, as the moonshots' own cross-cutting preference asks: simulation and statistics, no
  LLM in the path.
- **Homes.** The forecaster produces the distribution (advisory until its scorecard promotes it, as
  EXP-011 placed it); the PM consumes it; the daily re-read of held names feeds the exits.
- **Kelly / CVaR sizing is capital-risk policy**: the operator's, and the last step.

**Measured 2026-09-28 — [EXP-016](research/experiments/EXP-016-jev-barrier-probabilities.md): Jev is not a
forecaster here** (operator: *"I want to try JEV AI on it"*). On 5,862 of EXP-011's decisions its Brier is
0.84–0.85 against climatology 0.616 and the bootstrap 0.606; alone its probabilities point the wrong way, and
given the bootstrap's estimate it copies the likeliest outcome at ~0.96. The ledger's challengers are
simulation models. Jev's typed-text use (ideas.md) is untouched by this.

**Measured 2026-09-28 — [EXP-017](research/experiments/EXP-017-block-bootstrap-and-garch-barrier-probabilities.md):
GARCH is the model, not yet the ledger.** On 42,456 decisions GARCH(1,1) filtered historical simulation is the only
model with skill on the fleet's 203 bars (+1.47 % over climatology; +2.26 % on full history); the plain bootstrap
has none on 203 bars (−0.49 %), and the block bootstrap is worse than the plain one. The formal GARCH verdict is
INSUFFICIENT (6.2 % fits fell back against a 2 % limit, almost all on the α + β = 1 boundary), and nothing clears
the 2 % bar on production's history. Next: EXP-018, boundary fits accepted, at 203 / 756 / full bars, plus the cost
of a 756-bar SIP request (possible since S238). The build waits on it.

**Measured 2026-09-28 — [EXP-018](research/experiments/EXP-018-garch-history-depth.md): the model is GARCH(1,1)
on ~3 years of history.** With boundary fits accepted (persistence capped at 0.999), its skill over climatology
is **+2.67 %** [+1.88, +3.48] at 756 bars, with 0.39 % failed fits: the first model to clear the pre-registered
bar. At 203 bars +1.57 % (short); full history +2.35 % (three years beats ten). A live 756-bar SIP fetch costs 8
pages and 19 s. **Decided (planner, delegated): the live ledger is built on it**, as a forecaster shadow model
with its own 760-session history request, leaving the scanner / analyst window (a decision path) untouched.
Order: the test-bed chore, sprint A (the forecaster states barrier probabilities for approved buys, a new
append-only record, full `up`), sprint B (settlement ten sessions later and a scorecard). No trading behaviour
changes until an exit experiment on these probabilities passes; sizing on them stays the operator's.

**Done 2026-09-28 — the test bed is repo code** (chore-barrier-testbed, `v0.117.04`): `scripts/barrier_testbed.py`
(`--reproduce` gives EXP-011's 47,485 decisions exactly), `barrier_testbed_models.py`, `barrier_testbed_score.py`;
numpy joins the dev group. *Decided (planner):* **GARCH is not in the test bed.** It becomes forecaster code in
[S239](sprints/sprint-239-the-forecaster-states-how-likely-a-buy-reaches-its-target.md), and the test bed takes any
model function, so one implementation serves production and the parity check (S239's F1). *Rejected:* a second
GARCH in `scripts/`, which would let the experiment and production drift apart. **Specced 2026-09-28: S239**
(sprint A, for a Claude cloud session).

**Work-queue 71 folds into 92** (planner, on the operator's pointer; reversible): its three measured steps
(the ledger, the sticky regime label, barrier simulation only where a decision needs it) become this
track's evidence base. Revised sequence: item 91 → measure the book → **the ledger** (starting with the
claim the system already makes: the median target within 10 sessions, 50.2 % historically) → a
distribution model on the replay cache, pre-registered and calibrated out of sample against the base rate
→ exits and holding profiles chosen by that distribution in replay → build in increments → PM sizing over
distributions last.

**Amendment — a name stopped out is often bought again the same night (measured 2026-10-02).** On
`sched-2026-10-01` the stops on JNJ, C and DE had filled in the session (−$107.05 realised), and the
same run approved and submitted a buy for each at the same quantity. Over the record, **11 of 31**
filled stops were followed by a buy order for the same name in the run that first saw the stop (the
stop `Fill`'s `broker_status_refreshed_at` date equal to the buy's `submitted_at` date). Of the 8
before tonight, 6 filled and are still held with no second stop, and 2 expired unfilled. Nothing in
the scanner, the analyst or the PM reads a recent stop-out, so this is the pipeline behaving as
written, not a defect, and the six that held say it has not cost money so far. It belongs to this
entry's question (what the book does with a name after an exit). The replay harness runs the same
code, so EXP-014's arms include the behaviour. **No decision taken:** a re-entry rule is trading
policy, the operator's to set, and the place to test one is the exit experiment this entry plans.

**Amendment 2 — the same reading on the broker's own orders, with what each second lot did (measured
2026-10-09).** On `sched-2026-10-08` the stops on TMO and DE had filled in the session, and the run bought
TMO again: a limit of $661.63 against a stop fill of $645.43. From Alpaca's closed orders, by fill time:
**14 of 37** filled stops were followed by a buy order for the same name before the next session opened. Two
of those orders expired, one is pending and 11 filled: 6 are up and 5 down, **+$252.34** in total, of which
INTC alone is +$216.01. **3 of the 11 were stopped out a second time** (SCHW, BMY, DE: −$129.81), so a stop
limits the loss on a lot and not on a name (DE: −4.63 % and then −4.89 % within a week). The second lot was
bought above the stop's fill in 6 of 11, by +0.51 % on average. **14 of the 37 stops filled in the first 15
minutes of a session**; TMO's did, at 13:36 UTC, on a day whose low was $635.30 and whose close was $652.00.
Why the run buys again: the stop is tied to the old lot's entry price, the analyst scores the name afresh at
the close, and nothing between them carries the stop-out; the debate's packet does not carry it either.
*[not measured]* how often a stopped name closed back above its stop the same day; any rule on the ten-year
replay. **Proposed, told to the operator (the rule is theirs):** no cool-down on this evidence, because it
would have cost this record $252, INTC's recovery; the packet states the stop-out (the packet sprint of
[DL-280](design-log.md)); *no re-entry for 1, 3 or 5 sessions* becomes an arm of the exit experiment on the
replay, after the fidelity verdict. The first amendment read the graph's refresh dates and counted 11 of 31
a week earlier; script `analysis_b.py`, OneDrive `trading-agents-data/f2-sched-2026-10-08/`.

## DL-237 - E17.4's fidelity bar is re-cut: the harness is judged on the fleet's own inputs, and the data gap is measured, not barred - status: DECIDED (planner, 2026-09-27; S237)

**Question.** The plan's E17.4 bar is *≥ 90 % approved-order membership, replay against live, every
difference explained*. Can that bar tell whether the S235 harness reproduces the pipeline?

**Measured, 2026-09-27 (live spine).** Every scheduled run since `sched-2026-07-07` (**56**) stores
its full `MarketData` snapshot: bars with IEX volume, fundamentals, news, sectors, earnings dates,
and SPY from `09-04`. Every stage stores its output (candidate set, recommendation set with pillar
scores, intents, rejections with reasons, vetoes, fills), and every run stores its broker book. The
fleet was redeployed about **35** times in the window. Only since `s225` (deployed 2026-09-22) is the
scanner, analyst and PM code equal to `main`, apart from 11 `contracts/` files. The PM approves
**0–4** names per session and rejects 21–27. Live PM passes each holding's market value to its caps;
the replay passes none (`scripts/replay_day.py`).

**Decision.** The bar applies to the harness, on the inputs the fleet actually saw. The data gap is
measured and explained, but carries no bar.

1. **Layer 1, harness fidelity (the bar).** Each stage (scanner, analyst, PM) is replayed on that
   stage's **live** inputs and compared per ticker with the live output. The pre-registered bar,
   pooled over **clean sessions** (the deployed decision code equals the replayed code):
   - agreement **≥ 90 %** at each of the three stages (candidate membership and rank; recommendation
     action and confidence within 1e-9; PM decision and reason);
   - **zero `unexplained`** differences. Each difference names `code_changed:<file>`,
     `not_persisted:<field>`, or a `harness:` defect that is fixed before the verdict;
   - a denominator of at least **100** analyst ticker-decisions, else the verdict is `INSUFFICIENT`,
     not `PASS`. Four clean sessions give ~104 *[measured]*, so the export runs after
     `sched-2026-09-28` to add margin.

   `FAIL` stops P17, as the plan says: the named causes become the work.
2. **Layer 2, input attribution (measured, no bar).** The same code chained over the same session.
   One input at a time, cumulatively, in a fixed order: SIP volume, then no fundamentals, no news, no
   earnings dates, and cache bars. This quantifies what DL-232 (price-only) and DL-233 (IEX volume)
   change about the decisions. EXP-014's verdict already speaks only for the price-only pipeline;
   this says how far that pipeline is from the live one.
3. **Layer 3, approval to fill (counted, no bar).** From the live record: approvals, deliberator
   overturns, execution drops and rejections, fills and expiries. It accounts for the absent
   deliberator without replaying it.

**Ruled out.** *The plan's bar as written:* it would fail on two causes already decided (price-only,
IEX volume) and could not tell a harness defect from either. *Chained comparison only:* one early
difference cascades, and nothing says which stage diverged. *Replaying under each night's deployed
code:* ~35 deploys and harness modules that did not exist then, answering a question P17 does not
ask. *A P&L bar against the live account:* the two books diverge from the first different fill; the
number is reported as context only.

**Amendment — planner review of S237's first handback, 2026-09-27: the clean set and the PM denominator.**
Two claims above did not survive the live export. (1) *"Four clean sessions give ~104"* assumed the
11 `contracts/` diffs since s225 were decision-neutral; the rule this entry asks for (the deployed
decision paths equal the replayed code's) marks s225, s227 and s228b non-clean, because the analyst
imports those files. **The clean set starts at `sched-2026-09-28` (s232, 0 files).** Four sessions reach
the analyst floor, so the first verdict is due after `sched-2026-10-01` at the earliest. Non-clean
sessions are still replayed and reported: a non-clean session that matches is evidence, not the bar.
(2) The PM's rows are mostly passthroughs: on `sched-2026-09-25`, 25 of 26 were `hold_recommendation`,
which the PM rejects mechanically. Pooling them would measure the analyst's action field twice. **PM
agreement is taken over judged recommendations (`buy`, `sell`) with its own floor of 10**; passthroughs
are counted beside it. The per-stage rules and floors are in S237's returned item R5. *Rejected:* a
hand-kept allow-list of decision-neutral `contracts/` files (a judgement the tool cannot check);
lowering the analyst floor to keep the earlier date.

**Amendment — the re-run after `sched-2026-10-01` reads INSUFFICIENT, and the plan for four clean sessions was never measured (planner, 2026-10-02).**
The status below said the verdict would be re-run *"when four clean sessions exist"*, and the review
above put the first of them at `sched-2026-09-28`. That assumed the fleet's decision code would stand
still for four sessions. It did not, and I did not check a deploy against the decision paths before
making it.

*Measured 2026-10-02* (export of 60 sessions, replay from `main` at `684441d7`; outputs in OneDrive
`fidelity/live-2026-10-02/`):

- Verdict INSUFFICIENT, **0 clean sessions**, 0 unexplained differences.
- Layer 1 agrees on every judged row of the ten latest sessions (09-18 → 10-01). On the four since
  09-28: scanner 100 / 100, analyst 468 / 468, PM 88 / 88.
- Decision-path files that differ between a session's deployed commit and the deployed `f3956bac`
  (`s249`): 09-28 **7** (S242's three polls, S243's `integrity.py`, three `contracts/` modules), 09-29
  **2**, 09-30 **1** (`contracts/provider.py`, S249), 10-01 **0**.
- Against `main` every session differs by 18 or more: S250 changed
  `agents/provider/domain/market_calendar.py`, S251 changed `contracts/execution.py`, and the rule counts
  each agent's `laws/` and `tests/` folders, which S251 touched.

So one session is clean today, and only when the replay runs from the deployed commit.

**Decided.** (1) The rule stands as written (DL-238 D7). It is not narrowed to make this run pass: the
agreement above is evidence, and the bar EXP-014's frozen Appendix P names is a PASS. (2) The replay
runs from a worktree pinned at the fleet's deployed commit, so a merge to `main` no longer resets the
count. (3) The fleet's decision code is held still for four sessions, and EXP-014 runs from the same
pinned commit, so the code the gate certifies is the code the experiment runs. (4) Before any deploy
inside that window, diff it against the decision paths first.

**Road not taken.** *Count the four matching sessions as clean.* A bar that admits a session because
it matched passes by construction. *Drop `laws/` and `tests/` from the decision paths.* Neither can
move a decision, so the change is fair, but made today it would be a rule edited after reading its
result, and it would not give a PASS: `market_calendar.py` and `contracts/` still differ. Left for a
sprint that touches the tool. *Replay each session from its own deployed commit.* Four runs of one
session each, and none can meet a four-session floor.

**Open, the operator's call: which commit the four sessions run on.** Staying on `s249` gives a verdict
after `sched-2026-10-06` (three more sessions) and certifies `f3956bac`; EXP-014 would then run on a
commit that differs from it in two decision-path code files. Retagging to `main` first gives a verdict
after `sched-2026-10-07` (four sessions) and certifies exactly the commit EXP-014 runs from.
Recommended: the retag.

**Resolved, 2026-10-02 10:38 AEST: the operator chose the retag** (*"retag"*). The fleet runs
`s251`, built from `d526faf4` (`v0.121.01`), since 00:38 UTC. The four sessions are
`sched-2026-10-02`, `-10-05`, `-10-06` and `-10-07`; the verdict is read on the morning of
2026-10-08 from a worktree pinned at `d526faf4`, and EXP-014 runs from the same worktree. Until
then there is no retag unless a live defect forces one, and any build is diffed against the
decision paths first. At the retag `main` differed from `d526faf4` in 0 decision-path files.

**Read, 2026-10-08 10:32 AEDT: INSUFFICIENT again, and for a different reason.** The replay ran from a
worktree pinned at `d526faf4` over an export of 64 sessions. The four sessions on the fleet's unchanged
decision code are clean, as planned: `sched-2026-10-02`, `-10-05`, `-10-06`, `-10-07`. On them the replay
agrees with the fleet on every row: scanner 100 of 100, analyst 148 of 148, PM 4 of 4, and 143 of 143 PM
hold passthroughs, which are counted beside the verdict and never pooled. Unexplained differences: 0. The
scanner's floor is met (4 of 4 clean sessions) and the analyst's (148 of 100 tickers). **The PM's is not:
4 judged recommendations against a floor of 10.** The four sessions held four buys in all (one on 10-02,
three on 10-05), and the last two nights placed none because every name the scanner passed was already
held. Outputs: OneDrive `trading-agents-data/fidelity/2026-10-08/`.

**What it means.** EXP-014's frozen gate asks for a PASS, so no arm starts. The rule is not narrowed
after reading its result (decision 1 above). A PASS needs six more judged recommendations on the same
decision code. *[estimated, not measured]* at one buy a session or fewer, with the book at 36 names, that
is one to three more weeks.

**Open, the operator's call: hold the fleet still, or deploy and restart the count.** Four merged sprints
wait for a retag (S252 to S255), and two of them change decision paths (S253 scores a short-history
candidate differently; S255 adds fields in `contracts/`). So a retag starts the count again on the new
code: four clean sessions and ten judged recommendations from zero. Holding keeps the four recommendations
already counted and keeps four sprints, and every later decision-path change, off the fleet until the
floor is reached. Recommended: the retag. The PM's floor is slow to reach on any code while the book is
this full, so holding buys about a week of the experiment's start at the price of every deploy in
between.

**Resolved, 2026-10-08 11:34 AEDT: the operator chose the retag** (*"go for it"*). The fleet runs `s255`, built from `fec365a1` (`v0.123.00`), since 00:40 UTC. The fidelity count starts again on that code: four clean sessions, the first of them `sched-2026-10-08`, and ten judged PM recommendations. It is read from a worktree pinned at `fec365a1`, and EXP-014 runs from the same worktree. *Given up:* the four recommendations already counted on `d526faf4`. Until the next read, any build is diffed against the decision paths before it is deployed.

**Status 2026-09-27 — S237 merged (`v0.117.00`), first live run.** Verdict **INSUFFICIENT** (0 clean sessions). On the six latest sessions the replay agrees with live on every row, four of them the `contracts/`-only sessions; over 56 sessions, 0 differences are unexplained. The verdict is re-run after `sched-2026-10-01`, when four clean sessions exist.

---

## DL-230 - the daily brief may carry P&L amounts to the operator's Telegram chat - status: DECIDED (operator, 2026-09-26)

**Question.** E19.1's daily brief goes out over Telegram, a vendor channel. `RPT-SEC-02` says the
reporter never logs trade details, P&L or position data to external systems. May the brief carry P&L,
and in what form? DL-220 moved this question from E16.2 to E19.1 as the operator's.

**Decision (operator: *"Yes, with amounts"*).** The brief may carry dollar amounts (equity, the change
since the previous brief, the orders placed and filled) and the vs-SPY scoreboard, sent only to the
operator's configured Telegram chat, only by the scheduled dispatcher, once per scheduled run.

**Where the law lands.** The sender is the dispatcher, so the guarantee and its boundary go into the
`DSP` book (S234's law cycle: the brief, its one-per-run idempotency, and the channel it may use).
`RPT-SEC-02` is **not** amended: its subject is the reporter, which still sends nothing, so the clause
stays true, and conventions §4 forbids amending a law for its wording.

**Ruled out.** *Percentages and the vs-SPY line only*: offered, and declined by the operator.
*No P&L at all*: offered, and declined. *The reporter sends the brief*: it would contradict
`RPT-SEC-02`, and the reporter cannot see the acceptance verdict, which lives in the pack's
orchestration layer.

**Accepted risk.** Telegram's servers see the amounts. The account is a paper account, and the operator
accepted the channel. A live account would reopen this question.

## DL-228 · S232 moves the substrate's handshake vocabulary into the kernel and the served roster into pack data · status: DECIDED (S232, 2026-09-26)

**Question.** ADR-0012 declared the substrate/pack wall *de jure* in June 2026 and named two leaks.
Measured 2026-09-25: one leak is already closed (DL-12, S84–S86), one is real and small (10 import
lines, `agents.master* → contracts.master`), and there is a third the ADR never named (9 pack
agent-type string literals in `kernel/serve_transport.py`). Where does the substrate's handshake
vocabulary live, and how does the served roster stop being a kernel constant, without moving anything
that is genuinely pack content?

**Decision 1 — the substrate vocabulary moves into the kernel.** Confirmed by the operator at the
planner review (2026-09-26); technical calls are delegated to the planner. The kernel already hosts
`AgentContract`, `Capability`, `AgentFault` and `Envelope` (substrate vocabulary with no trading
content), so `_Frozen`, `Provenance`, `Explanation`, `AgentState`, `EHLOMessage`, `ACTIVATEMessage`,
`DRAINMessage` and the master `CONTRACT` join them there. **Rejected:** a `contracts/platform/`
subpackage (the substrate would still live inside the pack's package, and the master image would
still need a partial `COPY`); a new top-level `substrate/` package (a sixth root package and a `COPY`
line in 15 Dockerfiles, for vocabulary the kernel can already hold); leaving the vocabulary in
`contracts/` and moving the *trading* modules out instead (rewrites 829 statements in 467 files and
touches all 15 Dockerfiles, only to relocate the side that is not moving).

**Decision 2 — module names.** `kernel/payload.py` (new: `_Frozen`, `Provenance`, `Explanation`,
moved verbatim from `contracts/common.py`, docstrings included) and `kernel/handshake.py` (new, via
`git mv contracts/master.py`: `AgentState`, `EHLOMessage`, `ACTIVATEMessage`, `DRAINMessage`, the
master `CONTRACT`). No reviewer rename requested.

**Decision 3 — the re-export.** One base class, not two. `contracts/common.py` imports `_Frozen`,
`Provenance`, `Explanation` from `kernel.payload` and re-exports them with explicit `X as X` aliases
(mypy strict disables implicit re-export). `_Frozen` keeps its private name at the new path so `D101`
does not require a docstring. **Rejected:** rewriting all 134 import statements in 133 files to import
from `kernel.payload` directly — 40 of them would split into two import statements (one substrate, one
trading), and the deliberator's context modules are among them, which would move `PROMPT_RECIPE_HASH`
(out of scope, and a live-audit-breaking side effect for zero benefit). **Rejected:** keeping a second,
separately-defined `_Frozen` in `contracts/common.py` — two frozen bases would make
`issubclass(x, _Frozen)` answer differently depending on which module a test imports from (the trap
this sprint's spec names explicitly).

**Decision 4 — the wall's contract text.** `.importlinter` gains one new forbidden contract,
`substrate-imports-no-pack` (`source_modules`: `kernel`, `agents.master`; `forbidden_modules`:
`contracts`, the 13 other `agents.*` packages, `orchestration`, `surfaces`), alongside the existing
kernel contract, which stays unchanged — it costs nothing to keep and already proves a related but
narrower property. `agents-are-islands` widens from 12 to 14 modules, adding `agents.deliberator` and
`agents.master` (measured: 0 violations on today's tree with both added).

**Decision 5 — the roster file and its loader.** `orchestration/packs/trading_served_agents.json`
holds `served_agent_types`, `deliberator_peer_agent_types`, `deliberator_manager_type`,
`deliberator_reply_agent_types`, and `image_dir_by_agent_type` (an explicit map, not a naming
convention — the pack states which directory serves each type, so no loader logic has to guess that
the three deliberator roles share one image). A new loader, `scripts/served_agent_roster.py`, reads
this JSON **by path** (`parse_served_agent_roster(text)` / `load_served_agent_roster(path)`, mirroring
`agents/master/grants.py`'s `parse_grant_policy`/`load_grant_policy` pattern) and exposes the same
constants `kernel/serve_transport.py` used to export, so `sb_sas_plan.py`, `servicebus_prepare_routes.py`
and `tests/test_served_agent_images.py` swap one import line for another. `kernel/serve_transport.py`
keeps `request_topic`, `reply_topic` and `consumer_from_env` — those three are genuinely generic string
formatting and transport selection, not roster data. **How two packs' rosters would combine (not
built):** a second pack's roster would be its own JSON file; a multi-pack loader would take a list of
paths and merge their `agent_type` keys with a collision check (two packs claiming the same served
type would be a build-time error, not a silent override) — deferred until a second served pack exists.
**Rejected:** a Python module in `orchestration/packs/` (the deploy script would then need to import
pack Python under `uv run --extra azure`, and `orchestration/packs/__init__.py` imports
`us_equities_sp500` — DL-218's failure shape); leaving the roster for E20.3 to find (ADR-0012 already
names "the agent roster" as a leak shape, so leaving a known instance in place would make E20.3's count
of substrate edits dishonest). The full reasoning for keeping it in this sprint is Decision 8.

**Decision 6 — the amended master wording.** `MST-NEV-01`'s subject becomes "the grant policy the pack
supplies" (its guarantee — never activate an unknown type — is unchanged; `DEFAULT_GRANTS` was deleted
in S84, three months before this sprint). `MST-SEC-03` is rewritten to assert only what code can
falsify: *"the pack's grant policy is the only privilege table, the master image ships none, and
master reads it once, when it starts."* It drops the *"cannot be changed by runtime config"* claim
entirely — the same book's own `PARAM` table marks `grant_policy_b64`/`grant_policy_path` `Tunable
YES`, so that claim was already false and nothing enforces it (DRIFT-058's lesson: a clause whose
check cannot fail proves only that the oracle ran, never fails). `MST-DEP-03`'s subject becomes "the
pack data injected at start-up (grant policy, secret map, credential tests) plus the `AgentDefinition`
graph nodes" — the guarantee (no dependency on trading-agent code) is unchanged; only the store the
knowledge lives in is named accurately (it names three pack-data sources now, not one deleted
constant). `MST-TYP-01` names `kernel/handshake.py` in place of `contracts/master.py`. New
**`MST-DEP-05`**: master imports only the substrate (`kernel` and its own package) and never a pack
module — the guarantee this sprint actually adds, proven by A1 (a fresh interpreter's import closure
holds no `contracts*`, no other `agents.*`, no `orchestration*`, no `surfaces*`).

**Decision 7 — the pack-neutral `CONTRACT` text.** The mission changes "every trading-system agent
container" to "every pack agent container." The `never` list's *"perform trading logic or place
orders"* becomes *"perform any pack agent's business logic or act on its behalf"* — the same
prohibition (master does no domain work), stated without naming a domain. Nothing else in `CONTRACT`
changes; `name="master"` and `version="0.1.0"` are the master's own identity, not trading vocabulary.

**Decision 8 — the served roster is fixed in E20.2, not left for E20.3.** The operator delegated this
one (2026-09-26: *"Do not know enough to comment. make a rational and document it"*); the builder
decided it on the evidence below. The question: the roster (`SERVED_AGENT_TYPES` and the three
deliberator role constants, 9 literals in `kernel/serve_transport.py`) is a leak ADR-0012 did not list,
found while measuring E20.2. Fix it here, or leave it for E20.3 to find while building the second pack?

- **For fixing it here.** (1) ADR-0012's decision text forbids exactly this: *"the agent roster … is
  pack-provided input to the substrate, never hardcoded in it"*. It has the shape of `DEFAULT_GRANTS`,
  and DL-12 already chose the fix for that shape (pack JSON read by path), so no new design was needed.
  (2) P20's exit is zero substrate edits after E20.2, and E20.3 is where that count is taken. A leak
  known before E20.3 starts, left in place and then "found", would make the count measure what we
  chose to leave rather than what we failed to see. (3) It is small and provable on fixtures: one
  kernel module (72 → 51 lines), three readers (two deploy scripts and one test), a JSON file and a
  62-line loader. The Service Bus route list and the SAS-grant plan built from the pack file equal
  those built from the old constants (A6, four tests), and `sb_sas_plan.py` shrank, 212 → 211.
  (4) It lets the name-level wall test (A3) run with no exemption list; an exemption would be a declared
  leak inside the guard meant to catch leaks. (5) Every image rebuilds anyway, because `kernel/`
  changes, so it adds no deploy of its own.
- **Against.** (1) It goes beyond the plan's wording for E20.2, which named only the grants, `contracts/`
  and the wall. (2) It touches deploy tooling. `servicebus_prepare_routes.py` runs during
  `deploy-agents.ps1 up`, and `sb_sas_plan.py` plans the Service Bus SAS grants; an image-only retag
  exercises neither, so a defect would stay hidden until the next full `up`. (3) Whether the
  repo-steward pack serves any agent over Service Bus is unknown until E20.3 designs it. If it serves
  none, the move buys the P20 exit nothing beyond ADR-0012 cleanliness.
- **Why "for" wins.** Risk (2) is controlled rather than accepted blind. A6 pins both plans to today's
  literal values, so the next `up` prepares the same topics, subscriptions and grants. The loader reads
  JSON by path, never importing `orchestration` under `--extra azure` (DL-218's failure shape). A
  failure is loud: `Prepare-ServiceBusRoutes` throws *"Service Bus route preparation failed"* and stops
  the deploy. (1) is a scope addition inside the plan's own intent: "fix the named leaks", where the
  ADR names rosters. (3) cuts both ways. If the second pack serves an agent, deferring costs a kernel
  edit in E20.3, which is exactly what the exit forbids; fixing it now costs one small, proven
  relocation either way.
- **What would reverse it.** Either of two findings: a topic, subscription or grant that differs at the
  first full `up` after merge (the functionality check compares them with today's), or a reader of the
  roster beyond the three measured (A6's own test aside). A fourth reader would mean the measured blast
  radius was wrong: stop and re-scope.
- **Rejected: defer to E20.3.** This keeps E20.2 to the plan's words and leaves deploy tooling untouched
  until a second pack exists. But it ships a known ADR-0012 violation past the sprint that declares the
  wall enforced, it needs A3 to carry an exemption, and it pre-loads E20.3's count of substrate edits.

**Ruled out, sprint-wide.** A gate step that checks every 🧱 test-plan row names a contract that lists
its agent — rejected under the process freeze (next-leg-plan §5); the two known rows (`MST-NEV-05`,
`MST-DEP-03`) are corrected by hand this sprint, and A2 is the proof they are not vacuous. Declaring
the wall with module lists alone and moving no code — rejected because `contracts/common.py` mixes
both sides name-by-name and import-linter reasons about whole modules. Moving `Window` into the kernel
alongside the other three — rejected; it is a date-range DTO the substrate never uses (ADR-0012 §3, no
speculative generality). Moving `kernel/deliberation_prompts.py` or `kernel/market_pack.py` (both hold
trading content already inside the kernel) — rejected for this sprint: the former is hashed into every
`LLMCall`'s prompt-recipe digest (`kernel/prompt_recipe.py` hashes `__name__`), so moving it would
break comparability with every already-recorded debate; the latter is read only by the trading
dashboard. Both are recorded here as known residue, not silently left; a pack that is not a market
registers nothing against `market_pack.py`, and no second pack deliberates yet, so neither leak has a
consumer today that this sprint's DL-70 guards would need to defend against.

**Discovered in the build environment. This applies to any sprint built in a claude.ai cloud
session, not only this one.** Two gate steps cannot finish there. (1) `make gate-ran` shells out to
`gh`, which the cloud container does not have (`FileNotFoundError: 'gh'`, measured twice, 2026-09-25
and 2026-09-26). The session can read the run conclusions through the GitHub connector, but that is
an observation, not the gate, so the planner runs `make gate-ran` before merging. (2) `uv lock`
cannot complete, because the session's egress policy blocks `download.pytorch.org`, the `forecaster`
extra's pinned index. A version bump then leaves `uv.lock` stale, and every `uv run` tries to re-lock
and fails. This sprint's builder hand-edited only `uv.lock`'s own version line
(`0.113.0` → `0.113.1`) and flagged it, so the planner owes a real `uv lock` before merge. Either
limit is removed by giving cloud sessions `gh` or allowing that host, and each is the operator's call.
Until then, a cloud handback names both steps as owed.

---

## DL-186 - the referee is given every quant's value and almost none of its meaning, and its sharpest argument was one we wrote for it - status: MEASURED (2026-09-20, operator question)

**The question, from the operator:** a freshly started LLM conversation has no history, so how does
the deliberator know (a) that this project's quants exist and what they mean *here*, and (b) what
their values are? Read in the code rather than answered from memory.

**(b) Values: yes, and there is nothing magical about it.** Each turn's user message carries a
rendered CONTEXT/EVIDENCE block built by string interpolation in `agents/deliberator/context_pm.py`:
analyst scores, `quant_metrics`, every PM gate outcome as `value`/`threshold`/outcome, and
`Regime: label=...; vix_index=...`. `agents/deliberator/prompt_recipe.py` hashes the exact module set
that produced the text, so the rendering is auditable.

**(a) Meaning: largely NO, and the renderer says so out loud.** `context_values.py:81` emits
`source-owned-units-scope-unknown{atr_pct=2.35, beta=1.383}`, and an unregistered gate renders
`value_units_scope_unknown`. **There is no glossary of what a metric means in this system.** The model
gets a name, a number, and an explicit declaration that nobody has stated the units or scope.

Two things partly stand in, and neither is a substitute for a definition:

- `_DEFINE_THEN_JUSTIFY` (`kernel/deliberation_prompts.py:8`) forces the model to define each parameter
  it invokes before reasoning from it. That is an **honesty device, not a knowledge device**: it makes
  a wrong assumption visible rather than preventing it.
- A hand-written *"Preserve these distinctions"* list of six project-specific facts.

🚨 **The asymmetry nobody had measured.** Champion system prompts:

| Role | Size | Distinctions list | Compiled examples |
| --- | --- | --- | --- |
| Defender | **434 chars** | no | no |
| Challenger | **6,764 chars** | yes | yes |
| Judge | **6,341 chars** | yes | yes |

The judge is additionally instructed: *"If the Challenger catches a grounded implementation-specific
flaw from the evidence, do not uphold the decision."* So a meaningful part of the **78.9 % veto rate
is designed in**, not discovered. That is a more likely driver than anything about model temperament.

🪰 **The circularity, which matters for how past evidence is read.** The challenger's prompt
contains the literal distinction *"fixed-fraction sizing is not volatility-adjusted"*. The
`sched-2026-09-15` AMZN veto then argued *"sizing is a fixed-fraction notional cap, not
volatility-adjusted for a beta-1.383/ATR-2.35 % name"*, and
[ADR-0025](decisions/0025-concentration-measures-the-book-position-risk-measures-the-capital-base.md)
Decision B quoted that veto as the referee being **right**. 🎯 **The flaw is real** - re-read
2026-09-20, `size_quantity` (`agents/portfolio_manager/domain/sizing.py:25`) is
`(portfolio_value * max_position_pct) // est_price`, a pure notional fraction with no stop distance in
it. **But the argument was not independent discovery: we told it to preserve that distinction, it did,
and we counted it as evidence.** ADR-0025 and [ADR-0031](decisions/0031-regime-scales-the-risk-budget-atr-keeps-the-stop.md)
stand on the code reading, not on the veto; this records that the veto should never have been cited as
a second, separate witness.

**DSPy is not in the runtime.** `kernel/dspy_optimizer.py` lazily imports `dspy`, which lives in the
optional `optimizer` extra that **zero Dockerfiles install**. The champion prompts are frozen Python
string literals in `kernel/deliberation_prompts.py`, carrying their own birth certificate
(*"Promoted from PromptArtifact task=deliberation.challenger,
version=2026-07-08-s121-v5-challenger-gpt-5.5"*). `deliberation_prompt_artifacts.py` parses artifacts
for that promotion pipeline; it does not load prompts at run time. So the semantics are a paragraph
compiled once in July and pasted in, while the values are `name=number` stamped *scope unknown*.

**On persona (operator's hypothesis, answered).** A domain persona - *"senior financial analyst at a
trading firm covering the S&P 500"* - conditions the output distribution: register, vocabulary, which
known things surface. It **adds no knowledge**, so it cannot supply the missing `atr_pct` definition;
it makes a confident guess sound more authoritative. 🪤 **And in this system it may work
against us:** the challenger prompt spends words on *"address that exact flaw **before generic finance
caution**"*, which is precisely the prior a finance persona raises. **Rejected as a default**, kept as
a testable hypothesis - work-queue item **75**.

🚨 **AMENDMENT, same day — the few-shot examples are the stronger steer, and they are
one-sided.** The operator asked whether the *“for example”* narrative guides the model in the
right direction. Measured, not eyeballed:

| Role | Examples | What they demonstrate |
| --- | --- | --- |
| Defender | **0** | nothing |
| Challenger | **8** | 8 objections; no case where the decision is sound |
| Judge | **8** | 🚨 **`revise` × 8 — 100 %. Zero `uphold`, zero `overturn`.** |

**The judge has never been shown a correct `uphold`.** Its only demonstrated ruling is `revise`, and
few-shot examples steer harder than any instruction in a prompt.

Against the live spine — **353 rulings across 64 `DeliberationRun`s carrying verdicts**:
`revise` **168 (47.6 %)**, `uphold` **163 (46.2 %)**, `overturn` **22 (6.2 %)**, a **revise/overturn
ratio of 7.6×** that reproduces the 7.5× [ADR-0029](decisions/0029-a-revise-is-a-finding-an-overturn-is-a-block.md)
was written to address. *(Different denominator from item 59's 223 reviewed over 29 real-debate runs;
both stand, they count different populations.)*

🎯 **The cause is traceable and is not malice — it is a sampling artifact.** The examples were
compiled from the **Class-1 case library**, which [EXP-004](research/experiments/EXP-004-class1-cases-llm-judge.md)
built *by construction* as a library of flaws: *“each flaw must be invisible from finance
world-knowledge and revealed only by our implementation”*. A flaw library contains no sound
decisions, so examples drawn from it can only ever demonstrate objecting. Nobody chose to bias the
judge; the corpus had one class in it.

🪤 **This re-frames ADR-0029 rather than contradicting it.** Narrowing the block to `overturn`
was correct and remains correct. But it treated `revise` over-production as a *property of the
referee*, when `revise` may be inflated because **it is the only ruling ever demonstrated**. If so,
some share of those 168 findings is the model reproducing the examples, which makes the *finding
count* a weaker signal than it reads as.

🪰 **Measuring this cost me a false zero.** The first pass reported **0 rulings** with complete
confidence: `verdicts` is a `mappingproxy`, `isinstance(x, dict)` is **False** for it, so the filter
silently matched nothing. Corrected with `collections.abc.Mapping`. That is
[[audit-with-contracts-predicates]] / DL-73 again — an audit on a raw type assumption, producing a
clean, confident, wrong number.

**The road not taken, recorded now so it is not re-derived.** Richer field descriptions (the DSPy
signature shape the operator proposed) would close the semantics gap - and would also be *hints*. The
distinctions list demonstrates how hard a sentence in the system prompt steers the verdict, so better
definitions would improve grounding and deepen the told-it-what-to-find problem **at the same time**.
That trade-off is the real design question and is not settled here.

---

## DL-160 - the sweep's price was wrong by 3.2x, and work-queue item 43 is exactly why - status: DECIDED (2026-09-05 — stop, spend nothing more)

🚨 **[DL-158](design-log-archive/DL-141-to-175.md#dl-158---part-b-is-five-dependent-batch-rounds-not-one-batch-of-debates---and-it-has-a-price---status-decided-2026-09-05) priced an order-replay at `$0.0305` for five calls — `$0.0061` per call. Measured on the real thing: `$0.0196` per call.** Round 1 of the funded sweep (2,961 requests, 2,957 succeeded / 4 errored) cost **$58.05**, read from the Batch API's own `usage` rather than from anything this repo records:

| Measured, round 1 (`msgbatch_01NtHf…`) | Value |
| --- | --- |
| input tokens | **8,865,925** — mean **2,998** per call |
| output tokens | **2,870,907** — mean **970** per call |
| cache read / write | **0 / 0** — no prompt caching anywhere |
| cost at batch rates ($2.50 / $12.50 per MTok) | **$58.05**, i.e. **$0.0196 per call** |

**Why the estimate was low, precisely — and it is not a modelling nicety.** DL-158 built its figure from `LLMCall.tokens_in`/`tokens_out`, which **work-queue item 43 had already established are word counts, not tokens, and exclude the system prompt entirely** (`kernel/llm_ledger.py:114`, `agents/deliberator/agent.py:139` passing `prompt=user`). Two errors compounded:

1. **The per-order figure was treated as covering all five calls.** It does not: every call re-sends the whole context, so ~3,000 input tokens are paid **five times per order**, not once.
2. 🚨 **"Excludes the system prompt" is the dominant term here, because the system prompts are wildly unequal.** Measured: **`DEFENDER_SYSTEM` 434 chars · `CHALLENGER_SYSTEM` 6,764 · `JUDGE_SYSTEM` 6,341.** The challenger's is **15.6x** the defender's. Round 1 is the *only* round that speaks with the small one, so calibrating anything on round 1 — as DL-158 effectively did — understates every round after it.

**Output is half the remaining bill.** At 970 output tokens per arguing turn and $12.50/MTok, output alone is ~$0.0121 of each $0.0196 call. No amount of input trimming touches that.

### The corrected table, projected from round 1's measured usage

Characters-per-token calibrated at **2.14** on round 1's real figures — low for prose, but the veto context is numbers and `snake_case` identifiers, which tokenize badly. Round 1 is paid and free in every row.

| Option | Calls left | Debates | Remaining | With system-prompt caching |
| --- | --- | --- | --- | --- |
| **A** three arms x 3 repeats *(what was funded)* | 9,854 | 2,961 | **$274** | $218 |
| **B** three arms x 2 repeats | 6,564 | 1,974 | **$182** | $145 |
| **C** control arm only x 3 repeats | 3,944 | 987 | **$112** | $91 |
| **D** control arm only x 2 repeats | 2,628 | 658 | **$75** | $61 |

Full design A therefore lands near **$331** against the **~$90** quoted. The operator authorised $90; that authorisation does not stretch to $331, so the sweep is **stopped after round 1** pending a fresh decision.

🪤 **Round 1 alone yields nothing measurable.** A verdict needs all five rounds, so the $58 buys zero verdicts unless some configuration is finished. That is an argument for completing *one* usable arm, not for completing all three.

### DECISION (operator, 2026-09-05): stop. Spend nothing more.

**Part B does not run.** Put the corrected table above, the operator chose to bank the $58 rather than
buy any of the four options — including the $75 one. **This is a decision, not a deferral:** the
effort/`max_rounds` question stays answered by assumption, and that is now a recorded choice made
against a known price rather than an omission.

**What the $58 bought, stated honestly: no verdicts.** A verdict needs all five rounds, so round 1's
2,957 answers produce nothing measurable on their own. They sit at
`…/scratchpad/sweep-1/round-01.json` (6 MB) and stay reusable indefinitely on disk — the Batch API's
own 29-day results window does not apply to a file already written. If the sweep is ever funded,
that round is not re-bought.

**What it did buy is this entry.** The pricing error was 3.2x and would have been discovered either
by spending $331 or by spending $58; it was discovered by spending $58. Everything S173 Part A ships
— the harness, the metrics, the gate, the re-derived DL-104 baseline — is unaffected and cost nothing.

### Two things worth doing regardless of which option is chosen

🟩 **Prompt caching is unclaimed money, and not only for this sweep.** `cache_read = 0` across all 2,957 calls. The challenger and judge system prompts are identical across every request in a round, so `cache_control` on the system block cuts them to 10% of the input rate — **~20% off the sweep** (table above), and it applies to the **nightly fleet** too, where every debate in a run shares those same two prompts inside the cache TTL. This is a code change to the adapters, not to the harness.

🚨 **This is the second time item 43 has cost a real decision, and the first time it cost money.** The item's own text predicted it: *"it is urgent for decisions, because the effort/cost sweep in S173 Part B is one of them."* It was ranked and not done, and the sweep was then priced off the numbers it warns about. The honest source is the API's own `usage`, which both adapters currently discard — and which this entry had to fetch by hand.

---
