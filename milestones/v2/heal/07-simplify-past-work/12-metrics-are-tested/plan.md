---
{
  "size": {"tag": "small", "parts": 1, "agents": 1},
  "criteria": [
    {"id": "C1", "text": "plasma test runs the node cases of harness-metrics.mjs, and a run with no case or without node is no pass", "measure": "python3 tests/test_harness_metrics.py prints the number of cases run, 30; it is red when harness-metrics.mjs ignores --transcript-key, and says NOT RUN, NOT ARMED with exit 77 when node is missing"},
    {"id": "C2", "text": "The baseline counts AGENTS.md in a project with no Claude file, and the files an @ line names, one level deep", "measure": "a toy project with AGENTS.md alone: its row holds the size of the file; the case is seen failing on the base with 0"},
    {"id": "C3", "text": "A project with a CLAUDE.md gets the figures it has today", "measure": "a second toy project with CLAUDE.md that imports AGENTS.md, the same rows before and after"}
  ],
  "tasks": [
    {
      "id": "T1",
      "part": 1,
      "type": "bug",
      "wave": 1,
      "files": ["scripts/metrics/test-harness-metrics.mjs", "tests/test_harness_metrics.py", "scripts/metrics/harness-baseline.mjs", "scripts/metrics/harness-metrics.mjs"],
      "depends_on": [],
      "tests": [
        {"run": "python3 tests/test_harness_metrics.py", "measures": "the node cases and their count, and the rows of the baseline over two toy projects", "red": "on the base the row of AGENTS.md is 0 in the project with no Claude file"}
      ],
      "size": "small",
      "ui": false,
      "tags": []
    }
  ],
  "not_built": [
    {"what": "the cases of 372 for transcript_key and for the messages of cmd_metrics", "why": "tests/test_owned_mcp.py holds the key, and a wrong message is seen by the person who typed the command"}
  ],
  "later": [],
  "security_review": false
}
---

## Goal
A wrong number in `plasma metrics` turns a check red.

## Approach
One task, two commits: the tests, then the repair.

1. Bring back `scripts/metrics/test-harness-metrics.mjs` as it was before pull request 611: `git show 4379e18b^1:scripts/metrics/test-harness-metrics.mjs`. It passes against the script of today, whose unused import is gone.
2. Write `tests/test_harness_metrics.py`, short. The version of `git show 6490a68e^:tests/test_harness_metrics.py` is the source for two parts of it: the run of the node cases with their count and its control, and the toy world of the baseline. It never reads the real home.
3. Repair `scripts/metrics/harness-baseline.mjs`: walk the repository and its ancestors once. Where one of `CLAUDE.md`, `.claude/CLAUDE.md` or `CLAUDE.local.md` is there, count as today; else count every `AGENTS.md` on the path. Add the size of a file an `@path` line of a counted document names, one level. Print the warning about missing instructions only when neither kind exists.
4. The comment in `scripts/metrics/harness-metrics.mjs` that says the flag exists for the test names `plasma metrics`, which passes it.

Start the branch from the merge of 611.

## Size
One old file back, one short new one, one function repaired.
