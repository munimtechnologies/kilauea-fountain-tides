#!/usr/bin/env python3
# Copyright 2026 MV2, Munim, Inc. (mv2@munimtech.com)
# SPDX-License-Identifier: Apache-2.0
# Written by AI agents working in MV2's name.
"""Context check for arm A5 stage 1 (not a listed source; no onset value is taken from it):
download the open copy of Hamling et al. 2009 (Geophys. J. Int. 178, 989-1003) and print, with
page numbers, every line that mentions the September 2006, December 2006 or January 2007
intrusions, so the dating sentences quoted in rifts/stage1/TRANSCRIPTION.md can be checked word
for word. The PDF is not kept (copyright); its SHA-256 is printed.

  python context_text.py --out-dir /out/context
"""
import argparse
import hashlib
import io
import os
import re
import sys
import urllib.request

URL = "https://flore.unifi.it/bitstream/2158/1110102/1/178-2-989.pdf"
PAT = re.compile(r"(September 10|10 September|December 7|7 December|January 14|14 January|"
                 r"Ado.?Ale|GPS displacements reveal|captured by GPS|swarm of 14)", re.I)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--out-dir", default="out")
    a = ap.parse_args(argv)
    os.makedirs(a.out_dir, exist_ok=True)
    req = urllib.request.Request(URL, headers={"User-Agent": "mv2-compete"})
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            body = r.read()
    except Exception as e:  # noqa: BLE001
        print("CONTEXT not fetched: %s" % e)
        return 2
    print("CONTEXT hamling2009 bytes=%d SHA-256 %s pdf=%s" % (
        len(body), hashlib.sha256(body).hexdigest(), body[:5] == b"%PDF-"))
    from pypdf import PdfReader
    rd = PdfReader(io.BytesIO(body))
    parts, n = [], 0
    for i, p in enumerate(rd.pages, start=1):
        t = p.extract_text() or ""
        parts.append("==== page %d ====\n%s" % (i, t))
        # join hyphenated line breaks so sentences can be matched
        flat = re.sub(r"\s+", " ", t.replace("-\n", ""))
        for m in PAT.finditer(flat):
            s = max(0, m.start() - 250)
            print("HIT p%d: ...%s..." % (i, flat[s:m.end() + 250]))
            n += 1
    with open(os.path.join(a.out_dir, "hamling2009.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(parts))
    print("CONTEXT-DONE pages=%d hits=%d" % (len(rd.pages), n))
    return 0


if __name__ == "__main__":
    sys.exit(main())
