# Clustering and diagnosis - one cause, one fix

Fixing N findings one-by-one yields N symptom patches. The benchmark corpus is the proof: PR#65's CR-001…006 survived review as six distinct findings sharing **one** cause (a write path whose runtime reader resolves a different source). Review-time dedup merges *duplicate reports of the same defect*; bug-fix clustering is a **coarser, cause-level grouping across genuinely-distinct defects** - a different altitude, and the altitude where the real fix lives.

## Clustering heuristics - group by suspected shared cause

Cluster two defects when their evidence points at one underlying cause. The signals, in rough strength order:

1. **Same subsystem** - evidence paths land in the same service/module/feature area.
2. **Same failure shape** - the defects describe the same *class* of wrongness (e.g. several "writer's value never reaches the runtime reader" findings; several "cache never invalidated" findings), even when the symptoms differ.
3. **Overlapping evidence paths** - the cited files/symbols intersect, or one defect's evidence chain passes through another's changed site.

A defect matching no cluster forms its own singleton - a cluster of one is normal, not a failure. Record the resulting provisional plan (cluster id, member defect ids, one-line suspected cause) in `round-N/scope.json` before any agent launches.

## Clusters are hypotheses

The cluster plan is provisional until diagnosis confirms it:

- **Split** when diagnosis reveals divergent causes - N confirmed causes inside one cluster ⇒ N clusters, N fixes. Never force one fix over two causes.
- **Merge** when diagnosis proves two clusters share one cause - one fix, one proof, both clusters' findings resolved together.
- Every split/merge is appended to `scope.json` as an updated cluster entry (append-only) and noted in the cluster's `fix-summary.md` record. New cluster ids get new diagnosis files; the original's file is marked superseded (§ The diagnosis file).

The proof stage enforces the flip side: the proof agent must show **each finding in the cluster** resolved by the one fix - a cluster that only proves its exemplar is a false merge, and the unproven members split back out.

## Diagnose agent, then fix agent - two fresh agents per cluster

Each cluster gets **two agents in sequence**: a **diagnose agent** that confirms the root cause and writes it down, then a **fix agent** that implements exactly what the diagnosis file says. (Earlier versions used one fused diagnose + fix agent for continuity - the agent that found the cause authored the fix. The split moves that continuity from "same agent" to "written record": the `--max` model authors the diagnosis, the stage model implements it.) Clusters are independent, so diagnose agents may run as one parallel batch, and so may fix agents (collaborative mode gates per cluster instead - see `references/execution-modes.md`). Each cluster has its own diagnosis file, so parallel diagnose agents never share a file.

**Agent tiers** (fleet notation per `references/model-map.md`; stage = `bugfix`, i.e. `stages.<max>.bugfix` in the merged `references/model-map.json`; model set explicitly at launch):

| Agent | Tier |
|---|---|
| diagnose agent (read-only) | `max` - the `--max` tier itself |
| fix agent | `stage` |
| adversarial proof agent - cluster has any defect at sev ≥5, or an unset severity | `max` (`references/proof-of-fix.md`) |
| adversarial proof agent - every defect sev <5 | `stage` |
| containment / test runs (when an agent runs them at all) | `two down`, floor `smart` (`references/containment.md`) |

### Helper family (`--mix`) - launch-site rule

This rule covers the **read-only helpers**: the diagnose agent and the static chain-trace proof agent (`references/proof-of-fix.md`). The fix agent is a writer: steps 1-5 apply to it too, with the write-mode changes in § Fix agent on another family. Containment and test runs never go to another family (external helpers never build or run tests), and under `--reproduce` the proof agent stays on base too (`references/proof-of-fix.md`). The rules this applies live in `references/model-map.md` § Mix, § Latest entries and § Access fallback step 4b; what the host needs is in `references/host-affordances.md` § Model mix. `<interp>` is the first of `python3` / `python` / `py -3` that exists.

1. **`DEEP_MIX_CHILD` is set → mix is off.** No launcher, no vendor line, no cleanup; every helper launches in-session.
2. **Resolve the mix value once, at launch** (model-map.md § Mix): the flag, else the merged map's `mix.default`, else off - with that section's same-family rules. A standalone `--mix=multi` uses this skill's `bugfix` place in the rotation. deep-bugfix is not a reviewer: an unavailable family falls straight back to base. Check the family's CLI with `<interp> scripts/mix-launch.py detect --family <f>`.
3. **Mix ≠ off:** print the vendor line (model-map.md § Mix) before any helper launches. On a resumed round, revert any external fix still applied first (`references/commit-and-handoff.md` § Re-entry & resume step 4 - it needs the result folders), then run `<interp> scripts/mix-launch.py cleanup` once.
4. **Helper family = base's family** → the in-session launch, unchanged.
5. **Another family** → resolve the agent's tier (table above) in that family's list: `<interp> scripts/mix-launch.py resolve --family <f> --tier <tier> --entry <entry> [--override <repo root>/.deep-skills/model-map.json] [--for alias]`. Pass `--override` only when that file exists (the launcher has no default); pass `--snapshot <path>` in place of `--override` when deep-goal named a snapshot; pass `--for alias` for the `claude` family. A `not-accessible` result moves to the next entry (§ Access fallback); a Claude alias result is checked after the run against `resolve --floor`. Write each brief - ending with the model-report line - to a temp file, then launch with `<interp> scripts/mix-launch.py run --family <f> --model <id> --mode read --cwd <repo root, or the run's worktree> --brief <file> --skill deep-bugfix [--input <path>…]`, or parallel diagnose agents with `<interp> scripts/mix-launch.py batch --jobs <jobs.json> --parallel <n>` (`jobs.json` = an array of `run`'s options per job, `{job_id, family, model, mode, cwd, brief, input?}`, written into a fresh `deep-mix-batch-<uuid>/` folder in system temp).
   - **Inputs.** The helper reads the repo, but not the gitignored `.deep-skills/` or this session's temp files: the plan, a previous diagnosis file (retry or redirect), the cluster's diagnosis file (proof), the fix diff (proof) and any `findings.json` excerpt go in by `--input`, or inline in the brief. The brief names each by its original path; the launcher's preamble maps it to the copy.
6. **Read the result** (the folder printed as `run`'s last stdout line, or each `result_dir` in `batch`'s JSON array). `run.json.status: complete` → use `report.md` exactly as an in-session agent's output - strip the `MODEL:` line, then parse the proof verdict format. `reported_model` stands in for the stripped `MODEL:` line and feeds the verified-ID classification (model-map.md § Host binding); Codex reports none → record `<id> (pinned - codex reports no model)`. `not_accessible: true` → the next candidate per § Access fallback. Any other status (a failed job never fails the batch) → re-run that helper alone on base, in-session (step 4b), recorded `<id> (fallback from <family>: <reason>)`. Delete each result folder once parsed; keep a failed one and name it in `fix-summary.md`.
7. **Spend.** Sum `run.json.usage` over this round's external helpers into `fix-summary.md`'s header `External spend: <input + output tokens> (<sum of cost_usd>)`. A helper with no token counts is "not counted"; with no cost, show tokens only.

**An external diagnose agent never writes the diagnosis file.** Its brief asks it to return the full `templates/diagnosis.md` record as its report instead. The **orchestrator** writes `round-N/diagnosis-<CL-K>.md` verbatim from `report.md` (the `MODEL:` line stripped), with the `Attempt:` header it assigned, **before** the fix agent launches. Everything downstream - the fix agent, the proof agent, `fix-summary.md`, resume - reads that file exactly as if an in-session agent had written it.

### The diagnosis file - `round-N/diagnosis-<CL-K>.md`

The diagnose agent writes `.deep-skills/<effort>/06-Bug-Fix/round-N/diagnosis-<CL-K>.md` (shape: `templates/diagnosis.md`), one file per cluster. Its `## Diagnosis` record holds the confirmed cause, the cited `path:line` chain, the comparison against the review's hypothesis, the fix approach, and the files to touch. It is the **only** cause input the fix agent receives, the confirmed-cause statement the proof agent receives, and the source of the cluster's `fix-summary.md` "Confirmed cause" line (and, under `--learn`, its `root-causes.json` record) when the cluster closes.

**Split/merge naming.** When diagnosis splits a cluster, each new cluster id gets its own file (`diagnosis-<CL-Ka>.md`, `diagnosis-<CL-Kb>.md`, …) and the original file gains a first line `Superseded by <ids>`. A merge writes one file under the surviving cluster id; the absorbed cluster's file gains `Superseded by <id>` (if the absorbed cluster has no diagnosis file yet, create one holding only that line).

### Diagnose agent - briefing

Each diagnose agent receives - and only receives:

- **The cluster's defects**: ids, titles, severities, and full `evidence` blocks (path:line, symbol, observed behavior).
- **The suspected shared cause** (one line, from the cluster plan) - labeled *suspected*.
- **Repo access** - read the code; diagnosis is code-reading, not recollection. **Read-only**: it edits nothing except its own diagnosis file (an external diagnose agent edits nothing at all - § Helper family).
- **The plan** (when the effort has one) - for conformance *context* only: what the behavior was supposed to be.
- **The recommendation, flagged**: every `recommendation_hypothesis` is passed under the header **"hypothesis - do not trust"**. The review (or reporter) guessed at the cause; the agent must confirm or reject that guess with its own trace.
- **On a retry or redirect only:** the failed proof's rationale (attempt 2 after `unproven`), the fix agent's `diagnosis-disputed` reason, or the user's redirect note (collaborative) - and the previous diagnosis file, which it rewrites - the rewrite's header reads `Attempt: <N>` (this attempt's number, from the orchestrator) and carries no `> **Refuted:**` line.
- **The model-report line** - end the brief with it (`references/model-map.md` § Host binding).

It never receives the implementer's transcript, the reviewer's transcript or reasoning, or any prior attempt's chat history - evidence only, fresh eyes.

### Diagnose agent - what it must do

1. **Diagnose to a confirmed root cause.** Trace from each defect's evidence to the mechanism that produces it, with cited `path:line` evidence per hop. Confirmation means the trace *explains every defect in the cluster*; a cause that explains only some members means the cluster splits.
2. **Compare against the hypothesis.** State explicitly whether the review's recommendation named the true cause - this comparison is recorded in `fix-summary.md` (and feeds `--learn`).
3. **Write the fix approach - minimal, at the cause.** The smallest change that corrects the mechanism and the files to touch - no drive-by refactors, no symptom-side patches, no scope creep. If the fix would be a redesign, say so in the file and stop: that's `/deep-plan`'s job, and a blocker report here.
4. **Write `diagnosis-<CL-K>.md` and return** a one-paragraph summary. It changes no source. (An external diagnose agent returns the record instead, and the orchestrator writes the file - § Helper family.)

### Fix agent - briefing

Each fix agent receives - and only receives:

- **The cluster's diagnosis file** (`round-N/diagnosis-<CL-K>.md`) - its **only** cause input. It never re-diagnoses.
- **The cluster's defects** (ids + evidence blocks) - so it knows what the fix must resolve.
- **Repo access** (write) - inside the worktree under `--worktree`; on another family, a temporary copy limited to the files to touch (§ Fix agent on another family).
- **Under `--reproduce`:** the red→green protocol (`references/proof-of-fix.md`) - it writes the reproducing test first and records the pre-fix red before applying the fix (on another family it runs no tests: the orchestrator observes red and green).
- **The model-report line** - end the brief with it (`references/model-map.md` § Host binding).

It never receives transcripts, the recommendation (the diagnosis already weighed it), or prior attempts' chat history.

### Fix agent - what it must do

1. **Implement only the diagnosis file's fix approach**, touching only the files it names (a trivially adjacent line - an import, a type - is fine; anything more is a dispute).
2. **If it judges the diagnosis wrong** (the named site doesn't produce the defect, the approach can't work, or the fix needs files the diagnosis didn't name in a non-trivial way), it **stops without editing further** and returns `diagnosis-disputed` with a one-paragraph reason. Any edits it made are reverted. See § Attempt cap for what happens next.
3. **Report back** the diff and its claimed-fix rationale - which then goes to a **separate** adversarial proof agent (`references/proof-of-fix.md`). The fixer never marks its own homework.

### Fix agent on another family (`--mix`)

The fix agent follows § Helper family steps 1-5 (it runs on the `stage` tier) with these changes. It edits a temporary copy of the repo through the launcher, which applies its diff to your tree only after the containment checks; the orchestrator stays on base and runs every test, containment and commit.

1. **Launch in write mode:** `<interp> scripts/mix-launch.py run --family <f> --model <id> --mode write --cwd <repo root, or the run's worktree under --worktree> --brief <file> --skill deep-bugfix --allow <path>… --input <round-N/diagnosis-<CL-K>.md> [--input <path>…]`.
   - **`--allow`** = the diagnosis file's files to touch. **Under `--reproduce`, plus** the host suite's discovered test location (`references/proof-of-fix.md` step 1) as a folder prefix or glob (`tests/`, `**/*.test.ts`), and **`--split test=<that same rule>`** - everything else lands in the `fix` group.
   - **The brief** adds: *"Edit only the files listed in the helper rules - an import or type line in those files is fine. If the fix needs any other file, stop and answer `diagnosis-disputed: <reason>` instead of editing."* Under `--reproduce`: *"Write the reproducing test inside <test location> and the fix in the same run; do not run either."*
   - Parallel fix agents may go as one `batch` (write jobs carry `allow` and `split`); the launcher's lock serializes the applies, and each cluster's containment runs after its own apply.
2. **Read the result** by `run.json.status`:
   - **`complete`** → without `--split`, the diff is applied (unstaged) - **record the applied marker in `scope.json` at once** (`references/commit-and-handoff.md` § Re-entry & resume). With `--split`, nothing is applied yet. **Then classify `reported_model` first** - before any `apply --group` (strip the `MODEL:` line; `reported_model` / Codex `(pinned - codex reports no model)` as in § Helper family step 6). **A rejected model** - a rule 5 mismatch (discard + relaunch), a classification "discard", or an off-ladder "set aside" → run `<interp> scripts/mix-launch.py revert <result>` before the relaunch or the next candidate launches. Without `--split` it reverses the applied diff: `reverted` → append `mix_reverted` to `scope.json`. With `--split` it returns `nothing-applied`: nothing to revert, apply no group. Then delete the result folder (`revert` already cleared the markers - no `forget`). This is a model fallback, not an attempt (like `tree-changed-during-run`). A writer's output is never set aside: a reverted patch can't be re-applied through the launcher and goes stale as the tree moves on, so it is never the § Access fallback step-5 result (step 5 makes its own one launch). `revert-conflict` or `lock-timeout` on this revert → never relaunch on top of it: the cluster is `blocked` with a blocker report, and the keep/discard question is asked once (`references/commit-and-handoff.md` § Re-entry & resume; autonomous mode keeps the changes and stops). **A valid classification** → with `--split`, the orchestrator now applies `test`, observes red, applies `fix`, observes green, recording each group's marker as it lands (`references/proof-of-fix.md` § The dynamic red→green tier). Then `report.md` is the fix agent's report.
   - **`report.md` starts with `diagnosis-disputed`** → the § Attempt cap dispute path, unchanged. Revert anything applied first.
   - **`contained-violation`** (`out_of_scope` names the paths) → nothing applied; treat it as `diagnosis-disputed` with the reason *"the fix needed <paths>, which the diagnosis didn't name"* - it consumes the attempt and the next diagnose agent sees it.
   - **`apply-conflict`**, **`lock-timeout`**, or **`tree-changed-during-run`** twice in a row (once → re-launch, not an attempt) → the cluster is `blocked`: blocker report, notify, move on. Nothing was applied.
   - **`interrupted`** → the user stopped it. If `applied` is non-empty, record its marker(s) in `scope.json` at once (`references/commit-and-handoff.md` § Re-entry & resume - an apply was cut short; `revert` reconciles it on resume), then stop the run.
   - `not_accessible: true` → the next candidate per § Access fallback. Any other status → the fix agent runs on base, in-session (step 4b), recorded `<id> (fallback from <family>: <reason>)`.
3. **Every revert of an external fix** - `regressed`, a retry, a `/skip-cluster`, the attempt cap, a rejected reported model (step 2) - is `<interp> scripts/mix-launch.py revert <result>`: it reverses only the groups it applied, last first, and clears their markers. Append the revert to `scope.json`. Attempt 2 is still a fresh diagnose agent plus a fresh fix agent, launched from the reverted state.
4. **Keep the result folder** until the cluster is committed or reverted (`revert` needs it); after the commit run `<interp> scripts/mix-launch.py forget <result>`, then delete it, or keep a failed one and name it in `fix-summary.md`. Spend goes into the header as in § Helper family step 7.

## Attempt cap

**2 attempts per cluster, total.** An attempt is one **pair - a diagnose agent plus a fix agent**: the initial pair, plus at most one retry. No third loop.

- **`unproven` ⇒ attempt 2** = a **fresh diagnose agent** (given the failed proof's rationale and the previous diagnosis file, which it rewrites) + a fresh fix agent, then a fresh proof agent (see the failed-proof policy in `references/proof-of-fix.md`).
- **`regressed` ⇒ revert**, then attempt 2 from clean, same shape.
- **`diagnosis-disputed` consumes an attempt.** A dispute on attempt 1 ⇒ one fresh diagnose agent (given the dispute reason) rewrites the file, then a fresh fix agent runs - that is attempt 2. A dispute on attempt 2 ⇒ the cluster is `unproven`.
- **Persist the refutation:** the moment an attempt fails - an `unproven` or `regressed` proof verdict, a containment failure (handled as `regressed`, `references/containment.md`), or a `diagnosis-disputed` stop - and **before** any revert, retry or cap handling, append a line `> **Refuted:** <unproven | regressed | diagnosis-disputed> - <one-line reason>` to the diagnosis file. This applies to attempt 2 as well; it is what lets a resume detect the cap. Only the next attempt's diagnose agent removes it (its rewrite drops the line).
- **Resume after a crash:** a cluster with *any* `fix-summary.md` record (`fixed`, `skipped` or `blocked`) is closed and is not resumed. A diagnosis file whose first line is `Superseded by ...` is never reused - resume its successor clusters instead. Otherwise revert any leftover diff from the crashed attempt (an external fix's by its `scope.json` applied marker with `revert --resume` - `references/commit-and-handoff.md` § Re-entry & resume; `already-committed` closes the cluster as `fixed` instead) and take the attempt number from the file's `Attempt:` header (no file means attempt 1), then:
  - **`Refuted:` line present** - that attempt failed: run the next attempt (a fresh diagnose agent given the refutation reason and this file, which it rewrites), or, if that attempt was already 2, the cluster is at the cap (revert, blocker report, append its `blocked` record to `fix-summary.md`, notify).
  - **No `Refuted:` line** - **reuse** the file and run the fix agent as that same attempt. In collaborative mode re-present Gate 1 first (`references/execution-modes.md`), since a crash may have come before approval.
  - **No diagnosis file** - re-diagnose from scratch as attempt 1.

At the cap: revert, write `templates/blocker-report.md`, notify, move to the next cluster.
