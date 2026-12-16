#!/usr/bin/env python3
"""Kontrola dodatnia potoku: dlaczego momentum 12-1 ma znak ujemny (−0,61 pp/mies., t≈−1,1)?

PLAN (zapisany przed uruchomieniem; kalibracja, NIE próba o przewagę, nie zwiększa licznika prób):
 H1 błąd wyrównania/indeksowania: (a) znane ceny: NVDA 2024-01 zwrot ≈ +24%, close AAPL 2020-12 ≈ 132,69 [ZAŁOŻENIE z pamięci];
    (b) wyrocznia: sygnał = zwrot z NASTĘPNEGO miesiąca => spread musi być silnie dodatni; sygnał = −zwrot => ujemny; sygnał losowy => ~0.
 H2 załamania momentum: spread rok po roku i bez miesięcy 2009-03..06 oraz 2020-03..06; udział nogi Q5 vs Q1 względem średniej.
 H3 skład próby: (a) filtr: cena nominalna >= 5 USD i płynność (dolarowy wolumen powyżej 20. percentyla przekroju);
    (b) uniwersum szerokie (wszystkie notowane, pobrane do tej pory z cache; kolejność pobrania alfabetyczna, więc to NIE jest losowa próba) vs 584 spółki tech.
Kryteria interpretacji (z góry): H1 odrzucona, gdy wyrocznia +, −wyrocznia −, losowy ~0, ceny znane zgodne. H2 potwierdzona, gdy znak dodatni po wyłączeniu miesięcy załamań.
H3: jeśli znak ujemny w szerokim uniwersum wszystkich sektorów z filtrem => podejrzenie przeżywalności/dane, nie sektor tech.
Użycie: python3 -I scripts/positive_control.py > /tmp/pc.log 2>&1
"""
import calendar
import json
import math
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bm_test_20y as m  # noqa: E402
import bm_test_v2 as v2  # noqa: E402

EV = m.CACHE / "yahoo_monthly_ev"
EXCL_2009 = {(2009, k) for k in (3, 4, 5, 6)}
EXCL_2020 = {(2020, k) for k in (3, 4, 5, 6)}


def load(ticker):
    f = EV / f"{ticker}.json"
    try:
        r = json.loads(f.read_text(encoding="utf-8"))["chart"]["result"][0]
        ts, q, adj = r["timestamp"], r["indicators"]["quote"][0], r["indicators"]["adjclose"][0]["adjclose"]
    except Exception:
        return None
    splits = []
    for v in (r.get("events", {}).get("splits", {}) or {}).values():
        try:
            splits.append((int(v["date"]), float(v["numerator"]) / float(v["denominator"])))
        except Exception:
            pass
    mon = {}
    for t, c, a, vol in zip(ts, q["close"], adj, q["volume"]):
        if c and a:
            dt = datetime.fromtimestamp(t, tz=timezone.utc)
            mon[(dt.year, dt.month)] = (float(c), float(a), float(vol or 0))
    return {"mon": mon, "splits": sorted(splits)}


def months(first=(2005, 7), last=(2026, 11)):
    out, ym = [], first
    while ym <= last:
        out.append(ym)
        ym = m.next_month(ym[0], ym[1], 1)
    return out


def sections(data, filtr):
    """Przekroje: ym -> (mom, ret_next, signal_oracle)."""
    res = {}
    for ym in months():
        mom, ret, dv = [], [], []
        for d in data.values():
            mo = d["mon"]
            a, b = mo.get(m.next_month(*ym, -1)), mo.get(m.next_month(*ym, -12))
            c0, c1 = mo.get(ym), mo.get(m.next_month(*ym, 1))
            if not (a and b and c0 and c1):
                continue
            if filtr:
                raw = c0[0] * v2.split_factor_after(d["splits"], ym[0], ym[1], calendar.monthrange(ym[0], ym[1])[1])
                if raw < 5.0:
                    continue
            mom.append(a[1] / b[1] - 1)
            ret.append(c1[1] / c0[1] - 1)
            dv.append(c0[0] * c0[2])
        if len(mom) >= 50:
            mom, ret, dv = np.array(mom), np.array(ret), np.array(dv)
            if filtr:
                k = dv >= np.percentile(dv, 20)
                mom, ret = mom[k], ret[k]
            res[ym] = (mom, ret)
    return res


def legs(sig, ret):
    n = len(sig)
    k = n // 5
    o = np.argsort(sig)
    lo, hi = o[:k], o[-k:]
    return ret[hi].mean(), ret[lo].mean(), ret.mean()


def summarize(secs, signal="mom", skip=frozenset(), sign=1.0):
    q5, q1, mu = [], [], []
    for ym, (mom, ret) in secs.items():
        if ym in skip:
            continue
        sig = {"mom": mom, "oracle": ret, "random": np.random.default_rng(7).random(len(ret))}[signal] * sign
        a, b, c = legs(sig, ret)
        q5.append(a); q1.append(b); mu.append(c)
    q5, q1, mu = map(np.array, (q5, q1, mu))
    sp = q5 - q1
    t = sp.mean() / (sp.std(ddof=1) / math.sqrt(len(sp))) if len(sp) > 2 and sp.std(ddof=1) > 0 else float("nan")
    return {"n_mies": len(sp), "Q5-Q1_pp": round(sp.mean() * 100, 3), "t_nai": round(float(t), 2),
            "Q5-sr_pp": round((q5 - mu).mean() * 100, 3), "Q1-sr_pp": round((q1 - mu).mean() * 100, 3)}


def by_year(secs):
    out = {}
    for ym, (mom, ret) in secs.items():
        a, b, _ = legs(mom, ret)
        out.setdefault(ym[0], []).append(a - b)
    return {y: round(float(np.mean(v)) * 100, 2) for y, v in sorted(out.items())}


def main():
    # H1a: znane wartości
    nv = load("NVDA")["mon"]
    ret = nv[(2024, 1)][1] / nv[(2023, 12)][1] - 1
    ap = load("AAPL")["mon"][(2020, 12)]
    sp_aapl = v2.split_factor_after(load("AAPL")["splits"], 2020, 12, 31)
    print(f"H1a NVDA zwrot 2024-01: {ret:.3%} (oczekiwane ok. +24%) | AAPL close 2020-12 nominalny: {ap[0]*sp_aapl:.2f} (oczekiwane ok. 132,69)")
    tech = {}
    cik = m.cik_to_ticker()
    for t in cik.values():
        d = load(t)
        if d:
            tech[t] = d
    all_t = sorted(p.stem for p in EV.glob("*.json"))
    broad = {t: d for t in all_t if (d := load(t))}
    print(f"uniwersum tech: {len(tech)} | pobrane szerokie: {len(broad)}")
    res = {}
    for nazwa, data in (("tech584", tech), ("szerokie", broad)):
        for filtr in (False, True):
            secs = sections(data, filtr)
            tag = f"{nazwa}|filtr={filtr}"
            r = {"mom": summarize(secs), "mom_bez_2009_2020": summarize(secs, skip=EXCL_2009 | EXCL_2020),
                 "oracle(+)": summarize(secs, "oracle"), "oracle(-)": summarize(secs, "oracle", sign=-1.0),
                 "losowy": summarize(secs, "random"), "po_latach_pp": by_year(secs)}
            res[tag] = r
            print("==", tag)
            for k, v in r.items():
                print("  ", k, v)
    (m.ROOT / "data" / "positive_control.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
