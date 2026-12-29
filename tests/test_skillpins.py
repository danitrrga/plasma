#!/usr/bin/env python3
"""Step 3b of .apex/durable/toolchain-design.md: online skills are `skills` entries in config/toolchain.json, each naming an
`http:` tool (the archive of a repository at a commit, with a checksum) and a path inside it. `plasma skills`
copies that path out of the mise install into skills/<name> and writes NOTICE.md from the entry, so a copy is
byte-identical to the archive plus one generated file, and a newcomer's `plasma init` rebuilds it from the manifest.

The world is a toy checkout and a toy mise under /tmp: `mise` on PATH is a script that answers `mise where
<tool>@<version>` with a directory of the test's and fails for any other tool, so nothing of this machine is
read and no archive is fetched. Every expectation is a file the test wrote.

Seen failing on b1097b1, before plasma/skillpins.py existed: "ImportError: cannot import name 'skillpins' from
'plasma'" (every case). Controls on the finished code, each put back afterwards, are in the commit message: the
byte compare weakened, the extra-file removal removed, the checksum requirement removed, the path-escape check
removed, the NOT RUN line replaced by a pass, the dry-run writing."""
import contextlib
import io
import json
import os
import shutil
import stat
import sys

sys.path.insert(0, os.path.dirname(os.path.realpath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.realpath(__file__))))
import sandbox  # noqa: E402
from plasma import lib, lockfile, skillpins, toolchain  # noqa: E402

failures = []


def want(label, got, expected):
    if got != expected:
        failures.append("%s = %r, want %r" % (label, got, expected))


def put(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb" if isinstance(data, bytes) else "w") as fh:
        fh.write(data)


def get(path):
    """The file's bytes, None for a file that is not there: a missing file is a failed `want`, not a crash."""
    if not os.path.isfile(path):
        return None
    with open(path, "rb") as fh:
        return fh.read()


top = sandbox.mkdtemp("skillpins-test-")
root, home, src, bindir = (os.path.join(top, d) for d in ("plasma", "home", "archive", "bin"))
lib.ROOT, lib.HOME, lib.STACK, toolchain.MANIFEST = root, home, root, os.path.join(root, "config", "toolchain.json")  # root holds config/ and skills/: the toy stack
lib.may_write = lambda: (True, "")


def tree(base):
    return {os.path.relpath(os.path.join(d, f), base): get(os.path.join(d, f)) for d, _, fs in os.walk(base) for f in fs}


def written(label, before, after):
    """write() turns a folder holding `before` into one holding `after` ({relative path: bytes}), with no empty folder left."""
    dest = os.path.join(sandbox.mkdtemp("skillpins-write-"), "s")
    for rel, data in before.items():
        put(os.path.join(dest, rel), data)
    try:
        skillpins.write(dest, after, dict(before), {})
    except OSError as e:
        failures.append("%s: %s" % (label, type(e).__name__))
        return
    want(label, tree(dest), after)
    want(label + ": no empty folder left", [d for d, ds, fs in os.walk(dest) if not ds and not fs], [])


# Red: "a rename that changes only case keeps the file = {}" (Windows); "a file that became a folder: FileExistsError"; "a folder that
# became a file: IsADirectoryError"; "a write cut short has written the NOTICE.md first = b'old\n'".
written("a rename that changes only case keeps the file", {"ref.md": b"a\n"}, {"Ref.md": b"a\n"})
written("a file that became a folder", {"x": b"a\n"}, {os.path.join("x", "y"): b"b\n"})
written("a folder that became a file", {os.path.join("x", "y", "z"): b"a\n"}, {"x": b"b\n"})
# a write that is cut short has already recorded the pin's folders, or the next run would take a new one for the owner's
cut = os.path.join(sandbox.mkdtemp("skillpins-cut-"), "s")
put(os.path.join(cut, "NOTICE.md"), "old\n")
check_write = lib.check_store_write


def fail_on_new(path):
    if path.endswith("SKILL.md"):
        raise OSError("disk full")


lib.check_store_write = fail_on_new
try:
    skillpins.write(cut, {os.path.join("new", "SKILL.md"): b"n\n", "NOTICE.md": b"new record\n"}, {"NOTICE.md": b"old\n"}, {})
except OSError:
    pass
lib.check_store_write = check_write
want("a write cut short has written the NOTICE.md first", get(os.path.join(cut, "NOTICE.md")), b"new record\n")

SHA = "c0ffee" + "0" * 34
TOOL = "http:toy-skills"
# the archive as mise unpacks it: one skill with a binary file in it, a second skill, and the licence
put(os.path.join(src, "skills", "eng", "alpha", "SKILL.md"), "---\nname: alpha\n---\nbody\r\nCRLF kept\n")
put(os.path.join(src, "skills", "eng", "alpha", "ref", "x.bin"), bytes(range(256)))
put(os.path.join(src, "skills", "eng", "beta", "SKILL.md"), "beta\n")
put(os.path.join(src, "LICENSE"), "Toy licence\nline two\n")
# a mise that knows one install; its path is the archive's top
put(os.path.join(bindir, "mise"), "#!/bin/sh\n[ \"$1 $2\" = \"where %s@%s\" ] && echo %s && exit 0\necho \"mise ERROR not installed\" >&2\nexit 1\n" % (TOOL, SHA, src))
os.chmod(os.path.join(bindir, "mise"), os.stat(os.path.join(bindir, "mise")).st_mode | stat.S_IEXEC)
os.environ["PATH"] = bindir + os.pathsep + os.environ["PATH"]

TOOLS = [{"name": TOOL, "version": SHA, "why": "toy skills",
          "options": {"url": "https://example.invalid/{{ version }}.tar.gz", "checksum": "sha256:" + "0" * 64}}]
ALPHA = {"name": "alpha", "source": TOOL, "path": "skills/eng/alpha", "repo": "https://github.com/o/toy-skills",
         "license_file": "LICENSE", "why": "toy"}


def manifest(skills, tools=TOOLS):
    put(toolchain.MANIFEST, json.dumps({"tools": tools, "pip": [], "skills": skills}))


def run(apply=False):
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        code = skillpins.main(["--apply"] if apply else [])
    return code, out.getvalue()


DEST = os.path.join(root, "skills", "alpha")

# no manifest at all (a checkout whose user pins nothing) is no skills either, not an error. Red when entries() read
# the file unconditionally: "no manifest file: exit 1 ... ! config/toolchain.json cannot be read".
code, out = run()
want("no config/toolchain.json: exit 0 and NOT RUN, NOT ARMED", (code, "NOT RUN, NOT ARMED" in out), (0, True))

# The first apply of a group pin: with no NOTICE.md the pin has put nothing in the group, so a folder under a name the
# archive holds is the owner's. These rows stub the mise call, so they run on every OS.
# Red: "first apply over a name of the owner's: refused, naming it = (0, False)"; "... the group as it was =
# {'NOTICE.md': b'From https://github.com/o/toy-skills at commit c0ffee..." (beta overwritten, notes.md gone).
FIRST = {"name": "first-suite", "group": "first", "source": TOOL, "path": "skills/eng", "repo": "https://github.com/o/toy-skills",
         "license_file": "LICENSE", "why": "toy suite"}
FDEST = os.path.join(root, "skills", "first")
OWNERS = {os.path.join("beta", "SKILL.md"): b"the owner's beta\n", os.path.join("beta", "notes.md"): b"the owner's notes\n"}
for rel, data in OWNERS.items():
    put(os.path.join(FDEST, rel), data)
manifest([FIRST])
tool_run, toolchain.tool_run = toolchain.tool_run, lambda argv, timeout: (0, src, "")
code, out = run(apply=True)
want("first apply over a name of the owner's: refused, naming it", (code, out.startswith("! first-suite: ") and "beta" in out), (1, True))
want("first apply over a name of the owner's: the group as it was", tree(FDEST), OWNERS)
# The folder line of a pin the manifest no longer lists (renamed or replaced) is a record all the same: a folder of the owner's that is not
# on it is refused. Red when every folder the archive named was taken over: "a renamed pin's folder line: refused, naming it = (0, False)"
# (and the owner's beta was overwritten).
STALE = b"From x\n\nUnchanged.\nFolders of the pin old-name: alpha\n"
put(os.path.join(FDEST, "NOTICE.md"), STALE)
code, out = run(apply=True)
want("a renamed pin's folder line: refused, naming it", (code, out.startswith("! first-suite: ") and "beta" in out), (1, True))
want("a renamed pin's folder line: the group as it was", tree(FDEST), dict(OWNERS, **{"NOTICE.md": STALE}))
# And the folders that line names are the pin's own. Red before: "a renamed pin's own folder: restored under the new name = (1, ...
# 'skills/first already holds beta, which this pin did not put there ..." and the suite was refused for good.
put(os.path.join(FDEST, "NOTICE.md"), STALE.replace(b"alpha", b"beta"))
code, out = run(apply=True)
want("a renamed pin's own folder: restored under the new name", (code, get(os.path.join(FDEST, "beta", "SKILL.md"))),
     (0, get(os.path.join(src, "skills", "eng", "beta", "SKILL.md"))))
shutil.rmtree(FDEST)
for rel, data in OWNERS.items():
    put(os.path.join(FDEST, rel), data)
# An entry with no `path` is the whole archive, in the copy, in the NOTICE.md and in what a refusal names.
# Red on the base: "KeyError: 'path'".
WHOLE = {"name": "whole", "source": TOOL, "repo": "https://github.com/o/toy-skills", "license": "MIT", "why": "toy"}
WDEST = os.path.join(root, "skills", "whole")
manifest([WHOLE])
code, out = run(apply=True)
got = tree(WDEST)
notice = got.pop("NOTICE.md", b"").decode()
want("no path: exit 0 and every file of the archive, byte for byte", (code, got), (0, tree(src)))
want("no path: the NOTICE.md says the whole repository", notice.startswith("From https://github.com/o/toy-skills at commit %s, the whole repository.\n" % SHA), True)
put(os.path.join(src, "NOTICE.md"), "upstream's own\n")
code, out = run(apply=True)
want("no path, the archive has a NOTICE.md: refused naming the archive", (code, out), (1, "! whole: the archive already has a NOTICE.md, which the generated one would replace\n"))
os.remove(os.path.join(src, "NOTICE.md"))
toolchain.tool_run = tool_run
# A folder of skills/ has one NOTICE.md: a second pin into it would read the first's line and take its folders for its own.
# Red: "two pins into one group are refused = False"; "a skill pin into a suite's group folder is refused = False".
manifest([FIRST, dict(FIRST, name="second-suite")])
want("two pins into one group are refused", "skills/first" in (skillpins.entries()[1] or ""), True)
manifest([FIRST, dict(ALPHA, name="first")])
want("a skill pin into a suite's group folder is refused", "skills/first" in (skillpins.entries()[1] or ""), True)
manifest([FIRST, dict(FIRST, name="second-suite", group="second")])
want("two suites in two groups are read", skillpins.entries()[1], None)

if sys.platform == "win32":  # Red before with sys.platform "darwin": "NOT RUN, NOT ARMED: skill pins are fetched by mise, ...", exit 77
    for msg in failures:
        print("FAIL", msg)
    if failures:
        sys.exit(1)
    sandbox.not_run("the rest of the suite drives a fake mise as a shell script on PATH, which Windows does not start")

# no skills entry: nothing to do, said so, and not a pass
manifest([])
code, out = run()
want("no skills entry: exit 0 and NOT RUN, NOT ARMED", (code, "NOT RUN, NOT ARMED" in out), (0, True))

# a dry-run names what it would create and writes nothing
manifest([ALPHA])
code, out = run()
want("dry-run, copy absent: exit 0, names the skill, writes nothing", (code, "alpha" in out and "would create" in out, os.path.exists(DEST)), (0, True, False))

# apply: byte-identical copy (a binary file, CRLF) plus a generated NOTICE.md that plasma lock reads back
code, out = run(apply=True)
want("apply: exit 0", code, 0)
got, base = tree(DEST), tree(os.path.join(src, "skills", "eng", "alpha"))
notice = got.pop("NOTICE.md", b"").decode()
want("apply: every file of the archive path byte-identical, nothing else but NOTICE.md", got, base)
want("apply: NOTICE.md says repo, commit and path, then the licence",
     (notice.startswith("From https://github.com/o/toy-skills at commit %s, skills/eng/alpha.\n" % SHA), "Toy licence\nline two\n" in notice), (True, True))
want("the NOTICE.md is what plasma lock reads: repo and commit", lockfile.notice(notice), {"repo": "https://github.com/o/toy-skills", "commit": SHA})

# in sync: nothing to do, and nothing written
before = os.stat(os.path.join(DEST, "SKILL.md")).st_mtime_ns
code, out = run(apply=True)
want("second apply: in sync, files untouched", (code, "in sync" in out, os.stat(os.path.join(DEST, "SKILL.md")).st_mtime_ns == before), (0, True, True))

# drift: an edited file, a deleted one and an extra one are each named, and apply restores the copy
put(os.path.join(DEST, "SKILL.md"), "edited\n")
os.remove(os.path.join(DEST, "ref", "x.bin"))
put(os.path.join(DEST, "junk.md"), "not upstream\n")
code, out = run()
want("dry-run on a drifted copy: names the changed, the missing and the extra file, writes nothing",
     (code, "SKILL.md" in out, "ref/x.bin" in out, "junk.md" in out, get(os.path.join(DEST, "SKILL.md"))), (0, True, True, True, b"edited\n"))
code, out = run(apply=True)
want("apply restores the copy and removes the extra file", tree(DEST).keys() - {"NOTICE.md"} == base.keys() and get(os.path.join(DEST, "SKILL.md")) == base["SKILL.md"], True)

# a `license` line instead of a `license_file`: the NOTICE says it and does not copy a licence the skill already ships
# (learnharness: AGPL, 661 lines, in the LICENSE beside its SKILL.md). Red before: "needs a name, a source, a repo, a
# license_file and a why" for an entry with a `license` and no `license_file`.
BETA = {"name": "beta", "source": TOOL, "path": "skills/eng/beta", "repo": "https://github.com/o/toy-skills",
        "license": "AGPL-3.0-only. Its full text is the LICENSE file beside this one.", "why": "toy"}
manifest([ALPHA, BETA])
code, out = run(apply=True)
beta = get(os.path.join(root, "skills", "beta", "NOTICE.md")).decode() if os.path.exists(os.path.join(root, "skills", "beta", "NOTICE.md")) else ""
want("a license line: exit 0, the NOTICE ends with it and holds no licence text", (code, beta.endswith("addition.\n\nLicence: AGPL-3.0-only. Its full text is the LICENSE file beside this one.\n"), "Toy licence" in beta), (0, True, False))
manifest([dict(ALPHA, license="x")])
_, why = skillpins.entries()
want("a license and a license_file together are refused", "license" in (why or ""), True)
manifest([{k: v for k, v in ALPHA.items() if k != "license_file"}])
_, why = skillpins.entries()
want("neither a license nor a license_file is refused", "license" in (why or ""), True)
manifest([ALPHA])

# the source is not installed: a failure that names the fix, and nothing is written
shutil.rmtree(DEST)
manifest([ALPHA], [dict(TOOLS[0], version="deadbeef" + "0" * 32)])
code, out = run(apply=True)
want("source not installed: exit 1, names plasma toolchain --fix, writes nothing", (code, "plasma toolchain --fix" in out, os.path.exists(DEST)), (1, True, False))

# the manifest refuses what would let a wrong copy pass
manifest([ALPHA], [dict(TOOLS[0], options={"url": TOOLS[0]["options"]["url"]})])
_, why = skillpins.entries()
want("a source with no checksum is refused", "checksum" in (why or ""), True)
manifest([dict(ALPHA, path="../outside")])
_, why = skillpins.entries()
want("a path that leaves the archive is refused", "path" in (why or ""), True)
manifest([dict(ALPHA, source="http:unknown")])
_, why = skillpins.entries()
want("a source that is no tool of the manifest is refused", "http:unknown" in (why or ""), True)
manifest([ALPHA, ALPHA])
_, why = skillpins.entries()
want("a skill listed twice is refused", "twice" in (why or ""), True)
manifest([ALPHA])
want("toolchain.entries still reads a manifest with a skills list", toolchain.entries()[1], None)

# a pin with a `group`: the archive's skills (the folders of `path`) land under skills/<group>/, the folders named in `with` (a suite's
# tools/) and the NOTICE.md beside them; a skill of the owner's own in the same group folder is not the pin's and is never touched.
# Seen failing on 647ffee (skillpins before groups): the `group` key was ignored and the pin went to skills/marketing-suite:
# "FAIL group pin: tools/ sits beside the skills = None, want b\"print('suite tool')\\n\"" (no skills/marketing/tools/, no skills/marketing/alpha:
# "FAIL group pin: the archive's skills sit under the group = None") and "FAIL a group that leaves skills/ is refused = False, want True".
put(os.path.join(src, "tools", "run.py"), "print('suite tool')\n")
GROUP = {"name": "marketing-suite", "group": "marketing", "source": TOOL, "path": "skills/eng", "with": ["tools"],
         "repo": "https://github.com/o/toy-skills", "license_file": "LICENSE", "why": "toy suite"}
GDEST = os.path.join(root, "skills", "marketing")
put(os.path.join(GDEST, "mine", "SKILL.md"), "the owner's own skill in the same group\n")
manifest([GROUP])
items, why = skillpins.entries()
want("group pin: entries() reads it", (len(items), why), (1, None))
code, out = run()
want("group pin dry-run: names the group, writes nothing", (code, "marketing" in out and "would create" in out, os.path.exists(os.path.join(GDEST, "alpha"))), (0, True, False))
code, out = run(apply=True)
want("group pin apply: exit 0", code, 0)
want("group pin: the archive's skills sit under the group", get(os.path.join(GDEST, "alpha", "SKILL.md")), get(os.path.join(src, "skills", "eng", "alpha", "SKILL.md")))
want("group pin: a nested file of a skill is copied byte for byte", get(os.path.join(GDEST, "alpha", "ref", "x.bin")), bytes(range(256)))
want("group pin: tools/ sits beside the skills", get(os.path.join(GDEST, "tools", "run.py")), b"print('suite tool')\n")
gnotice = get(os.path.join(GDEST, "NOTICE.md")).decode() if os.path.exists(os.path.join(GDEST, "NOTICE.md")) else ""
want("group pin: NOTICE.md beside them names repo, commit and path", gnotice.startswith("From https://github.com/o/toy-skills at commit %s, skills/eng.\n" % SHA), True)
want("group pin: no skills/<name> folder is made", os.path.exists(os.path.join(root, "skills", "marketing-suite")), False)
want("group pin: the owner's own skill in the group is untouched", get(os.path.join(GDEST, "mine", "SKILL.md")), b"the owner's own skill in the same group\n")
problems = []
want("plasma lock reads the group's NOTICE.md as one pin", (lockfile.skills(problems).get("marketing"), problems),
     ({"repo": "https://github.com/o/toy-skills", "commit": SHA}, []))
put(os.path.join(GDEST, "alpha", "junk.md"), "not upstream\n")
code, out = run(apply=True)
want("group pin: a drifted file of a skill is restored, the extra one removed", (os.path.exists(os.path.join(GDEST, "alpha", "junk.md")), os.path.exists(os.path.join(GDEST, "mine", "SKILL.md"))), (False, True))

# the group's NOTICE.md names what the pin put there, so a folder the owner made under a name the archive now holds too is theirs
# Red: "NOTICE.md names the pin's folders = False"; "refused with a ! line naming it = (0, False)"; "the folder is as it was =
# {'SKILL.md': b'upstream gamma\n'}"; "a skill upstream dropped leaves the group = (0, True, True)".
want("group pin: NOTICE.md names the pin's folders", "\nFolders of the pin marketing-suite: alpha, beta, tools\n" in get(os.path.join(GDEST, "NOTICE.md")).decode(), True)
manifest([GROUP])
put(os.path.join(src, "skills", "eng", "gamma", "SKILL.md"), "upstream gamma\n")
put(os.path.join(GDEST, "gamma", "SKILL.md"), "the owner's gamma\n")
put(os.path.join(GDEST, "gamma", "notes.md"), "the owner's notes\n")
code, out = run(apply=True)
want("a name of the owner's that the archive takes: refused with a ! line naming it", (code, out.startswith("! marketing-suite: ") and "gamma" in out), (1, True))
want("a name of the owner's that the archive takes: the folder is as it was", tree(os.path.join(GDEST, "gamma")),
     {"SKILL.md": b"the owner's gamma\n", "notes.md": b"the owner's notes\n"})
shutil.rmtree(os.path.join(GDEST, "gamma"))
code, out = run(apply=True)
want("the name freed: the new skill of the suite arrives", (code, get(os.path.join(GDEST, "gamma", "SKILL.md"))), (0, b"upstream gamma\n"))
# upstream drops a skill: the folder the pin put there goes, the owner's stays
shutil.rmtree(os.path.join(src, "skills", "eng", "gamma"))
code, out = run(apply=True)
want("a skill upstream dropped leaves the group, the owner's own stays",
     (code, os.path.exists(os.path.join(GDEST, "gamma")), os.path.exists(os.path.join(GDEST, "mine", "SKILL.md"))), (0, False, True))
# the harmless neighbours: a NOTICE.md with no folder line (an earlier copy), or with the line of a pin under another name, refuses nothing
for label, line in (("no folder line", ""), ("another pin's line", "Folders of the pin other: alpha, beta, tools\n")):
    notice = get(os.path.join(GDEST, "NOTICE.md")).decode()
    put(os.path.join(GDEST, "NOTICE.md"), notice.replace("Folders of the pin marketing-suite: alpha, beta, tools\n", line).encode())
    put(os.path.join(GDEST, "alpha", "SKILL.md"), "drifted\n")
    code, out = run(apply=True)
    want("a NOTICE.md with %s: the pin's copy is restored, nothing else goes" % label,
         (code, get(os.path.join(GDEST, "alpha", "SKILL.md")) == get(os.path.join(src, "skills", "eng", "alpha", "SKILL.md")),
          os.path.exists(os.path.join(GDEST, "mine", "SKILL.md"))), (0, True, True))
manifest([dict(GROUP, group="../outside")])
want("a group that leaves skills/ is refused", "group" in (skillpins.entries()[1] or ""), True)
manifest([dict(GROUP, **{"with": ["../outside"]})])
want("a `with` path that leaves the archive is refused", "with" in (skillpins.entries()[1] or ""), True)
manifest([ALPHA])

for msg in failures:
    print("FAIL", msg)
print("%d failure(s)" % len(failures))
sandbox.cleanup(bool(failures))
sys.exit(1 if failures else 0)
