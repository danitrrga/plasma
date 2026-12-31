---
{
  "size": {"tag": "big", "parts": 1, "agents": 3},
  "criteria": [
    {"id": "C1", "text": "Every planted fault that was caught before is still caught, by a test that says what went wrong.", "measure": "`node src/faults/run.ts` exits 0 against `src/faults/baseline.json`. It tries at least 35 faults. One that was caught and is not any more fails it."},
    {"id": "C2", "text": "The tests are fewer lines and take less time than at the start of the phase.", "measure": "The same command compares both numbers with those of 07.1 and prints them. Not lower fails it. The aims, which do not fail it: the quick checks under 5 seconds and the whole suite about a minute on the owner's PC."},
    {"id": "C3", "text": "No test waits for a clock but those for signals and locks, and no test checks what a type or the source check already forbids.", "measure": "`node src/test/run.ts source` exits 0: it finds each wait on real time in the tests and compares it with a short list of names, each with its reason. The reviewer reads ten tests picked by chance and names one that a type could replace. One found fails this."}
  ],
  "tasks": [
    {
      "id": "T1", "part": 10, "type": "refactor", "wave": 1,
      "files": ["src/faults/who-catches.ts", "src/faults/who-catches.json"],
      "depends_on": [],
      "tests": [{"run": "node src/test/run.ts faults", "measures": "the table of which test catches which fault, on a toy project", "red": "with only the first catch written down: `tests that catch fault 2 = 1, want 2`"}],
      "size": "normal", "ui": false
    },
    {
      "id": "T2", "part": 10, "type": "refactor", "wave": 2,
      "files": ["src/test/commands/", "src/test/core.test.ts", "src/test/plan.test.ts", "src/test/docs.test.ts"],
      "depends_on": ["T1"],
      "tests": [{"run": "node src/faults/run.ts --group damage", "measures": "that the faults about files and git are still caught with the tests that are left", "red": "with the only test of a cut write deleted: `damage-1 was caught, is not caught now`"}],
      "size": "big", "ui": false
    },
    {
      "id": "T3", "part": 10, "type": "refactor", "wave": 2,
      "files": ["src/test/loop.test.ts", "src/test/workers.test.ts", "src/test/orca.test.ts", "src/test/phase.test.ts", "src/test/unattended.test.ts", "src/test/toys/"],
      "depends_on": ["T1"],
      "tests": [{"run": "node src/faults/run.ts --group lost-work", "measures": "that the faults about lost work are still caught with the tests that are left", "red": "with the test of the cut run deleted: `lost-work-3 was caught, is not caught now`"}],
      "size": "big", "ui": false
    },
    {
      "id": "T4", "part": 10, "type": "refactor", "wave": 2,
      "files": ["src/test/rules.test.ts", "src/test/gate.test.ts", "src/test/tables/", "src/test/review.test.ts", "src/test/pr.test.ts"],
      "depends_on": ["T1"],
      "tests": [{"run": "node src/faults/run.ts --group merge", "measures": "that the faults about a wrong merge are still caught with the tests that are left", "red": "with the row of a milder severity deleted: `merge-2 was caught, is not caught now`"}],
      "size": "normal", "ui": false
    },
    {
      "id": "T5", "part": 10, "type": "refactor", "wave": 3,
      "files": ["src/test/source.test.ts", "src/test/run.ts", ".github/workflows/checks.yml", "src/faults/baseline.json", "docs/agent-guide.md"],
      "depends_on": ["T2", "T3", "T4"],
      "tests": [{"run": "node src/test/run.ts source", "measures": "the rules that now stand in the source check in place of tests: waits on a clock, starts of programs, writes to git", "red": "with a planted wait of a second in a test: `found nothing, want src/test/x.test.ts:1`"}],
      "size": "normal", "ui": false
    }
  ],
  "not_built": [
    {"what": "A number of tests or lines that must go", "why": "That half can go is the owner's estimate and not a target. What decides is whether a test catches a fault that nothing else catches."},
    {"what": "A measure of how many lines are covered", "why": "It would reward tests that run code and prove nothing. The planted faults say what is protected."},
    {"what": "Plasma's tests", "why": "They come with Plasma's own move."}
  ],
  "later": []
}
---

## Goal
**This is an outline. Its tasks are written in detail at the stop after 07.5, and nothing is started from it before.**

The tests that are left are worth their time: each one shows a real failure or holds a contract. What a type or a check of the source can prove is proven there. The protection stays as it was.

## Approach
First a table that says for every test which planted faults it catches (T1). Then three areas side by side: files and git, the runs, the merge. Last the source check, the checks on GitHub, and the final numbers.

**How a test is judged**, one after the other:
1. Does it catch a planted fault that nothing else catches? It stays.
2. Does it hold a contract that another program or person reads (an exit code, a file, a text that Plasma looks for)? It stays, as one row of a table.
3. Can a type, or the source check, forbid the mistake? Then that does it, and the test goes.
4. Does it hold the wording of a text, the way the code is built today, or a case of a language that is gone? It goes.
5. Is it still not clear? The agent plants the fault that the test is for. A test for which nobody can name a fault goes.

Tests against lost work, a wrong merge or damage to files go only when another one catches the same fault. The change says which.

**Who works on it.** The brief of each agent asks for the eye of a senior engineer with 30 years of experience. Each Claude agent that reviews code here uses ponytail. Gemini has none, so its brief carries the same questions: does this need to be here, does something in the system already do it, is there a shorter form.

**What proves it.** The same faults, planted before and after. The numbers of lines and minutes beside those of 07.1.

**What can go wrong**
- *The faults become the target.* 40 faults are not all there are. So the second and the fifth question stand beside the first, and the reviewers get the list of deleted tests with the reason for each.
- *A fast suite that sees less.* A test that moved from a real repository to memory is kept in both forms until its fault was caught by the new one.
- *A wait that hides.* A test that is fast only on a quiet machine fails on a full one. The whole suite is run once with four copies side by side.

## Size
Big, five pieces. It is the last of the ten. After it the lead checks the third, fourth and fifth criterion of the phase.
