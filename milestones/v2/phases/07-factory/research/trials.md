# Trials before the plan

Small trials of what would cost most if it were wrong. Run on Windows 11 with Node 26.14 and Python on 2026-12-31, in a temporary folder. Trial 2 also ran with Node 24.24 on Windows and on Linux, with the same result and no warning. The others were not run on Linux, and none on macOS: the first subphase repeats 2, 3 and 4 there, in its tests.

| # | Question | Result |
|---|---|---|
| 1 | Can one program outside the workspaces lead several runs in Orca? | Yes: two runs, a question and an answer in each, one terminal in the home folder, 29 s. Not tried after a restart of Orca. |
| 2 | Can Python and Node hold the same lock, and is it free when its holder dies? | Yes, through SQLite, which both have built in (`BEGIN EXCLUSIVE` on a small file, `node:sqlite` and `sqlite3`). Two Python and two Node programs added to one number 600 times: 600. The same without a lock: 151. Node held it and Python saw it held; Node was killed and it was free at once. `node:sqlite` is a release candidate in Node 24 and 26, and prints no warning in 26. |
| 3 | Can a program be ended on Windows with all that it started? | Not with `taskkill /T`: a program whose parent has ended stays alive. Yes with a Windows job made by a few lines of PowerShell around the command: child and orphan ended with it. It costs about 0.8 s for each start, so it is for checks and setups, not for small calls. |
| 4 | Does `.ts` run straight from an installed folder behind a link? | Yes. A program that runs while the link moves to a new version loads its later files from the old one; a new start gets the new one. An `enum` is refused with a clear error. |
| 5 | Does the Python door pass a command on to Node unchanged? | Yes: spaces, quotes, backslashes, `%`, `^`, `&`, an empty argument, a line break, other alphabets, standard input, and the exit codes 0, 1, 3, 42 and 77. |
| 6 | What does the door cost? | Python alone 39 ms, Node with a `.ts` file 78 ms, the two together 167 ms. So a moved command is slower until the Python door goes. |
| 7 | What happens to an agent that waits for an answer when the program that leads it loses its terminal? | Orca writes to it: "No one coordinates Run ... now, so no one will read your question. Decide it yourself and say what you chose when you report." With two agents, one gave up and one made the answer up. The question was still in the list, but the late answer reached nobody. |
| 8 | How is a question asked so that nobody guesses? | Both of these held with the terminal lost before the answer: (a) the agent ends its turn with the question as its result, and gets the answer as a follow-up; (b) it asks through Orca, and its instructions say to end with the question, and not to decide, when it is told that nobody coordinates. Each run was taken up by a new terminal of its own, and the same agent went on with the owner's word. |
| 9 | Can an agent be started without the owner's GitHub login? | Yes for normal use: with settings in its workspace, `gh` and `git push --dry-run` were refused. No as a wall: it runs as the same user, and one that goes looking still gets to the login. Tried with a Claude agent on Windows only. |

`run-use` binds one run to a terminal and lets go of the others (Orca's own help), so each thread has a terminal of its own. Trials 7 and 8 closed the terminals. A real restart of Orca is still to be tried.
