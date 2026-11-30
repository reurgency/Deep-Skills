# Survey - boundary discovery + fan-out

The survey turns a resolved scope into a set of **boundaries** (subsystems), then sends one fresh read-only agent per boundary to discover what each one is. Adapts `deep-code-review/references/multi-agent.md` (Stage 0 scripted setup + Stage A finder fleet) for documentation instead of defect-hunting.

## Boundary discovery - directory-primary + heuristic refine

Directories are the portable, language-agnostic first cut. Import-graph / LSP discovery is richer but non-portable - deferred as an opt-in layer; directory-primary is the standalone-on-any-repo default. Discover boundaries by script, then refine with these concrete heuristics (a reference may tune them, but ship these so an executor isn't guessing):

1. **Skip vendored/build/generated dirs** - `node_modules`, `dist`, `build`, `out`, `.git`, `vendor`, `target`, `.next`, `coverage`, `__pycache__`, and anything the host config marks generated. These are never boundaries.
2. **Split a big dir by entry-point.** A source dir with **>50 source files** is too coarse for one card - split it by entry-point. Entry-point heuristic (no LSP): `index.*` / `main.*` / `mod.rs` / `__init__.py`, the `main` field of a local `package.json`/`go.mod`, or the file with the most exported symbols. Each entry-point subtree becomes its own boundary.
3. **Merge tiny siblings.** Sibling dirs with **<3 source files each** merge into their parent boundary rather than each becoming a thin card.
4. **Cap total boundaries at ~12** per repo. Beyond the cap, group the smallest remaining boundaries into a single **"other"** boundary. (This is the *boundary* cap - distinct from the agent-concurrency cap below.)
5. **Record every decision in `coverage.md`** - every split, merge, cap, and "other"-grouping, so the boundary set is auditable and coverage stays honest.

For whole-repo runs that still exceed the cap, fall back to interactive scoping (`intake-and-scope.md` § Whole-repo scale cap).

## Fan-out - one fresh agent per boundary

- **One fresh read-only agent per boundary**, **≤8 concurrent** (the agent-concurrency cap - *not* the ~12 boundary cap; boundaries beyond 8 run in successive batches). Read-only is what makes wide parallelism safe.
- **Model: the `stage` tier** (`stages.<max>.docs` in `references/model-map.json` - `smart` under the shipped table at every `--max`; a repo override may move it), resolved per `references/model-map.md` to its full model ID and **set explicitly on every launch** with the host's launch value (`references/model-map.md` § Host binding) - never a host default or a guessed alias, never a small model, including when the host's built-in agent type has its own default model. On another model family the agents launch per § Helper family below.
- **Each agent is blind to the others** - briefed only with its own slice (the boundary's file list + the resolved host conventions + the stated scope line), ending with the model-report line (`references/model-map.md` § Host binding), never the whole repo's docs, never another agent's output, never an implementation transcript.
- **Each agent discovers, for its boundary:**
  - **entry points** - how code enters this subsystem (public functions, routes, CLI commands, exported API);
  - **public surface** - what the rest of the system calls;
  - **key types** - the central data structures / interfaces / models;
  - **invariants** - the rules the subsystem assumes and enforces;
  - **data flows** - how data moves through it, and across its seams to other subsystems.
- **Every discovered claim carries a `path:line (symbol)` anchor** (the format and symbol-identification rule live in `layering-and-anchors.md`). An un-anchored claim is dropped - it can't enter a trusted tier.

## Helper family (`--mix`) - launch-site rule

Every helper deep-docs launches - survey agents here, anchor-verify verifiers (`anchor-verify.md`) and refresh's verifiers and regeneration survey agents (`refresh.md`) - follows this rule. The rules it applies live in `references/model-map.md` § Mix, § Latest entries and § Access fallback step 4b; what the host needs is in `references/host-affordances.md` § Model mix. `<interp>` is the first of `python3` / `python` / `py -3` that exists.

1. **`DEEP_MIX_CHILD` is set → mix is off.** No launcher, no vendor line, no cleanup; every helper launches in-session as above.
2. **Resolve the mix value once, at launch** (model-map.md § Mix): the flag, else the merged map's `mix.default`, else off - with that section's same-family rules. A standalone `--mix=multi` uses this skill's `docs` place in the rotation. deep-docs is not a reviewer: an unavailable family falls straight back to base. Check the family's CLI with `<interp> scripts/mix-launch.py detect --family <f>`.
3. **Mix ≠ off:** print the vendor line (model-map.md § Mix) before any helper launches, then run `<interp> scripts/mix-launch.py cleanup` once.
4. **Helper family = base's family** → the in-session launch described above, unchanged.
5. **Another family** → resolve the `stage` tier in that family's list: `<interp> scripts/mix-launch.py resolve --family <f> --tier <tier> --entry <entry> [--override <repo root>/.deep-skills/model-map.json] [--for alias]`. Pass `--override` only when that file exists (the launcher has no default); pass `--snapshot <path>` in place of `--override` when deep-goal named a snapshot; pass `--for alias` for the `claude` family. A `not-accessible` result moves to the next entry (§ Access fallback); a Claude alias result is checked after the run against `resolve --floor`. Write each brief - ending with the model-report line - to a temp file, then launch each batch of up to 8 with `<interp> scripts/mix-launch.py batch --jobs <jobs.json> --parallel <n>` (`jobs.json` = an array of `run`'s options per job, `{job_id, family, model, mode, cwd, brief, input?}`, with `mode: read`, written into a fresh `deep-mix-batch-<uuid>/` folder in system temp), or a single helper with `<interp> scripts/mix-launch.py run --family <f> --model <id> --mode read --cwd <repo root> --brief <file> --skill deep-docs [--input <path>…]`.
   - **Inputs.** The helper reads the repo, but not this session's temp files, the staging dir or the gitignored `.deep-skills/`: the scripted pre-harvest (below), the card or ref under verification (from `docs/.ai-map.staging/` or a gitignored map), and any `.deep-skills/` artifact the brief names go in by `--input`, or inline in the brief. The brief names each by its original path; the launcher's preamble maps it to the copy.
6. **Read the result** (the folder printed as `run`'s last stdout line, or each `result_dir` in `batch`'s JSON array). `run.json.status: complete` → parse `report.md` exactly as an in-session agent's output - strip the `MODEL:` line, then the survey claims or the fixed card verdict. `reported_model` stands in for the stripped `MODEL:` line and feeds the verified-ID classification (model-map.md § Host binding); Codex reports none → record `<id> (pinned - codex reports no model)`. `not_accessible: true` → the next candidate per § Access fallback. Any other status (a failed job never fails the batch) → re-run that helper alone on base, in-session (step 4b), recorded `<id> (fallback from <family>: <reason>)`. Delete each result folder once parsed; keep a failed one and name it in `coverage.md`.
7. **Spend.** Sum `run.json.usage` over this run's external helpers into `coverage.md`'s header `External spend: <input + output tokens> (<sum of cost_usd>)`. A helper with no token counts is "not counted"; with no cost, show tokens only.

External helpers are read-only and **never write the map**: every card, ref, `index.json` entry and re-snapped line is written by the orchestrator from the helper's report (`anchor-verify.md` § Per-anchor re-resolution). Unchanged under mix: the ≤8 concurrency cap (external jobs count against it), the tier, blindness between agents, and the layering, index and publish steps - the lead's own work, which stays on base.

## Scripted setup (Stage 0, adapted)

Do the deterministic work by script before launching agents (the **never-read-`.env`** rule applies to scripts too):

- Enumerate the boundary file lists and per-boundary file counts (drives the split/merge heuristics).
- Pre-harvest the cheap facts each agent brief needs: the boundary's exported-symbol list (`grep` for the keyword set in `layering-and-anchors.md`), entry-point candidates, and any local config (`package.json`/`go.mod` `main`). Inject these into the agent brief so it doesn't spend its first calls re-finding them.

## Tier-2 chain-traces

When a boundary has a real **cross-layer data flow** worth a tier-2 reference (the earning rule is in `layering-and-anchors.md`), the survey agent traces it **hop-by-hop with evidence per hop**, reusing `deep-code-review/references/last-mile.md` methodology: enumerate the behavior, walk the full chain (UI/entry → handler → service → persistence → response → effect, adapted to the architecture), and record a `path:line (symbol)` anchor at every hop. A hop that can't be evidenced is a gap, noted in `coverage.md` - never papered over with intent prose.

## Progress feedback

The survey fan-out is long-running. Report progress as boundaries are discovered and agents return (e.g. `Surveyed 6/9 boundaries`), so the run never reads as "it did nothing."
