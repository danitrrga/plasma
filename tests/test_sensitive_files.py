#!/usr/bin/env python3
"""hooks/sensitive_files.py: what it refuses, what has to run, for each kind of agent, and the switch. Plain script; toy files in a toy home.

Red against the code before it (the engine without the hook): every line of REFUSED ran, since no rule named the file. RUNS holds, beside the
ordinary look at such a file, the kinds of harmless commands the command guard refused in daily use, with neutral names."""
import json
import os
import subprocess
import sys
import tempfile
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HOOK = os.path.join(ROOT, "hooks", "sensitive_files.py")
TOY = os.path.realpath(tempfile.mkdtemp(prefix="plasma-sensitive-"))
HOME, APP = os.path.join(TOY, "home"), os.path.join(TOY, "home", "code", "app")
os.environ.update(HOME=HOME, USERPROFILE=HOME)
os.environ.pop("CODEX_HOME", None)  # a terminal of Orca sets it
sys.path.insert(0, os.path.join(ROOT, "hooks"))
sys.dont_write_bytecode = True
FAILS, COUNT = [], [0]


def check(name, ok, got=""):
    COUNT[0] += 1
    if not ok:
        FAILS.append(name)
        print("FAIL %s %s" % (name, got))


def seed(rel, text="KEY=toy\n", base=APP):
    path = os.path.join(base, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)


for rel in (".env", ".env.local", ".env.example", "sub/.env", "a.json", "b.json", "c.json", "secrets.json", "README.md", "src/app.py", "docs/x.md"):
    seed(rel)
seed(".codex/auth.json", base=HOME)
seed("stack/config/plasma.json", "{}", HOME)
import sensitive_files as hook  # noqa: E402  after HOME is the toy

# ------------------------------------------------------------------ names
CLOSED = """.env .env.local .env.production .env.prod .env_prod .env2 .env.backup .env.example.local .env.sample.local prod.env sub/.env .envrc .dev.vars server.pem private.key cert.p12 cert.pfx work.ppk
store.jks vault.kdbx credentials.json google_credentials.json client_secret_1.json service-account.json service_account.json secrets.json secrets.yaml secret.toml .secrets e2e-credentials.local .dev-credentials.local
.netrc _netrc .pgpass .pypirc .git-credentials .mcp.json .agents/mcp_config.json .codex/config.toml
~/.claude.json ~/.claude.json.bak ~/.claude/.credentials.json ~/.claude/backups/.claude.json.backup.17 ~/.claude/sessions/1.abc.key ~/.codex/auth.json ~/.config/tool/auth.json ~/.config/tool/credentials.json
~/.config/gh/hosts.yml ~/.ssh/id_ed25519 ~/.ssh/work_key ~/.ssh/google.ppk ~/.aws/credentials ~/.aws/config ~/.kube/config ~/.docker/config.json ~/.npmrc ~/.vercel/auth.json ~/.supabase/access-token ~/.mcp-auth/x/tokens.json
~/.orca/google/client.enc ~/.orca/linear-tokens/a ~/.plasma/credentials/secrets.json ~/.plasma/state/profile-settings/app/p.mcp.json ~/stack/config/secrets.json ~/.gemini/config/mcp_config.json
~/AppData/Roaming/gcloud/credentials.db ~/AppData/Roaming/com.vercel.cli/Data/auth.json ~/AppData/Roaming/orca/codex-accounts/1/h/auth.json ~/AppData/Roaming/app/Network/Cookies ~/AppData/Roaming/app/Network/Cookies-journal
~/.config/google-chrome/Default/Cookies ~/.mozilla/firefox/x.default/key4.db ~/.mozilla/firefox/x.default/logins.json""".split() + [
    "~/AppData/Roaming/GitHub CLI/hosts.yml", "~/AppData/Local/Google/Chrome/User Data/Default/Login Data", "~/AppData/Local/Google/Chrome/User Data/Local State", "~/Library/Application Support/tool/auth.json"]
READABLE = """.env.example .env.sample .env.test.example .env.template clients.example.env example.env .npmrc ca.crt id_ed25519.pub tokens.json auth.json locales/en/auth.json src/cookies.ts src/cookies/index.ts src/network/cookies.ts k8s/service-account.yaml
src/environment.ts src/env.ts src/keyboard.key.ts docs/credentials.md docs/secrets.md src/secrets.py package.json tsconfig.json shop.claude.json node_modules/x/test/server.key config/app.toml .claude/settings.json
~/.ssh/config ~/.ssh/known_hosts ~/.ssh/id_ed25519.pub ~/.codex/hooks.json ~/.claude/settings.json ~/stack/config/plasma.json ~/.config/gh/config.yml""".split()
# The homes Orca builds for Codex, apart from the file name: written together they read as a person's home to `plasma lint`.
ORCA_HOMES = ("~/orca-data/codex-accounts/a1/home", "~/orca-data/codex-runtime-home/home")
CLOSED += [home + "/config.toml" for home in ORCA_HOMES] + [ORCA_HOMES[0] + "/config.toml.bak", ORCA_HOMES[1] + "/auth.json"]
READABLE += [ORCA_HOMES[1] + "/hooks.json", ORCA_HOMES[1] + "-of-mine/config.toml"]
for want, names in ((True, CLOSED), (False, READABLE)):
    for name in names:
        got = hook.judge({"tool_name": "Read", "tool_input": {"file_path": name}, "cwd": APP})
        check("Read %s is %s" % (name, "refused" if want else "read"), bool(got) == want, got)

# ------------------------------------------------------------------ commands: (tool, command)
B, P = "Bash", "PowerShell"
REFUSED = [(B, c) for c in (
    "cat .env", "head -5 .env", "less .env", "grep KEY .env", "grep -n -E 'KEY|TOKEN' .env", "sed -n 1p .env", "sed -E 's/=.*/=x/' .env", "awk 1 .env", "sort .env", "base64 .env", "xxd .env", "diff .env .env.example",
    "cat < .env", "cat ./.env", "cat \"$PWD/.env\"", "cat .e*", "cat .env*", "cat sub/../.env", "cd sub && cat .env", "(cd sub; cat .env)", "/usr/bin/cat .env", "sudo cat .env", "timeout 5 cat .env",
    "bash -c 'cat .env'", "sh -lc 'cat .env'", "cmd //c type .env", "powershell -NoProfile -Command \"Get-Content .env\"", "wsl cat .env", "f=.env; cat $f", "for f in a.json .env; do cat \"$f\"; done",
    "while read l; do echo $l; done < .env", "echo \"$(<.env)\"", "echo \"$(cat .env)\"", "grep KEY .env*", "rg KEY .env*", "grep -r . ~/.aws", "python -m json.tool secrets.json", "echo `cat .env`", "sudo -u ada cat .env", "env -u X cat .env", "git show :.env", "git show @:.env",
    "env python3 - <<'E'\nprint(open('.env').read())\nE", "python.exe - <<'E'\nprint(open('.env').read())\nE", "bash <<'E'\ncat .env\nE", "echo \"a << b\"\ncat .env", "find . -name .env -exec cat {} +",
    "git show HEAD:.env", "git log -p -- .env", "git diff .env", "git diff --no-index /dev/null .env", "git grep KEY .env",
    "python -c \"print(open('.env').read())\"", "python - <<'E'\nprint(open('.env').read())\nE", "node -e \"console.log(require('fs').readFileSync('.env','utf8'))\"", "python -c \"from pathlib import Path; print(Path('.env').read_text())\"",
    "cat ~/.codex/auth.json", "cat $HOME/.codex/auth.json", "cat ~/.ssh/id_ed25519", "cat README.md .env", "git status; cat .env", "true && cat .env | head -1",
    "# let's look\ncat .env", "ls # what's here\ncat .env\nls # that's all", "base64 -d <<< abc\ncat .env", "echo $((1<<4))\ncat .env", "git show origin/main:.env.local", "grep -A 3 KEY .env", "grep -e KEY .env", "git grep -n KEY .env",
    "cat .env | head -3", "cat .env | tee copy.txt", "cat .env | python -c 'import sys; print(sys.stdin.read())'",
    "cat .env | env cat", "rg -L KEY .env", "rg -g '.env*' KEY", "rg --glob '.env*' KEY .", "grep --include='.env*' -r KEY .", "grep -eKEY .env", "grep --regexp=KEY .env", "sed -e1p .env", "grep . ~/.ssh/*", "grep -r . ~/.kube",
    "find . -name '.env*' -exec cat {} +", "sudo -u ada git show HEAD:.env", "env -u X python3 -c \"print(open('.env').read())\"", "env -u X bash -c 'cat .env'", "env -u X python3 - <<'E'\nprint(open('.env').read())\nE",
    "git log -L 1,20:.env", "git show :0:.env.local", "# users' files\ncat .env\n# users' end",
    "echo 'env file #1:' && cat .env", "cat '#notes' .env", "echo \"$(cat .env)\"  # that's it", "if true; then echo \"$(cat .env)\"; fi", "x=$(cat .env); echo \"$x\"", "x=`cat .env`\necho \"key: ${x}\"",
    "export K=$(cat .env); echo $K", "f() { local k=$(cat .env); echo \"$k\"; }", "echo \"$(cat .env)\" 2>/dev/null", "ls;# it's\ncat .env\n# that's", "x=$(cat .env); echo \"$(echo $x)\"",
    "find . -name .env -exec grep KEY {} +", "find . -name '.env*' -exec sh -c 'cat \"$1\"' _ {} \\;", "find sub -type f -exec cat .env +", "rg --color never KEY .env", "rg -M 200 KEY .env", "grep --color KEY .env", "git diff -- .env ':!docs'",
    "gh auth token", "gh auth token | cat", "git credential fill", "claude mcp get docs", "echo \"$(gh auth token)\"")] + [(P, c) for c in (
    "Get-Content .env", "cat .env", "type .\\.env", "gc sub\\.env", "Get-Content -Path .env", "Select-String KEY .env", "[IO.File]::ReadAllText(\"$PWD\\.env\")", "Get-Content .e*", "Write-Output \"$(Get-Content .env)\"", "$s = Get-Content .env; $s", "Get-Content .env | Select-Object -First 1", "Get-Content ~/.codex/auth.json | ConvertFrom-Json", "Get-Content .env | select -First 5", "Get-Content secrets.json | fl", "Select-String -Path .env -Pattern KEY",
    "$s = Get-Content .env | ConvertFrom-StringData; Write-Host \"key $($s.KEY)\"", "$s = Get-Content .env; \"$($s)\"", "$t = gh auth token; \"token: $t\"", "$t = (gh auth token); $t",
    "$s = Get-Content .env; Write-Host ($s)", "$s = Get-Content .env; ($s)", "$s = Get-Content .env; Write-Output $s", "$s = Get-Content .env | ConvertFrom-StringData; $s.KEY", "$env:T = gh auth token; $env:T", "$t = gh auth token; Write-Host \"it is $t\"",
    "$s = $(Get-Content .env); $s", "$s=Get-Content .env; $s", "python -c \"print(open(\\\".env\\\").read())\"", "findstr KEY .env",
    "Get-Content $env:APPDATA\\com.vercel.cli\\Data\\auth.json", "gh auth token")]
RUNS = [(B, c) for c in (
    # looks whether it is there, and lists
    "ls -la .env", "test -f .env && echo there", "[ -f .env ] && echo there", "stat .env", "wc -l .env", "git check-ignore -v .env", "git ls-files .env", "find . -name '.env*'", "ls ~/.ssh ~/.codex",
    "for f in .env .npmrc; do [ -e $f ] && echo has $f; done", "python -c \"import os; print(os.path.exists('.env'))\"", "python -c \"from pathlib import Path; print(Path('.env').exists())\"", "git log --oneline -- .env", "git diff --stat -- .env",
    "grep -c KEY .env", "grep -q KEY .env && echo set", "grep -rl KEY .",
    # a program reads its own
    "python src/app.py", "node --env-file=.env src/app.js", "docker compose --env-file .env config -q", "set -a; . ./.env; set +a; node src/app.js", "bash -c 'node src/app.js'", "openssl req -x509 -newkey rsa:2048 -nodes -keyout k.pem -out c.pem",
    "GH_TOKEN=$(gh auth token) mise x zizmor -- zizmor .", "KEY=$(grep ^KEY .env | cut -d= -f2) ./run.sh", "gh auth status", "gh auth token --help", "claude mcp list",
    # makes one
    "cp .env.example .env", "cp ../main/.env .env", "cp .env sub/", "echo NEW=1 >> .env", "rm -f sub/.env.local", "tr -d '\\r' < a.key > b.key", "mv .env .env.old", "cp .env env.backup",
    "python -c \"from dotenv import load_dotenv; from pathlib import Path; load_dotenv(Path('.env'))\"", "cat README.md  # no .env here",
    "'' | sort", "\"\"; ls", "x=''; echo \"$x\"",
    # templates and other files
    "sed -i 's/^PORT=.*/PORT=4000/' .env", "gh auth token | docker login ghcr.io -u x --password-stdin", "cat server.pem | ssh-add -", "cat .env | wc -l",
    "cat .env.example", "diff README.md .env.example", "cat ~/.ssh/config", "cat src/environment.ts docs/credentials.md", "cat *.md", "grep -o name *.json", "for f in *.json; do grep -o name \"$f\"; done",
    # texts and patterns that name one
    "echo 'see .env and ~/.npmrc'", "echo 'run `cat .env` once'", "grep -rn 'process.env' src", "grep -rn '\\.env' README.md src", "grep -rn -v -E 'node_modules|\\.env' src", "sed -n '/\\.env/p' README.md", "rg -n 'secrets.json' docs", "git grep -n process.env", "grep -rn -A 3 process.env src", "rg -t js process.env", "rg -g '*.ts' process.env", "grep -rn -e process.env src", "grep -e '\\.env' .gitignore",
    "grep -r --include '*.ts' '\\.env' src", "rg --type js '\\.env' src", "for [x in a; ls", "grep -r x ~/.claude/projects", "diff -rq a b -x .vercel -x .docker",
    "git log -p -S process.env -- src", "awk -F = '/.env/ {print $1}' README.md", "git commit -m \"title\n\n# let's keep .env\"", "git log --oneline --grep '.env'",
    "git commit -m 'docs: say that .env is read at start'", "gh issue comment 1 --body 'the hook refuses `cat .env` and \\`gh auth token\\`'", "echo 'node_modules\n.env' > .gitignore",
    "cat > note.md <<'E'\nput the key into .env, not .mcp.json; > and rm, credentials/ and `cat ~/.npmrc`\nE", "cat > edit.py <<'E'\nprint(open('.env').read())\nE", "python - <<'E'\nprint('.mcp.json', 'secrets.json')\nE",
    "python3 - <<'EOF'\nnote = 'the app reads its settings (.env), then starts'\nopen('note.md', 'w').write(note)\nEOF",
    "python3 - <<'EOF'\nt = open('README.md').read()\nt = t.replace('x', 'the key file (`.env`), secrets.json and the rest')\nopen('README.md', 'w').write(t)\nEOF",
    # a login or a value goes to a program, a file or a variable, not to the agent
    "\"$HOME/bin/deploy\" --token \"$(gh auth token)\"", "T=$(gh auth token); echo \"$T\" | docker login ghcr.io -u x --password-stdin", "echo \"$(gh auth token)\" | docker login ghcr.io -u x --password-stdin",
    "K=$(grep ^KEY .env | cut -d= -f2); echo \"KEY=$K\" >> sub/.env", "K=$(grep ^KEY .env); [ -n \"$K\" ] && echo set", "K=$(grep ^KEY .env); echo \"${#K} ${K:+set}\"", "T=$(gh auth token) && curl -s -H \"Authorization: Bearer $T\" https://example.com",
    "export T=$(gh auth token); npm publish", "T=$(gh auth token); echo \"$(curl -s -H \"Authorization: Bearer $T\" https://example.com)\"", "x=$(cat .env); echo \"$(echo \"$x\" | wc -l) lines\"",
    # a search or a note beside such a name
    "find src -name '*.ts' -exec grep process.env {} +", "find src -type f -exec grep -n '\\.env' {} \\;", "find . -type f ! -name .env -exec cat {} +", "cat > \"about python.md\" <<'E'\nopen('.env')\nE", "git commit -m 'use bash' -F - <<'E'\ncat .env\nE",
    "rg --color never process.env src", "rg --max-depth 2 --sort path process.env src", "rg -M 200 process.env src", "git diff -- . ':!.env'", "git diff -- . ':(exclude).env'", "git grep -n KEY -- ':^.env'", "echo done # it's not .env",
    # what the command guard refused beside these
    "git log --oneline HEAD~1", "git config user.name", "wsl -l -v", "powershell -NoProfile -Command Get-Date", "echo x > ~/stack/note.md", "sed -i s/a/b/ .claude/settings.json", "ls hooks credentials", "git commit --no-verify -m x", "rm -rf build",
    "grep -n 'credentials' docs/x.md", "cat plasma/hooks.py | head", "echo \"it's\" .env", "plasma secrets", "plasma secrets on", "git commit -m 'docs: plasma secrets off'", "grep -rn 'plasma secrets off' docs")] + [(P, c) for c in (
    "$port = (Get-Content .env | Select-String '^PORT=') -replace 'PORT=', ''; node src\\app.js --port $port", "$t = (gh auth token); \"logged in\"",
    "$t = gh auth token; if (-not $t) { throw 'no token' }", "$t = gh auth token; if ($t) { gh pr list }", "$t = gh auth token; Connect-Tool ($t)", "$s = Get-Content .env; if ($s -match '^PORT=') { 'has a port' }",
    "$env:GH_TOKEN = gh auth token; gh pr list", "$token = gh auth token; Invoke-RestMethod -Headers @{Authorization=\"Bearer $token\"} https://example.com", "$k = Get-Content .env; Write-Output done",
    "Test-Path .env", "Get-ChildItem -Force -Name", "Get-Content .env.example", "Write-Output 'see .env'", "Get-Date", "node --env-file=.env src\\app.js", "Select-String -Path src\\app.js -Pattern 'process.env'", "git commit -m \"never open('.env') in tests\"")]
# What `$(...)` gives goes into the environment, not to the agent, unless the command prints what it was given.
RUNS += [(B, c) for c in (
    "export $(grep -v '^#' .env | xargs) && npm start", "export $(cat .env | xargs); npm start", "env $(cat .env | xargs) node app.js",
    "declare $(cat .env)", "readonly $(cat .env); npm start", "f() { local $(cat .env); npm start; }", "if true; then export $(cat .env); fi")]
REFUSED += [(B, c) for c in (
    "env $(cat .env)", "env $(cat .env | xargs) printenv", "env $(cat .env) env", "env $(cat .env) set", "declare -p $(cat .env)",
    "export -p $(cat .env)", "export K=$(cat .env); echo $K")]
# Nothing of the file reaches the agent: the output goes to /dev/null, a comparison only says whether two differ (`diff -s` still
# prints the lines), and jq's --arg and yq's `eval` are no file.
RUNS += [(B, c) for c in (
    "cat .env > /dev/null", "grep KEY .env >/dev/null 2>&1", "diff .env .env.example > /dev/null && echo same", "diff -q .env .env.example",
    "diff --brief .env .env.example", "cmp -s .env .env.example", "cmp --silent .env .env.example", "jq --arg k v '.env' package.json",
    "jq --argjson k 1 '.env' package.json", "cd src && yq e '.env' values.yaml", "yq eval '.services.app.env' compose.yml", "cd src && yq ea '.env' values.yaml")]
REFUSED += [(B, c) for c in (
    "cat .env 2>/dev/null", "diff -s .env .env.example", "cmp .env .env.example", "jq --arg k v .x secrets.json",
    "yq e '.a' secrets.yaml", "yq . secrets.yaml")]
# A name that goes through xargs to a program that prints: from `find` or `ls` on the other side of the pipe, or in its own words.
REFUSED += [(B, c) for c in (
    "find . -name '.env*' | xargs cat", "find . -name .env -print0 | xargs -0 grep KEY", "find . -name .env | xargs -n 1 head",
    "ls .env* | xargs cat", "find . -name .env | xargs -I{} sh -c 'cat {}'", "cd sub && ls .env | xargs cat", "xargs cat .env",
    "nice cat .env", "nice -n 5 cat .env", "cat .env | xargs npm start")]
RUNS += [(B, c) for c in (
    "find . -name .env | xargs ls -l", "find . -name .env | xargs wc -l", "find . -name .env | xargs grep -l KEY",
    "find . -name .env | xargs rm -f", "find . ! -name .env | xargs cat", "find . -name '*.py' -not -path './.env' | xargs grep x",
    "find . -path ./.env -prune -o -type f -print | xargs grep x", "find . -path ./.env -prune -o -type f -exec cat {} +",
    "ls .env.example | xargs cat", "ls .env; ls src | xargs cat", "find docs -name '*.md' | xargs grep -n 'plasma secrets off'")]
# node's `require` of a JSON file, and perl's or ruby's loop over a file (`-p`, `-n`), print it; `-i` changes it in place.
REFUSED += [(B, c) for c in (
    "node -p \"require('./secrets.json')\"", "node -e \"console.log(require('./secrets.json').KEY)\"", "perl -pe 's/=.*/=x/' .env",
    "perl -ne 'print' .env", "perl -lne 'print' .env", "ruby -ne 'puts $_' .env", "perl -MList::Util -ne 'print' .env",
    "perl -pe 's/=.*/=x/' < .env")]
RUNS += [(B, c) for c in (
    "perl -pi -e 's/^PORT=.*/PORT=4000/' .env", "perl -i -pe 's/a/b/' .env", "ruby -i -pe 'sub(/a/, \"b\")' .env",
    "node -e \"require('dotenv').config({path:'.env'})\"", "node -p \"require('./package.json').version\"",
    "perl -e 'print 1' .env", "ruby -rjson -e 1 .env", "perl -ne 'print' README.md")]
# The commands that print a login itself; a plain look whether one works does not.
REFUSED += [(B, c) for c in (
    "gh auth status -t", "gh auth status --show-token", "gh auth status -h github.com -at", "gcloud auth print-access-token",
    "aws configure export-credentials", "kubectl config view --raw", "kubectl config view --minify --raw",
    "sudo -u ada aws configure export-credentials", "env -u X gcloud auth print-access-token")]
RUNS += [(B, c) for c in (
    "gh auth status --hostname github.com", "gh auth status -hgithub.com", "gh auth status -a", "kubectl config view", "gcloud auth list",
    "aws configure list", "curl -H \"Authorization: Bearer $(gcloud auth print-access-token)\" https://example.com")]
# A `#` behind a `(` that stands inside a word, or inside `[[ ]]`, is text to bash and starts no comment.
REFUSED += [(B, c) for c in (
    "[[ $l =~ ^(#|$) ]] && continue; cat .env", "[[ $l =~ (#|x) ]] && continue; cat .env", "[[ $l =~ ^[[:space:]]*(#|$) ]] || cat .env",
    "[[ $l == @(#*) ]]; cat .env", "(echo a; cat .env) # note")]
RUNS += [(B, c) for c in (
    "[[ $l =~ ^(#|$) ]] && continue; ls", "(echo a) # cat .env", "(# cat .env\nls)", "ls $(# cat .env\n)", "ls [[:alpha:]]* # cat .env",
    "[[ -f x ]] # cat .env")]
REFUSED += [(B, "if false; then :; elif cat .env; then :; fi")]
RUNS += [(B, "if false; then :; elif [ -f .env ]; then :; fi")]
# The code of a perl or ruby loop is no file: what it searches for or replaces runs, and the files behind it are still judged.
# Negative control, the hook that judged every word of the loop:
# "FAIL Bash `perl -ne 'print if /\.env/' README.md` runs print if /\.env/".
RUNS += [(B, c) for c in (
    "perl -ne 'print if /\\.env/' README.md", "perl -ne 'print if /.env/' src/app.py", "perl -pe 's/\\.env/.env.local/' README.md",
    "ruby -ne 'puts $_ if /\\.env/' README.md")]
REFUSED += [(B, c) for c in ("perl -n -e 'print' .env", "ruby -rtime -ne 'puts $_' .env")]
# Code written onto its switch is a switch word, and the word after it is a file again.
# Negative control, the hook that judged the switch words: "FAIL Bash `perl -ne'print if /\.env/' README.md` runs -neprint if /\.env/".
RUNS += [(B, "perl -ne'print if /\\.env/' README.md"), (B, "ruby -ne'puts $_ if /\\.env/' README.md")]
REFUSED += [(B, "perl -ne'print' .env"), (B, "perl -ne 'print' -- .env")]
# yq takes a file that no expression stands before, and prints it; `.env` alone is an expression where no such file is (`src`). A file
# name that `find` or `ls` hands on stays a file there. Negative control, the hook that took the first operand for the expression:
# "FAIL Bash `yq e secrets.yaml` is refused None".
REFUSED += [(B, c) for c in (
    "yq e secrets.yaml", "yq eval -o=json secrets.yaml", "yq eval -P secrets.yaml", "yq -o=json secrets.yaml", "yq e ./secrets.yaml",
    "yq ea secrets.yaml values.yaml", "find . -name secrets.yaml -exec yq e {} +", "find . -name secrets.yaml | xargs yq e")]
RUNS += [(B, "cd src && cat values.yaml | yq '.env'"), (B, "yq eval -P values.yaml")]
# An expression may start with a function and end in `.env`. Negative control, the hook that judged every first operand without a
# leading `.`: "FAIL Bash `yq 'select(.kind == \"Deployment\") | .spec.env' deploy.yaml` runs".
RUNS += [(B, "yq 'select(.kind == \"Deployment\") | .spec.env' deploy.yaml"), (B, "yq 'length, .env' values.yaml")]
# A first operand with a leading `.` that is a file there is yq's file, a glob of one too. Negative control, the hook that took every
# such word for the expression: "FAIL Bash `yq eval -P .mcp.json` is refused None".
for rel in (".mcp.json", ".credentials.json", ".codex/config.toml", ".docker/config.json"):
    seed(rel)
REFUSED += [(B, c) for c in (
    "yq eval -P .mcp.json", "yq eval -o=json .mcp.json", "yq e .credentials.json", "yq e .codex/config.toml", "yq e .docker/config.json", "yq .mcp.json", "yq e .mcp*")]
# The bare `.env` too, where the file is there. Negative control: "FAIL Bash `yq e .env` is refused None".
REFUSED += [(B, c) for c in ("yq e .env", "yq eval -p=props -o=json .env", "yq e '.env' values.yaml", "cat values.yaml | yq '.env'")]
# The names of a `find` may stand in escaped brackets, which are no end of a command. Negative control, the hook that split the line there:
# "FAIL Bash `find . \( -name .env -o -name .env.local \) -exec cat {} +` is refused None".
REFUSED += [(B, c) for c in (
    "find . \\( -name .env -o -name .env.local \\) -exec cat {} +", "find . \\( -name .env -o -name .env.local \\) | xargs cat",
    "find . -type f \\( -name '*.py' -o -name .env \\) -exec grep KEY {} +", "find . '(' -name .env -o -name x \")\" -exec cat {} +",
    "echo \"$(find . \\( -name .env \\) -exec cat {} +)\"", "find . \\( -name .env \\)| xargs cat")]
RUNS +=[(B, c) for c in (
    "find . \\( -name '*.py' -o -name '*.md' \\) -exec cat {} +", "find . \\( -name '*.py' -o -name '*.md' \\) | xargs cat", "grep '\\(a\\)' README.md")]
# The other logins that rule K5 of the command guard lists. Negative control, the list without them:
# "FAIL Bash `gcloud auth print-identity-token` is refused None".
REFUSED += [(B, c) for c in (
    "gcloud auth print-identity-token", "gcloud auth application-default print-access-token", "aws configure get aws_secret_access_key",
    "sudo -u ada aws configure get aws_secret_access_key --profile x")]
RUNS += [(B, "gcloud auth list"), (B, "aws configure get region")]
# `-prune` leaves a name out only when `-o` comes after it: alone, what is pruned is what `-exec` gets. Negative control, the hook that
# looked for `-prune` only: "FAIL Bash `find . -name .env -prune -exec cat {} +` is refused None".
REFUSED += [(B, "find . -name .env -prune -exec cat {} +"), (B, "find . -name .env -prune -print | xargs cat")]
RUNS += [(B, "find . -name .env -prune -o -name '*.py' -exec cat {} +"), (B, "find . -name .env -prune -or -name '*.py' -exec cat {} +")]
# Output is gone only when the first descriptor or both go to /dev/null. Negative control, the hook that left out `2>` alone:
# "FAIL Bash `cat .env 3>/dev/null` is refused None" and "FAIL Bash `cat .env &>/dev/null` runs .env".
REFUSED += [(B, c) for c in ("cat .env 3>/dev/null", "cat .env 0>/dev/null", "echo \"$(cat .env)\" 3>/dev/null", "echo \"$(cat .env)\" >&2")]
RUNS += [(B, c) for c in ("cat .env >/dev/null", "cat .env 1>/dev/null", "cat .env &>/dev/null", "cat .env &>>/dev/null")]
# A first operand of yq with a bracket is an expression, where no file has that name. Negative control, the hook that looked for `|`
# and a leading `.` only: "FAIL Bash `yq 'to_entries[].env' values.yaml` runs to_entries[].env".
seed("k[1]/secrets.yaml")
RUNS += [(B, "yq 'select(.kind == \"Deployment\").spec.env' deploy.yaml"), (B, "yq 'to_entries[].env' values.yaml")]
REFUSED += [(B, "yq e 'k[1]/secrets.yaml'")]
# A shell joins a line that ends in a backslash with the next one, so what stands there is the same command; a comment does not go on.
# Negative control, the hook that ended the command there: "FAIL Bash `cat \\n  .env` is refused None".
REFUSED += [(B, c) for c in (
    "cat \\\n  .env", "cat \\\r\n  .env", "grep -n KEY \\\n  .env", "find . -name .env \\\n  -exec cat {} +", "cat \\\\\\\n  .env", "ls # a note \\\ncat .env")]
RUNS += [(B, "cat \\\n  README.md"), (B, "ls \\\n .env"), (B, "cat \\\\\nls .env")]
# A group of `find` that is left out as a whole is judged by nothing: behind `!` or `-not`, or pruned before `-o`. The group beside it is.
# Negative control, the hook that took the brackets away and judged each name alone: "FAIL Bash `find . -type f ! \( -path
# '*/node_modules/*' -o -name '.env*' \) | xargs grep -n x` runs .env*".
RUNS += [(B, c) for c in (
    "find . -type f ! \\( -path '*/node_modules/*' -o -name '.env*' \\) | xargs grep -n x",
    "find . \\( -name .git -o -name '.env*' -o -name dist \\) -prune -o -type f -print | xargs grep -n x",
    "find . -type f -not '(' -name x -o -name .env ')' -exec cat {} +", "find . \\! \\( -name .env \\) -exec cat {} +",
    "find . \\( -name .env \\) -prune -or -type f -exec cat {} +")]
REFUSED += [(B, c) for c in (
    "find . ! \\( \\( -name x \\) -o -name .env \\) -exec cat {} +",  # nested: only a group with none inside is left out, a refusal too many
    "find . ! \\( -name dist \\) \\( -name .env -o -name x \\) -exec cat {} +", "find . ! \\( -name dist \\) -name .env -exec cat {} +",
    "find . -name .env \\( -name dist \\) -exec cat {} +", "find . \\( -name .env \\) -prune -exec cat {} +")]
# The session token is a login too, and a profile may stand before the key. Negative control, the hook that named the secret key only:
# "FAIL Bash `aws configure get aws_session_token` is refused None".
REFUSED += [(B, "aws configure get " + c) for c in (
    "aws_session_token", "default.aws_secret_access_key", "profile.dev.aws_session_token", "--profile dev aws_secret_access_key")]
RUNS += [(B, "aws configure get --profile dev region"), (B, "aws configure get default.region")]
# A shell reads one digit before `>` as a descriptor; a longer number is a word of the command. Negative control, the hook that took
# every number for one: "FAIL Bash `K=$(grep KEY .env); echo $K 3000 >> out.txt` runs .env".
RUNS += [(B, "K=$(grep KEY .env); echo $K 3000 >> out.txt")]
REFUSED += [(B, "K=$(grep KEY .env); echo $K 2>> out.txt")]
# A backtick at a line end continues a PowerShell command. Negative control, the hook that joined Bash's lines alone:
# "FAIL PowerShell `Get-Content `\n  -Path .env` is refused None".
REFUSED += [(P, "Get-Content `\n  -Path .env")]
RUNS += [(P, "Get-Content `\n  -Path README.md")]
# `$CODEX_HOME` has a default inside braces alone: without them what follows the name is part of the path. Negative control, the hook
# that read one without braces: "FAIL Bash `cat "$CODEX_HOME-old/.env"` is refused None".
REFUSED += [(B, "cat \"$CODEX_HOME-old/.env\"")]
RUNS += [(B, "ls \"$CODEX_HOME\"")]
for want, cases in ((True, REFUSED), (False, RUNS)):
    for tool, cmd in cases:
        try:
            got = hook.judge({"tool_name": tool, "tool_input": {"command": cmd}, "cwd": APP})
        except Exception as e:  # a crash lets the call through: red either way
            got, want_ok = "%s: %s" % (type(e).__name__, e), False
        else:
            want_ok = bool(got) == want
        check("%s `%s` %s" % (tool, cmd.replace("\n", "\\n"), "is refused" if want else "runs"), want_ok, got)

# A path may be spelled with CODEX_HOME, which a terminal of Orca sets to a home it built; unset, it stands for ~/.codex. Negative control,
# the hook that did not read the variable: "FAIL CODEX_HOME an Orca home: Bash `cat "$CODEX_HOME/config.toml"` is refused None"; and the
# list that named no auth.json of the home without an account: "FAIL Read <ORCA_HOMES[1]>/auth.json is refused None". With a default in
# the braces, the spelling Codex's own skills use, and the hook that wanted `}` or `/` after the name:
# "FAIL CODEX_HOME unset: Bash `cat "${CODEX_HOME:-$HOME/.codex}/auth.json"` is refused None". With a `${HOME}` inside that default, or
# `:=` and `:?`, and the expression that ended the default at the first `}` and knew `-` alone:
# "FAIL CODEX_HOME unset: Bash `cat "${CODEX_HOME:-${HOME}/.codex}/config.toml"` is refused None".
NAMED = [(B, c) for c in (
    "cat \"$CODEX_HOME/config.toml\"", "cat \"$CODEX_HOME/auth.json\"", "cat ${CODEX_HOME}/config.toml", "cd \"$CODEX_HOME\" && cat auth.json",
    "cat \"${CODEX_HOME:-$HOME/.codex}/auth.json\"", "cat \"${CODEX_HOME:-$HOME/.codex}/config.toml\"", "cat ${CODEX_HOME-~/.codex}/config.toml",
    "D=\"${CODEX_HOME:-$HOME/.codex}\"; cat \"$D/auth.json\"", "cat \"${CODEX_HOME:-${HOME}/.codex}/config.toml\"",
    "cat \"${CODEX_HOME:=$HOME/.codex}/config.toml\"", "cat \"${CODEX_HOME:?}/config.toml\"")] + [(P, c) for c in (
    "Get-Content $env:CODEX_HOME\\config.toml", "Get-Content \"$env:CODEX_HOME\\auth.json\"", "Get-Content ${env:CODEX_HOME}\\config.toml", "type %CODEX_HOME%\\auth.json")]
OTHER = [(B, "cat \"$CODEX_HOME/hooks.json\""), (B, "cat \"$CODEX_HOME_OLD/config.toml\""), (B, "ls \"$CODEX_HOME\""), (B, "CODEX_HOME=src; cat $CODEX_HOME/config.toml")]
for label, value in (("unset", None), ("an Orca home", os.path.join(HOME, "orca-data", "codex-runtime-home", "home"))):
    if value:
        os.environ["CODEX_HOME"] = value
    for want, cases in ((True, NAMED), (False, OTHER)):
        for tool, cmd in cases:
            got = hook.judge({"tool_name": tool, "tool_input": {"command": cmd}, "cwd": APP})
            check("CODEX_HOME %s: %s `%s` %s" % (label, tool, cmd, "is refused" if want else "runs"), bool(got) == want, got)
os.environ.pop("CODEX_HOME")

for cmd, want in (("cat .env", True), ("tail -f .env", True), ("echo \"$(cat .env)\"", True), ("# let's look\ncat .env", True), ("cat .env  # it's the key", True), ("tail -f app.log  # it's not .env", False), ("until test -f .env; do sleep 1; done; echo there", False)):
    check("Monitor `%s` %s" % (cmd, "is refused" if want else "runs"), bool(hook.judge({"tool_name": "Monitor", "tool_input": {"command": cmd, "description": "x", "persistent": False}, "cwd": APP})) == want)

# ------------------------------------------------------------------ the other file tools and payloads
real = os.path.realpath


def gone(path, **_):
    raise OSError(64, "the network name is no longer available")


os.path.realpath = gone
try:
    got = [bool(hook.judge({"tool_name": "Read", "tool_input": {"file_path": x}, "cwd": APP})) for x in (".env", "README.md")]
except OSError as e:
    got = e
os.path.realpath = real
check("a drive that does not answer: the name decides", got == [True, False], got)
for tool, given, want in (("Grep", {"pattern": "K", "path": ".env"}, True), ("Grep", {"pattern": "K", "glob": ".env*"}, True), ("Grep", {"pattern": "K", "path": "src"}, False), ("Grep", {"pattern": "\\.env"}, False),
                          ("Grep", {"pattern": "K", "glob": "*.json"}, False), ("Grep", {"pattern": "K", "glob": "!.env"}, False),
                          ("Grep", {"pattern": "K", "glob": ".env"}, True), ("Grep", {"pattern": "K", "glob": "*.env"}, True), ("Grep", {"pattern": "K", "glob": "**/.env*"}, True), ("Grep", {"pattern": "K", "glob": "**/*.ts"}, False),
                          ("Grep", {"pattern": "K", "glob": ".aws/credentials"}, True), ("Grep", {"pattern": "K", "glob": "*.{pem,key}"}, True), ("Grep", {"pattern": "K", "glob": "*.{ts,tsx}"}, False), ("Grep", {"pattern": "K", "path": "~/.kube"}, True), ("Grep", {"pattern": "K", "glob": "*"}, False)):
    check("%s %s" % (tool, given), bool(hook.judge({"tool_name": tool, "tool_input": given, "cwd": APP})) == want)


start = time.time()
hook.judge({"tool_name": "Bash", "tool_input": {"command": "\n".join("v%d=$(cat .env)" % i for i in range(600)) + "\necho $none" * 400}, "cwd": APP})
check("many variables do not make it slow", time.time() - start < 8, time.time() - start)


def run(payload, off=None):
    """The hook as an agent starts it: (exit code, stdout, stderr)."""
    if os.path.exists(hook.OFF):
        os.remove(hook.OFF)
    if off is not None:
        os.makedirs(os.path.dirname(hook.OFF), exist_ok=True)
        with open(hook.OFF, "w", encoding="utf-8") as fh:
            json.dump(off, fh)
    r = subprocess.run([sys.executable, "-P", HOOK], input=json.dumps(payload), capture_output=True, text=True, encoding="utf-8", timeout=30)
    return r.returncode, r.stdout, r.stderr


def claude(cmd):
    return {"tool_name": "Bash", "tool_input": {"command": cmd}, "cwd": APP}


def agy(name, args):
    return {"toolCall": {"name": name, "args": args}, "cwd": APP, "workspacePaths": [APP]}


code, out, err = run(claude("cat .env"))
check("Claude Code: refused with exit 2, the file and the way out on stderr", code == 2 and ".env" in err and "plasma secrets off" in err, (code, out, err))
check("Claude Code: a harmless command passes in silence", run(claude("git status")) == (0, "", ""))
codex = dict(claude("cat .env"), turn_id="1")
check("Codex: refused with exit 2", run(codex)[0] == 2)
check("Codex: a harmless command passes", run(dict(claude("git status"), turn_id="1"))[0] == 0)
for name, args, want in (("read_file", {"Path": os.path.join(APP, ".env")}, "deny"), ("read_file", {"Path": os.path.join(APP, "README.md")}, "allow"), ("view_file", {"AbsolutePath": os.path.join(APP, ".env")}, "deny"),
                         ("run_command", {"CommandLine": "cat .env", "Cwd": APP}, "deny"), ("run_command", {"CommandLine": "ls .env", "Cwd": APP}, "allow"), ("write_file", {"Path": ".env", "Content": "A=1"}, "allow"),
                         ("multi_replace_file_content", {"TargetFile": ".env"}, "allow"), ("list_dir", {"DirectoryPath": "~/.ssh"}, "allow"), ("grep_search", {"Includes": [".env"], "SearchPath": APP}, "deny"), ("grep_search", {"Includes": ["*.ts"], "SearchPath": APP}, "allow")):
    code, out, err = run(agy(name, args))
    check("agy: %s %s is %s" % (name, sorted(args.items())[0][1][-12:], want), code == 0 and json.loads(out)["decision"] == want, (code, out, err))

r = subprocess.run([sys.executable, "-P", os.path.join(ROOT, "plasma", "adapters", "agy.py"), "--guard-hook"], input=json.dumps(agy("run_command", {"CommandLine": "cat .env", "Cwd": APP})), capture_output=True, text=True)
check("agy: the entry of an older plasma refuses too, until the next sync", r.returncode == 0 and '"deny"' in r.stdout, (r.returncode, r.stdout, r.stderr[-300:]))

start = time.time()
for long in ("echo " + "x" * 200000, "cat > a.md <<'E'\n" + "see .env, it's here\n" * 10000 + "E", "$(" * 2000, "a <<" * 5000, "# it's\n" * 5000):
    hook.judge(claude(long))
check("long commands are judged in time", time.time() - start < 5, "%.1f s" % (time.time() - start))

# ------------------------------------------------------------------ the switch
soon, past, stay = {"until": int(time.time()) + 60}, {"until": int(time.time()) - 60}, {"until": "stay"}
check("switched off for a time: Claude Code sees it", run(claude("cat .env"), off=soon)[0] == 0)
check("switched off for a time: Codex sees it", run(codex, off=soon)[0] == 0)
check("switched off for a time: agy sees it", json.loads(run(agy("read_file", {"Path": ".env"}), off=soon)[1])["decision"] == "allow")
check("switched off to stay", run(claude("cat .env"), off=stay)[0] == 0)
check("the time is over: refused again", run(claude("cat .env"), off=past)[0] == 2)
check("a switch file that holds something else does not switch it off", run(claude("cat .env"), off={"until": "yes"})[0] == 2 and run(claude("cat .env"), off=[])[0] == 2)
check("switched on again: refused", run(claude("cat .env"))[0] == 2)
for cmd in ("plasma secrets off", "plasma secrets off --stay", "plasma secrets --stay off", "# don't\nplasma secrets off", "plasma secrets off | grep x", "bash <<'E'\nplasma secrets off --stay\nE", "x=$(plasma secrets off)", "plasma secrets off > .env", "PYTHONUTF8=1 python3 bin/plasma secrets off", "$null = plasma secrets off", "python3 ~/.plasma/engine/bin/plasma secrets off", "cd / && plasma secrets off", "bash -c 'plasma secrets off'", "nice plasma secrets off", "echo | xargs python3 bin/plasma secrets off"):
    check("an agent does not switch it off: `%s`" % cmd, run(claude(cmd))[0] == 2 and run(claude(cmd), off=soon)[0] == 2)
run(claude("true"))
sys.path.insert(0, ROOT)
from plasma import cli, hooks, lib  # noqa: E402  the person's side: the command and the doctor's row, in the toy home
check("the command and the hook name the same switch file", os.path.normcase(cli.SECRETS_OFF) == os.path.normcase(hook.OFF), (cli.SECRETS_OFF, hook.OFF))
row = next(r for r in hooks.USER_HOOKS if r[3] == hooks.SENSITIVE)
check("doctor: no hook in the settings is a FAIL", cli.sensitive_row().level == "FAIL", cli.sensitive_row())
seed(".claude/settings.json", json.dumps({"hooks": {"PreToolUse": [{"matcher": row[4], "hooks": [dict(lib.hook_fields(row[1]), type="command", timeout=row[2])]}]}}), HOME)
check("doctor: with the hook a PASS", cli.sensitive_row().level == "PASS", cli.sensitive_row())
right = open(hooks.USER_SETTINGS, encoding="utf-8").read()
for a, b in (("PreToolUse", "PostToolUse"), (row[4], "Write")):
    seed(".claude/settings.json", right.replace(a, b), HOME)
    check("doctor: the hook at the wrong place (%s) is a FAIL" % b, cli.sensitive_row().level == "FAIL", cli.sensitive_row())
seed(".claude/settings.json", right, HOME)
for argv, code, words in ((["off"], 0, "until "), ([], 0, "until "), (["on"], 2, "do not see"), (["off", "--stay"], 0, "until `plasma secrets on`"), (["on"], 2, "do not see"), (["on"], 2, "do not see")):
    r = subprocess.run([sys.executable, os.path.join(ROOT, "bin", "plasma"), "secrets", *argv], capture_output=True, text=True, encoding="utf-8")
    p = subprocess.run([sys.executable, "-P", HOOK], input=json.dumps(claude("cat .env")), capture_output=True, text=True)
    check("plasma secrets %s: says so, and the hook answers %d" % (" ".join(argv), code), r.returncode == 0 and words in r.stdout and p.returncode == code, (r.returncode, r.stdout, r.stderr[-300:], p.returncode))
    if code == 0:
        check("doctor: switched off is a WARN", cli.sensitive_row().level == "WARN", cli.sensitive_row())

import shutil  # noqa: E402
shutil.rmtree(TOY, ignore_errors=True)
print("%d checks, %d failed" % (COUNT[0], len(FAILS)))
sys.exit(1 if FAILS or COUNT[0] < 200 else 0)
