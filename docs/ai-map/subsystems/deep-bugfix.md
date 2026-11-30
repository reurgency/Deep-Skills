<!-- GENERATED - do not hand-edit; regenerate overwrites. Source: deep-docs. -->
<!-- tier-1 subsystem card: loaded on touch. One per boundary. Every claim carries a path:line (symbol) anchor. -->

# deep-bugfix

> **Load when:** editing or debugging the /deep-bugfix skill, its helper routing, proof, containment, or resume rules · **~tokens:** ~2.2k est
> **Deep ref:** [references/deep-bugfix.md](../references/deep-bugfix.md)

## Purpose

Diagnosis-first remediation of review findings, bug reports, or failing tests: cluster defects, independently diagnose, fix minimally, prove, and contain before committing. It fixes code without making triage decisions or editing the plan. - `plugins/deep-skills/skills/deep-bugfix/SKILL.md:3 (description)`

## Entry points

- `/deep-bugfix` and natural-language triggers; flags include `--autonomous`, `--reproduce`, `--worktree`, `--learn`, `--max` and `--mix`. - `plugins/deep-skills/skills/deep-bugfix/SKILL.md:4 (argument-hint)`
- Findings, a bug report, or a failing test normalize to one defect list. `/skip-cluster`, `/show-proof`, and `/widen` act during a run. - `plugins/deep-skills/skills/deep-bugfix/references/intake.md:5 (## The three input modes)`; `plugins/deep-skills/skills/deep-bugfix/SKILL.md:63 (## In-session commands)`
- `--mix=<claude|gpt|grok|multi|off>` routes eligible helpers through another family's CLI; a review-to-fix chain does not pass this flag on. - `plugins/deep-skills/skills/deep-bugfix/SKILL.md:51 (## Inputs & flags)`

## Key types

- `scope.json` persists selected defects, provisional clusters, and external apply/revert markers; `diagnosis-<CL-K>.md` is the fix agent's only cause input. - `plugins/deep-skills/skills/deep-bugfix/SKILL.md:41 (## Artifact wiring)`; `plugins/deep-skills/skills/deep-bugfix/references/commit-and-handoff.md:46 (## Re-entry & resume)`
- `fix-summary.md` records each closed cluster incrementally; `--learn` adds records only for proven clusters to `root-causes.json`. - `plugins/deep-skills/skills/deep-bugfix/references/commit-and-handoff.md:42 (## Fix summary (the durable record) - incremental appends)`; `plugins/deep-skills/skills/deep-bugfix/SKILL.md:51 (## Inputs & flags)`
- Proof returns `fixed`, `unproven`, or `regressed`, with per-defect evidence. - `plugins/deep-skills/skills/deep-bugfix/references/proof-of-fix.md:53 (## The verdict - machine-readable, three values)`

## Invariants

- A recommendation is a hypothesis. A fresh diagnose agent confirms the cause; the fix agent implements the diagnosis or disputes it. Each cluster has at most two diagnose-and-fix attempts. - `plugins/deep-skills/skills/deep-bugfix/SKILL.md:102 (## Guardrails)`; `plugins/deep-skills/skills/deep-bugfix/references/clustering-and-diagnosis.md:117 (## Attempt cap)`
- Apply fix → proof → containment → commit. Only `fixed` plus clean containment permits a commit; findings change from `accepted` to `fixed` only on `fixed`. - `plugins/deep-skills/skills/deep-bugfix/references/commit-and-handoff.md:31 (## Prove-before-commit ordering (never reordered))`; `plugins/deep-skills/skills/deep-bugfix/SKILL.md:94 (### 8. Statuses & round artifacts)`
- Proof uses the max tier for any severity ≥5 or unset severity, otherwise the stage tier. Containment blocks on new failures and widens to two hops when a changed symbol is exported across a package or app boundary (or on `/widen`). - `plugins/deep-skills/skills/deep-bugfix/references/clustering-and-diagnosis.md:25 (## Diagnose agent, then fix agent - two fresh agents per cluster)`; `plugins/deep-skills/skills/deep-bugfix/references/containment.md:15 (## Verdict: block only on NEW failures)`; `plugins/deep-skills/skills/deep-bugfix/references/containment.md:19 (## Escalation: exported/shared symbol ⇒ 2 hops)`
- External helpers never run tests. Under `--reproduce`, proof remains on the base family; the orchestrator runs tests, containment, and commits. - `plugins/deep-skills/skills/deep-bugfix/references/clustering-and-diagnosis.md:39 (### Helper family (`--mix`) - launch-site rule)`
- Never commit on main/develop or read `.env` or secrets during command discovery. - `plugins/deep-skills/skills/deep-bugfix/SKILL.md:102 (## Guardrails)`

## Data-flow summary

- Intake → persisted scope and provisional clusters → diagnosis → fix → adversarial proof → containment → commit and status/summary updates. - `plugins/deep-skills/skills/deep-bugfix/SKILL.md:73 (### 1. Intake & normalize)` → `plugins/deep-skills/skills/deep-bugfix/SKILL.md:76 (### 2. Scope & round start)` → `plugins/deep-skills/skills/deep-bugfix/SKILL.md:82 (### 4. Per cluster: diagnose agent, then fix agent)` → `plugins/deep-skills/skills/deep-bugfix/SKILL.md:85 (### 5. Adversarial proof)` → `plugins/deep-skills/skills/deep-bugfix/SKILL.md:88 (### 6. Containment (blast radius))` → `plugins/deep-skills/skills/deep-bugfix/SKILL.md:94 (### 8. Statuses & round artifacts)`
- Mixed-family fixes run in a temporary copy with an allowlist; applied markers and retained result folders support reversal and crash recovery, and resume uses `revert --resume`, which closes a cluster as `fixed` when its commit already landed (`already-committed`). - `plugins/deep-skills/skills/deep-bugfix/references/clustering-and-diagnosis.md:99 (### Fix agent on another family (`--mix`))`; `plugins/deep-skills/skills/deep-bugfix/references/commit-and-handoff.md:46 (## Re-entry & resume)`
- Shared model routing, host affordances, artifact structure, and launcher mechanics belong to the shared-references boundary. - `plugins/deep-skills/skills/deep-bugfix/references/clustering-and-diagnosis.md:39 (### Helper family (`--mix`) - launch-site rule)`; `plugins/deep-skills/skills/deep-bugfix/SKILL.md:41 (## Artifact wiring)`

## Anchors

<!-- Every anchor above is re-resolved by anchor-verify (symbol-primary, ±5-line re-snap).
     A drifted/over-budget anchor blocks publish. This list is the card's full anchor set. -->
| Claim | Anchor |
|---|---|
| purpose | `plugins/deep-skills/skills/deep-bugfix/SKILL.md:3 (description)` |
| flags | `plugins/deep-skills/skills/deep-bugfix/SKILL.md:4 (argument-hint)` |
| intake | `plugins/deep-skills/skills/deep-bugfix/references/intake.md:5 (## The three input modes)` |
| session commands | `plugins/deep-skills/skills/deep-bugfix/SKILL.md:63 (## In-session commands)` |
| mix flag | `plugins/deep-skills/skills/deep-bugfix/SKILL.md:51 (## Inputs & flags)` |
| artifacts | `plugins/deep-skills/skills/deep-bugfix/SKILL.md:41 (## Artifact wiring)` |
| applied markers | `plugins/deep-skills/skills/deep-bugfix/references/commit-and-handoff.md:46 (## Re-entry & resume)` |
| summary | `plugins/deep-skills/skills/deep-bugfix/references/commit-and-handoff.md:42 (## Fix summary (the durable record) - incremental appends)` |
| learn | `plugins/deep-skills/skills/deep-bugfix/SKILL.md:51 (## Inputs & flags)` |
| verdict | `plugins/deep-skills/skills/deep-bugfix/references/proof-of-fix.md:53 (## The verdict - machine-readable, three values)` |
| diagnosis | `plugins/deep-skills/skills/deep-bugfix/SKILL.md:102 (## Guardrails)` |
| attempt cap | `plugins/deep-skills/skills/deep-bugfix/references/clustering-and-diagnosis.md:117 (## Attempt cap)` |
| ordering | `plugins/deep-skills/skills/deep-bugfix/references/commit-and-handoff.md:31 (## Prove-before-commit ordering (never reordered))` |
| statuses | `plugins/deep-skills/skills/deep-bugfix/SKILL.md:94 (### 8. Statuses & round artifacts)` |
| tiers | `plugins/deep-skills/skills/deep-bugfix/references/clustering-and-diagnosis.md:25 (## Diagnose agent, then fix agent - two fresh agents per cluster)` |
| containment | `plugins/deep-skills/skills/deep-bugfix/references/containment.md:15 (## Verdict: block only on NEW failures)` |
| widened containment | `plugins/deep-skills/skills/deep-bugfix/references/containment.md:19 (## Escalation: exported/shared symbol ⇒ 2 hops)` |
| helper family | `plugins/deep-skills/skills/deep-bugfix/references/clustering-and-diagnosis.md:39 (### Helper family (`--mix`) - launch-site rule)` |
| branch and secrets | `plugins/deep-skills/skills/deep-bugfix/SKILL.md:102 (## Guardrails)` |
| flow: intake | `plugins/deep-skills/skills/deep-bugfix/SKILL.md:73 (### 1. Intake & normalize)` |
| flow: scope | `plugins/deep-skills/skills/deep-bugfix/SKILL.md:76 (### 2. Scope & round start)` |
| flow: fix | `plugins/deep-skills/skills/deep-bugfix/SKILL.md:82 (### 4. Per cluster: diagnose agent, then fix agent)` |
| flow: proof | `plugins/deep-skills/skills/deep-bugfix/SKILL.md:85 (### 5. Adversarial proof)` |
| flow: containment | `plugins/deep-skills/skills/deep-bugfix/SKILL.md:88 (### 6. Containment (blast radius))` |
| external fix | `plugins/deep-skills/skills/deep-bugfix/references/clustering-and-diagnosis.md:99 (### Fix agent on another family (`--mix`))` |
