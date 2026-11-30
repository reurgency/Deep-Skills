<!-- Written by the worth-doing check (SKILL.md step 3) INSTEAD of plan.md, beside the plan path
     (default `.deep-skills/<effort>/01-Plan/no-go.md`) - on an autonomous no-go, or when an
     interactive user chooses stop. A no-go verdict needs a demonstrably false premise - every
     evidence line cites file:line or a measured result; a stop on a concern records the doubt
     and its evidence instead. The Override line is the only field a human edits: set it to
     `Override: proceed` and re-run deep-plan (or re-invoke deep-goal) to plan anyway. deep-plan
     rewrites it to `Override: consumed <YYYY-MM-DD>` once that plan is written. The second header
     line carries the same Base · Max · Helpers on · Models · External spend facts as
     plan-template.md's header line, same rules, for the helpers launched before the check - deep-goal
     copies them from here when the plan stage halts on a no-go. -->

# No-go - <effort-name>

> **Date:** <YYYY-MM-DD> · **Mode:** <autonomous - premise false | interactive - premise false, user chose stop | interactive - user stopped on a concern>
> **Base:** <session model id> · **Max:** <smartest | smarter | smart> · **Helpers on:** <only when mix ≠ off, else omit: the family and whose helpers, e.g. `GPT (planning helpers)`, or `Claude (fallback from GPT: codex not logged in)`> · **Models:** <role> <model id>, … <roles actually launched before the check, e.g. `explore <id>, breakout <id>`; inline planning = base; note any access fallback as `<id> (fallback from <id>)` or `<id> (fallback from <family>: <reason>)`; an external helper as `<role> <id> via <cli>` with its record notes (`(latest:<line>)`, `(pinned - codex reports no model)`), e.g. `explore gpt-6-sol via codex`> · **External spend:** <only when mix ≠ off, else omit: summed launcher usage, e.g. `412k tokens ($3.10)`; `not counted` for helpers with no token counts>

**Verdict:** <one sentence - the premise shown false (e.g. "the stated outcome is already observable"), or, for a stop on a concern, the doubt the user stopped on (e.g. "a cheaper alternative covers most of the value")>

## Evidence

- <claim> - `<path:line>` | `<command>` → <measured result>
- ...

## What would change the verdict

<the fact, measurement, or changed requirement that would make this worth planning>

Override: none
