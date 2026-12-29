---
{
  "size": {
    "tag": "small",
    "parts": 1,
    "agents": 1
  },
  "criteria": [
    {
      "id": "C1",
      "text": "A repaired fault has a case that was red before",
      "measure": "the report quotes the message of each on the base"
    },
    {
      "id": "C2",
      "text": "The output stays the same",
      "measure": "cmp of the dry-run of plasma sync --all and plasma skills, and of the rows of plasma doctor, before and after; the report names each line that differs and the finding that wants it"
    }
  ],
  "tasks": [
    {
      "id": "T1",
      "part": 1,
      "type": "refactor",
      "wave": 1,
      "files": [
        "plasma/new.py",
        "plasma/configure.py",
        "plasma/profiles.py",
        "plasma/ask.py",
        "plasma/completion.py",
        "plasma/selector.py",
        "plasma/mcp.py",
        "tests/test_new.py",
        "tests/test_configure.py",
        "tests/test_profiles.py",
        "tests/test_discover.py",
        "tests/test_ask.py"
      ],
      "depends_on": [],
      "tests": [
        {
          "run": "python3 tests/test_configure.py",
          "measures": "which skills a project keeps after a step, and what the step prints",
          "red": "with an extras row and no key of its own: the plan answers something else than the sync"
        }
      ],
      "size": "normal",
      "ui": false,
      "tags": [
        "area:core"
      ]
    }
  ],
  "not_built": [],
  "later": [],
  "security_review": false
}
---

## Goal
Making a project and configuring one share what they do.

## Approach
The ids are those of the two files named in `context.md`: `code-2` is the second finding of the code seat (`C2` there), `code-S2` of the security seat, `pony-2` of the ponytail seat (`P2`), `code-V1` one the check added. Read the verdict of each first: it corrects the finding's fix. One commit for each line. A finding whose repair turns out larger than its verdict says is left out and named in the report.

1. code-2: the plan asks `skills.resolve_lists`, with the row the check corrected.
2. code-7: one lock for everything that writes a project file.
3. code-4: a run makes one profile, and the code says so; the refusal of a link at the place of a definition stays.
4. code-5: the step for a plugin's setup is `Report.step`.
5. code-6 and code-12: the small readers and the rule for a name stand once.
6. code-8: one saved copy and one way to forget it.
7. code-9, code-10 and code-11: values nobody reads, one place for colours, one table for the keys of a definition.
8. pony-1 and pony-2: the skills folder and the projects are read once.
9. pony-3: a template holds what is read; a test loads each shipped one.
10. pony-10: the branch no caller reaches goes, and the refusal without termios stays.
11. code-1 with code-V1: the shells complete `plasma project add` and no hidden flag.
12. link-left-2, a line or two with one row. What it is stands in `heal07/leftovers-links.md` of the machine's temporary folder.

## Size
11 small commits.
