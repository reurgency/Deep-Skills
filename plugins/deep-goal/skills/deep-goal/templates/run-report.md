<!-- deep-goal final run report - a FILL-IN template, written by the CONDUCTOR ONLY to
     `.deep-skills/<effort>/00-Manifest/run-report.md` at run completion, and delivered whole as the
     closing message (references/resume-and-report.md § 2 - the completion sequence and the
     per-section sources of truth). Assemble from artifacts only: pipeline.md, plan.md (§ Assumptions,
     § Rejected approaches, § Activation), 03-Implementation/summary.md, findings.json, and the code
     tree - never from subagent narratives. Core skills treat this file
     as opaque (artifact-structure.md § Add-on extensions). Dates in absolute form (YYYY-MM-DD).
     Sections marked "omit when…" are dropped, not left as empty shells. -->

# Run report - <effort-name>

> **Goal:** <one-line goal as invoked>
> **Rigor:** `<level>` (source: <shipped templates/rigor-map.json | repo override .deep-skills/rigor-map.json>) · **Outcome:** <complete - N/N dispatches | complete with CONTINUE blockers - N/N dispatches>
> **Max:** `<tier>` (source: <flag | asked | default>) · **Base:** `<model-id>`< (resumed on `<model-id>` - inline stages after the resume ran there)>
> **Mix:** `<off | claude | gpt | grok | multi>` (source: <flag | override | off>)< · helpers on <Family>: <stages> - their code and diffs went to <Vendor>>
> **State:** [pipeline.md](pipeline.md) · [manifest.md](manifest.md)

## Stages run

One row per dispatch record, in run order (loop rounds included). Commits are read from the code tree - branch `<branch>`<, in worktree `<path>` on `--worktree` runs> - and attributed per stage from the stage's own artifacts; `-` = the stage commits nothing.

| # | Stage | Status | Artifact | Commits | Spend (est) |
|---|---|---|---|---|---|
| 1 | plan | <complete \| complete (adopted)> | [plan.md](../01-Plan/plan.md) | - | ~<N>k \| 0 (adopted) |
| 2 | <stage> | <status> | [<artifact>](<canonical path>) | <shas \| -> | ~<N>k |

## Empirical check

**Result:** <verified - <observation> | unverified - <reason> | none - <reason> | not recorded> - the plan's Empirical check as the implement stage ran it ([`03-Implementation/summary.md`](../03-Implementation/summary.md)). *Unverified* means it could not run in this environment - nothing proved the core claim against reality yet.

## Assumptions (from the plan - verbatim)

Every decision the autonomous planner made **alone**, reproduced verbatim from [`01-Plan/plan.md` § Assumptions](../01-Plan/plan.md) - the unattended run's audit trail (this report is the ledger's canonical reader). Read each row: this is what nobody was asked.

<!-- interactive-planning runs replace the table with: "None - planning was interactive at this
     rigor; these calls were the user's." An adopted plan (--from-plan) with no Assumptions
     section: "None - the plan was adopted from an existing deep-plan session; its calls were
     the user's." -->

| # | Question | Chosen answer | Why |
|---|---|---|---|
| 1 | <verbatim from the plan> | <verbatim> | <verbatim> |

## Rejected approaches (from the plan - verbatim)  <!-- omit when the plan has none -->

Alternatives the plan weighed and did not take, reproduced verbatim from [`01-Plan/plan.md` § Rejected approaches](../01-Plan/plan.md).

- **What:** <verbatim>
  **Why rejected:** <verbatim>
  **Reconsider if:** <verbatim>

## Findings not fixed

**Auto-deferred** - every finding auto-triage deferred below this run's threshold (`--auto-accept-min=<N>`). Source of truth: `findings.json` `status: deferred` (the plan's Deferreds ledger is display-only). Deferred is *not* rejected - each awaits a human call.

| Finding | Severity | Summary |
|---|---|---|
| CR-<NNN> | <n> (<tier>) | <one line> |

**Still open - never triaged** - findings the run ended with in status `open` (e.g. a final re-review's fresh findings at re-review-cap 1). <None. | table below>

| Finding | Severity | Summary |
|---|---|---|
| CR-<NNN> | <n> (<tier>) | <one line> |

## Blockers

Every blocker any stage reported - HALT and CONTINUE alike - reproduced from pipeline.md, each with its report path. <None.>

| Stage | Policy | Report | Note |
|---|---|---|---|
| <stage> | <HALT \| CONTINUE> | <report path> | <one line> |

## Review loop  <!-- omit when the level ran no code review -->

The loop's ledger, from pipeline.md (snapshots stay there - plumbing, not outcome).

| Round | Fresh CR ids | Non-`fixed` | Certificate | Decision |
|---|---|---|---|---|
| 1 | CR-001..CR-<NNN> | <N> | <PASS \| FAIL> | <decision> |

## Spend - uncalibrated estimates

Heuristic bands per `rigor-levels.md` § Cost bands, refined by observed usage where the host surfaced it - **estimates, never measurements**. The **Model** column is the model each stage lead **actually ran on** (pipeline.md's Stage list after dispatch - `references/conductor.md` § 3), with its level - always your session's family. **Helper family / Helper model** are what the stage's helpers actually ran on, copied from its own report header (`-` / `base` when they stayed on your family); every helper is listed in that stage's own report header.

| Stage | Model (actually ran) | Helper family | Helper model | Spend (est) |
|---|---|---|---|---|
| <stage> | <tier: model-id[ (fallback from model-id)] \| your session: model-id (inline) \| adopted - not run> | <Family[ (fallback from family: reason)] \| base \| -> | <tier: model-id via cli[ (latest:line)][ (pinned - codex reports no model)] \| -> | ~<N>k[ + external <tokens>k (<usd>) \| + external not counted][ + prior attempt (no-go) <its spend>] |
| **Total** | | | | **~<N>k tokens**< (incl. external <tokens>k; <usd> displayed, not summed)> |

<!-- Mix notes (omit when mix was off), one plain line each, from mix_resolved.notes and the
     records' Notes: every mix fallback ("Code review's helpers ran on Claude - Codex wasn't logged
     in."), every reviews-rule note ("Code review ran on Claude, the same family that implemented -
     Grok wasn't available."), and every "external not counted" stage (its tool reported no token
     counts, so the total is low). -->

<!-- If any stage ran on a fallback model, say so plainly here, e.g. "smartest ran on Fable 5
     (claude-fable-5) - no Fable 5.2 access this run." A degraded run is the user's best, but it is
     never presented as equal to a full-access run (references/model-map.md § Access fallback). -->

<!-- --budget runs append: ceiling ~<band>; Budget events reproduced from pipeline.md. -->

## Going live  <!-- omit when the plan has no Activation section -->

Merged is not live. After you merge, these steps make the change live, and the prove-it-live check confirms it - reproduced verbatim from [`01-Plan/plan.md` § Activation](../01-Plan/plan.md). The conductor never merges or performs them.

<verbatim Activation section from the plan>

## Worktree  <!-- omit when no --worktree; REQUIRED whenever one was created -->

All code work for this run lives in **`<absolute path>`** on branch **`deep-goal/<effort>`** - nothing has touched your checkout. To land it:

1. Review: `git log <base-branch>..deep-goal/<effort>` (and diff at leisure).
2. Merge: `git merge deep-goal/<effort>` from `<base-branch>` - or push the branch and open a PR.
3. Go live: follow **Going live** above and run its prove-it-live check.
4. Clean up: `git worktree remove <absolute path>` (the conductor never deletes it for you).
