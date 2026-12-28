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
        "plasma/stack_io.py",
        "plasma/launch.py",
        "plasma/mcp.py",
        "plasma/system_doc.py",
        "plasma/memory.py",
        "scripts/sync/memory_doctor.py",
        "scripts/sync/sync_system_doc.py",
        "scripts/sync/test_memory_doctor.py",
        "tests/test_stack_io.py",
        "tests/test_switch.py",
        "tests/test_launch.py",
        "tests/test_system_doc.py",
        "docs/agent-guide.md"
      ],
      "depends_on": [],
      "tests": [
        {
          "run": "python3 tests/test_stack_io.py",
          "measures": "what an import does with a registry it cannot read",
          "red": "on the base the registry is overwritten"
        }
      ],
      "size": "normal",
      "ui": false,
      "tags": [
        "area:secrets"
      ]
    }
  ],
  "not_built": [],
  "later": [],
  "security_review": true
}
---

## Goal
The memory checks, the server files and the session files hold each thing once.

## Approach
The ids are those of the two files named in `context.md`: `code-2` is the second finding of the code seat (`C2` there), `code-S2` of the security seat, `pony-2` of the ponytail seat (`P2`), `code-V1` one the check added. Read the verdict of each first: it corrects the finding's fix. One commit for each line. A finding whose repair turns out larger than its verdict says is left out and named in the report.

1. code-1: an import reads the stack's files strictly before it writes one.
2. code-8: a switch keeps two flags that limit a session.
3. code-2, code-4, code-13 and code-V1: four wrong answers of the memory doctor.
4. code-14 and pony-5: a check the documents name and that is not there, and a repair that points to nothing.
5. code-5: a profile session leaves out a server whose program is not on the machine, as a sync does.
6. pony-6: an entry of the registry that is no object is a line and no traceback.
7. code-6: the mode `--hook` goes; the retired row stays.
8. code-7: one helper cuts Plasma's tables out of a Codex file.
9. code-9: the gate for a table that is empty goes.
10. code-10 and pony-14: `ensure_pointer` ends once.
11. code-11: the fallback to the old place of the system document goes.
12. code-12: the arguments of a session are cut at `--` once.
13. code-15 and pony-11: leftovers in the doctor's check of a project and in its test.

## Size
13 small commits.
