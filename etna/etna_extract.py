#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2, Munim, Inc. (mv2@munimtech.com)
"""etna_extract.py -- stage 0 of the Etna arm (etna/PREREG-ETNA.md, frozen 2026-12-01).

Downloads the published lava-fountain episode tables (Etna 2011-2022; and, for a later
historical Kilauea arm, the USGS Pu'u 'O'o episode chronologies) and writes their text and
tables as plain files, so that an onset list can be built and committed publicly BEFORE any
tidal quantity is computed.

This script computes NO tidal quantity. Standard library + pypdf + pdfplumber only.
"""
import argparse
import csv
import hashlib
import io
import json
import os
import re
import sys
import time
import urllib.request
import zipfile
from html.parser import HTMLParser

VERSION = "0.1.0"
UA = ("Mozilla/5.0 (X11; Linux x86_64) mv2-research-job/0.1 "
      "(+https://github.com/munimtechnologies/kilauea-fountain-tides)")
MAX_BYTES = 160 * 1024 * 1024
KEEP_RAW_BYTES = 25 * 1024 * 1024

# tables=True: also run pdfplumber table extraction and layout text (slow on long scans)
SOURCES = [
    {"key": "etna_s1_calvari_nunnari_2022",
     "url": "https://www.mdpi.com/article/10.3390/rs14236183/s1", "tables": True},
    {"key": "etna_esr_giuffrida_2023",
     "url": ("https://www.iris.unict.it/retrieve/25d0543d-f792-45eb-bc1a-96aaf95bb2ca/"
             "Etna+2011-2022+ESR_compressed.pdf"), "tables": True},
    {"key": "etna_sevir_2023_rs15082055",
     "url": "https://www.mdpi.com/2072-4292/15/8/2055/htm", "tables": True},
    {"key": "etna_calvari_nunnari_2022_rs14102392",
     "url": "https://www.mdpi.com/2072-4292/14/10/2392/htm", "tables": True},
    {"key": "puuoo_sir2018_5109",
     "url": "https://pubs.usgs.gov/sir/2018/5109/sir20185109.pdf", "tables": False},
    {"key": "puuoo_pp1463",
     "url": "https://pubs.usgs.gov/pp/1463/report.pdf", "tables": False},
]

_MON = (r"(?:Jan(?:uary)?|Feb(?:ruary)?|Mar(?:ch)?|Apr(?:il)?|May|June?|July?|Aug(?:ust)?|"
        r"Sep(?:t(?:ember)?)?|Oct(?:ober)?|Nov(?:ember)?|Dec(?:ember)?)\.?")
DATE_RE = re.compile(
    r"(\b\d{1,2}[/.-]\d{1,2}[/.-](?:19|20)?\d{2}\b)"           # 13/12/2020, 13-12-20
    r"|(\b(?:19|20)\d{2}-\d{2}-\d{2}\b)"                         # 2020-12-13
    r"|(\b\d{1,2}\s+" + _MON + r",?\s+(?:19|20)\d{2}\b)"         # 13 December 2020
    r"|(\b" + _MON + r"\s+\d{1,2},?\s+(?:19|20)\d{2}\b)"         # December 13, 2020
    r"|(\b\d{1,2}\s+" + _MON + r"(?=\s|$|[,;)]))",               # 13 Dec (year elsewhere)
    re.IGNORECASE)
TIME_RE = re.compile(r"\b([01]?\d|2[0-3])[:.h]([0-5]\d)\b")


# ------------------------------------------------------------------ parsing
class TableParser(HTMLParser):
    """Collects every <table> as a list of rows of cell texts (nested tables kept apart)."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.tables = []
        self._stack = []
        self._row = None
        self._cell = None

    def handle_starttag(self, tag, attrs):
        if tag == "table":
            t = []
            self.tables.append(t)
            self._stack.append(t)
        elif tag == "tr" and self._stack:
            self._row = []
            self._stack[-1].append(self._row)
        elif tag in ("td", "th") and self._row is not None:
            self._cell = []
        elif tag == "br" and self._cell is not None:
            self._cell.append(" ")

    def handle_endtag(self, tag):
        if tag in ("td", "th") and self._cell is not None:
            if self._row is not None:
                self._row.append(" ".join("".join(self._cell).split()))
            self._cell = None
        elif tag == "tr":
            self._row = None
        elif tag == "table" and self._stack:
            self._stack.pop()
            self._row = None

    def handle_data(self, data):
        if self._cell is not None:
            self._cell.append(data)


def html_tables(html):
    p = TableParser()
    p.feed(html)
    return p.tables


def candidate_lines(text):
    """Lines that carry both a date and a clock time (likely episode-table rows)."""
    out = []
    for i, line in enumerate(text.splitlines()):
        s = " ".join(line.split())
        if s and DATE_RE.search(s) and TIME_RE.search(s):
            out.append((i + 1, s))
    return out


def kind_of(data, content_type=""):
    if data[:2] == b"PK":
        return "zip"
    if data[:5] == b"%PDF-":
        return "pdf"
    head = data[:2048].lower()
    if b"<html" in head or b"<!doctype html" in head or "html" in (content_type or ""):
        return "html"
    return "other"


def sha256(data):
    return hashlib.sha256(data).hexdigest()


# ------------------------------------------------------------------ writers
def write_rows_csv(path, tables):
    n = 0
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["table", "row", "cells"])
        for ti, tab in enumerate(tables):
            for ri, row in enumerate(tab):
                w.writerow([ti, ri] + list(row))
                n += 1
    return n


def write_candidates(path, text):
    cl = candidate_lines(text)
    with open(path, "w", encoding="utf-8") as f:
        for ln, s in cl:
            f.write("%d\t%s\n" % (ln, s))
    return len(cl)


def pdf_text(data, out_base, tables=True):
    """pypdf text (+ pdfplumber tables and layout text if tables) -> files; returns info."""
    info = {}
    text_all = ""
    try:
        from pypdf import PdfReader
        r = PdfReader(io.BytesIO(data))
        pages = []
        for i, p in enumerate(r.pages):
            try:
                t = p.extract_text() or ""
            except Exception as e:  # noqa: BLE001
                t = "[extract error %s]" % type(e).__name__
            pages.append("=== page %d ===\n%s" % (i + 1, t))
        text_all = "\n".join(pages)
        with open(out_base + ".pypdf.txt", "w", encoding="utf-8") as f:
            f.write(text_all)
        info["pages"] = len(r.pages)
        info["pypdf_chars"] = len(text_all)
    except Exception as e:  # noqa: BLE001
        info["pypdf_error"] = "%s: %s" % (type(e).__name__, e)
    if tables:
        try:
            import pdfplumber
            all_tabs = []
            layout = []
            with pdfplumber.open(io.BytesIO(data)) as pdf:
                for pi, page in enumerate(pdf.pages):
                    for tab in (page.extract_tables() or []):
                        all_tabs.append([["p%d" % (pi + 1)] +
                                         ["" if c is None else " ".join(str(c).split())
                                          for c in row] for row in tab])
                    try:
                        lt = page.extract_text(layout=True) or ""
                    except TypeError:
                        lt = page.extract_text() or ""
                    layout.append("=== page %d ===\n%s" % (pi + 1, lt))
            info["pdfplumber_tables"] = len(all_tabs)
            info["pdfplumber_rows"] = write_rows_csv(out_base + ".tables.csv", all_tabs)
            lay = "\n".join(layout)
            with open(out_base + ".layout.txt", "w", encoding="utf-8") as f:
                f.write(lay)
            text_all = text_all + "\n" + lay
        except Exception as e:  # noqa: BLE001
            info["pdfplumber_error"] = "%s: %s" % (type(e).__name__, e)
    info["candidate_lines"] = write_candidates(out_base + ".candidates.txt", text_all)
    return info


def process(key, data, content_type, out_dir, tables=True):
    """Write text/tables for one downloaded object; returns an info dict."""
    info = {"bytes": len(data), "sha256": sha256(data), "kind": kind_of(data, content_type)}
    base = os.path.join(out_dir, key)
    if len(data) <= KEEP_RAW_BYTES:
        ext = {"zip": ".zip", "pdf": ".pdf", "html": ".html"}.get(info["kind"], ".bin")
        with open(os.path.join(out_dir, "raw", key + ext), "wb") as f:
            f.write(data)
        info["raw_kept"] = True
    if info["kind"] == "zip":
        members = []
        with zipfile.ZipFile(io.BytesIO(data)) as z:
            for j, name in enumerate(z.namelist()):
                if name.endswith("/"):
                    continue
                blob = z.read(name)
                sub = "%s__m%d" % (key, j)
                m = {"name": name, "bytes": len(blob), "sha256": sha256(blob),
                     "kind": kind_of(blob)}
                if m["kind"] == "pdf":
                    m.update(pdf_text(blob, os.path.join(out_dir, sub), tables=tables))
                else:
                    safe = re.sub(r"[^A-Za-z0-9._-]", "_", os.path.basename(name)) or "member"
                    with open(os.path.join(out_dir, "raw", sub + "__" + safe), "wb") as f:
                        f.write(blob)
                members.append(m)
        info["members"] = members
    elif info["kind"] == "pdf":
        info.update(pdf_text(data, base, tables=tables))
    elif info["kind"] == "html":
        html = data.decode("utf-8", "replace")
        tabs = html_tables(html)
        info["html_tables"] = len(tabs)
        info["html_rows"] = write_rows_csv(base + ".tables.csv", tabs)
        flat = "\n".join(" | ".join(r) for t in tabs for r in t)
        info["candidate_lines"] = write_candidates(base + ".candidates.txt", flat)
    return info


# ------------------------------------------------------------------ network
def fetch(url, tries=3):
    last = None
    for attempt in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "*/*"})
            with urllib.request.urlopen(req, timeout=180) as r:
                data = r.read(MAX_BYTES + 1)
                if len(data) > MAX_BYTES:
                    return None, "larger than %d bytes" % MAX_BYTES, ""
                return data, None, r.headers.get("Content-Type", "") or ""
        except Exception as e:  # noqa: BLE001
            last = "%s: %s" % (type(e).__name__, e)
            time.sleep(15 * (attempt + 1))
    return None, last, ""


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--out-dir", default="out")
    ap.add_argument("--only", default="", help="comma-separated source keys")
    a = ap.parse_args(argv)
    os.makedirs(os.path.join(a.out_dir, "raw"), exist_ok=True)
    only = set(x for x in a.only.split(",") if x)
    summary = {"version": VERSION, "note": "no tidal quantity is computed by this job",
               "sources": {}}
    for src in SOURCES:
        if only and src["key"] not in only:
            continue
        t0 = time.time()
        data, err, ctype = fetch(src["url"])
        rec = {"url": src["url"], "error": err, "content_type": ctype}
        if data is not None:
            try:
                rec.update(process(src["key"], data, ctype, a.out_dir, tables=src["tables"]))
            except Exception as e:  # noqa: BLE001
                rec["process_error"] = "%s: %s" % (type(e).__name__, e)
        rec["seconds"] = round(time.time() - t0, 1)
        summary["sources"][src["key"]] = rec
        print("SOURCE %s %s" % (src["key"], json.dumps(
            {k: v for k, v in rec.items() if k != "members"}, default=str)), flush=True)
    with open(os.path.join(a.out_dir, "etna_extract_summary.json"), "w") as f:
        json.dump(summary, f, indent=1, default=str)
    ok = sum(1 for r in summary["sources"].values() if r.get("error") is None)
    print("SUMMARY fetched %d of %d sources" % (ok, len(summary["sources"])), flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
