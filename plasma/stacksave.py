"""What a plasma command writes into the stack ~/stack ends up in git, the same way for every command: main() of plasma/cli.py runs
one that may write it through around(). Saved are the stack files the write log (lib.record) says it and its children wrote, those an
earlier command left and could not save, and those undone while their pull request was open. A file that holds somebody's own
work is never committed, nor one that may hold a secret: the objects written once are what is scanned and committed. A stack
whose default branch is protected (its committed .claude/plasma-project.json says default_branch_protected) is saved by a pull
request made with gh, built without touching the checkout, its index or its branch. That pull request is settled before what is
unsaved is read; refs/plasma/saved keeps the last commit pushed for it (for an unprotected stack, the last one that was plasma's
to push)."""
import contextlib
import functools
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

from . import lib, stack_io, sysutil

CHILD = "PLASMA_STACK_SAVE"  # set while a command that saves runs: its children never save
REF = "refs/plasma/saved"
WROTE = ("wrote", "unlink", "link", "chmod")  # lib.record's words for a file that changed; `mkdir` alone changes none
REGISTRY = "config/mcp-registry.json"
LEFT = "stack-left.json"  # in plasma's state folder
SHOWN = 5
TIMEOUT = 60
LOCK_WAIT = 60  # for another command's save to end
MERGED = "its pull request is merged: run `plasma update`, the next save takes this along (an undo has to be made again)"
MOVED = ("its pull request has other commits now: merge it and run `plasma update`, the next save takes this along "
         "(an undo has to be made again)")
GITLEAKS = "gitleaks@8.30.1"  # githooks/gitleaks.sh's


class Unsaved(Exception):
    """Why nothing was saved, in words for the person."""


def _run(args, cwd, data=b"", **env):
    """`args` run to its end in a group of its own: at the time limit, or a Ctrl+C, all it started ends with it, so no grandchild
    (git's https helper, a credential helper) keeps the pipes open and the wait with them."""
    env = lib.git_env(GIT_TERMINAL_PROMPT="0", GCM_INTERACTIVE="never", GH_PROMPT_DISABLED="1", **env)
    try:
        with sysutil.spawn_group(args, cwd=cwd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=env) as p:
            try:
                out, err = p.communicate(data, TIMEOUT)
            except BaseException:
                sysutil.kill_group(p)
                raise
        return subprocess.CompletedProcess(args, p.returncode, out, err)
    except (OSError, subprocess.TimeoutExpired) as e:
        raise Unsaved("%s: %s" % (os.path.basename(args[0]), e))


def _said(r):
    """Git's or gh's own last error line, without the user and password of a URL."""
    lines = r.stderr.decode("utf-8", "replace").strip().splitlines() or ["exit %d" % r.returncode]
    lines = [l for l in lines if l.startswith(("fatal:", "error:", " ! "))] or lines[-1:]
    return re.sub(r"//[^/@\s]+@", "//", lines[0].strip())


def _try(*args, data=b"", **env):
    return _run(["git", "--no-optional-locks", "-C", lib.STACK] + list(args), lib.STACK, data, **env)


def _git(*args, data=b"", **env):
    r = _try(*args, data=data, **env)
    if r.returncode:
        raise Unsaved("git %s: %s" % (args[0], _said(r)))
    return os.fsdecode(r.stdout)


def _rev(name):
    r = _try("rev-parse", "-q", "--verify", name + "^{commit}")
    return os.fsdecode(r.stdout).strip() if r.returncode == 0 else None


def is_repo():
    return os.path.exists(os.path.join(lib.STACK, ".git"))


def _protected():
    """Whether the stack's committed settings say that GitHub refuses a push to its default branch."""
    r = _try("show", "HEAD:.claude/plasma-project.json")
    try:
        return r.returncode == 0 and json.loads(r.stdout).get("default_branch_protected") is True
    except (ValueError, AttributeError):
        return False


def _tree(rev):
    """{path: "mode sha"} of a commit, {} for a repository that has none."""
    if not rev:
        return {}
    return {path: "%s %s" % (meta.split()[0], meta.split()[2])
            for meta, path in (e.split("\t", 1) for e in _git("ls-tree", "-r", "-z", rev).split("\0") if e)}


@contextlib.contextmanager
def _index(rev):
    """The environment of a scratch index that holds the commit `rev` (nothing for None)."""
    with tempfile.TemporaryDirectory(prefix="plasma-index-", ignore_cleanup_errors=True) as room:
        env = {"GIT_INDEX_FILE": os.path.join(room, "index")}
        if rev:
            _git("read-tree", rev, **env)
        yield env


def _listed(**env):
    """{path: "mode sha"} of the index `env` names, the checkout's own without one."""
    return {path: "%s %s" % tuple(meta.split()[:2])
            for meta, path in (e.split("\t", 1) for e in _git("ls-files", "-s", "-z", **env).split("\0") if e)}


def _read(rev, paths, *flags):
    """{path: "mode sha" or None when it is gone} of `paths` as they stand on disk, for a repository at the commit `rev`."""
    with _index(rev) as env:
        _git("update-index", "--add", "--remove", "--replace", *flags, "-z", "--stdin", data=b"".join(os.fsencode(p) + b"\0" for p in paths), **env)
        now = _listed(**env)
    return {p: now.get(p) for p in paths}


def _stage(entries, **env):
    """Puts `entries` ({path: "mode sha" or None}) into the index `env` names, the checkout's own without one; no file is read."""
    zero = "0 " + "0" * len(_git("hash-object", "--stdin").strip())
    _git("update-index", "-z", "--index-info", data=b"".join(os.fsencode("%s\t%s\0" % (v or zero, p)) for p, v in entries.items()), **env)


def _since(ref):
    """(where HEAD left the history of the commit `ref`, the paths HEAD's own commits have touched since); (None, set()) without one."""
    base = ref and _try("merge-base", ref, "HEAD")
    if not ref or base.returncode:
        return None, set()
    base = os.fsdecode(base.stdout).strip()
    log = _git("log", "-z", "--name-only", "--no-renames", "--format=", base + "..HEAD")
    return base, {p.strip("\n") for p in log.split("\0")}


def _waiting():
    """{path: (what it was, what it is)} of what the commits behind REF change, each "mode sha" or None for no file; what it was
    is False when HEAD has been through the change."""
    ref = _rev(REF)
    # A path HEAD's own commits have touched since has been through the change already: what it was is no undoing of it.
    base, passed = _since(ref)
    if not base:
        return {}
    listed = _git("diff-tree", "-r", "-z", "--no-renames", base, ref).split("\0")
    out = {}
    for meta, path in zip(listed[::2], listed[1::2]):
        was, mode, old, sha = meta.lstrip(":").split()[:4]
        was, new = (None if m == "000000" else "%s %s" % (m, s) for m, s in ((was, old), (mode, sha)))
        out[path] = (False if path in passed else was, new)
    return out


def _memory():
    """What plasma keeps in its state folder: "left", {path: "mode sha" or None for a deletion} of what commands left on disk that
    HEAD does not hold yet, and "branch", the one REF was pushed to."""
    return lib.read_json(os.path.join(lib.STATE, LEFT), quiet=True)


def _remember(**new):
    lib.write_json(os.path.join(lib.STATE, LEFT), dict(_memory(), **new))


def _left(now, held):
    """What plasma left on disk, {path: "mode sha" or None for a deletion}, less each file that holds something else by now."""
    return {p: v for p, v in _memory().get("left", {}).items() if v == now.get(p, held.get(p)) != held.get(p)}


def state():
    """(the stack's paths that are not saved, those that differ from HEAD and wait in the pull request, what each path read holds,
    what HEAD holds). A path is saved when what it holds is what HEAD or REF holds; one that REF changes and that is back as HEAD has
    it is not, since merging the pull request would bring the change back. An ignored file is not looked at. A path ending in / is a
    folder that is its own git repository: nothing in it is ever saved."""
    listed = [e[3:] for e in _git("status", "--porcelain", "-z", "-uall", "--no-renames").split("\0") if e]
    paths, nested = [p for p in listed if not p.endswith("/")], [p for p in listed if p.endswith("/")]
    head, kept = _rev("HEAD"), _waiting() if _protected() else {}  # unprotected, REF only marks what is ours to push
    paths = sorted(set(paths) | set(kept))
    now = _read(head, paths, "--info-only")  # no object written: reading the state changes nothing in the repository
    held = _tree(head)
    changed = [p for p in paths if now.get(p) != held.get(p)]
    waits = [p for p in changed if p in kept and kept[p][1] == now.get(p)]
    back = [p for p, (was, _) in kept.items() if now.get(p) == held.get(p) == was]
    return sorted(set(changed) - set(waits) | set(back) | set(nested)), sorted(waits), now, held


def carried(rev):
    """For `plasma update`'s move of the stack to the commit `rev`: the files plasma left on disk that it may lay on top again, as
    the edit was made on what `rev` holds there (REF's content, which HEAD has not been past), or `rev` is where HEAD came from."""
    ref = _rev(REF)
    if not ref:
        return []
    now, held = state()[2:]
    left = _left(now, held)
    if not _try("merge-base", "--is-ancestor", rev, "HEAD").returncode:  # an update that goes back: they were there before it
        return list(left)
    passed, there, saved = _since(ref)[1], _tree(rev), _tree(ref)
    return [p for p in left if p not in passed and there.get(p) == saved.get(p)]


def _names(paths):
    paths = list(paths)
    return ", ".join(paths[:SHOWN]) + (" +%d more" % (len(paths) - SHOWN) if len(paths) > SHOWN else "")


def _key(path):
    """`path` as it is compared: inside the stack and written with `/`, or None."""
    path = os.path.abspath(path)
    full = os.path.join(os.path.realpath(os.path.dirname(path)), os.path.basename(path))
    root = os.path.realpath(lib.STACK)
    return os.path.normcase(os.path.relpath(full, root)).replace("\\", "/") if sysutil.is_inside(full, root) else None


def around(a, run):
    """run(), and then what it wrote into the stack is saved. Its exit code is run()'s whatever saving does, and nothing is saved
    after an exception (a sys.exit is an exit code)."""
    before, why = set(), None  # before: the files that hold somebody's work, neither HEAD's, REF's nor what a command left
    try:
        if is_repo():
            unsaved, _, now, held = state()
            left = _left(now, held)
            if left != _memory().get("left", {}) and lib.may_write()[0]:  # forgotten at once, or it would be matched again later
                _remember(left=left)
            before = {p for p in unsaved if now.get(p) != held.get(p) and left.get(p, False) != now.get(p)}
            # A staged change is somebody's too, even when the file itself went back to HEAD's content.
            staged = _git("status", "--porcelain", "-z", "-uno", "--no-renames").split("\0")
            before |= {e[3:] for e in staged if e and e[0] != " "}
    except Exception as e:
        why = e
    outer = os.environ.get("PLASMA_WRITE_LOG")
    fd, log = tempfile.mkstemp(prefix="plasma-writes-")
    os.close(fd)
    os.environ["PLASMA_WRITE_LOG"] = log
    os.environ[CHILD] = "1"
    finished = True
    try:
        return run()
    except SystemExit:
        raise
    except BaseException:
        finished = False
        raise
    finally:
        os.environ.pop(CHILD, None)
        os.environ.pop("PLASMA_WRITE_LOG", None)
        if outer is not None:
            os.environ["PLASMA_WRITE_LOG"] = outer
        with open(log, encoding="utf-8", errors="replace") as fh:
            lines = [l.partition(" ")[::2] for l in fh.read().splitlines()]
        os.remove(log)
        for what, path in lines:
            lib.record(what, path)
        if finished:
            _save(a, lines, before, why)


def _save(a, lines, before, why):
    """One line per outcome; never raises and never decides an exit code."""
    # A hand edit of a project file ends with `plasma sync --apply NAME`: that one file is saved even when it was not before.
    own = "config/projects/%s.claude.json" % a.project if a.cmd == "sync" else None
    if not lines and not own:
        return
    say = functools.partial(print, file=sys.stderr if getattr(a, "json", False) else sys.stdout)  # --json: stdout is the command's
    try:
        if not is_repo() or not lib.may_write()[0]:
            return
        if why:
            raise why
        if own and a.project not in lib.projects([]):
            own = None
        written = {_key(p) for what, p in lines if what in WROTE} - {None}
        with contextlib.ExitStack() as locked:  # one save at a time
            refusal = settled = None  # why nothing can be saved now: the files are then only remembered
            try:
                locked.enter_context(sysutil.lock(os.path.join(lib.STATE, "stack-save.lock"), LOCK_WAIT))
                branch, remote, upstream = _where()
                if _protected():  # settled first: it decides what counts as saved
                    remote = remote or "origin"
                    settled = _settle(branch, remote)
            except KeyboardInterrupt:  # the wait and the network are where one presses it
                refusal = "interrupted"
            except TimeoutError:
                refusal = "another plasma command is saving the stack"
            except Exception as e:  # whatever it is, the files are remembered first
                refusal = str(e)
            unsaved, _, now, held = state()
            left, mine, theirs = _left(now, held), [], []
            for path in unsaved:
                if path.endswith("/"):
                    continue
                wrote = os.path.normcase(path).replace("\\", "/") in written
                # A folder that became a file, or the other way round, takes what was under the old name with it.
                if path != own and any(b == path or b.startswith(path + "/") or path.startswith(b + "/") for b in before):
                    if wrote:
                        theirs.append(path)
                # The last two: what an earlier save could not do, and what was undone while its pull request was open.
                elif wrote or path == own or left.get(path, False) == now.get(path) or now.get(path) == held.get(path):
                    mine.append(path)
            # Remembered before it is saved, so a save that does not happen leaves it plasma's.
            left.update((p, now.get(p)) for p in mine if now.get(p) != held.get(p))
            _remember(left=left)
            if theirs:
                say("! not saved: %s held unsaved changes before this command, so it is yours to commit" % _names(theirs))
            if mine:
                if refusal:
                    raise Unsaved("%s: %s" % (_names(mine), refusal))
                if settled:
                    line = _pull_request(a.cmd, remote, settled, mine, say)
                else:
                    line = _commit(a.cmd, branch, remote, upstream, mine, say)
                if line:  # None: every file was refused, each in a line of its own
                    say(line, flush=True)
    except Unsaved as e:
        say("! not saved: %s" % e)
    except KeyboardInterrupt:  # the command had ended: its exit code stands
        say("! not saved: interrupted")
    except (Exception, SystemExit) as e:  # lib.projects() exits on a missing config/plasma.json
        say("! not saved: %s: %s" % (type(e).__name__, e))


def _gitleaks(room, names):
    """The command that starts gitleaks, in the order of githooks/gitleaks.sh: mise's pinned one, else the one on PATH."""
    mise, own = sysutil.which("mise"), sysutil.which("gitleaks")
    for command in ([mise, "x", GITLEAKS, "--", "gitleaks"] if mise else None, [own] if own else None):
        if command:
            with contextlib.suppress(Unsaved):
                if _run(command + ["version"], room).returncode == 0:
                    return command
    raise Unsaved("%s: no gitleaks (neither mise nor a gitleaks on PATH starts it), so no secret was looked for" % _names(names))


def _scan(paths, say):
    """What `paths` hold, written into the repository once, less each file that may hold a secret, which is named, never its value:
    what is committed is the objects looked at here."""
    frozen = _read(_rev("HEAD"), paths)
    shas = {p: v.split()[1] for p, v in frozen.items() if v and not v.startswith("160000")}
    if not shas:
        return frozen
    r = _try("cat-file", "--batch", data="".join(sha + "\n" for sha in shas.values()).encode())
    if r.returncode:
        raise Unsaved("git cat-file: %s" % _said(r))
    data, rest = {}, r.stdout
    for p in shas:  # each object as "sha type size", its bytes and a newline
        header, rest = rest.split(b"\n", 1)
        size = int(header.split()[2])
        data[p], rest = rest[:size], rest[size + 1:]
    present, refused, hits = list(data), {}, {}  # hits: {path: {its .gitleaksignore entry: the rule}}
    for p, blob in data.items():  # the registry's servers and a project's env: a secret written out, which gitleaks may not know
        if p != REGISTRY and not (p.startswith("config/projects/") and p.endswith(".json")):
            continue
        try:
            doc = json.loads(blob.decode("utf-8"))
            servers = doc["servers"] if p == REGISTRY else {"": {"env": doc.get("env")}}
            found = [f for f in (stack_io.literal_secret(n, d) for n, d in servers.items() if isinstance(d, dict)) if f]
        except (ValueError, KeyError, TypeError, AttributeError):
            refused[p] = "cannot be read, so it was not looked at for secrets"
        else:
            if found:
                at = found[0] if p == REGISTRY else found[0].split(".", 2)[2]
                refused[p] = "holds a secret written out at %s; write it as ${VAR}" % at
    with tempfile.TemporaryDirectory(prefix="plasma-scan-", ignore_cleanup_errors=True) as room:
        files, report = os.path.join(room, "files"), os.path.join(room, "report.json")
        for p in present:
            copy = os.path.join(files, p)
            os.makedirs(os.path.dirname(copy), exist_ok=True)
            with open(copy, "wb") as fh:
                fh.write(data[p])
        listed = set()
        with contextlib.suppress(OSError):
            shutil.copyfile(os.path.join(lib.STACK, ".gitleaksignore"), os.path.join(room, ".gitleaksignore"))  # outside what is scanned
            with open(os.path.join(room, ".gitleaksignore"), encoding="utf-8", errors="replace") as fh:
                listed = {line.strip() for line in fh}
        rules = os.path.join(room, "rules.toml")
        with open(rules, "wb") as fh:
            fh.write(b"[extend]\nuseDefault = true\n")
        gitleaks = _gitleaks(room, present)
        flags = ["--redact", "--no-banner", "--no-color", "--ignore-gitleaks-allow", "--config", rules,
                 "--report-format", "json", "--report-path", report]

        def looked(args, cwd, text=b""):
            r = _run(gitleaks + args + flags, cwd, text)
            try:
                with open(report, encoding="utf-8") as fh:
                    findings = json.load(fh)
                os.remove(report)
            except (OSError, ValueError):
                findings = None
            if findings is None or r.returncode and not findings:
                raise Unsaved("%s: gitleaks did not finish, so no secret was looked for" % _names(present))
            return findings

        for found in looked(["dir", ".", "--gitleaks-ignore-path", room], files):
            name = found["File"].replace("\\", "/")
            hits.setdefault(name, {})["%s:%s:%d" % (name, found["RuleID"], found["StartLine"])] = found["RuleID"]
        # `dir` passes some files over by their name (a lockfile): their text once more, as githooks/gitleaks.sh does, with a blank
        # line after each line so gitleaks cuts no token, and blanks in front so it takes no text for a binary file. Its entries of
        # .gitleaksignore do not reach this pass, so a finding is dropped here when `file:rule:line` is one of them, whole.
        text, starts = b" " * 36870, []
        for p in present:
            starts.append((text.count(b"\n"), p))
            text += data[p].replace(b"\0", b"").replace(b"\n", b"\n\n") + b"\n\n"
        for found in looked(["stdin"], room, text):
            line = found["StartLine"] - 1
            start, name = [s for s in starts if s[0] <= line][-1]
            entry = "%s:%s:%d" % (name, found["RuleID"], (line - start) // 2 + 1)
            if entry not in listed:
                hits.setdefault(name, {})[entry] = found["RuleID"]
    for name, found in hits.items():
        refused.setdefault(name, "holds a secret (gitleaks rule %s); if it is none, add to .gitleaksignore: %s"
                           % (", ".join(sorted(set(found.values()))), ", ".join(sorted(found))))
    for p in sorted(refused):
        del frozen[p]
        say("! not saved: %s %s" % (p, refused[p]))
    return frozen


def _commit_of(parent, frozen, message):
    """A commit of `frozen` on `parent`, made of the objects already written: no file is read, no hook runs, no index or branch moves."""
    with _index(parent) as env:
        _stage(frozen, **env)
        tree = _git("write-tree", **env).strip()
    return _git("commit-tree", tree, *(["-p", parent] if parent else []), "-m", message).strip()


def _where():
    """(branch, remote, the branch it follows) of the stack, when it stands where a commit can be made."""
    r = _try("symbolic-ref", "-q", "--short", "HEAD")
    if r.returncode:
        raise Unsaved("the stack is on a detached HEAD")
    branch = os.fsdecode(r.stdout).strip()
    gitdir = _git("rev-parse", "--absolute-git-dir").strip()
    if any(os.path.exists(os.path.join(gitdir, n)) for n in ("MERGE_HEAD", "CHERRY_PICK_HEAD", "REVERT_HEAD", "rebase-merge", "rebase-apply")):
        raise Unsaved("a merge or a rebase is in progress in the stack")
    remote, theirs = (os.fsdecode(_try("config", "branch.%s.%s" % (branch, k)).stdout).strip() for k in ("remote", "merge"))
    return branch, remote, theirs


def _settle(branch, remote):
    """A protected stack, before what is unsaved is read: REF stays only while its pull request is open and the branch on the remote is
    where plasma left it. Returns (gh, the remote's default branch, that pull request or None)."""
    ref, name, opened = _rev(REF), _memory().get("branch"), None
    listed = _git("ls-remote", "--symref", remote, "HEAD", "refs/heads/%s" % (name or "plasma-saved"))  # one call for both answers
    m = re.search(r"^ref: refs/heads/(\S+)\tHEAD$", listed, re.M)
    if not m:
        raise Unsaved("cannot tell the default branch of %s" % remote)
    default = m[1]
    if branch != default:
        raise Unsaved("the stack is on %s, not on its default branch %s" % (branch, default))
    upstream = _rev("@{u}") or _rev("refs/remotes/%s/%s" % (remote, default))
    if not upstream or _git("rev-list", upstream + "..HEAD"):
        raise Unsaved("the stack has commits its upstream lacks, and a pull request from it would publish them: push or drop them first")
    gh = sysutil.which("gh")
    if not gh:  # nothing is pushed without a pull request to show for it
        raise Unsaved("gh is not on PATH, and a protected stack is saved by a pull request")
    # Asked before the first push too: a gh that cannot answer (logged out, no GitHub remote) would leave a branch behind each time.
    r = _run([gh, "pr", "list", "--head", name or "plasma-saved", "--state", "all", "--json", "url,state,mergeCommit"], lib.STACK)
    if r.returncode:
        raise Unsaved("gh said %s" % _said(r))
    if ref and name:
        prs = json.loads(r.stdout or b"[]")
        there = "%s\trefs/heads/%s" % (ref, name) in listed.splitlines()
        opened = next((p["url"] for p in prs if p["state"] == "OPEN"), None)
        # A new branch beside it would forget what it holds: an undo would be lost when it is merged.
        if opened and not there:
            if "\trefs/heads/%s\n" % name in listed:
                raise Unsaved(MOVED)
            opened = None  # the branch is gone
        # Built on a HEAD that lacks them, the next pull request could silently undo what the merged one changed.
        if not opened and any(p["state"] == "MERGED" and _try("merge-base", "--is-ancestor", p["mergeCommit"]["oid"], "HEAD").returncode
                              for p in prs):
            raise Unsaved(MERGED)
    if ref and not opened:  # merged and pulled, closed, or the branch is not where plasma left it: as if there had been none
        _git("update-ref", "-d", REF)
    return gh, default, opened


def _commit(cmd, branch, remote, theirs, paths, say):
    """Saves `paths` on the unprotected stack's branch; the line that says so."""
    frozen, head, upstream = _scan(paths, say), _rev("HEAD"), _rev("@{u}")
    if not frozen:
        return None
    message = "plasma %s: %s" % (cmd, _names(frozen))
    # Every commit the upstream lacks is plasma's: there is none, or HEAD is the one it last left in REF for this reason.
    ours = upstream and (not _git("rev-list", upstream + "..HEAD") or head == _rev(REF))
    commit = _commit_of(head, frozen, message)
    was = _listed()
    try:
        # The index first: a git that holds it stops the save before anything moves. Only these go in; what somebody staged stays.
        _stage(frozen)
        # The branch moves only from the commit this one is built on, so a commit made meanwhile is never taken back.
        r = _try("update-ref", "-m", message, "HEAD", commit, head or "")
        if r.returncode:
            raise Unsaved("%s: %s" % (_names(frozen), "the stack got a commit while it was being saved" if _rev("HEAD") != head else _said(r)))
    except BaseException:  # Ctrl+C too
        if _rev("HEAD") != commit:
            _stage({p: was.get(p) for p in frozen})
        raise
    if ours:
        _git("update-ref", REF, commit)
    done ="saved  %s (committed" % _names(frozen)
    if not upstream:
        return done + ", not pushed: the branch has no upstream)"
    if not ours:
        return done + ", not pushed: the branch had local commits before)"
    try:
        r = _try("push", "-q", remote, "%s:%s" % (commit, theirs))
    except KeyboardInterrupt:  # the commit is made, and the next save pushes it
        return done + ", not pushed: interrupted)"
    return done + (", not pushed: %s)" % _said(r) if r.returncode else " and pushed)")


def _pull_request(cmd, remote, settled, paths, say):
    """The protected stack: a commit on a branch of its own and a pull request for it, with the checkout left as it is. The parent is
    the local HEAD, never the upstream's newest, which the files on disk are not based on: committing them on it would silently
    undo what it changed. While the pull request is open the parent is its last commit (REF). No push is forced."""
    gh, default, opened = settled
    parent = _rev(REF) if opened else _rev("HEAD")
    if opened:  # on that commit, a change HEAD has made to a path since would be undone, or an undo of it lost in the merge
        passed = _since(parent)[1]
        behind = [p for p in paths if p in passed]
        if behind:
            say("! not saved: %s: merge the open pull request and run `plasma update` first" % _names(behind))
            paths = [p for p in paths if p not in passed]
    frozen = _scan(paths, say)
    if not frozen:
        return None
    commit = _commit_of(parent, frozen, "plasma %s: %s" % (cmd, _names(frozen)))
    name = _memory()["branch"] if opened else "plasma-saved/" + commit[:8]
    r = _try("push", "-q", remote, "%s:refs/heads/%s" % (commit, name))
    if r.returncode:
        raise Unsaved("%s: push failed: %s" % (_names(frozen), _said(r)))
    if not opened:
        r = _run([gh, "pr", "create", "--base", default, "--head", name, "--title", "plasma: saved changes of the stack",
                  "--body", "Written by plasma commands on one machine. Merge it to keep them."], lib.STACK)
        if r.returncode:
            raise Unsaved("%s: pushed to branch %s, but no pull request: gh said %s" % (_names(frozen), name, _said(r)))
        opened = os.fsdecode(r.stdout).strip().splitlines()[-1]
    _git("update-ref", REF, commit)  # only now is it waiting somewhere the person can merge it
    _remember(branch=name)
    return "saved  %s in pull request %s (merge it)" % (_names(frozen), opened)


def row():
    """The doctor row `stack saved`, offline."""
    name = "stack saved"
    if not is_repo():
        return lib.Result("SKIP", name, lib.NOT_ARMED + "%s is no git repository, so no file was looked at" % lib.short(lib.STACK))
    if os.environ.get(CHILD):  # the doctor of `plasma init` or `plasma update`: their files are saved when they end
        return lib.Result("SKIP", name, lib.NOT_ARMED + "the command that runs this doctor saves the stack when it ends")
    files = len([p for p in _git("ls-files", "-z", "--cached", "--others", "--exclude-standard").split("\0") if p])
    unsaved, waiting = state()[:2]
    if unsaved:
        own = " (a folder ending in / is its own git repository)" if any(p.endswith("/") for p in unsaved) else ""
        return lib.Result("WARN", name, "not saved: %s%s -- plasma sync --apply NAME saves a project file, git the rest" % (_names(unsaved), own))
    if not files:
        return lib.Result("SKIP", name, lib.NOT_ARMED + "the stack holds no file")
    return lib.Result("PASS", name, "looked at %d file(s), each is saved%s" % (
        files, ", %d waiting in the pull request" % len(waiting) if waiting else ""))
