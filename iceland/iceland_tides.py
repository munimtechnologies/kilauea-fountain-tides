#!/usr/bin/env python3
# Copyright 2026 MV2, Munim, Inc.
# SPDX-License-Identifier: Apache-2.0
"""Iceland arm (A4) of kilauea-fountain-tides: are the Sundhnukur dike intrusions timed by Earth tides?

Pre-registration: iceland/PREREG-ICELAND.md (FROZEN 2026-12-05 ICELAND). This script reuses the frozen
Etna-arm machinery (etna/etna_tides.py) and the pinned body-tide model (kilauea_tides.py 0.1.0, commit
17185d76) with the site set to Svartsengi. Nothing here is tuned to data: no Iceland onset list existed
when it was written.

Modes
  --selftest              synthetic checks only (no onset list, no network)
  --phase-table A B       prospective phase table for Svartsengi, rows from A to B (A must be after the freeze)
  (default)               stage 2: check the frozen list in public, then grade P1 and P2
"""
import argparse
import csv
import hashlib
import json
import os
import re
import sys
import time
import urllib.request
from datetime import datetime, timedelta, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
for _p in (os.path.join(os.path.dirname(HERE), "etna"), os.path.dirname(HERE), HERE):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import numpy as np  # noqa: E402
import kilauea_tides as kt  # noqa: E402
import etna_tides as et  # noqa: E402

VERSION = "0.1.0"
UTC = timezone.utc
KT_VERSION_REQUIRED = "0.1.0"

# Svartsengi inflation centre (approximate; a few km do not change a body tide), WGS84, metres.
SITE = (63.875, -22.43, 50.0)
GRID = (datetime(2022, 11, 1, tzinfo=UTC), datetime(2028, 7, 2, tzinfo=UTC))
GRID_STEP_S = 600.0
SHIFT_MARGIN = timedelta(days=365, hours=13)
FIRST_EVENT = datetime(2023, 11, 10, tzinfo=UTC)
FREEZE_UTC = datetime(2026, 12, 5, 23, 59, tzinfo=UTC)
END_UTC = datetime(2027, 6, 30, 23, 59, tzinfo=UTC)
KINDS = ("dike", "eruption")
PRECISIONS = ("minute", "hour", "day")
DECLUSTER_H = 12.0
ALPHA = 0.025
IG0_MIN = 8

REPO_RAW = "https://raw.githubusercontent.com/munimtechnologies/kilauea-fountain-tides/main/"
ONSETS_REPO_PATH = "iceland/iceland_onsets.csv"
FROZEN_REPO_PATH = "iceland/ONSETS-FROZEN.md"
PREREG_REPO_PATH = "iceland/PREREG-ICELAND.md"
PREREG_MARK = "FROZEN 2026-12-05 ICELAND"

# IG1 reference moments (UTC), as frozen in PREREG-ICELAND.md: cos2E must be > 0.95 in the given sign.
IG1_REFS = {
    "new_moon_2024-01-11T11:57Z": (datetime(2024, 1, 11, 11, 57, tzinfo=UTC), 1),
    "full_moon_2024-01-25T17:54Z": (datetime(2024, 1, 25, 17, 54, tzinfo=UTC), 1),
    "first_quarter_2024-01-18T03:52Z": (datetime(2024, 1, 18, 3, 52, tzinfo=UTC), -1),
}
IG1_UZ_MAX = (0.08, 0.35)    # metres, bounds for the largest vertical body tide on the grid
IG1_UZ_MIN = (-0.35, -0.05)  # metres, bounds for the lowest

CSV_HEADER = ["event_id", "kind", "onset_utc", "precision", "source", "note"]
_TIME_RE = re.compile(r"^(\d{4})-(\d{2})-(\d{2})T(\d{2}):(\d{2})Z$")


def iso(dt):
    return dt.strftime("%Y-%m-%dT%H:%MZ")


def sha256_bytes(b):
    return hashlib.sha256(b).hexdigest()


def frozen_hash(md_text):
    """First 64-hex token after the first 'SHA-256' (same rule as the other arms)."""
    i = md_text.find("SHA-256")
    if i < 0:
        return None
    m = re.search(r"\b([0-9a-f]{64})\b", md_text[i:])
    return m.group(1) if m else None


def parse_utc(text):
    m = _TIME_RE.match(text.strip())
    if not m:
        return None
    y, mo, d, h, mi = (int(g) for g in m.groups())
    try:
        return datetime(y, mo, d, h, mi, tzinfo=UTC)
    except ValueError:
        return None


def read_onsets(path):
    """Read the onset list. Returns (rows, problems). Each row: event_id, kind, utc, precision, source,
    note, prospective (onset after FREEZE_UTC)."""
    rows, problems = [], []
    with open(path, newline="", encoding="utf-8") as f:
        r = csv.DictReader(f)
        if r.fieldnames != CSV_HEADER:
            problems.append("header %r != %r" % (r.fieldnames, CSV_HEADER))
            return rows, problems
        seen = set()
        for i, d in enumerate(r, start=2):
            eid = (d["event_id"] or "").strip()
            utc = parse_utc(d["onset_utc"] or "")
            kind = (d["kind"] or "").strip()
            prec = (d["precision"] or "").strip()
            if not eid or (eid, kind) in seen:
                problems.append("line %d: empty or repeated event_id/kind %r/%r" % (i, eid, kind))
            seen.add((eid, kind))
            if kind not in KINDS:
                problems.append("line %d: kind %r" % (i, kind))
            if prec not in PRECISIONS:
                problems.append("line %d: precision %r" % (i, prec))
            if utc is None:
                problems.append("line %d: onset_utc %r not YYYY-MM-DDTHH:MMZ" % (i, d["onset_utc"]))
                continue
            if prec == "day" and (utc.hour, utc.minute) != (12, 0):
                problems.append("line %d: a day-precision onset must be written as 12:00Z" % i)
            if not (FIRST_EVENT <= utc <= END_UTC):
                problems.append("line %d: %s outside %s..%s" % (i, iso(utc), iso(FIRST_EVENT), iso(END_UTC)))
            if not (GRID[0] + SHIFT_MARGIN <= utc <= GRID[1] - SHIFT_MARGIN):
                problems.append("line %d: %s too close to the grid edge" % (i, iso(utc)))
            if not (d["source"] or "").strip():
                problems.append("line %d: no source" % i)
            rows.append({"event_id": eid, "kind": kind, "utc": utc, "precision": prec,
                         "source": (d["source"] or "").strip(), "note": (d["note"] or "").strip(),
                         "prospective": utc > FREEZE_UTC})
    return rows, problems


def select(rows, kind="dike", precisions=("minute", "hour"), prospective=False, hours=DECLUSTER_H):
    """Rows of one kind and one period (retrospective or prospective), declustered at `hours` within
    that kind (a start less than `hours` after the previous listed start of the same kind is dropped),
    then filtered by precision. Returns (selected rows sorted by time, number dropped by declustering)."""
    pool = sorted((r for r in rows if r["kind"] == kind and r["prospective"] == prospective),
                  key=lambda r: r["utc"])
    keep = et.decluster_mask([r["utc"].timestamp() for r in pool], hours)
    kept = [r for r, k in zip(pool, keep) if k]
    return [r for r in kept if r["precision"] in precisions], int((~keep).sum())


def build_tide(grid=GRID, site=SITE):
    return et.build_tide(grid=grid, site=site)


def ig1(tide, refs=IG1_REFS):
    out = {"uz_max_m": float(np.nanmax(tide["uz"])), "uz_min_m": float(np.nanmin(tide["uz"]))}
    ok = (IG1_UZ_MAX[0] <= out["uz_max_m"] <= IG1_UZ_MAX[1]
          and IG1_UZ_MIN[0] <= out["uz_min_m"] <= IG1_UZ_MIN[1])
    out["uz_ok"] = bool(ok)
    refs_ok = True
    for name, (dt, sign) in refs.items():
        c = float(np.interp(dt.timestamp(), tide["grid_t"], tide["cos2E"]))
        out["cos2E_" + name] = c
        refs_ok = refs_ok and (sign * c > 0.95)
    out["refs_ok"] = bool(refs_ok)
    d_ext = np.diff(tide["ext"][0]) / 3600.0
    out["n_extrema"] = int(len(tide["ext"][0]))
    out["half_cycle_hours_min_median_max"] = [float(d_ext.min()), float(np.median(d_ext)),
                                              float(d_ext.max())]
    out["IG1_pass"] = bool(ok and refs_ok)
    return out


def fortnightly_two_sided(tide, t_e2, shifts=None):
    """P2: mean cos2E of the onsets, two-sided, calibrated by whole-list integer-day shifts.
    p_two = min(1, 2 * min(p_spring, p_neap)), each one-sided p = (1+k)/(1+N)."""
    shifts = kt.shift_days() if shifts is None else list(shifts)
    t_e2 = np.asarray(t_e2, dtype=float)
    if len(t_e2) == 0:
        return {"n": 0}
    C = float(np.mean(np.interp(t_e2, tide["grid_t"], tide["cos2E"])))
    nullC = np.array([float(np.mean(np.interp(t_e2 + k * 86400.0, tide["grid_t"], tide["cos2E"])))
                      for k in shifts])
    p_spring = kt.shift_pvalue(C, nullC)
    p_neap = kt.shift_pvalue(-C, -nullC)
    return {"n": int(len(t_e2)), "C": C, "p_spring": float(p_spring), "p_neap": float(p_neap),
            "p_two": float(min(1.0, 2.0 * min(p_spring, p_neap))),
            "direction": "spring" if C > 0 else "neap",
            "C_null_q025": float(np.quantile(nullC, 0.025)),
            "C_null_q975": float(np.quantile(nullC, 0.975)), "n_shifts": len(shifts)}


def analyse(tide, t_p1, t_p2, shifts=None):
    """P1 (phase clustering, as Etna E1) and P2 (two-sided fortnightly)."""
    res = et.analyse(tide, t_p1, t_p2, shifts=shifts)
    res["P2"] = fortnightly_two_sided(tide, t_p2, shifts=shifts)
    return res


def verdict(res, ig1_pass, n_min=IG0_MIN):
    n = res.get("n_e1_finite", 0)
    out = {"IG0_n": n, "IG0_min": n_min, "IG0_pass": bool(n >= n_min), "IG1_pass": bool(ig1_pass)}
    e1 = res.get("E1")
    p2 = res.get("P2", {})
    out["P1_pass"] = bool(e1 is not None and e1["p_shift"] <= ALPHA and e1["p_schuster"] <= ALPHA)
    out["P2_pass"] = bool(p2.get("n", 0) > 0 and p2["p_two"] <= ALPHA)
    if not ig1_pass:
        out["label"] = "TIDE MODEL CHECK FAILED: no grade"
    elif not out["IG0_pass"]:
        out["label"] = "UNDERPOWERED (n < %d): report only" % n_min
    elif out["P1_pass"] or out["P2_pass"]:
        out["label"] = "POSITIVE: " + ", ".join(k for k in ("P1", "P2") if out[k + "_pass"])
    else:
        out["label"] = "NULL"
    return out


def fetch(url, tries=4):
    last = None
    for i in range(tries):
        try:
            req = urllib.request.Request(url + "?t=%d" % time.time(),
                                         headers={"User-Agent": "mv2-research-job", "Cache-Control": "no-cache"})
            with urllib.request.urlopen(req, timeout=60) as r:
                return r.read()
        except Exception as e:  # network trouble: retry
            last = e
            time.sleep(10 * (i + 1))
    raise RuntimeError("fetch failed %s: %s" % (url, last))


def check_frozen(local_csv):
    out = {"ok": False}
    with open(local_csv, "rb") as f:
        local = sha256_bytes(f.read())
    out["local_sha256"] = local
    try:
        out["public_sha256"] = sha256_bytes(fetch(REPO_RAW + ONSETS_REPO_PATH))
        out["frozen_sha256"] = frozen_hash(fetch(REPO_RAW + FROZEN_REPO_PATH).decode("utf-8", "replace"))
        out["prereg_frozen_mark"] = PREREG_MARK in fetch(REPO_RAW + PREREG_REPO_PATH).decode("utf-8", "replace")
    except Exception as e:
        out["error"] = str(e)
        return out
    out["ok"] = bool(out["prereg_frozen_mark"] and out["public_sha256"] == local
                     and out["frozen_sha256"] == local)
    return out


def tidal_maxima_onsets(tide, start, n, every_days=3.0):
    """Synthetic onsets placed on the first tidal maximum after start + i*every_days (self-test only)."""
    te, ty = tide["ext"][0], tide["ext"][1]
    tmax = te[ty == 1]
    out = []
    for i in range(n):
        t0 = start.timestamp() + i * every_days * 86400.0
        j = int(np.searchsorted(tmax, t0))
        out.append(float(tmax[j]))
    return np.array(out)


def run_selftest(shifts=None):
    """Short grid (Jan-Apr 2024). Locked onsets must give R > 0.9; random onsets are only reported."""
    grid = (datetime(2023, 12, 1, tzinfo=UTC), datetime(2024, 5, 1, tzinfo=UTC))
    shifts = [k for k in range(-30, 31) if abs(k) >= kt.SHIFT_MIN_D] if shifts is None else shifts
    tide = build_tide(grid=grid)
    locked = tidal_maxima_onsets(tide, datetime(2024, 1, 10, tzinfo=UTC), 12)
    rng = np.random.default_rng(1)
    rand = datetime(2024, 1, 10, tzinfo=UTC).timestamp() + rng.uniform(0, 60 * 86400.0, 12)
    r_locked = analyse(tide, locked, locked, shifts=shifts)
    r_rand = analyse(tide, rand, rand, shifts=shifts)
    out = {"grid": [iso(grid[0]), iso(grid[1])], "n_shifts": len(shifts),
           "ig1": ig1(tide),
           "locked": et.strip_private(r_locked), "random": et.strip_private(r_rand)}
    out["selftest_pass"] = bool(out["ig1"]["refs_ok"] and "E1" in r_locked and r_locked["E1"]["R"] > 0.9)
    return out


def lock_power(site, n=12, every_days=30.0, jitter_h=(0.0, 1.0, 2.0, 3.0), seed=7):
    """Report only. How often does the frozen whole-day-shift null (724 shifts, +-4..365 d) flag a list
    of n onsets placed at tidal maxima, with Gaussian timing jitter? Whole-day shifts move every onset
    by nearly the same tidal phase, so a lock can survive the shift; this measures how much power the
    P1/E1/H1 p_shift rule keeps. One list per jitter value (a power curve, not a Monte Carlo)."""
    grid = (datetime(2023, 5, 1, tzinfo=UTC), datetime(2026, 6, 15, tzinfo=UTC))
    tide = build_tide(grid=grid, site=site)
    base = tidal_maxima_onsets(tide, datetime(2024, 6, 1, tzinfo=UTC), n, every_days)
    rng = np.random.default_rng(seed)
    noise = rng.standard_normal(n)
    out = {"site": list(site), "n": n, "every_days": every_days, "rows": []}
    for j in jitter_h:
        t = base + noise * j * 3600.0
        r = analyse(tide, t, t)
        e1 = r.get("E1", {})
        out["rows"].append({"jitter_h": j, "R": e1.get("R"), "p_schuster": e1.get("p_schuster"),
                            "p_shift": e1.get("p_shift"), "R_null_median": e1.get("R_null_median"),
                            "R_null_q975": e1.get("R_null_q975")})
    return out


def phase_table(tide, a, b, path):
    """Prospective rows only (a must be after the freeze)."""
    if a <= FREEZE_UTC:
        raise ValueError("phase table must start after the freeze %s" % iso(FREEZE_UTC))
    g = tide["grid_t"]
    sel = (g >= a.timestamp()) & (g < b.timestamp())
    t = g[sel]
    ph = kt.phase_at(t, tide["ext"][0], tide["ext"][1])
    phm = kt.phase_at(t, tide["ext_moon"][0], tide["ext_moon"][1])
    c2 = np.asarray(tide["cos2E"])[sel]
    uz = np.asarray(tide["uz"])[sel]
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["time_utc", "phase_deg", "phase_moon_deg", "cos2E", "uz_m"])
        for i, ti in enumerate(t):
            w.writerow([iso(datetime.fromtimestamp(float(ti), UTC)), "%.1f" % ph[i], "%.1f" % phm[i],
                        "%.4f" % c2[i], "%.4f" % uz[i]])
    return int(len(t))


def _write(out_dir, name, obj):
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, name), "w", encoding="utf-8") as f:
        json.dump(obj, f, indent=1, sort_keys=True, default=str)


def _day(text):
    return datetime.strptime(text, "%Y-%m-%d").replace(tzinfo=UTC)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--out-dir", default="out")
    ap.add_argument("--onsets", default=os.path.join(HERE, "iceland_onsets.csv"))
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--phase-table", nargs=2, metavar=("START", "END"))
    ap.add_argument("--lock-power", action="store_true", help="report-only power check of the shift null")
    a = ap.parse_args(argv)
    if getattr(kt, "VERSION", None) != KT_VERSION_REQUIRED:
        print("WRONG kilauea_tides VERSION %r" % getattr(kt, "VERSION", None))
        return 2
    if a.lock_power:
        res = {"svartsengi": lock_power(SITE),
               "kilauea": lock_power((kt.SITE_LAT, kt.SITE_LON, kt.SITE_H)),
               "etna": lock_power(et.SITE)}
        _write(a.out_dir, "lock_power.json", res)
        for k, v in res.items():
            print("LOCK_POWER %s %s" % (k, json.dumps([[r["jitter_h"], r["R"], r["p_shift"]] for r in v["rows"]])))
        return 0
    if a.selftest:
        st = run_selftest()
        _write(a.out_dir, "iceland_selftest.json", st)
        print("SELFTEST pass=%s locked_R=%.3f random_R=%.3f" % (
            st["selftest_pass"], st["locked"]["E1"]["R"], st["random"]["E1"]["R"]))
        return 0 if st["selftest_pass"] else 1
    if a.phase_table:
        t0, t1 = _day(a.phase_table[0]), _day(a.phase_table[1])
        tide = build_tide()
        chk = ig1(tide)
        path = os.path.join(a.out_dir, "iceland_phase_table_%s_%s.csv" % (a.phase_table[0], a.phase_table[1]))
        os.makedirs(a.out_dir, exist_ok=True)
        n = phase_table(tide, t0, t1, path)
        _write(a.out_dir, "iceland_phase_table_info.json",
               {"version": VERSION, "site": SITE, "ig1": chk, "rows": n, "file": os.path.basename(path)})
        print("PHASE_TABLE rows=%d IG1=%s" % (n, chk["IG1_pass"]))
        return 0
    # Stage 2
    fz = check_frozen(a.onsets)
    print("FROZEN ok=%s" % fz["ok"])
    if not fz["ok"]:
        _write(a.out_dir, "iceland_summary.json", {"refused": True, "frozen": fz})
        print("REFUSED: onset list not frozen in public")
        return 3
    rows, problems = read_onsets(a.onsets)
    if problems:
        _write(a.out_dir, "iceland_summary.json", {"refused": True, "problems": problems})
        print("PROBLEMS %d" % len(problems))
        return 4
    tide = build_tide()
    chk = ig1(tide)
    print("IG1 pass=%s" % chk["IG1_pass"])
    summary = {"version": VERSION, "kt_version": kt.VERSION, "site": SITE, "frozen": fz, "ig1": chk,
               "alpha": ALPHA, "decluster_h": DECLUSTER_H}
    phases_out = []
    for period, prosp in (("retrospective", False), ("prospective", True)):
        p1_rows, dropped = select(rows, "dike", ("minute", "hour"), prosp)
        p2_rows, _ = select(rows, "dike", PRECISIONS, prosp)
        res = analyse(tide, [r["utc"].timestamp() for r in p1_rows], [r["utc"].timestamp() for r in p2_rows])
        block = et.strip_private(res)
        block["declustered_out"] = dropped
        block["verdict"] = verdict(res, chk["IG1_pass"])
        summary[period] = block
        for r, ph, phm in zip(p1_rows, res["_phase"], res["_phase_moon"]):
            phases_out.append([r["event_id"], "dike", iso(r["utc"]), r["precision"], period, "%.1f" % ph, "%.1f" % phm,
                               "%.4f" % float(np.interp(r["utc"].timestamp(), tide["grid_t"], tide["cos2E"]))])
        print("PRIMARY %s n=%d %s" % (period, block["n_e1_finite"], block["verdict"]["label"]))
    # Report only: eruption onsets (all precisions), retrospective.
    er_rows, _ = select(rows, "eruption", ("minute", "hour"), False)
    er_all, _ = select(rows, "eruption", PRECISIONS, False)
    summary["report_only_eruptions"] = et.strip_private(
        analyse(tide, [r["utc"].timestamp() for r in er_rows], [r["utc"].timestamp() for r in er_all]))
    os.makedirs(a.out_dir, exist_ok=True)
    with open(os.path.join(a.out_dir, "iceland_onset_phases.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["event_id", "kind", "onset_utc", "precision", "period", "phase_deg", "phase_moon_deg", "cos2E"])
        w.writerows(phases_out)
    _write(a.out_dir, "iceland_summary.json", summary)
    print("SUMMARY " + json.dumps({k: summary[k]["verdict"]["label"] for k in ("retrospective", "prospective")}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
