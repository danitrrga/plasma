#!/usr/bin/env python3
"""hooks.write_user_settings claims more of ~/.claude/settings.json (step 10, increment I3, task T2), so a
coming `plasma uninstall` can take out everything plasma wrote there. Beyond the hook claims of
test_owned_user_hooks.py, a run now also claims (plasma/owned.py), owner "core", in the same record call:
  kind key   [k] for each plain key of config/plasma.json's `user_settings` it writes, and ["env", k] for each
             key of its `env`, over the value written;
  kind item  ["permissions", "deny", rule] for each SECRET_DENY rule it left in the deny list.
Only what the run wrote is claimed: an `env` or `permissions.deny` of the wrong shape is left alone with a "!"
line and claims nothing, and a key of the file that `user_settings` does not name is the user's. The claim
keeps only the digest of the value; a dry-run records nothing; a value edited by hand is not removable.

Runs in-process against a toy HOME and a toy config/plasma.json; lib.may_write() is stubbed to allow, because
this checkout may be a linked worktree, which never writes.

Seen failing on 78d36ba (this file against that commit's plasma/hooks.py), 33 of 51 checks red; the first:
  FAIL missing claim key ['model'] -- present: ['hook ...' only]
  FAIL missing claim key ['env', 'FOO']
  FAIL missing claim item ['permissions', 'deny', 'Read(//**/.mcp.json)'] (one per SECRET_DENY rule)
and the checks that read them after: owner core, the digest of the value, removable() of an unedited and a hand-
edited value, the claims kept on a second apply, none for a wrong-shaped env or deny.
The controls that pass there on purpose: the hook claims stay, a dry-run records nothing, a key the user's
file holds and `user_settings` does not name is not claimed.
Negative controls on the finished code (107 checks), each mutation put back from a copy of plasma/hooks.py, each
seen red: the plain-key claims dropped (6); the env-key claims dropped (4); env claimed though it is not an object
(1); the deny claims dropped (24, one per rule); deny claimed despite its "!" line (1); the claims not passed to
record (33); record called as an apply in a dry-run (2)."""
import importlib
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.realpath(__file__)))
import sandbox  # noqa: E402

TOY = sandbox.mkdtemp("owned-user-settings-test-")
HOME = os.path.join(TOY, "home")
os.makedirs(HOME)
sandbox.set_home(HOME)  # before the import: HOME-derived constants are computed there
for var in ("CLAUDE_PROJECT_DIR", "PLASMA_WRITE_LOG", "CODEX_HOME", "XDG_CONFIG_HOME"):
    os.environ.pop(var, None)
os.environ.update(sandbox.GIT_ENV)
sys.argv = sys.argv[:1]
sys.path.insert(0, sandbox.PLASMA)
from plasma import lib, owned  # noqa: E402
import privmode  # noqa: E402

lib.SETTINGS = os.path.join(TOY, "plasma-0.json")
with open(lib.SETTINGS, "w", encoding="utf-8") as fh:
    json.dump({"integrations": {k: False for k in lib.INTEGRATIONS}}, fh)
from plasma import hooks  # noqa: E402

assert lib.HOME == HOME, "plasma/lib.py saw the real HOME"
sandbox.assert_toy_homes(lib, HOME)
lib.may_write = lambda: (True, "")
SETTINGS = os.path.join(HOME, ".claude", "settings.json")
REGISTRY = owned.path()
FAKE_TOKEN = "fake-user-settings-token-5d0a-NOT-REAL"
WANTED = {"model": "sonnet", "toyMode": {"a": 1}, "env": {"FOO": "1", "BAR": FAKE_TOKEN}}

ROW = {"event": "UserPromptSubmit", "command": "python3 <ROOT>/toy/keep_row.py", "timeout": 10,
       "marker": "keep_row.py", "matcher": None, "agents": ["claude"]}
failures, n_checks = [], [0]


def check(label, ok, detail=""):
    n_checks[0] += 1
    if not ok:
        failures.append(label)
        print("FAIL", label, "--", str(detail)[:600])


_n = [0]


def world(user_settings=WANTED, seed=None, keep=False):
    """A toy plasma.json with `user_settings`, hooks reloaded over it, and none of the files a run leaves."""
    _n[0] += 1
    lib.SETTINGS = os.path.join(TOY, "plasma-%d.json" % _n[0])
    with open(lib.SETTINGS, "w", encoding="utf-8") as fh:
        json.dump({"integrations": {k: False for k in lib.INTEGRATIONS}, "user_settings": user_settings,
                   "codex_harness": False, "user_hooks": [ROW]}, fh)
    lib.settings.cache_clear()
    importlib.reload(hooks)
    hooks.USER_SETTINGS = SETTINGS
    for p in () if keep else (SETTINGS, SETTINGS + ".bak", REGISTRY):
        if os.path.exists(p):
            os.remove(p)
    if seed is not None:
        lib.write_json(SETTINGS, seed)
    return hooks


def run(h, apply=True):
    try:
        return h.write_user_settings(lib.Ctx(apply, None, True))
    except Exception as e:  # a crash is a red check, not a traceback
        return "raised %s: %s" % (type(e).__name__, e)


def doc():
    with open(SETTINGS, encoding="utf-8") as fh:
        return json.load(fh)


def claimed():
    return {(c["kind"], tuple(c["at"])): c for c in owned.previous(SETTINGS)[0]}


def want(kind, at, value, owner="core"):
    c = claimed().get((kind, tuple(at)))
    check("missing claim %s %s" % (kind, list(at)), c is not None,
          "present: %s" % sorted(k for k in claimed() if k[0] != "hook" or len(k[1]) != 3))
    if c is not None:
        check("claim %s %s: owner %s" % (kind, list(at), owner), c["owner"] == owner, c)
        check("claim %s %s: the sum is the digest of the value written" % (kind, list(at)), c["sum"] == owned.digest(value), c)
    return c


# 1. Every key and env key of user_settings, and every SECRET_DENY rule.
h = world()
line = run(h)
d, now = doc(), claimed()
check("the run wrote the keys (the control for the claims)", d["model"] == "sonnet" and d["env"]["FOO"] == "1", (line, d))
want("key", ["model"], "sonnet")
want("key", ["toyMode"], {"a": 1})
env_foo = want("key", ["env", "FOO"], "1")
env_bar = want("key", ["env", "BAR"], FAKE_TOKEN)
check("no claim for env as a whole (its keys are claimed one by one)", ("key", ("env",)) not in now, sorted(now))
check("SECRET_DENY is not empty", len(h.SECRET_DENY) > 5, h.SECRET_DENY)
for rule in h.SECRET_DENY:
    want("item", ["permissions", "deny", rule], rule)
check("the registry holds no value, not even an env value that looks like a token",
      os.path.exists(REGISTRY) and FAKE_TOKEN.encode() not in open(REGISTRY, "rb").read(), "registry missing or holds it")

# 2. removable(): as written, and after a hand edit.
check("removable: an env key as written", env_foo is not None and owned.removable(env_foo, doc()["env"]["FOO"]), env_foo)
d = doc()
d["env"]["FOO"] = "2"
d["model"] = "opus"
check("removable: an env key edited by hand is not removable", env_foo is not None and not owned.removable(env_foo, d["env"]["FOO"]), env_foo)
model = claimed().get(("key", ("model",)))
check("removable: a plain key edited by hand is not removable", model is not None and not owned.removable(model, d["model"]), model)
check("removable: the plain key as written", model is not None and owned.removable(model, "sonnet"), model)

# 3. A second run, with the file as it is, keeps every claim and is already current.
h = world()
run(h)
first = claimed()
line = run(h)
check("a second run is already current", "already current" in line, line)
check("a second run keeps every claim", claimed() == first and len(first) > 0, sorted(set(first) ^ set(claimed())))

# 4. The hook claims stay, beside the new ones: the same run records both.
h = world()
run(h)
check("hook claims stay", any(k[0] == "hook" for k in claimed()), sorted(claimed()))

# 5. A dry-run records nothing; with a record and a pending change, it leaves the file and the record as they are.
h = world()
run(h, apply=False)
check("dry-run on a first run: no registry", not os.path.exists(REGISTRY), REGISTRY)
run(h)
before_reg, before_file = open(REGISTRY, "rb").read(), open(SETTINGS, "rb").read()
h = world(dict(WANTED, model="haiku", extra="new"), keep=True)
line = run(h, apply=False)
check("dry-run: there was a change to make (the control)", line.lstrip().startswith("would write") and "model" in line, line)
check("dry-run: the registry is untouched", open(REGISTRY, "rb").read() == before_reg, "registry changed")
check("dry-run: the file is untouched", open(SETTINGS, "rb").read() == before_file, "file changed")

# 6. A key of the file that user_settings does not name is the user's: never claimed.
h = world(seed={"theme": "dark", "env": {"MINE": "1"}, "permissions": {"deny": ["Bash(rm:*)"]}})
run(h)
now = claimed()
check("a key user_settings does not name is not claimed", ("key", ("theme",)) not in now and ("key", ("env", "MINE")) not in now, sorted(now))
check("a deny rule the user wrote is not claimed", ("item", ("permissions", "deny", "Bash(rm:*)")) not in now, sorted(now))
check("and it stays", "Bash(rm:*)" in doc()["permissions"]["deny"] and doc()["env"]["MINE"] == "1", doc())

# 7. A shape plasma leaves alone claims nothing for it: env not an object, permissions.deny not a list.
h = world(seed={"env": ["not", "an", "object"]})
line = run(h)
now = claimed()
check("env not an object: left alone, with its '!' line", doc()["env"] == ["not", "an", "object"] and "env is not an object" in line, (line, doc()))
check("env not an object: no env claim", not any(k[1][:1] == ("env",) for k in now), sorted(now))
check("env not an object: the plain keys and the deny rules are still claimed", ("key", ("model",)) in now
      and any(k[0] == "item" for k in now), sorted(now))
h = world(seed={"permissions": {"deny": "Bash(rm:*)"}})
line = run(h)
now = claimed()
check("deny not a list: left alone", doc()["permissions"]["deny"] == "Bash(rm:*)" and "not a list" in line, (line, doc()))
check("deny not a list: no deny claim", not any(k[0] == "item" for k in now), sorted(now))

# 8. A key that already holds the wanted value is claimed too (a first run after the claims were introduced:
# the value is current, plasma's config still names it, and a later uninstall must find the claim).
h = world(seed={"model": "sonnet"})
run(h)
want("key", ["model"], "sonnet")

# 8b. The deny rules of user_settings join plasma's own, item by item: the user's stay, and one that is taken out of the config goes.
# Seen failing: "FAIL the rules of user_settings are in the file, after the user's -- ..." and "FAIL a second run with them is already current".
RULES = ["Bash(rm -* ~)", "Bash(gh auth token*)"]
with_rules = dict(WANTED, permissions={"deny": RULES})
h = world(with_rules, seed={"permissions": {"deny": ["Bash(mine:*)"], "allow": ["Bash(ls:*)"]}})
line = run(h)
perms = doc()["permissions"]
check("the rules of user_settings are in the file, after the user's", perms["deny"][0] == "Bash(mine:*)" and set(RULES + h.SECRET_DENY) < set(perms["deny"])
      and perms["allow"] == ["Bash(ls:*)"], (line, perms))
for rule in RULES:
    want("item", ["permissions", "deny", rule], rule)
line = run(h)
check("a second run with them is already current", "already current" in line, line)
h = world(dict(WANTED, permissions={"deny": RULES[:1]}), keep=True)
line = run(h)
check("a rule taken out of user_settings leaves the file, the others stay", RULES[1] not in doc()["permissions"]["deny"]
      and {"Bash(mine:*)", RULES[0]} < set(doc()["permissions"]["deny"]), (line, doc()["permissions"]["deny"]))
for wrong in ({"allow": ["Bash(ls:*)"]}, {"deny": "Bash(rm:*)"}, ["Bash(rm:*)"], {"deny": [1]}):
    h = world(dict(WANTED, permissions=wrong))
    line = run(h)
    check("user_settings.permissions = %r: a '!' line, and plasma's own rules only" % (wrong,), "! user_settings.permissions" in line
          and doc()["permissions"] == {"deny": h.SECRET_DENY}, (line, doc().get("permissions")))
    # A slip in the config does not switch off what stands. Seen failing: "FAIL ... after a good run: the rules stay -- ... dropped 2 ...".
    run(world(with_rules))
    for again in ("", ", once more"):
        line = run(world(dict(WANTED, permissions=wrong), keep=True))
        check("user_settings.permissions = %r after a good run%s: the rules stay" % (wrong, again), set(RULES) < set(doc()["permissions"]["deny"])
              and "! user_settings.permissions" in line, (line, doc()["permissions"]["deny"]))
# Nor does a user_settings that is no object, or a path plasma cannot name in a rule. Seen failing: "FAIL user_settings = ['x'] after a good
# run: ..." and "FAIL a path no rule can name: the rules of user_settings are written and claimed -- ...".
for whole in (["x"], None, "x"):
    run(world(with_rules))
    line = run(world(whole, keep=True))
    check("user_settings = %r after a good run: a '!' line, and the rules stay" % (whole,), set(RULES) < set(doc()["permissions"]["deny"]) and "! user_settings" in line, line)
h = world(dict(with_rules, permissions={"deny": RULES + RULES}))
h.SECRET_DENY_ERROR = "! toy: a path no rule can name"
line = run(h)
check("a path no rule can name: the rules of user_settings are written once and claimed", [r for r in doc()["permissions"]["deny"] if r in RULES] == RULES
      and all(("item", ("permissions", "deny", r)) in claimed() for r in RULES) and "! toy" in line, (line, doc()["permissions"]["deny"]))

# 9. The mode of a file the user kept 0600 survives plasma's rewrite, and so does the .bak's: hooks._commit wrote at
# the umask default (0644), widening a settings.json that can hold an env token, and its once-ever .bak with it.
# Red on 34c191b: "FAIL a 0600 settings.json stays 0600 -- (644, 644)" and "FAIL its .bak is no wider than it -- ...".
# Controls: a file the user kept 0644 stays 0644 (the mode is kept, not forced), and the .bak of a 0600 file made
# by an older run at 0644 is narrowed.
def modes():
    return (privmode.is_private(SETTINGS), privmode.is_private(SETTINGS + ".bak") if os.path.exists(SETTINGS + ".bak") else None)


for first in (0o600, 0o644):
    h = world(seed={"env": {"USER_TOKEN": FAKE_TOKEN}})
    want = first == 0o600  # private for a 0600 file, loose for a 0644 one
    (privmode.narrow if want else privmode.loosen)(SETTINGS)
    run(h)
    got = modes()
    check("a %o settings.json stays %o" % (first, first), got[0] == want, "(private %s, .bak private %s)" % got)
    check("its .bak is no wider than it", got[1] is not None and got[1] == want, got)
h = world(seed={"env": {"USER_TOKEN": FAKE_TOKEN}})
privmode.narrow(SETTINGS)
with open(SETTINGS + ".bak", "w", encoding="utf-8") as fh:
    fh.write("{}")
privmode.loosen(SETTINGS + ".bak")
run(h)
check("a .bak left at 0644 beside a 0600 settings.json is narrowed", modes() == (True, True), modes())

# 10. A deny rule plasma claimed and stopped declaring (dropped from SECRET_DENY) is taken out while it is still what
# plasma wrote, as a hook row is; the user's own rules, and a rule plasma never claimed, stay. Red on 34c191b: after the
# second run the deny list was ['Bash(rm:*)', 'Read(/a/**)', 'Read(/b/**)'] and its claims held only Read(/a/**),
# so the rule was neither pruned nor claimed: "FAIL a dropped SECRET_DENY rule is taken out -- ...".
h = world(seed={"permissions": {"deny": ["Bash(rm:*)"]}})
h.SECRET_DENY = ["Read(/a/**)", "Read(/b/**)"]
run(h)
check("both rules are written first (the control)", doc()["permissions"]["deny"] == ["Bash(rm:*)", "Read(/a/**)", "Read(/b/**)"], doc())
h.SECRET_DENY = ["Read(/a/**)"]
line = run(h)
deny = doc()["permissions"]["deny"]
check("a dropped SECRET_DENY rule is taken out", deny == ["Bash(rm:*)", "Read(/a/**)"], (deny, line))
check("the run says so", "dropped" in line, line)
check("its claim is gone and the declared one stays", ("item", ("permissions", "deny", "Read(/b/**)")) not in claimed()
      and ("item", ("permissions", "deny", "Read(/a/**)")) in claimed(), sorted(claimed()))
check("the user's own rule stays", "Bash(rm:*)" in deny, deny)
line = run(h)
check("a third run is already current", "already current" in line, line)
h = world(seed={"permissions": {"deny": ["Read(/b/**)"]}})  # a rule plasma never claimed, though SECRET_DENY once had it
h.SECRET_DENY = ["Read(/a/**)"]
run(h)
check("a rule plasma never claimed stays", "Read(/b/**)" in doc()["permissions"]["deny"], doc())
h = world()
h.SECRET_DENY = ["Read(/a/**)", "Read(/b/**)"]
run(h)
d = doc()
d["permissions"]["deny"].remove("Read(/b/**)")  # the user took it out themselves
lib.write_json(SETTINGS, d)
h.SECRET_DENY = ["Read(/a/**)"]
line = run(h)
check("a claimed rule the user already removed: no crash, the file is as the user left it",
      not line.startswith("raised") and doc()["permissions"]["deny"] == ["Read(/a/**)"], line)

# 11. A plain key or env key taken out of user_settings leaves the file while it still holds what plasma wrote. Red before:
# "FAIL a key taken out of user_settings leaves the file -- ..." with model still 'sonnet' and env X still '1'.
DECLARED = {"model": "sonnet", "keptKey": True, "env": {"X": "1", "Y": "2"}}
LESS = {"keptKey": True, "env": {"Y": "2"}}
h = world(DECLARED, seed={"theme": "dark", "env": {"MINE": "m"}})
run(h)
h = world(LESS, keep=True)
line = run(h)
d = doc()
check("a key taken out of user_settings leaves the file", "model" not in d and "X" not in d["env"], (line, d))
check("the declared ones and the user's own stay", d["keptKey"] is True and d["theme"] == "dark" and d["env"] == {"Y": "2", "MINE": "m"}, d)
check("the run says which went, without their values", "model" in line and "env X" in line and "sonnet" not in line, line)
check("their claims are gone", ("key", ("model",)) not in claimed() and ("key", ("env", "X")) not in claimed()
      and ("key", ("env", "Y")) in claimed(), sorted(claimed()))
line = run(h)
check("the run after it is already current", "already current" in line and "!" not in line, line)

# An env that this leaves empty goes; one that was empty already is not plasma's.
run(world({"env": {"X": "1"}}))
line = run(world({}, keep=True))
check("an env left empty goes", "env" not in doc(), (line, doc()))
line = run(world({}, seed={"env": {}}))
check("an env that was empty before stays", doc()["env"] == {}, (line, doc()))

# A value changed by hand stays and is named.
run(world(DECLARED))
d = doc()
d["model"], d["env"]["X"] = "opus", "by hand"
lib.write_json(SETTINGS, d)
line = run(world(LESS, keep=True))
d = doc()
check("a value changed by hand stays", d["model"] == "opus" and d["env"]["X"] == "by hand", (line, d))
check("and is named, once per key", [l.split("json: ")[1] for l in line.splitlines() if l.lstrip().startswith("!")]
      == ["model was edited, left in place", "env X was edited, left in place"], line)

# A claim of another part of the file is not this pruning's.
h = world({}, seed={"theme": "dark"})
owned.record(SETTINGS, [owned.claim("key", ["theme"], "dark", "core")], True, part="toy")
line = run(h)
check("a claim with a part takes nothing out", doc().get("theme") == "dark", (line, doc()))

# A typing mistake deletes nothing: the file keeps its bytes, the claims stay, one "!" line, and the next good sync still knows them.
# Red before: "FAIL user_settings ...: one '!' line" (the line spoke of the deny rules alone) and "... the claims stay".
for wrong, level in ((["x"], "user_settings"), ({"model": "sonnet", "keptKey": True, "env": ["X"]}, "user_settings.env"),
                     ({"model": "sonnet", "keptKey": True, "env": None}, "user_settings.env")):
    run(world(DECLARED))
    before, keys = open(SETTINGS, "rb").read(), {k for k in claimed() if k[0] == "key"}
    for again in ("", ", once more"):
        line = run(world(wrong, keep=True))
        said = [l for l in line.splitlines() if l.lstrip().startswith("!")]
        check("%s = %r%s: the file keeps its bytes" % (level, wrong, again), open(SETTINGS, "rb").read() == before, (line, doc()))
        check("%s = %r%s: the claims stay" % (level, wrong, again), {k for k in claimed() if k[0] == "key"} == keys and len(keys) == 4,
              sorted(claimed()))
        check("%s = %r%s: one '!' line" % (level, wrong, again), len(said) == 1 and "%s is not an object" % level in said[0], line)
    line = run(world(LESS, keep=True))
    check("%s = %r: the next good sync takes out what is gone" % (level, wrong), "model" not in doc() and "X" not in doc()["env"], (line, doc()))

sandbox.cleanup(bool(failures))
print("%d checks, %d failed" % (n_checks[0], len(failures)))
sys.exit(1 if failures else 0)
