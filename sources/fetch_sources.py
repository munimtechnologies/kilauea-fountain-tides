#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2, Munim, Inc. Written by AI agents working in MV2's name.
"""Stage 1 of arm A5 (rifts/PREREG-RIFTS.md, FROZEN 2026-12-11 RIFTS): read the named sources.

Downloads the open copies of the sources named in section 4 of the frozen pre-registration,
turns each PDF into plain text (pypdf text layer; tesseract OCR as well when the text layer is
thin or the paper is an old scan), and writes for each source:
  /out/text/<key>.txt        full text, with ==== page N ==== markers
  /out/text/<key>.ocr.txt    OCR text (old scans and thin text layers only)
  /out/hits/<key>.txt        lines that look like a clock time or a date, with page numbers
  /out/manifest.json         every URL tried, HTTP status, bytes, SHA-256, pages, chars, method
The PDFs themselves are not kept in /out (copyright); their SHA-256 identifies them.
No tide is computed and no onset list is written here: the transcription is done by hand
from these texts in the next step and frozen by hash before any tide is computed.
"""
import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request

UA = ("Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) "
      "Chrome/124.0 Safari/537.36")

# key -> (citation, role in the pre-registration, [urls in order of preference], force_ocr)
SOURCES = {
    "tryggvason1980": (
        "Tryggvason E. 1980, Subsidence events in the Krafla area, North Iceland, 1975-1979. "
        "J. Geophys. 47, 141-153",
        "Krafla time of day, source 1",
        ["https://journal.geophysicsjournal.com/JofG/article/download/76/36"], True),
    # Not fetched here: Tryggvason 1984 (Springer, paywalled), Bjornsson 1985 and Grandin et al.
    # 2010 (only behind publisher/HAL bot checks, which this job respects; a normal browser
    # session saves those two, see the run's hands goal).
    "einarsson_brandsdottir1980": (
        "Einarsson P., Brandsdottir B. 1980, Seismological evidence for lateral magma intrusion "
        "during the July 1978 deflation of the Krafla volcano in NE-Iceland. J. Geophys. 47, 160-165",
        "Krafla time of day, source 4",
        ["https://journal.geophysicsjournal.com/JofG/article/download/134/93"], True),
    "brandsdottir_einarsson1979": (
        "Brandsdottir B., Einarsson P. 1979, Seismic activity associated with the September 1977 "
        "deflation of the Krafla central volcano in NE-Iceland. J. Volcanol. Geotherm. Res. 6, "
        "197-212, doi 10.1016/0377-0273(79)90001-5",
        "Krafla time of day, source 4 (abstract on OSTI only)",
        ["https://www.osti.gov/etdeweb/biblio/5815605"], False),
    "einarsson_brandsdottir2021": (
        "Einarsson P., Brandsdottir B. 2021, Front. Earth Sci. 9:628967, doi 10.3389/feart.2021.628967",
        "Krafla event list (Table 1)",
        ["https://www.frontiersin.org/journals/earth-science/articles/10.3389/feart.2021.628967/pdf",
         "https://www.frontiersin.org/articles/10.3389/feart.2021.628967/pdf"], False),
    "belachew2011": (
        "Belachew M. et al. 2011, J. Geophys. Res. 116, B06405, doi 10.1029/2010JB007908",
        "Afar onsets, source 1",
        ["https://eprints.bbk.ac.uk/id/eprint/15304/1/Belachew_et_al-2011-Journal_of_Geophysical_"
         "Research-_Solid_Earth_%281978-2012%29.pdf",
         "https://flore.unifi.it/bitstream/2158/1110112/1/Belachew_et_al-2011-Journal_of_Geophysical_"
         "Research__Solid_Earth_%281978-2012%29.pdf"], False),
    "grandin2011": (
        "Grandin R. et al. 2011, Geochem. Geophys. Geosyst. 12, Q0AB08, doi 10.1029/2010GC003434",
        "Afar onsets, source 2",
        ["https://flore.unifi.it/bitstream/2158/1110129/1/Grandin_et_al-2011-Geochemistry%2c_"
         "Geophysics%2c_Geosystems.pdf"], False),
    "ayele2009": (
        "Ayele A. et al. 2009, Geophys. Res. Lett. 36, L20306, doi 10.1029/2009GL039605",
        "Afar d0, source 3",
        ["https://flore.unifi.it/bitstream/2158/1110101/1/Ayele_et_al-2009-Geophysical_Research_Letters.pdf"],
        False),
    "barnie2016": (
        "Barnie T.D. et al. 2016, Geol. Soc. London Spec. Publ. 420, doi 10.1144/SP420.6",
        "Afar 2010 dike, source 4",
        ["https://eprints.bbk.ac.uk/id/eprint/13396/1/Geological%20Society%2C%20London%2C%20Special%20"
         "Publications-2015-Barnie-SP420.6.pdf",
         "https://flore.unifi.it/bitstream/2158/1094150/1/149.full.pdf"], False),
    "wright2012": (
        "Wright T.J. et al. 2012, Nature Geosci. 5, 242-250, doi 10.1038/ngeo1428",
        "Afar, source 5 (any dike still without a date)",
        ["https://flore.unifi.it/bitstream/2158/1110082/1/ngeo1428.pdf"], False),
}

MONTHS = ("jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec|januar|februar|march|april|june|july|"
          "august|september|october|november|december")
HIT_RE = re.compile(
    r"(\b\d{1,2}[:.h]\d{2}\b|\b\d{4}\s*(?:UT|UTC|GMT|LT|local)\b|\b(?:UT|UTC|GMT|local time)\b|"
    r"\b\d{1,2}\s+(?:%s)[a-z]*\.?\s+\d{4}\b|\b(?:%s)[a-z]*\.?\s+\d{1,2},?\s+\d{4}\b|"
    r"\b(?:19|20)\d{2}[-/.]\d{1,2}[-/.]\d{1,2}\b)" % (MONTHS, MONTHS), re.I)


def is_pdf(b):
    return b[:1024].lstrip().startswith(b"%PDF")


def hit_lines(text):
    """[(page, line)] for lines that look like they carry a date or clock time."""
    out, page = [], 0
    for line in text.splitlines():
        m = re.match(r"^==== page (\d+) ====$", line)
        if m:
            page = int(m.group(1))
            continue
        s = line.strip()
        if s and HIT_RE.search(s):
            out.append((page, s[:400]))
    return out


def html_to_text(b):
    s = b.decode("utf-8", "replace")
    s = re.sub(r"(?is)<(script|style)\b.*?</\1>", " ", s)
    s = re.sub(r"(?i)<br\s*/?>|</p>|</div>|</tr>|</h\d>|</li>", "\n", s)
    s = re.sub(r"<[^>]+>", " ", s)
    s = re.sub(r"&nbsp;", " ", s)
    s = re.sub(r"&amp;", "&", s)
    s = re.sub(r"[ \t]+", " ", s)
    return "==== page 1 ====\n" + "\n".join(x.strip() for x in s.splitlines() if x.strip())


def fetch(url, timeout=90):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/pdf,text/html,*/*"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status, r.read(), r.geturl()
    except urllib.error.HTTPError as e:
        return e.code, b"", url
    except Exception as e:  # noqa: BLE001
        return "error: %s" % type(e).__name__, b"", url


def pdf_text(path):
    try:
        from pypdf import PdfReader
    except ImportError:
        return None, 0
    try:
        rd = PdfReader(path)
        _ = len(rd.pages)
    except Exception:  # noqa: BLE001  (a broken PDF: OCR may still read it)
        return None, 0
    parts = []
    for i, p in enumerate(rd.pages, start=1):
        try:
            t = p.extract_text() or ""
        except Exception:  # noqa: BLE001
            t = ""
        parts.append("==== page %d ====\n%s" % (i, t))
    return "\n".join(parts), len(rd.pages)


def ocr_text(path, tmp):
    if not (shutil.which("pdftoppm") and shutil.which("tesseract")):
        return None
    prefix = os.path.join(tmp, "pg")
    subprocess.run(["pdftoppm", "-r", "300", "-gray", "-png", path, prefix],
                   check=False, capture_output=True, timeout=1200)
    pngs = sorted(f for f in os.listdir(tmp) if f.startswith("pg") and f.endswith(".png"))
    parts = []
    for i, f in enumerate(pngs, start=1):
        r = subprocess.run(["tesseract", os.path.join(tmp, f), "stdout", "--psm", "4"],
                           capture_output=True, timeout=600)
        parts.append("==== page %d ====\n%s" % (i, r.stdout.decode("utf-8", "replace")))
        os.remove(os.path.join(tmp, f))
    return "\n".join(parts)


def process(key, spec, out_dir):
    cite, role, urls, force_ocr = spec
    rec = {"key": key, "citation": cite, "role": role, "tries": [], "ok": False}
    for url in urls:
        status, body, final = fetch(url)
        t = {"url": url, "final_url": final, "status": status, "bytes": len(body),
             "is_pdf": is_pdf(body) if body else False}
        rec["tries"].append(t)
        if not body or status != 200:
            continue
        rec["sha256"] = hashlib.sha256(body).hexdigest()
        rec["url_used"] = url
        with tempfile.TemporaryDirectory(prefix="mv2-src-") as tmp:
            if t["is_pdf"]:
                p = os.path.join(tmp, "src.pdf")
                with open(p, "wb") as f:
                    f.write(body)
                text, pages = pdf_text(p)
                rec["pages"] = pages
                rec["text_chars"] = len(text or "")
                thin = pages and (len(text or "") / pages) < 800
                if text:
                    with open(os.path.join(out_dir, "text", key + ".txt"), "w", encoding="utf-8") as f:
                        f.write(text)
                ocr = None
                if force_ocr or thin or not text:
                    ocr = ocr_text(p, tmp)
                    rec["ocr_chars"] = len(ocr or "")
                    if ocr:
                        with open(os.path.join(out_dir, "text", key + ".ocr.txt"), "w", encoding="utf-8") as f:
                            f.write(ocr)
                rec["method"] = "pypdf" + ("+ocr" if ocr else "")
                hits = hit_lines(text or "") + [(pg, "[ocr] " + s) for pg, s in hit_lines(ocr or "")]
            else:
                text = html_to_text(body)
                rec["method"] = "html"
                rec["text_chars"] = len(text)
                with open(os.path.join(out_dir, "text", key + ".txt"), "w", encoding="utf-8") as f:
                    f.write(text)
                hits = hit_lines(text)
        with open(os.path.join(out_dir, "hits", key + ".txt"), "w", encoding="utf-8") as f:
            for pg, s in hits:
                f.write("p%d\t%s\n" % (pg, s))
        rec["hit_lines"] = len(hits)
        # an HTML landing page is a weak result: keep trying later URLs for a PDF
        rec["ok"] = True
        if t["is_pdf"]:
            break
        time.sleep(2)
    return rec


def process_local(path, out_dir, force_ocr=False):
    """Text of a PDF already on disk (e.g. saved by a browser session): same outputs as process()."""
    key = "local-" + re.sub(r"[^A-Za-z0-9_.-]+", "_", os.path.splitext(os.path.basename(path))[0])
    with open(path, "rb") as f:
        body = f.read()
    rec = {"key": key, "citation": "local file " + os.path.basename(path), "role": "local",
           "tries": [], "ok": False, "sha256": hashlib.sha256(body).hexdigest()}
    if not is_pdf(body):
        return rec
    text, pages = pdf_text(path)
    rec.update(pages=pages, text_chars=len(text or ""), method="pypdf")
    if text:
        with open(os.path.join(out_dir, "text", key + ".txt"), "w", encoding="utf-8") as f:
            f.write(text)
    ocr = None
    if force_ocr or not text or (pages and len(text) / pages < 800):
        with tempfile.TemporaryDirectory(prefix="mv2-src-") as tmp:
            ocr = ocr_text(path, tmp)
        if ocr:
            rec.update(ocr_chars=len(ocr), method="pypdf+ocr")
            with open(os.path.join(out_dir, "text", key + ".ocr.txt"), "w", encoding="utf-8") as f:
                f.write(ocr)
    hits = hit_lines(text or "") + [(pg, "[ocr] " + s) for pg, s in hit_lines(ocr or "")]
    with open(os.path.join(out_dir, "hits", key + ".txt"), "w", encoding="utf-8") as f:
        for pg, s in hits:
            f.write("p%d\t%s\n" % (pg, s))
    rec.update(hit_lines=len(hits), ok=True)
    return rec


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--out-dir", default="/out")
    ap.add_argument("--only", nargs="*", default=None)
    ap.add_argument("--local-dir", nargs="*", default=[],
                    help="also extract every *.pdf in these folders (missing folders are skipped)")
    a = ap.parse_args(argv)
    for sub in ("text", "hits"):
        os.makedirs(os.path.join(a.out_dir, sub), exist_ok=True)
    keys = a.only if a.only is not None else list(SOURCES)
    manifest = []
    seen = set()
    for ld in a.local_dir:
        if not os.path.isdir(ld):
            print("LOCAL-DIR missing: %s" % ld)
            continue
        for name in sorted(os.listdir(ld)):
            if name.lower().endswith(".pdf") and name.lower() not in seen:
                seen.add(name.lower())
                rec = process_local(os.path.join(ld, name), a.out_dir)
                manifest.append(rec)
                print("LOCAL %s ok=%s method=%s pages=%s chars=%s hits=%s" % (
                    rec["key"], rec["ok"], rec.get("method"), rec.get("pages"),
                    rec.get("text_chars"), rec.get("hit_lines")), flush=True)
    for k in keys:
        rec = process(k, SOURCES[k], a.out_dir)
        manifest.append(rec)
        print("SOURCE %s ok=%s method=%s pages=%s chars=%s ocr=%s hits=%s url=%s" % (
            k, rec["ok"], rec.get("method"), rec.get("pages"), rec.get("text_chars"),
            rec.get("ocr_chars"), rec.get("hit_lines"), rec.get("url_used")), flush=True)
        for t in rec["tries"]:
            print("  TRY %s status=%s bytes=%s pdf=%s" % (t["url"], t["status"], t["bytes"], t["is_pdf"]))
    with open(os.path.join(a.out_dir, "manifest.json"), "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=1)
    n_ok = sum(1 for r in manifest if r["ok"])
    print("SOURCES-DONE ok=%d of %d" % (n_ok, len(manifest)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
