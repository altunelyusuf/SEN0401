#!/usr/bin/env python3
"""Gives a chapter page the Abbreviations item and the 'Cited in the lecture' part of the References item that the pages of the other chapters carry, as a new page version (the old version stays).
The pieces are taken from the newest committed page of a REFERENCE chapter; the rows of the abbreviation table start empty and are filled by sen0401_chapter_remedy (A1), and the cited list is computed here the way the independent checker decides it.
Usage: python3 -I sen0401_page_panes_port_v1_0_0.py NN NEW_PAGE_VERSION REFERENCE_NN      (e.g. 11 9_101_1 12)"""
import re, json, glob, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def latest(pat): return sorted(glob.glob(pat), key=lambda f: [int(x) for x in re.findall(r'_v(\d+)_(\d+)_(\d+)', f)[-1]])[-1]
def ref_keys(label):
    k = [(m.group(1) + str(int(m.group(2)))).lower() for m in re.finditer(r'\b(BIP|RFC|BOLT|SLIP)[ -]?(\d+)', label)]
    if k: return k
    if re.match(r'Mastering Bitcoin', label): return ['*']
    m = re.search(r'src/[\w/]*?([\w.]+)\.(cpp|h|py)', label)
    return [m.group(1).lower()] if m else []
def main(n, pv, rn):
    P = latest(f"{ROOT}/03-materials/ch{n}/page/sen0401_ch{n}_page_v*.html"); h = open(P, encoding="utf-8").read()
    R = open(latest(f"{ROOT}/03-materials/ch{rn}/page/sen0401_ch{rn}_page_v*.html"), encoding="utf-8").read()
    m = re.search(r'(<script type="application/json" id="data">)(.*?)(</script>)', h, re.S); data = json.loads(m.group(2).replace('<\\/', '</'))
    text = "\n".join(e["say"] for e in data["lecture"]).lower().replace(' ', '').replace('-', '')
    cited = [l for l, u in data["refs"] if any(k == '*' or k.replace(' ', '').replace('-', '') in text for k in ref_keys(l))]
    abbr_fn = re.search(r'^function abbrPane\(\)\{.*?\}\n', R, re.M).group(0)
    cited_fn = re.search(r'^function citedRefs\(\)\{.*?\}\n', R, re.M).group(0)
    new_defs = "const ABBR=[];\nconst CITED=" + json.dumps(cited, ensure_ascii=False) + ";\n" + abbr_fn + cited_fn
    assert "const ABBR" not in h and "function abbrPane" not in h
    h2 = h.replace("const CC=(D.chaptercode&&D.chaptercode.examples)||[];\n", "const CC=(D.chaptercode&&D.chaptercode.examples)||[];\n" + new_defs, 1)
    assert h2 != h
    h3 = h2.replace("['glossary','📖 Glossary'],['cheat'", "['glossary','📖 Glossary'],['abbr','🔠 Abbreviations'],['cheat'", 1); assert h3 != h2
    h4 = h3.replace("""P+='<div role="tabpanel" data-pane="refs" hidden><h2>🔗 References</h2><ol>'""", """P+=abbrPane();P+='<div role="tabpanel" data-pane="refs" hidden><h2>🔗 References</h2>'+citedRefs()+'<ol>'""", 1); assert h4 != h3
    old = "(CC.length?'Two lists of examples: the Slide examples are the '+CC.length+' code examples shown on the lecture slides, in slide order; the Concept examples are one small example for each of the '+ex.length+' concepts of the chapter. ':'')"
    new = "(CC.length?'The code examples of the lecture slides are not listed here: they have their own item, Run slide code, in slide order. ':'')+'The Concept examples are one small example for each of the '+ex.length+' concepts of the chapter. '"
    h5 = h4.replace(old, new, 1); assert h5 != h4
    cur = re.findall(r'\d+\.\d+\.\d+', os.path.basename(P).replace('_', '.'))[-1]
    h5 = h5.replace(cur, pv.replace('_', '.'))
    np_ = P.replace(re.findall(r'_v\d+_\d+_\d+', P)[-1], "_v" + pv); open(np_, "w", encoding="utf-8").write(h5)
    print(json.dumps({"page": os.path.basename(np_), "cited_in_lecture": len(cited), "refs": len(data["refs"])}))
if __name__ == "__main__": main(*sys.argv[1:4])
