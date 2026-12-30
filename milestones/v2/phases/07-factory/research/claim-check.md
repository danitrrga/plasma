# Claim check of the discuss

Checked on 2026-12-31: `context.md` against the code and the documents. Paths are from the Plasma checkout; `apex/` means `plugins/apex/`. "Line N" means line N of `context.md`.

## Result

After this check `context.md` was corrected, and three of the unproven claims were tried on the same day: one sender outside the workspaces led two runs at once (questions and answers included), GitHub gives the time an issue was edited and labelled, and on a temporary folder `plan status` and `plan lint` run, while `plan brief` asks for the same files and stage rows as in a phase. The line numbers below are those of the page before that.

**34 claims checked: 27 true, 1 false, 2 contradicted, 4 unproven.**

## The claims that do not hold

| Line | Claim | Verdict | Why |
|---|---|---|---|
| 57 | What judges the factory's own work is `.github/`, the tags, `.claude/apex.json` and `githooks/` | **False** (too short) | The gate also treats these as critical: apex `gate/**`, the tag, record, globs and trusted-checks code, `data/tags.default.json`, `.gitattributes`, `plasma-plugin.json`, `.coderabbit.yaml` (`apex/.github/tags.json:19-23`); Plasma `bin/plasma`, `plasma/__init__.py`, `testgroup.py`, `guard.py`, `publish.py`, some `scripts/dev/*`, `.gitleaks*`, `repo-kit` parts (`.github/tags.json:22`). Apex has no `githooks/`, and `.claude/` is not in git there (`apex/.gitignore`). |
| 30 | The plan is checked by a second agent "as the pre-mortem is, by size" | **Contradicted** | The pre-mortem always runs (`apex/skills/premortem/SKILL.md:48`) with a fixed size (`apex/lib/apex/plan_step.py:144`). The step that checks a plan, and is skipped by size, is the post-mortem (`premortem/SKILL.md:60`). |
| 54 | Plasma has one folder, "so its update waits for the running steps" | **Contradicted** | Today an update does not wait: it stops when a run is open (`plasma/update.py:741-742`). ADR 0030 turned waiting down (`.apex/adr/0030-an-update-asks-first-and-replaces-whole-files.md:7`). |
| 28 | With a daemon, no run opens a terminal tab | **Unproven** | A tab is there for two reasons: the owner watches it (`apex/lib/apex/execute/relaunch.py:1-10`), and Orca needs a sender terminal for `run-create` and `worker-start` (`apex/lib/apex/execute/orca.py:12-15`, `run.py:1646-1658`). Whether one sender outside the workspaces serves several runs is not proven (apex issue 137 says so). |
| 29 | The small "plan" commands can stay in Python and serve a thread's temporary folder | **Unproven** | `plan brief` and `plan status` expect `context.md` and `stage` rows in `audit.tsv` (`apex/lib/apex/plan_step.py:124-146`). Not tried on a temporary folder. |
| 30 | A phase or a heal has one chat and one workspace in Orca | **Unproven** for a heal | `apex worktree phase` makes a phase's workspace. The heal skill has no step that makes one. Each worker also gets a row of its own (apex issue 31). |
| 51 | The factory can read an issue's text as it was when it got `factory` | **Unproven** | No code does this, and the GitHub API for it was not checked. |

## The claims that hold

| Line | Claim | Note and source |
|---|---|---|
| 3 | The discuss was closed with `premortem` | `audit.tsv`, stage row (UTC time, the day before) |
| 3 | `start-here.md` was written before the decisions | it says it was read on 30 December |
| 6 | Small and loose work piles up as issues | open: 24 in Plasma, 17 in Apex |
| 19 | T3 Code calls a piece of work a thread | its repository has thread code; apex issue 31 |
| 25 | A `decision` label exists today | in both repositories, "Waits for a decision of the owner"; no code reads it |
| 28 | Today a run opens a terminal tab | `relaunch.py:1-10`, `run.py:1658` |
| 29 | `apex wave run` needs a phase folder | True in effect. It takes a folder with `plan.md`, `context.md`, `postmortem.md` (a small plan may skip it) and writes `audit.tsv` there (`apex/lib/apex/execute/prepare.py:408-440`). The folder's place is not checked: outside a repository it fails at the first fix (apex issue 115, `integrate.py:636,750`). It also needs Orca, a clean non-default branch and `project.checks`. |
| 29 | Python has rules about Orca and Windows, with tests | `apex/tests/test_wave_run_*.py`, `test_spawn*.py` |
| 29 | The tags and review record commands answer one question and can stay | `apex tags check`, `apex tags record` |
| 35 | Plasma has 24 open issues | `gh issue list` |
| 39 | The T3 Code study is apex issue 138 | open, labelled `needs-steering` |
| 42 | The Apex repository is checked out at `plugins/apex` | yes |
| 42 | Apex changes land by pull request | `apex/AGENTS.md`, "Branches and the gate" |
| 42 | Node is on the owner's PC | v26.14.0 |
| 42 | Node has the longest support | v26 ends 2029-04-30 ([Node schedule](https://raw.githubusercontent.com/nodejs/Release/main/schedule.json)); Deno's date is from `start-here.md`, not checked again |
| 48 | Marshal Factory keeps an ordered list of events | v2 has an `events` table (`packages/db/drizzle/0000_event_log.sql`) |
| 49 | Apex has usual fix rounds | 3 (`apex/lib/apex/config.py:67`), counted in a phase folder's `audit.tsv` (`core/rounds.py`) |
| 51 | The factory writes with the owner's account | agents post as the owner (`AGENTS.md`, "Review gate") |
| 52 | The factory cannot prove who added a label | same account (ADR 0032, line 6) |
| 54 | Apex keeps each version in a folder of its own | True for a pinned install (`plasma/plugins.py:961-964`), not for an `--edit` link or a development checkout |
| 54 | Plasma has one folder | `plasma/update.py:473-479`, `plasma/swap.py:1-7` |
| 55 | `catch-up` exists for a clash with the owner's work | `apex/skills/catch-up/SKILL.md` |
| 57 | Everything else critical gives a pull request that the owner merges | `AGENTS.md`, "Review gate" |
| 59 | `orca account list --json` gives the used share of 5 hours and week | yes: a `session` window of 300 minutes and a `weekly` one of 10080. It also returns a second weekly figure for one model. The command's help does not promise these fields. |
| 61 | Strong model plans, faster one builds, reviews follow tags, "as in Apex" | This is the project's setting (`apex/.claude/apex.json`, `models`), not fixed in code |
| 65 | The repository is public and the account is the owner's | both repositories are public |
| 71 | The research page says what belongs in one pull request and how big | `research/how-developers-group-pull-requests.md` |

## Contradictions inside the page

1. **Lines 37 and 54.** Line 37: an update never touches the running version, and waiting was turned down. Line 54: Plasma's update waits. Plasma's update replaces the files of the running version (`plasma/swap.py:1-7`).
2. **Lines 24 and 43.** Line 24 gives the owner every architecture or code choice that weighs on performance, growth, quality or fit. Line 43 gives the owner only choices worth a decision record (hard to turn back AND surprising AND a real trade-off). A choice that weighs on performance but is easy to undo goes both ways.
3. **Lines 33 and 57.** Line 33: the factory never changes the checks, the gate or the tags. Line 57 lists fewer paths, so the gate's own code would fall under "everything else": a pull request, merged by the owner.
4. **Lines 34 and 38.** A visible repair comes with before and after pictures, but pictures come in a later part. The page does not say what the first version does with a visible fault. Also, a screenshot needs Orca's window on screen today (`apex/agents/executor.md:59`), against "nothing may need a screen" (line 46).

Smaller tensions and gaps:

- Line 35 leaves the open issues as they are; line 25 renames `decision`, which two of them carry (577, 539).
- Line 49 swaps `factory` for `needs-choice`, and line 25 says the factory "goes on" after the owner picks. Who puts `factory` back is not said (line 26: only on the owner's word).
- Line 28 turns down a lead agent for each thread; lines 30 and 62 give each thread a chat. Who answers in that chat is not said.
- Line 28's "no run opens a tab" holds for normal Apex only after the next phase (line 29 keeps the Python loop until then).

## Rules and ADRs it goes against

Apex has no ADRs (its `.apex/` holds only `project.md`, still the empty template, and `milestones/`).

| Source | What it says | Against |
|---|---|---|
| ADR 0029, line 5 | An issue has no label | lines 25, 26 |
| `apex/skills/execute/SKILL.md:24` | "Set no label" | line 26, and `AGENTS.md:128` (an issue gets three labels) |
| ADR 0030, lines 3 and 7 | An open run stops an update; no waiting | lines 37, 54 |
| ADR 0004 | Apex's work ends at the pull request; watching it was turned down | lines 32, 56, 62 |
| ADR 0025 | A pull request merges by itself once the gate passes | line 33 (off at first) |
| ADR 0007 | Agents are started by `apex wave run` | lines 28, 29 |
| ADR 0008 | Working documents live in the repository | line 22 |
| ADR 0002 | Opinions, not settings | lines 32, 33, 35 add settings |
| `AGENTS.md:117-122`, `apex/AGENTS.md:36`, `playbooks/principles.md` rule 6 | Work starts only on a yes in the orchestrator's own session; a comment under the owner's account is not one | lines 25, 26, 51: a label and a GitHub comment. An exception must be written. |
| `.apex/durable/philosophy.md:23` | No unattended factory until supervised work is proven | the milestone lifted the pause (2026-12-30); this text was not updated |

Followed: ADR 0009 (the record is in the pull request), 0011, 0016, 0032 (the owner merges critical), 0026 (one review at the close), 0031.

## Who and what the change touches

**Apex code and settings**

- `lib/apex/routes.py` and a `### apex <object>` section in the guide for any new command (`apex/AGENTS.md:27`).
- `lib/apex/execute/` (the rules to carry over), `close.py:341` (arms the merge: line 33 needs it off), `core/rounds.py`.
- A new TypeScript folder matches no tag, so it is **medium**, while the Python engine is high (`apex/.github/tags.json:15`). Changing the catalogue is critical.
- **TypeScript tests would not run.** `project.checks` and `checks.yml:105` run only `tests/test_*.py`.
- A `package.json` or lockfile edit is a "trusted edit", so critical (`apex/lib/apex/core/trusted.py:125` and below).
- `apex wave list --open` is what tells an update that work is running (`apex/plasma-plugin.json:18`). It does not know a daemon's threads.
- Node 26 runs `.ts` files (tried). It does not check types, and refuses `enum`, parameter properties and `.ts` under `node_modules` ([Node docs](https://nodejs.org/api/typescript.html)).

**Calls to Orca today** (line 39 wants one place)

- In Apex's Python, only `execute/orca.py:128` runs the `orca` program for runs and workspaces.
- Outside it: the skills and agents tell agents to call `orca` (`execute`, `premortem`, `catch-up`, `demo`, `executor`); `apex/orca/` is an Orca plugin; Plasma calls it in `scripts/maintenance/prune_worktrees.py` and `plasma/cli.py:1991-2015`.

**Plasma**

- `plasma/update.py` (waits or stops), `scripts/maintenance/prune_worktrees.py` (removes worktrees of merged pull requests: thread workspaces too), `plasma/cli.py` doctor rows, `docs/agent-guide.md`.
- `AGENTS.md`, "Optional integrations": a feature that needs an outside tool needs a switch, a SKIP row and a FAIL row. ADR 0023: Plasma names no plugin.
- "Comes back with the machine" (line 32): Plasma's one timer is a systemd one. Windows and macOS timers wait in phase 11.

**Leftovers of an older factory** (none is read by Apex)

| What | Written or checked at | Also in |
|---|---|---|
| `project.factory_branch` | `plasma/plugins.py:419` | `apex/.claude/apex.json:8`, `fwx.json:8`, `tests/test_config.py:264`, `docs/agent-guide.md:197` |
| `factory` section (`ui_bugs`) | `plasma/plugins.py:410,430` | `apex/.claude/apex.json:33` |
| Project fields `factory` (`off`/`trial`), `factory_ui_bugs` | `plasma/lib.py:435,480,497` | `tests/test_lib.py:296-319`, `tests/test_framework_sync.py:82`, local `AGENT-SYSTEM.md` files, the stack's project files |
| `critique_rounds_unattended`, `default_cap.unattended` | `plasma/plugins.py:383,449` | `apex/docs/agent-guide.md:131` |
| `ui_image` (the factory's image) | `plasma/lib.py:448,759` | |

**Documents that say something else**

- `README.md:61-64`: a container for each job, a closed list of mechanical changes, merges into an integration branch.
- `README.md:131`: lists a `factory-issue` skill as built; it was removed.

**Skills, prompts and commands about labels and filing issues**

- `apex/skills/execute/SKILL.md:19-30` (the one filing recipe), `skills/heal/SKILL.md:15`, `skills/catch-up/SKILL.md` (closes issues), `skills/recap/SKILL.md:20` (reads them), `agents/pre-mortem.md:19`, `playbooks/principles.md:37`, `playbooks/orchestrating.md:10`.
- `AGENTS.md:124-129`, `apex/AGENTS.md` rule 9, `.github/ISSUE_TEMPLATE/ticket.yml` (no labels), `.github/workflows/full-suites.yml:106` (a bot files an issue with no label).
- `skills/catch-up/SKILL.md:11` already calls a branch, an issue, a phase or a heal a "thread", which is wider than line 19.

**Labels today**

- Both repositories: `decision`, `waiting`, `sev:*`, `area:*`, and GitHub's usual ones.
- Plasma has `review`; Apex does not. Apex already has `needs-steering`; Plasma does not. Neither has `factory` or `needs-choice`.

**Other phases, heals and issues**

- Apex issue 137 is the next phase of line 28; 136 is line 27's measure for the discuss (say whether it is in this phase); 138 is line 39; 115 meets line 29; 31 meets line 30.
- Phase 02 (simplify commands, not started) touches the same commands. Phase 08 (weekly improvement, paused). Phase 11 (Windows and macOS timers). Phase 25 (bots: a bot changes Plasma only through a pull request; ADR 0032).
- Heal 02 holds `issues-a-factory-can-build.md`. Heal 07 asked for thin command layers (`context.md:14`). The Apex heals of v2 are closed; apex issue 134 holds what is left.

**What the review gate treats as critical:** the paths of `area:gate`, `area:hooks`, `area:secrets` (and `area:keystone` in Plasma, which is `plasma/lib.py`); apex's protected paths, among them `auth`, `permissions`, `.env` and migrations (`core/tags.py:41`); any edit to what the checks run; and a `sev:critical` label.

## Not checked

- What the owner approved in the chat (line 68).
- Whether Apex works with a headless Orca (`orca serve` exists; `start-here.md` says it is untried), and whether the limits can be read there.
- How a daemon would notice a message in a thread's chat (lines 30, 62).
