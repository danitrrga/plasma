# Install, update and everything around Apex that expects Python

Paths that start with `A:` are in Apex's repository, the others in Plasma's. "Read" means seen in the code, "docs" means an official page, "guess" is marked. Nothing was built or tested.

## Short answer
- Apex can run as `.ts` straight from its folder: no build, no packages. The limits are listed below.
- Plasma depends on Apex being Python in two places. It runs `bin/apex` with its own Python, and `plasma guard` imports Apex's Python.
- **Do not replace `bin/apex` before Plasma changes.** With an old Plasma and a `bin/apex` that Python cannot run, `plasma update` refuses to move anything, itself included.

## Components

| What | Expects Python how | Where |
|---|---|---|
| `busy` and `catalogue` | `[sys.executable, bin/apex, ...]`, 30 s limit. The first word of the command is taken to be a Python file | `plasma/plugins.py:780-794`, `docs/agent-guide.md:21` |
| `plasma update` | asks `busy` before it moves anything | `plasma/update.py:618-638`, `:741`, `:863` |
| `plasma doctor` row `framework tags` | runs `catalogue`, reads its JSON and its error texts | `plasma/plugins.py:821-910` |
| `plasma guard`, row `pr guard`, `project add` | loads `core.tags` and `core.globs` from the one Python package in `gate.lib` | `plasma/guard.py:337-357`, `:529-565`, `plasma/new.py:870-892` |
| the same | finds the gate's files by parsing the script's Python imports | `plasma/guard.py:130-157`, `:166` |
| review gate workflow | `sparse-checkout set gate lib data`, then `python3 .../review_gate.py` | `A:.github/workflows/review-gate.yml:104`, `:114-116` |
| `A:bin/apex` | a `sh` line finds Python, the rest is Python | `A:bin/apex:1-2` |
| `A:bin/apex.cmd` | `python`, else `py -3` | `A:bin/apex.cmd:12-23` |
| Orca worker | runs `bin/apex` through Python | `A:orca/src/run.ts:32-47` |
| install texts | "Python 3.11 or newer"; Node "optional" | `A:README.md:129`, `A:apps/webpage/src/content/docs/apex/install.md:12`, `apps/webpage/src/content/docs/plasma/install.md:16` |

**What does not depend on it** (read): Apex has no Claude Code hooks (`A:.claude-plugin/plugin.json`, no `hooks/` folder). Plasma translates the agent files for Antigravity itself (`plasma/adapters/agy.py:752`). `permissions.json` allows only `gh` and `git` commands. Plasma's own hooks only read Apex's data (`hooks/ponytail_subagent.py:115-123`, `hooks/worktree_guard.py:296-313`).

### The keys of `A:plasma-plugin.json`

| Key | What Plasma does | Runs Python? |
|---|---|---|
| `harness` | `claude`: registers the folder as a directory marketplace (`plasma/plugins.py:679-681`) | no |
| `permissions_file` | lints it and copies `allow` (`:257-271`) | no |
| `guide` | a path only (`:213`) | no |
| `ignore`, `settings`, `worktrees` | writes `.claude/apex.json`, the ignore block, extra directories (`:556-600`, `:315`) | no |
| `catalogue`, `busy` | runs them (`:780-794`) | **yes, with Plasma's Python** |
| `gate` | exactly four paths (`:127-138`); `plasma guard` reads and imports them | **yes** |

Apex uses no `scripts` key. That key would only write `python3` and `python` permission rules (`:235`).
The manifest is strict: an unknown key, or one more key inside `gate`, refuses the **whole** file (`:130`, `:198-200`). A refused file is not harmless: the next sync skips Apex and then removes its ignore block and `.claude/apex.json` (`:669-672`, `:682-684`), and `busy` is no longer asked (`:810-812`). So a new key always reaches Plasma first (ADR 0030).

## Flow: how a version is installed and replaced
1. `plasma plugin add` or `update` downloads GitHub's archive of one commit and unpacks it into `data/plugins/apex/<commit>` (`plasma/plugins.py:964`, `:1015-1063`). No `npm install` or other step runs.
2. `plugins/apex` is a link, swapped to the new folder (`:1151-1157`). The old folder is not touched.
3. `bin/` entries get a link in `~/.local/bin` (Windows: a copy of `apex.cmd` and a `sh` shim), rewritten on a move (`:1182-1208`, `:1495`).
4. Plain `plasma update` moves the plugins with the **old** engine's code and the engine last, then runs `skills`, `sync` and `doctor` with the new one and goes back if something got worse (`plasma/update.py:734-800`).
5. `plasma plugin add`, `plasma plugin update apex` and `plasma update apex` move Apex alone. Old Plasma with new Apex is therefore possible, also on a second machine or with an engine that cannot follow.

### Who stays on the old version

| Process | After the link moves |
|---|---|
| a running Python `apex` (a wave run) | old: it resolves the real path (`A:bin/apex:26`, `A:lib/apex/execute/orca.py:44`) |
| a running Node process | old, the same way: Node resolves the main file's link by default (guess from Node's defaults, not run) |
| an open Claude chat typing `apex` | **new at once**: its PATH holds `plugins/apex/bin`, the link (seen on the machine read) |
| that chat's skills and agents | loaded in place from the link; re-read at the next start or `/reload-plugins` ([docs](https://code.claude.com/docs/en/plugins/loading)) |
| old folders | never removed by Plasma: ten or more were on the machine read; no code deletes a pin |

**This goes against `context.md`** ("a thread ends with the version it began with"). Folders per version exist, but a worker chat follows the link. To hold a version the daemon must call `apex` by the real path and start workers with that folder (`claude --plugin-dir <folder>` replaces the installed plugin, [docs](https://code.claude.com/docs/en/plugins/loading)). Not tried.

The daemon: start it from a real path, let it restart itself from the link between two steps, and keep an old folder while a thread or daemon uses it. Cleanup must therefore ask Apex which folders are in use.

Without Plasma (`claude plugin install`), Claude Code copies each version to its own cache folder and removes an old one 14 days after an update, skipping one a session uses (docs, same page). Whether it sees a daemon as a user is not said.

## What a person needs

| | Today | With TypeScript |
|---|---|---|
| Linux, macOS | git, Python 3.11 (3.11.4 with Plasma), Claude Code | plus Node; Python stays for Plasma |
| Windows | the same, plus Git for Windows, Developer Mode (Plasma) | the same |
| Who installs Node | nobody | the person: Claude Code's native install needs none ([docs](https://code.claude.com/docs/en/setup)) |

- **Version**: `.ts` runs without a flag from 22.18 and 23.6; stable from 24.12 and 25.2 ([docs](https://nodejs.org/api/typescript.html)). Node 24 and 26 are the long-support lines ([schedule](https://github.com/nodejs/Release)). Suggested floor: 24.12.
- **Plasma does not install Node by itself.** `examples/toolchain.json:5` lists it, but no command copies that file. `install.ps1:132-154` leaves mise out where Smart App Control blocks it, so there Node comes from winget or nodejs.org. `plasma init` only says SKIP without it (`plasma/cli.py:2714`); one hook is then left out (`plasma/hooks.py:49-56`).
- **Without Node** (with a Python launcher kept): skills load, `apex` commands fail. The launcher must say which version is needed. If `busy` fails, `plasma update` stops. If `catalogue` fails with a text holding `NOT RUN`, the doctor skips it (`plasma/plugins.py:837`) and an update does not go back; other texts are a FAIL and it does.
- **PATH**: a timer, a service or an app started from the desktop may not have `node` on PATH (guess). The daemon should record the full path and check it at each start.

## Running `.ts` without a build: what forbids it

| Rule | Effect |
|---|---|
| Node refuses `.ts` under `node_modules` (docs) | Apex must never ship as an npm package. Neither install route puts it there |
| No packages are installed by Plasma, nor by Claude Code for a plugin loaded in place (docs) | no runtime dependency, or a committed bundle. Apex needs none today |
| Only erasable syntax: no `enum`, runtime `namespace`, parameter properties, decorators, `.tsx` (docs) | check in CI with `tsc` and `erasableSyntaxOnly` |
| `import type` for types, file extension in every import (docs) | `verbatimModuleSyntax`; `A:orca/src/worker.ts:7-8` imports without `.ts` today |
| `tsconfig.json` is not read (docs) | no path aliases |
| Stripping goes by extension (docs; an extensionless entry was not tried) | `bin/apex` stays a small launcher that imports a `.ts` file |
| Every file in `bin/` becomes a command on PATH (`plasma/plugins.py:1270-1295`) | keep the sources outside `bin/` |
| Dev packages (TypeScript itself) | put `package.json` in the new folder, not the root: at the root, Claude Code runs `npm ci` in its cached copy when there is a lockfile (docs) |

**Orca and the panel.** `orca/src` is loaded by Orca as `.ts`; `orca-ui` is the only build: esbuild into `orca/panel/panel.js`, committed, no CI check (`A:orca-ui/build.mjs:1-4`, `:47`). `A:orca/src/model.ts` has no imports and already is the shared type of `apex panel`'s output (`orca/`, `orca-ui/`), so the daemon can share it. `run.ts` imports only Node, but `worker.ts` needs `.ts` on its imports before plain Node can load it. The plugin is loaded by hand (`A:docs/agent-guide.md:533`), not by Plasma.
**Website.** `A:apps/webpage` (Astro, pnpm, Node 24 in CI) is not part of a run. Only its texts change.

## The order of the two repositories
1. **Apex, no Plasma change needed.** Move code to `.ts` behind the same command line. `bin/apex` stays Python and hands moved commands to Node. `busy`, `catalogue` and the four `gate` paths keep working. The gate's own modules (`core.tags`, `core.globs` and what the gate script imports) **stay Python** until step 4 is done.
2. **Apex first as well:** a command that validates a tag catalogue, classifies paths and matches protected paths (Python is fine at first).
3. **Plasma:** (a) run `busy` and `catalogue` by what the file is (shebang or suffix), with Node found by full path and a clear message without it; (b) call the command of step 2 instead of importing, and drop the Python import walk; (c) a Node check in doctor and install texts. A new manifest key, if wanted, belongs here.
4. **Every machine runs `plasma update`.** Nothing in Plasma lets a plugin say "I need Plasma of at least this version", so this is checked by hand.
5. **Apex:** the gate workflow runs Node. Callers are pinned to a commit, so they keep the old gate until `plasma guard --apply` moves the pin. Keep the inputs `engine_repo` and `engine_sha` (`plasma/guard.py:56-81`); add the new folder to the sparse checkout; set up a pinned Node in the job.
6. **Apex, last:** remove the Python launcher.

If a machine gets stuck anyway: `plasma plugin add danitrrga/apex@<older commit>` asks no `busy` (`plasma/update.py:611-615`). `plasma update plasma` does ask it, so it does not help.

## Files read
Plasma: `plasma/plugins.py`, `update.py`, `guard.py`, parts of `swap.py`, `toolchain.py`, `cli.py`, `hooks.py`, `install.ps1`, `install.sh`, `examples/toolchain.json`, `.github/workflows/review-gate.yml`, ADR 0004 and 0030, website docs (by search).
Apex: `plasma-plugin.json`, `bin/apex`, `bin/apex.cmd`, `permissions.json`, `.claude-plugin/`, `orca/` (manifest, `run.ts`, `protocol.ts`, tsconfig; `model.ts`, `worker.ts` in part), `orca-ui/` (build, package, tsconfig), `.github/` (both workflows, `tags.json`), `gate/review_gate.py` (head), `data` (by search), `README.md`, install page, parts of `docs/agent-guide.md`.

## Limits
Plasma reaches Apex only through files and commands (table below). It imports Apex code in one place, the guard. Apex reads nothing of Plasma's code.

## Unproven
- Whether Orca's loader accepts imports ending in `.ts`, which Node its worker runs on, and whether it follows the link after an update.
- Whether an open chat re-reads a skill's text from the new folder before `/reload-plugins`.
- Node's handling of an extensionless launcher and of a linked main file: from docs and defaults, not run.
- Node's version on GitHub's runners; `node.exe` under Smart App Control; `node` from mise shims on Windows. Not looked at.
- Codex and Antigravity beyond what Plasma's code does.

## 1. Pieces

Lines are of today's files; "shared" means another map counts them too.

| Unit | Python / test lines | Needs first | While half moved | Risk |
|---|---|---|---|---|
| Launcher: Python `bin/apex` hands commands to Node; `apex.cmd` | 129 / 321 (`test_entry.py`) | a Node floor | two runtimes; Node needed for moved commands | medium: every command goes through it |
| Node check and texts (Plasma, both sites, README) | new / new | the floor | nothing | low |
| Plasma runs `busy`, `catalogue` by file kind | about 130 / 355 and part of the update suites | nothing | nothing if both kinds work | medium: a wrong answer blocks or wrongly allows an update |
| Plasma guard calls a command, not imports | about 95 / part of 1532 (`test_pr_guard.py`) | the Apex command | guard and `pr guard` fail if Apex's package changes first | high: writes repositories' merge rules |
| Gate in TypeScript (script, tags, globs, record; shared) | 184 + 226 + 53 + 290, workflow 122 / 569 + 395 + 416 | the guard unit released | two rule sets until callers are re-pinned | high: decides what merges |
| Orca worker starts Node | 101 TS / 59 | the launcher; nothing while `bin/apex` is Python | sidebar shows nothing if the start fails | low |
| Remove old version folders (Plasma, new) | none today | Apex says which folders are in use | disk grows as now | high: deleting a folder in use breaks a thread |
| Remove the Python launcher | minus 129 | every machine on the new Plasma | an old Plasma cannot update itself | high |

## 2. What can be dropped instead of moved

| What | Evidence |
|---|---|
| the search for Python in `apex.cmd`, `bin/apex` line 2 and `A:orca/src/run.ts:32-47`, `PYTHONIOENCODING` (`:61`) | needless once the entry is Node; drop only with the launcher |
| `plasma/guard.py` `gate_files` (the Python import walk) | its one reader found by search is a file count in a pull request's text (`guard.py:629`); it also refuses an unreadable gate script, which a new check must keep |
| `factory.ui_bugs` and `project.factory_branch` in `.claude/apex.json` | `A:docs/agent-guide.md` says nothing reads them; written at `plasma/plugins.py:410`, `:419` |

## 3. What must stay the same for others

| Contract | Who depends on it |
|---|---|
| `bin/apex` (starts with `#!`, executable) and `bin/apex.cmd` that locates itself only by `%~dp0` | PATH in Claude chats, the `~/.local/bin` links and shims (`plasma/plugins.py:1182-1208`), Orca worker |
| `apex wave list --open`: one line per run, empty when none, exit 0, within 30 s, run in the project | `plasma update` |
| `apex tags list --json`: `source`, `catalogue.tags.<tag>.paths` | the doctor row (`plasma/plugins.py:828-834`) |
| Error texts: `<name> tags: ...`, `NOT RUN`, "is not a commit", "not inside a git working tree", "not in a git repository", "no project.default_branch configured", the three `project.repos.<name>.path` refusals, `project.<field>` | parsed at `plasma/plugins.py:837-875` |
| `.claude/apex.json`, schema 1 | written by Plasma, read by Apex (`plasma/plugins.py:398-437`) |
| `apex-worker.json` with `role` in the worktree's git folder | `hooks/ponytail_subagent.py:115-123` |
| `.apex/` layout and `.claude/worktrees/` | the ignore block and the worktree guard |
| `agents/*.md` and `skills/` with their headers; names `apex:reviewer` and `apex:security-reviewer` | Claude, Codex, Antigravity, `hooks/ponytail_subagent.py:38` |
| the workflow's path, inputs `engine_repo`, `engine_sha`, status `Review gate`, `data/tags.default.json`, the catalogue format | every guarded repository and `plasma guard` |
| `apex panel` JSON and `apex tags arm --pr N` | the Orca sidebar (`A:orca/src/model.ts:66-78`, `worker.ts:207`) |
| the manifest's keys (`plasma/plugins.py:52-53`) | every installed Plasma |

## 4. Questions that only the owner can answer
1. Node becomes a program every Apex user must have. Should Plasma's installers check for it (or install it) for everybody, or should only Apex say so? The first makes Plasma need Node although Plasma itself does not.
2. "No build, no packages" keeps install and update as simple as today, but every library is then off the table. Is that the rule for Apex and the factory, or may a library come in at the price of a committed bundle?
