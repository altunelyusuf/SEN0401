#!/usr/bin/env python3
"""Self-test of the independent checker: a clean fixture chapter must pass, and each seeded fault must be flagged by its own control.
Faults: A1 (abbreviation used, row missing), A3 (abbreviation before its full name), A4 (lecture differs from notes), A2 (reference with a key never cited).
Usage: python3 -I sen0401_independent_checker_selftest_v1_0_0.py   exit 0 only when every case behaves as expected."""
import os, sys, json, tempfile, asyncio, importlib.util
from pptx import Presentation
HERE = os.path.dirname(os.path.abspath(__file__))
FULL = "Bitcoin Improvement Proposal"
def build(root, deck_text, notes, lecture, rows, refs):
    d = os.path.join(root, "03-materials/ch99/page"); os.makedirs(d)
    pr = Presentation(); s = pr.slides.add_slide(pr.slide_layouts[5]); s.shapes.title.text = deck_text
    s.notes_slide.notes_text_frame.text = notes
    pr.save(os.path.join(root, "03-materials/ch99/SEN0401_Ch99_Fixture_3e_v1_0_0.pptx"))
    data = {"lecture": [{"say": t} for t in lecture], "refs": refs}
    pad = "x" * 90
    html = ('<html><body><script type="application/json" id="data">' + json.dumps(data) + '</script>'
            '<div data-pane="abbr">' + pad + '</div><div data-pane="refs"><ul><li>' + pad + '</li></ul></div>'
            '<p>have their own item, Run slide code</p>'
            '<script>const ABBR=' + json.dumps(rows) + ';\n</script></body></html>')
    open(os.path.join(d, "sen0401_ch99_page_v1_0_0.html"), "w", encoding="utf-8").write(html)
async def run(case):
    root = tempfile.mkdtemp(); os.environ["SEN0401_ROOT"] = root
    build(root, *case)
    spec = importlib.util.spec_from_file_location("chk", os.path.join(HERE, "sen0401_independent_checker_v1_0_0.py"))
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    from playwright.async_api import async_playwright
    async with async_playwright() as p:
        br = await p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
        r = await m.check(br, "99"); await br.close()
    return r
ok = f"{FULL} (BIP) 39 words"
rowsBIP = [["BIP", FULL, "a numbered design document"]]
clean = (ok, ok, [ok], rowsBIP, [])
cases = {
 "clean": (clean, []),
 "A1": ((ok + " and RFC", ok + " and RFC", [ok + " and RFC"], rowsBIP, []), ["A1"]),
 "A3": (("BIP first, then " + FULL, "BIP first", ["BIP first"], rowsBIP, []), ["A3"]),
 "A4": ((ok, ok, ["different"], rowsBIP, []), ["A4"]),
 "A2": (clean[:4] + ([["BIP 340: Schnorr signatures", "https://example.org"]],), ["A2"]),
}
bad = 0
for name, (case, want) in cases.items():
    r = asyncio.run(run(case)); got = r["violations"]
    good = sorted(got) == sorted(want); bad += not good
    print(f"{name}: want {want} got {got} -> {'ok' if good else 'WRONG'}")
sys.exit(1 if bad else 0)
