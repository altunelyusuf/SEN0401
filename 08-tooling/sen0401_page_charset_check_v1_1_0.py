#!/usr/bin/env python3
"""Page charset check v1.1.0 (Python 3.13, standard library only).

Usage: python3 -B sen0401_page_charset_check_v1_1_0.py FILE...
A file PASSES only when (3, added in 1.1.0) it holds no byte above 127, so that a viewer which overrides the declared character set (a preview that sends Windows-1252) shows the same page: raw non-ASCII characters of a script turned the explorer tree icons into letter sequences; and (1) a meta charset declaration for utf-8 lies fully within
the first 1024 bytes and (2) those 1024 bytes decode as UTF-8 (a multibyte sequence
merely cut by the end of the window is not an error; any other invalid byte is).
Missing file or no tag = FAIL. Exit 0 only when every file passes. Files are only read.
"""
import re
import sys
import codecs

WINDOW = 1024
TAG = re.compile(rb"<meta\s+charset\s*=\s*([\"']?)\s*utf-8\s*\1\s*/?\s*>", re.IGNORECASE)


def check(path):
    try:
        with open(path, "rb") as f:
            data = f.read()
    except OSError as e:
        return False, f"cannot read file ({e.strerror})"
    head = data[:WINDOW]
    m = TAG.search(data)
    if m is None:
        tag_msg = "no utf-8 meta charset tag in file"
        ok_tag = False
    else:
        ok_tag = m.end() <= WINDOW
        tag_msg = f"tag at byte {m.start()}" + ("" if ok_tag else f" (beyond byte {WINDOW})")
    # incomplete trailing sequence is fine only when the window really cuts the file
    dec = codecs.getincrementaldecoder("utf-8")()
    try:
        dec.decode(head, final=(len(data) <= WINDOW))
        ok_dec = True
        dec_msg = "first 1024 bytes decode as UTF-8"
    except UnicodeDecodeError as e:
        ok_dec = False
        dec_msg = f"invalid UTF-8 at byte {e.start} ({e.reason})"
    high = [i for i, b in enumerate(data) if b > 127]
    ok_ascii = not high
    asc_msg = "no byte above 127" if ok_ascii else f"{len(high)} byte(s) above 127, first at byte {high[0]}"
    return ok_tag and ok_dec and ok_ascii, f"{tag_msg}; {dec_msg}; {asc_msg}"


def main(argv):
    if not argv:
        print("usage: sen0401_page_charset_check_v1_1_0.py FILE...")
        return 2
    allok = True
    for p in argv:
        ok, msg = check(p)
        allok &= ok
        print(f"{'PASS' if ok else 'FAIL'} {p}: {msg}")
    return 0 if allok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
