#!/usr/bin/env bash
# check-shared.sh - maintainers only; NOT shipped (no plugin manifest references it).
#
# Enforces the series-shared-file rule: every shared reference/script is
# byte-identical across the six deep-skills skills and deep-goal (7 copies).
# Six shared files (SHARED_FILES below): references/model-map.json,
# references/model-map.md, references/host-affordances.md,
# references/artifact-structure.md, scripts/load-active-cards.sh and
# scripts/mix-launch.py (commit the launcher with the exec bit). It also
# validates the model map (shipped + optional repo override), and finds stale
# model/tier wording left in docs.
#
# Usage: scripts/check-shared.sh [--shared | --sync | --stale | --all]
#   --shared  (default) compare every expected copy with the canonical copy
#             (deep-code-review's); missing or differing copy -> FAIL. Never fixes.
#             Also validates model-map.json (canonical + .deep-skills/model-map.json,
#             or $MODEL_MAP_OVERRIDE): ladder incl. latest:<line> floors, stages,
#             the mix block and the reviews rule. The override is merged by the
#             canonical scripts/mix-launch.py merge (the one merge implementation).
#   --sync    copy canonical over every expected copy (creating missing ones),
#             then run --shared.
#   --stale   grep the repo for stale tier words / model ids (see STALE_PATTERNS).
#   --all     --shared + --stale.
# Exit 0 only if every requested check passes.

set -u

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT" || exit 2

CANON_DIR="plugins/deep-skills/skills/deep-code-review"
SKILL_DIRS=(
  plugins/deep-skills/skills/deep-bugfix
  plugins/deep-skills/skills/deep-code-review
  plugins/deep-skills/skills/deep-docs
  plugins/deep-skills/skills/deep-implement
  plugins/deep-skills/skills/deep-plan
  plugins/deep-skills/skills/deep-plan-review
  plugins/deep-goal/skills/deep-goal
)
SHARED_FILES=(
  references/model-map.json
  references/model-map.md
  references/host-affordances.md
  references/artifact-structure.md
  scripts/load-active-cards.sh
  scripts/mix-launch.py
)
# MODEL_MAP_OVERRIDE (maintainers only) points the validator at a scratch override
# file, for probing the override rules without touching the repo's own override.
OVERRIDE="${MODEL_MAP_OVERRIDE:-.deep-skills/model-map.json}"

FAILS=0
pass() { printf 'PASS  %s\n' "$*"; }
fail() { printf 'FAIL  %s\n' "$*"; FAILS=$((FAILS + 1)); }

# ---------------------------------------------------------------- --shared
check_shared() {
  local f d canon copy
  for f in "${SHARED_FILES[@]}"; do
    canon="$CANON_DIR/$f"
    if [[ ! -f "$canon" ]]; then
      fail "canonical missing: $canon"
      continue
    fi
    local ok=1
    for d in "${SKILL_DIRS[@]}"; do
      copy="$d/$f"
      [[ "$copy" == "$canon" ]] && continue
      if [[ ! -f "$copy" ]]; then
        fail "missing copy: $copy"
        ok=0
      elif ! cmp -s "$canon" "$copy"; then
        fail "differs from canonical: $copy"
        diff -u "$canon" "$copy"
        ok=0
      fi
    done
    [[ $ok -eq 1 ]] && pass "$f - ${#SKILL_DIRS[@]} copies identical"
  done
  validate_model_map
}

# ---------------------------------------------------------------- model-map validation
validate_model_map() {
  local canon="$CANON_DIR/references/model-map.json"
  [[ -f "$canon" ]] || return 0   # already reported as missing
  if ! command -v python3 >/dev/null 2>&1; then
    fail "python3 not found - cannot validate model-map.json"
    return
  fi
  local out rc
  out="$(python3 -I - "$canon" "$OVERRIDE" "$CANON_DIR/scripts/mix-launch.py" <<'PY'
import json, re, subprocess, sys, os

canon_path, override_path, launcher = sys.argv[1], sys.argv[2], sys.argv[3]
TIERS = ["smartest", "smarter", "smart"]          # strongest first
RANK = {t: i for i, t in enumerate(TIERS)}        # lower = stronger
STAGES = ["plan", "plan-review", "implement", "code-review", "bugfix", "docs"]
FAMILIES = ["claude", "gpt", "grok"]
MAP_VERSION = 3
TOP = {"map_version", "ladder", "stages", "mix"}
MIX_KEYS = {"default", "phases", "rotation", "family_order", "lines", "cli"}
MIX_OVERRIDABLE = {"default", "phases", "rotation"}
MIX_VALUES = ["claude", "gpt", "grok", "multi", "off"]
PHASE_VALUES = ["base", "mix"]
ROT_TOKENS = ["base", "next"] + FAMILIES
REVIEWS = [("plan-review", "plan", "plan review must use a different model family than planning"),
           ("code-review", "implement", "code review must use a different model family than implementation")]
SMALL = re.compile(r"(?i)haiku|luna|build-fast|(?<![a-z])(mini|nano)(?![a-z])")
LATEST = re.compile(r"^latest:([a-z][a-z0-9]*)$")
VER = r"\d+(?:[.-]\d+)*"
errors = []

def err(path, key, msg):
    errors.append(f"{path}: key '{key}': {msg}")

def load(path):
    try:
        with open(path, encoding="utf-8") as fh:
            return json.load(fh)
    except (OSError, ValueError) as e:
        errors.append(f"{path}: does not parse as JSON ({e})")
        return None

def real(d):
    return {k: v for k, v in d.items() if not k.startswith("_")} if isinstance(d, dict) else d

def line_regex(pattern, line):
    """Regex for ids of one line of a family pattern (claude-<line>-<ver> ...)."""
    parts = re.split(r"(<line>|<ver>)", pattern)
    out = ""
    for p in parts:
        if p == "<line>":
            out += re.escape(line)
        elif p == "<ver>":
            out += VER
        else:
            out += re.escape(p)
    return re.compile("^" + out + "$", re.I)

def check_ladder_list(path, key, fam, ids, utility, lines):
    for i, mid in enumerate(ids):
        if not isinstance(mid, str) or not mid.strip():
            err(path, key, "entries must be non-empty strings")
            return
        if SMALL.search(mid) or mid in utility:
            err(path, key, f"'{mid}' is a small/utility model - never allowed on the ladder")
        if mid.startswith("latest"):
            m = LATEST.match(mid)
            if not m:
                err(path, key, f"'{mid}' is not a valid latest entry; use latest:<line>")
                continue
            if i != 0:
                err(path, key, f"'{mid}' must be the first entry of its list")
            line = m.group(1)
            pat = (lines.get(fam) or {}).get("pattern") if isinstance(lines.get(fam), dict) else None
            if not isinstance(pat, str):
                err(path, key, f"'{mid}': family '{fam}' has no mix.lines pattern")
                continue
            if "<line>" not in pat and line != fam:
                err(path, key, f"'{mid}': family '{fam}' has one line, named '{fam}' (latest:{fam})")
                continue
            rx = line_regex(pat, line)
            pins = [x for x in ids if isinstance(x, str) and not x.startswith("latest") and rx.match(x)]
            if not pins:
                err(path, key, f"'{mid}' needs at least one pinned id of line '{line}' in the same list (its floor)")
    if not any(isinstance(x, str) and not x.startswith("latest") for x in ids):
        err(path, key, "must pin at least one model id (a list cannot be latest: alone)")

def expand_rotation(rot, base):
    named = {t for t in rot if t in FAMILIES}
    used, out = set(), []
    for t in rot:
        if t == "base":
            f = base
        elif t == "next":
            f = next((x for x in FAMILIES if x != base and x not in named and x not in used), None)
            if f is None:
                return None
        else:
            f = t
        used.add(f)
        out.append(f)
    return out if len(set(out)) == len(out) else None

def check_mix(doc, path, complete, merged_phases):
    if "mix" not in doc:
        if complete:
            err(path, "mix", "missing in canonical map")
        return
    mix = real(doc.get("mix"))
    if not isinstance(mix, dict):
        err(path, "mix", "must be an object")
        return
    allowed = MIX_KEYS if complete else MIX_OVERRIDABLE
    for k in mix:
        if k not in allowed:
            msg = "not overridable" if k in MIX_KEYS else "unknown key"
            err(path, f"mix.{k}", msg + "; valid: " + ", ".join(sorted(allowed)))
    if complete:
        for k in sorted(MIX_KEYS):
            if k not in mix:
                err(path, f"mix.{k}", "missing in canonical map")
    if "default" in mix and mix["default"] not in MIX_VALUES:
        err(path, "mix.default", f"'{mix['default']}' is not a mix value; valid: " + ", ".join(MIX_VALUES))
    if "phases" in mix:
        ph = real(mix["phases"])
        if not isinstance(ph, dict):
            err(path, "mix.phases", "must be an object of stage -> base|mix")
        else:
            for st, v in ph.items():
                if st not in STAGES:
                    err(path, f"mix.phases.{st}", "unknown stage; valid: " + ", ".join(STAGES))
                elif v not in PHASE_VALUES:
                    err(path, f"mix.phases.{st}", f"'{v}' is not valid; valid: " + ", ".join(PHASE_VALUES))
            if complete:
                for st in STAGES:
                    if st not in ph:
                        err(path, f"mix.phases.{st}", "missing in canonical map")
    if merged_phases is not None:
        for rev, src, msg in REVIEWS:
            a, b = merged_phases.get(rev), merged_phases.get(src)
            if a in PHASE_VALUES and b in PHASE_VALUES and a == b:
                err(path, f"mix.phases.{rev}", f"the reviews rule: {msg} ({rev} and {src} are both '{a}')")
    if "rotation" in mix:
        rot = mix["rotation"]
        if not isinstance(rot, list) or not 2 <= len(rot) <= 3:
            err(path, "mix.rotation", "must be a list of 2-3 tokens; valid tokens: " + ", ".join(ROT_TOKENS))
        elif any(t not in ROT_TOKENS for t in rot):
            err(path, "mix.rotation", "unknown token; valid tokens: " + ", ".join(ROT_TOKENS))
        elif not any(expand_rotation(rot, b) for b in FAMILIES):
            err(path, "mix.rotation", f"{rot} never expands to distinct families (each family at most once, adjacent slots must differ)")
    if complete:
        fo = mix.get("family_order")
        if fo != FAMILIES:
            err(path, "mix.family_order", "must be " + json.dumps(FAMILIES))
        lines = real(mix.get("lines"))
        cli = real(mix.get("cli"))
        for fam in FAMILIES:
            ln = real(lines.get(fam)) if isinstance(lines, dict) else None
            if not isinstance(ln, dict) or not isinstance(ln.get("pattern"), str) or "<ver>" not in ln.get("pattern", "") \
                    or not isinstance(ln.get("resolve"), str):
                err(path, f"mix.lines.{fam}", "needs a pattern containing <ver> and a resolve string")
            if not isinstance(cli, dict) or not isinstance(cli.get(fam), str) or not cli.get(fam):
                err(path, f"mix.cli.{fam}", "missing in canonical map")

def check(doc, path, utility, lines, complete, merged_phases=None):
    if not isinstance(doc, dict):
        errors.append(f"{path}: top level must be a JSON object")
        return
    for k in real(doc):
        if k == "mix_resolved":
            err(path, k, "accepted only in a resolved-map snapshot (00-Manifest/model-map.resolved.json), never here")
        elif k not in TOP:
            err(path, k, "unknown key (per-agent fleet tables are not overridable); valid: " + ", ".join(sorted(TOP)))
    if complete and doc.get("map_version") != MAP_VERSION:
        err(path, "map_version", f"must be {MAP_VERSION}")
    if complete and not isinstance(doc.get("_shared"), str):
        err(path, "_shared", "series-shared header missing")
    ladder = real(doc.get("ladder", {}))
    if not isinstance(ladder, dict):
        err(path, "ladder", "must be an object")
        ladder = {}
    for tier, fams in ladder.items():
        if tier not in RANK:
            err(path, f"ladder.{tier}", "unknown tier; valid: " + ", ".join(TIERS))
            continue
        fams = real(fams)
        if not isinstance(fams, dict):
            err(path, f"ladder.{tier}", "must be an object of family -> list of model ids")
            continue
        for fam, ids in fams.items():
            key = f"ladder.{tier}.{fam}"
            if fam not in FAMILIES:
                err(path, key, "unknown family; valid: " + ", ".join(FAMILIES))
                continue
            if not isinstance(ids, list) or not ids:
                err(path, key, "must be a non-empty list (latest:<line> first if any, then current, then previous)")
                continue
            check_ladder_list(path, key, fam, ids, utility, lines)
    if complete:
        for tier in TIERS:
            fams = real(ladder.get(tier, {})) or {}
            for fam in FAMILIES:
                if fam not in fams:
                    err(path, f"ladder.{tier}.{fam}", "missing in canonical map")
    stages = real(doc.get("stages", {}))
    if not isinstance(stages, dict):
        err(path, "stages", "must be an object")
        stages = {}
    for mx, row in stages.items():
        if mx not in RANK:
            err(path, f"stages.{mx}", "unknown max level; valid: " + ", ".join(TIERS))
            continue
        row = real(row)
        if not isinstance(row, dict):
            err(path, f"stages.{mx}", "must be an object of stage -> tier")
            continue
        for st, t in row.items():
            key = f"stages.{mx}.{st}"
            if st not in STAGES:
                err(path, key, "unknown stage; valid: " + ", ".join(STAGES))
            elif t not in RANK:
                err(path, key, f"'{t}' is not a tier; valid: " + ", ".join(TIERS))
            elif RANK[t] < RANK[mx]:
                err(path, key, f"'{t}' exceeds its max '{mx}'; valid: " + ", ".join(TIERS[RANK[mx]:]))
        if complete:
            for st in STAGES:
                if st not in row:
                    err(path, f"stages.{mx}.{st}", "missing in canonical map")
    if complete:
        for mx in TIERS:
            if mx not in stages:
                err(path, f"stages.{mx}", "missing in canonical map")
    check_mix(doc, path, complete, merged_phases)

def phases_of(doc):
    mix = real(doc.get("mix")) if isinstance(doc, dict) else None
    ph = real(mix.get("phases")) if isinstance(mix, dict) else None
    return dict(ph) if isinstance(ph, dict) else {}

canon = load(canon_path)
utility, lines, canon_phases = set(), {}, {}
if isinstance(canon, dict):
    u = real(canon.get("_utility_unused", {}))
    utility = set(u.values()) if isinstance(u, dict) else set()
    mix = real(canon.get("mix"))
    lines = real(mix.get("lines")) if isinstance(mix, dict) and isinstance(mix.get("lines"), dict) else {}
    canon_phases = phases_of(canon)
    check(canon, canon_path, utility, lines, complete=True, merged_phases=canon_phases)
checked = [canon_path]

if os.path.exists(override_path):
    ov = load(override_path)
    if ov is not None:
        # One merge implementation: mix-launch.py merge (model-map.md, Repo override).
        merged = None
        p = subprocess.run([sys.executable, "-I", launcher, "merge", "--shipped", canon_path,
                            "--override", override_path], capture_output=True, text=True)
        if p.returncode == 0:
            try:
                merged = phases_of(json.loads(p.stdout))
            except ValueError:
                merged = None
        if merged is None:
            errors.append(f"{override_path}: mix-launch.py merge failed: {(p.stderr or p.stdout).strip()[:300]}")
        check(ov, override_path, utility, lines, complete=False, merged_phases=merged)
    checked.append(override_path)

for e in errors:
    print(e)
print("checked: " + ", ".join(checked))
sys.exit(1 if errors else 0)
PY
)"
  rc=$?
  if [[ $rc -eq 0 ]]; then
    pass "model-map.json valid (${out#checked: })"
  else
    while IFS= read -r line; do
      [[ "$line" == checked:* ]] && continue
      fail "model-map: $line"
    done <<<"$out"
  fi
}

# ---------------------------------------------------------------- --sync
do_sync() {
  local f d canon copy
  for f in "${SHARED_FILES[@]}"; do
    canon="$CANON_DIR/$f"
    if [[ ! -f "$canon" ]]; then
      fail "canonical missing, cannot sync: $canon"
      continue
    fi
    for d in "${SKILL_DIRS[@]}"; do
      copy="$d/$f"
      [[ "$copy" == "$canon" ]] && continue
      if [[ ! -f "$copy" ]] || ! cmp -s "$canon" "$copy"; then
        mkdir -p "$(dirname "$copy")"
        cp -p "$canon" "$copy" && printf 'SYNC  %s\n' "$copy"
      fi
    done
  done
}

# ---------------------------------------------------------------- --stale
STALE_PATTERNS=(
  '\b(main|mid|cheap)`?[ -]tier'
  'tier `?(main|mid|cheap)'
  'Sonnet[ -]4[.-]6'
  'sonnet-4-6'
  '[Oo]pus[ -]4[.-]8'
  'GPT-5\.[45]\b'
  '"tier-[012]"'
  'tier-[012]:'
  'templates/model-map\.json'
  'never mixes families'
  'cannot dispatch the other family'
  'ignores the (session|model you)'
  'pinned (FULL |full )(model )?ID'
  'never (to )?an? bare( model)? alias'
  'bare model alias'
  'discard and relaunch'
  'resumes at the fix'
  'crash reuses an existing'
  "stays in your session's model family"
  "column for its session's model family"
  'Five shared files'
)
TIER_WORD_PATTERNS='"tier-[012]"|tier-[012]:'
# Stale model-binding wording (pre host-binding); exempt from the alias allowlist.
BINDING_PATTERNS='pinned (FULL |full )(model )?ID|never (to )?an? bare( model)? alias|bare model alias|discard and relaunch|resumes at the fix|crash reuses an existing'

check_stale() {
  local combined p
  combined="$(IFS='|'; echo "${STALE_PATTERNS[*]}")"
  # Non-tier patterns, for the deep-docs documentation-tier allowlist.
  local non_tier=""
  for p in "${STALE_PATTERNS[@]}"; do
    case "$p" in *tier-*) ;; *) non_tier="${non_tier:+$non_tier|}$p" ;; esac
  done
  # Previous-generation ladder ids (allowlisted), read from the canonical JSON.
  local prev_re=""
  if command -v python3 >/dev/null 2>&1 && [[ -f "$CANON_DIR/references/model-map.json" ]]; then
    prev_re="$(python3 -I - "$CANON_DIR/references/model-map.json" <<'PY'
import json, re, sys
d = json.load(open(sys.argv[1], encoding="utf-8"))
ids = set()
for tier, fams in d.get("ladder", {}).items():
    if tier.startswith("_") or not isinstance(fams, dict):
        continue
    for fam, lst in fams.items():
        if not fam.startswith("_") and isinstance(lst, list):
            # previous generation = pinned entries minus the first pinned one
            # (a leading latest:<line> token is not a pin).
            pins = [x for x in lst if isinstance(x, str) and not x.startswith("latest:")]
            ids.update(pins[1:])
# ERE-escape; require the id not to continue with -digit / .digit (so a current id
# like claude-fable-5-2 does not count as its previous-generation prefix).
esc = lambda s: re.sub(r'([.^$*+?()\[\]{}|\\])', r'\\\1', s)
print("|".join("(" + esc(i) + ")([^-.0-9]|$)" for i in sorted(ids)))
PY
)" || prev_re=""
  fi

  local hits=0 bad=0 path rest lineno text
  while IFS= read -r hit; do
    path="${hit%%:*}"; rest="${hit#*:}"; lineno="${rest%%:*}"; text="${rest#*:}"
    case "$path" in
      ./docs/benchmarks/*|./docs/ai-map/*|./docs/Retrospectives/*|./docs/Skill-Review/*|./docs/roadmap/*|./.deep-skills/*|./.git/*|./scripts/check-shared.sh) continue ;;
    esac
    hits=$((hits + 1))
    # Allowlist: the alias story (but not stale model-binding wording).
    if printf '%s\n' "$text" | grep -qE 'alias' && ! printf '%s\n' "$text" | grep -qE -- "$BINDING_PATTERNS"; then continue; fi
    # Allowlist: previous-generation ladder column.
    if [[ -n "$prev_re" ]] && printf '%s\n' "$text" | grep -qE "$prev_re"; then continue; fi
    # Allowlist: deep-docs documentation tiers (tier-0/1/2 only, no other stale hit).
    case "$path" in
      *deep-docs*|./docs/Training/*deep-docs*|./docs/Training/html/roadmap.html|./docs/Training/README.md)
        if printf '%s\n' "$text" | grep -qE "$TIER_WORD_PATTERNS" \
           && ! printf '%s\n' "$text" | grep -qE -- "$non_tier"; then
          continue
        fi ;;
    esac
    bad=$((bad + 1))
    printf '%s:%s: %s\n' "${path#./}" "$lineno" "$text"
  done < <(grep -rnIE --exclude-dir=.git --exclude-dir=node_modules -- "$combined" . 2>/dev/null)

  if [[ $bad -eq 0 ]]; then
    pass "stale scan - no stale tier words or model ids ($hits allowlisted hit(s) ignored)"
  else
    fail "stale scan - $bad stale hit(s) above"
  fi
}

# ---------------------------------------------------------------- main
mode="${1:---shared}"
case "$mode" in
  --shared) check_shared ;;
  --sync)   do_sync; check_shared ;;
  --stale)  check_stale ;;
  --all)    check_shared; check_stale ;;
  -h|--help) sed -n '2,24p' "$0"; exit 0 ;;
  *) echo "unknown mode: $mode (use --shared | --sync | --stale | --all)" >&2; exit 2 ;;
esac

if [[ $FAILS -eq 0 ]]; then
  echo "RESULT: PASS"
  exit 0
fi
echo "RESULT: FAIL ($FAILS failure(s))"
exit 1
