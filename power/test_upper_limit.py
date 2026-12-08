# Copyright 2026 MV2, Munim, Inc. (mv2@munimtech.com)
# SPDX-License-Identifier: Apache-2.0
"""Unit tests for upper_limit.py (no data, no network)."""
import json
import math
import os
import tempfile
import unittest

import numpy as np

import upper_limit as ul


class TestSampling(unittest.TestCase):
    def test_uniform_when_a_is_zero(self):
        ph = ul.sample_phases(0.0, 200000, np.random.default_rng(1))
        self.assertGreaterEqual(float(ph.min()), 0.0)
        self.assertLessEqual(float(ph.max()), 2.0 * math.pi)
        self.assertLess(abs(float(np.cos(ph).mean())), 0.01)
        self.assertLess(abs(float(np.sin(ph).mean())), 0.01)

    def test_mean_cosine_is_half_a(self):
        for a in (0.3, 0.6, 1.0):
            ph = ul.sample_phases(a, 200000, np.random.default_rng(2))
            self.assertAlmostEqual(float(np.cos(ph).mean()), a / 2.0, delta=0.01)
            self.assertLess(abs(float(np.sin(ph).mean())), 0.01)

    def test_shapes_and_resultant(self):
        ph = ul.sample_phases(0.5, (7, 11), np.random.default_rng(3))
        self.assertEqual(ph.shape, (7, 11))
        self.assertEqual(ul.resultant_rows(ph).shape, (7,))
        self.assertAlmostEqual(ul.resultant_deg([0.0, 0.0, float("nan")]), 1.0, places=12)
        self.assertAlmostEqual(ul.resultant_deg([0.0, 180.0]), 0.0, places=12)
        self.assertEqual(ul.r_samples(0.2, 5, 4500, np.random.default_rng(4)).shape, (4500,))


class TestLimits(unittest.TestCase):
    def test_grid_and_threshold(self):
        g = ul.a_grid()
        self.assertEqual(len(g), 101)
        self.assertEqual(g[0], 0.0)
        self.assertEqual(g[-1], 1.0)
        self.assertAlmostEqual(ul.schuster_threshold(60), math.sqrt(math.log(40.0) / 60.0), places=12)
        self.assertAlmostEqual(ul.schuster_threshold(60), 0.248, places=3)

    def test_limits_sixty_onsets(self):
        res = ul.limits(60, 0.12, n_sim=4000, seed=5)
        self.assertEqual(len(res["curve"]), 101)
        # size of the Schuster rule on uniform phases is close to 0.025
        self.assertGreater(res["size_schuster_rule_at_a0"], 0.012)
        self.assertLess(res["size_schuster_rule_at_a0"], 0.04)
        # at a = 0 the share of lists no more clustered than R_obs is 1 - exp(-n R^2)
        self.assertAlmostEqual(res["curve"][0]["share_R_le_obs"], 1.0 - math.exp(-60 * 0.12 ** 2),
                               delta=0.03)
        self.assertGreater(res["a95_upper_limit"], 0.35)
        self.assertLess(res["a95_upper_limit"], 0.65)
        self.assertGreater(res["a50_schuster_rule"], 0.35)
        self.assertLess(res["a50_schuster_rule"], 0.6)
        self.assertGreater(res["a80_schuster_rule"], res["a50_schuster_rule"])

    def test_weaker_clustering_gives_tighter_limit(self):
        lo = ul.limits(60, 0.05, n_sim=3000, seed=6)["a95_upper_limit"]
        hi = ul.limits(60, 0.20, n_sim=3000, seed=6)["a95_upper_limit"]
        self.assertLess(lo, hi)

    def test_first_a_none(self):
        self.assertIsNone(ul.first_a([{"a": 0.0, "x": 1.0}], "x", lambda v: v < 0.5))
        self.assertEqual(ul.fmt(None), "none(>1)")


class TestFiles(unittest.TestCase):
    def test_read_phases(self):
        with tempfile.TemporaryDirectory(prefix="mv2-upper-limit-test-") as d:
            pe = os.path.join(d, "etna_onset_phases.csv")
            with open(pe, "w", encoding="utf-8", newline="") as f:
                f.write("episode,onset_utc,precision,period,in_E1,phase_deg,phase_moon_deg,cos2E\n"
                        "1,2021-02-16T16:40Z,minute,2020-2022,1,350.0,355.0,0.6\n"
                        "2,2021-02-17T10:00Z,minute,2020-2022,1,10.0,12.0,0.5\n"
                        "3,2021-02-18T12:00Z,day,2020-2022,0,,,0.4\n")
            np.testing.assert_allclose(ul.read_phases("etna", pe), [350.0, 10.0])
            pk = os.path.join(d, "kft_onsets.csv")
            with open(pk, "w", encoding="utf-8", newline="") as f:
                f.write("episode,onset_utc,set,phase_deg,phase_moon_deg,cos2E,range_percentile\n"
                        "1,2024-12-23T12:20Z,retrospective,217.0,227.8,-0.9759,0.8\n"
                        "58,2026-12-08T00:00Z,prospective,,,,\n")
            np.testing.assert_allclose(ul.read_phases("kilauea", pk), [217.0])
            ph = os.path.join(d, "hist_onset_phases.csv")
            with open(ph, "w", encoding="utf-8", newline="") as f:
                f.write("sequence,episode,onset_utc,precision,in_H1,phase_deg,phase_moon_deg,cos2E\n"
                        "S1,1,1959-11-14T18:00Z,hour,1,100.0,90.0,0.1\n"
                        "S3,5,1983-07-01T00:00Z,day,0,,,0.3\n")
            np.testing.assert_allclose(ul.read_phases("historical", ph), [100.0])

    def test_main_missing_files(self):
        with tempfile.TemporaryDirectory(prefix="mv2-upper-limit-test-") as d:
            nope = os.path.join(d, "nope.csv")
            out = os.path.join(d, "out")
            rc = ul.main(["--out-dir", out, "--kilauea", nope, "--etna", nope, "--historical", nope])
            self.assertEqual(rc, 0)
            with open(os.path.join(out, "upper_limit_summary.json"), encoding="utf-8") as f:
                s = json.load(f)
            self.assertTrue(s["report_only"])
            self.assertNotIn("pooled_report_only", s)

    def test_main_small_run(self):
        with tempfile.TemporaryDirectory(prefix="mv2-upper-limit-test-") as d:
            pe = os.path.join(d, "etna_onset_phases.csv")
            rng = np.random.default_rng(7)
            with open(pe, "w", encoding="utf-8", newline="") as f:
                f.write("episode,onset_utc,precision,period,in_E1,phase_deg,phase_moon_deg,cos2E\n")
                for i, p in enumerate(rng.uniform(0.0, 360.0, 30)):
                    f.write("%d,2021-02-16T16:40Z,minute,2020-2022,1,%.1f,0.0,0.0\n" % (i + 1, p))
            pk = os.path.join(d, "kft_onsets.csv")
            with open(pk, "w", encoding="utf-8", newline="") as f:
                f.write("episode,onset_utc,set,phase_deg,phase_moon_deg,cos2E,range_percentile\n")
                for i, p in enumerate(rng.uniform(0.0, 360.0, 30)):
                    f.write("%d,2024-12-23T12:20Z,retrospective,%.1f,0.0,0.0,0.0\n" % (i + 1, p))
            out = os.path.join(d, "out")
            rc = ul.main(["--out-dir", out, "--sims", "300", "--kilauea", pk, "--etna", pe,
                          "--historical", os.path.join(d, "nope.csv")])
            self.assertEqual(rc, 0)
            with open(os.path.join(out, "upper_limit_summary.json"), encoding="utf-8") as f:
                s = json.load(f)
            self.assertEqual(s["arms"]["etna"]["n"], 30)
            self.assertEqual(s["arms"]["kilauea"]["n"], 30)
            self.assertEqual(s["pooled_report_only"]["n"], 60)
            self.assertIn("missing_file", s["arms"]["historical"])


if __name__ == "__main__":
    unittest.main()
