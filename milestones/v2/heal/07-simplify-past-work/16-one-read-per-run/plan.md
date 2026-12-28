---
{
  "size": {"tag": "small", "parts": 1, "agents": 1},
  "criteria": [
    {"id": "C1", "text": "No output changes", "measure": "cmp of the dry-run output of plasma sync --all, plasma sync NAME and plasma skills before and after, and of the row lines of plasma doctor; the report quotes the commands"},
    {"id": "C2", "text": "One run walks the skills folder once and loads each plugin once", "measure": "a test counts the calls in a toy world with two projects; red on the base with the count it had"},
    {"id": "C3", "text": "An answer never outlives a write", "measure": "a test runs two syncs in one process with a skill added and a plugin's manifest changed between them, and sees both; red with the emptying taken out"},
    {"id": "C4", "text": "The time went down", "measure": "processor time and wall time of sync --all and of the two steps of a session start, old and new in turn, at least three times each, in the report"},
    {"id": "C5", "text": "Every check of the doctor still runs", "measure": "the rows, their levels and their counts are the same; the worktree guard is still probed for each project with that project's own command"}
  ],
  "tasks": [
    {
      "id": "T1",
      "part": 1,
      "type": "refactor",
      "wave": 1,
      "files": ["plasma/skills.py", "plasma/plugins.py", "plasma/sync.py", "plasma/cli.py", "plasma/update.py", "plasma/toolchain.py", "tests/test_one_read_per_run.py", "tests/test_skills_split.py"],
      "depends_on": [],
      "tests": [
        {"run": "python3 tests/test_one_read_per_run.py", "measures": "how often a sync in a toy world walks the skills folder and loads a plugin, and that a second sync in the same process sees what changed in between", "red": "on the base the counts are many times one"}
      ],
      "size": "normal",
      "ui": false,
      "tags": ["area:core"]
    }
  ],
  "not_built": [
    {"what": "both guards of a project in one process, and a session start in one process", "why": "a change of design; the first is the owner's, the second gives little after this"},
    {"what": "a memo for lib.projects", "why": "plasma/lib.py is a file of the highest class; a change of its own when it is worth it"},
    {"what": "asking GitHub for several repositories side by side", "why": "the gain is not measured"}
  ],
  "later": [],
  "security_review": false
}
---

## Goal
What a run needs is read once in that run.

## Approach
One commit for each line, in this order. Measure before the first and after the last.

1. S1: `skills._walk` and `plugins.load` keep their answer for one run, emptied where `plasma/sync.py` empties `global_skills` today, and after each write that can change them. A caller that changes what it was given gets a copy.
2. S4: `cmd_session_start` hands the projects it has to `lib.resolve_project(session, profs)`. The stand-in in `tests/test_skills_split.py` takes the second argument.
3. S5: `platform.machine()` is asked in `plasma/update.py` when it is needed, not at the import.
4. S3: `lost_program` in `plasma/toolchain.py` looks each program up once in a check.
5. D6: the row `portable config` works out the temporary folders once.
6. D1 (a): the row `pr guard` keeps the answer of each question to GitHub for that row, errors included. `plasma guard --apply` keeps reading again.
7. D4: the row `worktree guard` builds its toy repository once and probes each project's command in it. The row `ponytail` probes the same hook entries once and gives each project its row.

## Size
Seven small commits, few lines each. If one of them needs more than about fifteen lines, leave it out and say so.
