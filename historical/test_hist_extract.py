# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2, Munim, Inc.
"""Offline unit tests for hist_extract.py (no network, no OCR tools needed)."""
import io
import json
import os
import tempfile
import unittest

import hist_extract as h

try:
    import pypdf  # noqa: F401
    HAVE_PYPDF = True
except ImportError:
    HAVE_PYPDF = False


class TestParsing(unittest.TestCase):
    def test_candidate_lines_usgs_styles(self):
        text = ("Table 1. Summary of eruptive phases\n"
                "1   Nov. 14, 1959   8:08 p.m.   Nov. 21   7 days   380 m\n"
                "Phase 2 began at 2:30 a.m. on November 26, 1959\n"
                "Episode 9 ... September 6, 1969, 0130 H.s.t.\n"
                "4   June 13, 1983   1115 HST   3.3 hr\n"
                "episode 20 ... Mar. 27, 1984\n"
                "fountains reached 540 m on the 6th\n"
                "the lake was 101 m deep at 1959 feet\n")
        got = [s for _, s in h.candidate_lines(text)]
        self.assertEqual(len(got), 4, got)
        self.assertTrue(got[0].startswith("1 Nov. 14, 1959"))
        self.assertIn("November 26, 1959", got[1])
        self.assertIn("0130 H.s.t.", got[2])
        self.assertTrue(got[3].startswith("4 June 13, 1983"))

    def test_date_lines(self):
        text = "Mar. 27, 1984 no time\n14 Nov\nnothing here\n1969-05-24\n"
        got = [s for _, s in h.date_lines(text)]
        self.assertEqual(got, ["Mar. 27, 1984 no time", "14 Nov", "1969-05-24"])

    def test_time_forms(self):
        for s in ("8:08 p.m.", "20.08", "0130 H.s.t.", "0130 HST", "11 a.m.", "noon"):
            self.assertIsNotNone(h.TIME_RE.search(s), s)
        for s in ("1959", "380 m", "page 12"):
            self.assertIsNone(h.TIME_RE.search(s), s)

    def test_kind_of_and_sparse(self):
        self.assertEqual(h.kind_of(b"%PDF-1.4\n"), "pdf")
        self.assertEqual(h.kind_of(b"<!DOCTYPE html><html>"), "html")
        self.assertEqual(h.kind_of(b"{}", "application/json"), "other")
        self.assertTrue(h.is_sparse(500, 73))
        self.assertFalse(h.is_sparse(50000, 28))
        self.assertFalse(h.is_sparse(0, 0))

    def test_sources_well_formed(self):
        keys = [s["key"] for s in h.SOURCES]
        self.assertEqual(len(keys), len(set(keys)))
        self.assertEqual(len(keys), 5)
        for s in h.SOURCES:
            self.assertEqual(len(s["urls"]), 2, s["key"])
            self.assertTrue(s["urls"][0].startswith("https://pubs.usgs.gov/"), s["key"])
            self.assertIn("web.archive.org/web/", s["urls"][1])
            self.assertIn("id_/", s["urls"][1])
            self.assertTrue(s["urls"][1].endswith(s["urls"][0]), s["key"])


class TestProcess(unittest.TestCase):
    def test_other_kind_writes_text(self):
        with tempfile.TemporaryDirectory(prefix="hist-extract-test-") as d:
            os.makedirs(os.path.join(d, "raw"))
            info = h.process("t_txt", b"Nov. 14, 1959 8:08 p.m. start\n", "text/plain", d)
            self.assertEqual(info["kind"], "other")
            self.assertEqual(info["candidate_lines"], 1)
            self.assertTrue(os.path.exists(os.path.join(d, "t_txt.candidates.txt")))
            json.dumps(info)

    @unittest.skipUnless(HAVE_PYPDF, "pypdf not installed")
    def test_blank_pdf_is_sparse_without_ocr(self):
        from pypdf import PdfWriter
        w = PdfWriter()
        w.add_blank_page(width=200, height=200)
        buf = io.BytesIO()
        w.write(buf)
        with tempfile.TemporaryDirectory(prefix="hist-extract-test-") as d:
            os.makedirs(os.path.join(d, "raw"))
            info = h.process("t_pdf", buf.getvalue(), "application/pdf", d, tables=True, ocr=False)
            self.assertEqual(info["kind"], "pdf")
            self.assertEqual(info.get("pages"), 1, info)
            self.assertTrue(info.get("sparse"), info)
            self.assertNotIn("ocr_pages", info)
            self.assertTrue(os.path.exists(os.path.join(d, "t_pdf.pypdf.txt")))
            self.assertTrue(os.path.exists(os.path.join(d, "t_pdf.candidates.txt")))

    def test_no_tidal_code(self):
        src = open(h.__file__, encoding="utf-8").read()
        for word in ("erfa", "kilauea_tides", "moon98", "cos2E", "schuster"):
            self.assertNotIn(word, src)


if __name__ == "__main__":
    unittest.main()
