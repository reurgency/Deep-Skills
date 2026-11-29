<!-- GENERATED - do not hand-edit; regenerate overwrites. Source: deep-docs. -->
<!-- tier-1 subsystem card: loaded on touch. One per boundary. Every claim carries a path:line (symbol) anchor. -->

# deep-plan

> **Load when:** editing or invoking the /deep-plan planning skill, its flags, helper launches, in-session commands, or plan template · **~tokens:** ~1.8k est

## Purpose

Runs a steerable feature-planning session and produces a plan a fresh agent can execute; implementation and independent review belong to sibling skills - `plugins/deep-skills/skills/deep-plan/SKILL.md:7 (# DeepPlan)`

## Entry points

- `/deep-plan` and natural-language planning requests; flags include `--autonomous`, `--effort`, `--confirmed`, `--columbo`, `--rounds`, `--max`, and `--mix`; natural-language forms are accepted - `plugins/deep-skills/skills/deep-plan/SKILL.md:4 (argument-hint)`, `plugins/deep-skills/skills/deep-plan/SKILL.md:49 (## Flags)`
- Startup loads active Deep-Learn directives and treats them as requirements - `plugins/deep-skills/skills/deep-plan/SKILL.md:13 (## Directive cards (Deep-Learn))`
- `/drill`, `/breakout`, `/gaps`, `/risks`, `/constraints`, and `/columbo` interrupt the session and return to the prior step - `plugins/deep-skills/skills/deep-plan/SKILL.md:34 (## In-session commands - watch for these at EVERY step)`
- The nine-step workflow runs Setup, Frame, Explore, Questions, Pre-write nudge, Write, Review, Columbo, and Hand-off; autonomous mode supplies per-step changes - `plugins/deep-skills/skills/deep-plan/SKILL.md:61 (## Session workflow (interruptible state machine))`, `plugins/deep-skills/skills/deep-plan/references/autonomous-mode.md:15 (## Per-step deltas from the interactive workflow)`
- Shared model maps, host and artifact references, directive loader, and mix launcher are owned by the shared-references boundary - `plugins/deep-skills/skills/deep-plan/SKILL.md:80 (### 3. Explore (read-only))`, `plugins/deep-skills/skills/deep-plan/references/in-session-commands.md:86 (## Helper family (\`--mix\`) - launch-site rule)`

## Key types

- The plan defaults to `.deep-skills/<effort>/01-Plan/plan.md`; an explicit path overrides it. The first write creates a missing manifest and sets the Plan stage status - `plugins/deep-skills/skills/deep-plan/SKILL.md:65 (### 1. Setup)`, `plugins/deep-skills/skills/deep-plan/SKILL.md:94 (### 6. Design & write the plan)`
- The template includes context, approach, steps or phases, files, verification, risks, deferreds, and phase summaries. Its header records base, max, and launched models; mixed runs also record helper family and external spend - `plugins/deep-skills/skills/deep-plan/templates/plan-template.md:1 (# <Feature Name>)`
- Autonomous plans record each self-answered planning decision in an Assumptions table. Question templates provide multiple-choice, yes-no-explain, and open-ended formats; documentation keys are stripped before rendering - `plugins/deep-skills/skills/deep-plan/templates/plan-template.md:14 (## Assumptions  <!-- autonomous runs (\`--autonomous\`) only; omit in interactive sessions -->)`, `plugins/deep-skills/skills/deep-plan/templates/questions/_README.md:7 (## Shipped types)`, `plugins/deep-skills/skills/deep-plan/templates/questions/_README.md:26 (## Adding a new type)`
- Each phase specifies its goal, prerequisites, files, steps, and acceptance; deferred items record what, why, and integration - `plugins/deep-skills/skills/deep-plan/references/phase-structuring.md:5 (## What every phase entry must contain)`, `plugins/deep-skills/skills/deep-plan/templates/plan-template.md:67 (## Deferreds)`

## Invariants

- Planning does not edit source. The pre-write gaps/risks/constraints nudge is mandatory; autonomous mode self-decides and records the decision - `plugins/deep-skills/skills/deep-plan/SKILL.md:136 (## Guardrails)`, `plugins/deep-skills/skills/deep-plan/SKILL.md:86 (### 5. Pre-write nudge)`, `plugins/deep-skills/skills/deep-plan/references/autonomous-mode.md:15 (## Per-step deltas from the interactive workflow)`
- Launched agents use the explicitly resolved `stage` tier. Explore and columbo can use the helper family; breakout stays on the base family and inline planning stays on the session model - `plugins/deep-skills/skills/deep-plan/SKILL.md:136 (## Guardrails)`
- Autonomous mode asks nothing and records self-answered decisions; `--rounds` is ignored. `--confirmed` skips the Setup restate and Hand-off, while Frame still runs - `plugins/deep-skills/skills/deep-plan/references/autonomous-mode.md:9 (## The one rule)`, `plugins/deep-skills/skills/deep-plan/references/autonomous-mode.md:41 (## \`--rounds=<n>\` - and why autonomous ignores it)`, `plugins/deep-skills/skills/deep-plan/SKILL.md:49 (## Flags)`
- Phases cannot depend on conversation memory; Phase Summaries are empty at planning time. Plans for user-triggered actions or stateful flows specify interaction and re-entry behavior - `plugins/deep-skills/skills/deep-plan/references/phase-structuring.md:13 (## Resumability rules)`, `plugins/deep-skills/skills/deep-plan/templates/plan-template.md:54 (### Interaction & re-entry  <!-- include ONLY if the feature adds a user-triggered action/submit/navigation or a stateful/resumable flow; omit otherwise -->)`

## Data-flow summary

- Read-only Explore agents find reusable patterns and integration points → decision-relevant questions → plan and manifest → optional fresh-agent columbo audit, with fixes applied to the plan - `plugins/deep-skills/skills/deep-plan/SKILL.md:80 (### 3. Explore (read-only))`, `plugins/deep-skills/skills/deep-plan/SKILL.md:94 (### 6. Design & write the plan)`, `plugins/deep-skills/skills/deep-plan/references/in-session-commands.md:80 (## \`/columbo\`)`
- Mix resolves the flag or map default once; `DEEP_MIX_CHILD` disables it. Mixed runs announce the vendor and clean up before launch; unavailable families fall back to base, and standalone `multi` uses the plan rotation entry - `plugins/deep-skills/skills/deep-plan/references/in-session-commands.md:86 (## Helper family (\`--mix\`) - launch-site rule)`
- For another family, the launch site uses `detect` and `resolve`, batches up to three read-only Explore jobs, and uses `run --input` for columbo. Named `.deep-skills/` inputs are copied or inlined; reports and usage feed the model and spend header, with failed helpers retried on base. The session applies columbo fixes - `plugins/deep-skills/skills/deep-plan/references/in-session-commands.md:86 (## Helper family (\`--mix\`) - launch-site rule)`
- Breakout returns a distilled answer and records its stripped model report. An eligible interactive standalone hand-off invokes deep-goal with the repo-relative plan path and chosen rigor, passing explicitly supplied `--max` and `--mix` values - `plugins/deep-skills/skills/deep-plan/references/in-session-commands.md:21 (## \`/breakout <instructions>\`)`, `plugins/deep-skills/skills/deep-plan/SKILL.md:111 (### 9. Hand-off (optional deep-goal offer))`

## Anchors

| Claim | Anchor |
|---|---|
| Purpose | `plugins/deep-skills/skills/deep-plan/SKILL.md:7 (# DeepPlan)` |
| Arguments | `plugins/deep-skills/skills/deep-plan/SKILL.md:4 (argument-hint)` |
| Directives | `plugins/deep-skills/skills/deep-plan/SKILL.md:13 (## Directive cards (Deep-Learn))` |
| Commands | `plugins/deep-skills/skills/deep-plan/SKILL.md:34 (## In-session commands - watch for these at EVERY step)` |
| Flags | `plugins/deep-skills/skills/deep-plan/SKILL.md:49 (## Flags)` |
| Workflow | `plugins/deep-skills/skills/deep-plan/SKILL.md:61 (## Session workflow (interruptible state machine))` |
| Setup | `plugins/deep-skills/skills/deep-plan/SKILL.md:65 (### 1. Setup)` |
| Explore | `plugins/deep-skills/skills/deep-plan/SKILL.md:80 (### 3. Explore (read-only))` |
| Nudge | `plugins/deep-skills/skills/deep-plan/SKILL.md:86 (### 5. Pre-write nudge)` |
| Plan write | `plugins/deep-skills/skills/deep-plan/SKILL.md:94 (### 6. Design & write the plan)` |
| Hand-off | `plugins/deep-skills/skills/deep-plan/SKILL.md:111 (### 9. Hand-off (optional deep-goal offer))` |
| Guardrails | `plugins/deep-skills/skills/deep-plan/SKILL.md:136 (## Guardrails)` |
| Autonomous decisions | `plugins/deep-skills/skills/deep-plan/references/autonomous-mode.md:9 (## The one rule)` |
| Autonomous workflow | `plugins/deep-skills/skills/deep-plan/references/autonomous-mode.md:15 (## Per-step deltas from the interactive workflow)` |
| Autonomous rounds | `plugins/deep-skills/skills/deep-plan/references/autonomous-mode.md:41 (## \`--rounds=<n>\` - and why autonomous ignores it)` |
| Breakout | `plugins/deep-skills/skills/deep-plan/references/in-session-commands.md:21 (## \`/breakout <instructions>\`)` |
| Columbo | `plugins/deep-skills/skills/deep-plan/references/in-session-commands.md:80 (## \`/columbo\`)` |
| Mix launch site | `plugins/deep-skills/skills/deep-plan/references/in-session-commands.md:86 (## Helper family (\`--mix\`) - launch-site rule)` |
| Phase shape | `plugins/deep-skills/skills/deep-plan/references/phase-structuring.md:5 (## What every phase entry must contain)` |
| Resumability | `plugins/deep-skills/skills/deep-plan/references/phase-structuring.md:13 (## Resumability rules)` |
| Plan template | `plugins/deep-skills/skills/deep-plan/templates/plan-template.md:1 (# <Feature Name>)` |
| Assumptions | `plugins/deep-skills/skills/deep-plan/templates/plan-template.md:14 (## Assumptions  <!-- autonomous runs (\`--autonomous\`) only; omit in interactive sessions -->)` |
| Interaction | `plugins/deep-skills/skills/deep-plan/templates/plan-template.md:54 (### Interaction & re-entry  <!-- include ONLY if the feature adds a user-triggered action/submit/navigation or a stateful/resumable flow; omit otherwise -->)` |
| Deferreds | `plugins/deep-skills/skills/deep-plan/templates/plan-template.md:67 (## Deferreds)` |
| Question types | `plugins/deep-skills/skills/deep-plan/templates/questions/_README.md:7 (## Shipped types)` |
| Question metadata | `plugins/deep-skills/skills/deep-plan/templates/questions/_README.md:26 (## Adding a new type)` |
