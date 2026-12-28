"""Directory marketplaces on the machine: how the plugin step (plasma/plugins.py) registers one.

Claude Code loads a plugin from a marketplace folder once ~/.claude/plugins/known_marketplaces.json holds that folder
(measured on 2.1.308: declaring the marketplace in a settings file does not, and `claude plugin install` is not needed).
The registry belongs to the machine, so one `claude plugin marketplace add <folder> --scope local` is enough for every
project, and which project turns the plugin on is `enabledPlugins` in its settings.local.json (written by
plasma/skills.py from the plugins the project lists, plugins_keep and common_plugins; nothing here touches it).

Why a temporary folder: `--scope local` writes <cwd>/.claude/settings.local.json besides the registry
(measured, a probe in a toy HOME with an empty folder as cwd), and every folder plasma could pick is somebody's: a project's
file is generated whole and plasma's own is a generated file too. A fresh folder that is removed afterwards changes none.
`--scope user` would write extraKnownMarketplaces in ~/.claude/settings.json, which plasma generates from user_settings.

Nothing here removes a registration. Only install() calls `claude plugin install`, with `--scope local` in a bot's folder
(its default, the user scope, would switch the plugin on in every project), and nothing calls `claude plugin list` (it
shows nothing for a plugin loaded without install, so it is no check)."""
import contextlib
import os
import re
import shlex
import subprocess
import tempfile

from plasma import lib, sysutil

NAME = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]*$")
CLAUDE_TIMEOUT = 120
INSTALL_TIMEOUT = 30  # install() runs inside the session-start hook, which Claude Code cuts at 60 s (lib.SESSION_START_TIMEOUT)
TEMP = "a temporary folder"


def plugin_name(path):
    """(the plugin's name, why not): the marketplace's `name`, which the marketplace must list as a plugin too."""
    mf = os.path.join(path, ".claude-plugin", "marketplace.json")
    doc, e = lib.json_or_error(mf)
    if isinstance(e, FileNotFoundError):
        return None, "%s does not exist: the plugin source is not a marketplace" % lib.short(mf)
    if e is not None:
        return None, "%s cannot be read (%s)" % (lib.short(mf), e)
    name = doc.get("name") if isinstance(doc, dict) else None
    if not isinstance(name, str) or not NAME.match(name):
        return None, "%s has no `name` that is a plain identifier (letters, digits, . _ -)" % lib.short(mf)
    listed = doc.get("plugins")
    if not (isinstance(listed, list) and any(isinstance(p, dict) and p.get("name") == name for p in listed)):
        return None, "%s lists no plugin called %s, its own name" % (lib.short(mf), name)
    return name, None


def registry_path(name):
    """The folder the machine's marketplace registry holds `name` at, or None."""
    reg = lib.read_json(os.path.join(lib.HOME, ".claude", "plugins", "known_marketplaces.json"), quiet=True)
    entry = reg.get(name) if isinstance(reg, dict) else None
    src = entry.get("source") if isinstance(entry, dict) else None
    if isinstance(src, dict) and isinstance(src.get("path"), str):
        return os.path.normpath(src["path"])
    return None


def registered(name, path):
    """Whether the machine's registry already holds the marketplace `name` at `path`."""
    return registry_path(name) == os.path.normpath(path)


def _claude(cmd, cwd=None, timeout=CLAUDE_TIMEOUT):
    """Run `cmd`, a `claude` command line, in `cwd` (none: a temporary folder removed afterwards): "" when it exited 0, else why not."""
    text = "`%s`" % " ".join(shlex.quote(a) for a in cmd)
    exe = sysutil.which(cmd[0])
    if exe is None:
        return "`claude` is not on PATH"
    try:
        with contextlib.nullcontext(cwd) if cwd else tempfile.TemporaryDirectory(prefix="plasma-marketplace-") as where:
            r = subprocess.run([exe] + cmd[1:], cwd=where, capture_output=True, text=True, timeout=timeout,
                               encoding="utf-8", errors="replace",  # not Windows' code page, which lacks some of the bytes `claude` prints
                               stdin=subprocess.DEVNULL)  # nor the start hook's own input
    except (OSError, subprocess.TimeoutExpired) as e:
        return "%s did not finish (%s)" % (text, type(e).__name__)
    if r.returncode:
        last = (r.stderr.strip() or r.stdout.strip()).splitlines()[-1:] or ["no output"]
        said = last[0][:200].encode("ascii", "replace").decode()  # the line is printed into the hook's pipe, the code page's on Windows
        return "%s exited %d (%s)" % (text, r.returncode, said)
    return ""


def register(apply, label, name, path):
    """The lines for one `claude plugin marketplace add <path> --scope local` while the registry lacks it: none when it is
    there; the line it would run in a dry-run; on --apply the run (in a temporary folder removed afterwards) and what came
    of it. A `!` line says what was not done and the command to run by hand."""
    if registered(name, path):
        return []
    cmd = ["claude", "plugin", "marketplace", "add", path, "--scope", "local"]
    text = " ".join(shlex.quote(a) for a in cmd)
    if not apply:
        return ["   %s -> would run `%s` in %s: the marketplace is not in the machine's registry" % (label, text, TEMP)]
    why = _claude(cmd)
    if why:
        return ["   ! %s -> %s, so the marketplace is not registered on this machine: run `%s` in %s" % (label, why, text, TEMP)]
    return ["   %s -> registered the marketplace on this machine: `%s`" % (label, text)]


def install(label, plugin, folder):
    """The line of one `claude plugin install <plugin> --scope local` in `folder`, where a chat is starting: the settings file its start hook
    has just written comes too late for that chat's plugins. A failure is no `!` line: the plugin loads from the next start."""
    why = _claude(["claude", "plugin", "install", plugin, "--scope", "local"], folder, INSTALL_TIMEOUT)
    return ["   %s -> %s" % (label, why + ": loads from the next start" if why else "installed for this first chat")]
