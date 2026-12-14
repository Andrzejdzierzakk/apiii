#!/usr/bin/env python3
"""Moment wejścia po przecenie semi: backtest reguł wejścia na ^SOX (od 1994) + sezonowość grudzień/styczeń.
Sygnał: spadek od szczytu 52t <= -30% i zwrot 20 s <= -15% (pierwszy dzień, potem przerwa 40 s).
Reguły: natychmiast (t+1), czekanie 5/10 s, pierwsze zamknięcie > EMA10 (max 30 s), 3 transze (t+1, t+10, t+20).
Wszystkie reguły mierzone do wspólnego końca t+80 sesji → porównywalne. Wynik: data/entry_timing.json.
"""
import json
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd
import yfinance as yf

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / "data" / "cache" / date.today().isoformat()
CACHE.mkdir(parents=True, exist_ok=True)
END = 80


def load(t):
    f = CACHE / f"timing_{t.replace('^', '')}.pkl"
    if not f.exists():
        yf.download(t, period="max", progress=False, auto_adjust=True)["Close"].squeeze().dropna().to_pickle(f)
    s = pd.read_pickle(f)
    return s[s.index.date < date.today()]


def signals(c):
    dd = c / c.rolling(252, min_periods=200).max() - 1
    r20 = c.pct_change(20)
    raw = c.index[(dd <= -0.30) & (r20 <= -0.15)]
    out, last = [], None
    for d in raw:
        i = c.index.get_loc(d)
        if last is None or i - last > 40:
            out.append(i)
            last = i
    return out, dd, r20


def rules(c, i):
    n = len(c)
    if i + END >= n:
        return None
    end = c.iloc[i + END]
    ema10 = c.ewm(span=10, adjust=False).mean()
    res = {}
    for name, k in (("natychmiast", 1), ("czekaj_5s", 5), ("czekaj_10s", 10), ("czekaj_20s", 20)):
        res[name] = end / c.iloc[i + k] - 1
    k = next((j for j in range(1, 31) if c.iloc[i + j] > ema10.iloc[i + j]), 30)
    res["pierwsze_zamkniecie_nad_EMA10"] = end / c.iloc[i + k] - 1
    res["dni_do_EMA10"] = k
    res["3_transze_t1_t10_t20"] = float(np.mean([end / c.iloc[i + j] - 1 for j in (1, 10, 20)]))
    res["min_po_sygnale_20s"] = c.iloc[i + 1:i + 21].min() / c.iloc[i + 1] - 1
    res["dolek_dzien"] = int(np.argmin(c.iloc[i + 1:i + 41].values)) + 1
    return res


def seasonality(c):
    rows = []
    for y in range(c.index[0].year, c.index[-1].year):
        def ret(a, b):
            s = c[(c.index >= pd.Timestamp(a)) & (c.index <= pd.Timestamp(b))]
            return float(s.iloc[-1] / s.iloc[0] - 1) if len(s) > 3 else None
        rows.append({"rok": y, "15-31.12": ret(f"{y}-12-14", f"{y}-12-31"), "2-31.01": ret(f"{y}-12-31", f"{y + 1}-01-31"),
                     "15.12-15.01": ret(f"{y}-12-14", f"{y + 1}-01-15")})
    df = pd.DataFrame(rows)
    return {k: {"srednia": round(df[k].mean(), 4), "mediana": round(df[k].median(), 4), "trafnosc_plus": round((df[k] > 0).mean(), 3), "n": int(df[k].notna().sum())}
            for k in ("15-31.12", "2-31.01", "15.12-15.01")}


def main():
    out = {"data": date.today().isoformat()}
    for t in ("^SOX", "SMH"):
        c = load(t)
        sig, dd, r20 = signals(c)
        rows = [dict(data=str(c.index[i].date()), **r) for i in sig if (r := rules(c, i))]
        df = pd.DataFrame(rows)
        keys = ["natychmiast", "czekaj_5s", "czekaj_10s", "czekaj_20s", "pierwsze_zamkniecie_nad_EMA10", "3_transze_t1_t10_t20"]
        out[t] = {"od": str(c.index[0].date()), "n_sygnalow": len(df),
                  "reguly_do_t80": {k: {"srednia": round(df[k].mean(), 4), "mediana": round(df[k].median(), 4), "trafnosc_plus": round((df[k] > 0).mean(), 3)} for k in keys},
                  "sredni_dolek_po_sygnale_20s": round(df["min_po_sygnale_20s"].mean(), 4),
                  "mediana_dnia_dolka_40s": float(df["dolek_dzien"].median()),
                  "sygnaly": rows,
                  "dzis": {"sesja": str(c.index[-1].date()), "od_szczytu_52t": round(float(dd.iloc[-1]), 4), "zwrot_20s": round(float(r20.iloc[-1]), 4),
                           "ostatni_sygnal": str(c.index[sig[-1]].date()) if sig else None,
                           "sesji_od_ostatniego_sygnalu": len(c) - 1 - sig[-1] if sig else None,
                           "ema10": round(float(c.ewm(span=10, adjust=False).mean().iloc[-1]), 2), "cena": round(float(c.iloc[-1]), 2)},
                  "sezonowosc": seasonality(c)}
    (ROOT / "data" / "entry_timing.json").write_text(json.dumps(out, indent=1, ensure_ascii=False, default=str))
    for t in ("^SOX", "SMH"):
        o = out[t]
        print(t, o["od"], "n", o["n_sygnalow"], "dołek20", o["sredni_dolek_po_sygnale_20s"], "dzień dołka", o["mediana_dnia_dolka_40s"])
        for k, v in o["reguly_do_t80"].items():
            print("  ", k, v)
        print("  dziś", o["dzis"])
        print("  sezon", o["sezonowosc"])


if __name__ == "__main__":
    main()
