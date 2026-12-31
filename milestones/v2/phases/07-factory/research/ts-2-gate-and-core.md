# TypeScript map 2: the review gate and the core

Paths are of Apex's repository; `P:` marks a path of Plasma's. Apex at `37f874bf`, Plasma at `37e06ebf`.

## In short

- A guarded repository runs the gate at a pinned commit, so changing Apex's default branch does not change it. Its switch is one merge of a re-pin PR.
- Apex's own repository has no pin: it switches at the merge of the PR that changes the workflow's `run:` line.
- Plasma imports Apex's Python and runs its commands with Python. Plasma must change first.
- A GitHub runner has Node that runs `.ts` with no install step.
- The risk in a port: Python refuses bad input by raising an error. JavaScript often carries on.

## Flow today

1. A PR event or a comment starts `.github/workflows/review-gate.yml` from the default branch (:20-36). The PR is never checked out.
2. It checks out the default branch into `repo/` (:91-95). A called run also fetches the pinned commit into `engine/`, only `gate lib data` (:97-110).
3. `python3 engine/gate/review_gate.py` (caller) or `python3 repo/gate/review_gate.py` (Apex itself) (:113-117).
4. The script reads the PR with `gh api`, unites every open PR at the head, and loads the catalogue and recipe from `repo/` with `git show` (`gate/review_gate.py:101-128`, :162-169).
5. `tags.classify` gives the severity, `record.judge` reads the record, and one status is posted (:83-98, :157-160).

## Code the gate shares with the local commands

| Module (lines) | In the gate | Also used by |
|---|---|---|
| `core/tags.py` (226) | yes | `commands/tags`, `core/arm`, `execute/{close,report,review,run}`, `plan_form`, `plan_step`, P: `guard` |
| `core/record.py` (290) | yes | `commands/tags`, `core/gh` (`HUMAN`), `execute/{close,cost}` |
| `core/trusted.py` (154) | yes | `commands/tags`, `core/{arm,evidence,verify}`, `execute/{integrate,prepare,report,review}`, `plan_step` |
| `core/globs.py` (53) | through tags and trusted | `config.py`, `plan_form`, `execute/{integrate,review}`, P: `guard` |

`gh`, `arm`, `ci_gate`, `evidence`, `rounds`, `stages`, `verify` and `reach` are not in the gate. Written twice already, not shared:

| What | Gate | Local copy |
|---|---|---|
| Reading the recipe | `review_gate.py:52-67` | `core/arm.py:76-86` |
| `Review gate`, the `review` label | `review_gate.py:36-37` | `core/arm.py:36-38`, `commands/pr.py:50` |
| The description's form | `review_gate.py:70-98` | `core/arm.py:89-95`, `commands/pr.py:72-73`, :320 |

## One side Python, the other TypeScript

- This already happens with versions: a caller is pinned to one commit, while `apex tags record` runs the installed one.
- Only the server decides a merge. A record that passes locally and fails in the gate leaves the PR pending. `arm` refuses when the status names another severity (`core/arm.py:139-141`).
- The dangerous direction is a gate that is more lenient than before. A comparison must treat that as a failure, not as one difference among others.
- Porting the gate first means two copies of the four modules until their last Python user is gone, which is most of the engine (table above). One shared set of cases must run against both.

## A way to move with no gap

Each step is a PR that the old gate judges.

1. Plasma accepts a TypeScript provider (next section). Merged and installed before anything else changes in Apex.
2. Give the new TypeScript paths `area:gate` in `.github/tags.json`. Today's globs name `gate/**` and `lib/apex/core/{tags,record,globs,trusted}`; a new folder would be judged high or medium. Never loosen the old globs while the Python stays.
3. Turn the test tables into data files that both languages read.
4. Add `globs`, `trusted`, `tags`, `record` and the gate in TypeScript beside the Python. Nothing calls them yet.
5. Compare (below).
6. Change only the Apex-own `run:` line (:116). Apex's repository is then the first user. Callers still run line :114, so a re-pin in this window stays Python.
7. Change line :114. Re-pin one repository (`plasma guard NAME --apply`), watch real PRs, then the others.
8. Delete the Python gate and the four modules when no local command and no Plasma code imports them. Old pins keep running them from history.

Rollback: revert the line (Apex) or the pin PR (a caller). Both are critical, so the owner merges; if the new gate only posts `error`, the existing admin bypass for PRs is the way (P: `plasma/guard.py:44`).

Things the TypeScript gate must keep:

- **A failure posts `error`.** Python imports the rules inside the `try` (`review_gate.py:161-179`, :107). A static `import` runs before any code, so a broken module would post nothing. Load the rules with `await import()` inside the `try`; the `error` post must not need them.
- **Large answers.** Node's `spawnSync` stops at 1 MiB by default (tried: `ENOBUFS`). A file listing with patches can be larger. Set `maxBuffer` or stream.
- **The injected `api`.** `run(repo, pr, api)` (:138) is what the tests and a replay use.
- **Only `node:` and relative imports.** It replaces the test against a planted `re.py` (`tests/test_review_gate.py`).
- **Every loaded file is critical.** The test lists what Python loaded; TypeScript needs its own way to list it.

Differences between the languages that change a verdict or a text:

| Python | JavaScript | Where |
|---|---|---|
| A wrong shape raises, and the gate posts `error` | `undefined`, and it goes on. A recipe that is a list would read as "no checks" | `review_gate.py:58`, throughout |
| `[]` and `{}` are false | both are true | `record.py` (`if unread`, `if problems`), `review_gate.py:95`, :123 |
| `1.0` is not the integer 1 (refused) | the same number (accepted) | record `version` `record.py:166`, catalogue `schema` `tags.py:74` |
| Ignore-case matches `İ`, `ı` with `i` | does not with `/iu` (tried) | `globs.py:91` |
| `strip()` | `trim()` has another set of spaces | `record.py` sessions and model ids |
| `%r` writes `None`, `'x'`, `True` | other spelling; it shows in descriptions | `record.py`, `review_gate.py:60`, :64 |
| `len` counts characters | `length` counts UTF-16 units | the 140 limit, `review_gate.py:70-80` |
| `.get(name)` on a dict | `tags["constructor"]` finds the prototype; labels are free text | `tags.py:152` |

## How to compare before the switch

| Method | What it shows | What it misses |
|---|---|---|
| Shared cases: `CASES` and `BREAKS` of `test_review_gate.py`, the record, tags and trusted tables | every planned decision, errors included | inputs nobody thought of |
| Replay of merged PRs | real file lists, comments and records | twins, a moving head, API errors, most Dependabot paths |
| Random inputs for globs, model ids and records, both sides | the language differences above | the workflow itself |
| A shadow job in Apex's own workflow | the real runner, real events | callers |

- **Replay.** For each merged PR, save the pull, its files, comments and commits once. Set `state` to `open` in the saved answer, else `run` posts nothing (:146-151). Put the catalogue and recipe of the base commit in a toy repository (`GATE_REPO`). Feed both implementations the same `api` and compare state and description. Nothing is sent to GitHub. Merged PRs counted with `gh pr list`: Plasma 537, Apex 102.
- A historical status is no reference: the rules and catalogue have changed since.
- Answers of a private repository are never committed as test data.
- **Shadow job.** Give it no `statuses: write`, so it cannot post, and run it only when `inputs.engine_sha` is empty.

## What Plasma and each guarded repository must do

Plasma, before Apex switches:

| Coupling | Source | With a TypeScript gate |
|---|---|---|
| Reads the gate script with Python `ast` to follow imports | P: `plasma/guard.py:130-157`, :166 | a `.ts` file is a `SyntaxError`, so guard and the `pr guard` doctor row refuse the provider |
| Imports `core.tags` and `core.globs` from the one Python package in `gate.lib` | P: `plasma/guard.py:337-357`, used :540-566 | no package, `GuardError` |
| Runs `bin/apex` (`catalogue`, `busy`) with `sys.executable` | P: `plasma/plugins.py:787` | breaks once `bin/apex` is not Python |
| The manifest's `gate` has exactly four keys | P: `plasma/plugins.py:53`, :130-131 | an added key makes an older Plasma refuse the plugin |
| Toy gate and toy catalogue rules in tests | P: `tests/sandbox.py:350`, `tests/test_tags_catalogue.py:115-120` | follow the new form |

Plasma could ask Apex for `validate`, `classify` and `match` through a command. That needs Node where `plasma guard` runs, and a SKIP line when it is missing.

Each guarded repository:

- **To keep working: nothing.** Its pin runs the old workflow with the old Python. The pinned commit must stay in Apex's history.
- **To move:** update the installed Apex (which records the new pin), then `plasma guard NAME --apply`. It opens a PR with the same caller text and a new pin (P: `plasma/guard.py:56-82`, :573-632). The old gate judges it, it is critical, the owner merges.
- The `pr guard` doctor row does not report an old pin (`plan(..., pr=False)`, :638-652).
- Open PRs keep their status until a new event on them.
- `--all` re-pins every repository at once, so go by name.

## Does a runner have what the gate needs

Yes, with no install.

| Image | System Node | gh |
|---|---|---|
| `ubuntu-latest`, now 26.04 | 24.24.0 | 2.107.0 |
| `ubuntu-24.04` | 22.23.5 | 2.106.0 |

Sources: the readmes in `actions/runner-images`. Type stripping is on by default from Node 22.18 and stable from 24.12 (nodejs.org/api/typescript.html).

- Write only erasable syntax (no `enum`, no parameter properties), with `.ts` or `.mts` extensions in imports and `import type` for types. Use `.mts` or a `package.json` with `"type": "module"`.
- Node does not check types. `tsc` needs a package from npm, so it belongs in Apex's checks, never in the gate.
- The system Node moves with the image, as Python already does (3.12 to 3.14). `actions/setup-node` would fix it, at the price of one more pinned action that downloads.
- Keeping `gh` rather than `fetch` keeps the existing fake in the tests.

## Read and not checked

Files read: `gate/review_gate.py`; `.github/workflows/{review-gate,ci,checks}.yml`; `.github/tags.json`; `data/tags.default.json`; `plasma-plugin.json`; `bin/apex` (part), `bin/apex.cmd`; `lib/apex/core/{tags,record,trusted,globs,reach,gh,arm,evidence,stages,rounds,verify}.py`, `ci_gate.py` (its docstring and imports); `commands/{tags,verify,rounds}.py`, parts of `commands/pr.py`, `execute/close.py`, `orca/src/worker.ts`; `tests/test_review_gate.py`, headers of other tests; P: `plasma/guard.py` (most), parts of `plugins.py`, `cli.py`, its own caller workflow.

Unproven:

- No suite was run. No TypeScript was run on a GitHub runner; the Node versions are from the image readmes.
- The replay was not tried, and the number of past PRs that carry a record was not counted.
- How many repositories are guarded and at which pins was not looked at; only Plasma's own caller was read (`f0e581ef`; the gate's files have not changed since).

## 1. Pieces

| Unit | Python lines | Test lines | Needs first | Broken while half moved | Risk |
|---|---|---|---|---|---|
| Plasma accepts the new provider | in P: `guard.py`, `plugins.py` | P: guard and tag tests | - | nothing if it takes both forms | medium: two repositories, order matters |
| `globs` | 53 | 168 (with trusted) | - | two copies | medium: every tag rests on it |
| `trusted` | 154 | (above) | globs | two copies | high: a miss lowers a severity |
| `tags` (+ default path, `data/`) | 226 | 395 | globs | two copies; P: `guard` imports the Python | high |
| `record` | 290 | 416 | tags | a record passes on one side only | high: it is what lets a PR merge |
| Gate script + workflow | 184 + 122 | 569 | the five above | nothing, the line picks one | high: judges every repository |
| `gh` adapter | 191 | 203 | record's `HUMAN`, `sysutil` | two retry rules | medium |
| `commands/tags` (list, check, record, label, sync) | 451 | 482 + 194 + 145 | tags, record, trusted, gh, config, plan, state | `close` calls it as a command, which either language can answer | medium |
| `arm` | 156 | 272 | gh, tags, trusted | nothing | medium |
| `rounds` | 58 + 56 | 160 | state, config | both must read `audit.tsv` alike | low |
| `stages` | 109 | 271 | state | same | low |
| `evidence` | 45 | 87 | trusted | two recipes | low |
| `ci_gate` | 368 | 621 | evidence, gh, config | nothing | medium: the one `git push` of the engine |
| `verify` + command | 312 + 90 | 549 | ci_gate, state, config, `sysutil` | **the gate lock**: it is a file lock (`verify.py:263-289`) and `node:fs` has none, so a Python run and a TypeScript run would not wait for each other unless both change to another kind of lock | high |
| CI for TypeScript | - | `test_workflows.py` 328 | - | `checks.yml` runs only the Python tests and the website (:230-418) | medium: critical PR |

## 2. What can be dropped instead of moved

- `core/reach.py` and `apex tags audit` (150 lines, `test_tags_audit.py` 115): no skill, agent, playbook or code calls it; only `docs/agent-guide.md:653` names it. It measures Python imports (`reach.py:186-227`), so in Apex after the move it would exit 77 (`commands/tags.py:264-266`). It is a command a person can type, for other Python projects too.
- P: `gate_files()` (`guard.py:130-157`): its result is used only for a file count in the PR text (:629) and a "cannot be read" refusal. Drop it rather than write an import follower for TypeScript.
- The `python_floor` job (`checks.yml:381-418`), at the end.
- The reading of cut gate texts in `commands/pr.py:337-340`: only once no repository is pinned to an older gate.

## 3. What must stay the same for others

| What | Who depends on it |
|---|---|
| Status context `Review gate`, posted by the GitHub Actions app as `github-actions[bot]` | rulesets and P: `guard.py:43`, :397-410 |
| `<severity> [<tags>]: <what>[; owner merges]`, 140 characters; `CI alone`, `review record valid at <7>`, `owner merges` | `core/arm.py:89-95`, `commands/pr.py:72-73`, :320, the sidebar (`orca-ui/src/PrsView.tsx:54`) |
| The record: marker `<!-- apex:review-record -->`, `version` 1, its fields and who counts | every gate at an older pin reads records posted by newer local code |
| `.github/tags.json`: **no new field** while a repository is pinned to an old gate (unknown fields are refused, `tags.py:48-49`, :71-90) | every guarded repository |
| `.claude/apex.json`: `project.checks`, `project.protected_paths` | gate, `arm` |
| Path `.github/workflows/review-gate.yml`, inputs `engine_repo` and `engine_sha` | P: `guard.CALLER`, `orca/src/worker.ts:212` |
| `apex tags list --json`: `{source, catalogue: {tags}}`; the `catalogue` and `busy` commands | P: `plugins.py:780-793`, :823-834 |
| Exit codes: tags 0/1/2, `arm` 0/1/77/2, `verify` 0/1/2, `rounds` 0/1/2 | `execute/close.py`, the sidebar, prompts |
| `arm`'s printed lines, which the closing text reads | `skills/execute/references/closing.md:47` |
| `<!-- apex:evidence -->` and `evidence <sha> <cmd>=<rc>` | `apex verify --pr`, wave reports |
| Labels `sev:*` and `review` | people and the gate |

## 4. Questions only the owner can answer

1. **Gate early or gate last?** Early proves the hardest part before the daemon builds on it, and costs two copies of four modules for most of the phase. Last keeps one copy, but the factory, written in TypeScript, then has to ask the Python which files it must not change.
