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
      "text": "The rows of the findings named in the plan are there, refused and allowed",
      "measure": "the four suites; the report, not the commit, quotes the answer of each on the base and at the head"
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
      "type": "bug",
      "wave": 1,
      "files": [
        "plasma/new.py",
        "plasma/stack_io.py",
        "plasma/skillpins.py",
        "plasma/memory.py",
        "plasma/adapters/codex.py",
        "plasma/hooks.py",
        "tests/test_new.py",
        "tests/test_stack_io.py",
        "tests/test_skillpins.py",
        "tests/test_memory_hindsight.py"
      ],
      "depends_on": [],
      "tests": [
        {
          "run": "python3 tests/test_skillpins.py",
          "measures": "which files of a skill folder a pinned skill may write and remove",
          "red": "on the base the new rows that want a refusal pass"
        }
      ],
      "size": "normal",
      "ui": false,
      "tags": [
        "area:hooks"
      ]
    }
  ],
  "not_built": [],
  "later": [],
  "security_review": true
}
---

## Goal
A few edges of the commands that write into a project are as strict as the rest.

## Approach
The ids are those of the two files named in `context.md`: `code-2` is the second finding of the code seat (`C2` there), `code-S2` of the security seat, `pony-2` of the ponytail seat (`P2`), `code-V1` one the check added. Read the verdict of each first: it corrects the finding's fix. One commit for each line. A finding whose repair turns out larger than its verdict says is left out and named in the report.

1. setup: code-S1 with code-3.
2. setup: code-S2.
3. memory-mcp: code-S2.
4. memory-mcp: code-S3 and code-S8.
5. memory-mcp: code-S4.
6. plugins: code-S2 with code-V3.
7. plugins: code-V1.

## Size
7 small commits.
