# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2, Munim, Inc.
"""Offline unit tests for etna_tides.py (no network). Temp files use TemporaryDirectory."""
import json
import math
import os
import tempfile
import unittest
from datetime import datetime, timezone

import numpy as np

import etna_tides as e
import kilauea_tides as kt

UTC = timezone.utc
HEADER = "episode,start_utc,precision,source,source_row,seviri_peak_utc,note\n"

try:
    import erfa  # noqa: F401
    HAVE_ERFA = True
except ImportError:  # pragma: no cover
    HAVE_ERFA = False


def write_csv(d, body, header=HEADER, name="on.csv"):
    p = os.path.join(d, name)
    with open(p, "w", encoding="utf-8", newline="") as f:
        f.write(header + body)
    return p


class TestHelpers(unittest.TestCase):
    def test_kt_version(self):
        self.assertEqual(kt.VERSION, e.KT_VERSION_REQUIRED)

    def test_frozen_hash(self):
        hx = "cd" * 32
        self.assertEqual(e.frozen_hash("SHA-256 of etna_onsets.csv: `%s`" % hx.upper()), hx)
        self.assertIsNone(e.frozen_hash("nothing"))

    def test_site_restored(self):
        before = (kt.SITE_LAT, kt.SITE_LON, kt.SITE_H, kt.TT_MINUS_UTC)
        with self.assertRaises(RuntimeError):
            with e.kt_site(*e.SITE):
                self.assertEqual(kt.SITE_LAT, 37.748)
                raise RuntimeError("x")
        self.assertEqual((kt.SITE_LAT, kt.SITE_LON, kt.SITE_H, kt.TT_MINUS_UTC), before)

    def test_source_and_period(self):
        self.assertEqual(e.source_kind("Calvari & Nunnari 2022 S1"), "primary")
        self.assertEqual(e.source_kind(" giuffrida2023"), "fallback")
        self.assertIsNone(e.source_kind("SEVIRI"))
        self.assertEqual(e.period_of(datetime(2013, 12, 31, tzinfo=UTC)), "2011-2013")
        self.assertEqual(e.period_of(datetime(2021, 2, 16, tzinfo=UTC)), "2020-2022")
        self.assertIsNone(e.period_of(datetime(2015, 5, 1, tzinfo=UTC)))

    def test_prereg_constants(self):
        self.assertEqual(e.SITE, (37.748, 14.997, 3300.0))
        self.assertEqual(e.GRID, (datetime(2009, 12, 1, tzinfo=UTC), datetime(2024, 1, 1, tzinfo=UTC)))
        self.assertEqual(len(kt.shift_days()), 724)
        self.assertEqual((e.EG0_MIN, e.EG0_MIN_FALLBACK_2020_22, e.ALPHA), (80, 50, 0.025))


class TestOnsets(unittest.TestCase):
    def test_read_rows(self):
        body = ("1,2011-01-12 21:30,minute,Calvari2022,row1,,\n"
                "2,2021-02-16T16:40Z,minute,Calvari2022,row2,2021-02-16 18:00,\n"
                "3,2021-03-04,day,Calvari2022,row3,,\n")
        with tempfile.TemporaryDirectory(prefix="mv2-etna-test-") as d:
            rows, probs = e.read_onsets(write_csv(d, body))
        self.assertEqual(probs, [])
        self.assertEqual(len(rows), 3)
        self.assertEqual(rows[0]["utc"], datetime(2011, 1, 12, 21, 30, tzinfo=UTC))
        self.assertEqual(rows[0]["period"], "2011-2013")
        self.assertEqual(rows[1]["seviri"], datetime(2021, 2, 16, 18, 0, tzinfo=UTC))
        self.assertEqual(rows[2]["utc"], datetime(2021, 3, 4, 12, 0, tzinfo=UTC))
        self.assertEqual(rows[2]["kind"], "primary")

    def test_optional_columns_absent(self):
        hdr = "episode,start_utc,precision,source,source_row\n"
        with tempfile.TemporaryDirectory(prefix="mv2-etna-test-") as d:
            rows, probs = e.read_onsets(write_csv(d, "1,2021-02-16 16:40,hour,Calvari,r\n", hdr))
        self.assertEqual(probs, [])
        self.assertIsNone(rows[0]["seviri"])

    def test_problems(self):
        body = ("1,2021-02-16 16:40,second,Calvari,r,,\n"      # bad precision
                "2,2021-02-16 16:40,minute,SEVIRI,r,,\n"       # unknown source
                "3,2021-02-16,minute,Calvari,r,,\n"            # minute without time
                "4,2010-06-01 10:00,minute,Calvari,r,,\n"      # outside grid margin
                "5,2021-13-01 10:00,minute,Calvari,r,,\n"      # bad date
                "6,2021-02-18 10:00,minute,Calvari,r,soon,\n")  # bad seviri
        with tempfile.TemporaryDirectory(prefix="mv2-etna-test-") as d:
            rows, probs = e.read_onsets(write_csv(d, body))
        self.assertEqual(rows, [])
        self.assertEqual(len(probs), 6)

    def test_missing_column(self):
        with tempfile.TemporaryDirectory(prefix="mv2-etna-test-") as d:
            rows, probs = e.read_onsets(write_csv(d, "1,2021-02-16 16:40\n",
                                                  "episode,start_utc\n"))
        self.assertEqual(rows, [])
        self.assertIn("missing columns", probs[0])

    def test_mixed_sources_refused(self):
        body = ("1,2021-02-16 16:40,minute,Calvari,r,,\n"
                "2,2021-02-18 10:00,minute,Giuffrida,r,,\n")
        with tempfile.TemporaryDirectory(prefix="mv2-etna-test-") as d:
            rows, probs = e.read_onsets(write_csv(d, body))
        self.assertEqual(len(rows), 2)
        self.assertTrue(any("mixed sources" in p for p in probs))

    def test_decluster_and_select(self):
        H = 3600.0
        self.assertEqual(list(e.decluster_mask([0, 5 * H, 20 * H, 40 * H], 12)),
                         [True, False, True, True])
        self.assertEqual(list(e.decluster_mask([0, 10 * H, 20 * H], 12)), [True, False, False])
        self.assertEqual(list(e.decluster_mask([0, 0.5 * H], 0.0)), [True, True])

        def row(hh, prec):
            return {"episode": "x", "precision": prec, "kind": "primary",
                    "utc": datetime(2021, 2, 20, hh, tzinfo=UTC), "period": "2020-2022",
                    "seviri": None}
        rows = [row(23, "minute"), row(0, "day"), row(6, "minute")]   # unsorted on purpose
        out, dropped = e.select(rows, ("minute", "hour"))
        self.assertEqual(dropped, 1)
        self.assertEqual([r["utc"].hour for r in out], [23])

    def test_eg0_threshold(self):
        def row(y, kind):
            dt = datetime(y, 6, 1, tzinfo=UTC)
            return {"kind": kind, "utc": dt, "period": e.period_of(dt)}
        self.assertEqual(e.eg0_threshold([row(2021, "primary")])[0], 80)
        self.assertEqual(e.eg0_threshold([row(2021, "fallback"), row(2022, "fallback")]),
                         (50, ["2020-2022 only"]))
        self.assertEqual(e.eg0_threshold([row(2012, "fallback"), row(2021, "fallback")])[0], 80)

    def test_seviri_check(self):
        def row(hh, sev_h):
            return {"episode": str(hh), "utc": datetime(2021, 2, 20, hh, tzinfo=UTC),
                    "seviri": None if sev_h is None else datetime(2021, 2, 20, sev_h, tzinfo=UTC)}
        out = e.seviri_check([row(2, 4), row(10, 8), row(12, None), row(14, 23)])
        self.assertEqual(out["n_with_seviri"], 3)
        self.assertEqual(out["n_inside_window"], 1)
        self.assertEqual(len(out["outside"]), 2)


def synthetic_tide(days=40, period_h=12.42, fort_d=14.77):
    t = np.arange(0.0, days * 86400.0, 600.0) + 1e9
    s = np.cos(2 * math.pi * (t - 1e9) / (period_h * 3600.0))
    c2 = np.cos(2 * math.pi * (t - 1e9) / (fort_d * 86400.0))
    ext = kt.find_extrema(t, s)
    return {"grid_t": t, "cos2E": c2, "ext": ext, "ext_moon": ext, "W": s, "uz": 0.3 * s}


class TestAnalyse(unittest.TestCase):
    def test_locked_onsets(self):
        tide = synthetic_tide()
        T = 12.42 * 3600.0
        on = 1e9 + 30 * T + np.arange(10) * 2 * T                # all at maxima
        res = e.analyse(tide, on, on, shifts=[-4, 4, 5])
        self.assertEqual(res["n_e1_finite"], 10)
        self.assertGreater(res["E1"]["R"], 0.99)
        self.assertLess(res["E1"]["p_schuster"], 1e-3)
        self.assertEqual(res["n_shifts"], 3)
        self.assertIn("E1_moon_only", res)
        self.assertIn("E2", res)
        self.assertEqual(sum(res["E1_phase_halves"].values()), 10)

    def test_empty_and_nan(self):
        tide = synthetic_tide()
        res = e.analyse(tide, [], [1e9 + 12 * 86400.0], shifts=[4])
        self.assertEqual(res["n_e1_finite"], 0)
        self.assertNotIn("E1", res)
        self.assertEqual(res["n_e2"], 1)
        res = e.analyse(tide, [1e9 - 5 * 86400.0, 1e9 + 10 * 86400.0], [], shifts=[4])
        self.assertEqual(res["n_e1_rows"], 2)
        self.assertEqual(res["n_e1_finite"], 1)
        self.assertNotIn("E2", res)

    def test_verdict(self):
        base = {"n_e1_finite": 90, "E1": {"p_shift": 0.01, "p_schuster": 0.01},
                "E2": {"C": 0.2, "p_shift": 0.5}}
        self.assertEqual(e.verdict(base, True, 80)[0], "tidal phase pacing")
        self.assertEqual(e.verdict(base, False, 80)[0], "untestable")
        self.assertEqual(e.verdict(dict(base, n_e1_finite=60), True, 80)[0], "untestable")
        self.assertEqual(e.verdict(dict(base, n_e1_finite=60), True, 50)[0], "tidal phase pacing")
        neg = dict(base, E1={"p_shift": 0.5, "p_schuster": 0.5}, E2={"C": -0.1, "p_shift": 0.001})
        self.assertEqual(e.verdict(neg, True, 80)[0], "no detectable tidal modulation")
        both = dict(base, E2={"C": 0.1, "p_shift": 0.02})
        self.assertEqual(e.verdict(both, True, 80)[0],
                         "tidal phase pacing and spring-tide preference")
        # Schuster p alone is not enough
        half = dict(base, E1={"p_shift": 0.2, "p_schuster": 0.001})
        self.assertEqual(e.verdict(half, True, 80)[0], "no detectable tidal modulation")

    def test_replication(self):
        with tempfile.TemporaryDirectory(prefix="mv2-etna-test-") as d:
            p = os.path.join(d, "kft_summary.json")
            with open(p, "w") as f:
                json.dump({"P1_pass": False, "P2_pass": True, "headline": "x"}, f)
            r = e.replication(True, True, p)
            r2 = e.replication(True, False, p)
        self.assertTrue(r["replicated_across_two_volcanoes"])
        self.assertTrue(r["via_E2_P2"])
        self.assertFalse(r["via_E1_P1"])
        self.assertFalse(r2["replicated_across_two_volcanoes"])
        self.assertFalse(e.replication(True, True, "")["kft_read"])


@unittest.skipUnless(HAVE_ERFA, "pyerfa not installed")
class TestModel2021(unittest.TestCase):
    def test_moon_geometry_2021(self):
        grid = (datetime(2021, 2, 1, tzinfo=UTC), datetime(2021, 3, 8, tzinfo=UTC))
        tide = e.build_tide(grid=grid)
        for name, (dt, sign) in e.EG1_REFS.items():
            c = float(np.interp(dt.timestamp(), tide["grid_t"], tide["cos2E"]))
            self.assertGreater(sign * c, 0.95, name)
        self.assertTrue(0.10 < tide["uz"].max() < 0.45)
        d = np.diff(tide["ext"][0]) / 3600.0
        self.assertTrue(4.0 < np.median(d) < 8.0, np.median(d))
        self.assertEqual(kt.SITE_LAT, 19.4069)      # restored after the build


if __name__ == "__main__":
    unittest.main()
