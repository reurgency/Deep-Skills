# Model map - fixed intelligence tiers, `--max`, `--mix`, and how every agent gets its model

> **Series-shared reference.** Copied **byte-identically** into every deep-* skill's and deep-goal's `references/` directory (the series standalone rule forbids cross-skill references). All copies must stay byte-identical. The series consistency sweep (`scripts/check-shared.sh`, maintainers only) verifies this.

> **Required launch input, not an optional pointer.** Before launching any agent, a skill reads this file and its sibling **`references/model-map.json`**, merges the optional repo override (§ Repo override), resolves every agent's family (§ Family) and model to a full model ID, and sets it **explicitly** on every launch with the host's launch value (§ Host binding). This is the model-tier routing correctness guarantee (`references/host-affordances.md`), not a tunable affordance. It is host-agnostic: the same files resolve on Claude Code, Codex, Cursor, and Copilot.

**Data vs rules.** `model-map.json` is the **only** place model IDs, stage tiers and the mix defaults live: the ladder (per tier, per model family, a `latest:` entry then the pinned current and previous generations), the unused utility equivalents, the `--max` stage table, and the `mix` block (the phase table, the rotation, the family order, each family's ID pattern and CLI). This file holds the **rules** for reading it and never restates an ID. When this file seems to disagree with the JSON about a model, a tier assignment or a mix default, the (merged) JSON wins.

**Which agent gets which tier** is not in this file or the JSON. Each skill keeps its own agent table in its own references (for example deep-code-review `multi-agent.md`, deep-bugfix `clustering-and-diagnosis.md`). Those tables use the fleet notation below.

## Tiers

Three tiers, named by intelligence only, from strongest down:

1. **smartest**
2. **smarter**
3. **smart** - the floor. Nothing in the series runs below it.

**Tiers are fixed to model lines, with pinned IDs as the floor.** A tier always means the same line of models in each family (for example the line its `latest:` entry names), never older than the pinned IDs in its list, whatever model the user's session runs. (They do not shift with the session model.)

**Every tier is a reasoning tier.** Finding, verifying, diagnosing, fixing, planning and documenting all reason; there is no utility-grade task anywhere in the series. The host's small/utility models are recorded in the JSON as `_utility_unused` only so they can be recognised and refused - they are **never** assigned to any agent (§ Binding rules, rule 4).

## The ladder

`ladder.<tier>.<family>` in `model-map.json` is a list of entries for that tier in that model family (`claude`, `gpt`, `grok`). A leading **`latest:<line>`** entry is tried first (§ Latest entries). The **first pinned** entry after it is the current generation, the next pinned entry is the previous generation - the list is also the access-fallback order for that tier (§ Access fallback). Wherever the map, a skill or deep-goal says "current" or "the first entry", it means **the first pinned entry**; a `latest:` token is never shown as a planned model.

Claude entries are host model IDs; GPT entries are Codex model IDs (as `codex debug models` lists them); Grok entries are grok CLI model IDs (as `grok models` lists them). A list may hold more than two pinned entries - for example the newest GPT generation first for accounts that have it - and is always tried in order. Matching against the ladder uses the normalization in § Base-tier lookup.

## Family - whose models a helper uses

Every helper agent resolves its model from **one family's** lists. The default is **base's family** (the session model, § Base): a Claude base reads the `claude` lists, a GPT base reads the `gpt` lists. `--mix` (§ Mix) can assign another family to a phase's helpers; then every helper of that phase reads that family's lists.

If base is not on the ladder (unknown ID), base's family is the host's native family (GPT on Codex and on Copilot running a GPT model; Claude everywhere else - Claude Code, Cursor, Copilot on any other model, any other host) and the skill warns as for a below-floor model (§ Base). Grok is never a native family (no host runs these skills on Grok yet). If the host cannot launch that family, § Access fallback step 5 applies.

## Mix - running helpers on another model family

`--mix=<claude|gpt|grok|multi|off>` (or a phrase: "mix in GPT", "have Grok do the reviews", "use all three model families", "don't mix") runs a phase's **helper agents** on another family's models, at the same level, through that family's command-line program (`mix.cli.<family>`), launched by the skill's own `scripts/mix-launch.py`. The other family needs only its CLI installed and logged in, not these skills.

**What never flips.** The stage lead's own work always stays on base's family: orchestration, synthesis, the scripted pre-pass and containment checks, deep-goal stage leads, interactive deep-plan, and `/breakout` (it continues the conversation). Only helpers flip, and in a flipped phase **all** its helpers flip (no split fleets). Writing helpers (deep-implement phase agents, the deep-bugfix fix agent) may flip; the external writer edits only the files its brief names, and the parent checks the diff, validates and commits - the other CLI never runs git.

**Resolving the mix value** (at launch, before any helper):

1. **`DEEP_MIX_CHILD` is set** in the environment → mix is **off** (no launcher, no vendor line). The launcher sets it in every child, so a skill running inside a helper never mixes again.
2. **Value:** the flag, else the merged map's `mix.default`, else `off` (precedence: flag > `mix.default` > off). `off` is a real value, so an orchestrator can switch a stage off explicitly. An override without `mix` leaves the shipped block, whose default is off.
3. **A value naming base's own family:**
   - from the **flag** → refuse in plain words, nothing runs: "You're already on GPT - pick claude, grok or multi." (naming base's family and the other choices);
   - from **`mix.default`** (a shared team repo used from that family's session) → **off**, with one note line: "This repo's mix setting names GPT, your session's own family - helpers stay on GPT."
4. **Standalone skills:** `--mix=<family>` means "run **my** helpers on that family". The phase table applies only inside deep-goal. A standalone `--mix=multi` uses that skill's own slot in the rotation (below); if that slot is base, warn: "multi puts <stage> on your session's family; name a family (--mix=gpt) to switch it."
5. **Ordered fallback list** `--mix=<family>,<fallback>` (for example `--mix=grok,gpt`): the first available family wins, then base. Only deep-goal writes this form, for a review stage under `multi`.
6. **Detect** the family's CLI (`mix-launch.py detect`). Missing, not logged in, or blocked → § Access fallback step 4b (never a refusal).

**Two-family table** (`--mix=<family>` inside deep-goal): `mix.phases.<stage>` is `base` (the session's family) or `mix` (the named family). The shipped table alternates over the six phase slots - plan base, plan-review mix, implement base, code-review mix, bugfix base, docs mix - so one table stays valid for any session family.

**Rotation** (`--mix=multi`): `mix.rotation` is applied to the six phase slots in order (plan, plan-review, implement, code-review, bugfix, docs) and repeats cyclically; the phase table is ignored. Tokens:

- `base` = the session's family; a family name (`claude`, `gpt`, `grok`) = itself;
- `next` = the first family in `mix.family_order` that isn't base, isn't named **anywhere** in the list and wasn't produced by an earlier `next`.

After expansion the entries must be distinct and the length 2 or 3, so adjacent slots (including last-then-first) always differ. The shipped `["base", "next", "next"]` in a Claude session gives plan Claude, plan-review GPT, implement Grok, code-review Claude, bugfix GPT, docs Grok. An expansion that fails for the session's family (a `next` with nothing left, or a named family equal to base) → refuse at launch, naming `mix.rotation`.

**The reviews rule.** Both reviews always run on a different family than the stage they review: after resolution, plan-review ≠ plan and code-review ≠ implement. The phase table and rotation guarantee it; an override that breaks it is refused (§ Repo override).

**Reviewer fallback order** (reviewers only - plan-review, code-review). A reviewer whose family is unavailable falls back to the first candidate whose family **differs from the stage it reviews**: under `multi`, the other non-base family, then base; under a two-family mix, base. If no candidate differs, it uses base. deep-goal passes this order as `--mix=<family>,<fallback>`; a standalone `multi` reviewer computes it itself. Every other helper (plan, implement, bugfix, docs) falls straight to base (§ Access fallback step 4b). Whenever a review ends up on the same family as the stage it reviews, the card and the report say so plainly: "Code review ran on Claude, the same family that implemented - GPT wasn't available."

**`--mix` through chains.**

- `deep-code-review --triage --fix` does **not** forward `--mix`: a standalone `--mix` applies to the skill it was given to, and the chained bugfix is a separate skill. To mix the fix, say so again ("triage and fix, mixing in GPT for the fix").
- deep-plan's deep-goal hand-off **does** forward the user's `--mix` value, like `--max`: there it means "run this effort mixed", and deep-goal applies its phase table.
- deep-goal forwards every dispatched stage an explicit value - `--mix=<family>` for a flipped stage, **`--mix=off` for every other stage** (inline deep-plan included) - so a repo's `mix.default` never switches on a stage deep-goal left on base. Its triage and re-review dispatches use the code-review family.

**Missing CLI.** A family whose CLI is missing, not logged in, or blocked by the host's sandbox → that phase's helpers use base's family (or the reviewer order), with one warning per run, on the card and in the report: "Codex isn't installed or logged in - plan review and code review will use Claude." The run is never refused for it.

**Vendor notice.** A helper's brief (code, plans, diffs) goes to that family's vendor. **Every run with mix ≠ off prints one line at start**, before any helper launches, whatever the source: "Helpers run on GPT via Codex - code and diffs go to OpenAI (from .deep-skills/model-map.json)." The parenthesis names the source when it is the repo override. Vendors: Claude via Claude Code → Anthropic; GPT via Codex → OpenAI; Grok via the grok CLI → xAI. On deep-goal's card it has its own line and is never trimmed.

## Latest entries

A ladder entry **`latest:<line>`** stands for the newest model of that line the user can run, so a model release needs no map edit. `<line>` is the line word of the family's `mix.lines.<family>.pattern` (`claude-<line>-<ver>`, `gpt-<ver>-<line>`); a pattern with no `<line>` (`grok-<ver>`) has one line named after the family (`latest:grok`). An ID **fits the line** when it matches the pattern with that line, after the normalization in § Base-tier lookup; versions compare as number tuples (`5-2` = `5.2`). With `exclude_suffixed`, an ID with anything after `<ver>` is a variant and never fits. Small and `_utility_unused` models never fit (rule 4).

**Every list keeps its pinned IDs.** A `latest:` entry is only ever the first entry of its list, and the list must also pin at least one ID of the same line.

**The floor - one owner.** The floor of a `latest:<line>` entry is the newest pinned ID of that line in the same list. It is computed only by **`scripts/mix-launch.py resolve`** (`resolve --floor` prints it): when `resolve` can run (a shell, Python 3 and the family's CLI), only pins the account lists count; when it can't, the floor is the newest pinned ID of the line with no account filter (conservative). Every reader uses this one rule; no brief computes a floor or lists an account's models itself.

**Never another tier's pin.** An ID pinned in another tier and absent from this list is never a `latest:` result (so a line entry can't land on a pin another tier owns), while an ID pinned in this list stays eligible (every Grok list pins the same ID).

**Validity order** for a resolved or reported ID against a list:

1. **An exact match to any pinned ID in the list is valid** (the pinned previous generation stays a same-tier fallback).
2. Otherwise, an ID that fits the line counts as that tier **only if its version is ≥ the floor**. Below the floor, it is off the ladder.

**Who resolves it:**

- **External (mix) launches:** always `mix-launch.py resolve`. GPT picks the highest fitting ID `codex debug models` lists, Grok the highest `grok models` lists, each ≥ the floor and never another tier's pin. Claude resolves to the **line word only for an alias launcher** (`claude -p`); for a snapshot or an exact-ID host it resolves to the pinned current ID, because rule 1 forbids an alias as a resolved ID.
- **In-session on an alias host** (Claude Code): the launch value is the line word; the **recorded** identity is the reported full ID, checked against the floor by the validity order.
- **In-session on an exact-ID host** (Codex, Cursor, Copilot): `resolve` when runnable; otherwise the `latest:` entry counts as **not accessible** and § Access fallback moves to the pinned current ID. So a run without mix never *needs* the launcher.
- An entry that resolves to nothing counts as not accessible (§ Access fallback advances).

**Record format:** `<id> (latest:<line>)`. A snapshot (§ Repo override) holds concrete IDs only; a stage given one never re-resolves `latest:`.

## Reasoning effort

Reasoning effort is the host's thinking-level setting (not the effort *slug*, which names a `.deep-skills/<slug>/` directory).

- Where the host's default reasoning effort is **medium or higher**: pass no effort parameter.
- Where the host exposes an effort parameter and its default is **below medium**: set `medium` on every launch.
- Where the host has no effort control: nothing to do.

The same rule applies to an external helper's CLI (the launcher passes `medium` only where that CLI's default is lower). The tier is the model; effort is never used to make up for a lower tier.

## Base

**Base** = the entry model: the model of the session the skill (or deep-goal) was invoked in. Base is also the **orchestrator**. Base decides exactly three things:

1. **Inline work runs on base.** Anything a skill does in the user's own session (interactive deep-plan, synthesis done in-session, a deep-goal stage run inline) uses base - the skill cannot change the session's model.
2. **The default `--max`** is base's tier.
3. **The default family** for every helper (§ Family), and the `base` token in the mix table and rotation (§ Mix).

### Base-tier lookup

Find base's tier by matching the session model's ID against **every list in the merged ladder** (all families; ignore case, treat spaces, hyphens and underscores as equal, and ignore any host-added suffix such as a date or context-size tag). An ID matches a list when it **exactly** matches a pinned entry, or when it fits a `latest:<line>` entry's line with a version ≥ that list's floor (§ Latest entries). Never guess a tier from a family name alone. The same normalization applies to matching a reported model ID (§ Binding rules, rule 5).

| Session model | Base tier |
|---|---|
| Matches a list under `ladder.smartest` | smartest |
| Matches a list under `ladder.smarter` | smarter |
| Matches a list under `ladder.smart` | smart |
| Anything else (a utility model, an older or unknown model) | `smart` for the default `--max`, **plus a warning** |

An ID that matches lists in more than one tier (one ID may be pinned in several tiers) takes the **highest** matching tier.

The warning, in plain words (fill the brackets from the ladder's **pinned** current `smart` entries - never a `latest:` token):

> "Your current model (<id>) is smaller than these skills are built for (<current Claude smart model> / <current GPT smart model> or better). Switch models with /model (or your assistant's model picker) for reliable results."

It is a warning, not a refusal: the skill can't change the session's model.

## `--max` - the highest level a run may use

`--max=<smartest|smarter|smart>` is accepted by deep-goal and by every standalone skill.

- **Default = base's tier.** Standalone skills use the default silently; deep-goal asks when `--max` is absent.
- **Stage tier = `stages.<max>.<stage>`** in the merged JSON. Stage names: `plan` (deep-plan), `plan-review` (deep-plan-review), `implement` (deep-implement), `code-review` (deep-code-review), `bugfix` (deep-bugfix), `docs` (deep-docs).
- **`--max` may launch agents above base.** That is intended: a run started in a smart-tier session with `--max=smartest` launches its helper agents on the stronger models the table names. Inline work still runs on base.
- **Natural-language phrases must name a level word** - "use the smartest models", "keep it to smarter models", "max smart". A bare "max"/"maximum" never means `--max` (in deep-code-review it keeps meaning `--mega`).
- **`--max` and `--mix` are independent:** `--max` picks each helper's level, `--mix` its family.

### `--max` propagates through chains

- `deep-code-review --triage --fix` forwards `--max=<x>` to the chained deep-bugfix run.
- deep-goal passes `--max=<x>` in every dispatched stage's flags, so each stage's fleet resolves exactly as it would standalone. deep-goal's triage dispatch and re-review rounds 2+ use the `code-review` stage tier.
- deep-plan's deep-goal hand-off (step 9) forwards `--max=<x>` when deep-plan was given one.

### Hosts without background subagents

Where a host can't run a stage lead as a background agent, deep-goal runs each stage's lead inline, in sequence. Then **only the stage leads run on base**; fleets inside a stage still get their `--max` models wherever the host binds a model per agent (all four hosts can; on VS Code Copilot a fleet may fall back to one agent, and a fleet that falls back to one agent still runs that agent on the helper family - the launcher runs it like any external helper). The run records base as the model for each inline-led stage, and the user is told in plain words: "This assistant runs each step in your current session (<base id>). Helper agents inside a step still use the model level you chose."

## Fleet notation (internal)

Each skill's agent table gives every agent one of these. **This notation is for skill references only** - never show it to users (§ Plain words).

| Notation | Means |
|---|---|
| `stage` | the stage tier (`stages.<max>.<stage>`) |
| `one down` | one tier below the stage tier, floor `smart` |
| `two down` | two tiers below the stage tier, floor `smart` |
| `max` | the `--max` tier itself - used only where an agent table says so |

Then resolve the tier to a model ID from the ladder (the helper's family, § Family) and apply § Access fallback.

## Access fallback

The user's **access** (their plan or org may block a model, or the other family's CLI may be missing) is the only thing the environment changes. For each agent, steps 1-4 run **within the helper's family**:

1. Try the tier's list in order: a leading `latest:` entry (§ Latest entries - not accessible when it can't be resolved), then the current-generation (first pinned) ID.
2. Then the **same tier's** previous-generation (next pinned) ID.
3. Then step down one tier and repeat (latest, current, then previous) - down to the floor `smart`.
4. If nothing at or below the tier is accessible, collapse **up** to the nearest accessible tier.

   **4b. A helper whose family ≠ base** with nothing accessible in that family (or its CLI missing, not logged in, or blocked by the host's sandbox): a **reviewer** tries its ordered fallback (§ Mix, reviewer fallback order) first; every other helper re-resolves in **base's family** from step 1. Record it as `<id> (fallback from <family>: <reason>)` (for example `(fallback from gpt: codex not logged in)`) and warn once per run (§ Mix, missing CLI).
5. If no ladder model in base's family is accessible at any tier (after 4b): a small/utility base (rule 4) → refuse, with the below-floor warning wording plus "no supported model is available to launch helper agents" (nothing below overrides this). Any other base → one sanctioned launch on base, exempt from rule 5's relaunch and from § Host binding's same-launch-value and set-aside/discard rules. If earlier attempts set any off-ladder output aside (§ Host binding), the **first one set aside** is the step-5 result - no new launch. Otherwise launch once on base - its full ID on an exact-ID host, its family word on an alias host, or inherit the session model where the host allows only that (the one sanctioned exception to rule 2); a reported small model, or that launch rejected as unavailable or unauthorized, → refuse (rule 4 wording, or "no supported model is available to launch helper agents"). Record `<reported id> (fallback: no ladder model accessible)` (no report or `unknown` → `<base id> (unverified - launched as <launch value>; fallback: no ladder model accessible)`) and present the run as degraded.

**Detection is try-and-fall-back:** launch with the candidate; a launch the host (or the other family's CLI) rejects as unavailable or unauthorized moves to the next candidate (a schema or validation rejection is a binding error - § Host binding - not unavailability). Never pre-guess what the user can access.

**Record the model actually used.** Every run records, in its report header, `Base: <id> · Max: <tier> · Models: <role> <id>, …`, with any fallback noted (`<id> (fallback from <id>)`, `<id> (fallback from <family>: <reason>)`, `<id> (latest:<line>)`, or `<id> (host substituted for <id>)` when the host ran a different tier - § Host binding). deep-goal writes the same into `pipeline.md` and its run report. A degraded run is allowed - it is the user's best - but it is never presented as equal to a full-access run.

## Host binding

The ladder ID is the model's **identity**: what is resolved, recorded and verified. The **launch value** is what the host's per-agent model setting accepts. Each host:

- **Claude Code:** the Agent tool's `model` accepts family aliases only (`fable`, `opus`, `sonnet`; RE-VERIFY per release). The launch value is the line word of the resolved entry (the token after `claude-`, or after `latest:`). It is never `haiku`, whatever the tier. Pass it explicitly on every launch, built-in types included (rule 3). Because the host resolves the alias, verification is mandatory: every launch carries the model report (below), then rule 5 applies. The plugins ship no `.claude/agents/*.md` files, so full-ID pinning is not available on this host today.
- **Codex, Cursor, Copilot:** the launch value is the resolved ID itself, in the host's per-agent `model` field (RE-VERIFY per host, especially GPT display names, § The ladder).
- **External CLI (mix):** the launch value is the resolved concrete ID (or, for `claude -p`, the line word), passed by `scripts/mix-launch.py run`; skills never build a CLI command line themselves. Verification uses the launcher's `reported_model`: Claude's `modelUsage`, Grok's `model` field; Codex reports none, so on Codex the pin counts as verified (Codex refuses an unknown ID rather than swapping it) and is recorded `<id> (pinned - codex reports no model)`. The brief's model-report line is still appended and stripped.

**Model report.** Every brief the orchestrator gives a launched agent (finder, verifier, diagnose/fix/proof agent, explorer, deep-goal stage lead) ends with this line, appended verbatim after the brief's own output contract: *'After everything else in your final response, add one last line: `MODEL: <your exact model ID>` - the ID from your own system context, not any ID this brief names; if your context names no model ID, write `MODEL: unknown`.'* The line sits **outside** any fixed output format the brief requires. The orchestrator reads it and strips it before parsing or assembling that format (verdict blocks, card verdicts, proof verdicts). The **reported ID** is the model that ran: compare it with the resolved ID (normalization: § Base-tier lookup) and apply rule 5 and the Verified-ID classification paragraph below. Where host transcript metadata (or the launcher's `reported_model`) names the model, that metadata substitutes for the line. `MODEL: unknown`, or neither line nor metadata present → record `<resolved id> (unverified - launched as <launch value>)` and continue (never relaunch for a missing or unknown report). This convention applies on every host and is mandatory where the launch value is an alias.

**Binding errors are not access errors.** A launch the host rejects because the value fails its schema or validation (not an allowed value, malformed) is a binding error. Correct the launch value per this section and relaunch, **at most once per candidate.** If this section defines no other launch value for that candidate, or the corrected value is also rejected, the candidate counts as **not accessible on this host** and § Access fallback advances, recorded as `<id> (binding error: <rejected value>)`. If every candidate, step 5 included, ends this way, refuse, naming the host and the rejected values (a host-binding defect, reported for the HOSTS matrix). Short of that exit, a binding error never counts as unavailable and never advances § Access fallback. Only an access, authorization or model-not-available rejection advances it.

**Verified-ID classification (and alias hosts' previous generation).** On an alias host, one alias stands for a whole tier, so step 2 (same tier, previous generation) cannot be selected. The alias's own resolution is that tier's single candidate. A reported ID that differs from the resolved ID is classified - on an alias host at once, on an exact-ID host after rule 5's one relaunch also mismatches: on the merged ladder in the helper's family (by § Latest entries' validity order) and not small → compare its tier with the attempted candidate's tier: **same tier** → valid; record `<reported id> (fallback from <resolved id>)`. **Lower tier** → valid only where it is the candidate § Access fallback would try next (always on an alias host, where step 2 cannot be selected); record `<reported id> (host substituted for <resolved id>)`. On an exact-ID host, a lower tier whose same-tier previous generation is untried → that candidate counts as not accessible: discard the output. **Higher tier** → valid only if not above `--max` (§ `--max`); record `<reported id> (host substituted for <resolved id>)`. Above `--max` → that candidate counts as not accessible: discard the output. Small → that tier counts as not accessible on this host: discard the output. Off the ladder (not small; below the floor counts as off) → that tier counts as not accessible on this host: **set the output aside** (step 5 may use it). Either way, continue § Access fallback at the next candidate (on an alias host, the next tier's alias; no relaunch with the same launch value, step 5 excepted). No model report, `MODEL: unknown` or no metadata → record `<resolved id> (unverified - launched as <launch value>)` (Model report paragraph above).

## Binding rules

1. **Resolve to the FULL model ID, never to an alias.** The resolved ID is what every run records and verifies; the value passed at launch follows § Host binding. Where any skill says "pass/bind the full model ID, never an alias", read it this way. A `latest:` entry resolves to a concrete ID (§ Latest entries); on an alias host the recorded identity is the reported full ID. A bare alias like `opus` is resolved by the host, not by this map: a calibration run that launched its finders with the `opus` alias silently got Opus 4.6, below the tier it was meant to run at - which is why an alias launch is always verified (rule 5, § Host binding).
2. **Set the model explicitly on every agent launch** (the host's per-agent model parameter). Never rely on inheritance from the session or on a host default.
3. **Built-in agent types need the explicit model too.** Some hosts' built-in agent types carry their own default model - for example Claude Code's `Explore` type defaults to a small model (RE-VERIFY per host release). Every launch of such a type (exploration in deep-plan, plan-review dimensions, a single-agent review) passes the tier's model explicitly.
4. **Small models never appear - any tier, any stage, any agent, any host, any family.** The `_utility_unused` entries and the host's other small models (Haiku, GPT-mini, GPT-nano, Luna, Grok variant builds and the like) are never assigned and never resolve from a `latest:` entry. A calibration run whose finders silently routed to Haiku reported 0 Blockers and 0 Majors on a diff with two known Criticals - worse than no review, because it ships false confidence.
5. **Detection → discard + relaunch, once.** If an agent's model report (§ Host binding) or transcript shows it ran on a different model than the one this map resolved for it (other than a recorded access fallback), discard its output and relaunch with the model set explicitly - **at most once per candidate, on every host**, and not at all on an alias host (the same alias resolves the same way). If the relaunch also mismatches (or, on an alias host, at once), classify the reported ID per § Host binding (Verified-ID classification) instead of relaunching again. A missing or `unknown` report is recorded unverified, never relaunched. § Access fallback step 5 is exempt.

## Repo override

A repository can repin a model, move a stage's tier or set its mix defaults without touching plugin files, by adding **`.deep-skills/model-map.json`** at the repo root (beside the effort directories). It is optional; when absent, the shipped JSON is used as is. Every skill - and deep-goal - reads it **at launch, before any agent is launched**. A future Deep Dashboard edits only this file. This section is the human-readable rule; `scripts/mix-launch.py merge` is its one machine implementation.

**Exception - a stage launched with a resolved-map snapshot.** An orchestrator that resolves the map once for a whole run may freeze it as **`.deep-skills/<effort>/00-Manifest/model-map.resolved.json`** (the whole merged map - `map_version`, `ladder`, `_utility_unused`, `stages`, `mix` - same schema, plus a `_source` key) and name that file to the stage - in its briefing, or, for a skill it runs inline, in the invocation. In a snapshot the ladder holds **concrete IDs**: every `latest:` entry is replaced by its resolution (or by the first pinned entry, noted `(latest:<line> not resolved - pinned)`), the pinned fallbacks are kept, and every family in `mix.family_order` is present. It also carries the non-underscore key **`mix_resolved`** (the resolved mix value, its source, the per-stage families and the detected CLIs). A stage given a snapshot that way uses the snapshot as its merged map, in place of the shipped `model-map.json` and this override: the snapshot was validated when it was written, so the stage does not re-read, re-merge or re-validate either file, never re-resolves `latest:`, and never refuses over them. It reads its family from the `--mix` flag the orchestrator passed and its IDs from the snapshot ladder. A snapshot without `mix_resolved` (written before mix existed) means mix off. If the named snapshot is missing, unreadable or not valid JSON, stop with a blocker naming its path; never fall back to the shipped map or this override (the orchestrator owns its repair). Everything else in this file (tiers, `--max`, `--mix`, fleet notation, binding rules, host binding) applies unchanged.

**Same schema, sparse.** Only the keys you want to change. Example - run docs on the smarter tier when `--max=smartest`, and mix in GPT by default:

```json
{ "stages": { "smartest": { "docs": "smarter" } }, "mix": { "default": "gpt" } }
```

**Merge at key granularity:**

- `ladder.<tier>.<family>` in the override **replaces that whole list** (`latest:` entry, then current, then previous, as in the shipped file).
- `stages.<max>.<stage>` in the override **replaces that one value**.
- `mix.default` and `mix.phases.<stage>` each **replace that one value**; `mix.rotation` **replaces the whole list**.
- Every key the override doesn't name keeps its shipped value; an override without `mix` keeps the shipped mix block (default off). Keys starting with `_` are documentation and ignored everywhere.

**Validate at launch; on any failure refuse** with a message naming the key, the file (`.deep-skills/model-map.json`), and the valid values:

1. The file must parse as JSON.
2. Top-level keys: only `map_version`, `ladder`, `stages`, `mix` (plus `_` keys). **Per-agent fleet tables are not overridable** - they live in each skill. `mix_resolved` is accepted **only in a snapshot file**, never in the override or the shipped map.
3. Tiers (`ladder.<tier>`) and max levels (`stages.<max>`) are one of `smartest`, `smarter`, `smart`. No new tiers. Family keys under `ladder.<tier>` are `claude`, `gpt` and `grok` only (`map_version` 3); any other key → refuse.
4. The stage roster is fixed: `plan`, `plan-review`, `implement`, `code-review`, `bugfix`, `docs`. A stage's value is one of the three tiers.
5. A stage's tier may not exceed its max (`stages.smart.docs = "smartest"` → refuse).
6. Each ladder list is a non-empty list of non-empty entries; none may be a small/utility model. A `latest:<line>` entry may appear only first, and the list must also pin at least one ID of that line (its floor). An ID or `latest:` token may appear in several tiers; base-tier lookup takes the highest, and the floor rule keeps `latest:` results unambiguous.
7. `mix` keys: only `default`, `phases`, `rotation`. `mix.lines`, `mix.cli` and `mix.family_order` are not overridable. `default` is one of `claude`, `gpt`, `grok`, `multi`, `off`. `phases.<stage>` uses the fixed stage roster, each value `base` or `mix`.
8. **The reviews rule** on the merged phase table: plan-review must differ from plan, and code-review from implement (one `base`, the other `mix`). Refusal in plain words: "code review must use a different model family than implementation" (or "plan review … than planning").
9. `rotation` is a list of 2-3 tokens from `base`, `next`, `claude`, `gpt`, `grok`, distinct after expansion (§ Mix); a list that can't expand to distinct entries for any session family → refuse. Expansion for the actual session's family is checked again at launch.

**The base-tier lookup uses the merged ladder**, so an overridden ID maps to the tier it was placed in.

## Plain words in user-facing text

`stage` / `one down` / `two down` / `max` are internal notation, as is "mix slot". Anything a user reads - flag descriptions, `argument-hint`, warnings, launch cards, reports, READMEs, training pages, the website - uses plain sentences, family names and real model names: "the quality checker runs on <model name>", "helpers on GPT: plan review, code review, docs", never "one down" or "mix slot".

## Updating for a new release

*Maintainers only; end users never edit plugin files - a repo that wants different models uses § Repo override.*

1. A new model of an existing line needs **no edit**: its list's `latest:` entry picks it up. To move the pinned floor, edit the ladder in the canonical `model-map.json` (the copy under `plugins/deep-skills/skills/deep-code-review/references/`): add the new pin right after the `latest:` entry and keep the outgoing current pin as the previous generation.
2. Run `scripts/check-shared.sh --sync` to copy it to every skill, then `scripts/check-shared.sh --all`.
3. Update display copies (READMEs, HOSTS, training pages, website) by hand; `--stale` finds leftovers.
