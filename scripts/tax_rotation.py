#!/usr/bin/env python3
"""Koszyk strat pod Belkę (XTB): które linie zamknąć, by zebrać cel_strat_pln przy najmniejszej nadwyżce.
Strata linii: partie_stratne_pln (konta PLN) lub zysk_niezrealizowany × kurs NBP (konta EUR/USD).
Kursy: NBP tabela A, ostatni dostępny dzień (api.nbp.pl); PIT-8C liczy kurs z dnia poprzedzającego transakcję,
więc wynik jest szacunkiem. Flagi: FIFO (linia ma partie zyskowne i stratne — XTB sprzedaje od najstarszej),
GAAR (spółka w top10 modelu v3 → odkupienie tego samego tickera wygląda na sztuczną transakcję, art. 119a).
Wyjście: data/tax_rotation.json."""
import itertools
import json
from pathlib import Path

import requests
import yaml

ROOT = Path(__file__).resolve().parent.parent
cfg = yaml.safe_load((ROOT / "config" / "portfolio.yaml").read_text())
TARGET = cfg["podsumowanie"]["cel_strat_pln"]
nbp = {c: requests.get(f"https://api.nbp.pl/api/exchangerates/rates/a/{c}/?format=json", timeout=20).json()["rates"][0]
       for c in ("usd", "eur")}
kurs = {"PLN": 1.0, "USD": nbp["usd"]["mid"], "EUR": nbp["eur"]["mid"]}
top10 = {r["t"] for r in json.loads((ROOT / "data" / "model_v3_today.json").read_text())["ranking_v3"][:10]}

lines = []
for p in cfg["pozycje"]:
    if not p["konto"].startswith("XTB"):
        continue
    loss = p.get("partie_stratne_pln") or (p["zysk_niezrealizowany"] * kurs[p["waluta_wartosci"]]
                                           if p["zysk_niezrealizowany"] < 0 else 0)
    if loss >= 0:
        continue
    lines.append({"id": f"{p['ticker']}|{p['konto']}|{p['waluta_notowania']}", "strata_pln": round(-loss, 2),
                  "fifo_ryzyko": "partie_stratne_pln" in p and abs(p["partie_stratne_pln"] - p["zysk_niezrealizowany"]) > 1,
                  "gaar_flaga": p["ticker"] in top10})

combos = []
for k in range(1, len(lines) + 1):
    for c in itertools.combinations(lines, k):
        s = sum(x["strata_pln"] for x in c)
        if s >= TARGET:
            combos.append({"sklad": [x["id"] for x in c], "strata_pln": round(s), "nadwyzka_pln": round(s - TARGET),
                           "flagi": sorted({f for x in c for f in ("FIFO", "GAAR") if x[f.lower() + ("_ryzyko" if f == "FIFO" else "_flaga")]})})
combos.sort(key=lambda x: (len(x["flagi"]), x["nadwyzka_pln"]))
res = {"cel_strat_pln": TARGET, "belka_zbita_pln": round(0.19 * TARGET), "kursy_nbp": {c: [v["effectiveDate"], v["mid"]] for c, v in nbp.items()},
       "linie_stratne": lines, "suma_dostepna_pln": round(sum(x["strata_pln"] for x in lines)), "top_kombinacje": combos[:10],
       "uwaga": "nadwyżka nie przepada: strata przechodzi na 5 lat (maks. 50% rocznie); częściowe zamknięcie ostatniej linii zmniejsza nadwyżkę"}
(ROOT / "data" / "tax_rotation.json").write_text(json.dumps(res, indent=1, ensure_ascii=False))
print("cel", TARGET, "dostępne", res["suma_dostepna_pln"], "NBP", res["kursy_nbp"])
for c in combos[:5]:
    print(c["strata_pln"], "+", c["nadwyzka_pln"], c["flagi"], c["sklad"])
