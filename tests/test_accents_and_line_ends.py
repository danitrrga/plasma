#!/usr/bin/env python3
"""A project in a folder named with accents, and an ignore file with Windows line ends: where plasma's ignore line lands, which
bytes change, and that printing such a path into a pipe never stops a run.

Each case runs plasma.lib in a child WITHOUT PYTHONUTF8 (tests/sandbox.py sets it, which hid the fault), in a toy HOME, over a
toy repository.

Red on 4bb60b3, on Windows:
  "FAIL Índice: the ignore line lands in the project's own info/exclude -- AttributeError: 'NoneType' object has no attribute 'rstrip'"
  "FAIL José: the ignore line lands in the project's own info/exclude -- made beside it: ['JosÃ©']"
  "FAIL CRLF .gitignore: one line added, every other byte as it was -- b'one\\ntwo\\n.codex/\\n'"
  "FAIL CRLF info/exclude: one line added, every other byte as it was -- b'one\\ntwo\\n/.codex/\\n'"
  "FAIL a letter the pipe's encoding has none for is printed, not a traceback -- UnicodeEncodeError: 'charmap' codec can't encode ..."
The three readers of reader_cases, red before their fix, on Windows:
  "FAIL Índice: the global ignore file is found -- AttributeError: 'NoneType' object has no attribute 'strip'"
  "FAIL Índice: git worktree list names the folder -- AttributeError: 'NoneType' object has no attribute 'splitlines'"
  and for José all three answered a path read as cp1252 (JosÃ©), which names no file.
"""
import json
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sandbox  # noqa: E402

failures = []

# The child: ensure_ignored for the project argv[2], whose .gitignore the repo owns or not (argv[3]); its answer as ASCII JSON.
CHILD = """import json, sys
sys.path.insert(0, sys.argv[1])
from plasma import lib
print(json.dumps(lib.ensure_ignored(True, sys.argv[2], ".codex/", sys.argv[3] == "owned")))
"""
# The child of reader_cases: one expression over the repository p and its global ignore file e, as ASCII JSON.
READER = """import json, sys
sys.path.insert(0, sys.argv[1])
from plasma import ignoreblock, lib, publish, usage
p, e = sys.argv[2], sys.argv[3]
print(json.dumps(%s))
"""


def check(label, ok, detail=""):
    if not ok:
        failures.append(label)
        print("FAIL %s -- %s" % (label, detail))


def child(home, code, *args, **env):
    e = sandbox.bare_env(home, home, **env)
    del e["PYTHONUTF8"]
    return subprocess.run([sys.executable, "-c", code, sandbox.PLASMA] + list(args), env=e, capture_output=True, timeout=60)


def last_line(r):
    return (r.stderr.decode("utf-8", "replace").strip().splitlines() or [""])[-1]


def ignore(home, ppath, owned):
    return child(home, CHILD, ppath, "owned" if owned else "own")


def put(path, data):
    with open(path, "wb") as fh:
        fh.write(data)


def get(path):
    try:
        with open(path, "rb") as fh:
            return fh.read()
    except FileNotFoundError:
        return None


def repo(base, name):
    d = os.path.join(base, name)
    os.makedirs(d)
    sandbox.git(d, "init", "-q")
    return d


def accent_cases(home, tmp):
    for name in ("Índice", "José"):
        base = os.path.join(tmp, "accents-" + str(len(os.listdir(tmp))))
        ppath = repo(base, name)
        r = ignore(home, ppath, owned=True)
        got = get(os.path.join(ppath, ".git", "info", "exclude")) or b""
        beside = [n for n in os.listdir(base) if n != name]
        check("%s: the ignore line lands in the project's own info/exclude" % name,
              r.returncode == 0 and b"/.codex/" in got.splitlines() and not beside,
              "made beside it: %r" % beside if beside else last_line(r))
        # a project that is a folder of a repository: the line carries the folder's name as UTF-8
        sub = os.path.join(ppath, "Página")
        os.makedirs(sub)
        r = ignore(home, sub, owned=True)
        got = get(os.path.join(ppath, ".git", "info", "exclude")) or b""
        check("%s/Página: its line names the folder" % name,
              r.returncode == 0 and "/Página/.codex/".encode("utf-8") in got.splitlines(), last_line(r) or repr(got[-80:]))


def reader_cases(home, tmp):
    """The other two readers of a path git prints: the framework ignore step (the global ignore file, and the source check-ignore
    names) and the usage report's worktree list."""
    for name in ("Índice", "José"):
        ppath = repo(os.path.join(tmp, "readers-" + str(len(os.listdir(tmp)))), name)
        excl = os.path.join(ppath, "ignore").replace("\\", "/")
        put(excl, b"*\n")
        sandbox.git(ppath, "config", "core.excludesFile", excl)
        for label, expr, ok in (
                ("the global ignore file is found", "list(ignoreblock._global_ignore(p)[1:2])",
                 lambda got: os.path.isfile(got[0]) and os.path.samefile(got[0], excl)),
                ("check-ignore's rule names its file",
                 "[w.rule for w in ignoreblock._probe(p, 'apex', lib.git_env(), ['-c', 'core.excludesFile=' + e])]",
                 lambda got: any(rule.startswith(excl + ":") for rule in got)),
                ("git worktree list names the folder", "usage.git_worktrees(p)",
                 lambda got: len(got) == 1 and os.path.isdir(got[0]) and os.path.samefile(got[0], ppath))):
            r = child(home, READER % expr, ppath, excl)
            got = json.loads(r.stdout) if r.returncode == 0 else None
            check("%s: %s" % (name, label), got is not None and ok(got), last_line(r) or repr(got)[:200])


def ask(home, expr, ppath, excl=""):
    """(what the child answered for `expr` over ppath, or None; the last line of its traceback or the answer as text)."""
    r = child(home, READER % expr, ppath, excl)
    got = json.loads(r.stdout) if r.returncode == 0 else None
    return got, last_line(r) or repr(got)[:200]


def linked(base, main):
    """A linked worktree of `main`, beside it."""
    wt = os.path.join(base, "linked")
    sandbox.git(main, "commit", "-q", "--allow-empty", "-m", "one")
    sandbox.git(main, "worktree", "add", "-q", wt)
    return wt


def same(a, b):
    return os.path.isdir(a) and os.path.samefile(a, b)


def checkout_cases(home, tmp):
    """publish's readers of a folder git prints: the main checkout of a linked worktree, and the `git hooks` row.
    Red before their fix, on Windows:
      "FAIL Índice: a linked worktree finds its main checkout -- AttributeError: 'NoneType' object has no attribute 'split'"
      "FAIL Índice: the git hooks row passes -- AttributeError: 'NoneType' object has no attribute 'strip'"
      "FAIL José: a linked worktree finds its main checkout -- 'C:\\...\\JosÃ©\\José'"
      "FAIL José: the git hooks row passes -- 'FAIL'"."""
    for name in ("Índice", "José"):
        base = os.path.join(tmp, "checkout-" + str(len(os.listdir(tmp))))
        main = repo(base, name)
        wt = linked(base, main)
        got, said = ask(home, "publish.main_checkout(p)", wt)
        check("%s: a linked worktree finds its main checkout" % name, got is not None and same(got, main), said)
        sandbox.git(main, "config", "core.hooksPath", os.path.join(main, "githooks").replace(os.sep, "/"))
        got, said = ask(home, "publish.git_hooks_row(p).level", main)
        check("%s: the git hooks row passes" % name, got == "PASS", said)


def core_worktree_cases(home, tmp):
    """A git dir kept beside its checkout, whose core.worktree names it: the one place publish learns the main checkout there.
    Red before its fix, on Windows:
      "FAIL Índice: core.worktree names the main checkout -- AttributeError: 'NoneType' object has no attribute 'strip'"
      "FAIL José: core.worktree names the main checkout -- 'C:\\...\\JosÃ©'"."""
    for name in ("Índice", "José"):
        base = os.path.join(tmp, "separate-" + str(len(os.listdir(tmp))))
        main = os.path.join(base, name)
        os.makedirs(base)
        sandbox.git(base, "init", "-q", "--separate-git-dir", os.path.join(base, "store"), main)
        sandbox.git(main, "config", "core.worktree", main.replace(os.sep, "/"))
        got, said = ask(home, "publish.main_checkout(p)", linked(base, main))
        check("%s: core.worktree names the main checkout" % name, got is not None and same(got, main), said)


# A made-up address the public list hits, joined so this file holds none.
HIT = ("someone" + "@" + "accents.test-host.io").encode() + b"\n"


def engine_copy(tmp):
    """The engine without this repository around it: its lint reads no private list of this machine."""
    engine = os.path.join(tmp, "engine")
    if not os.path.isdir(engine):
        sandbox.copy_engine(engine)
    return engine


def lint(home, tmp, root, how):
    """(exit code, stdout and stderr) of `plasma lint --root root how`, without PYTHONUTF8; the pipe is named UTF-8 so that what is
    printed can be compared."""
    e = sandbox.bare_env(home, home, PYTHONIOENCODING="utf-8")
    del e["PYTHONUTF8"]
    r = subprocess.run([sys.executable, os.path.join(engine_copy(tmp), "bin", "plasma"), "lint", "--root", root, how], env=e,
                       capture_output=True, timeout=60)
    return r.returncode, (r.stdout + r.stderr).decode("utf-8", "replace")


def lint_cases(home, tmp):
    """`plasma lint` over files named with accents, and the branch names of a remote. Red before the fix, on Windows:
      "FAIL Índice: lint --all reads the file -- 1 AttributeError: 'NoneType' object has no attribute 'split'"
      "FAIL Índice: lint --staged reads the file -- 1 AttributeError: 'NoneType' object has no attribute 'split'"
      "FAIL Índice: a remote's branch is read -- AttributeError: 'NoneType' object has no attribute 'splitlines'"
      "FAIL José: lint --all reads the file -- 1 FAIL lint: 0 file(s) checked: an empty tree means a wrong root (public list)"."""
    for name in ("Índice", "José"):
        ppath = repo(os.path.join(tmp, "lint-" + str(len(os.listdir(tmp)))), "r")
        put(os.path.join(ppath, name + ".md"), HIT)
        sandbox.git(ppath, "add", name + ".md")
        for how in ("--all", "--staged"):
            code, out = lint(home, tmp, ppath, how)
            check("%s: lint %s reads the file" % (name, how), code == 1 and "FAIL %s.md:1 [email]" % name in out,
                  "%s %s" % (code, out.strip().splitlines()[-1:] and out.strip().splitlines()[-1]))
        sandbox.git(ppath, "commit", "-q", "-m", "one")
        sandbox.git(ppath, "branch", name)
        got, said = ask(home, "publish.remote_has(p, p)", ppath)
        check("%s: a remote's branch is read" % name, got == [sandbox.git(ppath, "rev-parse", "HEAD").strip()], said)


def unread_cases(home, tmp):
    """lint --all never drops a tracked file without a word. Here the file is absent and git does not call it deleted
    (skip-worktree, as a sparse checkout leaves it); a deleted file and a submodule's folder are not errors.
    Red before the fix: "FAIL a tracked file that cannot be read is no pass -- 0 PASS lint: 1 file(s) checked (public list)".
    The message names no cause git reports as a deletion (a name the system cannot open): red before with "FAIL the message names
    only a cause that reaches it -- ... (a sparse checkout, or a name this system cannot open), so it was not checked"."""
    ppath = repo(tmp, "unread")
    for name in ("clean.md", "gone.md", "hidden.md"):
        put(os.path.join(ppath, name), HIT if name == "hidden.md" else b"clean\n")
    sandbox.git(ppath, "add", ".")
    sandbox.git(ppath, "commit", "-q", "-m", "one")
    sandbox.git(ppath, "update-index", "--add", "--cacheinfo", "160000," + sandbox.git(ppath, "rev-parse", "HEAD").strip() + ",sub")
    os.makedirs(os.path.join(ppath, "sub"))
    os.remove(os.path.join(ppath, "gone.md"))
    code, out = lint(home, tmp, ppath, "--all")
    check("control: a deleted file and a submodule are no error", code == 1 and "1 hit(s) in 1 of 2 file(s)" in out, "%s %s" % (code, out))
    sandbox.git(ppath, "update-index", "--skip-worktree", "hidden.md")
    os.remove(os.path.join(ppath, "hidden.md"))
    code, out = lint(home, tmp, ppath, "--all")
    check("a tracked file that cannot be read is no pass", code == 2 and "hidden.md" in out, "%s %s" % (code, out.strip()))
    check("the message names only a cause that reaches it", "(a sparse checkout)" in out and "cannot open" not in out, out.strip())


def git_error_cases(home, tmp):
    """git's reason for a failure names the folder: the two clone calls, `git init` of a new project and core.hooksPath.
    Red before their fix, on Windows:
      "FAIL Índice: plasma init --from says git's reason -- AttributeError: 'NoneType' object has no attribute 'strip'"
      "FAIL Índice: an import from a URL says git's reason -- AttributeError: 'NoneType' object has no attribute 'strip'"
      "FAIL Índice: git init of a new project says git's reason -- UnicodeDecodeError: 'charmap' codec can't decode byte 0x8d ..."
      "FAIL Índice: core.hooksPath says git's reason -- AttributeError: 'NoneType' object has no attribute 'strip'"
      and for José all four gave git's reason with the folder read as cp1252 (JosÃ©)."""
    code = """import contextlib, io, json, sys
sys.path.insert(0, sys.argv[1])
from plasma import cli, lib, new, stack_io
p, out = sys.argv[2], io.StringIO()
with contextlib.redirect_stdout(out):
    try:
        %s
    except (OSError, stack_io.Refused) as e:
        print(e)
print(json.dumps(out.getvalue()))
"""
    for name in ("Índice", "José"):
        base = os.path.join(tmp, "errors-" + str(len(os.listdir(tmp))))
        main = repo(base, name)
        wt = linked(base, main)  # there git names the config file by its whole path
        put(os.path.join(main, ".git", "config.lock"), b"")
        broken = os.path.join(base, "broken", name)
        os.makedirs(broken)
        put(os.path.join(broken, ".git"), b"not a gitfile\n")
        missing = os.path.join(main, "nothing")
        for label, expr, path in (("plasma init --from", "print(cli.clone_stack(p))", missing),
                                  ("an import from a URL", "stack_io.resolve('file:///' + p.replace(chr(92), '/').lstrip('/'))", missing),
                                  ("git init of a new project", "new.git_init(p)", broken),
                                  ("core.hooksPath", "lib.ROOT = p; cli.set_hooks_path()", wt)):
            r = child(home, code % expr, path)
            got = json.loads(r.stdout) if r.returncode == 0 else ""
            # after "failed:" is git's own text; before it stands the source as it was given
            check("%s: %s says git's reason" % (name, label), name in got.partition("failed:")[2], last_line(r) or repr(got)[:300])


def bracket_cases(home, tmp):
    """A project in a folder whose name is a gitignore pattern. Red before the fix:
    "FAIL app[1]: git ignores what the line was added for -- [True, ' +exclude'] /app[1]/.codex/"."""
    top = repo(tmp, "brackets")
    ppath = os.path.join(top, "app[1]")
    os.makedirs(os.path.join(ppath, ".codex"))
    put(os.path.join(ppath, ".codex", "config.toml"), b"")
    r = ignore(home, ppath, owned=True)
    seen = subprocess.run(["git", "-C", ppath, "check-ignore", "-q", "--", ".codex/config.toml"], env=dict(os.environ, **sandbox.GIT_ENV))
    lines = (get(os.path.join(top, ".git", "info", "exclude")) or b"").decode("utf-8").splitlines()
    check("app[1]: git ignores what the line was added for", seen.returncode == 0, "%s %s" % (r.stdout.decode().strip(), lines[-1:]))


def worker_role_cases(home, tmp):
    """hooks/ponytail_subagent.py finds a worker's role file in the git dir git prints. Red before its fix, on Windows:
    "FAIL Índice: the worker's role is read from its git dir -- UnicodeDecodeError: 'charmap' codec can't decode byte 0x8d ..."
    "FAIL José: the worker's role is read from its git dir -- 'None'"."""
    code = ("import sys; sys.path.insert(0, sys.argv[1]); from plasma import lib; "
            "print(lib.load_module('hook', sys.argv[1] + '/hooks/ponytail_subagent.py').worker_role(sys.argv[2]))")
    for name in ("Índice", "José"):
        ppath = repo(os.path.join(tmp, "role-" + str(len(os.listdir(tmp)))), name)
        put(os.path.join(ppath, ".git", "apex-worker.json"), b'{"role": "reviewer"}')
        r = child(home, code, ppath)
        got = r.stdout.decode("ascii", "replace").strip()
        check("%s: the worker's role is read from its git dir" % name, got == "reviewer", last_line(r) or repr(got))


def line_end_cases(home, tmp):
    for label, nl in (("CRLF", b"\r\n"), ("LF", b"\n")):
        for owned, rel, line in ((False, ".gitignore", b".codex/"), (True, os.path.join(".git", "info", "exclude"), b"/.codex/")):
            what = "%s %s" % (label, os.path.basename(rel).replace("exclude", "info/exclude"))
            ppath = repo(tmp, "eol-%s-%s" % (label, "owned" if owned else "own"))
            path = os.path.join(ppath, rel)
            for before, after in ((b"one" + nl + b"two" + nl, b"one" + nl + b"two" + nl + line + nl),
                                  (b"one" + nl + b"two", b"one" + nl + b"two" + nl + line + nl)):
                put(path, before)
                r = ignore(home, ppath, owned)
                check("%s: one line added, every other byte as it was" % what, get(path) == after,
                      "%r %s" % (get(path), last_line(r)))
                r = ignore(home, ppath, owned)
                check("%s: a second run changes nothing" % what, get(path) == after and json.loads(r.stdout) == [True, ""],
                      "%r %r" % (get(path), r.stdout))


def pipe_cases(home):
    # cp1252 is what a Windows pipe gets; named here so the case is the same on every system
    code = "import sys; sys.path.insert(0, sys.argv[1]); from plasma import lib; print('\\u0141'); print('after')"
    r = child(home, code, PYTHONIOENCODING="cp1252")
    check("a letter the pipe's encoding has none for is printed, not a traceback",
          r.returncode == 0 and r.stdout.split() == [b"\\u0141", b"after"], last_line(r) or repr(r.stdout))


def main():
    tmp = sandbox.mkdtemp("accents-")
    home = os.path.join(tmp, "home")
    os.makedirs(home)
    accent_cases(home, tmp)
    reader_cases(home, tmp)
    checkout_cases(home, tmp)
    core_worktree_cases(home, tmp)
    lint_cases(home, tmp)
    unread_cases(home, tmp)
    git_error_cases(home, tmp)
    bracket_cases(home, tmp)
    worker_role_cases(home, tmp)
    line_end_cases(home, tmp)
    pipe_cases(home)
    sandbox.cleanup(bool(failures))
    print("%d failure(s)" % len(failures) if failures else "ok")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
