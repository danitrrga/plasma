# The waiting time of `plasma update`

Read at master `de658905`, mise 2026.12.6 (windows-x64), on 2026-12-28. **Checked** means a command was run or the source was read. **Inferred** is marked. mise's sources are read at its tag: `M/` stands for `https://raw.githubusercontent.com/jdx/mise/v2026.12.6/`.

## 1. mise's own waiting time

All checked.

| Question | Answer | Source |
|---|---|---|
| Setting and variable | `minimum_release_age`, `MISE_MINIMUM_RELEASE_AGE` | `M/settings.toml:2394-2425` |
| Pinned version | `v2026.12.6` | `install.sh:15`, `install.ps1:20` |
| Default when unset | 24 hours, for every backend | `M/src/install_before.rs:13`, `M/docs/security.md:679` |
| Values | a duration (`1d`, `7d`, `6mo`) or a date | `M/settings.toml:2398-2400` |
| Filters `mise latest` | yes | table below |
| Filters `mise install NAME@EXACT` | no: "Exact versions such as `node@22.5.0` ... are not filtered" | `M/settings.toml:2414-2416` |

**The number needs its unit.** `MISE_MINIMUM_RELEASE_AGE=X mise latest claude` printed:

| X | Answer |
|---|---|
| `0`, `0d`, `0s` | 2.1.358 (off) |
| `1d`, `1 day` | 2.1.358 |
| `1`, `30`, `1.5d`, `abc`, `1D`, empty | `mise ERROR Invalid date or duration` |
| `-1d` | `mise ERROR duration must not be negative` |
| `36500d` | nothing at all, **exit 0** |

So plasma has to pass `"%dd" % days`. `resolve_tool` reports an empty answer as an error today (`plasma/update.py:174`).

**Tools whose answer differs by age today:**

| Tool | 0 | 1d | 7d | Newest released (UTC) |
|---|---|---|---|---|
| `npm:githits` | 0.49.0 | 0.48.0 | 0.47.0 | 2026-12-28 14:59 |
| `npm:hyperframes` | 0.10.80 | 0.10.79 | 0.10.58 | 2026-12-28 11:38 |
| `claude` | 2.1.358 | 2.1.358 | 2.1.353 | 2026-12-24 03:55 |

**Exact versions.** Both npm versions above are installed at their exact pin on this machine, hours after their release and with no variable set, so mise's 24-hour default did not stop them. `MISE_MINIMUM_RELEASE_AGE=1d mise install --dry-run npm:githits@0.49.0` said "already installed", which proves nothing more. For `npm:`, `pypi:` (`pipx:`) and `conda:` the waiting time also goes to the package manager for the tool's dependencies (`M/docs/security.md:685-688`, `M/src/backend/npm.rs:1789-1793`). `plasma toolchain --fix` passes no variable (`plasma/toolchain.py:385-397`), so those dependencies wait mise's 24 hours whatever plasma's number is.

**Backends.** A backend filters only versions it has a date for: `aqua`, `cargo`, `github`, `gitlab`, `go`, `npm`, `pypi` and most core tools (`M/docs/security.md:683-693`). A version without a date is not filtered: mise warns at install, and `mise latest` says nothing. All 29 mise tools of one real manifest had a date on every version. So did 10 more names tried (go, rust, java, ruby, terraform, deno and four npm packages). `http:` tools are not asked of mise (`plasma/update.py:290-291`). A version made from a git tag carries the commit's date, which whoever pushes can set (`M/docs/security.md:695-698`).

**Letting one tool through at once**, each tried on `npm:githits` with the setting at `1d`; each answered 0.49.0:
- the flag: `mise latest npm:githits --minimum-release-age 0s`
- the list: `MISE_MINIMUM_RELEASE_AGE_EXCLUDES=npm:githits` (or `npm:*`)
- the tool's own option `minimum_release_age = "0s"` in mise's config. Plasma writes an entry's `options` into that file (`plasma/toolchain.py:146-155`) and accepts this key (`toolchain.py:33,94`), so `"options": {"minimum_release_age": "0s"}` in `config/toolchain.json` should work with no new code (inferred: tried with a hand-written mise config in a temporary folder, not through plasma).

The order is flag, then tool option, then variable or setting. With a tool option of `7d` and the variable at `0`, the answer was 0.47.0.

Without any of these, a person can write the exact version into `config/toolchain.json` and run `plasma toolchain --fix`, since an exact version does not wait.

**Older mise.** The setting has this name since 2026.4.22, and `mise latest` honours it (as `install_before`) since 2026.4.17 (`M/CHANGELOG.md:9582-9595`, `:9812-9816`). `install.sh:83-89` keeps a mise that is already there, whatever its version. An older one would ignore the variable without a word (inferred).

## 2. What is held, and since when

Checked. `mise ls-remote NAME --json` gives `version` and `created_at` for each version:

```
{"version":"0.49.0","created_at":"2026-12-28T14:59:27.941Z","prerelease":false}
```

- The variable filters this list too, so it has to be asked with `0`.
- **Its last line is not always the latest version**: node ends in `27.0.0-alpha...`, python in `3.16.0a3`, rust in `stable`, ruby in `4.2-dev`. The name of the newest version has to come from `mise latest`, and the list gives only its date.
- The date formats differ: `...Z`, `...00.0Z` (node, ruby: the day only), and java without a zone. The first ten characters are the day in all of them.
- `mise ls-remote NAME` without `--json` warns on stderr `1 newer npm:githits release hidden by minimum_release_age`, without name or date. `mise latest` gives no hint.

Cost for 27 tools, six at once as in `update.py:43`:

| Question | Seconds, all tools together |
|---|---|
| `latest` at 0, empty cache (what is asked today) | 3.1 |
| `latest` at 1d after it | 1.1 |
| `ls-remote --json` at 0 after it | 2.7 |
| `latest` at 0 again | 0.6 |

One call alone takes 0.1 to 0.4 s once cached, and 1 to 2.5 s from Git Bash one after the other. Only tools with something newer need the second question, and only held ones the third.

## 3. pip libraries

Checked. The answer that `resolve_pip` already downloads (`plasma/update.py:223`) holds `upload_time_iso_8601` on every file, in `urls[]` (the newest release) and in `releases[VERSION][]` (all 163 of `requests`; 3 of them have no files). Example: `requests` 2.34.2, `2026-05-14T19:25:26.443000Z`. No new request is needed.

`resolve_pip` reads only `info.version` and `urls`. Holding the newest release takes a few lines. Falling back to the newest release that is old enough means walking `releases`, with its own handling of pre-releases, yanked files, wheels and `requires_python`.

pip libraries are looked at on Linux only (`update.py:282-283`).

## 4. Online skills and plugins

`resolve_archive` asks `git ls-remote REPO HEAD` and downloads the archive when the commit is new (`update.py:189-202`). `plugins.newest` asks the same and downloads nothing (`plasma/plugins.py:1400`).

Checked on one public skill repository:

| Source of the date | Extra cost | Notes |
|---|---|---|
| The archive's own file times | none, it is already downloaded | all 343 entries carried the commit's time, to the second |
| GitHub API `commits?per_page=100` or `&until=` | about 1 s each | 60 requests an hour without a key |
| GitHub API `activity?ref=main` | 0.7 s | every push with its time and the commit before and after; needs the branch name (`git ls-remote --symref`); shares the 60 |
| The feed `commits/HEAD.atom` | 0.9 s | about 20 commits |
| `git fetch --filter=tree:0 --shallow-since=...` | 1.6 s, 92 KB | needs a temporary repository; no API limit |

Asking for "the newest commit older than N days" has two traps:

- **It can go backwards.** A pin made today was at the repository's newest commit, `558baad3`. The newest commit older than one day was `c00d7366`, from the day before, so the update would have moved the pin back. A commit has no order that plasma can compare (`update.py:48`).
- **It can land inside a merged branch.** In this repository's own history, asking `git rev-list -1 --before` once for each day gave a commit that was never the head of master on 22 of 74 days. `--first-parent` or the `activity` list avoid it; `until=` has no such option (inferred: GitHub's answer was not compared on such a repository).

Holding the newest commit until it is N days old has neither trap: the pin stays or moves to the head. Its price is that a repository with a commit every day never moves, at any N of 1 or more, unless an update runs in a pause.

A commit's date is the committer's and can be set back by whoever pushes. Only the `activity` list has the time of the push.

**Plugins.** There is no archive before the move, so the date costs a new request. The code would also need to know which plugin is Apex: `plugins.py` treats every pin alike, and `everything` calls `newest` from two places and `move_pin` from one (`update.py:651,692,696`).

## 5. Where the number belongs

**How the file is read.** `lib.settings()` (`plasma/lib.py:71-98`) parses `config/plasma.json`. It refuses a missing or broken file and two removed keys. There is no list of known keys: an unknown or misspelled key is reported nowhere. Each reader checks its own key, for example `profiles.terminal` in `plasma/launch.py:575-587`. A misspelled name of the new key would therefore silently mean the default.

**Without the held files: yes.** `plasma/update.py`, `plasma/toolchain.py` and `plasma/plugins.py` are free. `lib.settings()` can be called without a change to `lib.py`.
- The check of the number fits at the start of `update.cmd` (`update.py:746`), before anything moves. Later is too late: plain `plasma update` starts the tools as a child after the engine has moved (`update.py:714-718`).
- `type(x) is int and x >= 0` accepts `0` and `1` and refuses `true`, `1.0`, `"1"`, `-1` and `null` (run).
- `plasma doctor` could name a bad number through `toolchain.check()`, which feeds its `toolchain` row (`toolchain.py:421`), also without `cli.py`.

**What else shows a pin's state.** `plasma toolchain` and the doctor's `toolchain` row compare the pin with what is installed; `plasma update --check` prints the pins. None of them asks upstream, so none has to mention a held version. Only `show` and the summary line of `plasma update` do (`update.py:300-309`, `:807`), with and without `--apply`.

**An existing message becomes wrong.** With the variable at `1d`, a pin set today is newer than mise's answer, and `update.py:177-178` would print `held: pin 0.49.0 is newer than upstream's latest 0.48.0`. Upstream's latest is 0.49.0.

**A second machine.** Pins that arrive with the stack are exact, so `plasma toolchain --fix` installs them without waiting. The machine that moved the pin did the waiting.

Review floor (`.github/tags.json`): `plugins.py` and `examples/**` are high. No tag I read names `update.py` or `toolchain.py`, which makes them medium.

## 6. Tests and documents

**Tests**
- `tests/test_update.py` holds every case of `resolve_tool`, `resolve_archive` and `resolve_pip`. It does not run on Windows (`:56`); CI runs it on Linux in the suite, and macOS runs it in `full-suites.yml`, which is started by hand.
- It must change: `:431-436` wants `age=0` on every `mise latest`. Its fake mise (`:64-76`) answers without looking at the age and refuses `ls-remote`. Its fake PyPI answers (`:206-214`) have no upload time. Its fake archive (`:194-203`) has file times of 1970, so existing cases count as old.
- Held versions today: `:428`, `:524`, `:540-542`, `:571`, `:604`, `:645`.
- `tests/test_update_move.py` runs the whole update on Windows and macOS with a fake mise that knows only `latest node` (`:777`).
- `tests/test_lib.py:1122-1177` reads chosen keys of `examples/plasma.json`; a new key breaks none of them.

**Sentences that would change**
- `README.md:270-271` ("to their newest version") and `:542`
- `docs/agent-guide.md:227` and its section on `plasma update`
- `examples/plasma.json`, the key and its line in `_doc`
- `apps/webpage/src/content/docs/plasma/`: `update.md:6` and "Hold a part back", `commands.md:216`, `stack-settings.md` (a section for the key, and `:281`), `add-someone-elses-skill.md:97-109`
- `plasma/update.py:6-8`, the module's own text
- The help line `everything to its newest version` is in `cli.py`, which is held.

## The smallest design

1. One key in `config/plasma.json`, for example `minimum_release_age_days`; missing means 1. `update.cmd` checks it first and refuses anything but a whole number from 0 with one line and exit 1.
2. `resolve_tool` asks `mise latest` at `0`, as today. The same version as the pin, or an older one: nothing changes.
3. Something newer and a number above 0: ask `mise latest` again with `<N>d`. mise decides what is old enough.
4. If that answer is newer than the pin, move to it. If not, or if it is empty, the row is a skip.
5. When the newest version is held, `mise ls-remote NAME --json` at `0` gives its date: `held at 0.48.0: 0.49.0 was released 2026-12-28, may come 2026-12-29`. No date found: say so, still held.
6. pip: hold the newest release by its `upload_time_iso_8601`.
7. Online skills: hold the newest commit by the time in the archive that is already downloaded.
8. A held row is a skip, so the exit code stays 0 and the rest goes on.
9. The same number goes to `mise install` in `toolchain.install`, so that 0 is also 0 for a tool's dependencies. One line, and it can be left out.

**Left out, and said in the docs:** plugins do not wait; pip and online skills wait for the newest and never pick an older one in between, so a repository with daily commits stays put; versions without a date and mise older than 2026.4.22 do not wait; a commit's date can be faked; no option of our own for one urgent tool, since mise's tool option or an exact pin does it.

## Files read

`plasma/update.py`, `toolchain.py`, `swap.py`, `world.py`; parts of `plugins.py`, `lib.py`, `launch.py`, `cli.py`; `install.sh` and `install.ps1` (matching lines); `examples/plasma.json`, `examples/toolchain.json`; parts of `tests/test_update.py`, `test_update_move.py`, `test_lib.py`; `.github/tags.json` (part), `checks.yml`, `full-suites.yml` (matching lines); `README.md`, `docs/agent-guide.md` and five website pages (the parts on updates). mise at its tag: `settings.toml`, `docs/security.md`, `CHANGELOG.md`, `src/install_before.rs`, `src/cli/latest.rs`, parts of `src/backend/npm.rs` and `crates/mise-util/src/duration.rs`.

## Unproven

- No `mise install` was run, so nothing here shows an install failing because a dependency is too new.
- What an older mise does with the variable was not tried.
- Whether a plugin's key may read `commits` or `activity` of a private repository was not tried.
- mise takes dates from its own version mirror by default (`mise ls-remote --help`, `--no-versions-host`). They were not compared with upstream's.
- No suite was run; how the tests would break is read from their code.
