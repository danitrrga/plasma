# Status: 07-simplify-past-work
Closed: 2026-12-29
Nine areas reviewed, 23 pull requests merged, the real faults repaired. The report is `report.md`; what was left out is issue 640.
Pull requests: 611, 612, 613, 614, 615, 616, 617, 618, 621, 623, 624, 625, 626, 627, 628, 629, 633, 634, 635, 636, 639, 642, 643

## Now
Nothing runs and nothing is open. On 2026-12-29 the owner decided that the clean-up stops after the real faults, so `24`, `29` and what only made `27` and `28` shorter were not built. Whoever takes that up starts from issue 640. The decisions for the owner are in a private list.

## Done
- `33-plugins-answer-right`: pull request 643, merged as 37e06ebf. A command about plugins or online skills says what is so and does its whole job.
- `32-servers-answer-right`: pull request 642, merged as 8c3aa1c5. A command about servers, sessions or the memory says what is so and loses nothing.
- `21-user-settings-go-again`: pull request 639, merged as b03b9a0f. What is taken out of `user_settings` leaves the settings file too.
- `14-worktree-guard-follows-the-shell`: pull request 626, merged as 2bff7a7b. The worktree guard follows the folder the shell stands in.
- `31`: pull request 629, merged as c936f965. The Codex guard keeps its place in every Codex home of Orca.
- `22-lint-reads-what-is-published`: pull request 633, merged as c4ab2e6c. The lint reads what is published, and the doctor's `pr guard` row takes 9 s in place of 20.
- `26-small-edges-of-the-writers`: pull request 634, merged as 27fa225e. The commands that write stop at a few more edges, each with a line that says why.
- `25-bench-and-tools-say-it-once`: pull request 635, merged as ffd37099. The bench and the tools are 29 lines shorter without their tests.
- `30-update-says-it-once`: pull request 636, merged as c49a8033. An update finishes what an earlier one left, and a failure on the way is one clear line.
- `18-core-says-it-once`: pull request 628, merged as da3f5dbe. The core is 108 lines shorter with the same output.
- `23-benches-keep-their-sandbox`: pull request 627, merged as f9042cbc. `skill-bench` runs and grades in the sandbox, or stops and says so.
- `19-hooks-read-the-shell`: pull request 625, merged as a3c891e7. The two hooks stop less ordinary work and read more of the everyday shell; the command guard loads 54 modules in place of 78.
- `17-accents-and-line-ends`: pull request 623, merged as 006309f8. A project in a folder with an accent in its name syncs on Windows, and one added line changes one line of a file. Seen beside it and still to do: `plasma lint --all` skips a tracked file whose name Windows cannot open, without saying so (with `22`).
- `13-update-waits-for-new-releases`: pull request 617, merged as 061d3f51. An update takes a version only when it has been out for the days the owner sets, one by default.
- `20-adapters-say-it-once`: pull request 624, merged as d56fe0b9. The three adapter files are about 130 lines shorter.
- `16-one-read-per-run`: pull request 621, merged as 6f6e9a7c. A sync of one project takes 0.6 s in place of 1.9, one of all projects 2.8 in place of 7, with the same output.
- `01-apex-pin`: pull request 618, merged as 399cce44. The review gate runs Apex 9293dfac.
- `09`: pull request 613, merged as cb07c1af. The consent window reads a command in one scan and opens for more spellings.
- `10` with `15`: pull request 615, merged as 2fac39e4. A generated file holds resolved secrets only where git ignores it.
- `11`: pull request 614, merged as 0af52621. The command guard judges a Monitor command like a Bash command.
- `12-metrics-are-tested`: pull request 616, merged as 0cfab14d. The 30 cases of the node test are back and run in CI, and the baseline counts what a session loads.
- `07-ignore-block-old-line`: pull request 612, +7 -53, merged as fde4dbbf. Seen beside it and still to do: a case of its test that times out one step too early, a docstring that names four of five sample paths, `apex_commits` in the same test, and git output read in the system's code page (with `04`).
- `08-code-nobody-runs`: pull request 611, +5 -896, merged as 4379e18b. What its reviewers saw beside it goes into the next deletion: a comment that names the deleted test, the unused parameter `world` of `common_skills`, `kill_mid_write`, `link_tool` and the empty `ASSETS` in `tests/sandbox.py`, two environment fallbacks nothing sets in `harness-metrics.mjs`, `HOME` in `relink_skills.py`, and a docstring in `plasma/system_doc.py`.
- The map: nine areas and their order (`plan.md`).
- The facts for the later language question: `research/context-language.md`.
- What is slow, measured, with its causes: `research/context-speed.md`. The largest: one sync reads the same plugin files 313 times; one read for each run halves `sync --all`, with the same output.

| Area | Findings | Confirmed | Doubtful | Dropped or note | Added by the check |
|---|---|---|---|---|---|
| 1 publish-gate | 32 | 25 | 6 | 1 | 3 |
| 2 tools | 41 | 37 | 2 | 2 | 2 |
| 3 memory-mcp | 38 | 31 | 5 | 2 | 1 |
| 4 plugins | 32 | 23 | 6 | 3 | 3 |
| 5 setup | 29 | 26 | 2 | 1 | 1 |
| 6 update | 18 | 12 | 6 | 0 | 1 |
| 7 worktree-consent | 34 | 28 | 5 | 1 | 4 |
| 8 core | 34 | 30 | 4 | 0 | 1 |
| 9 guard-adapters | 32 | 26 | 6 | 0 | 1 |

The texts of the findings stay in the machine's run files until a repair is merged.

## Friction with Apex
In `report.md`.

## Blocked
Nothing.
