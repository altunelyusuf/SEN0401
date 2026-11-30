#!/usr/bin/env python3
"""Chapter 8: add the seven divider slides (deck standard D10) and renumber everything that names a slide.
Usage: python3 -I sen0401_ch08_dividers_v1_0_0.py   (reads the latest chapter 8 deck and page, writes deck 3_2_0 and page 9_94_0)."""
import copy, glob, json, os, re, sys
from pptx import Presentation
from lxml import etree

ROOT = os.environ.get("SEN0401_ROOT", "/home/claude/sen0401")
A = "{http://schemas.openxmlformats.org/drawingml/2006/main}"
def latest(pat): return sorted(glob.glob(pat), key=lambda f: [int(x) for x in re.findall(r'_v(\d+)_(\d+)_(\d+)', f)[-1]])[-1]

DECK = latest(f"{ROOT}/03-materials/ch08/SEN0401_Ch08_*.pptx"); PAGE = latest(f"{ROOT}/03-materials/ch08/page/sen0401_ch08_page_v*.html")
TEMPLATE = latest(f"{ROOT}/03-materials/ch07/SEN0401_Ch07_*.pptx")
NEW_DECK_V, NEW_PAGE_V = "3_2_0", "9_94_0"
DIV = [4, 10, 13, 18, 23, 28, 31]          # old slide before which each divider is inserted
def new(n): return n + sum(1 for d in DIV if d <= n)
PARTS = [  # name, subtitle, (pill, meaning) x2, notes theme sentence
 ("Signature basics", "A valid signature shows that the key owner approved exactly this message.",
  ("Proof and guarantees", "What a valid signature shows about a message and its signer."), ("Curve and digest", "The curve gives the keys; a digest is what is actually signed."),
  "what does a verifier need before it can say that a signature is valid", "Proof and guarantees explains what a valid signature shows about a message and its signer. Curve and digest explains the curve that gives the keys and the digest that is actually signed."),
 ("Signature hash types", "A signer chooses which parts of a transaction a signature covers.",
  ("Hash type flags", "A flag byte chooses what the signature commits to."), ("Coverage by flag", "Which fields each flag covers and which it leaves open."),
  "what can a signer commit to when signing", "Hash type flags explains how a single flag byte chooses what the signature commits to. Coverage by flag shows which fields each flag covers and which it leaves open."),
 ("Schnorr signatures", "A simpler scheme with fixed sizes, which lets keys be added together.",
  ("Schnorr scheme", "From an identity proof to a signature on the curve."), ("Size and key adding", "A 64-byte signature, and one key that stands for many signers."),
  "how does the Schnorr scheme differ from the older one, and what does adding keys allow", "Schnorr scheme follows the path from an identity proof to a signature on the curve. Size and key adding shows the fixed signature size and how one key can stand for many signers."),
 ("ECDSA", "The older scheme Bitcoin used first, and the rules that shape its encoding.",
  ("ECDSA scheme", "How the scheme works and why a patent mattered."), ("Encoding and policy", "How a signature is written and who decides what is valid."),
  "how does the older signature scheme work, and how is its signature written and checked", "ECDSA scheme explains how the scheme works and why a patent decided which scheme Bitcoin started with. Encoding and policy shows how a signature is written on the page and which rules are policy and which are consensus."),
 ("The nonce", "One number per signature, and it must never repeat.",
  ("The repeat rule", "Why a repeated nonce hands over the private key."), ("Safe nonces", "A real failure, and deriving the nonce from the key and message."),
  "what can go wrong with the number used once per signature", "The repeat rule explains why a repeated nonce hands over the private key. Safe nonces tells of a real failure and shows how the nonce is derived from the key and the message."),
 ("Segwit and standards", "The newer signing rules, and the status of the proposals behind them.",
  ("Segwit signing", "The signature digest now covers the amount being spent."), ("Standards status", "Which proposals named in the chapter are final or still drafts."),
  "what did segwit change in signing, and how settled are the standards named in this chapter", "Segwit signing explains how the signature digest came to cover the amount being spent. Standards status lists which proposals named in the chapter are final and which are still drafts."),
 ("Summary and reading", "Five answers to the chapter's five questions, and where to read on.",
  ("Five answers", "Each question of slide 3 answered with the slides that prove it."), ("Further reading", "Where to read, watch and discuss the topic beyond this chapter."),
  "what are the answers to the questions of this chapter, and where can a reader go next", "Five answers gives one answer for each question of slide 3, with the slides that prove it. Further reading gathers where to read, watch and discuss the topic beyond this chapter."),
]
RANGES = [(4, 10), (11, 14), (15, 20), (21, 26), (27, 32), (33, 36), (37, 40)]   # new numbers, divider included
ORD = ["first", "second", "third", "fourth", "fifth", "sixth", "seventh"]
TABLE_NAMES = ["Signature basics", "Hash types", "Schnorr", "ECDSA", "Nonce", "Segwit and standards", "Summary and reading"]
TOTAL = 33 + len(DIV)

def fix_refs(text):
    """slide N / slides N-M / slides N and M -> new numbers; other chapters' slides are left alone."""
    def one(m):
        pre = text[max(0, m.start() - 14):m.start()]
        if re.search(r'Chapter \d+, $', pre): return m.group(0)
        w, a, sep, b = m.group(1), int(m.group(2)), m.group(3), m.group(4)
        return "%s %d%s" % (w, new(a), (sep + str(new(int(b)))) if b else "")
    return re.sub(r'\b([Ss]lides?) (\d+)(?:(-| and )(\d+))?', one, text)

def all_frames(shapes):
    for sh in shapes:
        if sh.shape_type == 6: yield from all_frames(sh.shapes)
        elif sh.has_text_frame: yield sh.text_frame
        elif sh.shape_type == 19:
            for r in sh.table.rows:
                for c in r.cells: yield c.text_frame

def divider_notes(i):
    name, sub, p1, p2, q, themes = PARTS[i]
    a, b = RANGES[i]
    which = "opens the %s part" % ORD[i]
    return ("This divider %s of seven. The part runs on slides %d to %d and asks: %s? The one-line summary under the title says it in short: %s\n\n"
            "The part has two themes. %s\n\n"
            "The table at the bottom marks where this part sits among the seven parts of the chapter." % (which, a, b, q, sub, themes))

def build_divider(prs, tmpl_slide, i, pos):
    name, sub, p1, p2 = PARTS[i][:4]
    s = prs.slides.add_slide(prs.slide_layouts[0])
    for sh in list(s.shapes): sh._element.getparent().remove(sh._element)
    bg = tmpl_slide._element.xpath("./p:cSld/p:bg")
    if bg:
        for old in s._element.xpath("./p:cSld/p:bg"): old.getparent().remove(old)
        s._element.cSld.insert(0, copy.deepcopy(bg[0]))
    for sh in tmpl_slide.shapes: s.shapes._spTree.append(copy.deepcopy(sh._element))
    by = {sh.name: sh for sh in s.shapes}
    def settext(sh, t):
        r = sh.text_frame.paragraphs[0].runs; r[0].text = t
        for x in r[1:]: x._r.getparent().remove(x._r)
    settext(by["Text 2"], name); settext(by["Text 3"], sub)
    settext(by["Text 5"], p1[0]); settext(by["Text 6"], p1[1]); settext(by["Text 9"], p2[0]); settext(by["Text 10"], p2[1])
    settext(by["Text 12"], "%d / %d" % (pos, TOTAL))
    gf = by["Table 0"]; tbl = gf._element.find(".//" + A + "tbl"); grid = tbl.find(A + "tblGrid"); tr = tbl.find(A + "tr")
    tcs = tr.findall(A + "tc"); active, inactive = tcs[0], tcs[1]
    for t in tcs: tr.remove(t)
    w = 7863840 // 7
    for g in list(grid): grid.remove(g)
    for _ in range(7): etree.SubElement(grid, A + "gridCol").set("w", str(w))
    for k in range(7):
        tc = copy.deepcopy(active if k == i else inactive); tc.find(".//" + A + "t").text = TABLE_NAMES[k]; tr.append(tc)
    gf._element.find("{http://schemas.openxmlformats.org/presentationml/2006/main}xfrm").find(A + "ext").set("cx", str(w * 7))
    s.notes_slide.notes_text_frame.text = divider_notes(i)
    return s

def main():
    prs = Presentation(DECK); tmpl = Presentation(TEMPLATE).slides[4]
    n_old = len(prs.slides); assert n_old == 33, n_old
    orig = list(prs.slides)
    # 1. renumber text and notes of the existing slides
    changes = []
    for idx, s in enumerate(orig, 1):
        for tf in all_frames(s.shapes):
            for para in tf.paragraphs:
                for r in para.runs:
                    t = r.text
                    if idx == 31 and re.search(r'\d+-\d+\)', t):
                        t2 = re.sub(r'(\(slides |\()(\d+)-(\d+)\)', lambda m: "%s%d-%d)" % (m.group(1), new(int(m.group(2))), new(int(m.group(3)))), t)
                    else: t2 = fix_refs(t)
                    t2 = re.sub(r'^(\d+) / 33$', lambda m: "%d / %d" % (new(idx), TOTAL), t2)
                    mm = re.fullmatch(r'slides (\d+)-(\d+)', t.strip())
                    if idx in (2, 33) and mm:
                        k = [x for x, ab in enumerate(((4, 9), (10, 12), (13, 17), (18, 22), (23, 27), (28, 30), (31, 33))) if ab == (int(mm.group(1)), int(mm.group(2)))][0]
                        t2 = "slides %d-%d" % RANGES[k]
                    if t2 != t: changes.append((idx, t, t2)); r.text = t2
        if s.has_notes_slide:
            nf = s.notes_slide.notes_text_frame; t = nf.text; t2 = fix_refs(t)
            if t2 != t: changes.append((idx, "NOTES", t2[:0] or "notes renumbered")); nf.text = t2
    # 2. insert the dividers
    ids = prs.slides._sldIdLst
    for i, d in enumerate(DIV):
        pos = new(d) - 1
        s = build_divider(prs, tmpl, i, pos)
        el = ids[-1]; ids.remove(el)
        # position of the anchor slide in the (already extended) list
        ids.insert(pos - 1, el)
    # footers of old slides were set by old index; set all footers by final position
    for pos, s in enumerate(prs.slides, 1):
        for sh in s.shapes:
            if sh.has_text_frame and re.fullmatch(r'\d+ / \d+', sh.text_frame.text.strip()):
                sh.text_frame.paragraphs[0].runs[0].text = "%d / %d" % (pos, TOTAL)
    nd = DECK.replace(re.findall(r'_v\d+_\d+_\d+', DECK)[-1], "_v" + NEW_DECK_V); prs.save(nd)
    # 3. the page
    h = open(PAGE, encoding="utf-8").read()
    m = re.search(r'(<script type="application/json" id="data">)(.*?)(</script>)', h, re.S); data = json.loads(m.group(2).replace('<\\/', '</'))
    notes = [sl.notes_slide.notes_text_frame.text if sl.has_notes_slide else "" for sl in Presentation(nd).slides]
    old = {int(e["n"]): e for e in data["lecture"]}; lec = []
    inv = {new(n): n for n in range(1, 34)}
    for pos in range(1, TOTAL + 1):
        if pos in inv: e = dict(old[inv[pos]])
        else:
            i = [new(d) - 1 for d in DIV].index(pos); e = {"kind": "section", "title": PARTS[i][0], "takeaway": PARTS[i][1]}
        e["n"] = str(pos); e["say"] = notes[pos - 1]; lec.append(e)
    data["lecture"] = lec
    for ex in data["chaptercode"]["examples"]: ex["slide"] = str(new(int(ex["slide"])))
    for gi, g in enumerate(data["mission"]["goals"]):
        if isinstance(g, str) and "33-slide deck 3.1.0" in g: data["mission"]["goals"][gi] = g.replace("33-slide deck 3.1.0", "%d-slide deck 3.2.0" % TOTAL)
    js = json.dumps(data, ensure_ascii=False).replace('</', '<\\/')
    h2 = h[:m.start(2)] + js + h[m.end(2):]
    ov = re.findall(r'\d+\.\d+\.\d+', os.path.basename(PAGE).replace('_', '.'))[-1]; h2 = h2.replace(ov, NEW_PAGE_V.replace('_', '.'))
    np_ = PAGE.replace(re.findall(r'_v\d+_\d+_\d+', PAGE)[-1], "_v" + NEW_PAGE_V); open(np_, "w", encoding="utf-8").write(h2)
    print(json.dumps({"deck": os.path.basename(nd), "page": os.path.basename(np_), "slides": len(Presentation(nd).slides), "text_changes": len(changes)}))
    for c in changes: print(c[0], repr(c[1])[:90], "->", repr(c[2])[:90])
main()
