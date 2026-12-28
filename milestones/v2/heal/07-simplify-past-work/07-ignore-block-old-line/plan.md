---
{
  "size": {"tag": "small", "parts": 1, "agents": 1},
  "criteria": [
    {"id": "C1", "text": "The old single line is read, folded and reported nowhere", "measure": "git grep -nE '_claimed_line|_without_lines' prints nothing, and plasma/ignoreblock.py names no `folded`"},
    {"id": "C2", "text": "The block of every project stays as it is", "measure": "python3 tests/test_framework_ignore_block.py exits 0 with every case but the two that plant the old line, and the dry-run comparison of CI (scripts/dev/dryrun_cmp.py) says identical"},
    {"id": "C3", "text": "The change is a deletion", "measure": "git diff --shortstat origin/master...HEAD shows at least 40 lines removed and at most 10 added"}
  ],
  "tasks": [
    {
      "id": "T1",
      "part": 1,
      "type": "refactor",
      "wave": 1,
      "files": ["plasma/ignoreblock.py", "tests/test_framework_ignore_block.py"],
      "depends_on": [],
      "tests": [
        {"run": "python3 tests/test_framework_ignore_block.py", "measures": "the block is written, kept, moved to the exclude file of a repository the team owns, and taken out as before", "red": "with the write of the block taken out: the case that expects the block in .gitignore fails"}
      ],
      "size": "small",
      "ui": false,
      "tags": []
    }
  ],
  "not_built": [],
  "later": [
    {"what": "the `folded` parameter of owned.claim_ignore_block", "why": "plasma/owned.py is held by another lane"}
  ],
  "security_review": false
}
---

## Goal
About 45 lines that serve a line nothing writes leave `plasma/ignoreblock.py`.

## Approach
One task. Before the deletion, check again that no writer of a claim uses the part `framework` for a file line: `git grep` for the claim functions in `plasma/` and its adapters.

1. In `ensure()` delete `_claimed_line`, `_without_lines`, `old`, `folded` and the note about the folded line; `body` becomes `text`; the test for the exclude file becomes `if repo_owned and not has`.
2. Correct the module docstring, which describes the fold.
3. In `tests/test_framework_ignore_block.py` delete the two cases that plant the old line (4b and 18.11). No other case changes.

## Size
Two files, one executor.
