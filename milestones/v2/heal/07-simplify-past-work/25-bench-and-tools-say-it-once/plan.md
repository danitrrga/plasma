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
      "text": "The shipped tasks keep their verdicts",
      "measure": "python3 scripts/bench/skill_bench.py validate, before and after"
    }
  ],
  "tasks": [
    {
      "id": "T1",
      "part": 1,
      "type": "refactor",
      "wave": 1,
      "files": [
        "scripts/bench/auto_mode.py",
        "scripts/bench/skill_bench.py",
        "scripts/bench/measure_login.py",
        "scripts/dev/live_check.py",
        "scripts/dev/dryrun_cmp.py",
        "plasma/sysutil.py",
        "plasma/new.py",
        "scripts/metrics/harness-baseline.mjs",
        "tests/test_harness_metrics.py",
        "tests/test_posix_calls.py",
        "tests/test_bench_auto_mode.py",
        "benchmarks/skill-bench/README.md"
      ],
      "depends_on": [],
      "tests": [
        {
          "run": "python3 tests/test_bench_auto_mode.py",
          "measures": "which files and which command a bench cell gets, in a toy checkout",
          "red": "with the second name taken from the include line of AGENTS.md: the file is missing in the cell"
        }
      ],
      "size": "normal",
      "ui": false,
      "tags": []
    }
  ],
  "not_built": [
    {
      "what": "deleting the script that guarded one past move of data",
      "why": "one of the parts the owner decides about"
    }
  ],
  "later": [],
  "security_review": false
}
---

## Goal
The benches and the tools for this repository hold each thing once and never pass over nothing.

## Approach
The ids are those of the two files named in `context.md`: `code-2` is the second finding of the code seat (`C2` there), `code-S2` of the security seat, `pony-2` of the ponytail seat (`P2`), `code-V1` one the check added. Read the verdict of each first: it corrects the finding's fix. One commit for each line. A finding whose repair turns out larger than its verdict says is left out and named in the report.

1. code-2: a cell of the flavour `plasma` gets both instruction files.
2. code-4: no task found is a failure.
3. code-7: a leg of the live check looks at the exit code of the program it asks.
4. code-10: a dry-run that fails in both revisions is no pass.
5. code-9 and code-14: one temporary folder for a grading, and an error of a later run is told.
6. code-12: what both benches share stands in the module they share.
7. code-8 and pony-7: one `rmtree`, and no facts about one past day.
8. pony-3: the test of the POSIX lint builds two repositories in place of 46.
9. pony-11, pony-12, pony-14 and pony-15: parameters nobody passes, repeated declarations, the toy world of old revisions, one name for the stop signals.
10. From the review of pull request 616: `tests/test_harness_metrics.py` uses `sandbox.link_dir` in place of its own copy, and the row of an `AGENTS.md` that `.claude/CLAUDE.md` or `CLAUDE.local.md` imports shows its size and not 0.
11. One sentence in `benchmarks/skill-bench/README.md`, beside the one about the token: the measured agent gets every other variable of the shell too, and the network is open, so start a run from a shell without other logins.

## Size
10 small commits.
