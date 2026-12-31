---
{
  "size": {"tag": "normal", "parts": 1, "agents": 2},
  "criteria": [
    {"id": "C1", "text": "Plasma works with a plugin whose commands are not Python, and with today's Apex as before.", "measure": "`python3 tests/test_plugins.py`, `python3 tests/test_pr_guard.py` and `python3 tests/test_framework_tags_row.py` exit 0, each with a toy plugin of the new form and one of the old. `python3 tests/test_update_move.py` exits 0: its toy machine runs the whole update twice in a row with the new code, the second with nothing to move. A failure there blocks the merge. The dry-run of `plasma guard` against the installed Apex is the same before and after, but for the count of files in the text of the pull request."},
    {"id": "C2", "text": "A machine whose Node is missing or too old for a plugin keeps the plugin's older version, and the person reads which Node it needs.", "measure": "The case `node` of `tests/test_plugins.py`: the pin and the link stay, and one line names the lowest version and what was found. In `tests/test_update_move.py` the rest of the update goes on, nothing goes back, and it ends with 1. `plasma doctor` has a row `plugin node` that fails with the way to repair it, also for a version that is pinned and not linked."},
    {"id": "C3", "text": "What a project sets for the factory reaches Apex, and the switches that nothing reads are gone.", "measure": "`python3 tests/test_framework_sync.py` exits 0. The dry-run of `plasma sync` before and after differs in each project's `.claude/apex.json` only: the lines `factory_branch` and `ui_bugs` go, and the table `factory` is there only where the project sets it."},
    {"id": "C5", "text": "An agent that works on Plasma reads one rule about who may start work, with the factory in it, and a new user reads nothing about the factory that is not true.", "measure": "`AGENTS.md` has at most 18996 bytes and LF (the command of T5), so that with the owner's local file it stays under the limit of `plasma doctor`. The reviewer reads `AGENTS.md` and the README and looks for a sentence that says the opposite of `context.md`. One found fails this."}
  ],
  "tasks": [
    {
      "id": "T1",
      "part": 2,
      "type": "feature",
      "wave": 1,
      "files": ["plasma/plugins.py", "plasma/update.py", "plasma/cli.py", "plasma/toolchain.py", "tests/test_plugins.py", "tests/test_framework_tags_row.py", "tests/test_update_move.py", "tests/test_toolchain.py", "docs/agent-guide.md"],
      "depends_on": [],
      "tests": [
        {"run": "python3 tests/test_plugins.py", "measures": "with which program a plugin's command is started, the three new keys of the manifest, and a plugin whose Node is missing or too old: at an update, at `plugin add`, with a pin that came with the stack, and in the doctor", "red": "on today's code: `busy of a .ts plugin = SyntaxError from Python, want its lines`, and `unknown manifest key node`; with Node asked after the link moved: `plugins/toy points at the new version, want the old one`; with the versions compared as text: `24.9.0 for 24.12.0 = enough, want too old`; with only the linked version looked at: `plugin node of a pinned version = SKIP, want FAIL`"},
        {"run": "python3 tests/test_update_move.py", "measures": "the whole update of a toy machine with a plugin of the new form: twice in a row, the second with nothing to move, and once without Node", "red": "with a plugin that stays taken as one that failed, as today: `without Node: engine HEAD = <old>, want <new>`; with a plugin that has nothing to move taken as one that stays: `second update: exit code = 1, want 0`"}
      ],
      "size": "normal",
      "ui": false
    },
    {
      "id": "T2",
      "part": 2,
      "type": "feature",
      "wave": 2,
      "files": ["plasma/guard.py", "tests/test_pr_guard.py", "tests/sandbox.py"],
      "depends_on": ["T1"],
      "tests": [
        {"run": "python3 tests/test_pr_guard.py", "measures": "that the guard gets the same catalogue, tags and covered paths from the plugin's command as from its Python, asks at most twice, and refuses when the command gives no answer or its file lies outside the plugin", "red": "on today's code: `GuardError: the library folder src holds 0 package(s)`; with a failed command read as an empty catalogue: `the guard wrote a catalogue with 0 tags, want refused`; with a protected path that has no file yet left out of the question: `area:guard-protected lacks deploy/later.key`"}
      ],
      "size": "normal",
      "ui": false
    },
    {
      "id": "T3",
      "part": 2,
      "type": "feature",
      "wave": 2,
      "files": ["plasma/plugins.py", "plasma/lib.py", "tests/test_plugins.py", "tests/test_lib.py", "tests/test_framework_sync.py", "tests/test_bots.py", "docs/agent-guide.md"],
      "depends_on": ["T1"],
      "tests": [
        {"run": "python3 tests/test_framework_sync.py", "measures": "the table `factory` of a project's `plugin_settings` in the file that Apex reads, and that nothing is written without it", "red": "on today's code: `factory of the written file = {'ui_bugs': False}, want {'threads': 1}`"},
        {"run": "python3 tests/test_lib.py", "measures": "that a project file, and one that a team shares, which still hold the old fields are read with the two passed over", "red": "with the two only taken out of the list: `the shared file sets factory, which it may not`, and that project gets no sync"}
      ],
      "size": "normal",
      "ui": false
    },
    {
      "id": "T5",
      "part": 2,
      "type": "feature",
      "wave": 3,
      "files": ["AGENTS.md", "README.md"],
      "depends_on": ["T2", "T3"],
      "tests": [
        {"run": "python3 -c \"import sys; a=open('AGENTS.md','rb').read(); r=open('README.md','rb').read(); sys.exit('; '.join(m for bad,m in [(b'needs-choice' not in a,'AGENTS.md does not name needs-choice'),(b'factory-issue' in r,'README.md lists factory-issue'),(len(a)>18996,'AGENTS.md is too large'),(b'\\r' in a,'AGENTS.md has CRLF')] if bad) or 0)\"", "measures": "that the rule names the labels, that the README no longer lists a skill which is gone, and that `AGENTS.md` did not grow and has LF", "red": "today: `AGENTS.md does not name needs-choice; README.md lists factory-issue`. With the exception added and nothing taken out: `AGENTS.md is too large`"}
      ],
      "size": "small",
      "ui": false,
      "review": "blocking"
    }
  ],
  "not_built": [
    {"what": "Installing Node", "why": "Plasma does not need it. The message says what is missing, and the person installs it as they like."},
    {"what": "A need for another program than Node", "why": "No plugin has one, and a manifest could then name any program that Plasma starts. A plugin with such a need would bring it."},
    {"what": "A doctor row for the factory", "why": "Plasma names no plugin (ADR 0023). `apex factory status` says how it is."},
    {"what": "A way for a plugin to say which Plasma it needs", "why": "It is needed once, after this part, and the owner's step covers it. A second case would bring it."},
    {"what": "Taking the old field out of the projects' files", "why": "They are the owner's own settings, and the old field is passed over. The lead can take it out in the change that sets the text check."}
  ],
  "later": [
    {"what": "Removing a plugin's old versions", "why": "It is the only step that cannot be taken back, and nothing answers `in_use` before 07.5. It is a pull request of its own there."},
    {"what": "Removing the way that imports a provider's Python", "why": "Every machine and pin must have an Apex that answers by command first. See `later` of the phase's plan."}
  ]
}
---

## Goal
Apex can become TypeScript only when Plasma can start it, ask it and update it in that form. This part teaches Plasma that, before anything in Apex needs it. It also brings the few things that the factory needs from Plasma.

## Approach
Plasma's own repository, on the phase's branch there. Read `AGENTS.md` first: only the installed checkout writes, so everything is tested in a toy world. The rules of the phase's plan about TypeScript do not matter here. Those about tests do.

**Order.** An older Plasma refuses a plugin with a key that it does not know. So this part is merged and on every machine before Apex's manifest gets the new keys (ADR 0030). Until then everything works with the Apex of today, and each task has a case for it.

**The three new keys of `plasma-plugin.json`**, all optional:

| Key | What it is | Without it |
|---|---|---|
| `node` | the lowest version of Node that the plugin needs, one text such as `"24.12.0"` (`^\d+\.\d+(\.\d+)?$`) | nothing is asked |
| `judge` | the command that answers about a tag catalogue and paths | the guard imports the provider's Python, as today |
| `in_use` | the command that prints the versions somebody uses. It is accepted and checked now, and does nothing before 07.5 | the same |

**Two shapes for what a plugin needs:** a table of programs with their versions, or one key for Node. The key. With a table a manifest could name any program, and Plasma would start it.

Removing old versions is not here. It is a pull request of its own beside 07.5.

### T1: starting a plugin's command, and the Node it needs
- `_ask` takes the plugin's folder in place of its name, and picks the program by the ending of the file: Node for `.ts`, `.mjs` and `.js`, Python for every other one, also one without an ending such as `bin/apex`. When Node is missing the answer starts with `NOT RUN` and names it.
- `_load` takes the folder that it reads, so that an unpacked version can be read before it is pinned or linked. `_script_error` and `_permission_rules`, which it calls, look in the linked folder today and take the folder too. `load(name)` stays as it is for all others.
- The three keys are read and checked in `_load`. The check of a command, a loop over `catalogue` and `busy` there today, becomes one function for all four commands. T2 uses it too.
- Node is found with `sysutil.which` and asked `--version`. The numbers are compared, not the texts.
- It is asked after a version is unpacked and before the pin or the link moves. When Node is missing or too old, a line with `!` says which plugin, which version it needs and what was found:

| Where | What stays |
|---|---|
| `move_pin`, to a new version | the pin and the link. The version that was just unpacked is removed again |
| `plasma plugin add` | the same, and the command refuses with exit 1 |
| `ensure`, and a pin that came with the stack | the link stays on the older version. The new one is pinned already, so it stays on disk, unlinked |

- Today a plugin that does not move sends the whole update back (`everything` in `plasma/update.py`). So `move_pin` keeps its codes 0 and 1 and gives a named constant of `plugins.py`, `STAYS`, when Node is missing. Its two callers turn that into 1 themselves, by name and never by joining bits, so no other exit code can come out. Nothing goes back, the rest of the update goes on, and it ends with 1.
- An unpacked version whose manifest cannot be read is treated as today: this task asks about Node only when it can read the key. `plugin add --edit` links a person's own checkout as today and prints the line with `!`, without refusing. Only what this same call unpacked is removed again.
- A doctor row `plugin node` (`CHECKS` in `plasma/cli.py`). It looks at the linked version and at a pinned one that is not linked: PASS with the number of plugins looked at, FAIL with the way to repair it, SKIP when none of them has the key. It joins `APART` in `plasma/update.py`, or its change from SKIP to FAIL would send the whole update back.
- `toolchain.check` in `plasma/toolchain.py` gives "FAIL missing" today for a pinned plugin that is unpacked and not linked, and `toolchain --fix` then ends with 1, which stops every later step of the update of the tools (the libraries, the online skills, the lock). A plugin that only waits for its Node is a WARN there that says so; the FAIL is the row `plugin node`. The case goes into `tests/test_toolchain.py`, because the program in `tests/test_update_move.py` is a stand-in whose `--fix` always works.
- The guide gets the section of that row, and explains the three keys and which file runs with which program.
- `everything_moves` in `tests/test_update_move.py` already updates twice, with a plugin of today's form. The same is done with one of the new form, whose `busy` is a `.ts` file. This test blocks the merge: the update checks a new version with `skills`, `sync` and `doctor` and never runs its own next update, so a fault there would reach the machines.

Done when the three test files pass on Windows and Linux.

### T2: the guard asks instead of importing
- With a `judge` key, `plasma guard` writes its question to a file and runs `<judge> --ask FILE` through `_ask`, with the provider's folder. The guide of Apex has the form (07.1, task 5).
- `find_provider` reads the raw manifest and checks only `gate`. It now checks `judge` too, with the function that `catalogue` and `busy` go through (T1).
- It asks at most twice for a repository. Once for everything: the catalogue, which is always sent, the tracked paths, the patterns of `protected_paths`, and as a path each of those without a wildcard that has no file yet. Once more to check the catalogue, when it changed it.
- The question can be large: the built command needs about 10 ms for each file today, so `_ask` takes the time limit from its caller, and the guard gives it 120 seconds. (Apex builds each pattern once from the next correction of 07.1 on, which makes it about ten times faster.)
- No answer, or one in another form, is a `GuardError` with the command's own words. It is never an empty catalogue.
- `gate_files` goes: its result is used only for a number in a text, and it cannot read TypeScript. That the script, the workflow and the catalogue are files is checked by `gate_error` already.
- Without the key the import stays as it is.

Done when the tests pass with both forms, and the dry-run on one real repository was compared before and after. The lead runs it a third time before the pull request, in a toy home with a copy of Apex's phase branch whose manifest has `judge`: the catalogue must be the one that the import gives. Without that nobody would have asked the real command before the merge.

### T3: the settings
- `document()` in `plasma/plugins.py`: `factory` joins `PASSED_ON` and is written only when the project or the machine sets it. `factory_branch` and `ui_bugs` go.
- `plasma/lib.py`: the fields `factory` and `factory_ui_bugs` go from `PROJECT_FIELDS`, `SHARED_FIELDS` and `PROJECT_CHOICES`. Four project files still hold `factory: "off"`. They must be read as before and give no new line in the dry-run, so `unknown_fields` passes over these two old names.
- A file that a team shares is stricter: a field outside `SHARED_FIELDS` is refused, and the project's sync stops. So `shared_fields` passes over the two old names. Every other unknown field is refused as before.
- The control in `tests/test_lib.py` that takes the row `factory` out needs another field as its example. The loop in `tests/test_bots.py` has a special case for it that goes.
- The guide says how to set the factory of a project (`plugin_settings.apex.factory`) and points to Apex's guide for the keys.
- Quote each kind of changed line of the dry-run in the commit message, as rule 2 of `AGENTS.md` asks.

Done when the tests pass, and the dry-run before and after was compared.

### T5: the rule, the README, and what the owner reads before the merge
- `AGENTS.md`, "An orchestrator's scope": the label `factory`, set on the owner's word, is their yes to what the issue says, and the factory may then plan, build and open a pull request for it. An agent only suggests `factory`, `needs-choice` or `needs-steering`. A comment is still no yes.
- **Room.** `AGENTS.md` and the owner's local file together have 23,928 of the 24,000 bytes that `plasma doctor` allows. So the exception must take the place of other words. Say the same rule in fewer words in that section. Do not cut a rule. The file keeps LF, since CRLF alone would take it over the limit.
- `README.md`: the paragraph on the factory drops the container, the list of mechanical changes and the branch of its own, and says that it is being built. `factory-issue` goes from the list of what exists. "Planned, not built" keeps the factory and the weekly improvement.
- **The text of the pull request,** in the report of this task. It says:
  1. what changes on the owner's machines;
  2. which machines need the update: every one that has Plasma, before Apex's pull request after 07.4 is merged;
  3. how it is taken back: by a revert, until Apex's manifest gets a new key (the merge after 07.4). After that first a pull request in Apex that takes the new keys out of its manifest (they are optional, and until 07.8 the Python is still there), then the revert here. Both arrive by a normal `plasma update`. Pinning an older Apex does not do it: the pin follows the newest version, and the update moves the plugins before the engine, so it would send itself back.
- The rule in `AGENTS.md` says that it holds once the factory is installed: its labels are made in 07.4.

This task is last and blocking, because it leaves the pull request ready and the owner's step follows: they merge it and run `plasma update` on every machine.

Done when the command passes, and `tests/test_readme_homes.py`, `tests/test_instruction_doctor.py` and `python3 bin/plasma lint --all` pass.

## Size
Normal, four tasks. It is more than the three functions that the maps counted, because the settings and the rule are here too: one critical pull request for the owner in place of two.
