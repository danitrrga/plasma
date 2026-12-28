# Heal: 09-apex-for-bots

## Purpose
An agent with a folder of its own (a bot of a chat program) cannot use Apex: a bots file is told to list no plugin that asks for a settings file, an ignore block or worktrees, and Apex asks for all three. The owner chose to switch the plugin on inside the bots, not only to describe it to them.

## Extent
- In: what a bots file takes of a plugin (skills, commands and agents, nothing its manifest asks of a project); the plugin in the first chat of a new folder; what the commands do in a folder without a repository, and with a project named; what the list costs in each chat; the guide.
- Out: the habit (which project, which chat) is a skill of the stack, in a pull request there; Codex and agy; a setting for each bot; switching off single skills of a plugin.
- If it grows past this, stop and say so.

## Decisions
- One place says what a bots file takes of a manifest. No new field, no new switch: listing the plugin is the switch.
- The first chat: a settings file the start hook writes comes too late for plugins. `claude plugin install NAME@NAME --scope local`, run by the same hook in the folder that has just got its first setup, is loaded before the first message. Tried in a toy home.

## Growth
What would grow the system beyond the problem is not done here: it becomes a phase, or a milestone if it is big enough.
