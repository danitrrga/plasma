---
{
  "size": {"tag": "big", "parts": 1, "agents": 1},
  "criteria": [
    {"id": "C1", "text": "The old and the new gate say the same about every past pull request and every planted case, and what the old one refuses the new one refuses too.", "measure": "`node src/live/gate-compare.ts` exits 0 with at least 600 merged pull requests compared, at least 257 whose review record the old gate really read, the shared cases, and 10,000 made-up inputs for patterns, names of models and records. It exits 1 with one difference in the state or the text. A difference where the new gate is milder is named first."},
    {"id": "C2", "text": "A gate that breaks says so on the pull request and never lets it pass.", "measure": "`node src/test/run.ts gate` exits 0: with a rule file that cannot be loaded, an answer of GitHub that is cut, and a recipe of the wrong form, the posted state is `error`."},
    {"id": "C3", "text": "A repository that is pinned to the old gate notices nothing.", "measure": "Plasma's own caller keeps its pin through this part, and its next pull request gets its status from the old gate. The rules' form of `.github/tags.json` and of the record did not change: a new record passes the old gate's `record.py`."},
    {"id": "C4", "text": "Every file that the gate loads is critical, and it loads nothing from outside.", "measure": "`node src/test/run.ts gate-files` lists the files that were loaded and asks the catalogue for each: one below critical fails it, and so does an import that is not `node:` or a path beside it. Zero files is red."}
  ],
  "tasks": [
    {
      "id": "T1", "part": 8, "type": "refactor", "wave": 1,
      "files": ["lib/apex/execute/", "lib/apex/routes.py", "tests/", "docs/agent-guide.md"],
      "depends_on": [],
      "tests": [{"run": "python3 tests/test_cli.py", "measures": "that every command still starts after the Python loop is gone", "red": "with a module that a command still imports deleted: `apex tags check: ModuleNotFoundError`"}],
      "size": "normal", "ui": false, "review": "blocking"
    },
    {
      "id": "T2", "part": 8, "type": "refactor", "wave": 2,
      "files": ["src/test/tables/globs.json", "src/test/tables/trusted.json", "src/test/tables/tags.json", "src/test/tables/record.json", "src/test/tables/gate.json"],
      "depends_on": ["T1"],
      "tests": [{"run": "python3 tests/test_review_gate.py", "measures": "the cases of today as data, green on the Python gate, with one planted break for each table", "red": "with the last path's severity kept in place of the highest: `docs + engine: got low, want high`"}],
      "size": "normal", "ui": false
    },
    {
      "id": "T3", "part": 8, "type": "refactor", "wave": 3,
      "files": ["src/core/globs.ts", "src/core/trusted.ts", "src/core/tags.ts", "src/core/record.ts", "src/test/rules.test.ts"],
      "depends_on": ["T2"],
      "tests": [{"run": "node src/test/run.ts rules", "measures": "the same tables on the new rules", "red": "with a label looked up as a plain key: `label constructor = a tag, want none`; with a version of 1.0 let through: `record accepted, want refused`"}],
      "size": "big", "ui": false
    },
    {
      "id": "T4", "part": 8, "type": "refactor", "wave": 4,
      "files": ["src/gate/main.ts", "src/gate/judge.ts", "src/test/gate.test.ts", "src/test/gate-files.test.ts", "src/live/gate-compare.ts"],
      "depends_on": ["T3"],
      "tests": [{"run": "node src/test/run.ts gate", "measures": "one status for one pull request, from recorded answers, the broken ones included", "red": "with the rules loaded before anything else: `a broken rule file: nothing posted, want error`; with a recipe that is a list read as empty: `state = success, want error`"}],
      "size": "big", "ui": false
    },
    {
      "id": "T5", "part": 8, "type": "refactor", "wave": 5,
      "files": [".github/workflows/review-gate.yml", ".github/tags.json", "src/commands/tags.ts", "src/main.ts", "lib/apex/routes.py", "src/test/tags-commands.test.ts", "docs/agent-guide.md"],
      "depends_on": ["T4"],
      "tests": [{"run": "node src/test/run.ts tags-commands", "measures": "`tags list`, `check`, `judge`, `record`, `label`, `sync` and `arm` on both sides", "red": "with the project's own list alone read: `tags judge: no area:gate, want area:gate`. It is green on Python first"}],
      "size": "normal", "ui": false, "review": "blocking"
    },
    {
      "id": "T6", "part": 8, "type": "refactor", "wave": 6,
      "files": [".github/workflows/review-gate.yml", "src/test/workflows.test.ts"],
      "depends_on": ["T5"],
      "tests": [{"run": "node src/test/run.ts workflows", "measures": "that Apex's own run starts the new gate, a called run the old one, and that only one of them may post", "red": "with the shadow job allowed to post: `jobs that may write a status = 2, want 1`"}],
      "size": "small", "ui": false, "review": "blocking"
    }
  ],
  "not_built": [
    {"what": "A new field in the record or in the catalogue", "why": "A repository with an old pin refuses a field it does not know."},
    {"what": "Changing the gate's rules on the way", "why": "Then nobody could tell a mistake from a decision. What should change becomes an issue."},
    {"what": "Setting up a fixed Node in the workflow", "why": "The runners have one that is new enough. A runner that moves to an unfit version would bring it."}
  ],
  "later": [
    {"what": "The callers move to the new gate", "why": "It is the first step of 07.9, after Apex's own repository has used it for some pull requests."}
  ]
}
---

## Goal
**This is an outline. Its tasks are written in detail at the stop after 07.5, and nothing is started from it before.**

The rules that decide a merge, and the gate that asks them, become TypeScript with not one decision changed.

## Approach
Three steps, each a pull request that the owner merges before the next begins. At the stop each step gets a plan of its own, because the owner's merge stands only between two plans.

| Step | Pieces | What it changes for anybody | The way back |
|---|---|---|---|
| 1. The Python loop goes | T1 | nothing, 07.7 was built without it | `plasma plugin add danitrrga/apex@<commit before>` |
| 2. The new gate beside the old one | T2 to T5 | a second job in Apex's own workflow judges too, without the right to post. The local commands `tags` move | take the job out. The old gate decides all the time |
| 3. The switch | T6 | one line: Apex's own repository uses the new gate | put the line back with one pull request. If the new gate posts only `error`, the owner uses the bypass that exists for pull requests |

The loop goes first, since that leaves fewer users of the old rules. The cases of today become tables that both languages read. Then the four rules, the gate with the comparison, the commands and the second job, and last the line. Map `ts-2` has the traps between the languages and the texts that must stay.

The workflow always runs what is on the default branch. So the second job can run only after step 2 is merged. It then judges the next pull requests of Apex, at least ten, before the switch. The old gate judges the switch itself. Callers run another line of the same workflow, which stays Python in this part.

**What proves it**
1. The shared cases, with their planted breaks.
2. All past merged pull requests, given to both gates from saved answers. In them the old marker `<!-- fwx:review-record -->` is changed to today's, or 114 records would be read by neither gate. The answers are kept outside the repository, because some are of private pull requests. Nothing is sent to GitHub. A status of the past is no reference, since the rules have changed since then: only the two gates of today are compared.
3. Made-up inputs, for what nobody thought of.
4. The second job, on at least ten real pull requests, with no difference.

**What can go wrong**
- *A gate that is milder than before.* It is the one dangerous direction, so the comparison names it apart and it blocks the part.
- *A gate that posts nothing.* The rules are loaded inside the part that catches errors, and posting `error` needs none of them.
- *A pull request with a very large list of files.* Node cuts an answer at 1 MiB unless told otherwise.

T1, T5 and T6 are blocking, because each ends a step that the owner merges. After the last one they look at the first pull request that the new gate judged.

## Size
Big, six pieces in three steps. It is small in lines, about 900, and the most careful part of the phase.
