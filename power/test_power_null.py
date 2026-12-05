# Copyright 2026 MV2, Munim, Inc. (mv2@munimtech.com)
# SPDX-License-Identifier: Apache-2.0
"""Unit tests for power_null.py on a synthetic pure-semidiurnal tide (no data, no network)."""
import os
import tempfile
import unittest
from datetime import datetime, timezone

import numpy as np

import power_null as pn

UTC = timezone.utc
P = 12.4206012 * 3600.0          # lunar semidiurnal period (s)
T0 = datetime(2023, 1, 1, tzinfo=UTC).timestamp()


def synthetic_tide(t0=T0, years=5.0, period=P, offset=0.0):
    """Alternating maxima/minima of a pure sinusoid: phase(t) = 360 (t - t0 - offset) / P mod 360."""
    k = np.arange(int(years * 365.25 * 86400.0 / period))
    tmax = t0 + offset + k * period
    te = np.empty(2 * len(k))
    ty = np.empty(2 * len(k), dtype=int)
    te[0::2], ty[0::2] = tmax, 1
    te[1::2], ty[1::2] = tmax + period / 2.0, -1
    return {"ext": (te, ty, np.zeros(len(te)))}


def locked(tide, n=12, every_days=30.0, start_days=500.0, offsets_min=None):
    te, ty = tide["ext"][0], tide["ext"][1]
    tmax = te[ty == 1]
    out = []
    for i in range(n):
        j = int(np.searchsorted(tmax, T0 + (start_days + i * every_days) * 86400.0))
        out.append(tmax[j])
    out = np.array(out)
    if offsets_min is not None:
        out = out + np.asarray(offsets_min, dtype=float) * 60.0
    return out


class TestResultant(unittest.TestCase):
    def test_values(self):
        self.assertAlmostEqual(float(pn.resultant([0.0, 0.0, 0.0])), 1.0, places=12)
        self.assertAlmostEqual(float(pn.resultant([0.0, 180.0])), 0.0, places=12)
        self.assertAlmostEqual(float(pn.resultant([0.0, float("nan"), 0.0])), 1.0, places=12)
        r = pn.resultant(np.array([[0.0, 0.0], [90.0, 270.0]]))
        self.assertEqual(r.shape, (2,))
        self.assertAlmostEqual(float(r[0]), 1.0, places=12)
        self.assertAlmostEqual(float(r[1]), 0.0, places=12)

    def test_circ_diff(self):
        self.assertAlmostEqual(float(pn.circ_diff(359.0, 1.0)), 2.0, places=9)
        self.assertAlmostEqual(float(pn.circ_diff(10.0, 10.0)), 0.0, places=9)


class TestPhaseMatrix(unittest.TestCase):
    def test_matches_phase_at_and_groups(self):
        a = synthetic_tide()
        b = synthetic_tide(offset=P / 4.0)
        t = T0 + 400 * 86400.0 + np.array([0.0, 3600.0, 7200.0, 10800.0])
        ph = pn.phase_matrix(t[None, :], [(a, [0, 1]), (b, [2, 3])])[0]
        ref_a = pn.kt.phase_at(t[:2], a["ext"][0], a["ext"][1])
        ref_b = pn.kt.phase_at(t[2:], b["ext"][0], b["ext"][1])
        np.testing.assert_allclose(ph[:2], ref_a)
        np.testing.assert_allclose(ph[2:], ref_b)
        # pure sinusoid: phase is linear in time
        np.testing.assert_allclose(pn.circ_diff(ph[1] - ph[0], 360.0 * 3600.0 / P), 0.0, atol=1e-6)

    def test_two_dimensional(self):
        a = synthetic_tide()
        T = T0 + 400 * 86400.0 + np.arange(6.0).reshape(2, 3) * 3600.0
        ph = pn.phase_matrix(T, [(a, [0, 1, 2])])
        self.assertEqual(ph.shape, (2, 3))
        self.assertTrue(np.all(np.isfinite(ph)))


class TestNulls(unittest.TestCase):
    def test_whole_list_shift_cannot_see_a_lock(self):
        """The heart of the matter: on a pure semidiurnal tide a whole-day shift rotates every
        phase by the same angle, so R is unchanged and the whole-list null has no power, while
        the independent-shift null rejects the lock."""
        tide = synthetic_tide()
        offs = np.linspace(-40.0, 40.0, 12)            # +-40 min around the maxima: R < 1
        t = locked(tide, offsets_min=offs)
        groups = [(tide, np.arange(len(t)))]
        res = pn.run_list(t, groups, n_draws=2000, seed=3)
        self.assertGreater(res["R"], 0.9)
        self.assertLess(res["R"], 0.999)
        wl = pn.whole_list_null(t, groups, pn.shift_set())
        self.assertLess(float(np.nanmax(np.abs(wl - res["R"]))), 1e-6)
        self.assertLessEqual(res["p_independent_shift"], 0.01)
        self.assertTrue(res["power_honest_pass"])
        self.assertLess(res["p_schuster"], 1e-3)

    def test_size_on_random_lists(self):
        tide = synthetic_tide()
        groups = [(tide, np.arange(12))]
        rng = np.random.default_rng(11)
        shifts = pn.shift_set()
        hits = 0
        for _ in range(100):
            t = np.sort(T0 + 450 * 86400.0 + rng.uniform(0, 365 * 86400.0, 12))
            r = pn.run_list(t, groups, n_draws=400, seed=int(rng.integers(1 << 30)), shifts=shifts)
            self.assertGreater(r["p_independent_shift"], 0.0)
            self.assertLessEqual(r["p_independent_shift"], 1.0)
            hits += r["p_independent_shift"] <= 0.025
        self.assertLessEqual(hits, 10)

    def test_independent_null_keeps_clock_time(self):
        tide = synthetic_tide()
        t = locked(tide, n=5)
        rng = np.random.default_rng(5)
        K = rng.choice(pn.shift_set(), size=(50, 5))
        self.assertTrue(np.all(K == np.round(K)))           # whole days only: clock time kept
        self.assertTrue(np.all(np.abs(K) >= 4) and np.all(np.abs(K) <= 365))
        self.assertEqual(len(pn.shift_set()), 724)
        out = pn.independent_null(t, [(tide, np.arange(5))], pn.shift_set(), 2500, np.random.default_rng(1))
        self.assertEqual(out.shape, (2500,))   # chunking keeps the requested count

    def test_pooled_offsets_columns(self):
        a, b = synthetic_tide(), synthetic_tide(offset=P / 3.0)
        ta, tb = locked(a, n=6), locked(b, n=6, start_days=700.0)
        pr = pn.pooled([(ta, [(a, np.arange(6))]), (tb, [(b, np.arange(6))])], n_draws=300, seed=2)
        self.assertEqual(pr["n"], 12)
        self.assertGreater(pr["R"], 0.99)      # both lists sit at phase 0 of their own tide


class TestArmFiles(unittest.TestCase):
    def test_read_etna_and_historical(self):
        with tempfile.TemporaryDirectory(prefix="mv2-power-null-test-") as d:
            pe = os.path.join(d, "etna_onset_phases.csv")
            with open(pe, "w", encoding="utf-8", newline="") as f:
                f.write("episode,onset_utc,precision,period,in_E1,phase_deg,phase_moon_deg,cos2E\n"
                        "2,2021-02-17T10:00Z,minute,2020-2022,1,10.0,12.0,0.5\n"
                        "1,2021-02-16T16:40Z,minute,2020-2022,1,350.0,355.0,0.6\n"
                        "3,2021-02-18T12:00Z,day,2020-2022,0,,,0.4\n")
            rows = pn.read_arm_csv("etna", pe)
            self.assertEqual(len(rows), 2)
            self.assertLess(rows[0]["ts"], rows[1]["ts"])
            self.assertEqual(rows[0]["phase_file"], 350.0)
            ph = os.path.join(d, "hist_onset_phases.csv")
            with open(ph, "w", encoding="utf-8", newline="") as f:
                f.write("sequence,episode,onset_utc,precision,in_H1,phase_deg,phase_moon_deg,cos2E\n"
                        "S1,1,1959-11-14T18:00Z,hour,1,100.0,90.0,0.1\n"
                        "S3,4,1983-06-01T00:00Z,minute,1,200.0,190.0,-0.2\n"
                        "S3,5,1983-07-01T00:00Z,day,0,,,0.3\n")
            rows = pn.read_arm_csv("historical", ph)
            self.assertEqual([r["seq"] for r in rows], ["S1", "S3"])

    def test_read_kilauea_and_iceland(self):
        with tempfile.TemporaryDirectory(prefix="mv2-power-null-test-") as d:
            pk = os.path.join(d, "kft_onsets.csv")
            with open(pk, "w", encoding="utf-8", newline="") as f:
                f.write("episode,onset_utc,set,phase_deg,phase_moon_deg,cos2E,range_percentile\n"
                        "1,2024-12-23T12:20Z,retrospective,217.0,227.8,-0.9759,0.8\n"
                        "58,2026-12-08T00:00Z,prospective,,,,\n")
            self.assertEqual(len(pn.read_arm_csv("kilauea", pk)), 1)
            pi = os.path.join(d, "iceland_onset_phases.csv")
            with open(pi, "w", encoding="utf-8", newline="") as f:
                f.write("event_id,kind,onset_utc,precision,period,phase_deg,phase_moon_deg,cos2E\n"
                        "D1,dike,2023-11-10T15:00Z,hour,retrospective,10.0,10.0,0.1\n"
                        "D9,dike,2027-01-10T15:00Z,hour,prospective,10.0,10.0,0.1\n")
            self.assertEqual(len(pn.read_arm_csv("iceland", pi)), 1)

    def test_main_missing_file(self):
        with tempfile.TemporaryDirectory(prefix="mv2-power-null-test-") as d:
            rc = pn.main(["--out-dir", os.path.join(d, "out"), "--etna", os.path.join(d, "nope.csv")])
            self.assertEqual(rc, 0)
            self.assertTrue(os.path.exists(os.path.join(d, "out", "power_null_summary.json")))


if __name__ == "__main__":
    unittest.main()
