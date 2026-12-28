# Context: 07-simplify-past-work

## Intent
More than five hundred merged pull requests built the engine. The owner asked on 2026-12-28 for "reviews of past PRs, trying to simplify and improve the quality of our code", as a heal run through Apex: less code, simpler code, better code, with the same behaviour. On the same day they added speed: what makes a sync, the doctor, a hook before each step, the start of a chat or the tests slow. Purpose, extent and the nine areas are in `plan.md`.

## What success means
- The engine is smaller in lines, and nobody who uses it notices, except where a proven defect is gone.
- What is slow is measurably faster, and every check that ran still runs.
- Each change went in as a pull request with one idea, reviewed, with its lines removed and added counted.

## Decisions
- Ponytail reviews every area and every pull request before it is ready. Owner, 2026-12-28.
- One Gemini review for each pull request, near its end, never two at once; always Gemini 4 Neon. Owner, 2026-12-28: Neon for every review, Helium for a light second view, Carbon for nothing.
- The heavy work is Claude's. Owner, 2026-12-28: "We have a ton of Claude tokens".
- What one can see, architecture and features stay as they are; a finding there is a proposal in the report.
- Nothing is cleaned up with a later TypeScript version in mind; facts for that question are only noted.

## Assumptions
- Each repair pull request is a small folder of this heal with its own `context.md` and `plan.md`, so that Apex's waves, reviewers and gate carry it.
- A finding is repaired only when a second agent of another model confirmed it in the code.
- Changes the gate calls critical are grouped by idea, so that the owner reads few of them and each can be refused alone.
- A repair of a security weakness is described in public only after it is merged.

## The repairs of area 1, publish-gate
Reviewed at de658905: 32 findings, 25 confirmed, 6 doubtful, 1 dropped, 3 more found by the check. In this order; no two of them share a file while they run at the same time.

| Folder | Idea | About | Lines |
|---|---|---|---|
| `02-whole-suite-in-ci` | Delete the script that decides whether a pull request needs the engine suite. It skips the suite for README.md, AGENTS.md and the pictures' sources because "no test reads" them, and three tests read them. | `.github/scripts/select_suites.py`, `checks.yml` | about -115 |
| `03-private-list-in-one-place` | `plasma lint` looks for the private word list in the checkout, in the main checkout and in the stack. It lives in the stack. A list still found in a checkout is refused with the way to move it, never passed over. | `plasma/publish.py`, its tests | about -140 |
| `04-lint-reads-what-git-says` | `plasma lint` reads git's answers in the code page of Windows, so a file with an accent in its name is left out without a word; and it starts one git process for each file version. | `plasma/publish.py` | about 0, faster |
| `05-guard-asks-once` | `plasma guard` follows the imports of the gate's script only to write a number in a text, and asks GitHub twice for the same repository. | `plasma/guard.py` | about -56 |
| `06-one-python-search-in-hooks` | The search for a Python that runs is copied into three git hooks, and a fourth script lacks it. | `githooks/` | about -25 |
| `07-ignore-block-old-line` | The ignore block still folds in a line that no version since the rename can have written. | `plasma/ignoreblock.py` | about -45 |

All but the last are critical at the gate, so each waits for the owner's yes.

## Surfaces
security

## Approved UI
none: no screen changes

## Research
- `research/context-language.md`: facts for the later question about TypeScript.
