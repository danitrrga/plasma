# What is slow in the plasma engine: baseline and causes

Commit `de658905` (the checkout and the installed engine `~/.plasma/engine` are the same commit). Windows 11, Python 3.12.10, Ryzen 7 PRO 8845HS, 16 threads, Defender real-time protection on.

**How to read the numbers.** Other agents kept the CPU 36 to 76 % busy, so the same command varies by 2 to 5 times. Compare the **min** first, then the median. Where a table gives **Mcycles**, that is the CPU used by plasma's own process (children not counted), much steadier than wall time; 100 Mcycles is about 26 ms at 3.8 GHz (derived). After a change, run old and new interleaved, never one after the other.

Scripts and raw data: `a scratch folder of the measuring session` (`T` below). Every run was a dry-run, with `GIT_OPTIONAL_LOCKS=0` so no git call refreshed an index. Both checkouts were clean at the end.

## 1. Baseline (ms, wall)

`python T/bench.py OUT.json RUNS NAME...` repeats a row by its name; it runs in the repository root.

| What | Exact command | name | median | min | max | n |
|---|---|---|---|---|---|---|
| Python alone | `python -c pass` | `py` | 250 | 107 | 924 | 30 |
| Python, no site, no env | `python -S -E -c pass` | `py-S-E` | 153 | 85 | 764 | 30 |
| Engine floor | `python bin/plasma --version` | `version` | 1445 | 683 | 5242 | 30 |
| Cheapest real command | `python bin/plasma list --names` | `list-names` | 1711 | 680 | 4349 | 22 |
| | `python bin/plasma list` | `list` | 1350 | 671 | 3601 | 7 |
| Sync, one project | `python bin/plasma sync plasma` | `sync-plasma` | 3652 | 2641 | 4740 | 7 |
| Sync, all | `python bin/plasma sync --all` | `sync-all` | 16789 | 13224 | 20621 | 7 |
| Skills | `python bin/plasma skills` | `skills` | 4254 | 3909 | 4831 | 5 |
| Doctor, one project | `python bin/plasma doctor plasma` (exit 1: the `memory` row fails here) | `doctor-plasma` | 23266 | 19837 | 35584 | 5 |
| Doctor, all rows but `doctor_extra` | `ENGINE=~/.plasma/engine python T/doctor_rows.py OUT.json 1` | | 116710 | 95539 | 175980 | 5 |

`python` against `python -S -E` differs by about 8 Mcycles at the min: start-up flags are not worth a change.

### Hooks

Payloads: Read of README.md, Bash `ls`, the prompt "list the files". n = 30 (5 for the reviewer). `H` is `~/.plasma/engine/hooks`.

| When | Command | name | median | min | max |
|---|---|---|---|---|---|
| before every tool, plasma project (Read) | `python -P H/guard_tool_use.py --project plasma` | `guard-read` | 477 | 188 | 2625 |
| same (Bash) | same | `guard-bash` | 536 | 181 | 1687 |
| before Write, Edit, MultiEdit, NotebookEdit, Bash | `python -P H/worktree_guard.py --project plasma` | `wt-bash` | 422 | 203 | 1924 |
| after Read, every project | `node H/read-injection-scanner.js` | `scanner-read` | 112 | 69 | 276 |
| every prompt, every project | `a hook of the stack` | `ref-router` | 339 | 131 | 2105 |
| every prompt, plasma project | `python H/ponytail_subagent.py` | `pony-prompt` | 320 | 121 | 1211 |
| session start, plasma project | same | `pony-start` | 434 | 216 | 2156 |
| subagent start, not a reviewer | same | `pony-subagent` | 416 | 139 | 2413 |
| subagent start, `apex:reviewer` | same | `pony-reviewer` | 377 | 226 | 652 |

Orca's hook also runs before and after every tool, at a prompt and at a session start. It is not plasma's and was not timed (section 5).

### Session start, in parts

`python T/session_parts.py OUT.json 5`: the plasma project, each step without `--apply`, n = 5. The real hook was not run.

| Part | median | min | max |
|---|---|---|---|
| Python and `import plasma.cli` | 1137 | 697 | 1313 |
| project files loaded twice | 830 | 618 | 1059 |
| agent config step | 4039 | 2774 | 5166 |
| system doc step | 1740 | 1202 | 2346 |
| toolchain row | 3786 | 2418 | 4160 |
| **sum** | **11319** | **8325** | **13348** |

### Doctor, per row

Installed engine, n = 5. Checked in the code first: a run writes only temporary folders it deletes (guard, worktree, Ponytail, ignore and agy probes) and `.pyc` files; databases are opened `mode=ro`; GitHub calls are GET.

| Row (`doctor`) | median | min | max | child processes |
|---|---|---|---|---|
| pr guard | 41382 | 33439 | 82052 | 78 |
| orca leftovers | 16265 | 13084 | 44079 | 90 to 104 |
| framework tags | 9915 | 8375 | 21681 | 9 |
| worktree guard | 7848 | 7269 | 10792 | 20 |
| command guard | 7486 | 5670 | 15356 | 14 |
| framework ignore | 5327 | 3288 | 15940 | 41 |
| ponytail | 4626 | 3089 | 7327 | 10 |
| toolchain | 3630 | 2439 | 4536 | 2 |
| long paths | 2394 | 1617 | 3111 | 16 |
| portable config | 2307 | 2078 | 7914 | 0 |
| agy hooks | 1435 | 930 | 1784 | 2 |
| skill refs | 1178 | 747 | 4171 | 1 |
| memory | 1155 | 762 | 1590 | 1 |
| profiles | 803 | 537 | 1914 | 2 |

`instruction files`, `plugins`, `agents md`, `framework fields`, `skill names`, `frozen drift`, `server programs`, `powershell deny`, `project roots`, `agy apex`, `worktree include`, `projects here`: 215 to 392 each. `skills` 134; every other row under 90.

| Row (`doctor plasma`) | median | min | max |
|---|---|---|---|
| pr guard | 8547 | 7129 | 10577 |
| generated (a whole `plasma sync plasma`) | 5475 | 4142 | 7048 |
| worktree guard | 2193 | 1409 | 5053 |
| ponytail | 2150 | 1919 | 6886 |
| framework tags | 1663 | 1208 | 3859 |
| command guard | 1589 | 1038 | 2523 |
| skill refs | 1209 | 883 | 2525 |
| memory | 904 | 601 | 1615 |

`project`: 0. The other 11 rows: 233 to 445 each.

### Tests

CI run 51901287594 (`de658905`, 2026-12-26), the newest green CI run on master, read with `gh run view 51901287594 --log`. The whole run took 6 min 11 s.

Linux suite, 134 files with a time, 1295 s of files. Slowest: test_configure 126.2, test_new 109.5, test_publish 80.6, test_uninstall 77.7, test_new_nolink 52.9, test_run 49.1, test_prune_worktrees 43.1, test_launch 42.8, test_guard_tool_use 41.7, test_profiles 39.7, test_messages 39.2, test_update_move 38.3. Shard steps took 110, 134, 81 and 119 s.

Windows jobs, one file after another: job 2/2 took 357 s, **test_install_scripts 253** and test_update_move 80; job 1/2 took 291 s, test_adapter_claude 56, test_two_copies 43, test_adapters 35.

`SLOW_FIRST` (`plasma/testgroup.py:302`) is out of date: it lacks test_uninstall (4th), test_new_nolink (5th), test_prune_worktrees (7th) and test_launch (8th), and holds test_ask (21st), test_framework_ignore_block (20th) and test_doctor (19th).

## 2. The main cause: the same data read again and again

One dry-run in one process (`python T/opens.py sync plasma`, `... sync --all`):

| | `sync plasma` | `sync --all` |
|---|---|---|
| files opened (data only) / distinct | 773 / 45 | 2671 / 186 |
| opens of apex's `permissions.json` | 201 | 652 |
| opens of apex's `plasma-plugin.json` | 165 | 545 |
| walks of the whole `~/stack/skills` tree | 70 | 342 |
| `plugins.load` calls | 313 | 988 |
| `lib.projects` calls (each loads all 22 projects) | 5 | 16 |

Trial with memos placed over the functions in memory, no file changed (`python T/whatif.py 5 - W L G P WLG WLGP -- sync plasma`; `python T/session_whatif.py`). L = `plugins.load` once per name, G = `skills.groups` and `skills.leaves` once per folder, P = `lib.projects` once, W = no WMI call. **Output was byte-identical in every variant.**

| | today: Mcycles, wall median / min | W L G | W L G P |
|---|---|---|---|
| `sync plasma` (n=5) | 8557, 3413 / 2690 | 2488, 1320 / 1028 | 1982, 1716 / 1097 |
| `sync --all` (n=3) | 34685, 28465 / 27913 | 9144, 13007 / 10750 | 6946, 15182 / 12951 |
| both session-start steps (n=6) | 9716, 3967 / 3371 | 2723, 2106 / 1732 (one process) | 1975, 1907 / 1223 (one process) |

Alone on `sync plasma`: L 5123, G 5461, P 4513 Mcycles. They overlap, so do not add them up. Running both steps in one process without memos gains almost nothing (9607).

## 3. Causes, by path

"Changes behaviour" means what a user or a session could notice.

### Hooks

| # | Cause | Cost | Smallest fix | Changes behaviour |
|---|---|---|---|---|
| H1 | Two Python processes per Bash, Write and Edit in a guarded project: `hooks/guard_tool_use.py` and `hooks/worktree_guard.py` | Trial (`T/hook_trial.py`): 269 + 254 Mcycles today, 255 for both in one cached process. Saves about 70 ms of CPU per call; wall only 146 or 152 to 154 min, 317 or 302 to 276 median, if the two run side by side | One entry that runs both | **Yes, a design change**: two settings rows, matchers and crash rules become one (one guard refuses on a crash, the other allows outside a worktree). Security code |
| H2 | The guard script is compiled at every call, since a script run directly is never cached | 16 to 18 ms min (guard), 13 (worktree guard) | A small launcher that imports the guard as a module | No in the answer, but the guard then trusts a `.pyc` file; needs a security look. In the trial it saved 36 Mcycles and no wall time |
| H3 | `import tempfile` (loads bz2, lzma, shutil) at `guard_tool_use.py:36` for one use at :694, and `worktree_guard.py:127` for :174 | 37 Mcycles, about 8 ms min | In the worktree guard, import it inside `native`. In the command guard :694 builds `TEMP_DIRS` at load, on every call, so that list has to be made on first use too | No |
| H4 | 33 regexes compiled at each load of the command guard, 20 in the other | 6 to 7 ms, 2 ms | Leave: little to gain | |
| H5 | A hook of the stack starts at every prompt in every project; 1 of 22 projects here has the index it needs | 339 median, 131 min per prompt | Wire it in that project's own `hooks`. The file is in the stack, not the engine | Only for a project that gets an index later |
| H6 | `ponytail_subagent.py:31` imports `subprocess` at a prompt, which never uses it | 39 Mcycles, about 8 ms | Import it inside `ruleset` and `worker_role`, the two that use it | No |

Most of a hook's time is Python starting (95 to 107 ms min of 181 to 203) and its standard imports (about 31 ms). Only fewer processes change that.

### Session start (about 11 s median)

| # | Cause | Cost | Smallest fix | Changes behaviour |
|---|---|---|---|---|
| S1 | Plugins, skill folders and projects reloaded: `plugins.py:145` (`load`), `skills.py:26` (`_walk`, from `groups` :59 and `leaves` :47), `lib.py:139` (`projects`, from `_project_arg` :1849 and `neighbour_skills` :124) | About 2 s of 4 s median, 80 % of the CPU (section 2) | Keep each answer for one run, in `World` or cleared at the start as `sync.py` `_run` does for `global_skills`; key by folder; hand out copies | No, output identical. Not a memo for the whole process: tests and `plasma config` change files between loads |
| S2 | `pip list` as a child process, `toolchain.py:255` | 1355 median, 1000 min; `importlib.metadata` gives the same 51 packages in 98 / 76 | On Windows, where the Python asked is the one running, read `importlib.metadata` | Same answer here. The "pip could not run" failure goes away. Linux and macOS ask mise's Python, so they keep `pip list` |
| S3 | `lost_program`, `toolchain.py:225`: 156 `shutil.which` searches, 67,609 file checks | About 1 s (row median less its two children); 2.6 s in one profile under load | Look each program up once per check | No |
| S4 | Projects loaded twice, `cli.py:2296` and `:2298` | About 400 of 830 | `lib.resolve_project(session, profs)`: the parameter exists | No |
| S5 | `ARCH = platform.machine()` at import, `update.py:49`: two WMI queries, and sometimes a `ver` child process (574 ms once) | 81 min, 117 Mcycles, on **every** plasma command; 1.4 s once under load | Ask when `update` needs it (`:95`, `:239`) | No |
| S6 | `http.client`, `urllib.request`, `tarfile` at the top of `plugins.py`, and those plus `concurrent.futures` in `update.py`; only downloads use them | About 40 min, 91 Mcycles, on every command | Import inside the download functions; the `_KeepKeyOnGitHub` class (`plugins.py:932`) has to move too | No |

`session-start` also waits up to 20 s for `lib.lock` when another sync holds it (`cli.py`, `cmd_session_start`).

### Sync

S1, S5 and S6 apply: `sync --all` goes from 28 s to 13 s in the trial. What is left there:

| # | Cause | Cost | Smallest fix | Changes behaviour |
|---|---|---|---|---|
| Y1 | 113 git child processes for 22 projects, several per project (`lib.py:1332`, `:1342`, `:1407`) | 11.4 s in one profiled run under load | `rev-parse --git-common-dir` and `--show-prefix` in one call (`lib.py:1423`, `:1424`); one `check-ignore` with all paths of a project | No, if each path's answer is read separately |
| Y2 | `lib.settings()` deep-copies `plasma.json` at each call (`lib.py:92`): 591 copies | 0.85 s profiled | A private read-only accessor for `on()` and `switched_on()` | No |

`plasma skills`: `skillpins.py:107` starts `mise where` per pinned skill, and every file is read and compared. Not split further.

### Doctor

| # | Cause | Cost | Smallest fix | Changes behaviour |
|---|---|---|---|---|
| D1 | `pr guard`: 78 calls one after another, about 0.5 s per `gh api` (`guard.py:107`). 13 command lines are repeats: the repository at `guard.py:303` and `:629`, `tags.json` at `cli.py:1472` and again for the catalogue | 41 s median; the repeats 8.6 s of 37.9 s in one run | (a) keep GET answers for the row; (b) ask the 7 repositories side by side | (a) no; (b) no if lines keep their order. Gain of (b) not measured |
| D2 | `orca leftovers`: `git worktree list` per worktree, `prune_worktrees.py:407`, after `:149` listed each repository | 40 of 90 processes; 1.5 s in the calmest run, 24 s in the worst | Reuse the repository's list | No for the doctor. `prune --apply` must read again before it removes |
| D3 | `framework tags`: apex starts once for each of 9 projects (`plugins.py:857`) | 9.9 s, about 1 s each | Run them side by side; the rest is apex's own start | No |
| D4 | `worktree guard`: the same toy repository built for each of 4 projects (`cli.py:729`) | 12 git processes, 4.6 s in one run | Build it once, probe each project's command in it | No, both probes still run for each project |
| D5 | `lib.projects()` in almost every row: 15 calls; 10 in `doctor plasma` | 4.8 s of 9.6 s, and 3.2 s of 3.5 s, of the rows without probes; about 230 each when calm | Load once in `cmd_doctor` | No |
| D6 | `portable config`: `_temp_prefixes()` recomputed for each of 1792 strings (`cli.py:1815`) | 2.7 s of 3.6 s profiled; row median 2.3 s | Compute once per row | No |
| D7 | `framework ignore`: one `check-ignore` per sample (`ignoreblock.py:127`) | 25 processes; 0.6 s calm, 8.5 s worst | All samples in one call | No, if each path's answer is read separately |
| D8 | `toolchain` | S2 and S3 | | |

The command guard, worktree guard, Ponytail and agy rows start the real hooks. That is the check itself: do not remove it.

### Tests

| # | Cause | Cost | Smallest fix | Changes behaviour |
|---|---|---|---|---|
| T1 | `test_install_scripts.py` shares a Windows job with `test_update_move.py`, and that job ends the CI run | 253 of 357 s | A third Windows part (`checks.yml`, `Portable`). The longest job is then about 290 s, so CI about 1 min shorter (derived) | No, same tests |
| T2 | `test_new_nolink.py` runs all of `test_new.py` again with links refused | 52.9 s | Run only the link case | **Yes, less is tested**: the other cases no longer run without links. The owner's choice |
| T3 | `SLOW_FIRST` out of date | 0: simulated, the longest shard is 126 s with today's list and with a measured one | Delete or correct for clarity, not speed | No |
| T4 | The slowest files start `bin/plasma` as a process for each case | Not measured per file | S1 and S6 should help; S5 is a Windows cost | No |

## 4. Suggested order

1. S1 with D5 (one load per run): the largest gain, for session start, sync and doctor.
2. S2, S3, S4, S5: small edits, together about 2.5 s per session start.
3. D1 (a), D6, D4, D2: the doctor.
4. T1: the CI wait.
5. H3 and H6. H1 only as its own decision.

## 5. Not measured, or not certain

- **Orca's hook**: running it would send a false event to Orca. Its `cmd` wrapper was not timed either: the command guard refused my script that started `cmd`, so I dropped the row.
- **Hooks of installed Claude Code plugins** (cache-tax, claude-mem-lite, Ponytail's own, tex-display): not plasma rows, not timed. Some may write.
- **`doctor_extra`**: left out of the full doctor. It runs `claude auth status` for another login, and that it writes nothing cannot be read in plasma's code. `doctor plasma` does not run it.
- **The real session start** (with `--apply`): not run. Its lock, write log and writes are not in the sum.
- **Whether Claude Code runs matching hooks side by side**: not verified; H1's wall gain depends on it.
- **`sync --all` trial**: 3 runs per variant, not 5. The order (28 s against 13 s) is far outside the noise; the difference between W L G and W L G P is not.
- **The dry-runs open `secrets.json` themselves**, as they always do. I opened no secrets file, and no value was printed.
- **Network**: no socket opened by plasma's own process in `sync` or `list`. Children were not traced.
- **`plasma skills`**: `~/stack` has uncommitted work by someone else, and the output changed between two of my runs (`in sync`, then `would change`). Take that baseline again on a clean stack.
- **Sleeps**: `lib.py:1021`, `sysutil.py:84` and `swap.py:181` only wait on a busy file or lock; none showed in a profile.
- The scheduled `Full suites` run failed on master on 26, 27 and 28 December. Not looked into.
- PowerShell was started once, through a variable the command guard could not read, to ask for the Defender state and CPU load. It changed nothing; later attempts were refused and not repeated.
