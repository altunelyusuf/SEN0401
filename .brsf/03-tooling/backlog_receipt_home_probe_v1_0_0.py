#!/usr/bin/env python3
# register-use: none (it reads no register; it builds scratch repositories of its own)
"""backlog_receipt_home_probe v1.0.0 -- in BRSF's own repository the OE publisher reuses the gate's pass, and the release does not drop unpushed history
(Lineage 29, IK-S118, a defect of IK-S110; ruling G265).

  1 the head the gate receipt is bound to is read from the target the release gives the publisher: the home's own repository when the package is the
    whole of its repository, the publisher's default (the monorepo) when it is a folder of one; an explicit OE_TARGET_REPO wins in both (a git shim
    records the URL that ls-remote is asked);
  2 the receipt's extra folder is found as the publisher finds it: OE_UPSTREAM; ../oe-pack of the stage; the one ../*/oe-pack; none when there are two;
  3 a receipt written by the release tool for a scratch stage is accepted by the receipt check run as the publisher runs it (in the stage, with the
    upstream it resolves) when one oe-pack is beside the stage, and when there are two;
  4 the release's pre-check refuses local commits not on origin, and says nothing of them once they are pushed;
  5 two planted faults: the head read from the publisher's default in the home; the extra folder read as ../oe-pack only.
Exit 0 when every expectation holds."""
import glob, os, re, shutil, stat, subprocess, sys, tempfile, importlib.util
HERE = os.path.dirname(os.path.abspath(__file__))
sv = lambda p: [int(x) for x in re.findall(r"_v(\d+)_(\d+)_(\d+)\.", p)[0]]
TOOL = sorted(glob.glob(os.path.join(HERE, "backlog_release_tool_v*.py")), key=sv)[-1]
OEH = sorted(glob.glob(os.path.join(HERE, "backlog_oe_home_v*.py")), key=sv)[-1]
if sys.argv[1:] == ["--deps"]:
    print("\n".join([TOOL, OEH, os.path.abspath(__file__)])); sys.exit(0)
def find_receipt_tool():
    sp = importlib.util.spec_from_file_location("oeh", OEH); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
    oe = m.oe_root(os.path.dirname(HERE))
    r = sorted(glob.glob(os.path.join(oe, "repo-tooling", "oe_gate_receipt_v*.py")), key=sv) if oe else []
    return r[-1] if r else None
RECEIPT = find_receipt_tool()
bad = []
def expect(n, ok, d=""):
    print(("PASS  " if ok else "FAIL  ") + n + (" (%s)" % d if d and not ok else ""))
    if not ok: bad.append(n)
REALGIT = shutil.which("git")
def git(d, *a): return subprocess.run([REALGIT, "-c", "user.email=p@p", "-c", "user.name=p", *a], cwd=d, capture_output=True, text=True, check=True).stdout
def load(toolpath, pkgdir):
    """The release tool as it runs from PKGDIR/03-tooling (its PKG, REPO and layout are read from where it sits)."""
    tl = os.path.join(pkgdir, "03-tooling"); os.makedirs(tl, exist_ok=True)
    dst = os.path.join(tl, os.path.basename(TOOL)); shutil.copy(toolpath, dst); shutil.copy(OEH, os.path.join(tl, os.path.basename(OEH)))
    sp = importlib.util.spec_from_file_location("rt_%d" % abs(hash(pkgdir + toolpath)), dst); m = importlib.util.module_from_spec(sp)
    cwd = os.getcwd(); os.chdir(pkgdir)
    try: sp.loader.exec_module(m)
    finally: os.chdir(cwd)
    return m
def shim(t):
    """A git that records the URL ls-remote is asked for and answers with a fixed head; every other command is the real git."""
    d = os.path.join(t, "shim"); os.makedirs(d, exist_ok=True); log = os.path.join(t, "asked.txt")
    p = os.path.join(d, "git")
    open(p, "w").write('#!/bin/sh\nif [ "$1" = "ls-remote" ]; then echo "$2" >> "%s"; echo "1111111111111111111111111111111111111111\tHEAD"; exit 0; fi\nexec "%s" "$@"\n' % (log, REALGIT))
    os.chmod(p, os.stat(p).st_mode | stat.S_IEXEC)
    return d, log
def asked_for(m, d, log, env):
    if os.path.exists(log): os.remove(log)
    old = dict(os.environ); os.environ.update(env); os.environ["PATH"] = d + os.pathsep + old.get("PATH", "")
    try: m.origin_head()
    finally: os.environ.clear(); os.environ.update(old)
    return open(log).read().strip() if os.path.exists(log) else ""
def cases(toolpath):
    R = {}
    with tempfile.TemporaryDirectory() as t:
        d, log = shim(t)
        home = os.path.join(t, "backlog-roadmap-framework"); os.makedirs(os.path.join(home, "repo-tooling")); subprocess.run([REALGIT, "init", "-q", home], check=True)
        open(os.path.join(home, "VERSION.txt"), "w").write("1.0.0\n")
        mh = load(toolpath, home)
        clean = {"OE_TARGET_REPO": "", "OE_TARGET_URL": ""}
        def ask(m, extra):
            e = dict(clean); e.update(extra)
            env = {k: v for k, v in e.items() if v}
            for k in [k for k, v in e.items() if not v]: os.environ.pop(k, None)
            return asked_for(m, d, log, env)
        u = ask(mh, {})
        R["1 in the home the receipt's head is read from the home's own repository"] = u.endswith("/altunelyusuf/backlog-roadmap-framework.git")
        R["1 in the home an explicit OE_TARGET_REPO wins"] = ask(mh, {"OE_TARGET_REPO": "someone/else"}).endswith("/someone/else.git")
        mono = os.path.join(t, "mono"); pk = os.path.join(mono, "backlog-roadmap-framework"); os.makedirs(os.path.join(mono, "repo-tooling")); os.makedirs(pk)
        subprocess.run([REALGIT, "init", "-q", mono], check=True); open(os.path.join(pk, "VERSION.txt"), "w").write("1.0.0\n")
        mm = load(toolpath, pk)
        R["1 in the monorepo layout the head is the publisher's default, as before"] = not ask(mm, {}).endswith("/altunelyusuf/backlog-roadmap-framework.git")
        # 2: the extra folder
        st = os.path.join(t, "u", "stage"); os.makedirs(st)
        class _NoUp:   # a tool without upstream_of (before 1.24.0) resolves nothing as the publisher does: every case of 2 fails
            @staticmethod
            def upstream_of(_): return None
        mu = mh if hasattr(mh, "upstream_of") else _NoUp
        os.environ.pop("OE_UPSTREAM", None)
        R["2 none beside the stage: no extra folder"] = mu.upstream_of(st) == ""
        os.makedirs(os.path.join(t, "u", "sib1", "oe-pack"))
        R["2 the one ../*/oe-pack is the extra folder"] = os.path.realpath(mu.upstream_of(st) or "/") == os.path.realpath(os.path.join(t, "u", "sib1", "oe-pack"))
        os.makedirs(os.path.join(t, "u", "sib2", "oe-pack"))
        R["2 two of them: none, as the publisher decides"] = mu.upstream_of(st) == ""
        os.makedirs(os.path.join(t, "u", "oe-pack"))
        R["2 ../oe-pack is taken first"] = os.path.realpath(mu.upstream_of(st) or "/") == os.path.realpath(os.path.join(t, "u", "oe-pack"))
        os.environ["OE_UPSTREAM"] = "/somewhere"
        R["2 OE_UPSTREAM wins"] = mu.upstream_of(st) == "/somewhere"
        os.environ.pop("OE_UPSTREAM", None)
        # 3: written by the release tool, checked as the publisher checks
        if RECEIPT:
            for n in (1, 2):
                w = os.path.join(t, "w%d" % n); sg = os.path.join(w, "stage"); os.makedirs(sg); open(os.path.join(sg, "f.txt"), "w").write("x\n")
                for i in range(n): os.makedirs(os.path.join(w, "s%d" % i, "oe-pack")); open(os.path.join(w, "s%d" % i, "oe-pack", "a"), "w").write("a\n")
                pubdir = os.path.dirname(RECEIPT)
                old = dict(os.environ); os.environ["PATH"] = d + os.pathsep + old.get("PATH", "")
                try: ok = mh.write_receipt(sg, pubdir, 1)
                finally: os.environ.clear(); os.environ.update(old)
                # the publisher, in the stage: UPX from OE_UPSTREAM, ../oe-pack or the one ../*/oe-pack (oe_publish 1.29.0 resolve_upstream)
                c = sorted(glob.glob(os.path.join(w, "*", "oe-pack")))
                args = ["--extra", os.path.relpath(c[0], sg)] if len(c) == 1 else []
                r = subprocess.run([sys.executable, "-B", RECEIPT, "check", sg, "--origin", "1111111111111111111111111111111111111111"] + args, cwd=sg, capture_output=True, text=True)
                R["3 %s oe-pack beside the stage: the publisher reuses the release tool's receipt" % ("one" if n == 1 else "two")] = ok and r.returncode == 0
        # 4: unpushed commits
        o = os.path.join(t, "o.git"); subprocess.run([REALGIT, "init", "-q", "--bare", o], check=True)
        h4 = os.path.join(t, "p4", "backlog-roadmap-framework"); os.makedirs(os.path.join(h4, "04-documentation")); os.makedirs(os.path.join(h4, "repo-tooling"))
        subprocess.run([REALGIT, "init", "-q", h4], check=True); git(h4, "remote", "add", "origin", o)
        open(os.path.join(h4, "VERSION.txt"), "w").write("1.0.0\n"); open(os.path.join(h4, "04-documentation", "CHANGELOG_v1_1_0.md"), "w").write("## v1.0.1 — x\n")
        open(os.path.join(h4, "repo-tooling", "r"), "w").write("r\n"); load(toolpath, h4)
        git(h4, "add", "-A"); git(h4, "commit", "-q", "-m", "c"); git(h4, "push", "-q", "origin", "HEAD:main")
        open(os.path.join(h4, "later.txt"), "w").write("l\n"); git(h4, "add", "-A"); git(h4, "commit", "-q", "-m", "not pushed")
        pf = lambda: subprocess.run([sys.executable, "-B", os.path.join(h4, "03-tooling", os.path.basename(TOOL)), "preflight", "1.0.1"], capture_output=True, text=True, cwd=h4).stdout
        R["4 a local commit not on origin is refused"] = "not on origin" in pf()
        git(h4, "push", "-q", "origin", "HEAD:main")
        R["4 once pushed, nothing is said of it"] = "not on origin" not in pf()
    return R
for k, v in cases(TOOL).items(): expect(k, v)
if not RECEIPT: print("NOTE  the OE monorepo's oe_gate_receipt was not found; case 3 was not run")
src = open(TOOL).read()
for what, old, new in (("the head read from the publisher's default in the home", "    if STANDALONE:   # v1.24.0 (IK-S118): the target", "    if False:   # v1.24.0 (IK-S118): the target"),
                       ("the extra folder read as ../oe-pack only", "    c = sorted(glob.glob(os.path.join(stage, \"..\", \"*\", \"oe-pack\")))\n    return c[0] if len(c) == 1 else \"\"", "    return \"\"")):
    if src.count(old) != 1:
        expect("mutant text found: " + what, False); continue
    with tempfile.TemporaryDirectory() as md:
        mp = os.path.join(md, os.path.basename(TOOL)); open(mp, "w").write(src.replace(old, new))
        expect("5 mutant caught: " + what, not all(cases(mp).values()))
print("VERDICT:", "PASS" if not bad else "FAIL (%d)" % len(bad))
sys.exit(1 if bad else 0)
