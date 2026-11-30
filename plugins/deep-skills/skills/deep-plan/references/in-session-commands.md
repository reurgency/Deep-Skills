# In-session commands

The user can type these at any point during a `/deep-plan` session. The behavior lives in this doc. On Claude Code, thin command files in `.claude/commands/` give `/slash` shortcuts that inject a one-line trigger; on other hosts these same behaviors are invoked by **keyword / natural language** (e.g. *'run gaps'*). It works whether typed as a slash command or recognized as a keyword. After servicing any command, **return to exactly where you were** in the session.

---

## `/drill <instructions>`

*Natural-language trigger: say 'drill into X' / 'dig deeper on this.'*

Deepen the **current question inside this session** - shared context, full history.

1. Treat `<instructions>` as the angle to pursue.
2. Run a mini loop: surface what's unclear → clarify with the user → resolve.
3. Fold the resolution into the working answer and **resume the same question round**.

Use when the user wants to poke at the answer right here. It costs main-session context (that's fine - it's a deliberate dive in the room).

---

## `/breakout <instructions>`

*Natural-language trigger: say 'break out Y' / 'send a fresh subagent to investigate Y.'*

Split off an **isolated fresh subagent** so the investigation does **not** bloat or block the main session. The away-team to `/drill`'s in-room discussion.

1. **Compose a compact briefing** - NOT the whole transcript. Include only:
   - a short summary of the session so far (the feature, key decisions, relevant constraints),
   - the **current question** under discussion,
   - the user's `<instructions>` / commentary / angle,
   - **the model-report line** - end the brief with it (`references/model-map.md` § Host binding).
2. **Launch one `Agent`** with that briefing as its entire context:
   - use the `Explore` agent type for read-only investigation; `general-purpose` if it must reason or prototype.
   - **Model: the `stage` tier** (`stages.<max>.plan` in `references/model-map.json`), resolved per `references/model-map.md` and **passed explicitly on the launch - including for `Explore`**, whose host default is a small model - with the host's launch value (`references/model-map.md` § Host binding) - never a host default or a guessed alias.
   - **Always on base's family, even under `--mix`.** A breakout continues this conversation (it carries the session's own summary and decisions), so it is the lead's work and never flips (`references/model-map.md` § Mix, what never flips). Record it as `breakout <id>` with no family note.
   - **Foreground (default):** wait for it and return its distilled answer.
   - **Background:** if the user says so (or the investigation is slow and other questions can proceed), pass `run_in_background: true` and keep the session moving; surface the answer when it lands.
3. **Return only the pearl** - the subagent's distilled answer/recommendation - into the main session. Strip the trailing `MODEL:` line (record it in the plan header's Models line) before relaying the pearl to the user. The user accepts or refines; the question resolves; continue.

Use when you want a focused investigation without spending main-session context.

---

## `/gaps`

*Natural-language trigger: say 'run gaps' / 'check for gaps.'*

Run a **gap-analysis round** on the current plan/answers. Repeatable.

For each finding, classify it (model on the repo's gap schema):
- **area** - domain (e.g. Auth, Data Model, UI).
- **findingType** - `gap` (missing info), `conflict` (contradiction), or `assumption` (unvalidated).
- **severity** - high / medium / low.
- **assumption** - what you'd assume if unanswered.

Turn high/medium findings into follow-up questions (rendered via the host's structured-question tool - see `references/host-affordances.md`). Fold answers back into the plan.

---

## `/risks`

*Natural-language trigger: say 'run risks' / 'assess the risks.'*

Produce a **risk assessment** of the emerging plan. For each risk: description, likelihood, impact, and a mitigation or fallback. Flag anything that warrants a spike. Record material risks in the plan's status header / a Risks note.

---

## `/constraints`

*Natural-language trigger: say 'run constraints' / 'check the constraints.'*

Two moves in one:
1. **Suggest** likely constraints the user may not have stated - performance, compatibility/back-compat, security, scope boundaries, deadlines, platform/runtime, data/privacy.
2. **Ask** the user for any additional constraints.

Fold every accepted constraint into the plan (Context or a Constraints section) so design honors them.

---

## `/columbo`

On Claude Code this reuses the existing repo command (`.claude/commands/columbo.md`); on other hosts, invoke it by saying *'run a columbo pass'* / *'do a fresh-agent completeness audit.'* Re-read the written plan as a fresh agent with zero prior context and audit for unstated assumptions, undefined terms, missing paths/commands, ambiguous steps, and implicit ordering. If a fresh agent couldn't succeed, list what's missing and fix it in the plan. Offer this as the final planning step, before the step-9 hand-off (the deep-goal offer, when it applies) and the `/deep-plan-review` / `/deep-implement` pointers. When the pass runs as a launched agent (the usual case - it must have zero prior context), that agent runs on the `stage` tier (`stages.<max>.plan`), model set explicitly per `references/model-map.md`, its brief ending with the model-report line (§ Host binding). It is a helper: under `--mix` it runs on the helper family per § Helper family below, with the plan passed as `--input`.

---

## Helper family (`--mix`) - launch-site rule

The helpers deep-plan launches that may run on another family are the **Explore agents** (SKILL.md § 3) and the **columbo agent**. Inline planning and `/breakout` never flip. The rules this applies live in `references/model-map.md` § Mix, § Latest entries and § Access fallback step 4b; what the host needs is in `references/host-affordances.md` § Model mix. `<interp>` is the first of `python3` / `python` / `py -3` that exists.

1. **`DEEP_MIX_CHILD` is set → mix is off.** No launcher, no vendor line, no cleanup; every helper launches in-session.
2. **Resolve the mix value once, at launch** (model-map.md § Mix): the flag, else the merged map's `mix.default`, else off - with that section's same-family rules. A standalone `--mix=multi` uses this skill's `plan` place in the rotation, which is base's family in the shipped rotation - so warn as that section says ("multi puts planning on your session's family; name a family (--mix=gpt) to switch it"). deep-plan is not a reviewer: an unavailable family falls straight back to base. Check the family's CLI with `<interp> scripts/mix-launch.py detect --family <f>`.
3. **Mix ≠ off:** print the vendor line (model-map.md § Mix) before any helper launches, then run `<interp> scripts/mix-launch.py cleanup` once.
4. **Helper family = base's family** → the in-session launch, unchanged.
5. **Another family** → resolve the `stage` tier in that family's list: `<interp> scripts/mix-launch.py resolve --family <f> --tier <tier> --entry <entry> [--override <repo root>/.deep-skills/model-map.json] [--for alias]`. Pass `--override` only when that file exists (the launcher has no default); pass `--snapshot <path>` in place of `--override` when deep-goal named a snapshot; pass `--for alias` for the `claude` family. A `not-accessible` result moves to the next entry (§ Access fallback); a Claude alias result is checked after the run against `resolve --floor`. Write each brief - ending with the model-report line - to a temp file, then launch the Explore agents with `<interp> scripts/mix-launch.py batch --jobs <jobs.json> --parallel <n ≤ 3>` (`jobs.json` = an array of `run`'s options per job, `{job_id, family, model, mode, cwd, brief, input?}`, with `mode: read`, written into a fresh `deep-mix-batch-<uuid>/` folder in system temp), and the columbo agent with `<interp> scripts/mix-launch.py run --family <f> --model <id> --mode read --cwd <repo root> --brief <file> --skill deep-plan --input <plan path>`.
   - **Inputs.** The helper reads the repo, but not the gitignored `.deep-skills/`: the plan (columbo) and any `.deep-skills/` artifact a brief names go in by `--input`, or inline in the brief. The brief names each by its original path; the launcher's preamble maps it to the copy.
6. **Read the result** (the folder printed as `run`'s last stdout line, or each `result_dir` in `batch`'s JSON array). `run.json.status: complete` → use `report.md` exactly as an in-session agent's answer - strip the `MODEL:` line first. `reported_model` stands in for the stripped `MODEL:` line and feeds the verified-ID classification (model-map.md § Host binding); Codex reports none → record `<id> (pinned - codex reports no model)`. `not_accessible: true` → the next candidate per § Access fallback. Any other status (a failed job never fails the batch) → re-run that helper alone on base, in-session (step 4b), recorded `<id> (fallback from <family>: <reason>)`. Delete each result folder once parsed; keep a failed one and say so in the plan header.
7. **Spend.** Sum `run.json.usage` over this run's external helpers into the plan header's `External spend: <input + output tokens> (<sum of cost_usd>)`. A helper with no token counts is "not counted"; with no cost, show tokens only. A run that ends in no-go (SKILL.md step 3) writes these facts - with the `Helpers on` and `Models` entries this section and `/breakout` record - to the no-go.md header instead.

The columbo agent's audit comes back as a report; **the session applies the fixes to the plan** - an external helper never writes a file.
