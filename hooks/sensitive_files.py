#!/usr/bin/env python3
"""sensitive_files.py: an agent does not see sensitive files. One hook before a tool call and one list (NAMES), for every agent.

It refuses a call that shows such a file: a file tool on it, or a shell command whose program prints it. It refuses nothing else. A text that
names the file, a search pattern, a look whether it exists, a template (`.env.example`) and a program that reads its own `.env` all run.

It stops accidents and is no wall: it reads the words of a call, not what a script does. A crash lets the call through, because a fault here must not
stop every agent; `plasma doctor` runs it on a canary.

The payload is Claude Code's and Codex's (tool_name, tool_input: refused with exit 2 and a line on stderr) or agy's (toolCall: a decision on
stdout). `plasma secrets off` writes OFF, which is read at every call, so the switch holds at once and in every chat."""
import glob
import itertools
import json
import os
import re
import shlex
import sys
import time

HOME = os.path.realpath(os.path.expanduser("~")).replace("\\", "/")
OFF = os.path.join(os.path.expanduser("~"), ".plasma", "state", "sensitive-files-off")  # the time it ends, or `stay`

# Compared without case with a whole path, `/` as the separator. OPEN is looked at first: what it matches is no secret.
OPEN = re.compile(r"[._-](example|sample|template|dist)(\.(?!local$)[a-z]+)?$|/(example|sample|template)\.env$|\.pub$|/node_modules/|/site-packages/", re.I)
NAMES = re.compile("|".join((
    r"/\.env([._-][^/]*|\d[^/]*)?$", r"/[^/]+\.env$", r"/\.envrc$", r"/\.dev\.vars[^/]*$",
    # keys and certificates that hold one
    r"\.(pem|key|p12|pfx|ppk|jks|keystore|kdbx)$", r"/id_(rsa|dsa|ecdsa|ed25519)$", r"/\.ssh/(?!config$|known_hosts|authorized_keys)[^/]+$",
    # login files by their name, in a project too
    r"/([^/]*credentials|client_secret[^/]*|service[-_]account[^/]*|secrets?|[^/]*keypair|oauth_creds)\.(json|ya?ml|toml)$", r"/secrets\.enc$",
    r"/(\.secrets|\.dev-credentials[^/]*|[^/]*credentials[^/]*\.local|[._]netrc|\.pgpass|\.pypirc|\.git-credentials|\.vault-token)$", r"/(\.mcp|mcp_config)\.json$", r"/\.claude\.json[^/]*$", r"/\.codex/config\.toml[^/]*$",
    # the stores of installed programs
    r"/\.aws/(credentials|config)$", r"/\.kube/config$", r"/\.docker/config\.json$", r"/(gh|github cli)/hosts\.yml$", r"/gcloud/(credentials\.db|legacy_credentials/.*)$",
    r"/(\.codex|\.config|\.local|appdata(?!/local/temp/)|application support)/(.*/)?(auth|tokens?|[^/]*-token)\.json$", r"/codex-accounts/.*/auth\.json$", r"/\.(vercel/auth\.json|supabase/access-token)$", r"/\.mcp-auth/",
    r"^" + re.escape(HOME) + r"/\.npmrc$", r"/\.orca/(bot-tool-credentials|google|linear-tokens)(/|$)", r"\.sealed$",
    # browser profiles
    r"/(login data|local state)[^/]*$", r"/(network|default|profile [^/]*)/cookies[^/]*$", r"/(key4\.db|logins\.json|cookies\.sqlite[^/]*)$",
    # plasma's own
    r"/\.plasma/(credentials|state/profile-settings)(/|$)", r"/stack/config/secrets[^/]*$")), re.I)

# The programs that show a file named after them. A program that is not here reads its own files and runs.
READERS = set("cat bat head tail less more grep egrep fgrep rg ag sed awk gawk sort uniq cut base64 base32 xxd od hexdump strings nl tac rev paste diff cmp comm join "
              "fold fmt column tr jq yq get-content gc type select-string sls import-csv import-clixml".split())
PATTERN_FIRST = set("grep egrep fgrep rg ag sed awk gawk jq yq tr select-string sls".split())  # the first word is a pattern, not a file
COPIES = set("cp mv ln copy move copy-item move-item cpi mi".split())
INTERPRETER = re.compile(r"^(python[\d.]*|py|node|deno|bun|ruby|perl|php)$")
SHELLS = set("bash sh zsh dash powershell pwsh cmd wsl eval".split())
WRAPPERS = set("sudo env time nohup command exec timeout then do else if while until ! {".split())
SWITCH = "the switch itself"
# The commands that print a login itself.
TOKENS = re.compile(r"^(gh auth token|git credential(-\S+)? (fill|get)|claude mcp get)\b")
# A file opened to be read, in code: `open(".env")`, `readFileSync(".env")`, `Path(".env").read_text()`, `[IO.File]::ReadAllText(".env")`.
OPENED = re.compile(r"""\b(?:open|readFile(?:Sync)?|ReadAll\w+|ReadLines|file_get_contents|File\.read|Path)\s*\(\s*[rbfu]?["']([^"'\n]+)["'](?!\s*,\s*["'][wax])(?!\)\s*\.(?:exists|is_file|stat|write))""")
HEREDOC = re.compile(r"([^\n;|&]*)<<-?\s*([\"']?)(\w+)\2([^\n]*)\n(.*?)(?:^[ \t]*\3[ \t]*$|\Z)", re.S | re.M)


def full(word, cwd):
    """The word as a whole path with `/`: `~`, $HOME, Git Bash's `/c/` and a path from `cwd` resolved."""
    w = re.sub(r"^(~|\$HOME|\$\{HOME\}|%USERPROFILE%|\$env:USERPROFILE)(?=[/\\]|$)", lambda m: HOME, word.strip("\"'"), flags=re.I).replace("\\", "/")
    w = re.sub(r"^/([a-zA-Z])(?=/|$)", r"\1:", w) if os.name == "nt" else w
    return w if re.match(r"([a-zA-Z]:)?/", w) else os.path.normpath(os.path.join(cwd, w)).replace("\\", "/")


def named(path):
    return any(NAMES.search(p) and not OPEN.search(p) for p in {path.replace("\\", "/"), os.path.realpath(path).replace("\\", "/")})


def sensitive(word, cwd, most=False):
    """Whether the word names a sensitive file: as written, through a link, or as a `*` pattern that finds one (`most`: finds mostly such files)."""
    path = full(word, cwd)
    found = list(itertools.islice(glob.iglob(path), 200)) if re.search(r"[*?\[]", path) else []
    hits = sum(map(named, found or [path]))
    return hits * 2 > len(found) if most and found else hits > 0


def opened(code, cwd):
    return next((m.group(1) for m in OPENED.finditer(code) if sensitive(m.group(1), cwd)), None)


def stages(cmd):
    """The commands of a line, each a list of words."""
    try:
        lx = shlex.shlex(cmd, posix=True, punctuation_chars=";&|()<>\n")
        lx.whitespace, lx.commenters, lx.whitespace_split = " \t\r", "", True
        words = list(lx)
    except ValueError:  # an open quote
        words = cmd.split()
    out = [[]]
    for w in words:
        if w and set(w) <= set(";&|()\n"):
            out.append([])
        else:
            out[-1].append(w)
    return [s for s in out if s]


def shown(cmd, cwd, windows=False, depth=0):
    """The sensitive file (or login) this command shows, or None. `windows`: PowerShell or cmd runs it, where `\\` is a separator."""
    if windows:
        hit = opened(cmd, cwd)
        if hit:
            return hit
        cmd = cmd.replace("\\", "/")
    code = []

    def body(m):  # a heredoc is text, or the code of the interpreter it goes to
        verb = re.split(r"[/\\]", (m.group(1).split() or [""])[0])[-1]
        if INTERPRETER.match(verb):
            code.append(m.group(5))
        elif verb in SHELLS and depth < 3:
            code.append(None if not shown(m.group(5), cwd, False, depth + 1) else "open('.env')")
        return m.group(1) + m.group(4) + "\n"
    text = HEREDOC.sub(body, cmd)
    hit = next(filter(None, (opened(c, cwd) for c in code if c)), None)
    if hit:
        return hit
    values, inner = {}, []
    # What `$(...)` gives goes to a program or a variable, so it is shown only behind echo or printf, or alone.
    if not windows:
        text = re.sub(r"\$\(([^()]*)\)", lambda m: inner.append(m.group(1)) or "__%d__" % (len(inner) - 1), text)
    for words in stages(text):
        hit = stage(words, cwd, values, windows, depth)
        if not hit and (words[0] in ("echo", "printf") or re.match(r"__\d+__$", words[0])):
            hit = next(filter(None, (shown(inner[int(n)], cwd, False, depth + 1) for w in words for n in re.findall(r"__(\d+)__", w) if depth < 3 and int(n) < len(inner))), None)
        if hit:
            return hit
        if words[0] == "cd" and len(words) > 1:
            cwd = full(words[1], cwd)
    return None


def stage(words, cwd, values, windows, depth):
    """The same for one command. `values` keeps what `NAME=value` and `for NAME in ...` set, for a `$NAME` later in the line."""
    def bad(word, most=False):
        for name, vals in values.items():
            if re.search(r"\$\{?%s\b" % name, word):
                hits = sum(sensitive(re.sub(r"\$\{?%s\b\}?" % name, lambda m: v, word), cwd, most) for v in vals)
                return hits * 2 > len(vals) if most else hits > 0
        return sensitive(word, cwd, most)

    reads = [words[i + 1] for i, w in enumerate(words[:-1]) if w == "<"]
    if any(w in (">", ">>") and words[i - 1] != "2" and bad(words[i + 1]) for i, w in enumerate(words[:-1])):
        return None  # it goes into such a file, not to the agent
    words = [w for i, w in enumerate(words) if not (w and set(w) <= set("<>")) and not (i and words[i - 1] and set(words[i - 1]) <= set("<>"))]
    if words[:1] == ["for"] and "in" in words:
        values[words[1]] = words[3:]
        return None
    while words and (words[0].lower() in WRAPPERS or re.match(r"\w+=|-|\d+[smh]?$", words[0])):
        m = re.match(r"(\w+)=(.*)$", words[0], re.S)
        if m:
            values[m.group(1)] = [m.group(2)]
        words = words[1:]
    verb = re.sub(r"\.(exe|cmd|bat)$", "", re.split(r"[/\\]", words[0])[-1].lower()) if words else ""
    args = words[1:]
    line = " ".join([verb] + args)
    if verb in READERS or verb in ("", "done", "read"):
        hit = next((w for w in reads if bad(w)), None)
        if hit:
            return hit
    if TOKENS.match(line) and "--help" not in args:
        return line
    if re.match(r"plasma(\.py)? secrets off\b", re.sub(r"^(python[\d.]*|py)( -\S+)* \S*(?=plasma )", "", line)):
        return SWITCH
    if INTERPRETER.match(verb):
        return opened(" ".join(args), cwd)
    if verb in SHELLS and depth < 3:
        inner = args[next((i + 1 for i, a in enumerate(args) if re.match(r"(-|//?)(\w*c|command)$", a, re.I)), 0):] if verb != "wsl" else [a for a in args if a not in ("-e", "--")]
        return shown(" ".join(inner), cwd, windows or verb in ("powershell", "pwsh", "cmd"), depth + 1) if inner else None
    if verb == "git":
        sub = next((a for a in args if a in ("show", "diff", "log", "cat-file", "blame", "grep")), None)
        if not sub or any(re.match(r"--(stat|name-only|name-status|numstat|shortstat|quiet)", a) or a == "-l" for a in args) \
                or (sub == "log" and not any(a in ("-p", "-u", "--patch") or a.startswith("-L") for a in args)):
            return None
        args = args[args.index(sub) + (2 if sub == "grep" else 1):]
        args = [a.split(":", 1)[1] if re.match(r"[^/\\:]{2,}:[^/\\]", a) else a for a in args]
    elif verb == "find":
        return line if re.search(r" -exec(dir)? (%s) " % "|".join(sorted(READERS)), line) and any(bad(a) for a in args) else None
    elif verb in COPIES:
        files = [a for a in args if not a.startswith("-")]
        to = files[-1] if len(files) > 1 else "."
        # A copy that is still such a file, or lies in a folder under its own name, stays closed.
        return None if bad(to) or to.endswith(("/", ".")) or os.path.isdir(full(to, cwd)) else next((a for a in files[:-1] if bad(a)), None)
    elif verb not in READERS:
        return None
    if verb in PATTERN_FIRST:
        if any(re.match(r"-[a-zA-Z]*[clqL][a-zA-Z]*$|--(count|quiet|files)", a) for a in args) and "grep" in verb + ("grep" if verb == "rg" else ""):
            return None  # it counts or names, and shows no line
        if not any(re.match(r"(-[ef]|--regexp|(?i:-pattern))", a) for a in args):
            first = next((i for i, a in enumerate(args) if not a.startswith("-")), len(args))
            args = args[:first] + args[first + 1:]
    return next((a for a in args if not a.startswith("-") and bad(a, most="grep" in verb or verb == "rg")), None)


def judge(call):
    """The sensitive file a payload would show, or None."""
    cwd = call.get("cwd") or os.getcwd()
    if "toolCall" in call:
        tool, given = call["toolCall"].get("name"), call["toolCall"].get("args") or {}
        if tool == "run_command":
            return shown(str(given.get("CommandLine") or ""), given.get("Cwd") or cwd, os.name == "nt")
        paths = [] if re.match(r"write|edit|replace|create", tool or "") else [
            p for k, v in given.items() if re.search(r"(path|file|directory|uri)s?$", k, re.I) for p in (v if isinstance(v, list) else [v])]
        return next((p for p in paths if isinstance(p, str) and p and sensitive(p, cwd)), None)
    tool, given = call.get("tool_name"), call.get("tool_input") or {}
    if tool in ("Bash", "PowerShell", "Monitor", "exec_command", "shell"):
        cmd = given.get("command") or given.get("cmd") or ""
        # Codex (its payload has a turn_id) runs a command in PowerShell on Windows.
        return shown(shlex.join(cmd) if isinstance(cmd, list) else str(cmd), given.get("workdir") or cwd, tool == "PowerShell" or (os.name == "nt" and "turn_id" in call))
    path = str(given.get("file_path") or given.get("path") or "")
    if path and sensitive(path, cwd):
        return path
    pattern = str(given.get("glob") or "") if tool == "Grep" else ""
    return pattern if pattern and not pattern.startswith("!") and not re.match(r"[*/]*(\.\w+)?$", pattern) and sensitive(os.path.join(path, pattern), cwd) else None


def switched_off():
    try:
        with open(OFF, encoding="utf-8") as fh:
            until = fh.read().strip()
    except OSError:
        return False
    return until == "stay" or (until.replace(".", "", 1).isdigit() and time.time() < float(until))


def main():
    call = json.loads(sys.stdin.buffer.read().decode("utf-8", "replace"))
    hit = judge(call)
    if hit != SWITCH and hit and switched_off():
        hit = None
    why = "" if not hit else (
        "plasma: this would show a sensitive file or login (%s), which agents do not see. Do not read it another way. A program that needs it can load it itself, and "
        "`ls` or `test -f` says whether it is there. If you need to see it, ask the person to run `plasma secrets off` in their own terminal." % hit[:120])
    if "toolCall" in call:
        print(json.dumps({"decision": "deny", "reason": why} if hit else {"decision": "allow"}))
    elif hit:
        sys.stderr.write(why + "\n")
        sys.exit(2)


if __name__ == "__main__":
    main()
