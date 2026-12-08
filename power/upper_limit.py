#!/usr/bin/env python3
# Copyright 2026 MV2, Munim, Inc. (mv2@munimtech.com)
# SPDX-License-Identifier: Apache-2.0
"""upper_limit.py -- REPORT-ONLY: how large a tidal modulation of the onset rate do the graded
phase lists of kilauea-fountain-tides exclude?

Declared in findings/2026-12-07-files-checked-lock-power-addendum-4.md, after the three arms
were graded (their R values were known when this was written; the method below has no free
choice that depends on them).

Model. Onsets happen at a rate proportional to 1 + a*cos(phase - phase0), with 0 <= a <= 1:
a = 0 is no tidal effect, a = 0.3 means the rate swings 30% above and below its mean over one
tidal cycle, a = 1 means no onsets at the worst phase. The n onset phases of a list are then
independent draws from the density (1 + a*cos(phi - phi0)) / (2*pi). The mean resultant length
R of n such draws does not depend on phi0, and its expectation tends to a/2 for large n.

For a list with n finite phases and observed R_obs, by simulation on the grid a = 0, 0.01 .. 1:
  a95        the smallest a at which a list as weakly clustered as the real one (R <= R_obs)
             would occur in at most 5% of cases: the 95% upper limit on the modulation.
  a50, a80   the smallest a at which the Schuster test alone (p <= 0.025, i.e.
             R >= sqrt(ln 40 / n)) fires in at least 50% / 80% of lists: the sensitivity of a
             phase test of that size, without any shift null.
Phases are read from each arm's graded output file (the phase_deg column of the rows that arm's
frozen rule put into its phase test). A pooled line uses all phases together; it assumes the
same preferred phase at every volcano, which is a stronger assumption and is labelled as such.

Nothing here changes a frozen rule or a graded verdict. Standard library + numpy.
"""
import argparse
import csv
import json
import math
import os
import sys

import numpy as np

VERSION = "0.1.0"
ALPHA = 0.025
A_STEP = 0.01
N_SIM = 20000
SEED = 20261207
CDF_N = 8193
CHUNK = 4000

ARM_KEEP = {
    "kilauea": lambda r: (r.get("set") or "").strip() == "retrospective",
    "etna": lambda r: (r.get("in_E1") or "").strip() == "1",
    "historical": lambda r: (r.get("in_H1") or "").strip() == "1",
}
ARM_DEFAULT = {"kilauea": "kft_onsets.csv", "etna": "etna_onset_phases.csv",
               "historical": "hist_onset_phases.csv"}


def a_grid(step=A_STEP):
    return [round(i * step, 4) for i in range(int(round(1.0 / step)) + 1)]


def sample_phases(a, size, rng):
    """Draws (radians, in [0, 2 pi]) from the density (1 + a cos phi) / (2 pi), by inverse CDF."""
    phi = np.linspace(0.0, 2.0 * np.pi, CDF_N)
    cdf = (phi + a * np.sin(phi)) / (2.0 * np.pi)
    cdf[0], cdf[-1] = 0.0, 1.0
    u = np.asarray(rng.random(size), dtype=float)
    return np.interp(u.ravel(), cdf, phi).reshape(u.shape)


def resultant_rows(ph_rad):
    """Mean resultant length of each row of an (m, n) array of phases in radians."""
    return np.abs(np.exp(1j * np.asarray(ph_rad, dtype=float)).mean(axis=-1))


def resultant_deg(ph_deg):
    ph = np.asarray(ph_deg, dtype=float)
    ph = ph[np.isfinite(ph)]
    if len(ph) == 0:
        return float("nan")
    return float(np.abs(np.exp(1j * np.radians(ph)).mean()))


def r_samples(a, n, n_sim, rng):
    out = []
    left = int(n_sim)
    while left > 0:
        m = min(CHUNK, left)
        out.append(resultant_rows(sample_phases(a, (m, int(n)), rng)))
        left -= m
    return np.concatenate(out)


def schuster_threshold(n, alpha=ALPHA):
    """R at which the Schuster p-value exp(-n R^2) equals alpha."""
    return math.sqrt(-math.log(alpha) / n)


def first_a(rows, key, cond):
    for row in rows:
        if cond(row[key]):
            return row["a"]
    return None


def limits(n, r_obs, n_sim=N_SIM, seed=SEED, step=A_STEP):
    """Upper limit and sensitivity for one list of n phases with resultant r_obs."""
    n = int(n)
    rng = np.random.default_rng(seed)
    thr = schuster_threshold(n)
    rows = []
    for a in a_grid(step):
        r = r_samples(a, n, n_sim, rng)
        rows.append({"a": a, "share_R_le_obs": float(np.mean(r <= r_obs)),
                     "share_schuster_rule": float(np.mean(r >= thr)),
                     "R_median": float(np.median(r))})
    return {"n": n, "R_obs": float(r_obs), "schuster_R_threshold": thr, "n_sim": int(n_sim),
            "a95_upper_limit": first_a(rows, "share_R_le_obs", lambda v: v <= 0.05),
            "a50_schuster_rule": first_a(rows, "share_schuster_rule", lambda v: v >= 0.5),
            "a80_schuster_rule": first_a(rows, "share_schuster_rule", lambda v: v >= 0.8),
            "size_schuster_rule_at_a0": rows[0]["share_schuster_rule"],
            "curve": rows}


def read_phases(arm, path):
    """phase_deg of the rows the arm's frozen rule put into its phase test."""
    keep = ARM_KEEP[arm]
    out = []
    with open(path, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if not keep(r):
                continue
            p = (r.get("phase_deg") or "").strip()
            if p:
                out.append(float(p))
    return np.array(out, dtype=float)


def fmt(v):
    return "none(>1)" if v is None else "%.2f" % v


def line(name, res):
    return "LIMIT %s n=%d R=%.4f a95=%s a50=%s a80=%s size=%.3f" % (
        name, res["n"], res["R_obs"], fmt(res["a95_upper_limit"]), fmt(res["a50_schuster_rule"]),
        fmt(res["a80_schuster_rule"]), res["size_schuster_rule_at_a0"])


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--out-dir", default="out")
    ap.add_argument("--sims", type=int, default=N_SIM)
    for arm in ARM_KEEP:
        ap.add_argument("--" + arm, default=ARM_DEFAULT[arm])
    a = ap.parse_args(argv)
    os.makedirs(a.out_dir, exist_ok=True)
    summary = {"version": VERSION, "report_only": True, "alpha": ALPHA, "a_step": A_STEP,
               "model": "onset rate proportional to 1 + a*cos(phase - phase0)", "arms": {}}
    all_ph = []
    for i, arm in enumerate(ARM_KEEP):
        path = getattr(a, arm)
        if not path or not os.path.exists(path):
            summary["arms"][arm] = {"missing_file": path}
            print("LIMIT %s missing %s" % (arm, path), flush=True)
            continue
        ph = read_phases(arm, path)
        if len(ph) == 0:
            summary["arms"][arm] = {"n": 0}
            print("LIMIT %s n=0" % arm, flush=True)
            continue
        res = limits(len(ph), resultant_deg(ph), n_sim=a.sims, seed=SEED + i)
        res["file"] = os.path.basename(path)
        summary["arms"][arm] = res
        all_ph.append(ph)
        print(line(arm, res), flush=True)
    if len(all_ph) >= 2:
        ph = np.concatenate(all_ph)
        res = limits(len(ph), resultant_deg(ph), n_sim=a.sims, seed=SEED + 99)
        res["assumes"] = "one preferred tidal phase shared by every arm"
        summary["pooled_report_only"] = res
        print(line("pooled", res), flush=True)
    with open(os.path.join(a.out_dir, "upper_limit_summary.json"), "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=1)
    return 0


if __name__ == "__main__":
    sys.exit(main())
