#!/usr/bin/env python3
"""sensitive_files.py: an agent does not see sensitive files. One hook before a tool call and one list (NAMES), for every agent.

It refuses a call that shows such a file: a file tool on it, or a shell command whose program prints it. It refuses nothing else. A text that
names the file, a search pattern, a look whether it exists, a template (`.env.example`) and a program that reads its own `.env` all run.

It stops accidents. A fault in it must not stop every agent, so it never refuses a call it could not judge; `plasma doctor` runs it on a canary.
Left open: a value loaded into the environment and printed later in the line, a value with a space that the shell names in its own error, and a
file name that goes through a loop, a filter or a list before it is read.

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
OFF = os.path.join(os.path.expanduser("~"), ".plasma", "state", "sensitive-files-off.json")  # {"until": the time it ends, or "stay"}

# Compared without case with a whole path, `/` as the separator. OPEN is looked at first: what it matches is no secret.
OPEN = re.compile(r"[._-](example|sample|template|dist)(\.(?!local$)[a-z]+)?$|/(example|sample|template)\.env$|\.pub$|/node_modules/|/site-packages/", re.I)
NAMES = re.compile("|".join((
    r"/\.env([._-][^/]*|\d[^/]*)?$", r"/[^/]+\.env$", r"/\.envrc$", r"/\.dev\.vars[^/]*$",
    # keys and certificates that hold one
    r"\.(pem|key|p12|pfx|ppk|jks|keystore|kdbx)$", r"/id_(rsa|dsa|ecdsa|ed25519)$", r"/\.ssh/(?!config$|known_hosts|authorized_keys)[^/]+$",
    # login files by their name, in a project too
    r"/([^/]*credentials|client_secret[^/]*|secrets?|[^/]*keypair|oauth_creds)\.(json|ya?ml|toml)$", r"/service[-_]account[^/]*\.json$", r"/secrets\.enc$",
    r"/(\.secrets|\.dev-credentials[^/]*|[^/]*credentials[^/]*\.local|[._]netrc|\.pgpass|\.pypirc|\.git-credentials|\.vault-token)$", r"/(\.mcp|mcp_config)\.json$", r"/\.claude\.json[^/]*$", r"/\.codex/config\.toml[^/]*$",
    # the stores of installed programs
    r"^" + re.escape(HOME) + r"/(\.(aws|ssh|kube|docker|supabase|vercel|mcp-auth|config/(gh|gcloud))|appdata/roaming/(gcloud|com\.vercel\.cli|github cli))$", r"/\.aws/(credentials|config)$", r"/\.kube/config$", r"/\.docker/config\.json$", r"/(gh|github cli)/hosts\.yml$", r"/gcloud/(credentials\.db|legacy_credentials/.*)$",
    r"/(\.codex|\.config|\.local|appdata(?!/local/temp/)|application support)/(.*/)?(auth|tokens?|[^/]*-token)\.json$", r"/codex-accounts/.*/auth\.json$", r"/\.(vercel/auth\.json|supabase/access-token)$", r"/\.mcp-auth/",
    r"^" + re.escape(HOME) + r"/\.npmrc$", r"/\.orca/(bot-tool-credentials|google|linear-tokens)(/|$)", r"\.sealed$",
    # browser profiles
    r"/(login data|local state)[^/]*$", r"/(network|default|profile [^/]*)/cookies(-journal)?$", r"/(key4\.db|logins\.json|cookies\.sqlite[^/]*)$",
    # plasma's own
    r"/\.plasma/(credentials|state/profile-settings)(/|$)", r"/stack/config/secrets[^/]*$")), re.I)

# The programs that show a file named after them. A program that is not here reads its own files and runs.
READERS = set("cat bat head tail less more grep egrep fgrep rg ag sed awk gawk sort uniq cut base64 base32 xxd od hexdump strings nl tac rev paste diff cmp comm join "
              "fold fmt column tr jq yq findstr sqlite3 get-content gc type select-string sls import-csv import-clixml".split())
PATTERN_FIRST = set("grep egrep fgrep rg ag sed awk gawk jq yq tr findstr select-string sls".split())  # the first word is a pattern, not a file
VALUES = {"sed": "l", "awk": "Fv", "gawk": "Fv", "git": "SG", "rg": "ABCmgtdMTjrE"}  # the short options whose next word is a value; a search's: ABCmgtd
LONG_VALUES = re.compile(r"--(include|exclude|exclude-dir|glob|iglob|type|type-not|max-count|(after-|before-)?context)$")
LONG_RG = re.compile(r"--(color|colors|sort|sortr|max-depth|max-columns|max-filesize|threads|replace|encoding|engine)$")
QUIET = {"diff": r"-[a-zA-Z]*q|--brief$", "cmp": r"-[a-zA-Z]*s|--(quiet|silent)$"}  # a comparison that says only whether the files differ
INTERPRETER = re.compile(r"^(python[\d.]*|py|node|deno|bun|ruby|perl|php)$")
# A word of perl's or ruby's switches: with `p` or `n` it loops over the files named, with `i` it changes them instead of printing.
LOOPS = re.compile(r"-[acswWtTXl0-9]*[pn]")
IN_PLACE = re.compile(r"-[acnpswWtTXl0-9]*i")
CODE = re.compile(r"-[acnpswWtTXl0-9]*[eE]$")  # the word after it is code, not a file
SHELLS = set("bash sh zsh dash powershell pwsh cmd wsl eval".split())
KEYWORDS = set("then do else elif if while until ! {".split())  # a command stands behind one
LOADERS = set("export local declare readonly".split())  # what they are given goes into the environment, and only `-p` prints it
PASSERS = set("nice xargs".split())  # wrappers that often carry a search for a text, so the switch is theirs only with `plasma` a word of its own
WRAPPERS = set("sudo env time nohup command exec timeout".split()) | KEYWORDS | LOADERS | PASSERS
PRINTS = set("echo printf write-output write-host".split())
# A pipe into one of these shows nothing.
SILENT = set("wc docker podman kubectl ssh ssh-add openssl gpg gh vercel wrangler sha256sum md5sum shasum clip pbcopy xclip wl-copy set-clipboard measure-object out-null".split())
SWITCH = "`plasma secrets off` is the person's to run"
# The commands that print a login itself.
TOKENS = re.compile(r"^(gh auth status\b.* (--show-token\b|-[^-hf\s]*t)|(gh auth token|gcloud auth (print-(access|identity)-token|application-default print-access-token)|"
                    r"aws configure (export-credentials|get (--profile[ =]\S+ )?(\S+\.)?aws_(secret_access_key|session_token))|kubectl config view\b.* --raw|git credential(-\S+)? (fill|get)|claude mcp get)\b)")
# A file opened to be read, in code: `open(".env")`, `readFileSync(".env")`, `Path(".env").read_text()`, `[IO.File]::ReadAllText(".env")`.
OPENED = re.compile(r"""\b(?:open|readFile(?:Sync)?|ReadAll\w+|ReadLines|require|file_get_contents|File\.read|Path(?=\([^)\n]*\)\.(?:read|open)))\s*\(\s*[rbfu]?["']([^"'\n]+)["'](?!\s*,\s*["'][wax])""")
HEREDOC = re.compile(r"(?<!<)<<-?\s*([\"']?)([A-Za-z_]\w*)\1([^\n]*)\n(.*?)^[ \t]*\2[ \t]*$", re.S | re.M)
# Group 1 is what holds a `#` that starts no comment: an escape, a quoted text, a `(#` inside a word (a regex group, an extended glob), a `[[ ... ]]`.
COMMENT = re.compile(r"""(\\.|'[^']*'|"(?:\\.|[^"\\])*"|(?<=[^\s;&|()<>$=])\(#|\[\[(?=\s)(?:\\.|'[^'\n]*'|"(?:\\.|[^"\\\n])*"|(?!\s(?:\]\]|\[\[\s))[^\n'"\\])*\s\]\])"""
                     r"""|(?<![^\s;&|(])#[^\n]*""", re.S)
BRACKET = re.compile(r"""(?<!\S)(\\[()]|'[()]'|"[()]")(?![^\s;&|<>])""")  # `find`'s, which group its names
NEGATED = re.compile(r"""(?<!\S)(\\?!|'!'|"!"|-not)\s+$""")
PRUNED = re.compile(r"\s+-prune\s+-(o|or)(?!\S)")


def full(word, cwd):
    """The word as a whole path with `/`: `~`, $HOME, Git Bash's `/c/` and a path from `cwd` resolved."""
    w = re.sub(r"^(~|\$HOME|\$\{HOME\}|%USERPROFILE%|\$env:USERPROFILE)(?=[/\\]|$)", lambda m: HOME, word.strip("\"'"), flags=re.I).replace("\\", "/")
    w = re.sub(r"^(%|\$env:|\$\{?)(LOCAL)?APPDATA[%}]?(?=/)", lambda m: HOME + "/AppData/" + ("Local" if m.group(2) else "Roaming"), w, flags=re.I)
    w = re.sub(r"^/([a-zA-Z])(?=/|$)", r"\1:", w) if os.name == "nt" else w
    return w if re.match(r"([a-zA-Z]:)?/", w) else os.path.normpath(os.path.join(cwd, w)).replace("\\", "/")


def named(path):
    try:
        real = os.path.realpath(path)
    except OSError:  # a network drive that does not answer
        real = path
    return any(NAMES.search(p) and not OPEN.search(p) for p in {path.replace("\\", "/"), real.replace("\\", "/")})


def sensitive(word, cwd, most=False):
    """Whether the word names a sensitive file: as written, through a link, or as a `*` pattern that finds one (`most`: finds mostly such files,
    templates not counted)."""
    path = full(word, cwd)
    found = list(itertools.islice(glob.iglob(path), 200)) if re.search(r"[*?\[]", path) else []
    found = [x for x in found if not OPEN.search(x.replace("\\", "/"))]
    hits = sum(map(named, found or [path]))
    return hits * 2 > len(found) if most and found and not named(os.path.dirname(path)) else hits > 0


def opened(code, cwd):
    return next((m.group(1) for m in OPENED.finditer(code) if sensitive(m.group(1), cwd)), None)


def globbed(pattern):
    """Whether a search's file pattern (`.env`, `**/*.env`, `.env*`, `*.{pem,key}`) is made for sensitive files."""
    m = re.match(r"(.*)\{([^{}]*)\}(.*)$", pattern)
    each = [m.group(1) + x + m.group(3) for x in m.group(2).split(",")] if m else [pattern]
    return not pattern.startswith("!") and any(named("/" + p.replace("**/", "").replace("*", x)) for p in each for x in ("", "x", ".x"))


def program(word):
    return re.sub(r"\.(exe|cmd|bat)$", "", re.split(r"[/\\]", word)[-1].lower())


def stages(cmd):
    """The commands of a line: [(its words, the program its output is piped into or None, the program whose brackets it stands in)]."""
    try:
        lx = shlex.shlex(cmd, posix=True, punctuation_chars=";&|()<>\n")
        lx.whitespace, lx.commenters, lx.whitespace_split = " \t\r", "", True
        words = list(lx)
    except ValueError:  # an open quote
        words = re.findall(r"[^\s;&|()]+|[;&|()\n]+", cmd)
    out = [([], "", None)]
    for w in words:
        if w and set(w) <= set(";&|()\n"):
            out.append(([], w, program(out[-1][0][0]) if w == "(" and out[-1][0] else None))
        else:
            out[-1][0].append(w)
    out = [s for s in out if s[0]]
    return [(s, program(n[0][0]) if n and n[1] in ("|", "|&") else None, bracket) for (s, _, bracket), n in zip(out, out[1:] + [None])]


def to_file(words):
    """The files the output of a command goes into: `>` of the first descriptor, or `&>` of both."""
    return [words[i + 1] for i, w in enumerate(words[:-1]) if w in ("&>", "&>>") or w in (">", ">>") and (words[i - 1] == "1" or not re.match(r"\d$", words[i - 1]))]


def loads(words):
    """Whether what `$(...)` gives goes into the environment and is not printed: `export` and the like without `-p`, or `env` before a program
    that does not print it. `env $(...)` alone prints it."""
    words = words[next((i for i, w in enumerate(words) if w not in KEYWORDS), len(words)):]
    if words[:1] == ["env"]:
        subs = [i for i, w in enumerate(words) if re.match(r"__\d+__$", w)]
        run = next((program(w) for w in words[subs[-1] + 1:] if not re.match(r"-|\w+=", w)), "") if subs else ""
        return run not in ("", "env", "printenv", "set")
    return bool(words) and words[0] in LOADERS and not any(re.match(r"-[a-zA-Z]*p", w) for w in words)


def ungrouped(text):
    """The line without the brackets that group `find`'s names, which end no command, and without a group that `find` leaves out as a whole:
    behind `!` or `-not`, or pruned before `-o`."""
    out, marks, last = "", [], 0
    for m in BRACKET.finditer(text):
        out, last = out + text[last:m.start()], max(last, m.end())
        if "(" in m.group():  # whether `!` stands before it is read in the line: in `out`, a bracket taken away may have stood between
            marks.append((len(out), NEGATED.search(text, 0, m.start())))
        elif marks:
            at, negation = marks.pop()
            negated, pruned = negation and NEGATED.search(out, 0, at), PRUNED.match(text, last)
            if negated or pruned:
                out, last = out[:negated.start() if negated else at], pruned.end() if pruned else last
    return out + text[last:]


def listed(words, bad):
    """Whether the words of a `find` or an `ls` name a sensitive file that it does not leave out (`! -name`, `-not`, `-prune`)."""
    return any(not ({"!", "-not"} & set(words[max(0, i - 2):i]) or words[i + 1:i + 3] in (["-prune", "-o"], ["-prune", "-or"])) and (bad(a) or globbed(a))
               for i, a in enumerate(words))


def shown(cmd, cwd, windows=False, depth=0, held=()):
    """The sensitive file (or login) this command shows, or None. `windows`: PowerShell or cmd runs it, where `\\` is a separator.
    `held`: what a variable took from such a file, {its name: the file}."""
    hits = []
    if windows:
        hits.append("::Read" in cmd and opened(cmd, cwd))
        cmd = re.sub(r"\\(?!\")", "/", cmd)

    def body(m):  # a heredoc is text, or the code of the interpreter it goes to
        head = re.findall(r"'[^']*'|\"[^\"]*\"|\S+", re.split(r"[\n;|&]", cmd[max(0, m.start() - 2000):m.start()])[-1])
        verb = next((program(w) for w in (h.strip("\"'") for h in head) if program(w) in SHELLS or INTERPRETER.match(program(w))), "")
        if INTERPRETER.match(verb):
            hits.append(opened(m.group(4), cwd))
        elif verb in SHELLS and depth < 3:
            hits.append(shown(m.group(4), cwd, False, depth + 1))
        return m.group(3) + "\n"
    text = COMMENT.sub(lambda m: m.group(1) or "", HEREDOC.sub(body, cmd))
    if any(hits):
        return next(filter(None, hits))
    text = re.sub(r"(?<!\\)((?:\\\\)*)\\\r?\n", r"\1 ", text)  # the line goes on; after the comments, since one does not
    if re.search(r"\bfind\b", text):  # a grep pattern keeps its brackets
        text = ungrouped(text)
    values, inner, held = {}, [], dict(held)

    def taken(m):  # what `$(...)` gives goes to a program or a variable, so it is shown only behind echo and the like, or alone
        if m.group(0)[0] == "'":
            return m.group(0)
        inner.append(next(filter(None, m.groups()), ""))
        return "__%d__" % (len(inner) - 1)
    text = re.sub(r"'[^'\n]*'|" + (r"(?:\$|(?<==)|(?<== ))\(([^()]*)\)" if windows else r"\$\(([^()]*)\)|(?<!\\)`([^`\n]*)`"), taken, text)
    piped = False  # names of sensitive files come to this stage's `xargs` through the pipe
    for words, into, bracket in stages(text):
        words = words + ["./.env"] * piped  # written as a path, so that yq does not take it for an expression
        piped = into == "xargs" and any(program(w) in ("find", "ls") for w in words) and listed(words, lambda w: sensitive(w, cwd))
        hit = stage(words, cwd, values, windows, depth)
        within = [shown(inner[int(n)], cwd, windows, depth + 1, held) for w in words for n in re.findall(r"__(\d+)__", w) if depth < 3 and int(n) < len(inner)]
        if SWITCH in [hit] + within:
            return SWITCH
        first = next((w for w in words if w.lower() not in WRAPPERS and w[:1] != "-"), "")
        m = re.match(r"\$(?:env:)?(\w+)(=?)|(\w+)=", first, re.I)
        if m and (m.group(2) or m.group(3) or words[1:2] == ["="]):  # `x=$(...)`, `$x = ...`: it shows nothing yet
            held[(m.group(1) or m.group(3)).lower()], hit = next(filter(None, [m.group(1) and hit] + within), None), None if m.group(1) else hit
        elif not hit and not (windows and bracket and bracket not in PRINTS):  # a printing program, or a value alone, which PowerShell shows (`if ($x)` does not)
            line = "" if loads(words) else first if re.match(r"__\d+__$|\$", first) or windows and " " in first else " ".join(words) if first.lower() in PRINTS and not to_file(words) else ""
            hit = next((h for h in within if h and "__" in line), None) or next((held[n.lower()] for n in re.findall(r"(?i)\$(?:env:|\{)?(\w+)\b(?!:?\+)", line) if held.get(n.lower())), None)
        if hit and into not in SILENT:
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

    m = re.match(r"\$[\w:]+(=?)(.*)$", words[0], re.S)
    if m and (m.group(1) or words[1:2] == ["="]):  # PowerShell's `$x = ...`
        words = [m.group(2)] * bool(m.group(2)) + words[1 if m.group(1) else 2:]
    first = program(next((w for w in words if not re.match(r"\w+=", w)), ""))
    if re.search(r"\bplasma(\.py)?\b.* secrets\b.*\boff\b", " ".join(words)) and (
            first in {"plasma"} | WRAPPERS - PASSERS or INTERPRETER.match(first) or first in PASSERS and "plasma" in map(program, words)):
        return SWITCH
    reads = [words[i + 1] for i, w in enumerate(words[:-1]) if w == "<"]
    if any(f == "/dev/null" or bad(f) for f in to_file(words)):
        return None  # it goes into such a file, or nowhere, not to the agent
    words = [w for i, w in enumerate(words) if not (w and set(w) <= set("<>")) and not (i and words[i - 1] and set(words[i - 1]) <= set("<>"))]
    if words[:1] == ["for"] and words[2:3] == ["in"] and words[1].isidentifier():
        values[words[1]] = words[3:]
        return None
    wrapped = bool(words) and words[0].lower() in WRAPPERS
    while words and (words[0].lower() in WRAPPERS or re.match(r"\w+=|-|\d+[smh]?$", words[0])):
        m = re.match(r"(\w+)=(.*)$", words[0], re.S)
        if m:
            values[m.group(1)] = [m.group(2)]
        words = words[1:]
    if wrapped:  # `sudo -u NAME cat FILE`
        known = READERS | SHELLS | {"git", "find", "gh", "claude", "gcloud", "aws", "kubectl"}
        words = words[next((i for i, w in enumerate(words) if program(w) in known or INTERPRETER.match(program(w))), 0):]
    verb = program(words[0]) if words else ""
    args = words[1:]
    line = " ".join([verb] + args)
    if verb in READERS or verb in ("", "done", "read"):
        hit = next((w for w in reads if bad(w)), None)
        if hit:
            return hit
    if TOKENS.match(line) and "--help" not in args:
        return line
    if INTERPRETER.match(verb):
        loops = verb in ("perl", "ruby") and any(map(LOOPS.match, args)) and not any(map(IN_PLACE.match, args))
        printed = [a for was, a in zip([""] + args, args) if a[:1] != "-" and not CODE.match(was)] + reads if loops else args if "json.tool" in args else []
        return next((a for a in printed if bad(a)), None) or opened(" ".join(args), cwd)
    if verb in SHELLS and depth < 3:
        inner = args[next((i + 1 for i, a in enumerate(args) if re.match(r"(-|//?)(\w*c|command)$", a, re.I)), 0):] if verb != "wsl" else [a for a in args if a not in ("-e", "--")]
        return shown(" ".join(inner), cwd, windows or verb in ("powershell", "pwsh", "cmd"), depth + 1) if inner else None
    if verb == "git":
        sub = next((a for a in args if a in ("show", "diff", "log", "cat-file", "blame", "grep")), None)
        if not sub or any(re.match(r"--(stat|name-only|name-status|numstat|shortstat|quiet)", a) or a == "-l" for a in args) \
                or (sub == "log" and not any(a in ("-p", "-u", "--patch") or a.startswith("-L") for a in args)):
            return None
        args = [a for a in args[args.index(sub) + 1:] if not re.match(r":(!|\^|\(exclude\))", a)]
        if sub == "grep":
            verb = sub
        else:
            args = [a.rsplit(":", 1)[1] if ":" in a and not re.match(r"[a-zA-Z]:[/\\]", a) else a for a in args]
    elif verb == "find":
        at = next((i for i, a in enumerate(args) if re.match(r"-(exec|ok)(dir)?$", a)), None)
        if at is None:
            return None
        hit = listed(args[:at], bad)
        run = ["./.env" if hit and w == "{}" else w for w in args[at + 1:] if w != "+"]
        return stage(run, cwd, values, windows, depth) if run else None
    elif verb not in READERS:
        return None
    search = "grep" in verb or verb == "rg"
    if search and any(re.match(r"-[a-zA-Z]*[clq%s][a-zA-Z]*$|--(count|quiet|files)" % ("" if verb == "rg" else "L"), a) for a in args):
        return None  # it counts or names, and shows no line
    if verb == "sed" and any(re.match(r"-[nErs]*i|--in-place", a) for a in args):
        return None  # it changes the file
    if verb in QUIET and any(re.match(QUIET[verb], a) for a in args):
        return None
    files, pattern, words = [], verb not in PATTERN_FIRST, iter(args)
    for a in words:
        m = re.match(r"(-g|--i?glob|--include)=?(.*)$", a) if search else None
        if m:
            value = m.group(2) or next(words, "")
            if globbed(value):
                return value
        elif re.match(r"(?i)-(literal)?path$", a):
            files.append(next(words, ""))
        elif verb in PATTERN_FIRST and re.match(r"(-[a-zA-Z]*[ef]|--regexp|(?i:-pattern))$", a):
            pattern = next(words, "") is not None
        elif verb in PATTERN_FIRST and re.match(r"-e.|--(regexp|expression|file)=", a):
            pattern = True
        elif verb == "jq" and a in ("--arg", "--argjson"):
            next(words, None), next(words, None)  # a name and its value
        elif verb == "yq" and not pattern and a in ("e", "eval", "ea", "eval-all"):
            continue  # yq's subcommand, before the expression
        elif a.startswith("-"):
            if re.match(r"-[a-zA-Z]*[%s]$" % VALUES.get(verb, "ABCmgtd" if search else "-"), a) or search and LONG_VALUES.match(a) or verb == "rg" and LONG_RG.match(a):
                next(words, None)
        elif pattern or verb == "yq" and bad(a) and (any(map(os.path.isfile, [full(a, cwd), *glob.iglob(full(a, cwd))]))  # yq's own rule: a file there is a file
                                                     or not re.search(r"[|()\[\]]|(^|\s)\.(?!\.?/)", a)):  # else yq takes a file with no expression before it
            files.append(a)
        else:
            pattern = True
    return next((a for a in files if bad(a, most=search)), None)


def judge(call):
    """The sensitive file a payload would show, or None."""
    cwd = call.get("cwd") or os.getcwd()
    if "toolCall" in call:
        tool, given = call["toolCall"].get("name"), call["toolCall"].get("args") or {}
        if tool == "run_command":
            return shown(str(given.get("CommandLine") or ""), given.get("Cwd") or cwd, os.name == "nt")
        words = lambda key: [p for k, v in given.items() if re.search(key, k, re.I) for p in (v if isinstance(v, list) else [v]) if isinstance(p, str) and p]
        if re.search(r"write|edit|replace|create|list|find", tool or ""):
            return None
        return next((p for p in words(r"(path|file|directory|uri)s?$") if sensitive(p, cwd)), None) or next(filter(globbed, words("^includes$")), None)
    tool, given = call.get("tool_name"), call.get("tool_input") or {}
    if tool in ("Bash", "PowerShell", "Monitor"):  # Codex (its payload has a turn_id) runs its Bash in PowerShell on Windows
        return shown(str(given.get("command") or ""), cwd, tool == "PowerShell" or (os.name == "nt" and "turn_id" in call))
    path = str(given.get("file_path") or given.get("path") or "")
    if path and sensitive(path, cwd):
        return path
    pattern = str(given.get("glob") or "") if tool == "Grep" else ""
    return pattern if pattern and globbed(pattern) else None


def switched_off():
    try:
        with open(OFF, encoding="utf-8") as fh:
            until = json.load(fh)["until"]
        return until == "stay" or time.time() < until
    except (OSError, ValueError, KeyError, TypeError):
        return False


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
