# Copyright 2026 MV2, Munim, Inc. (mv2@munimtech.com)
# SPDX-License-Identifier: Apache-2.0
"""Unit tests for pooled_fortnightly.py (P4). Synthetic only: no arm data is graded here."""
import csv
import hashlib
import json
import os
import tempfile
import unittest
from datetime import datetime, timezone

import numpy as np

import pooled_fortnightly as pf

UTC = timezone.utc
SYN = 29.530589 * 86400.0          # synthetic synodic month
T0 = datetime(2024, 1, 11, 11, 57, tzinfo=UTC).timestamp()   # synthetic "new moon"


def syn_cos2e(t):
    """cos 2E for a Moon moving uniformly: +1 at new/full moon, -1 at the quarters."""
    t = np.asarray(t, dtype=float)
    return np.cos(2.0 * 2.0 * np.pi * (t - T0) / SYN)


SHIFTS = [k for k in range(-60, 61) if abs(k) >= 4]


def write_csv(path, header, rows):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)


def iso(ts):
    return datetime.fromtimestamp(ts, UTC).strftime("%Y-%m-%dT%H:%MZ")


class TestPValue(unittest.TestCase):
    def test_one_sided_formula(self):
        null = [0.1, 0.2, 0.3, 0.4]
        self.assertAlmostEqual(pf.one_sided(0.25, null, True), (1 + 2) / 5)
        self.assertAlmostEqual(pf.one_sided(0.25, null, False), (1 + 2) / 5)
        self.assertAlmostEqual(pf.one_sided(0.5, null, True), 1 / 5)
        self.assertAlmostEqual(pf.one_sided(0.5, null + [float("nan")], True), 1 / 5)


class TestPooled(unittest.TestCase):
    def locked(self, n, start_cycle=0):
        # onsets exactly at synthetic syzygies (cos 2E = +1), every half cycle
        return T0 + (np.arange(n) + start_cycle) * SYN / 2.0

    def test_spring_lock_passes(self):
        arms = {"kilauea_2024_26": self.locked(20), "etna_2020_22": self.locked(20, 40)}
        P4, rep = pf.pooled_test(arms, SHIFTS, syn_cos2e)
        self.assertEqual(P4["n"], 40)
        self.assertGreater(P4["C_pool"], 0.99)
        self.assertEqual(P4["direction"], "spring")
        self.assertAlmostEqual(P4["p_spring"], 1.0 / (1 + len(SHIFTS)))
        self.assertTrue(P4["pass"])
        self.assertGreater(rep["equal_weight_per_arm"]["C"], 0.99)

    def test_neap_lock_passes_two_sided(self):
        quarters = self.locked(30) + SYN / 4.0
        P4, _ = pf.pooled_test({"kilauea_1959_86": quarters}, SHIFTS, syn_cos2e)
        self.assertLess(P4["C_pool"], -0.99)
        self.assertEqual(P4["direction"], "neap")
        self.assertAlmostEqual(P4["p_two"], 2.0 / (1 + len(SHIFTS)))

    def test_joint_shift_equals_manual_loop(self):
        rng = np.random.default_rng(3)
        a = T0 + rng.uniform(0, 300 * 86400.0, 7)
        b = T0 + rng.uniform(0, 300 * 86400.0, 5)
        P4, _ = pf.pooled_test({"kilauea_2024_26": a, "iceland_2023_25": b}, SHIFTS, syn_cos2e)
        allt = np.concatenate([a, b])
        null = np.array([np.mean(syn_cos2e(allt + k * 86400.0)) for k in SHIFTS])
        C = float(np.mean(syn_cos2e(allt)))
        self.assertAlmostEqual(P4["C_pool"], C, places=12)
        self.assertAlmostEqual(P4["p_spring"], pf.one_sided(C, null, True), places=12)
        self.assertAlmostEqual(P4["p_neap"], pf.one_sided(C, null, False), places=12)
        self.assertEqual(P4["arms"], ["kilauea_2024_26", "iceland_2023_25"])

    def test_one_weight_per_onset(self):
        big = self.locked(30)                          # C = +1
        small = self.locked(10) + SYN / 4.0            # C = -1
        P4, rep = pf.pooled_test({"kilauea_2024_26": big, "etna_2020_22": small}, SHIFTS, syn_cos2e)
        self.assertAlmostEqual(P4["C_pool"], (30 - 10) / 40.0, places=6)
        self.assertAlmostEqual(rep["equal_weight_per_arm"]["C"], 0.0, places=6)


class TestFiles(unittest.TestCase):
    def test_reproduce_and_keep_rules(self):
        with tempfile.TemporaryDirectory(prefix="mv2-p4-test-") as d:
            ts = [T0 + i * 86400.0 * 3.3 for i in range(5)]
            p = os.path.join(d, "kft.csv")
            rows = [[i + 1, iso(t), "retrospective", "1.0", "1.0", "%.4f" % syn_cos2e(
                datetime.strptime(iso(t), "%Y-%m-%dT%H:%MZ").replace(tzinfo=UTC).timestamp()), "5"]
                for i, t in enumerate(ts)]
            rows.append([6, iso(ts[-1] + 86400.0 * 9), "prospective", "", "", "0.0", ""])
            write_csv(p, ["episode", "onset_utc", "set", "phase_deg", "phase_moon_deg", "cos2E",
                          "range_percentile"], rows)
            got = pf.read_phase_file(p, pf.ARM_KEEP["kilauea_2024_26"])
            self.assertEqual(len(got), 5)
            out, t = pf.reproduce("someone_else", got, syn_cos2e)
            self.assertTrue(out["rows_ok"])
            self.assertTrue(out["ok"])
            out2, _ = pf.reproduce("kilauea_2024_26", got, syn_cos2e)   # graded n is 57, not 5
            self.assertFalse(out2["ok"])

    def test_frozen_ok(self):
        with tempfile.TemporaryDirectory(prefix="mv2-p4-test-") as d:
            c = os.path.join(d, "list.csv")
            with open(c, "wb") as f:
                f.write(b"event_id,kind\nD01,dike\n")
            h = hashlib.sha256(b"event_id,kind\nD01,dike\n").hexdigest()
            m = os.path.join(d, "FROZEN.md")
            with open(m, "w", encoding="utf-8") as f:
                f.write("SHA-256 of iceland_onsets.csv: %s\n" % h)
            self.assertTrue(pf.frozen_ok(c, m)["ok"])
            with open(m, "w", encoding="utf-8") as f:
                f.write("SHA-256 of iceland_onsets.csv: %s\n" % ("0" * 64))
            self.assertFalse(pf.frozen_ok(c, m)["ok"])

    def test_check_arms_mode_never_pools(self):
        with tempfile.TemporaryDirectory(prefix="mv2-p4-test-") as d:
            k = os.path.join(d, "k.csv")
            e = os.path.join(d, "e.csv")
            h = os.path.join(d, "h.csv")
            write_csv(k, ["episode", "onset_utc", "set", "cos2E"], [[1, iso(T0), "retrospective", "1.0000"]])
            write_csv(e, ["episode", "onset_utc", "cos2E"], [[1, iso(T0), "1.0000"]])
            write_csv(h, ["sequence", "episode", "onset_utc", "cos2E"], [["S1", 1, iso(T0), "1.0000"]])
            out = os.path.join(d, "out")
            rc = pf.main(["--kilauea", k, "--etna", e, "--historical", h, "--out-dir", out,
                          "--check-arms"], cos2e=syn_cos2e, shifts=SHIFTS)
            self.assertEqual(rc, 4)   # n = 1 does not match the graded n
            with open(os.path.join(out, "pooled_fortnightly_summary.json"), encoding="utf-8") as f:
                s = json.load(f)
            self.assertNotIn("P4", s)
            self.assertFalse(s["reproduction_ok"])


class TestRealModel(unittest.TestCase):
    def test_cos2e_reference_moments(self):
        try:
            c = pf.default_cos2e([datetime(2024, 1, 11, 11, 57, tzinfo=UTC).timestamp(),
                                  datetime(2024, 1, 18, 3, 52, tzinfo=UTC).timestamp()])
        except ImportError as ex:   # kilauea_tides or pyerfa missing outside the job
            self.skipTest(str(ex))
        self.assertGreater(c[0], 0.95)
        self.assertLess(c[1], -0.95)

    def test_shift_set_size(self):
        try:
            s = pf.default_shifts()
        except ImportError as ex:
            self.skipTest(str(ex))
        self.assertEqual(len(s), 724)


if __name__ == "__main__":
    unittest.main()
