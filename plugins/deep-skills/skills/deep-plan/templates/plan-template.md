# <Feature Name>

> **Status:** ready to review · **Risk:** <low|medium|high> · **Mode:** <single-phase|multi-phase> · **Primary file(s):** <path(s)>
> **Base:** <session model id> · **Max:** <smartest | smarter | smart> · **Helpers on:** <only when mix ≠ off, else omit: the family and whose helpers, e.g. `GPT (planning helpers)`, or `Claude (fallback from GPT: codex not logged in)`> · **Models:** <role> <model id>, … <roles actually launched this run, e.g. `explore <id>, breakout <id>, columbo <id>`; inline planning = base; note any access fallback as `<id> (fallback from <id>)` or `<id> (fallback from <family>: <reason>)`; an external helper as `<role> <id> via <cli>` with its record notes (`(latest:<line>)`, `(pinned - codex reports no model)`), e.g. `explore gpt-6-sol via codex`> · **External spend:** <only when mix ≠ off, else omit: summed launcher usage, e.g. `412k tokens ($3.10)`; `not counted` for helpers with no token counts>

## Context

Why this change is being made - the problem or need, what prompted it, and the intended outcome. Self-contained: a fresh agent reads only this doc + the repo.

**Measured:** <fact> - `<command that produced it>` → <result>. One line per empirical probe run during exploration (SKILL.md step 3); omit when none ran.

## Constraints

Performance, compatibility, security, scope, deadline, platform constraints that the design must honor. (Populated by `/constraints`; omit the section if none.)

## Assumptions  <!-- autonomous runs (`--autonomous`) only; omit in interactive sessions -->

One row per planning question the session answered **itself** instead of asking the user (see `references/autonomous-mode.md`). Every self-answered question lands here - none are silently absorbed into prose.

| # | Question | Chosen answer | Why |
|---|---|---|---|
| 1 | <the question that would have been asked> | <the answer chosen> | <one-line rationale - evidence from exploration, convention, or stated best judgment> |

## Approach

The recommended approach in a few sentences. Record each rejected alternative in **Rejected approaches** below. Name existing functions/utilities/patterns to reuse, with their paths.

## Rejected approaches  <!-- omit if none were considered and rejected -->

Alternatives weighed and not taken - never dropped into prose, so they aren't retried blind. One entry each:

- **What:** <the alternative, one line>
  **Why rejected:** <the evidence or trade-off that ruled it out>
  **Reconsider if:** <the condition that would make it the better choice>

## Steps  <!-- single-phase plans -->

1. <step> - files touched, functions reused.
2. <step>
3. ...

## Phases  <!-- multi-phase plans; replaces Steps. See references/phase-structuring.md -->

### Phase 1 - <title>
- **Goal:** <one sentence>
- **Prerequisites / inputs:** <or "none">
- **Files:** <paths>
- **Steps:**
  1. <action>
  2. <action>
- **Acceptance / validation:** <commands / tests / observable behavior>

### Phase 2 - <title>
- ... (same shape)

## Files

Files to create/modify. For a pattern repeated across many files, describe the pattern once and list a few representative paths.

## Verification

How to prove the change works end-to-end: run the app, MCP tools, tests, observable behavior. State what "done" looks like.

**Empirical check (required):** <the one check that proves the core claim by RUNNING something against reality - a probe, a real-data run, a measurement, driving the actual surface> → expected: <the observation that confirms it> · run after: <Phase N - the phase that completes the claim; multi-phase only, default the last>. "Tests pass" does not qualify. The check never mutates shared or live data or state - if proving the claim would need a live write, name the check's dry-run form instead. Use `none - <reason>` only for a change with no observable runtime claim (pure refactor, docs).

### Interaction & re-entry  <!-- include ONLY if the feature adds a user-triggered action/submit/navigation or a stateful/resumable flow; omit otherwise -->

For features that add a user-triggered action (button/submit/navigation) or a stateful flow a user can abandon and restart, the plan must **specify**, not leave implicit:

- **Double-submit / in-flight handling** - what suppresses a second click (or a click while the first is in flight); name the guard. An action with no in-flight state can fire twice - and if it kicks off a backend run, each click spawns a duplicate run.
- **Processing feedback** - what the user sees during the async handoff (spinner / disabled / "Launching…"). A handler that does real work but renders nothing reads as "the button does nothing," driving the repeat-click.
- **Navigation fallback** - every introduced route resolves, and a `**`/wildcard fallback exists so an unmatched URL degrades gracefully instead of hard-crashing.
- **Re-entry story** - start → abandon → restart: are stale artifacts from a prior run detected and reconciled, does re-entry signal "a prior run exists" (resume/overwrite/fresh), and is a re-run idempotent (no duplicated side effects)?

## Activation

How the change goes live **after merge** - planned now, not discovered later:

- **Go-live steps:** <restart X | watch reload | client / MCP reconnect | migration on boot | deploy step | `none - takes effect on merge`>
- **Prove-it-live check:** <the observation or before/after measurement that confirms it is actually live, not merely merged>

A plan whose job, handler, or backfill mutates a live store names its **dark-launch flag** (off by default) and the **dry-run** that logs what it would change - reading that dry-run's output on real data is the go/no-go for enabling it. Schema migrations run by the framework's migrate step are exempt from the flag + dry-run rule, but still state their rollback (a working down, or the backup / expand-contract path).

## Risks

Material risks and their mitigations/fallbacks. (Populated by `/risks`; omit if none.) Also lands here: a worth-doing **concern** or an **overridden no-go** verdict (SKILL.md step 3), and - in interactive sessions - any unmeasured premise the plan depends on.

## Deferreds

Items consciously deferred - never dropped into prose. One entry each:

- **What:** <the deferred item, one line>
  **Why deferred:** <reason / dependency>
  **Integration:** <how it must connect back to the completed work when done>

## Phase Summaries  <!-- multi-phase only; left EMPTY at planning time -->

*Execution agents (`/deep-implement`) append one summary per completed phase below. Do not fill during planning.*
