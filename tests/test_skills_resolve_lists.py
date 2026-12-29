#!/usr/bin/env python3
"""skills.resolve_lists: the layering of a project's lists (extras, common, common plugins), pinned.

A refactor has no behaviour to see red, so the cases below were written for the moved code and each was checked against a
mutant of it (the commit message lists them, with the failure line each gave). That the layering did not change is
shown by a differential run of the old script's functions against resolve_lists over 154 inputs and the real config
(the review of the PR) and by tests/test_profiles.py (profiles.resolve). tests/test_sync_fixture.py does not prove it: it never calls the resolver."""
import copy
import json
import os
import shutil
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.realpath(__file__)))
import sandbox  # noqa: E402
from plasma import lib, skills  # noqa: E402

failures = []


def want(label, got, expected):
    if got != expected:
        failures.append("%s = %r, want %r" % (label, got, expected))


TABLE = {
    "extras": {"ex.claude.json": ["@web", "own"], "excl.claude.json": ["own"], "optx.claude.json": ["own"]},
    "common_skills": ["c1", "c2"],
    "common_plugins": ["p1"],
    "common_permissions": {"allow": ["Bash(a)", "Bash(b)"]},
    "common_env": {"K": "~/x", "OFF": "v"},
    "common_opt_out": {"opt.claude.json": ["c2", "p1", "OFF"], "optx.claude.json": ["c2", "OFF"]},
    "common_exclude": ["excl.claude.json"],
}
GROUPS = {"web": ["w1", "w2"]}  # the group folders of skills/ (skills.groups): what `@web` means
# A common_env value is written as config/plasma.json has it (heal 04, E2): `~` stays, lib.resolved reads it as this HOME's.
# Red on 2bce86c: "FAIL: trimmed env = {'K': '<HOME>/x', 'OFF': 'v'}, want {'K': '~/x', 'OFF': 'v'}" (and the same for opt-out env).
HOME_X = "~/x"


def run(fn, prof, sk=TABLE, **kw):
    before = copy.deepcopy(prof)
    out, notes = skills.resolve_lists(prof, sk, fn, table=GROUPS, **kw)
    want("%s: the input is not changed" % fn, prof, before)
    return out, notes


# a trimmed project: the common skills and permissions are unioned after its own, and env is added as written
out, notes = run("t.claude.json", {"skills_keep": ["mine"], "plugins_keep": ["q"]})
want("trimmed skills", out["skills_keep"], ["mine", "c1", "c2"])
want("trimmed plugins", out["plugins_keep"], ["q", "p1"])
want("trimmed perms", out["permissions"], {"allow": ["Bash(a)", "Bash(b)"]})
want("trimmed env", out["env"], {"K": HOME_X, "OFF": "v"})
want("trimmed notes", notes, ["skills +['c1', 'c2']", "perms +2", "env K", "env OFF", "plugins +['p1']"])

# a project that keeps every skill gets no name unioned into skills_keep
out, _ = run("star.claude.json", {"skills_keep": ["*"]})
want("star skills", out["skills_keep"], ["*"])

# plugins_keep without skills_keep: the common skills become its list
out, notes = run("np.claude.json", {"plugins_keep": ["q"]})
want("no skills_keep", out["skills_keep"], ["c1", "c2"])
want("no skills_keep note", notes[0], "skills_keep = ['c1', 'c2'] (plugins_keep without skills_keep)")
# ... less its opt-out, and none for an excluded project (asked directly: the resolver leaves that one before it asks). Seen failing with
# lib.common_skills_for ignoring the opt-out: "no skills_keep, opt-out = ['c1', 'c2'], want ['c1']"; ignoring the exclude:
# "common_skills_for, excluded = ['c1', 'c2'], want []".
out, _ = run("opt.claude.json", {"plugins_keep": ["q"]})
want("no skills_keep, opt-out", out["skills_keep"], ["c1"])
want("common_skills_for, excluded", lib.common_skills_for("excl.claude.json", TABLE), [])

# an opt-out is authoritative: removed from the project and not added
out, notes = run("opt.claude.json", {"skills_keep": ["mine", "c2"], "plugins_keep": ["p1"], "env": {"OFF": "old", "Z": "1"}})
want("opt-out skills", out["skills_keep"], ["mine", "c1"])
want("opt-out plugins", out["plugins_keep"], [])
want("opt-out env", out["env"], {"Z": "1", "K": HOME_X})
want("opt-out notes", notes, ["skills_keep -['c2'] (COMMON_OPT_OUT)", "skills +['c1']", "perms +2", "env K",
                              "env -OFF (COMMON_OPT_OUT)", "plugins_keep -['p1'] (COMMON_OPT_OUT)"])

# extras: a full replace in sorted order, a @SET expanded, the common skills folded in; a project in common_exclude gets
# neither the common skills nor the common permissions and env, but still the common plugins
out, notes = run("ex.claude.json", {"skills_keep": ["old"], "plugins_keep": []})
want("extras skills", out["skills_keep"], ["own", "w1", "w2", "c1", "c2"])
want("extras note", notes[0], "extras +['c1', 'c2', 'own', 'w1', 'w2'] -['old']")
out, notes = run("excl.claude.json", {"skills_keep": ["old"], "plugins_keep": []})
want("excluded skills", out["skills_keep"], ["own"])
want("excluded plugins (no exclude layer)", out["plugins_keep"], ["p1"])
want("excluded perms/env", ("permissions" in out, "env" in out), (False, False))

# extras=False (a profile of a project): the project's extras row is left out
out, _ = run("ex.claude.json", {"skills_keep": ["old"]}, extras=False)
want("no extras", out["skills_keep"], ["old", "c1", "c2"])

# a design-looking skill name is no layer: the file access of a plasma plugin comes from the plugin's file (plasma/plugins.py), not from
# a table of config/plasma.json, so a project keeping `design-taste` gets no permission from the resolver
out, notes = run("d.claude.json", {"skills_keep": ["design-taste"]})
want("no skill name brings permissions", out["permissions"]["allow"], ["Bash(a)", "Bash(b)"])
want("no skill name brings directories", "additionalDirectories" in out["permissions"], False)
want("no skill name brings notes", [n for n in notes if "design" in n], [])

# extras only reorders: the file already holds the names, in its own order, so nothing is rewritten and the order stays
held = ["w2", "own", "c2", "w1", "c1"]
out, notes = run("ex.claude.json", {"skills_keep": list(held)})
want("extras order kept", out["skills_keep"], held)
want("extras no-op note", [n for n in notes if n.startswith("extras")], [])

# the opt-out holds in the extras fold-in too: the file is already what the row and the common skills (less c2) give
out, notes = run("optx.claude.json", {"skills_keep": ["own", "c1"]})
want("extras opt-out skills", out["skills_keep"], ["own", "c1"])
want("extras opt-out notes", notes, ["perms +2", "env K"])

# no trimming, no skills_keep: a project with neither list gets neither, and plugins_keep: [] is no plugin trimming either
out, _ = run("u.claude.json", {})
want("untrimmed: no skills_keep", "skills_keep" in out, False)
want("untrimmed: no plugins_keep", "plugins_keep" in out, False)
out, _ = run("e.claude.json", {"plugins_keep": []})
want("empty plugins_keep: no skills_keep", "skills_keep" in out, False)

# a missing table is an empty table
out, notes = run("bare.claude.json", {"skills_keep": ["a"]}, sk={})
want("empty table", (out, notes), ({"skills_keep": ["a"]}, []))

# @SET: expansion, and an unknown set is an error that names the row
want("expand", skills.expand_extras({"f": ["@web", "x"]}, {"web": ["w1"]}), {"f": ["w1", "x"]})
try:
    skills.expand_extras({"f": ["@nope"]}, {})
    failures.append("an unknown @SET did not raise")
except ValueError as e:
    want("unknown set message", str(e), "config/plasma.json skill_keep.extras[f] names @nope, which is no group folder of skills/")

# a skill_keep of None (config/plasma.json without the table) is an empty table
try:
    want("skill_keep None", skills.resolve_lists({"skills_keep": ["a"]}, None, "x.claude.json"), ({"skills_keep": ["a"]}, []))
except Exception as e:  # noqa: BLE001
    failures.append("skill_keep None raised %s: %s" % (type(e).__name__, e))

# ---- skill_keep.common_fields and plugin_fields: what a project has whose file does not say it (layered) ----------------------------


def layer(prof, sk, fn="d.claude.json"):
    real = lib.settings
    lib.settings = lambda: {"skill_keep": copy.deepcopy(sk)}
    try:
        return skills.layered(prof, fn)
    finally:
        lib.settings = real


def cmd(*names):
    return [{"hooks": [{"type": "command", "command": n}]} for n in names]


def commands(out, event):
    return [h["command"] for g in out.get("hooks", {}).get(event, []) for h in g["hooks"]]


DEFAULTS = {
    "common_fields": {"_note": "x", "writes_tracked_files": False, "enableAllProjectMcpServers": True,
                      "env": {"A": "common", "B": "common", "_why": "n"}, "hooks": {"SessionStart": cmd("common")}},
    "plugin_fields": {"_note": "x", "rev": {"env": {"A": "plugin"}, "enableAllProjectMcpServers": False,
                                            "hooks": {"SessionStart": cmd("rev"), "Stop": cmd("stop")}},
                      "two": {"hooks": {"SessionStart": cmd("two", "rev")}}},
    "common_exclude": ["d.claude.json"],
}
keep = copy.deepcopy(DEFAULTS)
out = layer({"project": "d"}, keep)
want("default: a field the file lacks", out.get("writes_tracked_files"), False)
want("default: no note reaches a project", [k for k in [*out, *out.get("env", {})] if k.startswith("_") and k != "_skills_written"], [])
want("default: no plugin, no plugin_fields", (out.get("enableAllProjectMcpServers"), out.get("env"), sorted(out.get("hooks", {}))),
     (True, {"A": "common", "B": "common"}, ["SessionStart"]))
out = layer({"project": "d", "plugins": ["rev"]}, DEFAULTS)
want("plugin_fields before common_fields", (out.get("enableAllProjectMcpServers"), out.get("env")), (False, {"A": "plugin", "B": "common"}))
want("hooks of one event are joined, the plugin's first", (commands(out, "SessionStart"), sorted(out.get("hooks", {}))),
     (["rev", "common"], ["SessionStart", "Stop"]))
out.get("hooks", {}).get("Stop", []).append("changed")
out.get("env", {})["A"] = "changed"
want("default: the tables are not shared with a project", DEFAULTS, keep)
out = layer({"project": "d", "plugins": ["rev", "two"], "hooks": {"SessionStart": cmd("own") + cmd("common")}}, DEFAULTS)
want("the file's groups first, then each listed plugin's and the common ones, an equal group once",
     [[h["command"] for h in g["hooks"]] for g in out.get("hooks", {}).get("SessionStart", [])], [["own"], ["common"], ["rev"], ["two"]])
out = layer({"project": "d", "enableAllProjectMcpServers": True, "writes_tracked_files": True, "env": {"A": "own"}, "plugins": ["rev"]}, DEFAULTS)
want("the file's value stands, its key of an object wins", (out.get("enableAllProjectMcpServers"), out.get("writes_tracked_files"), out.get("env")),
     (True, True, {"A": "own", "B": "common"}))
out = layer({"project": "d", "plugins": ["rev", "two"], "hooks": {"SessionStart": []}}, DEFAULTS)
want("an empty list in the file turns the event off", sorted(out.get("hooks", {})), ["Stop"])
out = layer({"project": "d", "hooks": {"SessionStart": []}}, DEFAULTS)
want("nothing empty is left", "hooks" in out, False)
out = layer({"project": "d", "hooks": {"SessionStart": []}}, {"common_fields": {"writes_tracked_files": True}})
want("an empty event is not written once the default it turned off is gone", "hooks" in out, False)
out = layer({"project": "d", "hooks": {"SessionStart": []}}, {})
want("without the tables a file's empty event stays", out.get("hooks"), {"SessionStart": []})
want("a bots file takes nothing", layer({"type": "bots"}, DEFAULTS), {"type": "bots"})

# `[]` lists as common fields are what a file that says `[]` gets
LISTS = dict(TABLE, common_fields={"skills_keep": [], "plugins_keep": []})
want("default [] lists equal the file's []", layer({"project": "d"}, LISTS), layer({"project": "d", "skills_keep": [], "plugins_keep": []}, TABLE))
want("default [] lists: trimmed to the common ones", layer({"project": "d"}, LISTS).get("skills_keep"), ["c1", "c2"])

# the plugins of a shared file take plugin_fields too; a field the shared file sets is the team's, whole
top = tempfile.mkdtemp()
with open(os.path.join(top, "team.json"), "w", encoding="utf-8") as fh:
    json.dump({"plugins": ["rev"], "skills_keep": ["team-s"]}, fh)
team = {"project": "d", "project_path": top, "shared": "team.json"}
TEAM = {"common_fields": {"writes_tracked_files": True}, "plugin_fields": {"rev": {"enableAllProjectMcpServers": True, "skills_keep": ["rev-s"]}}}
out = layer(team, TEAM)
want("a team's plugin takes plugin_fields", out.get("enableAllProjectMcpServers"), True)
merged = lib.with_shared(out)[0]
want("a field the shared file sets stays the team's",
     (merged.get("skills_keep"), merged.get("writes_tracked_files"), merged.get("plugins")), (["team-s"], True, ["rev"]))
shutil.rmtree(top)

# a default of the wrong type is the fault of config/plasma.json
for label, sk, say in (
        ("a field", {"common_fields": {"writes_tracked_files": "yes"}}, "skill_keep.common_fields: writes_tracked_files is not a boolean"),
        ("a plugin's field", {"plugin_fields": {"rev": {"env": {"A": 1}}}}, "skill_keep.plugin_fields.rev: env is not a JSON object of strings"),
        ("the table", {"common_fields": []}, "skill_keep.common_fields is not a JSON object"),
        ("a plugin's table", {"plugin_fields": {"rev": []}}, "skill_keep.plugin_fields.rev is not a JSON object"),
        ("an object worktree_guard", {"common_fields": {"worktree_guard": {"on": True}}}, "skill_keep.common_fields: worktree_guard is not true or false"),
        ("an event that is no list of groups", {"common_fields": {"hooks": {"Stop": "x"}}}, "skill_keep.common_fields: hooks"),
        ("a marketplace name as a plugin", {"plugin_fields": {"rev@rev": {}}}, "skill_keep.plugin_fields: plugins entry 'rev@rev'"),
        ("a misspelt field", {"common_fields": {"writes_traked_files": False}}, "skill_keep.common_fields: writes_traked_files cannot be a default"),
) + tuple((f, {"plugin_fields": {"rev": {f: v}}}, "skill_keep.plugin_fields.rev: %s cannot be a default (allowed: writes_tracked_files, "
           "enableAllProjectMcpServers, mcpjson_approved, plugins_keep, skills_keep, env, hooks, worktree_guard)" % f)
          for f, v in (("type", "bots"), ("shared", "x.json"), ("project_path", "/x"), ("project", "x"), ("memory", {}), ("permissions", {}),
                       ("plugins", ["rev"]), ("profiles", {}), ("servers", []), ("frozen", True), ("command_guard", True),
                       ("production", {"branches": ["main"], "commands": []}))):
    try:
        layer({"project": "d"}, sk)
        failures.append("wrong default, %s: nothing said" % label)
    except SystemExit as e:
        want("wrong default, %s" % label, str(e.code).startswith("! config/plasma.json: " + say), True)

# ... said once by a sync, with nothing written for any project
world = sandbox.mkdtemp("plasma-defaults-")
engine, home = os.path.join(world, "plasma"), os.path.join(world, "home")
stack = sandbox.stack_of(home)
sandbox.copy_engine(engine)
sandbox.seed(engine, stack=stack)
cfg = os.path.join(stack, "config")
for f in os.listdir(os.path.join(cfg, "projects")):
    os.remove(os.path.join(cfg, "projects", f))
for name in ("one", "two"):
    os.makedirs(os.path.join(world, name))
    with open(os.path.join(cfg, "projects", name + ".claude.json"), "w", encoding="utf-8") as fh:
        json.dump({"project": name, "project_path": os.path.join(world, name), "env": {"A": name}}, fh)
with open(os.path.join(cfg, "plasma.json"), encoding="utf-8") as fh:
    doc = json.load(fh)
doc["integrations"] = {}
os.makedirs(os.path.join(home, ".plasma", "credentials"))
with open(os.path.join(home, ".plasma", "credentials", "secrets.json"), "w", encoding="utf-8") as fh:
    fh.write("{}")
sandbox.git(engine, "init", "-q")
sandbox.git(engine, "add", "-A")
sandbox.git(engine, "commit", "-q", "-m", "sandbox")


def sync(table):
    with open(os.path.join(cfg, "plasma.json"), "w", encoding="utf-8") as fh:
        json.dump(dict(doc, skill_keep=dict(doc.get("skill_keep") or {}, common_fields=table)), fh)
    return subprocess.run([sys.executable, os.path.join(engine, "bin", "plasma"), "sync", "--apply", "--all"], cwd=engine,
                          env=sandbox.bare_env(home, world), capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=300)


written = [os.path.join(world, n, ".claude", "settings.local.json") for n in ("one", "two")]
r = sync({"writes_tracked_files": "yes"})
want("sync, wrong default: exit 1", r.returncode, 1)
want("sync, wrong default: named once", (r.stdout + r.stderr).count("skill_keep.common_fields: writes_tracked_files is not a boolean"), 1)
want("sync, wrong default: no project written", [os.path.exists(p) for p in written], [False, False])
r = sync({"env": {"B": "from-default"}})  # the control: the same world with a good default is written
want("sync, good default: exit 0", r.returncode, 0)
got = []
for p in written:
    if os.path.exists(p):
        with open(p, encoding="utf-8") as fh:
            got.append(json.load(fh).get("env", {}).get("B"))
want("sync, good default: it reaches both projects", got, ["from-default", "from-default"])


def session_start(path):
    """The commands settings.local.json at `path` runs at SessionStart, or None when it has no such key."""
    with open(path, encoding="utf-8") as fh:
        hooks = json.load(fh).get("hooks", {})
    return [h["command"] for g in hooks["SessionStart"] for h in g["hooks"]] if "SessionStart" in hooks else None


# a default's hook that was written is taken out once the file turns its event off, and no empty event stays
HOOK = {"hooks": {"SessionStart": [{"hooks": [{"type": "command", "command": "toy-default-hook"}]}]}}
want("sync, a default hook: exit 0", sync(HOOK).returncode, 0)
want("sync, a default hook reaches both projects", [session_start(p) for p in written], [["toy-default-hook"], ["toy-default-hook"]])
with open(os.path.join(cfg, "projects", "one.claude.json"), "w", encoding="utf-8") as fh:
    json.dump({"project": "one", "project_path": os.path.join(world, "one"), "hooks": {"SessionStart": []}}, fh)
want("sync, the event off: exit 0", sync(HOOK).returncode, 0)
want("sync, the event off in one project only", [session_start(p) for p in written], [None, ["toy-default-hook"]])
sandbox.cleanup()

for f in failures:
    print("FAIL:", f)
print("%d failure(s)" % len(failures) if failures else "ok")
sys.exit(1 if failures else 0)
