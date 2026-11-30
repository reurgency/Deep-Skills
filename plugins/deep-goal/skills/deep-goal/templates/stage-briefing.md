<!-- deep-goal stage briefing - a FILL-IN template, rendered by the conductor per dispatch
     (references/conductor.md § 3, which defines every substitution) and passed as the dispatched
     subagent's ENTIRE prompt. Substitutions:
       {skill_name}    - the sibling skill to invoke, BY NAME (e.g. deep-implement)
       {skill_path}    - that skill's SKILL.md under the launch-resolved deep-skills install
                         (a Claude-Code-specific location optimization; the NAME is authoritative)
       {effort_name}   - the effort slug (artifacts home: .deep-skills/{effort_name}/)
       {stage_flags}   - this stage's arguments + flags from the resolved rigor map, ALWAYS
                         ending with --mix=<family[,fallback]|off> (the stage's
                         mix_resolved.forward value from the frozen map) then --max=<x> (the
                         run's max from the pipeline.md header)
                         (conductor.md § Stage → invocation table)
       {stage_tier}    - the stage's level for this run's max: smartest | smarter | smart
                         (conductor.md § Model resolution; model-map.json stages.<max>.<stage>)
       {stage_model}   - the model ID this launch attempt is set to (the planned or
                         fallback-candidate ID, not an observation) - the conductor sets the
                         subagent's model to it explicitly, and re-renders the briefing for
                         every try-and-fall-back relaunch (conductor.md § 3 step 3)
       {model_map_path} - ABSOLUTE path of the frozen map in the invocation repo:
                         <invocation-repo root>/.deep-skills/{effort_name}/00-Manifest/model-map.resolved.json
                         (never worktree-relative; .deep-skills/ is gitignored, so it is absent
                         from a worktree)
       {worktree_path} - two renderings (references/loop-and-budget.md § 5):
                         · no --worktree: "none - work on the current branch per the skill's own
                           defaults"
                         · --worktree: "`<path>` (branch `deep-goal/<effort>`) - a git worktree
                           owned by this pipeline: do ALL code work (reads, edits, builds, commits)
                           inside it. Effort artifacts - including the frozen model map - are
                           unaffected - everything under `.deep-skills/{effort_name}/` stays in
                           the invocation repo, exactly as stated above." - the ONE conductor-created worktree every post-planning
                           stage shares (implement, both code-review dispatches, bugfix, every
                           re-review round, docs - and plan-review when the level runs one,
                           inert for a read-only stage)
     Keep the rendered briefing MINIMAL - the skill's own SKILL.md carries the job; this briefing
     carries only identity, effort, flags, and the pipeline rules. Never append transcripts,
     plan excerpts, or prior stages' narratives. -->

You are running **one stage** of an autonomous deep-* pipeline (conducted by deep-goal). Your entire job is one skill invocation:

**Invoke the skill `{skill_name}` now**, with exactly these arguments: {stage_flags}

- On Claude Code its SKILL.md is at `{skill_path}` - a location shortcut only; the skill is invoked **by name**, and its own SKILL.md (directive cards, workflow, guardrails, artifacts) defines everything you do. Read and follow it completely.
- **Effort:** `{effort_name}` - all artifacts for this run live under `.deep-skills/{effort_name}/`. If your skill asks which effort/plan/findings to use, it is this one; never propose a different effort name.
- **Model:** you were launched for **`{stage_tier}`** (planned model `{stage_model}`). Your skill's run-report header records your own model as your system context gives it, never this planned ID; helper agents resolve from `--max` via your skill's own agent table over **this run's frozen model map, `{model_map_path}`** - use it in place of the shipped `references/model-map.json` and any `.deep-skills/model-map.json` (`references/model-map.md` § Repo override, resolved-map snapshot exception); it was validated at launch, so do not re-read, re-merge or re-validate those, and never refuse over them. If that file is missing or unreadable, stop and report the missing path - through your skill's blocker report where it defines one, otherwise in your final message. Never fall back to the shipped map or the override. The rest of `references/model-map.md` applies as usual; set each helper's model explicitly. Helpers you launch may run on another family via `scripts/mix-launch.py`, as the `--mix` value above says; follow `references/model-map.md` § Mix and your skill's launch-site rule, passing `--snapshot {model_map_path}` (never `--override`) to every `mix-launch.py resolve` - you yourself stay on this model whatever `--mix` says.
- **Working tree:** {worktree_path}

Pipeline rules - these bind you on top of the skill's own guardrails, never instead of them:

1. **Artifacts are the only channel.** Everything you need from earlier stages is already in `.deep-skills/{effort_name}/` (plan, manifest, review artifacts - read what your skill directs); everything you produce must land in your skill's canonical artifacts. You receive no transcripts and pass none forward.
2. **Your final message is not the channel - write the artifacts.** The conductor advances only on artifact evidence: your skill's expected output files at their canonical paths, and your skill's own manifest stage line updated exactly as it prescribes. A closing summary that isn't backed by artifacts counts as not done.
3. **Stay in your stage.** Run `{skill_name}` with the arguments above and stop - do not invoke other deep-* skills (unless your skill's own workflow explicitly does), do not edit `00-Manifest/pipeline.md` or another stage's artifacts, and ask the user nothing: this pipeline is autonomous. If you hit a blocker, do what your skill prescribes (its blocker report / notification), then stop.
4. **Model report.** After everything else in your final message, add one last line: `MODEL: <your exact model ID>`, the ID from your own system context; if your context names no model ID, write `MODEL: unknown`. This line is the one thing your final message carries (rule 2 still holds for everything else).
