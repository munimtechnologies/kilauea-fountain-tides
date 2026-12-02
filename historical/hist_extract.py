#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2, Munim, Inc. (mv2@munimtech.com)
"""hist_extract.py -- stage 0 of the historical Kilauea arm
(historical/PREREG-HISTORICAL.md, frozen 2026-12-02).

Downloads the five USGS chronologies of Kilauea's 1959 (Kilauea Iki), 1969 (Mauna Ulu) and
1983-86 (Pu'u 'O'o) fountaining sequences, from pubs.usgs.gov or their Internet Archive copies,
and writes their text, layout text, tables, OCR text (only when a scan has no text layer and
pdftoppm + tesseract are installed) and the lines that carry a date and a clock time, so that an
onset list can be built and committed publicly BEFORE any tidal quantity is computed.

This script computes NO tidal quantity. Standard library + pypdf + pdfplumber (+ optional OCR).
"""
import argparse
import csv
import hashlib
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.request

VERSION = "0.1.0"
UA = ("Mozilla/5.0 (X11; Linux x86_64) mv2-research-job/0.1 "
      "(+https://github.com/munimtechnologies/kilauea-fountain-tides)")
MAX_BYTES = 250 * 1024 * 1024
KEEP_RAW_BYTES = 25 * 1024 * 1024
SPARSE_CHARS_PER_PAGE = 200     # below this a PDF is treated as a scan without a text layer
OCR_MAX_PAGES = 160
OCR_DPI = 200

# Each source: the USGS URL first, then the Internet Archive capture of the same file
# (web.archive.org "id_" URLs return the archived bytes unchanged).
SOURCES = [
    {"key": "kiki_pp537e", "what": "Richter et al. 1970, PP 537-E (Kilauea Iki 1959, 17 phases)",
     "urls": ["https://pubs.usgs.gov/pp/0537e/report.pdf",
              "https://web.archive.org/web/20261031045745id_/https://pubs.usgs.gov/pp/0537e/report.pdf"],
     "tables": True},
    {"key": "maunaulu_pp1056", "what": "Swanson et al. 1979, PP 1056 (Mauna Ulu 1969-71, 12 episodes in 1969)",
     "urls": ["https://pubs.usgs.gov/pp/1056/report.pdf",
              "https://web.archive.org/web/20261031122425id_/https://pubs.usgs.gov/pp/1056/report.pdf"],
     "tables": True},
    {"key": "puuoo_pp1676_ch1", "what": "Heliker & Mattox 2003, PP 1676 ch. 1 (Pu'u 'O'o episodes 1-55, Table 1)",
     "urls": ["https://pubs.usgs.gov/pp/pp1676/pp1676_01.pdf",
              "https://web.archive.org/web/20251016085306id_/https://pubs.usgs.gov/pp/pp1676/pp1676_01.pdf"],
     "tables": True},
    {"key": "puuoo_pp1463", "what": "Wolfe et al. 1988, PP 1463 (Pu'u 'O'o episodes 1-20)",
     "urls": ["https://pubs.usgs.gov/pp/1463/report.pdf",
              "https://web.archive.org/web/20250515034130id_/https://pubs.usgs.gov/pp/1463/report.pdf"],
     "tables": False},
    {"key": "puuoo_sir2018_5109", "what": "USGS SIR 2018-5109 (Pu'u 'O'o episodes 21 to early 48)",
     "urls": ["https://pubs.usgs.gov/sir/2018/5109/sir20185109.pdf",
              "https://web.archive.org/web/20250620065700id_/https://pubs.usgs.gov/sir/2018/5109/sir20185109.pdf"],
     "tables": False},
]

_MON = (r"(?:Jan(?:uary)?|Feb(?:ruary)?|Mar(?:ch)?|Apr(?:il)?|May|June?|July?|Aug(?:ust)?|"
        r"Sep(?:t(?:ember)?)?|Oct(?:ober)?|Nov(?:ember)?|Dec(?:ember)?)\.?")
DATE_RE = re.compile(
    r"(\b\d{1,2}[/.-]\d{1,2}[/.-](?:19|20)?\d{2}\b)"            # 11/14/1959, 14-11-59
    r"|(\b(?:19|20)\d{2}-\d{2}-\d{2}\b)"                          # 1959-11-14
    r"|(\b\d{1,2}\s+" + _MON + r",?\s+(?:19|20)\d{2}\b)"          # 14 November 1959
    r"|(\b" + _MON + r"\s+\d{1,2},?\s+(?:19|20)\d{2}\b)"          # November 14, 1959
    r"|(\b\d{1,2}\s+" + _MON + r"(?=\s|$|[,;:)]))"                # 14 Nov (year elsewhere)
    r"|(\b" + _MON + r"\s+\d{1,2}(?=\s|$|[,;:)]))",               # Nov. 14 (year elsewhere)
    re.IGNORECASE)
TIME_RE = re.compile(
    r"\b(?:[01]?\d|2[0-3])[:.][0-5]\d\s*(?:[ap]\.?\s?m\.?)?"      # 8:08 p.m., 20.08
    r"|\b(?:[01]\d|2[0-3])[0-5]\d\s*(?:H\.?\s?s\.?\s?t\.?|HST|hrs?\b|h\b)"  # 2008 H.s.t.
    r"|\b(?:[1-9]|1[0-2])\s*[ap]\.?\s?m\.?(?=\s|$|[,;.)])"        # 8 p.m.
    r"|\b(?:noon|midnight)\b",
    re.IGNORECASE)


# ------------------------------------------------------------------ parsing
def candidate_lines(text):
    """Lines that carry both a date and a clock time (likely episode-table rows)."""
    out = []
    for i, line in enumerate(text.splitlines()):
        s = " ".join(line.split())
        if s and DATE_RE.search(s) and TIME_RE.search(s):
            out.append((i + 1, s))
    return out


def date_lines(text):
    """Lines that carry a date (with or without a time); helps locate the tables."""
    out = []
    for i, line in enumerate(text.splitlines()):
        s = " ".join(line.split())
        if s and DATE_RE.search(s):
            out.append((i + 1, s))
    return out


def kind_of(data, content_type=""):
    if data[:5] == b"%PDF-":
        return "pdf"
    head = data[:2048].lower()
    if b"<html" in head or b"<!doctype html" in head or "html" in (content_type or ""):
        return "html"
    return "other"


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def is_sparse(chars, pages):
    """True when a PDF has too little text per page to be a text layer."""
    return pages > 0 and (chars / float(pages)) < SPARSE_CHARS_PER_PAGE


def ocr_available():
    return shutil.which("pdftoppm") is not None and shutil.which("tesseract") is not None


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


def write_lines(path, pairs):
    with open(path, "w", encoding="utf-8") as f:
        for ln, s in pairs:
            f.write("%d\t%s\n" % (ln, s))
    return len(pairs)


def ocr_pdf(data, out_base, max_pages=OCR_MAX_PAGES):
    """OCR a scanned PDF page by page with pdftoppm + tesseract; returns (text, pages_done)."""
    pages_text = []
    with tempfile.TemporaryDirectory(prefix="hist-ocr-") as d:
        pdf = os.path.join(d, "doc.pdf")
        with open(pdf, "wb") as f:
            f.write(data)
        for i in range(1, max_pages + 1):
            png_base = os.path.join(d, "p%04d" % i)
            r = subprocess.run(["pdftoppm", "-r", str(OCR_DPI), "-gray", "-png", "-f", str(i),
                                "-l", str(i), pdf, png_base], capture_output=True, timeout=300)
            pngs = sorted(n for n in os.listdir(d) if n.startswith("p%04d" % i) and n.endswith(".png"))
            if r.returncode != 0 or not pngs:
                break                      # past the last page (or render failure)
            png = os.path.join(d, pngs[0])
            t = subprocess.run(["tesseract", png, "stdout"], capture_output=True, timeout=600)
            pages_text.append("=== page %d (ocr) ===\n%s" % (i, t.stdout.decode("utf-8", "replace")))
            os.remove(png)
    text = "\n".join(pages_text)
    with open(out_base + ".ocr.txt", "w", encoding="utf-8") as f:
        f.write(text)
    return text, len(pages_text)


def pdf_text(data, out_base, tables=True, ocr=True):
    """pypdf text (+ pdfplumber tables/layout, + OCR if sparse) -> files; returns info."""
    info = {}
    text_all = ""
    pages = 0
    try:
        from pypdf import PdfReader
        r = PdfReader(io.BytesIO(data))
        chunks = []
        for i, p in enumerate(r.pages):
            try:
                t = p.extract_text() or ""
            except Exception as e:  # noqa: BLE001
                t = "[extract error %s]" % type(e).__name__
            chunks.append("=== page %d ===\n%s" % (i + 1, t))
        text_all = "\n".join(chunks)
        with open(out_base + ".pypdf.txt", "w", encoding="utf-8") as f:
            f.write(text_all)
        pages = len(r.pages)
        info["pages"] = pages
        info["pypdf_chars"] = len(text_all)
        info["sparse"] = is_sparse(len(text_all) - 16 * pages, pages)
    except Exception as e:  # noqa: BLE001
        info["pypdf_error"] = "%s: %s" % (type(e).__name__, e)
    if tables and not info.get("sparse", False):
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
    if info.get("sparse", False) and ocr:
        if ocr_available():
            try:
                otext, n = ocr_pdf(data, out_base)
                info["ocr_pages"] = n
                info["ocr_chars"] = len(otext)
                text_all = text_all + "\n" + otext
            except Exception as e:  # noqa: BLE001
                info["ocr_error"] = "%s: %s" % (type(e).__name__, e)
        else:
            info["ocr_error"] = "pdftoppm/tesseract not installed; scan left without text"
    info["candidate_lines"] = write_lines(out_base + ".candidates.txt", candidate_lines(text_all))
    info["date_lines"] = write_lines(out_base + ".datelines.txt", date_lines(text_all))
    return info


def process(key, data, content_type, out_dir, tables=True, ocr=True):
    """Write text/tables for one downloaded object; returns an info dict."""
    info = {"bytes": len(data), "sha256": sha256(data), "kind": kind_of(data, content_type)}
    base = os.path.join(out_dir, key)
    if len(data) <= KEEP_RAW_BYTES:
        ext = {"pdf": ".pdf", "html": ".html"}.get(info["kind"], ".bin")
        with open(os.path.join(out_dir, "raw", key + ext), "wb") as f:
            f.write(data)
        info["raw_kept"] = True
    if info["kind"] == "pdf":
        info.update(pdf_text(data, base, tables=tables, ocr=ocr))
    else:
        text = data.decode("utf-8", "replace")
        with open(base + ".txt", "w", encoding="utf-8") as f:
            f.write(text)
        info["candidate_lines"] = write_lines(base + ".candidates.txt", candidate_lines(text))
        info["date_lines"] = write_lines(base + ".datelines.txt", date_lines(text))
    return info


# ------------------------------------------------------------------ network
def fetch_one(url, tries=2):
    last = None
    for attempt in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "*/*"})
            with urllib.request.urlopen(req, timeout=300) as r:
                data = r.read(MAX_BYTES + 1)
                if len(data) > MAX_BYTES:
                    return None, "larger than %d bytes" % MAX_BYTES, ""
                return data, None, r.headers.get("Content-Type", "") or ""
        except Exception as e:  # noqa: BLE001
            last = "%s: %s" % (type(e).__name__, e)
            time.sleep(10 * (attempt + 1))
    return None, last, ""


def fetch(urls):
    """Try each URL in turn; returns (data, url_used, errors_by_url, content_type)."""
    errors = {}
    for url in urls:
        data, err, ctype = fetch_one(url)
        if data is not None and kind_of(data, ctype) == "pdf":
            return data, url, errors, ctype
        errors[url] = err or ("not a PDF (%s, %d bytes)" % (kind_of(data, ctype), len(data)))
    return None, None, errors, ""


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--out-dir", default="out")
    ap.add_argument("--only", default="", help="comma-separated source keys")
    ap.add_argument("--no-ocr", action="store_true")
    a = ap.parse_args(argv)
    os.makedirs(os.path.join(a.out_dir, "raw"), exist_ok=True)
    only = set(x for x in a.only.split(",") if x)
    summary = {"version": VERSION, "note": "no tidal quantity is computed by this job",
               "ocr_tools": ocr_available(), "sources": {}}
    for src in SOURCES:
        if only and src["key"] not in only:
            continue
        t0 = time.time()
        data, used, errors, ctype = fetch(src["urls"])
        rec = {"what": src["what"], "url_used": used, "errors": errors, "content_type": ctype}
        if data is not None:
            try:
                rec.update(process(src["key"], data, ctype, a.out_dir, tables=src["tables"],
                                   ocr=not a.no_ocr))
            except Exception as e:  # noqa: BLE001
                rec["process_error"] = "%s: %s" % (type(e).__name__, e)
        rec["seconds"] = round(time.time() - t0, 1)
        summary["sources"][src["key"]] = rec
        print("SOURCE %s %s" % (src["key"], json.dumps(rec, default=str)), flush=True)
    with open(os.path.join(a.out_dir, "hist_extract_summary.json"), "w") as f:
        json.dump(summary, f, indent=1, default=str)
    ok = sum(1 for r in summary["sources"].values() if r.get("url_used"))
    print("SUMMARY fetched %d of %d sources; candidate lines: %s" % (
        ok, len(summary["sources"]),
        {k: v.get("candidate_lines") for k, v in summary["sources"].items()}), flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
