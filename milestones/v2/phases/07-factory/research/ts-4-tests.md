# Map 4: Apex's tests and CI

Paths are in Apex's repository unless they start with `plasma/`. Read: `tests/helpers.py`, `tests/wave_run_world.py`, the start of `tests/fake_orca.py`, the docstrings of the main test files, the three workflows, `lib/apex/core/trusted.py`, the last CI runs and the log of run 52627083863. The split by case was counted by a script over the syntax tree (which test functions reach an Apex module), not read case by case: treat it as close, not exact. No suite was run.

## How the suite runs today

- There is no `apex test` command (`lib/apex/routes.py` has no such row). Each of the 73 `tests/test_*.py` is a plain script: exit 0, 1, or 77 for "NOT RUN, NOT ARMED"; zero checks is a failure (`tests/helpers.py:363`).
- CI: 3 Ubuntu runners, 2 files at once, the long files first (`.github/workflows/checks.yml:79-135`). Windows and macOS run only 7 files (`checks.yml:142-160`). One more job imports every module on Python 3.11 (`checks.yml:168`).
- The local check recipe (`.claude/apex.json`) is a shell loop over `tests/test_*.py`, one after the other.
- The sidebar's TypeScript tests (`orca/src/*.test.ts`) use `orca/testing` (`orca/src/run.test.ts:7`). No job in `checks.yml` runs them.

## Two groups, and what is between them

61 of 73 files import Apex's Python modules. Many do so only to build the toy or to read a result, so the import count overstates the rewrite.

| Group | Files | Lines | What a TypeScript version means for it |
|---|---|---|---|
| A. Command: runs Apex as a program, reads output and files | 19 | 9,388 | stays as it is, apart from the launcher and a handful of module checks |
| B. Mixed | 26 | 16,770 | split: command cases stay, module cases are rewritten |
| C. Module: calls or patches the Python modules | 21 | 6,271 | rewritten |
| D. Structure or wording of the repository | 7 | 1,411 | rewritten, kept or dropped one by one |
| Shared toys and helpers | 5 | 1,761 | see below |

In the 15 files of B that are made of case functions, about 5,200 case lines reach no module and about 3,500 do.

### Groups A, C and D by file (lines)

| A. command | C. module | D. structure |
|---|---|---|
| state_cli 1668 (runs in-process) | state 1116 | workflows 328 |
| wave_prepare 1263 | config 629 | skill_descriptions 304 |
| docs_branch 1256 | review_gate 569 | single_writer 254 |
| worktree_setup 752 | plan_form 486 | agent_guide 240 |
| wave_run_ci 681 | record 416 | cli 126 |
| ci_gate 621 | sysutil 414 | apex_dir 85 |
| pr 594 | tags 395 | gitattributes 74 |
| worktree_cli 543 | cost_workers 272 | |
| wave_facts 364 | worker_settings_link 248 | |
| guard 349 | spawn 228 | |
| tags_arm 272 | cost_orchestrator 225 | |
| wave_cost 189 | gh 203 | |
| rounds 160 | tags_label 194 | |
| team_scenario 156 | trusted 168 | |
| text_files 146 | spawn_cleanup 153 | |
| tags_audit 115 | tags_sync 145 | |
| team_gate_paths 108 | cost 103 | |
| model 86 | progress_encoding 99 | |
| wave_run_redbase 65 | evidence 87 | |
| | guard_stray_mode 73 | |
| | state_crlf 48 | |

### Group B by file

"Command / module" is case lines. Files without case functions show module references against checks.

| File | Lines | Command / module | File | Lines | Command / module |
|---|---|---|---|---|---|
| wave_integrate | 1604 | 952 / 231 | walk | 1133 | 39 refs, 222 checks |
| wave_review | 1601 | 1080 / 254 | plan_cli | 673 | 13 refs, 104 checks |
| wave_run_steer | 937 | 471 / 290 | harness_neutral | 613 | 32 refs, 90 checks |
| wave_run_faults | 836 | 158 / 519 | verify | 549 | 39 refs, 114 checks |
| wave_run_resume | 818 | 384 / 243 | tags_cli | 482 | 12 refs, 57 checks |
| wave_report | 788 | 435 / 137 | plan | 386 | 24 refs, 56 checks |
| close_record | 763 | 164 / 429 | entry | 321 | 6 refs, 42 checks |
| wave_run_core | 709 | 399 / 197 | stages | 271 | 46 refs, 60 checks |
| wave_brief | 667 | 263 / 206 | panel | 247 | 9 refs, 42 checks |
| wave_run_terminal | 660 | 113 / 221 | discuss | 209 | 28 refs, 50 checks |
| wave_liveness | 647 | 172 / 255 | session_summary | 195 | 27 refs, 36 checks |
| close_loop | 506 | 262 / 147 | | | |
| wave_run_signals | 447 | 45 / 221 | | | |
| wave_run_spawn | 427 | 292 / 56 | | | |
| council_seat | 281 | 25 / 137 | | | |

## Shared toys and helpers

| Piece | What it gives | For TypeScript |
|---|---|---|
| `tests/helpers.py` | toy repos and worktrees (`:292`), a clean environment (`:30`), `apex()` = `python bin/apex` (`:317`), the same in-process (`:397`), `Suite` | git and repo helpers need a TS twin only when tests move |
| `helpers.stub` (`:207`) | a fake program on PATH. On Windows it builds an `.exe` with pip's launcher | TS cannot build this itself. TS tests need the Python helper, or Apex needs a setting that names the program to run |
| `tests/fake_orca.py` (763 lines) | a whole fake Orca: state, call log, scripted workers, failures | a program on PATH: a TS Apex can use it unchanged |
| `tests/wave_run_world.py` | a scene plus the fake Orca; reads run files under `<git dir>/apex/runs` (`:150-166`) | unchanged while those files keep their form. It builds on `test_wave_prepare.Scene` |
| Fake GitHub | **no shared one**: `pr`, `tags_arm`, `ci_gate`, `verify`, `wave_run_ci`, `close_record`, `gh` each carry their own fake `gh`; `review_gate` patches Python calls | the fake programs serve TS as they are; the factory's "toy GitHub" is new |
| `tests/fake_agent_browser.py` | fake browser for the walk | unchanged |

## Tests that must never have a gap

| Protects against | Files |
|---|---|
| A wrong merge: gate, record, tags, evidence | `review_gate`, `record`, `tags`, `tags_cli`, `tags_label`, `tags_arm`, `trusted`, `ci_gate`, `verify`, `pr`, `gh`, `wave_review`, `close_record`, `close_loop`, `workflows` |
| Lost work in a run: resume, reports kept, branch lock, failing Orca, signals, cleanup of only its own | `wave_run_resume`, `wave_run_faults`, `wave_run_signals`, `wave_liveness`, `wave_integrate`, `worktree_cli`, `worktree_setup`, `spawn`, `spawn_cleanup` |
| Damage to git or files: one writer, no forced push, two writers at once, only its own delete | `single_writer`, `state`, `state_crlf`, `docs_branch`, `team_scenario`, `apex_dir`, `guard`, `guard_stray_mode`, `sysutil`, `worker_settings_link`, `walk` (login removal) |

The risky ones are those that are also in group C or heavy in B: `record`, `tags`, `trusted`, `review_gate`, `state`, `sysutil`, `wave_run_faults`. They check the Python code from inside, so they say nothing about a TypeScript copy.

`single_writer` and `apex_dir` read the Python source. A TypeScript file is invisible to them: each needs a TS twin **in the first change that adds TS code that runs git**.

## Wording and structure

- Wording or layout only: `skill_descriptions`, most of `agent_guide` (it reads `routes.ROWS` and `config.DEFAULTS`, so it needs a new source for those names).
- Tied to Python's layout, goes with it: `cli` (plants Python command modules), `progress_encoding` (a cp1252 problem of Python), parts of `entry`.
- Not about the engine's language, keep: `workflows`, `gitattributes` (add `.ts`).

## The same test against both versions

1. **One launcher, routed by command.** `bin/apex` stays startable by Python. A route says whether Python or TS runs a command; an environment switch such as `APEX_IMPL` forces one. Command tests then check either version without edits, and CI runs the moved commands both ways. (The other way, an `APEX_BIN` setting in the tests, means editing about 25 places that build the path themselves.)
2. **In-process users change.** `inproc_runner` collects output with `redirect_stdout` (`tests/helpers.py:434`), which does not see a child process. Its users (`state_cli`, `plan_cli`, `wave_report`, `worktree_setup`, `council_seat`, `harness_neutral`, `plan_toy`) must start a real process for moved commands.
3. **Pure rules become case tables.** Globs, trusted edits, record, tags, stages, plan form, cost: inputs and expected outputs in JSON, read by a Python test now and a TS test later. The table is first run green on Python and seen red on a planted break.
4. **Compare runs.** For commands that write: the same toy repo, both versions, then compare exit, output and the files (`state.json`, step files, `audit.tsv`), with times and random ids masked.
5. **Planted breaks do not carry over.** Controls that patch a copy of the Python source (for example `BREAKS` in `tests/test_review_gate.py:338`) need new ones written against the TS source.

The TS version must also honour the hooks the toys steer it with: `APEX_RUN_POLL_S`, `APEX_RUN_IDLE_S`, `APEX_RUN_LIMIT_S` (`lib/apex/execute/run.py:371-372`), the `APEX_ORCA_*`, `APEX_CI_*`, `APEX_GH_BACKOFF_S`, `APEX_PR_POLL_S`, `APEX_TERMINAL_*` waits, `APEX_WAVE_RUN_RESULT`, `GATE_REPO`, `CLAUDE_CONFIG_DIR`.

## Time in CI, and what `node --test` changes

- The last 8 runs took 3.3 to 4.4 minutes from start to end (`gh run list`). A test runner takes 2.5 to 4 minutes; Windows portable about 2.3, macOS about 1.2.
- Run 52627083863: 73 files, 906 s of file time. The 15 slowest are about 79% of it: `wave_run_ci` 101 s, `close_loop` 72, `wave_run_steer` 65, `wave_run_core` 53, `walk` 50.
- The time is in toy worlds (git, child processes, waits), so **a new runner does not make it much faster**. Small module tests already take under a second.
- What it brings: one process for each file, run side by side, and `--test-shard`, which can replace the script inside `checks.yml`.

Probed with Node 26.14 on Windows, each a trap for the rule "looking at zero is a failure":

| Probe | Result |
|---|---|
| A pattern that matches no file | exit 0, "tests 0" |
| A file with no test and a type error | exit 0, "pass 1" |
| A file that exits 77 | counted as a failure |

So the TS job needs: a guard on the number of tests, `tsc --noEmit` as its own step (Node strips types and checks none, [docs](https://nodejs.org/api/typescript.html)), and "NOT RUN" as a named skip. CI's one Node step uses Node 24 (`checks.yml:64`); the PC has 26.

## A clean order

**First change, before any rule moves:** a TS job in `checks.yml` on Ubuntu and Windows with the three guards above; rows in `.github/tags.json` for the TS folder (today an unknown path is only `medium`; the engine is `high`, the gate's files `critical`); the launcher switch; TS twins of `single_writer` and `apex_dir`. The owner also adds the TS command to the project's check recipe, or the local check never runs TS tests.

**For each unit, in one pull request:** add the TS code and its tests; run the old command tests against it; switch the route; delete the Python module together with only those Python checks that have a named successor. Each deleted file gets a short list: this case is now that test, or is dropped because of this.

**Order of units:**
1. The build loop, written new in the daemon (it comes first in the phase). The Python wave tests are its list of behaviour; they stay while the Python loop exists.
2. Pure rules (case tables first), then state and config, then plans, then the GitHub side.
3. Normal Apex's commands onto the daemon; then the Python loop and its tests go.
4. The gate script, on its own: every guarded repository calls it at a pinned commit.
5. Last: the command tests themselves are translated, then `bin/apex`, the Python helpers, the Python jobs.

## Pieces

| Unit | Python lines | Test lines | Needs first | Broken while half moved | Risk |
|---|---|---|---|---|---|
| CI, tags, launcher switch | 0 | 0 | nothing | TS code with no check | medium: `.github`, owner merges |
| Pure rules (globs, trusted, record, tags, stages, rounds, evidence) | 935 | 1,497 | first change | two answers for one severity or record; the gate still reads Python | high: decides merges |
| State, config, documents | 2,592 | 5,493 | rules | two writers of `audit.tsv` or session files | high: data loss |
| Plan and discuss | 1,544 | 1,754 | state | a plan one side accepts and the other refuses | medium |
| GitHub side (gh, verify, CI gate, tags and pr commands) | 2,176 | 3,175 | rules, state | evidence written by one, not read by the other | high |
| System layer (processes, locks, Orca calls) | 1,349 | 2,076 | first change | Python and Node locks must exclude each other | high: Windows |
| Run loop (`execute/`, wave, agent, worktree) | 7,179 | 16,035 | all above, daemon | two loops on one branch | high: size, lost work |
| Cost and panel | 755 | 1,036 | state | sidebar shows wrong numbers | low |
| Walk | 656 | 1,133 | system layer | nothing else depends on it | medium: browser and app processes |
| Gate script | 184 | 569 | rules | callers pinned to the Python layout | high |
| Entry and routes | 282 | 366 | everything | Plasma and the sidebar cannot start Apex | medium |

(Test lines: `workflows`, `gitattributes` and `skill_descriptions` belong to no unit.)

## What can be dropped instead of moved

- `lib/apex/execute/relaunch.py` (261 lines) and `test_wave_run_terminal.py` (660): they move a run into its own Orca terminal (`lib/apex/commands/wave.py:208-209`, `:260`). `context.md` says no run opens a tab once the daemon runs it. Not dead today.
- `test_progress_encoding.py` (99) and `test_cli.py` (126): Python's text encoding and import dispatcher. Node needs tests of its own routing, not these.
- The Python 3.11 job and the inline shard script in `checks.yml`, once no Python is left.

## What must stay the same for others

| What | Who depends on it |
|---|---|
| `bin/apex` startable by Python | Plasma runs it with its own Python (`plasma/plasma/plugins.py:787`), the sidebar too (`orca/src/run.ts:37-42`) |
| `apex tags list --json`, `apex wave list --open` | Plasma, through `plasma-plugin.json:12-23` |
| `python3 gate/review_gate.py`, checked out as `gate lib data` | `.github/workflows/review-gate.yml:104-116` and every guarded repository's pinned call |
| Last line `run <id> (done\|failed\|needs-owner): ...` | the orchestrating agent; `tests/wave_run_world.py:45` |
| Run files `state.json` and `<n>-<step>.json`, `audit.tsv`, the trailers `Apex-Task`, `Apex-Run` | resume, cost, panel; the toys |
| Exit codes, among them 42 (`apex base`), 77 (not run), 124 (still waiting), 3 (owner's move) | skills, prompts, CI loops |
| Exit 77 with "NOT RUN, NOT ARMED" in tests | the check recipe and `checks.yml:127` |

## Questions only the owner can answer

1. **Are the tests part of "the Python goes at the end"?** About 9,400 lines of command tests, and much of the mixed files, can judge the TypeScript version as they are. Translating them costs a second large pass and removes Python as a need for developing Apex. Keeping them keeps a second language in the repository. A middle way is to translate them last, which this map's order assumes.
