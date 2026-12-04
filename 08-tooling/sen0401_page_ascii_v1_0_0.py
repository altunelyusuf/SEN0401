#!/usr/bin/env python3
"""Page ascii v1.0.0 (Python 3, standard library only): makes a chapter page independent of the character set a viewer assumes.

A viewer that overrides the declared UTF-8 (a preview that sends a Windows-1252 header, a mail or chat client) turns every raw non-ASCII character of a page into letter
sequences: the explorer tree's arrow and folder icon showed as "a-circumflex ... eth ...". The page file therefore holds NO byte above 127:
  markup  : each such character is written as a numeric character reference (&#xHEX;)
  script  : as \\uXXXX (a surrogate pair for a character above U+FFFF); a backslash that already escaped the character is absorbed, as JavaScript reads it
  json    : as \\uXXXX
  style   : as a CSS escape (\\HEX followed by a space)
Use as a library (the last step of any tool that writes a page): to_ascii(text) -> text.
Usage: python3 -I sen0401_page_ascii_v1_0_0.py NN [NEW_PAGE_VERSION]    reads the newest page of chapter NN, writes the new version (default: patch + 1), prints one JSON line.
The old version stays. The meaning is proven by sen0401_page_encoding_proof, not by this tool."""
__version__ = "1.0.0"
import glob, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BLOCK = re.compile(r'(<(script|style)\b([^>]*)>)(.*?)(</\2>)', re.S | re.I)


def _units(ch):
    o = ord(ch)
    if o <= 0xFFFF:
        return [o]
    o -= 0x10000
    return [0xD800 + (o >> 10), 0xDC00 + (o & 0x3FF)]


def _script(code):
    out, i, n = [], 0, len(code)
    while i < n:
        ch = code[i]
        if ord(ch) <= 127:
            out.append(ch)
        else:
            k = 0
            while k < len(out) and out[-1 - k] == "\\":
                k += 1
            if k % 2 == 1:
                out.pop()            # "\<char>" is the character itself in JavaScript: the escape below replaces both
            out.append("".join("\\u%04x" % u for u in _units(ch)))
        i += 1
    return "".join(out)


def _style(css):
    return "".join(c if ord(c) <= 127 else "\\%x " % ord(c) for c in css)


def _markup(text):
    return "".join(c if ord(c) <= 127 else "&#x%x;" % ord(c) for c in text)


def to_ascii(html):
    out, pos = [], 0
    for m in BLOCK.finditer(html):
        out.append(_markup(html[pos:m.start()]))
        kind, attrs, body = m.group(2).lower(), m.group(3).lower(), m.group(4)
        out.append(m.group(1))
        out.append(_style(body) if kind == "style" else _script(body))   # json is a script body: \\uXXXX is valid JSON
        out.append(m.group(5))
        pos = m.end()
    out.append(_markup(html[pos:]))
    res = "".join(out)
    bad = [c for c in res if ord(c) > 127]
    if bad:
        raise ValueError("non-ASCII characters left: %r" % sorted(set(bad))[:5])
    return res


def latest(pat):
    return sorted(glob.glob(pat), key=lambda f: [int(x) for x in re.findall(r'_v(\d+)_(\d+)_(\d+)', f)[-1]])[-1]


def main(n, pv=None):
    P = latest("%s/03-materials/ch%s/page/sen0401_ch%s_page_v*.html" % (ROOT, n, n))
    old = re.findall(r'_v(\d+)_(\d+)_(\d+)', P)[-1]
    pv = pv or "%s_%s_%d" % (old[0], old[1], int(old[2]) + 1)
    h = open(P, encoding="utf-8").read()
    before = sum(1 for c in h if ord(c) > 127)
    nh = to_ascii(h).replace(".".join(old), pv.replace("_", "."))
    np_ = P.replace("_v" + "_".join(old), "_v" + pv)
    open(np_, "w", encoding="utf-8", newline="").write(nh)
    print(json.dumps({"chapter": n, "from": os.path.basename(P), "page": os.path.basename(np_), "characters_escaped": before}))


if __name__ == "__main__":
    main(*sys.argv[1:3])
