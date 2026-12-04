#!/usr/bin/env python3
"""backlog_oe_home v1.0.0 -- where BRSF finds the OE tools, now that BRSF lives in its own repository (Lineage 29, IK-S110, ruling G265, 2026-12-02).

Until release 5.5.53 BRSF was a folder of the Ontologies monorepo, and its tools found the OE tools (the publisher, link discovery, the structure classes,
the gate receipt, the ceremony) under the repository root beside it. Its governed home is now the repository altunelyusuf/backlog-roadmap-framework, which
holds BRSF alone; OE stays in the Ontologies monorepo. This module answers three questions for every BRSF tool:

  repo_root(pkg)     the top of the git repository that holds the package (the package itself, in its own repository);
  standalone(pkg)    whether the package is the whole of its repository;
  oe_root(pkg)       the OE monorepo: the repository that holds the package when it holds repo-tooling (the old layout), else the folder named by
                     BRSF_OE_ROOT, else the clone beside the package's repository (../ontologies, ../Ontologies); None when none is found;
  link_root(pkg, oe, into)
                     the tree OE link discovery reads to judge the package: the OE root itself in the old layout; in the new one, a tree written under
                     INTO with the versioned T-Box and A-Box files of every other package of the monorepo, its structure-class tables and its retirement
                     notices, and the package's own ontology files under its own name, as the OE publisher places a package that is a whole repository.
                     Returns (root, prefix) where prefix is what --only takes.

  python3 backlog_oe_home_v1_0_0.py PKG     prints the four answers.
"""
import glob, os, re, shutil, subprocess, sys

ONT = re.compile(r"_(tbox|abox)_v\d+_\d+_\d+\.ttl$")


def repo_root(pkg):
    r = subprocess.run(["git", "-C", pkg, "rev-parse", "--show-toplevel"], capture_output=True, text=True)
    return os.path.realpath(r.stdout.strip()) if r.returncode == 0 and r.stdout.strip() else os.path.realpath(os.path.dirname(pkg))


def standalone(pkg):
    return os.path.realpath(pkg) == repo_root(pkg)


def oe_root(pkg):
    top = repo_root(pkg)
    if os.path.isdir(os.path.join(top, "repo-tooling")): return top
    cands = [os.environ.get("BRSF_OE_ROOT", "")] + [os.path.join(os.path.dirname(top), n) for n in ("ontologies", "Ontologies")]
    for c in cands:
        if c and os.path.isdir(os.path.join(c, "repo-tooling")): return os.path.realpath(c)
    return None


def where_looked(pkg):
    top = repo_root(pkg)
    return [os.path.join(top, "repo-tooling"), "BRSF_OE_ROOT=%s" % (os.environ.get("BRSF_OE_ROOT") or "(unset)")] + [os.path.join(os.path.dirname(top), n, "repo-tooling") for n in ("ontologies", "Ontologies")]


def link_root(pkg, oe, into):
    name = os.path.basename(os.path.realpath(pkg))
    if not standalone(pkg): return oe, os.path.relpath(pkg, oe).rstrip("/") + "/"
    shutil.rmtree(into, ignore_errors=True); os.makedirs(into)
    for dp, dns, fns in os.walk(oe):
        dns[:] = [d for d in dns if not d.startswith(".")]
        rel = os.path.relpath(dp, oe)
        if rel == name or rel.startswith(name + os.sep): continue      # the package's retired folder in the monorepo is replaced by the package itself
        for f in fns:
            if ONT.search(f) or re.match(r"RETIRED_v\d", f) or (os.path.basename(dp) == "04-documentation" and f.startswith("OE_STRUCTURE_")):
                d = os.path.join(into, rel); os.makedirs(d, exist_ok=True); shutil.copy2(os.path.join(dp, f), d)
    for dp, dns, fns in os.walk(pkg):
        dns[:] = [d for d in dns if not d.startswith(".")]
        for f in fns:
            if ONT.search(f):
                d = os.path.join(into, name, os.path.relpath(dp, pkg)); os.makedirs(d, exist_ok=True); shutil.copy2(os.path.join(dp, f), d)
    return into, name + "/"


if __name__ == "__main__":
    if sys.argv[1:] == ["--deps"]:
        print(os.path.abspath(__file__)); sys.exit(0)
    p = os.path.realpath(sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    print("package     : %s\nrepository  : %s\nstandalone  : %s\nOE root     : %s" % (p, repo_root(p), standalone(p), oe_root(p) or "NOT FOUND (looked in %s)" % ", ".join(where_looked(p))))
