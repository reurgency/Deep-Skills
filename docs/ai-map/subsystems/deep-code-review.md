<!-- GENERATED - do not hand-edit; regenerate overwrites. Source: deep-docs. -->
<!-- tier-1 subsystem card: loaded on touch. One per boundary. Every claim carries a path:line (symbol) anchor. -->

# deep-code-review

> **Load when:** editing or invoking deep-code-review, its review modes, mixed-family helpers, findings, triage, or artifacts · **~tokens:** ~1.5k est
> **Deep ref:** [references/deep-code-review.md](../references/deep-code-review.md)

## Purpose

Review implemented code independently with fresh agents, evidence-backed findings and attention to last-mile behavior. The review leaves findings open and does not edit source or the plan. - `plugins/deep-skills/skills/deep-code-review/SKILL.md:7 (# DeepCodeReview)`; `plugins/deep-skills/skills/deep-code-review/SKILL.md:13 (## Core principle: independence + the last mile)`

## Entry points

- `/deep-code-review` accepts a branch, PR, diff or paths; flags include `--multi-agent`, `--mega`, `--max`, `--mix`, `--triage` and `--fix`. Natural-language equivalents are accepted. - `plugins/deep-skills/skills/deep-code-review/SKILL.md:46 (### 1. Resolve scope - and state it)`; `plugins/deep-skills/skills/deep-code-review/SKILL.md:113 (## Flags)`
- `--triage` separately processes the latest open findings and routes accepted findings to `/deep-bugfix`, with a plan fix-phase fallback. - `plugins/deep-skills/skills/deep-code-review/SKILL.md:92 (### 7. Triage & fix routing - a separate, opt-in step (`--triage`))`

## Key types

- Findings have stable CR ids, lens, dimension, verification, numeric severity, tier, evidence, recommendation and status; `findings.json` also records effort, scope, date and mode. - `plugins/deep-skills/skills/deep-code-review/references/findings-and-severity.md:5 (## Finding shape)`; `plugins/deep-skills/skills/deep-code-review/templates/finding.json:7 ("findings": [)`
- Severity is canonical on a 1–10 scale: Blocker 9–10, Major 7–8, Minor 5–6 and Nit 1–4. - `plugins/deep-skills/skills/deep-code-review/references/findings-and-severity.md:20 (## Severity scale and tier mapping)`

## Invariants

- Resolve and state scope before launching; ask on ambiguity. Fresh reviewers receive the diff and plan, never the implementation transcript. - `plugins/deep-skills/skills/deep-code-review/references/scope-resolution.md:30 (## The always-state-resolved-scope rule)`; `plugins/deep-skills/skills/deep-code-review/SKILL.md:13 (## Core principle: independence + the last mile)`
- Review artifacts go to `04-Code-Review/` and the manifest is updated; review does not edit the plan or Deferreds. Evidence is required for every finding. - `plugins/deep-skills/skills/deep-code-review/SKILL.md:77 (### 6. Findings & report - the review run stops here)`; `plugins/deep-skills/skills/deep-code-review/references/findings-and-severity.md:5 (## Finding shape)`
- Lint, typecheck and tests run as deterministic tools; command discovery never reads secrets. - `plugins/deep-skills/skills/deep-code-review/SKILL.md:61 (### 3. Deterministic pre-pass)`; `plugins/deep-skills/skills/deep-code-review/references/deterministic-prepass.md:17 (## Discovering the host project's commands)`
- Models are explicitly bound per helper. `--mix` changes helper family, while synthesis remains on the base session; mixed helpers disclose vendor and external spend. - `plugins/deep-skills/skills/deep-code-review/references/multi-agent.md:22 (### Model tier resolution - read this before launching anything)`; `plugins/deep-skills/skills/deep-code-review/references/multi-agent.md:35 (### Helper family (`--mix`) - launch-site rule)`
- Multi-agent candidates at severity 5 or above get adversarial verification; refuted candidates remain in an appendix. - `plugins/deep-skills/skills/deep-code-review/references/multi-agent.md:88 (## Stage C - Adversarial verification (severity-gated, model-tiered, streamed))`
- Triage always accepts Blockers; automatic policy defers below-threshold findings rather than rejecting them. Re-review appends new IDs and preserves prior statuses. - `plugins/deep-skills/skills/deep-code-review/references/findings-and-severity.md:64 (## Auto-policy triage - `--triage --auto-accept-min=<severity>`)`; `plugins/deep-skills/skills/deep-code-review/references/findings-and-severity.md:81 (## Re-review rounds - append semantics (canonical))`

## Data-flow summary

- Scope → effort home → pre-pass → situational checks → one four-lens review agent → report, findings and certificate. - `plugins/deep-skills/skills/deep-code-review/SKILL.md:46 (### 1. Resolve scope - and state it)` → `plugins/deep-skills/skills/deep-code-review/SKILL.md:77 (### 6. Findings & report - the review run stops here)`
- Multi-agent: scripted setup → eight finders → deduplication → verifiers → script-assisted synthesis. - `plugins/deep-skills/skills/deep-code-review/references/multi-agent.md:11 (## Stage 0 - Scripted setup (deterministic; before and alongside agents))` → `plugins/deep-skills/skills/deep-code-review/references/multi-agent.md:121 (## Stage D - Synthesis (script-assembled; the model writes only the judgment))`
- Opt-in triage → accepted set → bugfix, or plan fix-phase fallback. - `plugins/deep-skills/skills/deep-code-review/SKILL.md:92 (### 7. Triage & fix routing - a separate, opt-in step (`--triage`))`

## Anchors

| Claim | Anchor |
|---|---|
| Purpose | `plugins/deep-skills/skills/deep-code-review/SKILL.md:7 (# DeepCodeReview)` |
| Independence | `plugins/deep-skills/skills/deep-code-review/SKILL.md:13 (## Core principle: independence + the last mile)` |
| Scope | `plugins/deep-skills/skills/deep-code-review/SKILL.md:46 (### 1. Resolve scope - and state it)` |
| Scope disclosure | `plugins/deep-skills/skills/deep-code-review/references/scope-resolution.md:30 (## The always-state-resolved-scope rule)` |
| Flags | `plugins/deep-skills/skills/deep-code-review/SKILL.md:113 (## Flags)` |
| Triage and routing | `plugins/deep-skills/skills/deep-code-review/SKILL.md:92 (### 7. Triage & fix routing - a separate, opt-in step (`--triage`))` |
| Finding shape | `plugins/deep-skills/skills/deep-code-review/references/findings-and-severity.md:5 (## Finding shape)` |
| Findings record | `plugins/deep-skills/skills/deep-code-review/templates/finding.json:7 ("findings": [)` |
| Severity | `plugins/deep-skills/skills/deep-code-review/references/findings-and-severity.md:20 (## Severity scale and tier mapping)` |
| Review artifacts | `plugins/deep-skills/skills/deep-code-review/SKILL.md:77 (### 6. Findings & report - the review run stops here)` |
| Pre-pass | `plugins/deep-skills/skills/deep-code-review/SKILL.md:61 (### 3. Deterministic pre-pass)` |
| Command discovery | `plugins/deep-skills/skills/deep-code-review/references/deterministic-prepass.md:17 (## Discovering the host project's commands)` |
| Model binding | `plugins/deep-skills/skills/deep-code-review/references/multi-agent.md:22 (### Model tier resolution - read this before launching anything)` |
| Mixed helpers | `plugins/deep-skills/skills/deep-code-review/references/multi-agent.md:35 (### Helper family (`--mix`) - launch-site rule)` |
| Verification | `plugins/deep-skills/skills/deep-code-review/references/multi-agent.md:88 (## Stage C - Adversarial verification (severity-gated, model-tiered, streamed))` |
| Auto-triage | `plugins/deep-skills/skills/deep-code-review/references/findings-and-severity.md:64 (## Auto-policy triage - `--triage --auto-accept-min=<severity>`)` |
| Re-review | `plugins/deep-skills/skills/deep-code-review/references/findings-and-severity.md:81 (## Re-review rounds - append semantics (canonical))` |
| Multi-agent setup | `plugins/deep-skills/skills/deep-code-review/references/multi-agent.md:11 (## Stage 0 - Scripted setup (deterministic; before and alongside agents))` |
| Synthesis | `plugins/deep-skills/skills/deep-code-review/references/multi-agent.md:121 (## Stage D - Synthesis (script-assembled; the model writes only the judgment))` |
