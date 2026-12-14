#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2, Munim, Inc. (mv2@munimtech.com)
"""Loading-rate synthesis across the five arms of kilauea-fountain-tides
(REPORT ONLY; plan stated in findings/2026-12-14-loading-rate-plan.md before
any number below existed).

For each arm: onsets, onsets with a tidal phase, the mean resultant length R,
the median time between successive onsets T_gap, and a95, the one-sided 95%
upper limit on the cosine modulation amplitude a from the pinned, unchanged
power/upper_limit.py (density (1 + a cos(phi - phi0)) / 2 pi).

Threshold model (constant loading rate r_load = dsigma / T_gap, tidal stress
A sin(2 pi t / T_tide), failure when the sum first reaches the threshold):
for r_tide = 2 pi A / T_tide < r_load the onset-phase density is
(1 + (r_tide / r_load) cos phi) / 2 pi, so a = 2 pi A T_gap / (dsigma T_tide).
The upper limit a <= a95 then gives a lower limit on the stress gained per
cycle in units of the tidal stress amplitude at the source:

    dsigma / A >= K_min = 2 pi T_gap / (a95 T_tide).

Gates: LR0 reproduces the committed A1-A3 limits with the pinned code;
LR1 recomputes the graded A5 R (0.26101867339).
"""
import argparse
import csv
import importlib.util
import json
import math
import os
import statistics
import sys
import tempfile
from datetime import datetime, timezone

import numpy as np

VERSION = "0.1.0"
T_TIDE_H = 12.4206012  # M2 period, hours
SIMS = 20000
SEED_BASE = 20261214
EXPECTED_RIFT_R = 0.26101867339
EP58_ONSET = "2026-12-14T08:25Z"  # NWS Honolulu via GeologyPage; provisional until HVO's own notice is read

# name, file, group column, (filter column, value)
ARMS = [
    ("A1 Kilauea 2024-26 fountains", "kft_onsets.csv", None, ("set", "retrospective")),
    ("A2 Etna 2020-22 fountains", "etna_onset_phases.csv", None, ("in_E1", "1")),
    ("A3 Kilauea 1959-86 fountains", "hist_onset_phases.csv", "sequence", ("in_H1", "1")),
    ("A4 Sundhnukur dikes 2023-25", "iceland_onset_phases.csv", None, None),
    ("A5 rift dikes Krafla + Manda-Hararo", "rift_onset_phases.csv", "episode", None),
    ("A5a Krafla 1975-84 dikes", "rift_onset_phases.csv", None, ("episode", "krafla")),
    ("A5b Manda-Hararo 2005-10 dikes", "rift_onset_phases.csv", None, ("episode", "manda_hararo")),
]
NEW_LIMIT_ARMS = {"A4", "A5", "A5a", "A5b"}  # A1-A3 limits come from the LR0 reproduction


def parse_utc(s):
    s = s.strip()
    for fmt in ("%Y-%m-%dT%H:%MZ", "%Y-%m-%dT%H:%M"):
        try:
            return datetime.strptime(s, fmt).replace(tzinfo=timezone.utc)
        except ValueError:
            pass
    raise ValueError("bad time %r" % s)


def read_rows(path, filt):
    with open(path, newline="") as fh:
        rows = list(csv.DictReader(fh))
    if filt:
        col, val = filt
        rows = [r for r in rows if str(r.get(col, "")).strip() == val]
    return rows


def phases_of(rows):
    out = []
    for r in rows:
        v = str(r.get("phase_deg", "")).strip()
        if v:
            out.append(float(v))
    return out


def resultant(ph_deg):
    if not ph_deg:
        return float("nan")
    z = np.exp(1j * np.deg2rad(np.asarray(ph_deg, dtype=float)))
    return float(abs(z.mean()))


def gaps_days(rows, group_col):
    groups = {}
    for r in rows:
        key = r.get(group_col, "") if group_col else ""
        groups.setdefault(key, []).append(parse_utc(r["onset_utc"]))
    gaps = []
    for key in sorted(groups):
        ts = sorted(groups[key])
        gaps += [(b - a).total_seconds() / 86400.0 for a, b in zip(ts, ts[1:])]
    return gaps


def k_min(t_gap_days, a95, t_tide_h=T_TIDE_H):
    """Lower limit on dsigma / A (stress gained per cycle over tidal stress amplitude)."""
    if a95 is None or not isinstance(a95, (int, float)) or a95 <= 0:
        return None
    return 2.0 * math.pi * (t_gap_days * 24.0) / (a95 * t_tide_h)


def load_ul(pinned):
    spec = importlib.util.spec_from_file_location("upper_limit", os.path.join(pinned, "upper_limit.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def walk_values(obj, key, path=""):
    """All (path, value) pairs for a key anywhere in a JSON tree, sorted by path."""
    out = []
    if isinstance(obj, dict):
        for k, v in obj.items():
            p = path + "/" + str(k)
            if k == key:
                out.append((p, v))
            out += walk_values(v, key, p)
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            out += walk_values(v, key, path + "/" + str(i))
    return sorted(out, key=lambda t: t[0])


def as_float(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def interp_phase(table_path, when):
    """Linear interpolation of phase (unwrapped) and cos2E between the two table rows around `when`."""
    t = parse_utc(when)
    prev = nxt = None
    with open(table_path, newline="") as fh:
        for r in csv.DictReader(fh):
            tr = parse_utc(r["utc"])
            if tr <= t:
                prev = (tr, r)
            elif nxt is None:
                nxt = (tr, r)
                break
    if prev is None or nxt is None:
        return None
    (t0, r0), (t1, r1) = prev, nxt
    w = (t - t0).total_seconds() / (t1 - t0).total_seconds()
    p0, p1 = float(r0["phase_deg"]), float(r1["phase_deg"])
    d = ((p1 - p0 + 180.0) % 360.0) - 180.0
    return {"onset_utc": when, "rows": [r0, r1], "phase_deg": round((p0 + w * d) % 360.0, 1),
            "cos2E": round(float(r0["cos2E"]) + w * (float(r1["cos2E"]) - float(r0["cos2E"])), 4)}


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--pinned", required=True)
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--sims", type=int, default=SIMS)
    a = ap.parse_args(argv)
    os.makedirs(a.out_dir, exist_ok=True)
    P = lambda f: os.path.join(a.pinned, f)
    ul = load_ul(a.pinned)
    res = {"version": VERSION, "report_only": True, "t_tide_hours": T_TIDE_H,
           "model": "threshold failure under constant loading; a = 2 pi A T_gap / (dsigma T_tide); K_min = 2 pi T_gap / (a95 T_tide)",
           "gates": {}, "arms": []}

    # LR0: rerun the pinned tool on A1-A3 exactly as committed and compare every a95.
    rerun, rc = {}, None
    with tempfile.TemporaryDirectory(prefix="lr0-") as td:
        try:
            rc = ul.main(["--out-dir", td, "--sims", str(SIMS), "--kilauea", P("kft_onsets.csv"),
                          "--etna", P("etna_onset_phases.csv"), "--historical", P("hist_onset_phases.csv")])
        except SystemExit as e:
            rc = e.code
        except Exception as e:  # report, keep going with the new arms
            rc = "error: %r" % (e,)
            print("LR0 ERROR %r" % (e,))
        try:
            with open(os.path.join(td, "upper_limit_summary.json")) as fh:
                rerun = json.load(fh)
        except OSError as e:
            print("LR0 ERROR no rerun summary %r" % (e,))
    with open(P("upper_limit_summary.json")) as fh:
        committed = json.load(fh)
    new_a95 = walk_values(rerun, "a95_upper_limit")
    old_a95 = walk_values(committed, "a95_upper_limit")
    lr0 = (new_a95 == old_a95 and len(new_a95) > 0)
    res["gates"]["LR0"] = {"pass": lr0, "rc": rc, "rerun_a95": new_a95, "committed_a95": old_a95}
    print("LR0 %s rerun=%s committed=%s" % ("pass" if lr0 else "DIFFER", new_a95, old_a95))
    rerun_by_arm = {}
    arms_obj = rerun.get("arms", {})
    if isinstance(arms_obj, dict):
        for k, v in arms_obj.items():
            if isinstance(v, dict):
                rerun_by_arm[k] = v
    elif isinstance(arms_obj, list):
        for v in arms_obj:
            if isinstance(v, dict):
                rerun_by_arm[str(v.get("arm", v.get("name", "")))] = v
    print("LR0 arms found: %s" % sorted(rerun_by_arm))

    # LR1: the graded A5 R.
    rift_r = resultant(phases_of(read_rows(P("rift_onset_phases.csv"), None)))
    lr1 = abs(rift_r - EXPECTED_RIFT_R) < 1e-9
    res["gates"]["LR1"] = {"pass": lr1, "R": rift_r, "expected": EXPECTED_RIFT_R}
    print("LR1 %s R=%.11f" % ("pass" if lr1 else "DIFFER", rift_r))

    ul_key = {"A1": "kilauea", "A2": "etna", "A3": "historical"}
    for i, (name, fname, group, filt) in enumerate(ARMS):
        tag = name.split()[0]
        rows = read_rows(P(fname), filt)
        ph = phases_of(rows)
        gaps = gaps_days(rows, group)
        r_obs = resultant(ph)
        arm = {"arm": name, "file": fname, "n_onsets": len(rows), "n_phase": len(ph),
               "R": round(r_obs, 6), "n_gaps": len(gaps),
               "median_gap_days": round(statistics.median(gaps), 3) if gaps else None,
               "min_gap_days": round(min(gaps), 3) if gaps else None,
               "max_gap_days": round(max(gaps), 3) if gaps else None}
        if tag in NEW_LIMIT_ARMS:
            seed = SEED_BASE + 10 + i
            try:
                lim = ul.limits(len(ph), r_obs, n_sim=a.sims, seed=seed)
            except Exception as e:
                lim = "limits error: %r" % (e,)
                print("LIMIT-ERROR %s %r" % (name, e))
            arm["limit_source"] = "pinned upper_limit.limits, seed %d" % seed
        else:
            lim = rerun_by_arm.get(ul_key[tag], {})
            arm["limit_source"] = "LR0 rerun of pinned upper_limit.py (arm %s)" % ul_key[tag]
        if isinstance(lim, dict):
            a95 = lim.get("a95_upper_limit")
            arm["a95"] = a95
            arm["a50_schuster_rule"] = lim.get("a50_schuster_rule")
            arm["a80_schuster_rule"] = lim.get("a80_schuster_rule")
            arm["ul_R_obs"] = lim.get("R_obs")
        else:
            arm["a95"] = None
            arm["limit_raw"] = repr(lim)[:500]
        a95f = as_float(arm.get("a95"))
        km = k_min(arm["median_gap_days"], a95f) if arm["median_gap_days"] is not None else None
        arm["K_min"] = round(km, 1) if km is not None else None
        arm["dsigma_min_MPa_if_A_1kPa"] = round(km / 1000.0, 3) if km is not None else None
        res["arms"].append(arm)
        print("ARM %s | n=%d nphase=%d R=%.3f | median gap %s d | a95=%s | K_min=%s" % (
            name, len(rows), len(ph), r_obs, arm["median_gap_days"], arm.get("a95"), arm["K_min"]))

    graded = [x for x in res["arms"] if x["arm"].split()[0] in ("A1", "A2", "A3", "A4", "A5") and x["K_min"] is not None]
    if graded:
        best = max(graded, key=lambda x: x["K_min"])
        res["strongest_bound"] = {"arm": best["arm"], "K_min": best["K_min"]}
        print("SUMMARY strongest K_min %.1f from %s (dsigma >= %.1f x tidal stress amplitude under the threshold model)" % (
            best["K_min"], best["arm"], best["K_min"]))

    try:
        ep = interp_phase(P("kft_phase_table_2026-12.csv"), EP58_ONSET)
        res["episode58_provisional"] = ep
        if ep:
            print("EP58 provisional onset %s phase_deg=%.1f cos2E=%.4f" % (EP58_ONSET, ep["phase_deg"], ep["cos2E"]))
    except Exception as e:
        print("EP58 error %s" % e)

    with open(os.path.join(a.out_dir, "loadrate_summary.json"), "w") as fh:
        json.dump(res, fh, indent=1, default=str)
    print("DONE loadrate %s" % VERSION)
    return 0


if __name__ == "__main__":
    sys.exit(main())
