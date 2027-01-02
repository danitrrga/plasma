# plasma: agent reference

For an agent that sets plasma up, repairs a `plasma doctor` FAIL, edits a person's stack or works on the engine. It is not loaded at the
start of a session: `AGENTS.md` (the engine's own guide) and the `AGENT-SYSTEM.md` that plasma copies into each managed project link it,
and every `plasma doctor` FAIL line ends with `| doc: docs/agent-guide.md#doctor-<row>`, the section of this file that explains that row.
The installed copy is `~/.plasma/engine/docs/agent-guide.md`. `README.md` is the human's guide; this file is the reference behind it, and
`tests/test_agent_guide.py` fails when a command or a doctor row has no section here.

## 1. Two homes and the engine

| Folder | Holds | Written by |
|---|---|---|
| `~/.plasma/engine` | the engine: this repository's checkout (`bin/plasma`, `plasma/`, `hooks/`, `scripts/`, `examples/`) | `plasma update` (`git fetch`, then each changed file is replaced whole) |
| `~/stack` | the person's setup: `config/` (`plasma.json`, `projects/NAME.claude.json`, `mcp-registry.json`, `AGENT-SYSTEM.md`, `toolchain.json`) and `skills/` | the person and their agent, with file tools; a git repository of their own when they keep one (the path is fixed: to keep it elsewhere, make `~/stack` a symbolic link to that folder) |
| `~/.plasma` | the machine: `credentials/secrets.json`, `data/`, `logs/`, `state/`, `plugins/` | plasma's commands |

A plugin (apex, a design plugin) is a repository of its own that `plasma plugin add OWNER/REPO` pins in `config/toolchain.json`; plasma downloads
and unpacks it itself into `~/.plasma/data/plugins/NAME/COMMIT` (no mise, so Windows' Smart App Control has no unsigned program to block)
and links `~/.plasma/plugins/NAME` to it. A plugin's `plasma-plugin.json` declares what it brings, from the keys in `plasma/plugins.py` `KEYS`: `skills`,
`scripts`, `instructions`, `harness`, `permissions_file`, `ignore`, `settings`, `setup`, `guide`, `worktrees`, `env`, `catalogue`, `busy`, `gate`, `node`, `judge` and `in_use`.
`catalogue`, `busy`, `judge` and `in_use` are commands of the plugin: a list whose first word is a file of it. The ending of that file says what starts
it: `.ts`, `.mjs` and `.js` run with Node, every other one, also one without an ending such as `bin/apex`, with Python. `judge` answers about a tag
catalogue and paths, `in_use` prints the versions somebody uses; both are checked, and `in_use` does nothing yet.
`node` is the lowest version of Node the plugin needs, as `"24.12.0"`. Where the Node on PATH is missing or older, the pin and the link stay at the
version they had (`plasma plugin add` refuses with exit 1; an update goes on with the rest and ends with 1) and a `!` line says which version is
needed and what was found. A pin that came with the stack is downloaded and stays unlinked until then. A `--edit` link is made all the same.
`busy` is how `plasma update` learns that work is running: a command of the plugin (`["scripts/runs.py", "--open"]`), run in the
folder of every project on this machine that lists the plugin, a frozen one too, but not for a bots file. It prints one line for each open run, with how to carry it on or drop it, and
nothing when there is none, and exits 0. Another exit code, or 30 seconds without an end, is no answer.
plasma names no plugin in its code: every doctor row below that concerns plugins is written for any of them.

The engine writes only from the installed checkout (`lib.may_write()`): a linked git worktree, a plain copy and a toy HOME write nothing,
or only their own toy world. That is why a change to the engine is made in a worktree and reaches the machine by a merge and `plasma update`.

## 2. Data flow and write safety

Every generated file comes from a source file by a generator, and a generated file is never edited by hand:

| Generated | From | By |
|---|---|---|
| `~/.claude.json` (the project keys), a project's `.claude/settings.local.json`, `.mcp.json` entries | `config/projects/NAME.claude.json`, `config/mcp-registry.json`, `config/plasma.json` | `plasma sync` |
| the hook rows and deny rules of `~/.claude/settings.json` (merged, never replaced) | `plasma/hooks.py`, `config/plasma.json` (`user_hooks`, `user_settings`) | `plasma sync --apply --all` |
| `~/.claude/skills/*` links, online skills, plugin CLIs in `~/.local/bin` | `skills/`, the online-skills manifest, each plugin's `bin/` | `plasma skills` |
| a project's `.claude/AGENT-SYSTEM.md` | the stack's `config/AGENT-SYSTEM.md` | `plasma sync` (`sync_system_doc.py`) |
| Codex and Antigravity files | the same project files, with the integration on | `plasma sync` |

Every generator is a dry-run until `--apply`: run it, read what would change, then apply. A SessionStart hook runs `plasma session-start`, which syncs
only the project that opened and always exits 0, so a broken sync never blocks a session. A project marked `frozen` gets nothing. plasma keeps an
ownership record (`~/.plasma/state/owned.json`) of what it last wrote into each file, so it changes only a value it wrote and still finds unchanged;
a value a person edited stays and is named on a `!` line. Two runs at once take turns on a lock. `.bak` files are written once, ever: git is the rollback.

To change something: edit the source (the stack's `config/` or `skills/`, a project's file), dry-run the generator, apply, restart the session.
`plasma doctor NAME` says what is still off.

## 3. The stack: skills, groups, import and export

A skill is a folder `skills/<group>/<name>/SKILL.md` or `skills/<name>/SKILL.md`; a group is a folder of skills and links flat by the skill's own
name, so two skills with one name are a FAIL (`skills` row). `skills_keep` in a project file decides which skills a project loads (`["*"]` is all;
`@group` names every skill of a group). `plasma import SRC --group G --server S --apply` copies skill groups and registry servers from another
stack and records the source, the commit and a sha256 per file in `config/imports.json`; `--update` takes upstream's changes and keeps, naming
them, the files that were edited. `plasma export --group G --server S OUT` writes the same shape for another person to import. A server whose
entry holds a literal secret is refused.

**What a command writes into the stack ends up in git** (`plasma/stacksave.py`; `update`, `config`, `project`, `new`, `plugin`, `lock`, `import`, `init`, `skills` and `sync --apply NAME`), when the stack is a git repository.
Only what the command wrote is committed, with what an earlier one left and could not save (no gitleaks, no `gh`, a finding): `~/.plasma/state/stack-left.json` keeps what each such file held, and forgets it once the file holds something else. A file that already held other unsaved changes before the command, staged ones included, is somebody's work:
it is named and left to the person, except `config/projects/NAME.claude.json` under `sync --apply NAME`, which is how a hand edit of it ends. A file that may hold a secret (gitleaks, and a literal secret of the registry or of a project file's `env`) is left out and named, and the rest is saved; nothing is saved when gitleaks cannot start.
The line of a gitleaks finding gives the `file:rule:line` that, added to `.gitleaksignore`, lets through that one finding. One command saves at a time; one that waits a minute for another says so and leaves its files for the next.
The commit is made from the scanned objects with `git commit-tree`, so **your commit hooks do not run for it**.
An unprotected stack is committed, and pushed when its branch has an upstream and every commit the upstream lacks is plasma's, so a push that failed goes with the next one. The branch does not move when somebody committed in the meantime.
A stack whose committed `.claude/plasma-project.json` says `default_branch_protected` is left as it is: the files go to a branch `plasma-saved/<first 8 of its first commit>` in a pull request; merge it. It is saved with `gh` or not at all.
The pull request is settled before anything is saved. While it is open and its branch is where plasma left it, the next save goes on top, an undone change included; a file your HEAD has changed since it started is refused (merge it and run `plasma update` first). While it is open and its branch holds other commits (somebody pushed to it, or plasma was stopped before it noted its own push), nothing is saved: merge it and run `plasma update`, and make again what you undid. Merged and not pulled yet, nothing is saved: run `plasma update`, and make again what you undid. The update lays a file a command changed since the save on top of the merged one.
Otherwise (merged and pulled, closed, or the branch deleted, or moved with no open pull request) the next save starts a new branch from your HEAD; no push is forced and plasma deletes no branch of the remote. Nothing is saved while the stack has commits its upstream lacks: push or drop them.
`session-start`, `doctor`, `sync --all`, dry-runs and calls that only look save nothing. The line it prints begins `saved` or `! not saved:`, names the files and never changes the exit code (with `--json` it goes to stderr).

## 4. Plugins and harness adapters

`plasma plugin add OWNER/REPO[@COMMIT]` pins a repository (plasma downloads and unpacks it, a private one reads the secret named by `--key-var`, default
`GITHUB_TOKEN`); `plasma plugin add NAME --edit PATH` links a folder of one's own. A project lists a plugin in its `plugins` field and
`plasma sync --apply NAME` brings its skills, instructions, settings file and hooks to that project. An installed plugin's skills are linked in `~/.claude/skills` like any other, so a project
with neither `skills_keep` nor `plugins_keep` loads them even when it does not list the plugin; a `skills_keep` list is what limits them, and a project with only `plugins_keep` gets the common skills. The settings file is filled from
`plugin_settings.<plugin>` of `config/plasma.json`; the same field in the project's file changes only the keys it names, for that project alone.
To set the factory of one project, write the table `plugin_settings.apex.factory` in its project file; the keys of the table are in Apex's own guide, and without it the settings file has no `factory` table. The old fields `factory`, `factory_ui_bugs` and `ui_image` are passed over.
Folders that belong together are said once, in the plugin's table of `config/plasma.json`, as a list of groups:
`"plugin_settings": {"apex": {"shows": [["shop", "till", "~/bots/helper"]]}}`. A member is a project's name or a folder directly below a bots file's `project_path`; a folder that has a project file of its own is named by that project's name.
Each project of a group gets `shows` in its settings file, the main checkouts of the group's projects in the order of the list, and each bot's folder of it a file that holds `schema` and `shows` alone.
A member that is no project and no such folder, a member of two groups and a value of another shape are one `!` line each for the whole run, and the rest of the group is written. A project or a folder that
is not on this computer is passed over, and a frozen project is shown but not written. A project's own file cannot set `shows`. For a folder that is neither a project's nor a bot's, write its
`.claude/<plugin>.json` by hand: `{"schema": 1, "shows": ["/path/to/checkout"]}`.
The keys it passes on are `PASSED_ON` in `plasma/plugins.py`; the sync names any other in one line, except the unused `plugin_source` that older versions wrote. A listed plugin that is not installed is one `NOT RUN, NOT ARMED` line of the sync, which still exits 0; one whose `plasma-plugin.json` is refused is one `!` line with the reason, and the sync exits 1. While it is refused, what the last
sync wrote in the project stays and only its MCP servers are written.
`plasma skills --apply` links each plugin's
`bin/` entries into `~/.local/bin` (a link; on Windows a `.cmd` shim for cmd.exe and PowerShell and an extensionless sh shim for Git Bash,
which runs no `.cmd` by its bare name), so a bare plugin command resolves in any shell; `plasma plugin add` and `plasma plugin remove` run that
step themselves.

Harness adapters (`plasma/adapters/`) write for each agent: `claude` always, `codex` and `agy` (Antigravity) while their switch is on in
`config/plasma.json` (`integrations`). What each gets is the generated table `docs/harness-support.md`; this guide never copies it. With an
integration off plasma writes none of its files and removes only what it wrote itself, matched by exact command.

## 5. Projects, profiles and shared files

A project is one file, `config/projects/NAME.claude.json`: its path, the servers it takes from the registry, the skills and plugins it keeps,
permissions, env and hooks. The accepted fields and their types are `PROJECT_FIELDS` in `plasma/lib.py`; a field of the wrong type is named
in an error and the project is left out of every sync until it is fixed (`project` row of `plasma doctor NAME`). A field plasma does not know is
named with the closest one it knows, and the sync goes on; a name that begins with `_` is a note. A few fields change what plasma may
touch: `frozen` (plasma writes nothing), `writes_tracked_files` (plasma may write files git tracks in the project; by default it writes none),
`command_guard` and `worktree_guard` (the hooks of section 6; while the guard is on, a key or entry of a `worktree_guard` object that its hook refuses is an
error like a wrong type), `memory` (a backend, below) and `shared` (a team's file inside the repository).

What many project files would repeat goes into `skill_keep` of `config/plasma.json`: `common_fields` (`{field: value}`) is what every project has
whose file does not say it, and `plugin_fields` (`{plugin: {field: value}}`) the same for each project whose `plugins` (its own or its shared
file's) list that plugin, before `common_fields`. Only these fields may be a default: `writes_tracked_files`, `enableAllProjectMcpServers`, `mcpjson_approved`, `plugins_keep`, `skills_keep`, `env`, `hooks` and `worktree_guard` (true or false only).
A field the file says stands, except that `env` is joined key by key and the file's key wins, and the `hooks` groups of one event are joined
(the file's first, then each listed plugin's, then the common ones, an equal group once); `"hooks": {"SessionStart": []}` in the file turns that
event off. A field the shared file sets is the team's, whole. `_` keys are notes, a bots file takes nothing, and `common_exclude` does not reach
these tables. `plasma config` reads the value with the defaults on it and writes a plain field. Any other name, a plugin name that cannot be one
or a value of the wrong type stops `plasma sync` with one line that names `config/plasma.json`.

A session profile (`@NAME`) is a variant of one project: its own skills, servers, permissions and env, passed to `claude` by flags, so no
file of the project is written and two windows run two profiles. `plasma new @NAME` makes one, `plasma start @NAME` runs it, `plasma switch` changes
the one a session runs, `plasma run @NAME "PROMPT"` runs one headless.

A project's `memory` backend is claude-mem-lite (`claude-mem-lite` in `plugins_keep`) or Hindsight (a `memory` field: `{"backend": "hindsight", "url",
"bank", "token": "${NAME}"?}`; `url` is an `https://` address, or `http://` for a server on this machine: `localhost`, 127.0.0.0/8 or `::1`, with no `?` or `#`). With Hindsight, plasma writes the server, the two
session hooks and the connection env only on a machine where the client is staged at `~/.hindsight/coding-agents/dist/`; elsewhere it writes none and
the doctor says `NOT RUN, NOT ARMED` (see `### doctor: memory`). A project has one backend or none; the doctor names one that has none until it is in `config/memory-known-empty.json`.

### A folder of bots

A folder that holds one folder for each agent (the bots of a chat program, say) gets one file for all of them: a bots file, a project file with `"type": "bots"`. Copy
`examples/bots.claude.json` to `config/projects/bots.claude.json` in the stack, write the folder that holds the agents' folders in `project_path`, and run `plasma sync --apply bots`.
On each machine, add the file only after `plasma update` has brought a version that knows the type: an older one reads it as an ordinary project.

- **What it may hold:** `type`, `project`, `project_path`, `plugins` and `permissions`. Any other field is refused. Any plugin may be listed: a folder gets what Claude Code itself loads of it (skills, commands, agents, hooks, MCP servers)
  and nothing its manifest asks of a project (settings file, ignore block, worktree setting, permission rules, secrets). The common tables of `config/plasma.json` (`skill_keep`) do not reach it.
  The one exception is a folder that a group of `shows` names (section 4): it gets the plugin's `.claude/<plugin>.json`, hidden by a line in `.git/info/exclude` and taken out when the group goes (one you edited stays).
- **What it gives:** every folder directly below `project_path` gets a `.claude/settings.local.json` with the listed plugins switched on, the file's own permissions and the deny rules on
  plasma's own folders. No server, secret, environment or skill choice of a project arrives there, and nothing else in the folder changes, but for one line in the `.git/info/exclude` of a folder that is a repository.
- **Which folders:** the disk is the list. A folder made later gets the setup when a chat first starts there: in that first chat the rules follow a few seconds after the start,
  and its plugins are there from the first message (that start runs `claude plugin install --scope local` in the folder; should it fail, or the folder have the name of one deleted before, they load from the next start). A link, a linked worktree and a folder with a project file of its own are left alone; the sync names each.
- **A setup of its own for one bot:** give its folder a project file. It then has that one alone, and nothing of the bots file.
- **Claude Code only.** A bot that runs on another agent program gets nothing from this file.
- **No command guard.** What may never happen is a deny rule under `permissions.deny`: it holds in full access too, where a program that runs the agents may answer Claude Code's questions with yes, an `ask` rule's and
  the one before `rm -rf ~` included. Such a rule matches words: it stops accidents, not a script.

**A folder of your own that no bot may write**, such as the one where you build plasma (the generated deny rules cover the installed copy, not that folder), needs one `Edit` rule in the bots file's
`permissions.deny`: `"Edit(//srv/code/plasma/**)"`, on Windows `"Edit(//c/code/plasma/**)"`. Section 6 says what such a rule covers.

`plasma uninstall` takes the setup out of each folder: `plasma uninstall bots` once the bots file is deleted.

## 6. The write-deny boundary, and secrets

What plasma denies an agent to write is layered, and the layers do not cover the same calls:

- **`Edit` deny rules are native to Claude Code and cover the built-in file tools, and in a shell only a command that names the file** (a redirect, `cp`, `rm`, `Set-Content`: seen refused on Windows with 2.1.357).
  plasma writes `Edit(//<path>/**)` for the engine, the stack, `~/.plasma` and the harness's own files in every managed project but the one that is
  allowed to change them. A script that opens the file itself is not seen.
- **K4 in `hooks/guard_tool_use.py` is the word-matching extra layer for Bash**, on while `command_guard` is true for the project. It is the default
  for new projects (`plasma project add`), and `--no-command-guard` opts a project out. It runs in Claude Code alone. The guard reads a command's words and refuses a write into a
  protected folder (`>`, `cp`, `mv`, `rm`, `git restore`), a read of a credential store and a plasma command that switches a guard off
  (`plasma config --off option:command_guard` and `plasma uninstall`, with `--apply`: ask the person to run it). It does not run or fully parse a language:
  an interpreter one-liner that builds its path, obfuscation, a script written in one call and run in the next all get past it (`KNOWN_GAPS` in
  `hooks/test_guard_tool_use.py` lists them).
- **The worktree guard** (`hooks/worktree_guard.py`, on while `worktree_guard` is) keeps an agent in a linked worktree to that worktree, scratch, Claude's memory of the project, this chat's Orca folder and the folders its
  `worktree_guard` names. In a project that lists the plugin apex, in its own file or in the team's shared one, the main checkout's `.apex/` is writable too, with nothing to
  name: not the folder itself (so `cp a <main>/.apex/` is refused; name the file), nothing called `.git` in it, and nothing a link leads out to. A session that stands in that
  `.apex/`, as a git worktree of the project's repository, is judged like one in the main checkout. In a shell the path there is
  spelled out: no variable the command does not set, no `$(...)`, no braces, and a glob only in what `rm` takes, not over dot names or folders.
- **No agent sees sensitive files**: `hooks/sensitive_files.py` runs before every call of Claude Code (a user-scope hook), Codex and Antigravity, and refuses one that shows an env file, a key, a login or a
  browser profile. Its `NAMES` is the one list. A look whether the file exists, a template, a text that names it and a program that reads its own file run. It stops accidents. When it refuses a call, do not
  read the file another way: let the program load it, or ask the person to run `plasma secrets off`.
- **Rules for every Claude Code chat on the machine** stand in `config/plasma.json`: `"user_settings": {"permissions": {"deny": ["Bash(rm -* ~)", ...]}}`, `deny` alone. `plasma sync --apply --all` writes them into
  `~/.claude/settings.json` beside its own `Read` rules, and takes out one that is gone from the config. A deny holds in every permission mode and cannot be lifted by a project.
- **Full shell containment needs an OS sandbox**, which Claude Code runs on Linux and macOS and not on native Windows. Where there is none, the deny
  rules and K4 are the protection, so keep both on.
- **A session of the plasma project writes `~/stack` and `~/.plasma` with the file tools only.** K4 refuses `>`, `cp`, `mv` and `git restore` into
  them from a shell; the commands of plasma itself (`plasma init`, `plasma sync`, `plasma plugin add`) do the writes a setup needs, since K4 passes a run
  and refuses a write. Any other change there is an edit with the file tools, or a change in the stack's own repository.

Secrets live in `~/.plasma/credentials/secrets.json` (mode 600). A registry entry or a project file names one as `${VAR}`, in `env` or `headers`
only, alone or inside a longer value (`Bearer ${VAR}`), never in `args`. Read-denies cover `credentials/` for both the file tools (`SECRET_DENY` in `plasma/hooks.py`, the harness refuses) and Bash
(the guard). Never read, print or copy a value from it. `plasma lint` scans the engine's files for home paths, addresses and keys before a commit or a push.

## 7. Commands

Every command takes `--help`. Without `--apply` a command that writes only prints what it would write. An exit code of 1 is a failure, 2 a usage error,
77 a check that could not run (`NOT RUN, NOT ARMED`).

### plasma sync
`plasma sync [NAME | --all] [--apply] [--migrate]` regenerates each project's files (section 2). With a NAME: that project only, no user-scope file; with `--all`:
every project and the user-scope files; with neither: a dry-run over all. `--apply` needs NAME or `--all`. `--migrate` moves a project's CLAUDE.md and
CLAUDE.local.md to AGENTS.md and AGENTS.local.md. `--apply NAME` saves that project's file and what it wrote in the stack (section 3). Run it from the installed checkout: elsewhere it writes nothing and says so. Lines that begin with `!` are problems: the run goes on past
them where it can, ends in an `INCOMPLETE` line and exits 1. A secret missing from a project's `env` leaves out that variable only, and its `!` line names both.
In a repository, `.claude/settings.local.json`, `.agents/mcp_config.json` and `.codex/config.toml` get secret values only while git ignores the file. Otherwise a `!` line names
the variables and a command: `git rm --cached -f FILE` for a tracked file, or `git check-ignore -v FILE` to find the rule that lets it back in. Once git ignores the file, the next sync writes them.

### plasma skills
`plasma skills [--apply]` writes what belongs to the user rather than a project: the online skills, the skill links in `~/.claude/skills` and each plugin's
`bin/` entries in `~/.local/bin`. A file there that plasma did not write is left alone, and so is a name that already resolves elsewhere on PATH (inside WSL, a folder of a Windows drive, `/mnt/<drive>/`, does not count). What `--apply` writes into the stack is saved in git (section 3).

### plasma prune
`plasma prune [--apply]` lists, then removes, the worktrees whose pull request merged and Orca's hidden throwaway rows. A worktree goes only when its status is clean,
nothing uses it, it is not locked and GitHub says a pull request from its exact branch merged with no later commit. It needs `orca` and `gh`; without them it prints
`NOT RUN, NOT ARMED` and exits 77. `--apply` is refused outside the installed checkout.

### plasma guard
`plasma guard [NAME | --all] [--apply]` sets up the pull-request guard in each repository whose project file says `default_branch_protected`: auto-merge on, a ruleset with a
pull-request rule, the review gate's caller workflow (a PR) and, on a public repository, the Actions policy that allows `pull_request_target`. A dry-run without `--apply`, which names the `protected_paths` the pull request would add to `.github/tags.json`;
`--apply` writes to GitHub and needs a NAME or `--all`. It takes two runs: merge the pull request the first one opens, and once the gate has posted on a later pull request run the command again,
which makes `Review gate` a required check. It exits 1 and names the policy when one of the owner's Actions policies blocks the gate. A project file with a mistake is named on a `!` line and the exit is 1; without a NAME the other projects are still looked at. It exits 1, changes nothing and names the pull request when an open one from `plasma/pr-guard` goes into another branch than the default one. The `pr guard` doctor row says when it is owed.

The ruleset accepts the status `Review gate` only from the GitHub Actions app, once the gate was seen posting there (a workflow of the pull request itself can still post that status); the way back is to set
the check's source to "any source" in the repository's ruleset settings, and, since the next `--apply` binds it again, to revert the binding in `plasma/guard.py` too.

### plasma doctor
`plasma doctor [NAME]` prints one `PASS`, `WARN`, `FAIL` or `SKIP` line per check and a `SUMMARY:` line, and exits 1 on a FAIL. `NAME` scopes each check to a project and adds the
rows `project` and `generated`. A FAIL line ends with `| doc: docs/agent-guide.md#doctor-<row>`, the section of section 9 that explains it. A check with nothing to look at is
a SKIP that starts `NOT RUN, NOT ARMED`: neither a pass nor a failure.

### plasma metrics
`plasma metrics NAME [--baseline] [--usage] [--json]` reads a project's Claude Code transcripts and prints what a session loads before its first message (`--baseline`), or
which skills, servers, plugins and agents the project really uses and what each costs (`--usage`, with `--since`, `--until`, `--by-profile`).

### plasma test
`plasma test [--mutants] [--jobs N] [--shard I/N] [--expect-not-run PATH,...]` runs every tracked `test_*.py` of the engine, up to four at once at the lowest priority. `--mutants` runs
only the on-demand guard mutants. Exit 0: all passed; 77: a test could not run and was not declared in `--expect-not-run`; 1: a failure; 2: a usage error. A plugin's suite
runs in the plugin's own repository, so a group argument is refused.

### plasma plugin
What it writes into the stack is saved in git (section 3).

`plasma plugin add OWNER/REPO[@COMMIT]`, `add NAME --edit PATH`, `list`, `remove NAME` and `update NAME [--apply]` manage plasma plugins (section 4). `add` pins the repository in `config/toolchain.json` and
downloads and unpacks it itself (no mise), then makes its `bin/` commands reachable as `plasma skills --apply` does; `update` is `plasma update NAME` (a dry-run without `--apply`). Windows needs Developer Mode, since a plugin's skills are linked.

### plasma toolchain
`plasma toolchain [--fix]` checks the third-party tools that `config/toolchain.json` pins (mise installs the tools, plasma itself the plugin pins, pip the libraries; mise's `plasma.toml` and the pip file are needed only when
the list holds something for them). `--fix` installs what is missing at its pinned version and never upgrades what is present; neither uninstalls anything. The `toolchain` row runs the same check.
On Linux and macOS the libraries are looked up in, and installed into, the Python mise names (`mise which python3`, asked from the home folder), not the system's; plain `python3` is asked only when mise names none,
and pip may then refuse (PEP 668, `externally-managed-environment`). On Windows it is the Python plasma runs in. The output's line `mise: ...; python: ...` names the one that was asked.

### plasma start
`plasma start NAME [ARGS...]` starts `claude` with the environment of the launcher NAME of `config/plasma.json`; `plasma start @NAME [--dry-run]` starts it with a profile of this
project, by flags alone. `--dry-run` prints the arguments, the environment and the files and starts nothing. An unknown name exits 2, no `claude` on PATH exits 127.

### plasma list
`plasma list [NAME | @ | @NAME] [--json] [--names] [--session ID]` shows every project with a short card, one project's full card (where each skill comes from), the profiles this
folder's project offers (`@`) or one profile with its difference from the default.

### plasma config
`plasma config [NAME] [@PROFILE] --on|--off TYPE:NAME ... [--apply|--yes] [--json]` changes a project's skills (`skill:`), groups (`set:`), servers (`server:`) and options (`option:ui`,
`command_guard`, `enableAllProjectMcpServers`) each in the layer that owns it, in one all-or-nothing write. Without a terminal it is a dry-run unless `--apply`. `--names` lists
every value the flags take. The write is saved in git (section 3). `--off` takes a listed name out also when its skill, group or server is gone. `set:NAME` is `"@NAME"` in the list the project
keeps its skills in (its `skill_keep.extras` row, else its own `skills_keep`); a project that keeps every skill has each group already, and nothing is written. One skill of a
listed group cannot go off alone: the command refuses (exit 2) and prints the commands that work.

### plasma switch
`plasma switch @NAME` inside a session that `plasma start @A` started restarts claude with profile NAME and resumes the conversation; in any other session it opens a new terminal
(`profiles.terminal` of `config/plasma.json`) that resumes the session in a fork, and kills nothing. Without NAME it lists the profiles.

### plasma run
`plasma run @NAME "PROMPT" [--model M] [--cwd DIR] [--permission-mode MODE] [--timeout SECONDS] [--json]` runs one headless session with a profile and prints only its final answer
(with `--json`, claude's whole result). The model is `sonnet` unless given. After the timeout the child gets TERM and later KILL and the command exits 124. A `plasma run` inside
a `plasma run` inside a `plasma run` is refused.

### plasma secrets
`plasma secrets` says whether agents see sensitive files. `plasma secrets off` lets every agent on the machine see them for one hour, at once and without a sync; with `--stay` until `plasma secrets on`. The person runs it in
their own terminal: the hook refuses it to an agent. The logins that the native `Read` rules of Claude Code and Antigravity name stay closed, and so does what a project's command guard refuses.

### plasma shim
`plasma shim [--shell fish|zsh|bash]` prints a shell function `claude` that runs `plasma start @NAME` for `claude @NAME` and the real claude for any other call; `plasma shim --check @NAME`
is the probe the function asks. Nothing is installed: the person writes the output into their shell's own file. On Windows use `plasma start @NAME`.

### plasma lock
`plasma lock [--apply]` records the versions of what mise does not install (plugins, outside skills, MCP packages) in `config/plasma.lock.json`. With nothing to record it writes the file with empty sections. The file is saved in git (section 3).

### plasma update
`plasma update` moves the engine, the plugins, the stack and the tools to their newest version, writes the setup and checks it. It goes back by itself when the new version is broken.
A tool, a pip library and an online skill move only to a version that has been out `minimum_release_age_days` days (`config/plasma.json`: 1 when absent, 0 at once). A younger one is held: its row says until when, and the rest goes on. Any other value is refused with one line and exit 1 before anything moves.

| Form | Does |
|---|---|
| `plasma update --apply` (the same: `--apply --all`, and plain `plasma update` in a terminal) | the whole update |
| `plasma update --dry-run` (the same: `--all` alone, and plain `plasma update` without a terminal, as in an agent's shell or a script) | shows what would move and writes nothing |
| `plasma update NAME...` | shows what these would move to: an entry of `config/toolchain.json`, a plugin, or `plasma` (the engine) |
| `plasma update NAME... --apply` | moves only these, not the stack. A plugin or the engine asks about open runs first; the setup is then written and checked by `plasma update --apply` |
| `plasma update --check [--md]` | prints the pins and the lock as they are, asking upstream nothing; a stack that pins nothing is a `NOT RUN, NOT ARMED` line with exit 0 |

`--dry-run` with `--apply` is refused. A `frozen` entry never moves.

**Before anything moves** it names what is a folder of the person's own and so stays (an engine that is not a clone under `~/.plasma`, a plugin linked with `--edit`), and asks each plugin through its
`busy` key (section 1). An open run stops the update: finish or drop it as its line says. A plugin that does not answer stops it too, with the project and the command's own error: repair
that, or run `plasma plugin add OWNER/REPO` with the pin's own repository, which moves a pinned plugin without asking. A project whose file cannot be read stops it as well, since its plugins cannot be asked: the message names the file to repair. No option goes on without an answer. A plugin without the key is
named as not asked and stops nothing: see to its open work yourself.

**The new version is broken** when `plasma skills --apply` or `plasma sync --apply --all` fails and did not before, when `plasma doctor` ends without its `SUMMARY:` line, or when a row it printed
before has more FAILs than before. An old problem does not count. A row that is new, `toolchain`, `pr guard` and `plugin node` are reported with their fix and undo nothing; so is a tool that does not install, which keeps its new pin: the update of the tools stops there and says what to run, unless the tool was installed in no version before the update, which is named at the end and stops nothing. An engine whose command guard fails
its trial does not move, and what had moved goes back. The same happens when the stack stops half way because a program holds one of its files. Going back returns the engine, the plugins and the stack to the old version, and the FAIL lines that caused it are printed. When a held file keeps the engine from going
back, the command prints what finishes it.

**Exit codes.** 0: the setup is written and as good as before, also when nothing was new, a version was held or the stack stayed where it is. 1: `minimum_release_age_days` is no whole number from 0, a run is open, a plugin did not answer, a project's file cannot be read, the update went back, a tool needs the person,
or `plasma skills --apply` or `plasma sync --apply --all` failed before the update and fails the same way after it: the update stays, and a line at the end names the command to repair and run again.

**The stack** moves when it is a git repository with an upstream. The update writes pins into `config/toolchain.json` and `config/plasma.lock.json`, and the online skills they bring into their folders in `skills/`,
and saves them in git at the end (section 3). Pins left uncommitted do not block the next update; any other edit in the way does, and so do local commits: the stack stays as it is and the command prints what to type. For local commits:

```sh
git -C ~/stack pull --rebase
git -C ~/stack push
```

When the rebase stops at `config/toolchain.json` or `config/plasma.lock.json` and the person's commits changed only pins there, take the incoming version: the next update works the pins out again. A stop at anything
else is the person's to settle, or to leave with `git -C ~/stack rebase --abort`.

### plasma session-start
`plasma session-start` is the SessionStart hook: it syncs only the project the session opened in, reports only what changed or failed and always exits 0.

### plasma lint
`plasma lint (--staged | --all | --range A..B | --message FILE | --issue FILE) [--root DIR] [--docs] [--ref NAME]` scans for personal data that must not be published: home paths, addresses, private IP ranges, tailnet names,
private-key headers, access tokens (GitHub, Anthropic, OpenAI, AWS, Slack; the finding names the kind and the line, never the value), files over 1 MiB, fonts and unpinned images. `--all` is every engine file, `--range` the commits of a push (messages too, and what a merge commit adds itself), `--root` another repository's. The git hooks
in `githooks/` run it on every commit, message and push. `--docs` is the docs branch's mode: a bare date is not flagged (the text there records decisions by date) and every other pattern is;
the hooks pick it for the branch `apex-docs` (a push to that ref, a commit on that branch), so a date in an engine commit is still refused.
The name of each file is read too, by the private list and the token shapes (a token in a name is printed as `***`), and so is the name of a pushed ref (`--ref`, which `pre-push` passes) and the message of an annotated tag in a range.
A `#` line of a commit message is read, except in the `commit-msg` hook of a message an editor opened, which drops it, and in a `--message` run by hand. `--all` says how many tracked files it left out as deleted.
A push to `apex-docs`, which no pull request and so no CI reads first, is also scanned for secrets by `githooks/pre-push`: gitleaks 8.30.1 (through `mise`, else a `gitleaks` on PATH) over every commit the remote lacks (its files, and its message, file names and added lines as text; in a line of more than 100 kB a secret can be missed),
with its default rules or the `.gitleaks.toml` of plasma's checkout, never a file of the pushed branch. A finding refuses the push, also when a later commit takes the secret out: rewrite the commit that added it, which the refusal names. A merge of more than two branches at once is refused. With no gitleaks to run
the push is refused too: install gitleaks or `mise`. A false positive gets an `[[allowlists]]` entry in plasma's `.gitleaks.toml`, by `regexes` or `stopwords`: one by `paths` or `commits` holds for the files, not for the text. The lint refuses the token kinds it knows whatever `.gitleaks.toml` says.
`--issue FILE` reads the text of an issue before it is published: the title on the first line of FILE, then the body. Lines that start with `#` are read (they are headings there) and a
bare date is not flagged. Exit 0 is clean, 1 a hit, and 2 a text that was not checked, never a pass: no private list (`NOT RUN, NOT ARMED`), a file that is empty or one that is not UTF-8.

A drawing (`.excalidraw`) that holds a picture, or that cannot be read, counts as an image, however small. A file a person has looked at is pinned by path and sha256 in `PUBLIC_ASSETS` (`plasma/publish.py`). The pinned bytes at that path pass the image rule and the size rule, and the private list does not read their picture data; every other rule still reads them. A changed byte is refused until someone looks again.

### plasma init
`plasma init [--yes] [--with a,b] [--without a,b] [--from REPO]` is the first run. It checks python, git, `claude`, `pnpm` and `codex`, then writes the two homes: `~/stack` (`config/plasma.json`,
a project file for the engine's checkout, an empty registry, `config/AGENT-SYSTEM.md`, an empty `skills/`; `--from REPO` clones a repository there as the stack, refused when `~/stack` holds anything) and
`~/.plasma` (`credentials/secrets.json`, mode 600). When the stack holds `config/toolchain.json`, it names the tools and libraries this system gets and runs `plasma toolchain --fix` (it downloads: several minutes,
with nothing printed until it ends). Then it runs `plasma skills --apply`, `plasma sync --apply --all` and `plasma doctor`. A step that fails does not stop the others; init then exits 1 and names the failed steps.
To finish after a failed toolchain step, fix what it says and run `plasma toolchain --fix`, then `plasma skills --apply`: a second `plasma init` refuses, and a second `install.sh` or `install.ps1` only runs the doctor.
On a machine that is already initialised it refuses (exit 1, `already initialised -- run plasma doctor`), except when the `git hooks` row FAILs: it then sets `core.hooksPath` and nothing else (exit 0).
What it writes into a stack that is a git repository is saved (section 3). A stack with project files but no `config/plasma.json` gets the starter one, and a `note` line says so: put the old file back if there is one.

### plasma new
`plasma new @NAME [--groups [@P:]G,G] [--skills [@P:]a,b] [--server [@P:]N] [--yes] [--apply]` makes the session profile NAME for the project of the current folder (asks, in a terminal, what no flag
answers). `plasma new NAME` and `plasma new PATH` exit 2 naming `plasma project add`. The profile is saved in git (section 3).

### plasma project
`plasma project add` is its only verb (below); `plasma project` alone is a usage error.

### plasma project add
`plasma project add DIR|NAME [--template T] [--path DIR] [--name NAME] [--writes-tracked-files] [--team] [--plugin P] [--no-guard [--no-guard-reason WHY]] [--no-command-guard] [--no-git] [--apply]`
sets a project up to the whole system and prints a plan (project file, instructions, plugins, `.apex/`, hooks and guards, repository, plugin setup, missing, doctor) without `--apply`. `DIR` adopts a folder as
it is; `NAME --template T` makes the project in `projects_dir` (or `--path`) from one folder of `examples/templates/`. By default it turns `command_guard` on (`--no-command-guard` leaves it out) and
writes no file git tracks in the project. `--team` with the guard and a plugin that keeps documents also sets `docs_branch: true`, unless git already tracks files under `.apex/` (it needs an apex that accepts it beside a protected default branch):
each `apex docs commit` then pushes the documents to the branch `apex-docs` at once (in a public repository everyone can read them), and `apex docs branch`, once in each clone, after the default branch is on origin, makes `.apex/`.
A step another program refuses (GitHub, a plugin's setup command) is listed under `missing` and the rest goes on. It refuses a name already registered and one that is not kebab-case. The project file is saved in git (section 3).

### plasma completion
`plasma completion fish|zsh|bash` prints the completion script of a shell: the commands and flags from the parser, and the projects, profiles and `--on`/`--off` values asked of plasma at each tab.
Nothing is installed; the person writes the output into their shell's own file.

### plasma import
`plasma import SRC [--group NAME] [--server NAME] [--update] [--apply]` takes skill groups and registry servers from another stack (a folder or a git URL) into this one (section 3).
Profiles, projects, hooks, `plasma.json` and credentials are never taken, and the output names them as left out. What `--apply` writes is saved in git (section 3).

### plasma export
`plasma export [--group NAME] [--server NAME] OUT` writes skill groups and registry servers of this stack as a folder that another plasma imports. `OUT` must be absent or empty.

### plasma uninstall
`plasma uninstall [NAME | --integration N] [--apply]` lists, then takes out, what plasma wrote: each value of the ownership record that is still unchanged, then what is plasma's by construction (skill links,
the plugins' commands in `~/.local/bin`, a project's `.agents/skills` links, the guard hook entries, the copies of `AGENT-SYSTEM.md`), then plasma's SessionStart row and last the record. A value that was edited stays and is named on a `!` line.
`--integration N` takes out one integration's share once it is off; `NAME` one frozen project's, its servers under a folder it was in before included. When its folder is not there (a link that is gone), what plasma wrote in it stays on record and the exit is 1: make the link again and run it again. Servers on record as another project's stay and are named. A folder another project file resolves to, frozen or not, is left whole and named on a line, and the user-scope files
stay when the project's folder is the home or above it; while a project file cannot be read, `NAME` is refused: repair that file first. The checkout stays, and so do the
install script's files in `~/.local/bin` and its PATH entry, the plugins' marketplace entries in Claude Code, a project's server that has a registry name and is not on the record, the credentials, the data and the stack: the command prints how to remove each one (on Windows for PowerShell) and never runs it.
On Windows, remove the worktrees that hold a copy of a project's settings file first (`### doctor: worktree include`): the uninstall does not look in them, and the hooks in a copy start from plasma's folder, so once that folder is gone they fail there.

## 8. Setup recipes

**A fresh machine.** The person's agent runs `install.sh` (Linux and macOS) or `install.ps1` (Windows) from the engine's repository: it checks git and Python, fetches mise at a pinned version and
checks its SHA-256, clones the engine into `~/.plasma/engine`, makes `plasma` resolve from `~/.local/bin` (on Windows in Git Bash and PowerShell), runs `plasma init` (`--from REPO` for the person's own stack, whose pinned tools it installs) and ends by
saying where it left things. Then `plasma plugin add danitrrga/apex`, `plasma project add DIR`, `plasma doctor`; `plasma new @NAME` makes a profile before `plasma start @NAME` has one to start. The scripts and these commands do the writes into `~/stack` and `~/.plasma`; anything else there is
a file-tool edit from a session of the plasma project (section 6). Windows needs Developer Mode on (`developer mode` row).

**macOS.** `install.sh` runs on Apple silicon and Intel. First: git from Apple's Command Line Tools (`xcode-select --install`) and Python 3.11.4 or newer from Homebrew or python.org, since Apple's own is too old.
The PATH line goes into `~/.zshrc` alone; a person with another shell adds it by hand. Claude Code is started from a terminal, not from the Dock: the hooks run the `python3` of the PATH it started with, and with Apple's
they fail and the command guard refuses every command. The macOS part of `README.md` has the details and the line for other shells.

**The pinned tools in a person's own terminals** (Linux and macOS). plasma does not activate mise in the shell. A person who wants the tools there adds `eval "$(~/.local/bin/mise activate zsh)"` at the end of `~/.zshrc`
(bash: `eval "$(~/.local/bin/mise activate bash)"` in `~/.bashrc` on Linux, `~/.bash_profile` on macOS; `mise` in place of the path when they had their own mise). The cost: mise then picks versions by folder, so in a project that pins a Python older than
3.11.4 the hooks of a Claude Code started there run on that Python: they do not work, and the command guard can refuse every command.

**A second machine with the same stack.** A project whose folder is elsewhere there needs a link at its `project_path` (the `projects here` row prints the command); plasma writes its MCP servers under
the folder's real path, where Claude Code reads them. To leave a tool out on one system, give its entry in the stack's `config/toolchain.json` an `os` list (`"os": ["linux"]`; also `windows`, `macos`): two machines with the
same system get the same tools. A server is left out by not having what it needs: leave its secret out of that machine's `credentials/secrets.json`, or do not install its program (off Windows this is seen only
for a `command` that is a path). `plasma sync` and the `server programs` row name what was left out.

**Adopt a project.** `plasma project add ~/code/app` (dry-run), read the plan, then `--apply`; `plasma doctor app` says what is left. A clone that holds `.claude/plasma-project.json` is a team's: plasma registers it
with `shared` pointing at that file and the team's fields come from the repository.

**Add a server.** One entry in `config/mcp-registry.json` (a secret as `${VAR}`, its value in `credentials/secrets.json`), the name in the project's `servers`, then `plasma sync --apply NAME`.

**Add a skill.** A folder in `skills/` with a `SKILL.md`, then `plasma skills --apply`; a project loads it when its `skills_keep` names it.

**Work on the engine from a clone.** `plasma plugin add NAME --edit PATH` links a plugin you are editing. For the engine itself work in a git worktree: only the installed checkout writes.

**Two copies, for a person who builds plasma.** A machine that runs plasma from the folder it is built in gets no new engine from `plasma update`, which moves only a clone under `~/.plasma`. The script
`scripts/maintenance/two_copies.py` moves the machine to a clean clone in `~/.plasma/engine` and leaves the building folder and what is in it as they are. A person who only uses plasma has that clone already and
needs none of this. Run it in the building folder's main checkout (a linked worktree is refused), on Windows with `python`:

```sh
python3 scripts/maintenance/two_copies.py                  # look: tells what would change, writes nothing
python3 scripts/maintenance/two_copies.py --apply          # move
python3 scripts/maintenance/two_copies.py --undo           # look at the way back
python3 scripts/maintenance/two_copies.py --undo --apply   # go back
```

1. **Before.** Finish or drop open runs: one stops the script, and so does a plugin that does not answer. A plugin it names as not asked is the person's to check. The clone comes from the folder's `origin`, so work that is not merged there
   is not in it.
2. **The move.** In the stack it writes a `project_path` that starts with `<ROOT>` as `~/...`, so a building folder outside the home folder stops it. It then clones (a clone that is there already is brought up to date with
   `git pull --ff-only`, and what git refuses stops it), sets the clone's git hooks and writes down there which folder the machine came from (`plasma.from`), points the SessionStart row of
   `~/.claude/settings.json` at the clone, lets the clone run `plasma skills --apply` and `plasma sync --apply --all`, and changes the folder that `plasma` in `~/.local/bin` starts. A command guard that does
   not work in the folder that takes over stops the move, and the undo, while the machine still runs the other one.
3. **After.** Do what its last lines name: frozen projects (nothing is written there, so they go on running the building folder's guard, which other sessions may now edit: keep that folder on a clean commit, or take the freeze off), each plugin linked from inside the building folder with the
   `plasma plugin add OWNER/REPO` that pins it, the project files of the stack to commit and push (`git -C ~/stack status` shows them), and a launcher it left
   alone, because it is not there or not in the form the script knows (an absolute path, say): when it starts the building folder, point it at `~/.plasma/engine` by hand. Restart open sessions. `plasma doctor` checks the result.
4. **What it does not list.** In a project whose `AGENTS.md` git tracks, the block that names plasma's folder can have changed: `git status` shows it, and it is committed there. A timer or scheduled task for
   `plasma prune` still names the building folder, where `--apply` is now refused and removes nothing: point it at `~/.plasma/engine/bin/plasma`.

**When it stops half way** the machine works from one of the two folders, guards included. Repair what the message names, then type the same command again to finish, or the `--undo --apply` line to go back; steps already
done are skipped. The undo points the SessionStart row at the building folder, lets that folder write the setup and changes the launcher back to it. It works only from the folder in `plasma.from`; a building folder that was moved
or renamed since gets the line to type. It leaves the clone and the `~/...` paths in the stack, which are right
either way. The two things of step 4 are the person's again.

**When the clone's copy of the script cannot run**, the undo stops at its first step, which needs it. In a terminal of their own the person moves `~/.plasma/engine` away and types `python bin/plasma sync --apply --all` in the
building folder, which the machine runs from then on; the `--undo --apply` line then changes the launcher back.

**The building folder after the move:**

- It no longer writes the machine: `--apply`, `plasma plugin add` and `plasma init` are refused there, as in a worktree. Dry-runs work and show its own paths as changes, and `plasma doctor` run from it FAILs the guard
  rows; type `plasma doctor`, which is the clean copy's.
- Tests, worktrees, commits and its git hooks work as before. A change reaches the machine by a merge and then `plasma update`.
- The command guard protects the clean copy as plasma's own and no longer the building folder: shell writes into it pass, its `hooks/` included, and sessions of other projects may edit it.

**Update.** `plasma update --dry-run` to look, then `plasma update --apply`; exit 1 says what to do (section `plasma update`). Commit and push the files of the stack it names. The first update from a version
older than this command still runs the old code: `plasma update --apply --all`, `plasma skills --apply`, `plasma sync --apply --all` and `plasma doctor`, once.

## 9. Doctor rows

Each row below is one check of `plasma doctor`. A line names the project or file it found and, usually, the command that fixes it. `plasma doctor NAME` runs the project-scoped set; the rows `project`
and `generated` exist only there.

### doctor: project
`plasma doctor NAME` only: the project's file `config/projects/NAME.claude.json` reads and every field has its type. A FAIL names the field; fix the file by hand, since until then every sync leaves the
project out. A WARN names a field plasma does not know, with the closest one it knows: correct the name, or begin it with `_` if it is a note. See `PROJECT_FIELDS` in `plasma/lib.py`.

### doctor: generated
`plasma doctor NAME` only: the dry-run of `plasma sync NAME` writes nothing. A WARN counts pending writes, which a session start in the project writes. A FAIL means the dry-run exits non-zero, with `!` lines
`plasma sync NAME` shows. Fix: `plasma sync --apply NAME`, or the `!` line it names. A frozen project is a PASS: plasma writes nothing for it.

### doctor: skill refs
Every name in a project's `skills_keep` is installed on this machine (`scripts/sync/verify_skill_refs.py`). A WARN names a skill kept but not installed, which may live on another machine of the person's.
A FAIL is an empty `skills_keep`, a project file that cannot be read, or a `skill_keep.extras` row of `config/plasma.json` whose `@group` is no group folder of `skills/`. Fix: correct the project's
`skills_keep` or that row, or install the skill (`plasma skills --apply`).

### doctor: skills
The skills of `skills/` with their group folders. A FAIL names two folders that hold a skill of one name, since only one can be linked (rename or delete one: a skill's name is its folder's,
wherever the group puts it), a skill with no link in `~/.claude/skills` (run `plasma skills --apply`), or a real folder in the link's place (move it away, then run `plasma skills --apply`). A SKIP
means there is no skill yet (the stack's own data).

### doctor: skill names
A project skill (`<project>/.claude/skills/NAME`) named like a global one is a WARN `project:skill`: Claude Code runs the global one, not the project's. A FAIL means no project could be read at all. Fix: rename the project
skill, or delete it if it was meant to be the global one. Frozen projects are skipped.

### doctor: project roots
A FAIL when a project with skills of its own sits inside another project's git repository: Claude Code applies the outer project's settings there too, and an outer "off" beats the inner "on", so the nested
project's own skills never show. Fix: `git init` in the nested project's folder and ignore it from the outer repository, one repository per project. By name, a frozen project is a SKIP.

### doctor: frozen drift
For each frozen project, the keys of `settings.local.json` that differ from what plasma would write if it were not frozen. A WARN names them: Claude Code rewrites that file itself (approvals, permissions), so
drift is expected. A FAIL means a frozen project exists and none could be compared. Fix: lift `frozen` in the project file to bring the file back to the generator's output, or leave it.

### doctor: instruction files
A block that another tool wrote into a project's AGENTS.md or CLAUDE.md (turbo, `next dev`, a `<!-- BEGIN:name -->` marker) is a WARN with its file and line. A project folder with no AGENTS.md or CLAUDE.md is a SKIP (NOT RUN, NOT ARMED: add one); a FAIL means files exist and none could be read. plasma never writes
in a project, so the change is in that project's repository.

### doctor: agents md
Each project's AGENTS.md is a real file: a FAIL when it is a symlink or a stub that points at CLAUDE.md; a WARN when a CLAUDE.md, CLAUDE.local.md or `.claude/CLAUDE.md` in the project or any folder above it shadows
AGENTS.md in Claude Code, and when AGENTS.md expanded with the files it includes (`@path` or `@[label](path)`, a missing file counting nothing) is over 24,000 bytes, which Antigravity truncates. A FAIL
also when it checked no project. Fix: what the line says for that file. `plasma sync --migrate --apply NAME` only where it renames the file:
the project's own CLAUDE.md or CLAUDE.local.md, in a project whose `writes_tracked_files` is not false, with no AGENTS.md (or AGENTS.local.md) there yet. Elsewhere by hand: rename the file to AGENTS.md, or, when there is
one, move what it lacks into it and then remove the CLAUDE.md. For the size, trim AGENTS.md or the file it includes.

### doctor: command guard
For every project with `command_guard: true`: the PreToolUse entry of `hooks/guard_tool_use.py` is in its `settings.local.json`, the guard's config in the stack (`config/guard/NAME.json`) parses, and the wired command
refuses a canary (`cat ~/.npmrc`) and allows `git status`. The line is named `guard NAME`. Fix: `plasma sync --apply NAME`; if the entry is there, `hooks/guard_tool_use.py` itself does not refuse and the engine is at fault.

### doctor: worktree guard
For every project with `worktree_guard` on: exactly the canonical entry (matcher included) is wired and a probe in a toy worktree is refused as it should. A FAIL when no project turns it on and it was asked for.
Fix: `plasma sync --apply NAME`; if the entry is there, `hooks/worktree_guard.py` does not refuse.

### doctor: ponytail
For every project that wires `hooks/ponytail_subagent.py`: it runs once under SubagentStart, once under UserPromptSubmit (and once under SessionStart for apex's reviewer workers). A FAIL names the probe that failed;
the usual cause is the Ponytail plugin missing: `claude plugin install ponytail@ponytail`. A SKIP when no project wires it, and for a wiring project whose folder is not on this machine (nothing is written there, so nothing is probed).
Fix for a missing plugin: `claude plugin marketplace add DietrichGebert/ponytail` first (Claude Code must know the marketplace), then the `claude plugin install` above.

### doctor: memory
`scripts/sync/memory_doctor.py`: memory is the one subsystem that fails silently, so each project is checked on its own backend. One backend per project at most (`memory-backend` FAILs for two). Once one project has a memory,
the row is a WARN naming the projects that have none; `{"known": {"NAME/memory-backend": {"why": "...", "since": "..."}}}` in `config/memory-known-empty.json` silences it for one (a name outside `known` is a FAIL). claude-mem-lite: its store directory exists and is writable, rows were written, the plugin is enabled and installed.
**Hindsight** (a `memory` field naming it), with the client staged at `~/.hindsight/coding-agents/dist/claude-hook.js`: `hindsight-hooks`, the two rows `claude-hook.js` (UserPromptSubmit) and `claude-stop-hook.js` (Stop) are in the
project's `settings.local.json` by exact command (fix: `plasma sync --apply NAME`); `hindsight-node`, `node` is on PATH (the rows run it); `hindsight-server`, one `GET <url>/health` answers within five seconds (a stopped
server is a FAIL naming the URL). The check never writes a memory. **With no client staged** the project's line is `NOT RUN, NOT ARMED: the client is not staged on this machine, so nothing was looked at -- run
`npx @vectorize-io/hindsight-coding-agents install claude-code`...`: another machine runs that Hindsight. After that command, describe the server `hindsight` in `config/mcp-registry.json`;
the next `plasma sync` takes out the one the installer registers for every project (its line says `moved the user-scope MCP servers ...`), which is intended. The row is neither a PASS nor a FAIL. A bots file has no memory and is left out. Codex checks (`codex-trust`, `codex-untrusted`) run while Codex is on. The row runs on Windows too.

### doctor: toolchain
`config/toolchain.json`'s tools (mise; a plugin pin is plasma's own download), npm and pip libraries and files are installed at their pinned
versions, a file counting as current when the list holds nothing for it. On Windows with Smart App Control on, mise cannot run (it is not signed)
and the FAIL says so; only a tool pinned for mise needs it. A FAIL lists each failing entry; a WARN a pip library present at another version, a tool for which the person's own mise config asks another version,
or an npm tool whose program a server of `config/mcp-registry.json` starts and no PATH folder has (`plasma toolchain` says where npm put it; fix: add mise's `shims` folder to PATH, `%LOCALAPPDATA%\mise\shims` on Windows);
nothing here changes any of them. A SKIP when there is no list or it pins nothing. Fix for a FAIL: `plasma toolchain --fix` installs what is missing and never upgrades what is present. Fix for a pip library at
another version: the `pip install NAME==VERSION` that the line names. Fix for a FAIL that names `minimum_release_age_days`: correct the key in `config/plasma.json` (a whole number of days from 0).
On Linux and macOS a PASS for a library speaks of the Python mise names, not of the system's `python3`, which may lack it. The person's own mise config can change which Python that is: a version it asks for that is
installed is the one looked at (`python` is then a WARN); with one that is not installed, or `system`, mise names none, so plain `python3` is looked at and `--fix` can end in pip's refusal. Fix for that: `mise install`
the version that config asks for, or take the request out of it, then run `plasma toolchain --fix` again.

### doctor: owned
The ownership record (`~/.plasma/state/owned.json`): every value plasma last wrote is compared with its file. A WARN names a claim whose value changed or went since plasma wrote it, by file and `at`, never a value; a FAIL
means the record cannot be read. A SKIP: nothing was recorded yet. Fix: `plasma sync --apply --all` rewrites the record from what plasma writes; an entry changed by hand is left alone, or repaired when its row still exists.

### doctor: integrations
One line per integration of `config/plasma.json` (`codex`, `agy`, `consent`): a FAIL when it is on and what it needs is missing (the tool is not on PATH), a SKIP when it is off; one per `user_hooks` row that names a script, a
FAIL when the file is not there (a prompt or tool-call hook that cannot start exits 2 and refuses everything); and a closing count. A WARN when `claude` is not on PATH
or does not run (the shim mise leaves once nothing requests claude), with the official install command of the system: Claude Code updates itself, so plasma neither pins nor installs it. Fix: install the missing tool, restore the script,
or switch the integration off.

### doctor: consent
Linux only. While `integrations.consent` is off it is a SKIP. On, the first problem is a FAIL with its fix: `hooks/consent_guard.py` cannot be loaded, `config/gateway.json` is missing or invalid, the adapter is missing
(it needs Omarchy), no project declares `production` (the window would never open), `~/.claude/settings.json` lacks the `--consent` entry with `"onFailure": "block"`, or the smoke test (a push to a production branch
with no one to ask must exit 2 with `CONSENT_UNATTENDED:`) fails. On Windows and macOS the row is a SKIP, since the window is Linux-only.

### doctor: powershell deny
Windows only: the `settings.local.json` of each project with `command_guard` or `worktree_guard` has the deny rule for Claude Code's PowerShell tool (Claude uses Git Bash, whose commands the guard reads). A FAIL names the project; fix: `plasma sync --apply NAME`.
A project with neither guard keeps the tool. A SKIP elsewhere.

### doctor: worktree include
Windows only, a SKIP elsewhere: the main checkout of each managed project names `.claude/settings.local.json` in `.worktreeinclude`, the list of files that Orca and Claude Code copy into each new worktree before the agent starts, so the
agent has the project's guard, permissions and plugins from its first message. `plasma sync` adds that one line, at the end of a file the person wrote, and has the clone's `.git/info/exclude` hide the settings file, and `.worktreeinclude` too when plasma made it
(to commit that file, `git add -f`). A linked worktree, a project in a subfolder of its repository and a folder without git get no line. A copy is never refreshed: a change of the project's setup reaches the next worktree, not one that exists.
The row says how many main checkouts it looked at; a WARN names each one without the line. Fix: `plasma sync --apply NAME`; in a file that git tracks or that is a link plasma writes nothing, so add the line there by hand (and commit it).

### doctor: codex hooks
By `codex_harness` in `config/plasma.json`: false (the default), `~/.codex/hooks.json` must hold the hook for sensitive files and no other command plasma wrote; true, it must hold every row plasma writes. A FAIL names the difference or a file that does not parse.
Fix: `plasma sync --apply --all` brings the file in line; a file that does not parse is Codex's own to repair. A SKIP while Codex is off.
A right file is then put to Codex: the row asks `codex app-server` (`hooks/list`) in the environment of this terminal, and is a PASS only when Codex says it runs every row plasma writes, trusted and turned on. A WARN names each hook that is
`not there`, `untrusted`, `modified` or `turned off`: Codex runs a new or changed hook only after the person approved it once, with `/hooks` in Codex, and plasma writes no approval. With no `codex` on PATH, no answer in ten seconds or an answer in
another shape, the row is `NOT RUN, NOT ARMED` and says what was not asked.
A terminal of Orca sets `CODEX_HOME` to a home Orca builds from `~/.codex`, so plasma reads and writes `~/.codex` there too (any other `CODEX_HOME` is used as it is). A hook missing from that home is copied into it at Orca's next start of an agent.

### doctor: codex leftovers
Only while Codex is off: what plasma wrote for it is gone from `~/.codex/hooks.json`, from `~/.codex/skills` and from each project's `.codex/` and `.agents/skills` (these links stay while Antigravity is on, which reads them too). A FAIL names what is still there.
Fix: `plasma sync --apply --all`, and `plasma skills --apply` for the links in `~/.codex/skills`. What the line calls left alone (an environment table that no longer has plasma's shape, the table of a server that left the registry, a `.bak` plasma cannot judge) no sync takes out, and it may hold
secrets: look at it, take it out by hand, and sync again. While something is left alone, a table with a registry server's name in that file is still taken out at each sync. A `.codex/config.toml` that plasma has no record of writing is not looked at, and a skill link with no record is named and left alone: `plasma uninstall --integration codex --apply` takes those links out.

### doctor: codex trust
With Codex and `codex_harness` on, every managed project is `trust_level = "trusted"` in `~/.codex/config.toml`. A WARN when that file does not exist yet; a FAIL when it marks a project untrusted or omits one. A bots file is left out. Fix: open the project
once in Codex and trust it.

### doctor: codex skill gaps
Projects whose `common_opt_out` (on a common skill) or `common_exclude` Codex cannot enforce: it has no per-project hiding of a global skill. Informational; the project's trim holds for Claude Code only.

### doctor: agy hooks
With Antigravity on: plasma's PreToolUse entry in `~/.gemini/config/hooks.json` is the matcher and command plasma renders, and that command allows a benign `read_file` and denies one of a secrets path (a hook that always allows
must not pass). A WARN while `plasma secrets off` holds. Fix: `plasma sync --apply --all`. A SKIP while agy is off.

### doctor: agy deny
With Antigravity on: every secret-read deny rule is in `~/.gemini/antigravity-cli/settings.json`. Fix: `plasma sync --apply --all`. A WARN says a path of plasma's holds a character no deny rule can name (a `)`); move that folder.

### doctor: agy apex
With Antigravity on and a project that lists a plugin agy loads: the plugin is registered in `~/.gemini/config/plugins.json`, and its agents are translated into `~/.gemini/config/agents/`. Fix: `plasma sync --apply --all`; a translated
agent file that plasma did not write is left in place and named.

### doctor: agy skill gaps
Projects whose `common_opt_out` or `common_exclude` Antigravity cannot enforce: it has no per-project hiding of a global skill. Informational.

### doctor: harness gaps
One SKIP per feature a harness that writes on this run does not get (its entry in `docs/harness-support.md`), so the doctor names what plasma cannot give it. Nothing to fix; `codex_harness` true gives Codex hooks (not the command guard) and MCP servers.

### doctor: secret deny
Every rule of `SECRET_DENY` (`plasma/hooks.py`) is in `permissions.deny` of `~/.claude/settings.json`: the harness's own refusal of the secret stores, which no hook stands in for. A FAIL names each missing rule, or says the file
is missing, unreadable or holds a `permissions` of the wrong shape (the fix is then by hand). A WARN when the checkout's path cannot be named in a rule. Fix: `plasma sync --apply --all`.

### doctor: sensitive files
The hook that keeps sensitive files from agents is in `~/.claude/settings.json`, refuses `cat` of a canary that is not there and lets `git status` run. A WARN while `plasma secrets off` holds: `plasma secrets on` ends it.
Fix of a FAIL: `plasma sync --apply --all`.

### doctor: secret store
`~/.plasma/credentials/secrets.json` is there and holds a JSON object: every reader opens it directly, so no `${VAR}` resolves without it. A FAIL when it is missing (a `config/secrets.json` beside it may hold the values:
move it) or not an object; fix: create it by hand as `{}`, with mode 600 on Linux and macOS. A WARN while an old `config/secrets.json` is a file or folder that can hold stale values: compare it with the store, then delete it.

### doctor: framework ignore
For every project that lists a plugin with an `ignore` block, git answers as the plugin needs for sample paths (its working documents not ignored, its per-project file and worktree folders ignored), asked of a scratch repository
with the project's layout. A FAIL names the path and the rule `file:line` that is wrong (the machine's global ignore file included). Fix: `plasma sync --apply NAME` rewrites the block; `framework_ignore_block: false` in the project
file switches it off. A SKIP when no project lists such a plugin.
`.claude/apex.json` (the generated file) holds this machine's paths (`main_checkout`, the `production` list): never commit it. In a project with `writes_tracked_files: false` plasma never overwrites a copy the repository tracks (committed from another machine,
say): the sync prints `NOT written: tracked by the repo: untrack it or set writes_tracked_files ...`, and this row FAILs, with or without `framework_ignore_block: false`. Fix: `git rm --cached .claude/apex.json` and commit (the block or the
exclude then keeps it out), or take `writes_tracked_files` out of the project file so plasma owns the tracked files.

### doctor: framework fields
For every project that lists a plugin with a settings file, which of the plugin's fields (`protected_paths`, `checks_quick`) the project file leaves unset. A SKIP, `NOT RUN, NOT ARMED`, names them: they need someone who knows the project.

### doctor: framework tags
For every project that lists a plugin with a `catalogue`, which tag catalogue it reads (the project's `.github/tags.json` on the default branch, or the plugin's) and how many tags and `protected_paths` globs it counted. A FAIL names the
project, the cause and the file to edit. When apex refuses a `project.repos.NAME.path` entry, the cause is the plugin, not the catalogue: NAME not installed is `plasma plugin add OWNER/NAME` (or `plasma plugin add NAME --edit PATH`),
and an entry pointing at a plugin linked outside the workspace (apex takes only a folder inside it) is fixed by a path inside the workspace or by taking the entry out of `project.repos`. Any other setting
apex refuses is named with the file that sets it: the project file, or the project's shared file. A SKIP when none could be asked (no git, no default branch).

### doctor: pr guard
Every guarded repository (`default_branch_protected`) has auto-merge on, a ruleset with a pull-request rule and `Review gate` accepted only from GitHub Actions (or from another app, if the owner chose one), the review gate's caller on the default branch with one pin, a catalogue holding the protected paths, and, if public, the Actions
policy that allows `pull_request_target`. A FAIL names what is missing and the command: `plasma guard NAME --apply`, or `review and merge pull request N` while the guard's own pull request waits for you.
A FAIL that `Review gate` is accepted from any source comes without the command while the gate was not seen posting: open a pull request on which it posts first. A SKIP when no repository asks, no installed plugin brings the review gate, or `gh`, its login or the network is missing.

### doctor: profiles
For every project that declares `profiles`: each offered profile resolves, is not empty and has session files that can be built, and a `claude` that runs is on PATH, at a version that takes profile instructions. A FAIL names `project/profile` and the
cause, or gives the official install command. A SKIP when no project offers a profile. A project whose folder is not on this machine is left out and named in the detail. It runs on Windows too.

### doctor: doctor_extra
The `doctor_extra` rows of `config/plasma.json`: `[name, argv, fix]`, each a Python script with its arguments (`python3` before it may be written or left out) that exits 0 when healthy, shown as a row of its own (the last line of its output, and its fix when it fails). A row that is not that shape is a FAIL,
never skipped; with an optional fourth element `needs` it is a SKIP where that program is missing. Fix: what the row's own fix says.

### doctor: local plugins
A FAIL while `local_plugins` in `config/plasma.json` is not empty: nothing reads it any more. A SKIP when the key is empty. Fix: link the folder with `plasma plugin add NAME --edit PATH`, then empty `local_plugins`.

### doctor: developer mode
Windows: this process may make a symbolic link. A FAIL when Developer Mode is off and the account is not an administrator: plasma links each skill and the projects' AGENTS.md, and nothing stands in for a link. Fix: Settings > System >
For developers > Developer Mode, then a new shell. Always a PASS on Linux and macOS.

### doctor: portable config
One stack serves every machine, so the data holds no absolute home path, only `~/...` and `<STACK>/...`. A FAIL names each `file:key`, the value and its portable form. The count of files it read is in the line; zero is a FAIL.
Fix: write the portable form in that file.

### doctor: stale engine path
`config/` and `skills/` are the person's stack (`<STACK>`, `~/stack`), not folders of the checkout (`<ROOT>`), so a `<ROOT>/config/...` or `<ROOT>/skills/...` in `plasma.json` or a project file points at a folder that is gone.
A FAIL names each reference and its `<STACK>` form. Fix: write the `<STACK>` form.

### doctor: server programs
The registry servers that the projects on this machine list, and whether this machine can start each (a path that is no file, a program that is not an `.exe` on Windows). A WARN names each server left out here and the projects that list it:
the generator leaves it out of them and the shared config keeps it for the machine that has the program. Fix: install the program, or leave it. A SKIP line of the same row names each server left out because its secret is missing
in `credentials/secrets.json`, with the secret's name: add it to that file and run `plasma sync --apply --all`, or leave it missing to keep the server off this machine. A profile's server whose secret is
missing is left out too: `plasma start @PROFILE`, `plasma run` and `plasma switch` name it on stderr and the `profiles` row in its detail. A missing secret of a profile's own `env` still refuses the start.
A FAIL names each server whose entry in `config/mcp-registry.json` is not an object, which also refuses a profile that lists it. Fix: repair that file.

### doctor: projects here
The registered projects whose folder is not on this machine, named on one SKIP line: plasma writes nothing for them, and a `project_path` with a typo looks the same, so it stays visible. Fix: correct `project_path` if it is a typo; if the folder is elsewhere on this machine, make a link at that path with the command the row prints, then `plasma sync --apply NAME`.

### doctor: plugins
Each plasma plugin a project lists is a folder of `~/.plasma/plugins/` with a `plasma-plugin.json` the reader takes. A FAIL names a missing one with where to get it, or why its manifest was refused (and a `guide` it names that is not a file).
Fix: `plasma toolchain --fix` for a pinned one (it installs and links it, at the pinned commit), else `plasma plugin add OWNER/REPO`, or correct the manifest. `plasma doctor NAME` looks at the plugins of that project.

### doctor: plugin node
For each plugin of this machine whose manifest has `node`, the linked version and a pinned one that is unpacked and not linked are compared with the
Node on PATH. A FAIL names the plugin, the version needed and what was found. Fix: install that Node or a newer one (how is up to the person), then
`plasma update`, which links a version that waits. Until then the plugin stays at the version it had, and the `toolchain` row is a WARN for that pin.
A SKIP when no installed plugin has the key.

### doctor: plugin cli
Each entry of an installed plugin's `bin/` resolves, from a plain process's PATH, to the link or shim `plasma skills` made in `~/.local/bin` (how Antigravity and Codex, and any shell, reach a bare `apex`). On Windows each entry is looked up twice: the `.cmd` shim as
cmd.exe and PowerShell find it (PATHEXT), and the sh shim as Git Bash finds a bare name (never a `.cmd`). A FAIL names the entry and the fix:
`plasma skills --apply`, or add `~/.local/bin` to PATH (a new shell), or rename a command that already resolves elsewhere. With neither `agy` nor `codex` on, the same is a WARN: Claude Code runs a plugin's commands without
`~/.local/bin`, so only a person's terminal lacks them. A SKIP when no installed plugin has a `bin/` entry.

### doctor: long paths
Windows: a WARN names each repository where a worktree would put a tracked file at 260 characters or more while its `core.longpaths` is not true. Fix: `git config core.longpaths true` in that repository. Always a PASS elsewhere.

### doctor: hook programs
Every hook of `~/.claude/settings.json` can start: a FAIL names each whose program is not an existing file (the interpreter of a deleted virtualenv or an older Python) or whose first word no PATH folder holds. A row that is a shell script (first word `if`, `case`, `[`, `exec`, ...), as Orca's are, has no program to look for: the detail counts it apart, and a settings file of only such rows is a SKIP. Claude Code lets a call through when its hook cannot
start, and SessionStart cannot repair itself. Fix: `plasma sync --apply --all` rewrites plasma's own rows with the current interpreter; remove or repair a row that is not plasma's (its own tool repairs it; `plasma sync` does not).

### doctor: git hooks
`core.hooksPath` of plasma's own checkout is the absolute path of its `githooks/` (in a linked worktree, the main checkout's, where the shared config lives). A FAIL names the cause: unset, relative (the old `githooks`, which git reads
from the folder a hook runs in, so a worktree of a branch with no `githooks/`, such as the `.apex/` worktree of `apex-docs`, ran no personal-data check and no secrets scan at all), or another folder. Fix: run `plasma init`: on a machine that is already initialised it sets that one path and nothing else (exit 0) when this row FAILs, and with the path right it is the refusal `already initialised`.
The hooks find `bin/plasma` from their own folder. A SKIP (NOT RUN, NOT ARMED) when the checkout is not a git repository.

### doctor: orca leftovers
How many worktrees and hidden Orca rows `plasma prune` would remove, counted offline (a merge is judged by the local `origin/<default>`). A WARN with the count: run `plasma prune`. A SKIP when `orca` is missing or will not answer;
a FAIL when it lists no worktree at all.

### doctor: stack saved
Whether each file of the stack is saved in git: its content is the one in HEAD, or in `refs/plasma/saved` (waiting in the pull request of a protected stack, on its `plasma-saved/` branch). Offline, and ignored files are not looked at.
A PASS says how many files it looked at and how many wait. A WARN names the first five files that are not saved, with a count: `plasma sync --apply NAME` saves a project file, git the rest. A change undone while its pull request is open is one of them until the next save, and so is a folder ending in `/`, which is its own git repository and never saved. A SKIP when the stack is no git repository, and in the doctor that `plasma init` or `plasma update` runs, before their files are saved.
