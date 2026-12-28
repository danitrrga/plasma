---
{
  "size": {"tag": "small", "parts": 1, "agents": 1},
  "criteria": [
    {"id": "C1", "text": "The caller names c549556f6d2c5d4a7dd0be286bbc308bf3260caa in uses: and in engine_sha, and no other line of it changes", "measure": "git diff --stat origin/master...HEAD shows two files, 3 lines added and 3 removed; python tests/test_pr_guard.py exits 0"},
    {"id": "C2", "text": "The gate of the new commit answers as the present one on open pull requests", "measure": "gate/review_gate.py of both commits run read-only on the same open pull requests print the same status line"}
  ],
  "tasks": [
    {
      "id": "T1",
      "part": 1,
      "type": "refactor",
      "wave": 1,
      "files": [".github/workflows/review-gate.yml", "tests/test_pr_guard.py"],
      "depends_on": [],
      "tests": [
        {"run": "python3 tests/test_pr_guard.py", "measures": "the caller is the text plasma guard writes, at the proven pin in both places", "red": "with the pin moved in the test alone: plasma's own review-gate.yml does not call the gate at the proven pin c549556f"}
      ],
      "size": "small",
      "ui": false,
      "tags": ["area:gate"]
    }
  ],
  "not_built": [],
  "later": [],
  "security_review": true
}
---

## Goal
A review by Gemini 4 Carbon counts at the review gate of this repository, as one by Gemini 4 Neon does.

## Approach
Move the pin in the two places of the caller, and the proven pin of the test, in one commit.

## Size
Three lines in two files.
