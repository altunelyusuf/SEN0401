#!/usr/bin/env python3
# register-use: none (it reads no register; it builds scratch repositories of its own)
"""backlog_oe_home_probe v1.1.0 -- BRSF finds the OE tools in both layouts (Lineage 29, IK-S110, ruling G265; v1.1.0: cases 6 and 7, repair after the independent review).

  1 a package that is a folder of a repository holding repo-tooling (the monorepo layout) is not standalone, and its OE root is that repository;
  2 a package that is the whole of its repository is standalone, and its OE root is the monorepo beside it (or BRSF_OE_ROOT);
  3 with no monorepo anywhere the OE root is None, and the places looked in are named;
  4 the link tree of a standalone package holds the package's ontology files under its own name and the monorepo's other ontology files, and leaves
    out the monorepo's own (retired) copy of the package;
  5 the release tool's dry run in a standalone package plans no public copy and no public push, and in the monorepo layout it still does;
  6 with no monorepo anywhere, the release refuses before its first step and names the places it looked in, and so does its dry run;
  7 the gate, in the package's own repository: the version freeze and the release-item accounting measure from the copy of the last monorepo release
    until a release is made there, fail when they cannot run, and the accounting is given no "./" prefix (with it, every changed file was skipped).
Exit 0 when every expectation holds."""
import glob, os, re, shutil, subprocess, sys, tempfile, importlib.util
GATE = None
HERE = os.path.dirname(os.path.abspath(__file__))
sv = lambda p: [int(x) for x in re.findall(r"_v(\d+)_(\d+)_(\d+)\.", p)[0]]
MOD = sorted(glob.glob(os.path.join(HERE, "backlog_oe_home_v*.py")), key=sv)[-1]
REL = sorted(glob.glob(os.path.join(HERE, "backlog_release_tool_v*.py")), key=sv)[-1]
GATE = sorted(glob.glob(os.path.join(HERE, "backlog_gate_v*.sh")), key=sv)[-1]
if sys.argv[1:] == ["--deps"]:
    print("\n".join([MOD, REL, GATE, os.path.abspath(__file__)])); sys.exit(0)
sp = importlib.util.spec_from_file_location("oeh", MOD); oeh = importlib.util.module_from_spec(sp); sp.loader.exec_module(oeh)
bad = []; N = [0]
def expect(n, ok, d=""):
    N[0] += 1
    print(("PASS  " if ok else "FAIL  ") + n + (" (%s)" % d if d and not ok else ""))
    if not ok: bad.append(n)
def git_init(d): subprocess.run(["git", "init", "-q", d], check=True)
def put(p, text=""):
    os.makedirs(os.path.dirname(p), exist_ok=True); open(p, "w").write(text)
T = tempfile.mkdtemp(prefix="oe_home_probe_"); os.environ.pop("BRSF_OE_ROOT", None)
try:
    # the monorepo: repo-tooling, another package, and a retired copy of the package
    mono = os.path.join(T, "ontologies"); git_init(mono)
    put(os.path.join(mono, "repo-tooling", "oe_publish_v1_0_0.sh"), "#\n")
    put(os.path.join(mono, "other", "01-ontologies", "other_tbox_v1_0_0.ttl"), "# other\n")
    put(os.path.join(mono, "pkg", "RETIRED_v1_0_0.md"), "retired\n"); put(os.path.join(mono, "pkg", "01-ontologies", "pkg_tbox_v1_0_0.ttl"), "# old\n")
    # 1: the monorepo layout
    inner = os.path.join(mono, "pkg")
    expect("1 a folder of the monorepo is not standalone", not oeh.standalone(inner))
    expect("1 its OE root is the monorepo", oeh.oe_root(inner) == os.path.realpath(mono))
    # 2: the package in its own repository, beside the monorepo
    own = os.path.join(T, "pkg"); git_init(own); put(os.path.join(own, "01-ontologies", "pkg_tbox_v2_0_0.ttl"), "# new\n")
    expect("2 a package that is its repository is standalone", oeh.standalone(own))
    expect("2 its OE root is the monorepo beside it", oeh.oe_root(own) == os.path.realpath(mono))
    elsewhere = os.path.join(T, "far"); os.makedirs(elsewhere); own2 = os.path.join(elsewhere, "pkg"); git_init(own2)
    os.environ["BRSF_OE_ROOT"] = mono
    expect("2 BRSF_OE_ROOT names the monorepo when it is not beside", oeh.oe_root(own2) == os.path.realpath(mono))
    # 3: none
    os.environ["BRSF_OE_ROOT"] = os.path.join(T, "nowhere")
    expect("3 with no monorepo the OE root is None and the places looked in are named", oeh.oe_root(own2) is None and any("nowhere" in w for w in oeh.where_looked(own2)))
    os.environ.pop("BRSF_OE_ROOT", None)
    # 4: the link tree
    root, pfx = oeh.link_root(own, os.path.realpath(mono), os.path.join(T, "tree"))
    have = sorted(os.path.relpath(os.path.join(dp, f), root) for dp, _, fns in os.walk(root) for f in fns)
    expect("4 the link tree holds the package under its name and the other package, not the retired copy, and is judged under the package's name",
           pfx == "pkg/" and "pkg/01-ontologies/pkg_tbox_v2_0_0.ttl" in have and "other/01-ontologies/other_tbox_v1_0_0.ttl" in have
           and "pkg/01-ontologies/pkg_tbox_v1_0_0.ttl" not in have and "pkg/RETIRED_v1_0_0.md" not in have, str(have))
    # 5: the release tool's plan in both layouts (dry run; nothing is run)
    def plan(pkgdir):
        tl = os.path.join(pkgdir, "03-tooling"); os.makedirs(tl, exist_ok=True)
        for f in (REL, MOD): shutil.copy(f, tl)
        put(os.path.join(tl, "backlog_gate_v1_0_0.sh"), "#\n"); put(os.path.join(pkgdir, "VERSION.txt"), "0.0.1\n")
        put(os.path.join(pkgdir, "04-documentation", "CHANGELOG_v1_0_0.md"), "# Changelog\n\n## v0.0.2 \u2014 2026-12-02 (a probe entry)\n\nThe probe plans a release and runs nothing.\n\n**Unplanned work:** the probe's own scratch package.\n")
        r = subprocess.run([sys.executable, "-B", os.path.join(tl, os.path.basename(REL)), "release", "0.0.2", "--dry-run"], capture_output=True, text=True,
                           env=dict(os.environ, BRSF_PUBLISHER_DIR=os.path.join(mono, "repo-tooling")))
        return r.stdout + r.stderr
    o_own = plan(own); o_mono = plan(inner)
    expect("5 standalone: the release plans no public copy and no public push", "publisher" in o_own and "public copy" not in o_own and "public push" not in o_own, o_own[-300:])
    expect("5 monorepo layout: the release still plans the public copy and its push", "public copy" in o_mono and "public push" in o_mono, o_mono[-300:])
    # 6: no monorepo anywhere: the release refuses before any step, and the dry run names the places too
    lone = os.path.join(T, "lone", "pkg"); git_init(lone)
    tl = os.path.join(lone, "03-tooling"); os.makedirs(tl)
    for f in (REL, MOD): shutil.copy(f, tl)
    put(os.path.join(tl, "backlog_gate_v1_0_0.sh"), "#\n"); put(os.path.join(lone, "VERSION.txt"), "0.0.1\n")
    put(os.path.join(lone, "04-documentation", "CHANGELOG_v1_0_0.md"), "# Changelog\n\n## v0.0.2 \u2014 2026-12-02 (a probe entry)\n\nThe probe plans a release.\n\n**Unplanned work:** the probe's own scratch package.\n")
    env = {k: v for k, v in os.environ.items() if k not in ("BRSF_OE_ROOT", "BRSF_PUBLISHER_DIR")}
    env["BRSF_OE_ROOT"] = os.path.join(T, "nowhere"); env["BRSF_WORK"] = os.path.join(T, "work")
    rd = subprocess.run([sys.executable, "-B", os.path.join(tl, os.path.basename(REL)), "release", "0.0.2", "--dry-run"], capture_output=True, text=True, env=env, timeout=120)
    expect("6 with no monorepo the dry run names the places looked in", rd.returncode != 0 and "looked in" in rd.stdout + rd.stderr and "nowhere" in rd.stdout + rd.stderr, (rd.stdout + rd.stderr)[-300:])
    rr = subprocess.run([sys.executable, "-B", os.path.join(tl, os.path.basename(REL)), "release", "0.0.2"], capture_output=True, text=True, env=env, timeout=120)
    oo = rr.stdout + rr.stderr
    expect("6 with no monorepo the release refuses before its first step and names the places looked in",
           rr.returncode != 0 and "looked in" in oo and "nowhere" in oo and open(os.path.join(lone, "VERSION.txt")).read() == "0.0.1\n" and not os.path.exists(os.path.join(T, "work")), oo[-300:])
    # 7: the gate's two release-wide sections in the home layout (read as text: the gate runs only on the full package)
    g = open(GATE).read()
    expect("7 in the home the baseline falls back to the first commit adding 06-package-provenance", 'HOME_LAYOUT' in g and "--diff-filter=A --format=%H -- 06-package-provenance" in g)
    expect("7 in the home the two sections fail when they cannot run", g.count('[ -n "$HOME_LAYOUT" ] && { echo "  FAILED') == 2)
    expect("7 the accounting is given no ./ prefix", '[ "$PREFIX" = "./" ] && PREFIX=""' in g)
finally:
    shutil.rmtree(T, ignore_errors=True)
print("VERDICT   : " + ("PASS -- %d expectations hold" % N[0] if not bad else "FAIL -- " + "; ".join(bad)))
sys.exit(1 if bad else 0)
