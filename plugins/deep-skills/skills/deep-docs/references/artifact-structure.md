# Artifact structure - the `.deep-skills/` convention

> **Series-shared reference.** This file is copied **verbatim** into every deep-* skill's `references/` directory (the series standalone rule forbids cross-skill references). All copies must stay byte-identical, or be intentionally marked divergent at the top of the changed copy. A series consistency sweep verifies this.

All deep-* skills read and write their **artifacts** under the host project's `.deep-skills/` directory, one subdirectory per effort. **Skills** themselves stay wherever they are installed (e.g. `.claude/skills/`); only artifacts live here.

## Directory layout

```
.deep-skills/model-map.json   optional repo-level model override (core; read by every skill - see below)
.deep-skills/<effort-name>/
  00-Manifest/        manifest + summary + status for the effort
  01-Plan/            deep-plan output
  02-Plan-Review/     deep-plan-review output
  03-Implementation/  deep-implement work summary + acceptance check-off
  04-Code-Review/     deep-code-review report, findings.json, certificate
  05-Security/        deep-security artifacts (future effort)
  06-Bug-Fix/         deep-bugfix rounds - round-N/ per fix round (append-only)
  07-Docs/            deep-docs pointer → in-repo docs/ai-map/ (the canonical map output)
  08-09               reserved
```

Canonical file names per stage:

- `01-Plan/plan.md` - the plan document (deep-plan).
- `01-Plan/no-go.md` - deep-plan's worth-doing exit: written **instead of** plan.md when the check finds the premise false (autonomous) or the user chooses stop (interactive). Its `Override:` line (`none` | `proceed` | `consumed <date>`) is set to `proceed` by a human, which makes the next deep-plan run plan anyway; deep-plan rewrites it to `consumed` once that plan.md is written. Under an explicit plan-path override, no-go.md sits beside that path.
- `02-Plan-Review/review.md` - the full review report (deep-plan-review).
- `03-Implementation/summary.md` - work summary + acceptance check-off (deep-implement).
- `04-Code-Review/report.md`, `findings.json`, `certificate.md` - code review artifacts (deep-code-review).
- `06-Bug-Fix/round-N/scope.json`, `round-N/diagnosis-<CL-K>.md` (one per cluster), `round-N/fix-summary.md`, `round-N/root-causes.json` (under `--learn`) - round scope + per-cluster diagnosis records + per-cluster fix records + root-cause records (deep-bugfix; rounds are append-only, next round = max existing + 1).
- `07-Docs/` - in effort mode, a **pointer** to the canonical in-repo `docs/ai-map/` (deep-docs writes the map to `docs/ai-map/`, not into the effort dir): `MAP.md`, `index.json`, `subsystems/`, `references/`, `coverage.md`, `learn-signal.json`.

## Repo-level core file: `.deep-skills/model-map.json`

`.deep-skills/model-map.json` (**repo level**, sibling of the effort dirs, not per-effort) is an optional, user-edited override of the shipped model map (`references/model-map.json`). It is a **core** file: **every** deep-* skill - and any orchestrator - reads it at launch, before launching any agent, merges it over the shipped map, and validates it (rules: `references/model-map.md` § Repo override). Sole exception: a stage whose orchestrator names (in a briefing or an inline invocation) a resolved-map snapshot (`00-Manifest/model-map.resolved.json`, below) uses that snapshot instead and does not re-read this file (`references/model-map.md` § Repo override). Skills only read it; the repo owner (or a future dashboard) writes it. It is distinct from the orchestrator-owned `rigor-map.json` below, which core skills never read.

## `00-Manifest/manifest.md` format

One status line per stage, each linking to that stage's artifacts:

```markdown
# <effort-name>

| Stage | Status | Artifact |
|---|---|---|
| 01 Plan | <pending | in progress | complete | no-go> | [plan.md](../01-Plan/plan.md) (or [no-go.md](../01-Plan/no-go.md) when `no-go`) |
| 02 Plan Review | <pending | in progress | complete> | [review.md](../02-Plan-Review/review.md) |
| 03 Implementation | <pending | in progress | complete> | [summary.md](../03-Implementation/summary.md) |
| 04 Code Review | <pending | in progress | complete> | [report.md](../04-Code-Review/report.md) |
| 06 Bug Fix | <pending | in progress | complete> | [06-Bug-Fix/](../06-Bug-Fix/) |
| 07 Docs | <pending | in progress | complete> | [docs/ai-map/](../../docs/ai-map/) |

<one-paragraph effort summary>
```

Each skill updates its own stage's status line (and the summary, if it changes the picture) when it finishes.

## Manifest creation rule

**Any deep-* skill creates `00-Manifest/manifest.md` if it is absent** when the skill first writes to the effort directory. Manifest creation is *not* deep-plan-exclusive - a mid-series entry (e.g. reviewing code on a branch that never had a deep-plan) creates the manifest itself, with earlier stages marked `pending` or `n/a`.

## Effort-name rules

- `<effort-name>` is a **kebab-case slug**.
- **deep-plan** proposes the slug derived from the feature name; the **user confirms** (or supplies their own) before anything is written.
- **Autonomous-mode carve-out (deep-plan `--autonomous`):** an autonomous planning run never asks - the slug is either supplied up front via `--effort=<slug>` (e.g. by a caller naming the effort dir before dispatch) or auto-derived by the skill and **stated** in its output, not asked.
- **Mid-series entry without a plan** (any other deep-* skill starting fresh): ask the user for the effort name, **defaulting to the current branch name** (slugified).

## Add-on extensions

Orchestrator add-ons that drive the deep-* series (dispatching the core skills over this same artifact tree) may extend the layout without changing any core skill's behavior. They may rely on documented core flags (for example deep-plan's `--confirmed` and every skill's `--max`) and on the core files above; their own extensions are:

- `00-Manifest/pipeline.md` - orchestrator-owned pipeline state (rigor level, resolved stage list, dispatch records, gates, blockers, spend). Written only by the orchestrator.
- `00-Manifest/run-report.md` - orchestrator-owned final run report.
- `00-Manifest/model-map.resolved.json` - orchestrator-owned resolved-map snapshot: the whole merged, validated model map (incl. `_utility_unused`) frozen at the run's launch. Written only by the orchestrator; a core skill reads it only when the orchestrator names it (`references/model-map.md` § Repo override).
- `.deep-skills/rigor-map.json` (**repo level**, sibling of the effort dirs, not per-effort) - an optional user-edited override of an orchestrator's shipped rigor defaults.

Ownership rule: core skills never write these files and never read them (sole exception: the resolved-map snapshot, read when the orchestrator names it), and treat unknown files in `00-Manifest/` as opaque - each skill updates its own stage line in `manifest.md` and leaves everything else untouched. Likewise, an orchestrator never writes a core skill's stage line (it reads statuses; the summary paragraph is its only manifest write).

## Legacy note

Pre-retrofit plans (e.g. under `~/.claude/plans/`) remain reachable via an **explicit path argument** to any deep-* skill. Only the *defaults* moved to `.deep-skills/`; explicit paths are always honored.
