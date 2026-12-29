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
      "text": "The rows of the findings named in the plan are there, refused and allowed",
      "measure": "tests/test_publish.py and tests/test_pr_guard.py; the report, not the commit, quotes the answer of each on the base and at the head"
    },
    {
      "id": "C2",
      "text": "Nothing published today is refused",
      "measure": "plasma lint --all, and plasma lint --range for each open pull request, exit 0"
    },
    {
      "id": "C3",
      "text": "No git call of the check reads the environment of the hook that started it",
      "measure": "a row that runs the check from a hook of a linked worktree"
    }
  ],
  "tasks": [
    {
      "id": "T1",
      "part": 1,
      "type": "bug",
      "wave": 1,
      "files": [
        "plasma/publish.py",
        "plasma/guard.py",
        "githooks/pre-push",
        "githooks/commit-msg",
        "tests/test_publish.py",
        "tests/test_pr_guard.py",
        "plasma/cli.py"
      ],
      "depends_on": [],
      "tests": [
        {
          "run": "python3 tests/test_publish.py",
          "measures": "for each text, name and message, whether the check refuses it and with which rule",
          "red": "on the base the new rows that want a refusal pass"
        }
      ],
      "size": "normal",
      "ui": false,
      "tags": [
        "area:keystone"
      ]
    }
  ],
  "not_built": [
    {
      "what": "a new rule or a new list",
      "why": "the rules are right; the change is what they are run over"
    }
  ],
  "later": [],
  "security_review": true
}
---

## Goal
What is published is what is read.

## Approach
The ids are those of the two private files named in `context.md`: `code-S1` stands for `S1` there, `code-V1` for `V1`, and `code-10` for the tenth finding of the code seat. Read the verdict of each first: it corrects the finding's fix. One commit for each line, its rows first.

1. code-S1, as its verdict narrows it.
2. code-S3.
3. code-10 with code-S4.
4. code-V3.
5. code-S6, and code-S7 with code-11: one way to start git.
6. code-S5: only when it takes a few lines; otherwise say so in the report.
7. `plasma lint --all` on Windows: git lists a tracked file whose name the system cannot open as deleted, and the file leaves the count without a word. Say how many tracked files were left out as deleted, or read them from the index, whichever is shorter.
8. The row `pr guard` of `plasma doctor` takes 20 of its 34 seconds: it asks GitHub about one repository after the other, 65 calls for seven. It asks about four at a time (`ThreadPoolExecutor.map`, the order of the results as before), and no question is left out. Look first whether `guard.Engine` keeps something the threads would share. The report names the time of the row before and after, measured three times each.

Run `plasma lint --all` after each.

## Size
Three engine files, eight small commits.
