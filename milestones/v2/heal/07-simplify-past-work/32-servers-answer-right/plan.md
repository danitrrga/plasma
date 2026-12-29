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
          "run": "python3 tests/test_stack_io.py",
          "measures": "what an import does with a server file it cannot read",
          "red": "on the base the file is overwritten and the exit code is 0"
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

1. code-1: an import reads the two files of the stack strictly before it copies or writes anything; one it cannot read is a refusal that names the file, exit 1.
2. code-8: a switch carries `--tools` and `--restricted` along.
3. code-3: the refusal of a literal secret in `args` or `url` says that `${VAR}` works in `env` and `headers` alone and that the secret has to move there.
4. code-5: a profile session leaves out a server whose program is not on this machine and names it, as a sync does.
5. pony-6: an entry of `mcp-registry.json` that is no object is left out with a `!` line, so the sync goes on and still exits 1.
6. code-2: the memory check derives the name Codex uses for an event instead of looking it up in a table that lacks four of them.
7. code-4: a declared entry is called out of date only when its check ran and passed.
8. code-13: a `config.toml` of Codex that cannot be read is a FAIL that names the file.
9. code-V1: a declared entry of a wrong shape is a line that names the file, not a traceback.
10. code-14 and pony-5, words only: the docstring no longer names a check that does not exist, and the failure line no longer names a script that is not there. The sentence in `docs/agent-guide.md` goes with part 33.

## Size
10 small commits.
