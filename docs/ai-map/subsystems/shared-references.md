<!-- GENERATED - do not hand-edit; regenerate overwrites. Source: deep-docs. -->
<!-- tier-1 subsystem card: loaded on touch. One per boundary. Every claim carries a path:line (symbol) anchor. -->

# shared-references

> **Load when:** editing shared references, the directive-card loader, mix launcher or consistency checker, or tracing model selection and mixed-family helpers · **~tokens:** ~2.8k est
> **Deep ref:** [references/shared-references.md](../references/shared-references.md)

## Purpose

Six shared files have canonical copies in deep-code-review and byte-identical copies across the six deep-skills skills and deep-goal. They define model routing, host fallbacks, artifact layout, directive loading and mixed-family launching; the maintainer checker enforces the copies. - `scripts/check-shared.sh:4 (# Enforces the series-shared-file rule: every shared reference/script is)`; `scripts/check-shared.sh:58 (check_shared() {)`

## Entry points

- Maintainers use `check-shared.sh --shared|--sync|--stale|--all` to compare and validate copies, synchronize them or scan for stale wording. - `scripts/check-shared.sh:13 (# Usage: scripts/check-shared.sh [--shared | --sync | --stale | --all])`
- `load-active-cards.sh <phase>` prints cards whose `owner_phases` contains the exact phase; a missing registry is nonfatal. - `plugins/deep-skills/skills/deep-code-review/scripts/load-active-cards.sh:30 (for card in "$active"/*.md; do)`; `plugins/deep-skills/skills/deep-code-review/scripts/load-active-cards.sh:24 (if [ ! -d "$active" ]; then)`
- Skills read the model map before agent launches; `--max` selects a level and `--mix` a helper family; host fallbacks live in host-affordances. - `plugins/deep-skills/skills/deep-code-review/references/model-map.md:136 (## `--max` - the highest level a run may use)`; `plugins/deep-skills/skills/deep-code-review/references/host-affordances.md:1 (# Host affordances - one place for every cross-assistant fallback)`
- `mix-launch.py` subcommands: `detect`, `merge`, `resolve`, `run`, `batch`, `apply`, `checkpoint`, `revert [--resume]`, `forget`, `cleanup`. - `plugins/deep-skills/skills/deep-code-review/scripts/mix-launch.py:2191 (def main(argv=None):)`; `plugins/deep-skills/skills/deep-code-review/scripts/mix-launch.py:2242 (p.add_argument("--resume", action="store_true"))`

## Key types

- Version 3 model map: `ladder.<tier>.<claude|gpt|grok>`, `_utility_unused`, `stages` and `mix`; a leading `latest:<line>` precedes pinned fallback IDs. - `plugins/deep-skills/skills/deep-code-review/references/model-map.json:5 ("ladder": {)`; `plugins/deep-skills/skills/deep-code-review/references/model-map.json:30 ("mix": {)`
- A sparse repo override changes ladder lists, stage values and permitted mix settings; a named `00-Manifest/model-map.resolved.json` snapshot freezes the merged map and resolved mix. - `plugins/deep-skills/skills/deep-code-review/references/model-map.md:207 (## Repo override)`
- A launcher result's `run.json` holds run metadata, patches, `applied` markers (`pending` until the apply lands, then - when index entries can be read - `head_at_apply` + post-apply entries) and checkpoints (sealed hashes + `post_commands` entries when readable). - `plugins/deep-skills/skills/deep-code-review/scripts/mix-launch.py:1366 (def _apply_pending(meta, run_json, d, cdir, marker, root, patch_path):)`; `plugins/deep-skills/skills/deep-code-review/scripts/mix-launch.py:1390 (def _finalize_pending(meta, run_json, d, cdir, marker, root, patch_path, post):)`; `plugins/deep-skills/skills/deep-code-review/scripts/mix-launch.py:1686 (cp["post_commands"] = entries)`
- Artifacts live under `.deep-skills/<effort>/00-Manifest` through `07-Docs`; the manifest is created by whichever skill first writes the effort. - `plugins/deep-skills/skills/deep-code-review/references/artifact-structure.md:7 (## Directory layout)`; `plugins/deep-skills/skills/deep-code-review/references/artifact-structure.md:57 (## Manifest creation rule)`

## Invariants

- All tiers are reasoning tiers; utility models are never assigned. Each launch binds a resolved model with the host's launch value and reports or records its identity. - `plugins/deep-skills/skills/deep-code-review/references/model-map.md:11 (## Tiers)`; `plugins/deep-skills/skills/deep-code-review/references/model-map.md:185 (## Host binding)`
- Mix flips whole helper fleets (writers included); stage leads stay on base; reviews run on a different family than the stage they review, and a same-family fallback is disclosed. - `plugins/deep-skills/skills/deep-code-review/references/model-map.md:35 (## Mix - running helpers on another model family)`; `plugins/deep-skills/skills/deep-code-review/references/model-map.md:61 (**The reviews rule.** Both reviews always run on a different family than the stage they review: after resolution, plan-review ≠ plan and code-review ≠ implement. The phase table and rotation guarantee it; an override that breaks it is refused (§ Repo override).)`
- The `latest:` floor has one owner, `mix-launch.py resolve`, which also resolves every external launch; an in-session alias host passes the line word and checks the reported ID against that floor. A snapshot holds concrete IDs and is never re-resolved. - `plugins/deep-skills/skills/deep-code-review/references/model-map.md:75 (## Latest entries)`
- Write runs need a repo and an allowlist; a patch touching any path outside it is rejected whole. - `plugins/deep-skills/skills/deep-code-review/scripts/mix-launch.py:1054 (def cmd_run(a):)`; `plugins/deep-skills/skills/deep-code-review/scripts/mix-launch.py:1285 (def collect_and_apply(meta, result, root, wt, cdir, lock, run_id, allow, splits, log):)`
- The applied marker is durable before the tree changes: `pending` is written to `run.json` and the shared record, then `git apply`; `revert` reconciles a cut-short apply (drop if nothing landed, reverse if whole, `revert-conflict` if partial), and `apply`/`checkpoint` refuse a pending group. - `plugins/deep-skills/skills/deep-code-review/scripts/mix-launch.py:1366 (def _apply_pending(meta, run_json, d, cdir, marker, root, patch_path):)`; `plugins/deep-skills/skills/deep-code-review/scripts/mix-launch.py:1695 (def cmd_revert(a):)`
- The repo lock is published by hard-linking a fully written temp file into place (exclusive create where hard links are unsupported, which can briefly expose an empty file); an empty or unparseable lock therefore counts as live until it outlives `DEEP_MIX_LOCK_GRACE` (default 10 s). - `plugins/deep-skills/skills/deep-code-review/scripts/mix-launch.py:568 (def acquire(self, wait_s=None):)`; `plugins/deep-skills/skills/deep-code-review/scripts/mix-launch.py:91 (LOCK_INCOMPLETE_GRACE_S = int(os.environ.get("DEEP_MIX_LOCK_GRACE", "10")))`
- Checkpoint restore skips paths other runs claim in the same worktree; claims from a known other worktree are ignored, an undeterminable one still counts. - `plugins/deep-skills/skills/deep-code-review/scripts/mix-launch.py:1498 (def _claims(d, run_id, root, cdir):)`
- Core skills leave orchestrator-owned files opaque except a named resolved-map snapshot. - `plugins/deep-skills/skills/deep-code-review/references/artifact-structure.md:68 (## Add-on extensions)`

## Data-flow summary

- Base and `--max` → stage and fleet tier → helper family from `--mix` → ladder and access fallback → host binding → reported model and run record. - `plugins/deep-skills/skills/deep-code-review/references/model-map.md:117 (### Base-tier lookup)` → `plugins/deep-skills/skills/deep-code-review/references/model-map.md:169 (## Access fallback)` → `plugins/deep-skills/skills/deep-code-review/references/model-map.md:185 (## Host binding)`
- External helper → result + contained patch → pending marker → apply → finalize → checkpoint / seal around parent commands → commit + `forget`, or `revert` (`revert --resume` after a crash reports `already-committed` when the apply's result is already in a later commit). - `plugins/deep-skills/skills/deep-code-review/scripts/mix-launch.py:1423 (def cmd_apply(a):)` → `plugins/deep-skills/skills/deep-code-review/scripts/mix-launch.py:1586 (def cmd_checkpoint(a):)` → `plugins/deep-skills/skills/deep-code-review/scripts/mix-launch.py:1854 (def _settle_committed(rdir, meta, root, cdir, d, applied, out):)`
- Canonical edit → `--sync` → shared comparison and map validation → stale scan. - `scripts/check-shared.sh:369 (do_sync() {)` → `scripts/check-shared.sh:58 (check_shared() {)` → `scripts/check-shared.sh:416 (check_stale() {)`

## Anchors

| Claim | Anchor |
|---|---|
| Shared copies | `scripts/check-shared.sh:4 (# Enforces the series-shared-file rule: every shared reference/script is)` |
| Checker usage | `scripts/check-shared.sh:13 (# Usage: scripts/check-shared.sh [--shared | --sync | --stale | --all])` |
| Card loader | `plugins/deep-skills/skills/deep-code-review/scripts/load-active-cards.sh:30 (for card in "$active"/*.md; do)` |
| Host fallbacks | `plugins/deep-skills/skills/deep-code-review/references/host-affordances.md:1 (# Host affordances - one place for every cross-assistant fallback)` |
| Launcher commands | `plugins/deep-skills/skills/deep-code-review/scripts/mix-launch.py:2191 (def main(argv=None):)` |
| Revert resume flag | `plugins/deep-skills/skills/deep-code-review/scripts/mix-launch.py:2242 (p.add_argument("--resume", action="store_true"))` |
| Ladder / mix data | `plugins/deep-skills/skills/deep-code-review/references/model-map.json:5 ("ladder": {)` |
| Override and snapshot | `plugins/deep-skills/skills/deep-code-review/references/model-map.md:207 (## Repo override)` |
| Pending marker | `plugins/deep-skills/skills/deep-code-review/scripts/mix-launch.py:1366 (def _apply_pending(meta, run_json, d, cdir, marker, root, patch_path):)` |
| Finalize marker | `plugins/deep-skills/skills/deep-code-review/scripts/mix-launch.py:1390 (def _finalize_pending(meta, run_json, d, cdir, marker, root, patch_path, post):)` |
| Seal post_commands | `plugins/deep-skills/skills/deep-code-review/scripts/mix-launch.py:1686 (cp["post_commands"] = entries)` |
| Lock publish | `plugins/deep-skills/skills/deep-code-review/scripts/mix-launch.py:568 (def acquire(self, wait_s=None):)` |
| Lock grace | `plugins/deep-skills/skills/deep-code-review/scripts/mix-launch.py:91 (LOCK_INCOMPLETE_GRACE_S = int(os.environ.get("DEEP_MIX_LOCK_GRACE", "10")))` |
| Worktree-aware claims | `plugins/deep-skills/skills/deep-code-review/scripts/mix-launch.py:1498 (def _claims(d, run_id, root, cdir):)` |
| Run / containment | `plugins/deep-skills/skills/deep-code-review/scripts/mix-launch.py:1054 (def cmd_run(a):)` |
| Revert | `plugins/deep-skills/skills/deep-code-review/scripts/mix-launch.py:1695 (def cmd_revert(a):)` |
| Already-committed | `plugins/deep-skills/skills/deep-code-review/scripts/mix-launch.py:1854 (def _settle_committed(rdir, meta, root, cdir, d, applied, out):)` |
| Tiers / binding | `plugins/deep-skills/skills/deep-code-review/references/model-map.md:185 (## Host binding)` |
| Latest resolution | `plugins/deep-skills/skills/deep-code-review/references/model-map.md:75 (## Latest entries)` |
| Orchestrator ownership | `plugins/deep-skills/skills/deep-code-review/references/artifact-structure.md:68 (## Add-on extensions)` |
| Sync / stale scan | `scripts/check-shared.sh:369 (do_sync() {)` |
