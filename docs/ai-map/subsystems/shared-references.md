<!-- GENERATED - do not hand-edit; regenerate overwrites. Source: deep-docs. -->
<!-- tier-1 subsystem card: loaded on touch. One per boundary. Every claim carries a path:line (symbol) anchor. -->

# shared-references

> **Load when:** editing shared references, the directive-card loader, mix launcher or consistency checker, or tracing model selection and mixed-family helpers · **~tokens:** ~2.2k est
> **Deep ref:** [references/shared-references.md](../references/shared-references.md)

## Purpose

Six shared files have canonical copies in deep-code-review and byte-identical copies across the six deep-skills skills and deep-goal. They define model routing, host fallbacks, artifact ownership, directive loading and mixed-family launching. - `scripts/check-shared.sh:4 (# Enforces the series-shared-file rule: every shared reference/script is)`

## Entry points

- Maintainers use `check-shared.sh --shared|--sync|--stale|--all` to compare and validate copies, synchronize them or scan for stale wording. - `scripts/check-shared.sh:13 (# Usage: scripts/check-shared.sh [--shared | --sync | --stale | --all])`
- `load-active-cards.sh <phase>` prints cards whose `owner_phases` contains the exact phase; a missing registry is nonfatal. - `plugins/deep-skills/skills/deep-code-review/scripts/load-active-cards.sh:30 (for card in "$active"/*.md; do)`
- Skills read the model map before agent launches; `--max` selects a level and `--mix` selects a helper family. - `plugins/deep-skills/skills/deep-code-review/references/model-map.md:136 (## `--max` - the highest level a run may use)`
- Invoke `mix-launch.py` through a Python interpreter for `detect`, `merge`, `resolve`, `run`, `batch`, `apply`, `checkpoint`, `revert`, `forget` and `cleanup`. - `plugins/deep-skills/skills/deep-code-review/scripts/mix-launch.py:1976 (def main(argv=None):)`

## Key types

- Version 3 model map: `ladder.<tier>.<claude|gpt|grok>`, `_utility_unused`, `stages` and `mix`; a leading `latest:<line>` precedes pinned fallback IDs. - `plugins/deep-skills/skills/deep-code-review/references/model-map.json:5 ("ladder": {)`; `plugins/deep-skills/skills/deep-code-review/references/model-map.json:30 ("mix": {)`
- A sparse repo override changes ladder lists, stage values and permitted mix settings; a named `00-Manifest/model-map.resolved.json` snapshot freezes the merged map and resolved mix. - `plugins/deep-skills/skills/deep-code-review/references/model-map.md:207 (## Repo override)`
- Artifacts live under `.deep-skills/<effort>/00-Manifest` through `07-Docs`; the manifest is created by whichever skill first writes the effort. - `plugins/deep-skills/skills/deep-code-review/references/artifact-structure.md:7 (## Directory layout)`; `plugins/deep-skills/skills/deep-code-review/references/artifact-structure.md:57 (## Manifest creation rule)`

## Invariants

- All tiers are reasoning tiers; utility models are never assigned. Each launch explicitly binds a resolved model using the host's launch value, and reports or records its identity; the one exception is access-fallback step 5, which may inherit the session model where a host allows nothing else. - `plugins/deep-skills/skills/deep-code-review/references/model-map.md:11 (## Tiers)`; `plugins/deep-skills/skills/deep-code-review/references/model-map.md:185 (## Host binding)`
- Mix affects whole helper fleets, including permitted writers; stage leads and inline work stay on base. A child has mix disabled, and the parent checks external writers' changes. - `plugins/deep-skills/skills/deep-code-review/references/model-map.md:35 (## Mix - running helpers on another model family)`
- The review family must differ from the family of the stage reviewed when the mix plan is resolved. Unavailable CLIs trigger fallback and a warning; a same-family review after fallback is disclosed. - `plugins/deep-skills/skills/deep-code-review/references/model-map.md:61 (**The reviews rule.** Both reviews always run on a different family than the stage they review: after resolution, plan-review ≠ plan and code-review ≠ implement. The phase table and rotation guarantee it; an override that breaks it is refused (§ Repo override).)`
- `latest:` resolution has one owner, the launcher; a snapshot contains concrete IDs and is never re-resolved. A missing or invalid named snapshot blocks the stage. - `plugins/deep-skills/skills/deep-code-review/references/model-map.md:75 (## Latest entries)`; `plugins/deep-skills/skills/deep-code-review/references/model-map.md:207 (## Repo override)`
- Write launches require an allowlist; changes outside it are refused. Checkpoint and seal preserve later edits when reverting command output. - `plugins/deep-skills/skills/deep-code-review/scripts/mix-launch.py:1016 (def cmd_run(a):)`; `plugins/deep-skills/skills/deep-code-review/scripts/mix-launch.py:1244 (def collect_and_apply(meta, result, root, wt, cdir, lock, run_id, allow, splits, log):)`; `plugins/deep-skills/skills/deep-code-review/scripts/mix-launch.py:1568 (def _seal_checkpoint(rdir, meta, root, cdir, group, cps, out):)`
- Core skills leave orchestrator-owned files opaque except for a named resolved-map snapshot. - `plugins/deep-skills/skills/deep-code-review/references/artifact-structure.md:68 (## Add-on extensions)`

## Data-flow summary

- Base and `--max` → stage and fleet tier → helper family from `--mix` → ladder and access fallback → host binding → reported model and run record. - `plugins/deep-skills/skills/deep-code-review/references/model-map.md:117 (### Base-tier lookup)` → `plugins/deep-skills/skills/deep-code-review/references/model-map.md:169 (## Access fallback)` → `plugins/deep-skills/skills/deep-code-review/references/model-map.md:185 (## Host binding)`
- External helper → result and contained patch → optional group apply → checkpoint before parent commands and seal afterward → revert or forget. - `plugins/deep-skills/skills/deep-code-review/scripts/mix-launch.py:1016 (def cmd_run(a):)` → `plugins/deep-skills/skills/deep-code-review/scripts/mix-launch.py:1345 (def cmd_apply(a):)` → `plugins/deep-skills/skills/deep-code-review/scripts/mix-launch.py:1502 (def cmd_checkpoint(a):)`
- Canonical edit → `--sync` → shared comparison and map validation → stale scan. - `scripts/check-shared.sh:369 (do_sync() {)` → `scripts/check-shared.sh:58 (check_shared() {)` → `scripts/check-shared.sh:416 (check_stale() {)`

## Anchors

| Claim | Anchor |
|---|---|
| Shared copies | `scripts/check-shared.sh:4 (# Enforces the series-shared-file rule: every shared reference/script is)` |
| Checker usage | `scripts/check-shared.sh:13 (# Usage: scripts/check-shared.sh [--shared | --sync | --stale | --all])` |
| Card loader | `plugins/deep-skills/skills/deep-code-review/scripts/load-active-cards.sh:30 (for card in "$active"/*.md; do)` |
| Model levels | `plugins/deep-skills/skills/deep-code-review/references/model-map.md:136 (## `--max` - the highest level a run may use)` |
| Launcher commands | `plugins/deep-skills/skills/deep-code-review/scripts/mix-launch.py:1976 (def main(argv=None):)` |
| Ladder | `plugins/deep-skills/skills/deep-code-review/references/model-map.json:5 ("ladder": {)` |
| Mix data | `plugins/deep-skills/skills/deep-code-review/references/model-map.json:30 ("mix": {)` |
| Override and snapshot | `plugins/deep-skills/skills/deep-code-review/references/model-map.md:207 (## Repo override)` |
| Artifact layout | `plugins/deep-skills/skills/deep-code-review/references/artifact-structure.md:7 (## Directory layout)` |
| Manifest creation | `plugins/deep-skills/skills/deep-code-review/references/artifact-structure.md:57 (## Manifest creation rule)` |
| Tiers | `plugins/deep-skills/skills/deep-code-review/references/model-map.md:11 (## Tiers)` |
| Binding | `plugins/deep-skills/skills/deep-code-review/references/model-map.md:185 (## Host binding)` |
| Mix | `plugins/deep-skills/skills/deep-code-review/references/model-map.md:35 (## Mix - running helpers on another model family)` |
| Review rule | `plugins/deep-skills/skills/deep-code-review/references/model-map.md:61 (**The reviews rule.** Both reviews always run on a different family than the stage they review: after resolution, plan-review ≠ plan and code-review ≠ implement. The phase table and rotation guarantee it; an override that breaks it is refused (§ Repo override).)` |
| Latest resolution | `plugins/deep-skills/skills/deep-code-review/references/model-map.md:75 (## Latest entries)` |
| Run | `plugins/deep-skills/skills/deep-code-review/scripts/mix-launch.py:1016 (def cmd_run(a):)` |
| Containment | `plugins/deep-skills/skills/deep-code-review/scripts/mix-launch.py:1244 (def collect_and_apply(meta, result, root, wt, cdir, lock, run_id, allow, splits, log):)` |
| Apply | `plugins/deep-skills/skills/deep-code-review/scripts/mix-launch.py:1345 (def cmd_apply(a):)` |
| Checkpoint | `plugins/deep-skills/skills/deep-code-review/scripts/mix-launch.py:1502 (def cmd_checkpoint(a):)` |
| Seal | `plugins/deep-skills/skills/deep-code-review/scripts/mix-launch.py:1568 (def _seal_checkpoint(rdir, meta, root, cdir, group, cps, out):)` |
| Orchestrator ownership | `plugins/deep-skills/skills/deep-code-review/references/artifact-structure.md:68 (## Add-on extensions)` |
| Base lookup | `plugins/deep-skills/skills/deep-code-review/references/model-map.md:117 (### Base-tier lookup)` |
| Fallback | `plugins/deep-skills/skills/deep-code-review/references/model-map.md:169 (## Access fallback)` |
| Sync | `scripts/check-shared.sh:369 (do_sync() {)` |
| Comparison | `scripts/check-shared.sh:58 (check_shared() {)` |
| Stale scan | `scripts/check-shared.sh:416 (check_stale() {)` |
