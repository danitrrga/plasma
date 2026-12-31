# What was tried in T3 Code

Two trials on 2026-12-31 with T3 Code 0.1.18 (`pingdotgg/t3code`, MIT) on Windows 11, in throwaway repositories, with small Claude agents. Its source was read at commit `317b7f89`. Everything the trials made was deleted afterwards. The study is danitrrga/apex issue 138.

## Tried

| # | Question | Result |
|---|---|---|
| 1 | Can a script start an agent and answer its question? | Yes. `t3 thread start --wait` ended with exit code 2 when the agent asked (32 s). The answer went in with `t3 thread send`, and the work was done 3 s later. |
| 2 | Can a script stop an agent? | Yes, with the MCP tool `t3_thread_interrupt`. The commands have no stop. |
| 3 | Does the same start sent twice make two agents? | No: one thread, with one `clientRequestId` through the MCP tool `t3_thread_launch`. The commands have no such number. No agent ran in this trial. |
| 4 | Can an agent work in a worktree made by us? | Yes, through `t3_thread_launch` with `existing_worktree`. The commands cannot. Two agents ran at once in two such worktrees. |
| 5 | What happens when the server is killed while a question waits? | The question was still there after the restart, and the answer was taken. The agent's process had ended with the server. |
| 6 | Are the used Claude limits known? | Yes: `t3 usage limits` gives the 5 hours and the week. |
| 7 | Do the user's own hooks run? | Yes, seen in the transcript. By the source, the settings and skills of the user and of the project load too. |
| 8 | Does an approved card show in the chat? | Yes, unchanged, with sample data, by the agent's tool `html_render`. |
| 9 | Does the approved sidebar show beside the chat? | Yes, unchanged, with sample data, by the agent's tool `preview_open` from a small local server. T3 Code first downloaded a browser of about 130 MB. In the web version the page is a little soft, because it comes as a stream. Each thread has its own panel. |
| 10 | Does a rule hide T3 Code's own tools from a Claude agent? | Yes. Without it an agent was offered 93 tools, some of them for pull requests. With `permissions.deny: ["mcp__t3-code"]` in the workspace's `.claude/settings.local.json` it was offered none. No GitHub tool was called. The rule also hides the tools of rows 8 and 9, so the chat that leads needs a narrower one. |
| 11 | Does Gemini run? | Not without a sign-in of its own in T3 Code. None was made. |

## Not tried
- Stopping the server in the middle of a turn, and refusing a permission.
- T3 Code without a GitHub login on the machine.
- Long runs, and more than two agents at once.
- Linux, macOS and T3 Code's desktop app.
- Gemini and Codex as agents.
- Real data in the cards and the sidebar, and a click in the sidebar.
- The decision page.

## Good to know
- For a trial, `T3CODE_HOME` puts its data in a folder of its own, and `T3CODE_TELEMETRY_ENABLED=false` turns its reports off. It still makes two folders of its own in the temporary folder.
- `T3CODE_THREAD_ID` is set for an agent, so a command can tell that it runs in T3 Code.
- The documents are ahead of the released version: `--local` is described and was refused by 0.1.18.
- A start needs the model named when the project has no default one.
- T3 Code keeps its checkpoints as git refs under `refs/t3/`.
- The source file behind its thread commands changed 32 times in December.
