#!/usr/bin/env python3
"""tests/test_new.py on an account that cannot make a link: its `os.symlink` raises, and so does `mklink`.

The link cases cannot run there, so each says `NOT RUN, NOT ARMED` once and the link control, which needs its case to fail on a
broken copy, is not armed either: no FAIL, exit 0. This runs test_new.py in such a child (a junction needs no privilege, so
blocking `os.symlink` alone would leave Windows making its links).
Seen failing before the change (the case went NOT_RUN, then its control ran the same case again):
  FAIL control link: the case fails on a broken copy -- it passed
  and the `NOT RUN, NOT ARMED: a link as the project's folder` line printed twice, exit 1.
Seen failing while the shared-file case made its link unguarded:
  OSError: no right to make a link (from a_shared_leads_out), exit 1.
Negative control: the check on a line count reads the child's stdout, so the same wrapper over the old two-line output
(`two_lines` below) fails it."""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.realpath(__file__))
failures = []

CHILD = ("import os, runpy, subprocess, sys\n"
         "def no_link(*a, **k):\n"
         "    raise OSError('no right to make a link')\n"
         "run = subprocess.run\n"
         "def no_junction(args, *a, **k):\n"
         "    if 'mklink' in args:\n"
         "        no_link()\n"
         "    return run(args, *a, **k)\n"
         "os.symlink, subprocess.run = no_link, no_junction\n"
         "path = sys.argv[1]\n"
         "sys.argv = [path]\n"
         "runpy.run_path(path, run_name='__main__')\n")
LINK_CASES = ("a link as the project's folder", "a shared file behind a link")


def judge(code, out):
    """The failures of a run of test_new.py without links: the exit, a FAIL line, a link case's NOT RUN line not exactly once."""
    bad = []
    if code != 0:
        bad.append("exit %d" % code)
    bad += [l for l in out.splitlines() if l.startswith("FAIL")]
    for case in LINK_CASES:
        n = sum(l.startswith("NOT RUN, NOT ARMED: " + case) for l in out.splitlines())
        if n != 1:
            bad.append("the NOT RUN line of %s printed %d times" % (case, n))
    return bad


# the judge can fail: the output the old code gave (exit 1, a FAIL line, the NOT RUN line twice)
two_lines = ("NOT RUN, NOT ARMED: a link as the project's folder (x)\nNOT RUN, NOT ARMED: a link as the project's folder (x)\n"
             "FAIL control link: the case fails on a broken copy -- it passed\n")
if len(judge(1, two_lines)) != 4:  # the exit, the FAIL line, one case twice and the other not at all
    failures.append("control: the judge did not fail the old output -- %s" % judge(1, two_lines))

r = subprocess.run([sys.executable, "-c", CHILD, os.path.join(HERE, "test_new.py")], capture_output=True, text=True, cwd=HERE)
bad = judge(r.returncode, r.stdout + r.stderr)
if bad:
    failures.append("test_new.py without links: %s" % bad)
    failures.append("its tail: %s" % (r.stdout + r.stderr)[-600:])

for f in failures:
    print("FAIL", f)
print("test_new_nolink: %d failure(s)" % len(failures))
sys.exit(1 if failures else 0)
