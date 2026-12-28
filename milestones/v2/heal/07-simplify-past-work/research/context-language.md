# What ties the engine to Python: facts only

For a possible later question, whether to write everything in TypeScript. Nothing here is a proposal. Read at commit `de658905`. Every
statement was read in the file named beside it or printed by the command quoted; what was not checked is under Unproven.
Times are not here: another agent measures them into `.git/apex/heal-07/speed.md`.

## Components

- `bin/plasma`, `plasma/`: the command and the engine. No package file: the engine has no `pyproject.toml`, `setup.py` or
  `requirements.txt` of its own and runs from its git checkout (`git ls-files | grep -E 'pyproject|setup\.|requirements'` finds only the
  kit's skeleton, a benchmark task and `.github/requirements-ci.txt`).
- `plasma/sysutil.py` (791 lines): the operating-system layer. `scripts/dev/posix_calls.py` refuses a new raw system call outside it.
- `hooks/`: four Python hooks and one JavaScript hook, started by the agent programs.
- `scripts/`: the generators, benchmarks, maintenance and metrics (metrics is JavaScript).
- `tests/`, `hooks/test_*`, `scripts/**/test_*`, `repo-kit/test_*`: plain scripts, no test framework.

## 1. What depends on Python or its standard library

**Third-party packages.** The engine, the hooks and the generators import none. The list came from parsing the imports of every tracked
`.py` file with `ast` and comparing each with `sys.stdlib_module_names`. Two exceptions, neither in the engine:

- `yaml` (PyYAML 6.0.3): one test, `repo-kit/test_kit.py:149`, pinned by hash in `.github/requirements-ci.txt`. Without it no rendered
  YAML is parsed and the test says NOT RUN.
- `PIL`: one picture builder of the docs, `docs/assets/src/build.py:67`.

**What Node's own library has beside it.** Run on the installed Node v26.14.0: `require("module").builtinModules`, and `in` checks on `fs`
and `process`. It has no TOML parser, shell-word splitter, Python tokenizer, tar or zip archive reader, registry access or file lock
(`fs.flock` is absent). It has `node:sqlite`, `zlib`, `process.execve`, `path.win32` and `path.posix`, `os.setPriority`, raw terminal mode,
and `node:ffi`, which prints an experimental warning when loaded.

| Python piece | Where | What it is used for |
|---|---|---|
| `ctypes` (kernel32, ntdll, advapi32, shell32, ole32) | `plasma/sysutil.py:167-295`, `:568-791` | job objects, a process started suspended, whether a pid lives, the account's profile folder, the user's SID, owner and access list of a file, a file private from its creation |
| `ctypes` (libc `prctl`) with `preexec_fn` | `plasma/sysutil.py:154-164`, `:193` | Linux: a child ends when its parent does |
| `ctypes` (`GetLongPathNameW`) | `hooks/guard_tool_use.py:127-134` | the long form of the system's own folders |
| `fcntl.flock`, `msvcrt.locking` | `plasma/sysutil.py:99-112` | the lock around every sync |
| `msvcrt.open_osfhandle` | `plasma/sysutil.py:791` | a Windows handle turned into a file descriptor |
| `pwd` | `plasma/sysutil.py:322` | the account's home, whatever HOME says |
| `winreg` | `plasma/sysutil.py:477`, `plasma/uninstall.py:773` | reads only: Smart App Control and the user PATH |
| `termios`, `tty`, `select` | `plasma/selector.py:18-25`, `:120`, `:219-234` | the arrow-key menu; the file has no `msvcrt` branch |
| `os.execvpe` | `plasma/launch.py:662` | POSIX: `plasma start NAME` becomes `claude`; Windows runs a child (`:660`) |
| `shlex.shlex` with chosen punctuation | `hooks/guard_tool_use.py:362-366` | the one tokenizer all rules of the command guard read; also `scripts/bench/auto_mode.py:218`, `scripts/maintenance/data_history_homes.py:81` |
| `shlex.split`, `quote`, `join` | 18 files, for example `plasma/lib.py:1598`, `plasma/hooks.py:198`, `plasma/skills.py:185` | on Linux and macOS a hook's identity is the quoted line itself, compared by exact text (comment above `plasma/lib.py:1584`) |
| `tokenize` | `hooks/consent_guard.py:266-281` | reads Python code inside a command |
| `ast` | `plasma/guard.py:138-139` | follows the imports of a plugin's Python gate script |
| `tomllib` | `plasma/mcp.py:374` to `:834`, `plasma/adapters/codex.py:286`, `scripts/sync/memory_doctor.py:163` | reads TOML. Writing is the engine's own code (`plasma/mcp.py:330-394`), checked by reading it back (`:593`) |
| `tarfile` with the `data` filter | `plasma/plugins.py:969-985` | unpacks a plugin; the filter sets the floor of Python 3.11.4 (`plasma/cli.py:2628`). `tarfile` also in `plasma/update.py:200`, `repo-kit/kit.py:237`, `scripts/dev/dryrun_cmp.py:51` |
| `sqlite3` | `scripts/sync/memory_doctor.py:339`, `:366` | opens a database read-only |
| `importlib` by path | `bin/plasma:17-20`, `plasma/lib.py:871`, `hooks/guard_tool_use.py:1285`, `plasma/guard.py:339-342`, eight files of `scripts/` | loads the engine, a generator, the consent rules or a plugin's code by its path, not through `sys.path` |
| `runpy` | `plasma/swap.py:22`, `:232`, `scripts/bench/skill_bench.py:59-61` | tries a new version's hook before an update lands |
| `sys.excepthook` | `hooks/guard_tool_use.py:39-50`, end of `plasma/adapters/agy.py` | turns a crash into a refusal |
| `difflib` | `plasma/suggest.py:7`, `scripts/dev/dryrun_cmp.py`, `scripts/dev/support_table.py` | "did you mean", and diffs in a log |
| `ntpath`, `posixpath` side by side | `plasma/sysutil.py:327-388` | the path rules of one system used on another |

`zipfile` is imported by one test (`tests/test_install_scripts.py:52`) and by no engine file.

**Behaviour, not a module.**

- The bytes written are Python's: `json.dumps(indent=2, ensure_ascii=False)` (`plasma/lib.py:793-796`). CI compares the Linux dry-run of a
  pull request with its base byte for byte (`.github/workflows/checks.yml`, job `dryrun_cmp`), and `AGENTS.md` calls that output an API.
- `re` is called 302 times in 32 files that are not tests, with 36 lookbehinds in 6 files
  (`grep -hoE '\bre\.(compile|match|search|sub|fullmatch|findall|finditer|split)\('` and `grep -hoE '\(\?<[!=]'`).
- A project's `secret_paths` are Python regular expressions written by the user (`plasma/cli.py:618`, `hooks/guard_tool_use.py:1268`).
- `os.path.realpath` is named 223 times in 40 files; the containment rules rest on it (`plasma/sysutil.py:327-346`).
- `subprocess.run`, `Popen` and `check_output` are named 102 times in 32 files.

## 2. What runs before a step, at a prompt or at a session start

| When | What | Language | Who starts it, and where the line is made |
|---|---|---|---|
| Before each tool call, in a project with `command_guard` | `hooks/guard_tool_use.py --project NAME` | Python | Claude Code; `plasma/skills.py:163-173`, no matcher, limit 10 s (`:156`) |
| Before Write, Edit, MultiEdit, NotebookEdit and Bash, in a project with `worktree_guard` | `hooks/worktree_guard.py --project NAME` | Python | Claude Code; `plasma/skills.py:165` |
| Before Bash and MCP calls, with the consent integration on (Linux only, `plasma/lib.py:45`) | `hooks/guard_tool_use.py --consent`, which loads `hooks/consent_guard.py` and asks through `scripts/consent/omarchy` | Python | Claude Code; `plasma/hooks.py:92` |
| Before each tool call of Antigravity | `plasma/adapters/agy.py --guard-hook`, which starts `guard_tool_use.py` as a second process | Python, two processes | agy; `plasma/adapters/agy.py:220-242`, `:1450` |
| After each Read | `hooks/read-injection-scanner.js` | JavaScript, node | Claude Code; `plasma/hooks.py:79`; the row is left out without node (`:128`) |
| At a session start | `bin/plasma session-start` | Python, then one more Python process for each of the two generators | Claude Code; `plasma/hooks.py:101`, `plasma/cli.py:59-62`, `:2308`, `plasma/lib.py:1959` |
| At a prompt and at the end of a turn, in a project whose `memory` is Hindsight | `claude-hook.js` and `claude-stop-hook.js` of that client | JavaScript, node, not the engine's code | Claude Code; `plasma/memory.py:36`, `:63` |
| At a prompt, a subagent start and a session start, where a project's own `hooks` name it | `hooks/ponytail_subagent.py`, which runs `node -e` on another plugin's file | Python and node | Claude Code; `hooks/ponytail_subagent.py:107` |
| At any event | the user's `user_hooks` rows and a project's `hooks` | any program | `plasma/hooks.py:242`, `plasma/lib.py:257` |
| In the shell, for `claude @NAME` | a shell function that asks `plasma shim --check` | shell, then Python | the user's shell; `plasma/shim.py:22-46` |
| At Tab | `plasma list --names` and `plasma config --names` | shell, then Python | the user's shell; `plasma/completion.py:6-8`, `:135` |
| At a commit and a push | `githooks/pre-commit`, `commit-msg`, `pre-push` | shell, then `plasma lint` in Python | git, through `core.hooksPath` |

`plasma sync` typed by a person loads the generators in its own process (`plasma/cli.py:2140-2171`); the session start runs the same scripts
as separate processes (`plasma/cli.py:2308`).

With `codex_harness` on, the scanner row is also written for Codex; the consent and session-start rows are Claude Code's only
(`plasma/hooks.py:79-104`).

## 3. What talks to each system directly

`grep -lE 'WINDOWS|LINUX|os\.name|sys\.platform|platform\.(system|machine)'` finds a platform branch or name in 32 files that are not tests.
Most matching lines are in `plasma/sysutil.py` (33), `plasma/lib.py` (24), `plasma/cli.py` (18) and `hooks/worktree_guard.py` (14).

**Windows**

- System calls through `ctypes`, and the registry: `plasma/sysutil.py`, `plasma/uninstall.py:773`, `hooks/guard_tool_use.py:127` (section 1).
- Symbolic links and Developer Mode: `plasma/sysutil.py:425-447`, `install.ps1` (`Test-DeveloperMode`).
- Smart App Control: `plasma/sysutil.py:471-489`, `install.ps1` (`Get-SmartAppControl`).
- Programs that are `.cmd` files: an npm shim is read and turned into node and a script, not run by cmd (`plasma/mcp.py:153-205`); a
  plugin's command gets a `.cmd` and an `sh` shim (`plasma/plugins.py:1135-1159`).
- Hook rows in exec form, pinned to the Python that ran plasma (`plasma/lib.py:1584-1600`); a virtualenv's Python is refused
  (`plasma/lib.py:1811`).
- Deny rules in the `//c/...` form, and the PowerShell tool denied: `plasma/sysutil.py:546-565`, `plasma/sync.py:159-164`.
- `wt` opens a terminal: `plasma/launch.py:571`. The user PATH is written by `install.ps1` (`Save-UserPath`).

**Linux**

- `/proc`: `plasma/sysutil.py:138`, and which worktrees are in use, `scripts/maintenance/prune_worktrees.py:18`, `:227`.
- `prctl`: `plasma/sysutil.py:161`. `nice` and `ionice`: `plasma/testgroup.py:62-78` (on any system but Windows that has them).
- The consent window: `scripts/consent/omarchy`, `plasma/lib.py:45`. `xdg-terminal-exec`: `plasma/launch.py:570`.
- `bwrap` in the benchmark: `scripts/bench/skill_bench.py:515`. `unshare` in the tests: `tests/sandbox.py`.
- `plasma update` looks at the pinned Python libraries on Linux only: `plasma/update.py:282`.

**macOS**

- Paths compared without regard to case: `plasma/sysutil.py:371-373`, `plasma/skills.py:209`.
- `ps` for an ended process, since there is no `/proc`: `plasma/sysutil.py:145-151`.
- No parent-death signal is set for a group: `plasma/sysutil.py:184-190`.
- PATH in `~/.zshrc`, `xcode-select`, Homebrew: `install.sh`.

**Linux and macOS alike**: `flock`, `pwd`, sessions and `killpg`, `chmod`, `termios`, `execvpe`.

## 4. How far the tests are tied to the language

`T` is the 140 files of
`git ls-files '*.py' | grep -E '(^|/)test_[^/]*\.py$' | grep -vE '^(benchmarks|repo-kit/skeleton|tests/fixtures)/'`.

```sh
# inside: the file imports an engine module, or loads one by path
grep -lE '^\s*(from plasma[. ]|import plasma)|spec_from_file_location|load_module\(|import_module\(|^\s*import (kit|gatelib|memory_doctor|sync_system_doc|live_check|newcomer|auto_mode)\b' $T
# outside: the file starts a process
grep -lE 'subprocess\.|\bPopen\(|sandbox\.\w*run\w*\(' $T
```

| Test files | Files | Lines | Share of lines |
|---|---|---|---|
| Load engine code and start no process | 37 | 9008 | 14 % |
| Do both | 71 | 45878 | 72 % |
| Only start commands from outside | 32 | 8648 | 14 % |
| All | 140 | 63534 | 100 % |

- **Replacing internals.** 76 of the 108 files that load engine code (41987 lines) assign to an attribute of an engine module or patch it:
  861 places. Counted by parsing each file with `ast`: a store to `X.name`, or `setattr(X, ...)`, where `X` is a name bound to an engine
  module, or a call that ends in `patch`, `patch.object`, `patch.dict` or `patch.multiple`. A plain `grep` for the same thing gives 77 files.
- **By top-level function or class**, over all 140 files, following calls within a file: 449 use engine modules only (10021 lines), 306
  start processes only (7834), 213 do both (10549), 787 do neither (5770). The other lines, about 29400, are module-level code and case
  tables.
- **"Outside" is not free of Python.** 12 of the 32 files hold `import plasma` or `from plasma` somewhere in their text
  (`grep -lE 'import plasma|from plasma'`), for example `tests/test_sync_fixture.py` and `tests/test_adapters.py`.
- **The toy world** copies engine files by their Python names (`tests/sandbox.py:271`, `mini_root`; `:339`, `copy_engine`).
- Two test files are JavaScript already: `hooks/test_read_injection_scanner.mjs` (295 lines) and
  `scripts/metrics/test-harness-metrics.mjs` (508).

## 5. What outside programs and people expect

**How the command is installed and found**

- `install.sh` and `install.ps1` clone the engine's default branch into `~/.plasma/engine`. There is no build step.
- Linux and macOS: `~/.local/bin/plasma` is a link to `bin/plasma`, whose first line is `#!/usr/bin/env python3`.
- Windows: a `plasma.cmd` and an `sh` wrapper in `~/.local/bin` (`install.ps1`, header). `bin/plasma.cmd` tries `python`, then `py -3`.
- `plasma update` moves that checkout with git and tries the new hooks first (`plasma/swap.py:64`, `:223`).

**Hook lines written into other programs' files**

- Linux and macOS: a shell line, `python3 -P <checkout>/hooks/guard_tool_use.py --project NAME`. Windows: `command` is the absolute path of
  the Python and `args` holds the rest (`plasma/lib.py:1584-1600`, `:1614`).
- Session start: `python3 -P <checkout>/bin/plasma session-start || printf ...` (`plasma/hooks.py:101`).
- Antigravity: `"<python>" -P "<checkout>/plasma/adapters/agy.py" --guard-hook` (`plasma/adapters/agy.py:220-227`).
- An entry is recognised and removed by its exact command, and older spellings are kept in tables to clean up (`plasma/hooks.py:59-68`,
  `:108-113`).
- Which checkout may write is read from the session-start line, by its words `bin/plasma session-start` (`plasma/lib.py:1649`).
- The refusal is exit 2 and a line on stderr for Claude Code, JSON on stdout for Antigravity (`hooks/guard_tool_use.py:1-10`).

**Files other tools read**

| Reader | Files |
|---|---|
| Claude Code | `~/.claude/settings.json`, `~/.claude.json`, `~/.claude/skills/`; in a project `.claude/settings.local.json`, `.worktreeinclude` |
| Codex | `~/.codex/hooks.json`; in a project `.codex/config.toml`, `.codex/rules/plasma.rules`, `.agents/skills/` |
| Antigravity | under `~/.gemini/config/`: `hooks.json`, `skills.json`, `plugins.json`, `mcp_config.json`, `agents/`; in a project `.agents/mcp_config.json` |
| mise | `~/.config/mise/conf.d/plasma.toml`, `~/.default-python-packages` (`examples/toolchain.json`) |
| git and GitHub | the managed block of `.gitignore`, `core.hooksPath`, `.github/workflows/review-gate.yml` |
| The engine's later runs | under `~/.plasma/state/`: `owned.json`, `sync.lock`, `new.lock`; in the stack's `config/`: `plasma.json`, `projects/`, `guard/`, `mcp-registry.json`, `toolchain.json`, `plasma.lock.json` |

The paths are in `plasma/hooks.py:18-19`, `plasma/lib.py`, `plasma/mcp.py`, `plasma/owned.py`, `plasma/lockfile.py` and `plasma/adapters/`.

**Plugins**

- The contract is `plasma-plugin.json` (`plasma/plugins.py:52`). Four parts of it name Python:
  - `scripts` become permission rules for `python3 <file>` and `python <file>` (`plasma/plugins.py:205`);
  - the first word of `catalogue` and of `busy` is a Python file, run with the engine's own interpreter (`plasma/plugins.py:752`);
  - `gate.script` is parsed with `ast` (`plasma/guard.py:138`);
  - `gate.lib` holds a Python package whose `core.tags` and `core.globs` the engine imports into its own process
    (`plasma/guard.py:339-342`).
- **apex**, a repository of its own: 18354 lines of Python that is not a test, 33286 of Python tests, 2630 of JavaScript and TypeScript.
  It imports nothing of the engine (`lib/apex/sysutil.py:1`). It reads the `.claude/apex.json` that plasma writes and tells people to run
  `plasma sync` (`lib/apex/config.py:239`). Its own system layer also uses `ctypes`, `fcntl` and `msvcrt`. Its gate runs as
  `python3 engine/gate/review_gate.py` in GitHub Actions.
- **The design plugin** (named by `repo-kit/kit.py:15`): 6949 lines of Python that is not a test and 19469 of JavaScript and TypeScript. It
  imports no engine module; it imports Pillow, numpy and fontTools. The kit reads its `addons/` folder.
- A third folder there is a Claude Code extension in TypeScript with no `plasma-plugin.json`. Its git hooks call the engine's `lint`
  command, under the engine's former name.

**CI and the repo kit**

- The engine's jobs use Python 3.12, with one job on 3.11 (`.github/workflows/checks.yml`, `python_floor`). The suite runs on Linux in four
  shards; the portability suites run on Windows and macOS for each pull request, and the whole suite there each night (`full-suites.yml`).
- Only the website job installs node packages (Node 24, pnpm).
- `repo-kit/kit.py` is Python and takes a folder path and a constant from `plasma.lib` (`:39-41`, `:67`). What it writes into a new project is
  a set of files for Node or Python projects (`repo-kit/files/`).

**What a machine needs today**

| Needed | For | Source |
|---|---|---|
| Python 3.11.4 or newer | the command, the generators and four of the five hooks | `README.md:583`, `plasma/cli.py:2628` |
| git; on Windows, Git for Windows | install, update, guards, lint | `README.md:206`, `:583` |
| Claude Code | it is what plasma configures | `README.md:583` |
| Developer Mode | Windows only, symbolic links | `install.ps1` |
| `curl`, `tar`, `sha256sum` or `shasum` | `install.sh` only | `install.sh` |
| node | optional: the read scanner, `plasma metrics` | `README.md:584`, `plasma/cli.py:2555`, `:2637` |
| mise | optional: pinned tools; the installers fetch it, unless Smart App Control is on | `install.ps1`, `install.sh` |
| `orca`, `gh` | optional: `plasma prune` | `README.md:569` |

## 6. Lines per kind

Counted with `git ls-files -- PATTERN | grep -vE '(^|/)test[_-][^/]*\.(py|mjs)$|^tests/' | xargs cat | wc -l`; the tests with `T` of section 4.

| Kind | Files | Lines |
|---|---|---|
| Engine: `plasma/`, `bin/plasma` (Python) | 46 | 24827 |
| Hooks, Python | 4 | 4261 |
| Hooks, JavaScript (`hooks/read-injection-scanner.js`) | 1 | 183 |
| Scripts, Python (with `scripts/consent/omarchy`) | 20 | 6608 |
| Scripts, JavaScript (`scripts/metrics/*.mjs`) | 2 | 806 |
| `repo-kit/kit.py` | 1 | 513 |
| CI and docs helpers, Python | 3 | 346 |
| Shell (`githooks/`, `install.sh`) | 6 | 434 |
| PowerShell and cmd (`install.ps1`, `bin/plasma.cmd`) | 2 | 272 |
| Tests, Python `test_*.py` | 140 | 63534 |
| Tests, shared helpers (`tests/sandbox.py` and three others) | 4 | 771 |
| Tests, JavaScript | 2 | 803 |
| Benchmark tasks (data), Python | 139 | 11539 |
| Website `apps/webpage`, TypeScript, JavaScript and Astro | 114 | 3550 |

Python that is neither a test nor benchmark data: 36555 lines. JavaScript that is neither the website, a test, benchmark data nor the kit's
skeleton: 989 lines.

## Flow

1. The installer clones the engine and puts `plasma` on PATH; `plasma init` makes the stack.
2. `plasma sync --apply` runs two generators (`plasma/cli.py:59-62`), which write the settings of each agent program and the hook lines above.
3. The agent program starts those lines by itself, with the Python or node the line names, at the events of section 2.
4. A session start runs step 2 again for its own project.
5. `plasma update` moves the checkout; the hook lines keep pointing into it.

## Limits

- **In:** the user's stack and `~/.plasma`, a tool call as JSON on stdin, git, GitHub, plugin archives over HTTPS.
- **Out:** the files in section 5, exit codes, a line on stderr or JSON on stdout.
- **Set by others:** the hook contract of each agent program, git's hook names, the names of the settings files.
- **Written by the engine:** the words `python3`, `-P` and `.py` in the hook lines, in the permission rules and in the plugin contract.

## Files read

- Whole: `plasma/sysutil.py`, `plasma/shim.py`, `plasma/__main__.py`, `bin/plasma`, `bin/plasma.cmd`, `install.sh`, `checks.yml`,
  `review-gate.yml`, `.github/requirements-ci.txt`, `examples/toolchain.json`, the scripts of `githooks/` but `gitleaks.sh`, this heal's
  `plan.md` and `status.md`.
- In part: `hooks.py`, `lib.py`, `cli.py`, `skills.py`, `plugins.py`, `guard.py`, `mcp.py`, `launch.py`, `toolchain.py`, `testgroup.py`,
  `uninstall.py`, `memory.py` and `adapters/agy.py` of `plasma/`; the five hooks; `install.ps1`; `repo-kit/kit.py`; `tests/sandbox.py`;
  `scripts/consent/omarchy`; `examples/plasma.json`; `docs/harness-facts.md`; the plugins' manifests.
- Only searched or parsed: every other tracked `.py` file, `README.md`, `ci.yml`, `full-suites.yml`, and the plugins' code.

## Unproven

- **This heal has no `context.md`**; `plan.md` and `status.md` were read in its place. `speed.md` did not exist when this was written.
- **Inferred, not checked:** a module missing from Node's own library may exist as an npm package. No package was looked up.
- **The Node list was read on Windows only.** Nothing in it was called: whether `node:ffi` can do what `ctypes` does here was not tried.
- **Not compared:** whether `re`, `shlex`, `realpath`, `casefold` and `json` of Python give the same answers as a JavaScript version on the
  engine's own cases.
- **The test counts follow patterns, not runs.** A file that reaches the engine in a way the pattern does not name is counted as outside. The
  861 places can include some that prepare a toy value rather than replace behaviour. The 12 "outside" files were found by their text; what
  each does with it was not read.
- **No test, hook or installer was run** for this report. Linux and macOS behaviour is read from the code.
- **Which hook rows one machine really has** depends on its stack and its projects, which were not read.
- **The plugins' line counts are of the copies in `plugins/`** on one machine, which can be behind their repositories.
