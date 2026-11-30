<!-- GENERATED - do not hand-edit; regenerate overwrites. Source: deep-docs. -->
<!-- tier-1 subsystem card: loaded on touch. One per boundary. Every claim carries a path:line (symbol) anchor. -->

# packaging

> **Load when:** changing plugin manifests, versions, installation, host support, model-mix distribution, or the shared-file sweep · **~tokens:** ~1.5k est

## Purpose

Distributes one set of skill bodies through thin host-specific manifests, with deep-goal as a separately installed add-on. - `plugins/deep-skills/HOSTS.md:1 (# Hosts & distribution - installing deep-skills across assistants)`, `plugins/deep-goal/HOSTS.md:1 (# Hosts & distribution - deep-goal (add-on plugin))`

## Entry points

- The marketplace lists deep-skills and deep-goal at their plugin directories. - `.claude-plugin/marketplace.json:16 ("source": "./plugins/deep-skills",)`, `.claude-plugin/marketplace.json:24 ("source": "./plugins/deep-goal",)`
- Codex and Cursor manifests point to `./skills/`; Claude uses its plugin manifest. - `plugins/deep-skills/.codex-plugin/plugin.json:11 ("skills": "./skills/",)`, `plugins/deep-goal/.cursor-plugin/plugin.json:12 ("skills": "./skills/")`, `plugins/deep-skills/HOSTS.md:75 (### Claude Code (reference host - shipped))`
- Claude installs from `reurgency/marketplace`; Codex and Cursor commands remain marked RE-VERIFY. Copilot CLI uses the Claude marketplace; VS Code uses skill paths. - `plugins/deep-skills/HOSTS.md:75 (### Claude Code (reference host - shipped))`, `plugins/deep-skills/HOSTS.md:83 (### Codex (manifest authored - gate pending))`, `plugins/deep-skills/HOSTS.md:95 (### Cursor (manifest authored - gate pending))`, `plugins/deep-skills/HOSTS.md:106 (### GitHub Copilot - CLI (reuses the Claude marketplace))`, `plugins/deep-skills/HOSTS.md:114 (### GitHub Copilot - VS Code editor (file-based; no marketplace))`
- Third-party plugins require explicit updates; update deep-skills before deep-goal. - `plugins/deep-skills/HOSTS.md:120 (## Updating)`
- Maintainers use `scripts/check-shared.sh` with `--shared`, `--sync`, `--stale`, or `--all`; it is not shipped. - `scripts/check-shared.sh:2 (# check-shared.sh - maintainers only; NOT shipped (no plugin manifest references it).)`, `scripts/check-shared.sh:13 (# Usage: scripts/check-shared.sh [--shared | --sync | --stale | --all])`

## Key types

- Marketplace metadata and both plugins are version 0.4.0; deep-goal requires deep-skills 0.4.0 or later, never the reverse. - `.claude-plugin/marketplace.json:7 ("version": "0.4.0")`, `.claude-plugin/marketplace.json:17 ("version": "0.4.0",)`, `.claude-plugin/marketplace.json:25 ("version": "0.4.0",)`, `plugins/deep-goal/HOSTS.md:1 (# Hosts & distribution - deep-goal (add-on plugin))`
- The host matrix covers fan-out, per-agent model selection and other affordances; Copilot/VS Code fleets have a sequential fallback. Deep-goal uses inline sequential stage dispatch on Codex, Cursor and Copilot. - `plugins/deep-skills/HOSTS.md:59 (## Capability matrix (from official docs; ✓ = documented, ⚠ = degrade, gate = verify empirically))`, `plugins/deep-goal/HOSTS.md:11 (## Capability matrix (conductor-relevant; ✓ = designed/verified, ⚠ = degrade, gate = verify empirically))`
- `--mix=<claude|gpt|grok|multi|off>` selects another family for helpers; the stage lead stays in the session. A repo can set `mix.default`. - `plugins/deep-skills/HOSTS.md:30 (## Model mix (\`--mix\`) - helpers on another model family)`
- In deep-goal, `multi` rotates families across stages; a configuration where a review uses the family of the stage it reviews is refused at launch; at run time an unavailable CLI can still drop a review helper to the session's family, which the run reports. - `plugins/deep-goal/HOSTS.md:26 (## Model mix)`, `plugins/deep-goal/README.md:103 (- **A named family that is your own** (\`--mix=claude\` in a Claude session) is refused: pick another one, or \`multi\`. A repo default naming your own family just turns mix off.)`, `plugins/deep-goal/README.md:105 (- **Customizing:** \`mix.phases\` picks \`base\` or \`mix\` per stage, and \`mix.rotation\` sets the \`multi\` order (e.g. \`["base","grok","gpt"]\`). A table that breaks the reviews rule is refused at launch.)`

## Invariants

- Keep `skills/` and `directives/` as siblings so each plugin's self-locating directive loader resolves its own registry. - `plugins/deep-skills/HOSTS.md:9 (## The vendoring invariant (why directives live next to skills))`, `plugins/deep-goal/HOSTS.md:7 (## The vendoring invariant (unchanged from core))`
- Do not fork skill bodies or shared references by host; route host-specific affordances and bind helper models through the shared map. Host commitment requires the empirical M3 gate. - `plugins/deep-skills/HOSTS.md:147 (## Maintainer rules (the standalone / single-source contract))`, `plugins/deep-skills/HOSTS.md:7 (> **Status - schema/capability gates are DEFERRED.** The manifests here were authored against each host's official marketplace docs (mid-2026) but the **empirical capability-verification gate (M3)** - install on the host, run a full \`deep-plan → deep-code-review\` cycle, and confirm (a) load + NL/slash invocation, (b) parallel fan-out actually runs, (c) per-agent model selection binds - every launched agent actually runs on the model (full ID verified) the shared model map (\`references/model-map.json\` + \`model-map.md\`) resolves for it, including \`--max\` and the access fallback - has **not** been run. Run it per host before treating that host as committed. Items marked **RE-VERIFY** are schema/command details that move fast and must be re-checked against current docs at install time.)`
- Six shared files have seven byte-identical copies; edit the deep-code-review canonical copy and sweep all copies. The launcher must retain its executable bit. - `plugins/deep-skills/HOSTS.md:147 (## Maintainer rules (the standalone / single-source contract))`, `plugins/deep-goal/HOSTS.md:76 (## Maintainer rules (inherited, plus one))`
- Mixed helpers need a shell, Python and the target CLI; missing access falls back with a warning, and runs disclose that briefs go to the vendor. Grok and Windows paths remain untested. - `plugins/deep-skills/HOSTS.md:30 (## Model mix (\`--mix\`) - helpers on another model family)`

## Data-flow summary

- Marketplace source → plugin root → host skill discovery, with directives alongside skills. The marketplace name is `deep-skills`, while documented install commands use `reurgency`. - `.claude-plugin/marketplace.json:3 ("name": "deep-skills",)`, `.claude-plugin/marketplace.json:16 ("source": "./plugins/deep-skills",)`, `plugins/deep-skills/HOSTS.md:9 (## The vendoring invariant (why directives live next to skills))`, `plugins/deep-skills/HOSTS.md:75 (### Claude Code (reference host - shipped))`
- Canonical shared files → `--sync` copies → `--shared` compares and validates the model map; `--stale` checks old wording. The shared-references boundary owns launcher and model-map details. - `scripts/check-shared.sh:13 (# Usage: scripts/check-shared.sh [--shared | --sync | --stale | --all])`, `plugins/deep-skills/HOSTS.md:147 (## Maintainer rules (the standalone / single-source contract))`

## Anchors

<!-- Every anchor above is re-resolved by anchor-verify (symbol-primary, ±5-line re-snap).
     A drifted/over-budget anchor blocks publish. This list is the card's full anchor set. -->
| Claim | Anchor |
|---|---|
| All anchors | inline above; none omitted |
