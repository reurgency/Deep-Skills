<!-- GENERATED - do not hand-edit; regenerate overwrites. Source: deep-docs. -->
<!-- tier-1 subsystem card: loaded on touch. One per boundary. Every claim carries a path:line (symbol) anchor. -->

# deep-goal (conductor skill)

> **Load when:** changing deep-goal launch, rigor, model mixing, dispatch, advance tests, review loops, resume, or reporting · **~tokens:** ~2.3k est
> **Deep ref:** [references/deep-goal.md](../references/deep-goal.md)

## Purpose

Deep-goal walks a data-defined pipeline, runs interactive planning inline, dispatches autonomous stages one at a time, and verifies artifacts before advancing. The six core skills do the substantive work; coupling is one-way and artifacts carry information between stages. - `plugins/deep-goal/skills/deep-goal/SKILL.md:7 (# DeepGoal)`

## Entry points

- `/deep-goal` accepts a goal and `--rigor`, `--max`, `--mix`, `--from-plan`, `--dry-run`, `--budget`, `--gate`, and `--worktree`; natural-language forms are supported. - `plugins/deep-goal/skills/deep-goal/SKILL.md:50 (## Inputs & flags)`
- Launch checks re-entry first. Dry-run resolves and previews the pipeline without writing, dispatching, or requiring the version handshake. - `plugins/deep-goal/skills/deep-goal/references/conductor.md:10 (## 1. Launch sequence)`, `plugins/deep-goal/skills/deep-goal/SKILL.md:75 (### \`--dry-run\` - preview, then stop)`
- Active directive cards are loaded at startup. - `plugins/deep-goal/skills/deep-goal/SKILL.md:13 (## Directive cards (Deep-Learn))`

## Key types

- `templates/rigor-map.json` supplies the stage roster, levels, options, and re-review caps; a repository override merges at level granularity and is validated at launch. - `plugins/deep-goal/skills/deep-goal/SKILL.md:64 (## Rigor resolution (config-as-data))`
- `00-Manifest/pipeline.md` holds the resolved run state, artifact baseline, dispatch records, blockers, loop ledger, and spend. - `plugins/deep-goal/skills/deep-goal/templates/pipeline.md:41 (## Artifact baseline (recorded at launch))`, `plugins/deep-goal/skills/deep-goal/templates/pipeline.md:55 (## Dispatch records)`
- `00-Manifest/model-map.resolved.json` freezes concrete model ladders and `mix_resolved`; stage briefings pass its absolute path to each skill. - `plugins/deep-goal/skills/deep-goal/references/conductor.md:10 (## 1. Launch sequence)`, `plugins/deep-goal/skills/deep-goal/templates/stage-briefing.md:38 (You are running **one stage** of an autonomous deep-* pipeline (conducted by deep-goal). Your entire job is one skill invocation:)`
- `run-report.md` is the conductor’s completion artifact, assembled from run artifacts and delivered to the user. - `plugins/deep-goal/skills/deep-goal/references/resume-and-report.md:91 (### 2.1 When and how - the completion sequence)`

## Invariants

- A dispatch is marked in-flight before launch; only one stage is in flight. Advance tests use canonical artifacts and the launch baseline, rather than stage narratives. - `plugins/deep-goal/skills/deep-goal/templates/pipeline.md:55 (## Dispatch records)`, `plugins/deep-goal/skills/deep-goal/references/conductor.md:198 (## 4. The advance test)`
- Stage leads remain in the session’s model family. `--mix` selects helper families; fixed phase slots do not shift when a rigor skips a stage. - `plugins/deep-goal/skills/deep-goal/SKILL.md:50 (## Inputs & flags)`, `plugins/deep-goal/skills/deep-goal/references/rigor-levels.md:7 (## What a level encodes)`
- Every stage invocation ends with its explicit frozen `--mix` value and `--max`; stages use the frozen map and their own launch-site rules. - `plugins/deep-goal/skills/deep-goal/references/conductor.md:143 (### Stage → invocation table)`, `plugins/deep-goal/skills/deep-goal/templates/stage-briefing.md:38 (You are running **one stage** of an autonomous deep-* pipeline (conducted by deep-goal). Your entire job is one skill invocation:)`
- Spine blockers halt; tail blockers can continue. Review-loop convergence uses the resolved `re_review_cap`. - `plugins/deep-goal/skills/deep-goal/references/conductor.md:224 (## 5. Blocker policy (severity-aware))`, `plugins/deep-goal/skills/deep-goal/references/loop-and-budget.md:40 (### 1.4 Convergence state machine)`
- Boundary order is record completion, loop accounting, budget, gate, then next dispatch. Notifications occur on halt, gate, budget pause, and completion. - `plugins/deep-goal/skills/deep-goal/references/loop-and-budget.md:130 (## 6. Stage-boundary order)`, `plugins/deep-goal/skills/deep-goal/references/loop-and-budget.md:98 (## 4. Notifications)`

## Data-flow summary

- Launch resolves rigor, models and mix, checks deep-skills version 0.4.0 or newer, then records the launch state and frozen map. - `plugins/deep-goal/skills/deep-goal/references/conductor.md:10 (## 1. Launch sequence)`, `plugins/deep-goal/skills/deep-goal/SKILL.md:35 (## Launch: version handshake (deep-skills ≥ 0.4.0))`
- Dispatch renders a minimal briefing, launches a stage lead with an explicit model and fallback, then copies actual helper and spend facts from the stage report (each review round from its own report, once; triage copies none). - `plugins/deep-goal/skills/deep-goal/references/conductor.md:127 (## 3. The dispatch loop)`, `plugins/deep-goal/skills/deep-goal/references/conductor.md:136 (**Mix facts - copied, never re-derived**)`
- Resume reuses frozen run state, rechecks needed external tools, and cleans orphaned mixed helpers before an incomplete stage is redispatched. - `plugins/deep-goal/skills/deep-goal/references/resume-and-report.md:27 (### 1.3 The resume walk)`, `plugins/deep-goal/skills/deep-goal/references/resume-and-report.md:78 (### 1.4 Mix on resume - re-read, re-check, clean up)`
- Completion reports stages, assumptions, findings, blockers, loop results, actual models, estimated spend, and any worktree handoff. - `plugins/deep-goal/skills/deep-goal/references/resume-and-report.md:102 (### 2.2 Contents - section by section, each with its source of truth)`

## Anchors

<!-- Every anchor above is re-resolved by anchor-verify (symbol-primary, ±5-line re-snap).
     A drifted/over-budget anchor blocks publish. This list is the card's full anchor set. -->
| Claim | Anchor |
|---|---|
| Purpose and artifact channel | `plugins/deep-goal/skills/deep-goal/SKILL.md:7 (# DeepGoal)` |
| Inputs | `plugins/deep-goal/skills/deep-goal/SKILL.md:50 (## Inputs & flags)` |
| Launch | `plugins/deep-goal/skills/deep-goal/references/conductor.md:10 (## 1. Launch sequence)` |
| Dry-run | `plugins/deep-goal/skills/deep-goal/SKILL.md:75 (### \`--dry-run\` - preview, then stop)` |
| Directives | `plugins/deep-goal/skills/deep-goal/SKILL.md:13 (## Directive cards (Deep-Learn))` |
| Rigor map | `plugins/deep-goal/skills/deep-goal/SKILL.md:64 (## Rigor resolution (config-as-data))` |
| Artifact baseline | `plugins/deep-goal/skills/deep-goal/templates/pipeline.md:41 (## Artifact baseline (recorded at launch))` |
| Dispatch records | `plugins/deep-goal/skills/deep-goal/templates/pipeline.md:55 (## Dispatch records)` |
| Stage briefing | `plugins/deep-goal/skills/deep-goal/templates/stage-briefing.md:38 (You are running **one stage** of an autonomous deep-* pipeline (conducted by deep-goal). Your entire job is one skill invocation:)` |
| Completion sequence | `plugins/deep-goal/skills/deep-goal/references/resume-and-report.md:91 (### 2.1 When and how - the completion sequence)` |
| Advance tests | `plugins/deep-goal/skills/deep-goal/references/conductor.md:198 (## 4. The advance test)` |
| Fixed phase slots | `plugins/deep-goal/skills/deep-goal/references/rigor-levels.md:7 (## What a level encodes)` |
| Stage invocations | `plugins/deep-goal/skills/deep-goal/references/conductor.md:143 (### Stage → invocation table)` |
| Blockers | `plugins/deep-goal/skills/deep-goal/references/conductor.md:224 (## 5. Blocker policy (severity-aware))` |
| Convergence | `plugins/deep-goal/skills/deep-goal/references/loop-and-budget.md:40 (### 1.4 Convergence state machine)` |
| Boundary order | `plugins/deep-goal/skills/deep-goal/references/loop-and-budget.md:130 (## 6. Stage-boundary order)` |
| Notifications | `plugins/deep-goal/skills/deep-goal/references/loop-and-budget.md:98 (## 4. Notifications)` |
| Version handshake | `plugins/deep-goal/skills/deep-goal/SKILL.md:35 (## Launch: version handshake (deep-skills ≥ 0.4.0))` |
| Dispatch | `plugins/deep-goal/skills/deep-goal/references/conductor.md:127 (## 3. The dispatch loop)` |
| Mix facts copied per round | `plugins/deep-goal/skills/deep-goal/references/conductor.md:136 (**Mix facts - copied, never re-derived**)` |
| Resume state | `plugins/deep-goal/skills/deep-goal/references/resume-and-report.md:27 (### 1.3 The resume walk)` |
| Mix on resume | `plugins/deep-goal/skills/deep-goal/references/resume-and-report.md:78 (### 1.4 Mix on resume - re-read, re-check, clean up)` |
| Report contents | `plugins/deep-goal/skills/deep-goal/references/resume-and-report.md:102 (### 2.2 Contents - section by section, each with its source of truth)` |
