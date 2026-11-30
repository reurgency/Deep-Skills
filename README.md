# Deep Skills

A **cross-assistant** plugin marketplace for the **Deep-\*** series — one set of skills that installs natively on **Claude Code, Codex, Cursor, and GitHub Copilot** (see [`plugins/deep-skills/HOSTS.md`](plugins/deep-skills/HOSTS.md)). A steerable, fresh-agent-resumable workflow that takes a feature from idea to verified code:

```
/deep-plan  ──▶  /deep-plan-review  ──▶  /deep-implement  ──▶  /deep-code-review  ──▶  /deep-docs
                                                                  │         ▲             ▲
                                                                  ▼         │ (re-review)
                                                              /deep-bugfix ─┘   (deep-docs also runs
                                                                                  standalone on any repo)
```

Plus a self-improving **directive loop** (in design): every `/deep-code-review` distills recurring issue classes into toggleable directive *cards* that the upstream skills load at runtime — so the same bug gets prevented earlier next time, without ever editing a skill by hand. See [`docs/roadmap/`](docs/roadmap/).

## What's in the box

One plugin, **`deep-skills`**, bundling **six** skills:

| Skill | Role |
|---|---|
| `/deep-plan` | Interactive feature planning → a self-contained, resumable plan artifact. Plan only. |
| `/deep-plan-review` | Independent, codebase-aware critique of a finished plan. Review only. |
| `/deep-implement` | Phase-by-phase execution: implement → validate → fix → commit → hand-off. |
| `/deep-code-review` | Multi-agent code review with severity-gated adversarial verification. |
| `/deep-bugfix` | Diagnosis-first remediation of triaged findings (or any bug report / failing test): cluster by root cause, re-diagnose, fix minimally, prove the fix with a fresh adversarial agent, contain the blast radius. Fixes only. |
| `/deep-docs` | Context-window-aware, tiered, anchor-verified map of what a codebase has built — for agents crawling under a token budget. Documents, never decides. |

## Skill reference

Everything you can pass each skill (at invocation) and everything you can say while it runs (mid-session).

> **Natural-language-first.** Every `--flag` and `/command` below is a convenience on hosts that support them (Claude Code, Cursor). On **Copilot** and **Codex** you say the same thing in plain English — *"run a full multi-agent review,"* *"drill into the auth flow,"* *"refresh the docs."* The slash/flag form is never required.

### Arguments & inline flags

What each skill does with no argument, plus the flags it accepts at invocation.

| Skill | Argument / flag | What it does |
|---|---|---|
| `/deep-plan` | <feature/task> | The argument is the feature to plan. Fully interactive by default. |
| | `--autonomous` | *"Plan this autonomously"* — zero questions: skips the cadence question, self-answers every planning question with best judgment, and records each as an **Assumptions** row (question · chosen answer · why) in the plan. |
| | `--columbo` | *"Include a columbo pass"* — self-run the `/columbo` completeness check at the end and fix what it surfaces (meaningful primarily with `--autonomous`). |
| | `--effort=<slug>` | *"Call the effort X"* — name the effort dir up front, skipping propose-and-confirm. Absent, an autonomous run derives the slug itself and states it, never asks. |
| | `--rounds=<n>` | *"Three rounds of questions"* — interactive sessions only: skip the cadence question and run exactly n front-loaded question rounds (ignored under `--autonomous`). |
| | `--skip-worth-check` | *"Plan it anyway"* — skip the worth-doing check that ends exploration (which can otherwise stop with an evidence-backed `01-Plan/no-go.md` instead of a plan). To overrule a no-go already written, set its `Override:` line to `proceed` and re-run. |
| | `--max=<level>` | *"Use the smartest models"* — the highest model level (smartest / smarter / smart) the planning helpers may use (exploration, `/breakout`, columbo). Default: your current model's level. The planning conversation itself always runs on your current model. |
| `/deep-plan-review` |  | Reviews the most recent plan (`.deep-skills/*/01-Plan/plan.md`); or pass an explicit plan path. |
| | `--multi-agent` | Parallel review — one fresh agent per dimension, then a synthesis pass. |
| | `--max=<level>` | Highest model level the review agents may use: the single reviewer (and, under `--multi-agent`, the user-alignment reviewer) runs at it; the other dimensions run one level lower (never below Sonnet 5.5). Default: your current model's level. |
| `/deep-implement` |  | Implements the most recent plan; or pass an explicit plan path. |
| | `--autonomous` / `--collaborative` | Run unattended end-to-end, or pause for approval at each phase. (Asks if omitted on a multi-phase plan.) |
| | `--worktree` | Do the work in an isolated git worktree (default: the current branch). |
| | `--parallel` | Run provably-independent phases concurrently (falls back to sequential otherwise). |
| | `--max=<level>` | Highest model level the phase agents may use (with smartest, building runs on Opus 5.5 — the plan is already designed and reviewed). Default: your current model's level. |
| `/deep-code-review` |  | Reviews the current feature branch against the base it was cut from. |
| | *PR / file or folder paths* | Pass `PR65`, `#65`, or a PR URL to review a PR; pass file or folder paths to scope the review. |
| | `--multi-agent` | Full fleet review — eight single-lens finders, each on a model matched to its lens (the heaviest lenses on the review's top model, the quality checker on Sonnet 5.5), adversarial verification of survivors, scripted synthesis into one report. |
| | `--mega` | Deepest review — every finder and verifier on the review's top model (the level `--max` picks), quality caps lifted (~2× cost; for release gates). A bare *"max review"* means this, not `--max`. |
| | `--max=<level>` | *"Use the smartest models"* — the highest model level for this review (with smartest: Fable 5.2). Default: your current model's level. Passed on to the `/deep-bugfix` run under `--triage --fix`. |
| | `--triage` | Opt-in pass over an existing review's findings (fix / defer / reject); routes accepted findings to `/deep-bugfix` (plan fix-phase as the fallback). The only mode that edits the plan. |
| | `--auto-accept-min=<sev>` | With `--triage`: *"accept majors and up"* — zero-prompt triage: findings at/above the numeric severity are accepted, everything below is auto-deferred (Deferreds-ledger row; never auto-rejected); Blockers (9–10) always accepted. HITL triage unchanged without it. |
| | `--fix` | With `--triage`: chain straight into an autonomous `/deep-bugfix` run on the accepted findings (no-op with a pointer when `/deep-bugfix` isn't installed). |
| | `--browser` | Live last-mile checks against an already-running dev server (never starts one; never reads `.env`). |
| | `--security` | Reserved seam for a future `/deep-security` pass; inert until that skill ships. |
| `/deep-bugfix` |  | Fixes the latest triaged findings (the most recent `findings.json` with `accepted` findings). |
| | *findings.json / bug report / failing test* | Pass an explicit findings path, a pasted bug report / stack trace, or a failing-test reference. |
| | `--autonomous` / `--collaborative` | Run the whole defect list unattended with per-cluster green-only commits, or gate at each cluster. (Asks if omitted on a multi-cluster run.) |
| | `--reproduce` | Upgrade proof from static chain-trace to a red→green reproduction test, committed with the fix. |
| | `--worktree` | Isolate fix work in a git worktree (default: the current branch). |
| | `--learn` | Emit a per-round root-cause record (`round-N/root-causes.json`) for the future Deep-Learn Pattern Ledger. |
| | `--max=<level>` | Highest model level: the diagnose agent and the proof for serious findings run at it; the fix agent runs at the bug-fix level (with smartest: diagnose on Fable 5.2, fix on Opus 5.5). Default: your current model's level. |
| `/deep-docs` |  | Documents the whole repo — the full tiered, anchor-verified pipeline. |
| | *\<path>* | Scope to a subsystem, or *"put the map under \<path>"* to relocate output from the default `docs/ai-map/`. |
| | `--refresh` | Re-resolve anchors + diff the file-set, then regenerate only the stale/new subsystems (no git required). |
| | `--max=<level>` | Accepted for consistency; mapping and anchor-checking run on Sonnet 5.5 at every level unless a repo override (`.deep-skills/model-map.json`) moves them. |

### Mix in another model family (`--mix`)

Every skill accepts `--mix=<claude|gpt|grok|multi|off>` — or say *"mix in GPT"*, *"have Grok do the reviews"*, *"use all three model families"*. The skill's **helper agents** then run on another vendor's models, at the same level, through that vendor's command-line program. Your own session (the planning conversation, synthesis, the stage lead) stays on your current model. A reviewer from another vendor shares fewer blind spots with the author.

| Level | Claude | GPT (via `codex`) | Grok (via `grok`) |
|---|---|---|---|
| **smartest** | Fable 5.2 (then Fable 5) | GPT-6.2 Astra (then GPT-6 Astra, GPT-5.6 Sol) | Grok 4.7 |
| **smarter** | Opus 5.5 (then Opus 5) | GPT-6.2 Sol (then GPT-6 Sol, GPT-5.6 Terra) | Grok 4.7 |
| **smart** | Sonnet 5.5 (then Sonnet 5) | GPT-6.2 Terra (then GPT-6.1 Terra) | Grok 4.7 |

- **Off unless you ask.** A repo can set a standing default with `{"mix":{"default":"gpt"}}` in `.deep-skills/model-map.json`; the flag always wins.
- **Needs** a shell, Python 3, and the other vendor's CLI installed and logged in (`codex`, `claude` or `grok`). Missing → the helpers run on your own family, with one warning.
- **Your code goes to that vendor.** Every mixed run says so in one line before any helper starts.
- **Newest model first.** Each list starts with the newest model of its line your account has (`latest`), never below the pinned model shown. This applies with or without `--mix`, so a Codex user may get a newer GPT model than 0.3.0 used.
- **Grok and every Windows path are untested** so far. Details: [`plugins/deep-skills/HOSTS.md`](plugins/deep-skills/HOSTS.md) § Model mix.

### In-session commands

Say these any time *while a skill is running*; it services the command and returns to where it was. `/deep-implement` and `/deep-docs` have none.

| Skill | Command | What it does |
|---|---|---|
| `/deep-plan` | `/drill <note>` | Deepen the current question in-session (shared context), then resume. |
| | `/breakout <note>` | Hand a compact briefing to an isolated fresh subagent; return only its distilled answer (protects main context). |
| | `/gaps` | Run a gap-analysis round; surface gaps, conflicts, and assumptions as follow-up questions (repeatable). |
| | `/risks` | Produce a risk assessment of the emerging plan. |
| | `/constraints` | Suggest likely constraints and ask for yours; fold accepted ones into the plan. |
| | `/columbo` | Fresh-agent "one more thing" completeness gut check on the written plan. |
| `/deep-plan-review` | `/multi-agent` | Escalate the current review to parallel mode (same as the `--multi-agent` flag). |
| | `/columbo` | Optional fresh-agent completeness check — *"could a fresh agent execute this plan?"* |
| `/deep-code-review` | `/multi-agent` | Escalate the current review to the full fleet (same as the `--multi-agent` flag). |
| `/deep-bugfix` | `/skip-cluster` | Close the current cluster without fixing: revert its edits, leave statuses untouched, record it as skipped, move on. |
| | `/show-proof` | Print the current cluster's proof verdict with its full hop-by-hop chain (or test evidence). |
| | `/widen` | Escalate the current cluster's containment from 1 hop to 2 hops and re-run it. |

## The deep-goal add-on (optional)

**`/deep-goal`** is a separate, optional **add-on plugin** — bundled free in the same marketplace — that runs the whole relay above from **one invocation** — an autonomous, rigor-gated **conductor**. It is *not* part of the deep-skills plugin (which stays exactly six skills): deep-goal knows the six core skills; the core skills never require deep-goal.

```
            ┌──────────────────────────  /deep-goal (conductor — optional add-on)  ─────────────────────────┐
            │      resolve rigor → walk the stage list → dispatch fresh agents → verify artifacts → report  │
            ▼               ▼                  ▼                  ▼                ▼               ▼
/deep-plan  ──▶  /deep-plan-review  ──▶  /deep-implement  ──▶  /deep-code-review  ──▶  /deep-bugfix  ──▶  /deep-docs
                                                                  └────────── (re-review loop) ──┘
```

A single `--rigor=<yolo|poc|mvp|prod>` dial selects — from data, repo-overridable — which stages run, how interactive planning is, what auto-triage accepts, and how many review→fix rounds the loop may take. Interactive stages (planning at mvp/prod) run inline; autonomous stages each get a fresh subagent; the conductor advances only when the stage's **artifact exists and its manifest line flipped** — never on a subagent's word. State lives in `00-Manifest/pipeline.md` (kill + re-invoke = resume); every run ends with a `run-report.md` surfacing everything decided autonomously.

> **Hosts:** deep-goal is designed and verified on **Claude Code** (the host floor). On Codex, Cursor, and Copilot it degrades to inline sequential execution — functional, but prod-rigor runs may hit context limits; see [`plugins/deep-goal/HOSTS.md`](plugins/deep-goal/HOSTS.md) for the honest per-host matrix before running it anywhere else.

**Flags** (natural-language-first, like everything in the series):

| Flag | Say | What it does |
|---|---|---|
| *(goal argument)* | *"run deep-goal on \<feature\>"* | The feature/goal to take through the pipeline. |
| `--rigor=<level>` | *"at mvp rigor"*, *"yolo it"* | Pick the rigor level; omitted → asked before launch, together with `--max` if that's missing too (recommends mvp). |
| `--max=<smartest\|smarter\|smart>` | *"use the smartest models"*, *"keep it to smarter models"* | Highest model level any stage may use. With smartest: planning, plan review and code review on Fable 5.2, building and bug fixing on Opus 5.5, docs on Sonnet 5.5. Omitted → asked (recommends your current model's level). |
| `--mix=<claude\|gpt\|grok\|multi\|off>` | *"mix in GPT"*, *"use all three model families"* | Run some stages' helpers on another model family. `--mix=gpt` in a Claude session: plan review, code review and docs use GPT helpers. `multi` rotates three families over the six stages. Both reviews always run on a different family than the stage they review. Off unless you ask. |
| `--from-plan[=<path>]` | *"continue from my plan"* | Adopt a plan you already made with `/deep-plan` instead of planning again; the run starts at plan review (mvp/prod) or implement (yolo/poc). An interactive `/deep-plan` offers this hand-off when deep-goal is installed. |
| `--dry-run` | *"preview the run"* | Print the resolved pipeline, the model each stage would run on, and cost bands, then stop — dispatches nothing, needs no deep-skills install. |
| `--budget=<band>` | *"cap spend at ~500k tokens"* | Soft token ceiling checked between stages; crossing pauses + notifies; re-invoke to resume. |
| `--gate=<stage>` | *"pause before implement"* | Human checkpoint before a named stage, even in an autonomous run (repeatable; survives resume). |
| `--worktree` | *"build in a worktree"* | One conductor-owned worktree for all post-planning stages; the run report ends with merge instructions. |

Before anything runs, deep-goal shows a **launch card** — goal, effort name, rigor, model level, the model for each stage, and which family runs each stage's helpers — and at mvp/prod waits for *Launch* (nothing is written if you cancel). Model details: [`plugins/deep-goal/README.md`](plugins/deep-goal/README.md).

Requires **deep-skills ≥ 0.4.0** installed alongside (verified at launch). deep-goal ships free in the same marketplace — install it with `/plugin install deep-goal@reurgency` (after `/plugin marketplace add reurgency/marketplace`). Training page: [`docs/Training/deep-goal.md`](docs/Training/deep-goal.md).

## Learn the skills

New to the Deep-\* series? Work through the **[Training Program](docs/Training/README.md)** —
an overall curriculum plus a hands-on page for each skill
([`/deep-plan`](docs/Training/deep-plan.md) ·
[`/deep-plan-review`](docs/Training/deep-plan-review.md) ·
[`/deep-implement`](docs/Training/deep-implement.md) ·
[`/deep-code-review`](docs/Training/deep-code-review.md)) with objectives, exercises, and
mastery checklists.

## Install

The same skills install natively on each host. Full commands, the capability matrix, and per-host caveats live in **[`plugins/deep-skills/HOSTS.md`](plugins/deep-skills/HOSTS.md)**.

| Host | Skills | Parallel fan-out | Per-agent model | Install |
|---|---|---|---|---|
| **Claude Code** | ✓ | ✓ | ✓ | `/plugin marketplace add reurgency/marketplace` → `/plugin install deep-skills@reurgency` |
| **Codex** | ✓ | ✓ | ✓ | `codex plugin marketplace add reurgency/marketplace` → `/plugins` → install ¹ |
| **Cursor** | ✓ | ✓ | ✓ | `/add-plugin deep-skills` (or Customize → Marketplace) ¹ |
| **Copilot CLI** | ✓ | gate ² | ✓ | `copilot plugin marketplace add reurgency/marketplace` → `copilot plugin install deep-skills@reurgency` |
| **Copilot / VS Code** | ✓ | ⚠ sequential ² | ✓ | file-based: set `chat.agentSkillsLocations` → `plugins/deep-skills/skills` (no marketplace) |

```bash
# Claude Code (reference host)
/plugin marketplace add reurgency/marketplace
/plugin install deep-skills@reurgency
```

Update later with `/plugin marketplace update reurgency`.

¹ Manifest authored; the empirical capability gate (install + run a full cycle, confirm fan-out + model binding) is **pending** — see `HOSTS.md`. Fast-moving schema/command details are marked **RE-VERIFY** there.
² VS Code Copilot's docs show only **sequential** handoffs. If the gate confirms no parallel fan-out, `deep-plan` and `deep-implement` run fully and the fleet skills (`deep-code-review`, `deep-plan-review`, `deep-bugfix` — per-cluster diagnose and fix agents plus fresh proof agents — and `deep-docs` — per-boundary survey and per-card anchor-verify agents) route to a single-agent fallback on that host only.

## Repo layout

```
Deep-Skills/
├── .claude-plugin/
│   └── marketplace.json            # install catalog (deep-skills + deep-goal)
├── plugins/
│   ├── deep-skills/
│   │   ├── .claude-plugin/plugin.json   # Claude Code manifest
│   │   ├── .codex-plugin/plugin.json    # Codex manifest        ┐ thin per-host manifests,
│   │   ├── .cursor-plugin/plugin.json   # Cursor manifest       ┘ one shared skills/ tree
│   │   ├── HOSTS.md                # per-host install + capability matrix + maintainer rules
│   │   ├── skills/                 # auto-discovered (the single source of truth)
│   │   │   ├── deep-plan/          # SKILL.md + references/ + scripts/ + templates/
│   │   │   ├── deep-plan-review/
│   │   │   ├── deep-implement/
│   │   │   ├── deep-code-review/
│   │   │   ├── deep-bugfix/
│   │   │   └── deep-docs/
│   │   └── directives/             # Deep-Learn registry — sibling of skills/ so the
│   │                               #   self-locating loader resolves it on every host
│   └── deep-goal/                  # OPTIONAL ADD-ON — the pipeline conductor
│       ├── HOSTS.md                #   (own plugin, own manifests, own HOSTS.md;
│       └── skills/deep-goal/       #    requires deep-skills ≥ 0.4.0, never vice versa)
├── docs/
│   └── roadmap/                    # self-learning directive-loop design notes
└── README.md
```

## Development

- **Validate before distributing:** `claude plugin validate .`
- **Versioning:** `plugin.json` pins `version`. While iterating, you can *remove* the `version` field so every commit auto-updates installs (Claude Code falls back to the git commit SHA); for releases, bump semver and tag.
- **Dogfooding:** developed and exercised against the Maûdel codebase; run artifacts (`.deep-skills/<feature>/…`) live in the *target* repo, not here.

## License

MIT
