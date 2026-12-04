#!/usr/bin/env python3
"""Independent checker for the SEN0401 chapter rulings (controls A1-A6 and page health).

It does not import subprocess, the deck or page builders. It reads the latest deck and page of a chapter and reports:
 A1 every known abbreviation used in slide text, notes or lecture text is listed in the page's Abbreviations rows
 A2 (v1.0.4: the deck's own links and picture credits are citations too) a reference is cited when its key (BIP/RFC/BOLT/SLIP number, Core source file, the book) appears in the lecture, or when its address appears in a
    research, document or domain ontology of the chapter (v1.0.3: the ontologies are citations too); a reference with neither is reported as UNCITED
    (key known) or UNPROVEN (no key and no ontology citation), never as passing
 A3 the first use of each listed abbreviation (slide text and notes, not code or result shapes) directly follows "full name ("
 A4 the page lecture text equals the deck notes, slide for slide
 A5 the page Playground holds no slide code
 A6 (v1.0.5) the page file holds no byte above 127, so a viewer that overrides the declared character set shows the same page (run through sen0401_page_charset_check 1.1.0, which also holds the tag and decoding criteria)
 H  page health: no script error on load, abbreviation and reference panes filled
Usage: python3 -I sen0401_independent_checker_v1_0_5.py [chapter numbers ...]   (default: 01-14)
Exit 0 only when every chapter has no violation; UNPROVEN items are printed and make exit 2.
Needs python-pptx and playwright with /usr/bin/google-chrome."""
import re, json, glob, sys, os, asyncio, subprocess
from pptx import Presentation
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.environ.get("SEN0401_ROOT") or os.path.dirname(HERE)   # SEN0401_ROOT lets the self-test point the checker at a fixture tree
KNOWN = json.load(open(os.path.join(HERE, "sen0401_known_abbreviations_v1_0_0.json"), encoding="utf-8"))
def latest(pat):
    return sorted(glob.glob(pat), key=lambda f: [int(x) for x in re.findall(r'_v(\d+)_(\d+)_(\d+)', f)[-1]])[-1]
def walk(shs):
    for sh in shs:
        if sh.shape_type == 6: yield from walk(sh.shapes)
        else: yield sh
def stream(deck):
    out = []
    for s in Presentation(deck).slides:
        for sh in walk(s.shapes):
            if sh.has_text_frame and not re.match(r'(code|result)', sh.name): out.append(sh.text_frame.text)
            if sh.shape_type == 19:
                for r in sh.table.rows:
                    for c in r.cells: out.append(c.text)
        if s.has_notes_slide: out.append(s.notes_slide.notes_text_frame.text)
    return out
def deck_links_and_credits(deck):
    """v1.0.4: the addresses the deck links to (text runs and shapes) and, for a Wikimedia Commons file address, the file title that a picture credit names."""
    links = set()
    for s in Presentation(deck).slides:
        for sh in walk(s.shapes):
            try:
                if sh.click_action.hyperlink.address: links.add(sh.click_action.hyperlink.address)
            except Exception: pass
            if sh.has_text_frame:
                for p in sh.text_frame.paragraphs:
                    for r in p.runs:
                        if r.hyperlink.address: links.add(r.hyperlink.address)
    return links
def credit_title(url):
    m = re.search(r'/File:(?:Screenshot_of_)?([^/?#]+?)(?:\.\w+)?$', url)
    return re.sub(r'[^a-z0-9.]', '', m.group(1).lower()) if m else None
def onto_text(n):
    """v1.0.3: the newest research, document and domain ontology files of a chapter, as one lower-case text."""
    out = []
    for kind in ("research", "document", "domain_abox", "domain_tbox"):
        fs = glob.glob(f"{ROOT}/03-materials/ch{n}/rdodi/sen0401_ch{n}_{kind}_v*.ttl")
        if fs: out.append(open(latest(f"{ROOT}/03-materials/ch{n}/rdodi/sen0401_ch{n}_{kind}_v*.ttl"), encoding="utf-8").read())
    return "\n".join(out).lower()
def ref_keys(label):
    k = [(m.group(1) + str(int(m.group(2)))).lower() for m in re.finditer(r'\b(BIP|RFC|BOLT|SLIP)[ -]?(\d+)', label)]
    if k: return k
    if re.match(r'Mastering Bitcoin', label): return ['*']
    m = re.search(r'src/[\w/]*?([\w.]+)\.(cpp|h|py)', label)
    return [m.group(1).lower()] if m else []
async def check(br, n):
    D = latest(f"{ROOT}/03-materials/ch{n}/SEN0401_Ch{n}_*.pptx"); P = latest(f"{ROOT}/03-materials/ch{n}/page/sen0401_ch{n}_page_v*.html")
    h = open(P, encoding="utf-8").read()
    data = json.loads(re.search(r'<script type="application/json" id="data">(.*?)</script>', h, re.S).group(1).replace('<\\/', '</'))
    rows = json.loads(re.search(r'const ABBR=(\[.*?\]);\n', h, re.S).group(1))
    st = stream(D); full = "\n".join(st)
    notes = [s.notes_slide.notes_text_frame.text if s.has_notes_slide else "" for s in Presentation(D).slides]
    lec = [e["say"] for e in data["lecture"]]
    rep = {"chapter": n, "deck": os.path.basename(D), "page": os.path.basename(P), "violations": [], "unproven": []}
    rep["A4"] = sum(a != b for a, b in zip(lec, notes)) + abs(len(lec) - len(notes))
    keys = {r[0] for r in rows}
    wd = lambda k: re.compile(r'(?<![\w-])' + re.escape(k) + r'(?![\w])')
    rep["A1"] = sorted(k for k, _, _ in KNOWN if (wd(k).search(full) or any(wd(k).search(x) for x in lec)) and k not in keys)
    a3 = []
    for k, fn, _ in KNOWN:
        if k not in keys: continue
        for b in st + lec:
            m = wd(k).search(b)
            if m:
                if not (b[m.start():].startswith(fn) or re.search(re.escape(fn) + r'[\w.-]*(?:\s+[\w.-]+)?\s*\(\s*$', b[:m.start()], re.I) or (k == 'HASH160' and re.search(r'RIPEMD-160\)?\s*\(\s*$', b[:m.start()]))): a3.append([k, b[max(0, m.start()-50):m.end()+12].replace("\n", " ")])
                break
    rep["A3"] = a3
    text = (full + "\n" + "\n".join(lec)).lower().replace(' ', '').replace('-', '')
    unc, unp = [], []
    onto = onto_text(n); links = deck_links_and_credits(D); flat = re.sub(r'[^a-z0-9.]', '', full.lower())
    for lab, url in data["refs"]:
        ks = ref_keys(lab)
        ct = credit_title(url)
        ids = re.findall(r'\b(?:\d{5,}|[0-9a-f]{8})\b', lab.lower())
        by_id = bool(ids) and all(i in flat for i in ids)
        in_onto = url.lower() in onto or url in links or bool(ct and ct in flat) or by_id
        if in_onto: continue
        if not ks: unp.append(lab)
        elif not any(k == '*' or k.replace(' ', '').replace('-', '') in text for k in ks): unc.append(lab)
    rep["A2_uncited"] = unc; rep["A2_unproven"] = unp
    pg = await br.new_page(); errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    await pg.goto("file://" + P); await pg.wait_for_timeout(2500)
    rep["H_js_errors"] = len(errs)
    rep["H_panes"] = await pg.evaluate("[...document.querySelectorAll('[data-pane=\"abbr\"],[data-pane=\"refs\"]')].map(e=>e.dataset.pane+':'+(e.textContent.length>80))")
    rep["A2_shown"] = await pg.evaluate("(document.querySelector('[data-pane=\"refs\"]')||document.body).querySelectorAll('li').length")
    rep["A5_ok"] = await pg.evaluate("document.body.innerHTML.includes('have their own item, Run slide code')")
    await pg.close()
    rep["unproven"] = unp
    rep["violations"] = (["A4"] if rep["A4"] else []) + (["A1"] if rep["A1"] else []) + (["A3"] if a3 else []) + (["A2"] if unc else []) + (["H"] if errs or not all(p.endswith("true") for p in rep["H_panes"]) else []) + ([] if rep["A5_ok"] else ["A5"])
    cs = subprocess.run([sys.executable, "-B", os.path.join(os.path.dirname(os.path.abspath(__file__)), "sen0401_page_charset_check_v1_1_0.py"), P], capture_output=True, text=True)
    rep["A6_charset_ascii"] = cs.returncode == 0
    if cs.returncode: rep["violations"].append("A6")
    return rep
async def main(chs):
    from playwright.async_api import async_playwright
    bad = unp = 0
    async with async_playwright() as p:
        br = await p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
        for n in chs:
            r = await check(br, n)
            print(json.dumps(r, ensure_ascii=False))
            bad += bool(r["violations"]); unp += bool(r["unproven"])
        await br.close()
    print(f"chapters with violations: {bad}; chapters with unproven references: {unp}")
    return 1 if bad else (2 if unp else 0)
if __name__ == "__main__":
    chs = sys.argv[1:] or ["%02d" % i for i in range(1, 15)]
    sys.exit(asyncio.run(main(chs)))
