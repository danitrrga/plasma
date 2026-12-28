# What Apex had for the factory, and took out

On 2026-12-28 the owner decided that the factory is built fresh one day. Apex never ran one, so the parts that stood ready for it went out of Apex on 2026-12-29 (danitrrga/apex, pull request 97 and the one after it). The plans in this folder still name them. Read those names as history, not as something to call.

## Gone

- `--plane factory` and `--unattended` of `apex wave new`, `wave run` and `wave report`. They started the same workers as a normal run. They left out the check for Orca, took another limit of workers at once, and turned a worker's question into a failure.
- The second table in `data/stages.json`, the stages of a job, and the code that chose between the two tables.
- The skill `factory-issue`. What makes a good issue is kept in `issues-a-factory-can-build.md`, in the heal `02-marshal-v2-adoptions`.
- `execute retake <KEY>`, which took back a job the factory returned, with `apex plan brief --diff` and `apex worktree phase --branch`, which only it used.
- The settings `project.factory_branch` and `factory.ui_bugs`, `apex verify --dir`, and the switch `APEX_FACTORY_CONTAINER` of `apex walk`.
- The critiques of a plan with nobody there, below.

## The critiques of a plan with nobody there

`apex plan brief <phase> <step> --unattended` and `apex plan status <phase> <step> --unattended` let the pre-mortem, the plan and the post-mortem run one after the other with no person to ask. It worked, and it is worth reading before this is built again:

- The brief told the agent that nobody can be asked: it decides, and says what it assumed.
- Objections of the post-mortem went back to the planner by themselves, up to `critique_rounds_unattended` rounds (2 by default). After that the answer was `needs-owner`.
- An answer that sends the work back to the discuss was always `needs-owner`, with the reason the critique gave.
- A post-mortem that says `ok` was still `needs-owner` when its section "Needs from the owner before executing" held anything, or was missing.

How it was tested: `tests/test_plan_cli.py` ran each answer of each step in both ways, with somebody there and with nobody there, and the limit of rounds with the values 1, 2 and 3. Three faults were planted once and seen to fail: a status without the limit, a return to the discuss that did not become `needs-owner`, and an `ok` whose open needs nobody read. The code and its tests are in the history of danitrrga/apex, in `lib/apex/plan_step.py` at commit `fa4452f`.
