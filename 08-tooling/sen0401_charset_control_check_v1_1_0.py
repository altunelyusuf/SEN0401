#!/usr/bin/env python3
"""sen0401_charset_control_check v1.1.0 - the control's own checks of the criterion added in sen0401_page_charset_check 1.1.0 (no byte above 127), written beside v1.0.0 (whose fixtures cover the tag and the decoding criteria of 1.0.0).
Usage: sen0401_charset_control_check_v1_1_0.py KIND
  failfx   exit non-zero on fresh fixtures that are valid UTF-8 with the tag at byte 0 but hold a raw non-ASCII character: in the markup (an e-acute), in a script string (an arrow) and one character above U+FFFF (a folder icon)
  passfx   exit 0 on fresh fixtures with the tag at byte 0 and the same characters written as references (&#xe9;, \\u25be, a surrogate pair)
  shipped  exit non-zero on the newest page of chapter 2 before the conversion (9.76.3) and 0 on the converted one (9.76.4); the files are only read
  fault    the viewer that overrides the character set shows the fault on the failing fixture and not on the passing one (read the fixtures as Windows-1252 and compare)
Exit 0 only when the check holds."""
__version__ = "1.1.0"
import os, subprocess, sys, tempfile
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(H); TOOL = os.path.join(H, "sen0401_page_charset_check_v1_1_0.py")
TAG = b'<meta charset="utf-8">'
def run(*files): r = subprocess.run([sys.executable, "-B", TOOL] + list(files), capture_output=True, text=True); return r.returncode
def fx(d):
    bad = {"markup": TAG + "<p>caf\u00e9</p>".encode(), "script": TAG + "<script>var a='\u25be';</script>".encode(), "astral": TAG + "<script>var a='\U0001F4C1';</script>".encode()}
    ok = {"markup": TAG + b"<p>caf&#xe9;</p>", "script": TAG + b"<script>var a='\\u25be';</script>", "astral": TAG + b"<script>var a='\\ud83d\\udcc1';</script>"}
    f = {}
    for grp, name in ((bad, "bad"), (ok, "ok")):
        for k, b in grp.items(): p = os.path.join(d, "%s_%s.html" % (name, k)); open(p, "wb").write(b); f[name + "_" + k] = p
    return f
def say(ok, msg): print("%s %s" % ("PASS" if ok else "FAIL", msg)); sys.exit(0 if ok else 1)
def main(kind):
    with tempfile.TemporaryDirectory() as d:
        f = fx(d); bad = [v for k, v in f.items() if k.startswith("bad")]; ok = [v for k, v in f.items() if k.startswith("ok")]
        if kind == "failfx": say(all(run(p) != 0 for p in bad), "each fixture with a raw non-ASCII character is refused")
        if kind == "passfx": say(all(run(p) == 0 for p in ok), "each fixture written as references is accepted")
        if kind == "shipped":
            pg = lambda v: os.path.join(R, "03-materials", "ch02", "page", "sen0401_ch02_page_v%s.html" % v)
            say(run(pg("9_76_3")) != 0 and run(pg("9_76_4")) == 0, "chapter 2 page: refused before the conversion, accepted after")
        if kind == "fault":
            dec = lambda p: open(p, "rb").read().decode("cp1252", "replace")
            say(all(("\u00e2" in dec(p) or "\u00f0" in dec(p) or "\u00c3" in dec(p)) for p in bad) and not any(("\u00e2" in dec(p) or "\u00f0" in dec(p) or "\u00c3" in dec(p)) for p in ok), "the wrong-set reading garbles the refused fixtures and not the accepted ones")
    say(False, "unknown kind %s" % kind)
main(sys.argv[1])
