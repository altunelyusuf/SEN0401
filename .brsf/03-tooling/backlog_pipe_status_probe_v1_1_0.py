#!/usr/bin/env python3
# register-use: none (it reads no register; it runs the gate's own section text against stub checkers in a scratch folder)
"""backlog_pipe_status_probe v1.1.0 -- every gate section that pipes its checker into sed acts on the checker's status, not sed's
(Lineage 29, IK-S97).

The gate sets no pipefail, so `checker | sed ... || { ... }` tests sed's status. Each of the five sections built that way is cut from the
newest gate's own text and run with stub checkers:
  stop sections (new-shape proof, number origin, self-application): a failing checker stops the gate with the section's message; a passing one
  lets it go on with no message;
  report sections (criterion resolver, reachability gate): a failing checker prints the section's message and the gate goes on; a passing one
  prints none;
  every section: a missing checker says it did not run.
v1.1.0 (after the review of IK-S97): the failing stub fails as the real checkers do, only under --strict (a finding, not a crash), so a section
that runs its checker without --strict never reaches its message; a crashing stub is tried too.
The gate before 1.114.0 is run the same way as a planted fault (taken from git history when present): it must fail the cases of a failing checker.
Exit 0 when every expectation holds."""
import glob, os, re, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
sv = lambda p: [int(x) for x in re.findall(r"_v(\d+)_(\d+)_(\d+)\.", p)[0]]
GATE = sorted(glob.glob(os.path.join(HERE, "backlog_gate_v*.sh")), key=sv)[-1]
if sys.argv[1:] == ["--deps"]:
    print("\n".join([GATE, os.path.abspath(__file__)])); sys.exit(0)
SECTIONS = [("backlog_new_shape_proof", "stop", "names no fixture proving it"),
            ("backlog_criterion_resolve", "report", "do not resolve"),
            ("backlog_number_origin", "stop", "does not state its origin"),
            ("backlog_self_application", "stop", "never read"),
            ("backlog_reachability_gate", "report", "neither referenceable nor used")]
bad = []
def expect(n, ok, d=""):
    print(("PASS  " if ok else "FAIL  ") + n + (" (%s)" % d if d and not ok else ""))
    if not ok: bad.append(n)
def block(text, stem):
    """The section from the line that finds STEM's checker to the end of its if/else."""
    lines = text.splitlines()
    i = next(k for k, l in enumerate(lines) if '"$HERE"/%s_v*.py' % stem in l)
    j = next(k for k in range(i + 1, len(lines)) if lines[k] == "fi")
    return "\n".join(lines[i:j + 1])
def run(text, stem, checker):
    with tempfile.TemporaryDirectory() as t:
        tl = os.path.join(t, "03-tooling"); os.makedirs(tl); on = os.path.join(t, "01-ontologies"); os.makedirs(on)
        open(os.path.join(on, "backlog_tbox_v1_0_0.ttl"), "w").write(""); open(os.path.join(on, "backlog_abox_v1_0_0.ttl"), "w").write("")
        if checker is not None:
            body = {1: 'import sys\nprint("stub line")\nsys.exit(1 if "--strict" in sys.argv else 0)\n',   # a finding: the real checkers fail only under --strict
                    2: 'import sys\nprint("stub line")\nraise SystemExit(2)\n',                               # a crash
                    0: 'import sys\nprint("stub line")\nsys.exit(0)\n'}[checker]
            open(os.path.join(tl, stem + "_v9_9_9.py"), "w").write(body)
        sh = os.path.join(t, "s.sh")
        open(sh, "w").write('set -u\nHERE="%s"\n%s\necho GATE_WENT_ON\n' % (tl, block(text, stem)))
        r = subprocess.run(["bash", sh], capture_output=True, text=True, timeout=60)
        return r.returncode, r.stdout
def cases(text):
    R = {}
    for stem, kind, msg in SECTIONS:
        rc, out = run(text, stem, 1)
        if kind == "stop":
            R["%s: a checker that finds a fault stops the gate with the section's message" % stem] = rc != 0 and msg in out and "GATE_WENT_ON" not in out and "stub line" in out
        else:
            R["%s: a checker that finds a fault prints the section's report and the gate goes on" % stem] = rc == 0 and msg in out and "GATE_WENT_ON" in out
        rc2, out2 = run(text, stem, 2)
        R["%s: a crashing checker also reaches the section's message" % stem] = msg in out2 and (rc2 != 0) == (kind == "stop")
        rc, out = run(text, stem, 0)
        R["%s: a passing checker lets the gate go on with no message" % stem] = rc == 0 and msg not in out and "GATE_WENT_ON" in out
        rc, out = run(text, stem, None)
        R["%s: a missing checker says it did not run" % stem] = "NOT RUN" in out
    return R
for k, v in cases(open(GATE).read()).items(): expect(k, v)
def from_history(name):
    r = subprocess.run(["git", "log", "--format=%H", "-1", "--", "03-tooling/" + name], cwd=os.path.dirname(HERE), capture_output=True, text=True)
    h = r.stdout.strip()
    for ref in ((h, h + "~1") if h else ()):
        t = subprocess.run(["git", "show", "%s:03-tooling/%s" % (ref, name)], cwd=os.path.dirname(HERE), capture_output=True, text=True).stdout or None
        if t: return t
    return None
o115 = from_history("backlog_gate_v1_115_0.sh")
if o115:
    oc = cases(o115)
    rf = [k for k, v in oc.items() if "finds a fault prints" in k and not v]
    expect("planted fault: the gate of 1.115.0 (report sections without --strict) fails both report sections' finding cases (%d of 2)" % len(rf), len(rf) == 2)
else:
    print("NOTE  the gate of 1.115.0 was not found in history; its planted fault was not run")
old = sorted(glob.glob(os.path.join(HERE, "backlog_gate_v1_113_0.sh")))
otext = open(old[0]).read() if old else None
if otext is None:
    r = subprocess.run(["git", "log", "--format=%H", "-1", "--", "03-tooling/backlog_gate_v1_113_0.sh"], cwd=os.path.dirname(HERE), capture_output=True, text=True)
    h = r.stdout.strip()
    if h:
        for ref in (h, h + "~1"):   # the last commit naming the file either holds it or removed it
            otext = subprocess.run(["git", "show", "%s:03-tooling/backlog_gate_v1_113_0.sh" % ref], cwd=os.path.dirname(HERE), capture_output=True, text=True).stdout or None
            if otext: break
if otext:
    oc = cases(otext)
    failing = [k for k, v in oc.items() if "finds a fault" in k and not v]
    expect("planted fault: the gate before 1.114.0 fails every case of a checker that finds a fault (%d of 5)" % len(failing), len(failing) == 5)
else:
    print("NOTE  the gate before 1.114.0 was not found in this tree or its history; the planted fault was not run")
print("VERDICT:", "PASS" if not bad else "FAIL (%d)" % len(bad))
sys.exit(1 if bad else 0)
