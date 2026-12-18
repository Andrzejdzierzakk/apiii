#!/usr/bin/env python3
"""Opis: zwrot SMH 60 i 120 sesji po przecenie sektora (18.12.2026). NIE test czynnika, bez nowej próby.
Definicja 1 (istniejąca, backtest_model.py): SMH <= -20% od szczytu 52 t i <= -10% w 20 s, pierwszy dzień, przerwa 40 s.
Definicja 2 (stan dzisiejszy, opisowo): SMH <= -25% od szczytu 52 t ORAZ >= +15% od dołka 60 s (faza odbicia), przerwa 60 s.
Porównanie z bezwarunkową stopą bazową (wszystkie dni). Dane: Yahoo dzienne SMH (max), cache data/cache/<dziś>/quotes.
Wyjście: data/views/after_correction.json.
"""
import datetime as dt
import json
import urllib.request
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
F = ROOT / "data/cache" / dt.date.today().isoformat() / "quotes/SMH_max_daily.json"


def dane():
    if not F.exists():
        F.parent.mkdir(parents=True, exist_ok=True)
        req = urllib.request.Request("https://query1.finance.yahoo.com/v8/finance/chart/SMH?period1=946684800&period2=1797638400&interval=1d",
                                     headers={"User-Agent": "apiii-research-client generic"})
        F.write_text(urllib.request.urlopen(req, timeout=60).read().decode())
    r = json.loads(F.read_text())["chart"]["result"][0]
    x = [(dt.datetime.fromtimestamp(t, dt.timezone.utc).date().isoformat(), c)
         for t, c in zip(r["timestamp"], r["indicators"]["adjclose"][0]["adjclose"]) if c]
    return [a for a, _ in x], np.array([b for _, b in x])


def zdarzenia(c, warunek, przerwa):
    out, ost = [], -10**9
    for i in range(252, len(c)):
        if warunek(i) and i - ost >= przerwa:
            out.append(i); ost = i
    return out


def opis(c, idx, h):
    r = np.array([c[i + h] / c[i] - 1 for i in idx if i + h < len(c)])
    if len(r) == 0:
        return {"n": 0}
    return {"n": int(len(r)), "P_wzrost": round(float(np.mean(r > 0)), 3), "srednia_pct": round(100 * float(r.mean()), 1),
            "mediana_pct": round(100 * float(np.median(r)), 1), "najgorszy_pct": round(100 * float(r.min()), 1),
            "najlepszy_pct": round(100 * float(r.max()), 1)}


def main():
    d, c = dane()
    hi = np.array([c[max(0, i - 251):i + 1].max() for i in range(len(c))])
    lo60 = np.array([c[max(0, i - 59):i + 1].min() for i in range(len(c))])
    dd = c / hi - 1
    def1 = zdarzenia(c, lambda i: dd[i] <= -0.20 and c[i] / c[i - 20] - 1 <= -0.10, 40)
    def2 = zdarzenia(c, lambda i: dd[i] <= -0.25 and c[i] / lo60[i] - 1 >= 0.15, 60)
    wszystkie = list(range(252, len(c)))
    out = {"okres": [d[252], d[-1]], "dzis": {"data": d[-1], "spadek_od_szczytu_pct": round(100 * dd[-1], 1),
                                             "od_dolka_60s_pct": round(100 * (c[-1] / lo60[-1] - 1), 1)}}
    for nazwa, idx in (("bezwarunkowo", wszystkie), ("def1_przecena", def1), ("def2_jak_dzis", def2)):
        out[nazwa] = {"60s": opis(c, idx, 60), "120s": opis(c, idx, 120)}
        if nazwa != "bezwarunkowo":
            out[nazwa]["daty"] = [d[i] for i in idx]
    (ROOT / "data/views/after_correction.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
    for k in ("bezwarunkowo", "def1_przecena", "def2_jak_dzis"):
        print(k, "60s", out[k]["60s"], "| 120s", out[k]["120s"])
    print("dziś", out["dzis"], "| def2 daty", out["def2_jak_dzis"]["daty"])


if __name__ == "__main__":
    main()
