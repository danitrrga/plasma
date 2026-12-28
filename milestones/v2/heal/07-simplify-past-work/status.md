# Status: 07-simplify-past-work

## Now
Areas 1, 2, 3 and 5 are reviewed and verified, 4 and 6 are being verified, 7 is being reviewed. `08-code-nobody-runs` runs as an Apex wave, `07-ignore-block-old-line` is next.

## Done
- The map: nine areas and their order (`plan.md`).
- The facts for the later language question: `research/context-language.md`.

| Area | Findings | Confirmed | Doubtful | Dropped or note | Added by the check |
|---|---|---|---|---|---|
| 1 publish-gate | 32 | 25 | 6 | 1 | 3 |
| 2 tools | 41 | 37 | 2 | 2 | 2 |
| 3 memory-mcp | 38 | 31 | 5 | 2 | 1 |
| 4 plugins | 32 | running | | | |
| 5 setup | 29 | 26 | 2 | 1 | 1 |
| 6 update | 18 | running | | | |
| 7 worktree-consent | being reviewed | | | | |

The texts of the findings stay in the machine's run files until a repair is merged.

## Friction with Apex, for the report
- `premortem` and `execute` find phases only; a heal has no way into them, although the wave commands take any folder with a plan.
- `apex wave review` writes briefs for the diff of a run only, so the briefs for present code were written by hand.
- The model table of the review record is code at a pinned commit: a new model name needs a change in Apex and a critical pull request here.
- An agent started while the session's folder is the documents worktree cannot write its report into the run files: it gives it in its reply.
- `apex worktree phase` refuses the folder of a heal, so Orca makes the worktree by hand in the same shape.
- A worker that `apex agent start` started takes no second message from this session, so each fix round is a fresh worker.

## Blocked
- `01-apex-pin` waits for the Apex commit that settles the model table.
- Areas 8 and 9 wait for the merge of the guard lane (pull requests 608, 609 and 610).
