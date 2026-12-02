#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2, Munim, Inc. (mv2@munimtech.com)
"""etna_tides.py -- stage 2 of the Etna arm (etna/PREREG-ETNA.md, frozen 2026-12-01).

Are the onsets of Etna's South-East Crater lava-fountain paroxysms (2011-2013 and
2020-2022) timed by Earth tides?

This file was written on 2026-12-02, BEFORE the stage-1 onset list (etna/etna_onsets.csv)
existed and before stage 0 (etna-extract-v1) had returned any text, so the analysis code
is fixed blind to the data. It is bound by PREREG-ETNA.md; where that document and this
code differ, the document wins and the difference is disclosed as a dated addendum.

Tide model: kilauea_tides.py v0.1.0 imported UNCHANGED (tide_series, detrend,
find_extrema, phase_at, schuster, shift_pvalue, shift_days). Only its site constants
SITE_LAT / SITE_LON / SITE_H are set to Etna's summit while the grid is computed, and
restored afterwards. TT - UTC is kept constant at the module's value (69.184 s), as the
pre-registration allows (the 2012-2016 leap seconds change it by at most 3 s).

Input (stage 1, committed with its SHA-256 in etna/ONSETS-FROZEN.md before this runs):
etna/etna_onsets.csv with columns
  episode       as printed in the source
  start_utc     YYYY-MM-DD HH:MM (minute/hour rows) or YYYY-MM-DD (day rows)
  precision     minute | hour | day
  source        starts with "Calvari" (primary, Calvari & Nunnari 2022 Table S1) or
                "Giuffrida" (fallback, Giuffrida et al. 2023); one source for all rows
  source_row    the source row as printed
  (optional) seviri_peak_utc  YYYY-MM-DD HH:MM, report-only cross-check
  (optional) note
Day rows are placed at 12:00 UTC and enter only E2 (they have no short-period phase).

The run refuses to compute anything unless the local CSV, the public raw CSV on GitHub
and the hash written in the public ONSETS-FROZEN.md are the same (--selftest skips the
onsets entirely and only runs the model gate EG1).

Standard library + numpy + pyerfa only.
"""
import argparse
import contextlib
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
for _p in (HERE, os.path.dirname(HERE)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import numpy as np  # noqa: E402

import kilauea_tides as kt  # noqa: E402

VERSION = "0.1.0"
KT_VERSION_REQUIRED = "0.1.0"
UTC = timezone.utc
REPO_RAW = "https://raw.githubusercontent.com/munimtechnologies/kilauea-fountain-tides/main/"
ONSETS_REPO_PATH = "etna/etna_onsets.csv"
FROZEN_REPO_PATH = "etna/ONSETS-FROZEN.md"
PREREG_REPO_PATH = "etna/PREREG-ETNA.md"
PREREG_MARK = "FROZEN 2026-12-01 ETNA"

SITE = (37.748, 14.997, 3300.0)          # Etna summit (lat N, lon E, height m), PREREG-ETNA.md
GRID = (datetime(2009, 12, 1, tzinfo=UTC), datetime(2024, 1, 1, tzinfo=UTC))
GRID_STEP_S = 600.0
DECLUSTER_H = 12.0
ALPHA = 0.025
EG0_MIN = 80
EG0_MIN_FALLBACK_2020_22 = 50
PRECISIONS = ("minute", "hour", "day")
SHIFT_MARGIN = timedelta(days=365, hours=13)   # +/-365-day shifts must clear the detrend edge
PERIODS = {
    "2011-2013": (datetime(2011, 1, 1, tzinfo=UTC), datetime(2014, 1, 1, tzinfo=UTC)),
    "2020-2022": (datetime(2020, 1, 1, tzinfo=UTC), datetime(2023, 1, 1, tzinfo=UTC)),
}
# EG1 reference moments (UTC), as frozen in PREREG-ETNA.md.
EG1_REFS = {
    "new_moon_2021-02-11T19:06Z": (datetime(2021, 2, 11, 19, 6, tzinfo=UTC), 1),
    "full_moon_2021-02-27T08:17Z": (datetime(2021, 2, 27, 8, 17, tzinfo=UTC), 1),
    "first_quarter_2021-02-19T18:47Z": (datetime(2021, 2, 19, 18, 47, tzinfo=UTC), -1),
}
SEVIRI_WINDOW_H = (-1.0, 6.0)            # SEVIRI peak should fall 1 h before to 6 h after start
SOURCE_LABELS = {"primary": "Calvari & Nunnari 2022, Table S1",
                 "fallback": "Giuffrida et al. 2023 (fallback)"}


# ------------------------------------------------------------------ helpers
def iso(dt):
    return dt.strftime("%Y-%m-%dT%H:%MZ")


def sha256_bytes(b):
    return hashlib.sha256(b).hexdigest()


def frozen_hash(md_text):
    """First 64-hex-digit token after the first 'SHA-256' / 'SHA256' in the text."""
    text = md_text or ""
    mark = re.search(r"SHA-?256", text, re.IGNORECASE)
    if not mark:
        return None
    m = re.search(r"(?<![0-9a-fA-F])([0-9a-fA-F]{64})(?![0-9a-fA-F])", text[mark.end():])
    return m.group(1).lower() if m else None


@contextlib.contextmanager
def kt_site(lat, lon, h):
    """Temporarily set kilauea_tides site constants; always restored."""
    saved = (kt.SITE_LAT, kt.SITE_LON, kt.SITE_H)
    try:
        kt.SITE_LAT, kt.SITE_LON, kt.SITE_H = lat, lon, h
        yield
    finally:
        kt.SITE_LAT, kt.SITE_LON, kt.SITE_H = saved


def source_kind(text):
    t = (text or "").strip().lower()
    if t.startswith("calvari"):
        return "primary"
    if t.startswith("giuffrida"):
        return "fallback"
    return None


def period_of(dt):
    for name, (a, b) in PERIODS.items():
        if a <= dt < b:
            return name
    return None


# ------------------------------------------------------------------ onsets
def parse_utc(text):
    """'2021-02-16 16:40' / '2021-02-16T16:40Z' / '2021-02-16' -> (naive datetime, has_time)."""
    t = (text or "").strip().replace("T", " ").rstrip("Zz").strip()
    for fmt, has_time in (("%Y-%m-%d %H:%M", True), ("%Y-%m-%d %H:%M:%S", True),
                          ("%Y-%m-%d", False)):
        try:
            return datetime.strptime(t, fmt), has_time
        except ValueError:
            continue
    return None, False


def read_onsets(path):
    """Return (rows, problems). Each row: dict with episode, precision, utc (aware),
    kind, period, seviri (aware or None), source_row."""
    rows, problems = [], []
    with open(path, newline="", encoding="utf-8") as f:
        rd = csv.DictReader(f)
        need = {"episode", "start_utc", "precision", "source", "source_row"}
        missing = need - set(rd.fieldnames or [])
        if missing:
            return [], ["missing columns: %s" % ", ".join(sorted(missing))]
        for i, r in enumerate(rd, start=2):
            prec = (r.get("precision") or "").strip().lower()
            if prec not in PRECISIONS:
                problems.append("line %d: unknown precision %r" % (i, prec))
                continue
            kind = source_kind(r.get("source"))
            if kind is None:
                problems.append("line %d: unknown source %r" % (i, r.get("source")))
                continue
            local, has_time = parse_utc(r.get("start_utc"))
            if local is None:
                problems.append("line %d: start_utc not parsed: %r" % (i, r.get("start_utc")))
                continue
            if prec == "day":
                local = datetime(local.year, local.month, local.day, 12, 0)
            elif not has_time:
                problems.append("line %d: precision %s but start_utc has no clock time" % (i, prec))
                continue
            utc = local.replace(tzinfo=UTC)
            if not (GRID[0] + SHIFT_MARGIN <= utc <= GRID[1] - SHIFT_MARGIN):
                problems.append("line %d: onset %s outside the grid margin" % (i, iso(utc)))
                continue
            sev = None
            sv = (r.get("seviri_peak_utc") or "").strip()
            if sv:
                s_dt, s_has = parse_utc(sv)
                if s_dt is None or not s_has:
                    problems.append("line %d: seviri_peak_utc not parsed: %r" % (i, sv))
                    continue
                sev = s_dt.replace(tzinfo=UTC)
            rows.append({"episode": (r.get("episode") or "").strip(), "precision": prec,
                         "utc": utc, "kind": kind, "period": period_of(utc), "seviri": sev,
                         "source_row": r.get("source_row", "")})
    kinds = sorted({r["kind"] for r in rows})
    if len(kinds) > 1:
        problems.append("mixed sources in one list: %s" % ", ".join(kinds))
    return rows, problems


def decluster_mask(times_unix, hours):
    """Literal rule of the pre-registration: an episode that starts less than `hours`
    after the previous listed start is dropped (the first is kept). Input sorted."""
    t = np.asarray(times_unix, dtype=float)
    keep = np.ones(len(t), dtype=bool)
    if len(t) > 1:
        keep[1:] = np.diff(t) >= hours * 3600.0
    return keep


def select(rows, precisions=PRECISIONS, hours=DECLUSTER_H, row_filter=None):
    """Declustered rows (declustering uses ALL rows of the list), then restricted to
    `precisions` and `row_filter`. Returns (rows, number dropped by declustering)."""
    rs = sorted(rows, key=lambda r: r["utc"])
    keep = decluster_mask([r["utc"].timestamp() for r in rs], hours)
    out = [r for r, k in zip(rs, keep) if k and r["precision"] in precisions]
    if row_filter is not None:
        out = [r for r in out if row_filter(r)]
    return out, int((~keep).sum())


def eg0_threshold(rows):
    """EG0: 80 onsets, or 50 if the fallback source covers 2020-2022 only."""
    if rows and all(r["kind"] == "fallback" for r in rows) and \
            all(r["period"] == "2020-2022" for r in rows):
        return EG0_MIN_FALLBACK_2020_22, ["2020-2022 only"]
    return EG0_MIN, []


# ------------------------------------------------------------------- tides
def build_tide(grid=GRID, site=SITE):
    """Tide model at Etna on a 10-minute grid. Returns dict grid_t, W, cos2E, ext,
    ext_moon, uz."""
    g0, g1 = grid
    grid_t = np.arange(g0.timestamp(), g1.timestamp(), GRID_STEP_S)
    with kt_site(*site):
        ts = kt.tide_series(grid_t)
    ext = kt.find_extrema(grid_t, kt.detrend(ts["W"]))
    ext_moon = kt.find_extrema(grid_t, kt.detrend(ts["W_moon"]))
    return {"grid_t": grid_t, "W": ts["W"], "cos2E": ts["cos2E"], "ext": ext,
            "ext_moon": ext_moon, "uz": kt.H2 * ts["W"] / kt.G_SURF}


def eg1(tide, refs=EG1_REFS):
    out = {"uz_max_m": float(np.nanmax(tide["uz"])), "uz_min_m": float(np.nanmin(tide["uz"]))}
    ok = 0.12 <= out["uz_max_m"] <= 0.45 and -0.45 <= out["uz_min_m"] <= -0.05
    for name, (dt, sign) in refs.items():
        c = float(np.interp(dt.timestamp(), tide["grid_t"], tide["cos2E"]))
        out["cos2E_" + name] = c
        ok = ok and (sign * c > 0.95)
    d_ext = np.diff(tide["ext"][0]) / 3600.0
    out["n_extrema"] = int(len(tide["ext"][0]))
    out["half_cycle_hours_min_median_max"] = [float(d_ext.min()), float(np.median(d_ext)),
                                              float(d_ext.max())]
    out["EG1_pass"] = bool(ok)
    return out


# -------------------------------------------------------------- statistics
def _R(ph):
    ph = np.asarray(ph, dtype=float)
    ph = ph[np.isfinite(ph)]
    if len(ph) == 0:
        return float("nan")
    return float(abs(np.exp(1j * np.radians(ph)).sum()) / len(ph))


def analyse(tide, t_e1, t_e2, shifts=None):
    """E1 on t_e1 (unix s), E2 on t_e2, calibrated by whole-list integer-day shifts."""
    shifts = kt.shift_days() if shifts is None else list(shifts)
    t_e1 = np.asarray(t_e1, dtype=float)
    t_e2 = np.asarray(t_e2, dtype=float)
    te, ty = tide["ext"][0], tide["ext"][1]
    tm, tym = tide["ext_moon"][0], tide["ext_moon"][1]
    out = {"n_e1_rows": int(len(t_e1)), "n_e2": int(len(t_e2)), "n_shifts": len(shifts)}
    ph = kt.phase_at(t_e1, te, ty) if len(t_e1) else np.array([], dtype=float)
    phm = kt.phase_at(t_e1, tm, tym) if len(t_e1) else np.array([], dtype=float)
    fin = np.isfinite(ph)
    out["n_e1_finite"] = int(fin.sum())
    if fin.any():
        s1 = kt.schuster(ph[fin])
        nullR = np.array([_R(kt.phase_at(t_e1 + k * 86400.0, te, ty)) for k in shifts])
        out["E1"] = dict(s1, p_shift=kt.shift_pvalue(s1["R"], nullR),
                         R_null_q975=float(np.nanquantile(nullR, 0.975)),
                         R_null_median=float(np.nanmedian(nullR)))
        out["detectable_modulation_amplitude_approx"] = 2.0 * out["E1"]["R_null_q975"]
        p = ph[fin]
        out["E1_phase_halves"] = {"n_falling_0_180": int(((p >= 0) & (p < 180)).sum()),
                                  "n_rising_180_360": int(((p >= 180) & (p < 360)).sum())}
        finm = np.isfinite(phm)
        if finm.any():
            s1m = kt.schuster(phm[finm])
            nullRm = np.array([_R(kt.phase_at(t_e1 + k * 86400.0, tm, tym)) for k in shifts])
            out["E1_moon_only"] = dict(s1m, p_shift=kt.shift_pvalue(s1m["R"], nullRm))
    if len(t_e2):
        c2 = np.interp(t_e2, tide["grid_t"], tide["cos2E"])
        C = float(np.mean(c2))
        nullC = np.array([float(np.mean(np.interp(t_e2 + k * 86400.0, tide["grid_t"],
                                                  tide["cos2E"]))) for k in shifts])
        out["E2"] = {"C": C, "p_shift": kt.shift_pvalue(C, nullC),
                     "C_null_q975": float(np.quantile(nullC, 0.975)),
                     "C_null_q025": float(np.quantile(nullC, 0.025))}
    else:
        c2 = np.array([], dtype=float)
    out["_phase"], out["_phase_moon"], out["_cos2E"] = ph, phm, c2
    return out


def strip_private(d):
    return {k: v for k, v in d.items() if not k.startswith("_")}


def verdict(res, eg1_pass, eg0_min):
    n = res.get("n_e1_finite", 0)
    e1 = res.get("E1") or {}
    e2 = res.get("E2") or {}
    p1 = bool(e1) and e1["p_shift"] <= ALPHA and e1["p_schuster"] <= ALPHA
    p2 = bool(e2) and e2["C"] > 0 and e2["p_shift"] <= ALPHA
    if not eg1_pass:
        return "untestable", p1, p2, ["model gate EG1 failed"]
    if n < eg0_min:
        return "untestable", p1, p2, ["fewer than %d declustered onsets with finite phases (EG0)"
                                      % eg0_min]
    if p1 and p2:
        head = "tidal phase pacing and spring-tide preference"
    elif p1:
        head = "tidal phase pacing"
    elif p2:
        head = "spring-tide preference"
    else:
        head = "no detectable tidal modulation"
    return head, p1, p2, []


def replication(e1_pass, e2_pass, kft_path):
    """'replicated across two volcanoes' only if E1 and the Kilauea P1 both pass, or E2
    and the Kilauea P2 both pass (PREREG-ETNA.md). Any other mix: no combined claim."""
    out = {"kft_read": False, "via_E1_P1": False, "via_E2_P2": False}
    if kft_path and os.path.exists(kft_path):
        with open(kft_path) as f:
            d = json.load(f)
        out["kft_read"] = True
        out["kilauea_P1_pass"] = bool(d.get("P1_pass", False))
        out["kilauea_P2_pass"] = bool(d.get("P2_pass", False))
        out["kilauea_headline"] = d.get("headline")
        out["via_E1_P1"] = bool(e1_pass and out["kilauea_P1_pass"])
        out["via_E2_P2"] = bool(e2_pass and out["kilauea_P2_pass"])
    out["replicated_across_two_volcanoes"] = bool(out["via_E1_P1"] or out["via_E2_P2"])
    return out


def seviri_check(rows):
    """Report only: share of rows whose SEVIRI peak lies 1 h before to 6 h after start."""
    have = [r for r in rows if r["seviri"] is not None]
    lo, hi = SEVIRI_WINDOW_H
    inside, outside = 0, []
    for r in have:
        dh = (r["seviri"] - r["utc"]).total_seconds() / 3600.0
        if lo <= dh <= hi:
            inside += 1
        else:
            outside.append({"episode": r["episode"], "start_utc": iso(r["utc"]),
                            "seviri_peak_utc": iso(r["seviri"]), "hours_after_start": round(dh, 2)})
    return {"n_with_seviri": len(have), "n_inside_window": inside,
            "share_inside": (inside / len(have)) if have else None, "outside": outside}


# ------------------------------------------------------------------ frozen
def fetch(url, tries=4):
    last = None
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "mv2-research-job"})
            with urllib.request.urlopen(req, timeout=60) as r:
                return r.read(), None
        except Exception as e:  # noqa: BLE001
            last = "%s: %s" % (type(e).__name__, e)
            time.sleep(10 * (i + 1))
    return None, last


def check_frozen(local_csv):
    with open(local_csv, "rb") as f:
        local = sha256_bytes(f.read())
    pub_csv, e1 = fetch(REPO_RAW + ONSETS_REPO_PATH)
    pub_md, e2 = fetch(REPO_RAW + FROZEN_REPO_PATH)
    pre, e3 = fetch(REPO_RAW + PREREG_REPO_PATH)
    out = {"local_sha256": local,
           "public_sha256": sha256_bytes(pub_csv) if pub_csv is not None else None,
           "frozen_sha256": frozen_hash(pub_md.decode("utf-8", "replace")) if pub_md else None,
           "prereg_frozen_mark": bool(pre) and PREREG_MARK in pre.decode("utf-8", "replace"),
           "fetch_errors": [e for e in (e1, e2, e3) if e]}
    out["ok"] = bool(out["prereg_frozen_mark"] and out["public_sha256"] == local
                     and out["frozen_sha256"] == local)
    return out


# -------------------------------------------------------------------- main
def run_selftest(out_dir):
    t0 = time.time()
    tide = build_tide()
    g = eg1(tide)
    summary = {"version": VERSION, "kilauea_tides_version": kt.VERSION, "mode": "selftest",
               "note": "model gate EG1 only; no onset was read and no onset phase computed",
               "site": {"lat": SITE[0], "lon": SITE[1], "h_m": SITE[2]},
               "grid": [iso(GRID[0]), iso(GRID[1])], "tt_minus_utc_s": kt.TT_MINUS_UTC,
               "tide_seconds": round(time.time() - t0, 1), "EG1": g}
    with open(os.path.join(out_dir, "etna_selftest.json"), "w") as f:
        json.dump(summary, f, indent=1)
    print("SELFTEST " + json.dumps({"EG1_pass": g["EG1_pass"],
                                    "uz": [g["uz_max_m"], g["uz_min_m"]],
                                    "tide_seconds": summary["tide_seconds"]}))
    return 0


def _write(out_dir, summary):
    with open(os.path.join(out_dir, "etna_summary.json"), "w") as f:
        json.dump(summary, f, indent=1, default=str)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--out-dir", default="out")
    ap.add_argument("--onsets", default=os.path.join(HERE, "etna_onsets.csv"))
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--kft-summary", default="")
    a = ap.parse_args(argv)
    os.makedirs(a.out_dir, exist_ok=True)
    if kt.VERSION != KT_VERSION_REQUIRED:
        print("REFUSED: kilauea_tides.py version %s, need %s" % (kt.VERSION, KT_VERSION_REQUIRED))
        return 2
    if a.selftest:
        return run_selftest(a.out_dir)

    summary = {"version": VERSION, "kilauea_tides_version": kt.VERSION,
               "site": {"lat": SITE[0], "lon": SITE[1], "h_m": SITE[2]},
               "grid": [iso(GRID[0]), iso(GRID[1])], "tt_minus_utc_s": kt.TT_MINUS_UTC}
    # 0. the onset list must be frozen and public first
    fz = check_frozen(a.onsets)
    summary["frozen_check"] = fz
    print("FROZEN " + json.dumps(fz), flush=True)
    if not fz["ok"]:
        print("REFUSED: onset list not frozen/public or hash mismatch")
        _write(a.out_dir, summary)
        return 3
    rows, problems = read_onsets(a.onsets)
    summary["onset_problems"] = problems
    if problems or not rows:
        print("REFUSED: onset list problems:\n" + "\n".join(problems or ["no rows"]))
        _write(a.out_dir, summary)
        return 4

    # 1. tide model and gate EG1
    t0 = time.time()
    tide = build_tide()
    summary["tide_seconds"] = round(time.time() - t0, 1)
    g = eg1(tide)
    summary["EG1"] = g
    print("EG1 " + json.dumps({"pass": g["EG1_pass"]}), flush=True)

    # 2. primary
    r_e1, dropped = select(rows, ("minute", "hour"))
    r_e2, _ = select(rows, PRECISIONS)
    res = analyse(tide, [r["utc"].timestamp() for r in r_e1],
                  [r["utc"].timestamp() for r in r_e2])
    eg0_min, labels0 = eg0_threshold(rows)
    head, p1, p2, labels = verdict(res, g["EG1_pass"], eg0_min)
    kind = rows[0]["kind"]
    summary["source"] = SOURCE_LABELS[kind]
    summary["n_rows_by_precision"] = {p: sum(1 for r in rows if r["precision"] == p)
                                      for p in PRECISIONS}
    summary["n_rows_by_period"] = {k: sum(1 for r in rows if r["period"] == k) for k in PERIODS}
    summary["n_rows_other_period"] = sum(1 for r in rows if r["period"] is None)
    summary["declustering_dropped"] = dropped
    summary["primary"] = strip_private(res)
    summary["EG0_min"] = eg0_min
    summary["EG0_pass"] = res.get("n_e1_finite", 0) >= eg0_min
    summary["EG1_pass"] = g["EG1_pass"]
    summary["E1_pass"], summary["E2_pass"] = bool(p1), bool(p2)
    summary["headline"] = head
    summary["labels"] = labels0 + labels + ["source: " + SOURCE_LABELS[kind]]
    summary["detectable_modulation_amplitude_approx"] = res.get(
        "detectable_modulation_amplitude_approx")
    summary["across_volcanoes"] = replication(p1, p2, a.kft_summary)

    # 3. report-only (never graded)
    ro = {}
    for name in PERIODS:
        f = (lambda nm: (lambda r: r["period"] == nm))(name)
        a1, _ = select(rows, ("minute", "hour"), row_filter=f)
        a2, _ = select(rows, PRECISIONS, row_filter=f)
        if a1 or a2:
            ro["period_" + name] = strip_private(analyse(
                tide, [r["utc"].timestamp() for r in a1], [r["utc"].timestamp() for r in a2]))
    ro["seviri_cross_check"] = seviri_check(r_e2)
    sv1 = [r for r in r_e1 if r["seviri"] is not None]
    sv2 = [r for r in r_e2 if r["seviri"] is not None]
    if sv1 or sv2:
        ro["seviri_peak_times"] = strip_private(analyse(
            tide, [r["seviri"].timestamp() for r in sv1], [r["seviri"].timestamp() for r in sv2]))
    u1, _ = select(rows, ("minute", "hour"), hours=0.0)
    u2, _ = select(rows, PRECISIONS, hours=0.0)
    ro["undeclustered"] = strip_private(analyse(
        tide, [r["utc"].timestamp() for r in u1], [r["utc"].timestamp() for r in u2]))
    tod = np.array([(r["utc"].hour * 60 + r["utc"].minute) / 1440.0 * 360.0 for r in r_e1])
    ro["time_of_day_UTC"] = kt.schuster(tod) if len(tod) else None
    ro["E1_mean_phase_note"] = ("phase 0 = maximum, 180 = minimum of the detrended degree-2 "
                                "potential; 0-180 = potential falling. Compared with Sottili et "
                                "al. 2007 only descriptively (no claim attached).")
    summary["report_only"] = ro

    # 4. files
    in_e1 = {id(r) for r in r_e1}
    with open(os.path.join(a.out_dir, "etna_onset_phases.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["episode", "onset_utc", "precision", "period", "in_E1",
                    "phase_deg", "phase_moon_deg", "cos2E"])
        for r in r_e2:
            u = r["utc"].timestamp()
            e1r = id(r) in in_e1
            ph = kt.phase_at([u], tide["ext"][0], tide["ext"][1])[0] if e1r else float("nan")
            pm = kt.phase_at([u], tide["ext_moon"][0], tide["ext_moon"][1])[0] if e1r \
                else float("nan")
            c = float(np.interp(u, tide["grid_t"], tide["cos2E"]))
            w.writerow([r["episode"], iso(r["utc"]), r["precision"], r["period"] or "",
                        int(e1r), "" if not np.isfinite(ph) else "%.1f" % ph,
                        "" if not np.isfinite(pm) else "%.1f" % pm, "%.4f" % c])
    _write(a.out_dir, summary)
    e1, e2 = res.get("E1", {}), res.get("E2", {})
    if e1:
        print("PRIMARY E1 n=%d R=%.4f p_schuster=%.4g p_shift=%.4g mean_phase=%.1f pass=%s" % (
            res["n_e1_finite"], e1["R"], e1["p_schuster"], e1["p_shift"], e1["mean_phase_deg"], p1))
    if e2:
        print("PRIMARY E2 n=%d C=%.4f p_shift=%.4g pass=%s" % (res["n_e2"], e2["C"],
                                                              e2["p_shift"], p2))
    print("SUMMARY " + json.dumps({"headline": head, "labels": summary["labels"],
                                   "EG0": summary["EG0_pass"], "EG1": g["EG1_pass"],
                                   "n_e1": res.get("n_e1_finite", 0), "n_e2": res.get("n_e2", 0),
                                   "dropped": dropped,
                                   "replicated": summary["across_volcanoes"][
                                       "replicated_across_two_volcanoes"]}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
