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
      "text": "A key that is no longer declared leaves the file, and one changed by hand stays",
      "measure": "a toy home: declare model and env X, sync, remove both, sync; then the same with a value changed by hand. On the base both keys stay in the first case"
    },
    {
      "id": "C2",
      "text": "A typing mistake deletes nothing",
      "measure": "user_settings as a list, and env as a list: the file keeps its bytes, the claims stay, one ! line"
    },
    {
      "id": "C3",
      "text": "Nobody else notices, and a project file with a wrong shape is one line",
      "measure": "cmp of the dry-run of plasma sync --all; the one line that names a script less is quoted"
    }
  ],
  "tasks": [
    {
      "id": "T1",
      "part": 1,
      "type": "bug",
      "wave": 1,
      "files": [
        "plasma/hooks.py",
        "plasma/uninstall.py",
        "plasma/lib.py",
        "plasma/adapters/agy.py",
        "tests/test_lib.py",
        "tests/test_secret_deny.py",
        "tests/test_adapter_agy.py",
        "tests/test_owned_user_settings.py",
        "tests/test_hook_identity.py",
        "tests/test_adapter_claude.py",
        "hooks/sensitive_files.py",
        "tests/test_sensitive_files.py",
        "plasma/cli.py",
        "tests/test_one_read_per_run.py"
      ],
      "depends_on": [],
      "tests": [
        {
          "run": "python3 tests/test_owned_user_settings.py",
          "measures": "which keys of a toy ~/.claude/settings.json go when they are no longer declared",
          "red": "on the base: model and env X are still there after they were removed from user_settings"
        }
      ],
      "size": "normal",
      "ui": false,
      "tags": [
        "area:hooks"
      ]
    }
  ],
  "not_built": [
    {
      "what": "taking out the old spellings of rows (_PRE_P, _RETIRED_ROWS)",
      "why": "it needs to be known that every computer has synced since: the owner's question"
    }
  ],
  "later": [],
  "security_review": true
}
---

## Goal
What a person takes out of `user_settings` goes out of the file.

## Approach
One commit for each line, the first with its test before it.

1. code-4: the existing pruning also takes stale claims at a plain key and at `env` and a key, with `owned.stale` and `owned.removable`. Only claims without a `part` count: a claim of another part of the file is not this function's. An `env` that is left empty goes, as an emptied deny list does. With `user_settings` or its `env` in a wrong shape the old claims of that level are recorded again, so the next good sync still knows them.
2. code-9: `ROW_INTEGRATION` is read as a name or None; `_integrations`, `claim_integrations` and the branch for a shared row in `plasma/uninstall.py` go. The comment above the table and the tests that call the two functions follow; `plasma uninstall --integration consent` still takes the row's claim, also in its Windows form.
3. code-13: the clean-up of an emptied deny list in `prune_deny`, which cannot run, goes.
4. pony-9: the script only the first author had leaves `HOOK_WARDS`.
5. A project file whose `hooks` hold something else than lists of groups, or whose `permissions` hold something else than lists of strings, is refused by `lib.project_error` with the name of the field. Today it passes, and the sync ends in a traceback or reads a rule letter by letter. Seen by calling the function with `{"hooks": {"PreToolUse": "x"}}` and `{"permissions": {"allow": "Bash(ls)"}}`.
6. `_secret_deny_soft` drops only the paths that have no rule form: root, stack and machine go one by one through `sysutil.rule_path`, so a `)` in the path of the stack no longer takes the rules of the two others along, and the "!" line names only what is left out.
7. In `plasma/adapters/agy.py` the unused import in `uninstall` and the wrapper `secret_deny_gaps` go; its tests read `_deny_plan`.
8. code-PS1 and code-PS2, one line each in `hooks/sensitive_files.py`, each with one row refused and one that runs. What they are stands in `heal07/leftovers-shell-readers.md` of the machine's temporary folder. The pull requests 625 and 629, which this waited for, are merged.
9. From the review of pull request 628: `config/plasma.json` is read before the lock and kept for the whole process, so a sync that waited for another one writes with old settings. In `run_steps` of `plasma/cli.py` it is read again once the lock is held and before `reads()` opens. `plasma/hooks.py` builds its rows and `SECRET_DENY` when it is imported, so when the new reading differs from the old one that module is loaded again (`importlib.reload`), or a hook row the other sync has just written would be dropped. Nothing is loaded again when nothing changed. One case changes the file while the run waits, a key and a hook row, and finds both in the toy home; without the new reading it finds the old ones.
10. link-left-3, which only takes lines away. What it is stands in `heal07/leftovers-links.md` of the machine's temporary folder.

## Size
Nine small commits.
