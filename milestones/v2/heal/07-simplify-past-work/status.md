# Status: 07-simplify-past-work

## Now
All nine areas are reviewed and verified. At most two executors build at a time.

Where each part stands and its next step:
- `11`: pull request 614, reviewed, waits for the owner.
- `01-apex-pin`: pull request 618, reviewed, waits for the owner.
- `09`: pull request 613, in its closing review; a second round of small fixes follows before it is ready.
- `10` and `15`: pull request 615. Part 15 is built on the same branch and takes its place: one question to git for all three generated files. Next: one closing review of both.
- `12-metrics-are-tested`: pull request 616, in its closing review.
- `13-update-waits-for-new-releases`: pull request 617, in its closing review.
- `16-one-read-per-run`: being built.
- `17`, `19`, `20`, `21` and `14`: planned. `14` takes over the reader of `09`, so it starts when 613 is done. `18` starts when `16` is merged, since both change the same files.
- Then the personal-data check, the benches, and the simplifications of areas 1 to 6.
- Every part that seemed unused was weighed by what it would give if it were used: decisions for the owner, in the report.

The repairs of weaknesses keep their findings off this branch until they are merged.

## Done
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

## Blocked
Nothing.
