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
        "plasma/plugins.py",
        "plasma/skillpins.py",
        "plasma/update.py",
        "plasma/toolchain.py",
        "scripts/maintenance/two_copies.py",
        "scripts/sync/relink_skills.py",
        "scripts/sync/test_relink_skills.py",
        "tests/test_plugins.py",
        "tests/test_skillpins.py",
        "tests/test_update.py",
        "tests/test_two_copies.py",
        "docs/agent-guide.md",
        "plasma/cli.py",
        "tests/test_doctor.py",
        "AGENTS.md"
      ],
      "depends_on": [],
      "tests": [
        {
          "run": "python3 tests/test_skillpins.py",
          "measures": "what an online skill with and without a path writes",
          "red": "on the base: KeyError 'path'"
        }
      ],
      "size": "normal",
      "ui": false,
      "tags": [
        "area:core"
      ]
    }
  ],
  "not_built": [],
  "later": [],
  "security_review": false
}
---

## Goal
Installing, moving and pinning a plugin or an online skill follows one way.

## Approach
The ids are those of the two files named in `context.md`: `code-2` is the second finding of the code seat (`C2` there), `code-S2` of the security seat, `pony-2` of the ponytail seat (`P2`), `code-V1` one the check added. Read the verdict of each first: it corrects the finding's fix. One commit for each line. A finding whose repair turns out larger than its verdict says is left out and named in the report.

1. code-3: an entry gets the empty path as its default in one place.
2. code-4: the row of a missing plugin ends at the command that repairs it.
3. code-7, code-8 and code-11: a rule in the form the agent types, a refusal in place of a wrong word, and frozen projects left out.
4. code-V2: two plugins with a generated file in one project keep both ignored.
5. code-1 and code-2: a pin is written alone, and after the install.
6. pony-1: the check of roles that cannot fail goes, and a malformed file is a line and no traceback.
7. code-9: one function for the names of the plugins and one for the newest commit.
8. code-10: one ending for nothing to link.
9. A name with a newline at its end is no name: the pattern is asked with `fullmatch` in its three places.
10. code-13: imports at the top where their reason is gone.
11. pony-4 and pony-5: one question to mise for each archive, and the plugin is read only when there is something to check.
12. `_default_branch` reads the whole name of the ref and takes `refs/remotes/origin/` off: with a local branch named `origin/master`, git's short name is longer and `origin/master` was written as the default branch into each project's `apex.json`. The same reading in `plasma/cli.py` (the row about the default branch) goes the same way, through one function when that is shorter.
13. The last sentence of "An orchestrator's scope" in `AGENTS.md` becomes: "An issue gets three labels, its kind (`bug`, `enhancement` or `documentation`), its area (`area:*`) and its weight (`sev:*`), and is never deleted."
14. link-left-1 in `main` of `plasma/skillpins.py`, a line or two with one row. What it is stands in `heal07/leftovers-links.md` of the machine's temporary folder.

## Size
14 small commits.
