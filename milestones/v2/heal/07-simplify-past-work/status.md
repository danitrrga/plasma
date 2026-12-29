# Status: 07-simplify-past-work

## Now
All nine areas are reviewed and verified. On 2026-12-29 the owner decided: the clean-up stops after the real faults, and up to two parts run at once.

Next steps, in this order:
1. `32-servers-answer-right`: being built. It holds the faults of `27` that give a person a wrong answer.
2. `33-plugins-answer-right`: being built. The same for `28`.
3. When both builds have ended, a gap: this computer installs the new master before any other run starts. Then the two closing reviews.
4. The final report, and the end of this heal.

Not built: `24`, `29`, and what only made `27` and `28` shorter. It is kept in issue 640.

The repairs of weaknesses keep their findings off this branch until they are merged. The decisions for the owner are written down, for the report.

## Done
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

## Friction with Apex, for the report
- `premortem` and `execute` find phases only; a heal has no way into them, although the wave commands take any folder with a plan.
- `apex wave review` writes briefs for the diff of a run only, so the briefs for present code were written by hand.
- The model table of the review record is code at a pinned commit: a new model name needs a change in Apex and a critical pull request here.
- An agent started while the session's folder is the documents worktree cannot write its report into the run files: it gives it in its reply.
- `apex worktree phase` refuses the folder of a heal, so Orca makes the worktree by hand in the same shape.
- `apex wave close` with a pull request's number also arms GitHub's auto-merge; where somebody else merges, the review runs without the number and the record is posted by hand.
- A worker that `apex agent start` started takes no second message from this session, so each fix round is a fresh worker.
- A worker that pauses in the middle of its work counts as failed for `apex wave run`, which starts a second one from scratch although the first goes on and finishes. Its report is then refused; `apex wave merge` with its branch takes the work up.
- A worker started with `apex agent start` can ask a question that nobody hears until `apex agent wait` runs.
- `apex wave close` needs the part's folder inside a repository from its fix step on, and says so only there, after the whole review. A run that failed there cannot be resumed.
- Ending the shell of `apex wave run` does not end the run: its process and its worker go on.
- The closing review repairs findings of medium weight and above by itself; a small regression the same change made stays behind and needs a round by hand.
- A run that failed or was cut off cannot be resumed, and a lost connection to GitHub ends one.
- When a Gemini reviewer is lost, the closing review fills its seat with Claude by itself, without asking.

## Blocked
Nothing.
