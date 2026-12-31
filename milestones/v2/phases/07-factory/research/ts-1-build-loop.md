# TypeScript map 1: the build loop, for a thread and for a phase

Paths are in Apex's repository. `R` = `lib/apex/execute/run.py`, `O` = `execute/orca.py`, `S` = `lib/apex/sysutil.py`. Tests: `core`, `faults`, `resume`, `steer`, `wspawn`, `sig`, `term` are `tests/test_wave_run_<name>.py`.

**Read:** `orca.py`, `run.py`, `prepare`, `integrate`, `review`, `report`, `brief`, `close`, `relaunch`, `spawn`, `base`, `guard`, `facts`, `cleanup`, `worktree_setup`, `wave.py`, `worktree.py`, `agent.py`, `pr.py`, `sysutil.py`, `fake_orca.py`, `test_spawn.py`, the execute skill and its references, `07.1/plan.md`.
**Only in part:** the other test files (case names, docstrings, searches), `cost.py`, `panel.py`, `verify.py`, `ci_gate.py`, `state.py`. Nothing was run but one Node check.

## Main findings

1. **A thread is a `wave run` followed by a `wave close`.** A part's run ends at its gate and reviews nothing (`R:1720`). The close reviews the whole branch with fresh seats, fixes, gates again and posts the record (`R:1632-1643`, `execute/close.py:266-344`). A phase is several runs and one close. So the loop needs two entries, build and review, not two loops.
2. **A thread's temp folder can be a phase folder.** `state.phase_paths` takes "any working folder" (`lib/apex/state.py:230-235`) and `plan_step.resolve` returns a folder outside `.apex/` as it is (`plan_step.py:46-56`). So `wave merge|report|review|findings|fix` should work on it unchanged (read, not tried). It needs `context.md`, `plan.md`, a post-mortem or a small plan (`prepare.py:120-131`), and a unique folder name (it becomes the run id and the `Apex-Task` trailer).
3. **The Python loop already splits driving from judging.** `run.py` runs each judgement as an `apex wave ...` process that prints JSON and records it (`R:407-500`, `commands/wave.py:480-563`). 07.1 writes merge, report, brief and review again in TypeScript (its T3, T4, T6).
4. **Council seats and criteria are not phase-only.** A high or critical thread owes two families too (`review.py:129-133`), and a plan in Apex's format carries criteria.
5. **Where state is written decides the cost of adding phases.** `list`, the sidebar, `cost`, `--facts`, `close` and `remove` all read `runs/<R>/state.json` and `runs/<R>/<n>-<step>.json`. 07.1's `thread.json` and `events.jsonl` serve none of them.

## The one loop, step by step

| Step | Python today | 07.1 covers | Who needs it |
|---|---|---|---|
| Plan in: tasks, waves, serial waves, models | `prepare.py:408-533` | partly: tasks and waves. `serial` and the model apart from the author are not named (`prepare.py:297-307,509-512`) | both |
| Refusals: branch, clean tree, ignored files, checks exist | `prepare.py:430-457` | only "no checks" | both |
| Base is green, or a fixer for a red base the part made | `prepare.py:337-361,486-495`, `R:1496-1503` | **no** | both |
| Tasks already done, from `Apex-Task` trailers | `prepare.py:219-224` | no | phase (amendments, corrections); cheap for a thread |
| Merge the default branch in before the work | `R:1707-1708`, `integrate.py:456-503` | **no** (the plan's line on keeping a PR current is in `context.md` only) | both |
| Workers up to the cap, watch, ask, answer | `R:832-1128,1211-1264` | yes (T5) | both |
| Judge a report: scope breach, tag floor, `outside`, miss, repair, retry, owner | `report.py:384-481` | partly: a bad report goes back once. No scope, no tag floor | both |
| Guard: shared git setup, a read-only seat that wrote | `execute/guard.py`, `R:1149-1195` | **no**, not in its rules table | both |
| Merge a wave; conflict: a resolver; red check: a fixer | `integrate.py:506-615`, `R:1505-1545` | merge and checks. No resolver (T3 undoes the conflict and names the files) | both |
| CI after each wave (`project.wave_ci`) | `R:1355-1493` | no, on purpose (`not_built`) | phase; Plasma has it on today |
| Gate: push, draft PR, CI, or local checks without CI | `core/ci_gate.py`, `core/verify.py:256` | yes (T3, T7) | both |
| Review: seats, verifier above 3 findings or high, fixer, re-check | `R:1548-1630`, `review.py` | yes, shorter (T6) | both |
| Rounds: `rounds` for review fixes, 2 more for each conflict or red check | `R:511-521`, `integrate.py:618-640` | one counter only | both |
| Record, labels, arm the merge | `close.py:102-174,324-344` | record and labels; never arms | phase arms; thread by setting |
| End: stop and release, remove merged worktrees, keep reports, write why | `R:1798-1848` | part (T3, T5) | both; the `audit.tsv` row is phase |

**What the orchestrator's chat does today that no code does.** A thread has no such chat, so the daemon or the lead must: look for a secret before each push (`executing.md`; `closing.md` 1a); file `outside` and `to file` items as issues; write the PR title and body from the facts; tell the owner privately the findings not fixed; answer worker questions; act on each `needs-owner` reason; reset rounds (`skills/execute/`).

## What differs: the seams to build from the start

| Seam | Thread | Phase |
|---|---|---|
| Plan folder | temp folder | phase or subphase folder; a part with subphases (`integrate.whole_plan`, `:325-345`) |
| Repositories | one | `project.repos`: one worktree per repository, runs kept in the workspace, resume only from the same repository (`commands/wave.py:222-229`) |
| Who is asked | the lead's chat | the owner's orchestrator chat, `orca_session_id:<uuid>`. Same send and reply calls; only the address differs |
| Chat unreachable | reopen it (07.1 T2) | the run ends `needs-owner` (`R:598-601`) |
| Record | events | events plus `audit.tsv` rows (`evidence`, `round`, `stage`), which only commands write |
| After the build | review and PR at once | stop; owner looks at the part; next part; one close |
| Changes between runs | PR remarks | amendments, corrections, `--fix`, `--from gate`, `rounds --reset` |

## Commands compared with 07.1

| Command | What a phase needs from it | In 07.1 |
|---|---|---|
| `wave new` | the arguments and refusals above; `wave run` calls it in process | replaced by `plan.ts`, which asks `apex plan lint` (no `serial`, no base check) |
| `wave run` | waves to the gate, one line, exit 0/1/3 (2 and 77 before any worker); one live run per branch | the loop; no result line, no exit codes |
| `--resume` | replay, poll the same dispatches, stopped workers sent on, new terminal bound with `run-use`, new chat address | "written down before done" and take-up. Not said: pause (stop and keep), the guard's stop, a lost Orca run |
| `--fix` | one fixer on a findings file, then the gate, no review | **not there**. A thread needs the same thing for the owner's remarks on its PR |
| `--from gate` | gate again, no workers | not there |
| `wave close` | parcel of the whole phase, fresh seats or reuse of a finished review, record, post, labels, arm, cost block | T6 and T7 cover reviewers and record. Not: reuse, `read_at`/`looked_at` coverage, arm, cost |
| `wave list` | rows, `--json`, `--phase`, `--open` | `factory status` only. `--open` must show the daemon's runs too |
| `wave cost` | tokens per role from each worker's worktree path, and the orchestrator chat | **not there** |
| `worktree phase` | one worktree per repository on `apex/<milestone>-<phase>`, reuses a holder, from `origin/<branch>` if known, git fallback (`commands/worktree.py:65-143`) | `workspace.ts` handles one workspace |

## What building for both costs (sizes are Python lines, rough)

The loop's code is `execute/` 7,324, `wave.py` 586 and `worktree.py` 245; its tests with the toy Orca about 14,200. Only a phase needs about 1,350 of the code (`cost`, `facts`, the run summary, CI after waves, the listing, `worktree.py`, record reuse), about one sixth. About 600 are not needed under a daemon. The rest is shared.

| Way | Written in TypeScript before anything works | Then, to add phases |
|---|---|---|
| 07.1 as written | driver (`run`, `orca`, `spawn`: about 2,460) **and** a second copy of `prepare`, `brief`, `integrate`, `report`, `review` (about 2,740) | the phase features in the new copies, plus new readers or writers for the run files |
| Driver first, judgement stays as `apex wave` steps | the driver only, for threads and phases on the first day | port one command at a time behind the same words and JSON; no second copy |

The second way needs Python at run time for a while, which the decision on line 41 of `context.md` removes at the end anyway. In either way these are cheap now and costly later: run id, repository, unit names (`T1`, `fix-1`, `resolve-1`, `r1`, `r1-review`, `r1-sec`, `r1-recheck`: `cost` and `close` parse them), attempt number, the three trailers, two round counters, "who is asked" as an address, and a list of repositories instead of one path. `cost`, `facts`, `--from gate`, CI after waves and record reuse can be added later with no rework.

## Rules learnt about Orca and Windows

"07.1" says whether its rules table or a task names the rule.

| # | Rule | Place | Test | 07.1 |
|---|---|---|---|---|
| 1 | Every Orca call drops the three session variables and `ORCA_TERMINAL_HANDLE` | `O:45,120-121` | `core:76`, `wspawn:179,299` | yes |
| 2 | Each call in its own process group (Ctrl-C must not cut a start), 120 s limit | `O:124-130` | `sig:297` | partly |
| 3 | `worker-start` takes `--worktree path:` and no creation flag | `O:270-275` | `core:78` | partly |
| 4 | `selector_not_found` is retried 60 s (start and `terminal create`) | `O:239-279` | `resume:631`, `wspawn:255` | yes |
| 5 | A starting call is never repeated; `worker-list` says what started | `O:20`, `R:805-830,865-881` | `resume:202,238` | yes |
| 6 | `outcome_unknown`, a dead CLI, `residualResources` and `stop_unknown` are no "no" | `O:53-55,103-111` | `faults:397,633,787` | no |
| 7 | An error object with null fields stays an Orca error | `O:139-143` | `resume:519` | no |
| 8 | Transient faults retried 300 s, then pause, never fail; an ending run asks once | `O:52,86-100` | `faults:31,69,79,350` | yes |
| 9 | `worker-list` needs `--full`, is newest first, must not have a next page; a released row keeps its path in `projection` | `O:286-304` | `resume:274` | no |
| 10 | The sender is the own live terminal, not a `structworker_` handle; else one is made, never in the main checkout, and only a made one is closed | `O:185-190`, `R:1646-1660` | `wspawn:151,184,277` | differs: home folder |
| 11 | A terminal is ended only when Orca says so (`exitCause`, `terminal_not_found`, not connected); `orphaned` alone or no answer is not | `O:198-215` | `wspawn:356`, `faults:681,709` | no |
| 12 | A closed sender (`consumer_fenced`) pauses; a new terminal takes the run with `run-use` | `R:533-535,1670-1679` | `wspawn:323`, `sig:242` | yes |
| 13 | Read questions with `--peek` (a consuming check tells the worker to decide alone); `--peek` with `--all` is refused | `O:320-323` | `steer:651` | no |
| 14 | Answers need `check --full` (else no `thread_id`, cut body) | `O:326-328` | `steer:134,550` | no |
| 15 | A run's terminal may send `status`, not `escalation` | `O:331-335` | toy Orca refusal | no |
| 16 | A chat cannot reply in the run's name; the program without session variables can | `O:22-26` | `fake_orca.py:490-492` | by rule 1 |
| 17 | `--retry-request` must be a UUID and is saved before the call | `R:673-676` | `steer:64` | no |
| 18 | An answer is a threaded reply from no worker of the run; second, unthreaded or late ones are noted, not given | `R:636-697` | `steer:111-328,466-538` | no |
| 19 | A question of Orca's own (usage limit, prompt) asks for no reply; only the council seat is stopped at a usage limit | `R:573-592` | `steer:819,847` | no |
| 20 | A follow-up is sent once; it returns a new dispatch id (`reopened`, `follow_up`, `started_fresh`) | `O:396-405`, `R:903-919` | `faults:142,188` | partly |
| 21 | The line a reopened worker wrote before is not its answer | `R:1038-1041` | `faults:585` | no |
| 22 | Stop before release unless settled (`dispatch_inactive`) | `O:389-393` | toy refusal; `resume:519` | yes |
| 23 | A worker that cannot be released keeps its slot: nobody starts beside it | `R:1008-1020` | `resume:519` | no |
| 24 | `worker_done` can beat the last line: wait up to 15 s | `R:1069-1075` | `faults:485-511` | yes |
| 25 | Idle twice, a window apart, before it counts as ended | `R:1115-1127` | `faults:458,607` | yes |
| 26 | An open question is not idle and stops the clock, up to 3 times the limit | `R:1081-1102` | `faults:437`, `resume:652` | partly (no 3x) |
| 27 | Waiting on a person unless Orca proves not (`unknown` or absent counts as waiting) | `R:314-322` | `core:100` (`wait`); none found for absent | no |
| 28 | A session `exited` but unsettled is judged by its last line | `R:1053-1067` | `faults:485` | no |
| 29 | Limits: 90 min builder, 60 reviewer, **15 verifier** | `R:112` | `faults:437` | partly |
| 30 | `working` with no activity for 15 min is told once, not stopped | `R:325-334,1105-1114` | `steer:737` | no |
| 31 | Transcript is paged; `source_changed` starts over; stop at empty page or `limited: false`; the last reply line wins | `O:349-382` | `resume:591` | no |
| 32 | Clocks start anew after a resume or a pause | `R:839-841,951` | `faults:574` | no |
| 33 | Orca renames a taken name `-2`: path and branch come from its answer | `spawn.py:41-51` | `test_spawn.py:95-99` | no |
| 34 | A worktree not at the asked commit is removed; unanswered removal pauses | `spawn.py:52-61` | `test_spawn.py:110-145` | no |
| 35 | `worktree rm` never `--force`; then `git branch -d` for the branch Orca kept | `O:435-437`, `spawn.py:70-87` | `test_spawn.py:197-224` | yes |
| 36 | `--setup skip`; `--no-parent` or the phase worktree as parent | `O:422-432` | `wspawn:383` | no |
| 37 | Settings copy sets `FORCE_PROMPT_CACHING_5M` (`worker-start` takes no `--env`); unused tools denied | `O:492-499` | `core:66`, `test_worker_settings_link.py:159,198` | partly |
| 38 | A review role: other plugins off, no MCP server, no global skill | `O:462-475` | `test_worker_settings_link.py:167-206` | partly |
| 39 | Settings copy private, never written through a link; exclude line with `/` | `O:502-526` | `test_worker_settings_link.py:66-163`, `resume:571` | exclude only |
| 40 | `ORCA` and tools: only `.exe`/`.com` from absolute `PATH` folders, never `.cmd`/`.bat` or the current folder | `S:284-324` | none found by name | `orca.cmd` only |
| 41 | Commands run in Git's bash, never the WSL launcher, `MSYS_NO_PATHCONV=1` | `S:327-355` | `test_entry.py:300-321` | Git bash only |
| 42 | A timed-out check or setup is killed with all it started (Windows job object; ended after each setup command) | `S:210-281`, `worktree_setup.py:183-205` | `test_sysutil.py:181`, `test_spawn_cleanup.py`, `test_worktree_setup.py:492` | **no** |
| 43 | `pid_alive` without `os.kill`; access denied means alive | `S:130-148,444-452` | `test_sysutil.py:75`, `resume:540` | lock only |
| 44 | A live run holds a branch lock; a reused pid without it is dead | `execute/cleanup.py:225-245` | `live:162-265`, `resume:500,763` | one daemon lock |
| 45 | Replace and read retried on `PermissionError` | `S:369-410` | `test_sysutil.py:292-406` | no |
| 46 | Files written with LF; `.cmd` with CRLF | `.gitattributes`, `newline="\n"` | `test_gitattributes.py`, `test_entry.py:29` | no |
| 47 | A mode-only difference is not a change (`core.filemode=false`) | `guard.py:119-121` | `test_guard_stray_mode.py` | no |
| 48 | An echoed report path on a UNC share, another drive or behind a junction is not read | `report.py:179-225`, `base.py:98-111` | `test_wave_review.py:860-918`, `test_worktree_setup.py:636` | no |
| 49 | Output is UTF-8, unknown characters escaped (code page) | `bin/apex:64-68` | `test_progress_encoding.py` | no |
| 50 | The gate lock: one recipe at a time per project, shared with `apex verify` | `core/verify.py:167-193` | none found by name in `test_verify.py` | **no** |
| 51 | Checks get a temp folder outside any work tree | `core/verify.py:108-126` | not traced | no |
| 52 | Git Bash writes `C:/x` as `/c/x`: both forms are taken out of public text | `R:1808-1812`, `close.py:90-91` | `core:153` | no |

Terminal relaunch rules (PowerShell quoting, `--shell powershell.exe`, variables taken out after) are in `relaunch.py:76-98`; they go with the relaunch.

**Not available in Node as it is.** File locks: Node 26's `fs` has no lock function (checked). Job objects and private Windows ACLs (rules 39, 42): I know of no API and did not check. With no runtime package (07.1 `not_built`), these need a helper program, Python, or another design.

## Against `context.md`

- Line 66 and `plan.md` `not_built` still put the phase folder in the next phase; line 41 puts it in this one.
- "One commit for each issue" (line 21): today a branch has each worker's commits plus `--no-ff` merge commits, and resume, done tasks and the record depend on them (`integrate.py:109-122,560`). Neither plan says how the two meet.
- "A thread ends with the version it began with" (line 37) against one daemon that restarts on a new version (line 57): one process runs one version, so each step must run from the thread's version folder.

## 1. Pieces

| Unit | Lines (code / tests) | Needs first | Broken while half moved | Risk |
|---|---|---|---|---|
| Orca calls and worktree making | `orca`, `spawn` 615 / `test_spawn` 228, `fake_orca` 763 | a process runner | two clients: `agent`, `worktree`, `walk` stay on `orca.py` | medium |
| Driver: workers, questions, pause, resume | `run`, `guard` 1,970 / run suites 4,900, toy world 340, guard 420 | Orca calls; the run-file format | two programs write runs; see lock below | high |
| Relaunch into a terminal | 261 / `term` 660 | the daemon | drop, not moved | low |
| Plan in and briefs | `prepare`, `brief` 947 / 1,930 | plan reading (`plan.py`, not mapped here) | two readers of a plan | medium |
| Merge, checks, worktree setup, removal | `integrate`, `worktree_setup`, `cleanup`, `base` 1,540 / 3,150 | locks, job kill, `verify`, `ci_gate` | two gates that do not share a lock | high |
| Report judging | `report` 481 / 788 | tags, config | none behind the same JSON | medium |
| Review passes | `review` 547 / 1,600 | tags, briefs | none behind the same JSON | medium |
| Close and record | `close` 344 / 1,270 | review, run readers, `record.py` | the gate refuses a wrong record | high |
| Cost and facts | 620 / 1,150 | the run files | wrong figures, nothing stops | low |
| `agent start\|wait\|answer` | 251 / in `test_harness_neutral.py` | Orca calls | none | low |
| `apex pr` | 458 / `test_pr.py` 594 | GitHub calls | two readers of a PR's state | low |

**The biggest risk in a half move.** A Python command reads a run as alive only with a live pid *and* a held branch lock (`cleanup.py:239-245`). A Node daemon cannot take that lock, so a run it writes in the same format reads as dead, and `apex wave remove` would retire it: stop its workers and remove its worktrees (`cleanup.py:270-315`). Either the daemon's runs live elsewhere until every reader has moved, or the liveness rule changes first.

## 2. What can be dropped instead of moved

| What | Evidence |
|---|---|
| `relaunch.py`, the `apex run <part>` terminal | the decision that no run opens a tab (`context.md` line 28); used only by `commands/wave.py:208-209,291-292` |
| Own-terminal adoption and SIGINT/SIGTERM/SIGHUP pausing | they serve a run that lives in a terminal (`R:1646-1660,1741-1756`). The pause itself stays, as `stop` |
| `wave new` as a typed command | `wave run` calls `prepare` in process (`commands/wave.py:148`); searched skills, playbooks and agents, found only `playbooks/principles.md:40` naming it |
| Journal replay by exact words (`R:407-454`) | replaced by steps written before and after, if each step can be asked again |
| Not droppable: the git fallback without Orca | `worktree phase` and `seat` use it (`commands/worktree.py:102-106`), though a run refuses without Orca |

## 3. What must stay the same for others

| Output or contract | Who depends on it |
|---|---|
| `run <R> <done\|failed\|needs-owner>: <why>`, exit 0/1/3, 2, 77; `close <phase> ...` | execute skill (`executing.md`, `closing.md`), `relaunch.py:47` |
| `--orchestrator orca_session_id:<uuid>`, subject `[<part> <unit> dispatch:<D>] ...`, answer by `orca orchestration reply` | `executing.md` |
| `--fix` findings `{id,file,line,claim,evidence,severity}` (`brief.py:392-414`) | `executing.md`, `ui-walk.md` |
| `wave list --open`, one line per run, nothing when none | Plasma's update, by `busy` in `plasma-plugin.json` (`plasma/plugins.py:796-813`, `plasma/update.py:621`) |
| `state.json` keys (workers, args.waves, result) | sidebar (`commands/panel.py:121-192`), `cost`, `close`, `facts`, `remove` |
| Step files `runs/<R>/<n>-<step>.json` | `facts`, `cost`, `close.record_of_run`, `cleanup.recorded_of` |
| Trailers `Apex-Task`, `Apex-Run`, `Apex-Finding`; merge subject `Merge branch '<b>'` | done tasks, resume, record, part facts |
| Reply line grammar (`O:56-60`), `report.json` shapes | `agents/executor.md`, `reviewer.md`, `review-verifier.md` |
| `apex base <sha>` (exit 42, 43), `apex scratch new <run> <unit>` | every worker's first steps (`agents/executor.md:31`) |
| `apex-worker.json` with `role` in the worktree's git dir | Plasma's `hooks/ponytail_subagent.py:115-125` |
| `evidence`, `round`, `stage` rows of `audit.tsv`; the review record | stages, base reuse (`prepare.py:310-334`), the Review gate |
| Exit codes of `apex pr wait`; JSON of `apex agent` | `closing.md`; the premortem skill |
| `orca`, `spawn`, `worktree_setup` as Python modules | `commands/walk.py:38-39`, to move before they are deleted |

## 4. Questions only the owner can answer

1. When your own phase runs go through the daemon: do the factory's one switch, the 30% reserve of the Claude limits and "two at once" hold them too, or only threads? It decides whether a run you start can be refused or stopped by the factory's settings.
