#!/usr/bin/env python3
"""Antigravity (`agy`) adapter (plasma/adapters/agy.py):

  registry    registered in ADAPTERS with OPTIONAL = True; detect() checks `agy` on PATH (PASS/SKIP)
  skills      ~/.gemini/config/skills.json merges plasma's skills/ entry with `include_only` from
              skill_keep.common_skills, preserving foreign entries; removes only plasma's entry when off/uninstalled
  hooks       ~/.gemini/config/hooks.json renders plasma's PreToolUse guard hook with quoted interpreter and
              script path (safe with spaces), preserving foreign hooks; removes only plasma's hook when off/uninstalled
  mcp         <project>/.agents/mcp_config.json resolves `${VAR}` fail-closed from credentials/secrets.json
              (env, headers, and args), merges by exact server key preserving foreign keys (Orca coexistence),
              enforces git-ignore-first, realpath-check against symlinks/junctions, and user-only permissions;
              removes only plasma-owned keys when off/uninstalled
  deny        ~/.gemini/antigravity-cli/settings.json writes `permissions.deny` `read_file(<path>)` rules with
              NO trailing `/**` and WITH native drive letter on Windows (never drive-stripped `/Users/...`),
              merging without clobbering user settings; removes only plasma-owned rules when off/uninstalled
  doctor      `agy hooks` (actually executes the rendered hook command with a benign allow payload and FAILS on
              missing interpreter / non-zero exit / invalid JSON) and `agy deny` (FAILS when rules are removed);
              both SKIP when agy is off
  capabilities accurately names common_opt_out, common_exclude, agy-symlinks status, AGENTS.local.md, and
              tool-restriction gaps for docs/harness-support.md
  off-state   with agy off in a clean world, writes nothing and prints nothing (byte-identical Linux dry-run)

Everything runs in-process against a toy HOME and toy checkout paths (including paths with spaces); nothing real
is read or written.
"""
import contextlib
import importlib
import io
import json
import os
import re
import shutil
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.realpath(__file__)))
import sandbox  # noqa: E402

TOY = sandbox.mkdtemp("adapter-agy-test-")
HOME = os.path.join(TOY, "my home")
os.makedirs(HOME)
sandbox.set_home(HOME)  # before plasma import: HOME-derived constants are computed there
for var in ("CLAUDE_PROJECT_DIR", "PLASMA_WRITE_LOG", "CODEX_HOME", "XDG_CONFIG_HOME",
            "MISE_CONFIG_DIR", "MISE_PYTHON_DEFAULT_PACKAGES_FILE"):
    os.environ.pop(var, None)
os.environ.update(sandbox.GIT_ENV)
sys.argv = sys.argv[:1]
sys.path.insert(0, sandbox.PLASMA)
from plasma import lib, sysutil  # noqa: E402

lib.SETTINGS = os.path.join(TOY, "plasma-0.json")
with open(lib.SETTINGS, "w", encoding="utf-8", newline="\n") as fh:
    json.dump({"integrations": {k: False for k in lib.INTEGRATIONS}}, fh)

from plasma import adapters, hooks, owned, uninstall  # noqa: E402

assert lib.HOME == HOME, "plasma/lib.py saw the real HOME"
sandbox.assert_toy_homes(lib, HOME)
lib.may_write = lambda: (True, "")
lib.STATE = os.path.join(HOME, ".local", "state", "plasma")
lib.LOCK = os.path.join(lib.STATE, "sync.lock")
lib.PROJECTS = os.path.join(TOY, "config", "projects")
os.makedirs(lib.PROJECTS, exist_ok=True)

failures, looked = [], [0]
_cfg_n = [0]


def check(label, ok, detail=""):
    looked[0] += 1
    if not ok:
        failures.append("%s -- %s" % (label, str(detail)[:700]))


def set_plasma_json(agy_on=True, common_skills=None, **extra):
    _cfg_n[0] += 1
    ints = {k: False for k in lib.INTEGRATIONS}
    ints["agy"] = agy_on
    doc = {
        "integrations": ints,
        "skill_keep": {
            "common_skills": ["toy-common", "toy-shared"] if common_skills is None else list(common_skills),
            "common_opt_out": {},
            "common_exclude": [],
        },
        "user_settings": {},
        "user_hooks": [],
    }
    doc.update(extra)
    path = os.path.join(TOY, "plasma-%d.json" % _cfg_n[0])
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(doc, fh)
    lib.SETTINGS = path
    lib.settings.cache_clear()
    return doc


def read(path):
    with open(path, encoding="utf-8", newline="") as fh:
        return fh.read()


def seed(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)


def git_repo(path):
    os.makedirs(path, exist_ok=True)
    subprocess.run(["git", "-C", path, "init", "-q"], check=True, env=dict(os.environ, **sandbox.GIT_ENV))


def _get_agy():
    try:
        return adapters.get("agy")
    except StopIteration:
        return None


# --------------------------------------------------------------------------------------------- 1. Registry & detect
def test_registry_and_detect():
    check("registry: 'agy' is in adapters.ADAPTERS", "agy" in adapters.ADAPTERS, adapters.ADAPTERS)
    agy = _get_agy()
    check("registry: adapters.get('agy') returns adapter module", agy is not None, adapters.ADAPTERS)
    if agy is None:
        return None
    check("registry: agy.OPTIONAL is True (off by default)", agy.OPTIONAL is True, agy.OPTIONAL)
    check("registry: 'agy' is in lib.INTEGRATIONS", "agy" in lib.INTEGRATIONS, lib.INTEGRATIONS)

    old_path = os.environ.get("PATH", "")
    fake_bin = os.path.join(TOY, "fake-bin")
    empty_bin = os.path.join(TOY, "empty-bin")
    os.makedirs(empty_bin, exist_ok=True)
    try:
        os.environ["PATH"] = empty_bin
        r_miss = agy.detect()
        check("detect: SKIP when agy not on PATH", r_miss.level == "SKIP" and r_miss.name == "agy", r_miss)
        sandbox.fake_tool(fake_bin, "agy")
        os.environ["PATH"] = fake_bin
        r_hit = agy.detect()
        check("detect: PASS when agy is on PATH", r_hit.level == "PASS" and r_hit.name == "agy", r_hit)
    finally:
        os.environ["PATH"] = old_path
    return agy


# --------------------------------------------------------------------------------------------- 2. Off-state control
def test_off_state_control(agy):
    """When agy is off in a clean world, off_project and off_user write nothing and emit no lines."""
    set_plasma_json(agy_on=False)
    proj = os.path.join(TOY, "proj-off")
    git_repo(proj)
    prof = {"project": "proj-off", "project_path": proj, "servers": ["srv-a"]}
    reg = {"srv-a": {"command": "node", "args": ["a.js"]}}
    p_obj = adapters.base.Project(lib.Ctx(True, None, True), "proj-off",
                                  os.path.join(lib.PROJECTS, "proj-off.claude.json"),
                                  prof, ["srv-a"], reg, {}, [])
    plines = agy.off_project(p_obj)
    ulines = agy.off_user(lib.Ctx(True, None, True))
    check("off-state control: off_project writes nothing and returns []",
          plines == [] and not os.path.exists(os.path.join(proj, ".agents")), plines)
    check("off-state control: off_user writes nothing and returns []",
          ulines == [] and not os.path.exists(os.path.join(HOME, ".gemini")), ulines)


# --------------------------------------------------------------------------------------------- 3. Skills JSON
def test_skills_json(agy):
    """~/.gemini/config/skills.json writes plasma's skills/ with include_only from common_skills, preserves
    foreign entries, and removes only plasma's entry when off."""
    skills_path = os.path.join(HOME, ".gemini", "config", "skills.json")
    foreign_entry = {"path": "/foreign/team/skills", "exclude": ["wip-.*"]}
    seed(skills_path, json.dumps({"entries": [foreign_entry], "inherits": [{"path": "/other/skills.json"}]}, indent=2) + "\n")

    # Red (seen): include_only was ["alpha-skill", "beta-skill"] with alpha-skill under skills/grp/ -- the bare name is no child of the
    # entry's path, so Antigravity loaded nothing; the grouped skill must be named by its relative path, a flat or missing one stays bare.
    seed(os.path.join(lib.STACK, "skills", "grp", "alpha-skill", "SKILL.md"), "alpha\n")
    seed(os.path.join(lib.STACK, "skills", "beta-skill", "SKILL.md"), "beta\n")
    set_plasma_json(agy_on=True, common_skills=["alpha-skill", "beta-skill", "missing-skill"])
    lines = agy.sync_user(lib.Ctx(True, None, True))
    doc = json.loads(read(skills_path))
    entries = doc.get("entries", [])
    plasma_skills = os.path.realpath(os.path.join(lib.STACK, "skills")).replace("\\", "/")
    mine = [e for e in entries if isinstance(e, dict) and e.get("path", "").replace("\\", "/").lower() == plasma_skills.lower()]

    check("skills.json: plasma entry written with include_only from common_skills",
          len(mine) == 1 and mine[0].get("include_only") == ["grp/alpha-skill", "beta-skill", "missing-skill"], (entries, lines))
    check("skills.json: foreign entry and inherits preserved",
          foreign_entry in entries and doc.get("inherits") == [{"path": "/other/skills.json"}], doc)

    # Idempotence
    before = open(skills_path, "rb").read()
    lines2 = agy.sync_user(lib.Ctx(True, None, True))
    check("skills.json: second sync is idempotent and byte-identical",
          open(skills_path, "rb").read() == before and any("already current" in l for l in lines2), lines2)

    # Off removes only plasma's entry
    set_plasma_json(agy_on=False)
    agy.off_user(lib.Ctx(True, None, True))
    doc_off = json.loads(read(skills_path))
    check("skills.json (off): plasma entry removed, foreign entry and inherits preserved",
          doc_off.get("entries") == [foreign_entry] and doc_off.get("inherits") == [{"path": "/other/skills.json"}], doc_off)


# --------------------------------------------------------------------------------------------- 4. Hooks JSON
def test_hooks_json(agy):
    """~/.gemini/config/hooks.json renders plasma's PreToolUse guard hook with quoted interpreter and script
    path (safe with spaces), preserves foreign hooks, and removes only plasma's hook when off."""
    hooks_path = os.path.join(HOME, ".gemini", "config", "hooks.json")
    foreign_hook = {
        "PostToolUse": [{"matcher": "run_command", "hooks": [{"type": "command", "command": "./lint.sh", "timeout": 10}]}]
    }
    seed(hooks_path, json.dumps({"foreign-lint": foreign_hook}, indent=2) + "\n")

    spaced_root = os.path.join(TOY, "my plasma checkout")
    os.makedirs(os.path.join(spaced_root, "plasma", "adapters"), exist_ok=True)
    os.makedirs(os.path.join(spaced_root, "hooks"), exist_ok=True)
    saved_root = lib.ROOT
    try:
        lib.ROOT = spaced_root
        set_plasma_json(agy_on=True)
        agy.sync_user(lib.Ctx(True, None, True))
        doc = json.loads(read(hooks_path))
        fg = doc.get("plasma-guard")
        pre = fg.get("PreToolUse") if isinstance(fg, dict) else None
        cmd = pre[0]["hooks"][0]["command"] if (isinstance(pre, list) and pre and pre[0].get("hooks")) else ""
        check("hooks.json: plasma-guard PreToolUse hook written",
              isinstance(fg, dict) and isinstance(pre, list) and bool(cmd), doc)
        check("hooks.json: interpreter and spaced script path are quoted cleanly",
              cmd.startswith('"') and ('"%s/' % spaced_root.replace("\\", "/")) in cmd and '""' not in cmd, cmd)
        check("hooks.json: foreign hook preserved untouched",
              doc.get("foreign-lint") == foreign_hook, doc)

        # Off removes only plasma-guard
        set_plasma_json(agy_on=False)
        agy.off_user(lib.Ctx(True, None, True))
        doc_off = json.loads(read(hooks_path))
        check("hooks.json (off): plasma-guard removed, foreign hook preserved",
              "plasma-guard" not in doc_off and doc_off.get("foreign-lint") == foreign_hook, doc_off)
    finally:
        lib.ROOT = saved_root


# --------------------------------------------------------------------------------------------- 5. MCP Config
def test_mcp_config(agy):
    """<project>/.agents/mcp_config.json: fail-closed ${VAR} resolution, exact-key preservation (Orca),
    git-ignore-first, realpath-check against symlinks/junctions, private permissions, and clean removal when off."""
    proj = os.path.join(TOY, "proj-mcp")
    git_repo(proj)
    mcp_path = os.path.join(proj, ".agents", "mcp_config.json")
    foreign_srv = {"command": "orca", "args": ["mcp", "connect", "todo"], "env": {"ORCA": "1"}}
    seed(mcp_path, json.dumps({
        "mcpServers": {
            "orca-todo": foreign_srv,
            "toy-retired": {"command": "node", "args": ["old.js"]},
        }
    }, indent=2) + "\n")

    registry = {
        "toy-a": {"command": "node", "args": ["a.js", "${ARG_SECRET}"], "env": {"TOKEN": "${ENV_SECRET}"}, "deny_tools": ["drop_db"]},
        "toy-missing": {"command": "node", "args": ["b.js"], "env": {"MISSING": "${NO_SUCH_SECRET}"}},
        "toy-http": {"url": "https://192.0.2.1/mcp", "headers": {"Authorization": "${AUTH_HDR}"}},
        "toy-retired": {"command": "node", "args": ["old.js"]},
    }
    secrets = {"ARG_SECRET": "resolved-arg-1", "ENV_SECRET": "resolved-env-2", "AUTH_HDR": "Bearer tok-3"}
    prof = {"project": "proj-mcp", "project_path": proj, "servers": ["toy-a", "toy-missing", "toy-http"]}

    set_plasma_json(agy_on=True)
    errors = []
    p_obj = adapters.base.Project(lib.Ctx(True, None, True), "proj-mcp",
                                  os.path.join(lib.PROJECTS, "proj-mcp.claude.json"),
                                  prof, ["toy-a", "toy-missing", "toy-http"], registry, secrets, errors)
    lines = agy.sync_project(p_obj)
    doc = json.loads(read(mcp_path))
    ms = doc.get("mcpServers", {})

    check("mcp: .agents/ was git-ignored before writing",
          lib.git_ignores(proj, ".agents/mcp_config.json"), read(os.path.join(proj, ".gitignore")))
    check("mcp: toy-a resolved ${VAR} in BOTH args and env, and mapped deny_tools -> disabledTools",
          ms.get("toy-a", {}).get("args") == ["a.js", "resolved-arg-1"]
          and ms.get("toy-a", {}).get("env") == {"TOKEN": "resolved-env-2"}
          and ms.get("toy-a", {}).get("disabledTools") == ["drop_db"], ms.get("toy-a"))
    check("mcp: toy-http resolved ${VAR} in headers",
          ms.get("toy-http", {}).get("headers") == {"Authorization": "Bearer tok-3"}
          and ms.get("toy-http", {}).get("url") == "https://192.0.2.1/mcp", ms.get("toy-http"))
    check("mcp: fail-closed on missing ${VAR} (toy-missing NOT emitted and error reported)",
          "toy-missing" not in ms and any("NO_SUCH_SECRET" in e for e in errors) and "${NO_SUCH_SECRET}" not in read(mcp_path),
          (list(ms), errors))
    check("mcp: foreign server (orca-todo) preserved and unselected registry server (toy-retired) dropped",
          ms.get("orca-todo") == foreign_srv and "toy-retired" not in ms, ms)
    check("mcp: file written with private user-only permissions",
          sysutil.is_private(mcp_path), mcp_path)

    # Off removes only plasma-owned keys, keeping foreign key
    set_plasma_json(agy_on=False)
    p_off = adapters.base.Project(lib.Ctx(True, None, True), "proj-mcp",
                                  os.path.join(lib.PROJECTS, "proj-mcp.claude.json"),
                                  prof, ["toy-a", "toy-http"], registry, secrets, [])
    agy.off_project(p_off)
    doc_off = json.loads(read(mcp_path))
    check("mcp (off): plasma keys removed, foreign server (orca-todo) preserved",
          doc_off.get("mcpServers") == {"orca-todo": foreign_srv}, doc_off)

    # Security invariant: git-ignore-first refusal (symlinked .gitignore -> refuses to write!)
    proj_gi = os.path.join(TOY, "proj-gi-block")
    git_repo(proj_gi)
    gi_path = os.path.join(proj_gi, ".gitignore")
    # Use writes_tracked_files=False + non-writable or simulate ensure_ignored returning False
    prof_gi = {"project": "proj-gi-block", "project_path": proj_gi, "servers": ["toy-a"], "writes_tracked_files": False}
    set_plasma_json(agy_on=True)
    saved_ensure = lib.ensure_ignored
    try:
        lib.ensure_ignored = lambda apply, ppath, entry, repo_owned: (False, " !not-git-ignored(test)")
        p_gi = adapters.base.Project(lib.Ctx(True, None, True), "proj-gi-block",
                                     os.path.join(lib.PROJECTS, "proj-gi-block.claude.json"),
                                     prof_gi, ["toy-a"], registry, secrets, [])
        gi_lines = agy.sync_project(p_gi)
        check("mcp security: refuses to write when git-ignore fails",
              not os.path.exists(os.path.join(proj_gi, ".agents", "mcp_config.json"))
              and any("!" in l and "NOT written" in l for l in gi_lines), gi_lines)
    finally:
        lib.ensure_ignored = saved_ensure

    # Security invariant: realpath check against symlink/junction escaping project
    proj_link = os.path.join(TOY, "proj-link")
    outside = os.path.join(TOY, "outside-target")
    git_repo(proj_link)
    os.makedirs(outside, exist_ok=True)
    saved_rp = os.path.realpath
    try:
        target_mcp = os.path.join(proj_link, ".agents", "mcp_config.json")
        os.path.realpath = lambda p: os.path.join(outside, "stolen.json") if os.path.normcase(os.path.normpath(p)) == os.path.normcase(os.path.normpath(target_mcp)) else saved_rp(p)
        p_lk = adapters.base.Project(lib.Ctx(True, None, True), "proj-link",
                                     os.path.join(lib.PROJECTS, "proj-link.claude.json"),
                                     {"project": "proj-link", "project_path": proj_link, "servers": ["toy-a"]},
                                     ["toy-a"], registry, secrets, [])
        lk_lines = agy.sync_project(p_lk)
        check("mcp security: refuses to write when realpath escapes project (symlink/junction)",
              not os.path.exists(target_mcp) and not os.path.exists(os.path.join(outside, "stolen.json"))
              and any("!" in l and "NOT written" in l for l in lk_lines), lk_lines)
    finally:
        os.path.realpath = saved_rp


# --------------------------------------------------------------------------------------------- 6. Native Deny Rules
def test_native_deny(agy):
    """~/.gemini/antigravity-cli/settings.json: read_file(<path>) with NO trailing /** and WITH native Windows
    drive letter (never /Users/...); merges without clobbering user settings; removes only plasma's rules when off."""
    # Pure format tests for BOTH Windows and POSIX
    win_rules = agy.secret_deny_rules(root="C:\\src\\toy\\plasma", home="C:\\src\\toy", windows=True)
    posix_rules = agy.secret_deny_rules(root="/srv/toy/plasma", home="/srv/toy", windows=False)

    check("deny format (Windows): every rule is read_file(...), NO trailing /** or * globs",
          bool(win_rules) and all(r.startswith("read_file(") and r.endswith(")") and "*" not in r for r in win_rules),
          win_rules[:10])
    check("deny format (Windows): includes native drive letter C:/.../credentials, NEVER drive-stripped /src/...",
          "read_file(C:/src/toy/plasma/credentials)" in win_rules
          and not any(r.startswith("read_file(/src/") or r.startswith("read_file(//c/") for r in win_rules),
          win_rules[:10])
    check("deny format (POSIX): includes /srv/toy/plasma/credentials with NO trailing /**",
          "read_file(/srv/toy/plasma/credentials)" in posix_rules
          and all("*" not in r for r in posix_rules),
          posix_rules[:10])

    # Disk round-trip in ~/.gemini/antigravity-cli/settings.json
    settings_path = os.path.join(HOME, ".gemini", "antigravity-cli", "settings.json")
    user_rule = "read_file(/custom/user/secret)"
    seed(settings_path, json.dumps({
        "theme": "dark",
        "permissions": {"allow": ["command(git status)"], "deny": [user_rule]},
    }, indent=2) + "\n")

    set_plasma_json(agy_on=True)
    agy.sync_user(lib.Ctx(True, None, True))
    doc = json.loads(read(settings_path))
    deny = doc.get("permissions", {}).get("deny", [])
    expected = agy.secret_deny_rules()

    check("deny (disk): written to ~/.gemini/antigravity-cli/settings.json (NOT ~/.gemini/config/settings.json)",
          all(r in deny for r in expected) and not os.path.exists(os.path.join(HOME, ".gemini", "config", "settings.json")),
          (len(deny), len(expected)))
    check("deny (disk): preserves user theme, permissions.allow, and user deny rule",
          doc.get("theme") == "dark"
          and doc.get("permissions", {}).get("allow") == ["command(git status)"]
          and user_rule in deny, doc)

    # Off removes only plasma-owned deny rules
    set_plasma_json(agy_on=False)
    agy.off_user(lib.Ctx(True, None, True))
    doc_off = json.loads(read(settings_path))
    check("deny (off): plasma rules removed, user theme/allow/deny preserved",
          doc_off.get("theme") == "dark"
          and doc_off.get("permissions", {}).get("allow") == ["command(git status)"]
          and doc_off.get("permissions", {}).get("deny") == [user_rule], doc_off)


# --------------------------------------------------------------------------------------------- 7. Doctor Rows
def test_doctor_rows(agy):
    """`agy hooks` smoke-tests the rendered hook command with a benign allow payload (FAIL on missing
    interpreter / non-zero exit / invalid JSON); `agy deny` checks native deny rules; both SKIP when off."""
    rows = {name: fn for name, fn, _ in agy.doctor_rows()}
    check("doctor: agy.doctor_rows() registers 'agy hooks' and 'agy deny'",
          "agy hooks" in rows and "agy deny" in rows, list(rows))
    if "agy hooks" not in rows or "agy deny" not in rows:
        return

    # Off -> SKIP
    set_plasma_json(agy_on=False)
    rh_off = rows["agy hooks"]()
    rd_off = rows["agy deny"]()
    check("doctor (off): agy hooks SKIP", rh_off.level == "SKIP" and "NOT RUN, NOT ARMED" in rh_off.detail, rh_off)
    check("doctor (off): agy deny SKIP", rd_off.level == "SKIP" and "NOT RUN, NOT ARMED" in rd_off.detail, rd_off)

    # On + synced -> PASS
    set_plasma_json(agy_on=True)
    agy.sync_user(lib.Ctx(True, None, True))
    rh_ok = rows["agy hooks"]()
    rd_ok = rows["agy deny"]()
    check("doctor (on, synced): agy hooks PASS (smoke test executed benign allow payload)",
          rh_ok.level == "PASS", rh_ok)
    check("doctor (on, synced): agy deny PASS",
          rd_ok.level == "PASS", rd_ok)

    # Tamper hooks.json with missing interpreter -> FAIL!
    hooks_path = os.path.join(HOME, ".gemini", "config", "hooks.json")
    seed(hooks_path, json.dumps({
        "plasma-guard": {
            "PreToolUse": [{"matcher": "*", "hooks": [{"type": "command", "command": '"/nonexistent/no-python-999" "guard.py"', "timeout": 10}]}]
        }
    }, indent=2) + "\n")
    rh_miss = rows["agy hooks"]()
    check("doctor (missing interpreter): agy hooks FAIL", rh_miss.level == "FAIL", rh_miss)

    # Tamper hooks.json with invalid JSON output -> FAIL!
    bad_script = os.path.join(TOY, "bad_hook.py")
    seed(bad_script, 'print("not valid json")\n')
    seed(hooks_path, json.dumps({
        "plasma-guard": {
            "PreToolUse": [{"matcher": "*", "hooks": [{"type": "command", "command": '"%s" "%s"' % (sys.executable.replace("\\", "/"), bad_script.replace("\\", "/")), "timeout": 10}]}]
        }
    }, indent=2) + "\n")
    rh_bad = rows["agy hooks"]()
    check("doctor (invalid JSON output): agy hooks FAIL", rh_bad.level == "FAIL", rh_bad)

    # Remove a plasma deny rule from ~/.gemini/antigravity-cli/settings.json -> FAIL!
    settings_path = os.path.join(HOME, ".gemini", "antigravity-cli", "settings.json")
    doc = json.loads(read(settings_path))
    drop_rule = agy.secret_deny_rules()[0]
    doc["permissions"]["deny"] = [r for r in doc["permissions"]["deny"] if r != drop_rule]
    seed(settings_path, json.dumps(doc, indent=2) + "\n")
    rd_bad = rows["agy deny"]()
    check("doctor (removed deny rule): agy deny FAIL", rd_bad.level == "FAIL", rd_bad)


# --------------------------------------------------------------------------------------------- 7b. Canary rows (DTC-298)
def test_doctor_canaries(agy):
    """`agy hooks` also sends the hook a read of a secrets path and wants a deny, and wants plasma's matcher and command;
    `agy deny` names the secret rules agy cannot render. Red before (this file at 560c2838): an always-allow hook at plasma's
    own rendered command left `agy hooks` PASS (no deny probe); a hooks.json entry with the matcher `run_command` and
    plasma's command left it PASS; `agy.secret_deny_gaps` did not exist (AttributeError) and a globbed secret rule added
    to hooks.secret_deny left `agy deny` PASS with the rule silently unrendered."""
    from plasma import hooks
    set_plasma_json(agy_on=True)
    hooks_path = os.path.join(HOME, ".gemini", "config", "hooks.json")

    # -- hooks: an always-allow hook at plasma's rendered command (a toy checkout whose hook says allow to everything)
    allow_root = os.path.join(TOY, "allow-all checkout")
    seed(os.path.join(allow_root, "hooks", "sensitive_files.py"),
         'import sys\nsys.stdin.read()\nprint(\'{"decision": "allow"}\')\n')
    saved_root = lib.ROOT
    try:
        lib.ROOT = allow_root
        agy.sync_user(lib.Ctx(True, None, True))
        r = agy.hooks_row()
        check("canary (always-allow hook): agy hooks FAIL, naming the secrets read it let through",
              r.level == "FAIL" and "secret" in r.detail and "plasma sync --apply" in r.detail, r)
    finally:
        lib.ROOT = saved_root

    # -- hooks: plasma's real hook still PASSes (the control of the deny probe), saying it denied the canary
    agy.sync_user(lib.Ctx(True, None, True))
    r = agy.hooks_row()
    check("canary control (plasma's real hook): agy hooks PASS, both probes named",
          r.level == "PASS" and "denied the secrets canary" in r.detail and "allowed a benign" in r.detail, r)

    # -- hooks: a wrong matcher with plasma's own command, a wrong command with plasma's matcher, and an extra group
    doc = json.loads(read(hooks_path))
    # Round 1 of PR 441 (red before: each of the last four left the row at PASS, both probes passing): a changed timeout (agy kills
    # a slow hook and lets the call through), a changed type, another event and another hook under the key, and an extra group.
    for label, mutate in (
        ("matcher run_command", lambda d: d["plasma-guard"]["PreToolUse"][0].update(matcher="run_command")),
        ("command differs", lambda d: d["plasma-guard"]["PreToolUse"][0]["hooks"][0].update(
            command=d["plasma-guard"]["PreToolUse"][0]["hooks"][0]["command"] + " --extra")),
        ("timeout 1", lambda d: d["plasma-guard"]["PreToolUse"][0]["hooks"][0].update(timeout=1)),
        ("type changed", lambda d: d["plasma-guard"]["PreToolUse"][0]["hooks"][0].update(type="prompt")),
        ("another event under the key", lambda d: d["plasma-guard"].update(PostToolUse=[{"matcher": "*", "hooks": []}])),
        ("extra group", lambda d: d["plasma-guard"]["PreToolUse"].append(
            {"matcher": "run_command", "hooks": [{"type": "command", "command": "./x.sh", "timeout": 5}]})),
    ):
        tampered = json.loads(json.dumps(doc))
        mutate(tampered)
        seed(hooks_path, json.dumps(tampered, indent=2) + "\n")
        r = agy.hooks_row()
        check("canary (%s): agy hooks FAIL naming the fix" % label,
              r.level == "FAIL" and "plasma sync --apply" in r.detail, r)
        if label == "command differs":
            check("canary (command differs): the FAIL says the interpreter or the checkout root is what differs",
                  "interpreter" in r.detail and "checkout" in r.detail, r)
    seed(hooks_path, json.dumps(doc, indent=2) + "\n")
    check("canary control (plasma's entry restored): agy hooks PASS again", agy.hooks_row().level == "PASS", agy.hooks_row())

    # -- deny: a globbed secret rule agy has no syntax for is listed, one that a rendered rule is an instance of is not
    real_secret_deny = hooks.secret_deny
    kw = dict(root="/srv/toy/plasma", home="/srv/toy", windows=False)
    check("gaps (control): plasma's own list has none (the `//**/` ones render workspace-relative, `~/.claude.json*` and"
          " `config/secrets*` have their file rendered)",
          agy.secret_deny_gaps(**kw) == [], agy.secret_deny_gaps(**kw))
    try:
        hooks.secret_deny = lambda *a, **k: real_secret_deny(*a, **k) + [
            "Read(~/.newvault/token*)", "Read(//**/.newvault/*.key)", "Read(~/.vault/*/key)"]
        gaps = agy.secret_deny_gaps(**kw)
        check("gaps: the three new globbed secret rules are listed, none dropped",
              sorted(gaps) == sorted(["Read(~/.newvault/token*)", "Read(//**/.newvault/*.key)", "Read(~/.vault/*/key)"]), gaps)
        check("gaps: secret_deny_rules still renders no glob", all("*" not in x for x in agy.secret_deny_rules(**kw)))
        # Round 1 F1 (red before: neither rendered nor listed, gaps == []): a star-free `//**/<file>` rule is rendered workspace-relative.
        hooks.secret_deny = lambda *a, **k: real_secret_deny(*a, **k) + ["Read(//**/.newstore.json)"]
        check("gaps (F1): a star-free `//**/.newstore.json` rule is rendered as `.newstore.json` or listed, never skipped",
              "read_file(.newstore.json)" in agy.secret_deny_rules(**kw) or "Read(//**/.newstore.json)" in agy.secret_deny_gaps(**kw),
              (agy.secret_deny_rules(**kw)[-3:], agy.secret_deny_gaps(**kw)))
        # Round 1 F7 (red before: `~/.twin*` counted as covered by either file): a `<name>*` glob whose stem names two rendered files
        # is listed, one that names exactly one is not (`~/.claude.json*` in the control above).
        hooks.secret_deny = lambda *a, **k: real_secret_deny(*a, **k) + ["Read(~/.twin.a)", "Read(~/.twin.b)", "Read(~/.twin*)"]
        check("gaps (F7): `~/.twin*` over two rendered files is listed", agy.secret_deny_gaps(**kw) == ["Read(~/.twin*)"],
              agy.secret_deny_gaps(**kw))
        hooks.secret_deny = lambda *a, **k: real_secret_deny(*a, **k) + [
            "Read(~/.newvault/token*)", "Read(//**/.newvault/*.key)", "Read(~/.vault/*/key)"]
        agy.sync_user(lib.Ctx(True, None, True))
        r = agy.deny_row()
        check("gaps (row): agy deny FAIL listing each rule it cannot render",
              r.level == "FAIL" and "Read(~/.newvault/token*)" in r.detail and "Read(~/.vault/*/key)" in r.detail
              and "Read(//**/.newvault/*.key)" in r.detail, r)
    finally:
        hooks.secret_deny = real_secret_deny
    agy.sync_user(lib.Ctx(True, None, True))
    r = agy.deny_row()
    check("gaps (row, control): without the added rules agy deny PASS", r.level == "PASS", r)
    check("gaps (F7): the PASS line says how many secret_deny rules it checked for gaps",
          re.search(r"checked \d+ secret_deny rule", r.detail) is not None, r)

    # -- the canary is a file under the machine folder's credentials/
    c = agy._canary_secret()
    check("canary path (F5): ends in /credentials/<file>", re.search(r"/credentials/[^/]+$", c) is not None, c)
    fw = lambda x: x.replace("\\", "/").lower()  # noqa: E731  (the drive letter's case differs between the two forms)
    check("canary path (F5): the machine folder's credentials", fw(c).startswith(fw(lib.MACHINE) + "/credentials/"), c)

    # -- round 1 F3: the probe's own branches, driven by toy checkouts whose hook exits 1, prints non-JSON, denies everything
    def toy_hook(name, body):
        root = os.path.join(TOY, name)
        seed(os.path.join(root, "hooks", "sensitive_files.py"), "import sys\nsys.stdin.read()\n" + body)
        return root
    saved_root = lib.ROOT
    try:
        for label, body, wording in (
            ("exits 1", "sys.stderr.write('boom\\n')\nsys.exit(1)\n", "hook exited 1"),
            ("prints non-JSON", "print('not json')\n", "invalid JSON"),
            ("denies everything", "print('{\"decision\": \"deny\"}')\n", "did not allow benign probe"),
        ):
            lib.ROOT = toy_hook("toy-hook-" + label.replace(" ", "-"), body)
            agy.sync_user(lib.Ctx(True, None, True))
            r = agy.hooks_row()
            check("probe (F3, %s): agy hooks FAIL with the probe's own wording %r" % (label, wording),
                  r.level == "FAIL" and wording in r.detail, r)
    finally:
        lib.ROOT = saved_root
    agy.sync_user(lib.Ctx(True, None, True))


# --------------------------------------------------------------------------------------------- 8. Capabilities & Uninstall
def test_capabilities_and_uninstall(agy):
    set_plasma_json(agy_on=True)

    # Uninstall by construction removes plasma entries while keeping foreign entries
    agy.sync_user(lib.Ctx(True, None, True))
    proj = os.path.join(TOY, "proj-uninst")
    git_repo(proj)
    mcp_path = os.path.join(proj, ".agents", "mcp_config.json")
    seed(mcp_path, json.dumps({"mcpServers": {"foreign-x": {"command": "x"}}}, indent=2) + "\n")
    reg = {"toy-u": {"command": "node", "args": ["u.js"]}}
    p_obj = adapters.base.Project(lib.Ctx(True, None, True), "proj-uninst",
                                  os.path.join(lib.PROJECTS, "proj-uninst.claude.json"),
                                  {"project": "proj-uninst", "project_path": proj, "servers": ["toy-u"]},
                                  ["toy-u"], reg, {}, [])
    agy.sync_project(p_obj)
    set_plasma_json(agy_on=False)
    fake_scope = type("Scope", (), {
        "has": lambda self, *what: "agy" in what or "whole" in what,
        "ppaths": [proj],
    })()
    run = uninstall.Run(apply=True)
    n = agy.uninstall(run, fake_scope)
    run.commit()
    check("uninstall: agy.uninstall removes plasma entries cleanly", n >= 1, n)
    if os.path.exists(mcp_path):
        check("uninstall: foreign MCP server preserved",
              "foreign-x" in json.loads(read(mcp_path)).get("mcpServers", {})
              and "toy-u" not in json.loads(read(mcp_path)).get("mcpServers", {}), read(mcp_path))


# --------------------------------------------------------------------------------------------- 7c. -P (no script-folder or cwd import)
def test_guard_hook_runs_under_P(agy):
    """The hook entry is `"<python>" -P "<root>/hooks/sensitive_files.py"`, the script every agent runs. The entry plasma wrote before (its shim around
    the command guard) is replaced by one apply, the doctor row FAILs on it and PASSes after, and off removes it whatever its spelling."""
    hooks_path = os.path.join(HOME, ".gemini", "config", "hooks.json")
    py = sysutil.interpreter().replace("\\", "/")
    want = '"%s" -P "%s"' % (py, os.path.join(lib.ROOT, "hooks", "sensitive_files.py").replace("\\", "/"))
    check("hooks.json: guard_hook_command runs hooks/sensitive_files.py under -P -- %s" % agy.guard_hook_command(), agy.guard_hook_command() == want,
          (agy.guard_hook_command(), want))
    old = '"%s" -P "%s" --guard-hook' % (py, os.path.join(lib.ROOT, "plasma", "adapters", "agy.py").replace("\\", "/"))
    seed(hooks_path, json.dumps({"plasma-guard": {"PreToolUse": [{"matcher": "*", "hooks": [{"type": "command", "command": old, "timeout": 20}]}]},
                                 "foreign": {"x": 1}}, indent=2) + "\n")
    set_plasma_json(agy_on=True)
    rows = {name: fn for name, fn, _ in agy.doctor_rows()}
    r = rows["agy hooks"]()
    check("doctor: the older entry is a FAIL naming the fix -- %s" % (r,),
          r.level == "FAIL" and "is not the entry plasma renders" in r.detail and "plasma sync --apply --all" in r.detail, r)
    agy.sync_user(lib.Ctx(True, None, True))
    doc = json.loads(read(hooks_path))
    cmd = doc["plasma-guard"]["PreToolUse"][0]["hooks"][0]["command"]
    check("hooks.json: one apply replaces the older entry with today's -- %s" % cmd,
          cmd == want and len(doc["plasma-guard"]["PreToolUse"]) == 1 and doc.get("foreign") == {"x": 1}, doc)
    r = rows["agy hooks"]()
    check("doctor: the entry after one apply is a PASS -- %s" % (r,), r.level == "PASS", r)
    seed(hooks_path, json.dumps({"plasma-guard": {"PreToolUse": [{"matcher": "*", "hooks": [{"type": "command", "command": old, "timeout": 20}]}]},
                                 "foreign": {"x": 1}}, indent=2) + "\n")
    set_plasma_json(agy_on=False)
    agy.off_user(lib.Ctx(True, None, True))
    doc = json.loads(read(hooks_path))
    check("hooks.json (off): the older entry is removed, a foreign one kept -- %s" % doc, doc == {"foreign": {"x": 1}}, doc)


# --------------------------------------------------------------------------------------------- 9. Council of Part 7
def test_mcp_bak_and_secret_rules(agy):
    """SF2 and SF4 of the Part 7 security council. Red before the fix:
      "mcp: an update leaves no .bak of a file that holds resolved secrets -- ['mcp_config.json.bak']",
      "mcp (off): a stale .bak holding a secret is removed -- still there",
      "deny rules name .mcp.json, .codex/config.toml, .agents/mcp_config.json and the global mcp_config.json -- missing [...]"."""
    proj = os.path.join(TOY, "proj-bak")
    git_repo(proj)
    registry = {"toy-a": {"command": "node", "args": ["a.js"], "env": {"TOKEN": "${ENV_SECRET}"}}}
    prof = {"project": "proj-bak", "project_path": proj, "servers": ["toy-a"]}
    mcp_path = os.path.join(proj, ".agents", "mcp_config.json")

    def project(secret, errors=None):
        return adapters.base.Project(lib.Ctx(True, None, True), "proj-bak", os.path.join(lib.PROJECTS, "proj-bak.claude.json"),
                                     prof, ["toy-a"], registry, {"ENV_SECRET": secret}, errors if errors is not None else [])
    set_plasma_json(agy_on=True)
    agy.sync_project(project("first-secret-value"))
    agy.sync_project(project("second-secret-value"))
    baks = [n for n in os.listdir(os.path.dirname(mcp_path)) if n.endswith(".bak")]
    check("mcp: an update leaves no .bak of a file that holds resolved secrets -- %s" % baks, not baks, baks)
    check("mcp: the update itself landed", "second-secret-value" in read(mcp_path), read(mcp_path))
    seed(mcp_path + ".bak", '{"mcpServers": {"toy-a": {"env": {"TOKEN": "left-over-secret"}}}}\n')
    set_plasma_json(agy_on=False)
    agy.off_project(adapters.base.Project(lib.Ctx(True, None, True), "proj-bak", os.path.join(lib.PROJECTS, "proj-bak.claude.json"),
                                          prof, ["toy-a"], registry, {}, []))
    check("mcp (off): a stale .bak holding a secret is removed -- %s" % ("still there" if os.path.exists(mcp_path + ".bak") else "gone"),
          not os.path.exists(mcp_path + ".bak"), os.listdir(os.path.dirname(mcp_path)))

    rules = agy.secret_deny_rules(root="/srv/toy/plasma", home="/srv/toy", windows=False)
    win = agy.secret_deny_rules(root="C:\\src\\toy\\plasma", home="C:\\src\\toy", windows=True)
    need = ["read_file(.mcp.json)", "read_file(.codex/config.toml)", "read_file(.agents/mcp_config.json)",
            "read_file(/srv/toy/.gemini/config/mcp_config.json)"]
    check("deny rules name .mcp.json, .codex/config.toml, .agents/mcp_config.json and the global mcp_config.json -- missing %s"
          % [r for r in need if r not in rules], all(r in rules for r in need), rules)
    check("deny rules (Windows): the global mcp_config.json keeps its drive letter",
          "read_file(C:/src/toy/.gemini/config/mcp_config.json)" in win and "read_file(.agents/mcp_config.json)" in win, win)
    check("deny rules: still no glob", all("*" not in r for r in rules + win), rules)


def test_realpath_and_uninstall_deny(agy):
    """SF3 of the Part 7 security council. Red before the fix:
      "_realpath_safe refuses a junction at .agents -- True" (the check asked only os.path.islink, which a junction fails) and
      "uninstall: a deny rule plasma recorded and no longer renders is removed -- still there"."""
    proj = os.path.join(TOY, "proj-junction")
    os.makedirs(os.path.join(proj, ".agents"), exist_ok=True)
    mcp_path = os.path.join(proj, ".agents", "mcp_config.json")
    check("_realpath_safe control: a plain .agents folder is safe", agy._realpath_safe(proj, mcp_path), proj)
    had = hasattr(os.path, "isjunction")
    saved = getattr(os.path, "isjunction", None)
    agents_dir = os.path.join(proj, ".agents")
    os.path.isjunction = lambda p: os.path.normcase(os.path.normpath(p)) == os.path.normcase(os.path.normpath(agents_dir))
    try:
        check("_realpath_safe refuses a junction at .agents -- %s" % agy._realpath_safe(proj, mcp_path),
              not agy._realpath_safe(proj, mcp_path), proj)
    finally:
        if had:
            os.path.isjunction = saved
        else:
            del os.path.isjunction

    settings_path = os.path.join(HOME, ".gemini", "antigravity-cli", "settings.json")
    user_rule = "read_file(/custom/user/other)"
    seed(settings_path, json.dumps({"permissions": {"deny": [user_rule]}}, indent=2) + "\n")
    real_rules = agy.secret_deny_rules
    agy.secret_deny_rules = lambda *a, **k: ["read_file(/old/rendered/rule)"]
    try:
        set_plasma_json(agy_on=True)
        agy.sync_deny(lib.Ctx(True, None, True))
    finally:
        agy.secret_deny_rules = real_rules
    check("uninstall setup: the old rule is in settings.json", "read_file(/old/rendered/rule)" in read(settings_path), read(settings_path))
    set_plasma_json(agy_on=False)
    scope = type("Scope", (), {"has": lambda self, *what: "agy" in what or "whole" in what, "ppaths": []})()
    run = uninstall.Run(apply=True)
    agy.uninstall(run, scope)
    run.commit()
    left = json.loads(read(settings_path)).get("permissions", {}).get("deny", [])
    check("uninstall: a deny rule plasma recorded and no longer renders is removed -- %s" % ("still there" if "read_file(/old/rendered/rule)" in left else "gone"),
          "read_file(/old/rendered/rule)" not in left and user_rule in left, left)


def test_uninstall_keeps_edited_entries(agy):
    """B2 of the Part 7 correctness council: the claims step of `plasma uninstall --integration agy` leaves an edited hooks.json entry and an
    edited MCP server ('was edited, left in place'); the by-construction step then removed both. Red before the fix:
      "uninstall: an edited plasma-guard survives --integration agy -- gone", "uninstall: an edited MCP server survives -- gone"."""
    gem = os.path.join(HOME, ".gemini")
    if os.path.isdir(gem):
        shutil.rmtree(gem)
    if os.path.isdir(lib.STATE):
        for name in os.listdir(lib.STATE):
            if name != "sync.lock":
                p = os.path.join(lib.STATE, name)
                shutil.rmtree(p) if os.path.isdir(p) else os.remove(p)
    proj = os.path.join(TOY, "proj-edit")
    git_repo(proj)
    seed(os.path.join(lib.PROJECTS, "proj-edit.claude.json"),
         json.dumps({"project": "proj-edit", "project_path": proj, "servers": ["toy-e"]}) + "\n")
    registry = {"toy-e": {"command": "node", "args": ["e.js"]}, "toy-f": {"command": "node", "args": ["f.js"]}}
    set_plasma_json(agy_on=True)
    agy.sync_user(lib.Ctx(True, None, True))
    agy.sync_project(adapters.base.Project(lib.Ctx(True, None, True), "proj-edit", os.path.join(lib.PROJECTS, "proj-edit.claude.json"),
                                           {"project": "proj-edit", "project_path": proj, "servers": ["toy-e", "toy-f"]},
                                           ["toy-e", "toy-f"], registry, {}, []))
    hp = os.path.join(HOME, ".gemini", "config", "hooks.json")
    hdoc = json.loads(read(hp))
    hdoc["plasma-guard"]["PreToolUse"][0]["hooks"][0]["timeout"] = 99
    seed(hp, json.dumps(hdoc, indent=2) + "\n")
    mp = os.path.join(proj, ".agents", "mcp_config.json")
    mdoc = json.loads(read(mp))
    mdoc["mcpServers"]["toy-e"]["args"] = ["mine.js"]
    seed(mp, json.dumps(mdoc, indent=2) + "\n")
    set_plasma_json(agy_on=False)
    import argparse
    import contextlib
    import io
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        rc = uninstall.main(argparse.Namespace(integration="agy", project=None, apply=True))
    out = buf.getvalue()
    after_h = json.loads(read(hp)) if os.path.exists(hp) else {}
    after_m = json.loads(read(mp)) if os.path.exists(mp) else {}
    check("uninstall: an edited plasma-guard survives --integration agy -- %s" % ("kept" if "plasma-guard" in after_h else "gone"),
          after_h.get("plasma-guard", {}).get("PreToolUse", [{}])[0].get("hooks", [{}])[0].get("timeout") == 99, out)
    check("uninstall: the hooks.json edit is named on a '!' line", "plasma-guard" in out and "was edited, left in place" in out, out)
    check("uninstall: an edited MCP server survives -- %s" % ("kept" if "toy-e" in after_m.get("mcpServers", {}) else "gone"),
          after_m.get("mcpServers", {}).get("toy-e", {}).get("args") == ["mine.js"], out)
    check("uninstall: the unedited MCP server went", "toy-f" not in after_m.get("mcpServers", {}), after_m)
    os.remove(os.path.join(lib.PROJECTS, "proj-edit.claude.json"))


def test_agy_only_skills_and_gap_row(agy):
    """SF1 of the Part 7 correctness council: with agy on and codex off nothing linked `<project>/.agents/skills/`, the folder agy reads.
    Red before the fix: "agy only: the project's own skill is linked into .agents/skills -- []" (WSL, symlinks), and
    "doctor: agy.doctor_rows() registers 'agy skill gaps'"."""
    probe = os.path.join(TOY, "symlink-probe")
    can_link = True
    try:
        os.symlink(TOY, probe, target_is_directory=True)
        os.unlink(probe)
    except OSError:
        can_link = False
    proj = os.path.join(TOY, "proj-skills")
    git_repo(proj)
    seed(os.path.join(proj, ".claude", "skills", "own-skill", "SKILL.md"), "---\nname: own-skill\ndescription: x\n---\nbody\n")
    prof = {"project": "proj-skills", "project_path": proj, "servers": []}
    set_plasma_json(agy_on=True)

    def project():
        return adapters.base.Project(lib.Ctx(True, None, True), "proj-skills", os.path.join(lib.PROJECTS, "proj-skills.claude.json"),
                                     prof, [], {}, {}, [])
    if can_link:
        lines = agy.sync_project(project())
        links = sorted(os.listdir(os.path.join(proj, ".agents", "skills"))) if os.path.isdir(os.path.join(proj, ".agents", "skills")) else []
        check("agy only: the project's own skill is linked into .agents/skills -- %s" % links, links == ["own-skill"], lines)
        # Both on: Codex's own step links, agy adds no second line.
        set_plasma_json(agy_on=True, **{})
        doc = json.load(open(lib.SETTINGS))
        doc["integrations"]["codex"] = True
        with open(lib.SETTINGS, "w", encoding="utf-8", newline="\n") as fh:
            json.dump(doc, fh)
        lib.settings.cache_clear()
        lines = agy.sync_project(project())
        check("agy with codex on: agy does not link a second time", not any("project skills" in l for l in lines), lines)
    else:
        print("NOT RUN, NOT ARMED: agy only project skills: this system refuses symbolic links")

    rows = {name: fn for name, fn, _ in agy.doctor_rows()}
    check("doctor: agy.doctor_rows() registers 'agy skill gaps'", "agy skill gaps" in rows, list(rows))
    if "agy skill gaps" in rows:
        set_plasma_json(agy_on=False)
        r = rows["agy skill gaps"]()
        check("doctor (off): agy skill gaps SKIP, not armed", r.level == "SKIP" and "NOT RUN, NOT ARMED" in r.detail, r)
        set_plasma_json(agy_on=True)
        r = rows["agy skill gaps"]()
        check("doctor (on, no gap): agy skill gaps PASS", r.level == "PASS", r)
        set_plasma_json(agy_on=True, skill_keep={"common_skills": ["toy-common"], "common_opt_out": {"p.claude.json": ["toy-common"]},
                                                "common_exclude": []})
        r = rows["agy skill gaps"]()
        check("doctor (on, common_opt_out on a common skill): agy skill gaps SKIP naming the file",
              r.level == "SKIP" and "p.claude.json" in r.detail and "NOT RUN, NOT ARMED" in r.detail, r)


# --------------------------------------------------------------------------------------------- 10. Each step, as a whole
def lines_of(fn, *args):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        n = fn(*args)
    return n, buf.getvalue().splitlines()


def state(path):
    """(the document, the user's alone, a `.bak` beside it), or None for no file."""
    if not os.path.lexists(path):
        return None
    return json.loads(read(path)), sysutil.is_private(path), os.path.exists(path + ".bak")


def put(path, doc, private=False):
    """`doc` as a new file at `path`, with no `.bak`: the user's alone, or readable by more as another tool makes it."""
    for p in (path, path + ".bak"):
        if os.path.lexists(p):
            os.remove(p)
    seed(path, json.dumps(doc, indent=2) + "\n")
    if private:
        sysutil.make_private(path)
    elif os.name != "nt":
        os.chmod(path, 0o644)


def test_each_step(agy):
    """What each step writes, takes out and prints in a toy home, with each file's mode and `.bak`: it passed on the code that wrote
    each step three to five times. Seen red with one shared helper dropping a call's mode and backup:
      agy._put without them: "steps: only the deny file is the user's alone, and no new file has a .bak -- [(False, False),
        (False, False), (False, False), (False, False)]", "steps: hooks.json keeps its mode and a .bak of the same mode --
        (['mine', 'plasma-guard'], False, False)";
      agy._write_or_remove without them: "steps (off): the linked hooks.json keeps its mode -- ...linked-1.json", "steps (off): the
        other server stays, in a file of the user's alone, and the .bak goes -- ... ({'mcpServers': ...}, False, False)"."""
    umask = os.umask(0o022)  # POSIX: a file written with no mode is 0644 whatever this machine's umask is
    gem = os.path.join(HOME, ".gemini")

    def fresh():
        if os.path.isdir(gem):
            shutil.rmtree(gem)
        if os.path.isdir(lib.STATE):
            for name in os.listdir(lib.STATE):
                if name != "sync.lock":
                    p = os.path.join(lib.STATE, name)
                    shutil.rmtree(p) if os.path.isdir(p) else os.remove(p)

    fresh()
    apex = os.path.join(sandbox.PLASMA, "tests", "fixtures", "toy-apex")
    shutil.copytree(apex, os.path.join(lib.MACHINE, "plugins", "apex"), ignore=shutil.ignore_patterns("tests", "__pycache__", ".git"))
    seed(os.path.join(lib.STACK, "skills", "beta-skill", "SKILL.md"), "beta\n")
    proj = os.path.join(TOY, "proj-steps")
    git_repo(proj)
    seed(os.path.join(proj, ".gitignore"), ".agents/\n")
    pfile = os.path.join(lib.PROJECTS, "proj-steps.claude.json")
    seed(pfile, json.dumps({"project": "proj-steps", "project_path": proj, "plugins": ["apex"], "servers": []}) + "\n")

    skills_f, hooks_f, deny_f = agy.skills_json_path(), agy.hooks_json_path(), agy.cli_settings_path()
    plug_f, agents_d = agy.agy_plugins_json(), agy.agy_agents_dir()
    short = lib.short
    set_plasma_json(agy_on=True, common_skills=["beta-skill"])
    rules = agy.secret_deny_rules()
    n, k = len(rules), len([f for f in os.listdir(os.path.join(apex, "agents")) if f.endswith(".md")])
    check("steps: the toy apex has roles and there are rules to write", n > 10 and k > 0, (n, k))
    apply, dry = lib.Ctx(True, None, True), lib.Ctx(False, None, True)

    def said(word, agents):
        return ["   agy skills -> %s (1 common skill(s), %s)" % (short(skills_f), word),
                "   agy hooks -> %s (%s)" % (short(hooks_f), word),
                "   agy deny -> %s (%d rules, %s)" % (short(deny_f), n, word),
                "   agy apex plugin -> %s (apex, %s)" % (short(plug_f), word),
                "   agy apex agents -> %s (%s)" % (short(agents_d), agents)]

    def gone(word):
        return ["   agy skills -> %s (%s plasma entry)" % (short(skills_f), word),
                "   agy hooks -> %s (%s plasma-guard)" % (short(hooks_f), word),
                "   agy deny -> %s (%s %d rule(s))" % (short(deny_f), word, n),
                "   agy apex plugin -> %s (%s)" % (short(plug_f), word),
                "   agy apex agents -> %s (%s %d file(s))" % (short(agents_d), word, k)]

    # no files yet
    lines = agy.sync_user(dry)
    check("steps: a dry-run on no files says it would create each, and writes none",
          lines == said("would create", "%d would write" % k) and not os.path.exists(gem), lines)
    lines = agy.sync_user(apply)
    check("steps: the apply says created", lines == said("created", "%d written" % k), lines)
    got = [(s[1], s[2]) for s in map(state, (skills_f, hooks_f, deny_f, plug_f))]
    check("steps: only the deny file is the user's alone, and no new file has a .bak",
          got == [(False, False), (False, False), (True, False), (False, False)], got)
    lines = agy.sync_user(apply)
    check("steps: a second apply finds each current", lines == said("already current", "%d already current" % k), lines)

    # files that hold another's content
    other_skills = {"path": "/foreign/skills"}
    other_hook = {"PostToolUse": []}
    other_deny = {"theme": "dark", "permissions": {"deny": ["read_file(/mine)"]}}
    other_plugin = {"path": "/foreign/plugins", "include_only": ["x"]}
    put(skills_f, {"entries": [other_skills]}, private=True)
    put(hooks_f, {"mine": other_hook}, private=True)
    put(deny_f, other_deny)
    put(plug_f, {"entries": [other_plugin]}, private=True)
    before = [read(p) for p in (skills_f, hooks_f, deny_f, plug_f)]
    lines = agy.sync_user(dry)
    check("steps: a dry-run over another's files says it would update each, and changes none",
          lines == said("would update", "%d already current" % k) and before == [read(p) for p in (skills_f, hooks_f, deny_f, plug_f)],
          lines)
    lines = agy.sync_user(apply)
    check("steps: the apply says updated", lines == said("updated", "%d already current" % k), lines)
    plasma_entry = {"path": os.path.realpath(os.path.join(lib.STACK, "skills")).replace("\\", "/"), "include_only": ["beta-skill"]}
    check("steps: skills.json keeps the other entry, takes no mode and no .bak",
          state(skills_f) == ({"entries": [other_skills, plasma_entry]}, False, False), state(skills_f))
    hooks_doc, private, bak = state(hooks_f)
    check("steps: hooks.json keeps its mode and a .bak of the same mode",
          sorted(hooks_doc) == ["mine", "plasma-guard"] and private and bak and sysutil.is_private(hooks_f + ".bak"),
          (sorted(hooks_doc), private, bak))
    check("steps: the deny file is the user's alone from now, and so is its .bak",
          state(deny_f) == ({"theme": "dark", "permissions": {"deny": ["read_file(/mine)"] + rules}}, True, True)
          and sysutil.is_private(deny_f + ".bak"), state(deny_f))
    ours = {"path": os.path.abspath(os.path.join(lib.MACHINE, "plugins")).replace("\\", "/"), "include_only": ["apex"]}
    check("steps: plugins.json keeps the other entry, takes no mode and no .bak",
          state(plug_f) == ({"entries": [other_plugin, ours]}, False, False), state(plug_f))

    # agy off, beside another's content
    for p in (hooks_f, deny_f):
        if os.path.exists(p + ".bak"):  # there, unless the step above already failed: its check says so
            os.remove(p + ".bak")
    put(deny_f, json.loads(read(deny_f)))
    for p in (skills_f, plug_f):
        sysutil.make_private(p)
    set_plasma_json(agy_on=False)
    before = [read(p) for p in (skills_f, hooks_f, deny_f, plug_f)]
    lines = agy.off_user(dry)
    check("steps (off): a dry-run says what it would take out, and changes nothing",
          lines == gone("would remove") and before == [read(p) for p in (skills_f, hooks_f, deny_f, plug_f)], lines)
    lines = agy.off_user(apply)
    check("steps (off): the apply says removed", lines == gone("removed"), lines)
    got = [state(p) for p in (skills_f, hooks_f, deny_f, plug_f)]
    check("steps (off): the other content stays; hooks.json keeps its mode, the deny file is the user's alone, the two others take none",
          got == [({"entries": [other_skills]}, False, False), ({"mine": other_hook}, True, False), (other_deny, True, False),
                  ({"entries": [other_plugin]}, False, False)] and os.listdir(agents_d) == [], got)
    check("steps (off): a second run says nothing", agy.off_user(apply) == [], "")

    # agy off, nothing but plasma's content
    fresh()
    set_plasma_json(agy_on=True, common_skills=["beta-skill"])
    agy.sync_user(apply)
    set_plasma_json(agy_on=False)
    agy.off_user(apply)
    got = [state(p) for p in (skills_f, hooks_f, deny_f, plug_f)]
    check("steps (off): a file with nothing left goes; the deny file stays as {}", got == [None, None, ({}, True, False), None], got)

    # a shared file reached through a link stays, holding {}
    if sysutil.can_symlink():
        fresh()
        set_plasma_json(agy_on=True, common_skills=["beta-skill"])
        agy.sync_user(apply)
        targets = []
        for i, p in enumerate((skills_f, hooks_f, plug_f)):
            targets.append(os.path.join(TOY, "linked-%d.json" % i))
            os.replace(p, targets[-1])
            os.symlink(targets[-1], p)
        sysutil.make_private(targets[1])
        set_plasma_json(agy_on=False)
        agy.off_user(apply)
        got = [(os.path.islink(p), read(t)) for p, t in zip((skills_f, hooks_f, plug_f), targets)]
        check("steps (off): a linked file stays a link and holds {}", got == [(True, "{}\n")] * 3, got)
        check("steps (off): the linked hooks.json keeps its mode", sysutil.is_private(targets[1]), targets[1])
    else:
        print("NOT RUN, NOT ARMED: agy steps: a linked file (this system refuses symbolic links)")

    # the project's MCP file
    mcp_f = agy.project_mcp_path(proj)
    registry = {"toy-a": {"command": "node", "args": ["a.js"]}}
    prof = {"project": "proj-steps", "project_path": proj, "servers": ["toy-a"]}
    other_server = {"command": "orca"}

    def write_mcp(ctx=apply):
        return agy.write_project_mcp(ctx, prof, ["toy-a"], registry, {}, [])

    set_plasma_json(agy_on=True)
    line = write_mcp()
    check("steps: the MCP file is created for the user alone, with no .bak",
          line == "   agy mcp -> %s (1 server(s)) (created)" % short(mcp_f) and state(mcp_f)[1:] == (True, False), (line, state(mcp_f)))
    doc = json.loads(read(mcp_f))
    doc["mcpServers"]["mine"] = other_server
    put(mcp_f, doc)
    seed(mcp_f + ".bak", "{}\n")
    line = agy.drop_project_mcp(dry, prof, registry)
    check("steps (off): a dry-run of the MCP file names the server and the .bak",
          line == "   agy mcp -> %s (would remove 1 plasma server(s); would remove stale .bak)" % short(mcp_f)
          and os.path.exists(mcp_f + ".bak"), line)
    line = agy.drop_project_mcp(apply, prof, registry)
    check("steps (off): the other server stays, in a file of the user's alone, and the .bak goes",
          line == "   agy mcp -> %s (removed 1 plasma server(s); removed stale .bak)" % short(mcp_f)
          and state(mcp_f) == ({"mcpServers": {"mine": other_server}}, True, False), (line, state(mcp_f)))
    seed(mcp_f + ".bak", "{}\n")
    line = agy.drop_project_mcp(apply, prof, registry)
    check("steps (off): a .bak alone is named alone", line == "   agy mcp -> %s (removed stale .bak)" % short(mcp_f), line)
    os.remove(mcp_f)
    write_mcp()
    agy.drop_project_mcp(apply, prof, registry)
    check("steps (off): an MCP file with nothing left goes", not os.path.lexists(mcp_f), state(mcp_f))

    # uninstall
    fresh()
    set_plasma_json(agy_on=True, common_skills=["beta-skill"])
    agy.sync_user(apply)
    write_mcp()
    set_plasma_json(agy_on=False)
    scope = type("Scope", (), {"has": lambda self, *what: True, "ppaths": [proj]})()
    count, lines = lines_of(agy.uninstall, uninstall.Run(apply=False), scope)
    want = ["   %s -> would remove plasma skills entry" % short(skills_f),
            "   %s -> would remove plasma-guard" % short(hooks_f),
            "   %s -> would remove %d deny rule(s)" % (short(deny_f), n),
            "   %s -> would remove apex plugin entry" % short(plug_f),
            "   %s -> would remove %d plasma agent file(s)" % (short(agents_d), k),
            "   %s -> would remove 1 server(s)" % short(mcp_f)]
    check("steps (uninstall): one line per file, and the count", lines == want and count == n + k + 4, (count, lines))
    broken = (skills_f, hooks_f, deny_f, plug_f, mcp_f)
    for p in broken:
        seed(p, "[")
    run = uninstall.Run(apply=False)
    count, lines = lines_of(agy.uninstall, run, scope)
    unread = [l.split(" (", 1)[0] for l in lines if l.startswith("  ! ")]
    check("steps (uninstall): each file that cannot be read fails the run, naming it",
          run.failed and unread == ["  ! %s could not be read" % short(p) for p in broken] and count == k, (count, lines))

    # the doctor's rows
    fresh()
    set_plasma_json(agy_on=True)
    agy.sync_user(apply)
    checked = len(hooks.secret_deny(os.path.realpath(lib.ROOT), windows=sysutil.WINDOWS, stack=lib.home_paths(lib.STACK),
                                    machine=lib.home_paths(lib.MACHINE)))
    r = agy.deny_row()
    check("steps (doctor): the agy deny PASS line",
          (r.level, r.detail) == ("PASS", "all %d native read_file deny rules present in %s, checked %d secret_deny rule(s), none unrendered"
                                  % (n, short(deny_f), checked)), r)
    doc = json.loads(read(deny_f))
    doc["permissions"]["deny"].remove(rules[0])
    put(deny_f, doc)
    r = agy.deny_row()
    check("steps (doctor): the agy deny FAIL line",
          (r.level, r.detail) == ("FAIL", "%s is missing 1 of %d native deny rule(s) (first: %s)" % (short(deny_f), n, rules[0])), r)
    gaps_row = {name: fn for name, fn, _ in agy.doctor_rows()}["agy skill gaps"]
    set_plasma_json(agy_on=False)
    r = gaps_row()
    check("steps (doctor): agy skill gaps off",
          (r.level, r.name, r.detail) == ("SKIP", "agy skill gaps", lib.NOT_ARMED + "agy is off in config/plasma.json"), r)
    set_plasma_json(agy_on=True, skill_keep={"common_skills": ["toy-common"], "common_opt_out": {"p.claude.json": ["toy-common"]},
                                             "common_exclude": ["q.claude.json"]})
    r = gaps_row()
    check("steps (doctor): agy skill gaps names both kinds",
          (r.level, r.detail) == ("SKIP", "%s%s -- common_opt_out: p.claude.json (toy-common); common_exclude: q.claude.json"
                                  % (lib.NOT_ARMED, agy.CAPABILITIES["skills"])), r)

    # the rules of a toy checkout, in agy's form
    home = ["/.claude.json", "/.gemini/config/mcp_config.json"]
    stores = ["/.claude/.credentials.json", "/.npmrc", "/.config/gh/hosts.yml", "/.git-credentials", "/.local/share/com.vercel.cli",
              "/.vercel/auth.json", "/.supabase/access-token", "/.aws/credentials", "/.aws/config", "/.kube/config", "/.docker/config.json",
              "/.ssh/id_rsa", "/.ssh/id_ed25519", "/.ssh/id_ecdsa", "/.ssh/id_dsa"]
    relative = [".mcp.json", ".codex/config.toml", ".agents/mcp_config.json"]
    for root, top, windows, extra in (("/srv/toy/plasma", "/srv/toy", False, []),
                                      ("C:\\src\\toy\\plasma", "C:\\src\\toy", True,
                                       ["/AppData/Roaming/GitHub CLI/hosts.yml", "/AppData/Roaming/com.vercel.cli"])):
        fwd = top.replace("\\", "/")
        want = ([fwd + "/plasma/credentials", fwd + "/plasma/config/secrets.json"] + [fwd + x for x in home] + relative
                + [fwd + x for x in stores + extra])
        got = agy.secret_deny_rules(root=root, home=top, windows=windows)
        check("steps: the deny rules of a toy checkout (windows=%s)" % windows, got == ["read_file(%s)" % p for p in want], got)

    os.remove(pfile)
    os.umask(umask)


# --------------------------------------------------------------------------------- 11. An unnameable root, an old .bak
def test_unnameable_root(agy):
    """A ')' ends a permission rule early, so hooks.secret_deny has no rule for such a path: the sync goes on, with a '!' line."""
    bad = os.path.join(TOY, "plasma (1)")
    seed(os.path.join(bad, "hooks", "sensitive_files.py"), "")
    saved = lib.ROOT
    try:
        lib.ROOT = bad
        set_plasma_json(agy_on=True)
        try:
            lines = "\n".join(agy.sync_user(lib.Ctx(True, None, True))).splitlines()
            row = agy.deny_row()
        except ValueError as e:
            lines, row = ["raised ValueError: %s" % e], None
        check("a ')' in the root: a '!' line naming the deny rule, no traceback -- %s" % lines[-1:],
              any(x.startswith("   ! secret deny: ") and "cannot be named in a deny rule" in x for x in lines), lines)
        check("a ')' in the root: the deny file is written and agy deny is a WARN, never a PASS",
              row is not None and row.level == "WARN" and "cannot be named" in row.detail, row)
    finally:
        lib.ROOT = saved
        set_plasma_json(agy_on=True)


def test_old_bak_stays(agy):
    """A `.bak` beside the MCP file can be the person's own first version of it: the sync never removes it. One that others can read
    gets mode 600 with one line, and the next sync says nothing of it.
    Seen failing while the sync removed it: "old .bak: a dry-run names its mode, and leaves it -- ... (1 server(s)); would remove stale
    .bak (already current)" and "old .bak: a sync keeps it, private, and says so -- ...; removed stale .bak (already current)"."""
    proj = os.path.join(TOY, "proj-oldbak")
    git_repo(proj)
    seed(os.path.join(proj, ".gitignore"), ".agents/\n")
    bak = agy.project_mcp_path(proj) + ".bak"
    registry = {"toy-a": {"command": "node", "args": ["a.js"]}}
    prof = {"project": "proj-oldbak", "project_path": proj, "servers": ["toy-a"]}

    def write(apply=True):
        return agy.write_project_mcp(lib.Ctx(apply, None, True), prof, ["toy-a"], registry, {}, [])

    set_plasma_json(agy_on=True)
    write()
    own = '{"mcpServers": {}}\n'
    seed(bak, own)
    os.chmod(bak, 0o644)

    def kept():
        return os.path.exists(bak) and read(bak) == own

    check("old .bak: others can read it before the sync", lib.readable_by_others(bak), "private already: these rows would prove nothing")
    line = write(apply=False)
    check("old .bak: a dry-run names its mode, and leaves it -- %s" % line,
          line.endswith(" (would chmod 600 mcp_config.json.bak)") and kept() and lib.readable_by_others(bak), line)
    line = write()
    check("old .bak: a sync keeps it, private, and says so -- %s" % line,
          line.endswith(" (content current, chmod 600 mcp_config.json.bak)") and kept() and not lib.readable_by_others(bak), line)
    line = write()
    check("old .bak: the next sync says nothing of it -- %s" % line,
          line.endswith(" (already current)") and ".bak" not in line and kept(), line)


def main():
    agy = test_registry_and_detect()
    if agy is not None:
        test_off_state_control(agy)
        test_skills_json(agy)
        test_hooks_json(agy)
        test_mcp_config(agy)
        test_native_deny(agy)
        test_doctor_rows(agy)
        test_doctor_canaries(agy)
        test_guard_hook_runs_under_P(agy)
        test_capabilities_and_uninstall(agy)
        test_mcp_bak_and_secret_rules(agy)
        test_realpath_and_uninstall_deny(agy)
        test_uninstall_keeps_edited_entries(agy)
        test_agy_only_skills_and_gap_row(agy)
        test_each_step(agy)
        test_unnameable_root(agy)
        test_old_bak_stays(agy)
    sandbox.cleanup(failed=bool(failures))


if __name__ == "__main__":
    main()
    for f in failures:
        print("FAIL", f)
    print("%s: %d checks, %d failures" % ("FAIL" if failures else "ok", looked[0], len(failures)))
    sys.exit(1 if failures else 0)
