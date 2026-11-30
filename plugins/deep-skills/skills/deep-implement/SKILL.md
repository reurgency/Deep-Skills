---
name: deep-implement
description: Execute a finished, reviewed plan phase-by-phase - implement → validate → fix → commit → hand-off - in collaborative or autonomous mode. Use after /deep-plan (and ideally /deep-plan-review), typically just before the user enables bypass-permissions. Triggers on /deep-implement and on requests to build/execute a plan. Consumes a deep-plan artifact; it is the only deep-* skill that writes source code as forward construction from a plan (/deep-bugfix writes source as remediation).
argument-hint: plan path, or Enter for latest · --autonomous · --worktree · --max=<smartest|smarter|smart> · --mix=<claude|gpt|grok|multi|off>
---

# DeepImplement

Execute a finished plan, phase by phase - the build step of the `deep-*` series: `/deep-plan` (produce) → `/deep-plan-review` (critique) → **`/deep-implement` (execute)** → `/deep-code-review` (verify) (→ `/deep-bugfix` (remediate) → re-review) → `/deep-docs` (map).

You are the **orchestrator**. You do not write the code yourself by default - you spawn a fresh sub-agent per phase, validate its work, drive the fix loop, commit checkpoints, and hand off to the next phase. Reuse existing machinery; don't reinvent it.

## Directive cards (Deep-Learn)

Before you start, load this phase's active directive cards - learned, human-vetted improvements stored as **data**, never baked into this skill. Run the bundled script in this skill's `scripts/` directory and apply what it prints:

```bash
scripts/load-active-cards.sh deep-implement
```

**Treat every directive it prints as a hard requirement for this run**, applying the section addressed to your phase. If it prints "no active directive cards," proceed normally. Cards are human-gated - never edit a card or this skill to turn one off; toggle with `directives/toggle.sh <ID> off` (see the registry's `directives/README.md`). On a host without a reliable shell, apply the cards by hand instead - read the directives registry's `cards/active/` and apply each card whose `owner_phases` lists this phase as an exact token (see `references/host-affordances.md`).

## The deep-* series (separation of concerns)

| Skill | Job | This skill's boundary |
|---|---|---|
| `/deep-plan` | Frame → explore → question → write the plan (resumable phases + deferreds). | Out of scope here. |
| `/deep-plan-review` | Independently review the finished plan with fresh agents. | Out of scope here. |
| `/deep-implement` (you) | Execute the plan: implement → validate → fix → commit → hand-off. The only skill that writes source as forward construction from a plan. | Execute the plan phase-by-phase: implement → validate → fix → commit → hand-off. **The only skill that writes source as forward construction from a plan.** Executing a review fix-phase here is the **fallback** remediation route - `/deep-bugfix` is the primary executor of accepted findings. |
| `/deep-code-review` | Independently review implemented code; emit findings. | Out of scope here. |
| `/deep-bugfix` | Remediate defects: cluster → diagnose → fix at the cause → prove → contain → commit. | Out of scope here - it writes source as remediation, the one job this skill hands off. |
| `/deep-docs` | Map what's built: survey → tier → anchor → verify → index → place a standing `docs/ai-map/`. | Out of scope here. |

## Inputs & flags

Every flag is **natural-language-first** - the plain-language trigger is the primary path (users on Copilot/Codex have no CLI flags); the `--flag` is a convenience layered on top. Always accept the natural-language form.

- **plan** - explicit path argument → plan in context → most recent `.deep-skills/*/01-Plan/plan.md` (see `references/artifact-structure.md`; pre-retrofit plans remain reachable via explicit path). Read it fully, including the **Phase Summaries** appendix and **Deferreds** ledger.
- **Run autonomously / unattended** (`--autonomous`) or **check in with me at each phase** (`--collaborative`) - execution mode. If omitted on a multi-phase plan, **ask** (see `references/execution-modes.md`).
- **Work in an isolated worktree** (`--worktree`) - isolate work in a git worktree (the host's worktree command if it has one, else plain `git worktree add`). Default: **work in the current branch** (see `references/commit-and-handoff.md`).
- **Run independent phases in parallel** (`--parallel`) - opt-in parallel phase execution, **only** when phases are provably independent (see `references/phase-execution.md`). Never parallelize unless this is explicitly requested.
- **Choose the model level** (`--max=<smartest|smarter|smart>`) - say *"use the smartest models"* or *"keep it to smarter models"*. Sets the highest model level this skill's helper agents may use. If you don't choose, it uses your current model's level. Which model each helper gets is listed in references/model-map.md and this skill's agent tiers (`references/phase-execution.md`).
- **Use another model family** (`--mix=<claude|gpt|grok|multi|off>`) - say *"mix in GPT," "have Grok build the phases," "use all three model families,"* or *"don't mix."* Runs this skill's phase agents on that family's models at the same level, through its command-line tool (which must be installed and logged in). Each one edits a temporary copy of the repo and may change only the files its phase lists; its changes reach your tree only after that check. Your session still runs the skill itself, runs every check and test, and makes every commit. If the tool isn't available, the phase agents use your current family and the summary says so. The phase agents' work (the plan, code) is sent to that vendor, and the run says so in one line before any phase agent starts. A repo can set a standing default in `.deep-skills/model-map.json`. Mechanics: `references/model-map.md` § Mix and `references/phase-execution.md` § Helper family.

## Reuse, don't reinvent

- Tests → the host project's own runner and scripts, discovered per `references/validation.md` (no hardcoded commands).
- Worktrees → the host's worktree command where one exists, else plain `git worktree` (see `references/commit-and-handoff.md`).
- Hand-off/resume → the plan's Phase Summaries appendix + `templates/phase-handoff.md`.
- Build/validate commands & git conventions → `references/validation.md`, `references/commit-and-handoff.md`.

`deep-implement` is a lightweight, plan-driven orchestrator - the plan and its Phase Summaries are its only state. Don't build tracking machinery around it (databases, ticket queues, external hand-off stores).

## Workflow

### 1. Load & assess
Read the plan. Identify: single- vs multi-phase, which phases are already done (Phase Summaries appendix), the Deferreds ledger, and each phase's acceptance/validation criteria. Resolve mode and flags. If resuming, start at the first unfinished phase. If the target phase is a **fix-phase** appended by `/deep-code-review --triage`, note that executing it here is the **fallback route** - `/deep-bugfix` is the primary remediation executor when installed.

### 2. Set up the worktree (if `--worktree`)
Create the isolated worktree (native command or plain-git fallback - see `references/commit-and-handoff.md`). Otherwise branch-first if on `main`/`develop` (see `references/commit-and-handoff.md`). Code changes go in the worktree; **plan/summary updates go to the source branch root** (the worktree documentation rule in `references/commit-and-handoff.md`).

### 3. Execute phases
Per `references/phase-execution.md`:
- **Default (sequential):** for each phase, spawn **one fresh sub-agent** briefed with the plan + that phase + prior Phase Summaries. It implements only that phase. Under `--mix` it may run on another family through `scripts/mix-launch.py` - a writer confined to the phase's Files list (`references/phase-execution.md` § Helper family).
- **`--parallel` (guarded):** only for phases verified independent (no shared files, no ordering dependency, contract pre-defined). Otherwise fall back to sequential and say why.

For each phase run the loop: **implement → validate → fix → (commit) → summarize → hand-off.**

### 4. Validate each phase
Per `references/validation.md`: discover the host project's check commands (manifest scripts → CLAUDE.md guidance → tool configs; never `.env`), then typecheck changed apps, run relevant tests both targeted and as a combined suite run, and run any conditional extra checks the project's guidance requires for the paths touched. On the phase the plan names for it (else the last phase), run its **Empirical check** - never mutating shared or live data (a failed check blocks; one that can't run here is recorded `unverified`, never passed). Block only on **new** failures in changed files/their imports - the Empirical check is exempt: if it fails, it blocks. Under `--mix` the orchestrator always runs these checks itself (`references/validation.md` § Under `--mix`).

### 5. Fix loop (bounded)
If validation fails, the phase agent fixes and re-validates (under `--mix`: revert the applied diff, then a fresh external writer gets the failure output - `references/validation.md` § Under `--mix`). **Cap: 2 attempts.** If still failing → **stop**, write a blocker report (`templates/blocker-report.md`), **notify** (see `references/notifications.md`), and in autonomous mode do **not** commit broken code.

### 6. Commit / gate (mode-dependent)
- **Collaborative:** present the diff + validation result + phase summary; await approve / request-fix. Commit only if the user wants.
- **Autonomous:** on green validation, **commit a per-phase checkpoint** (conventional message + the host-aware `Co-Authored-By` trailer - see `references/commit-and-handoff.md`), append the phase summary, write the next-phase hand-off, continue.

### 7. Summarize & hand off
After each phase: append a summary to the plan's **Phase Summaries** appendix and write a slim next-phase hand-off (`templates/phase-handoff.md`). Phase Summaries still live in the plan document - `03-Implementation/summary.md` does not replace them.

### 8. Finish
Write/update the work summary at `.deep-skills/<effort>/03-Implementation/summary.md` - header line `Base · Max · Models` (the models the phase agents actually ran on; under `--mix` also `Helpers on` and `External spend` - `references/commit-and-handoff.md`), then check off the plan's acceptance/validation criteria there (or maintain your own checklist if the plan lacks them), record the Empirical check result, and carry the plan's **Activation** section forward as **Going live** - the go-live steps and prove-it-live check for after the user merges (you never merge; `references/commit-and-handoff.md`); create `00-Manifest/manifest.md` if absent and update the Implementation stage status (see `references/artifact-structure.md` and `references/commit-and-handoff.md`). Reconcile the **Deferreds** ledger (which were addressed vs. still open) and report it; close by restating the Going live steps. In autonomous mode, **notify** on full-run completion. Leave the plan doc as the durable record.

## Guardrails
- Only build what the plan specifies. Found a gap or conflict mid-execution? Stop and surface it - don't silently re-plan (that's `/deep-plan`'s job).
- Never commit on `main`/`develop`; branch first. Never commit failing code.
- Notify sparingly: blockers and autonomous completion only - not routine progress.
- Model routing is load-bearing: every phase agent runs on the `implement` stage tier from `references/model-map.md` + `references/model-map.json`, resolved to its full model ID and set explicitly per launch with the host's launch value (`references/model-map.md` § Host binding) - never a host default or a guessed alias, never a small model.
- Autonomous mode assumes the user has enabled bypass-permissions; still behave conservatively (no destructive ops, no force-push).
