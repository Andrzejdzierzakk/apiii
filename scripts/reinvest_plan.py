#!/usr/bin/env python3
"""Plan kwot: rotacja (kombinacja 1 z data/tax_rotation.json) + reinwestycja wg reports/2026-12-18-strategia-55.md.
Wartości linii z config/portfolio.yaml [ZAŁOŻENIE: wyceny z dnia aktualizacji configu, nie z dziś], kursy NBP z tax_rotation.json.
Podział [ZAŁOŻENIE]: RDZEN (UCITS ETF semi) 60%, PRZECHYLENIE 40% po równo NXPI/TXN/PENG (górny kwintyl v5, brak weta H5),
bez ponownego otwarcia zamykanych instrumentów (GAAR). FX XTB 0,5% przy zmianie waluty [CYTOWANE: koszty_netto.py].
Wyjście: data/views/reinvest_plan.json + tabela.
"""
import json
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
import argparse
TILT = ["NXPI", "TXN", "PENG"]
B_SKLAD = ["LRCX|XTB_EUR|EUR", "AMAT|XTB_EUR|EUR", "ASM|XTB_EUR|EUR", "ASML|XTB_EUR|EUR", "000660.KS|XTB_EUR|EUR", "GOOGL|XTB_PLN|USD"]
FX = 0.005


def main(rdzen=0.60, sklad=None):
    RDZEN = rdzen
    cfg = yaml.safe_load((ROOT / "config/portfolio.yaml").read_text())
    tr = json.loads((ROOT / "data/tax_rotation.json").read_text())
    kurs = {"PLN": 1.0, "USD": tr["kursy_nbp"]["usd"][1], "EUR": tr["kursy_nbp"]["eur"][1]}
    komb = tr["top_kombinacje"][0]
    ids = sklad or komb["sklad"]
    linie, wplywy = [], {}
    for p in cfg["pozycje"]:
        lid = f"{p['ticker']}|{p['konto']}|{p['waluta_notowania']}"
        if lid in ids:
            v = p["wartosc"]; w = p["waluta_wartosci"]
            linie.append({"linia": lid, "wartosc": v, "waluta": w, "pln": round(v * kurs[w], 2)})
            wplywy[(p["konto"], w)] = wplywy.get((p["konto"], w), 0) + v
    plan = []
    for (konto, w), v in wplywy.items():
        rdzen = v * RDZEN
        reszta = v - rdzen
        # przechylenie w USD: koszt FX, jeśli konto nie jest USD
        fx = FX if w != "USD" else 0.0
        na_spolke = reszta * (1 - fx) / len(TILT)
        plan.append({"konto": konto, "waluta": w, "wplyw": round(v, 2), "rdzen_ETF": round(rdzen, 2),
                     "przechylenie_na_spolke": {t: round(na_spolke, 2) for t in TILT}, "koszt_fx": round(reszta * fx, 2),
                     "wplyw_pln": round(v * kurs[w], 2)})
    slot = {"konto": cfg["podsumowanie"].get("konto_dla_7000_usd"), "waluta": "USD", "wplyw": 7000.0,
            "rdzen_ETF": 7000 * RDZEN, "przechylenie_na_spolke": {t: round(7000 * (1 - RDZEN) / len(TILT), 2) for t in TILT}}
    res = {"kursy": kurs, "linie_zamykane": linie, "suma_pln": round(sum(l["pln"] for l in linie), 2),
           "strata_pln": komb["strata_pln"], "plan_rotacji": plan, "slot_7000_usd": slot,
           "zalozenia": {"rdzen": RDZEN, "przechylenie": TILT, "fx": FX}}
    (ROOT / "data/views/reinvest_plan.json").write_text(json.dumps(res, ensure_ascii=False, indent=1))
    for l in linie:
        print(f"{l['linia']:24s} {l['wartosc']:10.2f} {l['waluta']}  = {l['pln']:10.2f} PLN")
    print("suma PLN", res["suma_pln"])
    for p in plan + [slot]:
        print(p["konto"], p["waluta"], "wpływ", p["wplyw"], "| ETF", round(p["rdzen_ETF"], 2), "| po", p["przechylenie_na_spolke"], "| FX", p.get("koszt_fx", 0))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--rdzen", type=float, default=0.0)
    ap.add_argument("--wariant", choices=["A", "B"], default="B")
    a = ap.parse_args()
    main(rdzen=a.rdzen, sklad=B_SKLAD if a.wariant == "B" else None)
