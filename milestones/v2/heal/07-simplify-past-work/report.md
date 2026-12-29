# Report: 07-simplify-past-work

The task of 2026-12-28: read what past pull requests left in the engine, and make it less, simpler and better code with the same behaviour. On 2026-12-29 the owner decided to stop after the real faults.

## In short
- Nine areas, 290 findings, 238 of them confirmed by a second reader.
- 23 pull requests came out of it, and two more in the setup's own repository. They repaired far more than they shortened: the code of the engine is about as long as before (2206 lines added, 2027 taken away), and the tests are 4329 lines longer. The aim "less code" was reached in a few places only, such as 611, 612, 624 and 628.
- One project syncs in 0.6 s in place of 1.9 s, all projects in 2.8 s in place of 7 s.
- What was left out is in issue 640, and the decisions for the owner are in a private list.

## Each area: what was found, and what was wrong about the findings
Three reviewers read each area whole, one for quality, one for security, one for what need not exist. A fourth agent checked each finding against the code. "Wrong" counts what the check turned down; the rest of the difference are doubtful ones, which only the owner can decide.

| Area | Findings | Confirmed | Wrong | What it was mostly about |
|---|---|---|---|---|
| Published text and the guard of pull requests | 32 | 25 | 1 | names with an accent, names the lint did not read, an old place of the private list |
| Benches and tools | 41 | 37 | 2 | a broken login, a sandbox with gaps, code nobody starts |
| Memory, servers, sessions | 38 | 31 | 2 | secrets in a file git tracks, wrong answers of the memory check |
| Plugins and online skills | 32 | 23 | 3 | two ways to do one thing, a wrong command in a repair |
| Making and configuring a project | 29 | 26 | 1 | copies of the same small readers, two locks for one file |
| Update | 18 | 12 | 0 | an update that stopped half way did not finish later |
| Worktrees and the consent window | 34 | 28 | 1 | two readers of shell commands that had drifted apart |
| Core | 34 | 30 | 0 | the same reading many times in one run |
| Guards and the other harnesses | 32 | 26 | 0 | a guard that stopped ordinary work and missed everyday spellings |

What was wrong about the findings:
- **"Nobody uses it" was wrong several times.** The check after a trimmed setup is ordered by a skill, the tasks from a project's history are captured by another, and shell completion was used daily. The reviewers had searched the engine, not the skills and the chats. So "unused" became a question and no longer a reason to delete.
- **Some proposals removed a check that works,** and were turned down for that: the checksum for older Macs, two refusals of a plugin's folder, a protection against a planted module.
- **The estimates of lines saved were too high.** A repair with its cases is longer than the fault.
- **Many findings were read and not shown.** Each repaired one has a case now that failed before.

## What Gemini said about the approach
Gemini 4 Neon read each of the larger pull requests once, whole, near its end, and also the list of decisions. In most of them it found nothing that had to change. It found three faults in the bench's sandbox (627), and in 642 and 643 the same real gaps as the Claude reviewer. About the decisions it agreed with 17 of 25 and changed eight: among others it asked first where agents that work alone will run, it showed that `plasma switch` also works in a chat of Orca, and that `two_copies.py` is not a script for one use. Its limit ran out for a while, so in 635 Sonnet took the seat first and Gemini read it later.

## The pull requests
"Code" is without tests, as added and taken away.

| Pull request | Head | What a person notices, and the lines of code |
|---|---|---|
| 611 | e6d28c3c | 896 lines that nobody ran are gone, most of them tests. Code +5 -218 |
| 612 | 186695c9 | An old line of the ignore block is no longer looked for. Code +6 -27 |
| 616 | ed453b03 | The measurements are tested again and count what a chat loads. Code +53 -28 |
| 615 | 7cdf767a | A generated file holds secrets only where git ignores it. Code +147 -42 |
| 613 | 26699090 | The consent window reads a command in one go and opens for more spellings. Code +157 -109 |
| 614 | f135f53a | The command guard judges a Monitor command like a Bash command. Code +1 -1 |
| 618 | 7fbb6076 | The review gate runs a newer Apex. Code +2 -2 |
| 621 | 40d6e854 | A sync is about three times as fast. Code +127 -63 |
| 624 | fe92a6f4 | The files for the three harnesses are about 130 lines shorter. Code +177 -304 |
| 617 | b9d65cbb | An update takes a version only when it has been out for some days. Code +167 -44 |
| 623 | 2a877195 | Folders with an accent in their name work on Windows. Code +109 -139 |
| 625 | 81836644 | The two hooks stop less ordinary work and read more of the everyday shell. Code +88 -27 |
| 627 | 186d4f48 | The skill bench runs in its sandbox, or stops and says so. Code +127 -60 |
| 628 | 9e1a623d | The core is 108 lines shorter. Code +104 -212 |
| 636 | 5edc76a9 | An update finishes what an earlier one left. Code +77 -83 |
| 626 | 02815a17 | The worktree guard follows the folder the shell stands in. Code +234 -211 |
| 629 | 72fd548a | The hook for sensitive files stays in every Codex home. Code +124 -18 |
| 633 | bba50df6 | The lint reads names, titles and messages too. Code +72 -37 |
| 634 | 097219e6 | Commands that write stop at links that lead out of a project. Code +74 -42 |
| 635 | c4523aa6 | The benches and tools are 29 lines shorter and say what is missing. Code +130 -159 |
| 639 | fb6c7939 | What is taken out of `user_settings` leaves the settings file. Code +109 -95 |
| 642 | 08329a17 | A command about servers, sessions or the memory says what is so and loses nothing. Code +97 -51 |
| 643 | b5768090 | A command about plugins or online skills says what is so and does its whole job. Code +97 -96 |

## Speed, before and after
| What | Before | After |
|---|---|---|
| `plasma sync` of one project | 1.9 s | 0.6 s |
| `plasma sync --all` | 6.6 to 7.4 s | 2.7 to 2.8 s |
| The configuration step when a chat starts | 2.2 to 3.0 s of CPU | 0.8 to 1.2 s |
| `plasma doctor` | 116 s | 70 s, one round each on a busy computer |
| The doctor's row `pr guard` | 20 s | 9.4 s |
| The command guard, before each tool | 78 modules loaded | 54 |
| The worktree guard | 140 ms allowed, 141 ms refused | 119 and 151 ms, no real difference |

No check was skipped for this. The gain comes from reading each file once in a run.

## Not looked at
- The website, which another agent was changing, and the study of our agents of 24 December.
- macOS beyond what the checks run, and the consent window in real use, which works on Linux only.
- The full suites on this computer: the builders ran the suites of the files they touched, and the checks of each pull request ran all.
- The large test files were read in part and not line by line.

## Facts for the question of TypeScript
They are in `research/context-language.md`, with no proposal. The shortest form: the engine imports nothing from outside Python's own library. What Node has nothing for is a file lock, a splitter for shell words, a reader of TOML and of archives, and the calls into Windows for jobs and access lists. Python alone starts in 107 ms at best here, and the engine with it in 683 ms.

## Friction with Apex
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
- A plan's words such as a letter with a number are taken for the ids of its criteria, so the ids of findings had to be written in another form.
- A failure of the network ends a run, and TaskStop leaves processes behind.
- Marking a pull request ready starts all checks once more, while "All checks" still shows the green of the draft.
- `apex wave run --resume` counts the time without internet against a builder's limit of 90 minutes: after five hours offline it stopped both builders at once, and their work had to be taken over by hand.
