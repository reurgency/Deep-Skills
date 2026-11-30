# Multi-agent review (`--multi-agent` / `/multi-agent`)

Parallel review: one fresh agent per dimension, then a synthesis pass. Trades tokens for breadth and independence - four agents can't anchor on each other the way one agent's single pass can. Use for large or multi-phase plans, or whenever the user asks.

## Fan-out

Before fan-out, read `references/model-map.md` (rules) and `references/model-map.json` (data, merged with any `.deep-skills/model-map.json` repo override) and bind each agent's tier (the **Tier** column below) to a concrete full model ID in the helper family (base's family, unless `--mix` flips this review - § Helper family), set explicitly at launch with the host's launch value (`references/model-map.md` § Host binding; never a host default or a guessed alias) - the model-routing correctness guarantee in `references/host-affordances.md` applies to every fleet. Tiers use the map's fleet notation: **`stage`** = this review's stage tier (`stages.<max>.plan-review`, where `--max` defaults to base's tier - SKILL.md § Flags); **`one down`** = one tier below it, floor `smart`. These tiers are judgment calls, not yet benchmarked the way deep-code-review's finder tiers are.

Launch the dimension agents **in parallel** - one message, multiple `Agent` tool calls - each with the plan text, its single dimension brief, codebase read access, and the user-preference pointers, ending with the model-report line (`references/model-map.md` § Host binding). None of them gets the planning transcript.

| Agent | Dimension brief | Tier |
|---|---|---|
| **codebase-duplication** | Lens B #3-#5: duplicate behavior, overlapping behavior, conflicts. Heavy codebase exploration; name existing implementations with paths. | one down |
| **patterns-and-practices** | Lens B #1-#2: best-practices, conventions, off-pattern approaches vs how the repo already does similar things. | one down |
| **user-alignment** | Lens A: choice, taste, style, knowledge fit, coherence - against memory/`feedback_*`/CLAUDE.md and the plan. | stage |
| **coherence-conflicts** | Internal consistency: the plan contradicting itself, its stated goals, or earlier decisions; ordering/dependency conflicts across phases. Also Lens B #7: verifiability & activation (Empirical check, Activation) - see the scaling rule below. | one down |
| *synthesis (only when delegated to an agent)* | See § Synthesis. | stage |

**Why user-alignment stays on the stage tier:** it is the one dimension that judges taste and intent against the user's recorded preferences - the judgment the review exists for. The other three are codebase sweeps and internal-consistency checks, where one tier down is enough.

Use the `Explore` agent type for the codebase-heavy dimensions; `general-purpose` for user-alignment and coherence if they need to reason. **Pass the tier's model explicitly on every launch, including `Explore`** - a built-in agent type that carries its own default model (Claude Code's `Explore` defaults to a small model) must still run on the resolved model (`references/model-map.md` § Binding rules). Each returns findings in `findings-format.md` shape.

Scale sensibly: a small plan may only warrant two agents (codebase-duplication + user-alignment); a large multi-phase plan warrants all four. **Lens B #7 is never scaled out:** whichever agents run, it goes to coherence-conflicts when that agent runs, else to user-alignment. Don't spawn agents with nothing to chew on.

## Helper family (`--mix`) - launch-site rule

Every helper this skill launches - the dimension agents, the single-agent reviewer (SKILL.md § 3) and the `/columbo` agent - follows this rule. The rules it applies live in `references/model-map.md` § Mix, § Latest entries and § Access fallback step 4b; what the host needs is in `references/host-affordances.md` § Model mix. `<interp>` is the first of `python3` / `python` / `py -3` that exists.

1. **`DEEP_MIX_CHILD` is set → mix is off.** No launcher, no vendor line, no cleanup; every helper launches in-session as above.
2. **Resolve the mix value once, at launch** (model-map.md § Mix): the flag, else the merged map's `mix.default`, else off - with that section's same-family rules. A standalone `--mix=multi` uses this skill's `plan-review` place in the rotation. This skill is a **reviewer**: an unavailable family falls back in the reviewer order. Check the family's CLI with `<interp> scripts/mix-launch.py detect --family <f>`.
3. **Mix ≠ off:** print the vendor line (model-map.md § Mix) before any helper launches, then run `<interp> scripts/mix-launch.py cleanup` once.
4. **Helper family = base's family** → the in-session launch described above, unchanged.
5. **Another family** → resolve each helper's tier in that family's list: `<interp> scripts/mix-launch.py resolve --family <f> --tier <tier> --entry <entry> [--override <repo root>/.deep-skills/model-map.json] [--for alias]`. Pass `--override` only when that file exists (the launcher has no default); pass `--snapshot <path>` in place of `--override` when deep-goal named a snapshot; pass `--for alias` for the `claude` family. A `not-accessible` result moves to the next entry (§ Access fallback); a Claude alias result is checked after the run against `resolve --floor`. Write each brief - ending with the model-report line - to a temp file, then launch with `<interp> scripts/mix-launch.py run --family <f> --model <id> --mode read --cwd <repo root> --brief <file> --skill deep-plan-review [--input <path>…]`, or the dimension fleet with `<interp> scripts/mix-launch.py batch --jobs <jobs.json> --parallel <n>` (`jobs.json` = an array of `run`'s options per job, `{job_id, family, model, mode, cwd, brief, input?}`, written into a fresh `deep-mix-batch-<uuid>/` folder in system temp).
   - **Inputs.** The helper reads the repo, but not the gitignored `.deep-skills/` or files outside the repo: the **plan** (`.deep-skills/<effort>/01-Plan/plan.md`) and any preference source outside the repo (the memory directory's `MEMORY.md` and `feedback_*` files) go in by `--input`, or inline in the brief. The brief names each by its original path; the launcher's preamble maps it to the copy.
6. **Read the result** (the folder printed as `run`'s last stdout line, or each `result_dir` in `batch`'s JSON array). `run.json.status: complete` → parse `report.md` exactly as an in-session agent's output - strip the `MODEL:` line, then the `findings-format.md` findings. `reported_model` stands in for the stripped `MODEL:` line and feeds the verified-ID classification (model-map.md § Host binding); Codex reports none → record `<id> (pinned - codex reports no model)`. `not_accessible: true` → the next candidate per § Access fallback. Any other status (a failed job never fails the batch) → re-run that helper alone per step 4b (the reviewer order, else base, in-session), recorded `<id> (fallback from <family>: <reason>)`. Delete each result folder once parsed; keep a failed one and name it in the report.
7. **Spend.** Sum `run.json.usage` over this run's external helpers into the report header's `External spend: <input + output tokens> (<sum of cost_usd>)`. A helper with no token counts is "not counted"; with no cost, show tokens only.

Unchanged under mix: the 2-4 agent cap (external jobs count against it), the tiers, and synthesis - the lead's own work, which always stays on base (model-map.md § Mix, what never flips). Under mix, synthesis runs in the main session; it is not delegated to an agent.

## Synthesis

After the agents return, run one synthesis pass (the main session - which runs on base, the session model - or a final `general-purpose` agent on the `stage` tier, model set explicitly, brief ending with the model-report line) that:

1. **Dedupes** - collapse findings multiple agents raised into one, keeping the strongest evidence.
2. **Resolves conflicts** - if two agents disagree (e.g. "reuse X" vs "X doesn't fit"), surface both sides and take a position.
3. **Ranks** - order by severity, then by lens.
4. **Produces one clean list** - the only thing the user sees; the per-agent raw output stays behind the curtain.

Strip each agent's trailing `MODEL:` line before deduping (it goes in the report header's Models line, never in the findings list).

## Caution

Keep parallelism bounded - 2-4 agents. This skill is read/review-only, so worktree isolation is unnecessary. Per the user's standing guidance, avoid spawning many heavy explore+write agents at once; these are read-only review agents, which is the safe case, but still cap at four.
