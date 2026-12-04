#!/usr/bin/env python3
# register-use: none (it reads no register; it builds scratch repositories of its own)
"""backlog_span_witness_probe v1.1.0 -- one witness across BRSF's move to its own repository (Lineage 29, IK-S111, ruling G265).

The register's history before the move lives in the retired folder of the OE monorepo; after it, in the package's own repository. Two scratch
repositories are built the same way: OLD (a monorepo folder, retired by a commit that adds a RETIRED notice, then changed again after it on another
branch, as happened in the real monorepo) and NEW (the package at its root, its first commit a copy).

  1 order check: a record made before the move is first seen in OLD, with its OLD ordinal; a record made after is first seen in NEW, with an ordinal
    above every OLD one; the plain NEW witness (mutant: no history) dates the old record at the copy commit;
  2 order check: a commit of either history is dated; an OLD token (a commit or a tag) holds what OLD first shows; an OLD token cannot hold what first
    appears after the move;
  3 order check: history_root finds OLD only when its folder holds a RETIRED notice; retirement_cut finds the retiring commit with another branch
    checked out, and names the commits made in the folder after it; a record added there after the retirement is not dated in OLD (mutant: OLD read at
    its HEAD dates it there);
  4 order check, witness branch (v1.1.0): a lineage read on a work branch of OLD that does not hold a record OLD's history holds leaves it unwitnessed,
    as before the move (mutant: without the guard it is dated in NEW at the copy); a record OLD never held is dated in NEW;
  5 flow trace: a finish later than the OLD commit that first recorded it Done is a future_finish with --history and goes unseen without it (mutant);
    a late finish written in OLD after the retirement is not read with --history-ref (mutant: without it, it is); a late finish on the NEW side is a
    future_finish; a clean register passes;
  6 gate: the flow-point section passes --history with --history-ref, guarded by the RETIRED notice; this probe is in the probe list.
Exit 0 when every expectation holds."""
import glob, os, re, shutil, subprocess, sys, tempfile, importlib.util
HERE = os.path.dirname(os.path.abspath(__file__))
sv = lambda p: [int(x) for x in re.findall(r"_v(\d+)_(\d+)_(\d+)\.", p)[0]]
ORD = sorted(glob.glob(os.path.join(HERE, "backlog_lineage_order_check_v*.py")), key=sv)[-1]
TRC = sorted(glob.glob(os.path.join(HERE, "backlog_flow_point_git_trace_v*.py")), key=sv)[-1]
GATE = sorted(glob.glob(os.path.join(HERE, "backlog_gate_v*.sh")), key=sv)[-1]
if sys.argv[1:] == ["--deps"]:
    print("\n".join([ORD, TRC, GATE, os.path.abspath(__file__)])); sys.exit(0)
sp = importlib.util.spec_from_file_location("ordchk", ORD); oc = importlib.util.module_from_spec(sp); sp.loader.exec_module(oc)
bad = []
def expect(n, ok, d=""):
    print(("PASS  " if ok else "FAIL  ") + n + (" (%s)" % d if d and not ok else ""))
    if not ok: bad.append(n)
HEAD = "@prefix backlog: <http://example.org/backlog#> .\n@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .\n@prefix fw: <http://example.org/backlog#> .\n"
dtl = lambda v: f'"{v}"^^xsd:dateTime'
def item(n, state, start=None, fin=None):
    t = f"fw:{n} a backlog:Task ; backlog:hasState backlog:{state}"
    if start: t += f" ; backlog:startedAt {dtl(start)}"
    if fin: t += f" ; backlog:finishedAt {dtl(fin)}"
    return t + " .\n"
def git(repo, *a): return subprocess.run(["git", "-C", repo, *a], capture_output=True, text=True, check=True).stdout.strip()
def commit(repo, msg, when):
    env = dict(os.environ, GIT_AUTHOR_DATE=when, GIT_COMMITTER_DATE=when, GIT_AUTHOR_NAME="p", GIT_AUTHOR_EMAIL="p@x", GIT_COMMITTER_NAME="p", GIT_COMMITTER_EMAIL="p@x")
    subprocess.run(["git", "-C", repo, "add", "-A"], check=True, env=env)
    subprocess.run(["git", "-C", repo, "commit", "-q", "-m", msg], check=True, env=env)
    return git(repo, "rev-parse", "--short", "HEAD")
def put(p, text):
    os.makedirs(os.path.dirname(p), exist_ok=True); open(p, "w").write(text)
T = tempfile.mkdtemp(prefix="span_witness_probe_")
try:
    old = os.path.join(T, "ontologies"); new = os.path.join(T, "pkg")
    for d in (old, new): subprocess.run(["git", "init", "-q", "-b", "main", d], check=True)
    OREG = "pkg/01-ontologies/reg_v1_0_0.ttl"
    put(os.path.join(old, OREG), HEAD + item("OLDA", "InProgress", "2026-10-01T09:00:00Z") + item("FUT", "InProgress", "2026-10-01T09:00:00Z"))
    h1 = commit(old, "one", "2026-10-01T10:00:00+00:00")
    git(old, "branch", "wip")                                   # a work branch that stops here: it never holds OLDC
    S_OLD = item("OLDA", "Done", "2026-10-01T09:00:00Z", "2026-10-01T11:00:00Z") + item("FUT", "Done", "2026-10-01T09:00:00Z", "2026-11-20T12:00:00Z") + item("OLDC", "Proposed")
    put(os.path.join(old, OREG), HEAD + S_OLD); h2 = commit(old, "two", "2026-10-02T10:00:00+00:00")
    git(old, "tag", "rel-two")
    put(os.path.join(old, "pkg", "RETIRED_v1_0_0.md"), "retired\n"); hcut = commit(old, "retire", "2026-11-30T10:00:00+00:00")
    # after the retirement, on another branch: a stray record and a stray late finish in the folder (they are not the package's history)
    git(old, "checkout", "-q", "-b", "stray")
    put(os.path.join(old, OREG), HEAD + S_OLD.replace('"2026-10-01T11:00:00Z"', '"2026-12-05T11:00:00Z"') + item("STRAY", "Proposed"))
    hstray = commit(old, "stray after retirement", "2026-11-30T11:00:00+00:00")
    NREG = "01-ontologies/reg_v1_0_1.ttl"
    put(os.path.join(new, NREG), HEAD + S_OLD); n1 = commit(new, "copy", "2026-12-01T10:00:00+00:00")
    put(os.path.join(new, NREG), HEAD + S_OLD + item("NEWB", "Proposed") + item("STRAY", "Proposed")); n2 = commit(new, "newb", "2026-12-01T11:00:00+00:00")

    # 3 first: the cut
    cut, later = oc.retirement_cut(old, "pkg")
    expect("retirement_cut finds the retiring commit with another branch checked out", cut is not None and cut.startswith(hcut), str(cut))
    expect("retirement_cut names the commits made in the folder after it", len(later) == 1 and later[0].startswith(hstray), str(later))
    ow = oc.GitWitness(old, "pkg/01-ontologies", cut); nw = oc.GitWitness(new, "01-ontologies")
    span = oc.SpanWitness(ow, nw)
    # 1
    f_old = span.first("OLDA", "fw:"); f_new = span.first("NEWB", "fw:")
    expect("a record made before the move is first seen in the old history", f_old is not None and f_old[0] == h1, str(f_old))
    expect("a record made after the move is ordered after every old commit", f_new is not None and f_new[0] == n2 and f_new[1] > len(ow._ordinal_index()) and f_new[1] > f_old[1], str(f_new))
    m = oc.GitWitness(new, "01-ontologies").first("OLDA", "fw:")
    expect("mutant: without the history the old record is dated at the copy commit", m is not None and m[0] == n1, str(m))
    fs = span.first("STRAY", "fw:")
    expect("a record added to the old folder after its retirement is not dated in the old history", fs is not None and fs[0] == n2, str(fs))
    ms = oc.SpanWitness(oc.GitWitness(old, "pkg/01-ontologies"), nw).first("STRAY", "fw:")
    expect("mutant: the old history read at its HEAD dates that record there", ms is not None and ms[0] == hstray, str(ms))
    # 2
    expect("an old commit is dated through the span", span.commit_date(h2) == "2026-10-02")
    expect("a new commit is dated through the span", span.commit_date(n2) == "2026-12-01")
    expect("an old commit token holds a record first seen in the old history", span.holds(h1, hcut) is True)
    expect("an old release tag holds a record first seen in the old history", span.holds(h1, "rel-two") is True)
    expect("an old token cannot hold a record first seen after the move", span.holds(n2, hcut) is False)
    expect("a commit made in the old folder after the retirement is not held by the old history", ow.is_ancestor(hstray) is False)
    # 4 witness branch
    bw = oc.SpanWitness(oc.GitWitness(old, "pkg/01-ontologies", "wip"), oc.GitWitness(new, "01-ontologies"), guard=oc.GitWitness(old, "pkg/01-ontologies", cut), cut=cut)
    expect("on a work branch, a record made before the move off the branch stays unwitnessed", bw.first("OLDC", "fw:") is None)
    bm = oc.SpanWitness(oc.GitWitness(old, "pkg/01-ontologies", "wip"), oc.GitWitness(new, "01-ontologies"))
    mm = bm.first("OLDC", "fw:")
    expect("mutant: without the guard that record is dated in the home at the copy", mm is not None and mm[0] == n1, str(mm))
    fb = bw.first("NEWB", "fw:")
    expect("on a work branch, a record the old history never held is dated in the home", fb is not None and fb[0] == n2, str(fb))
    fa = bw.first("OLDA", "fw:")
    expect("on a work branch, a record the branch holds is dated on it", fa is not None and fa[0] == h1, str(fa))
    # 3 history_root
    os.environ["BRSF_HISTORY_ROOT"] = old
    git(old, "checkout", "-q", "main")
    hr = oc.history_root(os.path.join(new, "01-ontologies"), new)
    expect("history_root finds the retired folder named like the package", hr is not None and hr[0] == os.path.realpath(old) and hr[1] == "pkg", str(hr))
    os.rename(os.path.join(old, "pkg", "RETIRED_v1_0_0.md"), os.path.join(T, "RETIRED_hold.md"))
    hr2 = oc.history_root(os.path.join(new, "01-ontologies"), new)
    expect("history_root finds nothing when the folder has no RETIRED notice", not hr2 or hr2[0] is None, str(hr2))
    os.rename(os.path.join(T, "RETIRED_hold.md"), os.path.join(old, "pkg", "RETIRED_v1_0_0.md"))
    os.environ.pop("BRSF_HISTORY_ROOT", None)
    git(old, "checkout", "-q", "stray")
    # 5 flow trace
    def tr(*extra):
        r = subprocess.run([sys.executable, TRC, new, NREG, *extra], capture_output=True, text=True, timeout=300)
        return r.returncode, r.stdout
    def ff(out): m_ = re.search(r"^future_finish: \d+ (\[.*\])", out, re.M); return m_.group(1) if m_ else ""
    rc, out = tr("--history", old, OREG, "--history-ref", cut)
    expect("with --history the planted late finish is a future_finish", rc == 2 and "'FUT'" in ff(out) and "'OLDA'" not in ff(out), out[-300:])
    rc0, out0 = tr()
    expect("mutant: without --history the late finish goes unseen", rc0 == 0 and "'FUT'" not in out0)
    put(os.path.join(new, NREG), HEAD + item("OLDA", "Done", "2026-10-01T09:00:00Z", "2026-10-01T11:00:00Z") + item("NEWB", "Proposed")); commit(new, "drop", "2026-12-01T12:00:00+00:00")
    rc1, out1 = tr("--history", old, OREG, "--history-ref", cut)
    expect("a clean register passes with --history and --history-ref", rc1 == 0, out1[-300:])
    put(os.path.join(old, OREG), HEAD + item("OLDA", "Done", "2026-10-01T09:00:00Z", "2026-10-01T11:00:00Z") + item("STRAY2", "Done", "2026-09-30T09:00:00Z", "2026-10-01T09:00:00Z")); commit(old, "stray 2", "2026-09-01T12:00:00+00:00")
    put(os.path.join(new, NREG), HEAD + item("OLDA", "Done", "2026-10-01T09:00:00Z", "2026-10-01T11:00:00Z") + item("NEWB", "Proposed") + item("STRAY2", "Done", "2026-09-30T09:00:00Z", "2026-10-01T09:00:00Z")); commit(new, "stray2 in home", "2026-12-01T12:10:00+00:00")
    rcm, outm = tr("--history", old, OREG)
    expect("mutant: without --history-ref a Done written in the old folder after the retirement (dated before its finish) is read", rcm == 2 and "'STRAY2'" in ff(outm), outm[-300:])
    rcc, outc = tr("--history", old, OREG, "--history-ref", cut)
    expect("with --history-ref that later commit is not read", rcc == 0, outc[-300:])
    put(os.path.join(new, NREG), HEAD + item("OLDA", "Done", "2026-10-01T09:00:00Z", "2026-10-01T11:00:00Z") + item("NEWB", "InProgress", "2026-12-01T11:30:00Z") + item("STRAY2", "Done", "2026-09-30T09:00:00Z", "2026-10-01T09:00:00Z")); commit(new, "newb start", "2026-12-01T12:30:00+00:00")
    put(os.path.join(new, NREG), HEAD + item("OLDA", "Done", "2026-10-01T09:00:00Z", "2026-10-01T11:00:00Z") + item("NEWB", "Done", "2026-12-01T11:30:00Z", "2026-12-09T09:00:00Z") + item("STRAY2", "Done", "2026-09-30T09:00:00Z", "2026-10-01T09:00:00Z")); commit(new, "newb done", "2026-12-01T13:00:00+00:00")
    rcn, outn = tr("--history", old, OREG, "--history-ref", cut)
    expect("a late finish on the home's side of the move is a future_finish", rcn == 2 and "'NEWB'" in ff(outn), outn[-300:])
    # 6 gate wiring
    g = open(GATE).read()
    expect("the gate passes --history with --history-ref to the flow trace", 'HISTARGS=(--history "$HISTROOT" "$HOLD" --history-ref "$HCUT")' in g and '"${HISTARGS[@]}"' in g)
    expect("the gate cuts at the earliest commit on any ref that adds the RETIRED notice, and fails when none does", "log --all --diff-filter=A" in g and "that no commit adds" in g)
    expect("this probe is in the gate's probe list", "backlog_span_witness_probe" in g.split("PROBE_LIST=", 1)[1].split("\n", 1)[0])
finally:
    shutil.rmtree(T, ignore_errors=True)
print("VERDICT:", "PASS" if not bad else "FAIL (%d)" % len(bad))
sys.exit(1 if bad else 0)
