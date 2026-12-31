# Plasma's Python: a first size for a move to TypeScript

## Short answer
- Plasma is about twice Apex: **39,300 lines** of code and **71,100 of tests**, against Apex's 17,600 and 35,600 (`wc -l` on tracked files, without `plugins/`, `apps/`). The skill-bench tasks add 11,500 lines of Python that are data.
- The map points to **after this phase**, with one small Plasma change **inside** it: Plasma runs and imports Apex as Python today.
- **That change must be installed before Apex's TypeScript arrives.** If Plasma cannot run Apex's `busy` command, `plasma update` updates nothing, itself included (`plasma/plugins.py:787`, `plasma/update.py:741`, `:863`).

## Areas
| Area | Code | Tests | What is in it |
|---|---|---|---|
| Core | 7,600 | 10,100 | `cli.py` 3,225, `lib.py` 1,940, `sysutil.py`, terminal screens, test runner |
| Generators | 8,900 | 18,000 | `sync`, `mcp`, `hooks`, `skills`, adapters (Claude, Codex, agy), `scripts/sync/` |
| Setup and installer | 6,300 | 12,600 | `install.sh`, `install.ps1`, `new`, `configure`, `uninstall`, `launch`, `toolchain` |
| Hooks and guards | 5,000 | 10,800 | `hooks/`; 180 lines of it are already JavaScript |
| Benches and metrics | 3,500 | 1,500 | skill-bench, auto-mode, usage; the metrics scripts are already `.mjs` |
| Maintenance and dev | 3,000 | 2,700 | prune, two copies, `scripts/dev/`, CI script |
| Plugins and file swap | 1,900 | 6,200 | `plugins.py`, `swap.py` |
| Update and lock | 1,100 | 3,000 | `update.py`, `lockfile.py` |
| Publish lint, git hooks | 800 | 2,300 | `publish.py`, `githooks/` |
| PR guard | 700 | 1,800 | `guard.py` |
| Repo kit | 500 | 2,200 | `repo-kit/` |

About 110 of 146 test files (59,000 lines) load engine code in-process, by a text search; those cannot test a TypeScript version. The engine changes fast: `hooks/guard_tool_use.py` in 77 commits since the start of December, `cli.py` in 74.

## What runs on every agent call
| Program | When | Lines | Start, 3 runs (ms) | Cap |
|---|---|---|---|---|
| `sensitive_files.py` | each shell, Read and Grep call, every session, every project (`plasma/hooks.py:100`) | 365 | 65, 66, 67 | 15 s |
| `read-injection-scanner.js` (Node today) | after each Read (`hooks.py:82`) | 183 | 48, 45, 48 | 10 s |
| `guard_tool_use.py` | every tool call, projects with `command_guard` (`skills.py:169`) | 1,482 | 76, 60, 63 | 10 s |
| `worktree_guard.py` | each write and shell call, projects with `worktree_guard` (`skills.py:171`) | 1,407 | 73, 76, 60 | 10 s |
| `guard_tool_use.py --consent` | each shell and MCP call, with the consent switch on (`hooks.py:95`) | +1,367 | 114, 103, 103 | 300 s |
| `ponytail_subagent.py` | subagent start, each prompt, session start, where wired | 164 | 186, 56, 55 | 10 s |
| `bin/plasma session-start` | once per session (`hooks.py:109`) | the engine | not run (it writes) | 60 s |

| Bare start (one Windows PC, Python 3.12, Node 26) | ms |
|---|---|
| `python -P -c ""` | 33, 30, 25 |
| `node -e ""` | 39, 46, 46 |
| Node with one line of TypeScript on stdin | 63, 64, 74 |

- **Slower start:** some tens of ms on each call, far under every cap. No time is saved: the JavaScript hook already starts in about the time of a small Python one. Not measured: under load, a large `.ts` file, Linux.
- **Failing start:** what each harness does with a hook that fails is in `docs/harness-facts.md:62-80`, `:181`, `:236`. A missing script exits 2 with Python (a refusal) and 1 with Node (not one), both tried here. So a Node guard needs a tiny launcher that turns any load error into a refusal. Codex also skips a changed hook until the person trusts it again (`:237`).

## What runs before anything is installed
| Program | Needs today | Node there? |
|---|---|---|
| `install.sh`, `install.ps1` | sh or PowerShell, git, Python 3.11.4+ (`install.sh:65`, `install.ps1:123`) | not checked, not installed |
| `bin/plasma init`, `bin/plasma.cmd` | Python | no: `init` copies no tool list (`examples/toolchain.json:2`) |
| `githooks/` | sh, Python | only if the machine has it |
| CI and the review gate | runner | yes |

- Node is optional today: without it the doctor says SKIP (`plasma/cli.py:2714`) and the one Node hook row is left out (`hooks.py:133`). A guard row must never be left out that way.
- On Windows with Smart App Control the installer leaves mise out (`install.ps1:138`), so Node needs another way there. A plugin also cannot say that it needs a program (no such manifest key, `plugins.py:52`): a TypeScript Apex needs that check.

## What Plasma and Apex share as code
| Link | Where | If Apex is TypeScript |
|---|---|---|
| Plasma **imports** Apex's `core.tags` and `core.globs` (`validate`, `classify`, `rank`, `owner_merges`, `matches`) | `plasma/guard.py:337` | `plasma guard` and its doctor row break; Apex needs a command that answers in JSON |
| Plasma **runs** `catalogue` and `busy` with its own Python | `plugins.py:787` | doctor `framework tags` fails, `plasma update` refuses |
| Plasma reads Apex's answers: JSON shape, `... tags:` lines, fixed error phrases | `plugins.py:821-862` | must stay word for word |
| `bin/apex` and `apex.cmd` linked into `~/.local/bin` | `plugins.py:1271` | fine if it stays `#!` plus a `.cmd` that uses only `%~dp0` |
| Plasma writes `.claude/apex.json`, Apex reads it | `plugins.py:410-428` | unchanged |
| Hooks know Apex's names and files | `ponytail_subagent.py:38`, `:123`, `worktree_guard.py:300` | unchanged if names stay |
| Each has its own `sysutil.py` (locks, processes, Windows rights); no import | `plugins/apex/lib/apex/sysutil.py:1` | already two copies; then in two languages |

- **Apex first, Plasma later:** gained: the installer and the guards stay as they are, and the phase does not triple. Lost: every Apex user needs Python and Node, and no code is shared between the two.
- **Do not** keep a Python copy of the tag rules in Plasma: the gate and the doctor could then judge differently.

## Order, if Plasma moves
- **Least risk first:** benches, repo kit, `ponytail_subagent`, maintenance scripts. Little depends on them.
- **Then:** publish lint, PR guard (easier once Apex is TypeScript, which it can then import), the sync generators one command at a time.
- **Most dangerous:** the guards (a mistake lets a call through), update and file swap (the old version tries the new one by running `hooks/*.py` with Python, `swap.py:223`), the installer (runs where Node is not), and the generators that write the user's settings.

## Read and not read
- Read in part or whole: `bin/plasma`, `bin/plasma.cmd`, `install.sh`, `install.ps1`, `plasma/hooks.py`, `lib.py`, `plugins.py`, `guard.py`, `swap.py`, `update.py`, `skills.py`, `cli.py`, the hooks, `githooks/pre-commit`, `docs/harness-facts.md`, `checks.yml`, Apex's `plasma-plugin.json`, `bin/apex`. Other areas were sized from file names and module headers. Guesses: the lasting cost of the move, and that a Node guard starts about as fast as the Python one. No suite was run.

## Pieces
| Unit | Code / tests | Needs before | While half moved | Risk |
|---|---|---|---|---|
| Plugin contract (**in this phase**) | two functions / PR guard, tag row tests | Apex's JSON command | nothing, if installed first | medium: update depends on it |
| Benches, usage | 2,700 / 800 | nothing (usage: core) | nothing | low |
| Repo kit | 500 / 2,200 | nothing | nothing | low |
| `ponytail_subagent` | 160 / 300 | nothing | one row changes | low |
| Maintenance, dev | 3,000 / 2,700 | core for some | two languages for tools | low |
| Publish lint, git hooks | 800 / 2,300 | a list of what it reads of `lib` | commits need both | medium: a wrong pass publishes data |
| PR guard | 700 / 1,800 | core, Apex in TS | two readers of project files | medium: writes GitHub rules |
| Sync generators | 8,900 / 18,000 | `lib` in TS | two readers of one config | high: output must be byte-identical |
| `sensitive_files` | 365 / 400+ | launcher that refuses on error | agy loads it in-process (`adapters/agy.py:33`) | high: every call |
| Command, worktree, consent guards | 4,300 / 6,000+ | same; the engine loads two of them in-process (`lib.py:524`, `cli.py:1000`) | two path rules to keep alike | high |
| Plugins, swap | 1,900 / 6,200 | core | plugin state read twice | high |
| Core | 7,600 / 10,100 | nothing | every other unit waits or bridges | high |
| Update, lock | 1,100 / 3,000 | core, swap | crossover needs a bridge release | very high |
| Setup, installer | 6,300 / 12,600 | a way to get Node first | fresh installs need both | very high |

## What can be dropped instead of moved
| What | Evidence |
|---|---|
| `factory_branch`, `factory`, `factory_ui_bugs`, `ui_image` | `plugins.py:410-428`; in Apex the first two show only in a doc and a test, `ui_image` nowhere. `context.md` already removes the old switches |
| `scripts/dev/posix_calls.py` (187 lines) | checks Python only; goes when no Python is left |
| Python probing: `plasma.cmd`, git hook loops, `-P`, module shadow tests | only Python needs them |
| `scripts/maintenance/two_copies.py` (318, tests 589) | a one-time move, but not dead: `update.py:477` still points to it |
| skill-bench tasks (11,500 lines) | data, not Plasma's code: keep in Python |

## What must stay the same for others
| What | Who depends on it |
|---|---|
| Hook answers: exit 2 and a stderr line; agy's JSON | Claude Code, Codex, agy |
| Hook command lines in user settings: old spellings removed by exact command | every installed machine |
| `bin/plasma session-start` in that row: it names the only checkout that may write (`lib.py:1608`). Change row and reader in one release | the write gate |
| Hook `.py` paths, for at least one release | open sessions, the old updater |
| Generated files, byte for byte; the ownership record | user projects, `sync`, `uninstall` |
| `doctor` rows and the `SUMMARY:` line | `update.py:653`, agents, `docs/agent-guide.md` |
| Exit codes: `test --expect-not-run` 0/77/1/2, lint 2 = not checked, prune 77 | CI, git hooks, agents, the timer |
| `plasma-plugin.json` keys | Apex and other plugins |

## Questions for the owner
1. Should Plasma move after the factory works (the map's suggestion), or inside this phase and make the phase about three times as large?
2. When Apex needs Node, should every new Plasma install get Node, or only machines that add Apex?
