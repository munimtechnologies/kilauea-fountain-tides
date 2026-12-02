# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2, Munim, Inc.
"""Offline unit tests for hist_tides.py (no network). Temp files use TemporaryDirectory."""
import math
import os
import tempfile
import unittest
from datetime import datetime, timezone

import numpy as np

import hist_tides as h
import kilauea_tides as kt

UTC = timezone.utc
HEADER = "sequence,episode,start_hst,start_utc,precision,source,source_row,note\n"

try:
    import erfa  # noqa: F401
    HAVE_ERFA = True
except ImportError:  # pragma: no cover
    HAVE_ERFA = False


def write_csv(d, body, name="on.csv"):
    p = os.path.join(d, name)
    with open(p, "w", encoding="utf-8", newline="") as f:
        f.write(HEADER + body)
    return p


class TestHelpers(unittest.TestCase):
    def test_kt_version(self):
        self.assertEqual(kt.VERSION, h.KT_VERSION_REQUIRED)

    def test_delta_t(self):
        self.assertAlmostEqual(h.delta_t(1960.0), 33.15, places=6)
        self.assertTrue(32.68 < h.delta_t(1959.5) < 33.15)
        self.assertTrue(52.0 < h.delta_t(1984.5) < 55.0)

    def test_binom(self):
        self.assertAlmostEqual(h.binom_sf(5, 5), 1 / 32)
        self.assertAlmostEqual(h.binom_sf(0, 7), 1.0)
        self.assertAlmostEqual(h.binom_sf(1, 1), 0.5)
        # Dzurisin 1980: 34 of 52 -> about 0.017 one-sided
        self.assertTrue(0.01 < h.binom_sf(34, 52) < 0.03)

    def test_frozen_hash(self):
        hx = "ab" * 32
        self.assertEqual(h.frozen_hash("SHA-256 of hist_onsets.csv: `%s`" % hx.upper()), hx)
        self.assertIsNone(h.frozen_hash("no hash here"))

    def test_constants_restored(self):
        before = (kt.SITE_LAT, kt.SITE_LON, kt.SITE_H, kt.TT_MINUS_UTC)
        with self.assertRaises(RuntimeError):
            with h.kt_constants(lat=1.0, lon=2.0, h=3.0, tt_minus_utc=4.0):
                self.assertEqual(kt.SITE_LAT, 1.0)
                raise RuntimeError("x")
        self.assertEqual((kt.SITE_LAT, kt.SITE_LON, kt.SITE_H, kt.TT_MINUS_UTC), before)


class TestOnsets(unittest.TestCase):
    def test_read_rows(self):
        body = ("S1,1,1959-11-14 20:08,1959-11-15 06:08,minute,PP 537-E,row,\n"
                "S2,3,1969-06-14 14:00,,hour,PP 1056,about 2 p.m.,\n"
                "S3,25,1984-09-19,,day,PP 1676,row,\n")
        with tempfile.TemporaryDirectory(prefix="mv2-hist-test-") as d:
            rows, probs = h.read_onsets(write_csv(d, body))
        self.assertEqual(probs, [])
        self.assertEqual(len(rows), 3)
        self.assertEqual(rows[0]["utc"], datetime(1959, 11, 15, 6, 8, tzinfo=UTC))
        self.assertEqual(rows[1]["utc"], datetime(1969, 6, 15, 0, 0, tzinfo=UTC))
        self.assertEqual(rows[2]["utc"], datetime(1984, 9, 19, 22, 0, tzinfo=UTC))  # 12:00 HST
        self.assertEqual(rows[2]["ep_int"], 25)

    def test_problems(self):
        body = ("S1,1,1959-11-14 20:08,1959-11-15 07:08,minute,s,r,\n"   # utc mismatch
                "S4,1,1959-11-14 20:08,,minute,s,r,\n"                   # bad sequence
                "S1,2,1959-11-14,,minute,s,r,\n"                         # minute without time
                "S1,3,1975-01-01 10:00,,minute,s,r,\n"                   # outside grid
                "S2,4,1969-13-01 10:00,,minute,s,r,\n")                  # bad date
        with tempfile.TemporaryDirectory(prefix="mv2-hist-test-") as d:
            rows, probs = h.read_onsets(write_csv(d, body))
        self.assertEqual(rows, [])
        self.assertEqual(len(probs), 5)

    def test_last_mauna_ulu_day_inside_margin(self):
        body = "S2,12,1969-12-30 23:00,,minute,s,r,\n"
        with tempfile.TemporaryDirectory(prefix="mv2-hist-test-") as d:
            rows, probs = h.read_onsets(write_csv(d, body))
        self.assertEqual(probs, [])
        self.assertEqual(len(rows), 1)

    def test_decluster_literal(self):
        H = 3600.0
        self.assertEqual(list(h.decluster_mask([0, 5 * H, 20 * H, 40 * H], 12)),
                         [True, False, True, True])
        self.assertEqual(list(h.decluster_mask([0, 10 * H, 20 * H], 12)), [True, False, False])
        self.assertEqual(list(h.decluster_mask([0.0], 12)), [True])

    def test_select_declusters_before_precision(self):
        def row(hh, prec):
            return {"seq": "S1", "episode": "x", "ep_int": None, "precision": prec,
                    "utc": datetime(1959, 11, 20, hh, tzinfo=UTC), "height": None}
        rows = [row(0, "day"), row(6, "minute"), row(23, "minute")]
        out, dropped = h.select(rows, "S1", 12.0, ("minute", "hour"))
        self.assertEqual(dropped, 1)
        self.assertEqual([r["utc"].hour for r in out], [23])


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
        grp = {"tide": tide, "t_h1": on, "t_h2": on}
        res = h.analyse([grp], shifts=[-4, 4, 5])
        self.assertEqual(res["n_h1_finite"], 10)
        self.assertGreater(res["H1"]["R"], 0.99)
        self.assertLess(res["H1"]["p_schuster"], 1e-3)
        self.assertEqual(res["n_shifts"], 3)
        self.assertIn("binomial_p_one_sided", res["dzurisin_count"])

    def test_pooled_and_nan(self):
        tide = synthetic_tide()
        a = {"tide": tide, "t_h1": np.array([1e9 + 10 * 86400.0]), "t_h2": np.array([])}
        b = {"tide": tide, "t_h1": np.array([1e9 - 5 * 86400.0]),   # before grid -> NaN
             "t_h2": np.array([1e9 + 12 * 86400.0])}
        res = h.analyse([a, b], shifts=[4])
        self.assertEqual(res["n_h1_rows"], 2)
        self.assertEqual(res["n_h1_finite"], 1)
        self.assertEqual(res["n_h2"], 1)

    def test_verdict(self):
        base = {"n_h1_finite": 60, "H1": {"p_shift": 0.01, "p_schuster": 0.01},
                "H2": {"C": 0.2, "p_shift": 0.5}}
        self.assertEqual(h.verdict(base, True)[0], "tidal phase pacing")
        self.assertEqual(h.verdict(base, False)[0], "untestable")
        self.assertEqual(h.verdict(dict(base, n_h1_finite=40), True)[0],
                         "untestable at the pre-registered sample")
        self.assertEqual(h.verdict(dict(base, n_h1_finite=20), True)[0], "untestable")
        neg = dict(base, H1={"p_shift": 0.5, "p_schuster": 0.5}, H2={"C": -0.1, "p_shift": 0.001})
        self.assertEqual(h.verdict(neg, True)[0], "no detectable tidal modulation")

    def test_replication(self):
        import json
        with tempfile.TemporaryDirectory(prefix="mv2-hist-test-") as d:
            p = os.path.join(d, "kft_summary.json")
            with open(p, "w") as f:
                json.dump({"P1_pass": False, "P2_pass": True}, f)
            r = h.replication(True, True, [p, ""])
        self.assertEqual((r["H1"], r["H2"]), (False, True))


@unittest.skipUnless(HAVE_ERFA, "pyerfa not installed")
class TestModel1959(unittest.TestCase):
    def test_moon_geometry_1959(self):
        grid = (datetime(1959, 11, 1, tzinfo=UTC), datetime(1959, 12, 20, tzinfo=UTC))
        sq = h.SEQUENCES["S1"]
        tide = h.build_tide(grid=grid, site=(sq["lat"], sq["lon"], sq["h"]))
        for name, (dt, sign) in h.HG1_1959.items():
            c = float(np.interp(dt.timestamp(), tide["grid_t"], tide["cos2E"]))
            self.assertGreater(sign * c, 0.95, name)
        self.assertTrue(0.10 < tide["uz"].max() < 0.45)
        d = np.diff(tide["ext"][0]) / 3600.0
        self.assertTrue(4.0 < np.median(d) < 8.0, np.median(d))


if __name__ == "__main__":
    unittest.main()
