# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2, Munim, Inc.
"""Offline unit tests for etna_extract.py (no network)."""
import io
import json
import os
import shutil
import tempfile
import unittest
import zipfile

import etna_extract as e


class TestParsing(unittest.TestCase):
    def test_html_tables(self):
        html = ("<html><body><table><tr><th>Episode</th><th>Date</th><th>Time (UTC)</th></tr>"
                "<tr><td>1-3</td><td>13-12-2020</td><td>22:25:30</td></tr>"
                "<tr><td>66</td><td>21-02-2022</td><td>12:25<br/>:30</td></tr>"
                "</table></body></html>")
        tabs = e.html_tables(html)
        self.assertEqual(len(tabs), 1)
        self.assertEqual(tabs[0][1], ["1-3", "13-12-2020", "22:25:30"])
        self.assertEqual(tabs[0][2][0], "66")

    def test_candidate_lines(self):
        text = ("Table S1. Paroxysmal episodes\n"
                "1   12 Jan 2011   21:50   23:40   110\n"
                "Episode 7: 17-18 Feb 2021 no time here\n"
                "2020-12-13 22:00 22:48\n"
                "December 23, 2024 2:20\n"
                "the duration was 3 hours\n")
        got = [s for _, s in e.candidate_lines(text)]
        self.assertEqual(len(got), 3)
        self.assertTrue(got[0].startswith("1 12 Jan 2011"))
        self.assertTrue(got[1].startswith("2020-12-13"))
        self.assertTrue(got[2].startswith("December 23, 2024"))

    def test_kind_of(self):
        self.assertEqual(e.kind_of(b"PK\x03\x04rest"), "zip")
        self.assertEqual(e.kind_of(b"%PDF-1.7\n"), "pdf")
        self.assertEqual(e.kind_of(b"<!DOCTYPE html><html>"), "html")
        self.assertEqual(e.kind_of(b"{}", "application/json"), "other")


class TestProcess(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp(prefix="etna-extract-test-")
        self.addCleanup(shutil.rmtree, self.d, ignore_errors=True)
        os.makedirs(os.path.join(self.d, "raw"))

    def _pdf_bytes(self):
        from pypdf import PdfWriter
        w = PdfWriter()
        w.add_blank_page(width=200, height=200)
        buf = io.BytesIO()
        w.write(buf)
        return buf.getvalue()

    def test_pdf(self):
        info = e.process("t_pdf", self._pdf_bytes(), "application/pdf", self.d, tables=True)
        self.assertEqual(info["kind"], "pdf")
        self.assertEqual(info.get("pages"), 1, info)
        self.assertNotIn("pypdf_error", info)
        self.assertNotIn("pdfplumber_error", info)
        self.assertTrue(os.path.exists(os.path.join(self.d, "t_pdf.pypdf.txt")))
        self.assertTrue(os.path.exists(os.path.join(self.d, "t_pdf.candidates.txt")))

    def test_zip_with_pdf_and_csv(self):
        buf = io.BytesIO()
        with zipfile.ZipFile(buf, "w") as z:
            z.writestr("supp/remotesensing-supplementary.pdf", self._pdf_bytes())
            z.writestr("supp/table s1.csv", "a,b\n1,2\n")
        info = e.process("t_zip", buf.getvalue(), "application/zip", self.d, tables=False)
        self.assertEqual(info["kind"], "zip")
        kinds = sorted(m["kind"] for m in info["members"])
        self.assertEqual(kinds, ["other", "pdf"])
        raw = os.listdir(os.path.join(self.d, "raw"))
        self.assertTrue(any(n.endswith("table_s1.csv") for n in raw), raw)
        self.assertTrue(any(n == "t_zip.zip" for n in raw), raw)

    def test_html(self):
        html = (b"<html><table><tr><td>4</td><td>21-12-2020</td><td>09:25:30</td></tr>"
                b"</table></html>")
        info = e.process("t_html", html, "text/html", self.d)
        self.assertEqual(info["html_tables"], 1)
        self.assertEqual(info["candidate_lines"], 1)
        json.dumps(info)  # must be serialisable

    def test_no_tidal_code(self):
        src = open(e.__file__, encoding="utf-8").read()
        for word in ("erfa", "kilauea_tides", "moon98", "cos2E"):
            self.assertNotIn(word, src)


if __name__ == "__main__":
    unittest.main()
