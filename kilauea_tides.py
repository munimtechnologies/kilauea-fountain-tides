#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2, Munim, Inc. (mv2@munimtech.com)
"""kilauea_tides.py -- pre-registered test (PREREG.md, frozen 2026-12-01):
are the onsets of Kilauea's Halema'uma'u lava-fountaining episodes
(December 2024 onward) modulated by Earth tides?

Inputs : the USGS HVO "Eruption Information" page (episode table, HST),
         with a transcription (episodes_transcribed.csv) used only as a
         cross-check or, if the page cannot be parsed, as a flagged fallback.
Tides  : degree-2 lunisolar tidal potential at Halema'uma'u, computed from
         ERFA (moon98, epv00, c2t06a); no downloads.
Tests  : P1 short-period (semidiurnal/diurnal) tidal phase of onsets,
         Schuster test calibrated by whole-sequence integer-day shifts;
         P2 fortnightly (spring-tide) preference, mean cos(2 x Moon-Sun
         elongation), one-sided, calibrated by the same shifts.
Standard library + numpy + pyerfa only.
"""
import argparse
import csv
import json
import math
import os
import re
import sys
import time
import urllib.request
from datetime import datetime, timedelta, timezone
from html.parser import HTMLParser

import numpy as np

VERSION = "0.1.0"
PAGE_URL = "https://www.usgs.gov/volcanoes/kilauea/science/eruption-information"
PREREG_URL = ("https://raw.githubusercontent.com/munimtechnologies/"
              "kilauea-fountain-tides/main/PREREG.md")
FREEZE_MARK = "FROZEN 2026-12-01"
FREEZE_UTC = datetime(2026, 12, 1, 12, 0, tzinfo=timezone.utc)
HST_OFFSET_H = 10  # UTC = HST + 10 h (Hawaii keeps no daylight time)

# Halema'uma'u crater, Kilauea summit (WGS84)
SITE_LAT = 19.4069
SITE_LON = -155.2834
SITE_H = 1000.0

GM_MOON = 4.9028001e12      # m^3 s^-2
GM_SUN = 1.32712440018e20   # m^3 s^-2
AU = 1.495978707e11         # m
TT_MINUS_UTC = 69.184       # s (37 leap seconds + 32.184 s), valid since 2017-01-01
G_SURF = 9.79               # m s^-2 at Kilauea
H2 = 0.6078                 # degree-2 Love number h2

GRID_START = datetime(2023, 11, 1, tzinfo=timezone.utc)
GRID_END = datetime(2028, 1, 1, tzinfo=timezone.utc)
GRID_STEP_S = 600.0
DETREND_N = 151              # 25 h + 1 sample moving mean (10-min grid)
RANGE_N = 149                # 24.83 h window for the tidal-range index
SHIFT_MAX_D = 365
SHIFT_MIN_D = 4
ALPHA = 0.025

MONTHS = {"jan": 1, "feb": 2, "mar": 3, "apr": 4, "may": 5, "jun": 6,
          "jul": 7, "aug": 8, "sep": 9, "oct": 10, "nov": 11, "dec": 12}

_DATE_RE = re.compile(
    r"([A-Za-z]{3,9})\.?\s+(\d{1,2}),?\s+(\d{4})\s*[-–—,]?\s*"
    r"(noon|midnight|(\d{1,2})(?::(\d{2}))?\s*([apAP])\.?\s*[mM]\.?)")


# ----------------------------------------------------------------- parsing
def parse_hst(text):
    """'December 23, 2024 - 2:20 a.m.' -> aware UTC datetime, or None."""
    if not text:
        return None
    m = _DATE_RE.search(text)
    if not m:
        return None
    mon = MONTHS.get(m.group(1)[:3].lower())
    if mon is None:
        return None
    day, year = int(m.group(2)), int(m.group(3))
    tok = m.group(4).lower()
    if tok == "noon":
        hh, mm = 12, 0
    elif tok == "midnight":
        hh, mm = 0, 0
    else:
        hh = int(m.group(5))
        mm = int(m.group(6)) if m.group(6) else 0
        ap = m.group(7).lower()
        if not (1 <= hh <= 12) or not (0 <= mm <= 59):
            return None
        if ap == "p" and hh != 12:
            hh += 12
        if ap == "a" and hh == 12:
            hh = 0
    try:
        local = datetime(year, mon, day, hh, mm)
    except ValueError:
        return None
    return (local + timedelta(hours=HST_OFFSET_H)).replace(tzinfo=timezone.utc)


class TableParser(HTMLParser):
    """Collects every <table> as a list of rows of cell texts."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.tables = []
        self._stack = []
        self._row = None
        self._cell = None

    def handle_starttag(self, tag, attrs):
        if tag == "table":
            t = []
            self.tables.append(t)
            self._stack.append(t)
        elif tag == "tr" and self._stack:
            self._row = []
            self._stack[-1].append(self._row)
        elif tag in ("td", "th") and self._row is not None:
            self._cell = []
        elif tag == "br" and self._cell is not None:
            self._cell.append(" ")

    def handle_endtag(self, tag):
        if tag in ("td", "th") and self._cell is not None:
            if self._row is not None:
                self._row.append(" ".join("".join(self._cell).split()))
            self._cell = None
        elif tag == "tr":
            self._row = None
        elif tag == "table" and self._stack:
            self._stack.pop()
            self._row = None

    def handle_data(self, data):
        if self._cell is not None:
            self._cell.append(data)


def extract_episodes(html):
    """Return ({episode: (start_text, utc datetime or None)}, notes)."""
    p = TableParser()
    p.feed(html)
    eps, notes = {}, []
    for ti, tab in enumerate(p.tables):
        hi = si = None
        hdr_row = None
        for ri, row in enumerate(tab[:3]):
            low = [c.lower() for c in row]
            h = [i for i, c in enumerate(low) if "episode" in c]
            s = [i for i, c in enumerate(low) if "start" in c]
            if h and s:
                hi, si, hdr_row = h[0], s[0], ri
                break
        if hi is None:
            continue
        for row in tab[hdr_row + 1:]:
            if len(row) <= max(hi, si):
                continue
            m = re.match(r"^\s*(\d{1,3})\s*$", row[hi])
            if not m:
                continue
            ep = int(m.group(1))
            dt = parse_hst(row[si])
            if dt is None:
                notes.append("table %d episode %d: start not parsed: %r" % (ti, ep, row[si]))
            if ep in eps:
                notes.append("episode %d appears twice; first kept" % ep)
                continue
            eps[ep] = (row[si], dt)
    return eps, notes


def read_transcribed(path):
    out = {}
    with open(path, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            local = datetime.strptime(r["start_hst"], "%Y-%m-%d %H:%M")
            out[int(r["episode"])] = (local + timedelta(hours=HST_OFFSET_H)).replace(
                tzinfo=timezone.utc)
    return out


# ------------------------------------------------------------------- tides
def _p(pv):
    """Position part of an ERFA pv array (structured or (...,2,3))."""
    pv = np.asarray(pv)
    if pv.dtype.names:
        return np.asarray(pv["p"], dtype=float)
    return np.asarray(pv, dtype=float)[..., 0, :]


def site_xyz():
    import erfa
    return np.asarray(erfa.gd2gc(1, math.radians(SITE_LON), math.radians(SITE_LAT),
                                 SITE_H), dtype=float).reshape(3)


def body_vectors(unix_s):
    """Geocentric Moon and Sun vectors (m) in the terrestrial frame, (N,3) each."""
    import erfa
    s = np.atleast_1d(np.asarray(unix_s, dtype=float))
    day = np.floor(s / 86400.0)
    frac = (s - day * 86400.0) / 86400.0
    d1 = 2440587.5 + day
    tt2 = frac + TT_MINUS_UTC / 86400.0      # TT (TDB differs by < 2 ms)
    moon = _p(erfa.moon98(d1, tt2)) * AU
    pvh, _pvb = erfa.epv00(d1, tt2)
    sun = -_p(pvh) * AU
    rc2t = np.asarray(erfa.c2t06a(d1, tt2, d1, frac, 0.0, 0.0), dtype=float)  # UT1 ~ UTC
    moon_t = np.einsum("nij,nj->ni", rc2t, moon)
    sun_t = np.einsum("nij,nj->ni", rc2t, sun)
    return moon_t, sun_t


def degree2_potential(r_site, R_body, gm):
    """W2 = GM r^2 / R^3 * (3 cos^2(psi) - 1) / 2, per row of R_body (m^2 s^-2)."""
    Rn = np.linalg.norm(R_body, axis=1)
    rdot = R_body @ r_site / Rn
    r2 = float(r_site @ r_site)
    return gm / Rn ** 3 * (1.5 * rdot ** 2 - 0.5 * r2)


def tide_series(unix_s, chunk=20000):
    """Return dict W (total), W_moon, W_sun, cos2E on the given times."""
    r = site_xyz()
    s = np.atleast_1d(np.asarray(unix_s, dtype=float))
    Wm, Ws, c2 = [], [], []
    for i in range(0, len(s), chunk):
        mo, su = body_vectors(s[i:i + chunk])
        Wm.append(degree2_potential(r, mo, GM_MOON))
        Ws.append(degree2_potential(r, su, GM_SUN))
        cosE = np.sum(mo * su, axis=1) / (np.linalg.norm(mo, axis=1) * np.linalg.norm(su, axis=1))
        c2.append(2.0 * cosE ** 2 - 1.0)
    Wm = np.concatenate(Wm)
    Ws = np.concatenate(Ws)
    return {"W": Wm + Ws, "W_moon": Wm, "W_sun": Ws, "cos2E": np.concatenate(c2)}


# ------------------------------------------------------------------- phase
def detrend(w, n=DETREND_N):
    k = np.ones(n) / n
    return w - np.convolve(w, k, mode="same")


def find_extrema(t, s):
    """Alternating maxima (+1) and minima (-1) with parabolic refinement."""
    i = np.arange(1, len(s) - 1)
    left = s[i] - s[i - 1]
    right = s[i + 1] - s[i]
    is_max = (left > 0) & (right <= 0)
    is_min = (left < 0) & (right >= 0)
    sel = is_max | is_min
    idx = i[sel]
    typ = np.where(is_max[sel], 1, -1)
    sm, s0, sp = s[idx - 1], s[idx], s[idx + 1]
    den = sm - 2.0 * s0 + sp
    with np.errstate(divide="ignore", invalid="ignore"):
        delta = np.where(den != 0, 0.5 * (sm - sp) / den, 0.0)
    delta = np.clip(delta, -1.0, 1.0)
    dt = t[1] - t[0]
    te = t[idx] + delta * dt
    ve = s0 - 0.25 * (sm - sp) * delta
    kt, ky, kv = [], [], []
    for a, b, c in zip(te, typ, ve):
        if ky and ky[-1] == b:
            if (b == 1 and c > kv[-1]) or (b == -1 and c < kv[-1]):
                kt[-1], kv[-1] = a, c
            continue
        kt.append(a)
        ky.append(b)
        kv.append(c)
    return np.array(kt), np.array(ky), np.array(kv)


def phase_at(tq, te, typ):
    """Phase in degrees: 0 at a maximum, 180 at a minimum, linear between."""
    tq = np.atleast_1d(np.asarray(tq, dtype=float))
    j = np.searchsorted(te, tq, side="right") - 1
    valid = (j >= 0) & (j + 1 < len(te))
    jj = np.clip(j, 0, len(te) - 2)
    t0, t1 = te[jj], te[jj + 1]
    frac = (tq - t0) / (t1 - t0)
    ph = np.where(typ[jj] == 1, 180.0 * frac, 180.0 + 180.0 * frac)
    return np.where(valid, np.mod(ph, 360.0), np.nan)


# -------------------------------------------------------------- statistics
def schuster(phase_deg):
    ph = np.radians(np.asarray(phase_deg, dtype=float))
    n = len(ph)
    z = np.exp(1j * ph).sum()
    R = abs(z) / n
    return {"n": n, "R": float(R), "p_schuster": float(math.exp(-n * R * R)),
            "mean_phase_deg": float(np.degrees(np.angle(z)) % 360.0)}


def shift_pvalue(obs, null_values, greater=True):
    null_values = np.asarray(null_values, dtype=float)
    null_values = null_values[np.isfinite(null_values)]
    if greater:
        k = int(np.sum(null_values >= obs))
    else:
        k = int(np.sum(null_values <= obs))
    return (1 + k) / (1 + len(null_values))


def shift_days():
    return [k for k in range(-SHIFT_MAX_D, SHIFT_MAX_D + 1) if abs(k) >= SHIFT_MIN_D]


# -------------------------------------------------------------------- main
def wait_for_prereg(max_minutes):
    t0 = time.time()
    while True:
        try:
            req = urllib.request.Request(PREREG_URL, headers={"User-Agent": "mv2-research-job"})
            with urllib.request.urlopen(req, timeout=30) as r:
                if FREEZE_MARK in r.read().decode("utf-8", "replace"):
                    return True, round((time.time() - t0) / 60.0, 1)
        except Exception as e:  # noqa: BLE001
            print("prereg not yet public:", type(e).__name__, flush=True)
        if time.time() - t0 > max_minutes * 60:
            return False, round((time.time() - t0) / 60.0, 1)
        time.sleep(60)


def fetch_page():
    last = None
    for attempt in range(4):
        try:
            req = urllib.request.Request(PAGE_URL, headers={
                "User-Agent": "Mozilla/5.0 (compatible; mv2-research-job)"})
            with urllib.request.urlopen(req, timeout=60) as r:
                return r.read().decode("utf-8", "replace"), None
        except Exception as e:  # noqa: BLE001
            last = "%s: %s" % (type(e).__name__, e)
            time.sleep(20 * (attempt + 1))
    return None, last


def iso(dt):
    return dt.strftime("%Y-%m-%dT%H:%MZ")


def unix(dt):
    return dt.timestamp()


def analyse(onsets_unix, grid_t, ext_tot, ext_moon, c2_grid, rng_pct_grid):
    """Statistics for one onset set (array of unix seconds)."""
    te, ty, _ = ext_tot
    tm, tym, _ = ext_moon
    ph = phase_at(onsets_unix, te, ty)
    phm = phase_at(onsets_unix, tm, tym)
    c2 = np.interp(onsets_unix, grid_t, c2_grid)
    rp = np.interp(onsets_unix, grid_t, rng_pct_grid)
    s1 = schuster(ph)
    s1m = schuster(phm)
    C = float(np.mean(c2))
    RP = float(np.mean(rp))
    nullR, nullRm, nullC, nullRP = [], [], [], []
    for k in shift_days():
        ts = onsets_unix + k * 86400.0
        nullR.append(schuster(phase_at(ts, te, ty))["R"])
        nullRm.append(schuster(phase_at(ts, tm, tym))["R"])
        nullC.append(float(np.mean(np.interp(ts, grid_t, c2_grid))))
        nullRP.append(float(np.mean(np.interp(ts, grid_t, rng_pct_grid))))
    nullR = np.array(nullR)
    out = {
        "n": int(len(onsets_unix)),
        "P1": dict(s1, p_shift=shift_pvalue(s1["R"], nullR),
                   R_null_q975=float(np.quantile(nullR, 0.975)),
                   R_null_median=float(np.median(nullR))),
        "P1_moon_only": dict(s1m, p_shift=shift_pvalue(s1m["R"], nullRm)),
        "P2": {"C": C, "p_shift": shift_pvalue(C, nullC),
               "C_null_q975": float(np.quantile(nullC, 0.975)),
               "C_null_q025": float(np.quantile(nullC, 0.025))},
        "range_index": {"mean_percentile": RP, "p_shift_high": shift_pvalue(RP, nullRP)},
        "n_shifts": len(nullR),
    }
    out["_phase"], out["_phase_moon"], out["_cos2E"], out["_range_pct"] = ph, phm, c2, rp
    return out


def strip_private(d):
    return {k: v for k, v in d.items() if not k.startswith("_")}


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--out-dir", default="out")
    ap.add_argument("--transcribed", default="episodes_transcribed.csv")
    ap.add_argument("--wait-minutes", type=float, default=60.0)
    ap.add_argument("--no-wait", action="store_true")
    a = ap.parse_args(argv)
    os.makedirs(a.out_dir, exist_ok=True)
    summary = {"version": VERSION, "page_url": PAGE_URL, "freeze_utc": iso(FREEZE_UTC),
               "site": {"lat": SITE_LAT, "lon": SITE_LON, "h_m": SITE_H}}

    # 0. the plan must be public first
    if a.no_wait:
        summary["prereg_public"], summary["prereg_wait_min"] = None, 0
    else:
        ok, mins = wait_for_prereg(a.wait_minutes)
        summary["prereg_public"], summary["prereg_wait_min"] = ok, mins
    print("PREREG public:", summary["prereg_public"], flush=True)

    # 1. episode onsets
    trans = read_transcribed(a.transcribed)
    html, err = fetch_page()
    page_eps, notes = ({}, [])
    if html:
        with open(os.path.join(a.out_dir, "usgs_eruption_information.html"), "w",
                  encoding="utf-8") as f:
            f.write(html)
        page_eps, notes = extract_episodes(html)
    summary["page_fetch_error"] = err
    summary["page_parse_notes"] = notes
    page_ok = {k: v[1] for k, v in page_eps.items() if v[1] is not None}
    mism = []
    for ep in sorted(set(trans) | set(page_ok)):
        p, t = page_ok.get(ep), trans.get(ep)
        if p is None or t is None or abs((p - t).total_seconds()) > 60:
            mism.append({"episode": ep, "page_utc": iso(p) if p else None,
                         "transcribed_utc": iso(t) if t else None})
    summary["page_vs_transcription_mismatches"] = mism
    n_page_retro = sum(1 for v in page_ok.values() if v < FREEZE_UTC)
    if n_page_retro >= 50:
        source, onsets = "usgs_page", dict(page_ok)
    else:
        source, onsets = "transcription_fallback", dict(trans)
    summary["onset_source"] = source
    retro = sorted((ep, dt) for ep, dt in onsets.items() if dt < FREEZE_UTC)
    prosp = sorted((ep, dt) for ep, dt in onsets.items() if dt >= FREEZE_UTC)
    summary["n_retrospective"], summary["n_prospective"] = len(retro), len(prosp)
    print("ONSETS source=%s retro=%d prosp=%d mismatches=%d" % (
        source, len(retro), len(prosp), len(mism)), flush=True)

    # 2. tide model on the grid
    t0 = time.time()
    grid_t = np.arange(unix(GRID_START), unix(GRID_END), GRID_STEP_S)
    tide = tide_series(grid_t)
    s_tot = detrend(tide["W"])
    s_moon = detrend(tide["W_moon"])
    ext_tot = find_extrema(grid_t, s_tot)
    ext_moon = find_extrema(grid_t, s_moon)
    from numpy.lib.stride_tricks import sliding_window_view
    half = RANGE_N // 2
    win = sliding_window_view(s_tot, RANGE_N)
    rng = np.full_like(s_tot, np.nan)
    rng[half:half + win.shape[0]] = win.max(axis=1) - win.min(axis=1)
    inner = np.isfinite(rng)
    order = np.argsort(np.argsort(rng[inner]))
    rng_pct = np.full_like(rng, np.nan)
    rng_pct[inner] = 100.0 * (order + 0.5) / inner.sum()
    summary["tide_seconds"] = round(time.time() - t0, 1)

    # model checks (gate G1)
    uz = H2 * tide["W"] / G_SURF
    checks = {"uz_max_m": float(np.nanmax(uz)), "uz_min_m": float(np.nanmin(uz))}
    ref = {"new_moon_2025-01-29T12:36Z": datetime(2025, 1, 29, 12, 36, tzinfo=timezone.utc),
           "full_moon_2025-01-13T22:27Z": datetime(2025, 1, 13, 22, 27, tzinfo=timezone.utc),
           "first_quarter_2025-02-05T08:02Z": datetime(2025, 2, 5, 8, 2, tzinfo=timezone.utc)}
    for k, dt in ref.items():
        checks["cos2E_" + k] = float(np.interp(unix(dt), grid_t, tide["cos2E"]))
    d_ext = np.diff(ext_tot[0]) / 3600.0
    checks["n_extrema"] = int(len(ext_tot[0]))
    checks["half_cycle_hours_min_median_max"] = [float(d_ext.min()), float(np.median(d_ext)),
                                                  float(d_ext.max())]
    g1 = (0.12 <= checks["uz_max_m"] <= 0.45 and -0.45 <= checks["uz_min_m"] <= -0.05
          and checks["cos2E_new_moon_2025-01-29T12:36Z"] > 0.95
          and checks["cos2E_full_moon_2025-01-13T22:27Z"] > 0.95
          and checks["cos2E_first_quarter_2025-02-05T08:02Z"] < -0.95)
    checks["G1_pass"] = bool(g1)
    summary["model_checks"] = checks
    print("MODEL", json.dumps(checks), flush=True)

    # 3. primary analysis
    eps_r = np.array([ep for ep, _ in retro])
    on_r = np.array([unix(dt) for _, dt in retro])
    res = analyse(on_r, grid_t, ext_tot, ext_moon, tide["cos2E"], rng_pct)
    g0 = len(retro) >= 50 and bool(np.all(np.isfinite(res["_phase"])))
    summary["G0_pass"] = g0
    P1, P2 = res["P1"], res["P2"]
    p1_pass = P1["p_shift"] <= ALPHA and P1["p_schuster"] <= ALPHA
    p2_pass = P2["C"] > 0 and P2["p_shift"] <= ALPHA
    if not (g0 and g1):
        headline = "untestable"
    elif p1_pass and p2_pass:
        headline = "tidal phase pacing and spring-tide preference"
    elif p1_pass:
        headline = "tidal phase pacing"
    elif p2_pass:
        headline = "spring-tide preference"
    else:
        headline = "no detectable tidal modulation"
    summary["primary"] = strip_private(res)
    summary["P1_pass"], summary["P2_pass"] = bool(p1_pass), bool(p2_pass)
    summary["headline"] = headline
    summary["detectable_modulation_amplitude_approx"] = 2.0 * P1["R_null_q975"]

    # 4. report-only
    ro = {}
    sel = eps_r >= 18
    if sel.sum() >= 10:
        ro["episodes_18_on"] = strip_private(analyse(on_r[sel], grid_t, ext_tot, ext_moon,
                                                     tide["cos2E"], rng_pct))
    hours = np.array([((dt - timedelta(hours=HST_OFFSET_H)).hour * 60 +
                       dt.minute) / 1440.0 * 360.0 for _, dt in retro])
    ro["time_of_day_HST"] = schuster(hours)
    if prosp:
        on_p = np.array([unix(dt) for _, dt in prosp])
        pp = analyse(on_p, grid_t, ext_tot, ext_moon, tide["cos2E"], rng_pct)
        ro["prospective_episodes"] = [
            {"episode": ep, "onset_utc": iso(dt), "phase_deg": round(float(ph), 1),
             "cos2E": round(float(c), 3)}
            for (ep, dt), ph, c in zip(prosp, pp["_phase"], pp["_cos2E"])]
    summary["report_only"] = ro

    # 5. files
    with open(os.path.join(a.out_dir, "kft_onsets.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["episode", "onset_utc", "set", "phase_deg", "phase_moon_deg",
                    "cos2E", "range_percentile"])
        for i, (ep, dt) in enumerate(retro):
            w.writerow([ep, iso(dt), "retrospective", "%.1f" % res["_phase"][i],
                        "%.1f" % res["_phase_moon"][i], "%.4f" % res["_cos2E"][i],
                        "%.1f" % res["_range_pct"][i]])
        if prosp:
            for (ep, dt) in prosp:
                w.writerow([ep, iso(dt), "prospective", "", "", "", ""])
    # phase tables for grading later episodes without new compute
    q_edges = [datetime(2026, 12, 1, tzinfo=timezone.utc), datetime(2027, 3, 1, tzinfo=timezone.utc),
               datetime(2027, 6, 1, tzinfo=timezone.utc), datetime(2027, 9, 1, tzinfo=timezone.utc),
               datetime(2027, 12, 1, tzinfo=timezone.utc)]
    for qa, qb in zip(q_edges[:-1], q_edges[1:]):
        m = (grid_t >= unix(qa)) & (grid_t < unix(qb))
        ph_q = phase_at(grid_t[m], ext_tot[0], ext_tot[1])
        name = "kft_phase_table_%s.csv" % qa.strftime("%Y-%m")
        with open(os.path.join(a.out_dir, name), "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["utc", "phase_deg", "cos2E", "W_m2s2"])
            for tt, p_, c_, w_ in zip(grid_t[m], ph_q, tide["cos2E"][m], tide["W"][m]):
                w.writerow([datetime.fromtimestamp(tt, timezone.utc).strftime("%Y-%m-%dT%H:%M"),
                            "%.1f" % p_, "%.3f" % c_, "%.3f" % w_])
    with open(os.path.join(a.out_dir, "kft_summary.json"), "w") as f:
        json.dump(summary, f, indent=1, default=str)
    print("PRIMARY P1 R=%.4f p_schuster=%.4g p_shift=%.4g mean_phase=%.1f pass=%s" % (
        P1["R"], P1["p_schuster"], P1["p_shift"], P1["mean_phase_deg"], p1_pass))
    print("PRIMARY P2 C=%.4f p_shift=%.4g pass=%s" % (P2["C"], P2["p_shift"], p2_pass))
    print("SUMMARY " + json.dumps({"headline": headline, "G0": g0, "G1": g1,
                                   "n": len(retro), "source": source,
                                   "prereg_public": summary["prereg_public"]}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
