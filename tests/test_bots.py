#!/usr/bin/env python3
"""A bots file (`"type": "bots"` in a project file) gives every folder directly below its `project_path` one setup.

  test_bots.py [write] [session] [uninstall] [doctor]    the named groups, or all of them

  write    the engine's examples/bots.claude.json as the bots file of a toy home whose bots folder holds two agents' folders (one a
           repository), a link, a linked worktree and a folder with a project file of its own: which settings files are written, what
           they hold, which fields are refused, a folder that had the command guard, an empty bots folder, and that everything else in
           the folders is byte for byte the same; a plugin whose manifest asks a project for everything, of which a bot takes only the
           plugin; a `claude plugin install` that fails.
  session  the SessionStart row that `plasma sync` wrote into the toy home's settings.json, run with its own program and arguments
           for a folder made after that sync; it prints the time from the start of the row to the settings file. Which chats and syncs
           run `claude plugin install`.
  uninstall  `plasma uninstall` with the bots file deleted, and of everything: each time over a folder that had a settings file of its own
           before the sync, a repository, and a folder deleted since the sync. What is left has to be what was there before the sync: the
           settings file by its content, every other file byte for byte.
  doctor   that no row of `plasma doctor` or `plasma doctor bots` warns about the bots file.

The home is a toy (tests/sandbox.py) and `claude` a stand-in that knows two commands.

Seen failing without the bots type:
  FAIL settings files written = ['bots'], want ['bots/bot-a', 'bots/bot-b']
  FAIL settings file of the new folder = missing, want the plugin and the deny rules
Seen failing while a bots file could turn on the command guard, and brought the PowerShell deny with it:
  FAIL a bots file with command_guard = None, want it refused with 'a bots file may not set it'
  FAIL keys of bot-a = ['enabledPlugins', 'extraKnownMarketplaces', 'hooks', 'permissions'], want ['enabledPlugins', 'extraKnownMarketplaces', 'permissions']
  FAIL the PowerShell tool is denied in bot-a = True, want False
  FAIL the PowerShell row, asked for the bots file: powershell deny = PASS (looked at 2 folder(s) ...), want SKIP, no folder of a project with a guard
Seen failing on Linux, where the toy home reads as a home path, while the toy's project files held absolute paths:
  FAIL lines of plasma doctor  that warn about the bots file = ['FAIL  portable config        3 value(s) with an absolute home path ...
Seen failing while a sync took out the `env` and the `skillOverrides` that a folder's settings file had of its own:
  FAIL own keys of bot-a = {}, want {'env': {'MINE': '1'}, 'skillOverrides': {'mine': 'off'}}
Seen failing while the PowerShell rule stayed in a folder that had the guard before:
  FAIL a folder that had the guard: (exit code, hooks, PowerShell denied, plugins) = (0, False, True, {...}), want (0, False, False, {...})
Seen failing while something wrong in one folder ended the whole run:
  FAIL entries that are not strings: the sync ended with TypeError: unhashable type: 'dict'
  FAIL an allow that is a number: the sync ended with TypeError: object of type 'int' has no len()
  FAIL plugin keys that are null: the sync ended with TypeError: 'NoneType' object does not support item assignment
  FAIL a file called .claude: the sync ended with FileExistsError: [WinError 183] Cannot create a file when that file already exists: ...
  FAIL an error nobody foresaw: the sync ended with KeyError: 'toy'
Seen failing while a bot got what a plugin's manifest asks of a project:
  FAIL files of the home that the sync changed = [..., 'bots/.claude/toyall.json', ...], want the same without it
  FAIL keys of bot-a = ['enabledPlugins', 'env', 'extraKnownMarketplaces', 'permissions', 'worktree'], want ['enabledPlugins', 'extraKnownMarketplaces', 'permissions']
  FAIL permissions of bot-a = (['additionalDirectories', 'allow', 'deny'], ['Bash(ls:*)', ..., 'Bash(toy-tool:*)']), want (['allow', 'deny'], ['Bash(ls:*)'])
  FAIL the framework rows, asked for the bots file = ['FAIL', 'SKIP', 'PASS'], want ['SKIP', 'SKIP', 'SKIP']
Seen failing while the plugin of a new folder waited for the next start:
  FAIL claude in the first chat of a new folder = [['plugin marketplace add ...']], want the marketplace added, then the plugin installed in ...
  FAIL a failed install: (exit code, [(the reason, a ! line)] of the lines that say next start, settings written) = (0, [], True), want (0, [(True, False)], True)
Seen failing while the record of a deleted folder counted for the folder made again under its name:
  FAIL claude in the first chat of a folder made again = [], want the install
Seen failing with the uninstall planted as a dry-run (a real one already took every claimed key out):
  FAIL deleted: files that still hold the plugin's keys = ['bot-a/.claude/settings.local.json', 'bot-b/.claude/settings.local.json'], want []
Planted in every run of `write`, each has to fail with its line:
  Plasma's own exemption given to the bots file: deny rules on Plasma's folders in bot-a = 0, want 2 or more
  the skip of links and other projects' folders taken out: the other project's folder was written = True, want False
"""
import argparse
import contextlib
import io
import json
import os
import re
import subprocess
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.realpath(__file__)))
import fakebin  # noqa: E402
import sandbox  # noqa: E402

TOY = sandbox.mkdtemp("bots-test-")
HOME, BIN, ENGINE = os.path.join(TOY, "home"), os.path.join(TOY, "bin"), os.path.join(TOY, "plasma")
STACK, MACHINE = sandbox.stack_of(HOME), os.path.join(HOME, ".plasma")
PROJECTS = os.path.join(STACK, "config", "projects")
BOTS, OTHER, APP = os.path.join(HOME, "bots"), os.path.join(HOME, "bots", "other"), os.path.join(HOME, "code", "app")
OUTSIDE = os.path.join(TOY, "outside")  # where the link below the bots folder leads
SETTINGS = os.path.join(".claude", "settings.local.json")
os.makedirs(HOME)
sandbox.set_home(HOME)
CALLS = os.path.join(TOY, "claude.log")
sandbox.stub_claude(BIN, CALLS)
os.environ["PATH"] = fakebin.path_with(BIN)
for var in ("CLAUDE_PROJECT_DIR", "PLASMA_WRITE_LOG", "XDG_CONFIG_HOME", "CLAUDE_CONFIG_DIR", "CODEX_HOME"):
    os.environ.pop(var, None)
os.environ.update(sandbox.GIT_ENV)
sys.path.insert(0, sandbox.PLASMA)
from plasma import lib, owned, plugins, skills, sync, sysutil  # noqa: E402

sandbox.assert_toy_homes(lib, HOME)
lib.may_write = lambda: (True, "")  # this checkout may be a linked worktree, which never writes
system_doc = lib.load_module("bots_test_system_doc", os.path.join(sandbox.PLASMA, "scripts", "sync", "sync_system_doc.py"))

# What a bots file may hold, from the requirement: every other field of a project file is refused.
ALLOWED = {"type", "project", "project_path", "plugins", "permissions"}
OWN_RULES = {"allow": ["Bash(ls:*)"], "deny": ["Edit(//srv/toy/building/**)"]}
# What a person or an agent wrote into a folder's settings file under keys that no field of a bots file sets: it stays.
OWN_KEYS = {"env": {"MINE": "1"}, "skillOverrides": {"mine": "off"}}
PLUGINS = {"toyplug@toyplug": True}


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text if isinstance(text, str) else json.dumps(text, indent=2) + "\n")


def load(path):
    try:
        with open(path, encoding="utf-8") as fh:
            return json.load(fh)
    except FileNotFoundError:
        return None


def plugin(name, **manifest):
    d = os.path.join(MACHINE, "plugins", name)
    write(os.path.join(d, "plasma-plugin.json"), dict({"harness": ["claude"]}, **manifest))
    write(os.path.join(d, ".claude-plugin", "marketplace.json"), {"name": name, "plugins": [{"name": name}]})


def bots_file(**over):
    prof = load(os.path.join(sandbox.PLASMA, "examples", "bots.claude.json"))
    return dict(prof, **dict({"project_path": "~/bots", "plugins": ["toyplug"], "permissions": OWN_RULES}, **over))


def home():
    """The toy home, once: the common tables hold something of every kind, and the optional harnesses are on."""
    sandbox.seed(ENGINE, STACK)
    for n in os.listdir(PROJECTS):
        os.remove(os.path.join(PROJECTS, n))
    write(os.path.join(STACK, "config", "plasma.json"), {
        "integrations": {"codex": True, "agy": True, "consent": False}, "codex_harness": True,
        "skill_keep": {"extras": {"bots.claude.json": ["toy-extra"]}, "common_skills": ["toy-common"], "common_plugins": ["common@toy"],
                       "common_permissions": {"allow": ["Bash(common:*)"]}, "common_env": {"TOY_ENV": "1"}}})
    write(os.path.join(MACHINE, "credentials", "secrets.json"), {})
    plugin("toyplug")
    os.makedirs(APP)
    write(os.path.join(PROJECTS, "app.claude.json"), {"project": "app", "project_path": "~/code/app", "command_guard": True, "plugins": ["toyplug"],
                                                     "writes_tracked_files": False})
    write(os.path.join(PROJECTS, "other.claude.json"), {"project": "other", "project_path": "~/bots/other"})
    write(os.path.join(PROJECTS, "bots.claude.json"), bots_file())


def is_link(path):
    return os.path.islink(path) or getattr(os.path, "isjunction", lambda p: False)(path)


def bots_folder(*names):
    """The bots folder made anew, with an agent's folder for each of `names`, each with the files its own program keeps there."""
    linked = os.path.join(BOTS, "linked")
    if is_link(linked):  # first, or the removal would go through it
        (os.rmdir if os.name == "nt" else os.remove)(linked)
    sandbox.rmtree(BOTS)
    os.makedirs(BOTS)
    for n in names:
        write(os.path.join(BOTS, n, "AGENTS.md"), "# %s\n" % n)
        write(os.path.join(BOTS, n, "CLAUDE.md"), "@AGENTS.md\n")
        write(os.path.join(BOTS, n, ".claude", "settings.json"), {"theme": "dark"})
        write(os.path.join(BOTS, n, ".agents", "notes.txt"), "kept\n")


def files(top):
    """{path below `top` with forward slashes: its bytes} of every file, a link not entered."""
    out = {}
    for d, dirs, names in os.walk(top):
        dirs[:] = [x for x in dirs if not is_link(os.path.join(d, x))]
        for n in names:
            with open(os.path.join(d, n), "rb") as fh:
                out[os.path.relpath(os.path.join(d, n), top).replace("\\", "/")] = fh.read()
    return out


def run_sync(*flags, name="bots"):
    """(exit code, output) of the two steps of `plasma sync NAME`, in this process."""
    out, code = io.StringIO(), 0
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
        for step in (sync.agent_config, system_doc.main):
            code = step(["--project", name, *flags]) or code
    return code, out.getvalue()


def rule(path):
    """The Edit rule for a folder as Claude Code spells it, by hand."""
    path = os.path.realpath(path).replace("\\", "/")
    return "Edit(/%s/**)" % ("/%s%s" % (path[0].lower(), path[2:]) if os.name == "nt" else path)


@contextlib.contextmanager
def patched(obj, name, value):
    saved = getattr(obj, name)
    setattr(obj, name, value)
    try:
        yield
    finally:
        setattr(obj, name, saved)


def scenario():
    """The failures of one sync over a bots folder with every kind of child."""
    bad = []

    def want(what, got, wanted):
        if got != wanted:
            bad.append("%s = %r, want %r" % (what, got, wanted))
    if os.path.exists(owned.path()):
        os.remove(owned.path())
    write(os.path.join(OUTSIDE, "AGENTS.md"), "# outside\n")
    bots_folder("bot-a", "bot-b", "other")
    write(os.path.join(BOTS, "tree", ".git"), "gitdir: %s\n" % os.path.join(TOY, "nowhere", ".git", "worktrees", "tree"))
    write(os.path.join(BOTS, "a-file.json"), "{}\n")
    write(os.path.join(BOTS, "bot-a", SETTINGS), OWN_KEYS)
    sandbox.link_dir(OUTSIDE, os.path.join(BOTS, "linked"))
    sandbox.git(os.path.join(BOTS, "bot-b"), "init", "-q")
    before, outside = files(HOME), files(OUTSIDE)

    _, dry = run_sync()
    want("files a dry-run changed", sorted(p for p, b in files(HOME).items() if before.get(p) != b), [])
    want("folders a dry-run would write", [n for n in ("bot-a", "bot-b") if "would write overrides -> %s" % lib.short(os.path.join(BOTS, n, SETTINGS)) in dry],
         ["bot-a", "bot-b"])

    code, out = run_sync("--apply")
    want("exit code and ! lines", (code, [l for l in out.splitlines() if l.lstrip().startswith("!")]), (0, []))
    after, tail = files(HOME), "/" + SETTINGS.replace("\\", "/")
    want("settings files written", sorted(p[:-len(tail)] for p in after if after[p] != before.get(p) and p.startswith("bots/") and p.endswith(tail)),
         ["bots/bot-a", "bots/bot-b"])
    want("the other project's folder was written", "bots/other" + tail in after, False)
    want("files the link leads to", files(OUTSIDE), outside)
    exclude = "bots/bot-b/.git/info/exclude"
    changed = sorted(p for p in set(before) | set(after) if p.startswith(("bots/", "code/")) and before.get(p) != after.get(p))
    want("files changed beside the settings", [p for p in changed if not p.endswith(tail)], ["bots/bot-a" + tail + ".bak", exclude])
    want("lines added to the exclude file of the agent's repository", after[exclude].replace(before[exclude], b"").split(),
         [b"/.claude/settings.local.json*"])
    for n in ("bot-a", "bot-b"):
        doc = load(os.path.join(BOTS, n, SETTINGS)) or {}
        perms = doc.get("permissions", {})
        deny = perms.get("deny", [])
        got = sum(rule(d) in deny for d in (STACK, MACHINE, lib.ROOT))
        if got < 2:
            bad.append("deny rules on Plasma's folders in %s = %d, want 2 or more" % (n, got))
        want("own keys of %s" % n, {k: doc.pop(k) for k in OWN_KEYS if k in doc}, OWN_KEYS if n == "bot-a" else {})
        want("keys of %s" % n, sorted(doc), ["enabledPlugins", "extraKnownMarketplaces", "permissions"])
        want("plugins of %s" % n, doc.get("enabledPlugins"), PLUGINS)
        want("permissions of %s" % n, (sorted(perms), perms.get("allow"), OWN_RULES["deny"][0] in deny), (["allow", "deny"], OWN_RULES["allow"], True))
        want("the PowerShell tool is denied in %s" % n, "PowerShell" in deny, False)
    want("keys of the bots in ~/.claude.json", [k for k in (load(os.path.join(HOME, ".claude.json")) or {}).get("projects", {}) if "bots" in k], [])
    want("folders named as left alone", [n for n in ("linked", "other", "tree") if any(n in l for l in out.splitlines() if "left alone" in l)],
         ["linked", "other", "tree"])
    want("a line counts the folders", "2 folder(s)" in out, True)
    code, _ = run_sync("--apply")
    want("a second run's exit code and changes", (code, sorted(p for p, b in files(HOME).items() if after.get(p) != b)), (0, []))

    return bad


WITH_GUARD = ["PowerShell"]  # sync.tool_deny() on Windows, given to every system: else what must not be denied is denied nowhere


def guarded_before():
    """The failures of a sync of the bots over a folder that had the command guard: its hook and the PowerShell rule that came with it go."""
    path, slp = os.path.join(PROJECTS, "other.claude.json"), os.path.join(OTHER, SETTINGS)
    bots_folder("other")
    write(path, {"project": "other", "project_path": "~/bots/other", "command_guard": True})
    code, out = run_sync("--apply", name="other")
    doc = load(slp) or {}
    if code or "hooks" not in doc or "PowerShell" not in doc["permissions"]["deny"]:
        return ["the sync of the guarded project = exit %s, want 0, its guard and its PowerShell rule -- %s" % (code, out)]
    os.remove(path)
    code, _ = run_sync("--apply")
    write(path, {"project": "other", "project_path": "~/bots/other"})
    doc = load(slp)
    got = (code, "hooks" in doc, "PowerShell" in doc["permissions"]["deny"], doc.get("enabledPlugins"))
    return [] if got == (0, False, False, PLUGINS) else ["a folder that had the guard: (exit code, hooks, PowerShell denied, plugins) = %r, want %r" % (
        got, (0, False, False, PLUGINS))]


def refusals():
    """The failures of what a bots file may hold (lib.project_error)."""
    bad, looked = [], 0
    sample = {str: "x", list: [], dict: {}, bool: True, int: 5}
    for field, kind in lib.PROJECT_FIELDS.items():
        if field in ALLOWED:
            continue
        looked += 1
        kind = kind[0] if isinstance(kind, tuple) else bool if kind == frozenset({bool, dict}) else str if isinstance(kind, frozenset) else kind
        why = lib.project_error(bots_file(**{field: "off" if field == "factory" else sample[kind]}))
        if not (why and field in why and "a bots file may not set it" in why):
            bad.append("a bots file with %s = %r, want it refused with 'a bots file may not set it'" % (field, why))
    if looked < 20:
        bad.append("fields tried = %d, want 20 or more" % looked)
    for prof in (bots_file(), bots_file(_note="n")):
        if lib.project_error(prof) is not None:
            bad.append("project_error of a bots file with %s = %r, want None" % (sorted(prof), lib.project_error(prof)))
    if not lib.project_error(bots_file(type="other")):
        bad.append("a project file of type 'other' = accepted, want it refused")
    return bad


def one_bad_folder():
    """The failures of a sync over bot-a, whose settings file or folder has something wrong in it, and bot-b after it."""
    bad, path = [], os.path.join(PROJECTS, "bots.claude.json")
    rules = dict(OWN_RULES, ask=["Bash(toy-ask:*)"], additionalDirectories=["/srv/toy/shared"])
    write(path, bots_file(permissions=rules))
    odd = {"allow": [{"tool": "Bash"}, "Bash(mine:*)"], "deny": [["Bash(rm:*)"], None], "ask": [{}], "additionalDirectories": [{"path": "/srv"}]}
    slp = {n: os.path.join(BOTS, n, SETTINGS) for n in ("bot-a", "bot-b")}
    GOOD = (PLUGINS, True, [])

    def set_up(n):
        """(plugins, whether Plasma's folders are denied, the rules of the bots file that are missing) of folder `n`."""
        doc = load(slp[n]) or {}
        perms = doc.get("permissions", {})
        return doc.get("enabledPlugins"), rule(STACK) in perms.get("deny", []), [r for k in rules for r in rules[k] if r not in perms.get(k, [])]

    def synced(case):
        """The '!' lines of a sync, which has to end by itself and to set bot-b up."""
        try:
            code, out = run_sync("--apply")
        except Exception as e:
            bad.append("%s: the sync ended with %s: %s" % (case, type(e).__name__, e))
            return []
        bangs = [l for l in out.splitlines() if lib.BANG.match(l)]
        if (code, set_up("bot-b")) != (1 if bangs else 0, GOOD):
            bad.append("%s: exit code and the setup of bot-b = %r, want %r" % (case, (code, set_up("bot-b")), (1 if bangs else 0, GOOD)))
        return bangs

    bots_folder("bot-a", "bot-b")
    write(slp["bot-a"], {"permissions": odd})
    for case in ("entries that are not strings", "entries that are not strings, a second sync"):
        bangs = synced(case)
        perms = load(slp["bot-a"])["permissions"]
        if (bangs, set_up("bot-a"), {k: perms[k][:len(odd[k])] for k in odd}) != ([], GOOD, odd):
            bad.append("%s: ! lines, setup and permissions of bot-a = %r, want none, the setup and its own entries first" % (
                case, (bangs, set_up("bot-a"), perms)))

    bots_folder("bot-a", "bot-b")
    write(slp["bot-a"], {"permissions": {"allow": 5}})
    bangs = synced("an allow that is a number")
    if (len(bangs), "bot-a" in "".join(bangs), load(slp["bot-a"])["enabledPlugins"], load(slp["bot-a"])["permissions"].get("allow")) != (1, True, PLUGINS, 5):
        bad.append("an allow that is a number: ! lines and settings of bot-a = %r, want one that names it, the plugin and the 5" % ((bangs, load(slp["bot-a"])),))

    bots_folder("bot-a", "bot-b")
    write(slp["bot-a"], {"enabledPlugins": None, "extraKnownMarketplaces": None})
    bangs, doc = synced("plugin keys that are null"), load(slp["bot-a"])
    if (bangs, set_up("bot-a"), list(doc["extraKnownMarketplaces"] or ())) != ([], GOOD, ["toyplug"]):
        bad.append("plugin keys that are null: ! lines and settings of bot-a = %r, want none, the setup and the plugin" % ((bangs, doc),))

    real = skills.write_settings_local

    def broken(ctx, prof, *rest):
        if os.path.basename(prof["project_path"]) == "bot-a":
            raise KeyError("toy")
        return real(ctx, prof, *rest)
    for case, fault in (("a file called .claude", contextlib.nullcontext()), ("an error nobody foresaw", patched(skills, "write_settings_local", broken))):
        bots_folder("bot-a", "bot-b")
        if case == "a file called .claude":
            sandbox.rmtree(os.path.join(BOTS, "bot-a", ".claude"))
            write(os.path.join(BOTS, "bot-a", ".claude"), "a file\n")
        with fault:
            bangs = synced(case)
        if (len(bangs), "bot-a" in "".join(bangs)) != (1, True):
            bad.append("%s: ! lines = %r, want one that names bot-a" % (case, bangs))
    write(path, bots_file())
    return bad


def asks_everything():
    """The failures of a sync over a bots file that lists a plugin whose manifest asks a project for everything it can: a bot gets the plugin
    and nothing else, an ordinary project that lists it gets all of it (the control)."""
    bad = []

    def want(what, got, wanted):
        if got != wanted:
            bad.append("%s = %r, want %r" % (what, got, wanted))

    def rows(project):
        return [row(project).level for row in (plugins.ignore_row, plugins.fields_row, plugins.tags_row)]
    bots_path, app_path = os.path.join(PROJECTS, "bots.claude.json"), os.path.join(PROJECTS, "app.claude.json")
    store, home_dir = os.path.join(MACHINE, "credentials", "secrets.json"), os.path.join(MACHINE, "plugins", "toyall")
    app_file = load(app_path)
    plugin("toyall", settings=True, ignore=True, worktrees=True, permissions_file="permissions.json", scripts=["tool.py"], env={"TOY_SECRET": ""},
           catalogue=["catalogue.py"])
    write(os.path.join(home_dir, "permissions.json"), {"schema": 1, "allow": [{"rule": "Bash(toy-tool:*)", "roles": ["toy"]}]})
    write(os.path.join(home_dir, "tool.py"), "\n")
    write(os.path.join(home_dir, "catalogue.py"),
          'import json\nprint(json.dumps({"source": "default", "catalogue": {"tags": {"toy": {"paths": ["x/**"]}}}}))\n')
    write(store, {"TOY_SECRET": "toy-value"})
    write(bots_path, bots_file(plugins=["toyall"]))
    if os.path.exists(owned.path()):
        os.remove(owned.path())
    bots_folder("bot-a", "bot-b")
    sandbox.git(os.path.join(BOTS, "bot-b"), "init", "-q")
    sandbox.git(APP, "init", "-q")
    before = files(HOME)
    code, out = run_sync("--apply")
    after, tail = files(HOME), "/" + SETTINGS.replace("\\", "/")
    want("exit code and ! lines", (code, [l for l in out.splitlines() if lib.BANG.match(l)]), (0, []))
    want("files of the home that the sync changed", sorted(p for p in set(before) | set(after) if before.get(p) != after.get(p)),
         sorted([".claude/plugins/known_marketplaces.json", os.path.relpath(owned.path(), HOME).replace("\\", "/"),
                 "bots/bot-a" + tail, "bots/bot-b" + tail, "bots/bot-b/.git/info/exclude"]))
    want(".apex folders", [d for d, dirs, _ in os.walk(HOME) if ".apex" in dirs], [])
    for n in ("bot-a", "bot-b"):
        doc = load(os.path.join(BOTS, n, SETTINGS)) or {}
        perms = doc.get("permissions", {})
        want("keys of %s" % n, sorted(doc), ["enabledPlugins", "extraKnownMarketplaces", "permissions"])
        want("plugins and marketplaces of %s" % n, (doc.get("enabledPlugins"), sorted(doc.get("extraKnownMarketplaces", {}))),
             ({"toyall@toyall": True}, ["toyall"]))
        want("permissions of %s" % n, (sorted(perms), perms.get("allow")), (["allow", "deny"], OWN_RULES["allow"]))
    want("the framework rows, asked for the bots file", rows("bots"), ["SKIP"] * 3)

    write(app_path, dict(app_file, plugins=["toyall"]))
    code, out = run_sync("--apply", name="app")
    doc = load(os.path.join(APP, SETTINGS)) or {}
    perms = doc.get("permissions", {})
    allow = perms.get("allow", [])
    with open(os.path.join(APP, ".git", "info", "exclude"), encoding="utf-8") as fh:
        ignored = "toyall.json" in fh.read()
    want("the ordinary project's exit code", code, 0)
    want("the ordinary project's (permissions file's rule, script's rule, directories, secret, worktree)",
         ("Bash(toy-tool:*)" in allow, any("tool.py" in r for r in allow), len(perms.get("additionalDirectories", [])),
          doc.get("env", {}).get("TOY_SECRET"), doc.get("worktree")), (True, True, 2, "toy-value", {"baseRef": "head"}))
    want("the ordinary project's (settings file, ignore block)", (os.path.exists(os.path.join(APP, ".claude", "toyall.json")), ignored), (True, True))
    want("the framework rows, asked for the ordinary project", rows("app"), ["PASS", "SKIP", "PASS"])

    write(bots_path, bots_file())
    write(app_path, app_file)
    write(store, {})
    sandbox.rmtree(home_dir)
    sandbox.rmtree(APP)
    os.makedirs(APP)
    return bad


def install_fails():
    """The failures of a first chat whose `claude plugin install` exits other than 0: one line that is no `!` line says the plugin loads from
    the next start, and why; the setup is written and the run is not failed."""
    folder = os.path.join(BOTS, "bot-a")
    bots_folder("bot-a")
    if os.path.exists(owned.path()):
        os.remove(owned.path())
    fakebin.script(BIN, "claude", "import sys\nsys.stderr.write('toy failure\\n')\nsys.exit(1)\n")
    os.environ["CLAUDE_PROJECT_DIR"] = folder
    try:
        code, out = run_sync("--apply")
    finally:
        os.environ.pop("CLAUDE_PROJECT_DIR")
        sandbox.stub_claude(BIN, CALLS)
    lines = [l.strip() for l in out.splitlines() if "next start" in l]
    got = (code, [("toy failure" in l, l.startswith("!")) for l in lines], os.path.exists(os.path.join(folder, SETTINGS)))
    wanted = (0, [(True, False)], True)
    return [] if got == wanted else ["a failed install: (exit code, [(the reason, a ! line)] of the lines that say next start, settings written) = %r, "
                                     "want %r -- %s" % (got, wanted, out)]


def group_write():
    with patched(sync, "tool_deny", lambda windows=None: list(WITH_GUARD)):
        return _write()


def _write():
    bad = scenario()
    if bad:
        return bad
    with patched(sync, "own_project", lambda name, prof: True):
        got = scenario()
    line = "deny rules on Plasma's folders in bot-a = 0, want 2 or more"
    if line not in got:
        bad.append("planted: Plasma's own exemption given to the bots file does not fail with %r -- %s" % (line, got))
    with patched(sysutil, "is_link", lambda p: False), patched(lib, "resolve_project", lambda path, profs=None: "bots"):
        got = scenario()
    line = "the other project's folder was written = True, want False"
    if line not in got:
        bad.append("planted: the skip taken out does not fail with %r -- %s" % (line, got))

    named = sync.plasma_deny("plasma", bots_file(project="plasma", project_path=os.path.join(BOTS, "bot-a")))[0]
    if len(named) < 2:
        bad.append("deny rules of a bots file called plasma = %r, want 2 or more" % named)
    bots_folder()
    code, out = run_sync("--apply")
    if code or "no folder" not in out or files(BOTS):
        bad.append("an empty bots folder = exit %s, files %s, want exit 0, no file and a line that says so -- %s" % (code, sorted(files(BOTS)), out))
    return bad + guarded_before() + one_bad_folder() + asks_everything() + install_fails() + refusals()


def start_row(env, folder):
    """(seconds until `folder`'s settings file is there or None, the output) of the toy home's session-start row, run as Claude Code runs it."""
    rows = [h for g in load(os.path.join(HOME, ".claude", "settings.json"))["hooks"]["SessionStart"] for h in g["hooks"]
            if "session-start" in " ".join([h["command"]] + h.get("args", []))]
    if len(rows) != 1:
        return None, "%d session-start rows in the toy home's settings.json" % len(rows)
    argv = [rows[0]["command"]] + rows[0]["args"] if "args" in rows[0] else rows[0]["command"]
    target, seen, log = os.path.join(folder, SETTINGS), None, os.path.join(TOY, "row.log")
    with open(log, "w", encoding="utf-8") as fh:
        start = time.monotonic()
        proc = subprocess.Popen(argv, shell=isinstance(argv, str), cwd=folder, env=dict(env, CLAUDE_PROJECT_DIR=folder),
                                stdin=subprocess.DEVNULL, stdout=fh, stderr=subprocess.STDOUT)
        running = True
        while running:
            running = proc.poll() is None  # before the look, so that a file written last is seen
            if seen is None and os.path.exists(target):
                seen = time.monotonic() - start
            time.sleep(0.01)
    with open(log, encoding="utf-8", errors="replace") as fh:
        return seen, fh.read()


def first_chats(env):
    """The failures of `claude plugin install`: the session-start row runs it once, in the first chat of a new folder, in that folder and
    after the marketplace is registered; a later chat, a folder that already has a record, a sync by hand and a dry-run run none."""
    bad = []
    a, b, c, d = (os.path.join(BOTS, "chat-%s" % n) for n in "abcd")

    def calls():
        """What the stand-in `claude` was asked, one line each; an install's line ends with a tab and the folder it ran in."""
        with open(CALLS, encoding="utf-8") as fh:
            return fh.read().splitlines()

    def asked(run):
        """The calls of the stand-in that `run()` made."""
        seen = len(calls())
        run()
        return calls()[seen:]

    def chat(folder):
        return asked(lambda: start_row(env, folder))

    def sync_bots(folder, *flags, **more):
        argv = [sys.executable, os.path.join(ENGINE, "bin", "plasma"), "sync", "bots", *flags]
        return asked(lambda: subprocess.run(argv, cwd=folder, env=dict(env, **more), capture_output=True, stdin=subprocess.DEVNULL))
    os.makedirs(a)
    os.makedirs(b)
    os.remove(os.path.join(HOME, ".claude", "plugins", "known_marketplaces.json"))  # a machine whose first chat of a bot comes before any sync
    got = [l.split("\t") for l in chat(a)]
    if not (len(got) == 2 and got[0][0].startswith("plugin marketplace add ") and got[1][0] == "plugin install toyplug@toyplug --scope local"
            and sysutil.same(got[1][1], a)):
        bad.append("claude in the first chat of a new folder = %r, want the marketplace added, then the plugin installed in %s" % (got, a))
    if not os.path.exists(os.path.join(b, SETTINGS)):
        bad.append("the other new folder was not set up in that chat")
    for what, folder in (("the second chat", a), ("the first chat of a folder set up before it", b)):
        got = chat(folder)
        if got:
            bad.append("claude in %s = %r, want no call" % (what, got))
    sandbox.rmtree(a)
    os.makedirs(a)
    got = [l.split("\t")[0] for l in chat(a)]
    if got != ["plugin install toyplug@toyplug --scope local"]:
        bad.append("claude in the first chat of a folder made again = %r, want the install" % (got,))
    # the dry-run is told that a chat is starting there, so that only its being a dry-run stops the install
    for what, folder, run, written in (("a dry-run", d, lambda: sync_bots(d, CLAUDE_PROJECT_DIR=d), False),
                                       ("a sync by hand", c, lambda: sync_bots(c, "--apply"), True)):
        os.makedirs(folder)
        got = (run(), os.path.exists(os.path.join(folder, SETTINGS)))
        if got != ([], written):
            bad.append("%s: (calls of claude, settings written) = %r, want ([], %r)" % (what, got, written))
    return bad


def group_session():
    bad = []
    sandbox.copy_engine(ENGINE)
    env = sandbox.bare_env(HOME, TOY, PATH=os.environ["PATH"])
    bots_folder(*("bot-%d" % i for i in range(9)))
    r = subprocess.run([sys.executable, os.path.join(ENGINE, "bin", "plasma"), "sync", "--all", "--apply"], env=env, cwd=TOY,
                       capture_output=True, text=True, encoding="utf-8", stdin=subprocess.DEVNULL)
    if not os.path.exists(os.path.join(HOME, ".claude", "settings.json")):
        return ["plasma sync --all --apply wrote no user settings -- exit %d %s" % (r.returncode, (r.stdout + r.stderr)[-1500:])]

    baseline, new = [], []
    for _ in range(3):
        if os.path.exists(os.path.join(APP, SETTINGS)):
            os.remove(os.path.join(APP, SETTINGS))
        seen, out = start_row(env, APP)
        if seen is None:
            return ["settings file of the ordinary project = missing, want it written -- %s" % out]
        baseline.append(seen)
    for i in range(3):
        folder = os.path.join(BOTS, "new-%d" % i)
        os.makedirs(folder)
        seen, out = start_row(env, folder)
        if seen is None:
            return ["settings file of the new folder = missing, want the plugin and the deny rules -- %s" % out]
        new.append(seen)
        doc = load(os.path.join(folder, SETTINGS))
        perms = doc.get("permissions", {})
        got = (doc.get("enabledPlugins"), [rule(d) in perms.get("deny", []) for d in (STACK, MACHINE, ENGINE)],
               [set(OWN_RULES[k]) <= set(perms.get(k, [])) for k in ("allow", "deny")])
        if got != (PLUGINS, [True] * 3, [True] * 2):
            bad.append("the new folder's (plugins, deny rules on Plasma's folders, the file's own permissions) = %r" % (got,))
        sandbox.rmtree(folder)
    print("session: seconds from the start of the row to the settings file: ordinary project %s, new folder beside nine others %s; middle %.2f and %.2f"
          % (" ".join("%.2f" % t for t in baseline), " ".join("%.2f" % t for t in new), sorted(baseline)[1], sorted(new)[1]))
    return bad + first_chats(env)


def uninstalled(case):
    """The failures of one uninstall after a sync. `case`: "deleted" says what happened to the bots file, "everything" is an uninstall
    without a name."""
    from plasma import uninstall  # here, not at the top: it reads config/plasma.json when it is imported, and home() writes that
    bad, path = [], os.path.join(PROJECTS, "bots.claude.json")

    def want(what, got, wanted):
        if got != wanted:
            bad.append("%s: %s = %r, want %r" % (case, what, got, wanted))
    if os.path.exists(owned.path()):  # the folders another group deleted are on it, and an uninstall names each
        os.remove(owned.path())
    write(path, bots_file())
    bots_folder("bot-a", "bot-b", "gone")
    write(os.path.join(BOTS, "bot-a", SETTINGS), {
        **OWN_KEYS, "permissions": {"allow": ["Bash(mine:*)"]}, "enabledPlugins": {"mine@toy": True},
        "hooks": {"PreToolUse": [{"matcher": "Bash", "hooks": [{"type": "command", "command": "node /opt/toy/mine.js"}]}]}})
    sandbox.git(os.path.join(BOTS, "bot-b"), "init", "-q")
    own = "bot-a/" + SETTINGS.replace("\\", "/")

    def state():
        return {p: json.loads(b) if p == own else b for p, b in files(BOTS).items() if not p.startswith("gone/")}
    before = state()
    code, out = run_sync("--apply")
    has = [(load(os.path.join(BOTS, n, SETTINGS)) or {}).get("enabledPlugins", {}).get("toyplug@toyplug") for n in ("bot-a", "bot-b", "gone")]
    if code or has != [True] * 3:
        return ["%s: the plugin after the sync = %r (exit %s), want it in all three -- %s" % (case, has, code, out)]
    sandbox.rmtree(os.path.join(BOTS, "gone"))
    if case == "deleted":
        os.remove(path)

    out = io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
        code = uninstall.main(argparse.Namespace(project=None if case == "everything" else "bots", integration=None, apply=True))
    write(path, bots_file())
    after = state()
    want("files that still hold the plugin's keys", sorted(p for p, b in files(BOTS).items() if b"toyplug" in b), [])
    want("files that differ from before the sync", sorted(p for p in set(before) | set(after) if before.get(p) != after.get(p)), [])
    # Without the bots file nothing says that the folder was one of an agent and not a link that is gone: it is named, as a project's is.
    named = [l for l in out.getvalue().splitlines() if l.startswith("  ! ")]
    want("exit code and folders named on a ! line", (code, [lib.short(os.path.join(BOTS, "gone")) in l for l in named]),
         (1, [True]) if case == "deleted" else (0, []))
    return bad


def group_uninstall():
    from plasma import uninstall  # here, not at the top, as in uninstalled()
    bad = [line for case in ("deleted", "everything") for line in uninstalled(case)]

    # Seen failing: "the uninstall of a live bots file says = '...: set "frozen": true in config/projects/bots.claude.json, or delete it, first'".
    out = io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
        code = uninstall.main(argparse.Namespace(project="bots", integration=None, apply=True))
    if code != 1 and code != 2 or "delete config/projects/bots.claude.json first" not in out.getvalue() or "frozen" in out.getvalue():
        bad.append("the uninstall of a live bots file says = %r (exit %s), want it to say 'delete config/projects/bots.claude.json first'" % (out.getvalue(), code))
    # Seen failing on Windows: "whether another checkout's session-start row is this one's = ValueError, want False": one spelling
    # of the row's words is `-P C:\...`, which is no path.
    for whose, root, wanted in (("another checkout's", os.path.join(TOY, "elsewhere"), False), ("this checkout's", lib.ROOT, True)):
        try:
            got = uninstall._session_start({"command": sys.executable, "args": ["-P", os.path.join(root, "bin", "plasma"), "session-start"]})
        except ValueError as e:
            got = type(e).__name__
        if got != wanted:
            bad.append("whether %s session-start row is this one's = %s, want %s" % (whose, got, wanted))
    return bad


def group_doctor():
    from plasma import cli  # here, not at the top: it reads config/plasma.json when it is imported, and home() writes that
    from plasma.adapters import claude, codex
    bad = []
    write(os.path.join(PROJECTS, "bots.claude.json"), bots_file())
    bots_folder("bot-a", "bot-b")
    code, out = run_sync("--apply")
    if code:
        return ["the sync before the doctor = exit %s, want 0 -- %s" % (code, out)]
    # The memory row names the files without a memory only once a project has one.
    app = os.path.join(PROJECTS, "app.claude.json")
    write(app, dict(load(app), memory={"backend": "hindsight", "url": "http://localhost:9", "bank": "toy"}))
    for name in (None, "bots"):
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
            cli.cmd_doctor(argparse.Namespace(project=name))
        lines = out.getvalue().splitlines()
        toy = [os.path.basename(TOY), lib.short(OTHER), sandbox.PLASMA, sandbox.PLASMA.replace(os.sep, "/"),
               rule(sandbox.PLASMA)[len("Edit("):-len("/**)")]]  # paths that may hold the word too, one in a rule's spelling
        named = [l for l in lines if l.startswith(("WARN", "FAIL")) and re.search(r"\bbots\b", re.sub("|".join(map(re.escape, toy)), "", l))]
        if len(lines) < 15:
            bad.append("plasma doctor %s = %d line(s), want 15 or more -- %s" % (name or "", len(lines), lines))
        if named:
            bad.append("lines of plasma doctor %s that warn about the bots file = %s, want none" % (name or "", named))
    with patched(sysutil, "WINDOWS", True):
        powershell = claude.deny_row("bots")
    for what, row, words in (("Codex's trust row", codex.trust_row("bots"), "NOT RUN, NOT ARMED"), ("the PowerShell row", powershell, "no folder of a project with a guard")):
        for got in row if isinstance(row, list) else [row]:
            if got.level != "SKIP" or words not in got.detail:
                bad.append("%s, asked for the bots file: %s = %s (%s), want SKIP, %s" % (what, got.name, got.level, got.detail, words))
    return bad


GROUPS = {"write": group_write, "session": group_session, "uninstall": group_uninstall, "doctor": group_doctor}


def main(argv):
    if [a for a in argv if a not in GROUPS]:
        sys.exit("usage: test_bots.py [%s]" % "] [".join(GROUPS))
    home()
    failed = 0
    for name in argv or GROUPS:
        bad = GROUPS[name]()
        failed += len(bad)
        for line in bad:
            print("FAIL %s" % line)
        print("%s: %s" % (name, "%d failure(s)" % len(bad) if bad else "OK"))
    sandbox.cleanup(failed=bool(failed))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
