#!/usr/bin/env python3
# register-use: none (it reads no register; it builds scratch repositories of its own)
"""backlog_manifest_home_probe v1.0.0 -- the release manifest of a package at the root of its own repository lists no file of git's own folder
(Lineage 29, IK-S116, a defect of IK-S110; ruling G265).

  1 a package at the root of its own repository (with .git a folder): the manifest lists every file of the package and none under .git; the OE
    publisher's manifest self-check (verify_manifest of the OE monorepo, when it is found) verifies it after a change inside .git;
  2 the same with .git a file (a worktree): the file is listed, as the publisher's check reads it as a file, and that check verifies the manifest;
  3 a package in a folder of a repository: the manifest is as before (every file of the folder, the package's own paths);
  4 two planted faults: the builder walks .git again (case 1 fails); the builder skips more than .git (case 1 or 3 fails).
Exit 0 when every expectation holds."""
import glob, os, re, shutil, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
sv = lambda p: [int(x) for x in re.findall(r"_v(\d+)_(\d+)_(\d+)\.", p)[0]]
BM = sorted(glob.glob(os.path.join(HERE, "build_manifest_v*.py")), key=sv)[-1]
OEH = sorted(glob.glob(os.path.join(HERE, "backlog_oe_home_v*.py")), key=sv)
if sys.argv[1:] == ["--deps"]:
    print("\n".join([BM, os.path.abspath(__file__)] + OEH[-1:])); sys.exit(0)
def find_verify():
    try:
        import importlib.util as u
        sp = u.spec_from_file_location("oeh", OEH[-1]); m = u.module_from_spec(sp); sp.loader.exec_module(m)
        oe = m.oe_root(os.path.dirname(HERE))
        v = sorted(glob.glob(os.path.join(oe, "repo-tooling", "verify_manifest_v*.py")), key=sv) if oe else []
        return v[-1] if v else None
    except Exception:
        return None
VERIFY = find_verify()
bad = []
def expect(n, ok, d=""):
    print(("PASS  " if ok else "FAIL  ") + n + (" (%s)" % d if d and not ok else ""))
    if not ok: bad.append(n)
def git(d, *a): return subprocess.run(["git", "-c", "user.email=p@p", "-c", "user.name=p", *a], cwd=d, capture_output=True, text=True, check=True).stdout
def listed(pkg):
    return [l.split("  ")[1] for l in open(os.path.join(pkg, "MANIFEST_SHA256.txt")).read().splitlines() if l and not l.startswith("#")]
def build(pkg, src):
    tl = os.path.join(pkg, "03-tooling"); shutil.copy(src, os.path.join(tl, os.path.basename(BM)))
    r = subprocess.run([sys.executable, "-B", os.path.join(tl, os.path.basename(BM)), "probe"], capture_output=True, text=True)
    return r.returncode == 0
def package(pkg):
    os.makedirs(os.path.join(pkg, "03-tooling"), exist_ok=True); os.makedirs(os.path.join(pkg, "01-ontologies"), exist_ok=True)
    open(os.path.join(pkg, "VERSION.txt"), "w").write("1.0.0\n"); open(os.path.join(pkg, "01-ontologies", "a_v1_0_0.ttl"), "w").write("x\n")
    open(os.path.join(pkg, ".gitignore"), "w").write("*.pyc\n"); open(os.path.join(pkg, "03-tooling", "README"), "w").write("r\n")
WANT = {"VERSION.txt", "01-ontologies/a_v1_0_0.ttl", ".gitignore", "03-tooling/README"}
def cases(src):
    R = {}
    with tempfile.TemporaryDirectory() as t:
        home = os.path.join(t, "home"); package(home); subprocess.run(["git", "init", "-q", home], check=True)
        git(home, "add", "-A"); git(home, "commit", "-q", "-m", "c")
        open(os.path.join(home, ".git", "FETCH_HEAD"), "w").write("before the manifest\n")   # as a fetch leaves it
        ok = build(home, src); L = listed(home) if ok else []
        R["1 at the root: no file of .git is listed"] = ok and not any(x.startswith(".git/") or x == ".git" for x in L)
        R["1 at the root: every file of the package is listed"] = ok and WANT <= set(L) and "03-tooling/" + os.path.basename(BM) in L
        if VERIFY:
            open(os.path.join(home, ".git", "FETCH_HEAD"), "w").write("changed after the manifest\n")
            r = subprocess.run([sys.executable, VERIFY, os.path.join(home, "MANIFEST_SHA256.txt"), "--root", home], capture_output=True, text=True)
            R["1 at the root: the publisher's manifest self-check verifies it after a change inside .git"] = ok and r.returncode == 0
        wt = os.path.join(t, "wt"); git(home, "worktree", "add", "-q", wt)
        ok2 = build(wt, src); L2 = listed(wt) if ok2 else []
        R["2 a worktree (.git a file): its .git folder link is listed as a file, every package file is listed"] = ok2 and ".git" in L2 and not any(x.startswith(".git/") for x in L2) and WANT <= set(L2)
        if VERIFY:
            r2 = subprocess.run([sys.executable, VERIFY, os.path.join(wt, "MANIFEST_SHA256.txt"), "--root", wt], capture_output=True, text=True)
            R["2 a worktree: the publisher's manifest self-check verifies it"] = ok2 and r2.returncode == 0
        mono = os.path.join(t, "mono"); pk = os.path.join(mono, "pkg"); package(pk); subprocess.run(["git", "init", "-q", mono], check=True)
        open(os.path.join(mono, "OTHER.md"), "w").write("o\n"); git(mono, "add", "-A"); git(mono, "commit", "-q", "-m", "c")
        ok3 = build(pk, src); L3 = listed(pk) if ok3 else []
        R["3 in a folder of a repository: every file of the folder, by the package's own paths, nothing outside"] = ok3 and WANT <= set(L3) and "OTHER.md" not in L3 and not any(x.startswith("pkg/") for x in L3)
    return R
for k, v in cases(BM).items(): expect(k, v)
if not VERIFY: print("NOTE  the OE monorepo's verify_manifest was not found; the publisher's self-check was not run")
src = open(BM).read()
for what, old, new in (("the builder walks .git again", 'd not in ("__pycache__", ".git")', 'd not in ("__pycache__",)'),
                       ("the builder skips more than .git", 'd not in ("__pycache__", ".git")', 'd not in ("__pycache__", ".git", "01-ontologies")')):
    if src.count(old) != 2:
        expect("mutant text found: " + what, False); continue
    with tempfile.TemporaryDirectory() as md:
        mp = os.path.join(md, os.path.basename(BM)); open(mp, "w").write(src.replace(old, new))
        expect("4 mutant caught: " + what, not all(cases(mp).values()))
print("VERDICT:", "PASS" if not bad else "FAIL (%d)" % len(bad))
sys.exit(1 if bad else 0)
