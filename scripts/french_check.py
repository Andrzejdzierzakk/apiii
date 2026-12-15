#!/usr/bin/env python3
"""Zewnętrzna walidacja i premie czynnikowe z Kenneth French Data Library (kalibracja, nie próba wyboru spółek).

PLAN (zapisany przed uruchomieniem): dla Mkt-RF, SMB, HML, RMW, CMA, MOM liczymy średnią miesięczną (%), t Newey-West(12) i MDE 80%
w okresach: pełny, przed 2005, 2005-2026, oraz okno naszych testów B/M (2009-07..2025-06). Rynki: USA (od 1963; MOM od 1927),
Developed (od 1990), Emerging (od 1989). Porównanie: znak i rząd wielkości HML w oknie 2009-2025 vs nasze B/M
(FM nachylenie +0,007 pp, kwintyle szerokie +0,07 pp); MOM 2005-2026 vs nasze momentum na całym rynku (+0,18 pp).
Uwaga metodyczna: czynniki Frencha to portfele ważone kapitalizacją 2x3, nasze to kwintyle równoważone; porównanie dotyczy znaku i skali.
Źródło: mba.tuck.dartmouth.edu (pliki w data/cache/2026-12-15/french). Wynik: data/french_check.json.
"""
import json
import math
import zipfile
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
DIR = ROOT / "data" / "cache" / "2026-12-15" / "french"


def czytaj(zipname):
    z = zipfile.ZipFile(DIR / zipname)
    lines = z.read(z.namelist()[0]).decode("latin-1").splitlines()
    head, rows = None, {}
    for l in lines:
        parts = [p.strip() for p in l.split(",")]
        if head is None and len(parts) > 1 and parts[0] == "" and any(p for p in parts[1:]):
            head = parts[1:]
            continue
        if head and len(parts[0]) == 6 and parts[0].isdigit():
            rows[int(parts[0])] = [float(x) for x in parts[1:1 + len(head)]]
        elif head and rows and (not parts[0] or not parts[0].isdigit()):
            break   # koniec sekcji miesięcznej
    return head, rows


def nw(x, lag=12):
    x = np.asarray(x, float)
    T = len(x)
    mu = x.mean()
    e = x - mu
    s = (e * e).sum() / T
    for l in range(1, lag + 1):
        s += 2 * (1 - l / (lag + 1)) * (e[l:] * e[:-l]).sum() / T
    se = math.sqrt(s / T)
    return {"srednia_pct_mies": round(mu, 3), "t_NW": round(mu / se, 2), "MDE_pct_mies": round(2.8016 * se, 3), "miesiecy": T}


OKRESY = {"pelny": (0, 999999), "przed_2005": (0, 200412), "2005_2026": (200501, 999999), "okno_BM_2009_2025": (200907, 202506)}


def main():
    out = {}
    for rynek, f5, fm in (("USA", "F-F_Research_Data_5_Factors_2x3_CSV.zip", "F-F_Momentum_Factor_CSV.zip"),
                          ("Developed", "Developed_5_Factors_CSV.zip", "Developed_Mom_Factor_CSV.zip"),
                          ("Emerging", "Emerging_5_Factors_CSV.zip", None)):
        h, r = czytaj(f5)
        series = {name: {d: v[i] for d, v in r.items()} for i, name in enumerate(h) if name != "RF"}
        if fm:
            hm, rm = czytaj(fm)
            series["MOM"] = {d: v[0] for d, v in rm.items()}
        res = {}
        for name, ser in series.items():
            res[name] = {}
            for okres, (a, b) in OKRESY.items():
                vals = [v for d, v in sorted(ser.items()) if a <= d <= b and v > -99]
                if len(vals) >= 24:
                    res[name][okres] = nw(vals)
                    res[name][okres]["od_do"] = [min(d for d in ser if a <= d <= b), max(d for d in ser if a <= d <= b)]
        out[rynek] = res
    (ROOT / "data" / "french_check.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    for rynek, res in out.items():
        print("==", rynek)
        for name, per in res.items():
            print("  ", name, " | ".join(f"{k}: {v['srednia_pct_mies']:+.2f}% t={v['t_NW']} MDE={v['MDE_pct_mies']} ({v['od_do'][0]}-{v['od_do'][1]})" for k, v in per.items()))


if __name__ == "__main__":
    main()
