# Status: 09-apex-for-bots

Closed: 2026-12-29
Merged: pull request 619 here and two pull requests in the stack; the result lives in those and in the guide.
Pull requests: 619

## Now
Nothing: the heal is closed.

## Done
- What a bots file takes of a plugin, and the plugin in the first chat of a new folder: pull request 619.
- When to use it, in the skill about working with other agents, and the line that switches it on: two pull requests in the stack.
- Which chat has the plugin, tried in a toy home with the real Apex and a real Claude Code: a file written by the start hook alone, the second chat; with the install command, the first. A second sync changes nothing; after an uninstall the plugin is gone and an older folder is byte for byte as before.
- Six requests (heal, discuss, catch-up, execute, recap, where something stands) in a toy agent's folder, once with no project named and once with one: no file was written in the agent's folder in any of the twelve. The commands themselves end there with "not in a git repository: ... (run apex inside the project's checkout)", so Apex needs no change. With a project named each worked in it.
- Cost: 3,290 characters (some 800 tokens) in the first request of each chat, the descriptions of the 12 agents. The list of skills was at its limit already and does not grow: the 8 skills of Apex take 1,469 characters from the descriptions of others.

- Read by two Claude reviewers, one of them only for what can go, then as a whole by a model of another vendor, then again at the last commit. No blocker. Two faults of ordinary use came out of it and are fixed: an update asked the bots' plugins whether they are busy, and on Windows a sign in the installer's error text could end the sync.

## Turned down, with the reason
- The plugin in the first chat of a folder made again under the name of a deleted one: Claude Code still knows the path and installs nothing. It is there from the second chat; forcing it costs more than the case is worth.
- A line in Apex's skills for a chat outside a project: the command's own message was enough in each try.

## Blocked
Nothing: every pull request is merged.
