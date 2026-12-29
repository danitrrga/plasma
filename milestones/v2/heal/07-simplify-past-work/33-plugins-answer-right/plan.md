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
      "text": "Each repaired fault has a case that was red before",
      "measure": "the report quotes the message of each on the base"
    },
    {
      "id": "C2",
      "text": "Everything else stays the same",
      "measure": "cmp of the dry-run of plasma sync --all and plasma skills in a toy home, before and after; the report names each line that differs and the finding that wants it"
    }
  ],
  "tasks": [
    {
      "id": "T1",
      "part": 1,
      "type": "bug",
      "wave": 1,
      "files": [
        "plasma/plugins.py",
        "plasma/skillpins.py",
        "plasma/cli.py",
        "plasma/update.py",
        "tests/test_plugins.py",
        "tests/test_skillpins.py",
        "tests/test_framework_permissions.py",
        "tests/test_framework_sync.py",
        "tests/test_update.py",
        "tests/test_doctor.py",
        "docs/agent-guide.md",
        "AGENTS.md"
      ],
      "depends_on": [],
      "tests": [
        {
          "run": "python3 tests/test_plugins.py",
          "measures": "which path a rule with <PLUGIN:other> names",
          "red": "on the branch: FAIL <PLUGIN:design> in a permission rule is design's machine folder, a link or not"
        }
      ],
      "size": "normal",
      "ui": false,
      "tags": [
        "area:core"
      ]
    }
  ],
  "not_built": [
    {
      "what": "the shortening of these files",
      "why": "the owner's decision of 2026-12-29: it is kept in an issue"
    },
    {
      "what": "two plugins that both have ignored files in one project",
      "why": "only one plugin has any today"
    }
  ],
  "later": [],
  "security_review": true
}
---

## Goal
A command about plugins or online skills says what is so and does its whole job.

## Approach
The ids are those of the two files named in `context.md`: `code-2` is the second finding of the code seat (`C2` there), `pony-2` of the ponytail seat (`P2`), `code-V1` one the check added. Read the verdict of each first: it corrects the finding's fix. One commit for each line, with its test in the same commit. A finding whose repair turns out larger than its verdict says is left out and named in the report. While building, run only the suites of the files you touch; the checks of the pull request run the rest.

**Built already, by a worker that was cut off; its commits are on this branch, so leave them as they are:** code-3, code-4, code-8, code-1 with code-2, and pony-1.

The last commit on the branch is the test for the first line below. It fails until the repair is there.

Everything that holds backticks, nested quotes or `$( )` goes into a script file in your scratch folder, and never inline into `python -c` or `bash -c`.

Still to do:

1. code-7: a rule with `<PLUGIN:other>` names the path the agent types, not the folder behind the link.
2. code-11: a frozen project does not fail the row about ignored files.
3. `_default_branch` reads the whole name of the ref and takes `refs/remotes/origin/` off: with a local branch named `origin/master`, git's short name is longer and `origin/master` was written as the default branch into each project's `apex.json`. The same reading in `plasma/cli.py` (the row about the default branch) goes the same way, through one function when that is shorter.
4. link-left-1 in `main` of `plasma/skillpins.py`, a line or two with one row. What it is stands in `heal07/leftovers-links.md` of the machine's temporary folder.
5. Words only: the last sentence of "An orchestrator's scope" in `AGENTS.md` becomes: "An issue gets three labels, its kind (`bug`, `enhancement` or `documentation`), its area (`area:*`) and its weight (`sev:*`), and is never deleted." The sentence of `docs/agent-guide.md` that says the memory check looks for a session stuck as active goes, since no such check exists.

## Size
5 small commits.
