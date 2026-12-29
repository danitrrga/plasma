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
        "plasma/update.py",
        "plasma/toolchain.py",
        "plasma/lockfile.py",
        "examples/plasma.json",
        "tests/test_update.py",
        "tests/test_lockfile.py",
        "tests/test_toolchain.py",
        "apps/webpage/src/content/docs/plasma/stack-settings.md"
      ],
      "depends_on": [],
      "tests": [
        {
          "run": "python3 tests/test_update.py",
          "measures": "what the next update does after one that stopped, in a toy machine",
          "red": "on the base the libraries stay old and the exit code is 0"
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
An update finishes what the last one left, and its code holds each thing once.

## Approach
The ids are those of the two files named in `context.md`: `code-2` is the second finding of the code seat (`C2` there), `code-S2` of the security seat, `pony-2` of the ponytail seat (`P2`), `code-V1` one the check added. Read the verdict of each first: it corrects the finding's fix. One commit for each line. A finding whose repair turns out larger than its verdict says is left out and named in the report.

1. code-1: the next update brings the libraries that are older than their pin, and never takes a newer one back.
2. code-2: a refused list of tools is a line and exit 1.
3. code-4: what mise and git print is read as UTF-8.
4. code-5 and code-6: a download that is cut off, and a stack git refuses to read, are a line each.
5. code-V1: the line names the command with the Python that was asked.
6. code-3: the check of the libraries in another Python goes.
7. code-9: the pattern for a plugin's name stands once.
8. pony-1: PATH is searched only for a program npm has put aside.
9. pony-6: the setting no code reads leaves the example and the site.
10. pony-7: the cases for a tool that has left go.
11. From the review of pull request 617: `update.md` says to take the option for one urgent version out again afterwards, since that tool waits for nothing as long as it is there. The three lines in `tests/test_toolchain.py` that repeat a case of the loop below them go.

## Size
11 small commits.
