# Commit, branch, and hand-off

## Branch policy

- **Never commit on `main` or `develop`.** If the current branch is a default branch, create a feature branch first: `feat/<plan-slug>` (derive the slug from the plan filename).
- `--worktree` → create an isolated worktree (see *Worktree mode* below).
- Default (no `--worktree`) → work in the current branch (branching first only if on a default branch). This is "current branch," not a worktree.

## Worktree mode (`--worktree`)

**Creating the worktree** - two paths, both fully supported:

- **Native (preferred when the host has one):** a project- or host-provided worktree command (e.g. a `/create_worktree <branch>` command that also handles ports, install, and `.env`). Use it whenever it exists.
- **Plain-git fallback (any host):** `git worktree add ../<repo>-<plan-slug> -b feat/<plan-slug>` from the repo root, then run the project's discovered install step (`references/validation.md`) in the new tree so validation can run there.

A missing native command never blocks the mode; degrade to plain git (see `references/host-affordances.md`).

**Under `--mix`:** an external phase agent's `--cwd` is the run's worktree, so the launcher cuts its temp copy from the worktree and its fingerprint, lock and live-runs record (`deep-mix-runs.json` in the git common dir) apply to that worktree.

**Worktree documentation rule:** when working in a worktree, **code changes stay in the worktree**, but **plan/Phase-Summary/hand-off updates go to the source branch root** - the worktree's plan and `.deep-skills/` copies are ephemeral and lost on removal.

**Removal - ask first, always.** When the run completes (or is abandoned), *offer* removal - never remove silently: the host's removal command where it has one, else `git worktree remove <path>` (then `git worktree prune`). Never remove a worktree holding uncommitted work or an unmerged branch without explicit confirmation.

## Commits

- **Autonomous:** after a phase passes validation, commit a checkpoint. Only ever commit green code.
- **Collaborative:** commit only when the user asks.
- **Message:** conventional `type(scope): <phase title>` (`feat`/`fix`/`refactor`/`doc`/`chore`), matching repo history. End every commit message with the host-aware attribution trailer (`Co-Authored-By: <agent-name> <email>` - per-host defaults in `references/host-affordances.md`; on Claude Code, `Co-Authored-By: Claude <noreply@anthropic.com>`):

  ```
  Co-Authored-By: Claude <noreply@anthropic.com>
  ```
- Never `git push` or force-push unless the user explicitly asks.

## Phase Summaries (the durable record)

After each phase, append to the plan's **Phase Summaries** appendix:
- phase title + status (done / blocked),
- files created/modified,
- validation verdict (and, on the phase that runs it, the `Empirical check:` line - `references/validation.md`),
- notable decisions,
- anything the next phase needs.

## Implementation summary (`03-Implementation/summary.md`)

At run completion (and incrementally if useful), write a work summary to `.deep-skills/<effort>/03-Implementation/summary.md` (see `references/artifact-structure.md`):
- a header line `Base: <session model id> · Max: <smartest | smarter | smart> · Helpers on: <family> (<which phases>) · Models: phase agents <model id> · External spend: <tokens> (<usd>)` - `Helpers on` and `External spend` only when mix ≠ off (`references/model-map.md` § Mix; spend = the summed launcher `run.json.usage`, `not counted` for helpers with no token counts); an external phase agent is recorded `<id> via <cli>` with its record notes (`(latest:<line>)`, `(pinned - codex reports no model)`); note any access fallback as `<id> (fallback from <id>)` or `<id> (fallback from <family>: <reason>)`, naming the phase it happened in,
- what was built, at the effort level (the per-phase detail stays in the plan's Phase Summaries - this does not replace them),
- the plan's acceptance/validation criteria **checked off** (or your own checklist if the plan lacks them),
- the **Empirical check** result, copied from the Phase Summary that recorded it (`verified - <observation>` | `unverified - <reason>` | `none - <reason>`),
- **Going live** - the plan's **Activation** section carried forward verbatim: after the user merges, these are the go-live steps and the prove-it-live check to run. This skill never merges or performs them; omit when the plan has no Activation section,
- open deferreds / known gaps.

Create `00-Manifest/manifest.md` if absent and update the Implementation stage's status line. When working in a worktree, this artifact follows the worktree documentation rule above: it goes to the **source branch root**.

## Next-phase hand-off

Write a slim hand-off (`templates/phase-handoff.md`) so a fresh agent can resume cold. Keep it in the plan doc - the plan is the single portable resume point. If the host project has its own hand-off convention (documented in its CLAUDE.md), you may **also** write a record there, but the plan copy is always written.

## Resume

To resume an interrupted run: read the plan's Phase Summaries appendix, find the first phase not marked done, and continue from there. The plan is the source of truth - no conversation memory required.

### Resume record for external writers (`--mix`)

The launcher applies an external phase agent's diff to your tree **before** validation and commit, so a crash in between leaves an applied, uncommitted diff. Its **applied marker** is the resume record:

- **Write it right after the apply**, before validation: one line under the hand-off for the phase now running (`templates/phase-handoff.md`, `Mix applied`), copied from `run.json.applied` - `<run_id> · result <result folder> · patch <patch_sha256>`. On an attempt-2 apply, replace the line.
- **Clear it** when the phase is reverted (`mix-launch.py revert`) or when the phase's summary is appended (committed, or accepted uncommitted in collaborative mode). Then run `<interp> scripts/mix-launch.py forget <result folder>` (it drops the launcher's own marker, so `revert` can't undo committed work) and delete the result folder.
- **On resume** (before the launch-time `cleanup`, `references/phase-execution.md` § Helper family step 3): if the first unfinished phase's hand-off still holds a `Mix applied` line, run `<interp> scripts/mix-launch.py revert --resume <result folder>`. It restores the checkpoint (when one was taken), then reverses that patch, after `git apply -R --check` confirms the tree still holds it. A path that changed after the commands ran (or, with no post-command record, after the checkpoint) is kept, and revert returns `revert-conflict` with `diverged` (handled below). `reverted` → clear the line and re-run the phase from its starting state. `already-committed` → the phase was committed before the crash (the launcher touched nothing and dropped its markers): clear the `Mix applied` line, append the phase summary (from the result's `report.md` plus `git log <head_at_apply>..HEAD`), write the next hand-off, delete the result folder, and continue at the next phase - never re-run it.
- **Anything else uncommitted** - the revert reports `revert-conflict`, the result folder is gone (`cleanup` keeps a folder whose change is still applied and uncommitted, so it was deleted another way), or the tree is dirty with no `Mix applied` line - ask once: *"Your tree has uncommitted changes from an interrupted run - keep them or discard them?"* Autonomous mode: keep them and stop with a blocker report. Never discard without that answer.
