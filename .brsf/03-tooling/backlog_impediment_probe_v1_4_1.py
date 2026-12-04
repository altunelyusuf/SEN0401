#!/usr/bin/env python3
# register-use: reference-only
# (audited, Lineage 36, story CT-S13: the probe opens no record of the framework register; it plants its cases, and what it reads of the data file are definitions)
"""backlog_impediment_probe v1.4.1 -- proof of the newest backlog_impediment (2.2.1; G191, G199, G245, and IK-S121: in a lineage that works task by task an obstacle is raised on the item it blocks, with no box): the tool run on a scratch register that holds the real kinds and ways, on an adopting register that holds none, and on a copy of the real register, then the real validator on what it wrote."""
import glob, os, re, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); PKG = os.path.dirname(HERE)
sv = lambda p: [int(x) for x in re.findall(r"_v(\d+)_(\d+)_(\d+)", p)[0]]
TOOL = sorted(glob.glob(os.path.join(HERE, "backlog_impediment_v*.py")), key=sv)[-1]
if sys.argv[1:] == ["--deps"]:
    print(TOOL); print(os.path.abspath(__file__)); sys.exit(0)
VAL = sorted(glob.glob(HERE + "/backlog_validate_v*.py"), key=sv)[-1]
REGF = sorted(glob.glob(PKG + "/01-ontologies/backlog_abox_v*.ttl"), key=sv)[-1]
fails = 0
def expect(label, ok):
    global fails
    print(("PASS  " if ok else "FAIL  ") + label); fails += (not ok)
from rdflib import Graph, RDF, Namespace
B = Namespace("http://example.org/backlog#")
src = Graph(); src.parse(REGF, format="turtle")
sub = Graph(); sub.bind("backlog", B)
for k in src.subjects(RDF.type, B.ImpedimentKind):
    for t in src.triples((k, None, None)): sub.add(t)
    for m in src.objects(k, B.clearableBy):
        for t in src.triples((m, None, None)): sub.add(t)
base = sub.serialize(format="turtle") + """
@prefix ex: <http://example.org/imp-probe#> . @prefix backlog: <http://example.org/backlog#> .
ex:Lin a backlog:Lineage ; backlog:adoptsRuleSet backlog:RS_ImpedimentsKnown ; backlog:humanApprovalLevel 3 .
ex:Work a backlog:Story .
ex:It a backlog:Iteration ; backlog:belongsToLineage ex:Lin ; backlog:iterationStart "2026-11-02T09:00:00Z"^^<http://www.w3.org/2001/XMLSchema#dateTime> .
ex:ItOther a backlog:Iteration ; backlog:belongsToLineage ex:Other ; backlog:iterationStart "2026-11-02T09:00:00Z"^^<http://www.w3.org/2001/XMLSchema#dateTime> .
ex:ItDone a backlog:Iteration ; backlog:belongsToLineage ex:Lin ; backlog:iterationStart "2026-11-02T09:00:00Z"^^<http://www.w3.org/2001/XMLSchema#dateTime> ; backlog:iterationEnd "2026-11-02T09:30:00Z"^^<http://www.w3.org/2001/XMLSchema#dateTime> .
ex:ItNoStart a backlog:Iteration ; backlog:belongsToLineage ex:Lin .
ex:ItStrStart a backlog:Iteration ; backlog:belongsToLineage ex:Lin ; backlog:iterationStart "2026-11-02T09:00:00" .
ex:ItTwoStarts a backlog:Iteration ; backlog:belongsToLineage ex:Lin ; backlog:iterationStart "2026-11-02T09:00:00Z"^^<http://www.w3.org/2001/XMLSchema#dateTime> , "2026-11-02T10:00:00Z"^^<http://www.w3.org/2001/XMLSchema#dateTime> .
ex:Other a backlog:Lineage ; backlog:adoptsRuleSet backlog:RS_ImpedimentsKnown ; backlog:humanApprovalLevel 3 .
ex:Builder a backlog:Role .
"""
def run(reg, *a):
    r = subprocess.run([sys.executable, "-I", TOOL, reg] + list(a), capture_output=True, text=True); return r.returncode, r.stdout + r.stderr
with tempfile.TemporaryDirectory() as d:
    reg = os.path.join(d, "r.ttl"); open(reg, "w").write(base)
    RA = ["--lineage", "Lin", "--prefix", "T", "--box", "It", "--blocks", "Work", "--kind", "ToolFault", "--statement", "The tool crashes on a checkpoint with no date; nothing can be dated.", "--owner", "Builder"]
    c, o = run(reg, "advise", "--kind", "ToolFault")
    expect("advise prints the ways of a kind with their steps", c == 0 and "Reproduce the fault" in o and "Gone when" in o)
    c, o = run(reg, "advise", "--kind", "NoSuch"); expect("advise refuses a kind that is not one of the seven", c == 1 and "REFUSED" in o and "RuleRefusal" in o)
    c, o = run(reg, "raise", *RA, "--now", "2026-11-02T10:00:00Z")
    expect("raise appends an impediment and prints the ways that fit its kind", c == 0 and "raised Imp_T_1" in o and "Reproduce the fault" in o)
    c, o = run(reg, "raise", *RA[:RA.index("--statement")], "--statement", "  ", "--owner", "Builder"); expect("raise refuses an empty statement", c == 1 and "empty" in o)
    c, o = run(reg, "raise", *[x if x != "Work" else "Nothing" for x in RA]); expect("raise refuses a blocked item that is not in the register", c == 1 and "nothing named" in o)
    c, o = run(reg, "raise", *[x if x != "Builder" else "Work" for x in RA]); expect("raise refuses an owner that is not a role", c == 1 and "not a role" in o)
    c, o = run(reg, "raise", *[x if x != "ToolFault" else "Mood" for x in RA]); expect("raise refuses a kind that is not one of the seven", c == 1 and "not one of" in o)
    c, o = run(reg, "raise", *RA, "--now", "2026-11-02T10:05:00Z"); expect("a second impediment takes the next number", c == 0 and "raised Imp_T_2" in o)
    c, o = run(reg, "list", ); expect("list shows both as open with their kind", o.count("open") == 2 and "ToolFault" in o.replace("Imp_ToolFault", "ToolFault"))
    c, o = run(reg, "clear", "Imp_T_1", "--method", "BoundedRetry", "--now", "2026-11-02T11:00:00Z"); expect("clear refuses a way the kind does not list and names the ways it does", c == 1 and "does not list" in o and "Mth_ReproduceAndRepairTool" in o)
    c, o = run(reg, "clear", "Imp_T_1", "--method", "ReproduceAndRepairTool", "--now", "2026-11-02T09:00:00Z"); expect("clear refuses a time before it was raised", c == 1 and "before it was raised" in o)
    c, o = run(reg, "clear", "Imp_T_1", "--now", "2026-11-02T11:00:00Z"); expect("clear refuses a clearance that says no way", c == 1 and "--method" in o)
    c, o = run(reg, "clear", "Imp_T_1", "--method", "ReproduceAndRepairTool", "--now", "2026-11-02T11:00:00Z"); expect("clear appends the time and the way", c == 0 and "cleared Imp_T_1" in o)
    c, o = run(reg, "clear", "Imp_T_1", "--method", "ReproduceAndRepairTool", "--now", "2026-11-02T11:30:00Z"); expect("clear refuses an impediment already resolved", c == 1 and "already resolved" in o)
    before = open(reg).read()
    c, o = run(reg, "clear", "Imp_Nope", "--method", "ReproduceAndRepairTool"); expect("clear refuses an impediment that does not exist and changes nothing", c == 1 and open(reg).read() == before)
    NL = ["--lineage", "Lin", "--prefix", "T", "--box", "It", "--blocks", "Work", "--kind", "ToolFault", "--owner", "Builder"]
    c, o = run(reg, "raise", *NL, "--statement", 'line one\nline "two" \\ back\ttab; it blocks the dating.', "--now", "2026-11-02T10:10:00Z")
    expect("a statement with a newline, quotes, a backslash and a tab is written so that the register still parses", c == 0 and run(reg, "list")[0] == 0 and 'line one' in open(reg).read().replace("\\n", " "))
    snap = open(reg).read()
    c, o = run(reg, "raise", "--lineage", "Lin", "--prefix", "I K>", "--box", "It", "--blocks", "Work", "--kind", "ToolFault", "--owner", "Builder", "--statement", "x y z"); expect("a prefix that is not letters and digits is refused and the register is unchanged", c == 1 and "prefix" in o and open(reg).read() == snap)
    c, o = run(reg, "raise", *RA, "--now", "2999-01-01T00:00:00Z"); expect("a time in the future is refused", c == 1 and "future" in o and open(reg).read() == snap)
    c, o = run(reg, "raise", *RA, "--now", "yesterday"); expect("a time that is not a time is refused with a message, not a traceback", c == 1 and "REFUSED" in o and "Traceback" not in o)
    c, o = run(reg, "raise", *[x if x != "Work" else "Builder" for x in RA]); expect("a role cannot be the thing an impediment blocks", c == 1 and "nothing named" in o)
    c, o = run(reg, "raise", *[x if x != "Work" else "Imp_ToolFault" for x in RA]); expect("a kind cannot be the thing an impediment blocks", c == 1 and "nothing named" in o)
    # an item with many triples, as every real item has, can be blocked; a year before 2000 and text that is not UTF-8 are refused and leave the register as it was
    with open(reg, "a") as f: f.write("ex:Many a backlog:Story ; backlog:hasState backlog:Ready ; backlog:hasEffort 2 ; backlog:belongsToLineage ex:Lin .\n")
    snap2 = open(reg, "rb").read()
    c, o = run(reg, "raise", *[x if x != "Work" else "Many" for x in RA], "--now", "2026-11-02T10:20:00Z"); expect("an item with several triples can be blocked", c == 0 and "blocks Many" in o)
    snap2 = open(reg, "rb").read()
    c, o = run(reg, "raise", *RA, "--now", "0001-01-01T00:00:00Z"); expect("a time before the year 2000 is refused and the register is unchanged", c == 1 and open(reg, "rb").read() == snap2)
    r = subprocess.run([sys.executable, "-I", TOOL, reg, "raise", "--lineage", "Lin", "--prefix", "T", "--box", "It", "--blocks", "Work", "--kind", "ToolFault", "--owner", "Builder", "--statement", "bad \udcff byte"], capture_output=True, text=True, env={"PATH": os.environ.get("PATH", "")})
    expect("text that is not valid UTF-8 is refused and the register keeps its size", r.returncode != 0 and open(reg, "rb").read() == snap2)
    import threading
    res = []
    def go(i): res.append(subprocess.run([sys.executable, "-I", TOOL, reg, "raise", *NL, "--statement", "parallel %d" % i, "--now", "2026-11-02T10:30:00Z"], capture_output=True, text=True).returncode)
    ths = [threading.Thread(target=go, args=(i,)) for i in range(4)]; [t.start() for t in ths]; [t.join() for t in ths]
    ok = res.count(0); lst = run(reg, "list")[1]
    expect("four raises started together: each success is in the register once and none is lost (%d succeeded)" % ok, ok >= 1 and len(re.findall(r"^Imp_T_\d+ ", lst, re.M)) == len(set(re.findall(r"^(Imp_T_\d+) ", lst, re.M))) and len(re.findall(r"^Imp_T_\d+ ", lst, re.M)) == 4 + ok)
    out = subprocess.run([sys.executable, VAL, reg], capture_output=True, text=True).stdout
    mine = re.findall(r"\[Violation\]\s+(Imp_T_\d+)", out)
    expect("the validator, which still reports its own 9 violations for the bare scratch, reports none against an impediment the tool wrote", mine == [] and "Violation" in out)
    open(reg + ".bad", "w").write(open(reg).read() + "\n<http://example.org/backlog-framework-register#Imp_T_99> a <http://example.org/backlog#Impediment> .\n")
    out2 = subprocess.run([sys.executable, VAL, reg + ".bad"], capture_output=True, text=True).stdout
    expect("control: the same validator does flag an impediment with no statement, owner or time, so the check above can fail", "Imp_T_99" in " ".join(re.findall(r"\[Violation\]\s+(\S+)", out2)))
    # two clears started together: exactly one is written
    ids = re.findall(r"^(Imp_T_\d+) ", run(reg, "list")[1], re.M); tgt = [i for i in ids if "cleared" not in [l for l in run(reg, "list")[1].splitlines() if l.startswith(i + " ")][0]][0]
    res2 = []
    def goc(i): res2.append(subprocess.run([sys.executable, "-I", TOOL, reg, "clear", tgt, "--method", "ReproduceAndRepairTool", "--now", "2026-11-02T10:40:0%dZ" % i], capture_output=True, text=True).returncode)
    ths = [threading.Thread(target=goc, args=(i,)) for i in range(4)]; [t.start() for t in ths]; [t.join() for t in ths]
    expect("four clears of one impediment started together: one is written and three are refused (%d written)" % res2.count(0), res2.count(0) == 1 and open(reg).read().count(tgt + "> <http://example.org/backlog#resolvedAt>") == 1)
    # a write that fails partway leaves the register as it was
    import resource
    before = open(reg, "rb").read(); size = len(before)
    def lim(): resource.setrlimit(resource.RLIMIT_FSIZE, (size + 40, size + 40))
    rf = subprocess.run([sys.executable, "-I", TOOL, reg, "raise", *NL, "--statement", "x" * 400, "--now", "2026-11-02T10:50:00Z"], capture_output=True, text=True, preexec_fn=lim)
    expect("a write cut short by a file-size limit is refused and the register is byte-for-byte as it was and still parses", rf.returncode != 0 and open(reg, "rb").read() == before and run(reg, "list")[0] == 0)
    # a statement that quotes the full address of a later impediment does not block that number
    nxt = max(int(x.split("_")[-1]) for x in re.findall(r"^(Imp_T_\d+) ", run(reg, "list")[1], re.M)) + 1
    c, o = run(reg, "raise", *NL, "--statement", "quotes <http://example.org/imp-probe#Imp_T_%d> in its text" % nxt, "--now", "2026-11-02T10:55:00Z")
    c2, o2 = run(reg, "raise", *NL, "--statement", "the next one", "--now", "2026-11-02T10:56:00Z")
    expect("a statement quoting the address of a later number does not block it", c == 0 and c2 == 0 and ("raised Imp_T_%d" % (nxt + 1)) in o2)
    import shutil
    real = os.path.join(d, "real.ttl"); shutil.copy(REGF, real)
    c, o = run(real, "raise", "--lineage", "L_ImpedimentsKnown", "--prefix", "ZZ", "--blocks", "ST_IK_RaiseAdviseClear", "--kind", "ToolFault", "--owner", "Builder", "--statement", "Probe entry on a copy of the real register.", "--now", "2026-12-03T06:00:00Z")
    expect("on a copy of the real register (the lineage now works task by task, so no box) an item of the lineage can be blocked, the way a real story is", c == 0 and "raised Imp_ZZ_1" in o)
    expect("on the real register the impediment is minted in the framework's own namespace, as before", "<http://example.org/backlog-framework-register#Imp_ZZ_1>" in open(real).read())
    # G245: a register that adopts the framework holds no kinds, ways or framework roles: they come from the framework's published register
    adopt = os.path.join(d, "adopt.ttl")
    open(adopt, "w").write("""@prefix pcl: <http://example.org/adopter#> . @prefix backlog: <http://example.org/backlog#> .
pcl:Lineage04 a backlog:Lineage ; backlog:adoptsRuleSet backlog:RS_ImpedimentsKnown ; backlog:humanApprovalLevel 3 .
backlog:Builder a backlog:Role .
pcl:Story4_D1 a backlog:Story ; backlog:belongsToLineage pcl:Lineage04 .
pcl:It4_1 a backlog:Iteration ; backlog:belongsToLineage pcl:Lineage04 .
""")
    AD = ["--lineage", "Lineage04", "--prefix", "4", "--box", "It4_1", "--kind", "ToolFault", "--statement", "The box tool refuses a register it does not know; nothing can open.", "--owner", "Builder"]
    c, o = run(adopt, "advise", "--kind", "ToolFault"); expect("an adopting register without kinds: advise lists the ways from the framework's published register", c == 0 and "Reproduce the fault" in o)
    c, o = run(adopt, "raise", *AD, "--now", "2026-11-18T10:00:00Z")
    expect("an adopting register: an obstacle that keeps the first box from opening is raised on the planned box, with a digit prefix", c == 0 and "raised Imp_4_1" in o and "Reproduce the fault" in o)
    expect("the impediment is minted in the register's own namespace, not the framework's", "<http://example.org/adopter#Imp_4_1>" in open(adopt).read() and "backlog-framework-register" not in open(adopt).read())
    c, o = run(adopt, "list"); expect("list shows the adopting register's obstacle open with its kind and its box", c == 0 and "Imp_4_1" in o and "open" in o and "It4_1" in o)
    c, o = run(adopt, "clear", "Imp_4_1", "--method", "BoundedRetry", "--now", "2026-11-18T11:00:00Z"); expect("an adopting register: clear refuses a way the kind does not list", c == 1 and "does not list" in o)
    c, o = run(adopt, "clear", "Imp_4_1", "--method", "ReproduceAndRepairTool", "--now", "2026-11-18T11:00:00Z"); expect("an adopting register: clear appends the time and the way from the framework's list", c == 0 and "cleared Imp_4_1" in o)
    c, o = run(adopt, "raise", *[x if x != "ToolFault" else "NoSuchKind" for x in AD], "--now", "2026-11-18T11:30:00Z"); expect("an adopting register: a kind that is not one of the seven is still refused and the seven are named", c == 1 and "not one of" in o and "Imp_ToolFault" in o)
    c, o = run(adopt, "raise", *[x if x != "Builder" else "Story4_D1" for x in AD], "--now", "2026-11-18T11:30:00Z"); expect("an adopting register: an owner that is not a role is still refused", c == 1 and "not a role" in o)
    adopt2 = os.path.join(d, "adopt2.ttl")
    open(adopt2, "w").write("""@prefix pcl: <http://example.org/adopter#> . @prefix backlog: <http://example.org/backlog#> .
pcl:Lineage04 a backlog:Lineage ; backlog:adoptsRuleSet backlog:RS_ImpedimentsKnown ; backlog:humanApprovalLevel 3 .
pcl:It4_1 a backlog:Iteration ; backlog:belongsToLineage pcl:Lineage04 .
""")
    c, o = run(adopt2, "raise", *AD, "--now", "2026-11-18T10:00:00Z"); expect("an adopting register that defines no role: the owner is a role of the framework's published register", c == 0 and "owner Builder" in o and "<http://example.org/backlog#Builder>" in open(adopt2).read())
    c, o = run(reg, "list"); expect("list shows the cleared one with its way and the other still open", "cleared by Mth_ReproduceAndRepairTool" in o and "open" in o)
    # G199: an obstacle names the box whose work it blocks
    snapb = open(reg).read()
    c, o = run(reg, "raise", *[x for x in RA if x not in ("--box", "It")], "--now", "2026-11-02T11:01:00Z"); expect("raise refuses an obstacle that names no box", c == 1 and "raise needs --box" in o and open(reg).read() == snapb)
    c, o = run(reg, "raise", *[x if x != "It" else "Work" for x in RA], "--now", "2026-11-02T11:01:00Z"); expect("raise refuses a box that is not a box of the register", c == 1 and "is not a box" in o and open(reg).read() == snapb)
    c, o = run(reg, "raise", *[x if x != "It" else "ItOther" for x in RA], "--now", "2026-11-02T11:01:00Z"); expect("raise refuses the box of another lineage", c == 1 and "not a box of lineage" in o and open(reg).read() == snapb)
    c, o = run(reg, "raise", *RA, "--now", "2026-11-02T08:00:00Z"); expect("raise refuses a time before the box began", c == 1 and "before the box began" in o and open(reg).read() == snapb)
    c, o = run(reg, "raise", *[x if x != "It" else "ItDone" for x in RA], "--now", "2026-11-02T11:02:00Z"); expect("the release of a closed box can still be blocked", c == 0 and "raised Imp_T_" in o)
    c, o = run(reg, "raise", *[x for x in RA if x not in ("--blocks", "Work")], "--now", "2026-11-02T11:03:00Z"); expect("an obstacle may name only the box", c == 0 and "blocks It" in o)
    snapc = open(reg).read()
    for nm, why in (("ItStrStart", "a start that is plain text"), ("ItTwoStarts", "two starts")):
        c, o = run(reg, "raise", *[x if x != "It" else nm for x in RA], "--now", "2026-11-02T11:05:00Z"); expect("raise refuses a box with " + why + " cleanly", c == 1 and "at most one start" in o and "Traceback" not in o and open(reg).read() == snapc)
    c, o = run(reg, "raise", *[x if x != "It" else "ItNoStart" for x in RA], "--now", "2026-11-02T11:05:00Z"); expect("a planned box that has not begun can be named: nothing in the shapes asks that it had begun", c == 0 and "raised Imp_T_" in o and "blocks Work" in o)
    c, o = run(reg, "advise", "--kind", "RuleRefusal"); expect("advice for a kind shows the limit of a way that has one", c == 0 and "Limit: Applies to work not yet released" in o)

# IK-S121: in a lineage that works task by task, an obstacle is raised on the item it blocks
# (1.4.1: the lineage adopts RS_ImpedimentsKnown and changed its cadence; what the tool writes is validated by the real validator for the shape IK_NOBOX;
#  a box named as the item and a raise before the cadence change are refused; the tool of 2.1.0 is planted outside the package tree.)
def tbt_expect(n, ok):
    expect(n, ok)
REG = """@prefix backlog: <http://example.org/backlog#> .
@prefix fw: <http://example.org/backlog-framework-register#> .
@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .
fw:L_T a backlog:Lineage ; backlog:adoptsRuleSet backlog:RS_ImpedimentsKnown ; backlog:humanApprovalLevel 3 %s .
fw:CC_T a backlog:CadenceChange ; backlog:changesCadenceOf fw:L_T ; backlog:cadenceChangedAt "2026-12-01T10:30:00Z"^^xsd:dateTime .
fw:L_O a backlog:Lineage .
fw:ST_A a backlog:Story ; backlog:belongsToLineage fw:L_T .
fw:ST_N a backlog:Story ; backlog:belongsToLineage fw:L_T .
fw:ST_B a backlog:Story ; backlog:belongsToLineage fw:L_O .
fw:Plan_A a backlog:PlanningEvent ; backlog:plansItem fw:ST_A ; backlog:plannedAt "2026-12-01T10:00:00Z"^^xsd:dateTime .
fw:Plan_B a backlog:PlanningEvent ; backlog:plansItem fw:ST_B ; backlog:plannedAt "2026-12-01T10:00:00Z"^^xsd:dateTime .
fw:It_T_1 a backlog:Iteration ; backlog:belongsToLineage fw:L_T .
fw:Plan_It a backlog:PlanningEvent ; backlog:plansItem fw:It_T_1 ; backlog:plannedAt "2026-12-01T10:00:00Z"^^xsd:dateTime .
"""
TBT = "; backlog:hasExecutionCadence backlog:Cadence_TaskByTask"
def raise_(tool, reg_text, *extra):
    with tempfile.TemporaryDirectory() as t:
        reg = os.path.join(t, "r.ttl"); open(reg, "w").write(reg_text)
        args = [sys.executable, "-B", tool, reg, "raise", "--lineage", "L_T", "--prefix", "T", "--kind", "ToolFault", "--owner", "Builder",
                "--statement", "a probe obstacle"] + list(extra)
        r = subprocess.run(args, capture_output=True, text=True, timeout=120)
        return r.returncode, r.stdout + r.stderr, open(reg).read()
def nobox_on_imp(txt):
    with tempfile.TemporaryDirectory() as t:
        f = os.path.join(t, "v.ttl"); open(f, "w").write(txt)
        out = subprocess.run([sys.executable, "-B", VAL, f], capture_output=True, text=True, timeout=600).stdout
    return any("Imp_T_1" in l and "IK_NOBOX" in l for l in out.splitlines()), "VERDICT" in out
def cases(tool, validate=False):
    R = {}
    rc, out, txt = raise_(tool, REG % TBT, "--blocks", "ST_A", "--now", "2026-12-01T11:00:00Z")
    m = re.search(r"#Imp_T_1> .*?\n    <http://example.org/backlog#impedes> ([^;]+);", txt, re.S)
    R["1 task by task: raised on a planned item with no box, impeding that item only"] = rc == 0 and m is not None and m.group(1).strip() == "<http://example.org/backlog-framework-register#ST_A>"
    if validate and rc == 0:
        fired, ran = nobox_on_imp(txt)
        R["1v the real validator: the shape IK_NOBOX is silent on what the tool wrote (the lineage adopts RS_ImpedimentsKnown)"] = ran and not fired
        fired, ran = nobox_on_imp(txt.replace("<http://example.org/backlog#impedes> <http://example.org/backlog-framework-register#ST_A>", "<http://example.org/backlog#impedes> <http://example.org/backlog-framework-register#ST_B>"))
        R["1m mutant: the same impediment naming an item of another lineage is refused by IK_NOBOX"] = ran and fired
        fired, ran = nobox_on_imp(txt.replace('"2026-12-01T11:00:00Z"^^<http://www.w3.org/2001/XMLSchema#dateTime> .', '"2026-12-01T10:15:00Z"^^<http://www.w3.org/2001/XMLSchema#dateTime> .'))
        R["1n mutant: the same impediment raised before the cadence change is refused by IK_NOBOX"] = ran and fired
    for name, extra in (("a box given", ("--blocks", "ST_A", "--box", "It_T_1", "--now", "2026-12-01T11:00:00Z")),
                        ("no --blocks", ("--now", "2026-12-01T11:00:00Z")),
                        ("a box named as the item", ("--blocks", "It_T_1", "--now", "2026-12-01T11:00:00Z")),
                        ("an item of another lineage", ("--blocks", "ST_B", "--now", "2026-12-01T11:00:00Z")),
                        ("raised before the item was planned", ("--blocks", "ST_A", "--now", "2026-12-01T09:00:00Z")),
                        ("raised before the cadence change", ("--blocks", "ST_A", "--now", "2026-12-01T10:15:00Z")),
                        ("an item never planned", ("--blocks", "ST_N", "--now", "2026-12-01T11:00:00Z"))):
        rc, out, txt = raise_(tool, REG % TBT, *extra)
        R["2 task by task: %s is refused" % name] = rc != 0 and "REFUSED" in out and "Imp_T_1" not in txt
    rc, out, txt = raise_(tool, REG % "", "--blocks", "ST_A", "--now", "2026-12-01T11:00:00Z")
    R["3 a boxed lineage: no --box is refused, as before"] = rc != 0 and "box" in out and "Imp_T_1" not in txt
    return R
for k, v in cases(TOOL, validate=True).items(): tbt_expect(k, v)
r = subprocess.run(["git", "log", "--format=%H", "-1", "--", "03-tooling/backlog_impediment_v2_1_0.py"], cwd=PKG, capture_output=True, text=True)
old = None
for ref in ((r.stdout.strip(), r.stdout.strip() + "~1") if r.stdout.strip() else ()):
    old = subprocess.run(["git", "show", "%s:03-tooling/backlog_impediment_v2_1_0.py" % ref], cwd=PKG, capture_output=True, text=True).stdout or None
    if old: break
if old:
    with tempfile.TemporaryDirectory() as t:   # planted outside the package tree; its register beside it is the package's own, by a link
        os.mkdir(os.path.join(t, "03-tooling")); os.symlink(os.path.join(PKG, "01-ontologies"), os.path.join(t, "01-ontologies"))
        mp = os.path.join(t, "03-tooling", "backlog_impediment_v2_1_0.py"); open(mp, "w").write(old)
        tbt_expect("4 planted fault: the tool of 2.1.0 cannot raise case 1", not cases(mp)["1 task by task: raised on a planned item with no box, impeding that item only"])
else:
    print("NOTE  the impediment tool of 2.1.0 was not found in history; the planted fault was not run")
print("VERDICT   :", "PASS" if not fails else "FAIL"); sys.exit(1 if fails else 0)
