# Status: 07-simplify-past-work

## Now
All seven areas that are not held are reviewed and verified. The order of the repairs: weaknesses, then the waiting time of `plasma update` as a setting, then the simplifications and the speed.

Paused on 28 December until there is room for more agents again. Where each part stands and its next step:
- `11`: pull request 614, reviewed, waits for the owner.
- `10`: pull request 615, its checks are green. Next: `apex wave close`, which was stopped before any reviewer started.
- `09`: pull request 613, its second round is in and its checks are green. Next: `apex wave close` with a security review.
- `12-metrics-are-tested`: pull request 616, its checks are green. Next: `apex wave close`.
- `13-update-waits-for-new-releases`: pull request 617, its checks are green. Next: `apex wave close`.
- `14`: planned, its worktree is made. Next: `apex wave run`.
- Then two more parts for weaknesses, in the personal-data check and in the benches, and the simplifications by area.
- Every part that seemed unused was weighed again by what it would give if it were used: 25 decisions for the owner. A second model family has read them and the code; its corrections are taken up.

The repairs of weaknesses have their plans off this branch until they are merged.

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

## Blocked
- `01-apex-pin` waits for one more Apex commit.
- Areas 8 and 9 wait for the merge of the guard lane (pull requests 608, 609 and 610).
