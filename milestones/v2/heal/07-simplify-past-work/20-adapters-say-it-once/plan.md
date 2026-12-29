---
{
  "size": {"tag": "small", "parts": 1, "agents": 1},
  "criteria": [
    {"id": "C1", "text": "What Plasma writes and prints stays the same but for the faults named", "measure": "cmp of the dry-run of plasma sync --all, of the rows of plasma doctor and of the rendered Codex rules, before and after; the report names each line that differs"},
    {"id": "C2", "text": "The adapters are about 100 lines shorter", "measure": "git diff --stat"},
    {"id": "C3", "text": "A path no rule can name does not end the sync", "measure": "a toy root with a closing parenthesis, for both adapters: a ! line and no traceback; on the base a ValueError"},
    {"id": "C4", "text": "The old copy beside the Antigravity file stays, private", "measure": "a toy project with an old .bak: there byte for byte after two syncs, mode 600, and the line on its mode comes once"}
  ],
  "tasks": [
    {
      "id": "T1",
      "part": 1,
      "type": "refactor",
      "wave": 1,
      "files": ["plasma/adapters/agy.py", "plasma/adapters/codex.py", "plasma/adapters/base.py", "plasma/skills.py", "tests/test_adapter_agy.py", "tests/test_adapter_codex.py", "tests/test_adapters.py"],
      "depends_on": [],
      "tests": [
        {"run": "python3 tests/test_adapter_agy.py", "measures": "what each step writes, takes out and prints for Antigravity in a toy home", "red": "with one helper dropping a call's mode or its backup"},
        {"run": "python3 tests/test_adapter_codex.py", "measures": "the rendered rules and the merged config for Codex", "red": "on the base, with a closing parenthesis in the root: ValueError"}
      ],
      "size": "normal",
      "ui": false,
      "tags": ["area:core"]
    }
  ],
  "not_built": [
    {"what": "moving the check of the adapters into a test", "why": "a chosen contract; no gain in time"},
    {"what": "refusing a placeholder in the arguments of an Antigravity server", "why": "it takes away something that works on purpose: the owner's question"}
  ],
  "later": [],
  "security_review": false
}
---

## Goal
Each step of an adapter is written once.

## Approach
One commit for each line.

1. code-10: the repeated imports of `lib` and `owned` in `agy.py` go, and `base.py` says what is true about imports.
2. code-7 with pony-4: one `_same_path`, one reader of claims, one word for the state of a file, one function that writes what is left or removes the file, one for reading a file in the uninstall. Each call keeps its mode and its backup.
3. pony-8: `deny_row` asks `_deny_plan` once.
4. code-8: `_resolve_agy_server` without the checks its helper already makes.
5. code-11: `skill_gaps_row` once, beside `skill_trim_gaps` in `plasma/skills.py`.
6. code-12: the branches of `_secret_rule_paths` for shapes that no rule has go, and the parameter `errors` nobody reads.
7. code-3: both adapters ask `hooks._secret_deny_soft`, and its "!" line is printed.
8. code-S7: settled by pull request 615, which sets the mode of an old `.bak`; a row holds it.
9. code-S9: `grep` and `rg` leave the words of the Codex rules.

## Size
Nine small commits.
