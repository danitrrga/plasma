---
{
  "size": {"tag": "small", "parts": 1, "agents": 1},
  "criteria": [
    {"id": "C1", "text": "git's output is read as UTF-8 on every system", "measure": "a toy repository in a folder named with accents, without PYTHONUTF8: the ignore line lands in its own .git/info/exclude; on the base an AttributeError or a new folder with a garbled name"},
    {"id": "C2", "text": "One added line changes one line", "measure": "a .gitignore and an info/exclude with CRLF, compared byte for byte after a sync; with LF the bytes are those of the base"},
    {"id": "C3", "text": "An uninstall goes on after a file it cannot write", "measure": "a case with one refused file between two others: both others are done, one ! line, exit 1; on the base a traceback"},
    {"id": "C4", "text": "The dry-run on this machine is byte-identical", "measure": "cmp of plasma sync --all before and after"}
  ],
  "tasks": [
    {
      "id": "T1",
      "part": 1,
      "type": "bug",
      "wave": 1,
      "files": ["plasma/lib.py", "plasma/cli.py", "plasma/uninstall.py", "bin/plasma", "tests/test_lib.py", "tests/test_uninstall.py", "tests/test_doctor.py", "tests/test_accents_and_line_ends.py"],
      "depends_on": [],
      "tests": [
        {"run": "python3 tests/test_accents_and_line_ends.py", "measures": "where the ignore line of a project with accents lands, and which bytes of an ignore file change", "red": "on the base, on Windows: AttributeError: 'NoneType' object has no attribute 'rstrip', and every line of the CRLF file changed"}
      ],
      "size": "normal",
      "ui": false,
      "tags": ["area:keystone"]
    }
  ],
  "not_built": [],
  "later": [],
  "security_review": false
}
---

## Goal
Plasma works in a folder with any name, and adds a line without touching the others.

## Approach
One commit for each line, its test first.

1. code-1: `_git_out` in `plasma/lib.py` and the `ls-files` call of `long_paths_row` in `plasma/cli.py` read git's output with `encoding="utf-8", errors="surrogateescape"`. Look at every other call of git in `plasma/` that reads a path as text and treat it the same, in the same commit.
2. pony-11: `exclude_site` asks git once for its two facts, in the same function.
3. code-2: `_read_gitignore` goes; `lib.read_text` has the same answers and leaves line ends alone. `ensure_ignored` and `_exclude_entry` build the new text with `gitblock.append`, which takes the file's own line end.
4. verify-1: what a generator prints into a pipe never stops it: `errors="backslashreplace"` for stdout and stderr, in one place at the start of `bin/plasma` and of the generators, if one place serves them all. A path that has no letter in the pipe's encoding shows the escape instead.
5. code-3: the body of the loop in `Run.commit` of `plasma/uninstall.py` catches `OSError` once for every kind of write; the one `try` in the tree branch goes.
6. code-5: `cmd_doctor` adds a row's fix only to a WARN or a FAIL.
7. pony-8 and code-7: `write_text` and `write_json` lose the options nobody passes (`fsync`, `check`, `ensure_ascii`), and `lib.common_skills_for` goes for `skills._common_names`, with the cases that tested only them.

## Size
Seven small commits. Fewer lines after than before.
