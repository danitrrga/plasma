#!/usr/bin/env python3
"""The numbers a person reads in `plasma metrics`.

1. The node cases of scripts/metrics/test-harness-metrics.mjs: exit 0 AND "cases run: N" with N > 0 (a run of no case
   exits 0 as well). Control: the same cases against a copy of harness-metrics.mjs that ignores --transcript-key are red.
2. The instruction rows of harness-baseline.mjs over toy projects, by what a session loads (docs/harness-facts.md,
   "What drops AGENTS.md").

Seen failing with an AGENTS.md above the temp folder, before it was looked for there: "no instruction file: warns = False, want
True".

Seen failing before fenced blocks were dropped and files were counted by real path: the instruction rows also held
"...\\example.md (@ import)", the file a fenced line names, and "...\\linked\\one.md (@ import)", docs/one.md a second time.

Seen failing on the script before its repair: "AGENTS.md alone: instruction rows = {'AGENTS.md (imported by CLAUDE.md)': 0,
'CLAUDE.md (user)': 55}" and "AGENTS.md alone: warns of missing instructions = True, want False".

Seen failing while only an import from CLAUDE.md filled the row: ".claude\\CLAUDE.md that imports AGENTS.md: its row = 0, want 84"
and the same for CLAUDE.local.md."""
import json
import os
import re
import shutil
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.realpath(__file__)))
import sandbox  # noqa: E402

METRICS = os.path.join(sandbox.PLASMA, "scripts", "metrics")
CLAUDE_FILES = ("CLAUDE.md", "CLAUDE.local.md", os.path.join(".claude", "CLAUDE.md"))
INSTRUCTION_FILES = CLAUDE_FILES + ("AGENTS.md",)
failures = []


def want(label, got, expected):
    if got != expected:
        failures.append("%s = %r, want %r" % (label, got, expected))


def node(*args, env=None):
    r = subprocess.run([shutil.which("node")] + list(args), capture_output=True, text=True, encoding="utf-8", env=env, timeout=300)
    return r.returncode, r.stdout, r.stderr


def suite(script=None):
    """(exit code, N of "cases run: N", the output) of the node cases."""
    code, out, err = node(os.path.join(METRICS, "test-harness-metrics.mjs"), *([script] if script else []))
    m = re.search(r"^cases run: (\d+)", out, re.M)
    return code, int(m.group(1)) if m else 0, out + err


def suite_cases(tmp):
    code, n, out = suite()
    print("node cases run: %d" % n)
    want("the node cases: (exit, ran any, first FAIL)", (code, n > 0, next((l for l in out.splitlines() if l.startswith("FAIL")), "")),
         (0, True, ""))
    with open(os.path.join(METRICS, "harness-metrics.mjs"), encoding="utf-8") as fh:
        text = fh.read()
    anchor = "join(projectsDir, key),"
    want("the control's anchor is in the script", anchor in text, True)
    wrong = os.path.join(tmp, "wrong-key.mjs")
    write(wrong, text.replace(anchor, 'join(projectsDir, "-wrong-key"),'))
    code, n, out = suite(wrong)
    want("control: the cases against a script that ignores the key", (code, n > 0, "found 0 top-level transcript files" in out),
         (1, True, True))


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)
    return len(text.encode("utf-8"))


class World:
    """A toy HOME with a project under it and one transcript of the project."""

    def __init__(self, tmp, name, attachments=()):
        self.root = os.path.join(tmp, name)
        self.home = os.path.join(self.root, "home")
        self.work = os.path.join(self.home, "work")
        self.repo = os.path.join(self.work, "my.repo x")
        self.sessions = os.path.join(self.home, ".claude", "projects", "toy-key")
        lines = [{"type": "attachment", "attachment": a} for a in attachments]
        write(os.path.join(self.sessions, "s1.jsonl"), "".join(json.dumps(l) + "\n" for l in lines))
        os.makedirs(self.repo)

    def baseline(self):
        """(report, stderr) of harness-baseline.mjs; its instruction rows without those of files above the toy
        world, which belong to the machine."""
        env = sandbox.bare_env(self.home, self.root)
        code, out, err = node(os.path.join(METRICS, "harness-baseline.mjs"), "--repo=" + self.repo,
                              "--transcript-key=toy-key", "--json", env=env)
        if code != 0:
            want("harness-baseline.mjs: (exit, stderr)", (code, err.strip()[-300:]), (0, ""))
            return {"instructions": {}, "attachments": {}, "total": 0}, err
        rep = json.loads(out)
        want("total is the sum of its rows", rep["total"], sum(rep["attachments"].values()) + sum(rep["instructions"].values()))
        rep["instructions"] = {k: v for k, v in rep["instructions"].items()
                               if (v or k.startswith("AGENTS.md"))
                               and not (os.path.isabs(k) and not k.startswith(self.root + os.sep))}
        return rep, err


def agents_only(tmp):
    """No Claude file on the path: every AGENTS.md is read. The user's own CLAUDE.md has its row and is not one of the path."""
    w = World(tmp, "agents")
    rows = {
        "AGENTS.md (project)": write(os.path.join(w.repo, "AGENTS.md"), "agents text\n" "@docs/one.md\n" "@~/shared.md\n"),
        "%s (ancestor)" % os.path.join(w.work, "AGENTS.md"): write(os.path.join(w.work, "AGENTS.md"), "above the repo\n"),
        # One level: the file an imported file names is not added.
        "%s (@ import)" % os.path.join(w.repo, "docs", "one.md"): write(os.path.join(w.repo, "docs", "one.md"), "one\n" "@two.md\n"),
        "%s (@ import)" % os.path.join(w.home, "shared.md"): write(os.path.join(w.home, "shared.md"), "shared by all\n"),
        "CLAUDE.md (user)": write(os.path.join(w.home, ".claude", "CLAUDE.md"), "user rules " * 5),
    }
    write(os.path.join(w.repo, "docs", "two.md"), "two " * 50)
    rep, err = w.baseline()
    want("AGENTS.md alone: instruction rows", rep["instructions"], rows)
    want("AGENTS.md alone: warns of missing instructions", "warning:" in err, False)


def claude_imports_agents(tmp):
    """A CLAUDE.md that imports AGENTS.md: the rows as they were before the repair, and the attachments."""
    skills = {"type": "skill_listing", "content": "- skill: " * 20}
    hook = {"type": "hook_success", "hookEvent": "SessionStart", "stdout": "started " * 9}
    later = {"type": "skill_listing", "content": "again " * 99}  # a type counts once, at its first appearance
    w = World(tmp, "claude", (skills, hook, later))
    rows = {
        # A line in a fenced example imports nothing, and docs/one.md under a second name is not counted twice.
        "CLAUDE.md (project)": write(os.path.join(w.repo, "CLAUDE.md"), "project rules\n" "@AGENTS.md\n"
                                     "````md\n" "```\n" "@example.md\n" "````\n" "@docs/one.md\n" "@linked/one.md\n"),
        "%s (@ import)" % os.path.join(w.repo, "docs", "one.md"): write(os.path.join(w.repo, "docs", "one.md"), "one\n"),
        "AGENTS.md (imported by CLAUDE.md)": write(os.path.join(w.repo, "AGENTS.md"), "agents text " * 7),
        "%s (ancestor)" % os.path.join(w.work, "CLAUDE.md"): write(os.path.join(w.work, "CLAUDE.md"), "above the repo " * 4),
        "CLAUDE.md (user)": write(os.path.join(w.home, ".claude", "CLAUDE.md"), "user rules " * 5),
        "MEMORY.md (auto-memory index)": write(os.path.join(w.sessions, "memory", "MEMORY.md"), "- a memory\n" * 3),
        "rules with no paths: (always on)": write(os.path.join(w.repo, ".claude", "rules", "always.md"), "always on " * 11),
    }
    write(os.path.join(w.repo, "example.md"), "only named in an example " * 4)
    sandbox.link_dir(os.path.join(w.repo, "docs"), os.path.join(w.repo, "linked"))
    write(os.path.join(w.repo, ".claude", "rules", "gated.md"), "---\npaths:\n  - src/**\n---\n" + "gated " * 40)
    rep, _ = w.baseline()
    want("CLAUDE.md that imports AGENTS.md: instruction rows", rep["instructions"], rows)
    want("attachment rows", rep["attachments"], {"skill_listing": len(json.dumps(skills, separators=(",", ":"))),
                                                 "SessionStart hook stdout": len(json.dumps(hook, separators=(",", ":")))})


def dot_claude(tmp):
    """.claude/CLAUDE.md is a Claude file: it is read and AGENTS.md is not."""
    w = World(tmp, "dot")
    write(os.path.join(w.repo, "AGENTS.md"), "not read " * 9)
    rows = {"AGENTS.md (imported by CLAUDE.md)": 0,
            ".claude/CLAUDE.md (project)": write(os.path.join(w.repo, ".claude", "CLAUDE.md"), "inner rules\n")}
    rep, _ = w.baseline()
    want(".claude/CLAUDE.md beside AGENTS.md: instruction rows", rep["instructions"], rows)


def other_claude_files_import_agents(tmp):
    """An AGENTS.md that .claude/CLAUDE.md or CLAUDE.local.md imports has its size in the AGENTS.md row."""
    for n, (name, line) in enumerate(((os.path.join(".claude", "CLAUDE.md"), "@../AGENTS.md\n"), ("CLAUDE.local.md", "@AGENTS.md\n"))):
        w = World(tmp, "imports-%d" % n)
        size = write(os.path.join(w.repo, "AGENTS.md"), "agents text " * 7)
        write(os.path.join(w.repo, name), line)
        rep, _ = w.baseline()
        want("%s that imports AGENTS.md: its row" % name, rep["instructions"].get("AGENTS.md (imported by CLAUDE.md)"), size)
        want("%s that imports AGENTS.md: no second row for it" % name,
             [k for k in rep["instructions"] if k.endswith("AGENTS.md (@ import)")], [])


def no_instructions(tmp):
    w = World(tmp, "none")
    _, err = w.baseline()
    want("no instruction file: warns", "warning:" in err, True)


def above(d, names):
    """The first file of `names` above `d`, or None: one there is on every toy project's path."""
    while os.path.dirname(d) != d:
        d = os.path.dirname(d)
        for name in names:
            if os.path.isfile(os.path.join(d, name)):
                return os.path.join(d, name)
    return None


def main():
    if not shutil.which("node"):
        sandbox.not_run("node is not on PATH")
    tmp = sandbox.mkdtemp("harness-metrics-test-")
    suite_cases(tmp)
    claude_imports_agents(tmp)
    dot_claude(tmp)
    other_claude_files_import_agents(tmp)
    left_out = []
    for case, names in ((agents_only, CLAUDE_FILES), (no_instructions, INSTRUCTION_FILES)):
        found = above(tmp, names)
        if found:
            left_out.append("%s: %s is above the temp folder" % (case.__name__, found))
        else:
            case(tmp)
    for msg in failures:
        print("FAIL", msg)
    print("%d failure(s)" % len(failures))
    sandbox.cleanup(failures)
    if left_out and not failures:
        sandbox.not_run("; ".join(left_out))
    sys.exit(1 if failures else 0)


if __name__ == "__main__":
    main()
