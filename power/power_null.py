#!/usr/bin/env python3
# Copyright 2026 MV2, Munim, Inc. (mv2@munimtech.com)
# SPDX-License-Identifier: Apache-2.0
"""power_null.py -- REPORT-ONLY power check and power-honest null for the tidal-phase tests of
kilauea-fountain-tides (A1 Kilauea P1, A2 Etna E1, A3 historical Kilauea H1, A4 Iceland P1).

Why. Every arm calibrates its Schuster R by shifting the WHOLE onset list by the same integer
number of days (724 shifts, +-4..365 d). A whole-day shift moves every onset by nearly the same
tidal phase (the lunar semidiurnal tide loses about 24 degrees a day, the solar one none), and R
does not change when all phases rotate together. So a list that is truly locked to the tide keeps
almost the same R under every shift, and the whole-list p_shift cannot fall far below 1/2: the
frozen P1/E1/H1 rule (p_shift AND Schuster p <= 0.025) may have little power against a real lock.

What this adds (pre-declared in findings/2026-12-05-power-honest-null.md, before any Etna,
historical or Iceland phase was read). The independent-shift null moves EACH onset by its own
random integer number of days drawn from the same 724 shifts. That keeps every onset's clock time
(so a daytime reporting habit or a daily cycle cannot fake a tidal signal through the solar tide)
and keeps each onset within a year of its real date, but scrambles the lunar phase. It is the
null the Schuster test is meant to approximate, with the clock-time confound removed.

Nothing here changes a frozen rule or a graded verdict. Outputs are reported next to them.

Modes
  --checks                     power and size checks on synthetic onset lists at Svartsengi,
                               Kilauea and Etna (no data)
  --kilauea/--etna/--historical/--iceland CSV
                               the graded onset-phase files of each arm (as written by that arm's
                               frozen script); phases are recomputed and checked against the file
Standard library + numpy + pyerfa (through kilauea_tides.py 0.1.0, commit 17185d76).
"""
import argparse
import csv
import json
import os
import sys
import time
from datetime import datetime, timedelta, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
_UP = os.path.dirname(HERE)
for _p in (os.path.join(_UP, "iceland"), os.path.join(_UP, "historical"), os.path.join(_UP, "etna"),
           _UP, HERE):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import numpy as np  # noqa: E402

import kilauea_tides as kt  # noqa: E402

VERSION = "0.1.0"
KT_VERSION_REQUIRED = "0.1.0"
UTC = timezone.utc
ALPHA = 0.025
N_DRAWS = 20000
SEED = 20261205
CHUNK = 2000

# Sites (lat N, lon E, height m), as in each arm's frozen script.
SITES = {
    "svartsengi": (63.875, -22.43, 50.0),
    "kilauea": (19.4069, -155.2834, 1000.0),
    "etna": (37.748, 14.997, 3300.0),
}
KILAUEA_GRID = (datetime(2023, 6, 1, tzinfo=UTC), datetime(2028, 1, 1, tzinfo=UTC))
CHECK_GRID = (datetime(2023, 1, 1, tzinfo=UTC), datetime(2027, 6, 1, tzinfo=UTC))
CHECK_START = datetime(2024, 6, 1, tzinfo=UTC)
PHASE_TOL_DEG = 2.0
DAY_WINDOW_H = (8.0, 16.0)   # local solar time window of the daytime-only size check


# ------------------------------------------------------------------ core statistics
def shift_set():
    """The 724 integer-day shifts every arm uses (kilauea_tides.shift_days)."""
    return np.array(kt.shift_days(), dtype=float)


def resultant(ph_deg):
    """Mean resultant length R along the last axis, ignoring NaN phases."""
    ph = np.asarray(ph_deg, dtype=float)
    fin = np.isfinite(ph)
    z = np.where(fin, np.exp(1j * np.radians(np.where(fin, ph, 0.0))), 0.0)
    n = fin.sum(axis=-1)
    with np.errstate(invalid="ignore", divide="ignore"):
        return np.abs(z.sum(axis=-1)) / n


def phase_matrix(T, groups):
    """T: (m, n) unix times. groups: list of (tide, column indices) covering the n columns; each
    tide is a dict with "ext" = (extremum times, types). Returns (m, n) phases in degrees."""
    T = np.atleast_2d(np.asarray(T, dtype=float))
    out = np.full(T.shape, np.nan)
    for tide, cols in groups:
        cols = np.asarray(cols, dtype=int)
        if len(cols) == 0:
            continue
        sub = T[:, cols]
        ph = kt.phase_at(sub.ravel(), tide["ext"][0], tide["ext"][1])
        out[:, cols] = np.asarray(ph, dtype=float).reshape(sub.shape)
    return out


def whole_list_null(t, groups, shifts):
    """R of the list shifted as a whole by each shift (the frozen arms' null)."""
    t = np.asarray(t, dtype=float)
    T = t[None, :] + np.asarray(shifts, dtype=float)[:, None] * 86400.0
    return resultant(phase_matrix(T, groups))


def independent_null(t, groups, shifts, n_draws, rng):
    """R when each onset gets its own random shift from `shifts` (clock time kept)."""
    t = np.asarray(t, dtype=float)
    shifts = np.asarray(shifts, dtype=float)
    out = []
    left = int(n_draws)
    while left > 0:
        m = min(CHUNK, left)
        K = rng.choice(shifts, size=(m, len(t)))
        out.append(resultant(phase_matrix(t[None, :] + K * 86400.0, groups)))
        left -= m
    return np.concatenate(out) if out else np.array([], dtype=float)


def run_list(t, groups, n_draws=N_DRAWS, seed=SEED, shifts=None):
    """Schuster, whole-list shift and independent shift for one list of onset times."""
    t = np.asarray(t, dtype=float)
    shifts = shift_set() if shifts is None else np.asarray(shifts, dtype=float)
    ph = phase_matrix(t[None, :], groups)[0]
    fin = np.isfinite(ph)
    out = {"n_rows": int(len(t)), "n": int(fin.sum())}
    if not fin.any():
        return out
    s = kt.schuster(ph[fin])
    wl = whole_list_null(t, groups, shifts)
    ind = independent_null(t, groups, shifts, n_draws, np.random.default_rng(seed))
    out.update({
        "R": s["R"], "p_schuster": s["p_schuster"], "mean_phase_deg": s["mean_phase_deg"],
        "p_whole_list_shift": kt.shift_pvalue(s["R"], wl),
        "R_whole_list_median": float(np.nanmedian(wl)),
        "R_whole_list_q975": float(np.nanquantile(wl, 0.975)),
        "p_independent_shift": kt.shift_pvalue(s["R"], ind),
        "R_independent_median": float(np.nanmedian(ind)),
        "R_independent_q975": float(np.nanquantile(ind, 0.975)),
        "n_whole_list_shifts": int(len(shifts)), "n_independent_draws": int(n_draws),
    })
    out["frozen_rule_pass"] = bool(out["p_whole_list_shift"] <= ALPHA and out["p_schuster"] <= ALPHA)
    out["power_honest_pass"] = bool(out["p_independent_shift"] <= ALPHA and out["p_schuster"] <= ALPHA)
    out["_phase"] = ph
    return out


def strip_private(d):
    return {k: v for k, v in d.items() if not k.startswith("_")}


# ------------------------------------------------------------------ tides
def tide_at(site, grid):
    """Body tide on a 10-minute grid at `site`, built exactly as the Etna/Iceland arms do."""
    import etna_tides as et
    return et.build_tide(grid=grid, site=site)


def locked_times(tide, start_ts, n, every_days):
    """n onsets on the first tidal maximum after start + i*every_days."""
    te, ty = tide["ext"][0], tide["ext"][1]
    tmax = te[ty == 1]
    out = []
    for i in range(n):
        j = int(np.searchsorted(tmax, start_ts + i * every_days * 86400.0))
        out.append(float(tmax[j]))
    return np.array(out)


# ------------------------------------------------------------------ synthetic checks
def power_check(tide, n, every_days, jitters_h, reps, n_draws, seed):
    """Share of locked lists (onsets at tidal maxima + Gaussian jitter) that each rule flags."""
    rng = np.random.default_rng(seed)
    groups = [(tide, np.arange(n))]
    shifts = shift_set()
    rows = []
    for jh in jitters_h:
        f_sch = f_whole = f_ind = f_frozen = f_honest = 0
        Rs = []
        for _ in range(reps):
            start = CHECK_START.timestamp() + rng.uniform(0.0, every_days * 86400.0)
            t = locked_times(tide, start, n, every_days) + rng.standard_normal(n) * jh * 3600.0
            r = run_list(t, groups, n_draws=n_draws, seed=int(rng.integers(1 << 31)), shifts=shifts)
            Rs.append(r["R"])
            f_sch += r["p_schuster"] <= ALPHA
            f_whole += r["p_whole_list_shift"] <= ALPHA
            f_ind += r["p_independent_shift"] <= ALPHA
            f_frozen += r["frozen_rule_pass"]
            f_honest += r["power_honest_pass"]
        rows.append({"jitter_h": jh, "reps": reps, "R_median": float(np.median(Rs)),
                     "share_schuster": f_sch / reps, "share_whole_list_shift": f_whole / reps,
                     "share_independent_shift": f_ind / reps,
                     "share_frozen_rule": f_frozen / reps, "share_power_honest_rule": f_honest / reps})
    return {"n": n, "every_days": every_days, "n_draws": n_draws, "rows": rows}


def size_check(tide, n, site_lon, lists, n_draws, seed, daytime=False, span_days=365.0):
    """False-positive rates on random onset lists. daytime=True keeps only onsets between 08:00
    and 16:00 local solar time (a reporting habit), which the solar tide can turn into phase
    clustering for Schuster but not for the independent-shift null (clock time kept)."""
    rng = np.random.default_rng(seed)
    groups = [(tide, np.arange(n))]
    shifts = shift_set()
    f_sch = f_whole = f_ind = 0
    off = site_lon / 15.0 * 3600.0
    for _ in range(lists):
        t = []
        while len(t) < n:
            u = CHECK_START.timestamp() + rng.uniform(0.0, span_days * 86400.0)
            if daytime:
                h = ((u + off) % 86400.0) / 3600.0
                if not (DAY_WINDOW_H[0] <= h < DAY_WINDOW_H[1]):
                    continue
            t.append(u)
        r = run_list(np.sort(np.array(t)), groups, n_draws=n_draws,
                      seed=int(rng.integers(1 << 31)), shifts=shifts)
        f_sch += r["p_schuster"] <= ALPHA
        f_whole += r["p_whole_list_shift"] <= ALPHA
        f_ind += r["p_independent_shift"] <= ALPHA
    return {"n": n, "lists": lists, "daytime_only": daytime, "n_draws": n_draws,
            "rate_schuster": f_sch / lists, "rate_whole_list_shift": f_whole / lists,
            "rate_independent_shift": f_ind / lists}


def run_checks(reps=40, lists=200, n_draws=2000, seed=SEED):
    out = {"version": VERSION, "alpha": ALPHA, "grid": [CHECK_GRID[0].isoformat(), CHECK_GRID[1].isoformat()],
           "sites": {}}
    for i, (name, site) in enumerate(SITES.items()):
        t0 = time.time()
        tide = tide_at(site, CHECK_GRID)
        s = {"site": list(site), "power": [], "size": []}
        for n, every in ((12, 30.0), (57, 7.0)):
            s["power"].append(power_check(tide, n, every, (0.0, 1.0, 2.0, 3.0), reps, n_draws,
                                          seed + 101 * i + n))
            for day in (False, True):
                s["size"].append(size_check(tide, n, site[1], lists, n_draws, seed + 211 * i + n + int(day),
                                            daytime=day))
        s["seconds"] = round(time.time() - t0, 1)
        out["sites"][name] = s
    return out


# ------------------------------------------------------------------ arm files
def parse_iso(text):
    return datetime.strptime(text.strip(), "%Y-%m-%dT%H:%MZ").replace(tzinfo=UTC)


ARM_KEEP = {
    "kilauea": lambda r: (r.get("set") or "").strip() == "retrospective" and (r.get("phase_deg") or "").strip() != "",
    "etna": lambda r: (r.get("in_E1") or "").strip() == "1",
    "historical": lambda r: (r.get("in_H1") or "").strip() == "1",
    "iceland": lambda r: (r.get("period") or "").strip() == "retrospective" and (r.get("kind") or "").strip() == "dike",
}


def read_arm_csv(arm, path):
    """Rows of the arm's graded phase test: dicts with utc (aware), ts, phase_file (float/NaN), seq."""
    keep = ARM_KEEP[arm]
    rows = []
    with open(path, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if not keep(r):
                continue
            u = parse_iso(r["onset_utc"])
            p = (r.get("phase_deg") or "").strip()
            rows.append({"utc": u, "ts": u.timestamp(), "phase_file": float(p) if p else float("nan"),
                         "seq": (r.get("sequence") or "").strip()})
    rows.sort(key=lambda d: d["ts"])
    return rows


def arm_groups(arm, rows):
    """Tide(s) for an arm, built with that arm's own frozen builder."""
    idx = np.arange(len(rows))
    if arm == "kilauea":
        return [(tide_at(SITES["kilauea"], KILAUEA_GRID), idx)]
    if arm == "etna":
        import etna_tides as et
        return [(et.build_tide(), idx)]
    if arm == "iceland":
        import iceland_tides as ic
        return [(ic.build_tide(), idx)]
    if arm == "historical":
        import hist_tides as ht
        groups = []
        for s in sorted({r["seq"] for r in rows}):
            cols = np.array([i for i, r in enumerate(rows) if r["seq"] == s], dtype=int)
            groups.append((ht.build_tide(s), cols))
        return groups
    raise ValueError(arm)


def circ_diff(a, b):
    d = np.abs((np.asarray(a, dtype=float) - np.asarray(b, dtype=float) + 180.0) % 360.0 - 180.0)
    return d


def run_arm(arm, path, n_draws=N_DRAWS, seed=SEED):
    rows = read_arm_csv(arm, path)
    groups = arm_groups(arm, rows)
    t = np.array([r["ts"] for r in rows], dtype=float)
    res = run_list(t, groups, n_draws=n_draws, seed=seed)
    pf =np.array([r["phase_file"] for r in rows], dtype=float)
    ph = res.get("_phase", np.full(len(rows), np.nan))
    both = np.isfinite(pf) & np.isfinite(ph)
    d = circ_diff(ph[both], pf[both]) if both.any() else np.array([])
    res["phase_check"] = {"n_compared": int(both.sum()),
                          "max_abs_diff_deg": float(d.max()) if len(d) else None,
                          "ok": bool(len(d) and d.max() <= PHASE_TOL_DEG)}
    if both.any():
        res["R_from_file_phases"] = float(resultant(pf[np.isfinite(pf)]))
    res["file"] = os.path.basename(path)
    return res, t, groups


def pooled(parts, n_draws=N_DRAWS, seed=SEED):
    """All arms' phase-test onsets together, each with its own tide (report only)."""
    t_all, groups_all, off = [], [], 0
    for t, groups in parts:
        t_all.append(t)
        for tide, cols in groups:
            groups_all.append((tide, np.asarray(cols, dtype=int) + off))
        off += len(t)
    return run_list(np.concatenate(t_all), groups_all, n_draws=n_draws, seed=seed)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--out-dir", default="out")
    ap.add_argument("--checks", action="store_true")
    ap.add_argument("--reps", type=int, default=40)
    ap.add_argument("--lists", type=int, default=200)
    ap.add_argument("--draws", type=int, default=N_DRAWS)
    for arm in ARM_KEEP:
        ap.add_argument("--" + arm, default="")
    a = ap.parse_args(argv)
    if getattr(kt, "VERSION", None) != KT_VERSION_REQUIRED:
        print("REFUSED: kilauea_tides version %r, need %s" % (getattr(kt, "VERSION", None), KT_VERSION_REQUIRED))
        return 2
    os.makedirs(a.out_dir, exist_ok=True)
    if a.checks:
        res = run_checks(reps=a.reps, lists=a.lists)
        with open(os.path.join(a.out_dir, "power_checks.json"), "w", encoding="utf-8") as f:
            json.dump(res, f, indent=1, default=float)
        for name, s in res["sites"].items():
            for p in s["power"]:
                for r in p["rows"]:
                    print("POWER %s n=%d jitter=%.0fh R=%.2f schuster=%.2f whole=%.2f indep=%.2f frozen=%.2f honest=%.2f" % (
                        name, p["n"], r["jitter_h"], r["R_median"], r["share_schuster"],
                        r["share_whole_list_shift"], r["share_independent_shift"],
                        r["share_frozen_rule"], r["share_power_honest_rule"]))
            for z in s["size"]:
                print("SIZE %s n=%d daytime=%s schuster=%.3f whole=%.3f indep=%.3f" % (
                    name, z["n"], z["daytime_only"], z["rate_schuster"], z["rate_whole_list_shift"],
                    z["rate_independent_shift"]))
        return 0
    summary = {"version": VERSION, "alpha": ALPHA, "report_only": True, "arms": {}}
    parts = []
    for i, arm in enumerate(ARM_KEEP):
        path = getattr(a, arm)
        if not path:
            continue
        if not os.path.exists(path):
            summary["arms"][arm] = {"missing_file": path}
            print("ARM %s missing %s" % (arm, path))
            continue
        res, t, groups = run_arm(arm, path, n_draws=a.draws, seed=SEED + i)
        summary["arms"][arm] = strip_private(res)
        if "R" not in res:
            print("ARM %s n=0 (no finite phases)" % arm)
            continue
        parts.append((t, groups))
        print("ARM %s n=%d R=%.4f p_schuster=%.4g p_whole=%.4g p_indep=%.4g frozen_rule=%s power_honest=%s phase_check=%s maxdiff=%s" % (
            arm, res["n"], res["R"], res["p_schuster"], res["p_whole_list_shift"], res["p_independent_shift"],
            res["frozen_rule_pass"], res["power_honest_pass"], res["phase_check"]["ok"],
            res["phase_check"]["max_abs_diff_deg"]))
    if len(parts) >= 2:
        pr = pooled(parts, n_draws=a.draws, seed=SEED + 99)
        summary["pooled_report_only"] = strip_private(pr)
        print("POOLED n=%d R=%.4f p_schuster=%.4g p_whole=%.4g p_indep=%.4g" % (
            pr["n"], pr["R"], pr["p_schuster"], pr["p_whole_list_shift"], pr["p_independent_shift"]))
    with open(os.path.join(a.out_dir, "power_null_summary.json"), "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=1, default=str)
    return 0


if __name__ == "__main__":
    sys.exit(main())
