#!/usr/bin/env python3
"""Kalibracja potoku: momentum 12-1 + placebo + wstrzyknięty efekt (moc testu).

Dane: miesięczne adjclose z cache Yahoo (584 spółki, spółki obecne dziś => przeżywalność).
Sygnał miesiąca t: adj(t-1)/adj(t-12)-1 (pominięty ostatni miesiąc); zwrot t -> t+1; kwintyle równe wagi, rebalans miesięczny.
Placebo: losowy sygnał (300 prób) -> rozkład t, odsetek |t|>2 (powinno być ok. 5%).
Wstrzyknięty efekt: losowy sygnał + (top kwintyl +d/2, dolny -d/2) -> odsetek wykryć |t_roczny|>2 (moc).
Użycie: python3 -I scripts/calibrate_momentum.py > /tmp/cal.log 2>&1
"""
import calendar
import json
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bm_test_20y as m  # noqa: E402
import bm_test_v2 as v2  # noqa: E402
import filters  # noqa: E402

RNG = np.random.default_rng(20261215)


def months(first=(2005, 7), last=(2026, 11)):
    out, ym = [], first
    while ym <= last:
        out.append(ym)
        ym = m.next_month(ym[0], ym[1], 1)
    return out


def build_cross_sections(filtr=True):
    cik_map = m.cik_to_ticker()
    data = {}
    for cik, tic in cik_map.items():
        d = v2.load_ev(tic)
        if d:
            data[cik] = d
    secs = []
    for (y, mo) in months():
        cand = []
        for d in data.values():
            mon = d["mon"]
            a = mon.get(m.next_month(y, mo, -1))
            b = mon.get(m.next_month(y, mo, -12))
            c0, c1 = mon.get((y, mo)), mon.get(m.next_month(y, mo, 1))
            if a and b and c0 and c1 and b[1] > 0 and c0[1] > 0:
                px_nom = c0[0] * v2.split_factor_after(d["splits"], y, mo, calendar.monthrange(y, mo)[1])
                dv = c0[0] * c0[2] if len(c0) > 2 else 0.0
                cand.append((px_nom, dv, (a[1] / b[1] - 1, c1[1] / c0[1] - 1)))
        rows = filters.wybierz(cand) if filtr else [c[2] for c in cand]
        if len(rows) >= 25:
            secs.append(((y, mo), np.array([r[0] for r in rows]), np.array([r[1] for r in rows])))
    return secs


def quint_spread(sig, ret, delta=0.0):
    n = len(sig)
    order = np.argsort(sig)
    k = n // 5
    lo, hi = order[:k], order[-k:]
    r = ret.copy()
    if delta:
        r[hi] += delta / 2
        r[lo] -= delta / 2
    return r[hi].mean() - r[lo].mean()


def summarize(spreads_by_ym):
    ym = sorted(spreads_by_ym)
    flat = np.array([spreads_by_ym[k] for k in ym])
    mu, sd = flat.mean(), flat.std(ddof=1)
    t_n = mu / (sd / math.sqrt(len(flat))) if sd > 0 else 0.0
    years = {}
    for (y, _), v in spreads_by_ym.items():
        years.setdefault(y, []).append(v)
    yearly = np.array([np.mean(v) for v in years.values()])
    t_y = yearly.mean() / (yearly.std(ddof=1) / math.sqrt(len(yearly))) if len(yearly) > 2 and yearly.std(ddof=1) > 0 else 0.0
    return mu * 100, t_n, t_y, len(flat)


def main():
    secs = build_cross_sections(True)
    secs_u = build_cross_sections(False)
    print(f"przekrojów miesięcznych: {len(secs)} | spółek w przekroju (mediana): {int(np.median([len(s[1]) for s in secs]))}")
    periods = {"2006-2008": (2006, 2008), "2009-2019": (2009, 2019), "2020-2026": (2020, 2026), "cały": (2000, 2030)}
    result = {"_filtr": filters.FILTR_GLOWNY, "momentum": {}, "momentum_bez_filtra": {}, "placebo": {}, "moc": {}}
    mu_u, tn_u, ty_u, n_u = summarize({ym: quint_spread(mom, ret) for ym, mom, ret in secs_u})
    result["momentum_bez_filtra"]["cały"] = {"Q5-Q1_pp_mies": round(mu_u, 3), "t_naiwny": round(tn_u, 2), "t_roczny": round(ty_u, 2), "miesiecy": n_u}
    for name, (a, b) in periods.items():
        sub = {ym: quint_spread(mom, ret) for ym, mom, ret in secs if a <= ym[0] <= b}
        if len(sub) >= 12:
            mu, tn, ty, n = summarize(sub)
            result["momentum"][name] = {"Q5-Q1_pp_mies": round(mu, 3), "t_naiwny": round(tn, 2), "t_roczny": round(ty, 2), "miesiecy": n}
            print(f"momentum {name}: Q5-Q1 {mu:.2f} pp/mies, t_nai {tn:.2f}, t_rok {ty:.2f}, n={n}")
    # placebo i moc na okresie 2009-2019 (120 miesięcy, jak najmniejsza próba testowa)
    sub_secs = [(ym, mom, ret) for ym, mom, ret in secs if 2009 <= ym[0] <= 2019]
    for delta in (0.0, 0.0025, 0.005, 0.01):
        ts_n, ts_y = [], []
        for _ in range(300):
            spreads = {ym: quint_spread(RNG.random(len(mom)), ret, delta) for ym, mom, ret in sub_secs}
            _, tn, ty, _ = summarize(spreads)
            ts_n.append(tn)
            ts_y.append(ty)
        ts_n, ts_y = np.array(ts_n), np.array(ts_y)
        res = {"delta_pp": delta * 100, "wykrycia_|t_nai|>2": round(float((abs(ts_n) > 2).mean()), 3),
               "wykrycia_|t_rok|>2": round(float((abs(ts_y) > 2).mean()), 3),
               "srednie_t_nai": round(float(ts_n.mean()), 2)}
        key = "placebo" if delta == 0 else "moc"
        result[key][str(delta * 100)] = res
        print(key, res)
    (m.ROOT / "data" / "calibration_momentum.json").write_text(json.dumps(result, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
