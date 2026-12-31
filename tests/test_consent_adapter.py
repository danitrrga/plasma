#!/usr/bin/env python3
"""Part 1.1 (consent window), unit U2: the `omarchy` adapter, scripts/consent/omarchy. The security part is the
deadline (the hook's own timeout kills the call and fails closed, so an adapter that waits forever turns a
forgotten window into a hung session) and "exit 0 only on yes": the keys the window reads, typed here into a real
terminal (a pty of the system).

Nothing here opens a window: the launcher (`omarchy-launch-floating-terminal-with-presentation`) is a fake on PATH,
and the adapter is copied into a toy plasma root with a toy stack's config/gateway.json.

  (b) the launcher writes yes: exit 0          (c) it writes no: exit 1; anything but yes (garbage) is not 0 either
  (d) no WAYLAND_DISPLAY / no launcher / unreadable gateway.json: exit 3 at once (under 1 s), reason on stderr
  (e) the table of keys: the adapter is loaded as a module, DRAIN_S set to 0, and show() runs on a pty
  (f) the whole way, launcher -> viewer on a pty -> the adapter's exit code, with the real DRAIN_S

Seen failing before the adapter existed (the test run on the tree without scripts/consent/omarchy):
  FAIL adapter exists -- adapter missing: .../scripts/consent/omarchy   (1 FAIL, rc=1)
Negative controls, each a one-line mutation of the finished adapter (FAIL lines of this file):
  answer == "yes" -> always 0: "c: no: exit 1 -- rc=0 after 0.2 s"
  WAYLAND_DISPLAY check removed: "d: no WAYLAND_DISPLAY: exit 3 ... -- rc=4 after 2.05 s"
  the letter y taken as a yes: "y = yes, want no", "right, y, Enter = yes, want no"
  the marked word not looked at (Enter always says yes): "Enter at once = yes, want no"
  the time limit read as an answer: "nobody there = no, want timeout"
  typed keys kept (no drain, TCSANOW): "f: a yes typed before the question is thrown away: exit 1 -- rc=0"
  the terminal's mode not restored: "... gives the terminal back as it was -- rc=130 given_back=False"
The window's order (the request of the drawing, painted by the small terminal of `painted` and compared line by line):
  the changes left out, as in the drawing's sample: "lines with abc123 = 0, want 1"
  an empty value shown: "a line Changes with nothing beside it"
  the command printed as it came: "an escape sequence reached the screen"
  what is asked not held to one line: "every line of a command stays, and no other text makes a line of its own"
  the cursor not moved back up: "keys that move the mark redraw the two words in their place"
  long lines left to the terminal, on one 40 columns wide: "a line longer than the window goes on beside its grey
  word", and the screen it printed had `Changes  push to origin/main: main (abc1234), 1 commit that origin lacks:
  "show the request"` on one line
"""
import json
import os
import re
import shutil
import signal
import subprocess
import sys
import time

if sys.platform != "linux":  # Windows and macOS: SKIP (phase 10 context, decisions)
    print("NOT RUN, NOT ARMED: the consent window is a Linux-only tool: it reads its keys from a POSIX terminal")
    sys.exit(77)

import pty  # noqa: E402  (POSIX only, after the gate above)
import select  # noqa: E402
import termios  # noqa: E402

sys.path.insert(0, os.path.dirname(os.path.realpath(__file__)))
import sandbox  # noqa: E402

HERE = os.path.dirname(os.path.realpath(__file__))
ADAPTER = os.path.join(os.path.dirname(HERE), "scripts", "consent", "omarchy")
ASKED = b"Yes, run it"  # on the screen once the window waits for a key
BAD = []


def need(ok, what, detail=""):
    print(("PASS " if ok else "FAIL ") + what + ("" if ok or not detail else " -- " + detail))
    if not ok:
        BAD.append(what)


# The fake launcher: it gets what the real one gets, one string, the viewer command line. It checks the shape
# (`... omarchy --show REQUEST RESULT`, the request readable), then answers as FAKE_ANSWER says: a word to write
# to RESULT, `never` to sleep (the pid is recorded so the test can clean up and check the adapter kills it), or
# `pty:EARLY:KEYS` (hex) to run the viewer on a real terminal, type EARLY before the question and KEYS after it.
LAUNCHER = """#!/usr/bin/env python3
import os, pty, select, shlex, subprocess, sys, time
argv = shlex.split(sys.argv[1])
i = argv.index("--show")
request, result = argv[i + 1], argv[i + 2]
open(request).read()
open(os.environ["FAKE_LOG"], "a").write("launched pid=%d\\n" % os.getpid())
answer = os.environ["FAKE_ANSWER"]
if answer.startswith("pty:"):
    early, keys = (bytes.fromhex(part) for part in answer.split(":")[1:])
    master, slave = pty.openpty()
    viewer = subprocess.Popen(argv, stdin=slave, stdout=slave, stderr=slave)
    os.write(master, early)
    seen = b""
    while viewer.poll() is None:
        if select.select([master], [], [], 0.05)[0]:
            seen += os.read(master, 1024)
            if keys and b"Yes, run it" in seen:
                os.write(master, keys)
                keys = b""
elif answer == "never":
    time.sleep(8)
else:
    open(result, "w").write(answer)
"""


def world(tmp, timeout_s=4, gateway=True):
    # Two roots: the adapter in the toy engine, the gateway in the toy stack (<stack>, HOME being tmp).
    root, stack = os.path.join(tmp, "engine"), sandbox.stack_of(tmp)
    os.makedirs(os.path.join(root, "scripts", "consent"))
    os.makedirs(os.path.join(stack, "config"))
    adapter = os.path.join(root, "scripts", "consent", "omarchy")
    shutil.copy(ADAPTER, adapter)
    if gateway:
        with open(os.path.join(stack, "config", "gateway.json"), "w") as f:
            json.dump({"consent": {"adapter": "omarchy", "timeout_s": timeout_s, "rules": []}}, f)
    return adapter


def fakebin(tmp, launcher=True):
    # PATH is this directory and nothing else (python3 is linked in for the fake's shebang): the real launcher lives
    # in /usr/bin, and a missing fake must mean "missing", never "the real window opens".
    d = os.path.join(tmp, "bin")
    os.makedirs(d, exist_ok=True)
    if not os.path.exists(os.path.join(d, "python3")):
        os.symlink(sys.executable, os.path.join(d, "python3"))
    if launcher:
        p = os.path.join(d, "omarchy-launch-floating-terminal-with-presentation")
        with open(p, "w") as f:
            f.write(LAUNCHER)
        os.chmod(p, 0o755)
    return d


def request(tmp, **over):
    r = {"project": "toy", "cwd": "/tmp/x", "session_id": "s", "command": "git push origin main",
         "what": "Push to a production branch: ship it", "changes": ["1 commit: abc123 fix"],
         "risks": ["What is pushed goes live"], "requested_at": "t"}
    r.update(over)
    p = os.path.join(tmp, "req.json")
    with open(p, "w") as f:
        json.dump(r, f)
    os.chmod(p, 0o600)
    return p


def run(adapter, req, tmp, answer="never", wayland="wayland-0", launcher=True, limit=12):
    """-> (rc, seconds, stderr); rc None when the harness had to kill it after `limit` seconds."""
    env = {"PATH": fakebin(tmp, launcher), "FAKE_ANSWER": answer,
           "FAKE_LOG": os.path.join(tmp, "log"), "XDG_RUNTIME_DIR": tmp, "HOME": tmp}
    if wayland:
        env["WAYLAND_DISPLAY"] = wayland
    t0 = time.monotonic()
    p = subprocess.Popen([sys.executable, "-I", adapter, req], env=env, stdin=subprocess.DEVNULL,
                         stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, start_new_session=True)
    try:
        _, err = p.communicate(timeout=limit)
        rc = p.returncode
    except subprocess.TimeoutExpired:
        sandbox.deliberate_kill("test_consent_adapter")
        os.killpg(p.pid, signal.SIGKILL)
        _, err = p.communicate()
        rc = None
    return rc, time.monotonic() - t0, err


# Loads the adapter as a module, sets the time that typed keys are thrown away to 0 and calls the window.
SHOW = """import importlib.machinery, importlib.util, sys
loader = importlib.machinery.SourceFileLoader("adapter", sys.argv[1])
module = importlib.util.module_from_spec(importlib.util.spec_from_loader("adapter", loader))
loader.exec_module(module)
module.DRAIN_S = 0
module.show(sys.argv[2], sys.argv[3])
"""


def typed(tmp, keys, timeout_s=30, columns=None, **over):
    """Show the window on a pty (`columns` wide, or of no size) and type `keys` once it asks; keys None closes the
    terminal instead.
    -> (the word in the result file or None, exit code, what was on the screen, terminal given back as it was)."""
    adapter, req, res = world(tmp, timeout_s), request(tmp, **over), os.path.join(tmp, "res")
    master, slave = pty.openpty()
    if columns:
        termios.tcsetwinsize(slave, (24, columns))
    before = termios.tcgetattr(slave)
    p = subprocess.Popen([sys.executable, "-I", "-c", SHOW, adapter, req, res], stdin=slave, stdout=slave,
                         stderr=slave, env={"PATH": fakebin(tmp), "HOME": tmp}, start_new_session=True)
    seen, sent, end = b"", False, time.monotonic() + 10
    while p.poll() is None and time.monotonic() < end:
        if master is None:
            time.sleep(0.02)
            continue
        if select.select([master], [], [], 0.02)[0]:
            seen += os.read(master, 4096)
        if not sent and ASKED in seen:
            sent = True
            if keys is None:
                os.close(master)
                master = None
            else:
                for key in keys:
                    os.write(master, key)
    if p.poll() is None:
        sandbox.deliberate_kill("test_consent_adapter")
        os.killpg(p.pid, signal.SIGKILL)
    p.wait()
    while master is not None and select.select([master], [], [], 0)[0]:  # what was still on its way at the exit
        seen += os.read(master, 4096)
    given_back = master is None or termios.tcgetattr(slave) == before
    for fd in (master, slave):
        if fd is not None:
            os.close(fd)
    word = open(res).read() if os.path.exists(res) else None
    return word, p.returncode, seen.decode("utf-8", "replace"), given_back


def painted(stream):
    """What a terminal is left showing after `stream`, enough of one for what the window writes: a list of lines, each a
    list of (character, the attributes it was written with: 1 bold, 2 dim, 7 reversed, anything else a fixed colour)."""
    rows, r, c, on = [[]], 0, 0, frozenset()
    for tok in re.findall(r"\x1b\][^\x07\x1b]*(?:\x07|\x1b\\)|\x1b\[[0-9;?]*[A-Za-z]|.", stream, re.S):
        if tok.startswith("\x1b["):
            args, kind = tok[2:-1], tok[-1]
            if kind == "m":
                for n in (int(a or 0) for a in args.split(";")):
                    off = {0: on, 22: {1, 2}, 27: {7}}.get(n)
                    on = on - off if off is not None else on | {n}
            elif kind == "H":
                r = c = 0
            elif kind == "J":
                del rows[r + 1:]
                del rows[r][0 if args == "2" else c:]
            elif kind == "A":
                r = max(r - int(args or 1), 0)
        elif tok == "\r":
            c = 0
        elif tok == "\n":
            r += 1
        elif not tok.startswith("\x1b]"):
            rows += [[] for _ in range(r + 1 - len(rows))]
            rows[r] += [(" ", frozenset())] * (c - len(rows[r]))
            rows[r][c:c + 1] = [(tok, on)]
            c += 1
    return rows


def text(rows):
    """The lines of a painted screen, without the blank ones above and below."""
    return "\n".join("".join(ch for ch, _ in row).rstrip() for row in rows).strip("\n").split("\n")


def attrs(rows, line, word):
    """The attributes of every character of `word` on the first line that holds it."""
    for row in rows:
        shown = "".join(ch for ch, _ in row)
        if line in shown and word in shown:
            at = shown.index(word)
            return {a for _, a in row[at:at + len(word)]}
    return set()


def window(tmp, keys=(b"\r",), timeout_s=125, **over):
    """The window of a request, as the terminal is left showing it: (the stream, the painted rows, the lines).
    With the 125 s of the default the window says 120 s, as the drawing."""
    screen = typed(tmp, list(keys), timeout_s=timeout_s, **over)[2]
    rows = painted("the launcher's logo\n" + screen)
    return screen, rows, text(rows)


# The request of the drawing (demo/settled/consent-window.html, state `asks`), and the window as it draws it.
DRAWN_REQUEST = {"project": "shop", "cwd": "", "command": "git push origin main",
                 "what": "Push to a production branch", "changes": [],
                 "risks": ["What is pushed goes live", "The deploy may run database migrations"]}
DRAWN = """Push to a production branch
shop

   git push origin main

Risks    What is pushed goes live
         The deploy may run database migrations

   No    Yes, run it

The answer is no after 120 s.""".split("\n")


def screen_checks(tmpdir):
    screen, rows, lines = window(tmpdir(), **DRAWN_REQUEST)
    need(lines == DRAWN, "the request of the drawing shows as drawn, line by line", "\n" + "\n".join(lines))
    need("\x1b]0;plasma asks" in screen, "the window's title is plasma asks", repr(screen[:120]))
    need(screen.rfind("\x1b[?25h") >= screen.rfind("\x1b[?25l"), "the cursor is not left hidden")
    for line, word, want in (("Push to a", "Push to a production branch", {1}), ("shop", "shop", {2}),
                             ("git push", "git push origin main", {2, 7}), ("Risks", "Risks", {2}),
                             ("Risks", "What is pushed", set()), ("No ", " No ", {7}), ("No ", "Yes, run it", set()),
                             ("The answer", "The answer is no after 120 s.", {2})):
        got = attrs(rows, line, word)
        need(got == {frozenset(want)}, "%r is written with %s" % (word, sorted(want) or "nothing"), str(got))

    # the arrow, then nobody: the last thing drawn is the redraw, with the yes marked
    _, rows, lines = window(tmpdir(), keys=(b"\x1b[C",), timeout_s=7, **DRAWN_REQUEST)
    need(lines == DRAWN[:-1] + ["The answer is no after 2 s."]
         and attrs(rows, "No ", "Yes, run it") == {frozenset({7})}
         and attrs(rows, "No ", "No") == {frozenset()},
         "keys that move the mark redraw the two words in their place", "\n" + "\n".join(lines))

    _, rows, lines = window(tmpdir())  # changes and a folder, which the drawing's sample did not have
    count = sum("abc123" in l for l in lines)
    need(count == 1, "lines with abc123 = %d, want 1" % count)
    want = ["Push to a production branch: ship it", "toy", "", "   git push origin main", "",
            "Changes  1 commit: abc123 fix", "Risks    What is pushed goes live", "Folder   /tmp/x", "",
            "   No    Yes, run it", "", "The answer is no after 120 s."]
    need(lines == want, "Changes, Risks and Folder stand under the command in this order", "\n" + "\n".join(lines))

    _, rows, lines = window(tmpdir(), changes=["", "  "], risks=[], cwd="")
    alone = [l.strip() for l in lines if l.strip() in ("Changes", "Risks", "Folder")]
    need(not alone, "a line %s with nothing beside it" % (alone[0] if alone else "of the two columns"))
    want = ["Push to a production branch: ship it", "toy", "", "   git push origin main", "",
            "   No    Yes, run it", "", "The answer is no after 120 s."]
    need(lines == want, "a request with nothing for the two columns has none of them", "\n" + "\n".join(lines))

    _, rows, lines = window(tmpdir(), command="cd /srv\n\ngit push", what="Push\n\nRisks    none",
                            project="toy\nThe answer is no", changes=["one\ntwo"])
    want = ["Push Risks none", "toy The answer is no", "", "   cd /srv", "", "   git push", "",
            "Changes  one", "         two"]
    need(lines[:9] == want, "every line of a command stays, and no other text makes a line of its own",
         "\n" + "\n".join(lines))
    need(all(attrs(rows, l, l) == {frozenset({2, 7})} for l in ("cd /srv", "git push")),
         "each line of a command is on the command's ground")

    # 40 columns leave 31 beside the grey words: the first line of `abc1234` fills them to the last one
    _, rows, lines = window(tmpdir(), columns=40, cwd="/srv/abcdefghij/abcdefghij/abcdefghij",
                            changes=['push to origin/main: main (abc1234), 1 commit that origin lacks: "show the request"'],
                            risks=["What is pushed goes live", "The deploy may run database migrations"])
    want = ["Changes  push to origin/main: main", "         (abc1234), 1 commit that origin",
            '         lacks: "show the request"', "Risks    What is pushed goes live",
            "         The deploy may run database", "         migrations",
            "Folder   /srv/abcdefghij/abcdefghij/abcd", "         efghij"]
    need(lines[5:13] == want, "a line longer than the window goes on beside its grey word", "\n" + "\n".join(lines))

    def said(sign):
        over = {k: v % sign for k, v in (("project", "p%s"), ("what", "w%s"), ("command", "c%s"), ("cwd", "/d%s"))}
        return window(tmpdir(), changes=["g%s" % sign], risks=["r%s" % sign], **over)

    (plain, _, _), (hostile, _, lines) = said(""), said("\x1b[2J\x1b]0;pwned\x07\r")
    need(hostile.count("\x1b") == plain.count("\x1b") and "\x07" not in hostile
         and sum("\\x1b[2J\\x1b]0;pwned\\x07\\x0d" in l for l in lines) == 6,
         "an escape sequence reached the screen" if hostile.count("\x1b") != plain.count("\x1b") or "\x07" in hostile
         else "each of the six texts shows what it holds as characters", repr(hostile[:400]))


RIGHT, LEFT, TAB, ENTER = b"\x1b[C", b"\x1b[D", b"\t", b"\r"
KEYS = (
    ("Enter at once", [ENTER], "no"),
    ("right, Enter", [RIGHT, ENTER], "yes"),
    ("Tab, Enter", [TAB, ENTER], "yes"),
    ("right in application mode, Enter", [b"\x1bOC", ENTER], "yes"),
    ("right, left, Enter", [RIGHT, LEFT, ENTER], "no"),
    ("Tab, Tab, Enter", [TAB, TAB, ENTER], "no"),
    ("y", [b"y", ENTER], "no"),
    ("Y", [b"Y", ENTER], "no"),
    ("right, y, Enter", [RIGHT, b"y", ENTER], "no"),
    ("another letter", [b"j", ENTER], "no"),
    ("up arrow", [b"\x1b[A", ENTER], "no"),
    ("Escape", [b"\x1b"], "no"),
    ("Ctrl-C", [b"\x03"], "no"),
    ("Ctrl-D", [b"\x04"], "no"),
    ("the input ends", None, "no"),  # the other side of the pty closes; the viewer has no controlling terminal here
)


def main():
    if not os.path.exists(ADAPTER):
        need(False, "adapter exists", "adapter missing: " + ADAPTER)
        return
    tmps = []

    def tmpdir():
        d = sandbox.mkdtemp("consent-adapter-")  # removed at exit too, whatever raises below
        tmps.append(d)
        return d

    try:
        # (b) yes, (c) no, and anything else
        for answer, want, label in (("yes", 0, "b: yes"), ("no", 1, "c: no"), ("yes\n", 0, "b: yes with a newline"),
                                    ("YES", 1, "c: not exactly yes (YES) is not a yes"),
                                    ("", 4, "c: an empty result is not a yes (and not an answer: it waits, then times out)"),
                                    ("garbage", 1, "c: garbage is not a yes")):
            t = tmpdir()
            rc, secs, err = run(world(t), request(t), t, answer=answer, limit=6)
            need(rc == want and secs < 3, label + ": exit %d" % want, "rc=%s after %.1f s, stderr=%r" % (rc, secs, err[:200]))
            reap(t)

        # (d) cannot ask: exit 3 at once
        for label, kw, mk in (("d: no WAYLAND_DISPLAY", {"wayland": ""}, {}),
                              ("d: no launcher", {"launcher": False}, {}),
                              ("d: no gateway.json", {}, {"gateway": False})):
            t = tmpdir()
            rc, secs, err = run(world(t, **mk), request(t), t, limit=6, **kw)
            need(rc == 3 and secs < 1 and err.strip(), label + ": exit 3 in under 1 s, reason on stderr",
                 "rc=%s after %.2f s, stderr=%r" % (rc, secs, err[:200]))
            need(not launcher_pids(t), label + ": nothing was launched")
        t = tmpdir()
        rc, secs, err = run(world(t), os.path.join(t, "nope.json"), t, limit=6)
        need(rc == 3 and secs < 1, "d: a request file that is not there: exit 3", "rc=%s %r" % (rc, err[:200]))

        # (e) the table of keys
        for name, keys, want in KEYS:
            word, rc, screen, given_back = typed(tmpdir(), keys)
            need(word == want, "%s = %s, want %s" % (name, word, want), screen[-300:])
            need(rc == 130 and given_back, "%s: the viewer exits 130 and gives the terminal back as it was" % name,
                 "rc=%s given_back=%s" % (rc, given_back))
        word, rc, screen, given_back = typed(tmpdir(), [], timeout_s=4)  # the window gives up after 1 s
        need(word == "timeout", "nobody there = %s, want timeout" % word, screen[-300:])
        need(rc == 130 and given_back, "nobody there: the viewer exits 130 and gives the terminal back as it was",
             "rc=%s given_back=%s" % (rc, given_back))
        t = tmpdir()
        adapter, req, res = world(t), request(t), os.path.join(t, "res")
        p = subprocess.run([sys.executable, "-I", "-c", SHOW, adapter, req, res], env={"PATH": fakebin(t), "HOME": t},
                           capture_output=True, text=True, timeout=10, stdin=subprocess.DEVNULL)
        word = open(res).read() if os.path.exists(res) else None
        need(word == "no" and p.returncode == 130, "no terminal = %s, want no" % word, "rc=%s %s" % (p.returncode, p.stderr[-300:]))

        # What is on the screen: everything that is asked, and nothing in it can repaint the screen.
        screen_checks(tmpdir)

        # (f) the whole way: what is typed in the window is the adapter's exit code
        for label, early, keys, timeout_s, want in (
                ("f: right, Enter in the window", b"", RIGHT + ENTER, 30, 0),
                ("f: y, Enter in the window", b"", b"y" + ENTER, 30, 1),
                ("f: a yes typed before the question is thrown away", TAB + ENTER, ENTER, 30, 1),
                ("f: nobody types", b"", b"", 8, 4)):
            t = tmpdir()
            answer = "pty:%s:%s" % (early.hex(), keys.hex())
            rc, secs, err = run(world(t, timeout_s), request(t), t, answer=answer, limit=10)
            need(rc == want, label + ": exit %d" % want, "rc=%s after %.1f s, stderr=%r" % (rc, secs, err[:200]))
            if want == 4:
                need("gave up" in err, label + ": the window itself gave up", err[:200])
            reap(t)
        t = tmpdir()
        rc, secs, err = run(world(t), request(t), t, answer="timeout", limit=6)
        need(rc == 4 and secs < 3, "f: a timeout answer in the result file: exit 4", "rc=%s after %.1f s" % (rc, secs))
    finally:
        for d in tmps:
            reap(d)
            shutil.rmtree(d, ignore_errors=True)


def launcher_pids(tmp):
    try:
        return [int(l.split("pid=")[1]) for l in open(os.path.join(tmp, "log")) if l.startswith("launched")]
    except OSError:
        return []


def reap(tmp):
    for pid in launcher_pids(tmp):
        try:
            sandbox.deliberate_kill("test_consent_adapter")
            os.kill(pid, signal.SIGKILL)
        except OSError:
            pass


main()
print("%d FAIL" % len(BAD) if BAD else "all passed")
sys.exit(1 if BAD else 0)
