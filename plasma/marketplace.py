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
    """Run `cmd`, a `claude` command line, in `cwd`, or in a temporary folder removed afterwards: None when it exited 0, "" when `claude`
    is not on PATH, else what came of it."""
    exe = sysutil.which(cmd[0])
    if exe is None:
        return ""
    try:
        with contextlib.nullcontext(cwd) if cwd else tempfile.TemporaryDirectory(prefix="plasma-marketplace-") as where:
            r = subprocess.run([exe] + cmd[1:], cwd=where, capture_output=True, text=True, timeout=timeout)
    except (OSError, subprocess.TimeoutExpired) as e:
        return "did not finish (%s)" % type(e).__name__
    if r.returncode:
        last = (r.stderr.strip() or r.stdout.strip()).splitlines()[-1:] or ["no output"]
        return "exited %d (%s)" % (r.returncode, last[0][:200])
    return None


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
    fix = "run `%s` in %s" % (text, TEMP)
    if why == "":
        return ["   ! %s -> `claude` is not on PATH, so the marketplace is not registered on this machine: %s" % (label, fix)]
    if why:
        return ["   ! %s -> `%s` %s: %s" % (label, text, why, fix)]
    return ["   %s -> registered the marketplace on this machine: `%s`" % (label, text)]


def install(label, plugin, folder):
    """The line of one `claude plugin install <plugin> --scope local` in `folder`, where a chat is starting. Claude Code reads the settings file
    the session-start hook has just written too late for its plugins; installed by that same hook, the plugin is there from the first message.
    A failure is no `!` line: the settings file is written, so the plugin loads from the next start."""
    cmd = ["claude", "plugin", "install", plugin, "--scope", "local"]
    text = " ".join(shlex.quote(a) for a in cmd)
    why = _claude(cmd, folder, INSTALL_TIMEOUT)
    if why is None:
        return ["   %s -> installed for this first chat: `%s`" % (label, text)]
    return ["   %s -> loads from the next start: %s" % (label, "`%s` %s" % (text, why) if why else "`claude` is not on PATH")]
