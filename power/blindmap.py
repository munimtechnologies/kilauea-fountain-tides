#!/usr/bin/env python3
# Copyright 2026 MV2, Munim, Inc. (mv2@munimtech.com)
# SPDX-License-Identifier: Apache-2.0
"""blindmap.py -- REPORT-ONLY latitude map of two traps in tidal-phase tests of event onsets.

Declared in findings/2026-12-08-power-study-graded.md (section 5) before it ran.

1. Whole-list day-shift nulls. Shifting a whole onset list by whole days rotates every phase by
   nearly the same angle where the body tide is semidiurnal, so a locked list stays locked in every
   shifted copy and the test loses power. The 2026-12-08 power study measured this at three sites
   (Kilauea 19 N, Etna 38 N, Svartsengi 64 N). This script maps it over latitude.
2. Daytime reporting. Onsets reported only in daylight (08-16 local solar time) cluster in phase
   through the solar tides, which inflates the size of a Schuster test; the independent-shift
   null keeps clock time and should not be fooled. Mapped over latitude too.

Everything is synthetic: no real onset list is read. It reuses power_null.py 0.1.0 unchanged
(power_check, size_check, tide_at, CHECK_GRID) so the numbers are directly comparable with
results/power-null-inspiron-1208/. Sites are at longitude 0, height 0 m.
"""
import argparse
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import power_null as pn  # noqa: E402

VERSION = "0.1.0"
LATS = (0.0, 10.0, 20.0, 30.0, 40.0, 50.0, 60.0, 70.0)
JITTERS_H = (1.0, 2.0)
SEED = 20261208


def site_for(lat):
    return (float(lat), 0.0, 0.0)


def map_site(lat, reps, lists, n_draws, seed):
    """Power (n 12, one onset per 30 d, 1 h and 2 h jitter) and size (n 57 over one year,
    uniform and daytime-only) at one latitude."""
    t0 = time.time()
    site = site_for(lat)
    tide = pn.tide_at(site, pn.CHECK_GRID)
    out = {"lat": float(lat), "site": list(site)}
    out["power_n12"] = pn.power_check(tide, 12, 30.0, JITTERS_H, reps, n_draws, seed + 1)
    out["size_n57_uniform"] = pn.size_check(tide, 57, site[1], lists, n_draws, seed + 2, daytime=False)
    out["size_n57_daytime"] = pn.size_check(tide, 57, site[1], lists, n_draws, seed + 3, daytime=True)
    out["seconds"] = round(time.time() - t0, 1)
    return out


def lines_for(m):
    """Printable summary lines for one latitude."""
    out = []
    for r in m["power_n12"]["rows"]:
        out.append("MAP lat=%g n=12 jitter=%.0fh R=%.2f schuster=%.2f whole=%.2f indep=%.2f frozen=%.2f honest=%.2f" % (
            m["lat"], r["jitter_h"], r["R_median"], r["share_schuster"], r["share_whole_list_shift"],
            r["share_independent_shift"], r["share_frozen_rule"], r["share_power_honest_rule"]))
    for key in ("size_n57_uniform", "size_n57_daytime"):
        z = m[key]
        out.append("MAPSIZE lat=%g n=57 daytime=%s lists=%d schuster=%.3f whole=%.3f indep=%.3f" % (
            m["lat"], z["daytime_only"], z["lists"], z["rate_schuster"], z["rate_whole_list_shift"],
            z["rate_independent_shift"]))
    return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--out-dir", default="out")
    ap.add_argument("--lats", default=",".join("%g" % x for x in LATS))
    ap.add_argument("--reps", type=int, default=200)
    ap.add_argument("--lists", type=int, default=400)
    ap.add_argument("--draws", type=int, default=1000)
    a = ap.parse_args(argv)
    if getattr(pn.kt, "VERSION", None) != pn.KT_VERSION_REQUIRED or pn.VERSION != "0.1.0":
        print("REFUSED: need power_null 0.1.0 and kilauea_tides %s" % pn.KT_VERSION_REQUIRED)
        return 2
    lats = [float(x) for x in a.lats.split(",") if x.strip()]
    os.makedirs(a.out_dir, exist_ok=True)
    res = {"version": VERSION, "power_null_version": pn.VERSION, "alpha": pn.ALPHA,
           "grid": [pn.CHECK_GRID[0].isoformat(), pn.CHECK_GRID[1].isoformat()],
           "reps": a.reps, "lists": a.lists, "n_draws": a.draws, "report_only": True, "sites": []}
    for i, lat in enumerate(lats):
        m = map_site(lat, a.reps, a.lists, a.draws, SEED + 1000 * i)
        res["sites"].append(m)
        for line in lines_for(m):
            print(line, flush=True)
        with open(os.path.join(a.out_dir, "blindmap.json"), "w", encoding="utf-8") as f:
            json.dump(res, f, indent=1, default=float)
    print("BLINDMAP done sites=%d" % len(res["sites"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
