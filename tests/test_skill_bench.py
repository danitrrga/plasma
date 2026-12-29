#!/usr/bin/env python3
"""scripts/bench/: a bench runs and grades in the sandbox it names, or not at all.

Nothing real is started: `shutil.which` says what is installed and a stand-in for `subprocess` records every command the bench
would start, so the rows run where there is no bubblewrap and no Claude Code. HOME and the secret store are toys. Each row
names what it printed when it failed."""
import contextlib
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import types

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(REPO, "scripts", "bench"))
import skill_bench  # noqa: E402

FAILURES = []
CASES = [0]
TOKEN = "toy-token-0123456789abcdefghij"


def want(label, got, expected):
    CASES[0] += 1
    if got != expected:
        FAILURES.append("%s = %r, want %r" % (label, got, expected))


@contextlib.contextmanager
def patched(obj, name, value):
    old = getattr(obj, name)
    setattr(obj, name, value)
    try:
        yield
    finally:
        setattr(obj, name, old)


def put(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text)


@contextlib.contextmanager
def toy():
    """A temp dir that holds the HOME, the secret store and a bench of one task and one project task."""
    saved = dict(os.environ)
    tmp = os.path.realpath(tempfile.mkdtemp(prefix="skill-bench-test-"))
    try:
        t = types.SimpleNamespace(tmp=tmp, home=os.path.join(tmp, "home"), bench=os.path.join(tmp, "bench"))
        os.makedirs(t.home)
        put(os.path.join(tmp, "secrets.json"), json.dumps({"PLASMA_MEASURE_OAUTH_TOKEN": TOKEN}))
        os.environ.update(HOME=t.home, USERPROFILE=t.home, XDG_DATA_HOME=os.path.join(tmp, "data"),
                          PLASMA_SECRETS_FILE=os.path.join(tmp, "secrets.json"))
        put(os.path.join(t.bench, "concepts.json"), "{}")
        put(os.path.join(t.bench, "tasks", "plain", "task.json"), json.dumps({"prompt": "do it", "field": "f", "concept": "c"}))
        put(os.path.join(t.bench, "tasks", "plain", "repo", "a.txt"), "a\n")
        put(os.path.join(t.bench, "tasks", "plain", "oracle.py"), "")
        put(os.path.join(t.bench, "tasks", "own", "task.json"),
            json.dumps({"prompt": "do it", "field": "f", "concept": "c", "source": {"kind": "project"},
                        "checks": [{"id": "c", "cmd": "make check"}]}))
        yield t
    finally:
        os.environ.clear()
        os.environ.update(saved)
        shutil.rmtree(tmp, ignore_errors=True)


def bench_run(t, task, installed, *extra):
    """`skill_bench.py run` of one toy task with `installed` as PATH's programs: (exit code, stderr, sessions, graders), the last
    two as (argv, keyword arguments) of what would have been started."""
    sessions, others = [], []

    class Popen:
        pid, returncode = 0, 0

        def __init__(self, argv, **kw):
            sessions.append((argv, kw))

        def communicate(self, timeout=None):
            return json.dumps({"type": "result", "num_turns": 1, "result": "done"}), ""

    def run(argv, **kw):
        others.append((argv, kw))
        return types.SimpleNamespace(returncode=0, stdout='[{"id": "c", "passed": true, "evidence": ""}]', stderr="")

    def materialize(task_dir, repo):
        put(os.path.join(repo, "a.txt"), "a\n")

    fake = types.SimpleNamespace(run=run, Popen=Popen, PIPE=subprocess.PIPE, DEVNULL=subprocess.DEVNULL,
                                 TimeoutExpired=subprocess.TimeoutExpired)
    argv = ["skill_bench.py", "run", "--bench", t.bench, "--tasks", task, "--k", "1",
            "--out", tempfile.mkdtemp(prefix="out-", dir=t.tmp)] + list(extra)
    err = io.StringIO()
    with patched(skill_bench, "subprocess", fake), patched(skill_bench, "materialize", materialize), \
            patched(shutil, "which", lambda name, *a, **k: installed.get(name)), patched(sys, "argv", argv), \
            contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(err):
        try:
            rc = skill_bench.main()
        except SystemExit as e:
            rc = e.code
    graders = [(a, kw) for a, kw in others if isinstance(a, str) or not (a[0] == "git" or a[-1] == "--version")]
    return rc, err.getvalue(), sessions, graders


def test_no_bubblewrap():
    """Without bubblewrap a run stops; `--sandbox none` is the way to run without one. Red before the change: "no bwrap: exit
    code = 0, want 2", "no bwrap: sessions started = 1, want 0", "no bwrap: one line, naming the tool and the option =
    (1, False, False), want (1, True, True)" and "--sandbox auto: exit code = 0, want 2"."""
    claude = {"claude": "/opt/claude/bin/claude"}
    both = dict(claude, bwrap="/usr/bin/bwrap")
    with toy() as t:
        rc, err, sessions, _ = bench_run(t, "plain", claude)
        want("no bwrap: exit code", rc, 2)
        want("no bwrap: sessions started", len(sessions), 0)
        lines = err.splitlines()
        want("no bwrap: one line, naming the tool and the option",
             (len(lines), "bwrap" in err, "--sandbox none" in err), (1, True, True))
        rc, _, sessions, _ = bench_run(t, "plain", claude, "--sandbox", "none")
        want("control, --sandbox none without bwrap: exit code", rc, 0)
        want("control, --sandbox none: the session is not wrapped", [a[0].endswith("claude") for a, _ in sessions], [True])
        _, _, sessions, _ = bench_run(t, "plain", both)
        want("bwrap installed: the session is wrapped by default", [a[0] for a, _ in sessions], ["bwrap"])
        rc, _, sessions, _ = bench_run(t, "plain", both, "--sandbox", "auto")
        want("--sandbox auto: exit code", rc, 2)


def main():
    for row in [v for k, v in sorted(globals().items()) if k.startswith("test_")]:
        try:
            row()
        except Exception as e:   # noqa: BLE001
            FAILURES.append("%s: %s: %s" % (row.__name__, type(e).__name__, e))
    for f in FAILURES:
        print("FAIL " + f)
    if not CASES[0]:
        FAILURES.append("no case ran")   # looking at zero is a failure
        print("FAIL no case ran")
    print("%d failure(s) over %d cases" % (len(FAILURES), CASES[0]))
    return 1 if FAILURES else 0


if __name__ == "__main__":
    sys.exit(main())
