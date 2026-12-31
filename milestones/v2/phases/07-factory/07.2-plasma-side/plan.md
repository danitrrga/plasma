---
{
  "size": {"tag": "normal", "parts": 1, "agents": 2},
  "criteria": [
    {"id": "C1", "text": "Plasma works with a plugin whose commands are not Python, and with today's Apex as before.", "measure": "`python3 tests/test_plugins.py`, `python3 tests/test_pr_guard.py` and `python3 tests/test_framework_tags_row.py` exit 0, each with a toy plugin of the new form and one of the old. The dry-run of `plasma guard` against the installed Apex is the same before and after, but for the count of files in the text of the pull request."},
    {"id": "C2", "text": "A machine that lacks a program which a plugin needs keeps the plugin's older version, and the person reads which program and version is missing.", "measure": "The case `needs` of `tests/test_plugins.py`: without Node the pin and the link stay, one line names Node and the version, and the rest of the update goes on. `plasma doctor` has a row for it that fails with the way to repair it."},
    {"id": "C3", "text": "What a project sets for the factory reaches Apex, and the switches that nothing reads are gone.", "measure": "`python3 tests/test_framework_sync.py` exits 0. The dry-run of `plasma sync` before and after differs in each project's `.claude/apex.json` only: the lines `factory_branch` and `ui_bugs` go, and the table `factory` is there only where the project sets it."},
    {"id": "C4", "text": "An update removes a plugin's old versions only when the plugin says that nobody uses them.", "measure": "The cases `old versions` of `tests/test_plugins.py`: of five versions the one in use, the one before it and each that the plugin names stay. A plugin that does not answer, or cannot say it, loses nothing."},
    {"id": "C5", "text": "An agent that works on Plasma reads one rule about who may start work, with the factory in it, and a new user reads nothing about the factory that is not true.", "measure": "`wc -c < AGENTS.md` is at most 18996, so that with the owner's local file it stays under the limit of `plasma doctor`. The reviewer reads `AGENTS.md` and the README and looks for a sentence that says the opposite of `context.md`. One found fails this."}
  ],
  "tasks": [
    {
      "id": "T1",
      "part": 2,
      "type": "feature",
      "wave": 1,
      "files": ["plasma/plugins.py", "plasma/update.py", "plasma/cli.py", "tests/test_plugins.py", "tests/test_framework_tags_row.py", "tests/test_update_move.py", "docs/agent-guide.md"],
      "depends_on": [],
      "tests": [
        {"run": "python3 tests/test_plugins.py", "measures": "with which program a plugin's command is started, the three new keys of the manifest, and a plugin whose need is not met", "red": "on today's code: `busy of a .ts plugin = SyntaxError from Python, want its lines`, and `unknown manifest key needs`; with the need asked after the link moved: `plugins/toy points at the new version, want the old one`; with the refusal treated as a failure, as today: `the whole update went back, want the other plugin moved`"}
      ],
      "size": "normal",
      "ui": false
    },
    {
      "id": "T2",
      "part": 2,
      "type": "feature",
      "wave": 2,
      "files": ["plasma/guard.py", "tests/test_pr_guard.py", "tests/test_tags_catalogue.py", "tests/sandbox.py"],
      "depends_on": ["T1"],
      "tests": [
        {"run": "python3 tests/test_pr_guard.py", "measures": "that the guard gets the same catalogue, tags and covered paths from the plugin's command as from its Python, and refuses when the command gives no answer", "red": "on today's code: `GuardError: the library folder src holds 0 package(s)`; with a failed command read as an empty catalogue: `the guard wrote a catalogue with 0 tags, want refused`"}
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
      "id": "T4",
      "part": 2,
      "type": "feature",
      "wave": 3,
      "files": ["plasma/plugins.py", "plasma/update.py", "tests/test_plugins.py", "docs/agent-guide.md"],
      "depends_on": ["T3"],
      "tests": [
        {"run": "python3 tests/test_plugins.py", "measures": "which versions of a plugin an update removes: the one in use, the one before, one that the plugin names, a plugin without an answer, and a folder that is no version", "red": "with no answer read as nobody: `version b (the plugin did not answer) = removed, want kept`; with every folder taken: `the folder notes = removed, want kept`"}
      ],
      "size": "normal",
      "ui": false,
      "review": "blocking"
    },
    {
      "id": "T5",
      "part": 2,
      "type": "feature",
      "wave": 1,
      "files": ["AGENTS.md", "README.md"],
      "depends_on": [],
      "tests": [
        {"run": "git grep -q 'needs-choice' -- AGENTS.md && ! git grep -q 'factory-issue' -- README.md && test $(wc -c < AGENTS.md) -le 18996", "measures": "that the rule names the labels, that the README no longer lists a skill which is gone, and that `AGENTS.md` did not grow", "red": "today: exit 1, `AGENTS.md` does not name `needs-choice` and the README lists `factory-issue`. With the exception added and nothing taken out: exit 1 at the size"}
      ],
      "size": "small",
      "ui": false
    }
  ],
  "not_built": [
    {"what": "Installing Node", "why": "Plasma does not need it. The message says what is missing, and the person installs it as they like."},
    {"what": "A doctor row for the factory", "why": "Plasma names no plugin (ADR 0023). `apex factory status` says how it is."},
    {"what": "A way for a plugin to say which Plasma it needs", "why": "It is needed once, after this part, and the owner's step covers it. A second case would bring it."},
    {"what": "Taking the old field out of the projects' files", "why": "They are the owner's own settings, and the old field is passed over. The lead can take it out in the change that sets the text check."}
  ],
  "later": [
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
| `needs` | a table of a program to its lowest version, such as `{"node": "24.12.0"}` | nothing is asked |
| `judge` | the command that answers about a tag catalogue and paths | the guard imports the provider's Python, as today |
| `in_use` | the command that prints the version folders somebody uses, one on each line | no old version is removed |

**Two shapes for a version in use:** a file that the plugin leaves beside the version's folder, or a command that Plasma asks. The command, as for `busy`. The plugin decides by its own state, and a file that a dead program left behind cannot keep a folder for ever.

### T1: starting a plugin's command, and what a plugin needs
- `_ask` picks the program by the ending of the file: Node for `.ts`, `.mjs` and `.js`, else Python as today. Node is found by its full path. When it is missing the answer starts with `NOT RUN` and names it.
- The three keys are read and checked in `_load`, commands as `catalogue` and `busy` are.
- `needs` is asked after a version is unpacked and before the pin or the link move. When it is not met, the pin and the link stay, a line with `!` says which program and version is missing and what was found, and the rest of the update goes on. `plasma plugin add` refuses in the same words.
- Today a plugin that does not move sends the whole update back (`everything` in `plasma/update.py`). So "stays, because a need is not met" gets an answer of its own there: nothing goes back, and the update ends with 1 and the line.
- A pin can also arrive with the stack from another machine. Then `ensure` installs it. It asks the same question, and leaves the link on the older version.
- A doctor row `plugin needs`: PASS with the number of plugins looked at, FAIL with the way to repair it, SKIP when no installed plugin has a need. It gets its section in the guide.
- The guide explains the three keys, those that T2 and T4 use included.

Done when the three test files pass on Windows and Linux.

### T2: the guard asks instead of importing
- With a `judge` key, `plasma guard` writes its question to a file and runs `<judge> --ask FILE`. The guide of Apex has the form (07.1, task 5). It gets everything in one or two calls, not one for each file.
- No answer, or one in another form, is a `GuardError` with the command's own words. It is never an empty catalogue.
- `gate_files` goes: its result is used only for a number in a text, and it cannot read TypeScript. That the script, the workflow and the catalogue are files is checked by `gate_error` already.
- Without the key the import stays as it is.

Done when the tests pass with both forms, and the dry-run on one real repository was compared before and after.

### T3: the settings
- `document()` in `plasma/plugins.py`: `factory` joins `PASSED_ON` and is written only when the project or the machine sets it. `factory_branch` and `ui_bugs` go.
- `plasma/lib.py`: the fields `factory` and `factory_ui_bugs` go from `PROJECT_FIELDS`, `SHARED_FIELDS` and `PROJECT_CHOICES`. Four project files still hold `factory: "off"`. They must be read as before and give no new line in the dry-run, so `unknown_fields` passes over these two old names.
- A file that a team shares is stricter: a field outside `SHARED_FIELDS` is refused, and the project's sync stops. So `shared_fields` passes over the two old names. Every other unknown field is refused as before.
- The control in `tests/test_lib.py` that takes the row `factory` out needs another field as its example. The loop in `tests/test_bots.py` has a special case for it that goes.
- The guide says how to set the factory of a project (`plugin_settings.apex.factory`) and points to Apex's guide for the keys.
- Quote each kind of changed line of the dry-run in the commit message, as rule 2 of `AGENTS.md` asks.

Done when the tests pass, and the dry-run before and after was compared.

### T4: cleaning old versions, and the owner's step after this part
- At the end of an update that went well, and of `plasma plugin update`, the folders under `data/plugins/<plugin>/` are looked at. The version in use, the one before it (going back needs it, and open chats may still read from it) and each that the plugin's `in_use` command prints stay. The rest is removed.
- Only a folder whose name is a commit of 40 letters and digits is ever touched. One that cannot be removed, because a file is open on Windows, is named and left for the next time.
- It says how many it looked at, removed and kept. An update that went back removes nothing.
- This task is blocking, because the owner's step follows: they merge this part and run `plasma update` on every machine before 07.3 changes Apex's manifest. The report of the part shows it.

Done when the test passes on Windows and Linux.

### T5: the rule and the README
- `AGENTS.md`, "An orchestrator's scope": the label `factory`, set on the owner's word, is their yes to what the issue says, and the factory may then plan, build and open a pull request for it. An agent only suggests `factory`, `needs-choice` or `needs-steering`. A comment is still no yes.
- **Room.** `AGENTS.md` and the owner's local file together have 23,928 of the 24,000 bytes that `plasma doctor` allows. So the exception must take the place of other words. Say the same rule in fewer words in that section. Do not cut a rule.
- `README.md`: the paragraph on the factory drops the container, the list of mechanical changes and the branch of its own, and says that it is being built. `factory-issue` goes from the list of what exists. "Planned, not built" keeps the factory and the weekly improvement.

Done when the command passes, and `tests/test_readme_homes.py`, `tests/test_instruction_doctor.py` and `python3 bin/plasma lint --all` pass.

## Size
Normal, five tasks. It is more than the three functions that the maps counted, because the settings, the cleaning and the rule are here too: one critical pull request for the owner in place of two.
