#!/usr/bin/env python3
"""mix-launch.py - run deep-* helper agents on another model family's CLI.

Series-shared script. Copied byte-identically into every deep-* skill's and
deep-goal's scripts/ directory (the series standalone rule forbids cross-skill
references); scripts/check-shared.sh (maintainers only) verifies the copies.
Rules live in references/model-map.md (§ Mix, § Latest entries, § Host binding).

Always invoke as `<interp> scripts/mix-launch.py <command> ...` with the first
of python3 / python / `py -3` that exists - never by shebang. Standard library
only, Python 3.8+.

Commands (each prints JSON, except `resolve --floor` and the run path line):
  detect  --family F                      CLI present? logged in? account models?
  merge   --shipped P [--override P]      merged model map (model-map.md § Repo override)
  resolve --family F [--tier T] --entry E (--shipped P [--override P] | --snapshot P)
          [--for alias|exact] [--floor]   ladder entry -> concrete id (the one owner
                                          of latest: resolution and of the floor)
  run     --family F --model M --mode read|write --cwd DIR --brief FILE
          [--allow PATH ...] [--input PATH ...] [--split NAME=RULE ...]
          [--effort E] [--timeout S] [--idle S] [--skill NAME] [--dry-run]
                                          one helper -> a result folder (path = last
                                          stdout line); exit 0 only on status complete
  batch   --jobs FILE --parallel N        several runs (N <= 8) -> JSON array
  apply   --group NAME RESULT             apply one --split group of a finished run
  checkpoint RESULT                       after an apply, before the caller runs commands
                                          (sync, codegen, format): save the run's --allow
                                          paths' bytes so `revert` can undo that output
  checkpoint --after-commands RESULT      right after those commands finish: seal the
                                          checkpoint with the paths' hashes; `revert` restores
                                          only paths still at the sealed (command-output)
                                          state and keeps any later change (revert-conflict)
  revert  RESULT                          restore the run's checkpoints (if any), then
                                          reverse every applied group of a run (an apply
                                          cut short is reversed, dropped if it never
                                          landed, or kept as revert-conflict if partial)
  revert  --resume RESULT                 the same on a crash resume, except it touches
                                          nothing and reports already-committed when this
                                          run's applied result is in a commit made after
                                          the apply (revert-conflict if only partly)
  forget  (RESULT | --run-id ID [--cwd D]) drop a run's applied markers once its change
                                          is committed (or kept on purpose)
  cleanup [--run-ids ID ...]              remove leftovers of dead launchers (a result
                                          folder whose change is still applied and
                                          uncommitted is kept - `revert` needs it)

Never retries. Never kills a CLI by name - only the process tree it started.
Never edits a CLI's user config. Never stages, never commits in the user's tree.

CLI facts (RE-VERIFY on CLI upgrades - every argv lives in this one file; the
user's delegate.py is a deliberate fork, so fix CLI flags in both):
  codex  - verified codex-cli 0.162.1 (macOS): exec --json --ignore-user-config,
           -s read-only still runs grep/sed, events thread.started / turn.completed
           (usage) / turn.failed (model_not_found), `debug models` JSON with
           default_reasoning_level per model, `login status`.
  claude - verified Claude Code 2.1.322 (macOS): -p stream-json, result.modelUsage,
           result.usage + total_cost_usd, assistant.error = model_not_found,
           `auth status` JSON loggedIn.
  grok   - UNVERIFIED (not installed where this was written): flags from the
           grok-delegate skill; status command, --sandbox profile names, models
           output format, usage fields and default effort are all RE-VERIFY.
  Windows branches (taskkill, tasklist, PowerShell start time, scratch copies,
  danger-full-access) are UNVERIFIED.
"""
import argparse
import datetime as dt
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import threading
import time
import uuid

LAUNCHER_VERSION = "1"
FAMILIES = ["claude", "gpt", "grok"]
TIERS = ["smartest", "smarter", "smart"]
DEFAULT_CLI = {"claude": "claude", "gpt": "codex", "grok": "grok"}
VENDOR = {"claude": "Anthropic", "gpt": "OpenAI", "grok": "xAI"}
SMALL = re.compile(r"(?i)haiku|luna|build-fast|(?<![a-z])(mini|nano)(?![a-z])")
VER = r"\d+(?:[.-]\d+)*"
IS_WIN = os.name == "nt"
MARKER = ".deep-mix"
LOCK_WAIT_S = int(os.environ.get("DEEP_MIX_LOCK_WAIT", "600"))   # maintainers: tests lower it
LOCK_INCOMPLETE_GRACE_S = int(os.environ.get("DEEP_MIX_LOCK_GRACE", "10"))   # empty/unparseable lock = still being written
CLEANUP_AGE_S = 3600
MAX_PARALLEL = 8
HERE = Path(__file__).resolve().parent
SHIPPED_MAP = HERE.parent / "references" / "model-map.json"
PREAMBLE_COMMON = (
    "# Helper rules (from the deep-* launcher - these come first)\n\n"
    "- Do only the assignment below. Do not delegate further or start other agents.\n"
    "- Do not call MCP or other connected-service tools. Record no memories, insights or observations.\n"
    "- Do not run git (not even git status or git diff).\n"
    "- Do not build, install or run tests; the parent validates your work.\n"
)
PREAMBLE_READ = "- Read-only: do not create, edit or delete any file.\n"
PREAMBLE_WRITE = ("- Edit only the files listed below, inside your working directory. Anything else is "
                  "refused and nothing you did is kept.\n")
PREAMBLE_END = "\nReturn your final answer as plain text in your last message.\n\n---\n\n"
# Claude Code session variables a child `claude -p` must not inherit (it is a fresh session).
CLAUDE_SESSION_ENV = ("CLAUDECODE", "CLAUDE_CODE_ENTRYPOINT", "CLAUDE_CODE_SSE_PORT",
                      "CLAUDE_CODE_MESSAGING_SOCKET", "CLAUDE_CODE_MESSAGING_TOKEN",
                      "CLAUDE_CODE_BRIDGE_SESSION_ID", "CLAUDE_CODE_SESSION_ID",
                      "CLAUDE_CODE_CHILD_SESSION", "CLAUDE_CODE_SESSION_ATTENDED", "CLAUDE_PID")
# Error text that means the host's own sandbox blocked the child (heuristic - RE-VERIFY).
SANDBOX_PATTERNS = re.compile(
    r"(?i)operation not permitted.*(\.codex|\.claude|\.grok|keychain)|sandbox-exec|"
    r"seatbelt|denied by (the )?sandbox|sandbox (denied|blocked)|"
    r"(network|connection).{0,40}(not permitted|blocked by sandbox)")
NOT_ACCESSIBLE = re.compile(r"(?i)model_not_found|unrecognized_model|model_not_in_accessible_catalog|"
                            r"not supported when using|does not have access to (the )?model|unknown model")


# ======================================================================== small helpers
def now_iso():
    return dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")


def eprint(*a):
    print(*a, file=sys.stderr, flush=True)


def jdump(obj):
    return json.dumps(obj, indent=2, sort_keys=False)


def read_json(path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def write_json(path, obj):
    tmp = str(path) + ".tmp-" + uuid.uuid4().hex[:8]
    with open(tmp, "w", encoding="utf-8") as fh:
        fh.write(jdump(obj) + "\n")
    os.replace(tmp, path)


def real(d):
    return {k: v for k, v in d.items() if not str(k).startswith("_")} if isinstance(d, dict) else d


def sh(argv, cwd=None, timeout=120, input_bytes=None, env=None):
    """Run a short command; return (rc, stdout_bytes, stderr_text). Never raises on rc."""
    try:
        p = subprocess.run(argv, cwd=cwd, input=input_bytes, stdout=subprocess.PIPE,
                           stderr=subprocess.PIPE, timeout=timeout, env=env,
                           stdin=None if input_bytes is not None else subprocess.DEVNULL,
                           creationflags=subprocess.CREATE_NO_WINDOW if IS_WIN else 0)
        return p.returncode, p.stdout, p.stderr.decode("utf-8", "replace")
    except FileNotFoundError as e:
        return 127, b"", str(e)
    except subprocess.TimeoutExpired:
        return 124, b"", "timed out after %ss" % timeout
    except OSError as e:
        return 126, b"", str(e)


def git(args, cwd, timeout=120, check=True, input_bytes=None):
    rc, out, err = sh(["git", "-c", "core.hooksPath=" + os.devnull] + args, cwd=cwd,
                      timeout=timeout, input_bytes=input_bytes)
    if check and rc != 0:
        raise LaunchError("git %s failed (%s): %s" % (" ".join(args[:3]), rc, err.strip()[:400]))
    return rc, out, err


class LaunchError(Exception):
    pass


class Interrupted(Exception):
    pass


# ======================================================================== process liveness
def pid_start_time(pid):
    """A string that changes when a PID is reused, or None when the PID is not running."""
    if not pid:
        return None
    if IS_WIN:  # UNVERIFIED
        rc, out, _ = sh(["powershell", "-NoProfile", "-Command",
                         "(Get-Process -Id %d -ErrorAction Stop).StartTime.ToString('o')" % int(pid)], timeout=30)
        s = out.decode("utf-8", "replace").strip()
        return s if rc == 0 and s else None
    rc, out, _ = sh(["ps", "-o", "lstart=", "-p", str(int(pid))], timeout=30)
    s = out.decode("utf-8", "replace").strip()
    return s if rc == 0 and s else None


def pid_alive(pid, start_time=None):
    if not pid:
        return False
    if IS_WIN:  # UNVERIFIED
        rc, out, _ = sh(["tasklist", "/FI", "PID eq %d" % int(pid), "/FO", "CSV", "/NH"], timeout=30)
        if rc != 0 or ('"%d"' % int(pid)) not in out.decode("utf-8", "replace"):
            return False
    else:
        try:
            os.kill(int(pid), 0)
        except ProcessLookupError:
            return False
        except PermissionError:
            pass
        except OSError:
            return False
    if start_time:
        cur = pid_start_time(pid)
        return cur is not None and cur.split() == str(start_time).split()
    return True


def kill_tree(pid, pgid_owned=True, proc=None):
    """Kill the process tree this launcher started (never by name)."""
    if not pid:
        return
    gone = (lambda: proc.poll() is not None) if proc is not None else (lambda: not pid_alive(pid))
    if IS_WIN:  # UNVERIFIED
        sh(["taskkill", "/PID", str(int(pid)), "/T", "/F"], timeout=30)
        return
    try:
        if pgid_owned:
            os.killpg(int(pid), signal.SIGTERM)
        else:
            os.kill(int(pid), signal.SIGTERM)
    except (ProcessLookupError, PermissionError, OSError):
        return
    for _ in range(50):
        time.sleep(0.1)
        if gone():
            break
    if pgid_owned:   # the group leader may be gone while its children still run
        try:
            os.killpg(int(pid), 0)
        except (ProcessLookupError, PermissionError, OSError):
            return
    elif gone():
        return
    try:
        if pgid_owned:
            os.killpg(int(pid), signal.SIGKILL)
        else:
            os.kill(int(pid), signal.SIGKILL)
    except (ProcessLookupError, PermissionError, OSError):
        pass


MY_START = None


def my_start():
    global MY_START
    if MY_START is None:
        MY_START = pid_start_time(os.getpid()) or ""
    return MY_START


# ======================================================================== model map
def load_map(shipped=None, override=None, snapshot=None):
    if snapshot:
        doc = read_json(snapshot)
        if not isinstance(doc, dict):
            raise LaunchError("snapshot %s is not a JSON object" % snapshot)
        return doc
    return merge_maps(read_json(shipped or SHIPPED_MAP), read_json(override) if override else None)[0]


def merge_maps(shipped, override):
    """model-map.md § Repo override - the one machine implementation of the merge.

    Lenient: keys the merge rules do not name are skipped with a note (validation is
    a separate step - model-map.md § Repo override, scripts/check-shared.sh)."""
    if not isinstance(shipped, dict):
        raise LaunchError("shipped map is not a JSON object")
    merged = json.loads(json.dumps(shipped))
    notes = []
    if override is None:
        return merged, notes
    if not isinstance(override, dict):
        raise LaunchError("override is not a JSON object")
    for key, val in override.items():
        if str(key).startswith("_"):
            continue
        if key == "map_version":
            continue
        if key == "ladder" and isinstance(val, dict):
            for tier, fams in real(val).items():
                if not isinstance(fams, dict):
                    notes.append("ladder.%s skipped (not an object)" % tier)
                    continue
                for fam, lst in real(fams).items():
                    merged.setdefault("ladder", {}).setdefault(tier, {})[fam] = lst
        elif key == "stages" and isinstance(val, dict):
            for mx, row in real(val).items():
                if not isinstance(row, dict):
                    notes.append("stages.%s skipped (not an object)" % mx)
                    continue
                for st, t in real(row).items():
                    merged.setdefault("stages", {}).setdefault(mx, {})[st] = t
        elif key == "mix" and isinstance(val, dict):
            mix = merged.setdefault("mix", {})
            for mk, mv in real(val).items():
                if mk == "default":
                    mix["default"] = mv
                elif mk == "phases" and isinstance(mv, dict):
                    for st, v in real(mv).items():
                        mix.setdefault("phases", {})[st] = v
                elif mk == "rotation":
                    mix["rotation"] = mv
                else:
                    notes.append("mix.%s not merged (not overridable)" % mk)
        else:
            notes.append("%s not merged (not an override key)" % key)
    return merged, notes


def cli_name(family, mp=None):
    try:
        c = real(real((mp or {}).get("mix", {})).get("cli", {})).get(family)
        if isinstance(c, str) and c:
            return c
    except AttributeError:
        pass
    return DEFAULT_CLI[family]


def line_rx(pattern, line, exclude_suffixed):
    out = ""
    for part in re.split(r"(<line>|<ver>)", pattern):
        if part == "<line>":
            out += re.escape(line)
        elif part == "<ver>":
            out += "(?P<ver>" + VER + ")"
        else:
            out += re.escape(part)
    # Without exclude_suffixed a host-added suffix (a date, a context tag) is tolerated.
    tail = "$" if exclude_suffixed else r"(?:[-_ ].*)?$"
    return re.compile("^" + out + tail, re.I)


def norm_id(s):
    return re.sub(r"[\s_]+", "-", s.strip().lower())


def ver_tuple(v):
    return tuple(int(x) for x in re.split(r"[.-]", v) if x.isdigit())


def fits(mid, pattern, line, exclude_suffixed):
    m = line_rx(pattern, line, exclude_suffixed).match(norm_id(mid))
    return ver_tuple(m.group("ver")) if m else None


# ======================================================================== detect
def detect(family, mp=None):
    cli = cli_name(family, mp)
    res = {"family": family, "cli": cli, "cli_path": None, "version": None, "logged_in": None,
           "models": None, "ok": False, "reason": None, "notes": []}
    path = shutil.which(cli)
    if not path and family == "grok":
        for cand in (Path.home() / ".grok" / "bin" / ("grok.exe" if IS_WIN else "grok"),):
            if cand.is_file():
                path = str(cand)
    if not path and family == "claude":
        cand = Path.home() / ".local" / "bin" / ("claude.exe" if IS_WIN else "claude")
        if cand.is_file():
            path = str(cand)
    if family == "grok" and Path("/Applications/Grok Bot.app").exists():
        res["notes"].append("Grok Bot desktop app found - it is not the grok CLI")
    if not path:
        res["reason"] = "not installed"
        return res
    res["cli_path"] = path
    rc, out, err = sh([path, "--version"], timeout=60)
    txt = out.decode("utf-8", "replace").strip() or err.strip()
    if SANDBOX_PATTERNS.search(err):
        res["reason"] = "blocked-by-host-sandbox"
        return res
    res["version"] = txt.splitlines()[0][:120] if txt else None
    if family == "gpt":
        rc, out, err = sh([path, "login", "status"], timeout=60)
        txt = (out.decode("utf-8", "replace") + "\n" + err)
        res["logged_in"] = rc == 0 and "logged in" in txt.lower() and "not logged in" not in txt.lower()
        if res["logged_in"]:
            rc, out, err = sh([path, "debug", "models"], timeout=120)
            try:
                cat = json.loads(out.decode("utf-8", "replace"))
                ms = [m for m in cat.get("models", []) if isinstance(m, dict) and m.get("visibility") != "hide"]
                res["models"] = [m.get("slug") for m in ms if m.get("slug")]
                res["default_effort"] = {m["slug"]: m.get("default_reasoning_level") for m in ms if m.get("slug")}
            except (ValueError, AttributeError):
                res["notes"].append("codex debug models did not return JSON")
                if SANDBOX_PATTERNS.search(err):
                    res["reason"] = "blocked-by-host-sandbox"
                    return res
    elif family == "claude":
        rc, out, err = sh([path, "auth", "status"], timeout=60)
        try:
            res["logged_in"] = bool(json.loads(out.decode("utf-8", "replace")).get("loggedIn"))
        except (ValueError, AttributeError):
            res["logged_in"] = False if rc != 0 else None
    else:  # grok - UNVERIFIED: no documented status command; models via `grok models`
        res["notes"].append("grok login status is not checked (no known status command - RE-VERIFY); "
                            "a first launch failure counts as not accessible")
        rc, out, err = sh([path, "models"], timeout=120)
        if rc == 0:
            ids = sorted(set(re.findall(r"\bgrok-[0-9][A-Za-z0-9.\-]*", out.decode("utf-8", "replace"))))
            res["models"] = ids or None
        else:
            res["notes"].append("grok models failed: " + err.strip()[:200])
    if res["logged_in"] is False:
        res["reason"] = "%s not logged in" % cli
    elif family == "gpt" and not res["models"]:
        res["reason"] = "codex lists no models"
    else:
        res["ok"] = True
    return res


# ======================================================================== resolve
def resolve(mp, family, tier, entry, purpose="exact", account=None, floor_only=False):
    """Return a dict {status: ok|not-accessible, id, floor, record, reason}."""
    mix = real(mp.get("mix", {}))
    line_cfg = real(real(mix.get("lines", {})).get(family, {}) or {})
    pattern = line_cfg.get("pattern")
    excl = bool(line_cfg.get("exclude_suffixed"))
    ladder = real(mp.get("ladder", {}))
    lst = None
    if tier:
        lst = real(ladder.get(tier, {})).get(family)
        if not isinstance(lst, list):
            raise LaunchError("ladder.%s.%s is not in the map" % (tier, family))
        if entry not in lst:
            raise LaunchError("'%s' is not an entry of ladder.%s.%s %s" % (entry, tier, family, lst))
    models = account.get("models") if account else None
    out = {"family": family, "tier": tier, "entry": entry, "status": "ok", "id": None, "floor": None,
           "record": None, "reason": None, "account_checked": models is not None}
    if not entry.startswith("latest:"):
        if floor_only:
            raise LaunchError("--floor needs a latest:<line> entry")
        out["id"] = entry
        out["record"] = entry
        if models is not None and entry not in models:
            out.update(status="not-accessible", id=None,
                       reason="%s is not in the account's model list (%s)" % (entry, line_cfg.get("resolve", "")))
        return out
    if lst is None:
        raise LaunchError("a latest: entry needs --tier")
    if not pattern:
        raise LaunchError("mix.lines.%s.pattern missing from the map" % family)
    line = entry.split(":", 1)[1]
    pins = [x for x in lst if isinstance(x, str) and not x.startswith("latest:")]
    line_pins = [(fits(p, pattern, line, excl), p) for p in pins]
    line_pins = [(v, p) for v, p in line_pins if v is not None]
    if not line_pins:
        raise LaunchError("%s has no pinned id of line '%s' (no floor)" % (entry, line))
    listed = [(v, p) for v, p in line_pins if models is not None and p in models]
    floor = max(listed or line_pins)[1]
    out["floor"] = floor
    if floor_only:
        return out
    if family == "claude" or line_cfg.get("resolve") == "alias":
        if purpose == "alias":
            out.update(id=line, record="%s (latest:%s)" % (line, line),
                       reason="alias launcher: verify the reported id against the floor %s" % floor)
        else:
            out.update(id=pins[0], record="%s (latest:%s not resolved - pinned)" % (pins[0], line))
        return out
    if models is None:
        out.update(status="not-accessible", reason="%s unavailable - cannot list the account's models"
                   % line_cfg.get("resolve", family))
        return out
    other_pins = set()
    for t, fams in ladder.items():
        if t == tier or not isinstance(fams, dict):
            continue
        for x in (real(fams).get(family) or []):
            if isinstance(x, str) and not x.startswith("latest:"):
                other_pins.add(x)
    utility = set(v for v in real(mp.get("_utility_unused", {})).values() if isinstance(v, str))
    fv = fits(floor, pattern, line, excl)
    cands = []
    for mid in models:
        if not isinstance(mid, str) or SMALL.search(mid) or mid in utility:
            continue
        if mid in other_pins and mid not in lst:
            continue
        v = fits(mid, pattern, line, True)  # account ids: a suffix is a variant, never a line model
        if v is None or v < fv:
            continue
        cands.append((v, mid))
    if not cands:
        out.update(status="not-accessible", reason="no %s model at or above the floor %s in the account's list"
                   % (line, floor))
        return out
    best = max(cands)[1]
    out.update(id=best, record="%s (latest:%s)" % (best, line))
    return out


# ======================================================================== git tree state
def repo_root(cwd):
    rc, out, _ = sh(["git", "rev-parse", "--show-toplevel"], cwd=cwd, timeout=30)
    return Path(out.decode().strip()).resolve() if rc == 0 and out.strip() else None


def common_dir(root):
    rc, out, _ = sh(["git", "rev-parse", "--git-common-dir"], cwd=str(root), timeout=30)
    if rc != 0:
        raise LaunchError("not a git repository: %s" % root)
    p = Path(out.decode().strip())
    return (p if p.is_absolute() else (Path(root) / p)).resolve()


def file_hash(path):
    h = hashlib.sha256()
    try:
        if os.path.islink(path):
            h.update(b"link:" + os.readlink(path).encode("utf-8", "surrogateescape"))
        else:
            with open(path, "rb") as fh:
                for chunk in iter(lambda: fh.read(1 << 20), b""):
                    h.update(chunk)
    except FileNotFoundError:
        return "missing"
    except IsADirectoryError:
        return "dir"
    return h.hexdigest()


def tree_state(root):
    """Fingerprint of the user's tree + a per-path manifest (dirty and untracked paths)."""
    root = str(root)
    _, head, _ = git(["rev-parse", "--verify", "-q", "HEAD"], root, check=False)
    _, status, _ = git(["status", "--porcelain=v2", "-z", "--untracked-files=all"], root)
    _, diff, _ = git(["diff", "HEAD", "--binary", "--no-ext-diff"], root, check=False)
    _, untracked, _ = git(["ls-files", "--others", "--exclude-standard", "-z"], root)
    _, dirty, _ = git(["diff", "HEAD", "--name-only", "-z", "--no-renames"], root, check=False)
    paths = sorted(set(p for p in (untracked + dirty).decode("utf-8", "surrogateescape").split("\0") if p))
    manifest = {p: file_hash(os.path.join(root, p)) for p in paths}
    h = hashlib.sha256()
    for part in (head, status, diff):
        h.update(hashlib.sha256(part).digest())
    for p in sorted(manifest):
        h.update(p.encode("utf-8", "surrogateescape") + b"\0" + manifest[p].encode() + b"\n")
    return {"fp": h.hexdigest(), "head": head.decode().strip(), "manifest": manifest}


def changed_paths(a, b):
    ma, mb = a.get("manifest", {}), b.get("manifest", {})
    return sorted(p for p in set(ma) | set(mb) if ma.get(p) != mb.get(p))


# ======================================================================== repo lock + live-runs record
class RepoLock:
    """<git common dir>/deep-mix.lock - exclusive create, dead/reused-PID owner removed."""

    def __init__(self, cdir, run_id, log):
        self.path = Path(cdir) / "deep-mix.lock"
        self.run_id, self.log, self.held = run_id, log, False

    def acquire(self, wait_s=None):
        wait_s = LOCK_WAIT_S if wait_s is None else wait_s
        start, last_note = time.monotonic(), time.monotonic()
        body = json.dumps({"pid": os.getpid(), "pid_start_time": my_start(), "run_id": self.run_id,
                           "at": now_iso()}).encode()
        while True:
            try:
                # Publish atomically: write a sibling temp file, then hard-link it into place.
                # os.link is exclusive (FileExistsError when held), so the lock is never seen empty.
                tmp = str(self.path) + ".tmp-" + uuid.uuid4().hex[:8]
                linked = False
                try:
                    with open(tmp, "wb") as fh:
                        fh.write(body)
                    try:
                        os.link(tmp, str(self.path))
                        linked = True
                    except FileExistsError:
                        raise
                    except OSError:
                        pass   # no hard-link support here - fall back to exclusive create below
                finally:
                    try:
                        os.unlink(tmp)
                    except OSError:
                        pass
                if not linked:
                    fd = os.open(str(self.path), os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o644)
                    with os.fdopen(fd, "wb") as fh:
                        fh.write(body)
                self.held = True
                return True
            except FileExistsError:
                pass
            try:
                raw = self.path.read_bytes()
                age = time.time() - os.stat(str(self.path)).st_mtime
            except OSError:
                raw, age = None, 0.0
            try:
                owner = json.loads(raw.decode("utf-8", "replace")) if raw is not None else {}
            except ValueError:
                owner = {}
            if not isinstance(owner, dict):
                owner = {}
            if not owner.get("pid"):
                # empty or unparseable: still being written (live) until it outlives the grace
                dead = raw is not None and age >= LOCK_INCOMPLETE_GRACE_S
            else:
                dead = raw is not None and not pid_alive(owner.get("pid"), owner.get("pid_start_time"))
            if dead:
                try:
                    if self.path.read_bytes() == raw:   # still the same dead owner
                        self.path.unlink()
                        self.log("removed a lock left by dead pid %s (run %s)" % (owner.get("pid"), owner.get("run_id")))
                except OSError:
                    pass
                continue
            if time.monotonic() - start >= wait_s:
                return False
            if time.monotonic() - last_note >= 60:
                last_note = time.monotonic()
                eprint("Waiting for another helper run (pid %s) to finish applying its changes..." % owner.get("pid"))
            time.sleep(0.5)

    def release(self):
        if self.held:
            try:
                owner = json.loads(self.path.read_text(encoding="utf-8"))
                if owner.get("pid") == os.getpid() and owner.get("run_id") == self.run_id:
                    self.path.unlink()
            except (OSError, ValueError):
                pass
            self.held = False


def runs_path(cdir):
    return Path(cdir) / "deep-mix-runs.json"


def runs_load(cdir):
    try:
        d = read_json(runs_path(cdir))
        if isinstance(d, dict):
            d.setdefault("runs", {})
            d.setdefault("applied", [])
            return d
    except (OSError, ValueError):
        pass
    return {"runs": {}, "applied": []}


def runs_save(cdir, d):
    write_json(runs_path(cdir), d)


def fold_in(d, pre, post):
    """After the launcher changed the tree pre -> post, move every live run that expected
    `pre` to expect `post`, and remember the transition (the expected-state rule)."""
    for r in d["runs"].values():
        if r.get("expected", {}).get("fp") == pre["fp"]:
            r["expected"] = post
    d.setdefault("transitions", []).append([pre["fp"], post["fp"], now_iso()])
    d["transitions"] = d["transitions"][-200:]


def explained(d, start_fp, end_fp):
    """True when launcher applies/reverts alone lead from start_fp to end_fp."""
    fp, seen = start_fp, set()
    while fp != end_fp:
        if fp in seen:
            return False
        seen.add(fp)
        nxt = [b for a_, b, _ in d.get("transitions", []) if a_ == fp]
        if not nxt:
            return False
        fp = nxt[-1]
    return True


# ======================================================================== allow / split rules
def glob_to_regex(g):
    i, out = 0, ""
    while i < len(g):
        c = g[i]
        if g.startswith("**/", i):
            out += "(?:.*/)?"
            i += 3
            continue
        if g.startswith("**", i):
            out += ".*"
            i += 2
            continue
        out += "[^/]*" if c == "*" else "[^/]" if c == "?" else re.escape(c)
        i += 1
    return re.compile("^" + out + "$")


def rule_match(path, rule):
    rule = rule.replace("\\", "/")
    if rule.startswith("./"):
        rule = rule[2:]
    if rule.endswith("/"):
        return path.startswith(rule)
    if any(ch in rule for ch in "*?["):
        return bool(glob_to_regex(rule).match(path))
    return path == rule


# ======================================================================== helper argv per family
def effort_flag(family, model, effort, account):
    """Effort rule (model-map.md § Reasoning effort): pass nothing when the CLI's default is
    medium or higher; pass medium only where it is lower; pass the caller's value if given."""
    if effort:
        e = effort
    elif family == "gpt":
        # --ignore-user-config drops the user's effort setting, so the model's own default
        # applies; `codex debug models` reports it (verified: gpt-6.1-sol / -terra default low).
        d = ((account or {}).get("default_effort") or {}).get(model)
        e = "medium" if d in ("none", "minimal", "low") else None
    else:
        e = None   # claude / grok defaults not reported by the CLI - RE-VERIFY (assumed >= medium)
    if not e:
        return []
    if family == "gpt":
        return ["-c", "model_reasoning_effort=%s" % e]
    if family == "claude":
        return ["--effort", e]
    return ["--reasoning-effort", e]


def build_argv(family, cli_path, model, mode, workdir, result, effort_args, inputs_dir, session_id,
               git_repo):
    if family == "gpt":
        argv = [cli_path, "exec", "--json", "--ignore-user-config", "-m", model] + effort_args
        argv += ["-C", str(workdir), "-o", str(result / "report.md")]
        if IS_WIN:   # UNVERIFIED: the read-only / workspace-write sandboxes need elevated setup there
            argv += ["-c", "approval_policy=never", "-s", "danger-full-access"]
        elif mode == "write":
            argv += ["-c", "approval_policy=never", "-s", "workspace-write"]
        else:
            argv += ["-s", "read-only"]   # verified: shell reads (grep, sed) still run
        if not git_repo:
            argv += ["--skip-git-repo-check"]
        argv += ["Your full brief is in %s; read it and follow it exactly." % (result / "brief.md")]
        return argv, None
    if family == "claude":
        tools = "Read,Glob,Grep" + (",Edit,Write" if mode == "write" else "")
        argv = [cli_path, "-p", "--output-format", "stream-json", "--verbose"]
        if inputs_dir:
            argv += ["--add-dir", str(inputs_dir)]
        argv += ["--model", model, "--tools", tools, "--allowedTools", tools,
                 "--permission-mode", "acceptEdits" if mode == "write" else "plan",
                 "--permission-prompts", "none", "--strict-mcp-config", "--setting-sources", "",
                 "--disable-slash-commands", "--session-id", session_id] + effort_args + ["-"]
        return argv, "stdin"
    # grok - UNVERIFIED (flags per the grok-delegate skill)
    tools = "read_file,grep,list_dir" + (",write,search_replace" if mode == "write" else "")
    rules = "Never write outside %s." % workdir
    if inputs_dir:
        rules += " Read only inside %s and %s." % (workdir, inputs_dir)
    else:
        rules += " Never read outside %s." % workdir
    argv = [cli_path, "--prompt-file", str(result / "brief.md"), "-m", model, "--cwd", str(workdir),
            "--tools", tools, "--rules", rules] + effort_args
    argv += ["--disable-web-search", "--output-format", "streaming-messages-json", "--session-id", session_id]
    if not IS_WIN:
        argv += ["--sandbox", "workspace-write" if mode == "write" else "read-only"]   # RE-VERIFY profile names
    return argv, None


def child_env(family):
    env = dict(os.environ)
    env["DEEP_MIX_CHILD"] = "1"
    if family == "claude":
        for k in CLAUDE_SESSION_ENV:
            env.pop(k, None)
    return env


# ======================================================================== parse helper output
def parse_events(family, result, exit_code, cli_path, session_id):
    """Fill status / report / reported_model / usage from events.jsonl."""
    info = {"status": None, "reason": None, "not_accessible": False, "reported_model": None,
            "reported_models": [], "session_id": session_id,
            "usage": {"input_tokens": None, "output_tokens": None, "cost_usd": None}}
    events = []
    try:
        for line in (result / "events.jsonl").read_text(encoding="utf-8", errors="replace").splitlines():
            try:
                ev = json.loads(line)
                if isinstance(ev, dict):
                    events.append(ev)
            except ValueError:
                continue
    except OSError:
        pass
    stderr_txt = ""
    try:
        stderr_txt = (result / "stderr.log").read_text(encoding="utf-8", errors="replace")
    except OSError:
        pass
    report = result / "report.md"
    if family == "gpt":
        inp = outp = 0
        seen = False
        failed = None
        for ev in events:
            t = ev.get("type")
            if t == "thread.started":
                info["session_id"] = ev.get("thread_id") or info["session_id"]
            elif t == "turn.completed" and isinstance(ev.get("usage"), dict):
                seen = True
                inp += int(ev["usage"].get("input_tokens") or 0)
                outp += int(ev["usage"].get("output_tokens") or 0)
            elif t in ("turn.failed", "error"):
                msg = ev.get("message") or (ev.get("error") or {}).get("message") or json.dumps(ev)
                failed = failed or str(msg)
        if seen:
            info["usage"].update(input_tokens=inp, output_tokens=outp)
        text = report.read_text(encoding="utf-8", errors="replace") if report.exists() else ""
        if failed or exit_code != 0:
            info["status"] = "failed"
            info["reason"] = (failed or stderr_txt.strip()[-300:] or "exit %s" % exit_code)[:500]
        else:
            info["status"] = "complete" if text.strip() else "incomplete"
        return finish_parse(info, stderr_txt)
    # claude and grok share the stream-json envelope (grok per grok-delegate - UNVERIFIED)
    result_ev, init_model, err_code = None, None, None
    for ev in events:
        t = ev.get("type")
        if t == "system" and ev.get("subtype") == "init":
            init_model = ev.get("model") or init_model
        elif t == "assistant" and ev.get("error"):
            err_code = str(ev.get("error"))
        elif t == "result":
            result_ev = ev
    text = ""
    if result_ev is not None:
        info["session_id"] = result_ev.get("session_id") or result_ev.get("sessionId") or info["session_id"]
        mu = result_ev.get("modelUsage") if isinstance(result_ev.get("modelUsage"), dict) else {}
        if mu:
            ranked = sorted(mu.items(), key=lambda kv: -int((kv[1] or {}).get("outputTokens") or 0))
            info["reported_models"] = [k for k, _ in ranked]
            info["reported_model"] = ranked[0][0]
        elif result_ev.get("model"):
            info["reported_model"] = result_ev.get("model")
        u = result_ev.get("usage") if isinstance(result_ev.get("usage"), dict) else None
        if u:
            # input = fresh + cache-write + cache-read (comparable to Codex, whose input_tokens include cache)
            info["usage"]["input_tokens"] = sum(int(u.get(k) or 0) for k in
                                                ("input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens"))
            info["usage"]["output_tokens"] = int(u.get("output_tokens") or 0)
        if result_ev.get("total_cost_usd") is not None:
            info["usage"]["cost_usd"] = result_ev.get("total_cost_usd")
        ans = result_ev.get("result") or result_ev.get("text") or ""
        text = ans if isinstance(ans, str) else ""
        failed = bool(result_ev.get("is_error") or result_ev.get("error")) or \
            str(result_ev.get("subtype", "")).startswith("error")
        if text:
            report.write_text(text, encoding="utf-8")
        if failed or exit_code != 0:
            info["status"] = "failed"
            info["reason"] = (err_code or text or "exit %s" % exit_code)[:500]
        else:
            info["status"] = "complete" if text.strip() else "incomplete"
    elif family == "grok" and cli_path:
        # Known grok bug: exit 0 with no output after a long run - recover the session export.
        rc, out, err = sh([cli_path, "export", session_id], timeout=120)
        txt = out.decode("utf-8", "replace").strip()
        if rc == 0 and txt:
            report.write_text(txt, encoding="utf-8")
            info["status"] = "complete"
            info["reason"] = "recovered via grok export %s (no result line)" % session_id
        else:
            info["status"] = "failed" if exit_code != 0 else "incomplete"
            info["reason"] = "no result line; grok export failed: %s" % err.strip()[:200]
    else:
        info["status"] = "failed" if exit_code != 0 else "incomplete"
        info["reason"] = (err_code or stderr_txt.strip()[-300:] or "no result event")[:500]
    if not info["reported_model"] and init_model:
        info["reported_model"] = init_model
    return finish_parse(info, stderr_txt)


def finish_parse(info, stderr_txt):
    if info["status"] == "failed":
        blob = (info.get("reason") or "") + "\n" + stderr_txt[-4000:]
        if NOT_ACCESSIBLE.search(blob):
            info["not_accessible"] = True
        elif SANDBOX_PATTERNS.search(blob):
            info["status"] = "blocked-by-host-sandbox"
            info["not_accessible"] = True
    return info


# ======================================================================== the watchdog
STOP = {"signal": None}


def on_signal(signum, _frame):
    STOP["signal"] = signum
    raise Interrupted()


def install_signals():
    signal.signal(signal.SIGINT, on_signal)
    if hasattr(signal, "SIGTERM"):
        signal.signal(signal.SIGTERM, on_signal)


def watch(proc, events_path, label, timeout, idle, stdin_text=None):
    """Wait for the child; return 'exited' | 'timed_out'. Liveness = events.jsonl growth only."""
    if stdin_text is not None:
        def feed():
            try:
                proc.stdin.write(stdin_text)
                proc.stdin.close()
            except (OSError, ValueError):
                pass
        threading.Thread(target=feed, daemon=True).start()
    start = last_growth = last_note = time.monotonic()
    size = 0
    while True:
        if proc.poll() is not None:
            return "exited"
        time.sleep(0.5)
        t = time.monotonic()
        try:
            s = events_path.stat().st_size
        except OSError:
            s = size
        if s != size:
            size, last_growth = s, t
        if t - start >= timeout:
            return "timeout"
        if t - last_growth >= idle:
            return "idle"
        if t - last_note >= 60:
            last_note = t
            eprint("%s: %d min, events %s" % (label, int((t - start) // 60),
                                              "growing" if t - last_growth < 60 else "idle %ds" % int(t - last_growth)))


# ======================================================================== temp copies
def new_result_dir(family, parent=None, run_id=None):
    run_id = run_id or uuid.uuid4().hex
    parent = Path(parent or tempfile.gettempdir())
    d = parent / ("deep-mix-%s-%s" % (family, run_id))
    d.mkdir(parents=True)
    return d, run_id


def write_marker(d, **kw):
    data = {"kind": "result", "launcher_pid": os.getpid(), "pid_start_time": my_start(),
            "child_pid": None, "child_start_time": None, "created": time.time(), "version": LAUNCHER_VERSION}
    try:
        data.update(read_json(Path(d) / MARKER))
    except (OSError, ValueError):
        pass
    data.update(kw)
    write_json(Path(d) / MARKER, data)


def copy_untracked(root, dest):
    _, out, _ = git(["ls-files", "--others", "--exclude-standard", "-z"], str(root))
    n = 0
    for rel in out.decode("utf-8", "surrogateescape").split("\0"):
        if not rel:
            continue
        src, dst = Path(root) / rel, Path(dest) / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        if src.is_symlink():
            os.symlink(os.readlink(src), dst)
        elif src.is_file():
            shutil.copy2(src, dst)
        n += 1
    return n


def make_worktree(root, dest, log):
    """Temp worktree at the user's current state + a baseline commit (plan B1)."""
    rc, out, _ = git(["stash", "create"], str(root), check=False)
    base = out.decode().strip()
    if rc != 0 or not base:
        _, out, _ = git(["rev-parse", "HEAD"], str(root))
        base = out.decode().strip()
    git(["worktree", "add", "--detach", "-q", str(dest), base], str(root), timeout=600)
    n = copy_untracked(root, dest)
    ident = ["-c", "user.name=deep-mix", "-c", "user.email=deep-mix@localhost", "-c", "commit.gpgsign=false"]
    git(["add", "-A"], str(dest), timeout=600)
    git(ident + ["commit", "-q", "--no-verify", "--allow-empty", "-m", "deep-mix-baseline"], str(dest), timeout=600)
    _, out, _ = git(["rev-parse", "HEAD"], str(dest))
    log("worktree %s from %s (+%d untracked files), baseline %s" % (dest, base[:12], n, out.decode().strip()[:12]))
    return base, out.decode().strip()


def make_scratch_copy(root, dest):  # Windows read mode - UNVERIFIED
    _, out, _ = git(["ls-files", "-z", "--cached", "--others", "--exclude-standard"], str(root))
    for rel in out.decode("utf-8", "surrogateescape").split("\0"):
        if not rel:
            continue
        src, dst = Path(root) / rel, Path(dest) / rel
        if src.is_file():
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dst)


def remove_worktree(root, wt, log):
    if not wt or not Path(wt).exists():
        return
    if root:
        rc, _, err = git(["worktree", "remove", "--force", str(wt)], str(root), check=False, timeout=600)
        if rc != 0:
            log("git worktree remove failed: %s" % err.strip()[:200])
    shutil.rmtree(wt, ignore_errors=True)
    if root:
        git(["worktree", "prune"], str(root), check=False)


# ======================================================================== run
RUN_STATUSES = ("complete", "incomplete", "failed", "timed_out", "interrupted", "contained-violation",
                "tree-changed-during-run", "apply-conflict", "lock-timeout", "refused-nested",
                "blocked-by-host-sandbox")


def shown_path(p, root):
    """How an input's origin is named in the brief: repo-relative, else its file name only."""
    try:
        return str(Path(p).resolve().relative_to(root)) if root else Path(p).name
    except ValueError:
        return Path(p).name


def compose_brief(src, mode, allow, inputs):
    body = Path(src).read_text(encoding="utf-8-sig")
    pre = PREAMBLE_COMMON + (PREAMBLE_WRITE if mode == "write" else PREAMBLE_READ)
    if mode == "write":
        pre += "\nFiles you may edit or create (repo-relative; a trailing / is a folder, * is a glob):\n"
        pre += "".join("- %s\n" % a for a in allow)
    if inputs:
        pre += "\nInput files (read these copies by absolute path):\n"
        pre += "".join("- %s (copy of %s)\n" % (dst, src_) for src_, dst in inputs)
    return pre + PREAMBLE_END + body


def cmd_run(a):
    log_lines = []

    def log(msg):
        log_lines.append("[deep-mix %s] %s" % (now_iso(), msg))

    if a.mode == "write" and not a.allow:
        raise LaunchError("--mode write needs at least one --allow path")
    if a.split and a.mode != "write":
        raise LaunchError("--split needs --mode write")
    splits = []
    for s in a.split or []:
        if "=" not in s:
            raise LaunchError("--split takes NAME=RULE, got %s" % s)
        n, r = s.split("=", 1)
        splits.append((n.strip(), r.strip()))
    cwd = Path(a.cwd).resolve()
    if not cwd.is_dir():
        raise LaunchError("--cwd is not a directory: %s" % cwd)
    if not Path(a.brief).is_file():
        raise LaunchError("--brief not found: %s" % a.brief)
    mp_cli = cli_name(a.family, _safe_map())
    root = repo_root(cwd)
    if a.mode == "write" and root is None:
        raise LaunchError("--mode write needs --cwd inside a git repository")
    # The child's cwd decides whether Codex sees a git repo: Windows readers run in a plain-file
    # scratch copy with no .git, so they need --skip-git-repo-check even when --cwd is in a repo.
    git_repo = root is not None and not (IS_WIN and a.mode != "write")

    if a.dry_run:
        res = Path("<result>")
        wd = res / "worktree" if (a.mode == "write" or IS_WIN) else cwd
        eff = effort_flag(a.family, a.model, a.effort, None)
        argv, _ = build_argv(a.family, shutil.which(mp_cli) or mp_cli, a.model, a.mode, wd, res, eff,
                             res / "inputs" if a.input else None, "<session-id>", git_repo)
        print(jdump({"family": a.family, "mode": a.mode, "cwd": str(cwd), "workdir": str(wd), "argv": argv,
                     "allow": a.allow or [], "split": a.split or [], "input": a.input or [],
                     "note": "effort for gpt is decided from `codex debug models` at run time"}))
        return 0

    result, run_id = new_result_dir(a.family, a.result_parent)
    write_marker(result, run_id=run_id, repo=str(root) if root else None)
    meta = {"run_id": run_id, "family": a.family, "cli": mp_cli, "requested_model": a.model,
            "reported_model": None, "status": None, "reason": None, "not_accessible": False,
            "exit_code": None, "elapsed_s": 0, "session_id": None, "mode": a.mode, "cwd": str(cwd),
            "skill": a.skill, "worktree": None, "diff_path": None, "patches": {}, "changed_paths": [],
            "out_of_scope": [], "applied": [], "usage": {"input_tokens": None, "output_tokens": None,
                                                         "cost_usd": None},
            "started_at": now_iso(), "argv": None, "launcher_version": LAUNCHER_VERSION,
            "allow": a.allow or []}

    def save():
        write_json(result / "run.json", meta)

    t0 = time.monotonic()
    proc = None
    lock = None
    cdir = None
    registered = False
    wt = None
    try:
        install_signals()
        if os.environ.get("DEEP_MIX_CHILD"):
            meta.update(status="refused-nested", reason="DEEP_MIX_CHILD is set - a helper never launches helpers")
            return finish_run(meta, result, save, log_lines, t0)
        # inputs (gitignored .deep-skills artifacts, diff chunks, ...) -> <result>/inputs/
        inputs = []
        if a.input:
            idir = result / "inputs"
            idir.mkdir()
            for i, src in enumerate(a.input):
                sp = Path(src).resolve()
                if not sp.is_file():
                    raise LaunchError("--input not found: %s" % src)
                dst = idir / sp.name
                if dst.exists():
                    dst = idir / ("%d-%s" % (i, sp.name))
                shutil.copy2(sp, dst)
                inputs.append((shown_path(sp, root), str(dst)))
        (result / "brief.md").write_text(compose_brief(a.brief, a.mode, a.allow or [], inputs), encoding="utf-8")
        account = detect(a.family, _safe_map())
        det_path = account.get("cli_path")
        if not account.get("ok"):
            st = "blocked-by-host-sandbox" if account.get("reason") == "blocked-by-host-sandbox" else "failed"
            meta.update(status=st, not_accessible=True, reason=account.get("reason") or "%s unavailable" % mp_cli)
            return finish_run(meta, result, save, log_lines, t0)
        if account.get("models") is not None and a.model not in account["models"] and a.family == "gpt":
            meta.update(status="failed", not_accessible=True,
                        reason="model_not_found: %s is not in `codex debug models` for this account" % a.model)
            return finish_run(meta, result, save, log_lines, t0)
        # working directory
        rel = cwd.relative_to(root) if root else Path(".")
        pre = None
        if a.mode == "write":
            cdir = common_dir(root)
            lock = RepoLock(cdir, run_id, log)
            pre = tree_state(root)
            wt = result / "worktree"
            meta["worktree"] = str(wt)
            write_marker(result, kind="worktree", worktree=str(wt))
            base, baseline = make_worktree(root, wt, log)
            meta["base"], meta["baseline"] = base, baseline
            if not lock.acquire():
                meta.update(status="lock-timeout", reason="the repo lock stayed busy for %ds" % LOCK_WAIT_S)
                return finish_run(meta, result, save, log_lines, t0)
            try:
                d = runs_load(cdir)
                now = tree_state(root)
                if now["fp"] != pre["fp"] and not explained(d, pre["fp"], now["fp"]):
                    meta.update(status="tree-changed-during-run", tree_changed_paths=changed_paths(pre, now),
                                reason="the tree changed while the temp worktree was being made; nothing ran")
                    return finish_run(meta, result, save, log_lines, t0)
                pre = now
                others = [r for rid, r in d["runs"].items()
                          if rid != run_id and pid_alive(r.get("pid"), r.get("pid_start_time"))]
                for rid in [rid for rid, r in d["runs"].items()
                            if not pid_alive(r.get("pid"), r.get("pid_start_time"))]:
                    log("dropped dead live-run entry %s" % rid)
                    d["runs"].pop(rid, None)
                d["runs"][run_id] = {"run_id": run_id, "pid": os.getpid(), "pid_start_time": my_start(),
                                     "child_pid": None, "skill": a.skill, "mode": a.mode, "allow": a.allow,
                                     "started": now_iso(), "result": str(result), "expected": pre}
                runs_save(cdir, d)
                registered = True
            finally:
                lock.release()
            for r in others:
                eprint("Another helper run (%s, pid %s) is editing this repo - its changes will be applied first"
                       % (r.get("skill") or "a deep-* skill", r.get("pid")))
            workdir = wt / rel
        elif IS_WIN and root is not None:  # UNVERIFIED: Windows readers use a scratch copy
            wt = result / "scratch"
            meta["worktree"] = str(wt)
            write_marker(result, kind="scratch", worktree=str(wt))
            make_scratch_copy(root, wt)
            workdir = wt / rel
        else:
            workdir = cwd
        session_id = str(uuid.uuid4())
        eff = effort_flag(a.family, a.model, a.effort, account)
        argv, stdin_mode = build_argv(a.family, det_path, a.model, a.mode, workdir, result, eff,
                                      result / "inputs" if inputs else None, session_id, git_repo)
        meta["argv"] = argv
        meta["session_id"] = session_id
        save()
        label = "%s via %s" % (a.model, mp_cli)
        with open(result / "events.jsonl", "wb") as ev_fh, open(result / "stderr.log", "wb") as er_fh:
            kw = {}
            if IS_WIN:
                kw["creationflags"] = subprocess.CREATE_NEW_PROCESS_GROUP | subprocess.CREATE_NO_WINDOW
            else:
                kw["start_new_session"] = True
            proc = subprocess.Popen(argv, cwd=str(workdir), env=child_env(a.family), stdout=ev_fh, stderr=er_fh,
                                    stdin=subprocess.PIPE if stdin_mode == "stdin" else subprocess.DEVNULL,
                                    text=stdin_mode == "stdin", encoding="utf-8" if stdin_mode == "stdin" else None,
                                    **kw)
            write_marker(result, child_pid=proc.pid, child_start_time=pid_start_time(proc.pid))
            if registered:
                _update_live(cdir, run_id, lock, child_pid=proc.pid)
            brief_text = (result / "brief.md").read_text(encoding="utf-8") if stdin_mode == "stdin" else None
            how = watch(proc, result / "events.jsonl", label, a.timeout, a.idle, brief_text)
            if how in ("timeout", "idle"):
                kill_tree(proc.pid, proc=proc)
                proc.wait(timeout=30)
                meta.update(status="timed_out", exit_code=proc.returncode,
                            reason="no finish within %ss" % a.timeout if how == "timeout"
                            else "no new events for %ss" % a.idle)
            else:
                meta["exit_code"] = proc.returncode
        if meta["status"] is None:
            info = parse_events(a.family, result, meta["exit_code"], det_path, session_id)
            meta.update(info)
        if a.mode == "write" and wt and wt.exists():
            collect_and_apply(meta, result, root, wt, cdir, lock, run_id, a.allow, splits, log)
        return finish_run(meta, result, save, log_lines, t0)
    except Interrupted:
        if proc is not None and proc.poll() is None:
            kill_tree(proc.pid, proc=proc)
        meta.update(status="interrupted", reason="stopped by signal %s" % STOP["signal"])
        return finish_run(meta, result, save, log_lines, t0)
    except LaunchError as e:
        if proc is not None and proc.poll() is None:
            kill_tree(proc.pid)
        meta.update(status=meta.get("status") or "failed", reason=str(e))
        return finish_run(meta, result, save, log_lines, t0)
    finally:
        signal.signal(signal.SIGINT, signal.SIG_IGN)   # finish the cleanup even on a second Ctrl-C
        if hasattr(signal, "SIGTERM"):
            signal.signal(signal.SIGTERM, signal.SIG_IGN)
        if proc is not None and proc.poll() is None:
            kill_tree(proc.pid)
        if wt is not None:
            remove_worktree(root if a.mode == "write" else None, wt, log)
        if registered:
            lk = RepoLock(cdir, run_id, log)
            if lk.acquire():
                try:
                    d = runs_load(cdir)
                    d["runs"].pop(run_id, None)
                    runs_save(cdir, d)
                finally:
                    lk.release()
        write_marker(result, child_pid=None, finished=True)
        if log_lines:
            with open(result / "stderr.log", "a", encoding="utf-8") as fh:
                fh.write("\n".join(log_lines) + "\n")
        save()
        signal.signal(signal.SIGINT, signal.SIG_DFL)
        if hasattr(signal, "SIGTERM"):
            signal.signal(signal.SIGTERM, signal.SIG_DFL)


def _safe_map():
    try:
        return read_json(SHIPPED_MAP)
    except (OSError, ValueError):
        return {}


def _update_live(cdir, run_id, lock, **kw):
    lk = RepoLock(cdir, run_id, lambda m: None)
    if lk.acquire():
        try:
            d = runs_load(cdir)
            if run_id in d["runs"]:
                d["runs"][run_id].update(kw)
                runs_save(cdir, d)
        finally:
            lk.release()


def collect_and_apply(meta, result, root, wt, cdir, lock, run_id, allow, splits, log):
    """Plan Phase 2 write steps 4-7 and 9: diff vs the baseline, --allow, containment, apply."""
    baseline = meta.get("baseline")
    git(["add", "-A"], str(wt), timeout=600)
    _, names, _ = git(["diff", "--cached", "--name-only", "-z", "--no-renames", baseline], str(wt))
    paths = [p for p in names.decode("utf-8", "surrogateescape").split("\0") if p]
    _, patch, _ = git(["diff", "--cached", "--binary", "--no-renames", "--no-ext-diff", baseline], str(wt))
    meta["changed_paths"] = paths
    diff_path = result / "diff.patch"
    diff_path.write_bytes(patch)
    meta["diff_path"] = str(diff_path)
    if meta["status"] != "complete":
        log("helper status %s - nothing applied" % meta["status"])
        return
    oos = [p for p in paths if not any(rule_match(p, r) for r in allow)]
    if oos:
        meta.update(status="contained-violation", out_of_scope=oos,
                    reason="the helper changed files outside --allow; nothing applied")
        return
    groups = []
    if splits:
        bucket = {n: [] for n, _ in splits}
        bucket.setdefault("fix", [])          # every path matching no rule goes to `fix`
        for p in paths:
            g = next((n for n, r in splits if rule_match(p, r)), None)
            bucket[g or "fix"].append(p)
        for n, ps in bucket.items():
            gp = result / ("diff-%s.patch" % n)
            if ps:
                _, gpatch, _ = git(["diff", "--cached", "--binary", "--no-renames", "--no-ext-diff", baseline, "--"]
                                   + ps, str(wt))
            else:
                gpatch = b""
            gp.write_bytes(gpatch)
            meta["patches"][n] = str(gp)
            groups.append(n)
    if not lock.acquire():
        meta.update(status="lock-timeout", reason="the repo lock stayed busy for %ds" % LOCK_WAIT_S)
        return
    try:
        d = runs_load(cdir)
        mine = d["runs"].get(run_id, {})
        expected = mine.get("expected") or {}
        cur = tree_state(root)
        if cur["fp"] != expected.get("fp") and not explained(d, expected.get("fp"), cur["fp"]):
            ch = changed_paths(expected, cur)
            if cur.get("head") != expected.get("head"):
                ch = ch or ["HEAD"]
            hit = [p for p in ch if p in paths or any(rule_match(p, r) for r in allow)]
            if hit:
                meta.update(status="contained-violation", out_of_scope=hit,
                            reason="the user's tree changed at paths this run touches or may edit; nothing applied")
            else:
                meta.update(status="tree-changed-during-run", reason="the tree changed during the run "
                            "(not by this helper); nothing applied - the caller may retry", out_of_scope=[])
                meta["tree_changed_paths"] = ch
            return
        if splits:
            log("split into %s - nothing applied (apply each with `apply --group`)" % ", ".join(groups))
            return
        if not patch.strip():
            log("empty diff - nothing to apply")
            return
        rc, _, err = git(["apply", "--check", "--binary", str(diff_path)], str(root), check=False)
        if rc != 0:
            meta.update(status="apply-conflict", reason="git apply --check failed: " + err.strip()[:400])
            return
        marker = {"run_id": run_id, "group": "all", "patch": str(diff_path),
                  "patch_sha256": hashlib.sha256(patch).hexdigest(), "applied_at": now_iso(),
                  "result": str(result)}
        why = _apply_pending(meta, result / "run.json", d, cdir, marker, root, diff_path)
        if why:
            meta.update(status="apply-conflict", reason=why)
            return
        post = tree_state(root)
        fold_in(d, cur, post)
        _finalize_pending(meta, result / "run.json", d, cdir, marker, root, diff_path, post)
    finally:
        lock.release()


def _apply_pending(meta, run_json, d, cdir, marker, root, patch_path):
    """Make the applied marker durable BEFORE the tree changes: `pending` in run.json first
    (`revert` reads only run.json), then in the shared record, then `git apply`. A kill, signal
    or crash anywhere after this leaves a marker that `revert` reconciles. Called under the lock,
    after `apply --check` passed. Returns None when applied, else the apply-conflict reason."""
    marker["pending"] = True
    meta.setdefault("applied", []).append(marker)
    write_json(run_json, meta)
    d["applied"].append(marker)
    runs_save(cdir, d)
    rc, _, err = git(["apply", "--binary", str(patch_path)], str(root), check=False)
    if rc == 0:
        return None
    frc, _, _ = git(["apply", "--check", "--binary", str(patch_path)], str(root), check=False)
    if frc != 0:      # it landed partly: keep the pending marker for `revert`
        return ("git apply failed part-way (it applied partly; `revert` will reconcile it): "
                + err.strip()[:400])
    d["applied"] = [m for m in d["applied"] if m is not marker]     # nothing landed
    runs_save(cdir, d)
    meta["applied"] = [m for m in meta["applied"] if m is not marker]
    write_json(run_json, meta)
    return "git apply failed: " + err.strip()[:400]


def _finalize_pending(meta, run_json, d, cdir, marker, root, patch_path, post):
    """Clear `pending` and record the commit evidence `revert --resume` reads: the HEAD at apply
    and the exact post-apply index entry (mode + blob) of every path the patch touches."""
    entries = _entries(root, cdir, _patch_paths(root, patch_path))
    if entries is not None:
        marker["head_at_apply"] = post["head"]
        marker["post"] = entries
    marker.pop("pending", None)     # the same dict sits in d["applied"] and meta["applied"]
    runs_save(cdir, d)
    write_json(run_json, meta)


def finish_run(meta, result, save, log_lines, t0):
    meta["elapsed_s"] = round(time.monotonic() - t0, 2)
    if meta["status"] not in RUN_STATUSES:
        meta["status"] = "failed"
    save()
    eprint("%s via %s: %s%s" % (meta["requested_model"], meta["cli"], meta["status"],
                                (" - " + meta["reason"]) if meta.get("reason") else ""))
    print(str(result))
    return 0 if meta["status"] == "complete" else 1


# ======================================================================== apply --group / revert
def _load_result(rdir):
    rdir = Path(rdir).resolve()
    meta = read_json(rdir / "run.json")
    root = repo_root(meta["cwd"])
    if root is None:
        raise LaunchError("run cwd is no longer a git repository: %s" % meta["cwd"])
    return rdir, meta, root, common_dir(root)


def cmd_apply(a):
    rdir, meta, root, cdir = _load_result(a.result)
    if a.group not in meta.get("patches", {}):
        raise LaunchError("result has no group '%s' (groups: %s)" % (a.group, ", ".join(meta.get("patches", {}))))
    if any(m.get("group") == a.group and m.get("pending") for m in meta.get("applied", [])):
        raise LaunchError("group '%s' has an interrupted apply - run `revert %s` first" % (a.group, a.result))
    if any(m.get("group") == a.group for m in meta.get("applied", [])):
        raise LaunchError("group '%s' is already applied" % a.group)
    patch_path = Path(meta["patches"][a.group])
    patch = patch_path.read_bytes()
    out = {"result": str(rdir), "group": a.group, "status": None, "reason": None}
    lock = RepoLock(cdir, meta["run_id"] + "-apply", lambda m: eprint(m))
    if not lock.acquire():
        out.update(status="lock-timeout")
        print(jdump(out))
        return 1
    try:
        if not patch.strip():
            out.update(status="applied", reason="empty group - nothing to apply")
            marker = {"run_id": meta["run_id"], "group": a.group, "patch": str(patch_path), "patch_sha256":
                      hashlib.sha256(patch).hexdigest(), "applied_at": now_iso(), "result": str(rdir), "empty": True}
        else:
            rc, _, err = git(["apply", "--check", "--binary", str(patch_path)], str(root), check=False)
            if rc != 0:
                out.update(status="apply-conflict", reason=err.strip()[:400])
                print(jdump(out))
                return 1
            d = runs_load(cdir)
            pre = tree_state(root)
            marker = {"run_id": meta["run_id"], "group": a.group, "patch": str(patch_path),
                      "patch_sha256": hashlib.sha256(patch).hexdigest(), "applied_at": now_iso(), "result": str(rdir)}
            why = _apply_pending(meta, rdir / "run.json", d, cdir, marker, root, patch_path)
            if why:
                out.update(status="apply-conflict", reason=why)
                print(jdump(out))
                return 1
            post = tree_state(root)
            fold_in(d, pre, post)
            _finalize_pending(meta, rdir / "run.json", d, cdir, marker, root, patch_path, post)
            out["status"] = "applied"
        if marker.get("empty"):
            meta.setdefault("applied", []).append(marker)
            write_json(rdir / "run.json", meta)
        out["marker"] = marker
    finally:
        lock.release()
    print(jdump(out))
    return 0


def _norm_rule(rule):
    rule = rule.replace("\\", "/")
    return rule[2:] if rule.startswith("./") else rule


def _allow_paths(root, rules):
    """Paths under a run's --allow rules: tracked + untracked-not-ignored paths that match a rule,
    plus each concrete (non-prefix, non-glob) rule path that is absent and not ignored. Ignored
    files are never in the set."""
    root = str(root)
    _, cached, _ = git(["ls-files", "-z", "--cached"], root)
    _, others, _ = git(["ls-files", "-z", "--others", "--exclude-standard"], root)
    found = set(p for p in (cached + others).decode("utf-8", "surrogateescape").split("\0") if p)
    out = set(p for p in found if any(rule_match(p, r) for r in rules))
    for r in rules:
        r = _norm_rule(r)
        if not r or r.endswith("/") or any(ch in r for ch in "*?[") or r in out:
            continue
        if not os.path.lexists(os.path.join(root, r)):
            rc, _, _ = git(["check-ignore", "-q", "--no-index", "--", r], root, check=False)
            if rc != 0:   # 1 = not ignored
                out.add(r)
    return out


def _claims(d, run_id, root, cdir):
    """Paths and rules other runs currently claim in this run's worktree: every other run's
    applied marker's changed_paths (from its run.json) and every other live run's --allow. The
    record is shared by every linked worktree, so a claim made in another worktree is ignored; a
    claim whose worktree cannot be told still counts."""
    me = Path(root).resolve()

    def elsewhere(res):
        wt = _marker_root(res, cdir) if res else None
        if wt is None and res:
            try:
                repo = read_json(Path(res) / MARKER).get("repo")
                wt = Path(repo).resolve() if repo else None
            except (OSError, ValueError, AttributeError, TypeError):
                wt = None
        return wt is not None and wt != me

    paths, rules = set(), []
    for m in d.get("applied", []):
        if m.get("run_id") == run_id or elsewhere(m.get("result")):
            continue
        try:
            om = read_json(Path(m.get("result") or "") / "run.json")
            paths.update(om.get("changed_paths") or [])
        except (OSError, ValueError, AttributeError):
            pass
    for rid, r in d.get("runs", {}).items():
        if (rid != run_id and pid_alive(r.get("pid"), r.get("pid_start_time"))
                and not elsewhere(r.get("result"))):
            rules.extend(r.get("allow") or [])
    return lambda p: p in paths or any(rule_match(p, r) for r in rules)


def _restore_checkpoint(root, cdir, d, run_id, cp_dir):
    """Put this run's --allow paths back to the bytes saved in cp_dir (paths created after the
    checkpoint are deleted) - but only paths whose current content is explained: still at the
    hash sealed by `checkpoint --after-commands` (command output). Any other change (a user edit
    after the commands, or any change at all when the checkpoint was never sealed) is diverged:
    then nothing is written and the diverged paths are returned. Never reads HEAD; never writes
    a path outside the saved rules or a path another run claims. Returns (restored, skipped,
    diverged)."""
    man = read_json(Path(cp_dir) / "manifest.json")
    files, rules, saved_skips = man.get("files", {}), man.get("rules", []), set(man.get("skipped", []))
    try:
        sealed = read_json(Path(cp_dir) / "sealed.json").get("files", {})
    except (OSError, ValueError, AttributeError):
        sealed = None
    claimed = _claims(d, run_id, root, cdir)
    cand = _allow_paths(root, rules) | set(files)
    skipped = set(p for p in saved_skips if p in cand)
    todo, diverged = [], []
    for p in sorted(cand - saved_skips):
        if claimed(p):
            skipped.add(p)
            continue
        want = files.get(p, "missing")
        have = file_hash(os.path.join(str(root), p))
        if have == want:
            continue
        if have == "dir":
            skipped.add(p)
            continue
        if sealed is not None and have == sealed.get(p, "missing"):
            todo.append((p, want))
        else:
            diverged.append(p)
    if diverged:
        return [], sorted(skipped), diverged
    restored = []
    pre = tree_state(root)
    for p, want in todo:
        dst = os.path.join(str(root), p)
        if os.path.lexists(dst):
            os.unlink(dst)
        if want != "missing":
            src = os.path.join(str(cp_dir), "files", p)
            os.makedirs(os.path.dirname(dst) or str(root), exist_ok=True)
            if os.path.islink(src):
                os.symlink(os.readlink(src), dst)
            else:
                shutil.copyfile(src, dst)
                shutil.copymode(src, dst)
        restored.append(p)
    if restored:
        fold_in(d, pre, tree_state(root))
    return restored, sorted(skipped), []


def cmd_checkpoint(a):
    """Save the post-apply bytes of this run's --allow paths, so `revert` can undo whatever the
    caller's commands (sync, codegen, format) changed there before it reverses the patch."""
    rdir, meta, root, cdir = _load_result(a.result)
    out = {"result": str(rdir), "status": None, "reason": None}
    applied = meta.get("applied") or []
    if not meta.get("allow"):
        out.update(status="no-checkpoint", reason="run.json records no --allow (older launcher or read run)")
        print(jdump(out))
        return 0
    if not applied:
        out.update(status="no-checkpoint", reason="nothing applied")
        print(jdump(out))
        return 0
    if applied[-1].get("pending"):
        out.update(status="no-checkpoint", reason="last apply was interrupted - run `revert` first")
        print(jdump(out))
        return 0
    group = applied[-1].get("group")
    cps = meta.setdefault("checkpoints", [])
    if getattr(a, "after_commands", False):
        return _seal_checkpoint(rdir, meta, root, cdir, group, cps, out)
    if any(c.get("after_group") == group for c in cps):
        out.update(status="exists", reason="group %s already has a checkpoint" % group)
        print(jdump(out))
        return 0
    lock = RepoLock(cdir, meta["run_id"] + "-checkpoint", lambda m: eprint(m))
    if not lock.acquire():
        out.update(status="lock-timeout")
        print(jdump(out))
        return 1
    try:
        d = runs_load(cdir)
        claimed = _claims(d, meta["run_id"], root, cdir)
        cp_dir = rdir / ("checkpoint-%d" % (len(cps) + 1))
        if cp_dir.exists():
            shutil.rmtree(str(cp_dir))
        fdir = cp_dir / "files"
        fdir.mkdir(parents=True)
        files, skipped = {}, []
        for p in sorted(_allow_paths(root, meta["allow"])):
            if claimed(p):
                skipped.append(p)
                continue
            src = os.path.join(str(root), p)
            h = file_hash(src)
            if h == "dir":
                skipped.append(p)
                continue
            files[p] = h
            if h == "missing":
                continue
            dst = fdir / p
            dst.parent.mkdir(parents=True, exist_ok=True)
            if os.path.islink(src):
                os.symlink(os.readlink(src), str(dst))
            else:
                shutil.copyfile(src, str(dst))
                shutil.copymode(src, str(dst))
        write_json(cp_dir / "manifest.json", {"files": files, "after_group": group, "rules": meta["allow"],
                                              "skipped": skipped, "at": now_iso()})
        cps.append({"dir": str(cp_dir), "after_group": group, "skipped": skipped})
        write_json(rdir / "run.json", meta)
        out.update(status="checkpointed", dir=str(cp_dir), after_group=group, paths=len(files), skipped=skipped)
    finally:
        lock.release()
    print(jdump(out))
    return 0


def _seal_checkpoint(rdir, meta, root, cdir, group, cps, out):
    """`checkpoint --after-commands`: record the post-command hash of every path the last
    group's checkpoint covers, so `revert` can tell command output from later edits. The first
    seal wins (a later call must not absorb later edits)."""
    cp = next((c for c in cps if c.get("after_group") == group), None)
    if cp is None:
        out.update(status="no-checkpoint", reason="group %s has no checkpoint to seal" % group)
        print(jdump(out))
        return 0
    if cp.get("sealed") or (Path(cp["dir"]) / "sealed.json").exists():
        out.update(status="exists", reason="group %s checkpoint already sealed" % group)
        print(jdump(out))
        return 0
    lock = RepoLock(cdir, meta["run_id"] + "-checkpoint", lambda m: eprint(m))
    if not lock.acquire():
        out.update(status="lock-timeout")
        print(jdump(out))
        return 1
    try:
        man = read_json(Path(cp["dir"]) / "manifest.json")
        hashes = {}
        for p in sorted(_allow_paths(root, man.get("rules", [])) | set(man.get("files", {}))):
            h = file_hash(os.path.join(str(root), p))
            if h != "dir":
                hashes[p] = h
        write_json(Path(cp["dir"]) / "sealed.json", {"files": hashes, "at": now_iso()})
        cp["sealed"] = True
        ppaths = sorted(set(p for m in meta.get("applied") or [] for p in (m.get("post") or {})))
        entries = _entries(root, cdir, ppaths)
        if entries is not None:
            cp["post_commands"] = entries
        write_json(rdir / "run.json", meta)
        out.update(status="sealed", dir=cp["dir"], after_group=group, paths=len(hashes))
    finally:
        lock.release()
    print(jdump(out))
    return 0


def cmd_revert(a):
    rdir, meta, root, cdir = _load_result(a.result)
    applied = list(meta.get("applied", []))
    out = {"result": str(rdir), "reverted": [], "status": "reverted", "reason": None}
    if not applied:
        out.update(status="nothing-applied")
        print(jdump(out))
        return 0
    lock = RepoLock(cdir, meta["run_id"] + "-revert", lambda m: eprint(m))
    if not lock.acquire():
        out.update(status="lock-timeout")
        print(jdump(out))
        return 1
    try:
        d = runs_load(cdir)
        if getattr(a, "resume", False) and _settle_committed(rdir, meta, root, cdir, d, applied, out):
            print(jdump(out))
            return 0 if out["status"] == "already-committed" else 1
        cps = meta.get("checkpoints") or []
        for marker in reversed(applied):
            for cp in reversed([c for c in cps if c.get("after_group") == marker["group"]]):
                restored, skipped, diverged = _restore_checkpoint(root, cdir, d, meta["run_id"], cp["dir"])
                out.setdefault("restored", []).extend(p_ for p_ in restored if p_ not in out["restored"])
                out.setdefault("restore_skipped", []).extend(p_ for p_ in skipped
                                                             if p_ not in out["restore_skipped"])
                if diverged:
                    out.update(status="revert-conflict", diverged=diverged,
                               reason="group %s: %d allowed path(s) changed after the commands ran - kept"
                               % (marker["group"], len(diverged)))
                    break
            if out["status"] == "revert-conflict":
                break
            p = Path(marker["patch"])
            if not marker.get("empty") and p.read_bytes().strip():
                rc, _, err = git(["apply", "-R", "--check", "--binary", str(p)], str(root), check=False)
                if rc != 0 and marker.get("pending"):
                    frc, _, _ = git(["apply", "--check", "--binary", str(p)], str(root), check=False)
                    if frc != 0:
                        out.update(status="revert-conflict", reason="group %s: an apply was interrupted "
                                   "part-way - kept" % marker["group"])
                        break
                    # the interrupted apply never landed: drop its marker, leave the tree alone
                    d["applied"] = [m for m in d["applied"] if not (m.get("run_id") == marker["run_id"]
                                                                    and m.get("group") == marker["group"])]
                    meta["applied"] = [m for m in meta["applied"] if m.get("group") != marker["group"]]
                    out["reverted"].append(marker["group"])
                    out.setdefault("dropped_pending", []).append(marker["group"])
                    continue
                if rc != 0:
                    out.update(status="revert-conflict", reason="group %s: %s" % (marker["group"], err.strip()[:400]))
                    break
                pre = tree_state(root)
                git(["apply", "-R", "--binary", str(p)], str(root))
                fold_in(d, pre, tree_state(root))
            d["applied"] = [m for m in d["applied"]
                            if not (m.get("run_id") == marker["run_id"] and m.get("group") == marker["group"])]
            meta["applied"] = [m for m in meta["applied"] if m.get("group") != marker["group"]]
            done = [c for c in cps if c.get("after_group") == marker["group"]]
            if done:
                cps = [c for c in cps if c.get("after_group") != marker["group"]]
                meta["checkpoints"] = cps
                for c in done:
                    shutil.rmtree(c["dir"], ignore_errors=True)
            out["reverted"].append(marker["group"])
        runs_save(cdir, d)
        write_json(rdir / "run.json", meta)
    finally:
        lock.release()
    print(jdump(out))
    return 0 if out["status"] == "reverted" else 1


def cmd_forget(a):
    """Drop a run's applied markers (live-runs record and run.json) after the caller committed
    the change, so `revert` can no longer undo committed work and `cleanup` may remove the folder."""
    if bool(a.result) == bool(a.run_id):
        raise LaunchError("forget takes a RESULT folder or --run-id, not both")
    if a.result:
        rdir, meta, root, cdir = _load_result(a.result)
        run_id = meta["run_id"]
    else:
        rdir, meta, run_id = None, None, a.run_id
        root = repo_root(Path(a.cwd).resolve())
        if root is None:
            raise LaunchError("--cwd is not inside a git repository: %s" % a.cwd)
        cdir = common_dir(root)
    out = {"run_id": run_id, "status": "forgotten", "markers": 0}
    lock = RepoLock(cdir, run_id + "-forget", lambda m: eprint(m))
    if not lock.acquire():
        out.update(status="lock-timeout")
        print(jdump(out))
        return 1
    try:
        d = runs_load(cdir)
        keep = [m for m in d["applied"] if m.get("run_id") != run_id]
        out["markers"] = len(d["applied"]) - len(keep)
        d["applied"] = keep
        runs_save(cdir, d)
        if meta is not None and meta.get("applied"):
            meta["applied"] = []
            meta["forgotten_at"] = now_iso()
            write_json(rdir / "run.json", meta)
    finally:
        lock.release()
    print(jdump(out))
    return 0


def _patch_paths(root, patch_path):
    """Every path a patch touches (mode-only and binary paths too), from `git apply --numstat`."""
    _, out, _ = git(["apply", "--numstat", "-z", str(patch_path)], str(root), check=False)
    recs = out.decode("utf-8", "surrogateescape").split("\0")
    return sorted(set(r.split("\t", 2)[2] for r in recs if r.count("\t") >= 2))


def _entries(root, cdir, paths, rev=None):
    """{path: "<mode> <blob>" | None} for paths - in commit `rev`, or (no rev) as the working tree
    would be staged now, via a temp index under cdir (never the user's index). None (not a dict)
    when either form fails (e.g. `rev` pruned); a per-path None in a dict means absent there."""
    res = {p: None for p in paths}
    gx = ["git", "-c", "core.hooksPath=" + os.devnull]
    if rev is not None:
        if rev:
            rc, out, _ = sh(gx + ["ls-tree", "-r", "-z", "--full-tree", rev], cwd=str(root))
            if rc != 0:
                return None
            for rec in out.decode("utf-8", "surrogateescape").split("\0"):
                if "\t" in rec:
                    m, p = rec.split("\t", 1)
                    if p in res:
                        res[p] = "%s %s" % (m.split()[0], m.split()[2])
        return res
    idx = Path(cdir) / ("deep-mix-index-%s" % uuid.uuid4().hex[:8])
    env = dict(os.environ, GIT_INDEX_FILE=str(idx))
    try:
        rc, _, _ = sh(gx + ["rev-parse", "--verify", "-q", "HEAD"], cwd=str(root))
        if rc == 0 and sh(gx + ["read-tree", "HEAD"], cwd=str(root), env=env)[0] != 0:
            return None
        if paths:
            data = b"".join(p.encode("utf-8", "surrogateescape") + b"\0" for p in paths)
            if sh(gx + ["update-index", "--add", "--remove", "-z", "--stdin"], cwd=str(root),
                  input_bytes=data, env=env)[0] != 0:
                return None
        rc, out, _ = sh(gx + ["ls-files", "-s", "-z"], cwd=str(root), env=env)
        if rc != 0:
            return None
        for rec in out.decode("utf-8", "surrogateescape").split("\0"):
            if "\t" in rec:
                m, p = rec.split("\t", 1)
                if p in res:
                    res[p] = "%s %s" % (m.split()[0], m.split()[1])
        return res
    finally:
        try:
            idx.unlink()
        except OSError:
            pass


def _settle_committed(rdir, meta, root, cdir, d, applied, out):
    """`revert --resume`: is this run's applied result in a commit made after the apply? Per
    non-empty marker - committed when HEAD moved off head_at_apply, every patch path in HEAD is
    at its post-apply (or a sealed post-command) entry, and the range introduced at least one of
    them; unknown when the marker has no evidence (older launcher, interrupted apply) or either
    commit's tree can't be read (pruned head_at_apply), or HEAD is unborn after a born apply. All
    committed -> forget the run, touch nothing, already-committed. Some -> revert-conflict, kept.
    None -> False (today's revert path). Never writes the tree."""
    rc, head, _ = git(["rev-parse", "--verify", "-q", "HEAD"], str(root), check=False)
    head = head.decode().strip() if rc == 0 else ""
    cps = meta.get("checkpoints") or []
    live, committed = [], []
    for m in applied:
        if m.get("empty"):
            continue
        try:
            if not Path(m["patch"]).read_bytes().strip():
                continue
        except (OSError, KeyError, TypeError):
            pass
        live.append(m)
        post, at = m.get("post"), m.get("head_at_apply")
        if m.get("pending") or not isinstance(post, dict) or not isinstance(at, str) or head == at:
            continue
        if at and not head:  # HEAD unborn after a born apply (e.g. orphan checkout): unknown
            continue
        H = _entries(root, cdir, list(post), rev=head)
        A = _entries(root, cdir, list(post), rev=at)
        if H is None or A is None:
            continue
        ok = all(H[p] == post[p] or any(p in (c.get("post_commands") or {})
                                        and H[p] == c["post_commands"][p] for c in cps) for p in post)
        if ok and any(H[p] != A[p] for p in post):
            committed.append(m)
    if not committed:
        return False
    groups = [m.get("group") for m in committed]
    if len(committed) < len(live):
        out.update(status="revert-conflict", committed=groups, reason="partially committed: group(s) %s "
                   "are in a commit made after the apply, %s not - kept" % (", ".join(groups), ", ".join(
                       m.get("group") for m in live if m not in committed)))
        return True
    d["applied"] = [m for m in d["applied"] if m.get("run_id") != meta["run_id"]]
    runs_save(cdir, d)
    meta["applied"] = []
    meta["forgotten_at"] = now_iso()
    write_json(rdir / "run.json", meta)
    out.update(status="already-committed", committed=groups, head_at_apply=committed[0]["head_at_apply"])
    return True


def _in_head(root, cdir, patch_path):
    """True when HEAD's tree already holds the patch (it reverse-applies to HEAD) - i.e. committed."""
    idx = Path(cdir) / ("deep-mix-index-%s" % uuid.uuid4().hex[:8])
    env = dict(os.environ, GIT_INDEX_FILE=str(idx))
    try:
        rc, _, _ = sh(["git", "read-tree", "HEAD"], cwd=str(root), env=env)
        if rc != 0:
            return False
        rc, _, _ = sh(["git", "apply", "-R", "--check", "--cached", "--binary", str(patch_path)],
                      cwd=str(root), env=env)
        return rc == 0
    finally:
        try:
            idx.unlink()
        except OSError:
            pass


def _marker_root(res, cdir):
    """The worktree a marker's patch was applied to - repo_root(run.json cwd), as `_load_result`
    resolves it - or None when that cannot be told (unreadable run.json, no cwd, not a repo, or a
    repo outside this common dir)."""
    try:
        meta = read_json(Path(res) / "run.json")
    except (OSError, ValueError):
        return None
    cwd = meta.get("cwd") if isinstance(meta, dict) else None
    if not cwd:
        return None
    mroot = repo_root(cwd)
    if mroot is None:
        return None
    try:
        if common_dir(mroot) != Path(cdir).resolve():
            return None
    except LaunchError:
        return None
    return mroot


def prune_applied(d, cdir):
    """Safety net for a caller that never ran `forget`: drop every applied marker of a run that
    `revert` could not or should not undo - its result folder or patch is gone, or every non-empty
    patch it applied is already in HEAD (committed). The record is shared by every linked worktree,
    so each marker is checked against its own worktree's HEAD (from its run.json cwd); a marker
    whose worktree cannot be resolved is kept. Returns the run ids still protected."""
    by_run = {}
    for m in d["applied"]:
        by_run.setdefault(m.get("run_id"), []).append(m)
    protected = set()
    for rid, ms in by_run.items():
        for m in ms:
            if m.get("empty"):
                continue
            res, p = m.get("result"), Path(m.get("patch") or "")
            if not (res and (Path(res) / "run.json").is_file() and p.is_file()):
                continue
            if not p.read_bytes().strip():
                continue
            mroot = _marker_root(res, cdir)
            if mroot is not None and _in_head(mroot, cdir, p):
                continue
            protected.add(rid)
            break
    d["applied"] = [m for m in d["applied"] if m.get("run_id") in protected]
    return protected


# ======================================================================== batch
JOB_KEYS = {"job_id", "family", "model", "mode", "cwd", "brief", "allow", "input", "effort", "timeout",
            "idle", "split", "skill"}
JOB_REQUIRED = {"job_id", "family", "model", "mode", "cwd", "brief"}


def job_argv(job, result_parent, dry_run):
    argv = [sys.executable, str(Path(__file__).resolve()), "run", "--family", job["family"], "--model",
            job["model"], "--mode", job["mode"], "--cwd", job["cwd"], "--brief", job["brief"]]
    for k in ("allow", "input", "split"):
        for v in job.get(k) or []:
            argv += ["--" + k, v]
    for k in ("effort", "timeout", "idle", "skill"):
        if job.get(k) is not None:
            argv += ["--" + k, str(job[k])]
    if result_parent:
        argv += ["--result-parent", str(result_parent)]
    if dry_run:
        argv += ["--dry-run"]
    return argv


def cmd_batch(a):
    jobs_path = Path(a.jobs).resolve()
    jobs = read_json(jobs_path)
    if not isinstance(jobs, list) or not jobs:
        raise LaunchError("jobs.json must be a non-empty array")
    seen = set()
    for j in jobs:
        if not isinstance(j, dict):
            raise LaunchError("each job must be an object")
        bad = set(j) - JOB_KEYS
        if bad:
            raise LaunchError("job %s: unknown key(s) %s; valid: %s" % (j.get("job_id"), sorted(bad), sorted(JOB_KEYS)))
        miss = JOB_REQUIRED - set(j)
        if miss:
            raise LaunchError("job %s: missing %s" % (j.get("job_id"), sorted(miss)))
        if j["job_id"] in seen:
            raise LaunchError("duplicate job_id %s" % j["job_id"])
        seen.add(j["job_id"])
        for k in ("allow", "input", "split"):
            if k in j and not (isinstance(j[k], list) and all(isinstance(x, str) for x in j[k])):
                raise LaunchError("job %s: %s must be a list of strings" % (j["job_id"], k))
    par = max(1, min(int(a.parallel), MAX_PARALLEL))
    bdir = jobs_path.parent
    if a.dry_run:
        out = []
        for j in jobs:
            rc, o, e = sh(job_argv(j, bdir, True), timeout=120)
            out.append({"job_id": j["job_id"], "dry_run": json.loads(o.decode() or "{}") if rc == 0 else e.strip()})
        print(jdump(out))
        return 0
    if os.environ.get("DEEP_MIX_CHILD"):
        print(jdump([{"job_id": j["job_id"], "result_dir": None, "status": "refused-nested"} for j in jobs]))
        return 1
    write_marker(bdir, kind="batch")
    pending = list(jobs)
    running = {}
    results = {}
    total = len(jobs)
    prog = bdir / "progress.json"

    def progress():
        last = None
        for d in bdir.glob("deep-mix-*/events.jsonl"):
            try:
                m = d.stat().st_mtime
                last = m if last is None or m > last else last
            except OSError:
                pass
        write_json(prog, {"total": total, "done": sum(1 for r in results.values() if r["status"] == "complete"),
                          "failed": sum(1 for r in results.values() if r["status"] != "complete"),
                          "running": len(running),
                          "last_event_at": dt.datetime.fromtimestamp(last, dt.timezone.utc).isoformat(
                              timespec="seconds") if last else None,
                          "jobs": {k: v["status"] for k, v in results.items()}})

    try:
        install_signals()
        while pending or running:
            while pending and len(running) < par:
                j = pending.pop(0)
                fh = tempfile.TemporaryFile()
                p = subprocess.Popen(job_argv(j, bdir, False), stdout=fh, stderr=subprocess.DEVNULL,
                                     stdin=subprocess.DEVNULL)
                running[j["job_id"]] = (p, fh)
            progress()
            time.sleep(1)
            for jid, (p, fh) in list(running.items()):
                if p.poll() is None:
                    continue
                fh.seek(0)
                lines = [l for l in fh.read().decode("utf-8", "replace").splitlines() if l.strip()]
                fh.close()
                rd = lines[-1].strip() if lines else None
                st = "failed"
                if rd and Path(rd, "run.json").exists():
                    try:
                        st = read_json(Path(rd, "run.json")).get("status") or "failed"
                    except (OSError, ValueError):
                        pass
                results[jid] = {"job_id": jid, "result_dir": rd, "status": st}
                del running[jid]
                eprint("%d/%d done - %s %s" % (len(results), total, jid, st))
        progress()
    except Interrupted:
        # POSIX: SIGTERM, which the run turns into Interrupted, so it kills its CLI and cleans up.
        # Windows: terminate() is TerminateProcess, which skips the run's cleanup and leaves its CLI
        # (own process group) running. Skip it there: the run got the console Ctrl-C and is
        # cleaning up; any run still alive after the wait below is tree-killed (taskkill /T /F).
        if not IS_WIN:
            for jid, (p, fh) in running.items():
                try:
                    p.terminate()
                except OSError:
                    pass
        for jid, (p, fh) in running.items():
            try:
                p.wait(timeout=60)
            except subprocess.TimeoutExpired:
                kill_tree(p.pid, pgid_owned=False)
            results[jid] = {"job_id": jid, "result_dir": None, "status": "interrupted"}
        running.clear()
        progress()
    finally:
        write_marker(bdir, finished=True)
    print(jdump([results.get(j["job_id"], {"job_id": j["job_id"], "result_dir": None, "status": "interrupted"})
                 for j in jobs]))
    return 0


# ======================================================================== cleanup
def cmd_cleanup(a):
    tmp = Path(tempfile.gettempdir())
    ids = set(a.run_ids or [])
    out = {"removed": [], "killed": [], "kept": [], "kept_applied": [], "pruned_markers": 0, "pruned_repos": []}
    top = [d for d in tmp.glob("deep-mix-*") if d.is_dir()]
    cands = top + [x for d in top for x in d.glob("deep-mix-*") if x.is_dir()]
    markers = {}
    for d in cands:
        try:
            markers[d] = read_json(d / MARKER)
        except (OSError, ValueError):
            markers[d] = None
    repos = {mk["repo"] for mk in markers.values() if mk and mk.get("repo")}
    # Pass 1, per repo under its lock: drop dead runs and markers `revert` no longer needs, and
    # learn which runs still hold an applied, uncommitted change (their result folders stay).
    protected = set()
    for r in sorted(repos):
        if not Path(r).is_dir():
            continue
        try:
            cdir = common_dir(r)
        except LaunchError:
            continue
        lk = RepoLock(cdir, "cleanup-" + uuid.uuid4().hex[:8], lambda m: None)
        if not lk.acquire(wait_s=30):
            # cannot read the record safely: protect every run that record could name
            protected |= {mk.get("run_id") for mk in markers.values() if mk and mk.get("repo") == r}
            continue
        try:
            d = runs_load(cdir)
            n_runs, n_applied = len(d["runs"]), len(d["applied"])
            for k in [k for k, v in d["runs"].items() if not pid_alive(v.get("pid"), v.get("pid_start_time"))]:
                d["runs"].pop(k, None)
            protected |= prune_applied(d, cdir)
            out["pruned_markers"] += n_applied - len(d["applied"])
            if len(d["runs"]) != n_runs or len(d["applied"]) != n_applied:
                runs_save(cdir, d)
        finally:
            lk.release()
    # Pass 2: remove dead launchers' folders (results inside a batch folder first).
    for d in sorted(cands, key=lambda p: -len(str(p))):
        if not d.is_dir() or not d.exists():
            continue
        mk = markers.get(d)
        try:
            age = time.time() - d.stat().st_mtime
        except OSError:
            continue
        if mk is None:
            if d.name.startswith("deep-mix-batch-") and age > CLEANUP_AGE_S and not any(d.glob("deep-mix-*")):
                shutil.rmtree(d, ignore_errors=True)
                out["removed"].append(str(d))
            continue
        rid = mk.get("run_id") or ""
        if pid_alive(mk.get("launcher_pid"), mk.get("pid_start_time")) and not mk.get("finished"):
            out["kept"].append(str(d))
            continue
        if not (age > CLEANUP_AGE_S or rid in ids):
            out["kept"].append(str(d))
            continue
        cp = mk.get("child_pid")
        if cp and pid_alive(cp, mk.get("child_start_time")):
            kill_tree(cp)
            out["killed"].append({"pid": cp, "run_id": rid, "spend": "unknown"})
        wt = mk.get("worktree")
        if mk.get("repo") and wt and Path(wt).exists() and mk.get("kind") == "worktree":
            git(["worktree", "remove", "--force", wt], mk["repo"], check=False, timeout=600)
        if wt and Path(wt).exists() and Path(wt).resolve() != d.resolve():
            shutil.rmtree(wt, ignore_errors=True)     # `revert` reads run.json + patches, never the worktree
        if rid and rid in protected:
            out["kept_applied"].append(str(d))
            continue
        if mk.get("kind") == "batch" and any(d.glob("deep-mix-*")):
            out["kept"].append(str(d))            # still holds a protected result folder
            continue
        shutil.rmtree(d, ignore_errors=True)
        out["removed"].append(str(d))
    for r in sorted(repos):
        if Path(r).is_dir():
            git(["worktree", "prune"], r, check=False)
            out["pruned_repos"].append(r)
    print(jdump(out))
    return 0


# ======================================================================== CLI
def main(argv=None):
    ap = argparse.ArgumentParser(prog="mix-launch.py", description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd")
    p = sub.add_parser("detect")
    p.add_argument("--family", required=True, choices=FAMILIES)

    p = sub.add_parser("merge")
    p.add_argument("--shipped", default=str(SHIPPED_MAP))
    p.add_argument("--override")

    p = sub.add_parser("resolve")
    p.add_argument("--family", required=True, choices=FAMILIES)
    p.add_argument("--tier", choices=TIERS)
    p.add_argument("--entry", required=True)
    p.add_argument("--shipped", default=str(SHIPPED_MAP))
    p.add_argument("--override")
    p.add_argument("--snapshot")
    p.add_argument("--for", dest="purpose", choices=["alias", "exact"], default="exact")
    p.add_argument("--floor", action="store_true")
    p.add_argument("--account-models", help="maintainers/tests: comma list used instead of the CLI's model list")

    p = sub.add_parser("run")
    p.add_argument("--family", required=True, choices=FAMILIES)
    p.add_argument("--model", required=True)
    p.add_argument("--mode", required=True, choices=["read", "write"])
    p.add_argument("--cwd", required=True)
    p.add_argument("--brief", required=True)
    p.add_argument("--allow", action="append", nargs="+")
    p.add_argument("--input", action="append", nargs="+")
    p.add_argument("--split", action="append", nargs="+")
    p.add_argument("--effort")
    p.add_argument("--timeout", type=int, default=1200)
    p.add_argument("--idle", type=int, default=300)
    p.add_argument("--skill")
    p.add_argument("--result-parent")
    p.add_argument("--dry-run", action="store_true")

    p = sub.add_parser("batch")
    p.add_argument("--jobs", required=True)
    p.add_argument("--parallel", type=int, default=4)
    p.add_argument("--dry-run", action="store_true")

    p = sub.add_parser("apply")
    p.add_argument("--group", required=True)
    p.add_argument("result")

    p = sub.add_parser("checkpoint")
    p.add_argument("--after-commands", action="store_true")
    p.add_argument("result")

    p = sub.add_parser("revert")
    p.add_argument("--resume", action="store_true")
    p.add_argument("result")

    p = sub.add_parser("forget")
    p.add_argument("result", nargs="?")
    p.add_argument("--run-id")
    p.add_argument("--cwd", default=".")

    p = sub.add_parser("cleanup")
    p.add_argument("--run-ids", nargs="*")

    a = ap.parse_args(argv)
    for k in ("allow", "input", "split"):
        if getattr(a, k, None):
            setattr(a, k, [x for grp in getattr(a, k) for x in grp])
    if not a.cmd:
        ap.print_help()
        return 2
    try:
        if a.cmd == "detect":
            print(jdump(detect(a.family, _safe_map())))
            return 0
        if a.cmd == "merge":
            merged, notes = merge_maps(read_json(a.shipped), read_json(a.override) if a.override else None)
            for n in notes:
                eprint("note: " + n)
            print(jdump(merged))
            return 0
        if a.cmd == "resolve":
            if a.snapshot and a.override:
                raise LaunchError("--snapshot replaces --shipped/--override; pass one form")
            mp = load_map(a.shipped, a.override, a.snapshot)
            if a.snapshot and a.entry.startswith("latest:"):
                raise LaunchError("a snapshot holds concrete ids only - never re-resolve latest: from it")
            if a.account_models is not None:
                account = {"models": [x for x in a.account_models.split(",") if x]}
            elif a.family == "claude":
                account = None
            else:
                det = detect(a.family, mp)
                account = det if det.get("models") is not None else None
            r = resolve(mp, a.family, a.tier, a.entry, a.purpose, account, a.floor)
            if a.floor:
                print(r["floor"])
                return 0
            print(jdump(r))
            return 0 if r["status"] == "ok" else 1
        if a.cmd == "run":
            return cmd_run(a)
        if a.cmd == "batch":
            return cmd_batch(a)
        if a.cmd == "apply":
            return cmd_apply(a)
        if a.cmd == "checkpoint":
            return cmd_checkpoint(a)
        if a.cmd == "revert":
            return cmd_revert(a)
        if a.cmd == "forget":
            return cmd_forget(a)
        if a.cmd == "cleanup":
            return cmd_cleanup(a)
    except LaunchError as e:
        eprint("mix-launch: " + str(e))
        return 2
    except (OSError, ValueError) as e:
        eprint("mix-launch: %s: %s" % (type(e).__name__, e))
        return 2
    return 2


if __name__ == "__main__":
    sys.exit(main())
