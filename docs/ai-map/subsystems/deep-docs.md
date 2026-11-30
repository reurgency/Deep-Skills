<!-- GENERATED - do not hand-edit; regenerate overwrites. Source: deep-docs. -->
<!-- tier-1 subsystem card: loaded on touch. One per boundary. Every claim carries a path:line (symbol) anchor. -->

# deep-docs

> **Load when:** editing deep-docs, its survey and verification pipeline, refresh behavior, or map templates · **~tokens:** ~1.3k est
> **Deep ref:** [references/deep-docs.md](../references/deep-docs.md)

## Purpose

Generate a standing, tiered, anchor-verified orientation map of a codebase without changing application source. - `plugins/deep-skills/skills/deep-docs/SKILL.md:7 (# DeepDocs)`

## Entry points

- `/deep-docs` accepts a path scope, `--refresh`, `--max=<smartest|smarter|smart>`, and `--mix=<claude|gpt|grok|multi|off>`; natural-language requests are also supported. - `plugins/deep-skills/skills/deep-docs/SKILL.md:4 (argument-hint)`, `plugins/deep-skills/skills/deep-docs/SKILL.md:69 (## Flags)`
- The pipeline runs intake, boundary survey, layering, anchor verification, index and coverage generation, then placement and reporting. - `plugins/deep-skills/skills/deep-docs/SKILL.md:45 (## Default-mode workflow)`
- Before starting, load and apply active deep-docs directive cards. - `plugins/deep-skills/skills/deep-docs/SKILL.md:24 (## Directive cards (Deep-Learn))`
- Refresh regenerates stale and new subsystems while carrying unaffected material forward. - `plugins/deep-skills/skills/deep-docs/references/refresh.md:7 (## The dual git-free signal)`

## Key types

- Trusted claims use `path:line (symbol)` anchors; the symbol is identified using the nearest preceding declaration or a textual landmark. - `plugins/deep-skills/skills/deep-docs/references/layering-and-anchors.md:24 (## The anchor format - \`path:line (symbol)\`)`, `plugins/deep-skills/skills/deep-docs/references/layering-and-anchors.md:28 (### Symbol identification without LSP)`
- `index.json` maps concepts to documents, anchors, token estimates, load conditions and trust; its alignment fingerprint supports refresh. - `plugins/deep-skills/skills/deep-docs/references/index-and-coverage.md:5 (## \`index.json\` - the machine index)`, `plugins/deep-skills/skills/deep-docs/references/index-and-coverage.md:22 (## The alignment-fingerprint schema)`
- Verifiers return `accurate`, `drifted`, or `over-budget` verdicts and report re-snaps for the orchestrator to apply. - `plugins/deep-skills/skills/deep-docs/references/anchor-verify.md:12 (## Per-anchor re-resolution (the procedure))`, `plugins/deep-skills/skills/deep-docs/references/anchor-verify.md:23 (## Machine-readable verdict)`

## Invariants

- The skill owns its generated map, writes effort-mode pointers when applicable, and never edits application source or reads secrets. - `plugins/deep-skills/skills/deep-docs/SKILL.md:79 (## Guardrails)`
- Survey and verification use fresh read-only helpers, at most eight concurrent, with the explicitly resolved `docs` stage model. Verification checks every anchor; drifted or over-budget anchors block publication. - `plugins/deep-skills/skills/deep-docs/references/survey.md:17 (## Fan-out - one fresh agent per boundary)`, `plugins/deep-skills/skills/deep-docs/references/anchor-verify.md:5 (## The model - one fresh verifier per card, exhaustive)`, `plugins/deep-skills/skills/deep-docs/references/anchor-verify.md:43 (## Publish gate)`
- Mixed-family helpers remain read-only; the orchestrator writes the map and applies verifier re-snaps. The shared launcher and model-map mechanics belong to the shared-references boundary. - `plugins/deep-skills/skills/deep-docs/references/survey.md:30 (## Helper family (\`--mix\`) - launch-site rule)`
- Tier 0 has a roughly 2,000-token estimated ceiling; grouped overflow keeps every subsystem reachable. Human-authored docs are indexed as unverified pointers, without ingesting their prose. - `plugins/deep-skills/skills/deep-docs/references/token-budget.md:35 (## The tier-0 hard ceiling - ~2,000 est)`, `plugins/deep-skills/skills/deep-docs/references/intake-and-scope.md:32 (## Existing-docs quarantine policy)`
- Placement uses staging and an `.in-progress` marker; an existing marker makes a later run refuse. - `plugins/deep-skills/skills/deep-docs/references/place-and-report.md:5 (## The staging + atomic-mv mechanism)`, `plugins/deep-skills/skills/deep-docs/references/place-and-report.md:12 (### Refuse-if-marker (double-run safety))`

## Data-flow summary

- Discover boundaries → survey → layer and anchor → verify → build index and fingerprint → stage and publish. - `plugins/deep-skills/skills/deep-docs/SKILL.md:45 (## Default-mode workflow)`
- Refresh uses anchor and file-set signals, with a git fast path only when alignment is established; each run rewrites the fingerprint for the next. - `plugins/deep-skills/skills/deep-docs/references/refresh.md:7 (## The dual git-free signal)`, `plugins/deep-skills/skills/deep-docs/references/refresh.md:22 (## The git-index alignment check)`, `plugins/deep-skills/skills/deep-docs/references/refresh.md:40 (## Fingerprint lifecycle - written every run, read on the next)`
- `learn-signal.json` records drift, undocumented additions and churn; its intended machine reader does not yet exist. - `plugins/deep-skills/skills/deep-docs/references/learn-signal.md:1 (# Learn-signal - the doc-coverage / drift feed (Display-only today))`

## Anchors

| Claim | Anchor |
|---|---|
| Purpose | `plugins/deep-skills/skills/deep-docs/SKILL.md:7 (# DeepDocs)` |
| Flags | `plugins/deep-skills/skills/deep-docs/SKILL.md:69 (## Flags)` |
| Helper launches | `plugins/deep-skills/skills/deep-docs/references/survey.md:30 (## Helper family (\`--mix\`) - launch-site rule)` |
| Refresh fingerprint | `plugins/deep-skills/skills/deep-docs/references/refresh.md:40 (## Fingerprint lifecycle - written every run, read on the next)` |
