"""plasma update: move the entries of config/toolchain.json that follow upstream (.apex/durable/toolchain-design.md sections 4, 5).

Every entry is pinned to an exact version; `track` says whether this command may move it (`latest`, the default) or
leaves it (`frozen`, the why says why). What "latest" means depends on the entry:

  tool          `mise latest NAME`, asked from HOME (a project's mise.toml must not answer)
  http: tool    the archive of a repository at a commit (an online skill's source): the newest commit of the
                repository (`git ls-remote REPO HEAD`), its archive downloaded for the new sha256 and read for
                the path of every skill that names it, so a skill that moved upstream is held, not broken
  pip library   the newest release on PyPI, only when it has a wheel for the python minor the manifest pins
                (a library that would not install leaves a new python with none: .apex/durable/toolchain-design.md section 5)

A version has to be out `minimum_release_age_days` (toolchain.release_age) before an entry moves to it; a younger one is held and
its row says until when. For a tool mise says what is old enough (MISE_MINIMUM_RELEASE_AGE), so it may move to a version in between;
a library waits by its upload time and an archive by the time of its commit, and neither takes an older one meanwhile. The engine
and the plugins do not wait.

Plain `plasma update` in a terminal (`--apply` and `--all --apply` say the same, terminal or not) moves everything, writes the setup and checks
it, and goes back when the new version is worse (`everything`). NAME alone, `--all` alone, `--dry-run` and the plain command without a terminal
look, print one line per entry and write nothing. `NAME --apply` moves that
entry, plugin (`plasma plugin update NAME` is the same) or `plasma`, the engine, and writes no setup. For entries it writes config/toolchain.json and then
runs what makes the machine match it, stopping at the first step that fails and saying what to run from there:
`plasma toolchain --fix`, the install of each changed pip library and of each that is older than its pin (--fix never upgrades one that is
present; a newer one is never taken back), `plasma skills --apply` when an archive changed, `plasma lock --apply`. With nothing to move or
install, that last step still runs when the lock that is there says something else than the machine.
The pip libraries pin Linux wheels, so off Linux they are a SKIP. The swaps and the pin moves run on every OS.

`plasma update --check [--md]` asks upstream nothing: it prints the pins of the manifest and the lock as they are, for release
notes (lockfile.cmd_versions; it was `plasma versions`).
"""
import argparse
import concurrent.futures
import contextlib
import datetime
import hashlib
import http.client
import io
import json
import os
import platform
import re
import shutil
import sys
import tarfile
import urllib.parse
import urllib.request

from plasma import lib, lockfile, plugins, skillpins, swap, sysutil, toolchain

LATEST_TIMEOUT, FETCH_TIMEOUT, MAX_BYTES, WORKERS = 120, 60, 256 * 1024 * 1024, 6
VERSION = re.compile(r"^[0-9A-Za-z][0-9A-Za-z._+-]*$")
SHA = re.compile(r"^([0-9a-f]{40})\s+HEAD$", re.M)
ARCHIVE_URL = re.compile(r"^(https://github\.com/[^/]+/[^/]+)/archive/\{\{ version \}\}\.tar\.gz$")
PYPI = "https://pypi.org/pypi/%s/json"
NEWER = "held: pin %s is newer than upstream's latest %s"  # never a downgrade; an archive's commit has no order, so it has none of this
ENGINE = "plasma"  # plugin zero: the engine answers to this name beside the plugins
PINS, LOCK = "config/toolchain.json", "config/plasma.lock.json"  # the two files of the stack that this command writes itself
CHECK = (("skills", "--apply"), ("sync", "--apply", "--all"), ("doctor",))  # what writes the setup and looks at it
ROW = re.compile(r"^(PASS|WARN|SKIP|FAIL)  (.{22}).*", re.M)  # a line of lib.report, whose name column is 22 wide
APART = ("toolchain", "pr guard", "plugin node")  # rows that do not judge a new version: the tools move on their own, GitHub answers for the next,
# and a plugin that waits for its Node has kept the version it had


class Row:
    """One entry's answer. status: "update" (latest differs; `note` names a newer one that is still too young), "same", "skip" (not
    asked, or held: `note` says why) or "error" (asked and could not be answered)."""

    def __init__(self, label, section, entry, status, latest=None, note="", checksum=None):
        self.label, self.section, self.entry = label, section, entry
        self.status, self.latest, self.note, self.checksum = status, latest, note, checksum


def fetch(url):
    """The bytes at an https URL. The one place this module reaches the network besides mise and git."""
    req = urllib.request.Request(url, headers={"User-Agent": "plasma-update"})
    try:
        with urllib.request.urlopen(req, timeout=FETCH_TIMEOUT) as r:
            data = r.read(MAX_BYTES + 1)
    except http.client.HTTPException as ex:  # a dropped download (IncompleteRead) is no OSError, which the callers expect
        raise OSError("%s was cut off (%s)" % (url, type(ex).__name__)) from ex
    if len(data) > MAX_BYTES:
        raise ValueError("%s is larger than %d MB" % (url, MAX_BYTES // 2**20))
    return data


def valid_version(v):
    """Whether `v` can be an exact pin in config/toolchain.json: a string of version characters that is not `latest`
    (the manifest refuses that one, and an answer that fails here is an error row, never a line that is written)."""
    return isinstance(v, str) and bool(VERSION.fullmatch(v)) and v.lower() != "latest"


def short(version):
    """A 40-character commit is shown as 12."""
    return version[:12] if re.fullmatch(r"[0-9a-f]{40}", version) else version


def wheel_ok(filename, minor, arch=None):
    """Whether the wheel `filename` installs on CPython 3.<minor> on this machine: a python tag of py3 or an older
    py3N with no ABI, or cp3<minor> (its own ABI, abi3 or none), or an older cp3N built for abi3; and a platform of
    `any` or a manylinux/linux build for this CPU. Nothing else (musllinux, a free-threaded cp315t, another CPU)."""
    parts = filename[:-len(".whl")].split("-") if filename.endswith(".whl") else []
    if len(parts) < 5:
        return False
    pys, abis, plats = (p.split(".") for p in parts[-3:])
    arch = arch or platform.machine()
    plat_ok = "any" in plats or any(p.startswith(("manylinux", "linux")) and arch in p for p in plats)
    for py in pys:
        m = re.fullmatch(r"(py|cp)3(\d*)", py)
        if not m:
            continue
        n = int(m.group(2)) if m.group(2) else None
        if m.group(1) == "py" and "none" in abis and (n is None or n <= minor):
            return plat_ok
        if m.group(1) == "cp" and n is not None and ((n == minor and set(abis) & {"cp3%d" % n, "abi3", "none"}) or (n < minor and "abi3" in abis)):
            return plat_ok
    return False


def requires_python_ok(spec, target):
    """Whether CPython `target`, (3, minor, micro), satisfies a PEP 440 `requires_python` specifier. No specifier is
    satisfied; one this cannot read is not (a release that would not install is held, never written)."""
    if not spec or not isinstance(spec, str):
        return True
    for raw in spec.split(","):
        clause = raw.strip()
        if not clause:
            continue
        m = re.fullmatch(r"(===|==|!=|<=|>=|~=|<|>)\s*(\d+(?:\.\d+)*)(\.\*)?", clause)
        if not m:
            return False
        op, ver_s, star = m.groups()
        ver = tuple(int(p) for p in ver_s.split("."))
        n = max(len(target), len(ver))
        tp, vp = target + (0,) * (n - len(target)), ver + (0,) * (n - len(ver))
        if op == "~=":
            if star or len(ver) < 2 or tp < vp or target[:len(ver) - 1] != ver[:-1]:
                return False
        elif op in ("==", "==="):
            if (target[:len(ver)] != ver) if star else (tp != vp):
                return False
        elif op == "!=":
            if (target[:len(ver)] == ver) if star else (tp == vp):
                return False
        elif (op == ">=" and tp < vp) or (op == "<=" and tp > vp) or (op == ">" and tp <= vp) or (op == "<" and tp >= vp):
            return False
    return True


POST_WORDS = {"post", "rev", "r"}


def vkey(version):
    """A sortable key: the numbers of a version as numbers, its words (rc, a, beta) as text below every number, so a
    pre-release is older than its release; zeros that end a run of numbers do not count (1.0 is 1.0.0, and 1.0.0-rc.1
    is below 1.0). A post-release word (post, rev, r) comes after the end of its release and before the next number
    (2.0.0 < 2.0.0.post1 < 2.0.1)."""
    out = []
    for t in re.findall(r"\d+|[A-Za-z]+", version):
        if not t.isdigit():
            while out and out[-1] == (1, 0):
                out.pop()
            if t.lower() in POST_WORDS:
                out.append((1, 0))
        out.append((1, int(t)) if t.isdigit() else (0, t.lower()))
    while out and out[-1] == (1, 0):
        out.pop()
    return out + [(1, 0)]


def older(a, b):
    """Whether version `a` is older than version `b`."""
    return vkey(a) < vkey(b)


def iso_time(text):
    """An ISO 8601 time as an aware datetime, UTC when it names no zone; None when it is none."""
    try:
        t = datetime.datetime.fromisoformat(text)
    except (TypeError, ValueError):
        return None
    return t if t.tzinfo else t.replace(tzinfo=datetime.timezone.utc)


def too_young(released, days, now):
    """Whether what came out at `released` is not yet `days` times 24 hours old. A version without a date does not wait."""
    return bool(days and released and now - released < datetime.timedelta(days=days))


def waiting(latest, released, days, said="%s was released"):
    """The words of a row for a version that is too young: its release day (or what else `said` names) and the day it may come, in UTC."""
    try:
        if released:
            released = released.astimezone(datetime.timezone.utc)
            return "%s %s, may come %s" % (said % short(latest), released.date(), (released + datetime.timedelta(days=days)).date())
    except OverflowError:  # whoever publishes sets the date, and the calendar ends at 9999-12-31
        pass
    return "%s is younger than %d day(s), and its release day is not known" % (short(latest), days)


def held(label, section, entry, latest, released, days, said="%s was released"):
    return Row(label, section, entry, "skip", note="held at %s: %s" % (short(entry["version"]), waiting(latest, released, days, said)))


def ask_mise(args, age):
    """toolchain.tool_run of `mise ARGS` from HOME, seeing only releases that are `age` old."""
    return toolchain.tool_run(["mise"] + args, LATEST_TIMEOUT, cwd=lib.HOME, env=dict(os.environ, MISE_MINIMUM_RELEASE_AGE=age))


def mise_latest(name, age):
    """(what `mise latest NAME` printed, None), or (None, why that is no answer). With a waiting time it prints nothing when no
    release is that old."""
    code, out, err = ask_mise(["latest", name], age)
    got = out.strip()
    if code == 0 and (valid_version(got) or not got and age != "0"):
        return got, None
    return None, "`mise latest %s` %s" % (name, "failed (exit %s): %s" % (code, err) if code != 0 else "printed %r, not a version" % got[:60])


def mise_released(name, version):
    """When `version` of the tool `name` came out, by mise's own list; None when it does not say. The name of the newest version is
    `mise latest`'s to give: the last line of this list can be a pre-release."""
    out = ask_mise(["ls-remote", name, "--json"], "0")[1]
    try:
        return next((iso_time(v.get("created_at")) for v in json.loads(out) if v["version"] == version), None)
    except (ValueError, KeyError, TypeError, AttributeError):
        return None


def resolve_tool(e, days):
    name = e["name"]
    if not shutil.which("mise"):
        return Row(name, "tools", e, "error", note=lib.NOT_ARMED + "mise is not on PATH -- install it (https://mise.jdx.dev)")
    if "checksum" in (e.get("options") or {}):
        return Row(name, "tools", e, "skip", note="has a checksum option that plasma update cannot recompute for a mise tool")
    latest, why = mise_latest(name, "0")
    if why:
        return Row(name, "tools", e, "error", note=why)
    if older(latest, e["version"]):
        return Row(name, "tools", e, "skip", note=NEWER % (e["version"], latest))
    if latest == e["version"] or not days:
        return Row(name, "tools", e, "same" if latest == e["version"] else "update", latest)
    old_enough, why = mise_latest(name, "%dd" % days)
    if why:
        return Row(name, "tools", e, "error", note=why)
    if old_enough == latest:
        return Row(name, "tools", e, "update", latest)
    released = mise_released(name, latest)
    # old enough may be another release line, above what upstream calls latest
    if old_enough and older(e["version"], old_enough) and older(old_enough, latest):
        return Row(name, "tools", e, "update", old_enough, note=waiting(latest, released, days))
    return held(name, "tools", e, latest, released, days)


def resolve_archive(e, skills, days, now):
    """An `http:` tool: the newest commit of its repository, the archive's new checksum, and the paths of `skills`
    (the skills entries that name this tool) inside it."""
    name, opts = e["name"], e.get("options") or {}
    m = ARCHIVE_URL.match(opts.get("url", ""))
    if not m:
        return Row(name, "tools", e, "skip", note="its url is not a GitHub archive of {{ version }}, so its newest commit cannot be found")
    code, out, err = toolchain.tool_run(["git", "ls-remote", m.group(1), "HEAD"], LATEST_TIMEOUT, env=lib.git_env(GIT_TERMINAL_PROMPT="0"))
    found = SHA.search(out)
    if code != 0 or not found:
        return Row(name, "tools", e, "error", note="`git ls-remote %s HEAD` %s" % (m.group(1), "failed (exit %s): %s" % (code, err) if code != 0
                                                                                 else "printed no commit"))
    sha = found.group(1)
    if sha == e["version"]:
        return Row(name, "tools", e, "same", sha)
    url = opts["url"].replace("{{ version }}", sha)
    try:
        data = fetch(url)
        with tarfile.open(fileobj=io.BytesIO(data), mode="r:gz") as tar:
            infos = tar.getmembers()
        # every file of a GitHub archive has the time of its commit
        committed = datetime.datetime.fromtimestamp(max((i.mtime for i in infos), default=0), datetime.timezone.utc)
    except (OSError, EOFError, OverflowError, ValueError, tarfile.TarError) as ex:  # EOFError: a gzip stream that ends early
        return Row(name, "tools", e, "error", note="%s could not be downloaded and read (%s: %s)" % (url, type(ex).__name__, ex))
    members = [i.name for i in infos]
    top = members[0].split("/")[0] if members else ""
    missing = []
    for s in skills:
        for rel in (s["path"].strip("/"), s.get("license_file")):
            if rel is not None:
                prefix = "%s/%s" % (top, rel) if rel else top
                if not any(n == prefix or n.startswith(prefix + "/") for n in members):
                    missing.append("%s (%s)" % (rel or "the whole repository", s["name"]))
    if missing:
        return Row(name, "tools", e, "skip", note="held at %s: %s no longer in commit %s -- a skill moved upstream" % (
            short(e["version"]), ", ".join(missing), short(sha)))
    if too_young(committed, days, now):
        return held(name, "tools", e, sha, committed, days)
    return Row(name, "tools", e, "update", sha, checksum="sha256:" + hashlib.sha256(data).hexdigest())


def resolve_pip(e, target, days, now):
    """`target` is (3, minor, micro) of the python the libraries must install on. A release counts only with a wheel
    built for that minor (by its filename) whose `requires_python` (the file's, else the release's) the python meets."""
    label, minor = "pip:" + e["name"], target[1]
    try:
        doc = json.loads(fetch(PYPI % urllib.parse.quote(e["name"])))
        latest = doc["info"]["version"]
        release_req = doc["info"].get("requires_python")
        wheels = [(f["filename"], f.get("requires_python") or release_req, f.get("upload_time_iso_8601"))
                  for f in doc.get("urls", []) if f.get("packagetype") == "bdist_wheel" and not f.get("yanked")]
        uploads = [f.get("upload_time_iso_8601") for f in doc.get("urls", [])]  # every file: the first one is the release's day
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as ex:
        return Row(label, "pip", e, "error", note="PyPI answered no release for %s (%s: %s)" % (e["name"], type(ex).__name__, ex))
    if not valid_version(latest):
        return Row(label, "pip", e, "error", note="PyPI answered %r for %s, not a version" % (latest, e["name"]))
    if latest == e["version"]:
        return Row(label, "pip", e, "same", latest)
    if older(latest, e["version"]):
        return Row(label, "pip", e, "skip", note=NEWER % (e["version"], latest))
    fit = [(req, uploaded) for w, req, uploaded in wheels if wheel_ok(w, minor)]
    if not fit:
        return Row(label, "pip", e, "skip", note="held at %s: %s has no wheel for python 3.%d on %s (%d wheel(s))" % (
            e["version"], latest, minor, platform.machine(), len(wheels)))
    if not any(requires_python_ok(req, target) for req, _ in fit):
        return Row(label, "pip", e, "skip", note="held at %s: %s requires python %s, and this is %s" % (
            e["version"], latest, " or ".join(sorted({str(req) for req, _ in fit})), ".".join(map(str, target))))
    # the newest of them: PyPI takes a new file for an old release, and that file is as young as a new release
    released = max(filter(None, (iso_time(uploaded) for _, uploaded in fit)), default=None)
    if too_young(released, days, now):
        added = min(filter(None, map(iso_time, uploads))).date() < released.date()
        return held(label, "pip", e, latest, released, days, "a file of %s was uploaded" if added else "%s was released")
    return Row(label, "pip", e, "update", latest)


def python_version(rows, doc):
    """(3, minor, micro) that the libraries must install on: the python the manifest will pin after this run, else the
    interpreter that is running."""
    new = next((r.latest for r in rows if r.label == "python" and r.status == "update"), None)
    pin = new or next((e["version"] for e in doc["tools"] if e["name"] == "python"), None)
    m = re.match(r"3\.(\d+)(?:\.(\d+))?", pin or "")
    return (3, int(m.group(1)), int(m.group(2) or 0)) if m else tuple(sys.version_info[:3])


def pmap(fn, items):
    with concurrent.futures.ThreadPoolExecutor(max_workers=WORKERS) as pool:
        return list(pool.map(fn, items))


def select(doc, names):
    """([(label, section, entry)] in the manifest's order, the names that match no entry). A pip library answers to
    `pip:NAME`, or to NAME when no tool has that name."""
    every = [(e["name"], "tools", e) for e in doc["tools"] if not e.get("plugin")] + [("pip:" + e["name"], "pip", e) for e in doc["pip"]]
    if not names:
        return every, []
    tool_names = {e["name"] for e in doc["tools"]}
    keys = lambda label, sec: {label} | ({label[len("pip:"):]} - tool_names if sec == "pip" else set())  # noqa: E731
    chosen = [x for x in every if keys(x[0], x[1]) & set(names)]
    known = set().union(*(keys(l, s) for l, s, _ in every))
    return chosen, sorted(set(names) - known)


def resolve(doc, skills, chosen, days, now):
    """One Row per chosen entry: frozen, or switched off by a `when`, is a skip that says why; the rest are asked,
    tools and archives first (the python they resolve to decides which wheels a library needs), then libraries. A version that
    is not `days` old at the aware datetime `now` is held."""
    rows, ask = {}, []
    for label, sec, e in chosen:
        if e.get("track", "latest") == "frozen":
            rows[label] = Row(label, sec, e, "skip", note="frozen: " + e["why"])
        elif sec == "tools" and not toolchain.wanted(e)[0]:
            rows[label] = Row(label, sec, e, "skip", note=toolchain.wanted(e)[1])
        elif sec == "pip" and not sysutil.LINUX:
            rows[label] = Row(label, sec, e, "skip", note=lib.NOT_ARMED + "the pinned libraries ship Linux wheels only, not looked at on %s" % sys.platform)
        else:
            ask.append((label, sec, e))
    by_source = {}
    for s in skills:
        by_source.setdefault(s["source"], []).append(s)
    first = [x for x in ask if x[1] == "tools"]
    for (label, _, _), row in zip(first, pmap(lambda x: resolve_archive(x[2], by_source.get(x[0], []), days, now)
                                              if x[0].startswith("http:") else resolve_tool(x[2], days), first)):
        rows[label] = row
    target = python_version(list(rows.values()), doc)
    second = [x for x in ask if x[1] == "pip"]
    for (label, _, _), row in zip(second, pmap(lambda x: resolve_pip(x[2], target, days, now), second)):
        rows[label] = row
    return [rows[label] for label, _, _ in chosen]


def show(rows):
    width = max([len(r.label) for r in rows] + [0]) + 2
    for r in rows:
        if r.status in ("update", "same"):
            print("%-*s%s -> %s  %s%s" % (width, r.label, short(r.entry["version"]), short(r.latest), r.entry.get("track", "latest"),
                                         "  (up to date)" if r.status == "same" else "  (%s)" % r.note if r.note else ""))
        elif r.status == "skip":
            print("%-*sskipped, %s" % (width, r.label, r.note))
        else:
            print("! %-*s%s" % (width - 2, r.label, r.note))


def write_manifest(rows):
    """config/toolchain.json with the new version of each updated entry (and the new checksum of an archive), the rest
    of the file as it was."""
    with open(toolchain.MANIFEST, encoding="utf-8") as fh:
        doc = json.load(fh)
    for r in rows:
        entry = next(e for e in doc[r.section] if e["name"] == r.entry["name"])
        entry["version"] = r.latest
        if r.checksum:
            entry["options"]["checksum"] = r.checksum
    lib.write_text(toolchain.MANIFEST, json.dumps(doc, indent=2, ensure_ascii=False) + "\n")


def behind(entries):
    """([(name, pin)], why not): the pip `entries` that are installed older than their pin, which is what an update that stopped, or a pin that
    came with the stack, leaves: `plasma toolchain --fix` lets a library that is present be. A newer one is never taken back."""
    if not entries or not sysutil.LINUX:
        return [], None
    have, why = toolchain.pip_state(toolchain.python_exe())
    return [(e["name"], e["version"]) for e in entries if older(have.get(toolchain.pip_name(e["name"]), e["version"]), e["version"])], why


@contextlib.contextmanager
def lacked():
    """toolchain.LACKED names, while an update runs, what is installed in no version before it moves anything, for it and the programs it
    starts (toolchain.stops). The list of an outer update stays: a pin that came with the stack was not absent before it. Yields whether
    this one is the outer update, which names them at its end (say_lacked)."""
    outer = not os.environ.get(toolchain.LACKED)
    if outer:
        os.environ[toolchain.LACKED] = json.dumps(sorted(toolchain.absent(toolchain.check()[0])))
    try:
        yield outer
    finally:
        if outer:
            del os.environ[toolchain.LACKED]


def say_lacked():
    before = set(json.loads(os.environ[toolchain.LACKED]))
    still = sorted(before & toolchain.absent(toolchain.check()[0])) if before else []
    if still:
        print("not installed before this update, and still not, so nothing stopped for them: %s" % ", ".join(still))


def step_toolchain():
    return toolchain.cmd(argparse.Namespace(fix=True))


def step_pips(pips):
    """Install each of `pips` at its pin (`plasma toolchain --fix` leaves a library that is present at
    another version alone), then check the manifest again: the verdict is the check, and a library that is
    still at its old version is a failure the check only calls a WARN. Both run in the python3 that mise names
    from HOME, on Windows in the one plasma runs in (toolchain.python_exe)."""
    ran = toolchain.install({"tools": [], "pip": pips})
    results, _, where = toolchain.check()
    print(where)
    lib.report(results)
    failed = toolchain.stops(results)
    stuck = [r for r in results if r.name in ran and (r.name in failed or r.level not in ("PASS", "FAIL"))]
    for r in stuck:
        print("! %s: %s; %s" % (r.name, r.detail, ran[r.name]))
    return 1 if failed or stuck else 0


def step_skills():
    from plasma import cli  # cli imports this module
    return cli.cmd_skills(argparse.Namespace(apply=True))


def step_lock():
    return lockfile.cmd_lock(argparse.Namespace(apply=True))


def lock_behind():
    """Whether the lock that is there says something else than the machine, and can be written: a NOTICE.md with no pin fails every lock."""
    if not os.path.exists(lockfile.path()):
        return False
    doc, problems = lockfile.collect()
    return not problems and bool(lockfile.changes(lib.read_json(lockfile.path()), doc))


def follow(label, repo, found, apply, move):
    """The lines of a checkout that goes to the commit `found` (swap.newest) by `move(old, new)`; the exit code."""
    old, new, why = found
    if new and apply:
        why = move(old, new)
    if why:
        print("! %s: %s" % (label, why))
        return 1
    if not new:
        print("%s: up to date" % label)
    elif not apply:
        print("%s: %s -> %s, would move; pass --apply" % (label, old[:7], new[:7]))
    else:
        came = swap._git(repo, "log", "--format=%h %s", "%s..%s" % (old, new)).splitlines()
        print("%s: %s -> %s, %d commit(s)" % (label, old[:7], new[:7], len(came)))
        for l in came[:10]:
            print("  " + l)
    return 0


def engine_here():
    """Whether the engine, plugin zero, is the clone under ~/.plasma that an update moves; a line says so when it is the developer's own checkout."""
    inside = sysutil.is_inside(lib.ROOT, lib.MACHINE) and not sysutil.same(lib.ROOT, lib.MACHINE)
    if inside and os.path.exists(os.path.join(lib.ROOT, ".git")):
        return True
    print("engine: %s is not a git clone under ~/.plasma, left alone (update it with git where it lives; its scripts/maintenance/two_copies.py gives "
          "this machine a clean clone that this command moves)" % lib.short(lib.ROOT))
    return False


def engine_step(apply, found=None):
    return follow("engine", lib.ROOT, found or swap.newest(lib.ROOT, fetch=apply), apply, lambda old, new: swap.move(lib.ROOT, old, new, swap.guard_trial))


def by_hand(manifest):
    """What a person writes in config/toolchain.json: all of it but the version and the checksum of an entry this command may move."""
    doc = json.loads(manifest)
    for e in doc.get("tools", []) + doc.get("pip", []):
        if e.get("track", "latest") != "frozen":
            e["version"] = None
            if "checksum" in e.get("options", {}):
                e["options"]["checksum"] = None
    return doc


def only_ours(rel, base, data):
    """Whether `data` differs from the file `rel` of the commit `base` only in what this command writes there."""
    if rel == LOCK:
        return True
    try:
        return by_hand(data) == by_hand(swap._git(lib.STACK, "show", "%s:%s" % (base, rel)))
    except (swap.Refused, ValueError, TypeError, AttributeError):  # not in that commit, or not a manifest: a person's
        return False


def content(path):
    if os.path.isfile(path):
        with open(path, "rb") as fh:
            return fh.read()


def put_back(path, data):
    """`path` holds `data` again, with the mode it has, or is gone when that is None. Not by lib.write_text, which refuses while settings.json
    cannot be read."""
    path = os.path.realpath(path)
    if data is None and os.path.exists(path):
        swap._patient(os.unlink, path)
    elif data != content(path):
        os.makedirs(os.path.dirname(path), exist_ok=True)  # the move takes a folder it emptied with it
        tmp, there = "%s.tmp.%d" % (path, os.getpid()), os.path.exists(path)
        try:
            with open(lib._create(tmp, None if sysutil.WINDOWS and there and not sysutil.is_private(path) else 0o600), "wb") as fh:
                fh.write(data)
            if there:
                shutil.copymode(path, tmp)
            swap._patient(os.replace, tmp, path)
        finally:
            lib._remove(tmp)


def move_stack(old, new):
    """swap.move for the stack. Of the two files this command writes, one that holds no change of the person's takes the incoming version
    first, so it is not in the way; when the stack does not move after all, its content comes back. A file plasma left there, edited on
    what comes in (plasma/stacksave.py), is put aside the same way and laid on top again."""
    from . import stacksave  # only here: cli imports this module, and a call that saves nothing imports no stacksave
    aside, modes, why = {}, {}, "interrupted"  # modes: of the carried files, as the move may drop them
    try:
        changed = swap._git(lib.STACK, "diff", "--name-only", "--no-renames", "-z", old, new).split("\0")
        for rel in (PINS, LOCK):
            path = os.path.join(lib.STACK, rel)
            if rel in changed and os.path.isfile(path) and not os.path.islink(path) and only_ours(rel, old, content(path)):
                aside[rel] = content(path)
        for rel in stacksave.carried(new):
            path = os.path.join(lib.STACK, rel)
            if rel in changed and not os.path.islink(path) and not os.path.isdir(path):
                aside[rel] = content(path)
                modes[rel] = os.stat(path).st_mode & 0o777 if aside[rel] is not None else None
        if aside:
            swap._git(lib.STACK, "restore", "--worktree", "--source=" + new, "--", *aside, GIT_LITERAL_PATHSPECS="1")
        why = swap.move(lib.STACK, old, new)
    except (swap.Refused, stacksave.Unsaved) as e:
        why = str(e)
    finally:
        for rel, data in aside.items():
            if why or rel in modes:
                path = os.path.join(lib.STACK, rel)
                put_back(path, data)
                if modes.get(rel) is not None:
                    os.chmod(path, modes[rel])
    return why and '%s. To keep an edit of yours: `git -C "%s" commit -am "my changes"`, and run this again' % (why, lib.STACK)


def stack_found(fetch):
    """swap.newest of the stack, ~/stack; None, and a line that says so, when it is not a git repository."""
    if os.path.exists(os.path.join(lib.STACK, ".git")):
        return swap.newest(lib.STACK, fetch)
    print("stack: %s is not a git repository, so the stack is not tracked: nothing to pull" % lib.short(lib.STACK))


def stack_step(apply, found):
    """A second machine keeps up with the stack by it. One that cannot follow stays as it is and is no failure: the exit code is 0 always."""
    if found and follow("stack", lib.STACK, found, apply, move_stack) and found[0]:  # no commit read: no branch to give advice about
        git = '    git -C "%s" ' % lib.STACK
        try:
            ahead = swap._git(lib.STACK, "rev-list", "@{u}..HEAD")  # none: the branch can follow, and something else stopped it
        except swap.Refused:
            print("  a branch gets its upstream with:\n%spush -u origin HEAD" % git)
            return 0
        if ahead:
            print("  your commits go on top of the incoming ones with:\n%spull --rebase\n%spush" % (git, git))
            print("  when that stops at %s or %s and your commits changed only pins there, take the incoming version: the next update works them out again" % (PINS, LOCK))
    return 0


def plugin_names():
    """Every plugin of this machine: the pinned ones and the folders or links of plugins/."""
    try:
        folders = [n for n in os.listdir(os.path.join(lib.MACHINE, "plugins")) if plugins.NAME.match(n)]
    except FileNotFoundError:
        folders = []
    return sorted(set(plugins.pins()) | set(folders))


def plugin_part(names, apply):
    """The plugins and the engine of `names`: one line or more each. The exit code."""
    code = 0
    for n in names:
        got = (engine_step(apply) if engine_here() else 0) if n == ENGINE else plugins.move_pin(n, apply)
        code |= 1 if got == plugins.STAYS else got
    return code


def plugin_cmd(a):
    """plasma plugin update NAME [--apply]: the same implementation as `plasma update NAME`, for a plugin or the engine."""
    if a.target not in plugin_names() + [ENGINE]:
        print("! plasma plugin update %s: no plugin of that name (known: %s)" % (a.target, ", ".join([ENGINE] + plugin_names())))
        return 1
    return cmd(argparse.Namespace(names=[a.target], all=False, apply=a.apply, dry_run=False, check=False, md=False))


def add_command(entry, commit=""):
    """What pins the plugin of `entry` at `commit` (its repository's newest without one), and asks its running version nothing."""
    name = "" if entry["repo"].split("/")[1].lower() == entry["plugin"] else " --name " + entry["plugin"]
    key = "" if entry["key_var"] == plugins.DEFAULT_KEY else " --key-var " + entry["key_var"]
    return "`plasma plugin add %s%s%s%s`" % (entry["repo"], "@" + commit if commit else "", name, key)


def runs_open(again=False):
    """Whether an update has to stay away: a plugin says that a run is open in a project, or gave no answer. Each one is named, and the
    plugins that have no way to say it, unless this is asked `again`."""
    running, unanswered, not_asked = plugins.busy()
    pins = plugins.pins()
    for plugin, why in [] if again else not_asked:
        print("plugin %s: not asked whether a run is open (%s); look for its open work yourself" % (plugin, why))
    for project, plugin, line in running:
        print("! %s: a run of plugin %s is open: %s" % (project, plugin, line))
    for project, plugin, why in unanswered:
        if plugin is None:
            print("! %s: its plugins cannot be asked whether a run is open; repair %s" % (project, why))
        else:
            print("! %s: plugin %s did not answer whether a run is open: %s%s" % (
                project, plugin, why, "\n    %s installs its newest version" % add_command(pins[plugin]) if plugin in pins else ""))
    if running or unanswered:
        print("nothing was updated; run this again when %s" % ("no run is open" if running else "every plugin answers"))
    return bool(running or unanswered)


def child(*args, capture=False):
    """`plasma ARGS` of the version that is on disk now."""
    sys.stdout.flush()
    return lib.run([os.path.join("bin", "plasma"), *args], capture=capture, env=lib.git_env())


def check():
    """The version on disk writes the setup and looks at it: {name: its FAIL lines} for each command of CHECK and each row `doctor` printed."""
    seen = {}
    for args in CHECK:
        command, why = "plasma " + " ".join(args), None
        print("  " + command)
        r = child(*args, capture=True)
        if args[0] != "doctor":
            why = "failed (exit %s)" % r.returncode if r.returncode else None
        elif not re.search("^SUMMARY: ", r.stdout, re.M):
            why = "ended without its SUMMARY line"
        seen[command] = ["`%s` %s" % (command, why)] if why else []
        if why:
            print(r.stdout + r.stderr)
    for m in ROW.finditer(r.stdout):
        seen.setdefault(m[2].strip(), []).extend([m[0]] if m[1] == "FAIL" else [])
    return seen


def worse(before, now):
    """(the lines that say the version on disk is broken, the other new problems) of two `check`s."""
    broken, other = [], []
    for name, fails in now.items():
        known = before.get(name, [])
        if len(fails) > len(known) or fails and name == "plasma doctor":
            (broken if name in before and name not in APART else other).extend([l for l in fails if l not in known] or fails)
    return broken, other


class Kept:
    """What going back needs, taken once the old version has written the setup."""

    def __init__(self):
        self.settings = os.path.join(lib.HOME, ".claude", "settings.json")
        self.files = {p: content(p) for p in [self.settings] + [os.path.join(lib.STACK, rel) for rel in (PINS, LOCK)]}
        self.links = {n: os.path.realpath(plugins.folder(n)) for n in plugin_names() if os.path.islink(plugins.folder(n))}
        self.repos = []  # (its folder, old, new, its move, the files that already were as in new), the last one the first to go back


def go_back(kept, before):
    """Everything as it was, then the old version writes the setup and looks at it. The exit code, 1."""
    stuck, engine_left = [], None

    def tried(do, *args):
        try:
            why = do(*args)
        except (OSError, swap.Refused) as e:
            why = str(e)
        if why:
            stuck.append(why)
        return why

    def back(repo, old, new, move, had):
        """Why `repo` is not at `old`, or None. HEAD alone does not say it: a move that stopped half way leaves it there and files of `new`
        beside it. The two files that this command writes are put back below."""
        if swap._git(repo, "rev-parse", "HEAD").strip() != old or set(swap.left(repo, old, new)) - {PINS, LOCK, *had}:
            why = move(new, old)
            if not why and had:
                swap._git(repo, "restore", "--worktree", "--source=" + new, "--", *had, GIT_LITERAL_PATHSPECS="1")
            return why and "%s is not back: %s" % ("the engine" if repo == lib.ROOT else "the stack", why)

    if not lib.may_write()[0]:
        tried(put_back, kept.settings, kept.files[kept.settings])
    for repo in reversed(kept.repos):
        if tried(back, *repo) and repo[0] == lib.ROOT:
            engine_left = repo[1]
    for path in list(kept.files)[1:]:
        tried(put_back, path, kept.files[path])

    def restore_links():
        for n in plugin_names():
            link = plugins.folder(n)
            if n in kept.links and kept.links[n] != os.path.realpath(link):
                tried(plugins._link, n, kept.links[n])
            elif n not in kept.links and plugins._pin_link(link, n):
                tried(lib.unlink, link)

    restore_links()
    if engine_left:
        print("! %s\nClose what holds it, then type (the first drops every edit of yours in that folder):" % "\n".join(stuck))
        print('    git -C "%s" reset --hard %s\n    plasma update' % (lib.ROOT, engine_left))
        return 1
    print("\n== the setup with the old version ==")
    stuck += worse(before, check())[0]
    child("toolchain", "--fix")
    restore_links()  # that step links a pin that was ahead of its link before this update: the version just found broken
    print("\n! not everything is as it was:\n%s" % "\n".join(stuck) if stuck else "\nthe old version is back, and works as before")
    return 1


@lacked()
def everything():
    """Plain `plasma update`; the exit code. 0: the setup is written and as good as before. 1: a run is open or there was no answer, the engine
    cannot follow, the new version went back, or a tool, a plugin's Node or the setup needs the person."""
    here, found, pins = engine_here(), {n: plugins.newest(n) for n in plugin_names()}, plugins.pins()
    for n, (old, _, why) in found.items():
        if old is None:
            print("plugin %s: %s, left alone; %s pins it" % (n, why, add_command(pins[n]) if n in pins else "`plasma plugin add OWNER/REPO`"))
    if runs_open():
        return 1
    engine = swap.newest(lib.ROOT, fetch=True) if here else None
    if engine and not engine[1] and engine_step(True, engine):
        return 1
    stack = stack_found(True)
    if stack and not stack[1]:
        stack_step(True, stack)
    for n, (old, _, why) in found.items():
        if old and why:
            print("! plugin %s: %s; it stays at %s" % (n, why, old[:7]))
    # None for a frozen pin: the incoming stack may release it, and only then is its remote asked. It may also name another repository,
    # which does not have the commit read here.
    follows = {n: None if pins[n].get("track") == "frozen" else new or old for n, (old, new, why) in found.items() if old and not why}
    # A pin that came with the stack, or was never installed: the folder is not the install of its pin.
    stale = [n for n in follows if not sysutil.same(plugins.pin_installed(pins[n]) or "", plugins.folder(n))]
    moving = bool(engine and engine[1] or stack and stack[1] or stale or [n for n in follows if found[n][1]])
    before, kept, stays = {}, None, False
    if moving:
        print("\n== the setup with the version you have ==")
        before = check()
        if runs_open(again=True):
            return 1
        kept = Kept()
        print("\n== moving ==")
    else:
        print("nothing to move; the setup is written and checked all the same")
    try:
        if moving:
            if stack and stack[1]:
                had = swap.left(lib.STACK, *stack[:2])
                kept.repos.append((lib.STACK, stack[0], stack[1], move_stack, had))
                stack_step(True, stack)  # one that stays is named, and the rest moves
                if swap._git(lib.STACK, "rev-parse", "HEAD").strip() != stack[1] and set(swap.left(lib.STACK, *stack[:2])) - {PINS, LOCK, *had}:
                    raise swap.Refused("the stack stopped half way, with files of both versions")
            for n, sha in follows.items():
                if sha is None or plugins.pins().get(n, pins[n])["repo"] != pins[n]["repo"]:
                    old, new, why = plugins.newest(n)
                    if old and why:  # as before the move: no answer keeps the pin and undoes nothing
                        print("! plugin %s: %s; it stays at %s" % (n, why, old[:7]))
                    sha = new or old
                got = plugins.move_pin(n, True, sha)
                if got == plugins.STAYS:
                    stays = True  # it keeps the version it had, and the rest goes on
                elif got:
                    raise swap.Refused("plugin %s did not move" % n)
            if engine and engine[1]:  # the last one: from here on this program runs only git, what it already loaded and children
                kept.repos.append((lib.ROOT, engine[0], engine[1], lambda old, new: swap.move(lib.ROOT, old, new), swap.left(lib.ROOT, *engine[:2])))
                if engine_step(True, engine):
                    raise swap.Refused("the engine did not move")
            print("\n== the setup with the new version ==")
        tidy = not child("toolchain", "--fix").returncode  # the pins that came with the stack
        now = check()
        broken, problems = worse(before, now)
        if broken:
            raise swap.Refused("\n".join(broken))
    except BaseException as e:  # Ctrl+C too
        if not moving:
            raise
        print("\n! this update goes back, because of:\n%s" % (e if isinstance(e, swap.Refused) else "%s: %s" % (type(e).__name__, e)))
        return go_back(kept, before)

    doc = toolchain.entries()[0] if os.path.exists(toolchain.MANIFEST) else None
    entries = [label for label, _, e in select(doc, [])[0] if e.get("track", "latest") != "frozen"] if doc else []
    if entries:
        print("\n== the tools ==")
        tidy = not child("update", *entries, "--apply").returncode and tidy
    if problems:
        print("problems that undo nothing:\n" + "\n".join(problems))
    if not tidy:
        print("! a tool needs you: its line above says why, and `plasma update` tries again")
    if stays:
        print("! a plugin waits for its Node: its line above says which, and `plasma update` tries again")
    failed = [c for c in ("plasma " + " ".join(args) for args in CHECK) if now[c]]
    for c in failed:
        if before.get(c):
            print("! `%s` failed before this update too, so the update stays: repair what it printed above, and run it again" % c)
    say_lacked()
    print("a session that is open gets all of this when you restart it")
    return 0 if tidy and not failed and not stays else 1


def terminal():
    """Whether a person is at this command: an agent's shell or a script has no terminal."""
    return sys.stdin.isatty() and sys.stdout.isatty()


def looks(a):
    """Whether this `plasma update` only shows and writes nothing. The plain command without a terminal does too, so that asking for a
    version never installs one."""
    return bool(a.check or a.md or a.dry_run or not a.apply and (a.names or a.all or not terminal()))


def alone(work):
    """work(), unless another update is running. Not lib.lock: the programs an update starts take that one."""
    with contextlib.ExitStack() as held:
        try:
            held.enter_context(sysutil.lock(lib.machine_dir("state", "update.lock"), 0))
        except TimeoutError:
            print("! plasma update: another update is running; run this again when it has ended")
            return 1
        return work()


def cmd(a):
    """plasma update [NAME...] [--apply | --dry-run] | --check [--md]: see the module docstring. Exit 1 also when an entry could not be asked, a
    NAME is unknown or a step failed."""
    names = list(a.names or [])
    if a.check or a.md:
        if a.md and not a.check:
            print("! plasma update --md: only with --check")
            return 1
        if names or a.all or a.apply:
            print("! plasma update --check: it takes no NAME, --all or --apply (it prints what is pinned and locked now)")
            return 1
        return lockfile.cmd_versions(a)
    bad = toolchain.release_age()[1]  # here, since plain `plasma update` moves the engine and the plugins before it asks about a tool
    if bad:
        print("! " + bad)
        return 1
    if a.dry_run and a.apply or names and a.all:
        print("! plasma update: %s" % ("--dry-run and --apply: give one or the other" if a.dry_run and a.apply else
                                       "NAME... and --all together: give one or the other"))
        return 1
    look = looks(a)
    ok, refusal = (True, "") if look else lib.may_write()
    if not ok:
        print(refusal)
        return 1
    if not names and not look:
        return alone(everything)
    if not names:
        code = stack_step(False, stack_found(False)) | toolchain_part(a, []) | plugin_part(plugin_names() + [ENGINE], False)
        print("nothing written; `plasma update --apply` does all of it")
        return code
    scoped = [n for n in names if n == ENGINE or n in plugin_names()]
    rest = [n for n in names if n not in scoped]

    def named():
        if scoped and a.apply and runs_open():
            return 1
        with lacked() if a.apply and rest else contextlib.nullcontext() as outer:  # before toolchain_part writes the new pins
            code = toolchain_part(a, rest) if rest else 0
            if outer and not code:  # after a stop, or a name that is none, the line would only mislead
                say_lacked()
        return code | plugin_part(scoped, a.apply)

    if not (scoped and a.apply):  # names of entries take no lock: everything() starts this very command while it holds it
        return named()
    code = alone(named)
    print("`plasma update --apply` writes the setup and checks it")
    return code


def toolchain_part(a, names):
    """The entries of config/toolchain.json of `names`, every one when there is none."""
    if not os.path.exists(toolchain.MANIFEST):
        print(lib.NOT_ARMED + "no config/toolchain.json, so nothing is pinned to update (examples/toolchain.json is the template)")
        return 0
    doc, why = toolchain.entries()
    skills, why2 = skillpins.entries() if not why else ([], None)
    if why or why2:
        print("! %s" % (why or why2))
        return 1
    chosen, unknown = select(doc, names)
    if unknown:
        print("! plasma update: unknown %s (known: %s)" % (", ".join(unknown), ", ".join(l for l, _, _ in select(doc, [])[0])))
        return 1
    rows = resolve(doc, skills, chosen, toolchain.release_age()[0], datetime.datetime.now(datetime.timezone.utc))
    show(rows)
    updates = [r for r in rows if r.status == "update"]
    errors = [r for r in rows if r.status == "error"]
    count = lambda s: sum(r.status == s for r in rows)  # noqa: E731
    print("%d to update, %d up to date, %d skipped, %d could not be asked" % (len(updates), count("same"), count("skip"), len(errors)))
    if not a.apply:
        if updates and names:
            print("nothing written; pass --apply to write config/toolchain.json and install them")
        return 1 if errors else 0
    lag, why = behind([r.entry for r in rows if r.section == "pip" and r.status != "update" and r.entry.get("track", "latest") != "frozen"])
    if why:
        print("! " + why)
    if not updates and not lag:
        code = 0
        if lock_behind():  # an update that stopped before its last step left it so, with nothing to move to show it
            print("\n== plasma update: plasma lock --apply ==", flush=True)
            code = step_lock()
        return 1 if code or errors or why else 0
    if updates:
        write_manifest(updates)
        print("wrote config/toolchain.json (%d entr%s)" % (len(updates), "y" if len(updates) == 1 else "ies"))
    steps = [("plasma toolchain --fix", step_toolchain)]
    pips = [(r.entry["name"], r.latest) for r in updates if r.section == "pip"] + lag
    if pips:  # named when it is said: toolchain --fix may have brought the python that is asked
        steps.append((lambda: toolchain.pip_command(toolchain.python_exe(), ["%s==%s" % p for p in pips]), lambda: step_pips(pips)))
    if any(r.entry["name"].startswith("http:") for r in updates):
        steps.append(("plasma skills --apply", step_skills))
    steps.append(("plasma lock --apply", step_lock))
    said = lambda name: name() if callable(name) else name  # noqa: E731
    for i, (name, fn) in enumerate(steps):
        print("\n== plasma update: %s ==" % said(name), flush=True)
        code = fn()
        if code:
            print("\nplasma update: stopped at `%s` (exit %s). config/toolchain.json already holds the new pins (restore it from its history "
                  "to go back). Fix that, then run: %s" % (said(name), code, "; ".join(said(n) for n, _ in steps[i:])))
            return 1
    return 1 if errors or why else 0
