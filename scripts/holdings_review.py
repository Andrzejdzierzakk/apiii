#!/usr/bin/env python3
"""Przegląd pozycji portfela (18.12.2026), BEZ pustych pól: wszystkie pozycje mają ocenę v5 i momentum.
Kolumny: percentyl oficjalny silnika (zamrożone rankingi forward-log, tylko spółki w uniwersum) ORAZ percentyl rozszerzony
(`holdings_v5_ext.py`: te same 4 składniki policzone z Yahoo/SEC dla każdej pozycji i ustawione w przekroju rankingu).
Różnice obu metod dla spółek z uniwersum (np. LRCX, AMZN, NVDA, MU) sięgają ok. ±15 pkt percentyla [PRZETESTOWANE] — to margines błędu rozszerzenia.
Podatek przy zamknięciu: XTB 19% od zysku (strata = oszczędność), BOS_IKE = 0. Opis, NIE test, bez nowej próby.
Wyjście: data/views/holdings_review.json + tabela markdown na stdout.
"""
import json
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
KURS = {"PLN": 1.0, "USD": 4.1587, "EUR": 4.4504}  # NBP 245/A z 17.12
RANK = json.loads((ROOT / "data/forward_log/2026-12-15-v5-cap1B.json").read_text())["ranking"]


def oficjalny(t):
    return round(100 * (1 - RANK.index(t) / len(RANK)), 1) if t in RANK else None


def main():
    cfg = yaml.safe_load((ROOT / "config/portfolio.yaml").read_text())
    ext = json.loads((ROOT / "data/views/holdings_v5_ext.json").read_text())
    out = []
    for p in cfg["pozycje"]:
        t, e = p["ticker"], ext[p["ticker"]]
        z = p["zysk_niezrealizowany"] * KURS[p["waluta_wartosci"]]
        ike = p["konto"].startswith("BOS_IKE")
        out.append({"linia": f"{t} ({p['konto']})", "ticker": t, "wartosc_pln": round(p["wartosc"] * KURS[p["waluta_wartosci"]]),
                    "zysk_pln": round(z), "podatek_pln": 0 if ike else round(0.19 * z),
                    "oficjalny_cap1B": oficjalny(t), "rozszerzony_fund": e["v5_fund (1315)"], "rozszerzony_cap1B": e["v5_cap1B (841)"],
                    "skladniki": 4 - len(e["braki"]), "braki": e["braki"],
                    "mom_12_1_pct": e["_mom_12_1_pct"], "mom_1m_pct": e["_mom_1m_pct"]})
    (ROOT / "data/views/holdings_review.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
    print("| Linia | Wartość PLN | Zysk PLN | Podatek PLN | v5 percentyl (1315 / 841; w nawiasie wynik silnika dla spółek z uniwersum) | Skł. | Mom. 12-1 | Mom. 1 mies. |")
    print("|---|---|---|---|---|---|---|---|")
    for r in sorted(out, key=lambda r: -r["rozszerzony_cap1B"]):
        print(f"| {r['linia']} | {r['wartosc_pln']:,} | {r['zysk_pln']:,} | {r['podatek_pln']:,} | "
              f"{r['rozszerzony_fund']} / {r['rozszerzony_cap1B']}{' (' + str(r['oficjalny_cap1B']) + ')' if r['oficjalny_cap1B'] else ''} | {r['skladniki']}/4 | {r['mom_12_1_pct']:+.1f}% | {r['mom_1m_pct']:+.1f}% |".replace(",", " "))


if __name__ == "__main__":
    main()
