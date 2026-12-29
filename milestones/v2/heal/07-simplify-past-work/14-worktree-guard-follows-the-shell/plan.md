---
{
  "size": {"tag": "small", "parts": 1, "agents": 1},
  "criteria": [
    {"id": "C1", "text": "The guard reads quotes, comments, here-strings and heredocs as the shell does, in one scan from left to right", "measure": "rows of hooks/test_worktree_guard.py for code-2 and code-V3, refused and allowed"},
    {"id": "C2", "text": "A cd counts exactly where the shell lets it count", "measure": "rows for code-3, code-5 and code-S9, refused and allowed"},
    {"id": "C3", "text": "Options and folder names are read whole", "measure": "rows for code-6, and one case with a non-ASCII folder name for code-V4"},
    {"id": "C4", "text": "Every new row that wants another answer was seen the other way round on the base", "measure": "the report, not the commit, quotes the answer of the guard for each, on the base and at the head"},
    {"id": "C5", "text": "The hook is not longer than before by more than 20 lines, and its start is not slower", "measure": "git diff --stat; python -X importtime names no tempfile for a call that does not need it"}
  ],
  "tasks": [
    {
      "id": "T1",
      "part": 1,
      "type": "bug",
      "wave": 1,
      "files": ["hooks/worktree_guard.py", "hooks/test_worktree_guard.py"],
      "depends_on": [],
      "tests": [
        {"run": "python3 hooks/test_worktree_guard.py", "measures": "for each command, whether the guard refuses it and why", "red": "on the base the new rows answer the other way round"}
      ],
      "size": "normal",
      "ui": false,
      "tags": ["area:hooks"]
    }
  ],
  "not_built": [
    {"what": "one shell reader for the worktree guard and the consent window", "why": "architecture: a proposal for the owner"},
    {"what": "following env -C, sudo -D, patch, sort -o and awk redirects", "why": "known limits, named in the docstring"}
  ],
  "later": [],
  "security_review": true
}
---

## Goal
An agent in a worktree is stopped when it writes outside by mistake, and only then.

## Approach
The ids are those of the two private files named in `context.md`: `code-2` stands for `C2` there, `code-S9` for `S9`, `code-V3` for `V3`, `pony-7` for `P7`. Read the verdict of each first: it corrects the finding's fix. One commit for each line, its rows first.

1. code-V3 and code-2: one scan for quotes, comments, here-strings, shifts and heredoc delimiters, taken from `read_shell` in `hooks/consent_guard.py` as far as it fits. When no closing line of a heredoc is found, the text stays. A `#` inside a regex group or `[[ ]]` starts no comment.
2. code-3 with code-S3, and code-5: `walk()` keeps the folder and the variables of each open subshell on a stack and puts them back at its end, and calls itself for nested shells and substitutions. The loops that did this apart go. The path through `xargs` stays.
3. code-S9. `cd -` stays no move.
4. code-6.
5. code-V4: the payload is read as bytes and decoded as UTF-8, as `hooks/guard_tool_use.py` does.
6. code-7 with pony-7, code-11 with pony-10, pony-8: `command_words` becomes part of `strip_prefix`, the loop over one item and the second pattern for an assignment go, `tempfile` is imported where it is used.
7. code-9: the one anchor of the mutant table that no longer matches is corrected. The table stays.
8. The docstring names the known limits as they are after the change.

A payload is data on the guard's stdin or an argument of its function. No command in a row is ever run.

## Size
One hook and its table, eight small commits.
