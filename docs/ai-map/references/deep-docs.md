<!-- GENERATED - do not hand-edit; regenerate overwrites. Source: deep-docs. -->
<!-- tier-2 deep reference: loaded on demand. -->

# deep-docs - generation, helper launches, and refresh

## Generate and publish

1. Resolve scope and host conventions; quarantine existing human docs as unverified references. - `plugins/deep-skills/skills/deep-docs/references/intake-and-scope.md:5 (## The three input modes)`, `plugins/deep-skills/skills/deep-docs/references/intake-and-scope.md:32 (## Existing-docs quarantine policy)`
2. Discover directory-based boundaries, splitting directories over 50 source files, merging tiny siblings and recording decisions; survey each boundary with a fresh read-only helper. - `plugins/deep-skills/skills/deep-docs/references/survey.md:5 (## Boundary discovery - directory-primary + heuristic refine)`, `plugins/deep-skills/skills/deep-docs/references/survey.md:17 (## Fan-out - one fresh agent per boundary)`
3. Place anchored claims into tiers; earn a tier-2 reference for a cross-layer flow or non-obvious invariant. - `plugins/deep-skills/skills/deep-docs/references/layering-and-anchors.md:5 (## The three tiers)`, `plugins/deep-skills/skills/deep-docs/references/layering-and-anchors.md:15 (## When a subsystem earns a tier-2 ref)`
4. Independently verify every card and reference anchor. Re-snap moved symbols through the orchestrator; regenerate and re-verify material blocked by drift or budget verdicts. - `plugins/deep-skills/skills/deep-docs/references/anchor-verify.md:12 (## Per-anchor re-resolution (the procedure))`, `plugins/deep-skills/skills/deep-docs/references/anchor-verify.md:43 (## Publish gate)`
5. Generate the index, fingerprint, coverage and learn signal; stage the map with a marker and publish after verification. - `plugins/deep-skills/skills/deep-docs/references/index-and-coverage.md:22 (## The alignment-fingerprint schema)`, `plugins/deep-skills/skills/deep-docs/references/learn-signal.md:9 (## Output)`, `plugins/deep-skills/skills/deep-docs/references/place-and-report.md:5 (## The staging + atomic-mv mechanism)`

## Mixed-family helpers

- The launch-site rule covers survey, verification and refresh helpers. `DEEP_MIX_CHILD` disables mixing; otherwise the flag takes precedence over the merged map default, then off. The skill announces vendor use before helpers start and runs launcher cleanup once when mixing is enabled. - `plugins/deep-skills/skills/deep-docs/references/survey.md:30 (## Helper family (\`--mix\`) - launch-site rule)`
- Same-family helpers run in session. For another family, detect its CLI, resolve the stage-tier model, and use the shared launcher's `run` or `batch` command in read mode. Pass pre-harvests, staged cards and other inaccessible artifacts as inputs or inline in the brief. Access failures follow the model-map fallback; other failures fall back to an in-session helper. - `plugins/deep-skills/skills/deep-docs/references/survey.md:30 (## Helper family (\`--mix\`) - launch-site rule)`
- Parse completed reports and model metadata, remove parsed result folders, retain failed folders for coverage, and report external usage. The lead applies results; external helpers never write the map. - `plugins/deep-skills/skills/deep-docs/references/survey.md:30 (## Helper family (\`--mix\`) - launch-site rule)`, `plugins/deep-skills/skills/deep-docs/templates/coverage.md:5 (# Coverage - <repo name>)`

## Refresh

1. Use git diff only after the clean, non-shallow tree and recorded commit pass the alignment check; otherwise use the git-free signals. - `plugins/deep-skills/skills/deep-docs/references/refresh.md:22 (## The git-index alignment check)`
2. Re-resolve anchors and compare the current source file set with the stored fingerprint to identify stale, added, deleted or newly bounded material. - `plugins/deep-skills/skills/deep-docs/references/refresh.md:7 (## The dual git-free signal)`
3. Regenerate the stale and new union, carry unaffected material forward, verify, and publish through the same staging path. The orchestrator applies re-snaps from verifier reports. - `plugins/deep-skills/skills/deep-docs/references/refresh.md:7 (## The dual git-free signal)`
4. Rewrite the fingerprint each run; the convergence rule permits promotion to the fast path after clean rounds and falls back if alignment fails. - `plugins/deep-skills/skills/deep-docs/references/refresh.md:40 (## Fingerprint lifecycle - written every run, read on the next)`, `plugins/deep-skills/skills/deep-docs/references/refresh.md:50 (## The convergence model (operational rule))`
