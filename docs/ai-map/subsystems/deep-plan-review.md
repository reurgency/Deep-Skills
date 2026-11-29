<!-- GENERATED - do not hand-edit; regenerate overwrites. Source: deep-docs. -->
<!-- tier-1 subsystem card: loaded on touch. One per boundary. Every claim carries a path:line (symbol) anchor. -->

# deep-plan-review

> **Load when:** editing or invoking /deep-plan-review, its review agents, mix routing, or report format · **~tokens:** ~2.1k est

## Purpose

Independently critique a finished plan against the user’s preferences and the codebase, then record findings for resolution before implementation. The skill does not implement or edit source. - `plugins/deep-skills/skills/deep-plan-review/SKILL.md:7 (# DeepPlanReview)`

## Entry points

- `/deep-plan-review` and natural-language requests review a plan; the plan is selected from an explicit path, conversation context, or the latest effort plan. - `plugins/deep-skills/skills/deep-plan-review/SKILL.md:55 (### 1. Locate the plan)`
- `--multi-agent` or `/multi-agent` enables parallel review; `/columbo` adds an optional completeness check. - `plugins/deep-skills/skills/deep-plan-review/SKILL.md:38 (## In-session commands)`
- `--max=<smartest|smarter|smart>` caps helper level; `--mix=<claude|gpt|grok|multi|off>` selects a helper family. Natural-language forms are also accepted. - `plugins/deep-skills/skills/deep-plan-review/SKILL.md:45 (## Flags)`
- Startup loads active Deep-Learn directive cards and treats their output as requirements. - `plugins/deep-skills/skills/deep-plan-review/SKILL.md:13 (## Directive cards (Deep-Learn))`

## Key types

- Two lenses cover user alignment and codebase alignment, including behavioral completeness. - `plugins/deep-skills/skills/deep-plan-review/references/review-dimensions.md:5 (## Lens A - User alignment)`; `plugins/deep-skills/skills/deep-plan-review/references/review-dimensions.md:14 (## Lens B - Codebase alignment)`
- Findings carry severity, lens, title, evidence, impact, and recommendation. - `plugins/deep-skills/skills/deep-plan-review/references/findings-format.md:14 (## Finding fields)`
- The report records per-lens verdicts, findings and statuses, plus base, max, models, and, when mixed, helper family and external spend. - `plugins/deep-skills/skills/deep-plan-review/templates/review-report.md:5 (# Review Report - <effort-name>)`
- The parallel roster covers duplication, patterns, user alignment, and coherence; synthesis may be delegated only when mix is off. - `plugins/deep-skills/skills/deep-plan-review/references/multi-agent.md:5 (## Fan-out)`; `plugins/deep-skills/skills/deep-plan-review/references/multi-agent.md:25 (## Helper family (\`--mix\`) - launch-site rule)`

## Invariants

- Fresh reviewers receive the plan, lenses, codebase access, and preference pointers, but not the planning transcript. - `plugins/deep-skills/skills/deep-plan-review/SKILL.md:61 (### 3. Dispatch the review)`
- Every agent model is resolved and set explicitly. User alignment uses the review stage tier; the other dimensions use one tier down, with a `smart` floor. - `plugins/deep-skills/skills/deep-plan-review/SKILL.md:79 (## Guardrails)`; `plugins/deep-skills/skills/deep-plan-review/references/multi-agent.md:5 (## Fan-out)`
- Parallel review is bounded to two to four agents, including external jobs. Mixed synthesis stays in the base session. - `plugins/deep-skills/skills/deep-plan-review/references/multi-agent.md:25 (## Helper family (\`--mix\`) - launch-site rule)`; `plugins/deep-skills/skills/deep-plan-review/references/multi-agent.md:51 (## Caution)`
- Findings need evidence; clean lenses are reported as clean. Strip each agent’s trailing `MODEL:` line before deduplication and record the model in the report header. - `plugins/deep-skills/skills/deep-plan-review/SKILL.md:79 (## Guardrails)`; `plugins/deep-skills/skills/deep-plan-review/references/multi-agent.md:40 (## Synthesis)`

## Data-flow summary

- Locate and read the plan → choose single or parallel mode → dispatch fresh reviewers → present findings by severity. - `plugins/deep-skills/skills/deep-plan-review/SKILL.md:55 (### 1. Locate the plan)`; `plugins/deep-skills/skills/deep-plan-review/SKILL.md:61 (### 3. Dispatch the review)`; `plugins/deep-skills/skills/deep-plan-review/SKILL.md:67 (### 4. Present findings)`
- For every helper, `DEEP_MIX_CHILD` disables mix; otherwise resolve the flag, merged map default, or off. Detect the family CLI; when mix is on, announce the vendor before launch and clean up once. Same-family helpers stay in-session. - `plugins/deep-skills/skills/deep-plan-review/references/multi-agent.md:25 (## Helper family (\`--mix\`) - launch-site rule)`
- For another family, resolve each tier, then use the shared launcher’s `run` or `batch` in read mode. Supply the plan and outside-repo preference sources as inputs or inline; use the named snapshot instead of a repo override when deep-goal supplies one. - `plugins/deep-skills/skills/deep-plan-review/references/multi-agent.md:25 (## Helper family (\`--mix\`) - launch-site rule)`
- Parse completed reports and model metadata; retry inaccessible or failed helpers through the prescribed fallback, retain failed result folders, and sum external usage in the report. - `plugins/deep-skills/skills/deep-plan-review/references/multi-agent.md:25 (## Helper family (\`--mix\`) - launch-site rule)`
- Write the full review and plan summary, apply accepted plan fixes with the user’s go-ahead, record deferrals, and update the manifest before handing off to implementation. - `plugins/deep-skills/skills/deep-plan-review/SKILL.md:70 (### 5. Record the review)`; `plugins/deep-skills/skills/deep-plan-review/SKILL.md:76 (### 6. Hand off)`

## Anchors

| Claim | Anchor |
|---|---|
| Purpose | `plugins/deep-skills/skills/deep-plan-review/SKILL.md:7 (# DeepPlanReview)` |
| Plan selection | `plugins/deep-skills/skills/deep-plan-review/SKILL.md:55 (### 1. Locate the plan)` |
| Commands | `plugins/deep-skills/skills/deep-plan-review/SKILL.md:38 (## In-session commands)` |
| Flags | `plugins/deep-skills/skills/deep-plan-review/SKILL.md:45 (## Flags)` |
| Directive cards | `plugins/deep-skills/skills/deep-plan-review/SKILL.md:13 (## Directive cards (Deep-Learn))` |
| User lens | `plugins/deep-skills/skills/deep-plan-review/references/review-dimensions.md:5 (## Lens A - User alignment)` |
| Codebase lens | `plugins/deep-skills/skills/deep-plan-review/references/review-dimensions.md:14 (## Lens B - Codebase alignment)` |
| Finding fields | `plugins/deep-skills/skills/deep-plan-review/references/findings-format.md:14 (## Finding fields)` |
| Report | `plugins/deep-skills/skills/deep-plan-review/templates/review-report.md:5 (# Review Report - <effort-name>)` |
| Roster and tiers | `plugins/deep-skills/skills/deep-plan-review/references/multi-agent.md:5 (## Fan-out)` |
| Mix launch and results | `plugins/deep-skills/skills/deep-plan-review/references/multi-agent.md:25 (## Helper family (\`--mix\`) - launch-site rule)` |
| Dispatch | `plugins/deep-skills/skills/deep-plan-review/SKILL.md:61 (### 3. Dispatch the review)` |
| Guardrails | `plugins/deep-skills/skills/deep-plan-review/SKILL.md:79 (## Guardrails)` |
| Agent cap | `plugins/deep-skills/skills/deep-plan-review/references/multi-agent.md:51 (## Caution)` |
| Synthesis | `plugins/deep-skills/skills/deep-plan-review/references/multi-agent.md:40 (## Synthesis)` |
| Presentation | `plugins/deep-skills/skills/deep-plan-review/SKILL.md:67 (### 4. Present findings)` |
| Recording | `plugins/deep-skills/skills/deep-plan-review/SKILL.md:70 (### 5. Record the review)` |
| Handoff | `plugins/deep-skills/skills/deep-plan-review/SKILL.md:76 (### 6. Hand off)` |
