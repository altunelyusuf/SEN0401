#!/usr/bin/env python3
# register-use: none (it builds scratch packages with registers of their own)
"""backlog_shape_baseline_probe v1.1.0 -- the new-shape proof finds its baseline and compares with the last release (Lineage 29, IK-S120).

A scratch package at the root of its own repository (with a bare origin), its shapes file, its register with a ToolScript record and a baseline
reference "release:last#02-shacl-safeguards", the newest release tool and its OE-home module, and a release commit as the publisher writes it:
  1 nothing changed since the release: PASS, exit 0;
  2 a shape added since, declaring provenByFixture: PASS, one new;
  3 a shape added since without it: refused under --strict, the shape named;
  4 the record names an older version of the tool than the one run: the baseline is still found;
  5 no release and no copy of one: NOT-VERIFIED, exit 1;
  6 planted fault: the proof of 1.3.0 (from git history) never finds the baseline (case 1 fails);
  v1.1.0 (after the review of IK-S120):
  7 the newest record names no baseline while an older one does: NOT-VERIFIED, the older baseline is not fallen back to;
  8 the monorepo layout (the package a folder of its repository): the last release is found, a new unproven shape refused;
  9 planted fault: the lookup by the tool's exact file name (as 1.3.0) fails case 4, on its own.
Exit 0 when every expectation holds."""
import glob, os, re, shutil, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
sv = lambda p: [int(x) for x in re.findall(r"_v(\d+)_(\d+)_(\d+)\.", p)[0]]
NSP = sorted(glob.glob(os.path.join(HERE, "backlog_new_shape_proof_v*.py")), key=sv)[-1]
REL = sorted(glob.glob(os.path.join(HERE, "backlog_release_tool_v*.py")), key=sv)[-1]
OEH = sorted(glob.glob(os.path.join(HERE, "backlog_oe_home_v*.py")), key=sv)[-1]
if sys.argv[1:] == ["--deps"]:
    print("\n".join([NSP, REL, OEH, os.path.abspath(__file__)])); sys.exit(0)
bad = []
def expect(n, ok, d=""):
    print(("PASS  " if ok else "FAIL  ") + n + (" (%s)" % d if d and not ok else ""))
    if not ok: bad.append(n)
def git(d, *a): return subprocess.run(["git", "-c", "user.email=p@p", "-c", "user.name=p", *a], cwd=d, capture_output=True, text=True, check=True).stdout
P = "@prefix sh: <http://www.w3.org/ns/shacl#> .\n@prefix backlog: <http://example.org/backlog#> .\n"
SHAPE = lambda n, proven: "backlog:%s a sh:NodeShape ;%s sh:targetClass backlog:X .\n" % (n, ' backlog:provenByFixture "f" ;' if proven else "")
REG = lambda ts: ("@prefix backlog: <http://example.org/backlog#> .\n@prefix fw: <http://example.org/backlog-framework-register#> .\n"
                  "fw:TS a backlog:ToolScript ; backlog:scriptFileName \"%s\" .\n"
                  "fw:BR a backlog:BaselineReference ; backlog:baselineForTool fw:TS ; backlog:hasBaselineLocation \"release:last#02-shacl-safeguards (probe)\" .\n" % ts)
def package(t, tool, ts_name, release=True, reg=None, mono=False):
    o = os.path.join(t, "o.git"); subprocess.run(["git", "init", "-q", "--bare", o], check=True)
    root = os.path.join(t, "mono") if mono else os.path.join(t, "backlog-roadmap-framework")
    subprocess.run(["git", "init", "-q", root], check=True); git(root, "remote", "add", "origin", o)
    pk = os.path.join(root, "backlog-roadmap-framework") if mono else root
    for d in ("01-ontologies", "02-shacl-safeguards", "03-tooling"): os.makedirs(os.path.join(pk, d))
    os.makedirs(os.path.join(root, "repo-tooling")); open(os.path.join(root, "repo-tooling", "r"), "w").write("r\n")
    shutil.copy(tool, os.path.join(pk, "03-tooling", os.path.basename(tool)))
    for f in (REL, OEH): shutil.copy(f, os.path.join(pk, "03-tooling", os.path.basename(f)))
    open(os.path.join(pk, "01-ontologies", "backlog_abox_v1_0_0.ttl"), "w").write(reg or REG(ts_name))
    open(os.path.join(pk, "02-shacl-safeguards", "backlog_shacl_v1_0_0.ttl"), "w").write(P + SHAPE("S1", False))
    open(os.path.join(pk, "VERSION.txt"), "w").write("1.0.0\n")
    git(root, "add", "-A"); git(root, "commit", "-q", "-m", "start")
    if release:
        open(os.path.join(pk, "VERSION.txt"), "w").write("1.0.1\n")
        git(root, "add", "-A"); git(root, "commit", "-q", "-m", "backlog-roadmap-framework v1.0.1")
    git(root, "push", "-q", "origin", "HEAD:main"); git(root, "fetch", "-q", "origin")
    return pk
def run(pk, tool):
    r = subprocess.run([sys.executable, "-B", os.path.join(pk, "03-tooling", os.path.basename(tool)), "--strict"], capture_output=True, text=True, timeout=300, cwd=pk)
    return r.returncode, r.stdout
def cases(tool, own_name):
    R = {}
    with tempfile.TemporaryDirectory() as t:
        pk = package(t, tool, own_name)
        rc, out = run(pk, tool)
        R["1 nothing changed since the release: PASS"] = rc == 0 and "PASS" in out
        sh = os.path.join(pk, "02-shacl-safeguards", "backlog_shacl_v1_0_0.ttl")
        open(sh, "a").write(SHAPE("S2", True))
        rc, out = run(pk, tool)
        R["2 a new shape declaring its proof: PASS, one new"] = rc == 0 and re.search(r"NEW since baseline\s*:\s*1", out) is not None
        open(sh, "a").write(SHAPE("S3", False))
        rc, out = run(pk, tool)
        R["3 a new shape without its proof: refused, named"] = rc == 1 and "UNPROVEN NEW SHAPE  S3" in out
    with tempfile.TemporaryDirectory() as t:
        pk = package(t, tool, "backlog_new_shape_proof_v1_2_0.py")
        rc, out = run(pk, tool)
        R["4 a record naming an older version of the tool: the baseline is still found"] = rc == 0 and "PASS" in out
    with tempfile.TemporaryDirectory() as t:
        pk = package(t, tool, own_name, release=False)
        rc, out = run(pk, tool)
        R["5 no release: NOT-VERIFIED, exit 1"] = rc == 1 and "NOT-VERIFIED" in out
    two = ("@prefix backlog: <http://example.org/backlog#> .\n@prefix fw: <http://example.org/backlog-framework-register#> .\n"
           "fw:TSold a backlog:ToolScript ; backlog:scriptFileName \"backlog_new_shape_proof_v1_0_0.py\" .\n"
           "fw:BRold a backlog:BaselineReference ; backlog:baselineForTool fw:TSold ; backlog:hasBaselineLocation \"release:last#02-shacl-safeguards (old)\" .\n"
           "fw:TSnew a backlog:ToolScript ; backlog:scriptFileName \"backlog_new_shape_proof_v9_0_0.py\" .\n")
    with tempfile.TemporaryDirectory() as t:
        pk = package(t, tool, own_name, reg=two)
        rc, out = run(pk, tool)
        R["7 the newest record names no baseline: NOT-VERIFIED, no fall back to an older record"] = rc == 1 and "NOT-VERIFIED" in out
    with tempfile.TemporaryDirectory() as t:
        pk = package(t, tool, own_name, mono=True)
        rc, out = run(pk, tool)
        ok1 = rc == 0 and "PASS" in out
        open(os.path.join(pk, "02-shacl-safeguards", "backlog_shacl_v1_0_0.ttl"), "a").write(SHAPE("S9", False))
        rc, out = run(pk, tool)
        R["8 the monorepo layout: the last release found, a new unproven shape refused"] = ok1 and rc == 1 and "UNPROVEN NEW SHAPE  S9" in out
    return R
for k, v in cases(NSP, os.path.basename(NSP)).items(): expect(k, v)
r = subprocess.run(["git", "log", "--format=%H", "-1", "--", "03-tooling/backlog_new_shape_proof_v1_3_0.py"], cwd=os.path.dirname(HERE), capture_output=True, text=True)
old = None
for ref in ((r.stdout.strip(), r.stdout.strip() + "~1") if r.stdout.strip() else ()):
    old = subprocess.run(["git", "show", "%s:03-tooling/backlog_new_shape_proof_v1_3_0.py" % ref], cwd=os.path.dirname(HERE), capture_output=True, text=True).stdout or None
    if old: break
if old:
    with tempfile.TemporaryDirectory() as md:
        mp = os.path.join(md, "backlog_new_shape_proof_v1_3_0.py"); open(mp, "w").write(old)
        oc = cases(mp, "backlog_new_shape_proof_v1_3_0.py")
        expect("6 planted fault: the proof of 1.3.0 fails case 1 (it never finds a release baseline)", not oc["1 nothing changed since the release: PASS"])
else:
    print("NOTE  the proof of 1.3.0 was not found in history; the planted fault was not run")
src = open(NSP).read()
a9 = '    stem = _re.sub(r"_v\\d+_\\d+_\\d+\\.py$", "_v", script_filename)'
if src.count(a9) == 1:
    with tempfile.TemporaryDirectory() as md:
        mp = os.path.join(md, os.path.basename(NSP)); open(mp, "w").write(src.replace(a9, "    stem = script_filename"))
        expect("9 planted fault: the lookup by the exact file name fails case 4", not cases(mp, os.path.basename(NSP))["4 a record naming an older version of the tool: the baseline is still found"])
else:
    expect("9 planted fault text found in the proof under test", False)
print("VERDICT:", "PASS" if not bad else "FAIL (%d)" % len(bad))
sys.exit(1 if bad else 0)
