---
name: deploy-fleet
description: Rebuild agent images at a named tag and retag the running fleet (16 apps + dispatcher job) — the bounded DL-46 deploy procedure. Use after merges that must reach the fleet, or when /check-fleet reports images behind main. Requires operator approval before executing.
---

# Deploy the fleet to a new tag

**This changes production. Confirm with the operator before executing** (state what tag, from
which commit). The procedure is the one proven 2026-07-09 (DL-46 repair): image-only updates
preserve env vars, secrets, and KEDA scale rules — verified then.

## Procedure

1. **Pick the tag** — repo convention is the sprint-style name (`s121`, `s122`, …), immutable
   and human-readable. Never deploy `latest`. 🪤 **A chore has no sprint number — suffix the
   sprint it follows (`s171a`), never the version and never the next sprint's number**
   ([DL-106](../../../docs/design-log.md)). Tagging a deploy `v0.90.02` on 2026-08-12 put an image
   and a *different* git tag under one name (`ffdbaf1` vs `de3c071`); `s172` would have made the
   board assert a sprint had shipped. The `DeployRecord` SHA stays authoritative either way — the
   name has to be right because the board is read at a glance, not looked up.

   **Then decide the path, and prove the decision — image-only retag or full `up`?** The
   deciding question is whether the **vocabulary pack** moved since the currently deployed
   commit, because image and pack must travel together:

   ```bash
   git show <deployed-commit>:orchestration/packs/trading_graph_vocabulary.json | sha256sum
   git show HEAD:orchestration/packs/trading_graph_vocabulary.json | sha256sum
   ```

   - **Hashes identical** → image-only retag (this skill). Verified this way on 2026-08-07 for
     `:s162` (`b8d1a30f…` both sides).
   - **Hashes differ** → **stop and use `pwsh infra/deploy-agents.ps1 up -Tag <tag>`.** An
     image-only retag would leave a new image against a stale pack, and the write guard is
     **fail-closed**: the first write of an undeclared property raises `VocabularyError` and
     stalls the run mid-cascade (the S148 stall, DL-85; S161 hit exactly this decision).

   Adding a property to one of the **property-enforced** labels is what usually moves the pack.
   Check which labels those are rather than assuming — `Rejection`, for instance, is *not* one,
   which is why S162 needed no pack move despite writing a new property.

   🚨 **The vocabulary pack is not the only injected pack, and this question alone is not enough**
   (S202, 2026-09-13). **Three** packs are injected as base64 env vars by `up`, and an image-only
   retag refreshes **none** of them:

   | Env var | Source file | Set by |
   | --- | --- | --- |
   | `GRAPH_VOCABULARY_B64` | `trading_graph_vocabulary.json` | `Get-GraphVocabularyEnv` |
   | `MASTER_CREDENTIAL_TESTS_B64` | `trading_credential_tests.json` | `Get-MasterCredentialTestsEnv` |
   | `PORTFOLIO_MANAGER_ISSUER_MAP_B64` | `trading_issuer_map.json` | `Get-IssuerMapEnv` |

   For each of these the injected value **wins over the file baked into the image** —
   `agents/master/entrypoint.py:42`: *"b64 wins so the master image stays pack-agnostic."* So the
   real step-1 question is **"does this change touch any injected pack?"**, not just the vocabulary
   one. Diff all three against the deployed commit:

   ```bash
   for f in trading_graph_vocabulary trading_credential_tests trading_issuer_map; do
     echo "$f: $(git diff --stat <deployed-commit>..HEAD -- orchestration/packs/$f.json | wc -l) changed"
   done
   ```

   🪤 **S202 nearly shipped inert.** Its vocabulary hash was identical on both sides (`58769995…`),
   so the question as written said "retag" — but its payload was the *credential* pack, and the
   deployed env var decoded to `307e2a9a…` against the repo's `b1496f71…`, still probing the
   endpoint the sprint existed to replace. New images, old pack, and every "the fleet is on `s202`"
   check would have passed. That is the DL-46 currency failure with the currency check looking one
   pack to the left.

   🪤 **One exception, decided per sprint, never assumed** (S275, DL-301 D8): a vocabulary that
   moved **only by addition**, for labels and edges that **only the dispatcher job writes**,
   may ride an image-only retag when the job's own step sets its pack
   (`deploy-agents.ps1 sensor` calls `Set-JobVocabulary`). Prove both halves from the diff: no
   existing label's property list changed, and no app writes the new labels. The 16 apps then
   hold the earlier pack until the next full `up`; say so in the deploy record.

   🪤 **A pack the master reads at start moved too? Run its narrow step before the retag** (S276,
   [DL-289](../../../docs/design-log.md) amendment 3). `pwsh infra/deploy-agents.ps1 -Action
   llm-candidates` sets the master's vocabulary, then its credential pack and its LLM pack in one
   update, each read back; the old master reads the new packs, so it goes first. Retagging first
   leaves the new master on the old injected packs: it writes properties the old vocabulary refuses,
   and it refuses to start on a role probe without `candidate_paths`. The spec's step missed the
   credential pack; the diff of all three packs above is what caught it, so read the live env's
   decoded hashes against the repo every time, not the script's list.

2. **Build all 15 images at the tag, from the gated merge commit.** If `main` still equals that commit,
   dispatch on `main`. If anything has landed above it, dispatch on its release tag instead, so the
   build is not of an ungated commit (the S186 hazard). Since S215, `record_deploy.py` accepts a build
   of any commit contained in `main`, whichever ref dispatched it; before S215 only `main`-ref builds
   were accepted, which is why `s211` has no `DeployRecord`.

   ```bash
   git tag v<version> <merge-sha> && git push origin v<version>    # only if the tag does not exist
   gh workflow run build-images.yml --ref v<version> -f image_tag=<tag>   # or --ref main, see above
   gh run watch <run-id> --exit-status     # ~2 min; all 15 must push
   ```

   🪤 **If a job of the build fails, it may be re-run before the retag** (`gh run rerun --failed`),
   once the run reads `success`. Step 6 proves a tag by finding `trading-agents-master:<tag>` in
   the run's log archives and reads every attempt of the run, the latest first (S267,
   [DL-288](../../../docs/design-log.md); before it a re-run build could not be recorded,
   [DL-278](../../../docs/design-log.md)). **A tag the fleet has already pulled is never pushed
   again:** take a new tag (`s259a`) and retag onto it.
   Check before any retag, read-only, that step 6 will find the build.

3. **List the live inventory first — never trust the list below as complete:**

   ```bash
   az containerapp list -g trading-agents --query "[].name" -o tsv | sort
   ```

   🚨 **This step is not optional.** On 2026-08-07 this skill still named **13** apps while the
   fleet had **16** — the three deliberators had been added and never backfilled here. Following
   the hardcoded list would have left `deliberator-manager`, `deliberator-opponent` and
   `deliberator-proponent` on the old tag: a silent partial deploy, which is exactly the DL-46
   currency failure this skill exists to prevent. A stale list fails *quietly*, because the
   apps you do retag all report `Succeeded`. Reconcile the inventory against the pairs below and
   **add any app that is missing** before running step 4.

4. **Retag every app + both jobs** (image-only update):

   ```bash
   # app name : image suffix — portfolio-manager maps to portfolio_manager,
   # and all three deliberators share the single `deliberator` image
   for pair in "master:master" "scanner:scanner" "analyst:analyst" \
     "portfolio-manager:portfolio_manager" "execution:execution" "monitor:monitor" \
     "reporter:reporter" "forecaster:forecaster" "operator:operator" \
     "supervisor:supervisor" "curator:curator" "researcher:researcher" "provider:provider" \
     "deliberator-manager:deliberator" "deliberator-opponent:deliberator" \
     "deliberator-proponent:deliberator"; do
     az containerapp update -n "${pair%%:*}" -g trading-agents \
       --image "ghcr.io/yury-gurevich/trading-agents-${pair##*:}:<tag>" \
       --query properties.provisioningState -o tsv
   done
   for job in dispatcher-cron status-cron; do
     az containerapp job update -n "$job" -g trading-agents \
       --image "ghcr.io/yury-gurevich/trading-agents-dispatcher:<tag>" \
       --query properties.provisioningState -o tsv
   done
   ```

   Both jobs run the dispatcher's image; `status-cron` answers the operator's `/status`
   (DL-337). An image-only update keeps its command, cron and timeout.

   Every update must return `Succeeded`.

5. **Verify** — every app on the new tag, config intact. The tag count must equal the
   inventory count from step 3; a smaller number is a partial deploy, not a rounding error:

   ```bash
   az containerapp list -g trading-agents --query "[].properties.template.containers[0].image" -o tsv | sort | uniq -c
   az containerapp list -g trading-agents --query "[].properties.provisioningState" -o tsv | sort | uniq -c
   az containerapp list -g trading-agents --query "[].{name:name,min:properties.template.scale.minReplicas,rules:length(properties.template.scale.rules)}" -o tsv
   az containerapp job show -n dispatcher-cron -g trading-agents --query "{image:properties.template.containers[0].image,cron:properties.configuration.scheduleTriggerConfig.cronExpression}" -o tsv
   az containerapp job show -n status-cron -g trading-agents --query "{image:properties.template.containers[0].image,cron:properties.configuration.scheduleTriggerConfig.cronExpression,args:properties.template.containers[0].args}" -o tsv
   ```

   Check the KEDA rules across **all** apps, not one sampled app — an image-only update is
   supposed to preserve them, and "supposed to" is what verification is for.

6. **Record the verified deploy fact** (LAW-02) on the graph, then note the same tag,
   commit, and verification output wherever the work is being tracked. This step re-reads
   GitHub build evidence using `GITHUB_TOKEN` and refuses to write unless the supplied SHA is one
   of the successful `build-images.yml` runs that produced the supplied tag:

   ```bash
   PYTHONPATH=. uv run python scripts/record_deploy.py \
     --tag <tag> --git-sha <full-built-commit-sha> --actor <operator>
   ```

   Run this only after step 5 proves every target is on that tag. The append-only
   `DeployRecord` is the dashboard's currency evidence; never backfill a tag or SHA
   from inference. If the command refuses, fix the evidence mismatch or GitHub token/read problem
   before recording; do not work around it with an asserted record.

   🪤 **A refusal can be GitHub's index, not the evidence** (S291, 2026-11-25). The reader lists
   runs with `status=success&head_sha=<sha>`, and that filter kept counting the finished tag build
   `45569855743` as `in_progress` for 81 minutes: `?head_sha=<sha>` alone listed it `completed
   success`, `?status=in_progress&head_sha=<sha>` counted it and returned no row. Compare those two
   queries; if only the filter is behind, poll it every few minutes and record once the run is
   listed. Never re-run the build to nudge the index: that pushes a tag the fleet has pulled.

Full re-provisioning (env/secret/scale changes, new apps) is **not** this skill — that is
`pwsh infra/deploy-agents.ps1 up -Tag <tag>`, which re-runs alembic + Service Bus routes too.

## Failure handling

A non-`Succeeded` update: re-run that one app's update; if it still fails, `az containerapp
revision list` to check the active revision, and report — do not improvise config changes. The
previous tag remains deployable as the rollback (same command, old tag).
