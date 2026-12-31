---
{"verdict": "objections", "security_review": true, "round": 1}
---
## Verdict
objections: the plan builds what the owner asked and keeps his decisions. Four things need a line before work starts: the list of files the factory never touches is shorter than the gate's own list, the real GitHub is used for the first time after the merge, the close of a pull request that holds three parts is not described, and one public page will say the opposite of the new rule about labels.

## Findings
- warning the factory's list of forbidden files misses files that the gate protects / evidence: 07.2 T4 reads `area:gate` from `apex tags list --json`. That command prints only the project's own catalogue. The gate also adds the `area:gate` paths of Apex's default catalogue, "whatever the repository's own catalogue says" (`lib/apex/core/tags.py`, `path_tags`): `**/.github/**`, `**/.claude/apex.json`, `**/.claude/plasma-project.json`. Tried on Plasma's 886 files: 6 are `area:gate` for the gate and not in the printed list, for example `tests/fixtures/toy-gate/.github/workflows/review-gate.yml` and `repo-kit/files/common/.github/ISSUE_TEMPLATE/ticket.yml`. In a project that has it, `.claude/plasma-project.json` can hold the checks themselves, and it is missed too. The decision is that the factory "never changes what judges its own work (the checks, the gate, the tags)" / owner: planner / hint: ask Apex which tags a path has, by the same code as the gate, and refuse `area:gate`; add one of the six files as a case of `protected.test.ts`
- warning the first contact with the real GitHub is one of the five real threads / evidence: `loop.test.ts`, `whole.test.ts` and `unattended.test.ts` use a toy GitHub, and so does the live script (07.1 T8: "a folder as its remote and a toy GitHub"), which 07.2 T8 only runs once more. Nothing says that the answers of `fake-gh.ts` come from the real one, while 07.1 T2 says that for the toy Orca. So the time of a label and of an edit, the rights of a commenter, the wait for the checks, the posted record and the closing of issues are first tried after the owner merged a critical pull request. Each fault found there costs him one more merge and one more update / owner: planner / hint: in 07.2 T8, one live run on a private throwaway repository, from the label to the merged pull request and with one question; make the answers of `fake-gh.ts` from what the real one said
- warning the close of Apex's pull request is not described / evidence: plan.md says how the runs start from Apex's worktree, and nothing about `apex wave close`. That pull request holds parts 1, 2 and 4. Tried with the function the close uses (`integrate.whole_plan`): with the phase folder the reviewer is asked all 22 criteria, those of Plasma's part and of the five threads included, which cannot be true yet; with the folder of part 4 it is asked only that part's 5, and nobody checks parts 1 and 2 at the final head. Phase 20 had a paragraph for this ("The closes") / owner: planner / hint: say which folder each of the two closes gets and who checks the other criteria, and name those that wait for the owner's steps: C1, C2, C3 and C5 of the phase, C3 and C5 of 07.4, C3 of 07.3
- warning a public page keeps the old rule about labels / evidence: `apps/webpage/src/content/docs/apex/how-agents-build-it.md` line 66, in Apex's repository, says that the session "sets no labels" on an issue. 07.2 T2 changes that rule in the skill, the playbooks and `AGENTS.md`, and the page is in no task's files / owner: planner / hint: add the page to 07.2 T2
- info two decision records will say the opposite until somebody changes them / evidence: ADR 0029 says "An issue has no label" and ADR 0004 that Apex's work ends at the pull request. `context.md` asks for a written exception "in the same change that needs it"; the plan names only `philosophy.md` for the lead, at the close, and the phase closes only after the later part / owner: planner / hint: put both beside `philosophy.md`, and do them when the two pull requests merge
- info "a field that is not in the list is ignored" is not true for a file a team shares / evidence: 07.3 T1 takes `factory` and `factory_ui_bugs` out of `SHARED_FIELDS`. Tried in a temporary folder: a shared file with `factory` is accepted today, and after the change it is refused ("sets factory, which it may not"), which stops that project's sync. No shared file on the owner's PC holds the field / owner: planner / hint: say in the guide that the field must go from a shared file, or pass over the two old names there
- info nobody is named for the change that sets the text check / evidence: plan.md, the owner's steps, 2: he merges "the small change in their own settings repository", and no task and no line says who writes it. Without it `text_check` is empty and Plasma's texts are published unchecked / owner: planner / hint: name the lead, and let `apex factory status` say when no check is set

## Criteria
- C1: can fail (fewer than 5 merged, no group, no question, a commit by hand). It can only be checked after the merge. Threads that ended badly do not fail it, but the script prints how each one ended.
- C2: can fail: steps not started by the daemon are counted, and a restart inside a thread is looked for.
- C3: can fail. An update does stop with exit 1 and prints the line of an open run (read in `plasma/update.py`).
- C4: can fail, but it passes with the short list of the first finding.
- C5: can fail: one "no" of the owner is enough.
- 07.1 C1: can fail: the live script lists the terminals it saw.
- 07.1 C2: can fail: compared with a run that was not cut.
- 07.1 C3: can fail: a named case for each row of the table.
- 07.1 C4: can fail: a job that ran no test fails.
- 07.2 C1: can fail, against a toy GitHub only.
- 07.2 C2: can fail: a comment from the owner's own account must leave the thread waiting.
- 07.2 C3: can fail, with the same gap as C4.
- 07.2 C4: can fail: 0 texts published when the check fails or cannot run.
- 07.2 C5: can fail: three ends of a pull request.
- 07.3 C1: can fail: the lines that change are named.
- 07.3 C2: can fail: the mark ignored makes the test fail.
- 07.3 C3: can fail; the half about `plasma doctor` waits for the merge.
- 07.4 C1: can fail: 71% and 69% used give different answers.
- 07.4 C2: can fail: workers left running are counted.
- 07.4 C3: can fail; the restart of the PC waits for the owner.
- 07.4 C4: can fail: one line with a step running, none between two steps.
- 07.4 C5: can fail; the half with a bot waits for the five threads.

## Checked
- Every file the plan names exists, or a task creates it.
- Node 26 runs a `.ts` file as it is. From Node, `orca.cmd` fails with `EINVAL` and `orca.exe` starts, as the table of 07.1 says.
- Orca has the commands the plan needs: `run-use`, `worker-list`, `request-show`, `deny`. `orca account list --json` gives the 5 hours, the week, the time and the state, as 07.4 T1 says.
- GitHub's issue has `lastEditedAt` and `timelineItems`.
- `AGENTS.md` is 18,996 bytes, and with the local file 23,928, as 07.3 T3 says. The word `needs-choice` is not in it yet.
- Old versions of a plugin: a doubt that an open chat needs more than the one before did not hold. The skill path found in a chat goes through the link that an update moves, not through the folder of a version.
- The four project files that still hold `factory: "off"` are ordinary project files, where an unknown field is ignored, as 07.3 T1 says.
- unproven: whether the chat of a thread's lead is still there after the computer or Orca restarts, so that the owner can answer in it. The plan carries over the sender and the workers, and has no line for a lead that waits for an answer. Got as far as pointing at the lines (07.1, table; 07.2 T6; 07.4 T3). The other way, `factory` put back on the issue, does not need the chat. The owner's restart after part 1 could show it, if one of the two toy threads has a lead that waits.

## Needs from the owner before executing
None.

## Not found wrong
- Intent: what is built is what the owner described, and each line of `## Decisions` is kept or has its place in the later part or in an issue.
- The gaps the plan filled itself (who answers in the chat, a worker's question goes to the lead first, comments only from people with write access) fit the decisions.
- Proportion: no package at run time, no port, no database, no page. The two versions side by side and the cleaning of old ones come from a decision. The size is big and four parts, as in the pre-mortem; `context.md` itself moves the later part after the first version.
- The owner's steps are on part boundaries, and the task before each one is `review: blocking`.
- The eight reasons of the pre-mortem each have an answer in the plan or in `context.md`.
- Security: the review is set to true, because the factory works alone, with the owner's GitHub account, on issues of a public repository.
