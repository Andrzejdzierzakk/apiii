#!/usr/bin/env python3
"""Walidacja zewnętrzna z danymi JKP (Jensen-Kelly-Pedersen 2023): czynniki kompozytu na USA, rynkach rozwiniętych, wschodzących i świecie bez USA.

PLAN (zapisany przed uruchomieniem; kalibracja/prior, NIE próba wyboru spółek; nie zwiększa licznika prób):
 - serie miesięczne ret (long-short, już ze znakiem wg literatury: direction) dla be_me (wartość), gp_at (rentowność), at_gr1 (wzrost aktywów),
   chcsho_12m (emisja netto), ret_12_1 (momentum) oraz „JKP-kompozyt" = średnia tych pięciu serii (równe wagi) w każdym regionie;
 - okna: pełne, do 2004, 2005-2025, 2009-07..2025-06 (okno testów B/M), 2016-2025 (ostatnie 10 lat), 2021-2025 (ostatnie 5 lat);
 - statystyki: średnia miesięczna (%), t Newey-West(12), MDE 80%; dodatkowo średnia z wagami czasowymi 1,0 / 0,6 / 0,3 (<=5 lat / 5-10 lat / starsze względem 2025-12);
 - porównanie z wynikami własnymi tylko co do znaku i rzędu wielkości (JKP: portfele ważone kapitalizacją z ograniczeniem wag, my: rangi równoważone).
Wynik: data/jkp_check.json, raport reports/2026-12-15-walidacja-jkp.md.
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bm_test_20y as m  # noqa: E402
import fm_test as fm  # noqa: E402
import kompozyt_test as kt  # noqa: E402

REGIONY = ["usa", "developed", "emerging", "world_ex_us"]
SKLADNIKI = ["be_me", "gp_at", "at_gr1", "chcsho_12m", "ret_12_1"]
DIR = m.CACHE / "jkp"
REF = pd.Timestamp("2025-12-31")
OKNA = {"pelne": ("1900-01-01", "2100-01-01"), "do_2004": ("1900-01-01", "2004-12-31"), "2005_2025": ("2005-01-01", "2025-12-31"),
        "okno_BM_2009_2025": ("2009-07-01", "2025-06-30"), "ostatnie_10_lat": ("2016-01-01", "2025-12-31"), "ostatnie_5_lat": ("2021-01-01", "2025-12-31")}


def waga(d):
    wiek = (REF.year - d.year) + (REF.month - d.month) / 12.0
    return 1.0 if wiek <= 5 else (0.6 if wiek <= 10 else 0.3)


def serie_regionu(r):
    out = {}
    for n in SKLADNIKI:
        d = pd.read_parquet(DIR / f"{r}__{n}.parquet")
        d["date"] = pd.to_datetime(d["date"])
        out[n] = d.set_index("date")["ret"]
    df = pd.DataFrame(out).dropna()
    df["JKP_kompozyt"] = df[SKLADNIKI].mean(axis=1)
    return df


def policz(s, a, b):
    s = s.loc[(s.index >= pd.Timestamp(a)) & (s.index <= pd.Timestamp(b))]
    if len(s) < 30:
        return None
    st = fm.nw(s.values)
    seria = [(d.year, float(v), waga(d)) for d, v in s.items()]
    sw = kt.statystyki_wazone(seria, 1900, 2100)
    return {"od": str(s.index[0].date()), "do": str(s.index[-1].date()), "miesiecy": st["T"], "srednia_pct_mies": round(st["srednia"] * 100, 3),
            "t_NW": round(st["t"], 2), "MDE_pct_mies": round(2.8016 * st["se"] * 100, 3),
            "srednia_wazona_pct_mies": sw["srednia_mies_pp"] if sw else None, "t_NW_wazone": sw["t_NW"] if sw else None}


def main():
    out = {}
    for r in REGIONY:
        df = serie_regionu(r)
        out[r] = {n: {ok: policz(df[n], *ab) for ok, ab in OKNA.items()} for n in SKLADNIKI + ["JKP_kompozyt"]}
    (m.ROOT / "data" / "jkp_check.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    for r, res in out.items():
        print("==", r)
        for n, per in res.items():
            print(f"  {n:13s}", " | ".join(f"{k}: {v['srednia_pct_mies']:+.2f}% t={v['t_NW']}" for k, v in per.items() if v and k in ("pelne", "2005_2025", "okno_BM_2009_2025", "ostatnie_5_lat")),
                  "| wazone(2005-2025):", per["pelne"]["srednia_wazona_pct_mies"] if per["pelne"] else None)


if __name__ == "__main__":
    main()
