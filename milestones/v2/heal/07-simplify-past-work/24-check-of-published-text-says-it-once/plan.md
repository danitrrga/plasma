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
      "text": "The check refuses and lets pass what it did",
      "measure": "tests/test_publish.py with only the edits the verdicts name; plasma lint --all"
    },
    {
      "id": "C2",
      "text": "The suites run for every change they read",
      "measure": "a pull request that changes README.md alone starts the engine suite in the plan of checks.yml"
    }
  ],
  "tasks": [
    {
      "id": "T1",
      "part": 1,
      "type": "refactor",
      "wave": 1,
      "files": [
        "plasma/publish.py",
        "plasma/guard.py",
        "plasma/ignoreblock.py",
        "plasma/owned.py",
        "githooks/pre-commit",
        "githooks/pre-push",
        "githooks/commit-msg",
        ".github/scripts/select_suites.py",
        ".github/workflows/checks.yml",
        "scripts/dev/posix_baseline.txt",
        "repo-kit/kit.py",
        "tests/test_publish.py",
        "tests/test_pr_guard.py",
        "tests/test_fresh_install.py",
        "README.md",
        "plasma/cli.py",
        "apps/webpage/src/content/docs/plasma/commands.md"
      ],
      "depends_on": [],
      "tests": [
        {
          "run": "python3 tests/test_publish.py",
          "measures": "what the check refuses and lets pass, in toy repositories",
          "red": "with the private list read from nowhere: no refusal of a word on it"
        }
      ],
      "size": "normal",
      "ui": false,
      "tags": [
        "area:keystone"
      ]
    }
  ],
  "not_built": [],
  "later": [],
  "security_review": true
}
---

## Goal
The check of published text and the guard of pull requests hold each thing once.

## Approach
The ids are those of the two files named in `context.md`: `code-2` is the second finding of the code seat (`C2` there), `code-S2` of the security seat, `pony-2` of the ponytail seat (`P2`), `code-V1` one the check added. Read the verdict of each first: it corrects the finding's fix. One commit for each line. A finding whose repair turns out larger than its verdict says is left out and named in the report.

1. code-3: the private list is read from the stack alone, and a list still in the checkout is refused with a line that says where it goes.
2. code-4: the single line of an earlier plugin name is no longer folded into the ignore block.
3. code-5: the guard's pull request names the pinned commit and no count of files.
4. code-6: the search for a Python that runs stands once for the three hooks.
5. code-7: the half of a test that can no longer run goes.
6. code-9: `plan` uses what `find` has read.
7. pony-1: the script that skips suites for a pull request goes, with its step in the workflow.
8. pony-3: one `git cat-file --batch` for a range.
9. pony-10: comments name files that are there.
10. lint-left-1 to lint-left-5, each a line or two, each with a row. What they are stands in `heal07/leftovers-lint.md` of the machine's temporary folder.

## Size
9 small commits.
