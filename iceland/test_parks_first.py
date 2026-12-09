# Copyright 2026 MV2, Munim, Inc. (mv2@munimtech.com)
# SPDX-License-Identifier: Apache-2.0
"""Unit tests for parks_first.py. No network, no tide: only the substitution and bookkeeping."""
import os
import tempfile
import unittest

import iceland_tides as ic
import parks_first as pf

# The frozen list's dike rows (iceland/iceland_onsets.csv, 2026-12-08), sources shortened.
CSV = """event_id,kind,onset_utc,precision,source,note
D01,dike,2023-11-10T15:00Z,hour,IMO,
D02,dike,2023-12-18T21:00Z,hour,IMO,
D03,dike,2024-01-14T03:00Z,hour,IMO,
D04,dike,2024-02-08T05:30Z,minute,IMO,
D05,dike,2024-03-02T16:00Z,hour,IMO,
D06,dike,2024-03-16T19:29Z,minute,Parks,
D07,dike,2024-05-29T10:42Z,minute,Parks,
D08,dike,2024-08-22T20:48Z,minute,IMO,
D09,dike,2024-11-20T22:30Z,hour,IMO,
D10,dike,2025-04-01T06:30Z,hour,IMO,
D11,dike,2025-07-16T12:00Z,day,none,
E01,eruption,2023-12-18T22:17Z,minute,IMO,
"""
# Parks minus list, minutes, as stated in findings/2026-12-08-iceland-list-built.md section 3.
EXPECTED_MIN = {"D01": 115, "D02": -13, "D03": -5, "D04": -23, "D05": -83, "D06": 0, "D07": 0,
                "D08": 0, "D09": -10}


class ParksFirstTests(unittest.TestCase):
    def rows(self):
        with tempfile.TemporaryDirectory(prefix="mv2-parks-first-test-") as d:
            p = os.path.join(d, "iceland_onsets.csv")
            with open(p, "w", encoding="utf-8", newline="") as f:
                f.write(CSV)
            rows, problems = ic.read_onsets(p)
        self.assertEqual(problems, [])
        return rows

    def test_parks_table_parses(self):
        self.assertEqual(sorted(pf.PARKS), ["D%02d" % i for i in range(1, 10)])
        for v in pf.PARKS.values():
            self.assertIsNotNone(ic.parse_utc(v))

    def test_substitute_changes_only_d01_d09(self):
        rows = self.rows()
        new, changed = pf.substitute(rows)
        self.assertEqual(len(new), len(rows))
        self.assertEqual(dict((e, round(m)) for e, m in changed), EXPECTED_MIN)
        by_id = {(r["event_id"], r["kind"]): r for r in new}
        for e in pf.PARKS:
            self.assertEqual(by_id[(e, "dike")]["precision"], "minute")
            self.assertEqual(ic.iso(by_id[(e, "dike")]["utc"]), pf.PARKS[e])
            self.assertFalse(by_id[(e, "dike")]["prospective"])
        for e, prec in (("D10", "hour"), ("D11", "day")):
            self.assertEqual(by_id[(e, "dike")]["precision"], prec)
            self.assertEqual(by_id[(e, "dike")]["utc"], {r["event_id"]: r for r in rows if r["kind"] == "dike"}[e]["utc"])
        self.assertEqual(ic.iso(by_id[("E01", "eruption")]["utc"]), "2023-12-18T22:17Z")
        # the originals are untouched
        self.assertEqual(ic.iso({r["event_id"]: r for r in rows}["D01"]["utc"]), "2023-11-10T15:00Z")

    def test_selection_counts_after_substitution(self):
        new, _ = pf.substitute(self.rows())
        p1, dropped = ic.select(new, "dike", ("minute", "hour"), False)
        p2, _ = ic.select(new, "dike", ic.PRECISIONS, False)
        self.assertEqual([r["event_id"] for r in p1], ["D%02d" % i for i in range(1, 11)])
        self.assertEqual(len(p2), 11)
        self.assertEqual(dropped, 0)

    def test_circ_diff(self):
        self.assertAlmostEqual(pf.circ_diff(350.0, 10.0), 20.0)
        self.assertAlmostEqual(pf.circ_diff(10.0, 350.0), 20.0)
        self.assertAlmostEqual(pf.circ_diff(90.0, 90.0), 0.0)


if __name__ == "__main__":
    unittest.main()
