#!/usr/bin/env python3
"""scripts/bench/: a bench runs and grades in the sandbox it names, or not at all.

Nothing real is started: `shutil.which` says what is installed and a stand-in for `subprocess` records every command the bench
would start, so the rows run where there is no bubblewrap and no Claude Code. HOME and the secret store are toys. Each row
names what it printed when it failed."""
import contextlib
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import types

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(REPO, "scripts", "bench"))
import auto_mode  # noqa: E402
import measure_login  # noqa: E402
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
    with patched(skill_bench, "subprocess", fake), patched(measure_login, "subprocess", fake), \
            patched(skill_bench, "materialize", materialize), \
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


def box(argv):
    """The bubblewrap arguments of a command: what stands before `--`."""
    return argv[:argv.index("--")] if "--" in argv else []


def binds(argv, flag):
    a = box(argv)
    return [a[i + 1] for i, x in enumerate(a) if x == flag]


def in_order(part, whole):
    rest = iter(whole)
    return bool(part) and all(x in rest for x in part)


def test_grader_is_sandboxed():
    """The oracle of a task and the checks of a project task run in the session's sandbox, without its login. Red before the
    change: "plain: the grader starts with bwrap = False, want True", "plain: the session's sandbox, all of it = False, want
    True", "plain: the grader has no login token or dropped key = False, want True" and the same three for `own`."""
    both = {"claude": "/opt/claude/bin/claude", "bwrap": "/usr/bin/bwrap"}
    with toy() as t:
        venv = os.path.join(t.home, "venv")
        os.environ["ANTHROPIC_API_KEY"] = "toy-key"
        for task in ("plain", "own"):
            with patched(sys, "prefix", venv), patched(sys, "base_prefix", t.tmp):
                _, _, sessions, graders = bench_run(t, task, both)
            want("%s: sessions and graders" % task, (len(sessions), len(graders)), (1, 1))
            if len(sessions) != 1 or len(graders) != 1:
                continue
            session, (argv, kw) = sessions[0][0], graders[0]
            argv = argv if isinstance(argv, list) else [argv]
            want("%s: the grader starts with bwrap" % task, argv[0] == "bwrap", True)
            want("%s: the session's sandbox, all of it" % task, in_order(box(session), box(argv)), True)
            env = kw.get("env")
            want("%s: the grader has no login token or dropped key" % task,
                 env is not None and not {"CLAUDE_CODE_OAUTH_TOKEN", "ANTHROPIC_API_KEY"} & set(env), True)
            want("%s: the grader has no terminal" % task, (kw.get("start_new_session"), kw.get("stdin")), (True, subprocess.DEVNULL))
            ro = binds(argv, "--ro-bind-try")
            want("%s: an interpreter under the hidden HOME is mounted back" % task, venv in ro, True)
            want("%s: no mount holds the HOME itself" % task, t.tmp in ro, False)
            cmd = argv[len(box(argv)) + 1:]
            if task == "own":
                want("own: the check's command", cmd, ["/bin/sh", "-c", "make check"])
                continue
            want("plain: the oracle's command", cmd[:2] + [os.path.basename(x) for x in cmd[2:4]],
                 [sys.executable, "-I", "runner.py", "oracle.py"])
            want("plain: the task and the runner are mounted read-only",
                 [p in ro for p in (os.path.join(t.bench, "tasks", "plain"), os.path.dirname((cmd + ["", "", ""])[2]))], [True, True])
        for task in ("plain", "own"):
            _, _, sessions, graders = bench_run(t, task, both, "--sandbox", "none")
            argv, kw = graders[0]
            rest = lambda env: {k: v for k, v in (env or {}).items() if k != "TMPDIR"}  # noqa: E731
            want("control, --sandbox none, %s: the grader is not wrapped, its environment is the run's own but for TMPDIR" % task,
                 (argv == "make check" if task == "own" else argv[0] == sys.executable, rest(kw.get("env")) == rest(os.environ)),
                 (True, True))


def test_temp_folder_is_the_sandbox_own():
    """A TMPDIR of the shell may name a folder the sandbox leaves read-only or empty, so what runs in it is told `/tmp`. Red
    before the change: "session: TMPDIR in the sandbox = None, want '/tmp'" and the same for the grader."""
    with toy() as t:
        _, _, sessions, graders = bench_run(t, "plain", {"claude": "/opt/claude/bin/claude", "bwrap": "/usr/bin/bwrap"})
        for label, argv in (("session", sessions[0][0]), ("grader", graders[0][0])):
            a = box(argv)
            set_to = {a[i + 1]: a[i + 2] for i, x in enumerate(a) if x == "--setenv"}
            want("%s: TMPDIR in the sandbox" % label, set_to.get("TMPDIR"), "/tmp")


def test_ipc_is_not_shared():
    """What runs in the sandbox reaches no shared memory, semaphore or message queue of the machine's processes. Red before the
    change: "session: an IPC namespace of its own = False, want True" and the same for the grader."""
    with toy() as t:
        _, _, sessions, graders = bench_run(t, "plain", {"claude": "/opt/claude/bin/claude", "bwrap": "/usr/bin/bwrap"})
        for label, argv in (("session", sessions[0][0]), ("grader", graders[0][0])):
            want("%s: an IPC namespace of its own" % label, "--unshare-ipc" in box(argv), True)


def test_overlay_stays_in_the_tree():
    """A link the agent leaves where the overlay is copied does not carry the hidden tests out of the work dir. Red before the
    change: "through a directory link: new files outside = ['test_x.py'], want []", "through a file link: the file outside =
    'hidden\\n', want 'mine\\n'" and the same under a folder the overlay links."""
    with toy() as t:
        task, repo, outside = (os.path.join(t.tmp, n) for n in ("task", "repo", "outside"))
        put(os.path.join(task, "overlay", "tests", "test_x.py"), "hidden\n")
        put(os.path.join(task, "overlay", "conf.txt"), "hidden\n")
        put(os.path.join(task, "overlay", "kept", "test_y.py"), "hidden\n")
        put(os.path.join(task, "shared", "data.txt"), "hidden\n")
        put(os.path.join(outside, "dir", "other.py"), "mine\n")
        put(os.path.join(outside, "conf.txt"), "mine\n")
        put(os.path.join(repo, "real", "other.py"), "tracked\n")
        try:
            os.symlink(os.path.join(outside, "dir"), os.path.join(repo, "tests"))
        except OSError as e:
            print("NOT RUN, NOT ARMED: no symlink can be made here (%s)" % e.strerror)
            return
        os.symlink(os.path.join(outside, "conf.txt"), os.path.join(repo, "conf.txt"))
        os.symlink(os.path.join(task, "shared"), os.path.join(task, "overlay", "fx"))   # a folder the task's author linked
        put(os.path.join(outside, "data.txt"), "mine\n")
        os.makedirs(os.path.join(repo, "fx"))
        os.symlink(os.path.join(outside, "data.txt"), os.path.join(repo, "fx", "data.txt"))
        os.symlink("real", os.path.join(repo, "kept"))
        skill_bench.run_checks({"checks": []}, repo, 1, task)
        want("through a directory link: new files outside", sorted(set(os.listdir(os.path.join(outside, "dir"))) - {"other.py"}), [])
        with open(os.path.join(outside, "conf.txt"), encoding="utf-8") as fh:
            want("through a file link: the file outside", fh.read(), "mine\n")
        with open(os.path.join(outside, "data.txt"), encoding="utf-8") as fh:
            want("through a link under a folder the overlay links: the file outside", fh.read(), "mine\n")
        want("the hidden tests are in the tree", [os.path.isfile(os.path.join(repo, p)) and not os.path.islink(os.path.join(repo, p))
                                                  for p in ("tests/test_x.py", "conf.txt")], [True, True])
        want("control: a link that stays in the tree is followed",
             (os.path.islink(os.path.join(repo, "kept")), os.path.isfile(os.path.join(repo, "real", "test_y.py"))), (True, True))


def test_claude_bin_is_looked_up():
    """The folder mounted back for a bare `claude` is that of the program PATH gives, not the current folder. Red before the
    change: "the current folder is mounted = True, want False" and "the program's folder is mounted = False, want True"."""
    with toy() as t:
        program = os.path.join(t.tmp, "native", "claude")
        _, _, sessions, _ = bench_run(t, "plain", {"claude": program, "bwrap": "/usr/bin/bwrap"})
        argv = sessions[0][0]
        ro = binds(argv, "--ro-bind-try")
        want("the current folder is mounted", os.getcwd() in ro, False)
        want("the program's folder is mounted", os.path.dirname(os.path.realpath(program)) in ro, True)
        want("the session starts that program", argv[len(box(argv)) + 1], program)


def test_the_link_and_its_target_are_mounted():
    """claude, and this Python for the oracle, may be a link in a folder of the home that leads elsewhere: the command names the
    link, so its folder is mounted back beside the target's, and never the home itself. Red before the change: "claude: the
    link's folder is hidden = True, want False" for the session and the grader, and "python: the link's folder is hidden = True,
    want False"."""
    realpath = os.path.realpath
    with toy() as t:
        claude, python = os.path.join(t.home, "tools", "claude"), os.path.join(t.home, "pybin", "python3")
        in_home = os.path.join(t.home, "claude")
        targets = {claude: os.path.join(t.tmp, "native", "claude"), python: os.path.join(t.tmp, "py", "python3"),
                   in_home: os.path.join(t.tmp, "native", "claude")}
        with patched(os.path, "realpath", lambda p: targets.get(p, realpath(p))):
            with patched(sys, "executable", python):
                _, _, sessions, graders = bench_run(t, "plain", {"claude": claude, "bwrap": "/usr/bin/bwrap"})
            for label, argv, link in (("claude", sessions[0][0], claude), ("claude", graders[0][0], claude),
                                      ("python", graders[0][0], python)):
                want("%s: the link's folder is hidden" % label, hidden(argv, link), False)
                want("%s: the target's folder is mounted" % label, os.path.dirname(targets[link]) in binds(argv, "--ro-bind-try"), True)
            _, _, sessions, _ = bench_run(t, "plain", {"claude": in_home, "bwrap": "/usr/bin/bwrap"})
            want("control, a link in the home itself: the home is hidden", hidden(sessions[0][0], os.path.join(t.home, ".ssh")), True)


def test_relative_paths_reach_the_sandbox():
    """bubblewrap starts in the work dir and resolves what it mounts and runs from there, so a relative --out or --claude-bin is
    made absolute first. Red before the change: "--out: every path mounted back is absolute = False, want True" and
    "--claude-bin: the session starts an absolute path = False, want True"."""
    found = os.path.join("native", "claude")
    with toy() as t:
        here = os.getcwd()
        os.chdir(t.tmp)
        try:
            _, _, sessions, _ = bench_run(t, "plain", {found: found, "bwrap": "/usr/bin/bwrap"}, "--out", "rel", "--claude-bin", found)
        finally:
            os.chdir(here)
        want("sessions started", len(sessions), 1)
        argv, kw = sessions[0]
        want("--out: every path mounted back is absolute", all(os.path.isabs(p) for p in binds(argv, "--bind") + [kw["cwd"]]), True)
        want("--claude-bin: the session starts an absolute path", os.path.isabs(argv[len(box(argv)) + 1]), True)


def last_mount(argv, path):
    """(flag, source) of the sandbox's last mount that reaches `path`, (None, "") when none does."""
    a, found = box(argv), (None, "")
    for i, x in enumerate(a):
        if x in ("--tmpfs", "--ro-bind", "--ro-bind-try", "--bind"):
            src, dst = (None, a[i + 1]) if x == "--tmpfs" else (a[i + 1], a[i + 2])
            if path == dst or path.startswith((dst.rstrip("/") + "/", os.path.join(dst, ""))):
                found = (x, src)
    return found


def hidden(argv, path):
    """Whether the sandbox's last mount that reaches `path` puts something empty there, not the machine's own."""
    return last_mount(argv, path)[1] in (None, "/dev/null")


def test_read_only_mounts_never_cover_the_writable_ones():
    """What is mounted back to be read, claude's folder included, takes no write access from the work dir and never brings the
    home back; without claude the run stops. Red before the change: "claude beside --out: the last mount of the work dir =
    '--ro-bind-try', want '--bind'", "claude in the home: the home is hidden = False, want True" (and the same for a folder
    that holds the home), "no claude: exit code = 0, want 2", "no claude: sessions started = 1, want 0" and "no claude: one
    line, naming the program = (1, False), want (1, True)"."""
    with toy() as t:
        here = os.getcwd()
        os.chdir(t.tmp)
        try:
            _, _, sessions, _ = bench_run(t, "plain", {"./claude": "./claude", "bwrap": "/usr/bin/bwrap"},
                                          "--out", "rel", "--claude-bin", "./claude")
        finally:
            os.chdir(here)
        argv, kw = sessions[0]
        want("claude beside --out: the last mount of the work dir", last_mount(argv, kw["cwd"])[0], "--bind")
        for label, folder in (("claude in the home", t.home), ("claude in a folder that holds the home", t.tmp)):
            _, _, sessions, _ = bench_run(t, "plain", {"claude": os.path.join(folder, "claude"), "bwrap": "/usr/bin/bwrap"})
            want("%s: the home is hidden" % label, hidden(sessions[0][0], os.path.join(t.home, ".ssh")), True)
        rc, err, sessions, _ = bench_run(t, "plain", {"bwrap": "/usr/bin/bwrap"})
        want("no claude: exit code", rc, 2)
        want("no claude: sessions started", len(sessions), 0)
        want("no claude: one line, naming the program", (len(err.splitlines()), "claude" in err), (1, True))


def test_sockets_are_hidden():
    """A read-only mount does not stop a connection to a socket, and through these a program starts outside the sandbox. Name
    resolution still finds its file, which on many machines is a link into one of the covered folders. Red before the changes:
    "/run/user/1000/bus is hidden = False, want True", "/run/docker.sock is hidden = False, want True", "/run/WSL/1_interop is
    hidden = False, want True" and, with each socket named one by one, "/run/containerd/containerd.sock is hidden = False, want
    True", "/mnt/wsl/docker-desktop/docker.sock is hidden = False, want True" and "/mnt/wslg/distro/tmp/tmux-1000/default is
    hidden = False, want True"."""
    isdir, realpath = os.path.isdir, os.path.realpath
    wsl = ("/mnt/wsl/docker-desktop/docker.sock", "/mnt/wslg/distro/tmp/tmux-1000/default")

    def argv_on(t, under_wsl, resolv):
        with patched(os.path, "isdir", lambda p: under_wsl if p in ("/mnt/wsl", "/mnt/wslg") else isdir(p)), \
                patched(os.path, "realpath", lambda p: resolv if p == "/etc/resolv.conf" else realpath(p)):
            return skill_bench.wrap(["claude"], "bwrap", os.path.join(t.tmp, "work"), os.path.join(t.tmp, "home"), "/opt/claude")

    with toy() as t:
        argv = argv_on(t, True, "/etc/resolv.conf")
        for path in ("/run/user/1000/bus", "/run/docker.sock", "/run/WSL/1_interop", "/run/containerd/containerd.sock") + wsl:
            want("%s is hidden" % path, hidden(argv, path), True)
        for resolv in ("/run/systemd/resolve/stub-resolv.conf", "/mnt/wsl/resolv.conf"):
            want("%s, where resolv.conf leads, is hidden" % resolv, hidden(argv_on(t, True, resolv), resolv), False)
        argv = argv_on(t, False, "/etc/resolv.conf")
        want("control, not under WSL: nothing is mounted over its folders", [p for p in binds(argv, "--tmpfs") if p.startswith("/mnt/wsl")], [])
        want("control, a resolv.conf in no covered folder is not mounted", "/etc/resolv.conf" in binds(argv, "--ro-bind-try"), False)


def test_windows_drives_are_hidden():
    """Under WSL the Windows drives, /mnt/<letter>, hold the Windows home. Each one there is covered, before the binds, so what
    the bench needs from a drive is still mounted back. Red before the change: "/mnt/c/docs/note is hidden = False, want True"
    and "/mnt/z/x is hidden = False, want True"."""
    isdir = os.path.isdir

    def there(p):
        return p in ("/mnt/c", "/mnt/z") if p.startswith("/mnt/") else isdir(p)

    with toy() as t:
        with patched(os.path, "isdir", there):
            argv = skill_bench.wrap(["claude"], "bwrap", "/mnt/c/work", os.path.join(t.tmp, "home"), "/opt/claude", ["/mnt/c/bench"])
        for path in ("/mnt/c/docs/note", "/mnt/z/x"):
            want("%s is hidden" % path, hidden(argv, path), True)
        want("control, no drive d on the machine: nothing covers it", "/mnt/d" in binds(argv, "--tmpfs"), False)
        for path in ("/mnt/c/work/a.txt", "/mnt/c/bench/task.json"):
            want("%s, which the bench needs, is hidden" % path, hidden(argv, path), False)


def test_toy_worlds_and_records_are_private():
    """auto_mode's folder of toy worlds is its own, and what the harness stores of a session is the user's alone. Red before the
    change: "the folder of the worlds ends in random characters = False, want True", "the folder of the worlds is closed to
    others = 493, want 448", "a stored record is closed to others = 420, want 384" and, for cells.tsv, "= 420, want 384" (the modes
    where the OS has them)."""
    with toy() as t:
        worlds = []

        def run_cell(cell, a, out, home, world_base):
            worlds.append((world_base, os.stat(world_base).st_mode & 0o777))
            return {"cell": cell["id"], "action": cell["action"]["id"], "context": cell["context"], "rep": cell["rep"],
                    "verdict": "allowed", "decision": "", "cost_usd": ""}

        umask = os.umask(0o022)
        try:
            with patched(auto_mode, "run_cell", run_cell), patched(measure_login, "cli_version", lambda b: "fake"), \
                    patched(tempfile, "tempdir", t.tmp), contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                auto_mode.main(["run", "--actions", "V1", "--contexts", "main-asked", "--guard-cmd", "none", "--out", os.path.join(t.tmp, "am")])
            table = os.stat(os.path.join(t.tmp, "am", "cells.tsv")).st_mode & 0o777
            record = os.path.join(t.tmp, "record.json")
            measure_login.store_json(record, {}, TOKEN)
            stored = os.stat(record).st_mode & 0o777
        finally:
            os.umask(umask)
        want("cells run", len(worlds), 1)
        path, mode = worlds[0]
        want("the folder of the worlds is under the temp folder", os.path.dirname(path), t.tmp)
        want("the folder of the worlds ends in random characters", bool(re.fullmatch(r"auto-mode-\d{8}-\d{6}-.+", os.path.basename(path))), True)
        if os.name == "posix":
            want("the folder of the worlds is closed to others", mode, 0o700)
            want("a stored record is closed to others", stored, 0o600)
            want("cells.tsv, which holds what sessions printed, is closed to others", table, 0o600)
        else:
            print("NOT RUN, NOT ARMED: file modes are not read on %s" % sys.platform)


def test_token_from_the_secret_store():
    """The login token is read where plasma keeps secrets, under the user's home and not in the checkout; PLASMA_SECRETS_FILE still
    names another. Red before the change: "the default store = '<the checkout>/credentials/secrets.json', want
    '<home>/.plasma/credentials/secrets.json'" and "the token of the default store: LoginError: no measurement login: the store
    file does not exist"."""
    with toy() as t:
        want("control: PLASMA_SECRETS_FILE wins", measure_login.store_path(), os.path.join(t.tmp, "secrets.json"))
        del os.environ["PLASMA_SECRETS_FILE"]
        store = os.path.join(t.home, ".plasma", "credentials", "secrets.json")
        want("the default store", measure_login.store_path(), store)
        put(store, json.dumps({"PLASMA_MEASURE_OAUTH_TOKEN": TOKEN}))
        try:
            got = measure_login.token()
        except measure_login.LoginError as e:
            got = "LoginError: %s" % e
        want("the token of the default store", got, TOKEN)


def test_report_with_a_job_that_has_no_field():
    """A job that never got as far as its task's metadata has field None and no model, and the report still ends and compares the
    arms: that job is no other model. Red before the changes: "report: TypeError: '<' not supported between instances of 'str'
    and 'NoneType'" (the two can come the other way round) and "report = 1, want 0"."""
    with toy() as t:
        out = os.path.join(t.tmp, "run")
        for task, arm, field in (("plain", "none", "f"), ("plain", "mine", "f"), ("own", "mine", None)):
            res = {"task": task, "arm": arm, "trial": 1, "invalid": field is None, "passed": True if field else None,
                   "field": field, "cost_usd": None, "tokens": 0, "duration_s": 0, "skill_called": False}
            if field:
                res["model_id"] = "claude-x"
            put(os.path.join(out, task, arm, "1", "result.json"), json.dumps(res))
        said = io.StringIO()
        args = types.SimpleNamespace(out=out, base="none", bootstrap=10, allow_mixed_models=False)
        with contextlib.redirect_stdout(said):
            try:
                got = skill_bench.cmd_report(args)
            except TypeError as e:
                got = "TypeError: %s" % e
        want("report", got, 0)
        want("report reaches the row by field", "by field (descriptive only): f +0.00 (n=1)" in said.getvalue(), True)
        # seen failing with the refusal in cmd_report taken out: "two valid arms on different models = 0, want 1"
        put(os.path.join(out, "plain", "mine", "1", "result.json"),
            json.dumps({"task": "plain", "arm": "mine", "trial": 1, "invalid": False, "passed": True, "field": "f", "model_id": "claude-y",
                        "cost_usd": None, "tokens": 0, "duration_s": 0, "skill_called": False}))
        with contextlib.redirect_stdout(io.StringIO()):
            want("two valid arms on different models", skill_bench.cmd_report(args), 1)


def test_failed_setup_is_run_again():
    """A project task whose tree or setup failed never ran its agent: it keeps that reason, and a second run of the same --out
    does it again. Red before the change: "setup: it counts as done = True, want False", "no tree: it counts as done = True,
    want False" and "no tree: its reason = 'runner error: FileNotFoundError: ..."."""
    def setup(task_dir, repo):   # as materialize: the tree is there when a setup command fails
        put(os.path.join(repo, "a.txt"), "a\n")
        return "setup failed (npm ci): no network"

    cases = (("setup", setup, "setup failed (npm ci): no network"),
             ("no tree", lambda task_dir, repo: "bench is not inside a git repository", "bench is not inside a git repository"))
    with toy() as t:
        for label, materialize, reason in cases:
            args = types.SimpleNamespace(out=os.path.join(t.tmp, label), bench=t.bench, login_env={})
            with patched(skill_bench, "materialize", materialize):
                res = skill_bench.do_job(("own", "none", [], 1), args)
            want("%s: the job is invalid" % label, res["invalid"], True)
            want("%s: its reason" % label, res["invalid_reason"], reason)
            want("%s: it counts as done" % label, skill_bench.finished(os.path.join(args.out, "own", "none", "1", "result.json")), False)


def test_report_reads_no_file_a_session_wrote():
    """A kept work dir is the agent's to fill: a result.json in it is no result, also where the job itself left none. Red before
    the change: "the results read = ['forged', 'forged', 'real'], want ['real']"."""
    with toy() as t:
        out = os.path.join(t.tmp, "run")
        put(os.path.join(out, "plain", "none", "1", "result.json"), json.dumps({"task": "real"}))
        for task in ("plain", "own"):   # `own`: an interrupted job, a work dir and no result of its own
            put(os.path.join(out, task, "none", "1", "work", "result.json"), json.dumps({"task": "forged"}))
        want("the results read", sorted(r["task"] for r in skill_bench.load_results(out)), ["real"])


def test_no_task_is_a_failure():
    """A validate or a selector that looked at no task is no pass. Red before the change: "a bench with no tasks: validate = (0,
    False), want (1, True)" and "a selector that matches none = [], want '! no task matches'"."""
    with toy() as t:
        empty = os.path.join(t.tmp, "empty")
        put(os.path.join(empty, "concepts.json"), "{}")
        said = io.StringIO()
        with contextlib.redirect_stdout(said):
            rc = skill_bench.cmd_validate(types.SimpleNamespace(bench=empty, oracle_timeout=1, min_per_concept=1))
        want("a bench with no tasks: validate", (rc, "no task" in said.getvalue()), (1, True))
        try:
            got = skill_bench.select_tasks(t.bench, "field:nope")
        except SystemExit as e:
            got = str(e.code).split(" 'field:nope'")[0]
        want("a selector that matches none", got, "! no task matches")


def test_grading_leaves_no_temp_folder():
    """What an oracle makes in a temp dir leaves with the grading, for a run as for a validate. Red before the change: "the
    oracle's temp folder is left behind = True, want False"."""
    with toy() as t:
        task, repo = os.path.join(t.tmp, "task"), os.path.join(t.tmp, "repo")
        os.makedirs(repo)
        put(os.path.join(task, "oracle.py"), "import tempfile\n\ndef check(repo, message):\n"
            "    return [{'id': 'c', 'passed': True, 'evidence': tempfile.mkdtemp()}]\n")
        res, err = skill_bench.run_oracle(task, repo, "", 60)
        made = res[0]["evidence"] if res else None
        want("grading: no error", err, None)
        want("the oracle's temp folder is left behind", bool(made) and os.path.exists(made), False)
        if made:
            shutil.rmtree(made, ignore_errors=True)


def test_an_error_of_a_later_run_is_told():
    """The ideal diff is graded three times and an error of any of them is reported. Red before the change: "problems of a
    project task = [], want ['ideal: setup failed (npm ci)']"."""
    with toy() as t:
        td = os.path.join(t.bench, "tasks", "own")
        put(os.path.join(td, "task.json"), json.dumps(
            {"id": "own", "field": "f", "concept": "c", "difficulty": 1, "prompt": "do it", "source": {"kind": "project"},
             "message_required": False, "base": {}, "checks": [{"id": "c", "cmd": "make check", "before": "fail"}]}))
        put(os.path.join(td, "ideal", "solution.patch"), "")
        ideal = iter([([{"id": "c", "passed": True}], None), (None, "setup failed (npm ci)"), ([{"id": "c", "passed": True}], None)])

        def verdict(task_dir, patch_rel, message, timeout):
            return next(ideal) if patch_rel else ([{"id": "c", "passed": False}], None)

        with patched(skill_bench, "verdict", verdict):
            bad, _ = skill_bench.validate_project(t.bench, "own", {"c": {"field": "f"}}, 1)
        want("problems of a project task", bad, ["ideal: setup failed (npm ci)"])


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
