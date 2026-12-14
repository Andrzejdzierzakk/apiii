#!/usr/bin/env python3
"""Model v4 (14.12.2026): jedyny czynnik potwierdzony w teście szerokim EDGAR i po neutralizacji sektorowej
(Holm 0,0625 przy 26 próbach): płynność/wielkość = log średniego obrotu 20 sesji w USD (log_adv). Wyżej = lepiej.
Uniwersum: spółki SIC z data/edgar_universe.json, cena ≥ 3 USD, ADV20 ≥ 5 mln USD, ≥ 260 sesji historii
(te same filtry co w teście). Ostatnia pełna sesja = przedostatni wiersz cache (ostatni może być śródsesyjny).
Oczekiwanie [PRZETESTOWANE, 2016–2024]: górny kwintyl ≈ +1,5 pp na 60 sesji vs średnia uniwersum; w przecenach SMH
efekt nieistotny (−0,7 pp). H5 = weto; stres/H1–H4 = flagi. Wynik: data/model_v4_today.json."""
import json
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
px = pd.read_pickle(sorted((ROOT / "data" / "cache").glob("*/broad_px.pkl"))[-1])
c, v = px["c"].iloc[:-1], px["v"].iloc[:-1]
seg = {s["ticker"]: s["sic"] for s in json.loads((ROOT / "data" / "edgar_universe.json").read_text())["spolki"]}
ai = {x["ticker"]: x for x in json.loads((ROOT / "data" / "ai_scan.json").read_text())["spolki"]}
rows = []
for t in c.columns:
    s = c[t].dropna()
    if t not in seg or len(s) < 260 or s.iloc[-1] < 3 or s.index[-1] != c.index[-1]:
        continue
    adv = float((c[t] * v[t]).iloc[-20:].mean())
    if adv < 5e6:
        continue
    f = ai.get(t, {})
    alt, nd = f.get("altman"), f.get("nd_ebitda")
    rows.append({"t": t, "sic": seg.get(t), "adv20_mln_usd": round(adv / 1e6, 1), "log_adv": round(float(np.log(adv)), 3),
                 "flaga_stres": bool((alt is not None and alt < 1.81) or (nd is not None and nd > 3)) if f else None})
rows.sort(key=lambda r: -r["log_adv"])
q = int(np.ceil(len(rows) * 0.2))
for i, r in enumerate(rows, 1):
    r["poz"], r["gorny_kwintyl"] = i, i <= q
res = {"model": "v4 log_adv", "sesja": str(c.index[-1].date()), "n": len(rows), "gorny_kwintyl_n": q, "ranking": rows}
(ROOT / "data" / "model_v4_today.json").write_text(json.dumps(res, indent=1, ensure_ascii=False))
print(res["sesja"], "n", len(rows), "kwintyl", q)
print([(r["poz"], r["t"], r["adv20_mln_usd"]) for r in rows[:q]])
