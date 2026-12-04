#!/usr/bin/env python3
"""Page encoding proof v1.0.0: the page that holds no byte above 127 reads the same as the page it replaces, in the viewer that assumes the wrong character set.

Usage: python3 -I sen0401_page_encoding_proof_v1_0_0.py NN OLD_PAGE_VERSION NEW_PAGE_VERSION      (versions as 9_79_3)
It serves the OLD page as UTF-8 (how a correct viewer reads it) and the NEW page as UTF-8 and as Windows-1252 (the viewer that overrides the declared set), loads
each in a headless browser, and records the visible text, the attributes (title, aria-label, placeholder, alt) and the markup without scripts and styles, first at load and
then after each visible menu or tab button has been pressed. Exit 0 only when the three records are identical, the NEW file holds no byte above 127, and the OLD page
served as Windows-1252 shows the fault (so the test can fail). One JSON line is printed. Needs playwright; reads the page files only."""
__version__ = "1.0.0"
import glob, hashlib, json, os, re, sys
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SIG = """()=>{const c=document.documentElement.cloneNode(true);c.querySelectorAll('script,style').forEach(e=>e.remove());
const a=[];document.querySelectorAll('[title],[aria-label],[placeholder],[alt]').forEach(e=>a.push([e.title||'',e.getAttribute('aria-label')||'',e.getAttribute('placeholder')||'',e.getAttribute('alt')||''].join('|')));
return document.body.innerText+'\\n#ATTR\\n'+a.join('\\n')+'\\n#DOM\\n'+c.outerHTML}"""
BTN = 'button, [role=tab], summary'


def record(pw, body, charset):
    b = pw.chromium.launch()
    pg = b.new_page(viewport={"width": 1400, "height": 900})
    h = {"Content-Type": "text/html; charset=%s" % charset}
    pg.route("http://page.test/p.html", lambda r: r.fulfill(status=200, body=body, headers=h))
    pg.goto("http://page.test/p.html")
    pg.wait_for_timeout(2500)
    sigs = [pg.evaluate(SIG)]
    for i in range(60):                       # the same position in the same page each time: the list is read again after every press
        try:
            els = [e for e in pg.query_selector_all(BTN) if e.is_visible()]
            if i >= len(els):
                break
            els[i].click(timeout=800)
            pg.wait_for_timeout(200)
            sigs.append(pg.evaluate(SIG))
        except Exception:
            sigs.append("skipped")
    b.close()
    return hashlib.sha256("\x00".join(sigs).encode("utf-8")).hexdigest(), len(sigs), sigs[0]


def main(n, old, new):
    d = "%s/03-materials/ch%s/page/sen0401_ch%s_page_v" % (ROOT, n, n)
    ob, nb = open(d + old + ".html", "rb").read(), open(d + new + ".html", "rb").read()
    high = sum(1 for x in nb if x > 127)
    nb = nb.replace(new.replace("_", ".").encode(), old.replace("_", ".").encode())   # the version label is the one intended difference
    with sync_playwright() as pw:
        o8 = record(pw, ob, "utf-8")
        n8 = record(pw, nb, "utf-8")
        n1252 = record(pw, nb, "windows-1252")
        o1252 = record(pw, ob, "windows-1252")
    res = {"chapter": n, "old": old, "new": new, "bytes_above_127_in_new": high, "views": o8[1],
           "new_utf8_equals_old": n8[0] == o8[0], "new_wrong_charset_equals_old": n1252[0] == o8[0],
           "old_wrong_charset_shows_fault": o1252[0] != o8[0] and bool(re.search("â|ð", o1252[2]))}
    res["pass"] = high == 0 and res["new_utf8_equals_old"] and res["new_wrong_charset_equals_old"] and res["old_wrong_charset_shows_fault"]
    print(json.dumps(res))
    sys.exit(0 if res["pass"] else 1)


if __name__ == "__main__":
    main(*sys.argv[1:4])
