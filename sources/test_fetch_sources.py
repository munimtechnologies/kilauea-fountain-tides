# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2, Munim, Inc. Written by AI agents working in MV2's name.
import os
import tempfile
import unittest
from unittest import mock

import fetch_sources as fs


class TestHelpers(unittest.TestCase):
    def test_is_pdf(self):
        self.assertTrue(fs.is_pdf(b"%PDF-1.4\n..."))
        self.assertTrue(fs.is_pdf(b"\n  %PDF-1.7"))
        self.assertFalse(fs.is_pdf(b"<html><body>403</body></html>"))

    def test_hit_lines(self):
        text = ("==== page 1 ====\nNo numbers here.\nTremor began at 15:52 on 8 September 1977.\n"
                "==== page 2 ====\nThe swarm started 2008-07-09 at 0824 UTC.\nNothing.\n"
                "Deflation began on September 8, 1977 (local time).")
        hits = fs.hit_lines(text)
        self.assertEqual([p for p, _ in hits], [1, 2, 2])
        self.assertIn("15:52", hits[0][1])

    def test_html_to_text(self):
        t = fs.html_to_text(b"<html><script>x=1</script><p>Onset 16:00 UTC</p><p>B&amp;E</p></html>")
        self.assertIn("Onset 16:00 UTC", t)
        self.assertIn("B&E", t)
        self.assertNotIn("x=1", t)

    def test_every_source_has_urls(self):
        for k, (cite, role, urls, force) in fs.SOURCES.items():
            self.assertTrue(cite and role and urls, k)
            for u in urls:
                self.assertTrue(u.startswith("https://"), u)

    def test_process_html_and_failure(self):
        html = b"<html><p>Continuous tremor shortly before 16:00 (UTC) on September 8, 1977</p></html>"
        spec = ("cite", "role", ["https://a.example/x", "https://b.example/y"], False)
        with tempfile.TemporaryDirectory(prefix="mv2-src-test-") as d:
            os.makedirs(os.path.join(d, "text"))
            os.makedirs(os.path.join(d, "hits"))
            with mock.patch.object(fs, "fetch", side_effect=[(403, b"", "u"), (200, html, "u")]), \
                    mock.patch.object(fs.time, "sleep"):
                rec = fs.process("k", spec, d)
            self.assertTrue(rec["ok"])
            self.assertEqual(rec["method"], "html")
            self.assertEqual(len(rec["tries"]), 2)
            with open(os.path.join(d, "hits", "k.txt"), encoding="utf-8") as f:
                self.assertIn("16:00", f.read())
            with mock.patch.object(fs, "fetch", return_value=("error: URLError", b"", "u")):
                rec2 = fs.process("k2", spec, d)
            self.assertFalse(rec2["ok"])


    def test_local_non_pdf_and_main_only_empty(self):
        with tempfile.TemporaryDirectory(prefix="mv2-src-test-") as d:
            loc = os.path.join(d, "loc")
            os.makedirs(loc)
            with open(os.path.join(loc, "x.pdf"), "wb") as f:
                f.write(b"<html>challenge</html>")
            out = os.path.join(d, "out")
            self.assertEqual(fs.main(["--out-dir", out, "--only", "--local-dir", loc]), 0)
            import json
            with open(os.path.join(out, "manifest.json"), encoding="utf-8") as f:
                man = json.load(f)
            self.assertEqual(len(man), 1)
            self.assertFalse(man[0]["ok"])
            self.assertEqual(man[0]["key"], "local-x")


if __name__ == "__main__":
    unittest.main()
