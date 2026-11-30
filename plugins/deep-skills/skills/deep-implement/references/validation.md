# Validation

Validate every phase before committing or gating. Scope validation to the **changed files and their imports** - pre-existing errors elsewhere are expected noise; block only on **new** failures introduced by the phase.

## Host-command discovery

The skill ships **no hardcoded commands**. Discover what the host project runs - once per run, reused for every phase - in this order:

1. **Manifest scripts** - `package.json` root first, then workspaces/sub-apps (`workspaces` field, or visible `apps/*`, `packages/*`). Look for `typecheck`, `tsc`, `test`, `lint`, `check`, `build`. Non-JS ecosystems follow the same ladder with their manifests (`pyproject.toml`, `Cargo.toml`, `go.mod`, `Makefile`).
2. **CLAUDE.md / agent guidance files** - root and per-app. Projects document their canonical check commands here, including **conditional extras** ("run test X after editing Y", "run binaries from the app dir, never from root"). These override generic script guesses, and conditional extras become phase triggers (below).
3. **Tool config files** - `tsconfig*.json`, `angular.json`, `eslint.config.*`, test-runner configs - to confirm which tools exist, which tsconfig a typecheck targets, and which package manager/runner invokes them (match the lockfile: `bun.lock` → `bunx`/`bun test`, `pnpm-lock.yaml` → `pnpm`, etc.).

**Hard rule: NEVER read `.env` or any secrets file during discovery** - not for commands, ports, or anything else. A needed command not found in the sources above ⇒ ask the user (collaborative) or record it as a discovery gap in the phase summary (autonomous) - never silently skip the check.

Run tools from where the project expects them (often the app/package directory). Don't reach for `npx <tool>` from a root that has no install of it - `npx` may fetch an unrelated placeholder package and hang.

### Example - discovery output for one host project

The following is **an example of what discovery finds in one Angular + Bun monorepo, explicitly not skill behavior** - a different project yields different commands:

- `cd apps/ui && bunx tsc --noEmit -p tsconfig.app.json` - UI typecheck (per-app guidance; `angular.json` confirms the tsconfig).
- `cd apps/api && bunx tsc --noEmit` - API typecheck.
- `cd apps/api && bun test <path>` - targeted API tests.
- `cd apps/api && bun test src/tests/prompt-assembly-evaluation.test.ts` - a snapshot test that project's CLAUDE.md requires **only when** prompt-assembly inputs change: a textbook conditional extra (rule 2).

## Per-phase checks

| Check | When |
|---|---|
| Typecheck / compile of each changed app or package | Every phase |
| Targeted tests for changed files | Every phase that touches code with tests |
| Combined run of the affected suite | Every phase that touches code with tests (see below) |
| Build | When the phase warrants it (build config, routing, bundling, new entry points) |
| Lint | When the project's guidance treats lint as a gate |
| Conditional extras from rule 2 | When the phase touches the paths the guidance names |

**Run the suite together, not only per-file.** Always include at least one invocation that runs the affected suite as a single combined run (e.g. the package's plain `test` script), even when also running targeted per-file tests. Cross-file interference - shared database handles, module-level state, port collisions, global teardown ordering - only reproduces in the combined run.

## Test output capture

Run tests non-interactively (`CI=true`, or the runner's non-TTY/reporter flag) so output survives capture - some runners' TTY output doesn't survive plain shell redirection. Judge the run by its **exit code** and the runner's own summary line, not by skimming output; on failure, read stderr for the real cause. A run whose result you couldn't observe is not a pass.

## Verdict

A phase passes when: typecheck/compile of changed apps is clean (no new errors), relevant tests are green in both the targeted and combined runs, every triggered conditional extra passes, and - on the phase that runs it - the plan's Empirical check is not failed (below). Other behavioral validation (run the app / Playwright) only when the phase's acceptance criteria call for it. Record the verdict in the phase summary, **naming the commands actually run** - and any check that couldn't be discovered or run, so a missing check never reads as a passed one.

**Green ≠ verified for external shapes.** If the phase produces a payload an external consumer reads (CLI/binary, third-party API, SDK, AI harness/model endpoint), a clean typecheck and green tests do **not** confirm the consumer accepts that shape - repo checks aren't ground truth for an out-of-repo contract (see the construction rules in `references/phase-execution.md`). When the phase's shape was verified against ground truth (sibling client, schema/docs, real probe), note it in the summary; when it wasn't reachable, record the shape as **unverified** rather than letting green imply confirmation.

**The plan's Empirical check.** When the plan's Verification names an **Empirical check** (not `none - <reason>`), run it once the phase the plan names for it is done - none named: the last phase; single-phase plans: before the final verdict. It runs something against reality (a probe, a real-data run, a measurement, driving the actual surface); green tests never substitute for it. It **never mutates shared or live data or state**: a check that would need to is run in its dry-run form, or recorded `unverified - needs a live write`. Record the command and the observed result in that phase's summary as `Empirical check: verified - <observation>` / `failed - <observation>` / `unverified - <reason>`. A **failed** check blocks like any validation failure (fix loop, cap 2, then the blocker report) - it is exempt from the "block only on new failures in changed files" scoping above. A check that **cannot be run in this environment** (needs credentials, a service, or data that isn't available) is recorded `unverified` with the reason - never silently passed, and never on its own a blocker in an autonomous run (collaborative: say so at the gate). The `.env` / secrets hard rule above still applies. A plan with `none - <reason>` records `Empirical check: none - <reason>`.

## Under `--mix` - the orchestrator validates, the fix loop starts fresh

When a phase agent ran on another family (`references/phase-execution.md` § Helper family), it never builds or runs tests - the temp copy it worked in has no installed dependencies. So **the orchestrator always runs this file's checks itself**, on your tree, after the launcher has applied the diff and the report's `## Commands to run` have run. The fix loop (SKILL.md § 5) changes shape, because an external writer can't see its own failure:

1. **Failed validation → revert first:** `<interp> scripts/mix-launch.py revert <result>`. It first restores the phase's `--allow` paths to the post-apply checkpoint (undoing the `## Commands to run` output), then reverses the patch. The tree is back at the attempt's starting state, and the applied marker is cleared in the resume record (`references/commit-and-handoff.md` § Resume). A path that changed after the commands ran (or, with no post-command record, after the checkpoint) is kept, and revert returns `revert-conflict` with `diverged`. A `revert-conflict` (the tree moved since the apply) → blocker report, never a guess.
2. **Attempt 2 = a fresh external writer** from that state: the same brief and `--allow`, plus the failing check's command and output written to a temp file and passed as one more `--input`, with one line in the brief - *"Attempt 1 failed validation; the output is in <file>. Fix the cause."* It counts against the same 2-attempt cap.
3. **Attempt 2 fails too** → revert, then the blocker report (`templates/blocker-report.md`) + notify. Nothing is committed and the tree is clean.

A phase that fell back to base (step 4b) uses the ordinary in-session fix loop.
