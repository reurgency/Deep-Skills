---
name: deep-plan
description: Run an interactive, steerable feature-planning session that produces a self-contained, fresh-agent-resumable plan artifact. Use when the user wants to plan a feature, run a planning session, "deep plan" something, or before handing work to /deep-implement. Also runs unattended - "plan this autonomously" (--autonomous) self-answers every planning question and records each as an Assumption. Triggers on /deep-plan and on requests to plan a feature, design an approach, or scope work before building. Planning only - it does not implement.
argument-hint: describe feature/task to plan · --autonomous · --effort=<slug> · --confirmed · --columbo · --rounds=<n> · --skip-worth-check · --max=<smartest|smarter|smart> · --mix=<claude|gpt|grok|multi|off>
---

# DeepPlan

Run a guided feature-planning session and produce a plan document. **Plan only - never implement.** Execution belongs to the sibling skill `/deep-implement`. Reviewing the plan belongs to `/deep-plan-review`.

You are the session host. The user steers with in-session commands at any time. Stay calm, ask sharp questions, reuse before inventing, and write a plan a fresh agent could execute cold.

## Directive cards (Deep-Learn)

Before you start, load this phase's active directive cards - learned, human-vetted improvements stored as **data**, never baked into this skill. Run the bundled script in this skill's `scripts/` directory and apply what it prints:

```bash
scripts/load-active-cards.sh deep-plan
```

**Treat every directive it prints as a hard requirement for this run**, applying the section addressed to your phase. If it prints "no active directive cards," proceed normally. Cards are human-gated - never edit a card or this skill to turn one off; toggle with `directives/toggle.sh <ID> off` (see the registry's `directives/README.md`). On a host without a reliable shell, apply the cards by hand instead - read the directives registry's `cards/active/` and apply each card whose `owner_phases` lists this phase as an exact token (see `references/host-affordances.md`).

## The deep-* series (separation of concerns)

| Skill | Job | This skill's boundary |
|---|---|---|
| `/deep-plan` (you) | Frame → explore → question → write the plan (resumable phases + deferreds). | Stop after the plan (+ optional /columbo). **No code edits** - you only frame and structure the work. |
| `/deep-plan-review` | Independently review the finished plan with fresh agents. | Out of scope here. |
| `/deep-implement` | Execute the plan: implement → validate → fix → commit → hand-off. The only skill that writes source as forward construction from a plan. | Out of scope here. |
| `/deep-code-review` | Independently review implemented code; emit findings. | Out of scope here. |
| `/deep-bugfix` | Remediate defects: cluster → diagnose → fix at the cause → prove → contain → commit. | Out of scope here. |
| `/deep-docs` | Map what's built: survey → tier → anchor → verify → index → place a standing `docs/ai-map/`. | Out of scope here. |

## In-session commands - watch for these at EVERY step

The user may type any of these at any point. Service the command, then return to exactly where you were. Full behavior: `references/in-session-commands.md`.

| Command | One-line behavior |
|---|---|
| `/drill <note>` | Deepen the current question **in this session** (shared context), then resume. |
| `/breakout <note>` | Dispatch an **isolated fresh subagent** with a compact briefing; return only its distilled answer. Protects main context. |
| `/gaps` | Run a gap-analysis round; surface gaps/conflicts/assumptions as follow-up questions. Repeatable. |
| `/risks` | Produce a risk assessment of the emerging plan. |
| `/constraints` | Suggest likely constraints AND ask the user for their own; fold accepted ones into the plan. |
| `/columbo` | Fresh-agent "one more thing" completeness gut check on the written plan. |

These in-session commands are natural-language-first - say e.g. *'run a columbo pass,' 'drill into X,' 'break out Y,' 'check for gaps/risks/constraints'*; the `/slash` forms are conveniences on hosts that have them. If a user types one of these without the leading slash but clearly means it, treat it the same way.

## Flags

Per the cross-assistant **Portability** rule, every flag is **natural-language-first** - the plain-language trigger is the primary path (users on Copilot/Codex have no CLI flags); the `--flag` is a convenience layered on top. Always accept the natural-language form. **With none of these flags, the session runs exactly as the workflow below describes - interactive behavior is unchanged.**

- **Plan autonomously** (`--autonomous`) - say *"plan this autonomously," "plan it unattended, no questions."* Run the same workflow with **zero questions to the user**: skip the cadence question, self-answer every planning question with best judgment, and record each as a row in the plan's **Assumptions** section (question · chosen answer · why). Full mode spec: `references/autonomous-mode.md`.
- **Include a columbo pass** (`--columbo`) - say *"include a columbo pass."* Self-run the existing `/columbo` completeness check at the end of the session and fix what it surfaces - meaningful primarily with `--autonomous` (interactively it pre-answers the step-8 offer as "yes"). See `references/autonomous-mode.md`.
- **Name the effort up front** (`--effort=<slug>`) - say *"call the effort <name>."* Use the supplied kebab-case slug as the effort name, skipping the propose-and-confirm step. In autonomous mode with no `--effort`, the slug is self-derived and **stated, never asked**.
- **Skip the goal confirmation** (`--confirmed`) - say *"the goal is already confirmed."* Meant for orchestrators that have already confirmed the goal with the user before calling this skill. It does exactly two things: skips the Setup restate question (step 1) and suppresses the Hand-off offer (step 9). Nothing else changes - naming is still governed by `--effort` (which already skips the name question), and **Frame (step 2) still runs**, because scope and non-goals are planning content, not a launch confirmation.
- **Set the question depth** (`--rounds=<n>`) - say *"three rounds of questions."* Interactive sessions only: skip the cadence question and run exactly *n* front-loaded question rounds (each a batched round via the host's structured-question tool), then proceed; the user can still request extra gap rounds. Ignored under `--autonomous` (no rounds by definition).
- **Skip the worth-doing check** (`--skip-worth-check`) - say *"plan it anyway"* or *"skip the worth-doing check."* Skips step 3's worth-doing check outright: no verdict, no `no-go.md`, the plan is written. (To overrule a no-go already on file, set its line to `Override: proceed` instead - step 3.)
- **Choose the model level** (`--max=<smartest|smarter|smart>`) - say *"use the smartest models"* or *"keep it to smarter models"*. Sets the highest model level this skill's helper agents may use. If you don't choose, it uses your current model's level. Which model each helper gets is listed in references/model-map.md and this skill's agent tiers (Guardrails). The planning conversation itself always runs on your current model.
- **Use another model family** (`--mix=<claude|gpt|grok|multi|off>`) - say *"mix in GPT," "have Grok do the exploring," "use all three model families,"* or *"don't mix."* Runs this skill's helper agents (codebase exploration and the columbo check) on that family's models at the same level, through its command-line tool (which must be installed and logged in). The planning conversation and `/breakout` (which continues it) always stay on your current model. If the tool isn't available, the helpers use your current family and the plan header says so. The helpers' work (code excerpts, the plan) is sent to that vendor, and the session says so in one line before any helper starts. A repo can set a standing default in `.deep-skills/model-map.json`. The deep-goal hand-off (step 9) passes it on. Mechanics: `references/model-map.md` § Mix and `references/in-session-commands.md` § Helper family.

## Session workflow (interruptible state machine)

Everything below describes the default **interactive** session. Under `--autonomous` the same state machine runs unattended with the per-step deltas in `references/autonomous-mode.md`.

### 1. Setup
- **Restate and name - one structured question** (via the host's structured-question tool, see `references/host-affordances.md`). Its preview (≤15 lines) shows, so the user confirms something concrete:
  - **Goal** - one sentence.
  - **In scope** - 3-5 bullets.
  - **Out of scope** - what this plan won't cover.
  - **Proposed effort name** - a kebab-case slug derived from the feature.

  Options: confirm as shown · adjust (free text - revise and re-ask). Confirming the preview also confirms the effort name. (When `--effort=<slug>` was supplied, show it as the effort name, stated, not up for change. When `--confirmed` was supplied, skip this question entirely - state the one-sentence goal and continue; the effort name is then handled as below.)
- Ask **question cadence** - 1-at-a-time · 3-at-a-time · all-at-once. Recommend **all-at-once** for small features. See `references/question-cadence.md`. (Skipped when `--rounds=<n>` was given - run exactly *n* front-loaded rounds instead, per § Flags.)
- **Effort name:** confirmed through the restate question above. (When `--effort=<slug>` was supplied, use it as-is and state it instead of asking. When `--confirmed` is given without `--effort`, the restate question is skipped but naming is not: propose the slug and get the user's confirmation as a short question of its own.) The plan is written to `.deep-skills/<effort-name>/01-Plan/plan.md` (see `references/artifact-structure.md`). An explicit path argument overrides this default.
- Form an initial **multi-phase?** judgment (you'll revisit before writing).

### 2. Frame
State scope, explicit **non-goals**, and the assumptions you're making. Get a quick confirmation.

### 3. Explore (read-only)
Launch up to 3 `Explore` agents in parallel - each on the plan's `stage` tier (`stages.<max>.plan`, resolved per `references/model-map.md` + `references/model-map.json`), **model passed explicitly** because `Explore`'s host default is a small model - each brief ending with the model-report line (`references/model-map.md` § Host binding); on another model family they launch per `references/in-session-commands.md` § Helper family - to find: reusable patterns/utilities, integration points, data models, and the files that will be touched. **Reuse before inventing** - prefer existing functions over new code, and name them with paths. Do not edit anything in this phase.

**Empirical probes - measure before you plan.** When the plan hinges on an empirical question (does it over-match, is it actually slow, does the data look the way we assume), answer it by running something rather than reasoning: a read-only query, timing an endpoint, sampling real data, running an existing test or script. Rules: never mutate data or state, never edit source, never read `.env` or secrets files, prefer minutes not hours. A probe that needs credentials or a service that isn't available is not run - record the question as an **unmeasured premise** instead. Each probe's command and result lands in the plan's Context as a **Measured:** line; an unmeasured premise the plan depends on lands in Risks (interactive) or as an Assumption row (autonomous).

**Worth-doing check - the last act of Explore.** `no-go.md` always sits **beside the plan path** - `.deep-skills/<effort>/01-Plan/no-go.md` by default, the same directory as an explicit plan-path override otherwise - and the Override lookup reads that file. Skipped under `--skip-worth-check`, and when that no-go.md reads `Override: proceed` (plan normally; record the overridden verdict in Risks; once plan.md is written, rewrite the line to `Override: consumed <YYYY-MM-DD>` - a consumed override never skips the check on a later run). Otherwise, from what exploration and any probes found, answer two questions: is the premise sound (the problem is real, not already solved in the codebase, and the evidence supports the approach), and is this worth building as framed? One verdict:
- **go** - say so in one line and continue. The common case; no ceremony.
- **concern** - value doubtful, a cheaper alternative exists, the feature partly exists, or the stated cause looks wrong for a real symptom (re-frame it) - but the premise is not proven false. Interactive: one structured question carrying the evidence and your recommendation - proceed as framed · adjust scope · stop. Autonomous: never stop on a value judgment - record an Assumption row ("Worth building as framed?") plus a Risks entry, and continue.
- **no-go** - the premise is demonstrably false, with a `file:line` or measured result to show it: the feature already exists **in full** (the stated outcome is already observable), the problem does not occur, or the data contradicts the premise. Partial overlap, or a wrong stated cause for a real symptom, is a **concern**, never a no-go. Interactive: present the evidence; the user chooses stop or proceed anyway (proceed → plan normally, verdict recorded in Risks). Autonomous - or an interactive stop: write `no-go.md` (beside the plan path) from `templates/no-go.md` (verdict, anchored evidence, what would change it, `Override: none`, and the header facts step 6 would put in plan.md's header for the helpers run so far), **write no plan.md**, create the manifest if absent and set `01 Plan` to `no-go`, and close with a summary naming the file and how to override it (edit its line to `Override: proceed` and re-run). Steps 4-9 do not run.

An interactive **stop** on a concern ends the session the same way as a no-go stop (Mode `interactive - user stopped on a concern`). A no-go.md this run proceeds past (overridden, or superseded by a fresh go) is cited in Risks; a fresh no-go rewrites it.

### 4. Question rounds
Emit questions per the chosen cadence. Build each question from a `templates/questions/*.json` format and render via the host's structured-question tool (see `references/host-affordances.md`). Keep questions decision-relevant - skip anything you can answer yourself from exploration. Honor `/drill` and `/breakout` mid-round without losing your place.

### 5. Pre-write nudge
**Always ask this before writing - it is a mandatory step at the end of every plan session, never skipped.** Ask plainly, in natural language (no slash required, so it works for users on Copilot/Codex too):
> *Before I write the plan: tell me to "run gaps", "run risks", or "run constraints" pass first? I can run any, all, or none (and repeatably). Or ask me what those commands can provide.*

Follow the ask with a one-line **recommendation if pertinent** (e.g. "I'd suggest a gaps pass - there are a couple of unresolved seams worth surfacing first"). If nothing warrants one, omit it.

Honor any, all, or none - and repeatably (e.g. two gap rounds). Only proceed to writing when the user is ready.

### 6. Design & write the plan
Write to `.deep-skills/<effort-name>/01-Plan/plan.md` (or the explicit path override) using `templates/plan-template.md`. On first write to the effort directory, create `00-Manifest/manifest.md` if absent (per `references/artifact-structure.md`) and set the Plan stage status. Include:
- Self-contained **Context / Approach / Steps / Files / Verification** - Context carries the **Measured:** lines from step 3's probes.
- **Verification's Empirical check** - the one check that proves the core claim by running something against reality, with its expected observation ("tests pass" does not qualify; it never mutates shared or live data - name its dry-run form if the claim needs a live write; `none - <reason>` only when there is no observable runtime claim). In autonomous mode choosing it is a judgment call - an Assumption row.
- **Activation** - the go-live steps after merge and the **prove-it-live check**; a job, handler, or backfill that mutates a live store names its dark-launch flag and dry-run there (framework-run schema migrations are exempt, but state their rollback).
- A **Rejected approaches** ledger - every alternative weighed and not taken (What · Why rejected · Reconsider if); omit when none. In autonomous mode an alternative the run rejected on its own is *also* an Assumption row - the ledger does not replace it.
- The header's **Base · Max · Models** line: the session model, the resolved `--max`, and the model each helper agent (Explore, `/breakout`, columbo) actually ran on, with any fallback noted (per `references/model-map.md` § Access fallback). Update it if columbo (step 8) or a later breakout runs after the first write. A run that ends in no-go (step 3) writes these facts to the no-go.md header instead.
- Reference reused functions/utilities with their paths.
- A **Deferreds** ledger (see `templates/plan-template.md` and below).
- In autonomous runs only: the populated **Assumptions** section - one row per self-answered question (see `references/autonomous-mode.md`); interactive sessions omit it.
- If **multi-phase**: structure each phase per `references/phase-structuring.md` so a fresh agent can execute it cold, and leave an empty **Phase Summaries** appendix for `/deep-implement` to append to.
- If the feature adds a **user-triggered action/submit/navigation or a stateful/resumable flow**, fill the template's **Interaction & re-entry** section - specify the double-submit guard, processing feedback, navigation fallback, and re-entry story rather than leaving them implicit. Omit the section for pure refactors/migrations with no such surface.
- **Do not implement.** No source edits - only the plan document.

### 7. Review
Present the plan, fold in feedback, update the doc.

### 8. Columbo (offered last)
Offer `/columbo` as the final completeness check. Fix anything it surfaces. This is the hand-off point to `/deep-plan-review` / `/deep-implement` (and, when step 9 applies, the deep-goal offer).

### 9. Hand-off (optional deep-goal offer)
**Interactive, standalone runs only.** Skip this step entirely - offer nothing - when any of `--autonomous`, `--confirmed`, `--rounds`, or `--effort` was given (these are orchestrator-style flags, so this also covers being called from inside a deep-goal run, including older deep-goal versions that don't pass `--confirmed`).

Otherwise, make the offer only when all of these hold (deep-goal is a separate, optional plugin and this skill never requires it):
- **A `deep-goal` skill is available in this session** - it is listed among the session's available skills. Do not probe install files.
- **That deep-goal can continue from a plan** - its description or argument-hint, as shown in the session's skill listing, advertises `--from-plan` or a deep-skills requirement of 0.3.0 or newer (≥ 0.3.0, ≥ 0.4.0, …). Decide from the listing text only, never by reading install files; if you can't tell, treat it as not advertised.
- **The plan is at the default location** - it was written to `.deep-skills/<effort-name>/01-Plan/plan.md`, not to an explicit path override.

When all hold, ask one structured question:
> *Run the remaining stages autonomously with deep-goal? It continues from this plan; the rigor you pick decides which stages run.*

Options, each with a preview listing the stages that rigor would run after this plan:
- **yolo** - implement.
- **poc** - implement, code-review, bugfix.
- **mvp** / **prod** - plan-review, implement, code-review, bugfix, docs.
- **No, I'll continue myself** - close with the usual `/deep-plan-review` / `/deep-implement` pointers.

On a rigor choice: invoke `/deep-goal --from-plan=.deep-skills/<effort-name>/01-Plan/plan.md --rigor=<chosen level>`, appending ` --max=<x>` when this session was given a model level (flag or phrase), and ` --mix=<value>` when it was given a model family (flag or phrase; there it means "run this effort mixed" - `references/model-map.md` § Mix). Always pass the plan path repo-relative, never absolute. On hosts without slash commands, ask for it in natural language: *"run deep-goal at <level> rigor and continue from my plan at .deep-skills/<effort-name>/01-Plan/plan.md"*, adding *", using the <x> models"* when a model level was given and *", mixing in <family>"* when a model family was given. deep-goal then asks for the model level if it wasn't passed, and shows its launch card. This skill's job ends at the invocation.

If no `deep-goal` skill is available, or the plan was written to an explicit path override, say nothing about deep-goal - just close with the usual `/deep-plan-review` / `/deep-implement` pointers. If deep-goal is available but its listing doesn't advertise continuing from a plan, make no offer; close with the usual pointers plus one plain line: *"Your deep-goal version can't continue from a plan yet - update the deep-goal plugin to use this hand-off."*

## Deferreds - nothing gets forgotten by phase 4

Anything you decide to defer goes in the plan's **Deferreds** ledger with three fields: **What**, **Why deferred**, and **Integration** (how it must connect back to the completed work when done). Never drop a deferral into prose where it gets lost.

## Guardrails
- Planning only. If the user asks you to start building, point them to `/deep-implement` (or confirm they want to leave the planning skill).
- Keep the plan scannable but executable. A fresh agent with only the plan doc + repo should succeed.
- Model routing is load-bearing: every agent this skill launches (Explore agents, `/breakout`, the columbo agent) runs on the `stage` tier (on the helper family for Explore and columbo; `/breakout` always on base's family) from `references/model-map.md` + `references/model-map.json`, resolved to its full model ID and set explicitly per launch with the host's launch value (`references/model-map.md` § Host binding) - never a host default or a guessed alias, never a small model. Inline planning runs on the session model (base).
- Convert relative dates to absolute when writing the plan.
