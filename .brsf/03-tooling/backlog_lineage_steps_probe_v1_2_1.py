#!/usr/bin/env python3
# register-use: reference-only
# (audited: the probe opens no record of the framework register; it judges scratch registers with the validator, which keeps only the controlled individuals,
#  and where it reads the data file itself it reads the profiles, their revisions and rule sets, which are definitions)
"""backlog_lineage_steps_probe v1.2.1 (Lineage 29, IK-S129, repair after its review: the named archive alone decides a case, the live collision is planted, a missing or unreadable archive refuses) -- v1.2.0 (Lineage 29, IK-S129: adapt names a change request no record holds, in the register or its archive) -- v1.1.0 -- re-runnable proof of the plan, assess, close and adapt recorders (G162).

  Drives each recorder on a scratch register and the real validator after it: the refusals, the records written, and no G162 violation left.
  The plan recorder runs the real roadmap report on a scratch register. Exit 0 when every expectation holds.
"""
import glob, os, re, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); PKG = os.path.dirname(HERE)
sv = lambda p: [int(x) for x in re.findall(r"_v(\d+)_(\d+)_(\d+)\.", p)[0]]
latest = lambda pat: sorted(glob.glob(os.path.join(PKG, pat)), key=sv)[-1]
def _reference_file():
    """v1.1.1 (Lineage 36, story CT-S7): the register file is an input only through its reference part (the statements about subjects that are not records of the
    framework). That part is written to a file of the session and the file is named in --deps, so a new record of the register does not re-run this probe."""
    import rdflib
    ns = "http://example.org/backlog-framework-register#"; skip = ("owl#versionInfo", "owl#versionIRI", "owl#priorVersion")
    g = rdflib.Graph(); g.parse(latest("01-ontologies/backlog_abox_v*.ttl"), format="turtle")
    body = "\n".join(sorted(" ".join(x.n3() for x in t) + " ." for t in g if not (isinstance(t[0], rdflib.URIRef) and str(t[0]).startswith(ns)) and not any(s in str(t[1]) for s in skip))) + "\n"
    memo = os.environ.get("BACKLOG_VALIDATE_MEMO_DIR") or os.path.join(os.path.expanduser("~"), ".backlog_validate_memo"); os.makedirs(memo, exist_ok=True)
    ref = os.path.join(memo, "register_reference_part.nt")
    if not os.path.exists(ref) or open(ref, encoding="utf-8").read() != body: open(ref, "w", encoding="utf-8").write(body)
    return ref
if sys.argv[1:] == ["--deps"]:
    for pat in ("03-tooling/backlog_validate_v*.py", "03-tooling/backlog_lineage_steps_v*.py", "03-tooling/backlog_roadmap_report_v*.py", "03-tooling/backlog_execution_ready_v*.py", "02-shacl-safeguards/backlog_shacl_v*.ttl", "01-ontologies/backlog_tbox_v*.ttl"):
        print(latest(pat))
    print(_reference_file()); print(os.path.abspath(__file__)); sys.exit(0)
val = latest("03-tooling/backlog_validate_v*.py"); tool = latest("03-tooling/backlog_lineage_steps_v*.py"); bad = []
def expect(name, ok):
    print(("PASS  " if ok else "FAIL  ") + name)
    if not ok: bad.append(name)
N = "http://example.org/steps#"
REG = """@prefix backlog: <http://example.org/backlog#> .
@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .
@prefix x: <http://example.org/steps#> .
x:Reg a backlog:Backlog ; backlog:adoptsRuleSet backlog:RS_CancellationAssessed , backlog:RS_ChangeSupportsMission , backlog:RS_PlanBeforeStart .
x:L a backlog:Lineage ; backlog:hasLineageStatus backlog:LS_InProgress ; backlog:lineageForMission x:M .
x:M a backlog:Mission ; backlog:hasMissionOutcome backlog:Out_InFlight .
x:Sc a backlog:ScopeStatement ; backlog:belongsToLineage x:L .
x:O a backlog:Objective ; backlog:belongsToLineage x:L .
x:O2 a backlog:Objective .
x:A a backlog:Story ; backlog:belongsToLineage x:L ; backlog:hasState backlog:Done ; backlog:pursuesObjective x:O ; backlog:memberOfContainer x:It .
x:B a backlog:Story ; backlog:belongsToLineage x:L ; backlog:hasState backlog:Ready ; backlog:memberOfContainer x:It .
x:E a backlog:Enabler ; backlog:belongsToLineage x:L ; backlog:hasState backlog:Ready ; backlog:hasEffort 3.0 .
x:It a backlog:Iteration .
"""
def run(*a):
    r = subprocess.run([sys.executable, tool, *a], capture_output=True, text=True); return r.returncode, r.stdout + r.stderr
def viol(reg):
    out = subprocess.run([sys.executable, val, reg], capture_output=True, text=True, timeout=900).stdout
    return [l for l in out.splitlines() if "[Violation]" in l and "G162" in l]
with tempfile.TemporaryDirectory() as d:
    reg = os.path.join(d, "r.ttl"); open(reg, "w").write(REG)
    c, o = run("adapt", reg, "--lineage", N + "L", "--scope", N + "Sc", "--objective", N + "O2", "--rationale", "r", "--owner-decision", "ruling", "--admit", N + "E")
    expect("adapt refuses an objective that is not the lineage's", c != 0)
    c, o = run("adapt", reg, "--lineage", N + "L", "--scope", N + "Sc", "--objective", N + "O", "--rationale", "r", "--owner-decision", " ", "--admit", N + "E")
    expect("adapt refuses an empty Owner decision", c != 0)
    c, o = run("adapt", reg, "--lineage", N + "L", "--scope", N + "Sc", "--objective", N + "O", "--rationale", "gap found", "--owner-decision", "standing rule of 2026-10-25", "--admit", N + "E")
    expect("adapt records the request, the computed impact and the scope change", c == 0 and "supportsObjective" in open(reg).read() and "admitsItem" in open(reg).read())
    expect("the impact statement counts the effort the admitted item carries (round 2 correction: it read 0 points for an item with an effort)", "3 point(s)" in o)
    expect("no G162 violation after the adaptation", [v for v in viol(reg) if "names no objective" in v] == [])
    c, o = run("close", reg, "--lineage", N + "L", "--mark", "cancelled", "--rationale", "stopped")
    expect("close is refused without an as-is assessment", c != 0)
    c, o = run("assess", reg, "--lineage", N + "L", "--fit-gap", "one of three delivered", "--impact", "nothing else depends on it")
    expect("assess sorts the items (1 accomplished, 2 due) and the objective", c == 0 and "accomplished 1" in o and "due 2" in o)
    c, o = run("close", reg, "--lineage", N + "L", "--mark", "cancelled", "--rationale", "stopped by the Owner")
    t = open(reg).read()
    expect("close records the marked closure report, the outcome and the status", c == 0 and "Cm_Cancelled" in t and "Out_Abandoned" in t and "LS_Abandoned" in t)
    v = viol(reg)
    expect("no G162 violation after the closure" + ("" if not v else ": " + v[0][:220]), v == [])
    # the plan recorder, on the real roadmap report
    reg2 = os.path.join(d, "r2.ttl"); open(reg2, "w").write(REG)
    gate = latest("03-tooling/backlog_execution_ready_v*.py")
    g0 = subprocess.run([sys.executable, gate, reg2, "--lineage", "L"], capture_output=True, text=True).stdout
    expect("the start gate reports the plan step missing before it is recorded", "FAIL  the plan step is recorded" in g0)
    c, o = run("plan", reg2, "--lineage", N + "L", "--container", N + "It")
    expect("plan computes the roadmap report and records the kick-off that activates it" + ("" if c == 0 else ": " + o[-300:]), c == 0 and "activatesReport" in open(reg2).read())
    g1 = subprocess.run([sys.executable, gate, reg2, "--lineage", "L"], capture_output=True, text=True).stdout
    expect("the start gate accepts the plan step once recorded", "ok    the plan step is recorded" in g1)
    expect("the kick-off activates a report run no later than itself", [v for v in viol(reg2) if "activates no roadmap report" in v] == [])

# v1.2.0 / v1.2.1 (Lineage 29, IK-S129, the OE governance session's handover and its addendum): adapt numbers its records after the highest held, live or archived.
def numbered(stem, nums):
    return "".join('x:%s_%d a backlog:%s .\n' % (stem, n, {"CR": "ChangeRequest", "IA": "ImpactAssessment", "SC": "ScopeChange"}[stem]) for n in nums)
ARCH_HEAD = "@prefix backlog: <http://example.org/backlog#> .\n@prefix x: <http://example.org/steps#> .\n"
def adapt_case(toolfile, live_nums, arch_nums=(), named=True, given=False, arch_text=None, name_missing=False, given_missing=False):
    """Runs adapt on a scratch register; returns (exit code, number minted or None, output)."""
    with tempfile.TemporaryDirectory() as d:
        reg = os.path.join(d, "r.ttl"); text = REG + numbered("CR", live_nums) + numbered("IA", live_nums) + numbered("SC", live_nums)
        extra = []
        if arch_nums or arch_text is not None:
            os.makedirs(os.path.join(d, "archive"))
            af = os.path.join(d, "archive", "a.ttl")
            open(af, "w").write(arch_text if arch_text is not None else ARCH_HEAD + numbered("CR", arch_nums) + numbered("IA", arch_nums) + numbered("SC", arch_nums))
            if named: text += 'x:LArch backlog:archiveFile "archive/a.ttl" .\n'
            if given: extra = ["--archive-file", af]
        if name_missing: text += 'x:LGone backlog:archiveFile "archive/gone.ttl" .\n'
        if given_missing: extra = ["--archive-file", os.path.join(d, "archive", "gone.ttl")]
        open(reg, "w").write(text)
        r = subprocess.run([sys.executable, toolfile, "adapt", reg, "--lineage", N + "L", "--scope", N + "Sc", "--objective", N + "O", "--rationale", "gap found",
                            "--owner-decision", "standing rule of 2026-10-25", "--admit", N + "E"] + extra, capture_output=True, text=True, cwd=d)
        m = re.search(r"adaptation recorded: %sCR_(\d+)" % re.escape(N), r.stdout)
        return r.returncode, (int(m.group(1)) if m else None), r.stdout + r.stderr
# name, arguments, the number to be minted, the numbers held (live or archived)
CASES = [("N1 the sender's case: CR_1 to CR_5 archived and named, CR_6 live: CR_7", dict(live_nums=[6], arch_nums=[1, 2, 3, 4, 5]), 7),
         ("N2 the archive the register names alone holds the highest number (CR_2 live, CR_1, CR_3 and CR_5 archived): CR_6", dict(live_nums=[2], arch_nums=[1, 3, 5]), 6),
         ("N3 the addendum's case: CR_21 to CR_33 live, CR_8 to CR_20 archived: CR_34", dict(live_nums=list(range(21, 34)), arch_nums=list(range(8, 21))), 34),
         ("N4 a live count below the highest live number (CR_3 to CR_5 live, no archive): CR_6, never a live name", dict(live_nums=[3, 4, 5]), 6),
         ("N5 an archive given with --archive-file and not named by the register alone holds the highest number: CR_4", dict(live_nums=[2], arch_nums=[1, 3], named=False, given=True), 4),
         ("N6 an empty register: CR_1", dict(live_nums=[]), 1)]
def held(kw): return set(kw.get("live_nums", [])) | set(kw.get("arch_nums", []))
def run_cases(toolfile):
    return {name: adapt_case(toolfile, **kw) + (want, held(kw)) for name, kw, want in CASES}
for name, (c, n, out, want, h) in run_cases(tool).items(): expect(name + ("" if (c == 0 and n == want) else " (minted CR_%s)" % n), c == 0 and n == want)
for name, kw in (("R1 an archive the register names that is not found refuses, its path named, and writes nothing", dict(live_nums=[2], name_missing=True)),
                 ("R2 an archive given with --archive-file that is not found refuses, its path named, and writes nothing", dict(live_nums=[2], given_missing=True)),
                 ("R3 an archive that cannot be read refuses cleanly (no traceback) and writes nothing", dict(live_nums=[2], arch_text="this is not turtle <<<"))):
    c, n, out = adapt_case(tool, **kw)
    expect(name, c != 0 and "REFUSED" in out and "Traceback" not in out and n is None)
_h = subprocess.run(["git", "-C", PKG, "log", "--format=%H", "-1", "--", "03-tooling/backlog_lineage_steps_v1_3_0.py"], capture_output=True, text=True).stdout.strip()
_old = ""
for ref in ((_h, _h + "~1") if _h else ()):
    _old = subprocess.run(["git", "-C", PKG, "show", "%s:03-tooling/backlog_lineage_steps_v1_3_0.py" % ref], capture_output=True, text=True).stdout
    if _old: break
if _old:
    with tempfile.TemporaryDirectory() as d5:
        oldf = os.path.join(d5, "backlog_lineage_steps_v1_3_0.py"); open(oldf, "w").write(_old)
        R0 = run_cases(oldf)
        for label, case in (("P1 planted fault: the tool of 1.3.0 mints a name the archive holds in the sender's case", CASES[0][0]),
                            ("P2 planted fault: the tool of 1.3.0 mints a name the archive holds in the addendum's case", CASES[2][0]),
                            ("P3 planted fault: the tool of 1.3.0 mints a live name when the live count is below the highest number", CASES[3][0])):
            c, n, out, want, h = R0[case]
            expect(label + " (it minted CR_%s)" % n, c == 0 and n in h)
else:
    expect("the tool of 1.3.0 is found in history, so the planted faults run", False)
# A copy of the current tool that reads no archive the register names: the case where that archive alone holds the highest number fails on it.
_src = open(tool).read(); _cut = "for o in sorted(set(g.objects(None, B.archiveFile)))"
with tempfile.TemporaryDirectory() as d6:
    mut = os.path.join(d6, os.path.basename(tool)); open(mut, "w").write(_src.replace(_cut, "for o in []"))
    c, n, out = adapt_case(mut, **CASES[1][1])
    expect("P4 a copy of the tool that reads no archive the register names mints a name it holds in case N2, so the case can fail (it minted CR_%s)" % n, _src.count(_cut) == 1 and n in held(CASES[1][1]))
print("VERDICT   :", "PASS" if not bad else "FAIL"); [print("  ", b) for b in bad]
sys.exit(1 if bad else 0)
