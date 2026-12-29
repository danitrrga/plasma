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
        "plasma/stack_io.py",
        "plasma/launch.py",
        "plasma/mcp.py",
        "scripts/sync/memory_doctor.py",
        "scripts/sync/test_memory_doctor.py",
        "tests/test_stack_io.py",
        "tests/test_switch.py",
        "tests/test_launch.py",
        "tests/test_mcp_programs.py"
      ],
      "depends_on": [],
      "tests": [
        {
          "run": "python3 scripts/sync/test_memory_doctor.py",
          "measures": "what the memory check says about a config.toml it cannot read",
          "red": "on the branch: config.toml that does not parse: exit 0, PASS codex-trust"
        }
      ],
      "size": "normal",
      "ui": false,
      "tags": [
        "area:secrets"
      ]
    }
  ],
  "not_built": [
    {
      "what": "the shortening of these files",
      "why": "the owner's decision of 2026-12-29: it is kept in an issue"
    }
  ],
  "later": [],
  "security_review": true
}
---

## Goal
A command about servers, sessions or the memory says what is so.

## Approach
The ids are those of the two files named in `context.md`: `code-2` is the second finding of the code seat (`C2` there), `pony-2` of the ponytail seat (`P2`), `code-V1` one the check added. Read the verdict of each first: it corrects the finding's fix. One commit for each line, with its test in the same commit. A finding whose repair turns out larger than its verdict says is left out and named in the report. While building, run only the suites of the files you touch; the checks of the pull request run the rest.

**Built already, by a worker that was cut off; its commits are on this branch, so leave them as they are:** code-1, code-8, code-3, code-5, pony-6, code-2 and code-4.

The last commit on the branch is the test for the first line below. It fails until the repair is there.

Everything that holds backticks, nested quotes or `$( )` goes into a script file in your scratch folder, and never inline into `python -c` or `bash -c`.

Still to do:

1. code-13: a `config.toml` of Codex that cannot be read is a FAIL that names the file.
2. code-V1: a declared entry of a wrong shape is a line that names the file, not a traceback.
3. code-14 and pony-5, words only: the docstring no longer names a check that does not exist, and the failure line no longer names a script that is not there. The sentence in `docs/agent-guide.md` goes with part 33.

## Size
3 small commits.
