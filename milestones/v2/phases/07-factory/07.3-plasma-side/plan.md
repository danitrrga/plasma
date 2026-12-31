---
{
  "size": {"tag": "small", "parts": 1, "agents": 2},
  "criteria": [
    {"id": "C1", "text": "What a project sets for the factory reaches Apex, and the switches that nothing reads are gone.", "measure": "`python3 tests/test_plugins.py` and `python3 tests/test_framework_sync.py` exit 0. The dry-run of `plasma sync` before and after differs in each project's `.claude/apex.json` only: the lines `factory_branch` and `ui_bugs` go, and the table `factory` is there only where the project sets it."},
    {"id": "C2", "text": "An update cleans the versions of a plugin that nobody uses, and never one that a thread or an open chat still needs.", "measure": "The cases `old versions` of `tests/test_plugins.py`: of five versions the one in use, the one before it and the one that is marked stay. With the mark ignored the test fails."},
    {"id": "C3", "text": "An agent that works on Plasma reads one rule about who may start work, with the factory in it, and a new user reads what the factory does today.", "measure": "`wc -c < AGENTS.md` is at most 18996, so that with the owner's local file it stays under the limit of `plasma doctor`. The reviewer reads `AGENTS.md` and the README and looks for a sentence that says the opposite of `context.md`; one found fails this."}
  ],
  "tasks": [
    {
      "id": "T1",
      "part": 3,
      "type": "feature",
      "wave": 1,
      "files": ["plasma/plugins.py", "plasma/lib.py", "tests/test_plugins.py", "tests/test_lib.py", "tests/test_framework_sync.py", "tests/test_bots.py", "docs/agent-guide.md"],
      "depends_on": [],
      "tests": [
        {"run": "python3 tests/test_plugins.py", "measures": "the table `factory` of a project's `plugin_settings` in the file that Apex reads, and that nothing is written without it", "red": "on today's code: `factory of the written file = {'ui_bugs': False}, want {'threads': 1}`, and sync prints that it does not pass `factory` on"},
        {"run": "python3 tests/test_lib.py", "measures": "that a project file which still holds the old field `factory: \"off\"` is accepted and changes nothing", "red": "with the field refused instead of ignored: `project_error(factory off) = 'factory is not read any more', want None`, which would stop the sync of four projects"},
        {"run": "python3 tests/test_plugins.py", "measures": "that a file which a team shares and that still holds `factory` or `factory_ui_bugs` is read, with the two passed over", "red": "with the two only taken out of the list: `the shared file sets factory, which it may not`, and that project gets no sync"}
      ],
      "size": "normal",
      "ui": false
    },
    {
      "id": "T2",
      "part": 3,
      "type": "feature",
      "wave": 2,
      "files": ["plasma/plugins.py", "plasma/update.py", "tests/test_plugins.py", "docs/agent-guide.md"],
      "depends_on": ["T1"],
      "tests": [
        {"run": "python3 tests/test_plugins.py", "measures": "which versions of a plugin an update removes: the one in use, the one before, a marked one, one whose mark is of a dead process, and a folder that is no version", "red": "with the mark ignored: `version b (a thread uses it) = removed, want kept`; with every folder taken: `the folder notes = removed, want kept`"}
      ],
      "size": "normal",
      "ui": false
    },
    {
      "id": "T3",
      "part": 3,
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
    {"what": "A new key in the plugin's manifest for the versions it uses", "why": "An older Plasma refuses a plugin with a key it does not know. A file beside the version's folder does the same without an order of releases."},
    {"what": "A doctor row for the factory", "why": "Plasma names no plugin (ADR 0023). `apex factory status` says how it is."},
    {"what": "Taking the old field out of the projects' files", "why": "They are the owner's own settings, and an unknown field is ignored. The lead can take it out in the change that sets the text check."}
  ],
  "later": []
}
---

## Goal
Plasma writes the settings that Apex reads, updates Apex, and holds the rule about who may start work. All three have to know the factory before it can run here for real.

## Approach
Three tasks in Plasma's own repository, on the phase's branch there. The settings and the texts go side by side. The cleaning comes after the settings, because both change `plasma/plugins.py`. Read `AGENTS.md` first: only the installed checkout writes, so everything is tested in a toy world.

Its pull request goes first at the end of the phase: `plasma/lib.py` makes it critical, so the owner merges it. Until then Apex uses its own defaults, and nothing breaks in either order.

**Two shapes for a version in use.** Either the manifest gets a command that lists the versions, or the plugin leaves a file `<commit>.in-use` beside the version's folder. The file. Plasma stays free of any plugin's name, and an older Apex that writes none is treated as today.

### T1: the settings
- `document()` in `plasma/plugins.py`: `factory` joins `PASSED_ON` and is written only when the project or the machine sets it. `factory_branch` and `ui_bugs` go.
- `plasma/lib.py`: the fields `factory` and `factory_ui_bugs` go from `PROJECT_FIELDS`, `SHARED_FIELDS` and `PROJECT_CHOICES`. Four project files still hold `factory: "off"`; a field that is not in the list is ignored, and that must stay so.
- A file that a team shares is stricter: a field outside `SHARED_FIELDS` is refused, and the project's sync stops. So `shared_fields` passes over the two old names, without a word and without using them. Every other unknown field is refused as before.
- The control in `tests/test_lib.py` that takes the row `factory` out needs another field as its example. The loop in `tests/test_bots.py` has a special case for it that goes.
- The guide: the sentence about the ignored fields, that the two old names may go from a shared file at any time, and how to set the factory of a project (`plugin_settings.apex.factory`). The keys are explained in Apex's guide; point there.
- Quote each kind of changed line of the dry-run in the commit message, as rule 2 of `AGENTS.md` asks.

Done when the tests pass, and the dry-run before and after was compared.

### T2: cleaning old versions
- At the end of an update that went well, and of `plasma plugin update`, the folders under `data/plugins/<plugin>/` are looked at. Three stay: the version in use, the one before it (open chats still read their files from it, and going back needs it), and each with a file `<commit>.in-use` beside it whose process is alive or whose text says `thread`. The rest is removed.
- Only a folder whose name is a commit of 40 letters and digits is ever touched. One that cannot be removed, because a file is open on Windows, is named and left for the next time.
- It says how many it looked at, removed and kept.
- An update that went back removes nothing.

The form of the file, which the fourth part writes: one line, `thread <id>` or `pid <number> <start>`.

Done when the test passes on Windows and Linux.

### T3: the rule and the README
- `AGENTS.md`, "An orchestrator's scope": the label `factory`, set on the owner's word, is their yes to what the issue says, and the factory may then plan, build and open a pull request for it. An agent only suggests `factory`, `needs-choice` or `needs-steering`, in the table of Apex's `Issues`. A comment is still no yes.
- **Room.** `AGENTS.md` and the owner's local file together have 23,928 of the 24,000 bytes that `plasma doctor` allows. So the exception must take the place of other words. Say the same rule in fewer words in that section; do not cut a rule.
- `README.md`: the paragraph of the factory says what it does now (a labelled issue, a pull request or a question, the owner merges until they switch it), with no container, no list of mechanical changes and no branch of its own. `factory-issue` goes from the list of what exists. "Planned, not built" keeps the weekly improvement.

Done when the command passes, and `tests/test_readme_homes.py`, `tests/test_instruction_doctor.py` and `python3 bin/plasma lint --all` pass.

## Size
Small, three tasks. The phase as a whole is big and has a post-mortem, which decides about the security review for this part too.
