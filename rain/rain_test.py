#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2, Munim, Inc. (mv2@munimtech.com)
"""Line R: pre-registered rain-timing test of Kilauea's 2024-26 summit fountain episodes.

Rules: rain/PREREG-RAIN.md in github.com/munimtechnologies/kilauea-fountain-tides (frozen before
any result). Standard library only. Question: do Kilauea's fountain episodes start after wetter
than usual spells, as the rain-triggering claim of Farquharson and Amelung (Nature 580, 491, 2020)
would suggest for a system that is close to failure?

Primary statistic: T = mean over onsets of ln(1 + P30), where P30 is the rain (mm) on the 30
local (HST) days before the onset day. Null: every circular shift of the whole onset sequence
inside the study window (exhaustive, no random numbers). One-sided p = share of shifts with
T >= T_obs (the unshifted sequence counts as one shift).
"""
import argparse
import csv
import datetime as dt
import hashlib
import json
import math
import os
import random
import sys
import time
import urllib.parse
import urllib.request

VERSION = "0.1.0"
LAT = 19.41
LON = -155.28
TZ = "Pacific/Honolulu"
API = "https://archive-api.open-meteo.com/v1/archive"
UA = "MV2-Munim-kilauea-rain/0.1 (research; mv2@munimtech.com)"
STUDY_START = dt.date(2024, 12, 23)   # local day of episode 1
STUDY_END = dt.date(2026, 12, 13)     # local day of episode 58
FETCH_START = dt.date(2024, 9, 1)     # >= 90 days before STUDY_START
CLIM_START = dt.date(1991, 1, 1)
CLIM_END = dt.date(2020, 12, 31)
WINDOWS = (7, 30, 90)
PRIMARY_W = 30
ALPHA = 0.05
# Episode 58, from HVO's update of 15 Dec 2026 09:48 HST: "Lava fountaining occurred between
# 10:25 p.m. on December 13 and 4:23 a.m. HST on December 14."
EP58 = (58, "2026-12-13 22:25")
KONA_DAYS = (dt.date(2026, 3, 13), dt.date(2026, 3, 15))
KONA_MIN_MM = 100.0
POWER_Q = (0.2, 0.4)
POWER_K = 7
POWER_N = 200
POWER_SEED = 20261216
PREREG_URL = ("https://raw.githubusercontent.com/munimtechnologies/kilauea-fountain-tides/main/"
              "rain/PREREG-RAIN.md")


def read_episodes(path):
    """[(episode, datetime HST)], sorted; adds episode 58 if the file stops at 57."""
    out = []
    with open(path, newline="", encoding="utf-8-sig") as fh:
        for r in csv.DictReader(fh):
            ep = int(str(r["episode"]).strip())
            ts = dt.datetime.strptime(str(r["start_hst"]).strip(), "%Y-%m-%d %H:%M")
            out.append((ep, ts))
    if EP58[0] not in {e for e, _ in out}:
        out.append((EP58[0], dt.datetime.strptime(EP58[1], "%Y-%m-%d %H:%M")))
    out.sort(key=lambda x: x[1])
    return out


def precip_key(daily):
    for k in daily:
        if k.startswith("precipitation_sum"):
            return k
    raise KeyError("precipitation_sum")


def series(js):
    """dict date -> mm or None, from an Open-Meteo archive response."""
    d = js["daily"]
    out = {}
    for t, v in zip(d["time"], d[precip_key(d)]):
        out[dt.date.fromisoformat(t)] = None if v is None else float(v)
    return out


def fetch(start, end, model=None, tries=4, log=print):
    q = {"latitude": LAT, "longitude": LON, "start_date": start.isoformat(),
         "end_date": end.isoformat(), "daily": "precipitation_sum", "timezone": TZ}
    if model:
        q["models"] = model
    url = API + "?" + urllib.parse.urlencode(q)
    last = None
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=180) as r:
                raw = r.read()
            return json.loads(raw.decode("utf-8")), raw, url
        except Exception as e:  # network trouble: wait and retry
            last = e
            log("FETCH retry %d after %s" % (i + 1, e))
            time.sleep(15 * (i + 1))
    raise RuntimeError("fetch failed: %s" % last)


def days_between(a, b):
    """Inclusive list of dates a..b."""
    return [a + dt.timedelta(days=i) for i in range((b - a).days + 1)]


def antecedent(rain, day, w):
    """Rain on the w days before `day` (day itself excluded); None if any day is missing."""
    s = 0.0
    for k in range(1, w + 1):
        v = rain.get(day - dt.timedelta(days=k))
        if v is None:
            return None
        s += v
    return s


def missing(rain, a, b):
    return [d.isoformat() for d in days_between(a, b) if rain.get(d) is None]


def mean_log(logv, idxs, s):
    L = len(logv)
    return sum(logv[(i + s) % L] for i in idxs) / len(idxs)


def wet_count(flags, idxs, s):
    L = len(flags)
    return float(sum(1 for i in idxs if flags[(i + s) % L]))


def shift_test(vals, idxs, stat):
    """Exhaustive circular-shift null. Returns (obs, p_high, p_low, null list)."""
    L = len(vals)
    obs = stat(vals, idxs, 0)
    null = [stat(vals, idxs, s) for s in range(L)]
    p_high = sum(1 for t in null if t >= obs - 1e-12) / L
    p_low = sum(1 for t in null if t <= obs + 1e-12) / L
    return obs, p_high, p_low, null


def wet_months(clim):
    """Calendar months whose 1991-2020 mean rain exceeds the mean of the 12 monthly means."""
    tot = [0.0] * 12
    years = set()
    for d, v in clim.items():
        tot[d.month - 1] += v
        years.add(d.year)
    ny = len(years)
    monthly = [t / ny for t in tot]
    m = sum(monthly) / 12.0
    return [x > m for x in monthly], monthly


def power(logv, idxs, q, reps, seed, k):
    """Planted 'rain advance': each onset of a randomly shifted copy moves, with probability q, to
    the day with the largest P30 among itself and the k days before it."""
    rng = random.Random(seed)
    L = len(logv)
    hits = 0
    for _ in range(reps):
        s = rng.randrange(L)
        planted = []
        for i in idxs:
            j = (i + s) % L
            if rng.random() < q:
                cands = [(j - t) % L for t in range(0, k + 1)]
                j = max(cands, key=lambda c: logv[c])
            planted.append(j)
        _, p, _, _ = shift_test(logv, planted, mean_log)
        if p < ALPHA:
            hits += 1
    return hits / float(reps)


def analyse(rain, clim, onsets, do_power=True):
    days = days_between(STUDY_START, STUDY_END)
    L = len(days)
    pos = {d: i for i, d in enumerate(days)}
    idxs = []
    rows = []
    for ep, ts in onsets:
        d = ts.date()
        if d not in pos:
            raise ValueError("onset outside study window: episode %d %s" % (ep, ts))
        idxs.append(pos[d])
    ante = {}
    for w in WINDOWS:
        vals = [antecedent(rain, d, w) for d in days]
        if any(v is None for v in vals):
            raise ValueError("missing rain inside the %d-day windows" % w)
        ante[w] = vals
    res = {"n_onsets": len(idxs), "study_days": L, "windows": {}}
    for w in WINDOWS:
        logv = [math.log1p(v) for v in ante[w]]
        obs, ph, pl, null = shift_test(logv, idxs, mean_log)
        srt = sorted(null)
        res["windows"][str(w)] = {
            "T_obs": obs, "p_wetter": ph, "p_drier": pl,
            "null_mean": sum(null) / L, "null_q05": srt[int(0.05 * L)], "null_q95": srt[min(L - 1, int(0.95 * L))],
            "onset_mean_mm": sum(ante[w][i] for i in idxs) / len(idxs),
            "all_days_mean_mm": sum(ante[w]) / L,
        }
    wet, monthly = wet_months(clim)
    flags = [wet[d.month - 1] for d in days]
    k_obs, pw_high, pw_low, _ = shift_test(flags, idxs, wet_count)
    n = len(idxs)
    n_wet_days = sum(flags)
    n_dry_days = L - n_wet_days
    k = int(k_obs)
    rr = None
    if n_wet_days and n_dry_days and (n - k) > 0:
        rr = (k / float(n_wet_days)) / ((n - k) / float(n_dry_days))
    res["wet_season"] = {
        "wet_months": [i + 1 for i in range(12) if wet[i]],
        "monthly_mean_mm_1991_2020": monthly,
        "onsets_in_wet_months": k, "n": n, "wet_days": n_wet_days, "dry_days": n_dry_days,
        "expected_in_wet": n * n_wet_days / float(L), "RR_wet_vs_dry": rr,
        "p_more_in_wet": pw_high, "p_fewer_in_wet": pw_low,
    }
    for (ep, ts), i in zip(onsets, idxs):
        rows.append({"episode": ep, "start_hst": ts.strftime("%Y-%m-%d %H:%M"), "day": days[i].isoformat(),
                     "P7": ante[7][i], "P30": ante[30][i], "P90": ante[90][i],
                     "wet_month": bool(flags[i])})
    if do_power:
        logv = [math.log1p(v) for v in ante[PRIMARY_W]]
        res["power_planted_advance"] = {
            "k_days": POWER_K, "reps": POWER_N, "seed": POWER_SEED,
            "power": {str(q): power(logv, idxs, q, POWER_N, POWER_SEED + int(q * 100), POWER_K) for q in POWER_Q},
        }
    prim = res["windows"][str(PRIMARY_W)]
    res["primary"] = {"window_days": PRIMARY_W, "T_obs": prim["T_obs"], "p": prim["p_wetter"],
                      "label": "RAIN-TIMING" if prim["p_wetter"] < ALPHA else "NULL"}
    return res, rows, ante, days


def gates(rain, js):
    fails = []
    miss = missing(rain, FETCH_START, STUDY_END - dt.timedelta(days=1))
    if miss:
        fails.append("missing days: %s" % ",".join(miss[:10]))
    kona = [rain.get(d) for d in days_between(*KONA_DAYS)]
    if any(v is None for v in kona) or sum(kona) <= KONA_MIN_MM:
        fails.append("Kona-low check: 13-15 Mar 2026 sum %s <= %s mm" % (kona, KONA_MIN_MM))
    if abs(float(js.get("latitude", 0)) - LAT) > 0.2 or abs(float(js.get("longitude", 0)) - LON) > 0.2:
        fails.append("grid point too far: %s %s" % (js.get("latitude"), js.get("longitude")))
    return fails


def prereg_check(local_path, log, tries=13, wait_s=300):
    want = hashlib.sha256(open(local_path, "rb").read()).hexdigest()
    for i in range(tries):
        try:
            req = urllib.request.Request(PREREG_URL, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=60) as r:
                got = hashlib.sha256(r.read()).hexdigest()
            log("PREREG public sha256 %s local %s" % (got, want))
            return got == want, want
        except Exception as e:
            log("PREREG not public yet (%s); waiting" % e)
            if i < tries - 1:
                time.sleep(wait_s)
    return False, want


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--episodes", required=True)
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--prereg", default=None, help="local copy of rain/PREREG-RAIN.md to check against GitHub")
    ap.add_argument("--rain-json", default=None, help="tests only")
    ap.add_argument("--clim-json", default=None, help="tests only")
    ap.add_argument("--skip-power", action="store_true")
    ap.add_argument("--skip-era5", action="store_true")
    a = ap.parse_args(argv)
    os.makedirs(a.out_dir, exist_ok=True)
    logf = open(os.path.join(a.out_dir, "rain.txt"), "a", encoding="utf-8")

    def log(msg):
        print(msg)
        logf.write(msg + "\n")
        logf.flush()

    log("kilauea rain test %s, pre-registered (rain/PREREG-RAIN.md)" % VERSION)
    meta = {"version": VERSION, "lat": LAT, "lon": LON, "tz": TZ}
    if a.prereg:
        ok, sha = prereg_check(a.prereg, log)
        meta["prereg_sha256"] = sha
        meta["prereg_public_match"] = ok
        log("PREREG-MATCH %s" % ok)
        if not ok:
            log("REFUSED PREREG-NOT-PUBLIC")
            return 5
    onsets = read_episodes(a.episodes)
    log("ONSETS n=%d first=%s last=%s" % (len(onsets), onsets[0][1], onsets[-1][1]))
    if a.rain_json:
        js = json.load(open(a.rain_json))
        raw = json.dumps(js).encode()
        cjs = json.load(open(a.clim_json))
        craw = json.dumps(cjs).encode()
        url = curl = "local"
    else:
        js, raw, url = fetch(FETCH_START, STUDY_END, log=log)
        cjs, craw, curl = fetch(CLIM_START, CLIM_END, log=log)
    with open(os.path.join(a.out_dir, "openmeteo_study.json"), "wb") as fh:
        fh.write(raw)
    with open(os.path.join(a.out_dir, "openmeteo_clim.json"), "wb") as fh:
        fh.write(craw)
    meta["study_url"] = url
    meta["clim_url"] = curl
    meta["study_sha256"] = hashlib.sha256(raw).hexdigest()
    meta["clim_sha256"] = hashlib.sha256(craw).hexdigest()
    meta["grid"] = {"latitude": js.get("latitude"), "longitude": js.get("longitude"), "elevation": js.get("elevation")}
    log("DATA study sha256 %s grid %s" % (meta["study_sha256"], meta["grid"]))
    rain = series(js)
    clim = series(cjs)
    fails = gates(rain, js)
    cmiss = missing(clim, CLIM_START, CLIM_END)
    if cmiss:
        fails.append("climatology missing %d days" % len(cmiss))
    log("RG-R pass=%s %s" % (not fails, "; ".join(fails)))
    if fails:
        log("REFUSED DATA-GATE")
        json.dump({"meta": meta, "refused": fails}, open(os.path.join(a.out_dir, "rain_summary.json"), "w"), indent=1)
        return 3
    res, rows, ante, days = analyse(rain, clim, onsets, do_power=not a.skip_power)
    res["meta"] = meta
    if not a.skip_era5 and not a.rain_json:
        try:
            ejs, eraw, eurl = fetch(FETCH_START, STUDY_END, model="era5", log=log)
            er = series(ejs)
            em = missing(er, FETCH_START, STUDY_END - dt.timedelta(days=1))
            if em:
                res["robust_era5"] = {"status": "incomplete", "missing": len(em)}
            else:
                eres, _, _, _ = analyse(er, clim, onsets, do_power=False)
                res["robust_era5"] = {"status": "ok", "grid": {"latitude": ejs.get("latitude"), "longitude": ejs.get("longitude")},
                                      "sha256": hashlib.sha256(eraw).hexdigest(), "windows": eres["windows"],
                                      "wet_season": eres["wet_season"]}
        except Exception as e:
            res["robust_era5"] = {"status": "failed", "why": str(e)}
        log("ROBUST era5 %s" % res["robust_era5"].get("status"))
    with open(os.path.join(a.out_dir, "rain_summary.json"), "w") as fh:
        json.dump(res, fh, indent=1)
    with open(os.path.join(a.out_dir, "onsets_rain.csv"), "w", newline="") as fh:
        wr = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        wr.writeheader()
        wr.writerows(rows)
    with open(os.path.join(a.out_dir, "rain_daily.csv"), "w", newline="") as fh:
        wr = csv.writer(fh)
        wr.writerow(["day", "rain_mm", "P7", "P30", "P90"])
        for i, d in enumerate(days):
            wr.writerow([d.isoformat(), rain[d], ante[7][i], ante[30][i], ante[90][i]])
    p = res["primary"]
    ws = res["wet_season"]
    log("PRIMARY P30 T_obs=%.4f p_wetter=%.4f label=%s" % (p["T_obs"], p["p"], p["label"]))
    for w in WINDOWS:
        r = res["windows"][str(w)]
        log("WINDOW %d T=%.4f p_wetter=%.4f p_drier=%.4f onset_mean=%.1f mm all_days_mean=%.1f mm" % (
            w, r["T_obs"], r["p_wetter"], r["p_drier"], r["onset_mean_mm"], r["all_days_mean_mm"]))
    log("WET months=%s k=%d/%d expected=%.1f RR=%s p_more=%.4f p_fewer=%.4f" % (
        ws["wet_months"], ws["onsets_in_wet_months"], ws["n"], ws["expected_in_wet"],
        "NA" if ws["RR_wet_vs_dry"] is None else "%.3f" % ws["RR_wet_vs_dry"], ws["p_more_in_wet"], ws["p_fewer_in_wet"]))
    if "power_planted_advance" in res:
        log("POWER %s" % json.dumps(res["power_planted_advance"]["power"]))
    log("SUMMARY n=%d primary=%s p=%.4f RR_wet=%s" % (
        res["n_onsets"], p["label"], p["p"], "NA" if ws["RR_wet_vs_dry"] is None else "%.3f" % ws["RR_wet_vs_dry"]))
    log("DONE")
    return 0


if __name__ == "__main__":
    sys.exit(main())
