---
{
  "size": {"tag": "small", "parts": 1, "agents": 1},
  "criteria": [
    {"id": "C1", "text": "The two unused files and the test of the first are gone, and so are the unused names", "measure": "git grep -nE 'data_history_homes|test-harness-metrics|WORKFLOW_TOOLS|toy_measure_store|world\\.settings' prints nothing"},
    {"id": "C2", "text": "What ran before gives the same answer", "measure": "python3 scripts/sync/test_relink_skills.py and python3 tests/test_live_check.py exit as they do on the base, and the engine suite is green in CI"},
    {"id": "C3", "text": "The change is a deletion", "measure": "git diff --shortstat origin/master...HEAD shows at least 850 lines removed and at most 15 added"}
  ],
  "tasks": [
    {
      "id": "T1",
      "part": 1,
      "type": "refactor",
      "wave": 1,
      "files": [
        "scripts/maintenance/data_history_homes.py",
        "scripts/maintenance/test_data_history_homes.py",
        "scripts/metrics/test-harness-metrics.mjs",
        "scripts/metrics/harness-metrics.mjs",
        "scripts/bench/auto_mode.py",
        "scripts/dev/live_check.py",
        "scripts/sync/relink_skills.py",
        "plasma/world.py",
        "tests/sandbox.py"
      ],
      "depends_on": [],
      "tests": [
        {"run": "python3 scripts/sync/test_relink_skills.py", "measures": "the skill links are made and removed as before, with the settings read from the one place", "red": "with common_skills made to read no settings: the common skills are missing from the links"},
        {"run": "python3 tests/test_live_check.py", "measures": "the script still builds and removes its toy home", "red": "with the removal taken out: the toy home is still there"}
      ],
      "size": "small",
      "ui": false,
      "tags": []
    }
  ],
  "not_built": [
    {"what": "A new wrapper that runs test-harness-metrics.mjs", "why": "pull request 372 decided against it"}
  ],
  "later": [
    {"what": "default_jobs and found in plasma/testgroup.py", "why": "the file is critical at the gate and goes with its other repair"}
  ],
  "security_review": false
}
---

## Goal
About 890 lines that nothing runs or reads leave the engine.

## Approach
One task, deletions only. Before each deletion, grep the whole tree again for the name, strings and documents included; a caller that turns up stops that deletion and is reported.

1. Delete `scripts/maintenance/data_history_homes.py` and `scripts/maintenance/test_data_history_homes.py`.
2. Delete `scripts/metrics/test-harness-metrics.mjs`. In `scripts/metrics/harness-metrics.mjs` drop the import `resolve`, which is never used.
3. `scripts/bench/auto_mode.py`: drop `WORKFLOW_TOOLS`, which nothing reads.
4. `plasma/world.py`: drop `World.settings()`, which returns `lib.settings()`. Its one caller, `common_skills` in `scripts/sync/relink_skills.py`, calls `lib.settings()`; its `world` parameter stays while callers pass it.
5. `tests/sandbox.py`: drop `toy_measure_store`, which has no caller.
6. `scripts/dev/live_check.py`: call `sysutil.rmtree` where `_rmtree` is called and delete `_rmtree` and the `stat` import if nothing else uses it (the copy swallows every error, so the warning written for a folder that stays can never be printed); drop the two `or os.path.join(...)` halves behind `_write`, which always returns a path; delete the block at the end that always prints two sentences about one past day.

## Size
Nine files, one idea, one executor.
