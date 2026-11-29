# Phase execution: sequential by default, parallel only on request

## Default - sequential, one fresh agent per phase

The orchestrator (main session) spawns **one fresh sub-agent per phase**, in order. Each agent is briefed with:
- the full plan (so it has Context, Constraints, Approach),
- **its phase only** (goal, prerequisites, files, steps, acceptance),
- the **Phase Summaries** appendix so far (what prior phases produced),
- the latest next-phase hand-off,
- **the model-report line** - end the brief with it (`references/model-map.md` § Host binding).

**Model: every phase agent runs on the `stage` tier** (`stages.<max>.implement` in `references/model-map.json`, merged with any `.deep-skills/model-map.json` repo override; `--max` defaults to base's tier), resolved per `references/model-map.md` to its full model ID and **set explicitly on every launch** with the host's launch value (`references/model-map.md` § Host binding) - never a host default or a guessed alias, never a small model, including when the host's built-in agent type has its own default model. The same tier applies to phases launched in parallel under `--parallel`. The orchestrator itself runs on base, the session model.

A fresh agent per phase keeps context lean over long multi-phase runs and matches the plan's "any phase executable cold" design. The orchestrator never implements directly - it briefs, validates, commits, and hands off.

## Helper family (`--mix`) - launch-site rule

Every phase agent follows this rule. A phase agent is a **writer**: on another family it edits a temporary copy of the repo through the launcher, which applies its diff to your tree only after the containment checks. The orchestrator stays on base and always validates, commits and writes the summaries. The rules this applies live in `references/model-map.md` § Mix, § Latest entries and § Access fallback step 4b; what the host needs is in `references/host-affordances.md` § Model mix. `<interp>` is the first of `python3` / `python` / `py -3` that exists.

1. **`DEEP_MIX_CHILD` is set → mix is off.** No launcher, no vendor line, no cleanup; every phase agent launches in-session.
2. **Resolve the mix value once, at launch** (model-map.md § Mix): the flag, else the merged map's `mix.default`, else off - with that section's same-family rules. A standalone `--mix=multi` uses this skill's `implement` place in the rotation. deep-implement is not a reviewer: an unavailable family falls straight back to base. Check the family's CLI with `<interp> scripts/mix-launch.py detect --family <f>`.
3. **Mix ≠ off:** print the vendor line (model-map.md § Mix) before any phase agent launches. Then, **resume check first** (`references/commit-and-handoff.md` § Resume - it needs the result folder), then run `<interp> scripts/mix-launch.py cleanup` once.
4. **Helper family = base's family** → the in-session launch, unchanged.
5. **Build `--allow`** from the phase's **Files** list: concrete repo-relative paths, or folder prefixes ending in `/`. Expand prose yourself ("the 6 copies via `--sync`" → the six paths, and you run `--sync` after apply - step 8). A Files entry you can't expand to paths, or one inside a gitignored path (`git check-ignore`; the temp copy never holds ignored files, so such an edit can't come back) → **this phase stays on base**, with a note in the phase summary. Never guess a path.
6. **Another family** → resolve the `stage` tier in that family's list: `<interp> scripts/mix-launch.py resolve --family <f> --tier <tier> --entry <entry> [--override <repo root>/.deep-skills/model-map.json] [--for alias]`. Pass `--override` only when that file exists; pass `--snapshot <path>` in place of `--override` when deep-goal named a snapshot; pass `--for alias` for the `claude` family. A `not-accessible` result moves to the next entry (§ Access fallback); a Claude alias result is checked after the run against `resolve --floor`. Write the brief (the prompt shape below, plus: *"Edit only the files listed in the helper rules. If the phase needs a command run - a sync, codegen, formatting - do not run it: list it under a final `## Commands to run` heading in your report."*, ending with the model-report line) to a temp file, then launch `<interp> scripts/mix-launch.py run --family <f> --model <id> --mode write --cwd <repo root, or the run's worktree under --worktree> --brief <file> --allow <path>… --skill deep-implement --input <plan.md> [--input <path>…]`. The plan and every other `.deep-skills/` artifact the brief names go in by `--input` (or inline) - `.deep-skills/` is gitignored and never reaches the temp copy. Under `--parallel`, the independent phases may go as one `<interp> scripts/mix-launch.py batch --jobs <jobs.json> --parallel <n>` (`jobs.json` = an array of `run`'s options per job, `{job_id, family, model, mode, cwd, brief, allow, input?}`, in a fresh `deep-mix-batch-<uuid>/` folder in system temp); the launcher's lock serializes the applies and its expected-state check lets the writers coexist.
7. **Read the result** (the folder printed as `run`'s last stdout line, or each `result_dir` in `batch`'s JSON array) by `run.json.status`:
   - **`complete`** with `applied` non-empty → the diff is in your tree, unstaged. **Record the applied marker at once** (`references/commit-and-handoff.md` § Resume), then use `report.md` as the phase agent's Return (strip the `MODEL:` line; `reported_model` feeds the verified-ID classification, model-map.md § Host binding; Codex reports none → `<id> (pinned - codex reports no model)`). `complete` with an empty diff → a failed attempt ("no changes"), handled like a failed validation. A report naming a blocker because the phase needs a file outside its Files list → revert and write the blocker report at once (a second attempt has the same list): the plan's Files list is the gap.
   - **`contained-violation`** (the writer touched a path outside `--allow`; `out_of_scope` names them) or **`apply-conflict`** → nothing was applied: write a blocker report (`templates/blocker-report.md`) naming the paths, notify, never commit.
   - **`tree-changed-during-run`** → someone else edited your tree mid-run; nothing applied. Re-launch once (not an attempt); a second time → blocker naming `tree_changed_paths`. **`lock-timeout`** → blocker.
   - **`interrupted`** → the user stopped it: stop the run.
   - `not_accessible: true` → the next candidate per § Access fallback. Any other status (`failed`, `timed_out`, `incomplete`, `blocked-by-host-sandbox`) → re-run this phase on base, in-session (step 4b), recorded `<id> (fallback from <family>: <reason>)`.
8. **Then the orchestrator**: first, for each result whose `applied` is non-empty, runs `<interp> scripts/mix-launch.py checkpoint <result>` (it saves the phase's `--allow` paths so `revert` can undo command output; under `--parallel`, checkpoint every applied result before running any phase's commands); then runs every command under the report's `## Commands to run` (after reading each - nothing destructive, nothing outside the repo; anything else → ask, or blocker in autonomous mode); right after the commands, for each applied result, runs `<interp> scripts/mix-launch.py checkpoint --after-commands <result>` (it seals the checkpoint, so `revert` undoes only command output and keeps later edits; under `--parallel`, after *all* phases' commands); then checks `git diff` covers only the Files list, and validates (`references/validation.md`). Keep the result folder until the phase is committed or reverted (`revert` needs it); after the commit run `<interp> scripts/mix-launch.py forget <result>`, then delete it, or keep a failed one and name it in the summary.
9. **Spend.** Sum `run.json.usage` over the run's external phase agents into the summary's `External spend: <input + output tokens> (<sum of cost_usd>)`. A writer with no token counts is "not counted"; with no cost, show tokens only.

## `--parallel` - opt-in, and only when provably safe

Parallel phase execution runs **only** when the user passes `--parallel` (or types `/multi-agent`). Even then, the orchestrator must first prove the candidate phases are independent. Run phases concurrently only if **all** hold:

1. **No shared files** - the phases' file sets (from each phase's *Files* list) do not intersect.
2. **No ordering dependency** - neither phase lists the other as a prerequisite.
3. **Contract is pre-defined** - any interface they share (e.g. API request/response types) is already specified in the plan, so each agent codes to the contract without waiting on the other.

The canonical safe case: **one agent builds the frontend, another builds the backend, both coding to a shared contract.** That is desirable parallelism.

If any check fails, **do not parallelize** - fall back to sequential and state which check failed. Never auto-parallelize to "save time"; the user must ask, and the safety checks must pass.

Concurrency is bounded (a small handful, never a swarm) per the user's standing rule against needless parallel token burn. After parallel phases complete, validate each and reconcile their summaries before moving on. Under `--mix`, validate each phase after its own apply, and revert only that phase's result on a failure (its files don't overlap the others').

## Briefing a phase agent (prompt shape)

> You are implementing **one phase** of an approved plan. Plan: <path/inline>. Your phase: <phase block>. Already done: <Phase Summaries>. Implement only this phase, following the plan's Approach and Constraints. Reuse the named existing functions/utilities. Do not exceed this phase's scope. Return: files created/modified + a 3-5 line summary + any blocker. Do not commit. Then append the model-report line verbatim (`references/model-map.md` § Host binding).

The orchestrator strips that trailing `MODEL:` line from the Return before writing Phase Summaries. For an external phase agent (§ Helper family) the plan path names the `--input` copy, "Do not commit" stays, and the brief adds the edit-only and `## Commands to run` lines.

The orchestrator handles validation, commits, summaries, and hand-offs - not the phase agent.

## Construction rules for the phase agent (external shapes & tests)

Append these to the briefing whenever the phase produces a payload an **external consumer** reads, or writes a test that asserts a contract/external shape. They prevent two AI failure modes that pass typecheck and tests while the feature is broken:

- **Verify external shapes before coding to them.** Before serializing to an external consumer - a CLI/binary, third-party API, SDK, or an AI harness/model endpoint - confirm the shape it *actually accepts* against ground truth: a sibling client that already targets the same consumer, the consumer's schema/docs, or a real probe. **Never code to an assumed external payload shape.** Neither repo code nor a repo test is ground truth for what an out-of-repo consumer accepts; an in-repo green check can sit on top of a shape the consumer rejects.
- **Don't write tautological contract tests.** A test that asserts the shape you just authored - built from the same assumption as the code - passes regardless of whether the external consumer accepts it. When a test encodes an external/contract shape, validate that shape against ground truth (the same sources above), not against the code under test. If ground truth isn't reachable in this phase, say so in the summary and flag the assertion as unverified rather than letting a green test imply confirmation.
