#!/usr/bin/env python3
"""Page-only remedy for control A2 (references no lecture cites): removes the listed reference labels from the newest chapter page and writes a new page version; the old version stays.
Usage: python3 -I sen0401_refs_remove_v1_0_0.py NN NEW_PAGE_VERSION DECISION.json   (DECISION: {"remove": {"NN": [{"label":..,"url":..}]}}). Prints the labels removed."""
import re, json, glob, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def latest(pat): return sorted(glob.glob(pat), key=lambda f: [int(x) for x in re.findall(r'_v(\d+)_(\d+)_(\d+)', f)[-1]])[-1]
def main(n, pv, dec):
    P = latest(f"{ROOT}/03-materials/ch{n}/page/sen0401_ch{n}_page_v*.html"); h = open(P, encoding="utf-8").read()
    m = re.search(r'(<script type="application/json" id="data">)(.*?)(</script>)', h, re.S); data = json.loads(m.group(2).replace('<\\/', '</'))
    gone = {r["label"] for r in json.load(open(dec, encoding="utf-8"))["remove"].get(n, [])}
    hit = lambda l: any(l.startswith(g) for g in gone)   # the decision file keeps the first 150 characters of a label
    removed = [l for l, u in data["refs"] if hit(l)]; data["refs"] = [[l, u] for l, u in data["refs"] if not hit(l)]
    nh = h[:m.start(2)] + json.dumps(data, ensure_ascii=False).replace('</', '<\\/') + h[m.end(2):]
    nh = nh.replace(re.findall(r'\d+\.\d+\.\d+', os.path.basename(P).replace('_', '.'))[-1], pv.replace('_', '.'))
    np_ = P.replace(re.findall(r'_v\d+_\d+_\d+', P)[-1], "_v" + pv); open(np_, "w", encoding="utf-8").write(nh)
    print(json.dumps({"page": os.path.basename(np_), "removed": len(removed), "missing": sorted(g for g in gone if not any(l.startswith(g) for l in removed))}, ensure_ascii=False))
if __name__ == "__main__": main(*sys.argv[1:4])
