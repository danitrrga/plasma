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
