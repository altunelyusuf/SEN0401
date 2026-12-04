#!/usr/bin/env python3
# register-use: none
# (the probe writes a scratch lineage of its own and judges it with the validator; it reads no record of the framework register)
"""backlog_lineage_size_probe v1.0.0 -- the lineage check reads a lineage of any size (Lineage 29, IK-S100).

Found resuming Lineage 29 on 2026-11-25: the lineage check of validator 1.20.0 handed its list of records to the checker as one argument of the
command line, so a lineage of several thousand records stopped with "Argument list too long" and printed no verdict (1.21.0 split the list,
1.22.0 reads it from a file and checks a lineage of more than 400 records through the full check). This probe writes a scratch lineage of
2,000 records whose names make the list longer than one argument may be, and holds:
  1  the lineage check through the list of records (BACKLOG_LINEAGE_VIA=focus) checks every record and prints its verdict;
  2  the lineage check as it runs by default (the full check, for a lineage this size) checks every record, prints its verdict, and finds the same violations;
  3  planted fault: a copy of the validator that hands the list over as one argument, as 1.20.0 did, prints no verdict.
Exit 0 when every expectation holds."""
import glob, os, re, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); PKG = os.path.dirname(HERE)
sv = lambda p: [int(x) for x in re.findall(r"_v(\d+)_(\d+)_(\d+)\.", p)[0]]
latest = lambda pat: sorted(glob.glob(os.path.join(PKG, pat)), key=sv)[-1]
VAL = latest("03-tooling/backlog_validate_v*.py")
if sys.argv[1:] == ["--deps"]:
    for pat in ("03-tooling/backlog_validate_v*.py", "02-shacl-safeguards/backlog_shacl_v*.ttl", "01-ontologies/backlog_tbox_v*.ttl"):
        print(latest(pat))
    print(os.path.abspath(__file__)); sys.exit(0)
bad = []
def expect(n, ok, d=""):
    print(("PASS  " if ok else "FAIL  ") + n + (" (%s)" % d if d and not ok else ""))
    if not ok: bad.append(n)
N = 2000
NS = "http://example.org/lineage-size-probe/a-namespace-long-enough-that-the-list-of-names-passes-the-limit-of-one-argument#"
lines = ["@prefix backlog: <http://example.org/backlog#> .", "@prefix x: <%s> ." % NS,
         'x:L a backlog:Lineage ; backlog:hasLineageStatus backlog:LS_InProgress .']
lines += ["x:Story_%05d a backlog:Story ; backlog:belongsToLineage x:L ; backlog:hasState backlog:Proposed ." % i for i in range(N)]
LIST_BYTES = sum(len(NS) + 12 for _ in range(N))
def check(val, via, d):
    env = dict(os.environ)
    if via: env["BACKLOG_LINEAGE_VIA"] = via
    env["BACKLOG_VALIDATE_MEMO_DIR"] = os.path.join(d, "memo")
    r = subprocess.run([sys.executable, "-B", val, "--validate-lineage", "L", os.path.join(d, "big.ttl")], capture_output=True, text=True, timeout=1800, env=env)
    out = r.stdout + r.stderr
    m = re.search(r"real subjects checked: (\d+)", out); c = re.search(r"^counts\s*: (\d+) Violation", out, re.M)
    return out, int(m.group(1)) if m else None, int(c.group(1)) if c else None
with tempfile.TemporaryDirectory() as d:
    open(os.path.join(d, "big.ttl"), "w").write("\n".join(lines) + "\n")
    print("NOTE  the list of records is about %d bytes; one argument may hold 131072 on Linux" % LIST_BYTES)
    o1, n1, v1 = check(VAL, "focus", d)
    expect("1 through the list of records: every record checked and the verdict printed", n1 == N + 1 and "VERDICT" in o1, (o1[-300:]))
    o2, n2, v2 = check(VAL, None, d)
    expect("2 by default: every record checked, the verdict printed, the same violations found", n2 == N + 1 and "VERDICT" in o2 and v2 == v1 and v1 is not None, "%s %s %s" % (n2, v1, v2))
    src = open(VAL).read(); old = '"--focus", "@focus:" + _focus_file(_sl)'
    if src.count(old) == 1:
        t = os.path.join(d, "pkg"); os.makedirs(os.path.join(t, "03-tooling"))
        for sub in ("01-ontologies", "02-shacl-safeguards"): os.symlink(os.path.join(PKG, sub), os.path.join(t, sub))
        for f in glob.glob(os.path.join(HERE, "*.py")):
            if f != VAL: os.symlink(f, os.path.join(t, "03-tooling", os.path.basename(f)))
        mut = os.path.join(t, "03-tooling", os.path.basename(VAL)); open(mut, "w").write(src.replace(old, '"--focus", ",".join(_sl)'))
        o3, n3, v3 = check(mut, "focus", d)
        expect("3 planted fault: a validator handing the list over as one argument stops with the argument error and prints no verdict", "VERDICT" not in o3 and "Argument list too long" in o3, o3[-300:])
    else:
        expect("3 the place the list is handed over is found once in the validator", False)
print("VERDICT:", "PASS" if not bad else "FAIL (%d)" % len(bad))
sys.exit(1 if bad else 0)
