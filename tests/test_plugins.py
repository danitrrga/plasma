#!/usr/bin/env python3
"""plasma plugins (plasma/plugins.py): a project lists `"plugins": ["toy"]`, and plasma reads the plugin's own
`plugins/toy/plasma-plugin.json` at every call of lib.projects(): its skills (kept on in a trimmed project that lists it), its
`scripts` (each a file of the plugin's folder: plasma writes `Bash(python3 <script>:*)` and `Bash(python <script>:*)` itself and
adds the folder to additionalDirectories) land in the project's lists, so the settings document, a profile session and every other
reader see the same ones. A file that lists a script it does not ship, or grants permissions any other way, or cannot be read, adds
nothing and the project still syncs. A group of `plugin_settings.<plugin>.shows` in the stack gives each of its projects `shows` in its
settings file, the group's main checkouts; a wrong member is one `!` line.

In-process, in a toy world: lib.ROOT and lib.PROJECTS point at a toy checkout, the toy HOME holds the skills `toy-skill` and
`other-skill`.

Seen failing on the code before the scripts reader (a plugin's `scripts` read by nothing, 9 checks red), the first ones:
  FAIL listing toy allows run.py -- None
  FAIL a permissions key is refused naming scripts -- None
  FAIL a three-script plugin gives exactly the six rules -- {}"""
import json
import os
import shutil
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.realpath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.dirname(os.path.realpath(__file__)))
import sandbox  # noqa: E402

TOY = sandbox.mkdtemp("plugins-test-")
HOME = os.path.join(TOY, "home")
os.makedirs(HOME)
sandbox.set_home(HOME)
for var in ("CLAUDE_PROJECT_DIR", "PLASMA_WRITE_LOG", "XDG_CONFIG_HOME"):
    os.environ.pop(var, None)
os.environ.update(sandbox.GIT_ENV)
from plasma import lib, owned, plugins, profiles, skills, system_doc  # noqa: E402

assert lib.HOME == HOME, "plasma/lib.py saw the real HOME"
sandbox.assert_toy_homes(lib, HOME)

def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)


CHECKOUT = os.path.join(TOY, "checkout")
os.makedirs(os.path.join(lib.STACK, "config", "projects"))
os.makedirs(os.path.join(lib.STACK, "config", "profile-defs"))
lib.ROOT = CHECKOUT
lib.PROJECTS = os.path.join(lib.STACK, "config", "projects")
lib.SETTINGS = os.path.join(lib.STACK, "config", "plasma.json")
write(lib.SETTINGS, json.dumps({"integrations": {}}))
lib.settings.cache_clear()
profiles.SKILLS_DIR = os.path.join(HOME, ".claude", "skills")
for name in ("toy-skill", "other-skill", "mine"):
    sandbox.make_skill(os.path.join(HOME, ".claude", "skills"), name)

failures = []


def check(label, ok, detail=""):
    if not ok:
        failures.append(label)
        print("FAIL", label, "--", str(detail)[:600])


def plugin_file(name, doc):
    write(os.path.join(lib.MACHINE, "plugins", name, "plasma-plugin.json"), doc if isinstance(doc, str) else json.dumps(doc))


def projects_of(**files):
    """lib.projects() over the project files `files` ({name: dict}); each gets a project_path of its own."""
    for fn in os.listdir(lib.PROJECTS):
        os.remove(os.path.join(lib.PROJECTS, fn))
    for name, prof in files.items():
        path = os.path.join(TOY, "proj-" + name)
        os.makedirs(os.path.join(path, ".claude"), exist_ok=True)
        write(os.path.join(lib.PROJECTS, name + ".claude.json"), json.dumps(dict({"project": name, "project_path": path}, **prof)))
    skipped = []
    out = lib.projects(skipped)
    return out, skipped


def document(prof):
    s = skills.settings_document(prof, {}, [])
    return s.doc if s else {}  # None: the project declares nothing, so no file


def pfolder(plugin):
    """A plugin's folder as the settings writer names it: `<PLUGIN>` is ~/.plasma/plugins/<plugin> in the home form (the machine folder is under HOME)."""
    return system_doc.home_form(plugins.folder(plugin))


def rule(plugin, tail):
    """The rule as the settings writer puts it, `<PLUGIN>` expanded."""
    return "Bash(python3 %s/%s:*)" % (pfolder(plugin), tail)


def rules(plugin, tail):
    return ["Bash(%s %s/%s:*)" % (py, pfolder(plugin), tail) for py in ("python3", "python")]


GOOD = {"skills": ["toy-skill"], "scripts": ["run.py"], "instructions": "Use the toy."}
plugin_file("toy", GOOD)
write(os.path.join(lib.MACHINE, "plugins", "toy", "run.py"), "print('toy')\n")
DIR = plugins.folder("toy")  # additionalDirectories hold the absolute folder, the rules the home form

# 1. a trimmed project that lists the plugin
out, skipped = projects_of(listing={"skills_keep": ["mine"], "plugins": ["toy"]}, other={"skills_keep": ["mine"]},
                           untrimmed={"plugins": ["toy"]})
check("no project skipped", skipped == [], skipped)
d = document(out["listing"])
check("listing toy keeps toy-skill", d.get("skillOverrides", {}).get("toy-skill") != "off", d.get("skillOverrides"))
check("listing toy still trims the others", d.get("skillOverrides", {}).get("other-skill") == "off", d.get("skillOverrides"))
check("listing toy allows run.py", rule("toy", "run.py") in d.get("permissions", {}).get("allow", []), d.get("permissions"))
check("the rule names the plugin's folder in the machine folder, in the home form", "~/.plasma/plugins/toy/run.py" in rule("toy", "run.py"), rule("toy", "run.py"))
check("listing toy adds its directory", DIR in d.get("permissions", {}).get("additionalDirectories", []), d.get("permissions"))
check("listing toy keeps the project's own skill", "mine" in out["listing"]["skills_keep"], out["listing"]["skills_keep"])

# 2. a trimmed project that does not list it
d = document(out["other"])
check("not listing toy: toy-skill off", d.get("skillOverrides", {}).get("toy-skill") == "off", d.get("skillOverrides"))
check("not listing toy: no rule", "permissions" not in d or rule("toy", "run.py") not in d["permissions"].get("allow", []), d)
check("not listing toy: no directory", "permissions" not in d or DIR not in d["permissions"].get("additionalDirectories", []), d)

# 3. an untrimmed project that lists it: the rule, and no skillOverrides (adding its skills would trim it)
d = document(out["untrimmed"])
check("untrimmed listing toy: no skillOverrides", "skillOverrides" not in d, d.get("skillOverrides"))
check("untrimmed listing toy: no skills_keep", "skills_keep" not in out["untrimmed"], out["untrimmed"].get("skills_keep"))
check("untrimmed listing toy allows run.py", rule("toy", "run.py") in d.get("permissions", {}).get("allow", []), d.get("permissions"))

# 4. the raw read a writer of config/projects uses has none of it
raw = lib.projects(raw=True)
check("raw read: the plugin's lines are not in the file's lists", "permissions" not in raw["listing"] and raw["listing"]["skills_keep"] == ["mine"],
      raw["listing"])

# 4b. a wrong name alone in the project's own list: the plugin's skill is no name the person wrote, so the switches are left alone. Seen failing:
# "FAIL a wrong name beside a plugin's skill switches nothing off -- {'mine': 'off', 'other-skill': 'off'}".
wrong, _ = projects_of(wrong={"skills_keep": ["@nope"], "plugins": ["toy"]})
check("a wrong name beside a plugin's skill switches nothing off", "skillOverrides" not in document(wrong["wrong"]), document(wrong["wrong"]).get("skillOverrides"))

# 5. a profile session of the project gets the plugin's lines, a project that does not list it gets none
write(os.path.join(lib.STACK, "config", "profile-defs", "alt.json"), json.dumps({"description": "alt"}))
PROFILES = {"default": "code", "offered": {"alt": {}}}
out, _ = projects_of(listing={"skills_keep": ["mine"], "plugins": ["toy"], "profiles": PROFILES},
                     other={"skills_keep": ["mine"], "profiles": PROFILES})
got = profiles.resolve("listing", out["listing"], "alt")
check("profile of a listing project keeps toy-skill", "toy-skill" in got["skills_keep"], got["skills_keep"])
check("profile of a listing project allows run.py", rule("toy", "run.py") in got["permissions"].get("allow", []), got["permissions"])
check("profile of a listing project has the directory", DIR in got["permissions"].get("additionalDirectories", []), got["permissions"])
got = profiles.resolve("other", out["other"], "alt")
check("profile of another project has none of it", "toy-skill" not in got["skills_keep"] and rule("toy", "run.py") not in got["permissions"].get("allow", []), got)

# 6. project_error: the field's type and one lowercase name
check("project_error: a list of names is fine", lib.project_error({"plugins": ["toy", "other-1"]}) is None, lib.project_error({"plugins": ["toy"]}))
check("project_error: a string is not a list", lib.project_error({"plugins": "toy"}) == "plugins is not a list of strings", lib.project_error({"plugins": "toy"}))
why = lib.project_error({"plugins": ["x@y"]})
check("plugins ['x@y'] refused naming plugins_keep", why is not None and "plugins_keep" in why and "x@y" in why, why)
for bad in ("../x", "x/y", "X", "", ".", "..", "a b"):
    why = lib.project_error({"plugins": [bad]})
    check("plugins [%r] refused as not one lowercase name" % bad, why is not None and "one lowercase name" in why and "plugins_keep" not in why, why)

check("plugins is a field of the shared file (14.1/T5)", "plugins" in lib.SHARED_FIELDS, lib.SHARED_FIELDS)

# 7. a plugin file that lists a script it does not ship, or grants anything else, adds nothing and the project still syncs
write(os.path.join(CHECKOUT, "outside.py"), "")
write(os.path.join(lib.MACHINE, "plugins", "evil", "real.py"), "")
os.makedirs(os.path.join(lib.MACHINE, "plugins", "evil", "sub"), exist_ok=True)
BAD = {
    "listing a script outside the plugin": {"scripts": ["../../outside.py"]},
    "listing a script with *": {"scripts": ["*.py"]},
    "listing a script with * after a folder": {"scripts": ["sub/*"]},
    "listing a script with ..": {"scripts": ["sub/../real.py"]},
    "listing an absolute script": {"scripts": [os.path.join(CHECKOUT, "outside.py").replace(os.sep, "/")]},
    "listing a script that is missing": {"scripts": ["gone.py"]},
    "listing a folder": {"scripts": ["sub"]},
    "listing a script with a rule's own characters": {"scripts": ["real.py:*) Bash(rm"]},
    "listing a script that is not a string": {"scripts": [1]},
    "whose scripts is not a list": {"scripts": "real.py"},
    "with a permissions key": {"permissions": {"allow": ["Bash(*)"]}},
    "whose file is not JSON": "{not json",
    "whose file is not an object": "[1]",
    "whose skills are not a list": {"skills": "toy-skill"},
    "naming a skill with a path": {"skills": ["../x"]},
}
for label, doc in BAD.items():
    plugin_file("evil", doc)
    out, skipped = projects_of(p={"skills_keep": ["mine"], "plugins": ["evil"]})
    check("%s: the project still syncs" % label, "p" in out and skipped == [], skipped)
    prof = out.get("p", {})
    perms = prof.get("permissions", {})
    check("a plugin %s adds nothing" % label,
          prof.get("skills_keep") == ["mine"] and not perms.get("allow") and not perms.get("additionalDirectories"), prof)
plugin_file("evil", {"permissions": {"allow": []}})
from plasma import plugins  # noqa: E402
why = plugins.load("evil")[1]
check("a permissions key is refused naming scripts", why is not None and "scripts" in why, why)

# a symlink inside the plugin that points outside it is not a script of the plugin
try:
    os.symlink(os.path.join(CHECKOUT, "outside.py"), os.path.join(lib.MACHINE, "plugins", "evil", "link.py"))
    plugin_file("evil", {"scripts": ["link.py"]})
    out, _ = projects_of(p={"skills_keep": ["mine"], "plugins": ["evil"]})
    check("a plugin listing a symlink to outside adds nothing", not out["p"].get("permissions"), out["p"])
except OSError:
    pass  # no symlinks on this machine

# one bad script drops the whole file: the good one beside it is not taken either
plugin_file("evil", {"skills": ["toy-skill"], "scripts": ["real.py", "gone.py"]})
out, _ = projects_of(p={"skills_keep": ["mine"], "plugins": ["evil"]})
check("one bad script: the good ones are not taken either", out["p"].get("skills_keep") == ["mine"] and "permissions" not in out["p"], out["p"])

# the design-shaped plugin: three scripts, exactly six rules and the folder
for rel in ("scripts/design.py", "taste/capture.py", "taste/app/server.py"):
    write(os.path.join(lib.MACHINE, "plugins", "shaped", rel), "")
plugin_file("shaped", {"scripts": ["scripts/design.py", "taste/capture.py", "taste/app/server.py"]})
out, _ = projects_of(p={"plugins": ["shaped"]})
want = [r for rel in ("scripts/design.py", "taste/capture.py", "taste/app/server.py") for r in rules("shaped", rel)]
perms = out["p"].get("permissions", {})
check("a three-script plugin gives exactly the six rules", sorted(perms.get("allow", [])) == sorted(want) and len(want) == 6, perms)
check("a three-script plugin gives its folder and nothing else", perms.get("additionalDirectories") == [plugins.folder("shaped")], perms)

# 7b. the plugins' folder is under HOME (the machine folder `~/.plasma`): the pointer paragraph shows the script in the home form
# (sync_system_doc.py writes `<PLUGIN>` as home_form of the plugin's folder), and Claude Code matches a Bash rule by the prefix of the
# typed command, so the rules carry that form, one rule per interpreter (the absolute form of a checkout's plugins/ is gone with it).
# Negative control: a rule written with the absolute folder would fail `no rule holds the absolute folder`.
out, _ = projects_of(p={"plugins": ["toy"]})
allow = document(out["p"]).get("permissions", {}).get("allow", [])
shown = system_doc.home_form(plugins.folder("toy").replace("\\", "/")) + "/run.py"
home_rules = ["Bash(%s %s:*)" % (py, shown) for py in ("python3", "python")]
check("the pointer's form of a plugin's script starts with ~/", shown.startswith("~/"), shown)
check("the rules hold the home form the pointer shows", all(r in allow for r in home_rules), (home_rules, allow))
check("no rule holds the absolute folder", not any(plugins.folder("toy").replace("\\", "/") in r.replace("\\", "/") for r in allow), allow)
check("two rules for one script", len(allow) == 2, allow)

# 8. a listed plugin with no folder adds nothing and raises nothing
out, skipped = projects_of(p={"skills_keep": ["mine"], "plugins": ["absent"]})
check("a plugin with no folder: the project syncs", "p" in out and skipped == [], skipped)
check("a plugin with no folder adds nothing", out["p"]["skills_keep"] == ["mine"] and "permissions" not in out["p"], out["p"])

# 9. the reader: the listing and one plugin's instructions (the system document reads them)
check("plugins.installed lists the plugins with a file", plugins.installed() == ["evil", "shaped", "toy"], plugins.installed())
spec, why = plugins.load("toy")
check("plugins.load gives the instructions line", spec is not None and why is None and spec["instructions"] == "Use the toy.", (spec, why))
spec, why = plugins.load("absent")
check("plugins.load of a missing folder says why", spec is None and why and "no folder" in why, (spec, why))
plugin_file("evil", "{not json")
spec, why = plugins.load("evil")
check("plugins.load of a broken file says why", spec is None and why and "not valid JSON" in why, (spec, why))

# 10. the doctor's `plugins` row: one row, PASS naming each listed plugin and its project count, FAIL naming what is wrong, SKIP when none is listed
from plasma import cli  # noqa: E402
ROWS = {r[0]: r[1] for r in cli.CHECKS}


def plugins_row(**files):
    projects_of(**files)
    fn = ROWS.get("plugins")
    return fn() if fn else None


plugin_file("toy", GOOD)
row = plugins_row(a={"plugins": ["toy"]}, b={"plugins": ["toy"]}, c={})
check("the doctor has a plugins row", row is not None, sorted(ROWS))
if row is not None:
    check("plugins row: PASS naming the plugin and its projects", row.level == "PASS" and "toy" in row.detail and "2 project" in row.detail, row)
    row = plugins_row(a={"plugins": ["absent"]})
    check("plugins row: FAIL naming a missing folder and `plasma plugin add`", row.level == "FAIL" and "absent" in row.detail
          and "plasma plugin add" in row.detail, row)
    # #492: a plugin that is only a local folder on the first machine: the message says so and gives both next steps.
    # Seen failing before the fix: the row said only "no plugin of that name here" with no word on a local-only folder or on pushing it.
    check("plugins row: FAIL tells the local-only story and both next steps", all(t in row.detail for t in (
          "only as a local folder", "cannot fetch", "push it to a GitHub repo", "plasma plugin add OWNER/REPO", "plasma plugin add absent --edit PATH")), row)
    plugin_file("evil", "{not json")
    row = plugins_row(a={"plugins": ["toy", "evil"]})
    check("plugins row: FAIL naming the reason a plugin file is refused", row.level == "FAIL" and "evil" in row.detail and "not valid JSON" in row.detail, row)
    row = plugins_row(a={}, b={"skills_keep": ["mine"]})
    check("plugins row: SKIP, NOT RUN, NOT ARMED, when no project lists a plugin", row.level == "SKIP" and row.detail.startswith("NOT RUN, NOT ARMED"), row)

# 10a. `busy`: the command that says which runs are open, asked in every project here that lists the plugin.
# Seen failing before the key: "FAIL a plugin's `busy` is read -- plugins/asked/plasma-plugin.json: unknown manifest key busy (the keys are ...)".
for bad in (["../x.py"], ["/x.py"], ["a b"], "busy.py", [1]):
    plugin_file("asked", {"busy": bad})
    why = plugins.load("asked")[1]
    check("busy %r is refused" % (bad,), why is not None and "busy is not a command whose first word is a relative path in the plugin" in why, why)
write(os.path.join(lib.MACHINE, "plugins", "asked", "busy.py"), """import os, sys
here = os.path.basename(os.getcwd())
if here in ("proj-running", "proj-frozen"):
    sys.stdout.buffer.write(b"run 1 " + sys.argv[1].encode() + b"\\n\\nrun caf\\xe9\\n")
elif here == "proj-broken":
    sys.exit("usage: busy.py\\nbusy.py: no answer today")
elif here == "proj-mute":
    sys.exit(3)
""")
plugin_file("asked", {"busy": ["busy.py", "--open"]})
plugin_file("gone", {"busy": ["gone.py"]})
plugin_file("evil", "{not json")
spec, why = plugins.load("asked")
check("a plugin's `busy` is read", spec is not None and spec["busy"] == ["busy.py", "--open"], why)
projects_of(running={"plugins": ["toy", "asked"]}, frozen={"plugins": ["asked"], "frozen": True}, idle={"plugins": ["asked", "toy", "evil"]},
            broken={"plugins": ["asked"]}, mute={"plugins": ["asked"]}, hung={"plugins": ["asked"]}, lacking={"plugins": ["gone"]},
            away={"plugins": ["asked"], "project_path": os.path.join(TOY, "not-here"), "shared": "team.json"}, unlisted={}, torn={},
            team={"plugins": ["asked"], "shared": "team.json"})
write(os.path.join(lib.PROJECTS, "torn.claude.json"), "{")
write(os.path.join(TOY, "proj-team", "team.json"), "{")
real_run = plugins.subprocess.run


def hang(argv, **kw):
    if os.path.basename(kw.get("cwd") or "") == "proj-hung":
        raise plugins.subprocess.TimeoutExpired("busy.py", kw["timeout"])
    return real_run(argv, **kw)


plugins.subprocess.run = hang
try:
    running, unanswered, not_asked = plugins.busy()
finally:
    plugins.subprocess.run = real_run
check("busy: each line is an open run, in a frozen project too", running == [(p, "asked", line) for p in ("frozen", "running") for line in ("run 1 --open", "run caf\ufffd")], running)
said = {project: (plugin, why) for project, plugin, why in unanswered}
check("busy: no answer is an error, a program that is not there, 30 s or a project that cannot be read, and nothing else",
      sorted(said) == ["broken", "hung", "lacking", "mute", "team", "torn"], unanswered)
# Seen failing while a project that cannot be read was left out: "FAIL busy: a project whose file or shared file cannot be read, with the file -- {'broken': ...}".
check("busy: a project whose file or shared file cannot be read, with the file", [(n, said.get(n, (0, ""))[0], [w for w in words if w not in said.get(n, (0, ""))[1]])
      for n, words in (("torn", ["/torn.claude.json"]), ("team", ["/team.claude.json", "shared file team.json"]))]
      == [("torn", None, []), ("team", None, [])], said)
check("busy: the command's own last line", said.get("broken") == ("asked", "busy.py: no answer today"), said)
check("busy: a failure without a word gives its exit code", said.get("mute") == ("asked", "exit 3"), said)
check("busy: 30 seconds without an answer", "timed out after 30 seconds" in said.get("hung", ("", ""))[1], said)
check("busy: a program that is not there", said.get("lacking", ("", ""))[0] == "gone" and "gone.py is not there" in said["lacking"][1], said)
check("busy: a plugin without the key, or that cannot be read, is named once", [n for n, _ in not_asked] == ["evil", "toy"]
      and "not valid JSON" in not_asked[0][1] and "busy" in not_asked[1][1], not_asked)
for name in ("asked", "gone"):
    shutil.rmtree(os.path.join(lib.MACHINE, "plugins", name))

# 10b. the generator itself (plasma sync) applies a listed plugin: its rules, its directory, its skill kept in a trimmed project.
# Seen failing before the fix: FAIL plasma sync writes the plugin's run.py rules -- None (plasma/sync.py's own reader skipped lib._with_plugins).
import contextlib  # noqa: E402
import io  # noqa: E402
from plasma import sync  # noqa: E402
os.makedirs(os.path.join(lib.MACHINE, "credentials"), exist_ok=True)
write(os.path.join(lib.MACHINE, "credentials", "secrets.json"), "{}")
write(os.path.join(lib.STACK, "config", "mcp-registry.json"), '{"servers": {}}')
sync.CFG = os.path.join(lib.STACK, "config")
sandbox.git(CHECKOUT, "init", "-q")
lib.may_write = lambda: (True, "")
projects_of(listing={"skills_keep": ["mine"], "plugins": ["toy"], "servers": []})
real_context = lib.context
lib.context = lambda argv: lib.Ctx(True, {"listing"}, False)
try:
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        code = sync.agent_config(["--apply"])
finally:
    lib.context = real_context
written = lib.read_json(os.path.join(TOY, "proj-listing", ".claude", "settings.local.json")) or {}
perm = written.get("permissions", {})
check("plasma sync exits 0 over a plugin project", code == 0, (code, buf.getvalue()))
check("plasma sync writes the plugin's run.py rules", all(r in perm.get("allow", []) for r in rules("toy", "run.py")), perm)
check("plasma sync writes the plugin's directory", DIR in perm.get("additionalDirectories", []), perm)
check("plasma sync keeps the plugin's skill on in a trimmed project", written.get("skillOverrides", {}).get("toy-skill") != "off", written.get("skillOverrides"))

# 11. relink_skills.py links each installed plugin's skills into ~/.claude/skills beside skills/'s own, skills/ winning a name both hold
import re  # noqa: E402
import subprocess  # noqa: E402
RELINK = os.path.join("scripts", "sync", "relink_skills.py")
RW = os.path.join(TOY, "rw")
RW_ROOT, RW_HOME, RW_TMP = (os.path.join(RW, d) for d in ("plasma", "home", "tmp"))
for d in (RW_HOME, RW_TMP):
    os.makedirs(d)
RW_STACK, RW_MACHINE = sandbox.stack_of(RW_HOME), os.path.join(RW_HOME, ".plasma")  # the toy HOME's stack and machine folder
sandbox.mini_root(RW_ROOT, RELINK, stack=RW_STACK)
write(os.path.join(RW_STACK, "config", "plasma.json"), json.dumps({"integrations": {}}))
for n in ("mine", "clash"):
    sandbox.make_skill(os.path.join(RW_STACK, "skills"), n)
for n in ("toy-skill", "clash"):
    sandbox.make_skill(os.path.join(RW_MACHINE, "plugins", "toy", "skills"), n)
write(os.path.join(RW_MACHINE, "plugins", "toy", "plasma-plugin.json"), json.dumps({"skills": ["toy-skill", "clash"]}))
MIRROR = os.path.join(RW_HOME, ".claude", "skills")


def relink(*args):
    r = subprocess.run([sys.executable, os.path.join(RW_ROOT, RELINK)] + list(args), cwd=RW_ROOT, capture_output=True, text=True, timeout=60,
                       env=sandbox.bare_env(RW_HOME, RW_TMP))
    return r.returncode, r.stdout + r.stderr


def points_to(name, base, *parts):
    link = os.path.join(MIRROR, name)
    return os.path.islink(link) and os.path.realpath(link) == os.path.realpath(os.path.join(base, *parts))


rc, out = relink()
check("relink dry-run: exit 0 and nothing linked", rc == 0 and not os.path.lexists(os.path.join(MIRROR, "toy-skill")), (rc, out))
rc, out = relink("--apply")
check("toy-skill linked", points_to("toy-skill", RW_MACHINE, "plugins", "toy", "skills", "toy-skill"), (rc, out, os.path.lexists(os.path.join(MIRROR, "toy-skill"))))
check("a skill of skills/ keeps its link over a plugin's of the same name", points_to("clash", RW_STACK, "skills", "clash"), out)
check("one line names both holders of a clashing name", sum("clash" in l and "toy" in l and "skills/" in l for l in out.splitlines()) == 1, out)
before = sorted((n, os.readlink(os.path.join(MIRROR, n))) for n in os.listdir(MIRROR))
rc, out = relink("--apply")
check("a second run changes nothing", rc == 0 and not re.search(r"\d+ linked", out) and before == sorted((n, os.readlink(os.path.join(MIRROR, n))) for n in os.listdir(MIRROR)), (rc, out))
# A plugin that Claude Code loads shows its own skills there: none is linked flat, also while its plasma-plugin.json is refused.
# Seen failing: "FAIL a Claude Code plugin whose file is refused: its skill is not linked flat -- (0, 'relink_skills: 2 skills | 1 linked, 0 pruned...".
LOADED = os.path.join(RW_MACHINE, "plugins", "loaded")
sandbox.make_skill(os.path.join(LOADED, "skills"), "loaded-skill")
sandbox.make_skill(LOADED, "not-a-skill-link")
write(os.path.join(LOADED, ".claude-plugin", "marketplace.json"), json.dumps({"name": "loaded", "plugins": [{"name": "loaded", "source": "./"}]}))
for label, text in (("", json.dumps({"harness": ["claude"]})), (" whose file is refused", "{")):
    write(os.path.join(LOADED, "plasma-plugin.json"), text)
    rc, out = relink("--apply")
    check("a Claude Code plugin%s: its skill is not linked flat" % label, rc == 0 and not os.path.lexists(os.path.join(MIRROR, "loaded-skill")), (rc, out))
    # A link made when the plugin was not loaded by Claude Code goes; the person's own link to another folder of the plugin stays.
    # Seen failing: "FAIL a Claude Code plugin: the flat link of an earlier run is taken out -- (0, '')".
    lib.symlink(os.path.join(LOADED, "skills", "loaded-skill"), os.path.join(MIRROR, "loaded-skill"))
    if not os.path.lexists(os.path.join(MIRROR, "not-a-skill-link")):
        lib.symlink(os.path.join(LOADED, "not-a-skill-link"), os.path.join(MIRROR, "not-a-skill-link"))
    dry = relink()
    check("a Claude Code plugin%s: a dry-run counts the old flat link and leaves it" % label, "1 would be pruned" in dry[1] and os.path.lexists(os.path.join(MIRROR, "loaded-skill")), dry)
    rc, out = relink("--apply")
    check("a Claude Code plugin%s: the flat link of an earlier run is taken out" % label, rc == 0 and not os.path.lexists(os.path.join(MIRROR, "loaded-skill")), (rc, out))
    check("a Claude Code plugin%s: a link to another folder of it stays" % label, os.path.lexists(os.path.join(MIRROR, "not-a-skill-link")), out)
shutil.rmtree(LOADED)
shutil.rmtree(os.path.join(RW_MACHINE, "plugins", "toy"))
rc, out = relink("--apply")
check("after the plugin folder is gone no dangling link is left", rc == 0 and not os.path.lexists(os.path.join(MIRROR, "toy-skill")), (rc, out))
check("after the plugin folder is gone skills/ keeps its links", points_to("clash", RW_STACK, "skills", "clash") and points_to("mine", RW_STACK, "skills", "mine"), out)

# 12. 14.1/T5: the manifest keys `harness`, `permissions_file`, `ignore`, `settings`, `setup`, `guide`, followed for any plugin name.
# Seen failing before the keys existed (today's plugins.load refuses nothing it does not know and writes nothing of them):
#   FAIL a plugin with harness, a permissions file, settings, setup and guide loads -- (None, 'unknown manifest key harness')
write(os.path.join(lib.MACHINE, "plugins", "rich", "perms.json"), json.dumps(
    {"schema": 1, "allow": [{"rule": "Bash(rich-tool run:*)", "roles": ["executor"]},
                            {"rule": "Bash(python3 <PLUGIN:design>/tool.py:*)", "roles": ["executor"]}]}))
RICH = {"harness": ["claude"], "permissions_file": "perms.json", "ignore": True, "settings": True, "setup": ["rich-tool init <PROJECT>", "python3 <PLUGIN:design>/setup.py <PROJECT>"],
        "guide": "GUIDE.md", "instructions": "Rich at <PLUGIN>, design at <PLUGIN:design>/x."}
plugin_file("rich", RICH)
spec, why = plugins.load("rich")
check("a plugin with harness, a permissions file, settings, setup and guide loads", spec is not None, why)
if spec:
    check("the permissions file's rule is allowed", "Bash(rich-tool run:*)" in spec["allow"], spec["allow"])
    check("harness, ignore, settings, setup and guide are read", (spec["harness"], spec["ignore"], spec["settings"], spec["setup"], spec["guide"])
          == (["claude"], True, True, ["rich-tool init <PROJECT>", "python3 %s/setup.py <PROJECT>" % lib.portable(plugins.folder("design"))], "GUIDE.md"), spec)
# 12b. <PLUGIN:other> is the machine folder of the other plugin (~/.plasma/plugins/<other>), in the setup, the permission rules and the paragraph.
# Red (seen, before the fix): the setup command was `python3 <ROOT>/plugins/design/setup.py demo` and the rule `Bash(python3 <ROOT>/plugins/design/tool.py:*)`,
# a folder of the engine checkout that no plugin lives in any more.
design = system_doc.home_form(plugins.folder("design"))
# A rule names the folder as the agent types it, not the one behind a link (an `--edit` plugin, a pin's unpacked folder), which lib.portable
# follows when it lies under HOME. Red on the base: "FAIL <PLUGIN:design> in a permission rule is design's machine folder, a link or not --
# ['Bash(rich-tool run:*)', 'Bash(python3 ~/design-real/tool.py:*)']".
os.makedirs(os.path.join(HOME, "design-real"))
sandbox.link_dir(os.path.join(HOME, "design-real"), plugins.folder("design"))
spec = plugins.load("rich")[0]
if spec:
    check("<PLUGIN:design> in a setup command is design's machine folder",
          plugins.setup_commands("rich", "demo")[1] == "python3 %s/setup.py demo" % lib.portable(plugins.folder("design")), plugins.setup_commands("rich", "demo"))
    allow = document(projects_of(p={"plugins": ["rich"]})[0]["p"]).get("permissions", {}).get("allow", [])
    check("<PLUGIN:design> in a permission rule is design's machine folder, a link or not", "Bash(python3 %s/tool.py:*)" % design in allow, allow)
    check("<PLUGIN:design> in the instructions paragraph is design's machine folder",
          "%s/x" % design in plugins.cross(spec["instructions"], lambda n: system_doc.home_form(plugins.folder(n))), spec["instructions"])
check("no <ROOT>/plugins path is left for another plugin", spec is not None and not any("<ROOT>/plugins/design" in x for x in spec["allow"] + spec["setup"]), spec)
os.rmdir(plugins.folder("design")) if sys.platform == "win32" else os.unlink(plugins.folder("design"))
for label, doc in {"an unknown key": {"harnes": []}, "a harness that is not a list": {"harness": "claude"}, "an unknown harness": {"harness": ["vim"]},
                   "a permissions file that is too broad": {"permissions_file": "broad.json"}, "a permissions file that is missing": {"permissions_file": "nope.json"},
                   "setup that is not a list": {"setup": "x"}}.items():
    write(os.path.join(lib.MACHINE, "plugins", "rich", "broad.json"), json.dumps({"schema": 1, "allow": [{"rule": "Bash(python3:*)", "roles": ["x"]}]}))
    plugin_file("rich", doc)
    check("%s refuses the file" % label, plugins.load("rich")[0] is None, plugins.load("rich"))
# A permissions file of the wrong shape refuses that plugin by name, and lib.projects() goes on. Red on the base: "FAIL a permissions file
# with a number for allow: refused by name, no traceback -- TypeError: 'int' object is not iterable" and "... -- TypeError: unhashable type: 'dict'".
for label, text in (("a number for allow", {"schema": 1, "allow": 5}), ("a table for a role", {"schema": 1, "allow": [{"rule": "Bash(x run:*)", "roles": [{}]}]})):
    write(os.path.join(lib.MACHINE, "plugins", "rich", "broad.json"), json.dumps(text))
    plugin_file("rich", {"permissions_file": "broad.json"})
    try:
        projects_of(p={"plugins": ["rich"]})
        said = plugins.load("rich")[1]
    except TypeError as e:
        said = "TypeError: %s" % e
    check("a permissions file with %s: refused by name, no traceback" % label, (said or "").startswith("plugins/rich/plasma-plugin.json: the permissions file broad.json: "), said)
plugin_file("rich", RICH)

# a shared file's `plugins` switches on only installed plugins; a listed missing one is a doctor FAIL naming `plasma plugin add`
write(os.path.join(TOY, "proj-shr", "team.json"), json.dumps({"plugins": ["toy", "gone"]}))
out, skipped = projects_of(shr={"shared": "team.json", "skills_keep": ["mine"]})
check("a shared file listing plugins: the project is read", "shr" in out and skipped == [], skipped)
check("a shared `plugins` switches on the installed plugin", rule("toy", "run.py") in out.get("shr", {}).get("permissions", {}).get("allow", []), out.get("shr"))
check("a shared `plugins` naming a missing plugin adds nothing and installs nothing", not os.path.exists(os.path.join(lib.MACHINE, "plugins", "gone")), None)
row = plugins_row(shr={"shared": "team.json"})
check("plugins row: FAIL for a shared plugin that is missing, naming `plasma plugin add`", row.level == "FAIL" and "gone" in row.detail and "plasma plugin add" in row.detail, row)

# a member's own `plugins` stay when the shared file sets `plugins` too (the one field that adds up).
# Seen failing: "FAIL a member's own plugin survives a shared file that lists plugins" (the rule of `rich` was missing: skills.layered
# dropped the member's `plugins`; the project came out with plugins ['toy'] only).
write(os.path.join(TOY, "proj-both", "team.json"), json.dumps({"plugins": ["toy"]}))
out, skipped = projects_of(both={"shared": "team.json", "plugins": ["rich"]})
check("a member's own plugin survives a shared file that lists plugins",
      out.get("both", {}).get("plugins") == ["rich", "toy"] and "Bash(rich-tool run:*)" in out.get("both", {}).get("permissions", {}).get("allow", []), (out.get("both"), skipped))

# a shared file whose `plugins` holds a non-string is skipped with a reason, never a crash.
# Seen failing: "TypeError: unhashable type: 'dict'" out of lib.projects() (lib.with_shared put the items in dict.fromkeys unchecked).
write(os.path.join(TOY, "proj-bad", "team.json"), json.dumps({"plugins": [{"bad": 1}]}))
try:
    out, skipped = projects_of(bad={"shared": "team.json", "plugins": ["rich"]})
    crashed = None
except TypeError as e:
    out, skipped, crashed = {}, [], e
check("a shared file with a non-string in `plugins` is skipped with a reason, not a crash",
      crashed is None and "bad" not in out and len(skipped) == 1 and "plugins" in skipped[0][1], (crashed, skipped))

# the settings file, the permissions and the ignore block of a plugin that asks for them, through plasma sync
write(os.path.join(lib.STACK, "config", "plasma.json"), json.dumps({"integrations": {}, "plugin_settings": {"rich": {"rounds": 7, "models": {"planner": {"small": "opus"}}}}}))
lib.settings.cache_clear()
projects_of(rp={"skills_keep": ["mine"], "plugins": ["rich"], "plugins_keep": [], "servers": [], "checks": ["make test"]})
sandbox.git(os.path.join(TOY, "proj-rp"), "init", "-q", "-b", "trunk")
lib.context = lambda argv: lib.Ctx(True, {"rp"}, False)
try:
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        code = sync.agent_config(["--apply"])
finally:
    lib.context = real_context
doc = lib.read_json(os.path.join(TOY, "proj-rp", ".claude", "rich.json")) or {}
check("plasma sync writes the plugin's settings file from the fixed context", doc.get("project", {}).get("name") == "rp" and doc.get("project", {}).get("checks") == ["make test"]
      and doc.get("project", {}).get("default_branch") == "trunk" and doc.get("rounds") == 7
      and doc.get("models") == {"planner": {"small": "opus"}}, (code, doc, buf.getvalue()[-500:]))
written = lib.read_json(os.path.join(TOY, "proj-rp", ".claude", "settings.local.json")) or {}
check("plasma sync writes the permissions file's rule", "Bash(rich-tool run:*)" in written.get("permissions", {}).get("allow", []), written.get("permissions"))
check("plasma sync writes the ignore block naming the settings file", ".claude/rich.json" in (lib.read_text(os.path.join(TOY, "proj-rp", ".gitignore")) or ""), buf.getvalue()[-500:])
check("setup commands carry the project's name", plugins.setup_commands("rich", "rp")[0] == "rich-tool init rp", plugins.setup_commands("rich", "rp"))

# The default branch is the ref's whole name less its prefix: git's short name is longer beside a tag of the checkout's branch, or a local
# branch `origin/main`. Red on the base: "FAIL the checkout's own branch beside a tag of its name -- heads/trunk" and "FAIL origin/HEAD's
# branch beside a local branch of its short name -- origin/main".
amb = os.path.join(TOY, "ambiguous")
os.makedirs(amb)
for args in (("init", "-q", "-b", "trunk"), ("commit", "-q", "--allow-empty", "-m", "init"), ("tag", "trunk")):
    sandbox.git(amb, *args)
check("the checkout's own branch beside a tag of its name", plugins._default_branch(amb) == "trunk", plugins._default_branch(amb))
for args in (("update-ref", "refs/remotes/origin/main", "HEAD"), ("symbolic-ref", "refs/remotes/origin/HEAD", "refs/remotes/origin/main"),
             ("branch", "origin/main", "refs/heads/trunk")):
    sandbox.git(amb, *args)
check("origin/HEAD's branch beside a local branch of its short name", plugins._default_branch(amb) == "main", plugins._default_branch(amb))

# A link inside the project that leads out of it: the settings file is not written there, no ignore block is made for it, and the line says
# where it resolves to. Seen failing when only the file itself was looked at:
# "FAIL the folder leads out of the project: the plugin's line says where --    plugin rich -> .../proj-outfolder/.claude/rich.json (updated)".
def write_rich(name, prepare):
    """The lines of plugins.write --apply for a toy project `name` (a git repository) whose folder prepare(path) has set up; (lines, path)."""
    prof = projects_of(**{name: {"skills_keep": ["mine"], "plugins": ["rich"], "plugins_keep": []}})[0][name]
    path = prof["project_path"]
    sandbox.git(path, "init", "-q", "-b", "trunk")
    prof["project_path"] = prepare(path) or path
    return "\n".join(plugins.write(lib.Ctx(True, {name}, False), name, prof)), path


for what in ("the folder", "the file"):
    if what == "the file" and not sandbox._sysutil().can_symlink():
        print("NOT RUN, NOT ARMED: a plugin's settings file itself as a link (this system refuses symbolic links)")
        continue
    other = os.path.join(TOY, "other-" + what[4:], "rich.json")
    write(other, "mine\n")

    def prepare(path):
        if what == "the folder":
            os.rmdir(os.path.join(path, ".claude"))
            sandbox.link_dir(os.path.dirname(other), os.path.join(path, ".claude"))
        else:
            sandbox.link(other, os.path.join(path, ".claude", "rich.json"))
    lines, path = write_rich("out" + what[4:], prepare)
    check("%s leads out of the project: the plugin's line says where" % what,
          "NOT written: it resolves to %s" % lib.short(os.path.realpath(other)) in lines, lines)
    check("%s leads out of the project: the plugin's file there is as it was" % what, lib.read_text(other) == "mine\n", lib.read_text(other))
    check("%s leads out of the project: no ignore block is written" % what, not os.path.exists(os.path.join(path, ".gitignore")), lines)


def behind_link(path):
    sandbox.link_dir(path, path + "-link")
    return path + "-link"


def inner_link(path):
    os.rename(os.path.join(path, ".claude"), os.path.join(path, "conf"))
    sandbox.link_dir(os.path.join(path, "conf"), os.path.join(path, ".claude"))


for label, prepare in (("a project behind a link", behind_link), ("a .claude that links inside the project", inner_link)):
    lines, path = write_rich(prepare.__name__, prepare)
    check("%s gets the plugin's settings file (control)" % label, (lib.read_json(os.path.join(path, ".claude", "rich.json")) or {}).get("rounds") == 7, lines)

# The settings file of a plugin the project no longer lists, behind a `.claude` that has become a link out of the project: it may be another
# project's by now, so it stays, one line says so, and its claim stays for the run that finds the folder back in the project (or for `plasma uninstall`).
# Red before: "FAIL .claude leads out of the project: an unlisted plugin's file stays --    plugin -> .../proj-unlist/.claude/rich.json (removed)".
def unlisted(prof, name):
    """The lines about rich.json of plugins.write --apply for the project once it lists no plugin."""
    return [l for l in plugins.write(lib.Ctx(True, {name}, False), name, dict(prof, plugins=[])) if "rich.json" in l]


prof = projects_of(unlist={"skills_keep": ["mine"], "plugins": ["rich"], "plugins_keep": []})[0]["unlist"]
folder, away = os.path.join(prof["project_path"], ".claude"), os.path.join(TOY, "away")
file = os.path.join(folder, "rich.json")
sandbox.git(prof["project_path"], "init", "-q", "-b", "trunk")
plugins.write(lib.Ctx(True, {"unlist"}, False), "unlist", prof)
check("the plugin's settings file is written and claimed (setup)", os.path.exists(file) and file in owned.load()[0], owned.load()[0])
os.rename(folder, away)
sandbox.link_dir(away, folder)
lines = unlisted(prof, "unlist")
check(".claude leads out of the project: an unlisted plugin's file stays", os.path.exists(os.path.join(away, "rich.json")), "\n".join(lines))
check(".claude leads out of the project: one line says where the file is",
      len(lines) == 1 and "left in place: it resolves to %s" % lib.short(os.path.realpath(file)) in lines[0], lines)
check(".claude leads out of the project: the claim stays", file in owned.load()[0], owned.load()[0])
os.rmdir(folder) if sys.platform == "win32" else os.unlink(folder)
os.rename(away, folder)
lines = unlisted(prof, "unlist")
check("the folder is back in the project: the file and its claim go (control)",
      not os.path.exists(file) and file not in owned.load()[0] and len(lines) == 1 and "(removed)" in lines[0], lines)

# a project's own `plugin_settings` lies over the stack's table, for that project alone, through plasma sync
# Seen failing before the field was read:
#   FAIL a project's plugin_settings changes the one value it names, at every depth -- 'models': {'planner': {'small': 'opus', 'big': 'opus'}, ...
#   FAIL plugin_settings of the wrong shape (a plugin's value that is a string): the project is skipped with the reason -- []
def rich_files(**extra):
    """{project: the bytes of its .claude/rich.json} after one `plasma sync --apply` of the projects `extra` ({name: its fields beside the common ones})."""
    projects_of(**{n: dict({"skills_keep": ["mine"], "plugins": ["rich"], "plugins_keep": [], "servers": []}, **f) for n, f in extra.items()})
    files = {n: os.path.join(TOY, "proj-" + n, ".claude", "rich.json") for n in extra}
    for f in files.values():  # a file of an earlier run is never read as this one's
        if os.path.exists(f):
            os.remove(f)
    lib.context = lambda argv: lib.Ctx(True, set(extra), False)
    try:
        with contextlib.redirect_stdout(io.StringIO()) as buf:
            sync.agent_config(["--apply"])
    finally:
        lib.context = real_context
    # Not its exit code, always 1 here: `rich` has no marketplace.json on purpose, so the sync warns and never calls `claude`, installed or not.
    check("plasma sync of %s writes each settings file" % ", ".join(extra), all(map(os.path.exists, files.values())), buf.getvalue()[-400:])
    rich_files.said = buf.getvalue()
    return {n: open(f, "rb").read() if os.path.exists(f) else b"{}" for n, f in files.items()}


write(lib.SETTINGS, json.dumps({"integrations": {}, "plugin_settings": {"rich": {
    "rounds": 7, "models": {"planner": {"small": "opus", "big": "opus"}, "runner": {"small": "sonnet"}},
    "limits": {"on": False, "default_cap": {"supervised": 5, "unattended": 4}}}}}))
lib.settings.cache_clear()
OVER = {"rich": {"models": {"planner": {"small": "haiku"}}, "limits": {"default_cap": {"supervised": 2}}}}
alone = rich_files(plain={})["plain"]
# `own` is written first, so an override that stayed in the stack's table would reach `plain`. Control: a merge in place, with lib.settings()
# handing out its cached dict and not a copy: "FAIL a project without plugin_settings gets the same bytes beside one that has it".
both = rich_files(own={"plugin_settings": OVER}, plain={})
doc = json.loads(both["own"])
check("a project's plugin_settings changes the one value it names, at every depth", doc.get("models") == {
    "planner": {"small": "haiku", "big": "opus"}, "runner": {"small": "sonnet"}} and doc.get("rounds") == 7
      and doc.get("limits") == {"on": False, "default_cap": {"supervised": 2, "unattended": 4}}, doc)
check("a project without plugin_settings gets the same bytes beside one that has it", len(alone) > 2 and both["plain"] == alone, both["plain"])
# `agents` (which agent a role's worker runs) reaches the plugin's file when it is set; a key that plasma passes on to no plugin is one line.
# Seen failing: "FAIL agents set for a project reaches its settings file -- None" and "FAIL a key passed on by nothing is one line of the sync -- []".
check("without agents the settings file has no such key", "agents" not in doc, sorted(doc))
doc = json.loads(rich_files(own={"plugin_settings": {"rich": {"agents": {"council": "codex"}, "colour": "red", "_doc": "why"}}})["own"])
check("agents set for a project reaches its settings file", doc.get("agents") == {"council": "codex"}, doc.get("agents"))
said = [l for l in rich_files.said.splitlines() if "colour" in l]
check("a key passed on by nothing is one line of the sync", len(said) == 1 and "plugin rich" in said[0] and "_doc" not in said[0] and "!" not in said[0], said)
# `plugin_source` is in the plasma.json of older installs, written there by plasma itself: no line. Seen failing: "FAIL plugin_source, which plasma
# itself wrote, is no line of the sync -- ['   plugin rich -> its settings hold plugin_source, which plasma does not pass on (...)']".
rich_files(own={"plugin_settings": {"rich": {"plugin_source": {"source": "git"}}}})
said = [l for l in rich_files.said.splitlines() if "plugin_source" in l]
check("plugin_source, which plasma itself wrote, is no line of the sync", said == [] and "plugin rich" in rich_files.said, said)
doc = json.loads(rich_files(own={"plugin_settings": {"rich": {"rounds": 1, "models": {"new": {"small": "opus"}}}}})["own"])
check("a plain value replaces the plain one below it, and a new key is added", doc.get("rounds") == 1 and doc.get("models") == {
    "planner": {"small": "opus", "big": "opus"}, "runner": {"small": "sonnet"}, "new": {"small": "opus"}}, (doc.get("rounds"), doc.get("models")))
# A `_` key is a note, beside a plugin's table and in it. Seen failing when a note was read as a plugin:
# "FAIL notes in plugin_settings: the project is read -- [('own.claude.json', 'plugin_settings._doc is not a JSON object')]".
NOTES = {"plugin_settings": {"_doc": "why", "rich": {"_doc": "why"}}}
out, skipped = projects_of(own=dict(NOTES, plugins=["rich"]))
check("notes in plugin_settings: the project is read", "own" in out and skipped == [], skipped)
check("notes in plugin_settings: nothing of them reaches the settings file", rich_files(own=NOTES) == rich_files(own={}), None)
# At every depth: in a table the stack has (`models`, `planner`) and in one it lacks (`new`). Seen failing when the merge copied them:
# "FAIL notes in the nested tables of plugin_settings: ... -- {'planner': {'small': 'opus', 'big': 'haiku', '_doc': 'why'}, ...".
NESTED = {"_doc": "why", "planner": {"_doc": "why", "big": "haiku"}, "new": {"_doc": "why", "small": "opus"}}
got = json.loads(rich_files(own={"plugin_settings": {"rich": {"models": NESTED}}})["own"]).get("models")
check("notes in the nested tables of plugin_settings: none reaches the settings file", got == {
    "planner": {"small": "opus", "big": "haiku"}, "runner": {"small": "sonnet"}, "new": {"small": "opus"}}, got)
# A plain value over a table of the stack is refused at every depth: document() would drop `"models": "opus"`, and every role would go to the
# plugin's default without a word. Seen failing: "FAIL plugin_settings of the wrong shape (a string over the stack's table): ... -- []".
for label, value, want in (("a list", [], "plugin_settings is not a JSON object"), ("a plugin's value that is a string", {"ok": {}, "rich": "opus"}, "plugin_settings.rich is not a JSON object"),
                           ("a string over the stack's table", {"rich": {"models": "opus"}}, "plugin_settings.rich.models is not a JSON object"),
                           ("a string over a table in it", {"rich": {"models": {"runner": "opus"}}}, "plugin_settings.rich.models.runner is not a JSON object")):
    out, skipped = projects_of(wrong={"plugins": ["rich"], "plugin_settings": value})
    check("plugin_settings of the wrong shape (%s): the project is skipped with the reason" % label, "wrong" not in out and [w for _, w in skipped] == [want], skipped)
# which models run is each member's own choice: the team's file may not set it. Control: the field in SHARED_FIELDS:
# "FAIL a shared file that sets plugin_settings is refused by name".
write(os.path.join(TOY, "proj-team", "team.json"), json.dumps({"plugin_settings": OVER}))
out, skipped = projects_of(team={"shared": "team.json", "plugins": ["rich"]})
check("a shared file that sets plugin_settings is refused by name", "team" not in out and len(skipped) == 1 and "sets plugin_settings, which it may not" in skipped[0][1], (out.get("team"), skipped))

# 12b. 14.1/T6: `worktrees`, `env` and `catalogue` of a manifest, the Plans, and an untrimmed project (`plugins_keep` []) staying untrimmed.
# Seen failing before T6's code (the keys unknown): "FAIL a manifest with worktrees, env and catalogue loads -- plugins/wt/plasma-plugin.json:
# unknown manifest key worktrees, env, catalogue ..."; and merge turned `plugins_keep: []` into ["wt@wt"], which trims every other plugin.
write(os.path.join(lib.MACHINE, "plugins", "wt", ".claude-plugin", "marketplace.json"),
      json.dumps({"name": "wt", "owner": {"name": "toy"}, "plugins": [{"name": "wt", "source": "./"}]}))
write(os.path.join(lib.MACHINE, "plugins", "wt", "bin", "wt"), "print('wt')\n")
plugin_file("wt", {"harness": ["claude"], "worktrees": True, "env": {"WT_KEY": "wt_key"}, "catalogue": ["bin/wt", "tags", "list"]})
spec, why = plugins.load("wt")
check("a manifest with worktrees, env and catalogue loads", spec is not None and spec["worktrees"] is True and spec["env"] == {"WT_KEY": "wt_key"}
      and spec["catalogue"] == ["bin/wt", "tags", "list"], why)
for label, doc in (("env is not a table of names", {"env": ["WT_KEY"]}), ("env names a variable in lower case", {"env": {"wt_key": "x"}}),
                   ("catalogue starts with an absolute path", {"catalogue": ["/bin/sh"]}),
                   ("catalogue starts with a path out of the plugin", {"catalogue": ["../x"]}), ("worktrees is not a boolean", {"worktrees": "yes"})):
    plugin_file("bad", doc)
    check("manifest refused: " + label, plugins.load("bad")[0] is None, plugins.load("bad"))
out, _ = projects_of(untrimmed={"plugins": ["wt"], "plugins_keep": []}, trimmed={"plugins": ["wt"], "plugins_keep": ["keep@toy"]},
                     nokeep={"plugins": ["wt"]})
check("an untrimmed project (plugins_keep []) stays untrimmed: merge adds no entry", out["untrimmed"]["plugins_keep"] == [], out["untrimmed"]["plugins_keep"])
check("a trimmed project gets the plugin in plugins_keep", out["trimmed"]["plugins_keep"] == ["keep@toy", "wt@wt"], out["trimmed"]["plugins_keep"])
check("worktrees adds the project's main checkout to additionalDirectories",
      os.path.realpath(out["untrimmed"]["project_path"]) in out["untrimmed"]["permissions"]["additionalDirectories"], out["untrimmed"].get("permissions"))
# A project file that writes project_path as `~/...` (as config/ does): the directory worktrees adds is its real folder under HOME, whatever the
# current folder is. Seen failing before the fix (merge ran realpath on the unexpanded `~/proj-tilde`, so it resolved under the current folder):
# "FAIL worktrees from a ~ project_path: the real folder, not one under the current folder -- ['<cwd>/~/proj-tilde']"
os.makedirs(os.path.join(HOME, "proj-tilde"))
_elsewhere = os.path.join(TOY, "elsewhere")
os.makedirs(_elsewhere)
_cwd = os.getcwd()
os.chdir(_elsewhere)
try:
    for fn in os.listdir(lib.PROJECTS):
        os.remove(os.path.join(lib.PROJECTS, fn))
    write(os.path.join(lib.PROJECTS, "tilde.claude.json"), json.dumps({"project": "tilde", "project_path": "~/proj-tilde", "plugins": ["wt"]}))
    _tilde = lib.projects().get("tilde", {})
finally:
    os.chdir(_cwd)
check("worktrees from a ~ project_path: the real folder, not one under the current folder",
      _tilde.get("permissions", {}).get("additionalDirectories") == [os.path.realpath(os.path.join(HOME, "proj-tilde"))],
      _tilde.get("permissions", {}).get("additionalDirectories"))
plan = plugins.plans(out["untrimmed"])
check("plans: one Plan with the plugin, its marketplace name, a directory source and worktrees", [(x.plugin, x.name, x.source["source"], x.worktrees) for x in plan]
      == [("wt@wt", "wt", "directory", True)], plan)
check("plans: the same without plugins_keep, since listing the plugin is enough", plugins.plans(out["nokeep"]) == plan, plugins.plans(out["nokeep"]))
check("with_env: the secret named by the project's field, else the variable's own name",
      plugins.with_env(dict(out["untrimmed"], wt_key="OTHER"), {"OTHER": "v"})["env"] == {"WT_KEY": "${OTHER}"}
      and plugins.with_env(out["untrimmed"], {"WT_KEY": "v"})["env"] == {"WT_KEY": "${WT_KEY}"}
      and plugins.with_env(out["untrimmed"], {}) is out["untrimmed"], plugins.with_env(out["untrimmed"], {"WT_KEY": "v"}).get("env"))
built = skills.settings_document(out["untrimmed"], {}, [], plan)
d = built.doc if built else {}
check("settings.local.json of an untrimmed project: the plugin on, its marketplace declared, worktree.baseRef head",
      d.get("enabledPlugins", {}).get("wt@wt") is True and d.get("extraKnownMarketplaces", {}).get("wt", {}).get("source", {}).get("source") == "directory"
      and d.get("worktree") == {"baseRef": "head"}, d)

# 12c. `plugin_settings.<plugin>.shows` of the stack: each project of a group has, in its settings file, the main checkouts of the group's
# projects in the order of the list; a wrong member is one `!` line for the whole run, and the rest of the group is written.
# Seen failing before the key was read: "FAIL shows of shop = None, want [shop, till]"; with a member that is no project passed over:
# "FAIL lines that name the unknown member = 0, want 1".
def shows_sync(groups, **files):
    """(the settings files of one `plasma sync --apply` of the projects `files` with `shows` set to `groups` ({name: its dict, {} when none
    was written}), the lines about the groups)."""
    write(lib.SETTINGS, json.dumps({"integrations": {}, "plugin_settings": {"rich": {"shows": groups}} if groups is not None else {}}))
    lib.settings.cache_clear()
    common = {"skills_keep": ["mine"], "plugins": ["rich"], "plugins_keep": [], "servers": []}
    projects_of(bots={"type": "bots", "project_path": "~/bots"}, **{n: dict(common, **f) for n, f in files.items()})
    paths = {n: os.path.join(TOY, "proj-" + n, ".claude", "rich.json") for n in files}
    for f in paths.values():
        if os.path.exists(f):
            os.remove(f)
    lib.context = lambda argv: lib.Ctx(True, set(files), False)
    try:
        with contextlib.redirect_stdout(io.StringIO()) as buf:
            sync.agent_config(["--apply"])
    finally:
        lib.context = real_context
    return ({n: lib.read_json(f, quiet=True) or {} for n, f in paths.items()},
            [l.strip() for l in buf.getvalue().splitlines() if "shows" in l])


def checkouts(*names):
    return [os.path.realpath(os.path.join(TOY, "proj-" + n)) for n in names]


def shows_are(docs, name, *names):
    got = docs[name].get("shows")
    shown = None if got is None else "[%s]" % ", ".join(os.path.basename(p).replace("proj-", "") for p in got)
    check("shows of %s = %s, want [%s]" % (name, shown, ", ".join(names)), got == checkouts(*names), got)


docs, said = shows_sync([["shop", "till", "nope"]], shop={}, till={}, solo={})
shows_are(docs, "shop", "shop", "till")
shows_are(docs, "till", "shop", "till")
named = [l for l in said if l.startswith("!") and "nope" in l]
check("lines that name the unknown member = %d, want 1" % len(named), len(named) == 1, said)
check("a project in no group has no shows", "shows" not in docs["solo"], docs["solo"])
check("shows is not named as a key that is passed on to nobody", not any("does not pass on" in l for l in said), said)
with_group = docs["solo"]
docs, _ = shows_sync(None, shop={}, till={}, solo={})
check("who sets nothing gets the same settings file", docs["solo"] == with_group and "shows" not in docs["shop"], (docs["solo"], with_group))

# Everything else that can be wrong or away: a folder that is no bot's, a member of two groups, a value of another shape; a project and a
# bot's folder that are not on this computer are passed over without a line, and a frozen project is shown but not written.
os.makedirs(os.path.join(HOME, "bots", "helper"), exist_ok=True)
docs, said = shows_sync([["till", "shop", "away", "cold", "~/bots/helper", "~/bots/absent", "~/elsewhere/helper", 5], ["solo", "shop"], "lonely"],
                        shop={}, till={}, solo={}, cold={"frozen": True}, away={"project_path": os.path.join(TOY, "not-here")})
shows_are(docs, "shop", "till", "shop", "cold")
shows_are(docs, "solo", "solo")
check("a frozen project is not written", docs["cold"] == {}, docs["cold"])
faults = [l for l in said if l.startswith("!")]
for word in ("~/elsewhere/helper", "5", "shop", "lonely"):
    named = [l for l in faults if l.split("shows: ", 1)[-1].startswith(word)]
    check("lines that name the wrong member %s = %d, want 1" % (word, len(named)), len(named) == 1, faults)
check("no line for what is only not on this computer", len(faults) == 4, faults)
_, said = shows_sync({"shop": "till"}, shop={})
check("a shows that is no list of groups is one line", len([l for l in said if l.startswith("!")]) == 1, said)

# A project's own file cannot set it: the same thing would be said in two places. Seen failing: "FAIL a project's own shows is refused ... -- None".
why = lib.project_error({"plugin_settings": {"rich": {"shows": [["shop"]]}}})
check("a project's own shows is refused, naming the stack's table", why is not None and "plugin_settings.rich.shows" in why and "config/plasma.json" in why, why)
write(lib.SETTINGS, json.dumps({"integrations": {}}))
lib.settings.cache_clear()

# 13. `plasma plugin add|list|remove`, against a fake git and a fake download (plugins._get): plasma downloads and unpacks a pin itself, so
# no mise runs (Windows' Smart App Control blocks an unsigned mise.exe: #454). A fake mise stays on PATH only to prove it is never called.
# Seen failing on the code that installed through mise (mise ran, the fake download was never asked):
#   FAIL plugin add: one download of the pin's archive, with the key as its bearer token -- []
#   FAIL plugin add: no mise runs -- [{'tool': 'mise', 'argv': ['install', 'http:pinned@c0ffee...'], ...}]
import argparse  # noqa: E402
import subprocess  # noqa: E402,F811
import tarfile  # noqa: E402
import urllib.error  # noqa: E402
import fakebin  # noqa: E402
from plasma import sysutil, toolchain  # noqa: E402
KEY = "ghp" + "_PLANTEDKEY0123456789abcdefghijklmnopqr"  # built at run time: a literal ghp_ value is a gitleaks hit
SHA = "c0ffee" * 6 + "c0ff"
BIN, LOG = os.path.join(TOY, "bin"), os.path.join(TOY, "calls.jsonl")
os.makedirs(BIN)
RECORD = ('import json, os, sys\nrec = {"tool": %r, "argv": sys.argv[1:], "key": os.environ.get("GITHUB_TOKEN") == %r}\n'
          'open(%r, "a").write(json.dumps(rec) + "\\n")\n') % ("%s", KEY, LOG)
fakebin.script(BIN, "git", RECORD % "git" + 'if sys.argv[1:2] == ["ls-remote"]:\n    print(%r + "\\tHEAD")\n' % SHA)
fakebin.script(BIN, "mise", RECORD % "mise")
OLD_PATH = os.environ["PATH"]
os.environ["PATH"] = fakebin.path_with(BIN)
os.environ["MISE_CONFIG_DIR"] = os.path.join(TOY, "mise")
os.environ["MISE_PYTHON_DEFAULT_PACKAGES_FILE"] = os.path.join(TOY, "default-python-packages")
toolchain.MANIFEST = os.path.join(lib.STACK, "config", "toolchain.json")
write(os.path.join(lib.MACHINE, "credentials", "secrets.json"), json.dumps({"GITHUB_TOKEN": KEY}))


def archive(top, files):
    """A gzip tar holding `files` ({relative path: text}) under the folder `top` (GitHub's `<repo>-<commit>/`), as bytes."""
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode="w:gz") as tar:
        for rel, text in files.items():
            data = text.encode("utf-8")
            info = tarfile.TarInfo(top + "/" + rel if top else rel)
            info.size, info.mode = len(data), 0o755
            tar.addfile(info, io.BytesIO(data))
    return buf.getvalue()


ARCHIVES = {}  # url -> the bytes the fake download answers; any other url gets a toy archive of the repository at that commit
GOT = []


def fake_get(url, token):
    GOT.append({"url": url, "key": token == KEY})
    if os.path.exists(os.path.join(TOY, "private")) and token != KEY:
        raise urllib.error.HTTPError(url, 404, "Not Found", {}, None)
    if url in ARCHIVES:
        return ARCHIVES[url]
    repo, sha = url.split("/")[4], url.rsplit("/", 1)[1].split(".")[0]
    return archive("%s-%s" % (repo, sha), {"plasma-plugin.json": '{"instructions": "pinned"}', "bin/%scli" % repo: "#!/bin/sh\necho hi\n"})


REAL_GET = plugins._get
plugins._get = fake_get


def calls():
    return [json.loads(l) for l in open(LOG)] if os.path.exists(LOG) else []


def run_cli(*argv):
    out = io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
        args = cli.build_parser().parse_args(list(argv))
        code = args.fn(args)
    return code, out.getvalue()


try:
    shutil.rmtree(os.path.join(lib.MACHINE, "plugins", "pinned"), ignore_errors=True)
    before = os.environ.get("GITHUB_TOKEN")
    code, out = run_cli("plugin", "add", "owner/pinned")
    check("plugin add: exit 0", code == 0, (code, out))
    tc = lib.read_json(toolchain.MANIFEST) or {}
    pin = next((e for e in tc.get("tools", []) if e.get("name") == "http:pinned"), {})
    check("plugin add: an http:<name> pin at the newest commit", pin.get("version") == SHA and "owner/pinned" in pin.get("options", {}).get("url", ""), tc)
    check("plugin add: the header names the key with a default and holds no value",
          pin.get("options", {}).get("headers", {}).get("Authorization") == "Bearer {{ env.GITHUB_TOKEN | default(value='') }}", pin)
    link = os.path.join(lib.MACHINE, "plugins", "pinned")
    store = os.path.join(lib.MACHINE, "data", "plugins", "pinned", SHA)
    check("plugin add: the plugin folder is a link to the unpacked pin, its top folder taken as the root",
          os.path.islink(link) and os.path.realpath(link) == os.path.realpath(store) and os.path.isfile(os.path.join(store, "plasma-plugin.json")), (out, os.path.lexists(link)))
    check("plugin add: one download of the pin's archive, with the key as its bearer token",
          [(g["url"], g["key"]) for g in GOT] == [("https://github.com/owner/pinned/archive/%s.tar.gz" % SHA, True)], GOT)
    done = calls()
    check("plugin add: no mise runs", [c for c in done if c["tool"] == "mise"] == [], done)
    check("plugin add: no program it ran holds the key", [c for c in done if c["key"]] == [], done)
    check("plugin add: plasma's own environment never held the key", os.environ.get("GITHUB_TOKEN") == before, os.environ.get("GITHUB_TOKEN"))
    check("plugin add: toolchain.json lists no tool for mise, so mise's file is not written", not os.path.exists(toolchain.mise_file()), toolchain.mise_file())
    # #457: the toolchain check right after the first plugin add: the pin is installed, and neither mise's file nor the pip file is
    # needed (no tool for mise, an empty pip list). Seen failing at base: "FAIL file:pip ~/.default-python-packages missing".
    results, _, _ = toolchain.check()
    check("toolchain right after plugin add: every line passes, none asks mise", [r.level for r in results] == ["PASS"] * 3 and
          [c for c in calls() if c["tool"] == "mise"] == [], [(r.level, r.name, r.detail) for r in results])
    leaks = []
    for base, _, names in os.walk(TOY):
        for n in names:
            p = os.path.join(base, n)
            if os.path.islink(p) or p.endswith(("secrets.json", "calls.jsonl", "mise.py", "git.py", "mise.cmd", "git.cmd", "mise", "git")):
                continue
            try:
                if KEY in open(p, encoding="utf-8", errors="ignore").read():
                    leaks.append(p)
            except OSError:
                pass
    check("the planted key is in no file plasma wrote and in no output", leaks == [] and KEY not in out, (leaks, out))
    n = len(GOT)
    code, out = run_cli("plugin", "add", "owner/pinned")
    check("plugin add again: the pin already unpacked is not downloaded again", code == 0 and len(GOT) == n, (code, out, GOT[n:]))

    # an archive with a path out of its folder is refused whole: nothing lands outside, the pin is not made (tarfile's data filter).
    # Seen failing with `tar.extractall(tmp)` (no filter): the archive's ../escaped.txt was written beside the store.
    bad = "e" * 40
    ARCHIVES["https://github.com/owner/evil/archive/%s.tar.gz" % bad] = archive("", {"evil-x/plasma-plugin.json": "{}", "../escaped.txt": "x"})
    code, out = run_cli("plugin", "add", "owner/evil@" + bad)
    escaped = [os.path.join(b, f) for b, _, fs in os.walk(TOY) for f in fs if f == "escaped.txt"]
    check("an archive with a path out of its folder: exit 1, nothing written outside, no pin folder",
          code == 1 and escaped == [] and not os.path.exists(os.path.join(lib.MACHINE, "data", "plugins", "evil", bad)), (code, out, escaped))
    ARCHIVES["https://github.com/owner/torn/archive/%s.tar.gz" % bad] = b"not a gzip archive"
    code, out = run_cli("plugin", "add", "owner/torn@" + bad)
    torn = os.path.join(lib.MACHINE, "data", "plugins", "torn")
    check("an archive that is not one: exit 1 saying so, no pin folder", code == 1 and "cannot be unpacked" in out and
          (not os.path.exists(torn) or os.listdir(torn) == []), (code, out))

    # PR 458 review: the real download never prints the key and sends it only to GitHub over https; nothing here reaches a network.
    # Seen failing before the fix: a key with a trailing line break made urllib raise "ValueError: Invalid header value b'Bearer ghp_...\n'",
    # which `plugin add` printed whole ("FAIL a key with a line break: refused, the key in no word of the error").
    def raised(fn):
        try:
            fn()
        except Exception as e:  # noqa: BLE001
            return e
        return None
    # PR 458 review (Neon): a trailing line break is stripped first, so the key here holds one inside; and the opener must never be reached.
    # Seen failing with the key KEY + "\n" the test first used: the check was never run ("could not reach 127.0.0.1").
    real_opener = plugins.urllib.request.build_opener
    sent = []

    class Capture:
        def open(self, req, *a, **k):  # urlopen passes (req, data, timeout)
            req = req if hasattr(req, "header_items") else plugins.urllib.request.Request(req)
            sent.append(dict(req.header_items()))

            class R:
                status = 200

                def read(self, n=-1):
                    return b""

                def __enter__(self):
                    return self

                def __exit__(self, *a):
                    return False
            return R()
    plugins.urllib.request.build_opener = lambda *a: Capture()
    try:
        e = raised(lambda: REAL_GET("https://github.com/o/r/archive/x.tar.gz", KEY + "\nmore"))
        check("a key with a line break inside: refused before anything is sent, saying why, the key in no word of the error",
              isinstance(e, getattr(plugins, "FetchError", ())) and "request header" in str(e) and KEY not in str(e) and sent == [], (repr(e)[:200], sent))
        e = raised(lambda: REAL_GET("https://github.com/o/r/archive/x.tar.gz", " \n "))
        check("a key of only whitespace sends no Authorization header", e is None and len(sent) == 1 and "Authorization" not in sent[-1], (e, sent))
        REAL_GET("https://elsewhere.example.test/o/r/archive/x.tar.gz", KEY)
        check("an archive address off GitHub gets no key", "Authorization" not in sent[-1], sent[-1])
        status = plugins.archive_status("https://elsewhere.example.test/o/r/archive/x.tar.gz", KEY)
        check("doctor's 404 probe sends no key off GitHub", status == 200 and "Authorization" not in sent[-1], sent[-1])
        plugins.archive_status("https://github.com/o/r/archive/x.tar.gz", KEY)
        check("doctor's 404 probe sends the key to GitHub (control)", sent[-1].get("Authorization") == "Bearer " + KEY, sent[-1])
        n = len(sent)
        check("doctor's 404 probe asks nothing of an http address", plugins.archive_status("http://github.com/o/r/archive/x.tar.gz", KEY) is None and len(sent) == n, sent[n:])
    finally:
        plugins.urllib.request.build_opener = real_opener
    # a plugin entry whose options is no object is a validation line, not a crash (Neon)
    why = raised(lambda: toolchain._entry_error({"name": "http:x", "version": "a" * 40, "why": "w", "plugin": "x", "options": ["bad"]}))
    check("a plugin pin whose options is a list is refused with a reason, not a crash", why is None and toolchain._entry_error(
          {"name": "http:x", "version": "a" * 40, "why": "w", "plugin": "x", "options": ["bad"]}), why)
    e = raised(lambda: REAL_GET("http://github.com/o/r/archive/x.tar.gz", KEY))
    check("an http (not https) archive address is refused, the key never sent", isinstance(e, getattr(plugins, "FetchError", ())) and KEY not in str(e), repr(e)[:200])
    import urllib.request as _ur  # noqa: E402
    hop = getattr(plugins, "_KeepKeyOnGitHub", _ur.HTTPRedirectHandler)()
    for target, keeps in (("https://codeload.github.com/o/r/tar.gz/x", True), ("https://elsewhere.example.test/x", False), ("http://codeload.github.com/x", False)):
        req = _ur.Request("https://github.com/o/r/archive/x.tar.gz", headers={"Authorization": "Bearer " + KEY})
        new = hop.redirect_request(req, None, 302, "Found", {}, target)
        check("a redirect to %s %s the key" % (target, "keeps" if keeps else "drops"), new.has_header("Authorization") == keeps, new.header_items())
    # an archive whose files add up to more than plasma allows is refused before anything is written
    real_max = plugins.MAX_UNPACKED if hasattr(plugins, "MAX_UNPACKED") else None
    plugins.MAX_UNPACKED = 10
    try:
        big = os.path.join(lib.MACHINE, "data", "plugins", "big", "f" * 40)
        why = plugins._unpack(archive("big-x", {"plasma-plugin.json": "x" * 100}), big)
    finally:
        plugins.MAX_UNPACKED = real_max
    check("an archive that unpacks past the cap is refused, nothing made", bool(why) and "MB" in why and not os.path.exists(big), why)
    # an archive whose one top entry is a link to `.` is not taken as the root: the pin folder is a folder, never a link (Neon)
    if sysutil.can_symlink():
        buf = io.BytesIO()
        with tarfile.open(fileobj=buf, mode="w:gz") as tar:
            info = tarfile.TarInfo("top")
            info.type, info.linkname = tarfile.SYMTYPE, "."
            tar.addfile(info)
        dot = os.path.join(lib.MACHINE, "data", "plugins", "dot", "a" * 40)
        why = plugins._unpack(buf.getvalue(), dot)
        check("an archive whose only top entry links to `.`: the pin folder is a real folder, not a link", not os.path.islink(dot), (why, os.path.islink(dot)))
    code, out = run_cli("plugin", "list")
    check("plugin list: shows the plugin with its pin", code == 0 and "pinned" in out and SHA[:7] in out, out)
    code, out = run_cli("plugin", "add", "owner/pinned@" + "d" * 40)
    check("plugin add REPO@sha pins that commit", ("d" * 40) in json.dumps(lib.read_json(toolchain.MANIFEST)), out)

    # --edit: a link to a folder of the person's own; remove never deletes the target
    mine = os.path.join(TOY, "mine")
    write(os.path.join(mine, "plasma-plugin.json"), "{}")
    write(os.path.join(mine, "keep.txt"), "x")
    code, out = run_cli("plugin", "add", "editable", "--edit", mine)
    elink = os.path.join(lib.MACHINE, "plugins", "editable")
    check("plugin add --edit: the folder is a link to PATH", code == 0 and os.path.realpath(elink) == os.path.realpath(mine), (code, out))
    code, out = run_cli("plugin", "list")
    check("plugin list: shows the link's target", "editable" in out and "mine" in out, out)
    # a pinned plugin linked to an own folder: the list shows the folder in use. Seen failing: "FAIL plugin list: a pinned plugin linked with
    # --edit shows the folder -- pinned               pin owner/pinned at ddddddd".
    run_cli("plugin", "add", "pinned", "--edit", mine)
    line = next((l for l in run_cli("plugin", "list")[1].splitlines() if l.startswith("pinned ")), "")
    check("plugin list: a pinned plugin linked with --edit shows the folder", "link -> " in line and "mine" in line, line)
    # Seen failing: "FAIL plugin remove of a name that is not there: exit 1 with the names there are -- (0, 'removed plugin nope\n')".
    code, out = run_cli("plugin", "remove", "nope")
    check("plugin remove of a name that is not there: exit 1 with the names there are",
          code == 1 and out.startswith("! ") and "nope" in out and "editable" in out and "pinned" in out and "removed" not in out, (code, out))
    # The skill links that a removal breaks. Seen failing: "FAIL plugin remove: its last line names the command that takes the broken skill links out
    # -- removed plugin linky".
    for name in ("linky", "unlinked"):
        home = os.path.join(TOY, name)
        write(os.path.join(home, "plasma-plugin.json"), "{}")
        write(os.path.join(home, "skills", name + "-skill", "SKILL.md"), "x")
        run_cli("plugin", "add", name, "--edit", home)
    lib.symlink(os.path.join(lib.MACHINE, "plugins", "linky", "skills", "linky-skill"), os.path.join(HOME, ".claude", "skills", "linky-skill"))
    code, out = run_cli("plugin", "remove", "linky")
    check("plugin remove: its last line names the command that takes the broken skill links out", code == 0 and "plasma skills --apply" in out.splitlines()[-1], out)
    lib.unlink(os.path.join(HOME, ".claude", "skills", "linky-skill"))
    code, out = run_cli("plugin", "remove", "unlinked")
    check("plugin remove: no such line when no link breaks", code == 0 and "plasma skills" not in out, out)
    projects_of(user={"plugins": ["editable"]})
    code, out = run_cli("plugin", "remove", "editable")
    check("plugin remove refuses while a project lists the plugin", code == 1 and "user" in out and os.path.islink(elink), (code, out))
    projects_of(user={})
    code, out = run_cli("plugin", "remove", "editable")
    check("plugin remove: the link goes, the target stays", code == 0 and not os.path.lexists(elink) and os.path.isfile(os.path.join(mine, "keep.txt")), (code, out))
    code, out = run_cli("plugin", "remove", "pinned")
    check("plugin remove: a pin goes from toolchain.json with its link", code == 0 and not os.path.lexists(link)
          and "http:pinned" not in json.dumps(lib.read_json(toolchain.MANIFEST)), (code, out))

    # 14.3/T5: apex is a repository of its own, installed as a clone with --edit. A project that lists it gets what the engine's own
    # plugins/apex gave at base: its permission rules in settings.local.json, the ignore block and the secret its manifest names. The fixture is
    # a toy apex (tests/fixtures/toy-apex: the manifest keys and the rules the check names); tests/test_framework_sync.py holds the byte-for-byte
    # comparison with base's files.
    # Seen failing with a clone whose manifest lacks permissions_file:
    #   FAIL a clone without a permissions file: Bash(apex:*) missing from settings.local.json
    def apex_clone(name, drop=()):
        d = os.path.join(TOY, name)
        shutil.copytree(os.path.join(ROOT, "tests", "fixtures", "toy-apex"), d)
        manifest = json.load(open(os.path.join(d, "plasma-plugin.json"), encoding="utf-8"))
        for key in drop:
            manifest.pop(key)
        write(os.path.join(d, "plasma-plugin.json"), json.dumps(manifest))
        return d

    def apex_listing(label, clone):
        """What a project that lists the clone gets: (the settings document's allow list, the plugin's spec)."""
        code, out = run_cli("plugin", "add", "apex", "--edit", clone)
        check("%s: plugin add apex --edit exits 0" % label, code == 0, (code, out))
        got = projects_of(listing={"plugins": ["apex"]})[0]["listing"]
        return document(got).get("permissions", {}).get("allow", []), plugins.load("apex")[0]

    WANT = ("Bash(apex:*)", "Bash(git worktree remove:*)")
    allow, spec = apex_listing("a clone", apex_clone("apex-clone"))
    for r in WANT:
        check("a clone: %s missing from settings.local.json" % r, r in allow, allow)
    check("a clone: the ignore block, the settings file and the secret its manifest names",
          spec and spec["ignore"] and spec["settings"] and spec["env"] == {"LINEAR_API_KEY": "linear_key"}, spec)
    allow, _ = apex_listing("a clone without a permissions file", apex_clone("apex-bare", drop=("permissions_file",)))
    check("a clone without a permissions file: Bash(apex:*) is not allowed (control: the check can fail)", "Bash(apex:*)" not in allow, allow)
    run_cli("plugin", "remove", "apex")

    # a plugin pinned, then switched to the person's own clone with --edit: an update leaves the clone's link alone.
    # Seen failing: "FAIL a pinned plugin switched to --edit keeps its clone link on update" -- the link was moved to the mise install
    # ('plugin pinned2: ddddddd -> c0ffee6 ...; plugins/pinned2 -> .../installs/pinned2/c0ffee...').
    run_cli("plugin", "add", "owner/pinned2@" + "d" * 40)
    run_cli("plugin", "add", "pinned2", "--edit", mine)
    link2 = os.path.join(lib.MACHINE, "plugins", "pinned2")
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        code = plugins.move_pin("pinned2", True)
    check("a pinned plugin switched to --edit keeps its clone link on update",
          code == 0 and os.path.realpath(link2) == os.path.realpath(mine) and "left alone" in out.getvalue(), (code, out.getvalue(), os.path.realpath(link2)))
    # The same while the clone is not there (renamed, on a drive that is not mounted): the link is still the person's.
    # Seen failing: "FAIL an --edit link whose folder is not there stays on update -- (0, 'plugin pinned2: ddddddd -> c0ffeec (owner/pinned2); ...".
    os.rename(mine, mine + "-away")
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        code = plugins.move_pin("pinned2", True)
    os.rename(mine + "-away", mine)
    check("an --edit link whose folder is not there stays on update",
          code == 0 and os.path.realpath(link2) == os.path.realpath(mine) and "left alone" in out.getvalue(), (code, out.getvalue(), os.path.realpath(link2)))
    run_cli("plugin", "remove", "pinned2")

    # a pin held with `"track": "frozen"` stays at its commit, and that commit is still installed and linked where it is missing.
    # Seen failing: "FAIL a frozen pin stays at its commit on update, which is installed -- (0, 'plugin held: ddddddd -> c0ffeec (owner/held); ...".
    old = "d" * 40
    run_cli("plugin", "add", "owner/held@" + old)
    doc = lib.read_json(toolchain.MANIFEST)
    write(toolchain.MANIFEST, json.dumps(dict(doc, tools=[dict(t, track="frozen", why="held for a reason") if t.get("plugin") == "held" else t for t in doc["tools"]])))
    held = os.path.join(lib.MACHINE, "plugins", "held")
    lib.unlink(held)
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        code = plugins.move_pin("held", True)
    check("a frozen pin stays at its commit on update, which is installed",
          (code, plugins.pins()["held"]["version"], os.path.basename(os.path.realpath(held))) == (0, old, old), (code, out.getvalue()))
    # `plugin add` takes the hold off, and says so with the reason that was written there; the next one has none to take off.
    # Seen failing: "FAIL plugin add on a frozen pin says that the hold is gone, and why it was there -- (0, 'plugins/held -> ...".
    code, out = run_cli("plugin", "add", "owner/held")
    check("plugin add on a frozen pin says that the hold is gone, and why it was there",
          (code, plugins.pins()["held"].get("track"), out.count("no longer frozen"), out.count("held for a reason")) == (0, None, 1, 1), (code, out))
    code, out = run_cli("plugin", "add", "owner/held")
    check("plugin add on a pin that is not frozen says nothing of a hold", code == 0 and "frozen" not in out, (code, out))
    run_cli("plugin", "remove", "held")

    # a pin that mise installed before plasma unpacked them itself (its link names mise's <installs>/http-<name>/<commit>) is no --edit link:
    # the update moves it to plasma's own install, and `plasma toolchain --fix` installs a missing pin and relinks it the same way.
    old = "d" * 40
    run_cli("plugin", "add", "owner/pinned3@" + old)
    legacy = os.path.join(TOY, "mise-installs", "http-pinned3", old)
    write(os.path.join(legacy, "plasma-plugin.json"), "{}")
    link3 = os.path.join(lib.MACHINE, "plugins", "pinned3")
    lib.replace_symlink(legacy, link3)
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        code = plugins.move_pin("pinned3", True)
    check("a pin mise installed is moved on update to plasma's own install, not left alone as an --edit link",
          code == 0 and os.path.realpath(link3) == os.path.realpath(os.path.join(lib.MACHINE, "data", "plugins", "pinned3", SHA)) and "left alone" not in out.getvalue(),
          (code, out.getvalue(), os.path.realpath(link3)))
    lib.replace_symlink(legacy, link3)  # back to mise's install of the pin
    shutil.rmtree(os.path.join(lib.MACHINE, "data", "plugins", "pinned3"))
    with contextlib.redirect_stdout(io.StringIO()):
        toolchain.cmd(argparse.Namespace(fix=True))
    check("toolchain --fix: a pin plasma has not unpacked is downloaded and plugins/<name> follows it",
          os.path.realpath(link3) == os.path.realpath(os.path.join(lib.MACHINE, "data", "plugins", "pinned3", SHA)), os.path.realpath(link3))
    run_cli("plugin", "remove", "pinned3")

    # a pin that is current while its link names an older install (the pin came with the stack, or an update went back): --apply links it.
    # Seen failing: "FAIL pin current, link old: plugins/toy2 -> ddddddd, want c0ffeec -- (0, 'plugin toy2: up to date at c0ffeec\n')".
    run_cli("plugin", "add", "owner/toy2@" + old)
    run_cli("plugin", "add", "owner/toy2@" + SHA)
    link5, store5 = os.path.join(lib.MACHINE, "plugins", "toy2"), os.path.join(lib.MACHINE, "data", "plugins", "toy2")
    lib.replace_symlink(os.path.join(store5, old), link5)
    code, out = run_cli("update", "toy2")
    check("pin current, link old: a dry-run leaves the link", code == 0 and os.path.basename(os.path.realpath(link5)) == old, (code, out))

    def moved_to(label):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = plugins.move_pin("toy2", True)
        at = os.path.basename(os.path.realpath(link5))
        check("%s: plugins/toy2 -> %s, want %s" % (label, at[:7], SHA[:7]), code == 0 and at == SHA and os.path.isdir(link5), (code, out.getvalue()))
    moved_to("pin current, link old")
    shutil.rmtree(os.path.join(store5, SHA), ignore_errors=True)
    moved_to("pin current, its install gone")
    lib.replace_symlink(os.path.join(store5, old), link5)
    shutil.rmtree(os.path.join(store5, SHA), ignore_errors=True)
    broken = "https://github.com/owner/toy2/archive/%s.tar.gz" % SHA
    ARCHIVES[broken] = b"not a gzip archive"
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        code = plugins.move_pin("toy2", True)
    del ARCHIVES[broken]
    check("pin current, its install cannot be made: exit 1 saying why", code == 1 and "! plugin toy2: the archive cannot be unpacked" in out.getvalue(), (code, out.getvalue()))
    # a real folder of the person's own where a pin is written: left alone, its pin not moved.
    # Seen failing: "FAIL a pin whose plugins/toy2 is a real folder is left alone -- (1, ... 'c0ffee...')".
    lib.unlink(link5)
    write(os.path.join(link5, "plasma-plugin.json"), "{}")
    write(toolchain.MANIFEST, open(toolchain.MANIFEST, encoding="utf-8").read().replace(SHA, old))
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        code = plugins.move_pin("toy2", True)
    check("a pin whose plugins/toy2 is a real folder is left alone", code == 0 and "left alone" in out.getvalue() and plugins.pins()["toy2"]["version"] == old,
          (code, out.getvalue(), plugins.pins()["toy2"]["version"]))
    shutil.rmtree(link5)
    run_cli("plugin", "remove", "toy2")

    # PR 458 review: a machine upgraded from mise-installed pins is not told a working plugin is missing; a commit-named folder of the
    # person's own (an --edit link) is never taken for a pin. Seen failing before: "FAIL toolchain: a pin mise installed, still linked at
    # this commit, PASSes" ('FAIL', 'http:pinned4', 'missing, pinned ...') and "FAIL a commit-named --edit folder is not a pin link" (True).
    run_cli("plugin", "add", "owner/pinned4@" + old)
    shutil.rmtree(os.path.join(lib.MACHINE, "data", "plugins", "pinned4"))
    legacy4 = os.path.join(TOY, "mise-installs", "http-pinned4", old)
    write(os.path.join(legacy4, "plasma-plugin.json"), "{}")
    link4 = os.path.join(lib.MACHINE, "plugins", "pinned4")
    lib.replace_symlink(legacy4, link4)
    row4 = next((r for r in toolchain.check()[0] if r.name == "http:pinned4"), None)
    check("toolchain: a pin mise installed, still linked at this commit, PASSes", row4 is not None and row4.level == "PASS", row4)
    own = os.path.join(TOY, "src", old)  # a clone of the person's own that happens to be named like a commit
    write(os.path.join(own, "plasma-plugin.json"), "{}")
    lib.replace_symlink(own, link4)
    check("a commit-named --edit folder is not a pin link", plugins._pin_link(link4, "pinned4") is False, os.readlink(link4))
    row4 = next((r for r in toolchain.check()[0] if r.name == "http:pinned4"), None)
    check("toolchain: a pin whose link is the person's own folder is not installed", row4 is not None and row4.level == "FAIL", row4)
    with contextlib.redirect_stdout(io.StringIO()):
        toolchain.cmd(argparse.Namespace(fix=True))
    check("toolchain --fix downloads that pin but leaves the person's link alone", os.path.realpath(link4) == os.path.realpath(own)
          and os.path.isdir(os.path.join(lib.MACHINE, "data", "plugins", "pinned4", old)), os.path.realpath(link4))
    lib.unlink(link4)
    run_cli("plugin", "remove", "pinned4")

    # A pin that is unpacked and whose link is gone is not installed: `toolchain --fix` links it again, and the doctor names that one
    # command, not `plugin add`, which would move the pin. Red on the base: "FAIL toolchain: a pin whose link is gone FAILs -- Result('PASS',
    # ...)", "FAIL toolchain --fix links a pin whose link is gone -- False" and "FAIL plugins row: a missing pin names `plasma toolchain --fix`
    # alone -- ...: run `plasma toolchain --fix`, then `plasma plugin add owner/pinned5`".
    run_cli("plugin", "add", "owner/pinned5@" + old)
    link6 = os.path.join(lib.MACHINE, "plugins", "pinned5")
    lib.unlink(link6)
    row6 = next((r for r in toolchain.check()[0] if r.name == "http:pinned5"), None)
    check("toolchain: a pin whose link is gone FAILs", row6 is not None and row6.level == "FAIL", row6)
    real_status, plugins.archive_status = plugins.archive_status, lambda url, token: 200
    try:
        row = plugins_row(a={"plugins": ["pinned5"]})
    finally:
        plugins.archive_status = real_status
    check("plugins row: a missing pin names `plasma toolchain --fix` alone", row.level == "FAIL" and row.detail.endswith("run `plasma toolchain --fix`"), row.detail)
    with contextlib.redirect_stdout(io.StringIO()):
        toolchain.cmd(argparse.Namespace(fix=True))
    check("toolchain --fix links a pin whose link is gone", os.path.islink(link6), os.path.lexists(link6))
    projects_of()
    run_cli("plugin", "remove", "pinned5")

    # A toolchain.json that cannot be read (a merge conflict in the stack): remove and the move of a pin refuse with `plugin add`'s words and
    # change nothing. Red on the base: "FAIL plugin remove while toolchain.json cannot be read: ... -- (0, 'removed plugin pinned6\n', False)"
    # and "FAIL plugin update while ...: refused, the link stays -- (0, 'plugin pinned6: linked to ... (plasma plugin add --edit), left alone\n'".
    run_cli("plugin", "add", "owner/pinned6@" + old)
    link7 = os.path.join(lib.MACHINE, "plugins", "pinned6")
    good = open(toolchain.MANIFEST, encoding="utf-8").read()
    write(toolchain.MANIFEST, "<<<<<<< ours\n" + good)
    for argv in (("plugin", "update", "pinned6", "--apply"), ("plugin", "remove", "pinned6")):
        code, out = run_cli(*argv)
        check("plugin %s while toolchain.json cannot be read: refused saying so, the link stays" % argv[1],
              code == 1 and "toolchain.json cannot be read (" in out and os.path.islink(link7), (code, out, os.path.lexists(link7)))
    check("toolchain.json is as it was", lib.read_text(toolchain.MANIFEST) == "<<<<<<< ours\n" + good, lib.read_text(toolchain.MANIFEST))
    write(toolchain.MANIFEST, good)
    run_cli("plugin", "remove", "pinned6")

    # A pin is written alone: mise's file holds no plugin, so one that is not plasma's stops no plugin command. Red on the base: "FAIL a
    # foreign plasma.toml stops no plugin command: add -- (1, '! ...plasma.toml is not plasma's: plasma left it alone\n')".
    write(toolchain.mise_file(), "# mine\n")
    write(toolchain.MANIFEST, json.dumps({"tools": [{"name": "node", "version": "1.0.0", "why": "toy"}], "pip": []}))
    for argv in (("plugin", "add", "owner/pinned7@" + old), ("plugin", "update", "pinned7", "--apply"), ("plugin", "remove", "pinned7")):
        code, out = run_cli(*argv)
        check("a foreign plasma.toml stops no plugin command: %s" % argv[1], code == 0 and "left it alone" not in out, (code, out))
    check("the foreign plasma.toml is as it was", lib.read_text(toolchain.mise_file()) == "# mine\n", lib.read_text(toolchain.mise_file()))
    os.remove(toolchain.mise_file())
    os.remove(toolchain.MANIFEST)
    # A pin move writes the pin after the install, so one that is cut short (Ctrl+C) leaves the old pin. Red on the base: "FAIL an update cut
    # short during the download leaves the old pin -- c0ffeec...".
    run_cli("plugin", "add", "owner/pinned8@" + old)

    def cut_short(url, token):
        raise KeyboardInterrupt

    plugins._get = cut_short
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            plugins.move_pin("pinned8", True)
    except KeyboardInterrupt:
        pass
    finally:
        plugins._get = fake_get
    check("an update cut short during the download leaves the old pin", plugins.pins()["pinned8"]["version"] == old, plugins.pins()["pinned8"]["version"])
    run_cli("plugin", "remove", "pinned8")

    # A pin link that does not lead to the pin's install is not installed though the pin is unpacked, so `toolchain --fix`, which the
    # doctor names, links it anew. Red on the base: "FAIL toolchain: a pin whose link leads to nothing FAILs -- Result('PASS', ...)" and
    # "FAIL toolchain --fix links anew a pin whose link leads to nothing -- ...\data\plugins\pinned9\aaaaaaa..." (the same for another commit).
    run_cli("plugin", "add", "owner/pinned9@" + old)
    link9, store9 = os.path.join(lib.MACHINE, "plugins", "pinned9"), os.path.join(lib.MACHINE, "data", "plugins", "pinned9")
    write(os.path.join(store9, "b" * 40, "plasma-plugin.json"), "{}")
    for label, commit in (("nothing", "a" * 40), ("another commit", "b" * 40)):
        lib.replace_symlink(os.path.join(store9, commit), link9)
        row9 = next((r for r in toolchain.check()[0] if r.name == "http:pinned9"), None)
        check("toolchain: a pin whose link leads to %s FAILs" % label, row9 is not None and row9.level == "FAIL", row9)
        with contextlib.redirect_stdout(io.StringIO()):
            toolchain.cmd(argparse.Namespace(fix=True))
        check("toolchain --fix links anew a pin whose link leads to %s" % label,
              os.path.realpath(link9) == os.path.realpath(os.path.join(store9, old)), os.path.realpath(link9))
    run_cli("plugin", "remove", "pinned9")

    # An --edit link over a pin whose folder is gone: the row says so and names both ways out, and the command it names leaves the pin at its
    # commit. Red on the base: "FAIL plugins row: an --edit link whose folder is gone ... -- pinned10: pinned at ddddddd of owner/toy10 but
    # not installed: run `plasma toolchain --fix`".
    run_cli("plugin", "add", "owner/toy10@" + old, "--name", "pinned10")
    gone = os.path.join(TOY, "gone-clone")
    write(os.path.join(gone, "plasma-plugin.json"), "{}")
    run_cli("plugin", "add", "pinned10", "--edit", gone)
    shutil.rmtree(gone)
    real_status, plugins.archive_status = plugins.archive_status, lambda url, token: 200
    try:
        row = plugins_row(a={"plugins": ["pinned10"]})
    finally:
        plugins.archive_status = real_status
    again = "plugin add owner/toy10@%s --name pinned10" % old
    check("plugins row: an --edit link whose folder is gone says so, and names bringing it back or the pinned commit",
          row.level == "FAIL" and "gone-clone" in row.detail and "is not there" in row.detail and "bring the folder back" in row.detail
          and "`plasma %s`" % again in row.detail, row.detail)
    projects_of()
    code, out = run_cli(*again.split())
    check("that command links the pin again and leaves it at its commit",
          (code, plugins.pins()["pinned10"]["version"], os.path.basename(os.path.realpath(os.path.join(lib.MACHINE, "plugins", "pinned10")))) == (0, old, old),
          (code, out))
    run_cli("plugin", "remove", "pinned10")

    # Smart App Control: a program it blocks (WinError 4551) is named as such, with what it means for plasma.
    # Seen failing before: "FAIL a program Smart App Control blocks is named so" (the line was 'OSError: blocked').
    import subprocess as _sp  # noqa: E402
    from plasma import sysutil  # noqa: E402
    blocked = OSError("blocked")
    blocked.winerror = 4551
    real_run = _sp.run

    def refuse(*a, **k):
        raise blocked
    _sp.run = refuse
    try:
        code_, _, why_ = toolchain.tool_run(["mise", "ls"], 5)
    finally:
        _sp.run = real_run
    check("a program Smart App Control blocks is named so", code_ is None and "Smart App Control" in why_ and "config/toolchain.json" in why_, why_)
    check("smart_app_control answers None off Windows, a known state on it", sysutil.smart_app_control() in ((None,) if os.name != "nt" else (None, "on", "off", "evaluation")),
          sysutil.smart_app_control())

    # a download cut mid-stream (http.client.IncompleteRead, no OSError) is a `!` line, not a traceback
    import http.client as _hc  # noqa: E402

    class Cut:
        def open(self, *a, **k):
            raise _hc.IncompleteRead(b"partial")
    real_opener = plugins.urllib.request.build_opener
    plugins.urllib.request.build_opener = lambda *a: Cut()
    try:
        e = raised(lambda: REAL_GET("https://github.com/o/r/archive/x.tar.gz", KEY))
    finally:
        plugins.urllib.request.build_opener = real_opener
    check("a download cut mid-stream is a FetchError naming no key", isinstance(e, getattr(plugins, "FetchError", ())) and KEY not in str(e), repr(e)[:200])

    # #455: `plugin add` makes the plugin's command reachable from ~/.local/bin at once (with agy or codex on), and `plugin remove` takes it
    # away, with no `plasma skills --apply` between. Seen failing before: "FAIL plugin add: the plugin's command is in ~/.local/bin -- []".
    settings_before = open(lib.SETTINGS, encoding="utf-8").read()
    write(lib.SETTINGS, json.dumps(dict(json.loads(settings_before), integrations={"agy": True})))
    lib.settings.cache_clear()
    home_bin = os.path.join(lib.HOME, ".local", "bin")
    code, out = run_cli("plugin", "add", "owner/tooly")
    made = sorted(os.listdir(home_bin)) if os.path.isdir(home_bin) else []
    check("plugin add: the plugin's command is in ~/.local/bin", code == 0 and "toolycli" in made, (code, out, made))
    code, out = run_cli("plugin", "remove", "tooly")
    made = sorted(os.listdir(home_bin)) if os.path.isdir(home_bin) else []
    check("plugin remove: the plugin's command is gone from ~/.local/bin", code == 0 and not any(m.startswith("toolycli") for m in made), (code, out, made))
    write(lib.SETTINGS, settings_before)
    lib.settings.cache_clear()

    # a private pin that GitHub answers 404: the plugins row names the repository and the two key classes
    open(os.path.join(TOY, "private"), "w").close()
    write(os.path.join(lib.MACHINE, "credentials", "secrets.json"), "{}")
    code, out = run_cli("plugin", "add", "owner/secretplug")
    check("a private pin answered 404: plugin add exits 1", code == 1 and "owner/secretplug" in out, (code, out))
    # #494: a failed install takes the pin back out (it left `plasma doctor` FAILing `toolchain` until removed by hand), and a missing key is named.
    # Seen failing at base: pin left in toolchain.json, and the message had no "GITHUB_TOKEN" / "--edit".
    left = [e.get("name") for e in (lib.read_json(toolchain.MANIFEST) or {}).get("tools", [])]
    check("#494 a failed install removes the pin it wrote", "http:secretplug" not in left, (left, out))
    check("#494 a private repository without the key: the message names the key, the secrets file and --edit",
          "GITHUB_TOKEN" in out and "secrets.json" in out and "--edit" in out, out)
    # PR 504 review: on a machine with no toolchain.json a failed add leaves no file behind, and the doctor row is SKIP.
    # Seen failing at the PR head: the file existed as {"tools": [], "pip": []}.
    # The last removal above took the file: it held nothing else. Seen failing: "FAIL plugin remove: the last pin takes toolchain.json with it --
    # {'tools': [], 'pip': []}".
    check("plugin remove: the last pin takes toolchain.json with it", not os.path.exists(toolchain.MANIFEST), lib.read_json(toolchain.MANIFEST, quiet=True))
    write(toolchain.MANIFEST, json.dumps({"_doc": "mine", "tools": [plugins.pin_entry("solo", "owner/solo", SHA)], "pip": []}))
    code, out = run_cli("plugin", "remove", "solo")
    check("plugin remove: a toolchain.json that holds a note of the person's stays", code == 0 and lib.read_json(toolchain.MANIFEST).get("_doc") == "mine", (code, out))
    os.remove(toolchain.MANIFEST)
    code, out = run_cli("plugin", "add", "owner/secretplug")
    check("#494 no toolchain.json before a failed add: none after, the toolchain row is SKIP", code == 1 and not os.path.exists(toolchain.MANIFEST)
          and toolchain.row().level == "SKIP", (code, os.path.exists(toolchain.MANIFEST), toolchain.row()))
    # a pin that was there before a failed re-add stays as it was
    old_pin = plugins.pin_entry("secretplug", "owner/" + "secretplug", "1" * 40, plugins.DEFAULT_KEY)
    plugins._write_pins({"tools": [old_pin], "pip": []})
    code, out = run_cli("plugin", "add", "owner/secretplug@" + "2" * 40)
    left = [(e.get("name"), e.get("version")) for e in (lib.read_json(toolchain.MANIFEST) or {}).get("tools", [])]
    check("#494 control: a failed re-add keeps the earlier pin and says so, with its commit",
          code == 1 and left == [("http:secretplug", "1" * 40)] and "1111111 stays" in out and "no pin" not in out, (code, left, out))
    row = plugins_row(a={"plugins": ["secretplug"]})
    check("plugins row: FAIL naming the repository and the two key classes", row.level == "FAIL" and "owner/secretplug" in row.detail
          and "gh" in row.detail and "classic" in row.detail and "repo" in row.detail, row)

    # 14. `node`: a plugin whose commands are not Python, and the Node it needs. The Node is a fake that rejects what it is not asked for.
    os.remove(os.path.join(TOY, "private"))
    FAKE_NODE = r'''import json, os, re, sys
a = sys.argv[1:]
if a == ["--version"]:
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "node.version")) as fh:
        print(fh.read())
    sys.exit(0)
if not a or a[0].startswith("-") or not os.path.isfile(a[0]):
    sys.exit("fake node: unexpected argv %r" % (a,))
with open(a[0], encoding="utf-8") as fh:
    for said in re.findall(r'^console\.log\((".*")\);$', fh.read(), re.M):
        print(json.loads(said))
'''
    NODE_BIN, BARE = os.path.join(TOY, "node-bin"), os.environ["PATH"]  # BARE holds no Node
    fakebin.script(NODE_BIN, "node", FAKE_NODE)

    def node(found):
        """The Node that is on PATH from here: one that says it is `found`, or with None no Node at all."""
        write(os.path.join(NODE_BIN, "node.version"), found or "")
        os.environ["PATH"] = NODE_BIN + os.pathsep + BARE if found else BARE

    def clean():
        projects_of()
        sysutil.rmtree(os.path.join(lib.MACHINE, "plugins"), ignore_errors=True)
        sysutil.rmtree(os.path.join(lib.MACHINE, "data", "plugins"), ignore_errors=True)
        if os.path.exists(toolchain.MANIFEST):
            os.remove(toolchain.MANIFEST)

    clean()
    for doc in ({"node": "24.12.0"}, {"node": "24.12"}, {"judge": ["judge.ts"]}, {"in_use": ["bin/apex", "in-use"]}):
        plugin_file("formed", doc)
        spec, why = plugins.load("formed")
        check("node: the manifest %s loads" % json.dumps(doc), spec is not None and all(spec.get(k) == v for k, v in doc.items()), why)
    for bad in (24, "24", "v24.1.0", "24.12.0\n", "", ">=24.1", ["24.12"]):
        plugin_file("formed", {"node": bad})
        why = plugins.load("formed")[1]
        check("node %r is refused" % (bad,), why is not None and "node is not a version" in why, why)
    for key in ("judge", "in_use"):
        for bad in (["../x.ts"], ["/x.ts"], "x.ts", [1]):
            plugin_file("formed", {key: bad})
            why = plugins.load("formed")[1]
            check("%s %r is refused" % (key, bad), why is not None and "%s is not a command whose first word is a relative path" % key in why, why)

    # the program is picked by the ending of the file
    clean()
    COMMANDS = (("nts", "busy.ts", 'const who: string = "x";\nconsole.log("run ts");\n', "run ts"),
                ("nmjs", "busy.mjs", 'const who = () => 1;\nconsole.log("run mjs");\n', "run mjs"),
                ("njs", "busy.js", 'const who = () => 1;\nconsole.log("run js");\n', "run js"),
                ("npy", "busy.py", 'print("run py")\n', "run py"), ("nbin", "bin/apex", 'print("run bin")\n', "run bin"))
    for name, rel, text, _ in COMMANDS:
        plugin_file(name, {"busy": [rel]})
        write(os.path.join(plugins.folder(name), rel), text)

    def asked():
        projects_of(**{name: {"plugins": [name]} for name, _, _, _ in COMMANDS})
        running, unanswered, _ = plugins.busy()
        return {p: line for p, _, line in running}, {p: why for p, _, why in unanswered}

    node("v24.12.0")
    said, broke = asked()
    for name, rel, _, line in COMMANDS:
        got = "SyntaxError from Python" if "SyntaxError" in broke.get(name, "") else said.get(name, broke.get(name))
        check("busy of a %s plugin = %s, want its lines" % (os.path.splitext(rel)[1] or rel, got), said.get(name) == line, broke)
    node(None)
    said, broke = asked()
    check("busy without Node: a .ts, .mjs and .js command is NOT RUN, naming Node", all(
        broke.get(n, "").startswith("NOT RUN") and "Node" in broke.get(n, "") for n in ("nts", "nmjs", "njs")), broke)
    check("busy without Node: Python commands answer as before", (said.get("npy"), said.get("nbin")) == ("run py", "run bin"), (said, broke))

    # the versions are compared as numbers
    def node_row():
        fn = ROWS.get("plugin node")
        return fn() if fn else lib.Result("no row", "plugin node", "")

    clean()
    plugin_file("plain", {})
    node("v24.12.0")
    row = node_row()
    check("plugin node: SKIP, NOT RUN, NOT ARMED, when no plugin has the key", row.level == "SKIP" and row.detail.startswith(lib.NOT_ARMED), row)
    for want, found, level in (("24.12.0", "24.12.0", "PASS"), ("24.12.0", "24.12.1", "PASS"), ("24.12.0", "25.0.0", "PASS"),
                               ("24.12.0", "100.0.0", "PASS"), ("24.12", "24.12.0", "PASS"), ("24.12.0", "24.9.0", "FAIL"),
                               ("24.12.0", "22.99.99", "FAIL"), ("24.12.0", "nonsense", "FAIL")):
        plugin_file("toy", {"node": want})
        node("v" + found)
        row = node_row()
        words = {"PASS": "enough", "FAIL": "too old"}
        check("%s for %s = %s, want %s" % (found, want, words.get(row.level, row.level), words[level]), row.level == level, row)
    node("v24.9.0")
    row = node_row()
    check("plugin node: FAIL naming the plugin, both versions and the repair", all(
        t in row.detail for t in ("toy", "24.12.0", "24.9.0", "install Node", "plasma update")), row)
    node(None)
    row = node_row()
    check("plugin node: FAIL without any Node", row.level == "FAIL" and "no Node" in row.detail, row)
    node("v24.12.0")
    row = node_row()
    check("plugin node: PASS says how many plugins it looked at", row.level == "PASS" and "1 plugin(s)" in row.detail, row)

    # the pin and the link stay where Node is too old
    clean()
    A, B, C = "1" * 40, "2" * 40, "3" * 40
    needs = {"plasma-plugin.json": json.dumps({"node": "24.12.0"})}
    for name in ("toy", "fresh"):
        for sha, files in ((A, {"plasma-plugin.json": "{}"}), (B, needs), (C, needs)):
            ARCHIVES["https://github.com/owner/%s/archive/%s.tar.gz" % (name, sha)] = archive("%s-%s" % (name, sha), files)

    def repin(name, sha):
        doc = lib.read_json(toolchain.MANIFEST)
        write(toolchain.MANIFEST, json.dumps(dict(doc, tools=[dict(t, version=sha) if t.get("plugin") == name else t for t in doc["tools"]])))

    def at(name):
        """(the commit the pin names, the commit the link leads to)"""
        link = plugins.folder(name)
        return (plugins.pins().get(name, {}).get("version"), os.path.basename(os.path.realpath(link)) if os.path.lexists(link) else None)

    def stored(name, sha):
        return os.path.isdir(os.path.join(lib.MACHINE, "data", "plugins", name, sha))

    def move(name, sha):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = plugins.move_pin(name, True, sha)
        return code, out.getvalue()

    def named(out, name):
        return any(l.startswith("!") and name in l and "24.12.0" in l and "20.1.0" in l for l in out.splitlines())

    STAYS = getattr(plugins, "STAYS", "no STAYS")
    check("STAYS is neither of move_pin's exit codes", STAYS not in (0, 1, "no STAYS"), STAYS)
    node("v20.1.0")
    run_cli("plugin", "add", "owner/toy@" + A)
    repin("toy", B)  # a pin that came with the stack
    why = plugins.ensure(plugins.pins()["toy"])
    check("plugins/toy points at the %s version, want the old one" % ("old" if at("toy")[1] == A else "new"), at("toy") == (B, A), at("toy"))
    check("ensure says which Node the pin needs and what was found, and keeps the new version on disk",  # its caller names the plugin
          isinstance(why, str) and "24.12.0" in why and "20.1.0" in why and stored("toy", B), (why, stored("toy", B)))
    real_status, plugins.archive_status = plugins.archive_status, lambda url, token: 200
    try:
        lib.unlink(plugins.folder("toy"))  # a pin that came with the stack to a machine that had no version of it
        row = plugins_row(a={"plugins": ["toy"]})
    finally:
        plugins.archive_status = real_status
    check("plugins row: a pin that only waits for its Node says which, not `toolchain --fix`",
          row.level == "FAIL" and "24.12.0" in row.detail and "toolchain --fix" not in row.detail, row)
    lib.replace_symlink(os.path.join(lib.MACHINE, "data", "plugins", "toy", A), plugins.folder("toy"))
    projects_of()
    row = node_row()
    check("plugin node of a pinned version = %s, want FAIL" % row.level, row.level == "FAIL" and "toy" in row.detail and "not linked" in row.detail, row)
    code, out = move("toy", B)
    check("move_pin, a pin that came with the stack: STAYS, the link on the older version", code == STAYS and at("toy") == (B, A) and named(out, "toy"),
          (code, at("toy"), out))
    code, out = move("toy", C)
    check("move_pin to a new version: STAYS, pin and link stay", code == STAYS and at("toy") == (B, A) and named(out, "toy"), (code, at("toy"), out))
    check("move_pin to a new version: what it unpacked is removed again", not stored("toy", C), os.listdir(os.path.join(lib.MACHINE, "data", "plugins", "toy")))
    repin("toy", A)
    code, out = move("toy", B)
    check("move_pin keeps a version that was unpacked before this call", code == STAYS and at("toy") == (A, A) and stored("toy", B), (code, at("toy"), out))

    code, out = run_cli("plugin", "add", "owner/fresh@" + B)
    check("plugin add with a too old Node: exit 1 with the line, no pin, no link, nothing unpacked left",
          code == 1 and named(out, "fresh") and at("fresh") == (None, None) and not stored("fresh", B), (code, at("fresh"), stored("fresh", B), out))
    code, out = run_cli("plugin", "add", "owner/toy@" + C)
    check("plugin add with a too old Node over an earlier pin: the pin and the link stay",
          code == 1 and named(out, "toy") and at("toy") == (A, A) and not stored("toy", C), (code, at("toy"), out))
    node("v24.12.0")
    code, out = run_cli("plugin", "add", "owner/fresh@" + B)
    check("plugin add with a new enough Node links it (control)", code == 0 and at("fresh") == (B, B), (code, at("fresh"), out))
    node(None)
    code, out = move("fresh", B)
    check("move_pin with nothing to move asks no Node and is 0", code == 0 and at("fresh") == (B, B), (code, out))

    # a version whose manifest cannot be read moves as before
    node("v20.1.0")
    D = "4" * 40
    ARCHIVES["https://github.com/owner/toy/archive/%s.tar.gz" % D] = archive("toy-" + D, {"plasma-plugin.json": json.dumps({"node": "24.12.0", "later": 1})})
    code, out = move("toy", D)
    check("a new version whose manifest is refused moves as before", code == 0 and at("toy") == (D, D), (code, at("toy"), out))

    # a folder of the person's own is linked, and told
    mine = os.path.join(TOY, "node-mine")
    write(os.path.join(mine, "plasma-plugin.json"), needs["plasma-plugin.json"])
    code, out = run_cli("plugin", "add", "toy", "--edit", mine)
    check("plugin add --edit with a too old Node: linked, exit 0, and the line says it",
          code == 0 and os.path.realpath(plugins.folder("toy")) == os.path.realpath(mine) and named(out, "toy"), (code, out))
    clean()
finally:
    os.environ["PATH"] = OLD_PATH

sandbox.cleanup(bool(failures))
if failures:
    print("%d FAIL" % len(failures))
    sys.exit(1)
print("ok")
