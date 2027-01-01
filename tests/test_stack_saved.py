#!/usr/bin/env python3
"""What a plasma command writes into the stack ends up in git (plasma/stacksave.py, called from main() of plasma/cli.py, and the
`stack saved` row of plasma doctor).

In-process against a toy HOME: the stack is a clone of a local bare repository, `gh` is a fake that keeps its pull requests in a file
(it takes the arguments of gh 2.106.0 that plasma gives, and refuses any other), and gitleaks is the real one, copied alone into the
toy PATH (no mise, which would fetch it under the toy HOME).

Seen failing before the code: "ImportError: cannot import name 'stacksave' from 'plasma'".
"""
import contextlib
import io
import json
import os
import shutil
import subprocess
import sys
import argparse

sys.path.insert(0, os.path.dirname(os.path.realpath(__file__)))
import fakebin  # noqa: E402
import sandbox  # noqa: E402

TOY = sandbox.mkdtemp("stack-saved-")
HOME = os.path.join(TOY, "home")
os.makedirs(HOME)
sandbox.set_home(HOME)
for var in ("CLAUDE_PROJECT_DIR", "PLASMA_WRITE_LOG", "PLASMA_STACK_SAVE"):
    os.environ.pop(var, None)
os.environ.update(sandbox.GIT_ENV)
os.environ.update(GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@example.test", GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@example.test")
sys.argv = sys.argv[:1]
sys.path.insert(0, sandbox.PLASMA)
from plasma import cli, lib, stacksave, sysutil, update  # noqa: E402

sandbox.assert_toy_homes(lib, HOME)
lib.may_write = lambda: (True, "")  # this checkout is not the toy machine's installed one


def real_gitleaks():
    """The gitleaks program itself on this machine's PATH, not a shim of mise."""
    for d in os.environ["PATH"].split(os.pathsep):
        p = os.path.realpath(os.path.join(d, "gitleaks.exe" if os.name == "nt" else "gitleaks"))
        if os.path.isfile(p) and os.path.getsize(p) > 1 << 20 and "shims" not in d and os.path.basename(p).startswith("gitleaks"):
            return p


GITLEAKS = real_gitleaks()
if not GITLEAKS:
    sandbox.not_run("no gitleaks program on PATH")
BIN = os.path.join(TOY, "bin")
NOTOOLS = os.path.join(TOY, "empty")
os.makedirs(NOTOOLS)
if os.name == "nt":  # git for Windows needs its own folders beside it: the machine's PATH less the folders that hold one of the tools
    BASE_PATH = os.pathsep.join(d for d in os.environ["PATH"].split(os.pathsep)
                                if not any(os.path.exists(os.path.join(d, n + e)) for n in ("gh", "gitleaks", "mise") for e in (".exe", ".cmd")))
else:
    BASE_PATH = fakebin.path_with(os.path.join(TOY, "tools"), ("git",))
LEAKS = os.path.join(TOY, "leaks")
os.makedirs(LEAKS)
shutil.copy(GITLEAKS, os.path.join(LEAKS, os.path.basename(GITLEAKS)))
os.chmod(os.path.join(LEAKS, os.path.basename(GITLEAKS)), 0o755)
PRS = os.path.join(TOY, "prs.json")
fakebin.script(BIN, "gh", """import json, sys
PRS = %r
a = sys.argv[1:]
with open(PRS) as f:
    doc = json.load(f)
def opt(name):
    return a[a.index(name) + 1]
if doc.get("fail") == a[1]:
    sys.exit("gh: HTTP 403: rate limit")
if a[:2] == ["pr", "list"] and opt("--state") == "all" and opt("--json") == "url,state,mergeCommit":
    fields = opt("--json").split(",")
    print(json.dumps([{k: p.get(k) for k in fields} for p in doc["prs"] if p["head"] == opt("--head")]))
elif a[:2] == ["pr", "create"] and all(x in a for x in ("--base", "--head", "--title", "--body")):
    url = "https://github.example.test/o/stack/pull/%%d" %% (len(doc["prs"]) + 1)
    doc["prs"].append({"url": url, "state": "OPEN", "head": opt("--head"), "base": opt("--base")})
    with open(PRS, "w") as f:
        json.dump(doc, f)
    print(url)
else:
    sys.exit("fake gh: not a command it knows: %%s" %% a)
""" % PRS)


def tools(gh=True, leaks=True):
    os.environ["PATH"] = os.pathsep.join([BIN] * gh + [LEAKS] * leaks + [NOTOOLS, BASE_PATH])


failures, looked = [], [0]


def check(label, got, want):
    looked[0] += 1
    if got != want:
        failures.append("%s: got %r, want %r" % (label, got, want))


def git(cwd, *args):
    return sandbox.git(cwd, *args).rstrip("\n")


def put(root, rel, text):
    path = os.path.join(root, *rel.split("/"))
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def read(root, rel):
    with open(os.path.join(root, *rel.split("/")), encoding="utf-8") as f:
        return f.read()


def status(repo):
    return sorted(git(repo, "status", "--porcelain", "-uall").splitlines())


class World:
    """A bare remote, the stack cloned from it as ~/stack, and a second clone that plays GitHub and the other machine."""
    count = 0

    def __init__(self, protected=False, files=None, repo=True):
        World.count += 1
        base = os.path.join(TOY, "w%d" % World.count)
        self.remote, self.stack, self.other = os.path.join(base, "remote.git"), os.path.join(base, "stack"), os.path.join(base, "other")
        lib.STACK = self.stack
        lib.SETTINGS = os.path.join(self.stack, "config", "plasma.json")
        lib.PROJECTS = os.path.join(self.stack, "config", "projects")
        with contextlib.suppress(FileNotFoundError):  # a machine has one stack: each world starts with nothing remembered
            os.remove(os.path.join(lib.STATE, stacksave.LEFT))
        files = dict({"config/plasma.json": "{}\n", "config/a.json": "1\n2\n3\n4\n5\n", "config/b.json": "b\n", ".gitignore": "*.ignored\n"},
                     **(files or {}))
        if protected:
            files[".claude/plasma-project.json"] = '{"default_branch_protected": true}\n'
        with open(PRS, "w") as f:
            json.dump({"prs": []}, f)
        if not repo:
            for rel, text in files.items():
                put(self.stack, rel, text)
            return
        os.makedirs(self.remote)
        git(self.remote, "init", "-q", "--bare")
        seed = os.path.join(base, "seed")
        os.makedirs(seed)
        git(seed, "init", "-q")
        git(seed, "config", "core.autocrlf", "false")
        for rel, text in files.items():
            put(seed, rel, text)
        git(seed, "add", ".")
        git(seed, "commit", "-q", "-m", "seed")
        git(seed, "push", "-q", self.remote, "HEAD:master")
        for clone in (self.stack, self.other):
            git(base, "clone", "-q", "-c", "core.autocrlf=false", self.remote, clone)

    def head(self):
        return git(self.stack, "rev-parse", "HEAD")

    def branches(self):
        return git(self.remote, "for-each-ref", "--format=%(refname:short)", "refs/heads/plasma-saved/").split()

    def branch(self):
        """The branch of the newest pull request, without one the remote's plasma-saved/ branch, or None."""
        prs, found = self.prs(), self.branches()
        return prs[-1]["head"] if prs else found[0] if found else None

    def shows(self, rev, rel):
        """What the remote's `rev` holds at `rel`, or None."""
        try:
            return subprocess.run(["git", "--git-dir=" + self.remote, "show", "%s:%s" % (rev, rel)], capture_output=True, text=True,
                                  check=True).stdout
        except subprocess.CalledProcessError:
            return None

    def prs(self):
        with open(PRS) as f:
            return json.load(f)["prs"]

    def merge(self, squash=False):
        """GitHub merges the open pull request: master of the remote takes its branch, and the pull request reads MERGED."""
        branch = [p["head"] for p in self.prs() if p["state"] == "OPEN"][-1]
        git(self.other, "fetch", "-q")
        git(self.other, "checkout", "-q", "master")
        git(self.other, "merge", "-q", "--ff-only", "origin/master")
        if squash:
            git(self.other, "merge", "-q", "--squash", "origin/" + branch)
            git(self.other, "commit", "-q", "-m", "squashed")
        else:
            git(self.other, "merge", "-q", "--no-ff", "-m", "merged", "origin/" + branch)
        git(self.other, "push", "-q")
        oid = git(self.other, "rev-parse", "HEAD")
        with open(PRS) as f:
            doc = json.load(f)
        for p in doc["prs"]:
            if p["state"] == "OPEN":
                p["state"], p["mergeCommit"] = "MERGED", {"oid": oid}
        with open(PRS, "w") as f:
            json.dump(doc, f)


def run(writes=(), deletes=(), cmd="config", code=0, raises=None, **args):
    """(exit code, output) of a command that writes `writes` ({rel: text}) and deletes `deletes` as the engine does, inside the save."""
    def fn():
        for rel, text in dict(writes).items():
            lib.write_text(os.path.join(lib.STACK, *rel.split("/")), text)
        for rel in deletes:
            lib.unlink(os.path.join(lib.STACK, *rel.split("/")))
        if raises:
            raise raises
        return code
    a = argparse.Namespace(cmd=cmd, **args)
    out = io.StringIO()
    got = None
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
        try:
            got = stacksave.around(a, lambda: fn())
        except (RuntimeError, KeyboardInterrupt):
            got = "raised"
        except SystemExit as e:
            got = e.code
    return got, out.getvalue().strip()


tools()

# unprotected: a modified, a new and a deleted file are committed and pushed, what is not ignored only
w = World()
code, out = run({"config/a.json": "new\n", "config/projects/p.claude.json": "{}\n", "config/x.ignored": "i\n"}, ["config/b.json"])
check("unprotected: exit code and line", (code, out),
      (0, "saved  config/a.json, config/b.json, config/projects/p.claude.json (committed and pushed)"))
check("unprotected: the remote has them", (w.shows("master", "config/a.json"), w.shows("master", "config/b.json"),
      w.shows("master", "config/projects/p.claude.json"), w.shows("master", "config/x.ignored")), ("new\n", None, "{}\n", None))
check("unprotected: the stack is clean", status(w.stack), [])

# somebody's unsaved file is left out and named; somebody's staged file stays staged. With every written file committed:
# "somebody's file: not committed: got "half done\nand plasma's\n", want '1\n2\n3\n4\n5\n'".
w = World()
put(w.stack, "config/a.json", "half done\n")
put(w.stack, "config/staged.json", "staged\n")
git(w.stack, "add", "config/staged.json")
code, out = run({"config/a.json": "half done\nand plasma's\n", "config/b.json": "mine\n"})
check("somebody's file: the lines", out.splitlines(),
      ["! not saved: config/a.json held unsaved changes before this command, so it is yours to commit",
       "saved  config/b.json (committed and pushed)"])
check("somebody's file: not committed", w.shows("master", "config/a.json"), "1\n2\n3\n4\n5\n")
check("somebody's staged file stays staged", status(w.stack), [" M config/a.json", "A  config/staged.json"])

# the exception: `sync --apply NAME` ends a hand edit of that project file, and only that file
w = World(files={"config/projects/app.claude.json": "{}\n"})
put(w.stack, "config/projects/app.claude.json", '{"project": "app"}\n')
put(w.stack, "config/a.json", "half done\n")
code, out = run(cmd="sync", apply=True, project="app")
check("sync --apply NAME: the hand edit is saved", (out, status(w.stack)),
      ("saved  config/projects/app.claude.json (committed and pushed)", [" M config/a.json"]))

# no push over local commits, none without an upstream
w = World()
git(w.stack, "commit", "-q", "--allow-empty", "-m", "local work")
code, out = run({"config/b.json": "2\n"})
check("local commits before: committed, not pushed", out,
      "saved  config/b.json (committed, not pushed: the branch had local commits before)")
git(w.stack, "branch", "--unset-upstream")
code, out = run({"config/b.json": "3\n"})
check("no upstream: committed, not pushed", out, "saved  config/b.json (committed, not pushed: the branch has no upstream)")

# a failing push keeps the exit code
w = World()
git(w.stack, "remote", "set-url", "origin", os.path.join(TOY, "nowhere.git"))
code, out = run({"config/b.json": "2\n"}, code=3)
check("a failing push: exit code and line", (code, out.startswith("saved  config/b.json (committed, not pushed: ")), (3, True))

# nothing is saved after an exception; a SystemExit is an exit code like any other; no git repository says nothing
w = World()
code, out = run({"config/b.json": "2\n"}, raises=RuntimeError("boom"))
check("after an exception", (code, out, status(w.stack)), ("raised", "", [" M config/b.json"]))
code, out = run({"config/a.json": "2\n"}, raises=SystemExit(1))
check("after sys.exit", (code, out), (1, "saved  config/a.json (committed and pushed)"))
World(repo=False)
code, out = run({"config/b.json": "2\n"})
check("no git repository: silent", (code, out), (0, ""))

# detached HEAD and a merge in progress
w = World()
git(w.stack, "checkout", "-q", "--detach")
code, out = run({"config/b.json": "2\n"})
check("detached HEAD", out, "! not saved: config/b.json: the stack is on a detached HEAD")
w = World()
put(w.stack, ".git/MERGE_HEAD", w.head() + "\n")
code, out = run({"config/b.json": "2\n"})
check("merge in progress", out, "! not saved: config/b.json: a merge or a rebase is in progress in the stack")

# a secret is not saved, and its value is not printed. Built here, so that no token-shaped literal sits in this file.
# Without the scan: "a secret in skills/s/SKILL.md: the file is named, the value is not printed: got (False, False, 0), want (True,
# False, 0)", and the commit holds the file.
TOKEN = "gh" + "p_" + "R7mQ2xKd9LpW4vTz8NbC3yHf6JsA1eUg5oXi"
for rel, text in (("skills/s/SKILL.md", "the token is %s\n" % TOKEN), ("skills/s/uv.lock", "token = \"%s\"\n" % TOKEN)):
    w = World()
    code, out = run({rel: text, "config/b.json": "2\n"})
    check("a secret in %s: that file stays out" % rel, (w.shows("master", rel), w.shows("master", "config/b.json")), (None, "2\n"))
    check("a secret in %s: the file is named, the value is not printed" % rel,
          (out.startswith("! not saved: %s holds a secret" % rel), TOKEN in out, code), (True, False, 0))
w = World()
registry = json.dumps({"servers": {"s": {"command": "x", "env": {"API_KEY": "literal-value"}}}}) + "\n"
code, out = run({"config/mcp-registry.json": registry})
check("a literal secret of the registry", (out, "literal-value" in out, w.shows("master", "config/mcp-registry.json")),
      ("! not saved: config/mcp-registry.json holds a secret written out at servers.s.env.API_KEY; write it as ${VAR}", False, None))

# no gitleaks
w = World()
tools(leaks=False)
code, out = run({"config/b.json": "2\n"})
check("no gitleaks", (out.startswith("! not saved: config/b.json: no gitleaks"), w.shows("master", "config/b.json")), (True, "b\n"))
tools()

# protected: the checkout, its index and its branch stay; a branch and one pull request carry the files; a second save goes on top
w = World(protected=True)
before = w.head()
put(w.stack, "config/staged.json", "staged\n")
git(w.stack, "add", "config/staged.json")
code, out = run({"config/a.json": "new\n"}, ["config/b.json"])
branch = w.branch()
url = "https://github.example.test/o/stack/pull/1"
check("protected: the line", (code, out), (0, "saved  config/a.json, config/b.json in pull request %s (merge it)" % url))
check("protected: no local commit, the index and the files stay", (w.head(), status(w.stack)),
      (before, [" D config/b.json", " M config/a.json", "A  config/staged.json"]))
check("protected: the branch", (w.shows(branch, "config/a.json"), w.shows(branch, "config/b.json"), w.shows(branch, "config/staged.json"),
      git(w.remote, "rev-parse", branch + "^"), w.shows("master", "config/a.json")), ("new\n", None, None, before, "1\n2\n3\n4\n5\n"))
first = git(w.remote, "rev-parse", branch)
code, out = run({"config/c.json": "c\n"})
check("a second save: on the open pull request", (len(w.prs()), git(w.remote, "rev-parse", branch + "^"), w.shows(branch, "config/a.json"),
      w.shows(branch, "config/c.json"), out), (1, first, "new\n", "c\n", "saved  config/c.json in pull request %s (merge it)" % url))
code, out = run({"config/a.json": "newer\n"})
check("a file that waits in the pull request is saved again", (w.shows(branch, "config/a.json"), out.split()[1]), ("newer\n", "config/a.json"))

# a start again after it was merged, and `plasma update`'s move of the stack to the merged commit works
for squash in (False, True):
    label = "squash" if squash else "merge commit"
    w = World(protected=True)
    old = w.head()
    run({"config/a.json": "new\n"})
    w.merge(squash)
    git(w.stack, "fetch", "-q")
    new = git(w.stack, "rev-parse", "origin/master")
    check("%s: the stack moves to the merged commit" % label, (update.move_stack(old, new), w.head(), status(w.stack)), (None, new, []))
    code, out = run({"config/b.json": "2\n"})
    check("%s: a start again from HEAD, a new pull request" % label,
          (len(w.prs()), git(w.remote, "rev-parse", w.branch() + "^"), w.shows(w.branch(), "config/b.json"), out.split()[0]),
          (2, new, "2\n", "saved"))

# HEAD behind the upstream does not undo the upstream's change. With the branch built on the upstream's newest commit:
# "behind the upstream: both changes are in master: got '1\n2\n3\n4\nmine\n', want 'theirs\n2\n3\n4\nmine\n'".
w = World(protected=True)
put(w.other, "config/a.json", "theirs\n2\n3\n4\n5\n")
git(w.other, "commit", "-q", "-am", "the other machine")
git(w.other, "push", "-q")
git(w.stack, "fetch", "-q")
run({"config/a.json": "1\n2\n3\n4\nmine\n"})
w.merge()
check("behind the upstream: both changes are in master", w.shows("master", "config/a.json"), "theirs\n2\n3\n4\nmine\n")

# a protected stack on another branch
w = World(protected=True)
git(w.stack, "checkout", "-q", "-b", "side")
code, out = run({"config/b.json": "2\n"})
check("protected, another branch", (out, w.branch()), ("! not saved: config/b.json: the stack is on side, not on its default branch master", None))
# which commands save, and a child of one does not
def ns(cmd, **kw):
    return argparse.Namespace(cmd=cmd, **kw)


def writing(cmd):
    return ns(cmd, names=[], verb="add", apply=True, check=False, md=False, dry_run=False, all=False, project="a")


check("the commands that save", [cli.saves_stack(writing(c)) for c in cli.WRITERS + ("sync",)], [True] * 10)
check("sync saves only as sync --apply NAME", [cli.saves_stack(ns("sync", apply=x, project=p)) for x, p in ((False, "a"), (True, None))],
      [False, False])
check("session-start and doctor never save", [cli.saves_stack(ns(c)) for c in ("session-start", "doctor")], [False, False])
os.environ["PLASMA_STACK_SAVE"] = "1"
check("a child never saves", cli.saves_stack(writing("config")), False)
del os.environ["PLASMA_STACK_SAVE"]

# through main(): an import is saved, its dry-run is not; the write log of a caller still gets every line
w = World()
source = os.path.join(TOY, "source")
put(source, "skills/web/x/SKILL.md", "x\n")
log = os.path.join(TOY, "caller.log")


def plasma(*argv):
    out = io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
        code = cli.main(list(argv))
    return code, out.getvalue()


code, out = plasma("import", source, "--group", "web")
check("a dry-run saves nothing", (code, "saved" in out, status(w.stack)), (0, False, []))
os.environ["PLASMA_WRITE_LOG"] = log
code, out = plasma("import", source, "--group", "web", "--apply")
check("import through main: saved", (code, out.strip().splitlines()[-1], status(w.stack)),
      (0, "saved  config/imports.json, skills/web/x/SKILL.md (committed and pushed)", []))
check("the caller's write log", (os.environ.get("PLASMA_WRITE_LOG"), "SKILL.md" in read(TOY, "caller.log")), (log, True))
del os.environ["PLASMA_WRITE_LOG"]


# the doctor row
def row():
    r = stacksave.row()
    return r.level, r.name, r.detail


w = World(repo=False)
check("doctor: no git repository", row()[:2], ("SKIP", "stack saved"))
w = World(protected=True)
check("doctor: all saved", row(), ("PASS", "stack saved", "looked at 5 file(s), each is saved"))
run({"config/a.json": "new\n"})
check("doctor: one waits in the pull request", row(), ("PASS", "stack saved", "looked at 5 file(s), each is saved, 1 waiting in the pull request"))
for i in range(7):
    put(w.stack, "config/n%d.json" % i, "n\n")
check("doctor: files not saved", row(), ("WARN", "stack saved",
      "not saved: config/n0.json, config/n1.json, config/n2.json, config/n3.json, config/n4.json +2 more -- "
      "plasma sync --apply NAME saves a project file, git the rest"))
# The doctor that `plasma init` and `plasma update` run is read before their files are saved. Red: "doctor inside a command that saves:
# got ('WARN', 'stack saved'), want ('SKIP', 'stack saved')".
os.environ["PLASMA_STACK_SAVE"] = "1"
check("doctor inside a command that saves", row()[:2], ("SKIP", "stack saved"))
del os.environ["PLASMA_STACK_SAVE"]
check("doctor: the row is registered", [c().name for n, c, _ in cli.CHECKS if n == "stack saved"], ["stack saved"])

# ---- what a save leaves on disk is remembered (review F5, F1, F6) ----
MOVED = ("its pull request has other commits now: merge it and run `plasma update`, the next save takes this along "
         "(an undo has to be made again)")
ORIGINAL = "1\n2\n3\n4\n5\n"

# F5 (a): one save that does not happen does not make the file the person's for good.
w = World()
tools(leaks=False)
run({"config/b.json": "2\n"})
tools()
check("F5: not saved once, the doctor says so", row()[0], "WARN")
code, out = run({"config/a.json": "2\n"})
check("F5: the next save takes what was left", (out, status(w.stack)), ("saved  config/a.json, config/b.json (committed and pushed)", []))
# and a file that the person then edits is theirs again
tools(leaks=False)
run({"config/b.json": "3\n"})
tools()
put(w.stack, "config/b.json", "3 and mine\n")
code, out = run({"config/b.json": "3 and mine\nand plasma's\n"})
check("F5: the person's edit on top of it is theirs", out,
      "! not saved: config/b.json held unsaved changes before this command, so it is yours to commit")
code, out = run({"config/b.json": "3 and mine\nand plasma's again\n"})
check("F5: and stays theirs", out, "! not saved: config/b.json held unsaved changes before this command, so it is yours to commit")

# F5 (b): merged and not pulled yet is saved, not a WARN, and the next command may write the file again.
w = World(protected=True)
run({"config/a.json": "new\n"})
w.merge()
check("F5: merged upstream and not pulled: no WARN", row()[0], "PASS")

# F1: undoing a change while its pull request is open is saved, or the merge brings the change back.
w = World(protected=True)
old = w.head()
run({"config/a.json": "ON\n"})
code, out = run({"config/a.json": ORIGINAL})
url = "https://github.example.test/o/stack/pull/1"
check("F1: the undo is put on the pull request", (w.shows(w.branch(), "config/a.json"), out, len(w.prs())),
      (ORIGINAL, "saved  config/a.json in pull request %s (merge it)" % url, 1))
w.merge()
git(w.stack, "fetch", "-q")
check("F1: after the merge the undone change stays undone", (update.move_stack(old, git(w.stack, "rev-parse", "origin/master")),
      read(w.stack, "config/a.json")), (None, ORIGINAL))
# undone by hand: the doctor does not say saved, and the next save puts it back
w = World(protected=True)
run({"config/a.json": "ON\n"})
put(w.stack, "config/a.json", ORIGINAL)
check("F1: the doctor after an undo", row()[0], "WARN")
run({"config/b.json": "2\n"})
check("F1: the next save puts it back", (w.shows(w.branch(), "config/a.json"), w.shows(w.branch(), "config/b.json"), row()[0]),
      (ORIGINAL, "2\n", "PASS"))

# undone after the pull request was closed: nothing is left to save or to propose.
w = World(protected=True)
run({"config/a.json": "ON\n"})
with open(PRS) as f:
    doc = json.load(f)
doc["prs"][0]["state"] = "CLOSED"
with open(PRS, "w") as f:
    json.dump(doc, f)
code, out = run({"config/a.json": ORIGINAL})
check("F1: undone, the pull request closed", (out, len(w.prs()), row()[0]), ("", 1, "PASS"))
code, out = run({"config/b.json": "2\n"})
check("F1: the command after it is saved", (out, len(w.prs()), w.shows(w.branch(), "config/b.json")),
      ("saved  config/b.json in pull request https://github.example.test/o/stack/pull/2 (merge it)", 2, "2\n"))

# F6: a pull request closed without a merge: its files go with the next one.
w = World(protected=True)
run({"config/a.json": "new\n"})
with open(PRS) as f:
    doc = json.load(f)
doc["prs"][0]["state"] = "CLOSED"
with open(PRS, "w") as f:
    json.dump(doc, f)
code, out = run({"config/b.json": "2\n"})
check("F6: the closed one's files are carried", (w.shows(w.branch(), "config/a.json"), w.shows(w.branch(), "config/b.json"), len(w.prs()), row()[0]),
      ("new\n", "2\n", 2, "PASS"))

# F2: the person's unpushed commits never go into a pull request.
w = World(protected=True)
put(w.stack, "notes.md", "private\n")
git(w.stack, "add", "notes.md")
git(w.stack, "commit", "-q", "-m", "local")
code, out = run({"config/b.json": "2\n"})
check("F2: refused, nothing leaves the machine", (w.branch(), out),
      (None, "! not saved: config/b.json: the stack has commits its upstream lacks, and a pull request from it would publish them: push or drop them first"))

# F3: one entry of .gitleaksignore hides that finding only.
w = World(files={".gitleaksignore": "skills/s/package-lock.json:generic-api-key:1\nskills/s/package-lock.json:github-pat:1\n"})
code, out = run({"skills/s/package-lock.json": "token = \"%s\"\n" % TOKEN})
check("F3: the listed line is let through", (out, w.shows("master", "skills/s/package-lock.json") is not None),
      ("saved  skills/s/package-lock.json (committed and pushed)", True))
w = World(files={".gitleaksignore": "skills/s/package-lock.json:generic-api-key:1\nskills/s/package-lock.json:github-pat:1\n"})
code, out = run({"skills/s/package-lock.json": "a\nb\nc\nd\ntoken = \"%s\"\n" % TOKEN})
check("F3: a new secret in the same file is not", (out.startswith("! not saved: skills/s/package-lock.json holds a secret"), w.shows("master", "skills/s/package-lock.json")),
      (True, None))
w = World(files={".gitleaksignore": "skills/s/package-lock.json:generic-api-key:1\nskills/s/package-lock.json:github-pat:1\n"})
code, out = run({"package-lock.json": "token = \"%s\"\n" % TOKEN})
check("F3: nor another file whose name ends the entry", w.shows("master", "package-lock.json"), None)

# F4: what is committed is what was scanned.
scan = stacksave._scan
for protected in (False, True):
    w = World(protected=protected)
    put(w.stack, "config/staged.json", "staged\n")
    git(w.stack, "add", "config/staged.json")

    def late(*args, _w=w):
        frozen = scan(*args)
        put(_w.stack, "config/b.json", "the token is %s\n" % TOKEN)
        return frozen

    stacksave._scan = late
    run({"config/b.json": "2\n"})
    stacksave._scan = scan
    check("F4 protected=%s: the scanned bytes are saved" % protected, w.shows(w.branch() if protected else "master", "config/b.json"), "2\n")
    check("F4 protected=%s: the disk and the staged file stay" % protected,
          (TOKEN in read(w.stack, "config/b.json"), "A  config/staged.json" in status(w.stack)), (True, True))

# F7: with --json stdout is the command's alone.
w = World()
err, out_ = io.StringIO(), io.StringIO()
with contextlib.redirect_stdout(out_), contextlib.redirect_stderr(err):
    stacksave.around(argparse.Namespace(cmd="config", json=True), lambda: lib.write_text(os.path.join(lib.STACK, "config", "b.json"), "2\n"))
check("F7: --json", (out_.getvalue(), err.getvalue().strip()), ("", "saved  config/b.json (committed and pushed)"))

# F8: the time limit holds with a grandchild that keeps the pipes. The child waits on its own child far longer than the limit, and
# the check is that the call did not wait for it: the grandchild never gets to write its file.
done = os.path.join(TOY, "grandchild-done")
grand = "import time; time.sleep(20); open(%r, 'w').close()" % done
stacksave.TIMEOUT, limit = 3, stacksave.TIMEOUT
try:
    stacksave._run([sys.executable, "-c", "import subprocess, sys; subprocess.run([sys.executable, '-c', %r])" % grand], TOY)
    said = "returned"
except stacksave.Unsaved:
    said = "unsaved"
stacksave.TIMEOUT = limit
check("F8: the whole group ends at the limit", (said, os.path.exists(done)), ("unsaved", False))

# F9: a push that failed once goes with the next save.
w = World()
git(w.stack, "remote", "set-url", "origin", os.path.join(TOY, "nowhere.git"))
run({"config/b.json": "2\n"})
git(w.stack, "remote", "set-url", "origin", w.remote)
code, out = run({"config/a.json": "2\n"})
check("F9: plasma's own unpushed commit is pushed with the next", (out, w.shows("master", "config/b.json"), w.shows("master", "config/a.json")),
      ("saved  config/a.json (committed and pushed)", "2\n", "2\n"))

# F10: Ctrl+C during the save leaves the command's exit code.
w = World()


def interrupted(*args):
    raise KeyboardInterrupt


stacksave._scan = interrupted
code, out = run({"config/b.json": "2\n"}, code=3)
stacksave._scan = scan
check("F10: interrupted", (code, out), (3, "! not saved: interrupted"))

# A Ctrl+C during the push: the commit is made, and the line says so. Before: "interrupted push: got (3, '! not saved: interrupted')".
w = World()
real_try_ = stacksave._try


def cut_push(*args, **kw):
    if args[0] == "push":
        raise KeyboardInterrupt
    return real_try_(*args, **kw)


stacksave._try = cut_push
code, out = run({"config/b.json": "2\n"}, code=3)
stacksave._try = real_try_
check("interrupted push", (code, out), (3, "saved  config/b.json (committed, not pushed: interrupted)"))

# F11: a folder of the stack that is its own repository is named, not passed over.
w = World()
os.makedirs(os.path.join(w.stack, "skills", "n"))
git(os.path.join(w.stack, "skills", "n"), "init", "-q")
put(w.stack, "skills/n/SKILL.md", "n\n")
check("F11: the doctor names it", (row()[0], "skills/n/" in row()[2]), ("WARN", True))

# ---- the second review ----
# F1: a branch of its own for each pull request, and no push is forced. Before: "somebody pushed to the branch: ... got ('!', 0, [])",
# refused as "commits that plasma did not push".
pushed, real_run = [], stacksave._run


def recording(args, *rest, **env):
    pushed.extend(a for a in args if a.startswith(("--force", "+")))
    return real_run(args, *rest, **env)


def moved(w, label):
    """The next command after the remote branch is not where plasma left it: a new branch from HEAD with what the disk holds."""
    old = {b: git(w.remote, "rev-parse", b) for b in w.branches()}
    code, out = run({"config/b.json": "2\n"})
    fresh = [b for b in w.branches() if b not in old]
    check("%s: a new branch from HEAD carries what the disk holds" % label,
          (out.split()[0], len(fresh), fresh and (git(w.remote, "rev-parse", fresh[0] + "^"), w.shows(fresh[0], "config/a.json"),
                                                  w.shows(fresh[0], "config/b.json"))),
          ("saved", 1, (w.head(), "new\n", "2\n")))
    check("%s: the old branch is left as it is" % label, {b: git(w.remote, "rev-parse", b) for b in old if b in w.branches()},
          {b: v for b, v in old.items() if b in w.branches()})


stacksave._run = recording



def refused_moved(w, label, *writes):
    """An open pull request whose branch is not where plasma left it: refused, and REF stays, so an undo is not taken for saved."""
    ref, was = git(w.stack, "rev-parse", stacksave.REF), {b: git(w.remote, "rev-parse", b) for b in w.branches()}
    code, out = run(dict(writes))
    check("%s: refused" % label, out, "! not saved: %s: %s" % (", ".join(sorted(dict(writes))), MOVED))
    check("%s: REF and the branches stay" % label,
          (git(w.stack, "for-each-ref", "--format=%(objectname)", stacksave.REF), {b: git(w.remote, "rev-parse", b) for b in w.branches()}),
          (ref, was))


# Before: "somebody pushed to the branch: refused: got 'saved  config/a.json, config/b.json in pull request
# https://github.example.test/o/stack/pull/2 (merge it)'", REF dropped, and the undo of a.json was not said anywhere.
w = World(protected=True)
run({"config/a.json": "new\n"})
git(w.other, "fetch", "-q")
git(w.other, "checkout", "-q", w.branch())
git(w.other, "commit", "-q", "--allow-empty", "-m", "theirs")
git(w.other, "push", "-q")
refused_moved(w, "somebody pushed to the branch", ("config/a.json", ORIGINAL), ("config/b.json", "2\n"))

w = World(protected=True)
run({"config/a.json": "new\n"})
git(w.remote, "update-ref", "-d", "refs/heads/" + w.branch())
moved(w, "F1: the branch was deleted")
check("F1: no push is ever forced", pushed, [])
stacksave._run = real_run

# F5: the push reaches the remote and plasma is stopped before it notes it. Before: "a push cut off, the first one: ... got ('!', 0,
# [])", every later save refused.
real_git = stacksave._git


def cut(*args, **kw):
    if args[0] == "update-ref":
        raise KeyboardInterrupt
    return real_git(*args, **kw)


for first_ever in (True, False):
    w = World(protected=True)
    if not first_ever:
        run({"config/c.json": "c\n"})
    stacksave._git = cut
    run({"config/a.json": "new\n"})
    stacksave._git = real_git
    if first_ever:
        moved(w, "F5: a push cut off, the first one")
    else:  # plasma did not note its own push: the branch is not where it left it
        refused_moved(w, "F5: a push cut off on the pull request", ("config/a.json", "new\n"), ("config/b.json", "2\n"))

# F2: a file with a finding is left out and named with the entry that .gitleaksignore takes; the rest is saved. Before: "F2: the rest
# is saved: got ('b\n', None), want ('2\n', None)".
w = World()
code, out = run({"skills/s/SKILL.md": "a\nthe token is %s\n" % TOKEN, "config/b.json": "2\n"})
check("F2: the rest is saved", (w.shows("master", "config/b.json"), w.shows("master", "skills/s/SKILL.md")), ("2\n", None))
entries = out.splitlines()[0].rpartition(".gitleaksignore: ")[2]
check("F2: the line names file, rule and line", entries, "skills/s/SKILL.md:github-pat:2")
code, out = run({"config/a.json": "2\n"})
check("F2: and the next command's file is saved too", (w.shows("master", "config/a.json"), TOKEN in out), ("2\n", False))
put(w.stack, ".gitleaksignore", entries.replace(", ", "\n") + "\n")
run({"config/b.json": "3\n"})
check("F2: with that entry it is saved", w.shows("master", "skills/s/SKILL.md") is not None, True)

# F3: put back upstream after a squash merge and pulled is not undone here. Before: "F3: the doctor: got 'WARN', want 'PASS'".
w = World(protected=True)
run({"config/a.json": "ON\n"})
w.merge(squash=True)


def pull():
    git(w.stack, "fetch", "-q")
    return update.move_stack(w.head(), git(w.stack, "rev-parse", "origin/master"))


first = pull()
put(w.other, "config/a.json", ORIGINAL)
git(w.other, "commit", "-q", "-am", "put back")
git(w.other, "push", "-q")
check("F3: the stack moves twice", (first, pull(), read(w.stack, "config/a.json")), (None, None, ORIGINAL))
check("F3: the doctor", row()[0], "PASS")
code, out = run({"config/b.json": "2\n"})
check("F3: the next save works", (out.split()[0], w.shows(w.branch(), "config/b.json")), ("saved", "2\n"))

# F6: a tracked folder that became a file is saved like any other change. Before: "got ('!', ..., [' D skills/x/SKILL.md', '?? skills/x'])".
w = World(files={"skills/x/SKILL.md": "x\n"})


def to_file():
    shutil.rmtree(os.path.join(w.stack, "skills", "x"))
    lib.write_text(os.path.join(w.stack, "skills", "x"), "elsewhere\n")


out_ = io.StringIO()
with contextlib.redirect_stdout(out_):
    stacksave.around(argparse.Namespace(cmd="config"), to_file)
check("F6: a folder that became a file", (out_.getvalue().split(" ")[0], w.shows("master", "skills/x"), status(w.stack)),
      ("saved", "elsewhere\n", []))

# F7: a staged change whose file went back to HEAD's content is still somebody's. Before: "F7: their staged change stays: got (\"plasma's\",
# 'saved  config/a.json (committed and pushed)')".
w = World()
put(w.stack, "config/a.json", "staged by hand\n")
git(w.stack, "add", "config/a.json")
git(w.stack, "restore", "--source=HEAD", "--worktree", "config/a.json")
code, out = run({"config/a.json": "plasma's\n"})
check("F7: their staged change stays", (git(w.stack, "show", ":config/a.json"), out),
      ("staged by hand", "! not saved: config/a.json held unsaved changes before this command, so it is yours to commit"))

# review 3, S1: a GIT_DIR a hook left behind does not make a protected stack read as unprotected.
w = World(protected=True)
elsewhere = os.path.join(TOY, "elsewhere")
os.makedirs(elsewhere)
git(elsewhere, "init", "-q")
git(elsewhere, "commit", "-q", "--allow-empty", "-m", "x")
before = w.head()
os.environ["GIT_DIR"] = os.path.join(elsewhere, ".git")
code, out = run({"config/b.json": "2\n"})
del os.environ["GIT_DIR"]
check("S1: protected under a foreign GIT_DIR", (w.head() == before, "in pull request" in out), (True, True))

# S6: a .gitleaksignore that itself holds a token-shaped line does not break saving.
w = World(files={".gitleaksignore": "# %s\n" % TOKEN})
code, out = run({"config/b.json": "2\n"})
check("S6: saved beside such a .gitleaksignore", out, "saved  config/b.json (committed and pushed)")

# S9: a secret written out in the env of a project file.
w = World()
code, out = run({"config/projects/p.claude.json": json.dumps({"env": {"API_KEY": "literal-value"}}) + "\n"})
check("S9: a literal secret of a project's env", (out, w.shows("master", "config/projects/p.claude.json")),
      ("! not saved: config/projects/p.claude.json holds a secret written out at env.API_KEY; write it as ${VAR}", None))

# S8: a folder that became a file takes nobody's unsaved change with it.
w = World(files={"skills/x/SKILL.md": "x\n"})
put(w.stack, "skills/x/SKILL.md", "half done\n")
out_ = io.StringIO()
with contextlib.redirect_stdout(out_):
    stacksave.around(argparse.Namespace(cmd="config"), to_file)
check("S8: named, not saved", (out_.getvalue().strip(), w.shows("master", "skills/x/SKILL.md"), git(w.stack, "ls-tree", "--name-only", "HEAD", "skills/x/SKILL.md")),
      ("! not saved: skills/x held unsaved changes before this command, so it is yours to commit", "x\n", "skills/x/SKILL.md"))

# S5: what was remembered is forgotten once the file holds something else, so a later deletion by hand is the person's.
w = World(files={"skills/s/SKILL.md": "s\n"})
tools(leaks=False)
run({"config/b.json": "9\n"}, ["skills/s/SKILL.md"])
tools()
put(w.stack, "skills/s/SKILL.md", "mine\n")
git(w.stack, "commit", "-q", "-m", "by hand", "--", "skills/s/SKILL.md")
run({"config/b.json": "2\n"})
os.remove(os.path.join(w.stack, "skills", "s", "SKILL.md"))
run({"config/a.json": "2\n"})
check("S5: the deletion by hand is not committed", git(w.stack, "ls-tree", "-r", "--name-only", "HEAD", "skills"), "skills/s/SKILL.md")

# S4: a commit that lands as late as the ref update is not undone, and two saves never run at once.
w = World()
real_try = stacksave._try


def raced(*args, **kw):
    if (args[0] == "commit" or args[0] == "update-ref" and "HEAD" in args) and not os.path.exists(os.path.join(w.stack, "config", "x.json")):
        put(w.stack, "config/x.json", "x\n")
        git(w.stack, "add", "config/x.json")
        git(w.stack, "commit", "-q", "-m", "meanwhile", "--", "config/x.json")
    return real_try(*args, **kw)


stacksave._try = raced
code, out = run({"config/b.json": "2\n"})
stacksave._try = real_try
check("S4: their commit stands", (git(w.stack, "ls-tree", "--name-only", "HEAD", "config/x.json"), out),
      ("config/x.json", "! not saved: config/b.json: the stack got a commit while it was being saved"))

w = World()
stacksave.LOCK_WAIT = 1
with sysutil.lock(os.path.join(lib.STATE, "stack-save.lock")):
    code, out = run({"config/b.json": "2\n"}, code=3)
stacksave.LOCK_WAIT = 60
check("S4: another save holds the lock", (code, out, w.shows("master", "config/b.json")),
      (3, "! not saved: config/b.json: another plasma command is saving the stack", "b\n"))
code, out = run({"config/a.json": "2\n"})
check("S4: and it is remembered", out, "saved  config/a.json, config/b.json (committed and pushed)")

# S7: calls that only look do not save, and the module is not imported for them.
saves = cli.saves_stack
looks = (ns("config", names=True), ns("plugin", verb="list", apply=False), ns("plugin", verb="update", apply=False),
         ns("update", check=True, md=False, dry_run=False, apply=False, names=[], all=False),
         ns("update", check=False, md=False, dry_run=True, apply=False, names=[], all=False),
         ns("update", check=False, md=False, dry_run=False, apply=False, names=["plasma"], all=False),
         ns("update", check=False, md=False, dry_run=False, apply=False, names=[], all=False),  # plain, without a terminal (#630)
         ns("skills", apply=False), ns("lock", apply=False), ns("import", apply=False), ns("project", apply=False))
update.terminal = lambda: False
check("S7: calls that only look", [saves(a) for a in looks], [False] * len(looks))
update.terminal = lambda: True
check("S7: plain update in a terminal saves", saves(looks[-5]), True)
check("S7: cli does not import the module by itself", subprocess.run(
    [sys.executable, "-c", "import sys; sys.path.insert(0, %r); from plasma import cli; print('plasma.stacksave' in sys.modules)" % sandbox.PLASMA],
    capture_output=True, text=True).stdout.strip(), "False")

# S2: a protected stack is saved with gh or not at all.
def doc_(**change):
    with open(PRS) as f:
        doc = json.load(f)
    doc.update(change)
    with open(PRS, "w") as f:
        json.dump(doc, f)


w = World(protected=True)
tools(gh=False)
code, out = run({"config/b.json": "2\n"}, code=3)
tools()
check("S2: no gh", (code, out, w.branches()), (3, "! not saved: config/b.json: gh is not on PATH, and a protected stack is saved by a pull request", []))
w = World(protected=True)
run({"config/a.json": "new\n"})
pushed_to = git(w.remote, "rev-parse", w.branch())
doc_(fail="list")
code, out = run({"config/b.json": "2\n"})
check("S2: gh fails", (out, git(w.remote, "rev-parse", w.branch())), ("! not saved: config/b.json: gh said gh: HTTP 403: rate limit", pushed_to))
w = World(protected=True)
doc_(fail="create")
code, out = run({"config/b.json": "2\n"})
check("S2: gh pr create fails after the push", (out.startswith("! not saved: config/b.json: pushed to branch plasma-saved/"),
      out.endswith("but no pull request: gh said gh: HTTP 403: rate limit"), row()[0]), (True, True, "WARN"))
doc_(fail=None)
code, out = run({"config/a.json": "2\n"})
check("S2: the next save opens one", (len(w.prs()), w.shows(w.branch(), "config/b.json"), w.shows(w.branch(), "config/a.json")), (1, "2\n", "2\n"))

# S3: merged and not pulled is refused, so nothing is built on the older HEAD; after `plasma update` the next save takes it along.
MERGED = "its pull request is merged: run `plasma update`, the next save takes this along (an undo has to be made again)"
w = World(protected=True)
old = w.head()
run({"config/a.json": "ON\n"})
w.merge()
code, out = run({"config/b.json": "2\n"}, code=3)
check("S3: merged, not pulled", (code, out, len(w.branches()), row()[0]), (3, "! not saved: config/b.json: " + MERGED, 1, "WARN"))
git(w.stack, "fetch", "-q")
moved_ = update.move_stack(old, git(w.stack, "rev-parse", "origin/master"))
code, out = run({"config/c.json": "c\n"})
check("S3: pulled: the next save takes it along", (moved_, out.split()[:3], len(w.prs()), w.shows(w.branch(), "config/b.json")),
      (None, ["saved", "config/b.json,", "config/c.json"], 2, "2\n"))
w = World(protected=True)
run({"config/a.json": "ON\n"})
w.merge()
code, out = run({"config/a.json": ORIGINAL})
check("S3: an undo of it is not taken for saved", (out, len(w.branches())),
      ("! not saved: config/a.json: " + MERGED, 1))

# review 4, F1: the index takes the files before the branch moves, so another git holding index.lock leaves nothing half saved. Before:
# "F1: a held index.lock moves nothing: got (False, ['MM config/b.json'], True), want (True, [' M config/b.json'], True)".
w = World()
before = w.head()
put(w.stack, ".git/index.lock", "")
code, out = run({"config/b.json": "2\n"})
os.remove(os.path.join(w.stack, ".git", "index.lock"))
check("F1: a held index.lock moves nothing", (w.head() == before, status(w.stack), out.startswith("! not saved: ")), (True, [" M config/b.json"], True))
# and when the branch does not move, the index entries are what they were
w = World()
stacksave._try = raced
code, out = run({"config/b.json": "2\n"})
stacksave._try = real_try
check("F1: the branch did not move, the index is as before", status(w.stack), [" M config/b.json"])

# F6: what is pushed, and what REF gets, is the commit plasma made, not whatever HEAD is by then. Before: "F6: a commit made meanwhile
# is not pushed: got ('person', False), want ('plasma config: config/b.json', True)".
w = World()


def after_the_move(*args, **kw):
    r = real_try(*args, **kw)
    if args[0] == "update-ref" and args[1] == "-m":  # the move of the branch
        git(w.stack, "commit", "-q", "--allow-empty", "-m", "person")
    return r


stacksave._try = after_the_move
run({"config/b.json": "2\n"})
stacksave._try = real_try
check("F6: a commit made meanwhile is not pushed", (git(w.remote, "log", "-1", "--format=%s", "master"),
      git(w.stack, "rev-parse", stacksave.REF) == git(w.stack, "rev-parse", "HEAD~1")), ("plasma config: config/b.json", True))

# F2: a Ctrl+C while the pull request is settled leaves the files remembered. Before: "F2: and the next save takes it: got '! not saved:
# config/b.json held unsaved changes before this command, so it is yours to commit'".
w = World(protected=True)
settle = stacksave._settle
stacksave._settle = interrupted
code, out = run({"config/b.json": "2\n"}, code=3)
stacksave._settle = settle
check("F2: interrupted while settling", (code, out), (3, "! not saved: config/b.json: interrupted"))
code, out = run({"config/b.json": "3\n"})
check("F2: and the next save takes it", out.split()[:2], ["saved", "config/b.json"])

# F5: a gh that cannot answer refuses before the first push too. Before: "F5: gh asked before the first push: got ('saved', ...".
w = World(protected=True)
doc_(fail="list")
code, out = run({"config/b.json": "2\n"})
check("F5: gh asked before the first push", (out, w.branches()), ("! not saved: config/b.json: gh said gh: HTTP 403: rate limit", []))
doc_(fail=None)

# F3: HEAD moved while the pull request stayed open: an undo of what HEAD turned on would be lost in the merge, so it is refused.
# Before: "F3: refused: got 'saved  config/a.json, config/b.json in pull request https://github.example.test/o/stack/pull/1 (merge it)'".
w = World(protected=True)
run({"config/b.json": "2\n"})
put(w.other, "config/a.json", "ON\n")
git(w.other, "commit", "-q", "-am", "the other machine")
git(w.other, "push", "-q")
git(w.stack, "fetch", "-q")
update.move_stack(w.head(), git(w.stack, "rev-parse", "origin/master"))
code, out = run({"config/a.json": ORIGINAL, "config/b.json": "3\n"})
check("F3: refused", out.splitlines(), ["! not saved: config/a.json: merge the open pull request and run `plasma update` first",
      "saved  config/b.json in pull request https://github.example.test/o/stack/pull/1 (merge it)"])
check("F3: and left for later", (w.shows(w.branch(), "config/a.json"), row()[0]), (ORIGINAL, "WARN"))

# F4: the whole order: saved, merged, changed again, refused, updated, saved. The edit was made on what was merged, so the update
# moves the stack and lays it on top again; somebody's own edit still stops it. Before: "F4: the update moves the stack and keeps the
# edit: got ('...has files of your own or local edits in the way: config/a.json...', False, 'ON again\n')".
w = World(protected=True)
old = w.head()
run({"config/a.json": "ON\n"})
w.merge()
code, out = run({"config/a.json": "ON again\n"})
check("F4: the save before the update is refused", out, "! not saved: config/a.json: " + MERGED)
git(w.stack, "fetch", "-q")
new = git(w.stack, "rev-parse", "origin/master")
why = update.move_stack(old, new)
check("F4: the update moves the stack and keeps the edit", (why, w.head() == new, read(w.stack, "config/a.json")), (None, True, "ON again\n"))
# `plasma update` that goes back afterwards moves the other way, with the same edit
check("F4: and it goes back with the edit", (update.move_stack(new, old), w.head(), read(w.stack, "config/a.json")), (None, old, "ON again\n"))
update.move_stack(old, new)
code, out = run({"config/b.json": "2\n"})
check("F4: the next save takes it along", (out.split()[:3], w.shows(w.branch(), "config/a.json"), git(w.remote, "rev-parse", w.branch() + "^")),
      (["saved", "config/a.json,", "config/b.json"], "ON again\n", new))
# an edit by hand on top of what a command left is somebody's own, and so is one after HEAD was past the pull request
w = World(protected=True)
old = w.head()
run({"config/a.json": "ON\n"})
w.merge()
put(w.stack, "config/a.json", "by hand\n")
git(w.stack, "fetch", "-q")
why = update.move_stack(old, git(w.stack, "rev-parse", "origin/master"))
check("F4: a hand edit stops the update", ("local edits in the way" in (why or ""), w.head(), read(w.stack, "config/a.json")), (True, old, "by hand\n"))
w = World(protected=True)
run({"config/a.json": "ON\n"})
w.merge()
git(w.stack, "fetch", "-q")
update.move_stack(w.head(), git(w.stack, "rev-parse", "origin/master"))
for text in ("theirs\n", "ON\n"):  # another machine changes it, then puts the merged content back
    past = w.head()
    put(w.other, "config/a.json", text)
    git(w.other, "commit", "-q", "-am", "the other machine")
    git(w.other, "push", "-q")
    git(w.stack, "fetch", "-q")
    if text == "theirs\n":
        update.move_stack(past, git(w.stack, "rev-parse", "origin/master"))
        lib.write_text(os.path.join(w.stack, "config", "a.json"), "on theirs\n")
        stacksave._remember(left={"config/a.json": stacksave._read(w.head(), ["config/a.json"], "--info-only")["config/a.json"]})
why = update.move_stack(past, git(w.stack, "rev-parse", "origin/master"))
check("F4: an edit made past the pull request is not laid on a revert to it", ("local edits in the way" in (why or ""), w.head() == past), (True, True))

# F4, a file the merged pull request deleted and a command wrote again: its folder goes with the move and comes back with the file
w = World(protected=True, files={"skills/s/SKILL.md": "s\n"})
old = w.head()
run(deletes=["skills/s/SKILL.md"])
w.merge()
run({"skills/s/SKILL.md": "again\n"})
git(w.stack, "fetch", "-q")
why = update.move_stack(old, git(w.stack, "rev-parse", "origin/master"))
check("F4: a deleted file written again", (why, read(w.stack, "skills/s/SKILL.md"), status(w.stack)), (None, "again\n", ["?? skills/s/SKILL.md"]))

# A carried name is no pattern: restoring [ab].md leaves a.md, which somebody edited by hand, alone. Before: "a name with brackets:
# got (None, 'a\\n', 'again\\n'), want (None, 'by hand\\n', 'again\\n')".
w = World(protected=True, files={"skills/s/a.md": "a\n", "skills/s/[ab].md": "s\n"})
old = w.head()
run({"skills/s/[ab].md": "on\n"})
w.merge()
run({"skills/s/[ab].md": "again\n"})
put(w.stack, "skills/s/a.md", "by hand\n")
git(w.stack, "fetch", "-q")
why = update.move_stack(old, git(w.stack, "rev-parse", "origin/master"))
check("a name with brackets", (why, read(w.stack, "skills/s/a.md"), read(w.stack, "skills/s/[ab].md")), (None, "by hand\n", "again\n"))

# A carried file keeps its mode, also one the move had deleted. Before (Linux): "the mode of a deleted file: got 384, want 493".
if os.name == "nt":
    print("NOT RUN: the mode of a carried file (this system knows no execute bit)")
else:
    w = World(protected=True, files={"skills/s/run.sh": "s\n"})
    old = w.head()
    run(deletes=["skills/s/run.sh"])
    w.merge()
    script = os.path.join(w.stack, "skills", "s", "run.sh")

    def executable():
        lib.write_text(script, "again\n")
        os.chmod(script, 0o755)
        return 0

    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
        stacksave.around(argparse.Namespace(cmd="config"), executable)
    git(w.stack, "fetch", "-q")
    why = update.move_stack(old, git(w.stack, "rev-parse", "origin/master"))
    check("the mode of a deleted file", (why, os.stat(script).st_mode & 0o777), (None, 0o755))

if failures:
    print("\n".join("FAIL " + f for f in failures))
print("%s: looked at %d check(s), %d failed" % (os.path.basename(__file__), looked[0], len(failures)))
sys.exit(1 if failures or not looked[0] else 0)
