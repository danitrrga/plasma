"""Codex, an optional harness (integrations.codex). With `codex_harness` true it is configured like Claude Code (its hook rows in
~/.codex/hooks.json, each project's MCP servers merged into .codex/config.toml, and secret-read deny rules in
.codex/rules/plasma.rules); false, plasma writes of those only the hook for sensitive files and takes out the rest of what it wrote.
Each project's skills reach it as links in .agents/skills either way. Off (integrations.codex), all of it goes, the links once agy,
which reads them too, is off as well."""
import contextlib
import json
import os
import queue
import subprocess
import threading
import tomllib

TITLE = "Codex"
OPTIONAL = True
TOOL = "codex"
ORDER = 10
CAPABILITIES = {
    "skills": "partial: common_skills globally and project own + extras + listed plugins' skills in .agents/skills; cannot hide global skills per project (common_opt_out, common_exclude)",
    "mcp": "only with codex_harness true in config/plasma.json (.codex/config.toml, merged)",
    "hooks": "the one for sensitive files (~/.codex/hooks.json, command + commandWindows; approve it once with /hooks), the other rows only with codex_harness true in config/plasma.json; no command guard",
    "deny": "only with codex_harness true in config/plasma.json (.codex/rules/plasma.rules, Starlark prefix_rule)",
    "instructions": "no: AGENTS.md only, no AGENTS.local.md",
}

RULES_HEADER = "# Managed by plasma -- do not edit by hand; plasma sync --apply --all rewrites this file.\n"
_OLD_RULES_HEADER = "# Managed by plasma -- do not edit by hand; plasma sync --apply rewrites this file.\n"  # in files written before
# No `grep` or `rg`: their first word after the program is the search word, so a rule of the path forbids a search for `credentials`.
_READ_CMDS = ["cat", "head", "tail", "less", "more", "type", "Get-Content"]


def gaps():
    """What Codex does not get now: with `codex_harness` true its servers, its deny rules and its hooks but the command guard reach it."""
    from plasma import lib
    if not lib.codex_harness():
        return CAPABILITIES
    return {k: "no command guard" if k == "hooks" else v for k, v in CAPABILITIES.items() if k not in ("mcp", "deny")}


ASK_TIMEOUT_S = 10
TRUST = ("trusted", "untrusted", "modified", "managed")  # a hook's trustStatus in hooks/list, codex-cli 0.179.0


def listed_hooks():
    """(the hooks `codex app-server` answers to hooks/list, None), or (None, why that was not asked). It is asked in this process's
    environment, so the Codex a terminal here would start is the one that answers. The process is ended in every case."""
    from plasma import lib, sysutil
    exe = sysutil.which(TOOL)
    if not exe:
        return None, "no codex on PATH"
    asks = ({"id": 1, "method": "initialize", "params": {"clientInfo": {"name": "plasma", "title": "plasma", "version": "1"}}},
            {"method": "initialized"}, {"id": 2, "method": "hooks/list", "params": {"cwds": [lib.HOME]}})
    answers = queue.Queue()

    def read(out):
        for line in out:
            try:
                msg = json.loads(line)
            except ValueError:
                continue
            if isinstance(msg, dict) and msg.get("id") == 2:
                answers.put(msg)
                return
        answers.put(None)

    try:
        proc = sysutil.spawn_group([exe, "app-server"], die_with_parent=True, cwd=lib.HOME, stdin=subprocess.PIPE,
                                   stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    except OSError as e:
        return None, "codex did not start (%s)" % e
    try:
        threading.Thread(target=read, args=(proc.stdout,), daemon=True).start()
        with contextlib.suppress(OSError):  # it ended already: the reader says so
            proc.stdin.write("".join(json.dumps(a) + "\n" for a in asks).encode())
            proc.stdin.flush()  # left open: the server ends at the end of its input
        msg = answers.get(timeout=ASK_TIMEOUT_S)
    except queue.Empty:
        return None, "codex app-server gave no answer in %d s" % ASK_TIMEOUT_S
    finally:
        sysutil.kill_group(proc)
        proc.wait()
        with contextlib.suppress(OSError):
            proc.stdin.close()
    if msg is None:
        return None, "codex app-server gave no answer before it ended"
    try:
        found = [h for entry in msg["result"]["data"] for h in entry["hooks"]]
        if all(h["trustStatus"] in TRUST for h in found):
            return found, None
    except (KeyError, TypeError):
        pass
    return None, "codex app-server answered hooks/list in a shape plasma does not know"


def detect():
    import shutil
    from plasma import lib
    found = shutil.which(TOOL)
    return lib.Result("PASS" if found else "SKIP", "codex", found or "not on PATH: Codex's config stays off")


def skill_dir():
    from plasma import lib
    return os.path.join(lib.CODEX_HOME, "skills")


def _secret_rule_paths(root=None, windows=None, stack=None, machine=None, errors=None):
    """Secret-store paths derived from hooks.secret_deny, normalised for Codex Starlark prefix_rule patterns
    (forward-slash, relative credential paths, and Windows backslash variants when `windows` is true). For a path no rule can name,
    its `!` line goes into `errors` (hooks._secret_deny_soft)."""
    from plasma import hooks, lib, sysutil
    win = sysutil.WINDOWS if windows is None else windows
    checkout = os.path.realpath(lib.ROOT) if root is None else root
    if root is None:  # this machine: the two homes too (a call with a root is a pure one and names only what it is given)
        stack = lib.home_paths(lib.STACK) if stack is None else stack
        machine = lib.home_paths(lib.MACHINE) if machine is None else machine
    stack, machine = stack or [], machine or []
    out = []
    # Each rule is `Read(<path>)`: any depth (`//**/`), absolute (`//`) or under `~/`, ending in `/**`, a `<name>*` or the name.
    rules, unnamed = hooks._secret_deny_soft(checkout, win, stack=stack, machine=machine)
    if unnamed and errors is not None:
        errors.append(unnamed)
    for rule in rules:
        body = rule[5:-1]
        if body.startswith("//**/"):
            target = body[5:]
        elif body.startswith("//"):
            target = (body[2].upper() + ":" + body[3:]) if win and body[3] == "/" else body[1:]
        else:
            target = body
        if target.endswith("/**"):
            target = target[:-3]
        elif "*" in target:
            target = target.split("*", 1)[0]
        out.append(target)
    # The plaintext MCP configs agy writes and reads.
    out += [".agents/mcp_config.json", "~/.gemini/config/mcp_config.json"]
    base = checkout.replace("\\", "/").rstrip("/")
    out[1:1] = [base + "/credentials/secrets.json", base + "/config/secrets.json",
                "credentials", "credentials/secrets.json", "config/secrets.json"]
    for m in machine:
        out.append(m.replace("\\", "/").rstrip("/") + "/credentials/secrets.json")
    for st in stack:
        out.append(st.replace("\\", "/").rstrip("/") + "/config/secrets.json")
    deduped = list(dict.fromkeys(out))
    if win:
        expanded = []
        for p in deduped:
            expanded.append(p)
            if "/" in p:
                expanded.append(p.replace("/", "\\"))
        return list(dict.fromkeys(expanded))
    return deduped


def render_rules(root=None, windows=None, errors=None):
    """Render Codex Starlark `.codex/rules/plasma.rules` forbidding shell reads of plasma's secret stores."""
    cmds = json.dumps(_READ_CMDS, ensure_ascii=False)
    lines = [RULES_HEADER.rstrip("\n"), ""]
    for path in _secret_rule_paths(root=root, windows=windows, errors=errors):
        lines += [
            "prefix_rule(",
            "    pattern=[%s, %s]," % (cmds, json.dumps(path, ensure_ascii=False)),
            '    decision="forbidden",',
            '    justification="plasma: secret store read denied",',
            ")",
            "",
        ]
    return "\n".join(lines).rstrip() + "\n"


def _is_managed_rules(path):
    """True when `path` is a regular file (not a link) starting with RULES_HEADER or the one before it."""
    if os.path.islink(path) or not os.path.isfile(path):
        return False
    try:
        with open(path, encoding="utf-8", newline="") as fh:
            return fh.read(len(RULES_HEADER)).startswith((RULES_HEADER, _OLD_RULES_HEADER))
    except (OSError, UnicodeDecodeError):
        return False


def _rules_path_safe(ppath, path):
    """True when `.codex`, `.codex/rules`, and `.codex/rules/plasma.rules` have no symlink/junction escape
    and resolve to the expected project path (using sysutil.same so Windows casing like `.CODEX/RULES` matches)."""
    from plasma import sysutil
    for sub in (".codex", os.path.join(".codex", "rules"), os.path.join(".codex", "rules", "plasma.rules")):
        where = os.path.join(ppath, sub)
        if os.path.lexists(where) and sysutil.is_link(where):
            return False
    expected = os.path.join(os.path.realpath(ppath), ".codex", "rules", "plasma.rules")
    return sysutil.same(path, expected)


def write_codex_rules(ctx, prof):
    """Write `<project>/.codex/rules/plasma.rules` when Codex and `codex_harness` are on."""
    from plasma import lib, owned
    from plasma.lib import write_text
    ppath = prof["project_path"]
    if not os.path.isdir(ppath):
        return None
    path = os.path.join(ppath, ".codex", "rules", "plasma.rules")
    short = lib.short(path)
    if not _rules_path_safe(ppath, path):
        return "   ! codex rules -> %s NOT written: it resolves to %s" % (short, lib.short(os.path.realpath(path)))
    if os.path.lexists(path) and not _is_managed_rules(path):
        return "   ! codex rules -> %s NOT written: existing file is not managed by plasma (left alone)" % short
    repo_owned = lib.repo_owns_tracked_files(prof)
    ignored, gi_line = lib.ensure_ignored(ctx.apply, ppath, ".codex/", repo_owned)
    owned.claim_ignore_line(ctx.apply, ppath, ".codex/", gi_line, repo_owned, "codex", "codex")
    if not ignored:
        return "   ! codex rules -> %s NOT written%s" % (short, gi_line)
    bad = []
    content = render_rules(errors=bad)
    existed = os.path.exists(path)
    changed = not lib.holds(path, content)
    if ctx.apply and changed:
        write_text(path, content)
    if ctx.apply:
        owned.record(path, [owned.claim("file", [], content, "codex")], True, part="codex")
    if not changed:
        state = "already current"
    elif ctx.apply:
        state = "updated" if existed else "created"
    else:
        state = "would update" if existed else "would create"
    return "\n".join(["   codex rules -> %s%s (%s)" % (short, gi_line, state)] + ["   " + e for e in bad])


def drop_codex_rules(ctx, prof):
    """Remove `<project>/.codex/rules/plasma.rules` if plasma wrote it (exact RULES_HEADER, not a link)."""
    from plasma import lib, owned
    ppath = prof.get("project_path") or ""
    if not ppath or not os.path.isdir(ppath):
        return None
    path = os.path.join(ppath, ".codex", "rules", "plasma.rules")
    if not os.path.lexists(path) or not _is_managed_rules(path):
        return None
    if not _rules_path_safe(ppath, path):
        return None
    short = lib.short(path)
    if ctx.apply:
        os.remove(path)
        lib.record("unlink", os.path.abspath(path))
        owned.record(path, [], True, part="codex")
        return "   codex rules -> %s (removed)" % short
    return "   codex rules -> %s (would remove)" % short


def sync_project(p):
    """Codex's lines for one project: nothing while ~/.claude.json's step reported an error for it."""
    from plasma import lib, mcp, skills, sync
    if p.errors:
        return []
    out = []
    try:
        if lib.codex_harness():
            cx = mcp.write_codex_project_mcp(p.ctx, p.prof, p.sel, p.registry, p.secrets, p.errors)
            rl = write_codex_rules(p.ctx, p.prof)
        else:
            # `codex_harness` off: no MCP server or rules for Codex, and plasma's own are taken out.
            cx = mcp.drop_codex_project_mcp(p.ctx, p.prof, p.registry, p.errors)
            rl = drop_codex_rules(p.ctx, p.prof)
        if cx:
            out.append(cx)
        if rl:
            out.append(rl)
        ms = skills.mirror_for_codex(p.ctx, p.prof)
    except lib.Unreadable as e:  # the project's .gitignore, which both consult
        ms = sync._unreadable(e, "nothing written under .codex/ or .agents/")
    if ms:
        out.append(ms)
    out += ["   ! " + e for e in p.errors]
    return out


def take_out(ctx, prof, registry, errors):
    """The lines of taking out of one project what plasma wrote for Codex: nothing where it wrote nothing. Its record says whether it wrote
    .codex/config.toml: a person's own file may hold a server of a registry name. The links go by the record too, or beside one of
    plasma's two files, and only while agy, which reads them, is off."""
    from plasma import lib, mcp, owned, skills
    config = os.path.join(prof["project_path"], ".codex", "config.toml")
    wrote_config = bool(owned.previous(config, part="codex")[0])
    out = []
    if not lib.on("agy"):
        links, recorded = skills.recorded_agents_links(prof)
        if links and (recorded or wrote_config or _is_managed_rules(os.path.join(prof["project_path"], ".codex", "rules", "plasma.rules"))):
            out.append(skills.drop_agents_links(ctx, prof, links))
    if wrote_config:
        out.append(mcp.drop_codex_project_mcp(ctx, prof, registry, errors))
    out.append(drop_codex_rules(ctx, prof))
    return [line for line in out if line]


def off_project(p):
    """Codex off (config/plasma.json integrations.codex): nothing is written, and what plasma wrote is taken out."""
    from plasma import hooks
    if p.errors:
        return []
    return take_out(p.ctx, p.prof, p.registry, p.errors) + [hooks._not_run("codex mcp, project skills", "codex")]


def off_user(ctx):
    from plasma import hooks
    return [hooks.write_codex_hooks(ctx)]  # takes plasma's entries out, or says NOT RUN


def sync_user(ctx):
    from plasma import hooks
    return [hooks.write_codex_hooks(ctx)]


def trust_row(only=None):
    """The `codex trust` doctor row: when Codex and `codex_harness` are on, every managed project folder must
    have `trust_level = "trusted"` under `[projects."<path>"]` in `~/.codex/config.toml`. Returns SKIP when
    Codex or `codex_harness` is off, WARN when `~/.codex/config.toml` does not exist yet (e.g. right after
    `plasma init --yes` before opening Codex), and FAIL when `~/.codex/config.toml` exists and marks a project
    untrusted or omits managed projects. A bots file is a setup of Claude Code's alone, so it is not one of them."""
    from plasma import lib, sysutil
    if not lib.on("codex"):
        return lib.Result("SKIP", "codex trust", lib.NOT_ARMED + "codex is off in config/plasma.json")
    if not lib.codex_harness():
        return lib.Result("SKIP", "codex trust", lib.NOT_ARMED + "codex_harness is false in config/plasma.json")
    managed = []
    for name, prof in sorted(lib.projects().items()):
        pp = prof.get("project_path") or ""
        if (only and name != only) or prof.get("frozen") or lib.is_bots(prof) or not os.path.isdir(pp):
            continue
        managed.append((name, pp))
    if not managed:
        return lib.Result("SKIP", "codex trust", lib.NOT_ARMED + "no managed project folder to look at")
    cfg = os.path.join(lib.CODEX_HOME, "config.toml")
    short = lib.short(cfg)
    if not os.path.exists(cfg):
        return lib.Result(
            "WARN", "codex trust",
            "%s does not exist yet (Codex has not been opened) -- open Codex in %s to trust it, or add "
            '[projects."<path>"] with trust_level = "trusted" to %s'
            % (short, ", ".join(n for n, _ in managed), short),
        )
    trusted = set()
    try:
        with open(cfg, encoding="utf-8", newline="") as fh:
            doc = tomllib.loads(fh.read())
    except (OSError, UnicodeDecodeError, tomllib.TOMLDecodeError) as e:
        return lib.Result("FAIL", "codex trust", "%s could not be read (%s) -- fix %s so Codex can read project trust_level"
                          % (short, e, short))
    projs = doc.get("projects")
    if isinstance(projs, dict):
        for k, v in projs.items():
            if isinstance(k, str) and isinstance(v, dict) and v.get("trust_level") == "trusted":
                try:
                    trusted.add(sysutil.canonical(k))
                except ValueError:
                    pass
    untrusted = []
    for name, pp in managed:
        keys = set()
        for cand in (os.path.realpath(pp), pp):
            try:
                keys.add(sysutil.canonical(cand))
            except ValueError:
                pass
        if not (keys & trusted):
            untrusted.append("%s (%s)" % (name, lib.short(pp)))
    if untrusted:
        return lib.Result(
            "FAIL", "codex trust",
            "%d of %d managed project(s) not trusted in %s: %s -- open Codex in the project to trust it, or add "
            '[projects."<path>"] with trust_level = "trusted" to %s' % (len(untrusted), len(managed), short, ", ".join(untrusted), short),
        )
    return lib.Result("PASS", "codex trust", 'all %d managed project(s) have trust_level = "trusted" in %s' % (len(managed), short))


def leftovers_row():
    """The `codex leftovers` doctor row, only while Codex is off: a FAIL with the lines of a dry-run that would still take something of
    plasma's out, or that leave it alone: a sync mends the first, a person the second. A link of plasma's shape that nothing says plasma
    made is named in the PASS and left alone."""
    from plasma import hooks, lib, skills
    if lib.on("codex"):
        return []
    ctx = lib.Ctx(False, None, True)
    try:
        line = hooks.write_codex_hooks(ctx)
        found = [] if lib.NOT_ARMED in line else [line]
    except lib.Unreadable as e:
        found = ["%s is unreadable (%s)" % (lib.short(e.path), e.reason)]
    links = [] if os.path.islink(skill_dir()) else skills.stack_skill_links(skill_dir())
    if links:
        found.append("%d link(s) into the stack's skills/ in %s: %s" % (len(links), lib.short(skill_dir()), ", ".join(links)))
    doc = lib.read_json(os.path.join(lib.STACK, "config", "mcp-registry.json"), quiet=True)
    registry = doc.get("servers") if isinstance(doc, dict) else None
    looked, unknown = 0, []
    for name, prof in sorted(lib.projects().items()):
        if prof.get("frozen") or not os.path.isdir(prof.get("project_path") or ""):
            continue
        looked += 1
        lines = take_out(ctx, prof, registry if isinstance(registry, dict) else {}, [])
        found += lines
        if not lines and not lib.on("agy") and skills.recorded_agents_links(prof)[0]:
            unknown.append(name)
    if found:
        fixes = ["plasma sync --apply --all takes out what it would change"] if any("would " in line for line in found) else []
        if links:
            fixes.append("plasma skills --apply takes out the links in %s" % lib.short(skill_dir()))
        if any(mark in line for line in found for mark in ("left alone", "NOT changed", "is unreadable")):
            fixes.append("no sync takes out what is left alone or cannot be read: look at it and take it out by hand")
        return lib.Result("FAIL", "codex leftovers", "codex is off and something plasma wrote for it is still there: "
                          + "; ".join(line.strip() for line in found[:3]) + (" (and %d more)" % (len(found) - 3) if found[3:] else "")
                          + " -- " + "; ".join(fixes))
    return lib.Result("PASS", "codex leftovers", "codex is off, and nothing plasma wrote for it is left in %s, %s and %d project(s)%s" % (
        lib.short(hooks.CODEX_HOOKS), lib.short(skill_dir()), looked,
        "; skill links in .agents/skills that no record says plasma made, left alone: " + ", ".join(unknown) if unknown else ""))


def doctor_rows():
    from plasma import cli, skills
    return [
        ("codex hooks", cli.codex_hooks_row, "plasma sync --apply --all brings ~/.codex/hooks.json in line with codex_harness "
         "(the hook for sensitive files always, plasma's other rows only with it true); a file that does not parse is Codex's own to repair"),
        ("codex leftovers", leftovers_row, ""),
        ("codex trust", trust_row, ""),
        ("codex skill gaps", lambda: skills.skill_gaps_row("codex", skills.SHARED_SKILL_GAP), ""),
    ]


def uninstall(run, scope):
    """A project's .agents/skills links plasma made (own skills, extras and a listed plugin's skills, guarded via
    skills.plasma_agents_links) and `.codex/rules/plasma.rules`."""
    from plasma import lib, skills
    n = 0
    if not scope.has("whole", "codex", "project"):
        return n
    for pp in scope.ppaths:
        d = os.path.join(pp, ".agents", "skills")
        links, err = skills.plasma_agents_links(pp)
        if err is not None:
            run.say("  ! %s left in place: %s" % (lib.short(d), err))
        else:
            for x in links:
                run.delete(os.path.join(d, x))
            if links:
                run.say("   %s -> %s %d link(s)" % (lib.short(d), run.verb("remove"), len(links)))
            n += len(links)
        rules = os.path.join(pp, ".codex", "rules", "plasma.rules")
        if rules not in run.files and _is_managed_rules(rules) and _rules_path_safe(pp, rules):
            run.delete(rules)
            run.say("   %s -> %s" % (lib.short(rules), run.verb("remove")))
            n += 1
    return n
