#!/usr/bin/env python3
"""Wiarygodność modelu bez płatnych danych (14.12.2026), testy pre-rejestrowane w data/prereg/:
1) rev_g, log_adv, dist200 na zwrotach neutralnych sektorowo (y60 minus średnia podgrupy SIC na datę),
   Holm łącznie ze wszystkimi wcześniejszymi próbami (22 test szeroki + rev_g_plynne + 3 nowe = 26).
2) Wrażliwość log_adv na brakujące spółki (117 wycofanych 2016–2025): jaka średnia nadwyżka zwrotu
   brakujących spółek (vs uniwersum, na 60 sesji) wyzerowałaby spread, przy założeniu, że wszystkie są
   poza górnym kwintylem płynności i istniały od 2016 do ostatniego raportu (zawyża k → próg zaniżony).
Wynik: data/model_reliability.json."""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import factor_tests_broad as B  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
sic = {s["ticker"]: s["sic"] for s in json.loads((ROOT / "data" / "edgar_universe.json").read_text())["spolki"]}
df = B.build()
df["sic"] = df["t"].map(sic)
for y in ("y60", "y60_res"):
    df[y + "_sek"] = df[y] - df.groupby(["data", "sic"])[y].transform("mean")
dev, hold = df[df.data < B.HOLD], df[df.data >= B.HOLD]

res = {}
for f in ("rev_g", "log_adv", "dist200"):
    res[f + "_sektor"] = {"rozwoj": B.test_factor(dev, f, "y60_sek"), "rozwoj_po_becie": B.test_factor(dev, f, "y60_res_sek"),
                          "holdout": B.test_factor(hold, f, "y60_sek")}
old = json.loads((ROOT / "data" / "factor_tests_broad.json").read_text())["czynniki"]
ps = {k: v["rozwoj_y60"]["p"] for k, v in old.items() if v.get("rozwoj_y60")}
ps["rev_g_plynne"] = json.loads((ROOT / "data" / "prereg" / "2026-12-14-rev_g_plynne_wynik.json").read_text())["dev"]["p"]
ps.update({k: v["rozwoj"]["p"] for k, v in res.items() if v["rozwoj"]})
hm = B.holm(ps)
for k, v in res.items():
    d, b, h = v["rozwoj"] or {}, v["rozwoj_po_becie"] or {}, v["holdout"] or {}
    ok = hm.get(k, 1) < 0.10 and all(np.sign(x.get("spread", 0)) == np.sign(d.get("spread", 0)) for x in (b, h)) and d.get("spread", 0) > 0
    v.update({"p_holm_26": hm.get(k), "werdykt": "DZIAŁA" if ok else "NIE DZIAŁA"})

# --- wrażliwość log_adv na brakujące spółki ---
ex = json.loads((ROOT / "data" / "edgar_wypadle_2016_2026.json").read_text())
rows = []
for d, g in dev.dropna(subset=["log_adv", "y60"]).groupby("data"):
    top = g[g.log_adv >= g.log_adv.quantile(0.8)]["y60"].mean()
    sp, n = top - g["y60"].mean(), len(g)
    k_all = sum(str(d.date()) <= x["ost_raport"] for x in ex)
    k_acq = sum(str(d.date()) <= x["ost_raport"] and x["s4_defm14a"] for x in ex)
    rows.append((sp, n, k_all, k_acq))
r = pd.DataFrame(rows, columns=["sp", "n", "k_all", "k_acq"])
be = lambda k: float((r["sp"] * (r["n"] + r[k]) / r[k].clip(lower=1)).mean())  # noqa: E731
res["log_adv_przezywalnosc"] = {"spread_dev": round(float(r.sp.mean()), 4), "sr_n_w_panelu": round(float(r.n.mean()), 1),
                                "sr_k_wycofane_zyjace": round(float(r.k_all.mean()), 1), "sr_k_z_przejeciem": round(float(r.k_acq.mean()), 1),
                                "prog_nadwyzki_wszystkie": round(be("k_all"), 4), "prog_nadwyzki_tylko_przejete": round(be("k_acq"), 4),
                                "interpretacja": "spread log_adv znika, jeśli brakujące spółki miały średnio o tyle wyższy zwrot 60 sesji niż uniwersum"}
(ROOT / "data" / "model_reliability.json").write_text(json.dumps(res, indent=1, ensure_ascii=False, default=float))
for k, v in res.items():
    print(k, json.dumps(v, ensure_ascii=False, default=float)[:330])
