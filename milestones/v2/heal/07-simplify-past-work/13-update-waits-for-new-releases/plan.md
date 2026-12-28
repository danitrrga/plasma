---
{
  "size": {"tag": "small", "parts": 1, "agents": 1},
  "criteria": [
    {"id": "C1", "text": "One key, minimum_release_age_days: missing is 1, 0 is at once, and true, 1.0, \"1\", -1 and null are refused with one line and exit 1 before the engine or a pin moves", "measure": "cases of tests/test_update.py for each value, and one of the whole update that ends before its first move"},
    {"id": "C2", "text": "A tool whose newest version is too young stays or moves to the newest one that is old enough, as mise answers, and its row names the held version, its release day and the day it may come", "measure": "cases with a fake mise that answers by age and gives release dates; the row is a skip"},
    {"id": "C3", "text": "A pip library and an online skill whose newest version is too young stay, with the same words in the row", "measure": "cases with an upload time and with archive file times on both sides of the limit, one second apart"},
    {"id": "C4", "text": "A held version stops nothing", "measure": "a case of the whole update with one held tool, one tool that moves, one held skill: the second moves, the steps after it run, exit 0"},
    {"id": "C5", "text": "With a number above 0 no row calls a pin newer than upstream's latest when upstream has that version", "measure": "a pin at the newest version, set today: the row says up to date"}
  ],
  "tasks": [
    {
      "id": "T1",
      "part": 1,
      "type": "feature",
      "wave": 1,
      "files": [
        "plasma/update.py",
        "plasma/toolchain.py",
        "tests/test_update.py",
        "tests/test_update_move.py",
        "examples/plasma.json",
        "docs/agent-guide.md",
        "README.md",
        "apps/webpage/src/content/docs/plasma/update.md",
        "apps/webpage/src/content/docs/plasma/stack-settings.md",
        "apps/webpage/src/content/docs/plasma/add-someone-elses-skill.md"
      ],
      "depends_on": [],
      "tests": [
        {"run": "python3 tests/test_update.py", "measures": "the row of each kind of entry by age, and the refusal of a bad number", "red": "on the base a version released today is an update, and the fake mise is asked with the age 0 alone"},
        {"run": "python3 tests/test_update_move.py", "measures": "the whole update with held entries: what moves, which steps run, the exit code", "red": "on the base the young tool moves"}
      ],
      "size": "normal",
      "ui": false,
      "tags": []
    }
  ],
  "not_built": [
    {"what": "a waiting time for plugins", "why": "a further request for each and a rule for Apex; the docs say that plugins do not wait"},
    {"what": "the newest version of a pip library or a skill that is old enough, when the newest is not", "why": "a commit has no order Plasma can compare, so a pin could move back"},
    {"what": "an option of ours for one urgent tool", "why": "mise's own option for a tool does it"}
  ],
  "later": [
    {"what": "the help line of plasma update in plasma/cli.py", "why": "held by another lane"}
  ],
  "security_review": true
}
---

## Goal
A person says once how many days a new version has to be out, and `plasma update` keeps to it and says what it holds.

## Approach
One task. The facts and the traps are in `../research/context-release-age.md`; its section "The smallest design" is the plan for the code.

1. Read the number in one small function of `plasma/update.py` that returns the days or the reason it is refused. `cmd` asks it first, before the engine moves. `plasma toolchain` and the doctor's `toolchain` row name a bad number too, through `toolchain.check()`, if that is one line.
2. `resolve_tool`: ask `mise latest` at `0` as today. Nothing newer than the pin: as today. Something newer and a number above 0: ask again with `"%dd" % days` (a bare number is an error for mise). Newer than the pin: move there. Else a skip row. When the newest is held, `mise ls-remote NAME --json` at `0` gives its date; the name of the newest version always comes from `mise latest`, because the last line of that list can be an alpha. No date: the row says that it is not known, and it is still held.
3. `resolve_pip`: the newest release's `upload_time_iso_8601`, from the answer already downloaded. `resolve_archive`: the time in the archive already downloaded.
4. One helper makes the words of a held row for all three, for example `held at 0.48.0: 0.49.0 was released 2026-12-28, may come 2026-12-29`. A held row is a skip, so the exit code and the other entries are untouched. Count in UTC and compare times, not days: "1" is 24 hours, as in mise.
5. `toolchain.install` passes the same number to `mise install`, so that 0 is 0 for a tool's dependencies too, if it stays one line.
6. The work stays in functions with clear input and output (the days, the time now and the entry in, a row out), and the command only prints them. The time now is an argument, so a test never waits.
7. The docs, in the plain style of their neighbours: the key in `examples/plasma.json` with its line in `_doc` and in `stack-settings.md`; in `update.md` what waits and what does not (plugins, Plasma and Apex; a version without a date; a mise older than 2026.4.22), that a repository with a commit every day stays put, and mise's own way for one urgent tool: `"options": {"minimum_release_age": "0s"}` on its entry in `config/toolchain.json`. Try that option through Plasma in a toy world before the docs say it. In `README.md` and `docs/agent-guide.md` change only the sentences that become wrong: another lane edits both files.

`tests/test_update.py` does not run on Windows: CI on Linux runs it. `tests/test_update_move.py` does.

## Size
One module, its tests and the sentences about it.
