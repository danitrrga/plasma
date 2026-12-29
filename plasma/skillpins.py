"""Online skills: a `skills` list in config/toolchain.json, rebuilt from the manifest by `plasma skills`.

Each entry names an `http:` tool of the same file (the archive of a repository at a commit, with a checksum, which
mise downloads and verifies) and a path inside that archive. The skill is copied out of the mise install into
skills/<name>, byte for byte, and NOTICE.md is generated beside it from the entry (repository, commit, path, and
the licence text out of the archive), so a copy stays "installed unchanged" and a new checkout rebuilds it from the
manifest instead of git carrying it (.apex/durable/toolchain-design.md section 3, G).

  {"name": "grilling", "source": "http:some-skills", "path": "skills/productivity/grilling",
   "repo": "https://github.com/owner/some-skills", "license_file": "LICENSE", "why": "..."}

An entry with a `group` is a suite: its `path` is the archive folder whose folders are the skills, they land in skills/<group>/<skill>, the
folders its `with` list names (a suite's tools/) land beside them, and the NOTICE.md goes in skills/<group>/, naming those folders. Only what
the pin put there is its own: a skill of the owner's in the same group folder is never compared, rewritten or removed, and one under a name
the archive takes later is reported and the pin writes nothing until it is renamed. A folder the archive drops goes with the pin.

  {"name": "marketing-suite", "group": "marketing", "source": "http:some-suite", "path": "skills", "with": ["tools"], ...}

The licence is the text of `license_file` out of the archive, or, with a `license` line instead, that line (for a skill
whose directory already ships its LICENSE: the NOTICE says so rather than copying it a second time).

A dry-run names what would change per skill (created, or the files that differ, are missing or are extra); --apply
makes the copy match: it overwrites a changed file and removes an extra one, so a skill listed here is derived data
and an edit inside it is drift, never kept.
"""
import json
import os
import re
import stat
import sys

from plasma import lib, sysutil, toolchain

NAME = re.compile(r"^[A-Za-z0-9._-]+$")


def _error(e, tools):
    """What is wrong with one `skills` entry, or None."""
    if not isinstance(e, dict) or not all(isinstance(e.get(k), str) and e[k].strip() for k in ("name", "source", "repo", "why")):
        return "needs a name, a source, a repo and a why"
    if ("license" in e) == ("license_file" in e) or not isinstance(e.get("license", e.get("license_file")), str) or not e.get("license", e.get("license_file")).strip():
        return "needs a license_file or a license line, and not both"
    if not NAME.match(e["name"]) or e["name"] in (".", ".."):
        return "has a name that is not a plain directory name"
    if not isinstance(e.get("path", ""), str) or os.path.isabs(e.get("path", "")) or ".." in e.get("path", "").split("/"):
        return "has a path that leaves the archive"
    if "group" in e and (not isinstance(e["group"], str) or not e["group"] or not all(NAME.match(p) and p not in (".", "..") for p in e["group"].split("/"))):
        return "has a group that is no folder path of skills/ (names joined by /)"
    w = e.get("with", [])
    if not isinstance(w, list) or not all(isinstance(x, str) and x and not os.path.isabs(x) and ".." not in x.split("/") for x in w) or (w and "group" not in e):
        return "has a `with` that is no list of archive paths, or no group to put them in"
    if not e["repo"].startswith("https://"):
        return "has a repo that is no https URL"
    if os.path.isabs(e.get("license_file", "")) or ".." in e.get("license_file", "").split("/"):
        return "has a license_file that leaves the archive"
    tool = tools.get(e["source"])
    if tool is None or not e["source"].startswith("http:"):
        return "names %s, which is no `http:` tool of this file" % e["source"]
    if not (tool.get("options") or {}).get("checksum"):
        return "names %s, which has no `checksum` option: a changed archive would pass" % e["source"]
    return None


def entries():
    """([skills], why not): the `skills` list of config/toolchain.json, each checked against the tools it names. An
    absent or empty list is no skills and no reason, and so is a checkout with no manifest."""
    if not os.path.exists(toolchain.MANIFEST):
        return [], None
    doc, why = toolchain.entries()
    if why:
        return [], why
    with open(toolchain.MANIFEST, encoding="utf-8") as fh:
        items = json.load(fh).get("skills", [])
    if not isinstance(items, list):
        return [], "config/toolchain.json: \"skills\" is not a list"
    tools = {t["name"]: t for t in doc["tools"]}
    names, folders = [], set()
    for e in items:
        bad = _error(e, tools)
        if bad:
            return [], "config/toolchain.json: a \"skills\" entry %s: %r" % (bad, e)
        if e["name"] in names:
            return [], "config/toolchain.json: \"skills\" lists %s twice" % e["name"]
        names.append(e["name"])
        # one NOTICE.md a folder: a second pin would read another's line there and take nothing for its own
        into = e.get("group", e["name"])
        if sysutil.canonical(into) in folders:
            return [], "config/toolchain.json: two \"skills\" entries copy into skills/%s" % into
        folders.add(sysutil.canonical(into))
    return [dict(e, path=e.get("path", ""), tool=tools[e["source"]]) for e in items], None  # no path: the whole archive


def read_tree(base):
    """{relative path: bytes} of every file under `base`."""
    out = {}
    for d, _, files in os.walk(base):
        for f in files:
            with open(os.path.join(d, f), "rb") as fh:
                out[os.path.relpath(os.path.join(d, f), base)] = fh.read()
    return out


def folder_line(e):
    """The start of the line of a suite's NOTICE.md that names what the pin put in its group's folder."""
    return "Folders of the pin %s: " % e["name"]


def render_notice(e, commit, licence, folders):
    """NOTICE.md: where the copy is from, that it is unchanged, a suite's folders, and the licence text of the archive. The first line
    is the form plasma lock reads (lockfile.notice)."""
    where = e["path"] or "the whole repository"
    listed = "%s%s\n" % (folder_line(e), ", ".join(sorted(folders))) if "group" in e else ""
    return ("From %s at commit %s, %s.\n\nUnchanged: every file is byte-identical to that commit; this NOTICE.md is the only "
            "addition.\n%s\n%s" % (e["repo"], commit, where, listed, licence if "license_file" in e else "Licence: %s\n" % e["license"])).encode("utf-8")


def recorded(e, notice):
    """The folders the NOTICE.md on disk says this pin put in its group: none for no line, or another pin's."""
    for line in notice.decode("utf-8", "replace").splitlines()[3:4]:  # its own place, ahead of any licence text
        if line.startswith(folder_line(e)):
            return set(line[len(folder_line(e)):].split(", "))
    return set()


def plan(e):
    """(want {path: bytes}, modes {path: permission bits}, why not) for one entry, from its mise install."""
    code, out, err = toolchain.tool_run(["mise", "where", "%s@%s" % (e["source"], e["tool"]["version"])], toolchain.LIST_TIMEOUT)
    if code != 0 or not out.strip():
        return None, None, "%s@%s is not installed (%s) -- run plasma toolchain --fix" % (e["source"], e["tool"]["version"], err or "mise gave no path")
    install = out.strip()
    where = os.path.join(install, e["path"])
    try:
        want = read_tree(where)
        licence = ""
        if "license_file" in e:
            with open(os.path.join(install, e["license_file"]), encoding="utf-8") as fh:
                licence = fh.read()
    except OSError as ex:
        return None, None, "%s is not readable in %s: %s" % (e["path"] or "the archive", install, ex)
    if not want:
        return None, None, "%s holds no file in %s" % (e["path"] or "the archive", install)
    if "NOTICE.md" in want:
        return None, None, "%s already has a NOTICE.md, which the generated one would replace" % (e["path"] or "the archive")
    modes = {rel: stat.S_IMODE(os.stat(os.path.join(where, rel)).st_mode) for rel in want}
    for w in e.get("with", []):
        beside = os.path.join(install, w)
        try:
            tree = read_tree(beside)
        except OSError as ex:
            return None, None, "%s is not readable in %s: %s" % (w, install, ex)
        if not tree:
            return None, None, "%s holds no file in %s" % (w, install)
        top = os.path.basename(w.rstrip("/"))
        for rel, data in tree.items():
            want[os.path.join(top, rel)] = data
            modes[os.path.join(top, rel)] = stat.S_IMODE(os.stat(os.path.join(beside, rel)).st_mode)
    odd = sorted(t for t in tops(want) if not NAME.fullmatch(t) or t in (".", "..")) if "group" in e else []
    if odd:
        return None, None, "the suite holds a name that no skill can have: %s" % ", ".join(map(repr, odd))
    want["NOTICE.md"] = render_notice(e, e["tool"]["version"], licence, tops(want))
    return want, modes, None


def tops(want):
    """What a suite's pin puts in its group's folder: the group's other skills are the owner's."""
    return {rel.split(os.sep)[0] for rel in want}


def write(dest, want, have, modes):
    # removals first: a rename of case alone is one file on Windows and macOS, and a file that became a folder is in the way
    for rel in have.keys() - want.keys():
        path = os.path.join(dest, rel)
        lib.check_store_write(path)
        os.remove(path)
        lib.record("unlink", path)
        folder = os.path.dirname(path)
        while folder != dest and not os.listdir(folder):
            os.rmdir(folder)
            lib.record("unlink", folder)
            folder = os.path.dirname(folder)
    # then NOTICE.md: its folder line claims a new folder before the folder exists, or a cut-short run leaves one that looks the owner's
    for rel, data in sorted(want.items(), key=lambda item: item[0] != "NOTICE.md"):
        if have.get(rel) != data:
            path = os.path.join(dest, rel)
            lib.check_store_write(path)
            lib.makedirs(os.path.dirname(path))
            with open(path, "wb") as fh:
                fh.write(data)
            if rel in modes:
                os.chmod(path, modes[rel])
            lib.record("wrote", path)


def main(argv):
    """The `online skills` step of plasma skills; returns the exit code (1 when a skill could not be planned)."""
    items, why = entries()
    if why:
        print("! %s" % why)
        return 1
    if not items:
        print(lib.NOT_ARMED + "no `skills` in config/toolchain.json, so no online skill is rebuilt")
        return 0
    apply = "--apply" in argv and lib.apply_allowed(True)
    failed = 0
    for e in items:
        want, modes, why = plan(e)
        if why:
            print("! %s: %s" % (e["name"], why))
            failed = 1
            continue
        dest = os.path.join(lib.STACK, "skills", *e.get("group", e["name"]).split("/"))
        have = read_tree(dest) if os.path.isdir(dest) else {}
        if "group" in e:
            old = recorded(e, have.get("NOTICE.md", b""))
            known = {sysutil.canonical(t) for t in old}  # an upstream rename of case alone is still the pin's folder
            # no NOTICE.md: the pin has put nothing here yet. One without a folder line is an earlier copy, whose folders are its own; the line of
            # a pin renamed or replaced since is a record all the same
            record = "NOTICE.md" not in have or any(x.startswith(b"Folders of the pin ") for x in have["NOTICE.md"].splitlines()[3:4])
            taken = sorted(t for t in tops(want) - {"NOTICE.md"} if record
                           and sysutil.canonical(t) not in known and os.path.lexists(os.path.join(dest, t)))
            if taken:
                print("! %s: skills/%s already holds %s, which this pin did not put there and the archive now names -- nothing written; "
                      "rename yours" % (e["name"], e["group"], ", ".join(taken)))
                failed = 1
                continue
            have = {rel: data for rel, data in have.items() if rel.split(os.sep)[0] in tops(want) | old}
        diff = [("would change" if not apply else "changed", sorted(r for r in want if r in have and have[r] != want[r])),
                ("missing", sorted(want.keys() - have.keys())), ("extra", sorted(have.keys() - want.keys()))]
        if not have:
            print("%s: %s (%d files)" % (e["name"], "created" if apply else "would create", len(want)))
        elif any(files for _, files in diff):
            print("%s: %s" % (e["name"], "; ".join("%s: %s" % (k, ", ".join(f)) for k, f in diff if f)))
        else:
            print("%s: in sync (%d files)" % (e["name"], len(want)))
        if apply:
            write(dest, want, have, modes)
    return failed
