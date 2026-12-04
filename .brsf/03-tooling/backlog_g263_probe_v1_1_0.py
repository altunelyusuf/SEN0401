#!/usr/bin/env python3
# register-use: reference-only
# (it opens no record of the framework register: it validates small registers it writes itself against the package's vocabulary and shapes)
"""backlog_g263_probe v1.1.0 -- re-runnable proof for G263 (Owner, 2026-12-02): a running lineage changes how it commits its work.

A lineage that ran in time boxes records the change to task by task as a CadenceChange. Shapes 1.240.0 then hold:
  1. a box the lineage finished at or before the change is its history and is not refused as an iteration of a task-by-task lineage;
     a box that finished after the change, or one with no change recorded, still is;
  2. a box ended unopened by the change (Cancelled, dissolved, never started) is history, needs no base plan, and its dissolution does not
     read its open stories as hidden: they stay live in the lineage; the same dissolution in a lineage with no change still is read so;
  3. a change names its lineage, its instant and its ruling, agrees with the lineage's cadence, and is refused while a box of the lineage is open;
  4. a copy of the shapes without the history clause refuses the finished box again, so the case can fail;
  5. (v1.1.0, IK-S124, shapes 1.242.0) a story of the ended box finished task by task at or after the change does not make its dissolution one of
     a container that finished work; one finished before the change, or with no finish time, or in a lineage with no change recorded, still does;
     a copy of the shapes without the clause refuses the story finished after the change, so the case can fail.
Exit 0 when every expectation holds."""
import glob, os, re, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); PKG = os.path.dirname(HERE)
sv = lambda p: [int(x) for x in re.findall(r"_v(\d+)_(\d+)_(\d+)\.", p)[0]]
latest = lambda pat: sorted(glob.glob(os.path.join(PKG, pat)), key=sv)[-1]
TB, SH, VAL = latest("01-ontologies/backlog_tbox_v*.ttl"), latest("02-shacl-safeguards/backlog_shacl_v*.ttl"), latest("03-tooling/backlog_validate_v*.py")
SH = os.environ.get("G263_SHAPES") or SH
if sys.argv[1:] == ["--deps"]:
    print("\n".join([TB, SH, VAL, os.path.abspath(__file__)])); sys.exit(0)
bad = []
def expect(name, ok, detail=""):
    print(("PASS  " if ok else "FAIL  ") + name + (" (%s)" % detail if detail else ""))
    if not ok: bad.append(name)
H = ("@prefix backlog: <http://example.org/backlog#> .\n@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .\n"
     "@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .\n@prefix x: <http://example.org/g263#> .\n")
def run(text, shapes=None):
    env = dict(os.environ); env["BACKLOG_VALIDATE_SHAPES"] = shapes or SH
    with tempfile.TemporaryDirectory() as d:
        f = os.path.join(d, "s.ttl"); open(f, "w").write(H + text)
        out = subprocess.run([sys.executable, VAL, f], capture_output=True, text=True, timeout=1200, env=env).stdout
    return [ln for ln in out.splitlines() if "[Violation]" in ln]
fires = lambda vs, n, key: any(re.search(r"\]\s+%s\s" % re.escape(n), v) and key in v for v in vs)

LIN = ('x:L a backlog:Lineage ; rdfs:label "A lineage that changed to task by task"@en ; backlog:hasExecutionCadence backlog:Cadence_TaskByTask ; '
       'backlog:adoptsRuleSet backlog:RS_PlannedDates .\n'
       'x:R a backlog:GovernanceRuling ; backlog:hasRulingIdentifier "G9263" ; backlog:hasRulingStatement "A probe ruling." ; backlog:rulingSource "Owner message of 2026-12-02 (probe)." .\n')
CC = 'x:CC a backlog:CadenceChange ; backlog:changesCadenceOf x:L ; backlog:cadenceChangedAt "2026-12-02T08:00:00Z"^^xsd:dateTime ; backlog:cadenceChangeRuling x:R .\n'
BOXES = ('x:Before a backlog:Iteration ; backlog:belongsToLineage x:L ; backlog:hasState backlog:Done ; '
         'backlog:iterationStart "2026-11-01T08:00:00Z"^^xsd:dateTime ; backlog:iterationEnd "2026-11-01T10:00:00Z"^^xsd:dateTime .\n'
         'x:After a backlog:Iteration ; backlog:belongsToLineage x:L ; backlog:hasState backlog:Done ; '
         'backlog:iterationStart "2026-12-02T09:00:00Z"^^xsd:dateTime ; backlog:iterationEnd "2026-12-02T10:00:00Z"^^xsd:dateTime .\n'
         'x:Ended a backlog:Iteration ; backlog:belongsToLineage x:L ; backlog:hasState backlog:Cancelled .\n'
         'x:Dz a backlog:ContainerDissolution ; backlog:dissolvesContainer x:Ended ; backlog:decidedBy backlog:Owner ; backlog:dissolutionRationale "Ended by the change of cadence."^^xsd:string .\n'
         'x:S a backlog:Story ; backlog:belongsToLineage x:L ; backlog:hasState backlog:Proposed ; backlog:memberOfContainer x:Ended .\n')

with_cc = run(LIN + CC + BOXES)
expect("1: a box finished before the change is history and is not refused", not fires(with_cc, "Before", "TBT_ITERATION"))
expect("1: a box finished after the change is refused as before", fires(with_cc, "After", "TBT_ITERATION"))
expect("2: a box ended unopened by the change is history and is not refused", not fires(with_cc, "Ended", "TBT_ITERATION"))
expect("2: it needs no base plan", not fires(with_cc, "Ended", "BP_NOBASEPLAN"))
expect("2: its dissolution does not read the open story as hidden work", not fires(with_cc, "Dz", "hide open work"))
expect("3: the change itself is kept", not any(re.search(r"\]\s+CC\s", v) for v in with_cc), [v for v in with_cc if "CC " in v][:2])
no_cc = run(LIN + BOXES)
expect("1: with no change recorded every box of the task-by-task lineage is refused", all(fires(no_cc, b, "TBT_ITERATION") for b in ("Before", "After", "Ended")))
expect("2: with no change recorded the dissolution reads the open story as hidden work", fires(no_cc, "Dz", "hide open work"))
expect("2: with no change recorded the ended box is refused for having no base plan", fires(no_cc, "Ended", "BP_NOBASEPLAN"))
open_box = run(LIN + CC + BOXES + 'x:Open a backlog:Iteration ; backlog:belongsToLineage x:L ; backlog:hasState backlog:InProgress .\n')
expect("3: a change while a box of the lineage is open is refused", fires(open_box, "CC", "still open"))
boxed = run(LIN.replace("backlog:hasExecutionCadence backlog:Cadence_TaskByTask ; ", "") + CC.replace(" ; backlog:cadenceChangeRuling x:R", ""))
expect("3: a change whose lineage still commits into time boxes, and which names no ruling, is refused on both counts",
       fires(boxed, "CC", "must agree") and fires(boxed, "CC", "ruling that decided it"))
txt = open(SH).read()
clause = "FILTER NOT EXISTS { $this backlog:hasState backlog:Done ; backlog:iterationEnd ?end . ?cc backlog:changesCadenceOf ?l ; backlog:cadenceChangedAt ?at . FILTER (?end <= ?at) }"
expect("4: the history clause is in the shapes", txt.count(clause) == 1)
with tempfile.NamedTemporaryFile("w", suffix=".ttl", delete=False) as tf:
    tf.write(txt.replace(clause, "")); mut = tf.name
expect("4: a copy of the shapes without it refuses the finished box again, so the case can fail", fires(run(LIN + CC + BOXES, mut), "Before", "TBT_ITERATION"))
os.remove(mut)
DONE_AFTER = 'x:SA a backlog:Story ; backlog:belongsToLineage x:L ; backlog:hasState backlog:Done ; backlog:memberOfContainer x:Ended ; backlog:finishedAt "2026-12-03T09:00:00Z"^^xsd:dateTime .\n'
DONE_BEFORE = 'x:SB a backlog:Story ; backlog:belongsToLineage x:L ; backlog:hasState backlog:Done ; backlog:memberOfContainer x:Ended ; backlog:finishedAt "2026-12-01T09:00:00Z"^^xsd:dateTime .\n'
DONE_NOTIME = 'x:SN a backlog:Story ; backlog:belongsToLineage x:L ; backlog:hasState backlog:Done ; backlog:memberOfContainer x:Ended .\n'
FIN = "finished work"
expect("5: a story of the ended box finished after the change does not make the dissolution one that finished work", not fires(run(LIN + CC + BOXES + DONE_AFTER), "Dz", FIN))
expect("5: a story finished before the change still does", fires(run(LIN + CC + BOXES + DONE_BEFORE), "Dz", FIN))
expect("5: a finished story with no finish time still does", fires(run(LIN + CC + BOXES + DONE_NOTIME), "Dz", FIN))
expect("5: with no change recorded a story finished after it still does", fires(run(LIN + BOXES + DONE_AFTER), "Dz", FIN))
clause5 = "FILTER NOT EXISTS { ?k backlog:belongsToLineage ?kl . ?kl backlog:hasExecutionCadence backlog:Cadence_TaskByTask . ?cc backlog:changesCadenceOf ?kl ; backlog:cadenceChangedAt ?at . ?m backlog:finishedAt ?fin . FILTER (?fin >= ?at) }"
expect("5: the finished-member clause is in the shapes", txt.count(clause5) == 1)
with tempfile.NamedTemporaryFile("w", suffix=".ttl", delete=False) as tf:
    tf.write(txt.replace(clause5, "")); mut = tf.name
expect("5: a copy of the shapes without it refuses the story finished after the change, so the case can fail", fires(run(LIN + CC + BOXES + DONE_AFTER, mut), "Dz", FIN))
os.remove(mut)
print("VERDICT   : " + ("PASS -- %d expectations hold" % (19 - len(bad)) if not bad else "FAIL -- " + "; ".join(bad)))
sys.exit(1 if bad else 0)
