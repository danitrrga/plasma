---
{
  "size": {"tag": "small", "parts": 1, "agents": 1},
  "criteria": [
    {"id": "C1", "text": "The command guard has the rows of code-S2 and code-V1", "measure": "hooks/test_guard_tool_use.py, with the neighbours their verdicts name"},
    {"id": "C2", "text": "The hook for sensitive files has the rows of code-2, code-5, code-6, code-S3, code-S8 and code-V2", "measure": "tests/test_sensitive_files.py, with the neighbours their verdicts name"},
    {"id": "C3", "text": "Every row that changes was seen the other way round on the base", "measure": "the report, not the commit, quotes the exit code of each on the base and at the head"},
    {"id": "C4", "text": "The guard's start loads neither tempfile nor importlib.util when a call does not need them", "measure": "python -X importtime for a Bash call that names no path, before and after"}
  ],
  "tasks": [
    {
      "id": "T1",
      "part": 1,
      "type": "bug",
      "wave": 1,
      "files": ["hooks/sensitive_files.py", "hooks/guard_tool_use.py", "tests/test_sensitive_files.py", "hooks/test_guard_tool_use.py", "README.md"],
      "depends_on": [],
      "tests": [
        {"run": "python3 tests/test_sensitive_files.py", "measures": "for each payload, whether the hook refuses it", "red": "on the base the new rows answer the other way round"},
        {"run": "python3 hooks/test_guard_tool_use.py", "measures": "for each payload, whether the guard refuses it and with which rule", "red": "on the base the new rows answer the other way round"}
      ],
      "size": "normal",
      "ui": false,
      "tags": ["area:hooks"]
    }
  ],
  "not_built": [
    {"what": "reading a language, or following names through loops", "why": "the hooks steer and are not the boundary"}
  ],
  "later": [],
  "security_review": true
}
---

## Goal
Both hooks read an everyday command as the shell does.

## Approach
The ids are those of the two private files named in `context.md`: `code-2` stands for `C2` there, `code-S2` for `S2`, `code-V1` for `V1`, `pony-2` for `P2`. Read the verdict of each first: it corrects the finding's fix and lists the neighbours. One commit for each line, its rows first.

1. code-S2 with code-V1.
2. code-2.
3. code-6.
4. code-5, as its verdict narrows it.
5. code-S3, as its verdict narrows it.
6. code-S8. The rule K5 of the guard stays.
7. code-S10: a row and a sentence, no code.
8. code-V2.
9. pony-2: what the guard imports at its start moves to where it is used, and the answer is kept for the call.

A payload is data on the hook's stdin. No command in a row is ever run.

## Size
Two hooks and their tables, nine small commits.
