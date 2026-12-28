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
      "text": "Without bubblewrap a run stops with a clear line",
      "measure": "a row with no bwrap on PATH: exit 2 and one line that names the tool and the option; on the base it goes on"
    },
    {
      "id": "C2",
      "text": "The grading command is wrapped as the session's is",
      "measure": "a row that reads the argument list of the grader for a task and for a project task; a row for each finding named in the plan"
    },
    {
      "id": "C3",
      "text": "The shipped tasks keep their verdicts",
      "measure": "python3 scripts/bench/skill_bench.py validate, before and after; a graded run before and after where bubblewrap is there, else NOT RUN"
    },
    {
      "id": "C4",
      "text": "The documentation matches",
      "measure": "the README of the bench and the docstring name the default and the place of the token as the code has them"
    }
  ],
  "tasks": [
    {
      "id": "T1",
      "part": 1,
      "type": "bug",
      "wave": 1,
      "files": [
        "scripts/bench/skill_bench.py",
        "benchmarks/skill-bench/README.md",
        "scripts/bench/auto_mode.py",
        "scripts/bench/measure_login.py",
        "tests/test_skill_bench.py"
      ],
      "depends_on": [],
      "tests": [
        {
          "run": "python3 tests/test_skill_bench.py",
          "measures": "which command the bench would start for the session and for the grading, and what it does without bubblewrap",
          "red": "on the base the run goes on without a sandbox"
        }
      ],
      "size": "normal",
      "ui": false,
      "tags": [
        "area:tools"
      ]
    }
  ],
  "not_built": [
    {
      "what": "a sandbox for macOS or Windows",
      "why": "a new feature"
    }
  ],
  "later": [],
  "security_review": true
}
---

## Goal
A bench runs and grades in the sandbox it names, or not at all.

## Approach
The ids are those of the two private files named in `context.md`: `code-S1` stands for `S1` there, `code-C1` for `C1`, `code-V1` for `V1`. Read the verdict of each first: it corrects the finding's fix. If a file of the list has another name in the repository, take the one the finding names. One commit for each line, its rows first.

1. code-S5: the automatic choice goes, and the README and the docstring say so.
2. code-S1, with what its verdict adds.
3. code-S2.
4. code-S6.
5. code-S7 and code-S8.
6. code-C1.
7. code-V1 and code-V2.

## Size
Three scripts, seven small commits.
