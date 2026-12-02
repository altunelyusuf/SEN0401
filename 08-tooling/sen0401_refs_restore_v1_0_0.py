#!/usr/bin/env python3
"""Page-only remedy for control A2 (references the chapter ontologies still cite): puts the listed reference labels back on the newest chapter page and writes a new page version; the old version stays.
Usage: python3 -I sen0401_refs_restore_v1_0_0.py NN NEW_PAGE_VERSION PLAN.json   (PLAN: {"NN": {"restore": [{"label":..,"url":..}]}}). Prints the number restored; a reference already on the page is not added twice."""
import re, json, glob, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def latest(pat): return sorted(glob.glob(pat), key=lambda f: [int(x) for x in re.findall(r'_v(\d+)_(\d+)_(\d+)', f)[-1]])[-1]
def main(n, pv, plan):
    P = latest(f"{ROOT}/03-materials/ch{n}/page/sen0401_ch{n}_page_v*.html"); h = open(P, encoding="utf-8").read()
    m = re.search(r'(<script type="application/json" id="data">)(.*?)(</script>)', h, re.S); data = json.loads(m.group(2).replace('<\\/', '</'))
    have = {(l, u) for l, u in data["refs"]}
    add = [[r["label"], r["url"]] for r in json.load(open(plan, encoding="utf-8"))[n]["restore"] if (r["label"], r["url"]) not in have]
    data["refs"] = data["refs"] + add
    nh = h[:m.start(2)] + json.dumps(data, ensure_ascii=False).replace('</', '<\\/') + h[m.end(2):]
    nh = nh.replace(re.findall(r'\d+\.\d+\.\d+', os.path.basename(P).replace('_', '.'))[-1], pv.replace('_', '.'))
    np_ = P.replace(re.findall(r'_v\d+_\d+_\d+', P)[-1], "_v" + pv); open(np_, "w", encoding="utf-8").write(nh)
    print(json.dumps({"page": os.path.basename(np_), "restored": len(add), "already_there": len(json.load(open(plan, encoding="utf-8"))[n]["restore"]) - len(add)}, ensure_ascii=False))
if __name__ == "__main__": main(*sys.argv[1:4])
