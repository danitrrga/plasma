# Context: 07-simplify-past-work

## Intent
More than five hundred merged pull requests built the engine. The owner asked on 2026-12-28 for "reviews of past PRs, trying to simplify and improve the quality of our code", as a heal run through Apex: less code, simpler code, better code, with the same behaviour. On the same day they added speed: what makes a sync, the doctor, a hook before each step, the start of a chat or the tests slow. Purpose, extent and the nine areas are in `plan.md`.

## What success means
- The engine is smaller in lines, and nobody who uses it on Windows, macOS or Linux notices, except where a proven defect is gone or a pull request says in its text what changes.
- What is slow is measurably faster, and every check that ran still runs.
- Each change went in as a pull request with one idea, reviewed, with its lines removed and added counted.

## Decisions
- Value before deletion. That nobody uses a thing is a question, not a reason: why was it built, what would it give if it were used, and why is it not used (nobody needs it, nobody knows it, no skill tells an agent to, or it is broken)? The answer can be to use it, with a skill, a gate or a default that makes sure of it, to repair it, to keep it for the factory, to join it with something else, or to take it out. Owner, 2026-12-28: "We're not going to simplify for the sake of it. We're just going to simplify what's not needed and not aligned with the main intention of the whole software."
- Dead code that nothing can reach, copies, and code whose purpose is gone still go. 2026-12-28.
- Code that is changed anyway puts the work in a function with clear input and output and leaves the command a thin layer over it, so that a later factory can call it too. A direction, not a task: nothing is built for the factory, and no layer that has only a possible future user. 2026-12-28.
- A proposal to the owner says in plain words what the thing is, what was found, the best argument for keeping it, the best argument against, what to do and how sure that is; a Gemini opinion goes with it. 2026-12-28.
- Ponytail reviews every area and every pull request before it is ready. Owner, 2026-12-28.
- One Gemini review for each pull request, near its end, one at a time. Owner, 2026-12-28.
- Which model does what is a value in the owner's configuration, once; the engine stays neutral, with a default that works for a new user, and a text for an agent says a thing once, as what to do. Owner, 2026-12-28.
- The heavy work is Claude's. Owner, 2026-12-28: "We have a ton of Claude tokens".
- Repairs of weaknesses come first, then the setting below, then the simplifications. 2026-12-28.
- `plasma update` waits before it installs a brand-new version, and how long is one setting: whole days since the release, 1 by default, 0 for at once, passed on to mise's own waiting time. Owner, 2026-12-28: "that should be a setting, like the threshold we want minimum of days after a version release". The same number holds for what does not go through mise where the date of a release can be read without much code; elsewhere the docs say that it does not. Plasma and Apex themselves do not wait. A held version is named with the day it may come, the rest of the update goes on, and that is shown by a run.
- What one can see, architecture and features stay as they are; a finding there is a proposal in the report.
- Nothing is cleaned up with a later TypeScript version in mind; facts for that question are only noted.

## Assumptions
- Each repair pull request is a small folder of this heal with its own `context.md` and `plan.md`, so that Apex's waves, reviewers and gate carry it.
- A finding is repaired only when a second agent of another model confirmed it in the code.
- Changes the gate calls critical are grouped by idea, so that the owner reads few of them and each can be refused alone.
- A repair of a security weakness is described in public only after it is merged. Until then these documents say how many there are, not what they are.
- What a pull request changes for a person, however small, stands in its text, so that the yes to it covers it.

## The repairs of area 1, publish-gate
Reviewed at de658905: 32 findings, 25 confirmed, 6 doubtful, 1 dropped, 3 more found by the check. The 25 are 16 different problems. Four of them, and one that the check found, are weaknesses not repaired yet: they go into a pull request of their own after `04`, and are described when it is merged.

| Folder | Idea | About | Lines |
|---|---|---|---|
| `02-whole-suite-in-ci` | Delete the script that decides whether a pull request needs the engine suite. It skips the suite for README.md, AGENTS.md and the pictures' sources because "no test reads" them, and three tests read them. | `.github/scripts/select_suites.py`, `checks.yml` | about -115 |
| `03-private-list-in-one-place` | `plasma lint` looks for the private word list in the checkout, in the main checkout and in the stack. It lives in the stack. A list still found in a checkout is refused with the way to move it, never passed over. | `plasma/publish.py`, its tests | about -140 |
| `04-lint-reads-what-git-says` | `plasma lint` reads git's answers in the text encoding git writes, on every system, and asks git once for all file versions instead of once for each. | `plasma/publish.py` | about 0, faster |
| `05-guard-asks-once` | `plasma guard` follows the imports of the gate's script only to write a number in a text, and asks GitHub twice for the same repository. | `plasma/guard.py` | about -56 |
| `06-one-python-search-in-hooks` | The search for a Python that runs is copied into three git hooks, and a fourth script lacks it. | `githooks/` | about -25 |
| `07-ignore-block-old-line` | The ignore block still folds in a line that no version since the rename can have written. | `plasma/ignoreblock.py` | about -45 |

All but the last are critical at the gate, so each waits for the owner's yes.

The order after the pre-mortem (`premortem.md`):
- `07` first: it shares no file with the others.
- `04`, then `06`: both meet in `tests/test_publish.py`. Both are about Windows, so each is seen failing on Windows first, and `full-suites.yml` runs on its branch. `04` also takes the second list of git variables and is measured before and after.
- `05` after `01-apex-pin`: both change `tests/test_pr_guard.py`. Its text says that a gate script that does not parse in the local plugin folder is no longer refused.
- `02` and `03` after the guard lane is merged, because both correct a sentence of `README.md`, which that lane changes. The text of `02` says that a pull request with only documentation now waits for the suite. The text of `03` says that a private list in a checkout is refused until it is moved.

## The repairs of area 2, tools
Reviewed at de658905: 41 findings, 37 confirmed, 2 doubtful, 1 note, 1 dropped, 2 more found by the check. Seven are weaknesses not repaired yet.

- `08-code-nobody-runs`: two scripts, a test and a few names that nothing starts or reads, about -890 lines.
- After it: the measuring scripts that still look where the setup lived before it moved, the tests that build 46 repositories where two are enough, and the copies between the two benches.

## Surfaces
security

## Approved UI
none: no screen changes

## Research
- `research/context-language.md`: facts for the later question about TypeScript.
- `research/context-speed.md`: the baseline of what is slow, and why.
