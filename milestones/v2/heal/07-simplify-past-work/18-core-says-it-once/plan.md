---
{
  "size": {"tag": "small", "parts": 1, "agents": 1},
  "criteria": [
    {"id": "C1", "text": "No output changes", "measure": "cmp of the dry-run of plasma sync --all and plasma skills, and of the rows of plasma doctor, before and after"},
    {"id": "C2", "text": "The engine is about 150 lines shorter", "measure": "git diff --stat"},
    {"id": "C3", "text": "The suites of the four files pass with only the edits the plan names", "measure": "the diff of tests/"}
  ],
  "tasks": [
    {
      "id": "T1",
      "part": 1,
      "type": "refactor",
      "wave": 1,
      "files": ["plasma/skills.py", "plasma/cli.py", "plasma/uninstall.py", "plasma/sync.py", "plasma/profiles.py", "tests/test_skills_resolve_lists.py", "tests/test_uninstall.py", "tests/test_doctor.py", "tests/test_skills_split.py", "tests/test_sync_fixture.py", "tests/test_one_read_per_run.py"],
      "depends_on": [],
      "tests": [
        {"run": "python3 tests/test_owned_settings_local.py", "measures": "what the sync takes out of a project's settings when it no longer declares it, line by line", "red": "with the merged helper deleting the document itself for a key without a table"}
      ],
      "size": "normal",
      "ui": false,
      "tags": ["area:core"]
    }
  ],
  "not_built": [
    {"what": "one helper for the four lazy imports of plasma/cli.py", "why": "an import one can search for becomes a name built at run time"},
    {"what": "splitting settings_document", "why": "it moves lines and saves few; with the next change of that function"}
  ],
  "later": [],
  "security_review": false
}
---

## Goal
Each thing is written once, and a branch nothing reaches is gone.

## Approach
One commit for each line.

1. `plasma sync` opens its run for the lookup of the name and again after the lock is taken, so nothing read before the lock is written after it. The count in `tests/test_one_read_per_run.py` for one project becomes two.
2. code-4: `_prune_row`, `_prune_base_ref` and `_prune_excludes` become one function. For a key without a table it never deletes the document itself.
3. pony-6: `resolve_lists` and its helpers return only the lists. The test for the order of extras stays.
4. code-7: `expand_extras` takes one row and gives one list; the file name stays an argument, for the error text.
5. code-13: the block for `.mcp.json` in `settings_document` moves before the pruning, and the claims are built once.
6. code-14: the five tests in `_mirror` that cannot be false go. The two lists it fills for its caller stay.
7. code-6: `_agents_links` in `plasma/uninstall.py` runs only for `--integration agy` with Codex off, and takes its names from `skills.plasma_agents_links`.
8. code-8: the branch of `cmd_doctor` for a row that is a command goes, with its case.
9. code-10: `init_write` and `init_choices` ask each integration once.
10. code-11 and code-12: `prune_module`, `_within` and the split in `hook_scripts` give way to `lib.load_module`, `sysutil.is_inside` and `skills.shell_words`.
11. pony-15: the six cases for a check that no longer exists go from `tests/test_skills_split.py`; the toolchain cases stay.

## Size
Eleven small commits, about 150 lines less.
