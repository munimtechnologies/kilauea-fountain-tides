# Copyright 2026 MV2, Munim, Inc.
# SPDX-License-Identifier: Apache-2.0
"""Unit tests for iceland_tides.py. Synthetic inputs only: no Iceland onset is read or phased here."""
import os
import tempfile
import unittest
from datetime import datetime, timezone

import numpy as np

import iceland_tides as it
import kilauea_tides as kt

UTC = timezone.utc
HEADER = ",".join(it.CSV_HEADER) + "\n"


def _csv(text):
    d = tempfile.TemporaryDirectory(prefix="mv2-iceland-test-")
    p = os.path.join(d.name, "onsets.csv")
    with open(p, "w", encoding="utf-8", newline="") as f:
        f.write(text)
    return d, p


class TestParsing(unittest.TestCase):
    def test_parse_utc(self):
        self.assertEqual(it.parse_utc("2024-01-14T03:00Z"), datetime(2024, 1, 14, 3, 0, tzinfo=UTC))
        self.assertIsNone(it.parse_utc("2024-01-14 03:00"))
        self.assertIsNone(it.parse_utc("2024-02-30T03:00Z"))

    def test_frozen_hash(self):
        h = "a" * 64
        self.assertEqual(it.frozen_hash("SHA-256 of the file: %s\nother %s" % (h, "b" * 64)), h)
        self.assertIsNone(it.frozen_hash("no hash here"))

    def test_read_onsets_ok_and_prospective(self):
        d, p = _csv(HEADER + "D1,dike,2023-11-10T15:00Z,hour,synthetic,\n"
                    "E1,eruption,2023-12-18T22:17Z,minute,synthetic,\n"
                    "D9,dike,2027-01-20T12:00Z,day,synthetic,\n")
        with d:
            rows, probs = it.read_onsets(p)
        self.assertEqual(probs, [])
        self.assertEqual(len(rows), 3)
        self.assertEqual([r["prospective"] for r in rows], [False, False, True])

    def test_read_onsets_problems(self):
        d, p = _csv(HEADER + "D1,dike,2023-11-10T15:00Z,hour,,\n"        # no source
                    "D2,sill,2024-01-14T03:00Z,minute,s,\n"              # bad kind
                    "D3,dike,2024-02-08T05:30Z,day,s,\n"                 # day precision not 12:00
                    "D4,dike,2023-11-05T00:00Z,minute,s,\n"              # before the first event
                    "D5,dike,2024-03-16T19:xxZ,minute,s,\n")             # bad time
        with d:
            rows, probs = it.read_onsets(p)
        self.assertEqual(len(probs), 5)

    def test_bad_header(self):
        d, p = _csv("id,time\nD1,2024-01-01T00:00Z\n")
        with d:
            rows, probs = it.read_onsets(p)
        self.assertEqual(rows, [])
        self.assertEqual(len(probs), 1)


class TestSelect(unittest.TestCase):
    def _row(self, eid, kind, t, prec="minute", prosp=False):
        return {"event_id": eid, "kind": kind, "utc": t, "precision": prec, "source": "s", "note": "",
                "prospective": prosp}

    def test_decluster_and_precision(self):
        rows = [self._row("a", "dike", datetime(2024, 1, 1, 0, 0, tzinfo=UTC)),
                self._row("b", "dike", datetime(2024, 1, 1, 6, 0, tzinfo=UTC)),       # < 12 h: dropped
                self._row("c", "dike", datetime(2024, 1, 5, 12, 0, tzinfo=UTC), "day"),
                self._row("e", "eruption", datetime(2024, 1, 1, 2, 0, tzinfo=UTC)),   # other kind: ignored
                self._row("p", "dike", datetime(2027, 1, 1, 0, 0, tzinfo=UTC), prosp=True)]
        sel, dropped = it.select(rows, "dike", ("minute", "hour"), False)
        self.assertEqual([r["event_id"] for r in sel], ["a"])
        self.assertEqual(dropped, 1)
        sel2, _ = it.select(rows, "dike", it.PRECISIONS, False)
        self.assertEqual([r["event_id"] for r in sel2], ["a", "c"])
        sel3, _ = it.select(rows, "dike", it.PRECISIONS, True)
        self.assertEqual([r["event_id"] for r in sel3], ["p"])


class TestTide(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.grid = (datetime(2023, 12, 1, tzinfo=UTC), datetime(2024, 5, 1, tzinfo=UTC))
        cls.saved = (kt.SITE_LAT, kt.SITE_LON, kt.SITE_H)
        cls.tide = it.build_tide(grid=cls.grid)
        # Shifts of 4-11 days only: none is near a multiple of the 14.77-day spring-neap cycle, so the
        # synthetic spring and neap lists below are the unique extremes of their own shift nulls.
        cls.shifts = [k for k in range(-11, 12) if abs(k) >= kt.SHIFT_MIN_D]

    def test_site_restored(self):
        self.assertEqual((kt.SITE_LAT, kt.SITE_LON, kt.SITE_H), self.saved)

    def test_ig1_reference_moments(self):
        chk = it.ig1(self.tide)
        self.assertTrue(chk["refs_ok"], chk)
        self.assertGreater(chk["uz_max_m"], 0.0)
        self.assertLess(chk["uz_min_m"], 0.0)
        lo, med, hi = chk["half_cycle_hours_min_median_max"]
        self.assertTrue(3.0 < med < 14.0, chk)

    def test_locked_onsets_detected(self):
        t = it.tidal_maxima_onsets(self.tide, datetime(2024, 1, 10, tzinfo=UTC), 12)
        res = it.analyse(self.tide, t, t, shifts=self.shifts)
        self.assertGreater(res["E1"]["R"], 0.9)
        self.assertLess(res["E1"]["p_schuster"], 1e-3)
        # Whole-day shifts move every locked onset by nearly the same tidal phase, so the shift null
        # is reported, not asserted, here (its power against a pure lock is a stated limit).
        self.assertTrue(0.0 < res["E1"]["p_shift"] <= 1.0)

    def test_fortnightly_two_sided(self):
        # Onsets at new and full moons (spring) and at quarters (neap), Jan-Feb 2024.
        spring = [datetime(2024, 1, 11, 11, 57, tzinfo=UTC), datetime(2024, 1, 25, 17, 54, tzinfo=UTC),
                  datetime(2024, 2, 9, 22, 59, tzinfo=UTC), datetime(2024, 2, 24, 12, 30, tzinfo=UTC)]
        neap = [datetime(2024, 1, 18, 3, 52, tzinfo=UTC), datetime(2024, 2, 2, 23, 18, tzinfo=UTC),
                datetime(2024, 2, 16, 15, 1, tzinfo=UTC), datetime(2024, 3, 3, 15, 23, tzinfo=UTC)]
        ps = it.fortnightly_two_sided(self.tide, [d.timestamp() for d in spring], self.shifts)
        pn = it.fortnightly_two_sided(self.tide, [d.timestamp() for d in neap], self.shifts)
        self.assertGreater(ps["C"], 0.9)
        self.assertEqual(ps["direction"], "spring")
        self.assertLess(pn["C"], -0.9)
        self.assertEqual(pn["direction"], "neap")
        self.assertLessEqual(ps["p_two"], 2.0 * 2.0 / (1 + len(self.shifts)) + 1e-12)
        self.assertLessEqual(pn["p_two"], 2.0 * 2.0 / (1 + len(self.shifts)) + 1e-12)
        self.assertEqual(it.fortnightly_two_sided(self.tide, [], self.shifts), {"n": 0})

    def test_verdict_labels(self):
        res = {"n_e1_finite": 3, "E1": {"p_shift": 0.001, "p_schuster": 0.001}, "P2": {"n": 3, "p_two": 0.5}}
        self.assertTrue(it.verdict(res, True)["label"].startswith("UNDERPOWERED"))
        res["n_e1_finite"] = 10
        self.assertEqual(it.verdict(res, True)["label"], "POSITIVE: P1")
        self.assertTrue(it.verdict(res, False)["label"].startswith("TIDE MODEL CHECK FAILED"))
        res["E1"]["p_schuster"] = 0.2
        self.assertEqual(it.verdict(res, True)["label"], "NULL")

    def test_empty_period(self):
        res = it.analyse(self.tide, [], [], shifts=self.shifts)
        self.assertEqual(res["n_e1_finite"], 0)
        self.assertEqual(it.verdict(res, True)["label"], "UNDERPOWERED (n < 8): report only")

    def test_phase_table_refuses_past(self):
        with self.assertRaises(ValueError):
            it.phase_table(self.tide, datetime(2024, 1, 1, tzinfo=UTC), datetime(2024, 2, 1, tzinfo=UTC), "x.csv")


if __name__ == "__main__":
    unittest.main()
