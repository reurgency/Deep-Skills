<!-- GENERATED - do not hand-edit; regenerate overwrites. Source: deep-docs. -->
<!-- tier-1 subsystem card: loaded on touch. One per boundary. Every claim carries a path:line (symbol) anchor. -->

# deep-implement

> **Load when:** editing or invoking /deep-implement, including phase execution, mixed-model writers, validation, and hand-off · **~tokens:** ~2k est
> **Deep ref:** [references/deep-implement.md](../references/deep-implement.md)

## Purpose

Orchestrates a finished plan phase by phase: fresh phase agents implement, while the orchestrator validates, drives fixes, commits or gates, and hands off. - `plugins/deep-skills/skills/deep-implement/SKILL.md:7 (# DeepImplement)`

## Entry points

- `/deep-implement` accepts a plan path and natural-language equivalents of flags for mode, worktree, parallelism, model level, and `--mix=<claude|gpt|grok|multi|off>`. - `plugins/deep-skills/skills/deep-implement/SKILL.md:34 (## Inputs & flags)`
- Plan resolution is explicit path, context, then the latest `.deep-skills/*/01-Plan/plan.md`; read its Phase Summaries and Deferreds. Ask for mode when omitted on a multi-phase plan. - `plugins/deep-skills/skills/deep-implement/SKILL.md:34 (## Inputs & flags)`
- Load active directive cards before work and treat their instructions as requirements. - `plugins/deep-skills/skills/deep-implement/SKILL.md:13 (## Directive cards (Deep-Learn))`

## Key records

- The plan and its Phase Summaries are the durable state; a hand-off in the plan lets the next agent resume cold. - `plugins/deep-skills/skills/deep-implement/SKILL.md:45 (## Reuse, don't reinvent)`; `plugins/deep-skills/skills/deep-implement/references/commit-and-handoff.md:54 (## Next-phase hand-off)`
- A mixed writer's uncommitted apply has a `Mix applied` hand-off marker containing its run ID, result folder, and patch hash. - `plugins/deep-skills/skills/deep-implement/templates/phase-handoff.md:3 (### Hand-off → Phase <N+1>: <next phase title>)`
- The implementation summary records model IDs and fallbacks; with mix enabled it also records helper families and external spend. - `plugins/deep-skills/skills/deep-implement/references/commit-and-handoff.md:44 (## Implementation summary (\`03-Implementation/summary.md\`))`

## Invariants

- Build only the plan's scope; surface gaps. Never commit on `main` or `develop`, or commit failing code. Resolve the implement-stage model explicitly for each phase agent. - `plugins/deep-skills/skills/deep-implement/SKILL.md:85 (## Guardrails)`
- Parallel execution requires an explicit request, disjoint files, no ordering dependency, and a predefined shared contract. - `plugins/deep-skills/skills/deep-implement/references/phase-execution.md:35 (## \`--parallel\` - opt-in, and only when provably safe)`
- Mixed-family writers edit a temporary copy within the phase Files list; the base orchestrator runs commands, validates, commits, and writes summaries. Unexpandable or ignored Files entries keep that phase on base. - `plugins/deep-skills/skills/deep-implement/references/phase-execution.md:16 (## Helper family (\`--mix\`) - launch-site rule)`
- Discover host checks without reading `.env` or secrets; block on new failures in changed files or their imports. - `plugins/deep-skills/skills/deep-implement/references/validation.md:1 (# Validation)`; `plugins/deep-skills/skills/deep-implement/references/validation.md:5 (## Host-command discovery)`
- Fix attempts are capped at two; persistent failure stops the run with a blocker and notification. - `plugins/deep-skills/skills/deep-implement/SKILL.md:72 (### 5. Fix loop (bounded))`
- Worktree code stays in the worktree; plan and summary updates go to the source branch root. Ask before worktree removal, and never push unless requested. - `plugins/deep-skills/skills/deep-implement/references/commit-and-handoff.md:9 (## Worktree mode (\`--worktree\`))`; `plugins/deep-skills/skills/deep-implement/references/commit-and-handoff.md:24 (## Commits)`

## Data-flow summary

- Resolve plan and mode → brief a fresh phase agent → validate targeted and combined checks → fix or block → commit in autonomous mode or gate in collaborative mode → append summary and hand-off. - `plugins/deep-skills/skills/deep-implement/SKILL.md:56 (### 1. Load & assess)`; `plugins/deep-skills/skills/deep-implement/SKILL.md:62 (### 3. Execute phases)`; `plugins/deep-skills/skills/deep-implement/SKILL.md:69 (### 4. Validate each phase)`; `plugins/deep-skills/skills/deep-implement/SKILL.md:75 (### 6. Commit / gate (mode-dependent))`; `plugins/deep-skills/skills/deep-implement/SKILL.md:79 (### 7. Summarize & hand off)`
- For mixed writers: resolve and launch → record the applied marker at once (also when an interrupted run left `applied` non-empty) → classify the reported model (any rejection reverts) → checkpoint, run requested commands, seal the checkpoint → validate → commit or revert. On resume, before launcher cleanup, `revert --resume` the marked result: `reverted` re-runs the phase; `already-committed` rebuilds the phase summary and hand-off and continues at the next phase. - `plugins/deep-skills/skills/deep-implement/references/phase-execution.md:16 (## Helper family (\`--mix\`) - launch-site rule)`; `plugins/deep-skills/skills/deep-implement/references/commit-and-handoff.md:62 (### Resume record for external writers (\`--mix\`))`

## Anchors

| Claim | Anchor |
|---|---|
| purpose | `plugins/deep-skills/skills/deep-implement/SKILL.md:7 (# DeepImplement)` |
| inputs and flags | `plugins/deep-skills/skills/deep-implement/SKILL.md:34 (## Inputs & flags)` |
| directives | `plugins/deep-skills/skills/deep-implement/SKILL.md:13 (## Directive cards (Deep-Learn))` |
| state | `plugins/deep-skills/skills/deep-implement/SKILL.md:45 (## Reuse, don't reinvent)` |
| hand-off | `plugins/deep-skills/skills/deep-implement/references/commit-and-handoff.md:54 (## Next-phase hand-off)` |
| applied marker | `plugins/deep-skills/skills/deep-implement/templates/phase-handoff.md:3 (### Hand-off → Phase <N+1>: <next phase title>)` |
| summary | `plugins/deep-skills/skills/deep-implement/references/commit-and-handoff.md:44 (## Implementation summary (\`03-Implementation/summary.md\`))` |
| guardrails | `plugins/deep-skills/skills/deep-implement/SKILL.md:85 (## Guardrails)` |
| parallel | `plugins/deep-skills/skills/deep-implement/references/phase-execution.md:35 (## \`--parallel\` - opt-in, and only when provably safe)` |
| mixed writers | `plugins/deep-skills/skills/deep-implement/references/phase-execution.md:16 (## Helper family (\`--mix\`) - launch-site rule)` |
| validation scope | `plugins/deep-skills/skills/deep-implement/references/validation.md:1 (# Validation)` |
| discovery | `plugins/deep-skills/skills/deep-implement/references/validation.md:5 (## Host-command discovery)` |
| fix cap | `plugins/deep-skills/skills/deep-implement/SKILL.md:72 (### 5. Fix loop (bounded))` |
| worktree | `plugins/deep-skills/skills/deep-implement/references/commit-and-handoff.md:9 (## Worktree mode (\`--worktree\`))` |
| commits | `plugins/deep-skills/skills/deep-implement/references/commit-and-handoff.md:24 (## Commits)` |
| assess | `plugins/deep-skills/skills/deep-implement/SKILL.md:56 (### 1. Load & assess)` |
| phase loop | `plugins/deep-skills/skills/deep-implement/SKILL.md:62 (### 3. Execute phases)` |
| validate | `plugins/deep-skills/skills/deep-implement/SKILL.md:69 (### 4. Validate each phase)` |
| gate | `plugins/deep-skills/skills/deep-implement/SKILL.md:75 (### 6. Commit / gate (mode-dependent))` |
| summarize | `plugins/deep-skills/skills/deep-implement/SKILL.md:79 (### 7. Summarize & hand off)` |
| mixed resume | `plugins/deep-skills/skills/deep-implement/references/commit-and-handoff.md:62 (### Resume record for external writers (\`--mix\`))` |
