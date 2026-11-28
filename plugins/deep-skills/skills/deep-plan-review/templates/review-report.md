<!-- Full review report, written to `.deep-skills/<effort>/02-Plan-Review/review.md`.
     A findings *summary* + link to this report is recorded in the plan document (see stub at the bottom).
     Date in absolute form. -->

# Review Report - <effort-name>

> **Plan:** [plan.md](../01-Plan/plan.md) · **Reviewed:** <YYYY-MM-DD> · **Mode:** <single-agent | multi-agent (N agents)> · **Verdict:** <Blockers: N · Major: N · Minor: N · Nit: N>
> **Base:** <session model id> · **Max:** <smartest | smarter | smart> · **Helpers on:** <only when mix ≠ off, else omit: the family and whose helpers, e.g. `GPT (plan-review helpers)`, or `Claude (fallback from GPT: codex not logged in)`> · **Models:** <role> <model id>, … <e.g. `review agent <id>` (single-agent) or `user-alignment <id>, other dimensions <id>, synthesis <session | id>` (multi-agent); note any access fallback as `<id> (fallback from <id>)` or `<id> (fallback from <family>: <reason>)`; an external helper as `<role> <id> via <cli>` with its record notes (`(latest:<line>)`, `(pinned - codex reports no model)`), e.g. `user-alignment gpt-6-astra (latest:astra) via codex`> · **External spend:** <only when mix ≠ off, else omit: summed launcher usage, e.g. `412k tokens ($3.10)`; `not counted` for helpers with no token counts>

**Per-lens verdict**
- User alignment: <clean | N findings>
- Codebase alignment: <clean | N findings>
- Coherence: <clean | N findings>

### Blockers
- **[<lens>] <title>**
  - Evidence: <plan section> · <path / existing symbol>
  - Impact: <why it matters>
  - Recommendation: <concrete fix>
  - Status: <open | accepted → fixed in plan | deferred → see Deferreds | dismissed by user>

### Major
- ... (same shape)

### Minor
- ...

### Nit
- ...

<!--
Resolution rules:
- Accepted fixes are applied to the plan document, and the finding's Status set to "accepted → fixed in plan".
- Deferred findings are also added to the plan's Deferreds ledger (What / Why deferred / Integration).
- Dismissed findings stay listed with Status "dismissed by user" so the decision is on record.
-->

<!-- Summary stub recorded in the plan document (a short "## Review Findings" section there):

## Review Findings

> **Reviewed:** <YYYY-MM-DD> · **Mode:** <single-agent | multi-agent (N agents)> · **Verdict:** <Blockers: N · Major: N · Minor: N · Nit: N> · **Full report:** [review.md](../02-Plan-Review/review.md)

-->
