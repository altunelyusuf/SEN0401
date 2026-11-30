#!/usr/bin/env python3
"""Remedy of one chapter for the three rulings, as new file versions (the old versions stay).
 deck: the first use of each listed abbreviation in slide text, tables and notes becomes "Full name (ABBR)" when the full name does not already precede it
 page: lecture text := deck notes (A4); abbreviation rows gain every known abbreviation used (A1); references with a recognisable key that the lecture never cites are removed (A2)
Usage: python3 -I sen0401_chapter_remedy_v1_0_0.py NN NEW_DECK_VERSION NEW_PAGE_VERSION [PRE.json]   (versions like 3_9_3 9_80_1). Prints what changed; the independent checker then proves the result."""
import re, json, glob, os, sys, shutil
from pptx import Presentation
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
KN = json.load(open(os.path.join(HERE, "sen0401_known_abbreviations_v1_0_0.json"), encoding="utf-8")); FN = {k: (f, m) for k, f, m in KN}
def latest(pat): return sorted(glob.glob(pat), key=lambda f: [int(x) for x in re.findall(r'_v(\d+)_(\d+)_(\d+)', f)[-1]])[-1]
def walk(shs):
    for sh in shs:
        if sh.shape_type == 6: yield from walk(sh.shapes)
        else: yield sh
def frames(slide):
    out = []
    for sh in walk(slide.shapes):
        if sh.has_text_frame and not re.match(r'(code|result)', sh.name): out.append(sh.text_frame)
        if sh.shape_type == 19:
            for r in sh.table.rows:
                for c in r.cells: out.append(c.text_frame)
    if slide.has_notes_slide: out.append(slide.notes_slide.notes_text_frame)
    return out
def wd(k): return re.compile(r'(?<![\w-])' + re.escape(k) + r'(?![\w])')
def expand_in_frame(tf, k, full):
    """replace the first whole-word k in a frame by 'full (k)' inside the run that holds it; False when no single run holds it"""
    pat = wd(k)
    for p in tf.paragraphs:
        for r in p.runs:
            m = pat.search(r.text)
            if m: r.text = r.text[:m.start()] + full + " (" + k + ")" + r.text[m.end():]; return True
    return False
def main(n, dv, pv, pre=None):
    D = latest(f"{ROOT}/03-materials/ch{n}/SEN0401_Ch{n}_*.pptx"); P = latest(f"{ROOT}/03-materials/ch{n}/page/sen0401_ch{n}_page_v*.html")
    h = open(P, encoding="utf-8").read()
    m = re.search(r'(<script type="application/json" id="data">)(.*?)(</script>)', h, re.S); data = json.loads(m.group(2).replace('<\\/', '</'))
    am = re.search(r'const ABBR=(\[.*?\]);\n', h, re.S); rows = json.loads(am.group(1))
    pr = Presentation(D); slides = list(pr.slides)
    for sn, shapes in (json.load(open(pre)) if pre else {}).items():   # PRE: {"slide number": {"shape name": "new text"}} -- wording changes the rulings need that an inline expansion cannot make (a title or a narrow box)
        for sh in walk(slides[int(sn) - 1].shapes):
            if sh.shape_type == 19 and isinstance(shapes.get(sh.name), dict):   # a table: {"row,col": "new text"}
                for rc, txt in shapes[sh.name].items():
                    r_, c_ = map(int, rc.split(",")); rr = sh.table.cell(r_, c_).text_frame.paragraphs[0].runs
                    rr[0].text = txt
                    for x in rr[1:]: x.text = ""
            elif sh.name in shapes and sh.has_text_frame:
                r0 = sh.text_frame.paragraphs[0].runs[0]; r0.text = shapes[sh.name]
                for r in sh.text_frame.paragraphs[0].runs[1:]: r.text = ""
    stream = [(i, tf) for i, s in enumerate(slides) for tf in frames(s)]
    text = "\n".join(tf.text for _, tf in stream)
    used = [k for k, _, _ in KN if wd(k).search(text) or any(wd(k).search(e["say"]) for e in data["lecture"])]
    keys = {r[0] for r in rows}
    for k in used:
        if k not in keys: rows.append([k, FN[k][0], FN[k][1]]); keys.add(k)
    fixed, stuck = [], []
    for _pass in range(3):   # an expansion can bring another abbreviation to a new first place (HASH160 spells SHA-256 and RIPEMD-160), so repeat until stable
      for k in [r[0] for r in rows]:
          if k not in FN: continue
          full = FN[k][0]
          for i, tf in stream:
              mm = wd(k).search(tf.text)
              if mm:
                  if not (tf.text[mm.start():].startswith(full) or re.search(re.escape(full) + r'[\w.-]*(?:\s+[\w.-]+)?\s*\(\s*$', tf.text[:mm.start()], re.I) or (k == 'HASH160' and re.search(r'RIPEMD-160\)?\s*\(\s*$', tf.text[:mm.start()]))):
                      (fixed if expand_in_frame(tf, k, full) else stuck).append((k, i + 1))
                  break
    nd = D.replace(re.findall(r'_v\d+_\d+_\d+', D)[-1], "_v" + dv); pr.save(nd)
    notes = [s.notes_slide.notes_text_frame.text if s.has_notes_slide else "" for s in Presentation(nd).slides]
    for e, t in zip(data["lecture"], notes): e["say"] = t
    full_text = (text + "\n" + "\n".join(notes)).lower().replace(' ', '').replace('-', '')
    def keys_of(label):
        k = [(x.group(1) + str(int(x.group(2)))).lower() for x in re.finditer(r'\b(BIP|RFC|BOLT|SLIP)[ -]?(\d+)', label)]
        if k: return k
        if re.match(r'Mastering Bitcoin', label): return ['*']
        x = re.search(r'src/[\w/]*?([\w.]+)\.(cpp|h|py)', label); return [x.group(1).lower()] if x else []
    removed = [l for l, u in data["refs"] if keys_of(l) and not any(k == '*' or k.replace(' ', '').replace('-', '') in full_text for k in keys_of(l))]
    data["refs"] = [[l, u] for l, u in data["refs"] if l not in removed]
    nh = h[:m.start(2)] + json.dumps(data, ensure_ascii=False).replace('</', '<\\/') + h[m.end(2):]
    nh = nh[:nh.index("const ABBR=")] + "const ABBR=" + json.dumps(rows, ensure_ascii=False) + ";\n" + nh[nh.index(";\n", nh.index("const ABBR=")) + 2:]
    nh = nh.replace(re.findall(r'\d+\.\d+\.\d+', os.path.basename(P).replace('_', '.'))[-1], pv.replace('_', '.'))
    np_ = P.replace(re.findall(r'_v\d+_\d+_\d+', P)[-1], "_v" + pv); open(np_, "w", encoding="utf-8").write(nh)
    print(json.dumps({"deck": os.path.basename(nd), "page": os.path.basename(np_), "expanded": fixed, "not_in_one_run": stuck, "rows_added": len(rows) - len(json.loads(am.group(1))), "refs_removed": removed}, ensure_ascii=False))
if __name__ == "__main__": main(*sys.argv[1:5])
