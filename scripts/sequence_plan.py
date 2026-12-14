#!/usr/bin/env python3
"""Sekwencja ruchów XII 2026 – I 2027 (sekcja 9): udział semi, limit 15% i tarcza po każdym kroku.
Wejście: config/portfolio.yaml, data/execution_plan.json (koszyk CTLH), data/screen_latest.json.
Użycie: python scripts/sequence_plan.py --cel AMAT --obserwacja ASML
"""
import argparse
import json
from pathlib import Path

import yaml

R = Path(__file__).resolve().parent.parent
LIM, PROG = 0.15, 0.65


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cel", default="AMAT")
    ap.add_argument("--obserwacja", default="ASML")
    a = ap.parse_args()
    cfg = yaml.safe_load((R / "config/portfolio.yaml").read_text())
    ex = json.loads((R / "data/execution_plan.json").read_text())
    scr = json.loads((R / "data/screen_latest.json").read_text())
    S = cfg["podsumowanie"]
    usd = scr["kursy"]["usd"]
    total = S["wartosc_portfela_pln"]
    semi = S["wartosc_polprzewodnikow_pln"]
    expo = dict(scr["portfel"]["ekspozycja_pln"])
    slot_pln = S["wolne_usd"] / S["liczba_slotow_na_7000_usd"] * usd
    steps = []

    def snap(name, okno, opis, tot):
        steps.append({"krok": name, "okno": okno, "opis": opis, "udzial_semi_pct": round(semi / tot * 100, 1),
                      f"udzial_{a.cel}_pct": round(expo.get(a.cel, 0) / tot * 100, 1),
                      f"udzial_{a.obserwacja}_pct": round(expo.get(a.obserwacja, 0) / tot * 100, 1),
                      "max_udzial_jednej_pct": round(max(expo.values()) / tot * 100, 1), "max_spolka": max(expo, key=expo.get)})

    snap("S0 stan", "dziś", "stan wyjściowy", total)
    # S1: zamknięcie koszyka CTLH (wszystkie linie semi) -> gotówka
    sold = 0.0
    for b in ex["koszyk"]:
        v = b["wartosc_zamykana_pln"] or 0
        expo[b["ticker"]] = expo.get(b["ticker"], 0) - v
        sold += v
    semi -= sold
    snap("S1 CTLH", "21–23.12 (po OpEx 18.12 i rekonstytucji NDX 21.12); twardy termin UE 29.12, USA 30.12",
         f"zamknięcie koszyka: strata {ex['suma_strat_koszyka_pln']} PLN, tarcza ≈{ex['tarcza_pln']} PLN, wpływy {round(sold)} PLN", total)
    # S2: slot 1 z 7 000 USD w cel (z limitem 15%)
    room = LIM * total - expo.get(a.cel, 0)
    s1 = min(slot_pln, room)
    expo[a.cel] = expo.get(a.cel, 0) + s1
    semi += s1
    snap("S2 slot 1", "22–23.12 lub 28–30.12, zlecenia z limitem, nie w pierwszych 30 min", f"{a.cel}: {round(s1)} PLN ≈ {round(s1 / usd)} USD z XTB_USD (bez FX)", total)
    room2 = LIM * total - expo.get(a.cel, 0)
    # S3: slot 2 — warunkowo: obserwacja (wyzwalacz) albo cel do limitu
    room_obs = LIM * total - expo.get(a.obserwacja, 0)
    s2_obs = min(slot_pln, room_obs)
    s2_cel = min(slot_pln, room2)
    steps.append({"krok": "S3 slot 2 (warunkowy)", "okno": "po wynikach TSMC (ok. 14–21.01.2027)",
                  "opis": f"wariant A: {a.obserwacja} {round(s2_obs)} PLN, jeśli spadek ≥15%/20 sesji przy czystym H5 albo VIX>25 w 2 źródłach; wariant B: {a.cel} tylko do limitu 15% = {round(max(s2_cel, 0))} PLN ≈ {round(max(s2_cel, 0) / usd)} USD; wariant C: poza semi",
                  "udzial_semi_po_A_pct": round((semi + s2_obs) / total * 100, 1), f"udzial_{a.cel}_po_B_pct": round((expo[a.cel] + max(s2_cel, 0)) / total * 100, 1)})
    # S4: transza +10 000 PLN
    tot4 = total + S["planowana_gotowka_za_2_tyg_pln"]
    room_semi = PROG * tot4 - (semi + s2_obs)
    steps.append({"krok": "S4 +10 000 PLN", "okno": "≈28.12–04.01 wpływ; użycie po TSMC i przed wynikami ASML/LRCX (ok. 27–28.01)",
                  "opis": f"zapas do progu 65% po wariancie A: {round(room_semi)} PLN; wpływy z CTLH {round(sold)} PLN pozostają poza semi do wyzwalaczy [ZAŁOŻENIE]",
                  "udzial_semi_jesli_calosc_poza_semi_pct": round((semi + s2_obs) / tot4 * 100, 1)})
    out = {"cel": a.cel, "obserwacja": a.obserwacja, "slot_pln": round(slot_pln), "kroki": steps}
    (R / "data/sequence_plan.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
    for s in steps:
        print(json.dumps(s, ensure_ascii=False))


if __name__ == "__main__":
    main()
