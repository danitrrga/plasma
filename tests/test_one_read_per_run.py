#!/usr/bin/env python3
"""What a run needs is read once in that run: the walk of the skills folder, each plugin's file, the projects of a session start,
the machine's architecture, a program on PATH, the temporary folders, a question to GitHub, the toy repository of the worktree guard's
probe and the Ponytail probe. Each is counted in a toy world; an answer never outlives a write, so a second sync in the same process sees
a skill added and a plugin's manifest changed between the two, and so does a read outside a run.

Seen failing on the base (2e882a10), every count many times one, e.g. "a sync loads the plugin once -- 17 reads of its file".
Negative control of check 2, with plugins.one_run keeping one dict across runs: "the second sync sees the skill added and the manifest
changed -- [... skills off 2, kept-global 1, perms allow 0)']"."""
import argparse
import builtins
import contextlib
import importlib
import io
import json
import os
import platform
import runpy
import shutil
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.realpath(__file__)))
import sandbox  # noqa: E402

TOY = sandbox.mkdtemp("one-read-")
HOME = os.path.join(TOY, "home")
os.makedirs(HOME)
sandbox.set_home(HOME)
for var in ("CLAUDE_PROJECT_DIR", "PLASMA_WRITE_LOG", "XDG_CONFIG_HOME"):
    os.environ.pop(var, None)
os.environ.update(sandbox.GIT_ENV)

sys.path.insert(0, sandbox.PLASMA)
from plasma import cli, guard, lib, plugins, skills, sync, toolchain  # noqa: E402

sandbox.assert_toy_homes(lib, HOME)

failures = []


def check(label, ok, detail=""):
    if not ok:
        failures.append(label)
        print("FAIL", label, "--", str(detail)[:600])


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)


@contextlib.contextmanager
def patched(obj, name, value):
    before = getattr(obj, name)
    setattr(obj, name, value)
    try:
        yield
    finally:
        setattr(obj, name, before)


@contextlib.contextmanager
def counted(obj, name, key):
    """A list that grows by key(args) at each call of obj.name; a call for which key gives None is not counted."""
    real, seen = getattr(obj, name), []

    def call(*args, **kwargs):
        k = key(*args)
        if k is not None:
            seen.append(k)
        return real(*args, **kwargs)
    with patched(obj, name, call):
        yield seen


SKILLS = os.path.join(lib.STACK, "skills")
MANIFEST = os.path.join(plugins.folder("toy"), "plasma-plugin.json")


def reads():
    """(the walks of the skills folder, the opens of the plugin's file) while the block runs."""
    walks = counted(os, "listdir", lambda p=".": p if os.fspath(p) == SKILLS else None)
    opens = counted(builtins, "open", lambda f, *a: f if isinstance(f, str) and os.path.normpath(f) == os.path.normpath(MANIFEST) else None)
    return walks, opens


sandbox.make_skill(os.path.join(SKILLS, "web"), "one")
for name in ("one", "two", "three"):
    sandbox.make_skill(os.path.join(HOME, ".claude", "skills"), name)
write(os.path.join(plugins.folder("toy"), "run.py"), "print('toy')\n")
write(MANIFEST, json.dumps({"skills": [], "scripts": [], "instructions": "Use the toy."}))
write(os.path.join(lib.STACK, "config", "plasma.json"), json.dumps({"integrations": {}}))
write(os.path.join(lib.STACK, "config", "mcp-registry.json"), json.dumps({"servers": {"srv": {"command": "no-such-program"}}}))
write(os.path.join(lib.STACK, "config", "AGENT-SYSTEM.md"), "# System\n")
PROJECTS = {}
for name in ("first", "second"):
    PROJECTS[name] = os.path.join(TOY, "proj-" + name)
    os.makedirs(PROJECTS[name])
    write(os.path.join(lib.STACK, "config", "projects", name + ".claude.json"),
          json.dumps({"project": name, "project_path": PROJECTS[name], "skills_keep": ["@web"], "plugins": ["toy"]}))


def agent_config():
    """One dry-run of the generator, in this process: what it printed."""
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        sync.agent_config(["--all"])
    return out.getvalue()


def lines(out, project):
    return [l for l in out.split("== %s.claude.json" % project, 1)[-1].split("\n==", 1)[0].splitlines() if "overrides ->" in l]


# 1. one sync walks the skills folder once and loads each plugin once
walks, opens = reads()
with walks as w, opens as o:
    before = agent_config()
check("a sync walks the skills folder once", len(w) == 1, "%d walks" % len(w))
check("a sync loads the plugin once", len(o) == 1, "%d reads of its file" % len(o))
check("both projects were synced", all("kept-global 1" in "".join(lines(before, p)) for p in PROJECTS), before)

# 2. a second sync in the same process sees what was written between the two
sandbox.make_skill(os.path.join(SKILLS, "web"), "two")
write(MANIFEST, json.dumps({"skills": ["three"], "scripts": ["run.py"], "instructions": "Use the toy."}))
after = agent_config()
for p in PROJECTS:
    check("%s: the second sync sees the skill added and the manifest changed" % p,
          "kept-global 3" in "".join(lines(after, p)) and "perms allow 2" in "".join(lines(after, p)), lines(after, p))

# 3. outside a run nothing is kept
plugins.load("toy")
write(MANIFEST, json.dumps({"instructions": "changed"}))
check("a read outside a run sees the file as it is", plugins.load("toy")[0]["instructions"] == "changed", plugins.load("toy"))
sandbox.make_skill(SKILLS, "late")
check("a walk outside a run sees the folder as it is", "late" in skills.leaves(SKILLS)[0], skills.leaves(SKILLS)[0])

# 4. the system doc step loads the plugin once
walks, opens = reads()
with opens as o, patched(sys, "argv", ["sync_system_doc.py", "--all"]), contextlib.redirect_stdout(io.StringIO()) as doc_out:
    try:
        runpy.run_path(os.path.join(sandbox.PLASMA, "scripts", "sync", "sync_system_doc.py"), run_name="__main__")
    except SystemExit:
        pass
check("the system doc step loads the plugin once", len(o) == 1 and "managed projects: 2" in doc_out.getvalue(), "%d reads: %s" % (len(o), doc_out.getvalue()))

# 4b. plasma sync runs both steps in its own process, never through the script's __main__, so the command itself has to open the run.
# Seen failing without it: "plasma sync --all reads inside a run -- 3 walks, 9 reads of the plugin's file" and
# "plasma sync first reads inside a run -- 7 walks, 15 reads of the plugin's file".
for flags in ({"all": True, "project": None}, {"all": False, "project": "first"}):
    label = "plasma sync " + (flags["project"] or "--all")
    walks, opens = reads()
    with walks as w, opens as o, contextlib.redirect_stdout(io.StringIO()) as said:
        cli.cmd_sync(argparse.Namespace(apply=False, **flags))
    check(label + " ran both steps", "== plasma: agent config ==" in said.getvalue() and "managed projects: 2" in said.getvalue(), said.getvalue())
    # the two steps share the run that holds the lock. Seen failing with agent_config opening a fresh one inside it: "plasma sync --all reads
    # once -- 2 walks, 2 reads of the plugin's file". A NAME is looked up in a run of its own, before the lock, so nothing read
    # there is written after it: seen failing with one run over the command, "plasma sync first reads once for the name and once
    # after it -- 1 walks, 1 reads of the plugin's file".
    runs = 2 if flags["project"] else 1
    check(label + " reads once" + (" for the name and once after it" if flags["project"] else ""), len(w) == runs and len(o) == runs,
          "%d walks, %d reads of the plugin's file" % (len(w), len(o)))

# 5. a session start reads the projects once
with counted(lib, "projects", lambda *a: True) as asked, patched(lib, "run", lambda args, **k: subprocess.CompletedProcess(args, 0, "", "")), \
        patched(toolchain, "row", lambda: lib.Result("PASS", "toolchain", "ok")), patched(os, "environ", dict(os.environ, CLAUDE_PROJECT_DIR=PROJECTS["first"])), \
        contextlib.redirect_stdout(io.StringIO()) as said:
    cli.cmd_session_start(None)
check("a session start reads the projects once", len(asked) == 1, "%d reads; it said %s" % (len(asked), said.getvalue()))

# 6. importing plasma.update asks nothing of the machine
r = subprocess.run([sys.executable, "-c", "import platform, sys\nsys.path.insert(0, sys.argv[1])\nplatform.machine = lambda: print('ASKED') or 'x'\n"
                    "from plasma import update\nprint('imported', update.__name__)", sandbox.PLASMA], capture_output=True, text=True)
check("importing plasma.update does not ask platform.machine", r.returncode == 0 and "imported" in r.stdout and "ASKED" not in r.stdout, r.stdout + r.stderr)

# 7. the toolchain check looks each program up once
installs = {"npm:%s" % n: [("1.0.0", False, os.path.join(TOY, "install-" + n))] for n in ("a", "b")}
write(toolchain.MANIFEST, json.dumps({"tools": [{"name": n, "version": "1.0.0", "why": "toy"} for n in installs], "pip": []}))
for rows in installs.values():  # only a program that npm put there is searched for on PATH, and on none this one is a WARN
    write(os.path.join(rows[0][2], "no-such-program"), "")
with patched(toolchain, "mise_state", lambda: (installs, None)), \
        counted(shutil, "which", lambda cmd, *a: cmd if cmd == "no-such-program" else None) as looked:
    results = toolchain.check()[0]
check("both npm tools were looked at", [r.level for r in results if r.name in installs] == ["WARN", "WARN"], results)
check("a check looks each program up once", len(looked) == 1, "%d searches" % len(looked))

# 8. the portable config row works out the temporary folders once
write(os.path.join(lib.STACK, "config", "guard", "first.json"), json.dumps({"_doc": "x"}))
with counted(tempfile, "gettempdir", lambda: True) as asked:
    res = cli.portable_config_row()
check("the portable config row works out the temporary folders once", res.level == "PASS" and len(asked) == 1, "%d times: %s" % (len(asked), res))


# 9. the pr guard row asks GitHub each question once, its errors too, and every row asks again
class Hub:
    """GitHub for one repository with no gate files: every content is a 404. `calls` holds what was asked."""

    def __init__(self):
        self.calls = []

    def __call__(self, method, path, body=None):
        self.calls.append((method, path))
        if path == "repos/o/a":
            return {"permissions": {"admin": True}, "default_branch": "main", "allow_auto_merge": True, "private": True}
        if path.startswith("repos/o/a/contents/"):
            raise guard.GhError(404, "Not Found")
        return []


class Provider:
    name, slug, sha = "toy-gate", "o/gate", "0" * 40
    gate = {"workflow": ".github/workflows/review-gate.yml"}


class Eng:
    def provider(self):
        return Provider()

    def runs_gate(self, repo):
        return False


repo_dir = os.path.join(TOY, "repo")
sandbox.git(TOY, "init", "-q", repo_dir)
sandbox.git(repo_dir, "remote", "add", "origin", "https://github.com/o/a.git")
hub = Hub()


def twice(repo, ask, eng, pr=False):
    """guard.plan as far as this row needs it: the repository and a file that is not there, each asked twice."""
    for _ in range(2):
        ask("GET", "repos/o/a")
        check("a file that is not there is None both times", guard._text(ask, "repos/o/a", "x", "main") is None)
    return [], []


projects = {"a": {"project_path": repo_dir, "default_branch_protected": True}}
with patched(guard, "plan", twice), patched(cli, "_guard_pr_problems", lambda *a: []):
    cli.pr_guard_row(projects=projects, plugins_root=os.path.join(TOY, "none"), gh=hub, eng=Eng())
    one = list(hub.calls)
    cli.pr_guard_row(projects=projects, plugins_root=os.path.join(TOY, "none"), gh=hub, eng=Eng())
check("the row asks each question once", sorted(one) == sorted(set(one)) and len(one) == 2, one)
check("the next row asks again", len(hub.calls) == 2 * len(one), hub.calls)

# 10. the worktree guard's toy repository is built once, and each project's own command is probed in it
for name, path in PROJECTS.items():
    sandbox.git(TOY, "init", "-q", path)  # the guard wants a checkout
    write(os.path.join(lib.STACK, "config", "projects", name + ".claude.json"), json.dumps(
        {"project": name, "project_path": path, "worktree_guard": True,
         "hooks": {e: [{"hooks": [lib.hook_fields(lib.hook_command("python3", os.path.join(lib.ROOT, "hooks", "ponytail_subagent.py"), isolate=True))]}]
                   for e in ("SubagentStart", "UserPromptSubmit")}}))
    write(os.path.join(path, ".claude", "settings.local.json"), json.dumps({"hooks": {"PreToolUse": [
        {"matcher": cli.WT_MATCHER, "hooks": [skills.canonical_hook(skills.guard_command(name, cli.WT_SCRIPT))]}]}}))


def argv_of(*args):
    a = args[0]
    return a if isinstance(a, str) else " ".join(a)


with counted(subprocess, "run", lambda *a: argv_of(*a)) as ran:
    rows = cli.worktree_guard_smoke()
built = [a for a in ran if "worktree add" in a]
probed = [a for a in ran if "worktree_guard.py" in a]
check("the worktree guard passes for each project", [r.level for r in rows] == ["PASS", "PASS"], rows)
check("the toy repository is built once", len(built) == 1, built)
check("each project's own command is probed", all(sum("--project %s" % n in a for a in probed) == 2 for n in PROJECTS), probed)

# 11. the same Ponytail hooks are probed once, and each project gets its row. The toy HOME has no Ponytail, so the first probe of the
# hooks fails and they are not asked anything else: one run of the hook is the whole probe.
with counted(subprocess, "run", lambda *a: argv_of(*a) if "ponytail_subagent.py" in argv_of(*a) else None) as ran:
    rows = cli.ponytail_row()
check("each project gets its Ponytail row", [(r.name, r.level) for r in rows] == [("ponytail first", "FAIL"), ("ponytail second", "FAIL")], rows)
check("the same Ponytail hooks are probed once", len(ran) == 1, "%d runs: %s" % (len(ran), ran))

# 12. a sync that waited for another one writes what config/plasma.json holds once the lock is its own. Seen failing without the second
# reading: "a key written while the sync waited for the lock is in settings.json -- {'hooks': ..." and the same for the hook row.
LATE = {"integrations": {}, "user_settings": {"toyKey": True}, "user_hooks": [
    {"event": "Stop", "command": "python3 <ROOT>/toy/late_row.py", "timeout": 10, "marker": "late_row.py", "matcher": None, "agents": ["claude"]}]}
real_lock = lib.lock
write(os.path.join(lib.MACHINE, "credentials", "secrets.json"), "{}")  # the toy HOME's: an apply without it fails


@contextlib.contextmanager
def waited(*a, **k):
    write(os.path.join(lib.STACK, "config", "plasma.json"), json.dumps(LATE))  # what was written while this run waited
    with real_lock(*a, **k):
        yield


def apply_all():
    with patched(lib, "may_write", lambda: (True, "")), contextlib.redirect_stdout(io.StringIO()) as said:
        code = cli.cmd_sync(argparse.Namespace(apply=True, all=True, project=None))
    with open(os.path.join(HOME, ".claude", "settings.json"), encoding="utf-8") as fh:
        return code, said.getvalue(), json.load(fh)


with patched(lib, "lock", waited):
    code, said, user = apply_all()
check("the sync that waited ran (control)", code == 0, [l for l in said.splitlines() if "!" in l or "failed" in l])
check("a key written while the sync waited for the lock is in settings.json", user.get("toyKey") is True, user)
check("and so is the hook row", "late_row.py" in json.dumps(user.get("hooks")), user)
with counted(importlib, "reload", lambda m: m.__name__) as loaded:
    apply_all()
check("nothing is loaded again when nothing changed", loaded == [], loaded)

if failures:
    print("%d check(s) failed" % len(failures))
    sys.exit(1)
print("ok")
