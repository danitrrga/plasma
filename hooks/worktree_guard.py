#!/usr/bin/env python3
"""worktree_guard.py — PreToolUse hook. An agent in a linked worktree writes only inside
that worktree, to scratch (/tmp, $TMPDIR), to Claude's memory of the project and this chat's Orca folder,
to a folder its project names or, in a project that
lists the plugin apex, to the main checkout's .apex/, and a worktree it
creates goes under the main checkout's .claude/worktrees/ (or a folder its project names).
Outside a linked worktree it only keeps the project's new worktrees there. Exit 2 + stderr blocks. The main checkout's own
.apex/, a worktree that holds the documents, counts as the main checkout.

Run as `python3 <plasma>/hooks/worktree_guard.py --project NAME`, the entry the project's
`worktree_guard` line wires (plasma/skills.py). Each call reads ~/stack/config/projects/NAME.claude.json (the stack):
  * project_path: the project's main checkout, whose worktrees the placement rule keeps. Not
    CLAUDE_PROJECT_DIR, and not this file's folder, which is plasma.
  * worktree_guard: true, or an object (its `on` decides only whether plasma wires the hook):
      write_roots    [{"path": ...} or {"prefix": ...}, each with its "why"]: folders outside the
                     worktree it may write to. A prefix matches every folder whose name starts with
                     it (for example, `~/.cache/app-` matches `~/.cache/app-<name>/`).
      worktree_dirs  [{"path": ...} or {"prefix": ...}, each with its "why"]: where the project's
                     worktrees may live besides <main checkout>/.claude/worktrees. A worktree goes
                     directly under a path; a prefix names the worktree folder itself, so
                     `/tmp/sv-` admits /tmp/sv-<name> and nothing deeper (for tools that make
                     worktrees with `mktemp -d /tmp/sv-<phase>-reviewfix-XXXXXX`).
    Paths are absolute or ~/..., compared resolved, so a symlink inside one that points out is
    refused like any other outside write.
  * plugins, and the plugins of the file `shared` names: with `apex` among them, everything under
    <main checkout>/.apex/ is writable too, where apex's agents keep the documents all worktrees share,
    from a worktree of the checkout's repository or of one nested in it. Not the folder itself (removing
    or moving it takes its git file along), nothing named .git in it, and nothing a link in it, or .apex
    itself as a link, leads to. A shell word must spell where it writes there: no $, backtick or {, no
    glob but in what rm takes, and there not over dot names or folders, and no copy or move of a .git.
A project that cannot be read or has a wrong shape is a crash of this hook: refused inside a
worktree, allowed outside.

Ported from GSD Core's worktree path guard (MIT, Copyright (c) 2026 Open GSD):
https://github.com/open-gsd/gsd-core/blob/9af595ccc1b1780a55f503ac5fd092289eeb4dd3/hooks/gsd-worktree-path-guard.js
GSD added it because executors "sometimes issue Edit/Write calls with absolute paths
rooted at the MAIN repository instead of the worktree", and the prose rule telling them
not to "is never enforced because the model under load skips it".

Kept from GSD Core: a linked worktree is recognised by its git dir sitting under
`.git/worktrees/`; in the main checkout, a submodule and a path outside any repository no
write is contained; the target is resolved before it is compared (`..` cannot climb out); a target
that does not exist yet is judged by where it would land; a write into a repository's
git internals is refused; the path field is read typed, so a non-string cannot crash the
hook into an allow.

Changed, each on purpose:
  * GSD acts only on `agent-*` / `worktree-agent-*` branches, which would make it a no-op
    in any worktree whose branch was renamed. Here every linked worktree counts: each one has
    a single writer.
  * GSD allows any write outside a git repository (~/anything). Here only the worktree,
    scratch, the project's write_roots, the /dev sinks a redirect uses and two folders every agent
    writes (in_agent_folder: Claude's memory of this project, this chat's Orca folder) are allowed.
  * GSD reads only Edit, Write and MultiEdit. NotebookEdit (`notebook_path`) and the Bash
    tool's writes are read too: redirects, tee, cp, mv (both ends), ln, rsync, install,
    rm, touch, truncate, mkdir, sed -i, dd of=, a nested `sh -c '...'`, downloads and unpacks
    (curl -o/-O/--output-dir, wget -O/-P/-o and a bare wget, tar -x into -C or the cwd and
    tar -c into -f, unzip -d or the cwd), commands inside $(...), backticks, <(...) and >(...),
    in double quotes too, and an interpreter's inline code or heredoc (python, node, perl, ruby, deno,
    bun, php) that writes a literal absolute or ~ path (see interpreter_writes).
  * GSD compares `git rev-parse --show-toplevel` of the file and the worktree, two git
    spawns a call. Here the worktree is read from its `.git` file and the target is
    compared by realpath, which also resolves a symlink inside the worktree that points
    out of it. No subprocess.
  * The worktree's own `.git` file is refused too. Rewriting it to point at the main
    repository's git dir would turn the worktree into "not a worktree", and this hook off.
  * GSD fails open on a crash. Here a crash inside a linked worktree blocks the write and
    says so, since a write the hook could not judge is the case it exists for; anywhere
    else it allows, so a bug cannot stop the main checkout's sessions. When the crash is
    in reading which checkout the cwd is (a NUL in it, a `.git` file that is half-written
    or not UTF-8), the cwd's spelling decides: under a .claude/worktrees/ folder it
    blocks, elsewhere it allows. A worktree made outside that folder and whose `.git` file
    is unreadable is therefore let through.
  * The location rule is new: `git worktree add` and `git worktree move` in THE PROJECT'S
    repository must land directly under <main checkout>/.claude/worktrees/ or a
    worktree_dirs folder, from a worktree and from the main checkout alike. It is the only
    thing this hook does outside a worktree. It touches no other command and no other
    repository: a scratch repository in /tmp or a scratch folder makes its worktrees wherever
    it likes. The target is read through `$(mktemp -d ...)` (a template, -p DIR, --tmpdir,
    -t, bare) and `$(pwd)`, in an assignment of the same command or inline, and a target it
    cannot read (a variable set outside the command, any other command's output, in any folder
    of the path) is refused instead of let through: `wt=$(mktemp -d)` must be recorded even
    when shlex would otherwise split it. A `git worktree add` inside $(...), backticks or
    <(...) is judged like the bare command; an unreadable `-C` is taken for the cwd's
    repository; and a command's output in the target's last name is refused (`$(printf ../../x)`,
    a branch `feature/x`). Left open: a bare unknown $VAR in the last name, whose value may
    hold a `/`; and a scratch repository reached by an unreadable `-C` from this project's
    checkout, which is refused with it.
    Workspaces nested two folders below a root (such as `<root>/<ws>/<repo>`) fit neither a
    direct-child path entry nor a single-level prefix; supporting them would require an explicit
    depth parameter rather than an unbounded prefix (which would admit nested worktrees).
  * Other folders outside the worktree are writable only when the project's write_roots names
    them.

The Bash reading is one scan for quotes, comments, here-strings, heredocs and substitutions
(read_shell), then a quote-aware segment cut, pipes, prefix words and wrappers with their options
(`timeout 5`, `nice -n 5`, `command -p`, `stdbuf -oL`, `env -i`, `sudo -u root`), and one walk that
follows `cd` and `NAME=` as far as the shell keeps them: a subshell, a substitution and a nested
shell have their own (walk). It is self-contained rather than imported so this hook stands alone.
Like the command guard, it is a pattern check and does not close every shape.

Where the line is. This hook stops an agent's mistakes, not an adversary: the case it exists
for is a path copied from the main checkout into a write. So it reads every shape an agent
writes such a path in (the list above), and judges nothing that is not written: a read of
the main checkout is never refused, inside an interpreter's code included (`open('/main/a')`
beside `open('out', 'w')` passes; the command guard's coarser rule, any write-ish code naming
the path, would refuse it). Suffix expressions (`d + '/ticket.yml'`, `homedir() + '/.cache/x'`)
are excluded so they are not mistaken for literal absolute paths.

Known limits:
  * In .apex/: a .git arrives inside a copied folder (`cp -r . <main>/.apex/x`), by a variable or a glob that
    holds its name, or through tar, and
    under `shopt -s dotglob` a `*` reaches .git.
  * Not seen, so allowed: an interpreter writing a path it computes (`open(base + '/x', 'w')`,
    a variable, an argv) or a script file it runs (`python3 tool.py`, `node x.mjs`); a path
    method on an expression (`Path(a).rename('/x')`); other archivers and downloaders (7z,
    rsync's remote form, scp, git clone into a path); `patch`, `sort -o` and a redirect in an
    awk program; the body of a heredoc, so what a shell reads from one (`bash <<'EOF'`) and a
    substitution in one; the folder `env -C` or `sudo -D` moves to; a `cd` behind a shell
    keyword (`then cd x`); git acting on the main checkout (`git -C <main> reset --hard`, and
    `checkout`, `commit` or `stash` there; `git --work-tree=`); a target that starts with a
    variable set outside the command; where a command's output points (other than pwd, mktemp and
    the path words of find, ls, dirname, echo, printf, realpath, readlink and a grep that lists
    files: the output of `git ls-files`, `cat` or any other is a name in the folder it is run from);
    `find -exec`; and a `cd` in an earlier Bash call when the harness keeps the shell's
    directory. Claude Code resets a subagent's directory between calls, and refuses git commands
    aimed outside an isolated worktree on its own. A text guard cannot close these: real
    containment requires an OS sandbox.
  * Refused, though it may be meant: a `node_modules` (or any folder) symlinked into the
    worktree from the main checkout. The target is compared by realpath, so a write
    through the link lands in the main checkout and is blocked, as the `link-to-main`
    case pins. A lane that links node_modules instead of installing its own hits this on
    every install.

The payload's `cwd` is the anchor, not CLAUDE_PROJECT_DIR: a subagent in a worktree runs
the main checkout's hooks, so that variable names the main checkout.
"""
import bisect
import collections
import json
import os
import re
import posixpath
import shlex
import sys

WINDOWS = os.name == "nt"
SHELL_TOOLS = {"Bash", "run_shell_command", "shell"}
# Tool name -> the field that holds the path it writes.
FILE_TOOLS = {"Write": "file_path", "Edit": "file_path", "MultiEdit": "file_path",
              "NotebookEdit": "notebook_path", "write_file": "file_path", "replace": "file_path"}
HOME = os.path.realpath(os.path.expanduser("~"))
# Redirect sinks that are not files. Judged by spelling, before realpath: /dev/stdout
# resolves through /proc to wherever fd 1 points.
DEV_SINKS = re.compile(r"^/dev/(?:null|stdout|stderr|tty|fd/\d+)$")
# The engine (`<ROOT>` in a project file) is where this file lives; the projects are in the stack, ~/stack.
PLASMA_ROOT = os.path.dirname(os.path.dirname(os.path.realpath(__file__)))
PROJECTS = os.path.join(HOME, "stack", "config", "projects")
PROJECT_NAME = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.-]*$")
# The project's worktree_guard keys, and the fields each entry of a list may name besides "why".
PARAM_KEYS = {"on": None, "write_roots": ("path", "prefix"), "worktree_dirs": ("path", "prefix")}


# What the project says: root (the main checkout), write_roots and write_prefixes (resolved, a
# prefix as <resolved parent>/<stem>), worktree_dirs (resolved, .claude/worktrees first),
# worktree_prefixes (as write_prefixes) and documents (<root>/.apex when the project lists apex, else None).
Config = collections.namedtuple("Config", "root write_roots write_prefixes worktree_dirs worktree_prefixes documents")


CFG = None  # set in main() from the project, before any rule reads it


_DEVICE = re.compile(r"^[\\/]{2}[?.][\\/](unc[\\/])?", re.I)
_MSYS_DRIVE = re.compile(r"^[\\/]{1,2}([A-Za-z])(?=[\\/]|$)")
MSYS_TMP = re.compile(r"^/tmp(?=/|$)")


def native(p, windows=None):
    """The one reading of a path's spelling, applied to every path before it is resolved (a write target, a cwd, a
    `-C`, a `cd`): on Windows the device prefixes `\\\\?\\` and `\\\\.\\` (and their UNC form) are dropped, Git Bash's
    `/c/x` and `//c/x` are `C:/x`, and `/tmp` is the temp folder. Elsewhere, p. Without it `\\\\?\\<main>` as a `-C`
    or a cwd named no repository, and `/c/x` resolved to <current drive>:/c/x. `windows` is for the tests."""
    if not (WINDOWS if windows is None else windows):
        return p
    m = _DEVICE.match(p)
    if m:
        return ("\\\\" if m.group(1) else "") + p[m.end():]
    m = _MSYS_DRIVE.match(p)
    if m:
        return m.group(1).upper() + ":" + (p[m.end():] or "/")
    if MSYS_TMP.match(p):
        import tempfile   # here: at the top, every call's start would load it, with shutil, random and lzma
        return tempfile.gettempdir() + p[4:]
    return p


def canon(path):
    """The one spelling every comparison of two paths reads, a copy of the rules of guard_tool_use.py canon() (this hook
    stands alone): lowercase, `/` for the separator, the device prefixes and MSYS's drive dropped or read as `c:/`, an NTFS
    stream (`::$DATA`, `:name`) and each name's trailing dots and spaces dropped (Windows drops them), `.`, `..` and doubled
    separators resolved."""
    p = path.lower().replace("\\", "/")
    m = re.match(r"^//[?.]/(unc/)?", p)
    if m:
        p = ("//" if m.group(1) else "") + p[m.end():]
    else:
        p = re.sub(r"^/{1,2}([a-z])(?=/|$)", lambda d: d.group(1) + ":", p)
    drive, p = (p[:2], p[2:]) if re.match(r"^[a-z]:", p) else ("", p)
    names = p.split("/")
    names[-1] = names[-1].split(":", 1)[0] or names[-1]  # a stream follows the file's name, never a folder's
    p = "/".join(n if n in (".", "..") else n.rstrip(" .") or n for n in names)
    return drive + (posixpath.normpath(p) if p else "")


def cmp(path):
    """What two paths are compared as: canon() on Windows, where case, slashes and trailing dots do not count; the
    path as it is elsewhere, where they do."""
    return canon(path) if WINDOWS else path


def prog(word, windows=None):
    """A command word's program name, the one every rule matches: its basename; on Windows lowercase and without
    `.exe`, `.cmd` or `.bat` (`C:\\Git\\cmd\\GIT.EXE` is `git`). `windows` is for the tests."""
    if not (WINDOWS if windows is None else windows):
        return os.path.basename(word)
    return re.sub(r"\.(?:exe|cmd|bat)$", "", word.replace("\\", "/").rstrip("/").rsplit("/", 1)[-1].lower())


def forward(p):
    """p with / as the separator, for a path that goes back into command text, where shlex would read
    a backslash as an escape. Windows only; elsewhere p."""
    return p.replace(os.sep, "/") if WINDOWS else p


def same(a, b):
    """The two paths are spelled alike: on Windows, case and the kind of slash do not count."""
    return cmp(a) == cmp(b)


def tilde(p):
    """p with a leading ~ read as the shell reads it: `~` and `~/...` are this HOME, `~name/...`
    that user's home, and `~name` naming no user is left as written (a relative file). Blindly
    joining HOME to the rest would turn `~notes.txt` into `<HOME>notes.txt`. Windows has no `~name`
    (expanduser would invent <Users>\name for any name), so there it is always a relative file."""
    if p == "~" or p.startswith("~/") or (WINDOWS and p.startswith("~\\")):
        return HOME + p[1:]
    return os.path.expanduser(p) if p.startswith("~") and not WINDOWS else p


def project_value(p):
    """A project value as plasma's lib.expand reads it: `<ROOT>` and `<ROOT>/...` are this plasma checkout, `<STACK>` and
    `<STACK>/...` the stack ~/stack, `~` and `~/...` the home (tilde), and an expanded path is normalised, keeping a trailing slash (`prefix: "~/.cache/"` must
    still be refused as a prefix with no name). Any other spelling is returned as written, so an absolute path is
    unchanged and a value that cannot be expanded stays non-absolute, which the callers refuse."""
    if p == "<ROOT>" or p.startswith(("<ROOT>/", "<ROOT>\\")):
        q = PLASMA_ROOT + p[len("<ROOT>"):]
    elif p == "<STACK>" or p.startswith(("<STACK>/", "<STACK>\\")):
        q = os.path.join(HOME, "stack") + p[len("<STACK>"):]
    else:  # `~name/...` is no path in config/, which every machine shares: left as written, so it is refused (lib.expand)
        q = tilde(p) if p == "~" or p.startswith(("~/", "~\\")) else p
        if q == p:
            return p
    n = os.path.normpath(q)
    return n + "/" if q.endswith(("/", "\\")) and not n.endswith(("/", "\\")) else n


def _absolute(p, where):
    p = project_value(p)
    if not os.path.isabs(p):
        raise ValueError("%s %r is neither absolute nor ~/..." % (where, p))
    return p


def load_config(argv):
    """The Config of the project named by `--project NAME`; ValueError says what is wrong."""
    if len(argv) != 2 or argv[0] != "--project":
        raise ValueError("arguments %r; the only ones are --project NAME" % (argv,))
    if not PROJECT_NAME.match(argv[1]):
        raise ValueError("%r is not a project name" % argv[1])
    path = os.path.join(PROJECTS, argv[1] + ".claude.json")
    try:
        with open(path, encoding="utf-8") as fh:
            prof = json.load(fh)
    except (OSError, ValueError) as e:
        raise ValueError("%s cannot be read (%s)" % (path, e))
    pp = prof.get("project_path") if isinstance(prof, dict) else None
    pp = project_value(pp) if isinstance(pp, str) else pp
    if not isinstance(pp, str) or not os.path.isabs(pp):
        raise ValueError("%s has no absolute project_path" % path)
    repo = checkout_of(pp)
    if not repo:
        raise ValueError("%s: project_path %s is in no git checkout" % (path, pp))
    root = main_root(repo[2])
    try:
        roots, prefixes, dirs, dir_prefixes = guard_folders(prof.get("worktree_guard", False))
    except ValueError as e:
        raise ValueError("%s: %s" % (path, e))
    # .apex is joined, never resolved: one that is a link elsewhere opens nothing.
    documents = os.path.join(root, ".apex") if lists_apex(prof, pp) else None
    return Config(root, roots, prefixes, [os.path.join(root, ".claude", "worktrees")] + dirs, dir_prefixes, documents)


def lists_apex(prof, checkout):
    """Whether the project's own `plugins`, or those of the file it shares with its team, name apex. A shared
    file that cannot be read names nothing: plasma says what is wrong with it."""
    listed = [prof.get("plugins")]
    rel = prof.get("shared")
    # As plasma reads it (lib.shared_fields): a relative path without .. that stays in the checkout.
    if (isinstance(rel, str) and not os.path.isabs(rel) and ".." not in rel.replace("\\", "/").split("/")
            and inside(os.path.realpath(os.path.join(checkout, rel)), os.path.realpath(checkout))):
        try:
            with open(os.path.join(checkout, rel), encoding="utf-8") as fh:
                listed.append(json.load(fh).get("plugins"))
        except (OSError, ValueError, AttributeError):
            pass
    return any(isinstance(names, list) and "apex" in names for names in listed)


def in_documents(real):
    """`real` is under the main checkout's .apex/ and is none of git's files there."""
    if not CFG.documents or same(real, CFG.documents) or not inside(real, CFG.documents):
        return False
    below = real[len(CFG.documents):]
    if not WINDOWS:
        return ".git" not in below.lower().split("/")
    # A stream may follow a folder that does not exist yet (`.git::$INDEX_ALLOCATION`), and dots and spaces before it.
    return ".git" not in [n.split(":", 1)[0].rstrip(" .") for n in canon(real)[len(canon(CFG.documents)):].split("/")]


def in_agent_folder(real):
    """`real` lies under Claude Code's memory of the project, which a worktree's session keeps under the main checkout's
    name, or under this chat's folder of Orca's chat files, which Orca names in ORCA_CHAT_SCRATCH_DIR: the two folders
    every agent writes, so no project names them. Not a folder itself (removing it whole), and only below its parent as
    spelled: one that is a link opens nothing. A glob inside one is not held, as in a write_root."""
    folders = [(os.path.join(HOME, ".claude", "projects"), re.sub(r"[^A-Za-z0-9]", "-", CFG.root), "memory")]
    chat = os.path.normpath(os.environ.get("ORCA_CHAT_SCRATCH_DIR") or ".")
    if os.path.basename(os.path.dirname(chat)) == "chat-scratch":   # a value of another shape opens nothing
        folders.append(os.path.split(chat))
    for parent, *below in folders:
        folder = os.path.join(os.path.realpath(parent), *below)
        if inside(real, folder) and not same(real, folder):
            return True
    return False


def spelled(word, removes):
    """The path says where it lands: nothing the shell still expands, and a glob only in the last name of what
    rm takes (it removes a link and does not go through it), one that no dot name answers to."""
    names = word.replace("\\", "/").split("/")   # a trailing / leaves an empty name, so a glob before it counts as a folder's
    return not (any(c in word for c in "$`{")
                or any(c in n for n in names[:-1] for c in "*?[")
                or ((not removes or names[-1].startswith((".", "["))) and any(c in names[-1] for c in "*?[")))


def guard_folders(params):
    """The folders a project's `worktree_guard` names, as (roots, prefixes, dirs, dir_prefixes); ValueError says what is wrong."""
    params = {} if isinstance(params, bool) else params
    if not isinstance(params, dict):
        raise ValueError("worktree_guard is neither a boolean nor an object")
    unknown = sorted(k for k in params if k not in PARAM_KEYS and not k.startswith("_"))
    if unknown:
        raise ValueError("worktree_guard has unknown key(s) %s; the keys are %s" % (unknown, sorted(PARAM_KEYS)))
    if not isinstance(params.get("on", True), bool):
        raise ValueError("worktree_guard.on is not a boolean")
    roots, prefixes, dirs, dir_prefixes = [], [], [], []
    for key, fields in PARAM_KEYS.items():
        if not fields:
            continue
        entries = params.get(key, [])
        if not isinstance(entries, list):
            raise ValueError("worktree_guard.%s is not a list" % key)
        for e in entries:
            field = [f for f in fields if isinstance(e, dict) and f in e]
            if (len(field) != 1 or set(e) != {field[0], "why"}
                    or not all(isinstance(v, str) and v.strip() for v in e.values())):
                raise ValueError("each worktree_guard.%s entry is {%s, \"why\"} with non-empty strings, got %r"
                                 % (key, " or ".join('"%s"' % f for f in fields), e))
            p = _absolute(e[field[0]], "worktree_guard.%s %s" % (key, field[0]))
            if field[0] == "prefix":
                stem = os.path.basename(p)
                if not stem:
                    raise ValueError("worktree_guard.%s prefix %r ends in /, not in a name" % (key, e["prefix"]))
                (prefixes if key == "write_roots" else dir_prefixes).append(
                    os.path.join(os.path.realpath(os.path.dirname(p)), stem))
            else:
                (roots if key == "write_roots" else dirs).append(os.path.realpath(p))
    return roots, prefixes, dirs, dir_prefixes


def worktree_guard_error(params):
    """None when the guard accepts `params` as a project's `worktree_guard`, else what is wrong: plasma's project_error asks it here."""
    try:
        guard_folders(params)
    except ValueError as e:
        return str(e)


def in_prefix(real, prefix, direct=False):
    """real is <prefix><name> or lies under it, with a non-empty name; with `direct`, it is
    <prefix><name> itself, nothing deeper."""
    real, prefix = cmp(real), cmp(prefix)
    rest = real[len(prefix):]
    return real.startswith(prefix) and bool(rest.split("/", 1)[0]) and not (direct and "/" in rest)


def scratch_roots():
    """Where a worktree agent may write besides its worktree. WORKTREE_GUARD_SCRATCH
    replaces the default list; only the test suite sets it, because its fixture repos
    live under /tmp and would otherwise all count as scratch."""
    override = os.environ.get("WORKTREE_GUARD_SCRATCH")
    roots = override.split(os.pathsep) if override is not None else [native("/tmp"), os.environ.get("TMPDIR") or ""]
    if WINDOWS and override is None:
        roots += [os.environ.get("TEMP") or "", os.environ.get("TMP") or ""]
    return [os.path.realpath(r) for r in roots if r]


def deny(reason):
    sys.stderr.write("worktree_guard: BLOCKED - %s\n" % reason)
    sys.exit(2)


# ------------------------------------------------------------------ which checkout

def checkout_of(start):
    """(root, git_dir, common_dir, linked) for the checkout holding `start`, or None when
    no checkout holds it. A `.git` file that cannot be read, or holds no `gitdir:` line,
    raises: returning None would call a half-written worktree "no checkout" and allow."""
    if "\0" in start:   # POSIX realpath raises on it; Windows' reads past it, which would call a worktree "no checkout"
        raise ValueError("embedded null character in %r" % start)
    d = os.path.realpath(native(start))
    while True:
        dot = os.path.join(d, ".git")
        if os.path.isdir(dot):
            return d, dot, dot, False
        if os.path.isfile(dot):
            with open(dot, encoding="utf-8") as fh:
                line = fh.readline().strip()
            if not line.startswith("gitdir:"):
                raise ValueError("%s holds no gitdir: line" % dot)
            git_dir = os.path.realpath(os.path.join(d, line[len("gitdir:"):].strip()))
            common = os.path.dirname(os.path.dirname(git_dir))
            try:
                with open(os.path.join(git_dir, "commondir"), encoding="utf-8") as fh:
                    common = os.path.realpath(os.path.join(git_dir, fh.read().strip()))
            except OSError:
                pass
            # A submodule's git dir is .git/modules/<name>: a checkout, but not a worktree.
            linked = "/worktrees/" in cmp(git_dir).replace("\\", "/")
            return d, git_dir, common, linked
        parent = os.path.dirname(d)
        if parent == d:
            return None
        d = parent


def main_root(common_dir):
    return os.path.dirname(common_dir) if os.path.basename(cmp(common_dir)) == ".git" else common_dir


def inside(real, root):
    real, root = cmp(real), cmp(root)
    return real == root or real.startswith(root.rstrip("/") + "/")


def resolve(p, base):
    return os.path.realpath(os.path.join(native(base), native(tilde(p))))


def documents_worktree(argv, top, home):
    """`top`, a worktree of the repository at `home`, is the project's <main checkout>/.apex, where apex keeps its docs
    branch. A session that stands there is judged like one in the main checkout. That folder only, of the project's own
    repository; a project that cannot be read leaves it a worktree."""
    if not same(top, os.path.join(home, ".apex")):
        return False
    try:
        return same(home, load_config(argv).root)
    except Exception:
        return False


def outside_reason(raw, base, wt, documents=None):
    """Why writing `raw` (relative to `base`) leaves worktree `wt`; None when it does not. `documents` says
    whether .apex/ may be the reason to allow it (None: it may)."""
    if not raw:
        return None
    if DEV_SINKS.match(raw):
        return None
    real = resolve(raw, base)
    root, git_dir = wt
    if same(real, os.path.join(root, ".git")) or inside(real, git_dir):
        return ("%s is this worktree's git metadata. Rewriting it would detach the "
                "worktree from its repository and switch this guard off." % raw)
    if (inside(real, root) or any(inside(real, r) for r in CFG.write_roots)
            or any(in_prefix(real, p) for p in CFG.write_prefixes)
            or any(inside(real, s) for s in scratch_roots())
            or in_agent_folder(real)
            or (documents is not False and in_documents(real))):
        return None
    if CFG.documents and inside(real, CFG.documents):
        return ("%s resolves to %s, outside this worktree. In the main checkout's .apex/ only a file or folder under it, spelled "
                "out and none of git's, is written from a worktree, and no .git is copied or moved there." % (raw, real))
    return ("%s resolves to %s, outside this worktree (%s). An agent in a worktree writes "
            "only inside it, to /tmp scratch, under Claude's memory of the project or this chat's Orca folder, or "
            "to a folder the project's worktree_guard.write_roots names. If the path came from the main checkout, rebuild it from this worktree's root."
            % (raw, real, root))


# ------------------------------------------------------------------ shell reading
# Standalone mirror of guard_tool_use.py's shell parser; see the module docstring for why.

# What cuts one command from the next outside quotes, a pipe into a subshell included. Unlike the command guard, this
# hook does not also cut quote-blind: that turns an awk program (`'/x/{p=0}'`) or an arrow function in `node -e "..."`
# into redirects, and a false block here stops a worktree agent.
SEGMENT_SPLIT = re.compile(r"&&|\|\||;|(?<![>&])&(?![>&])|\n|(?<![|>])\|(?=\s*\()")
SUBSTITUTION = re.compile("\0(\\d+)\0")   # where read_shell took a substitution out
PIPE = re.compile(r"(?<!\|)\|(?!\|)")
RELOCATE_COMMANDS = {"mv", "cp", "ln", "rsync", "install"}
NESTING_SHELLS = ("bash", "sh", "zsh", "dash", "eval", "xargs")
GIT_VALUE_OPTS = ("-c", "-C", "--git-dir", "--work-tree", "--namespace", "--config-env")
# A redirect operator; the target is read from the original text after it.
REDIRECT_OP = re.compile(r"(?:^|[^<>&0-9])(?:[0-9]?>>?|&>>?|>\|)\s*")
# A token of shell text: a continued line, an escape, a quoted string, what opens a substitution, a test or an
# expansion, a heredoc opener (never the `<<<` of a here-string) with its whole delimiter word, plain text, or one character.
TOKEN = re.compile(r"\\\r?\n|\\.|\$'(?:\\.|[^'\\])*'|'[^']*'|`(?:\\.|[^`\\])*`|[$<>]\(|\$\{|\[\[|\]\]|"
                   r"(?<!<)<<(?!<)(-?)[ \t]*((?:[^\s;&|<>()'\"\\]|\\.|'[^'\n]*'|\"[^\"\n]*\")+)|"
                   r"[^\\'\"`$<>()\[\]{}#\s;&|]+|.", re.S)
# The same inside double quotes, where ', # and << are plain text.
QUOTED_TOKEN = re.compile(r"\\\r?\n|\\.|`(?:\\.|[^`\\])*`|\$[({]|[^\\\"`$}]+|.", re.S)
DELIM_QUOTING = re.compile(r"\\(.)|'([^']*)'|\"([^\"]*)\"")
# A line a heredoc may end on: its leading tabs, then its text up to its end or to the `)` that closes a substitution.
CLOSING_LINE = re.compile(r"^(\t*)([^\n)]*?)(?:(?=\r?$)|(?=\)))", re.M)


def closing_lines(text):
    """(whether the opener is <<-, a line's text, whether a `)` follows it) -> the spans of the lines that read so."""
    rows = collections.defaultdict(list)
    for m in CLOSING_LINE.finditer(text):
        paren = text[m.end():m.end() + 1] == ")"
        for key in ((False, m.group(1) + m.group(2), paren), (True, m.group(2), paren)):
            rows[key].append(m.span())
    return rows


# referent: read_shell of hooks/consent_guard.py. Differs: the closing lines are indexed once, so that openers with no
# closing line do not each search the rest of the command, and a substitution's text is read by the caller.
def read_shell(text):
    """(text without what the shell does not run, its outermost substitutions as (`$`, `` ` ``, `<` or `>`, what is
    inside)). Continued lines, comments and heredoc bodies go; the line that opens a heredoc stays (`cat > f <<EOF`
    writes f), and so does a body with no closing line. Each substitution becomes a SUBSTITUTION mark, so nothing
    inside one cuts the command around it. It is one scan from left to right, since what a quote, a # or a << means
    depends on what is open around it."""
    out, heredocs, ends = [], [], None
    subs, sub = [], None   # sub: the outermost open substitution, (its depth, where it opens in out, its kind)

    def take(kind, start, body):
        out[start:] = ["\0%d\0" % len(subs)]
        subs.append((kind, body))
    # What is open: (what closes it, whether it reads as inside double quotes, whether # and << are plain text in it,
    # whether what closes it is part of a word, behind which no comment starts).
    stack, i, fresh = [], 0, True   # fresh: a word may start here
    while i < len(text):
        closer, quoted, plain, _ = stack[-1] if stack else ("", False, False, False)
        m = (QUOTED_TOKEN if quoted else TOKEN).match(text, i)
        t, i, starts, fresh = m.group(), m.end(), fresh, False
        if t in ("\\\n", "\\\r\n"):
            fresh = starts
            continue
        if t == "#" and starts and not plain:
            end = text.find("\n", i)
            i = len(text) if end < 0 else end
            continue
        joined = False
        if t[0] == "`" and len(t) > 1 and not sub:
            take("`", len(out), t[1:-1])
            continue
        if t == closer:
            joined = stack.pop()[3]
            if sub and len(stack) < sub[0]:
                take(sub[2], sub[1], "".join(out[sub[1] + 1:]))
                sub = None
                continue
        elif t in ("$(", "<(", ">("):
            stack.append((")", False, False, True))
            if not sub and not (t == "$(" and text[i:i + 1] == "("):   # $((...)) is arithmetic, not a command
                sub = (len(stack), len(out), t[0])
        elif t in ("${", '"'):
            stack.append(("}" if t == "${" else '"', quoted or t == '"', True, True))
        elif t == "(" and not quoted and closer != "}":
            # No comment in `((`, an arithmetic one, nor in a `(` stuck to a word (a pattern group), `x=(` excepted.
            stuck = not starts
            inner = plain or text[i - 2:i - 1] == "(" or stuck and text[i - 2:i - 1] != "="
            stack.append((")", False, inner, stuck))
        elif t == "[[" and starts and not plain:
            stack.append(("]]", False, True, False))
        elif m.lastindex and not plain:
            heredocs.append(m.group(1, 2))
        out.append(t)
        fresh = t[0] != "\\" and t[-1] in " \t\n;&|()" and not joined
        if t == "\n" and heredocs and not quoted:
            ends = ends or closing_lines(text)
            for dash, word in heredocs:
                delim = DELIM_QUOTING.sub(lambda q: next(g for g in q.groups() if g is not None), word)
                found = []
                for paren in (False, True) if sub else (False,):   # `EOF)` closes only inside a substitution
                    rows = ends.get((bool(dash), delim, paren), [])
                    k = bisect.bisect_left(rows, (i,))
                    found += rows[k:k + 1]
                if found:
                    i = min(found)[1]
            heredocs = []
    if sub:
        take(sub[2], sub[1], "".join(out[sub[1] + 1:]))
    return "".join(out), subs


def _quoted_spans(seg):
    spans, i, n = [], 0, len(seg)
    while i < n:
        c = seg[i]
        if c == "\\":
            i += 2
            continue
        if c in "'\"":
            j = i + 1
            escapes = c == '"' or seg[i - 1:i] == "$"   # $'...' reads \' as a quote of its text
            while j < n and seg[j] != c:
                j += 2 if (escapes and seg[j] == "\\") else 1
            spans.append((i, min(j, n - 1) + 1))
            i = j + 1
            continue
        i += 1
    return spans


def split_unquoted(text, pattern):
    spans, k, out, last = _quoted_spans(text), 0, [], 0
    for m in pattern.finditer(text):
        while k < len(spans) and spans[k][1] <= m.start():
            k += 1
        if k < len(spans) and spans[k][0] <= m.start():
            continue
        out.append(text[last:m.start()])
        last = m.end()
    return out + [text[last:]]


def split_words(seg):
    try:
        return shlex.split(seg)
    except ValueError:
        return None


SHELL_KEYWORDS = ("do", "then", "else", "if", "elif", "while", "until", "!")
ASSIGNMENT = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*=")
# What runs another command after options of its own, with the short options that take a value (in
# the next word or stuck to the option) and the long ones that take it in the next word. Mirrors
# guard_tool_use.py minus xargs (which write_targets reads on its own), so wrappers with options
# such as `timeout 5 rm F`, `nice tee F` and `command -p cp a F` resolve to the wrapped command.
WRAPPER_VALUE_OPTS = {
    "sudo": "ughpCDRTU", "env": "uCS", "nice": "n", "timeout": "sk", "exec": "a", "stdbuf": "ioe",
    "time": "fo", "ionice": "cnpPu", "setsid": "", "command": "", "nohup": "",
}
WRAPPER_LONG_VALUE = {"--user", "--group", "--host", "--prompt", "--chdir", "--chroot", "--unset", "--adjustment",
                      "--signal", "--kill-after", "--input", "--output", "--error", "--split-string"}


def strip_prefix(words):
    """words without what runs a command without being it: shell keywords, assignments (`LEFTHOOK=0 git ...`) and
    wrappers (sudo, env, command, nohup, time, exec, nice, timeout, stdbuf, ionice, setsid), each with its options.
    The value of env's -S or --split-string is the command itself."""
    while words:
        w = words[0]
        name = prog(w)
        if w in SHELL_KEYWORDS or ASSIGNMENT.match(w):
            words = words[1:]
            continue
        if name not in WRAPPER_VALUE_OPTS:
            break
        takes, i, options, spliced = WRAPPER_VALUE_OPTS[name], 1, True, []
        while i < len(words):
            a = words[i]
            if a == "--" and options:
                options = False
                i += 1
            elif name == "env" and ASSIGNMENT.match(a):
                i += 1
            elif not options or not a.startswith("-") or a == "-":
                break
            elif a.startswith("--"):
                if a.split("=", 1)[0] == "--split-string":
                    value = a.split("=", 1)[1] if "=" in a else (words[i + 1] if i + 1 < len(words) else "")
                    spliced = split_words(value) or []
                i += 2 if a in WRAPPER_LONG_VALUE else 1
            else:
                step = 1
                for j, c in enumerate(a[1:], 1):
                    if c in takes:
                        step = 1 if a[j + 1:] else 2
                        if (name, c) == ("env", "S"):
                            spliced = split_words(a[j + 1:] or (words[i + 1] if i + 1 < len(words) else "")) or []
                        break
                i += step
        i += 1 if name == "timeout" and i < len(words) else 0  # timeout's DURATION
        words = spliced + words[i:]
    return words


def git_subcommand(args):
    where, i = "", 0
    while i < len(args) and args[i].startswith("-"):
        if args[i] in GIT_VALUE_OPTS and i + 1 < len(args):
            if args[i] == "-C":
                where = os.path.join(where, native(args[i + 1]))
            i += 2
        else:
            i += 1
    return where, args[i:]


def nested_bodies(words):
    if words and prog(words[0]) in NESTING_SHELLS:
        return [a for a in words[1:] if re.search(r"\s", a)]
    return []


REDIRECT_WORD = re.compile(r"^(?:\d*|&)(?:>>?|<<?<?|>\||>&|<&|&>>?)")


def strip_redirect_words(args):
    """shlex keeps `2>/dev/null` and `> f` as words; they are not a command's paths."""
    out, skip = [], False
    for a in args:
        if skip:
            skip = False
            continue
        m = REDIRECT_WORD.match(a)
        if m:
            skip = m.end() == len(a)
            continue
        out.append(a)
    return out


def redirect_targets(seg):
    """Redirect targets, with operators inside quotes ignored (`echo "a > b"`)."""
    masked = list(seg)
    for a, b in _quoted_spans(seg):
        for i in range(a + 1, b - 1):
            masked[i] = "x"
    masked = "".join(masked)
    out = []
    for m in REDIRECT_OP.finditer(masked):
        rest = seg[m.end():]
        if rest[:1] in ("'", '"'):
            q = rest[0]
            j = rest.find(q, 1)
            out.append(rest[1:j] if j > 0 else rest[1:])
        else:
            t = re.match(r"[^\s;&|<>()]+", rest)
            if t:
                out.append(t.group(0))
    return out


# touch and truncate: the options that take a value, which is not a path they write (a -r / --reference
# file is only read, a date or a size is no path at all), the short ones in a cluster (`-ar F`).
TOUCH_TRUNCATE_VALUES = {
    "touch": ("rdt", {"--reference", "--date", "--time"}),
    "truncate": ("rs", {"--reference", "--size"}),
}


def operands(args, values, long_values):
    """The words of args that are not an option or an option's value: `-r REF F` gives F,
    `-rREF F`, `--reference=REF F` and `--reference REF F` too."""
    out, i = [], 0
    while i < len(args):
        a = args[i]
        i += 1
        if a == "--":
            return out + args[i:]
        if a.startswith("--"):
            i += 1 if a in long_values and i < len(args) else 0
        elif a.startswith("-") and len(a) > 1:
            for k, ch in enumerate(a[1:]):
                if ch in values:
                    i += 1 if not a[k + 2:] and i < len(args) else 0
                    break
        else:
            out.append(a)
    return out


def sed_files(args):
    """The files of a `sed -i` command: its operands less the script. The script is the first operand,
    unless an option gave it (`-e SCRIPT`, `-f FILE`, `--expression=`, `--file=`, alone or at the end of
    a cluster), and each of those values is a word of its own that is no file written: `-e '/^x$/d'`
    is a script, not the path /^x$/d. In a cluster `i` takes the rest as the backup suffix."""
    files, scripted, i = [], False, 0
    while i < len(args):
        a = args[i]
        i += 1
        if a == "--":
            files += args[i:]
            break
        if a.startswith("--"):
            if a in ("--expression", "--file", "--line-length") and i < len(args):
                scripted = scripted or a != "--line-length"
                i += 1
            elif a.startswith(("--expression=", "--file=")):
                scripted = True
        elif a.startswith("-") and len(a) > 1:
            for k, ch in enumerate(a[1:]):
                if ch == "i":
                    break
                if ch in "efl":
                    scripted = scripted or ch != "l"
                    i += 1 if not a[k + 2:] and i < len(args) else 0
                    break
        else:
            files.append(a)
    return files if scripted else files[1:]


def write_targets(seg):
    """Paths one shell command writes, removes or moves, as far as its text shows."""
    out = redirect_targets(seg)
    # The command's own words are those of its first stage: the -i of `sed -n 5p f | grep -iE x` is
    # grep's. The later stages of a pipe are commands of their own (walk() and pieces() visit each).
    words = strip_prefix(split_words(split_unquoted(seg, PIPE)[0]) or [])
    if not words:
        return out
    cmd, args = prog(words[0]), strip_redirect_words(words[1:])
    paths = [a for a in args if not a.startswith("-")]
    if cmd in RELOCATE_COMMANDS:
        dest, srcs = paths[-1:], paths[:-1]
        for i, a in enumerate(args):
            m = re.match(r"^-[a-zA-Z]*t(.*)$", a) if cmd != "rsync" else None
            if (a == "--target-directory" or (m and not m.group(1))) and i + 1 < len(args):
                dest, srcs = [args[i + 1]], [p for p in paths if p != args[i + 1]]
            elif m and m.group(1):
                dest, srcs = [m.group(1)], paths
            elif a.startswith("--target-directory="):
                dest, srcs = [a.split("=", 1)[1]], paths
        out += dest
        # A move removes its sources from where they were.
        if cmd == "mv":
            out += srcs
    elif cmd in TOUCH_TRUNCATE_VALUES:
        out += operands(args, *TOUCH_TRUNCATE_VALUES[cmd])
    elif cmd in ("rm", "unlink", "shred", "rmdir", "tee", "mkdir"):
        out += paths
    elif cmd in ("sed", "perl") and any(re.match(r"^-[a-zA-Z]*i", a) or a.startswith("--in-place") for a in args):
        out += sed_files(args) if cmd == "sed" else paths
    elif cmd == "dd":
        out += [a[3:] for a in args if a.startswith("of=")]
    elif cmd in FETCHERS:
        out += fetch_targets(cmd, args)
    if cmd == "xargs":
        rest = xargs_command(args)
        if rest:
            out += write_targets(shlex.join(rest))
    return out


def xargs_command(args):
    """The command xargs runs, after its own options: `xargs -I{} cp {} /x/` gives cp."""
    i = 0
    while i < len(args) and args[i].startswith("-"):
        a = args[i]
        i += 2 if a in ("-I", "-n", "-P", "-d", "-a", "-L", "-s", "-E", "-e", "--arg-file",
                        "--delimiter", "--max-args", "--max-procs") else 1
    return args[i:]


# Downloads and unpacks: which short options take a value (so a cluster stops there), and which
# options name what is written. curl and wget take `-` as stdout.
FETCHERS = {
    "curl": {"values": set("AbcCdDeEFHKmoPQrTtuUwxXyYz"), "out": ("o", "--output"),
             "dir": ("", "--output-dir")},
    "wget": {"values": set("eoaiBtOTwQPUDXIARl"), "out": ("O", "--output-document"),
             "dir": ("P", "--directory-prefix"), "log": ("o", "--output-file", "a", "--append-output")},
    "tar": {"values": set("fCbgHIKLNTVX"), "out": ("f", "--file"), "dir": ("C", "--directory")},
    "unzip": {"values": set("dx"), "dir": ("d", "")},
}


def options(args, values):
    """(letter or --long, value or None) for each option of args, short clusters split:
    `-fsSLo F` gives f, s, S, L, then ("o", "F"); `-oF` and `--output=F` carry their value."""
    out, i = [], 0
    while i < len(args):
        a = args[i]
        if a.startswith("--") and len(a) > 2:
            name, eq, val = a.partition("=")
            out.append((name, val if eq else (args[i + 1] if i + 1 < len(args) and not args[i + 1].startswith("-") else None)))
        elif a.startswith("-") and len(a) > 1:
            for k, ch in enumerate(a[1:]):
                if ch in values:
                    rest = a[k + 2:]
                    out.append((ch, rest if rest else (args[i + 1] if i + 1 < len(args) else None)))
                    break
                out.append((ch, None))
        i += 1
    return out


def fetch_targets(cmd, args):
    """What a download or unpack writes: its output file or folder, or the folder it runs in
    (`.`) when it names none (`curl -O`, `wget URL`, `tar -x`, `unzip a.zip`)."""
    spec = FETCHERS[cmd]
    old_style = cmd == "tar" and args and not args[0].startswith("-")
    if old_style:   # `tar czf out.tgz src`: the first word is a cluster without its dash
        args = ["-" + args[0]] + args[1:]
    opts = options(args, spec["values"])
    named = lambda key: [v for k, v in opts if k in spec.get(key, ()) and k and v]  # noqa: E731
    outs = [v for v in named("out") if v != "-"]
    dirs = named("dir")
    if cmd == "curl":
        remote = any(k in ("O", "--remote-name", "--remote-name-all", "J", "--remote-header-name") for k, _ in opts)
        return outs + dirs + (["."] if remote and not dirs else [])
    if cmd == "wget":
        to_stdout = "-" in named("out")
        return outs + named("log") + dirs + (["."] if not outs and not dirs and not to_stdout else [])
    if cmd == "unzip":
        listing = any(k in ("l", "t", "p", "v", "Z") for k, _ in opts)
        return dirs or ([] if listing else ["."])
    letters = {k for k, _ in opts}
    if letters & {"x", "--extract", "--get"}:
        return dirs or ["."]
    if letters & {"c", "r", "u", "A", "--create", "--append", "--update", "--delete", "--concatenate"}:
        return outs
    return []


VAR = re.compile(r"\$\{(\w+)\}|\$(\w+)")


# What a command substitution the guard cannot read stands for: a variable that is never known, its name carrying in hex
# the path words that say where the output points (unread).
UNREAD = "$__wtguard_unread_"
UNREAD_MARK = re.compile(r"\$__wtguard_unread_([0-9a-f]*)__")


def unread(body, env):
    """The stand-in for `$(body)`, carrying the path words of a command that prints paths: what it prints lies there."""
    words = strip_prefix(split_words(split_unquoted(body.strip(), PIPE)[0]) or [])
    name, args = prog(words[0]) if words else "", strip_redirect_words(words[1:])
    if name == "find":
        args = args[next((i for i, a in enumerate(args) if not re.match(r"-([HLP]|O\d*)$", a)), 0):]
        args = args[:next((i for i, a in enumerate(args) if a[:1] in ("-", "(", "!")), len(args))]
    elif name in ("ls", "dirname", "echo", "printf", "realpath", "readlink"):
        args = [a for a in args if not a.startswith("-")]
    elif name == "grep":   # paths only when it lists files; the first operand is the pattern unless -e or -f gave it
        seen = {k for k, _ in options(args, "efmABCdD")}
        rest = operands(args, "efmABCdD", {"--regexp", "--file", "--include", "--exclude", "--exclude-dir"})
        rest = rest[0 if seen & {"e", "f", "--regexp", "--file"} else 1:]
        args = rest if seen & {"l", "L", "--files-with-matches", "--files-without-match"} else []
    else:
        args = []
    paths = "\0".join(p for p in (expand(a, env) for a in args) if p)
    return UNREAD + paths.encode("utf-8", "surrogatepass").hex() + "__"


def _var(name, env):
    """A variable's value: set in this command, else the hook's environment. None when unknown,
    and when this command set it from something the guard cannot read (`wt=$(cat f)`), which
    hides any value of the same name in the hook's environment."""
    return env[name] if name in env else os.environ.get(name)


def expand(word, env):
    """~ and the variables known from this command (or the hook's environment). An unknown
    one is left as written, so `$S/out_$f` with S known is judged by $S. Returns None when
    the word STARTS with an unknown variable: then where it lands is not in the text. A write
    is then not judged (a gap, like a loop variable used as a whole path); a worktree's place is
    refused (check_worktree_location)."""
    word = tilde(word)
    m = VAR.match(word)
    if m and _var(m.group(1) or m.group(2), env) is None:
        return None

    def sub(m):
        v = _var(m.group(1) or m.group(2), env)
        return m.group(0) if v is None else v
    return VAR.sub(sub, word)


def substitution_value(body, base, env):
    """What `$(body)` prints, for the two commands whose output is a known path: pwd, and
    mktemp (its X's kept, so the folder and the name's start are known). GNU mktemp puts a
    TEMPLATE relative to the cwd, or with -p DIR / --tmpdir[=DIR] / -t relative to DIR,
    $TMPDIR or /tmp; with no template, tmp.XXXXXXXXXX there. None for anything else."""
    words = strip_prefix(split_words(body.strip()) or [])
    if words == ["pwd"]:
        return forward(base)
    if not words or prog(words[0]) != "mktemp":
        return None
    tmpdir, template, in_tmp, want_dir = None, None, False, False
    for a in words[1:]:
        if want_dir:
            tmpdir, want_dir = a, False
        elif a.startswith("--"):
            name, eq, val = a.partition("=")
            if name == "--tmpdir":
                in_tmp, tmpdir = True, val if eq else tmpdir
        elif a.startswith("-") and len(a) > 1:
            letters = a[1:]
            in_tmp = in_tmp or "t" in letters.split("p")[0]
            if "p" in letters:
                in_tmp, rest = True, letters.split("p", 1)[1]
                tmpdir, want_dir = (rest, False) if rest else (tmpdir, True)
        elif template is None:
            template = a
    tmpdir = expand(tmpdir, env) if tmpdir else None
    tmp = native(tmpdir or os.environ.get("TMPDIR") or "/tmp")
    if template is None:
        return forward(os.path.join(tmp, "tmp.XXXXXXXXXX"))
    template = expand(template, env)
    if template is None:
        return None
    return forward(os.path.join(tmp if in_tmp else base, native(template)))


def subshells(seg):
    """(seg cut at each `)` that closes a subshell opened before it, how many `(` it leaves open)."""
    depth, parts, last = 0, [], 0
    for at, c in enumerate(re.sub(r"\\.", "xx", _masked(seg))):
        depth += {"(": 1, ")": -1}.get(c, 0)
        if depth < 0:
            parts.append(seg[last:at])
            last, depth = at + 1, 0
    return parts + [seg[last:]], depth


def walk(cmd, base, env, visit):
    """Calls visit(piece_text, base, env) for every command of cmd, following `cd`, `pushd` and `NAME=value` (also
    after export, local, declare, readonly) as the shell does: what a subshell, a substitution or a nested shell changes
    ends with it. In piece_text a substitution is what it prints (substitution_value), or its stand-in (unread). $PWD is
    the event's cwd, moved by each tracked cd: the hook process's own PWD is wherever Claude Code spawned it, which is
    the main checkout for a subagent in a worktree."""
    code, subs = read_shell(cmd)
    outer, cases = [], []   # (base, env) as each open subshell found them; how many were open at each open `case`

    def value(m):
        kind, body = subs[int(m.group(1))]
        walk(body, base, dict(env), visit)
        if kind in "<>":
            return "/dev/fd/63"   # what the shell puts there: a pipe, no file
        v = substitution_value(body, base, env)
        return unread(body, env) if v is None else v
    for seg in split_unquoted(code, SEGMENT_SPLIT):
        seg = seg.lstrip()
        while seg.startswith("(") or re.match(r"\{\s", seg):   # a `(` opens a subshell; a `{` group keeps the folder
            if seg[0] == "(":
                outer.append((base, dict(env)))
            seg = seg[1:].lstrip()
        parts, left_open = subshells(seg)
        outer += [(base, dict(env)) for _ in range(left_open)]
        for k, part in enumerate(parts):
            # A `)` with no subshell opened since its `case` is a pattern's and ends none.
            if k and len(outer) - left_open > (cases[-1] if cases else 0):
                base, env = outer.pop()
            # Read with its substitutions replaced, so `wt=$(mktemp -d)` (two words to shlex before
            # substitution) is recorded as a single assignment of a known folder.
            part = SUBSTITUTION.sub(value, part)
            words = split_words(part) or []
            head = strip_prefix(words)[:1]
            cases = cases + [len(outer) - left_open] if head == ["case"] else cases[:-1] if head == ["esac"] else cases
            assigns =words[1:] if words[:1] in (["export"], ["local"], ["declare"], ["readonly"]) else \
                words if len(words) == 1 else []
            for w in assigns:
                if ASSIGNMENT.match(w):
                    k, v = w.split("=", 1)
                    env[k] = expand(v, env)
            if words and words[0] in ("cd", "pushd"):
                args = operands(strip_redirect_words(words[1:]), "", ())   # behind `--` every word is the folder
                d = expand(args[0], env) if args else HOME
                if d is not None and d != "-":
                    base = os.path.join(base, native(d))
                    env["PWD"] = base
            stages = split_unquoted(part, PIPE)
            for stage in stages:
                for body in nested_bodies(strip_prefix(split_words(stage) or [])):
                    walk(body, base, dict(env), visit)
            for stage in [part] + stages[1:]:
                visit(stage, base, env)


# ------------------------------------------------------------------ interpreter code
# An interpreter's own code (-c / -e / --eval, or a heredoc body), found as the command guard
# finds it (INLINE_CODE and HEREDOC_CODE are copied from guard_tool_use.py). The command guard
# then refuses any write-ish code that names a harness path anywhere; here that would refuse
# `open('/main/a').read()` beside `open('out','w')`, a read of the main checkout, so a literal
# absolute (or ~) path counts only where the code writes it: the path argument of an open() with
# a write mode, of a call that writes its first argument, or the destination of a copy, move or
# link (a move's source too), seen through path.join() / Path() wrappers and Path(...).write_text().
# On Windows also the Python launcher and pythonw; a path's backslash and a quote closing a quoted program path
# (`'C:\Python\python.exe' -c ...`) may stand where the word starts or ends, and case does not count.
_INTERP = r"(?:python3?|node|perl|ruby|deno|bun|php" + ("|pythonw|py" if WINDOWS else "") + ")"
_BEFORE = r"[\s;&|(/\\]" if WINDOWS else r"[\s;&|(/]"
_AFTER = r"(?:\.(?:exe|cmd|bat))?['\"]?" if WINDOWS else ""
_RE = re.I if WINDOWS else 0
#
# A lazy `[^\n]*?` gap from each interpreter word to its flag would scan to the end of the line
# quadratically on repeated interpreter words (`python ` x 10,000). Stopping the gap at the next
# interpreter word keeps scanning linear, and indexing heredoc closing lines once (heredoc_code)
# avoids rescanning from every opener.
_START = r"(?:^|" + _BEFORE + r")" + _INTERP + r"\b" + _AFTER
_NOT_NEXT_START = r"(?:(?!" + _BEFORE + _INTERP + r"\b)"
INLINE_CODE = re.compile(_START + _NOT_NEXT_START + r"[^\n'\"])*?\s-(?:c|e|p|pe|E|-eval)\s+(['\"])(.*?)(?<!\\)\1", re.S | _RE)
HEREDOC_OPEN = re.compile(_START + _NOT_NEXT_START + r"[^\n])*?<<-?\s*['\"]?(\w+)['\"]?[^\n]*\n", _RE)
HEREDOC_END = re.compile(r"^[^\S\n]*(\w+)[^\S\n]*$", re.M)
# A string literal that is an absolute or ~ path; a leading > or >> is perl's open(F, ">path").
# On Windows a drive-letter path (C:/x, C:\x) and a device path (\\?\C:\x) are one too, and a quoted path may hold spaces
# (C:/Program Files/x); elsewhere `c:/x` is a relative name and the path stops at a space.
PATH_LITERAL = re.compile(r"""(['"])(>{1,2}\s*)?((?:/|~|[A-Za-z]:[/\\]|[\\/]{2,4}[?.][\\/]{1,2})[^'"`\n]*)\1""" if WINDOWS
                          else r"""(['"])(>{1,2}\s*)?((?:/|~)[^'"\s`]*)\1""")
WRITE_MODE = re.compile(r"""^\s*(?:mode\s*=\s*|flags?\s*[:=]\s*)?['"](?:[rbt]*[wax][bt+]*|r[bt]*\+[bt]*|\+?>{1,2}|\+<)['"]"""
                        r"|\bO_(?:WRONLY|RDWR|CREAT|APPEND|TRUNC)\b")
OPENERS = {"open", "openSync", "fopen", "sysopen"}
# Unambiguous anywhere; the second set only after a file module (`os.remove`, not `s.remove`).
FIRST_WRITERS = {"writeFileSync", "writeFile", "appendFileSync", "appendFile", "createWriteStream", "rmSync",
                 "unlinkSync", "rmdirSync", "mkdirSync", "truncateSync", "rmtree", "makedirs", "removedirs",
                 "mkdir_p", "rm_rf", "rm_r", "rm_f", "file_put_contents", "writeTextFile", "writeTextFileSync"}
FIRST_WRITERS_QUAL = {"write", "remove", "unlink", "rm", "rmdir", "mkdir", "truncate", "touch", "binwrite"}
DEST_WRITERS = {"copyFileSync", "copyFile", "copyfile", "copytree", "copy2", "cpSync", "symlinkSync", "linkSync",
                "renameSync", "cp_r"}
DEST_WRITERS_QUAL = {"copy", "cp", "symlink", "link", "rename", "move", "mv", "replace"}
MOVES = {"rename", "renameSync", "move", "mv", "replace"}
FILE_MODULES = {"os", "shutil", "fs", "promises", "fsp", "File", "FileUtils", "IO", "Dir", "Deno", "Bun"}
WRAPPERS = {"join", "resolve", "Path", "PurePath", "PosixPath", "WindowsPath", "PureWindowsPath", "expanduser", "abspath", "realpath", "normpath", "str"}
PATH_METHOD = re.compile(r"\s*\.\s*(write_text|write_bytes|touch|mkdir|unlink|rmdir|symlink_to|hardlink_to|open)\s*\(")


NAME_CHAR = re.compile(r"[\w$.]")


def _masked(code):
    """code with the inside of every string literal blanked, so a paren in a string is inert."""
    m = list(code)
    for a, b in _quoted_spans(code):
        for i in range(a + 1, b - 1):
            m[i] = "x"
    return "".join(m)


def _call_around(masked, start):
    """(name, name start, open paren, close paren) of the innermost call whose parentheses
    hold position start, or None."""
    depth = 0
    for j in range(start - 1, -1, -1):
        c = masked[j]
        if c in ")]}":
            depth += 1
        elif c in "([{":
            if depth:
                depth -= 1
                continue
            if c != "(":
                return None
            # Scan backwards over the name in linear time: a regex anchored at the end would
            # retry from every position of a long identifier separated from the paren by spaces.
            a = j
            while a and NAME_CHAR.match(masked[a - 1]):
                a -= 1
            name = masked[a:j]
            k, d = j + 1, 1
            while k < len(masked) and d:
                d += {"(": 1, ")": -1}.get(masked[k], 0)
                k += 1
            return name, j - len(name), j, k - 1
    return None


def _top_args(masked, op, cp):
    """(start, end) of each top-level argument of the call whose parens are at op and cp."""
    out, depth, a = [], 0, op + 1
    for k in range(op + 1, cp):
        c = masked[k]
        depth += 1 if c in "([{" else -1 if c in ")]}" else 0
        if c == "," and not depth:
            out.append((a, k))
            a = k + 1
    return out + [(a, cp)]


def _written(code, masked, start, end, hops=0):
    """Whether the value at code[start:end] is a path this code writes."""
    call = _call_around(masked, start)
    if not call or hops > 3:
        return False
    name, name_at, op, cp = call
    parts = name.split(".")
    last, qualified = parts[-1], len(parts) > 1 and parts[-2] in FILE_MODULES
    args = _top_args(masked, op, cp)
    argn = next((k for k, (a, b) in enumerate(args) if a <= start < b), 0)
    if last in WRAPPERS:
        # path.join(dir, '/x') in node is dir/x: only a wrapper's first argument starts the path.
        if argn:
            return False
        m = PATH_METHOD.match(masked, cp + 1)
        if m and last in ("Path", "PurePath", "PosixPath", "WindowsPath", "PureWindowsPath"):
            if m.group(1) != "open":
                return True
            inner = _call_around(masked, m.end())
            return bool(inner) and any(WRITE_MODE.search(code[a:b]) for a, b in _top_args(masked, inner[2], inner[3]))
        return _written(code, masked, name_at, cp + 1, hops + 1)
    if last in OPENERS:
        return any(WRITE_MODE.search(code[a:b]) for k, (a, b) in enumerate(args) if k != argn)
    if last in FIRST_WRITERS or (last in FIRST_WRITERS_QUAL and qualified):
        return argn == 0
    if last in DEST_WRITERS or (last in DEST_WRITERS_QUAL and qualified):
        return argn == 1 or (argn == 0 and last in MOVES)
    return False


def interpreter_pieces(cmd, cwd):
    """The commands of cmd whose own word is an interpreter, nested shells and substitutions
    included. Inline code is read from these only: the same text quoted as prose, in a commit
    message heredoc or an echo, is not run. A nested shell's body is read as the shell unquotes
    it: in `sh -c "python3 -c \\"...\\""` the inner code starts after an escaped quote, which
    INLINE_CODE does not take for one."""
    out = []

    def visit(piece, base, env):
        words = strip_prefix(split_words(piece) or [])
        if words and re.match(_INTERP + r"[\d.]*$", prog(words[0])):
            out.append(piece)
    walk(cmd, cwd, {"HOME": HOME, "PWD": cwd}, visit)
    return out


def heredoc_code(cmd):
    """The body of each interpreter heredoc of cmd, as HEREDOC_CODE (a regex searching on from every
    opener for its closing line) found it: the lines holding only a delimiter are indexed once, and
    each opener takes the first one after its own line."""
    ends = {}
    for m in HEREDOC_END.finditer(cmd):
        ends.setdefault(m.group(1), []).append(m.start())
    pos = 0
    while True:
        m = HEREDOC_OPEN.search(cmd, pos)
        if not m:
            return
        starts = ends.get(m.group(1), [])
        k = bisect.bisect_right(starts, m.end())
        if k == len(starts):
            pos = m.start() + 1   # no closing line: a later interpreter word on this line may still open one
            continue
        yield cmd[m.end():starts[k] - 1]
        pos = cmd.find("\n", starts[k]) + 1 or len(cmd)


def interpreter_writes(cmd, cwd):
    """The literal absolute or ~ paths an interpreter's inline code or heredoc writes."""
    out = []
    codes = [m.group(2).replace('\\"', '"') if m.group(1) == '"' else m.group(2)
             for p in interpreter_pieces(cmd, cwd) for m in INLINE_CODE.finditer(p)] + list(heredoc_code(cmd))
    for code in codes:
        masked = _masked(code)
        for lit in PATH_LITERAL.finditer(code):
            # `d + '/ticket.yml'` and `homedir() + '/.cache/x'` are suffixes, not absolute paths.
            if re.search(r"\+\s*$", code[:lit.start()]):
                continue
            if lit.group(2) or _written(code, masked, lit.start(), lit.end()):
                path = lit.group(3)
                if WINDOWS and "\\\\" in path and all(len(r) % 2 == 0 for r in re.findall(r"\\+", path)):
                    path = path.replace("\\\\", "\\")   # every backslash doubled: the source escapes them, the string has half
                out.append(path)
    return out


# ------------------------------------------------------------------ the two rules

def first_words(piece):
    """The words of a piece's own command: the later stages of a pipe are commands of their own."""
    return strip_prefix(split_words(split_unquoted(piece, PIPE)[0]) or [])


def brings_git(piece):
    """A copy, move or link that names a .git as something to take along (cp -r .git <documents>/x)."""
    words = first_words(piece)
    if words and prog(words[0]) == "xargs":
        words = strip_prefix(xargs_command(words[1:]))
    return bool(words) and prog(words[0]) in RELOCATE_COMMANDS and any(
        before != "--exclude" and not word.startswith("-") and os.path.basename(os.path.normpath(word)).lower() == ".git"
        for before, word in zip(words, words[1:]))


def check_shell(cmd, cwd, wt):
    def visit(part, base, env):
        # Containment only inside a worktree; placement everywhere, for this repo only.
        for t in write_targets(part) if wt else []:
            m, named = UNREAD_MARK.match(t), [t]
            if m:   # a command's output: where its path words point, else a name in the folder it is written from
                paths = bytes.fromhex(m.group(1)).decode("utf-8", "surrogatepass").split("\0")
                named = [(p or "./<output>") + t[m.end():] for p in paths]
            gitish, removes = brings_git(part), [prog(w) for w in first_words(part)[:1]] == ["rm"]
            for t2 in (expand(n, env) for n in named):
                why = outside_reason(t2, base, wt, not m and spelled(os.path.join(base, t2), removes) and not gitish) if t2 is not None else None
                if why:
                    deny("shell write: " + why)
        check_worktree_location(part, base, env)
    walk(cmd, cwd, {"HOME": HOME, "PWD": cwd}, visit)
    if wt and re.search(_INTERP, cmd, _RE):
        for t in interpreter_writes(cmd, cwd):
            why = outside_reason(t, cwd, wt)
            if why:
                deny("interpreter write: " + why)


def check_worktree_location(piece, base, env):
    words = strip_prefix(split_words(piece) or [])
    if not words or prog(words[0]) != "git":
        return
    where, sub = git_subcommand(words[1:])
    if len(sub) < 2 or sub[0] != "worktree" or sub[1] not in ("add", "move"):
        return
    where_x = expand(where, env) if where else ""
    # A -C the guard cannot read names some repository: judged as the cwd's, so a worktree of this
    # project is not made outside its folders by hiding the repository behind `$(...)` or a variable
    # set outside the command. A scratch repository reached that way, from this project's checkout,
    # is refused with it (a literal -C of another repository is still left alone).
    at = base if where_x is None else os.path.join(base, native(where_x))
    positional, i, args = [], 2, sub
    while i < len(args):
        a = args[i]
        if a == "--":
            positional += args[i + 1:]
            break
        if a in ("-b", "-B", "--reason"):
            i += 2
            continue
        if not a.startswith("-"):
            positional.append(a)
        i += 1
    target = positional[0] if sub[1] == "add" else (positional[1] if len(positional) > 1 else None)
    if not target:
        return
    repo = checkout_of(at)
    # Only this project's repository: a session here that makes a worktree of another
    # repo (`git -C /path/to/other-repo worktree add ...`) follows that repo's rules.
    if not repo or not same(main_root(repo[2]), CFG.root):
        return
    where_ok = "directly under %s%s" % (" or ".join(CFG.worktree_dirs), "".join(
        ", or as a folder named %s<name>" % p for p in CFG.worktree_prefixes))
    t2 = expand(target, env)
    # A place it cannot read is refused, not let through: an unknown variable, or a command's
    # output other than pwd and mktemp, in any folder of the path, and a command's output in the
    # last name too, which may hold `/` or `..`. A bare unknown $VAR in the last name is left to
    # the folder it sits in, which is known and judged (a limit: its value may hold a `/`).
    if t2 is None or "$" in os.path.dirname(t2) or UNREAD in t2:
        deny("git worktree %s: cannot tell where %s lands (a variable set outside this command, or "
             "a command's output this guard does not read). Spell the path, or set it in the same "
             "command; worktrees of this project live only %s." % (sub[1], UNREAD_MARK.sub("$(...)", target), where_ok))
    real = resolve(t2, at)
    # A direct child only: a worktree nested inside another worktree's .claude/worktrees/
    # is also under this folder, and belongs to no one. A prefix names the worktree itself.
    if (not any(same(os.path.dirname(real), d) for d in CFG.worktree_dirs)
            and not any(in_prefix(real, p, direct=True) for p in CFG.worktree_prefixes)):
        deny("git worktree %s puts a worktree at %s. Worktrees of this project live only %s; the "
             "project's worktree_guard.worktree_dirs names any other folder or prefix."
             % (sub[1], real, where_ok))


def main(argv=None):
    global CFG
    argv = sys.argv[1:] if argv is None else argv
    raw = sys.stdin.buffer.read().decode("utf-8", "replace")   # stdin's own decoding is the code page on Windows
    try:
        payload = json.loads(raw) if raw else None
    except ValueError:
        return
    if not isinstance(payload, dict):
        return
    tool = payload.get("tool_name")
    if tool not in FILE_TOOLS and tool not in SHELL_TOOLS:
        return
    ti = payload.get("tool_input")
    ti = ti if isinstance(ti, dict) else {}
    raw_cwd = payload.get("cwd") if isinstance(payload.get("cwd"), str) and payload.get("cwd") else os.getcwd()
    cwd = native(raw_cwd)   # every later path is joined to the cwd as the system spells it
    try:
        repo = checkout_of(cwd)
    except Exception as e:
        # Which checkout this is could not be read (a NUL in the cwd, a `.git` file that is
        # not UTF-8), so there is no worktree to compare against. A cwd spelled under a
        # .claude/worktrees/ folder is taken as a worktree and refused; anywhere else the
        # call is allowed, as a crash outside a worktree is.
        if "/.claude/worktrees/" in cmp(raw_cwd).replace("\\", "/") + "/":
            deny("the guard could not judge this call (%r), so it is refused inside a worktree" % e)
        return
    wt = (repo[0], repo[1]) if repo and repo[3] else None
    home = wt and main_root(repo[2])
    if wt and documents_worktree(argv, wt[0], home):
        wt = None
    # The main checkout, a submodule and a folder in no repository: no containment, only
    # the placement of this repository's worktrees, and a crash there allows.
    if not wt:
        cmd = ti.get("command")
        if tool in SHELL_TOOLS and isinstance(cmd, str) and cmd:
            try:
                CFG = load_config(argv)
                check_shell(cmd, cwd, None)
            except SystemExit:
                raise
            except Exception:
                return
        return
    try:
        CFG = load_config(argv)
        # .apex/ belongs to this project's repository and those nested in it, not to another's worktree.
        if not inside(os.path.realpath(home), os.path.realpath(CFG.root)):
            CFG = CFG._replace(documents=None)
    except Exception as e:
        deny("the project cannot be used (%s), so every call is refused inside a worktree" % e)
    try:
        if tool in FILE_TOOLS:
            p = ti.get(FILE_TOOLS[tool])
            if p is None:
                return
            if not isinstance(p, str):
                deny("%s.%s is %s, not a path; a write this hook cannot read is refused "
                     "inside a worktree." % (tool, FILE_TOOLS[tool], type(p).__name__))
            why = outside_reason(p, cwd, wt)
            if why:
                deny(why)
        else:
            cmd = ti.get("command")
            if isinstance(cmd, str) and cmd:
                check_shell(cmd, cwd, wt)
    except SystemExit:
        raise
    except Exception as e:  # see the module docstring: closed in a worktree, open elsewhere
        deny("the guard could not judge this call (%r), so it is refused inside a worktree" % e)


if __name__ == "__main__":
    main()
