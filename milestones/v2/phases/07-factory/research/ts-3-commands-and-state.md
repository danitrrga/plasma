# Commands, state, config, plans and the OS layer: what moving them to TypeScript means

Mapper 3. Paths without a prefix are in Apex (`plugins/apex`); `plasma/...` is Plasma. Read: `bin/`, `routes.py`, `state.py`, `config.py`, `plan.py`, `plan_step.py`, `plan_form.py`, `docs_branch.py`, `sysutil.py`, `textopts.py`, `util.py`, my `commands/` files, the callers below (mostly by search). Not read: the insides of `core/`, `execute/`, the other commands, most tests.

## Main facts

- My area is 5,915 lines of Python: 3,860 in the entry and the components, 2,055 in eight command files.
- **The import graph sets the order, not the command list.** `config` is imported by about 28 Python files, `state` by about 23, `sysutil` by 16, `plan` by 10 (the wave code among them). A component cannot leave Python until its last Python importer has left. Moving a command earlier means two copies of its rules.
- **`bin/apex` is run by Python in five places**, so it cannot simply become a TypeScript file: Plasma (`plasma/plugins.py:780-788`, `sys.executable`), the wave run calling itself (`lib/apex/execute/run.py:457`), the line typed into the run's terminal (`lib/apex/execute/relaunch.py:90-95`), the Orca plugin (`orca/src/run.ts:37`) and the tests (`tests/helpers.py:317-320`).
- **Speed will not come from the language.** It comes from the launcher and from the daemon not starting a process for every step (see "Start time").

## Every command and who calls it

"Skills" means Apex's skills and playbooks. `docs/agent-guide.md` names them all and is not repeated. "Parsed" means a program reads the output.

| Command (`apex ...`) | Called by | Parsed |
|---|---|---|
| `model`, `path` | skills all the time (`$(apex path ...)`), `agents/demo.md`, `agents/planner.md` | `path` by the shell |
| `discuss` | skills discuss, heal, wayfinder, gather-context, premortem, ui-walk; `agents/demo.md` | JSON by agents |
| `panel [--cost] [--prs]` | the Orca plugin every 5 s and 30 s (`orca/src/worker.ts:91,106`) | **yes** (`orca/src/model.ts:113`) |
| `session`, `session attach` | skills execute, setup-documents, wayfinder, discuss; playbooks | `--json` by agents |
| `phase list/find/new/remove` | skills; `agents/pre-mortem.md`; `list` also the user's own Orca skill; `new` named in the Orca panel text | `--json` by agents |
| `heal new`, `subphase new`, `milestone new` | skills heal and wayfinder; `agents/planner.md` | the printed folder |
| `audit`, `stage` | skills execute, discuss, wayfinder; `playbooks/orchestrating.md` | TSV / line by agents |
| `docs commit` | skills execute, heal, setup-documents, wayfinder | no |
| `docs branch` | once per clone; Plasma prints it as the next step (`plasma/new.py:773`) | no |
| `plan lint/brief/status` | skill premortem; agents planner, pre-mortem, post-mortem; `status` also execute | `--head` JSON, exit codes |
| `walk start/stop/browser/converge` | `skills/execute/references/ui-walk.md`, `closing.md`; agents ui-walker, ui-verifier | `run.json`, exit 77 |
| `rounds` | skill execute | line, exit code |
| `verify` | `agents/executor.md`, README | evidence line |
| `agent start/wait/answer` | skills premortem, recap, orchestrating (sessions that are not Claude Code) | JSON by agents |
| `tags list` | **Plasma `doctor`** (`plasma-plugin.json` `catalogue`), `agents/planner.md` | **yes** (`plasma/plugins.py:821-834`) |
| `tags arm` | skill execute (closing), **Orca plugin** (`orca/src/worker.ts:207`) | last line and exit code |
| `tags record` | the user's own Orca skill (the review record) | exit code |
| `tags check/audit/sync/label` | only the guide names them | no |
| `pr status`, `pr wait` | skill execute (closing), the user's Orca skill | line, exit code |
| `wave run`, `wave` (summary), `wave close`, `wave list`, `wave remove` | skills; panel text | last line, exit code |
| `wave list --open` | **Plasma `update`** (`plasma-plugin.json` `busy`, `plasma/plugins.py:796-820`) | **yes**: every line is an open run |
| `wave merge/report/review/findings/fix` | the wave run itself (`run.py:503,515,1323,1510`); by hand only `wave fix` (ui-walk) | **yes**, by the run |
| `wave new`, `wave cost`, `wave setup` | guide; a mention in the playbooks; `setup` in `branch.md` | no |
| `worktree phase/seat/remove` | skills execute (branch.md), premortem; the user's Orca skill | JSON line |
| `base`, `scratch new` | agents executor, reviewer, review-verifier, security-reviewer; the worker briefs (`execute/brief.py:307,314`) | exit 42/43, the printed path |

Plasma's hooks call no command. They read a file a run writes, `apex-worker.json` (`plasma/hooks/ponytail_subagent.py:115-123`). The gate imports `lib/apex/core` as Python instead of calling a command (`gate/review_gate.py:47-48`).

## "General components, commands as thin layers"

Already thin: `model`, `stage`, `plan`, `discuss`, `verify`, `rounds`, most of the state commands (`commands/state.py:3` says so). Not thin:

| Where | What is inside the command | Component it should be |
|---|---|---|
| `commands/state.py:230-503` (about 270 lines) | which documents to publish, the ignore rules, commit, pull, rebase, push | `docs`, together with `docs_branch.py` |
| `commands/docs_branch.py:51-207` | checks, branch and worktree setup | `docs` |
| `commands/walk.py` (656) | app lifecycle, browser driver, allow-list, findings | `walk` |
| `commands/panel.py` | the whole view model | a reader of state and runs |

What it would mean for this surface:
1. A component takes typed values and returns typed values. It never prints or exits. The daemon calls it in the same process instead of starting `apex` again, as the run does today (`run.py:457`).
2. A command is: parse arguments, call one component, print, choose the exit code. One table holds name, arguments, help and handler. Today the table (`routes.py:14-74`) holds names and each module parses its own way.
3. One error type per meaning, mapped to an exit code in one place. **The codes differ today and callers depend on them**: a `StateError` is 1 in the state commands (`commands/state.py:571-573`) and 2 in `stage`, `rounds`, `plan` and `panel`.

## One TypeScript program while other commands are still Python

The cleanest way found:
1. A TypeScript entry owns the table of moved commands. Everything else it passes on, unchanged, to Python with the same stdin, output and exit code. Python keeps `routes.py` for what is not moved, so no name is listed twice.
2. The Python entry moves out of `bin/`, unchanged. A `.py` left inside `bin/` gets a "not reachable on Windows" note from `plasma skills` (`plasma/plugins.py:1270-1300`).
3. `bin/apex` becomes a few lines of `sh` that start Node, and `bin/apex.cmd` the same for Windows. The entry needs the `.ts` name for Node to strip types, and `bin/apex` has none. Both shapes are what Plasma's shims expect (a `#!` file and a `.cmd`).
4. Change the five Python callers. Plasma's one is a change in Plasma, landed first: `_ask` picks Python or Node from the file (or the manifest's `catalogue` and `busy` keep naming the Python file until those two move).
5. Let the tests choose the entry (`tests/helpers.py:317`). 43 of 73 test files start `bin/apex`; the same black-box cases then judge both. 61 of 73 also import Python modules; those parts are written again.

The other way (keep the Python entry and let it start Node for moved commands) pays both start times, on the commands that are meant to be faster.

Traps while two languages share a project:
- **Locks do not cross.** Python locks with `msvcrt.locking` or `flock` (`sysutil.py`, `_take`). Folder numbering (`state.py:714-724`), the one-run-per-branch lock (`execute/cleanup.py:225-245`) and the check lock (`core/verify.py:181`) each need all their users in one language. From my knowledge of Node, not tried: it has no built-in call for either lock, for Windows job objects (`sysutil.spawn_group`), for a process's start time or for a private Windows ACL.
- `panel` and `wave list` ask whether a run is alive through that lock, so they move with the run loop.
- **Two writers of `audit.tsv`.** One rule today: one writer, one write per row, on a real append handle (`state.py:595-652`, `sysutil.open_append`). Node's append mode on Windows needs a test before both write.
- Python writes CRLF to a pipe on Windows and escapes non-ASCII in JSON; Node does neither. The test helper hides CRLF (`tests/helpers.py:322`).
- The argument parser of the state commands (`argparse`) accepts shortened long options. A new parser should say whether it does.

## Start time

Windows 11, three runs each, warm, from the main checkout, in ms. No command measured here writes anything.

| What | ms |
|---|---|
| `apex model researcher small` from Git Bash (how agents call it) | 292 / 298 / 266 |
| the same through `apex.cmd` | 159 / 153 / 150 |
| the same as `python bin/apex ...` | 91 / 90 / 89 |
| a Node twin of it in TypeScript (two git calls, read the config; from stdin) | 98 / 93 / 99 |
| Node passing on to the Python command | 162 / 166 / 157 |
| bare `python -c pass` / `node -e 0` / Node running one small `.ts` file | 23-28 / 39-43 / 60-64 |
| `apex panel` | 300 / 330 / 311 |
| `apex wave list --open` | 221 / 212 / 214 |
| `apex tags list --json` | 229 / 227 / 252 |

- From Git Bash, two thirds of the time is the launcher: a shell shim, then a shell line that starts Python once only to see that it runs (`bin/apex:2`), then the real run. `apex.cmd` probes too (`bin/apex.cmd:11-13`).
- Node itself starts no faster than Python here. A moved command that still runs git will take about as long as `python bin/apex` does today.
- A pass-through from Node (about 160) is still quicker than today's Git Bash path.

## 1. Pieces

Lines: Python, then the tests that name the piece. Order is a suggestion.

| Piece | Lines / tests | Needs first | What breaks half moved | Risk |
|---|---|---|---|---|
| A. The door: entry, pass-through, `textopts`, `util` | 412 / about 690 | Node on each machine; the Plasma change | a caller that still runs the old file | medium: every command goes through it, Windows quoting |
| B. `config` | 476 / 630 | A | two readers of `.claude/apex.json`; Plasma reads its error texts | high: used everywhere |
| C. OS layer (`sysutil`), ported as each user arrives | 606 / 410 | a decision on locks and job objects (question 3) | Python and Node cannot hold each other's locks | high on Windows |
| D. `state` core | 901 / 1,700 (+250 single-writer guard) | B, C | two numberers, two audit writers | high |
| E. state commands, `stage`, `session` | about 360 / 1,900 | D | a phase made by one, staged by the other | medium once D holds |
| F. `docs commit`, `docs branch` | about 650 / 1,260 and more | B, little of D | nothing: only its own two commands import it | high: it resets, rebases and pushes |
| G. plan files: `plan`, `plan_form`, `plan_step` and the command | 1,443 / 1,550 | B, D, the tag code (`core/tags`, `core/trusted`) | the Python wave loop still imports them: two copies; the tag code too, which the gate reads in Python | medium; move with the wave loop |
| H. `model`, `path` | 47 / 90 | A, B | nothing | low: a good first proof of A |
| I. `discuss` | 101 / 210 | B, D | nothing, read only | low |
| J. `walk` | 656 / 1,300 | the daemon's Orca, worktree and process layers | nothing else imports it | medium: job objects, browser driver |
| K. `panel` | 272 / 250 | the run loop, `pr`, cost | the Orca sidebar goes blank | low; move last or replace |

Tests for `single writer` and for `git reset --hard` scan Python sources (`tests/test_single_writer.py`). The same two guards are needed for the TypeScript from its first write, or they stop covering it without a FAIL.

## 2. What can be dropped instead of moved

| What | Evidence | Note |
|---|---|---|
| The refusals of old and gone names (`routes.py:14-74` old column, `:84-93`, `:128-139`) | no skill, agent, playbook or plugin source calls an old name (searched) | exit 2 plus "unknown command" would remain |
| The former folder and branch name (`state.py:33,150-162,417`, `commands/docs_branch.py:20,99-105`, the check in `bin/apex:95-104`) | serves only a clone not yet renamed | question 2 |
| `wave merge/report/review/findings` as commands | only the run calls them | they become functions of the daemon loop |
| The Python probe in both launchers | only there to find Python | goes when the last Python command goes |
| `discuss start` (the hidden word) and `--json` there | `commands/discuss.py:1` says `--json` changes nothing | keep accepting `--json`, skills pass it |
| `sysutil.is_private` | only tests use it (`tests/test_sysutil.py:308`, `tests/fake_orca.py:619`) | |

`textopts` stays: it keeps the owner's words and app text away from the shell (`textopts.py:3-4`).

## 3. What must stay the same for others

| What | Who depends on it |
|---|---|
| `bin/apex` and `bin/apex.cmd` exist, start with no argument change, pass the exit code | Plasma's shims, Claude Code's plugin PATH, Orca plugin, every prompt |
| `catalogue` and `busy` commands of the manifest; `tags list --json` with `source` and `catalogue.tags.*.paths` | `plasma doctor`, `plasma update` |
| **Error texts** of `config` and `tags list`: the prefix `<name> tags:`, "NOT RUN", "not in a git repository", "no project.default_branch configured", `project.repos.NAME.path `, "not a folder inside the workspace" | matched by text in `plasma/plugins.py:837-875` |
| `wave list --open`: silent when nothing is open, one line per run, exit 0 | `plasma update` refuses on any line |
| `panel` JSON, with `roadmap` and `activity` as lists | `orca/src/model.ts:113` |
| `tags arm` exit code and last line | `orca/src/worker.ts:207` |
| Exit codes: `base` 42 and 43, `walk` and `pr wait` 77, `pr wait` 3 and 124, wave run 0/1/3, `rounds` 1 when spent | skills and agent files, which branch on them |
| Last lines: `run <R> <state>: <why>`, `rounds n/m`, `evidence <sha> ...`, the `chain:` lines of `plan status`, the count line of `plan lint` | skills, agents |
| Command spellings | prompts, permission rules of projects |
| `audit.tsv` (`date kind sha detail rc`), the session file (exactly `subproject`, `phase_dir`), `runs/<id>/state.json`, the folder names | both languages while half moved; phases already on disk; the public documents branch |
| Plan files: JSON frontmatter between `---` lines and the fixed headings | planner agents, existing phases |

## 4. Questions for the owner

1. **Do the everyday commands have to work when the daemon is off?** If yes, state, config and documents run inside each command and need locks that work between processes. If the daemon must be on, they are simpler, but a stopped daemon stops phases, documents and the sidebar.
2. **May old things go without a transition?** Old command names, the former folder name `.fwx/` and branch name, and the wave step commands. Only yes if no clone or person still relies on them.
3. **May Apex depend on a package with compiled code (or ship a small helper) for what Node lacks?** Locks and Windows process groups. Without it the rules that the Windows version learned are rebuilt in a weaker form.
