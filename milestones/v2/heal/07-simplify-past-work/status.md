# Status: 07-simplify-past-work

## Now
Areas 1 to 3 are reviewed by all three seats and each has a verifier checking its findings against the code. Areas 4 and 5 wait for their
ponytail audit, area 6 is being reviewed, area 7 comes after it. A separate agent measures what is slow. No code is changed yet.
Next: plan the repairs of the first verified area in a folder inside this heal, so that Apex's own waves, reviewers and gate carry them.

## Done
- The map: nine areas and their order (`plan.md`).
- The facts for the later language question: `research/context-language.md`.

| Area | Code | Security | Ponytail | Verified |
|---|---|---|---|---|
| 1 publish-gate | 12 | 10 | 10 | running |
| 2 tools | 15 | 11 | 15 | running |
| 3 memory-mcp | 15 | 8 | 15 | running |
| 4 plugins | 13 | 8 | running | |
| 5 setup | 12 | 6 | running | |
| 6 update | running | running | running | |
| 7 worktree-consent | | | | |

The numbers are findings before the check; the texts stay in the machine's run files until a repair is merged.

## Friction with Apex, for the report
- `premortem` and `execute` find phases only; a heal has no way into them, although the wave commands take any folder with a plan.
- `apex wave review` writes briefs for the diff of a run only, so the briefs for present code were written by hand.
- The model table of the review record does not know Gemini 4 Carbon, so its review cannot count at the gate yet.
- An agent started while the session's folder is the documents worktree cannot write its report into the run files: it gives it in its reply.

## Blocked
- Areas 8 and 9 wait for the merge of the guard lane (pull requests 608, 609 and 610).
