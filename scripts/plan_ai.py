#!/usr/bin/env python3
"""Plan kwot, opcja 1 (18.12.2026): 100% spółek, AI. Źródła: rotacja B (XTB_EUR: LRCX, AMAT, ASM, ASML, SK Hynix; XTB_PLN: GOOGL),
V na BOS IKE (0% Belki), slot 7 000 USD (XTB_USD). Cele po równo: PENG, KLAC, NVDA [ZAŁOŻENIE: równe wagi].
KLAC warunkowo (H5 „nie wiem”): wariant bez KLAC dzieli na PENG/NVDA. Ceny zamknięcia 17.12 (Yahoo, cache), NBP 245/A.
Koszty: FX XTB 0,5% przy zmianie waluty [CYTOWANE: koszty_netto.py]; BOS IKE prowizja 0,29% min 4 USD, tylko całe akcje [CYTOWANE: config].
Wyjście: data/views/plan_ai.json + tabela.
"""
import json
import math
import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import update_valuations as uv  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
KURS = {"PLN": 1.0, "USD": 4.1587, "EUR": 4.4504}
FX, IKE_PROW, IKE_MIN = 0.005, 0.0029, 4.0
B_EUR = ["LRCX", "AMAT", "ASM", "ASML", "000660.KS"]


def plan(cele):
    cfg = yaml.safe_load((ROOT / "config/portfolio.yaml").read_text())
    poz = cfg["pozycje"]
    eur = sum(p["wartosc"] for p in poz if p["konto"] == "XTB_EUR" and p["ticker"] in B_EUR)
    googl = next(p["wartosc"] for p in poz if p["konto"] == "XTB_PLN" and p["ticker"] == "GOOGL")
    v = next(p["wartosc"] for p in poz if p["konto"] == "BOS_IKE_USD" and p["ticker"] == "V")
    ceny = {t: uv.close(t)[0] for t in cele}
    zrodla = [("XTB_EUR", "EUR", eur, FX), ("XTB_PLN", "PLN", googl, FX), ("XTB_USD", "USD", 7000.0, 0.0)]
    wiersze = []
    for konto, wal, kw, fx in zrodla:
        netto = kw * (1 - fx)
        for t in cele:
            usd = netto / len(cele) * KURS[wal] / KURS["USD"]
            wiersze.append({"konto": konto, "zrodlo_waluta": wal, "spolka": t, "kwota": round(netto / len(cele), 2),
                            "usd": round(usd, 2), "akcji_ok": round(usd / ceny[t], 3)})
    # IKE: całe akcje, V -> cele
    v_net = v - max(IKE_MIN, IKE_PROW * v)
    ike = {}
    reszta = v_net
    for t in sorted(cele, key=lambda t: -ceny[t]):
        n = math.floor(v_net / len(cele) / (ceny[t] * (1 + IKE_PROW)))
        ike[t] = n
        reszta -= n * ceny[t] * (1 + IKE_PROW)
    for t in sorted(cele, key=lambda t: ceny[t]):  # dopełnij najtańszą
        while reszta >= ceny[t] * (1 + IKE_PROW) + IKE_MIN:
            ike[t] += 1; reszta -= ceny[t] * (1 + IKE_PROW)
    suma_pln = {t: round(sum(w["usd"] for w in wiersze if w["spolka"] == t) * KURS["USD"] + ike[t] * ceny[t] * KURS["USD"]) for t in cele}
    return {"cele": cele, "ceny_usd_17_12": {t: round(c, 2) for t, c in ceny.items()}, "xtb": wiersze,
            "ike_v_netto_usd": round(v_net, 2), "ike_akcje": ike, "ike_gotowka_reszta_usd": round(reszta, 2),
            "suma_na_spolke_pln": suma_pln}


def main():
    res = {"z_KLAC": plan(["PENG", "KLAC", "NVDA"]), "bez_KLAC": plan(["PENG", "NVDA"])}
    (ROOT / "data/views/plan_ai.json").write_text(json.dumps(res, ensure_ascii=False, indent=1))
    for k, r in res.items():
        print("==", k, "ceny", r["ceny_usd_17_12"])
        for w in r["xtb"]:
            print(f"  {w['konto']:8s} {w['spolka']:5s} {w['kwota']:>10} {w['zrodlo_waluta']} = {w['usd']:>9} USD ≈ {w['akcji_ok']} akcji")
        print("  IKE (V netto", r["ike_v_netto_usd"], "USD):", r["ike_akcje"], "reszta", r["ike_gotowka_reszta_usd"], "USD")
        print("  suma PLN na spółkę:", r["suma_na_spolke_pln"])


if __name__ == "__main__":
    main()
