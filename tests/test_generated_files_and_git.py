#!/usr/bin/env python3
"""A generated file holds resolved secrets only where git ignores it: <project>/.claude/settings.local.json,
<project>/.agents/mcp_config.json and <project>/.codex/config.toml. An ignore line has no effect on a file git tracks, and a later
line of a .gitignore undoes it, so the sync asks git. In a file git does not ignore no resolved value is written (one an earlier sync
wrote leaves it), everything else is written as ever, and one '!' line per file names the variables, the file and the command.

The generator runs in-process over a toy HOME, a toy config/ and toy repositories, with codex, codex_harness and agy on; the
values are fake and nothing real is read or written.

Seen failing before the change, 38 of 122 checks red:
  tracked, .claude/settings.local.json: the value -- file there True, value in it True
  tracked, .agents/mcp_config.json: the value -- file there True, value in it True
  tracked, .codex/config.toml: the rest -- lacks ['plain-server', 'plain-kept'] (the whole file was left unwritten)
  let back in (all three): the value -- file there True, value in it True; exit 0, '!' lines []
  git fails: no value in any file -- value in ['.claude/settings.local.json', '.agents/mcp_config.json']
  a link into a repository (all three): the value -- file there True, value in it True
and, for the .bak of an earlier sync, before the sync saw to it, 6 of 146:
  settings.local.json.bak and config.toml.bak (added by force): gone -- there, value in it True
  the same two, let back in: gone -- there
  a .bak plasma did not make (settings.local.json, mcp_config.json): kept and named -- the line names the file alone
and, for a .bak git tracks, before the command named it, 6 of 152:
  the command takes both out of git -- still tracked ['.claude/settings.local.json.bak'] (and config.toml.bak)
  only the .bak tracked: both commands -- commands ['git check-ignore -v .claude/settings.local.json'] (and config.toml)
  only the .bak holds the value: the line says to replace it -- the line says nothing of it
and, for a .bak the sync removed on the word of its claim, 8 of 156:
  a .bak of an earlier sync: named and still there -- there False, '.bak, the copy an earlier sync kept, is removed'
  a .bak without a value: there byte for byte -- it holds None
and, for a server that authenticates by a header, 1 of 158:
  a header server, config.toml tracked: Codex skips it by name -- written True, "codex mcp -> ... (3 servers) (updated)"
and, for the mode of a .bak where the values stay out, 3 of 163:
  a readable .bak, config.toml and mcp_config.json: private after the sync -- others can still read it
  a readable .bak: the next sync names no mode -- "(content current, chmod 600 config.toml.bak)" (and mcp_config.json.bak)
and, for the dry run of a file let back in, before it asked git with the ignore line in place, 4 of 168:
  let back in, dry run (all three): the line of --apply -- lines []; the exit code of --apply -- exit 0
and, with the dry run reading .gitignore and not yet catching what --apply catches, 1 of 169:
  an unreadable .gitignore, dry run: asks git -- raised 'utf-8' codec can't decode byte 0xff in position 65
and, for the mode of settings.local.json.bak where the values stay out, 3 of 178:
  a readable .bak, settings.local.json: private after the sync that takes the values out -- others can still read it
  a readable .bak, settings.local.json: private after a sync with nothing to write -- others can still read it
  a readable .bak, dry run: each is named with its mode -- only config.toml.bak and mcp_config.json.bak are named
"""
import contextlib
import io
import json
import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.realpath(__file__)))
import sandbox  # noqa: E402

TOY = sandbox.mkdtemp("generated-files-git-test-")
HOME = os.path.join(TOY, "home")
os.makedirs(HOME)
sandbox.set_home(HOME)  # before the import: HOME-derived constants are computed there
for var in ("CLAUDE_PROJECT_DIR", "PLASMA_WRITE_LOG", "CODEX_HOME", "XDG_CONFIG_HOME"):
    os.environ.pop(var, None)
os.environ.update(sandbox.GIT_ENV)
sys.argv = sys.argv[:1]
sys.path.insert(0, sandbox.PLASMA)
from plasma import lib  # noqa: E402

lib.SETTINGS = os.path.join(TOY, "plasma.json")
with open(lib.SETTINGS, "w", encoding="utf-8") as fh:
    json.dump({"integrations": {"codex": True, "agy": True}, "codex_harness": True}, fh)
from plasma import memory, skills, sync  # noqa: E402

assert lib.HOME == HOME, "plasma/lib.py saw the real HOME"
sandbox.assert_toy_homes(lib, HOME)
lib.context = lambda argv: lib.Ctx("--apply" in argv, {"toy"}, False)
lib.may_write = lambda: (True, "")  # this checkout may be a linked worktree, which records no claim, and a .bak is known by its claim
memory.LITE_ROOT = os.path.join(TOY, "lite")

VALUE = "fake-value-4b8e-NOT-REAL"
CLAUDE, AGY, CODEX = ".claude/settings.local.json", ".agents/mcp_config.json", ".codex/config.toml"
FILES = (CLAUDE, AGY, CODEX)
# What each file must hold whether it may hold the value or not: the permission, the plain variable, the server that needs no
# secret.
KEPT = {CLAUDE: ("Bash(true)", "plain-kept"), AGY: ("plain-server",), CODEX: ("plain-server", "plain-kept")}
# The variables the sync resolves into each file.
NAMES = {CLAUDE: "TOY_KEY", AGY: "TOY_KEY", CODEX: "TOY_KEY"}
REGISTRY = {"servers": {"plain-server": {"command": sys.executable, "args": ["-V"]},
                        "keyed-server": {"command": sys.executable, "env": {"KEY": "${TOY_KEY}"}}}}

failures, n_cases, unarmed = [], [0], []


def check(label, ok, detail=""):
    n_cases[0] += 1
    if not ok:
        failures.append("%s: %s" % (label, detail))
        print("FAIL", label, detail)


def git(d, *args):
    return sandbox.git(d, *args)


def seed(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)


def text_of(proj, rel):
    try:
        with open(os.path.join(proj, rel), encoding="utf-8") as fh:
            return fh.read()
    except FileNotFoundError:
        return None


def project(name, repo=True):
    """(the toy project folder, its config folder) of a new toy project `name`."""
    base = os.path.join(TOY, name)
    proj, cfg = os.path.join(base, "toy"), os.path.join(base, "config")
    os.makedirs(proj)
    if repo:
        git(proj, "init", "-q")
    seed(os.path.join(cfg, "mcp-registry.json"), json.dumps(REGISTRY))
    seed(os.path.join(cfg, "projects", "toy.claude.json"), json.dumps(
        {"project": "toy", "project_path": proj, "servers": ["plain-server", "keyed-server"],
         "permissions": {"allow": ["Bash(true)"]}, "env": {"TOKEN": "${TOY_KEY}", "PLAIN": "plain-kept"}}))
    seed(os.path.join(lib.MACHINE, "credentials", "secrets.json"), json.dumps({"TOY_KEY": VALUE}))
    return proj, cfg


def point(proj, cfg, at):
    """The project file of `cfg` names `at` as its folder."""
    path = os.path.join(cfg, "projects", "toy.claude.json")
    with open(path, encoding="utf-8") as fh:
        doc = json.load(fh)
    seed(path, json.dumps(dict(doc, project_path=at)))


def run(cfg, apply=True):
    """(exit code, output) of one generator run over the toy project of `cfg`."""
    sync.CFG, lib.PROJECTS = cfg, os.path.join(cfg, "projects")
    if not os.path.realpath(lib.PROJECTS).startswith(TOY + os.sep):
        sys.exit("FENCE: the toy projects are outside the toy world -- nothing run")
    out = io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
        code = sync.agent_config(["--apply"] if apply else [])
    return code, out.getvalue()


def said(out, rel):
    """The '!' lines of `out` that name the file `rel`."""
    return [l for l in out.splitlines() if l.lstrip().startswith("!") and rel in l.replace("\\", "/")]


def table(label, proj, out, code, held):
    """One row per file: whether the value is in it, what else is in it, and its line. `held`: the files git does not ignore."""
    for rel in FILES:
        text = text_of(proj, rel)
        lines = said(out, rel)
        check("%s, %s: the value" % (label, rel), text is not None and (VALUE in text) == (rel not in held),
              "file there %s, value in it %s" % (text is not None, VALUE in (text or "")))
        check("%s, %s: the rest" % (label, rel), all(k in (text or "") for k in KEPT[rel]),
              "lacks %r" % [k for k in KEPT[rel] if k not in (text or "")])
        check("%s, %s: the line" % (label, rel),
              (len(lines) == 1 and NAMES[rel] in lines[0] and "next sync writes" in lines[0]) if rel in held else not lines,
              "lines %r" % lines)
    check("%s: no value printed" % label, VALUE not in out, "the value is in the output")
    check("%s: the exit code" % label, code == (1 if held else 0), "exit %r, '!' lines %r" % (
        code, [l for l in out.splitlines() if l.lstrip().startswith("!")]))


def commands(out, rel):
    """The commands in backticks of the line that names `rel`."""
    return [c for l in said(out, rel) for c in re.findall(r"`(git [^`]+)`", l)]


def commit(proj, *rels):
    for rel in rels:
        seed(os.path.join(proj, rel), 'model = "x"\n' if rel == CODEX else "{}\n")
    git(proj, "add", "-f", *rels)
    git(proj, "commit", "-q", "-m", "x")


# 1. All three tracked: no value, the rest written, one line each. Then the command each line names, and the next sync writes the
# values and prints no line.
proj, cfg = project("tracked")
commit(proj, *FILES)
code, out = run(cfg)
table("tracked", proj, out, code, FILES)
check("tracked: a value that was never in a file is not called committed", "replaced at its source" not in out,
      "lines %r" % [l for rel in FILES for l in said(out, rel)])
check("tracked: the committed config.toml keeps its own key", 'model = "x"' in (text_of(proj, CODEX) or ""), "gone")
for rel in FILES:
    got = commands(out, rel)
    check("tracked, %s: the line names one command" % rel, len(got) == 1 and got[0].endswith(rel), "commands %r" % got)
    for command in got:
        r = subprocess.run(command.split(), cwd=proj, capture_output=True, text=True)
        check("tracked, %s: the command works and keeps the file" % rel, r.returncode == 0 and text_of(proj, rel) is not None,
              "exit %r, %r" % (r.returncode, r.stderr))
code, out = run(cfg)
table("after the command", proj, out, code, ())

# 2. An earlier sync wrote the values, then the files were added by force: they leave, and the line says a committed value has
# to be replaced. The command works on a file that is staged and not committed too.
proj, cfg = project("earlier")
code, out = run(cfg)
table("untracked and ignored", proj, out, code, ())
git(proj, "add", "-f", *FILES)
code, out = run(cfg, apply=False)
check("added by force, dry run: one line each, nothing written",
      all(len(said(out, rel)) == 1 and VALUE in (text_of(proj, rel) or "") for rel in FILES) and VALUE not in out,
      "lines %r" % [l for rel in FILES for l in said(out, rel)])
code, out = run(cfg)
table("added by force", proj, out, code, FILES)
for rel in FILES:
    check("added by force, %s: the line says to replace the value" % rel,
          any("replaced at its source" in l for l in said(out, rel)), "lines %r" % said(out, rel))
    check("added by force, %s: no .bak holds the value" % rel, VALUE not in (text_of(proj, rel + ".bak") or ""),
          "the .bak holds it")
    for command in commands(out, rel):
        r = subprocess.run(command.split(), cwd=proj, capture_output=True, text=True)
        check("added by force, %s: the command works" % rel, r.returncode == 0, "exit %r, %r" % (r.returncode, r.stderr))
code, out = run(cfg)
table("added by force, after the command", proj, out, code, ())

# 3. A later line of .gitignore lets the files back in: the line names the command that shows that rule, and a dry run says what
# --apply does. Before the first sync the ignore lines are still to be added, so there a dry run holds nothing back.
proj, cfg = project("let-back-in")
code, out = run(cfg, apply=False)
check("a new project, dry run: no '!' line, exit 0", code == 0 and not [l for rel in FILES for l in said(out, rel)],
      "exit %r, lines %r" % (code, [l for rel in FILES for l in said(out, rel)]))
run(cfg)
lets = "".join("!%s\n" % p for p in (".claude/settings.local.json", ".agents/", ".codex/"))
with open(os.path.join(proj, ".gitignore"), "a", encoding="utf-8", newline="\n") as fh:
    fh.write(lets)
code, out = run(cfg)
table("let back in", proj, out, code, FILES)
for rel in FILES:
    check("let back in, %s: the line names check-ignore" % rel, commands(out, rel) == ["git check-ignore -v %s" % rel],
          "commands %r" % commands(out, rel))
    check("let back in, %s: no .bak holds the value" % rel, VALUE not in (text_of(proj, rel + ".bak") or ""), "the .bak holds it")
dry_code, dry = run(cfg, apply=False)
code, out = run(cfg)  # the value has left the files, so this is the --apply the dry run speaks for
for rel in FILES:
    check("let back in, dry run, %s: the line of --apply" % rel, said(dry, rel) == said(out, rel),
          "lines %r" % said(dry, rel))
check("let back in, dry run: the exit code of --apply", dry_code == code, "exit %r" % dry_code)

# A .gitignore that cannot be read gets no line from --apply, which goes on to ask git: a dry run (the doctor's frozen drift
# row is one) does the same and does not raise.
with open(os.path.join(proj, ".gitignore"), "ab") as fh:
    fh.write(b"\xff\n")
try:
    built = skills.settings_document({"project_path": proj, "env": {"TOKEN": "${TOY_KEY}"}}, {"TOY_KEY": VALUE})
    got = "held %s" % bool(built.held)
except lib.Unreadable as e:
    got = "raised %s" % e.reason
check("an unreadable .gitignore, dry run: asks git", got == "held True", got)

# 4. Outside git the files are written as ever.
proj, cfg = project("no-repo", repo=False)
code, out = run(cfg)
table("outside git", proj, out, code, ())

# 5. Git cannot answer in a repository (its HEAD is garbage): the values stay out.
proj, cfg = project("git-fails")
seed(os.path.join(proj, ".git", "HEAD"), "garbage\n")
r = subprocess.run(["git", "-C", proj, "check-ignore", "-q", "--", CODEX], capture_output=True, env=lib.git_env())
assert r.returncode == 128, "the toy world's broken repository does not fail git: exit %r" % r.returncode
for apply in (False, True):
    code, out = run(cfg, apply=apply)
    check("git fails, apply %s: one line each" % apply, all(len(said(out, rel)) == 1 for rel in FILES) and code == 1,
          "exit %r, lines %r" % (code, [l for rel in FILES for l in said(out, rel)]))
check("git fails: no value in any file", all(VALUE not in (text_of(proj, rel) or "") for rel in FILES),
      "value in %r" % [rel for rel in FILES if VALUE in (text_of(proj, rel) or "")])

# 6. A project folder that is a link to a subfolder of a repository is inside it: tracked files get no value, and after the
# commands the values are written.
if lib.sysutil.can_symlink():
    top, cfg = project("linked")
    sub = os.path.join(top, "sub")
    commit(sub, *FILES)
    link = os.path.join(TOY, "linked", "link")
    sandbox.link(sub, link)
    point(sub, cfg, link)
    code, out = run(cfg)
    table("a link into a repository", sub, out, code, FILES)
    for rel in FILES:
        for command in commands(out, rel):
            subprocess.run(command.split(), cwd=link, capture_output=True, check=True)
    code, out = run(cfg)
    table("a link into a repository, after the commands", sub, out, code, ())
else:
    unarmed.append("a project folder that is a link to a subfolder of a repository")

# 7. A .bak an earlier sync left (its second write keeps the first content, values included) is as reachable as its file once git
# does not ignore them. It may be the only copy of what the person had, so it is never removed: one that holds a value is named,
# and a tracked one is named in the command, which takes both out of git.
def named(out, rel):
    """Whether a line says that the .bak of `rel` holds a value."""
    return any("%s.bak holds a value as well: delete it" % rel in l for l in said(out, rel))


def resync(proj, cfg):
    """A second sync over a changed project, so that each writer that keeps a .bak makes it."""
    run(cfg)
    path = os.path.join(cfg, "projects", "toy.claude.json")
    with open(path, encoding="utf-8") as fh:
        doc = json.load(fh)
    seed(path, json.dumps(dict(doc, env=dict(doc["env"], PLAIN2="x"), permissions={"allow": ["Bash(true)", "Bash(false)"]})))
    run(cfg)


BAKS = tuple(rel + ".bak" for rel in (CLAUDE, CODEX))  # agy's writer keeps none

proj, cfg = project("bak-forced")
resync(proj, cfg)
check("a .bak of an earlier sync: it holds the value", all(VALUE in (text_of(proj, b) or "") for b in BAKS),
      "without it %r" % [b for b in BAKS if VALUE not in (text_of(proj, b) or "")])
git(proj, "add", "-f", *FILES, *BAKS)
code, out = run(cfg, apply=False)
check("a .bak of an earlier sync, dry run: kept", all(VALUE in (text_of(proj, b) or "") for b in BAKS), "gone or changed")
code, out = run(cfg)
table("a .bak of an earlier sync", proj, out, code, FILES)
for rel in (CLAUDE, CODEX):
    check("a .bak of an earlier sync, %s: named and still there" % rel,
          VALUE in (text_of(proj, rel + ".bak") or "") and named(out, rel),
          "there %s, lines %r" % (text_of(proj, rel + ".bak") is not None, said(out, rel)))
    for command in commands(out, rel):
        subprocess.run(command.split(), cwd=proj, capture_output=True)
    tracked = git(proj, "ls-files", "--", rel, rel + ".bak").split()
    check("a .bak of an earlier sync, %s: the command takes both out of git" % rel, not tracked, "still tracked %r" % tracked)

# The .bak alone is tracked: the file is let back in, so its own line needs check-ignore, and the .bak its command.
proj, cfg = project("bak-alone")
resync(proj, cfg)
git(proj, "add", "-f", *BAKS)
with open(os.path.join(proj, ".gitignore"), "a", encoding="utf-8", newline="\n") as fh:
    fh.write(lets)
code, out = run(cfg)
for rel in (CLAUDE, CODEX):
    check("only the .bak tracked, %s: both commands" % rel,
          commands(out, rel) == ["git check-ignore -v %s" % rel, "git rm --cached -f %s.bak" % rel], "commands %r" % commands(out, rel))

proj, cfg = project("bak-let-in")
resync(proj, cfg)
with open(os.path.join(proj, ".gitignore"), "a", encoding="utf-8", newline="\n") as fh:
    fh.write(lets)
code, out = run(cfg)
for rel in (CLAUDE, CODEX):
    check("a .bak of an earlier sync, let back in, %s: named and still there" % rel,
          VALUE in (text_of(proj, rel + ".bak") or "") and named(out, rel),
          "there %s, lines %r" % (text_of(proj, rel + ".bak") is not None, said(out, rel)))

# A file older than plasma: its .bak is the person's own first version and holds no value. It stays byte for byte, unnamed.
proj, cfg = project("bak-older")
OLDER = {CLAUDE: b'{"permissions": {"allow": ["Bash(own)"]}}\n', CODEX: b'model = "own"\n'}
for rel, data in OLDER.items():
    os.makedirs(os.path.dirname(os.path.join(proj, rel)), exist_ok=True)
    with open(os.path.join(proj, rel), "wb") as fh:
        fh.write(data)
run(cfg)
with open(os.path.join(proj, ".gitignore"), "a", encoding="utf-8", newline="\n") as fh:
    fh.write(lets)
code, out = run(cfg)
for rel, data in OLDER.items():
    bak = os.path.join(proj, rel + ".bak")
    got = None
    if os.path.exists(bak):
        with open(bak, "rb") as fh:
            got = fh.read()
    check("a .bak without a value, %s: there byte for byte" % rel, got == data, "it holds %r" % got)
    check("a .bak without a value, %s: no line names it" % rel, rel + ".bak" not in out.replace("\\", "/"),
          "lines %r" % said(out, rel))

# A .bak plasma did not make is named the same way.
proj, cfg = project("bak-own")
run(cfg)
for rel in (CLAUDE, AGY):
    seed(os.path.join(proj, rel + ".bak"), json.dumps({"mine": VALUE}))
git(proj, "add", "-f", CLAUDE, AGY)
code, out = run(cfg)
for rel in (CLAUDE, AGY):
    check("a .bak plasma did not make, %s: kept and named" % rel,
          VALUE in (text_of(proj, rel + ".bak") or "") and any(rel + ".bak" in l for l in said(out, rel)),
          "there %s, lines %r" % (text_of(proj, rel + ".bak") is not None, said(out, rel)))
check("a .bak plasma did not make: no value printed", VALUE not in out, "the value is in the output")
code, out = run(cfg)  # the files are clean now, the two .bak are not
for rel in (CLAUDE, AGY):
    check("only the .bak holds the value, %s: the line says to replace it" % rel,
          any("replaced at its source" in l for l in said(out, rel)), "lines %r" % said(out, rel))

# 8. Codex takes no header, so a server that authenticates by one is skipped by name, also where the values stay out and its
# headers resolve to none.
proj, cfg = project("header")
seed(os.path.join(cfg, "mcp-registry.json"), json.dumps({"servers": dict(REGISTRY["servers"], **{
    "header-server": {"type": "http", "url": "http://192.0.2.1/mcp", "headers": {"x-api-key": "${TOY_KEY}"}}})}))
with open(os.path.join(cfg, "projects", "toy.claude.json"), encoding="utf-8") as fh:
    doc = json.load(fh)
seed(os.path.join(cfg, "projects", "toy.claude.json"), json.dumps(dict(doc, servers=doc["servers"] + ["header-server"])))
for label in ("ignored", "tracked"):
    if label == "tracked":
        git(proj, "add", "-f", CODEX)
    code, out = run(cfg)
    check("a header server, config.toml %s: Codex skips it by name" % label,
          '[mcp_servers."header-server"]' not in (text_of(proj, CODEX) or "") and "skipped ['header-server']" in out,
          "written %s, lines %r" % ('[mcp_servers."header-server"]' in (text_of(proj, CODEX) or ""),
                                    [l for l in out.splitlines() if "codex mcp" in l]))

# 9. Where the values stay out, a .bak others can read still gets the mode the line says, so the next sync says nothing of it.
# Twice: with the file rewritten, then with its content current.
def loosen(proj):
    """Each file's .bak anew, one that others can read (a new file: on Windows 644 does not loosen a private one)."""
    for rel in FILES:
        bak = os.path.join(proj, rel + ".bak")
        if os.path.exists(bak):
            os.remove(bak)
        seed(bak, "\n")
        os.chmod(bak, 0o644)
        check("a readable .bak, %s: others can read it before the sync" % rel, lib.readable_by_others(bak),
              "private already, so this row would prove nothing")


def private(proj, label):
    for rel in FILES:
        check("a readable .bak, %s: private after %s" % (rel, label),
              not lib.readable_by_others(os.path.join(proj, rel + ".bak")), "others can still read it")


proj, cfg = project("bak-mode")
run(cfg)
loosen(proj)
git(proj, "add", "-f", *FILES)
run(cfg)
private(proj, "the sync that takes the values out")
code, out = run(cfg)
check("a readable .bak: the next sync names no mode", "chmod" not in out, "lines %r" % [l for l in out.splitlines() if "chmod" in l])
loosen(proj)
code, out = run(cfg, apply=False)
check("a readable .bak, dry run: each is named with its mode",
      all("would chmod 600 %s.bak" % os.path.basename(rel) in out for rel in FILES),
      "lines %r" % [l for l in out.splitlines() if "chmod" in l])
run(cfg)
private(proj, "a sync with nothing to write")

sandbox.cleanup(bool(failures))
if failures:
    print("%d of %d checks failed" % (len(failures), n_cases[0]))
    sys.exit(1)
if unarmed:
    print("NOT RUN, NOT ARMED: %s (this system makes no symbolic link)" % ", ".join(unarmed))
    sys.exit(77)
print("ok: %d checks" % n_cases[0])
