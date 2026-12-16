# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2, Munim, Inc. (mv2@munimtech.com)
"""Unit tests for rain_test.py (standard library only, no network)."""
import datetime as dt
import json
import math
import os
import random
import shutil
import tempfile
import unittest

import rain_test as R


def synth_series(a, b, fn):
    days = R.days_between(a, b)
    return {"latitude": 19.4376, "longitude": -155.2679, "elevation": 1103.0,
            "daily": {"time": [d.isoformat() for d in days], "precipitation_sum": [fn(d) for d in days]}}


_RNG = random.Random(4242)
_BASE = {d: round(_RNG.uniform(0.0, 11.0), 1) for d in R.days_between(R.FETCH_START, R.STUDY_END)}


def base_rain(d):
    if R.KONA_DAYS[0] <= d <= R.KONA_DAYS[1]:
        return 60.0
    return _BASE[d]


def clim_rain(d):
    return 6.0 if d.month in (11, 12, 1, 2, 3) else 2.0


class T(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="mv2-rain-test-")
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)

    def episodes(self, rows):
        p = os.path.join(self.tmp, "ep.csv")
        with open(p, "w") as fh:
            fh.write("episode,start_hst\n")
            for e, s in rows:
                fh.write("%d,%s\n" % (e, s))
        return p

    def test_read_adds_ep58_and_sorts(self):
        p = self.episodes([(2, "2025-01-02 08:00"), (1, "2024-12-23 02:20")])
        eps = R.read_episodes(p)
        self.assertEqual([e for e, _ in eps], [1, 2, 58])
        self.assertEqual(eps[-1][1], dt.datetime(2026, 12, 13, 22, 25))

    def test_antecedent_excludes_day(self):
        rain = {dt.date(2025, 1, d): float(d) for d in range(1, 11)}
        self.assertEqual(R.antecedent(rain, dt.date(2025, 1, 10), 3), 9.0 + 8.0 + 7.0)
        self.assertIsNone(R.antecedent(rain, dt.date(2025, 1, 2), 3))

    def test_study_window_length(self):
        self.assertEqual(len(R.days_between(R.STUDY_START, R.STUDY_END)), 721)

    def test_shift_test_exact(self):
        vals = [0.0] * 10
        vals[3] = 5.0
        obs, ph, pl, null = R.shift_test(vals, [3], R.mean_log)
        self.assertEqual(obs, 5.0)
        self.assertAlmostEqual(ph, 0.1)
        self.assertAlmostEqual(pl, 1.0)
        self.assertEqual(len(null), 10)

    def test_wet_months(self):
        clim = {d: clim_rain(d) for d in R.days_between(dt.date(1991, 1, 1), dt.date(1992, 12, 31))}
        wet, monthly = R.wet_months(clim)
        self.assertEqual([i + 1 for i in range(12) if wet[i]], [1, 2, 3, 11, 12])
        self.assertAlmostEqual(monthly[0], 6.0 * 31)

    def test_planted_signal_detected_and_null_not(self):
        js = synth_series(R.FETCH_START, R.STUDY_END, base_rain)
        rain = R.series(js)
        clim = R.series(synth_series(dt.date(1991, 1, 1), dt.date(1992, 12, 31), clim_rain))
        days = R.days_between(R.STUDY_START, R.STUDY_END)
        p30 = [(R.antecedent(rain, d, 30), d) for d in days]
        top = sorted(p30, reverse=True)[:40:2]
        onsets = [(i + 1, dt.datetime.combine(d, dt.time(12, 0))) for i, (_, d) in enumerate(sorted(top, key=lambda x: x[1]))]
        res, rows, _, _ = R.analyse(rain, clim, onsets, do_power=False)
        self.assertLess(res["primary"]["p"], 0.05)
        self.assertEqual(res["primary"]["label"], "RAIN-TIMING")
        self.assertEqual(len(rows), len(onsets))
        low = sorted(p30)[:40:2]
        onsets2 = [(i + 1, dt.datetime.combine(d, dt.time(12, 0))) for i, (_, d) in enumerate(sorted(low, key=lambda x: x[1]))]
        res2, _, _, _ = R.analyse(rain, clim, onsets2, do_power=False)
        self.assertGreater(res2["primary"]["p"], 0.5)
        self.assertLess(res2["windows"]["30"]["p_drier"], 0.05)

    def test_wet_season_rr(self):
        js = synth_series(R.FETCH_START, R.STUDY_END, base_rain)
        rain = R.series(js)
        clim = R.series(synth_series(dt.date(1991, 1, 1), dt.date(1992, 12, 31), clim_rain))
        onsets = [(1, dt.datetime(2025, 1, 10, 3, 0)), (2, dt.datetime(2025, 2, 10, 3, 0)),
                  (3, dt.datetime(2025, 7, 10, 3, 0)), (4, dt.datetime(2026, 1, 10, 3, 0))]
        res, _, _, _ = R.analyse(rain, clim, onsets, do_power=False)
        ws = res["wet_season"]
        self.assertEqual(ws["onsets_in_wet_months"], 3)
        self.assertEqual(ws["wet_days"] + ws["dry_days"], 721)
        expect = (3 / float(ws["wet_days"])) / (1 / float(ws["dry_days"]))
        self.assertAlmostEqual(ws["RR_wet_vs_dry"], expect)

    def test_gates(self):
        js = synth_series(R.FETCH_START, R.STUDY_END, base_rain)
        self.assertEqual(R.gates(R.series(js), js), [])
        js2 = synth_series(R.FETCH_START, R.STUDY_END, lambda d: None if d == dt.date(2025, 5, 5) else 1.0)
        f = R.gates(R.series(js2), js2)
        self.assertTrue(any("missing" in x for x in f))
        self.assertTrue(any("Kona" in x for x in f))

    def test_power_runs(self):
        logv = [math.log1p(float(i % 17)) for i in range(200)]
        pw = R.power(logv, list(range(0, 200, 10)), 0.9, 5, 1, 7)
        self.assertTrue(0.0 <= pw <= 1.0)

    def test_main_local(self):
        js = synth_series(R.FETCH_START, R.STUDY_END, base_rain)
        cj = synth_series(dt.date(1991, 1, 1), dt.date(2020, 12, 31), clim_rain)
        pj = os.path.join(self.tmp, "r.json")
        pc = os.path.join(self.tmp, "c.json")
        json.dump(js, open(pj, "w"))
        json.dump(cj, open(pc, "w"))
        ep = self.episodes([(1, "2024-12-23 02:20"), (2, "2025-03-04 07:30"), (3, "2025-09-02 06:35")])
        out = os.path.join(self.tmp, "out")
        rc = R.main(["--episodes", ep, "--out-dir", out, "--rain-json", pj, "--clim-json", pc, "--skip-power"])
        self.assertEqual(rc, 0)
        s = json.load(open(os.path.join(out, "rain_summary.json")))
        self.assertEqual(s["n_onsets"], 4)
        self.assertIn(s["primary"]["label"], ("NULL", "RAIN-TIMING"))
        self.assertTrue(os.path.exists(os.path.join(out, "onsets_rain.csv")))


if __name__ == "__main__":
    unittest.main()
