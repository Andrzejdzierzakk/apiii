#!/usr/bin/env python3
"""Analiza wrażliwości na przeżywalność (brak cen spółek zdelistowanych).

Z ramek XBRL (StockholdersEquity, koniec grudnia) liczy roczny odsetek firm, które znikają z ramek w ciągu 2 lat.
Zniknięcie NIE jest równe delistingowi z przyczyn wynikowych (fuzje, wyrejestrowania), więc to górne ograniczenie.

Dla założonej konwencji zwrotu przy delistingu (L), udziału delistingów wynikowych (f) i względnego ryzyka grupy Q5
(k = ryzyko delistingu Q5 / średnie) liczy spadek rocznego zwrotu Q5, a stąd spadek spreadu Q5-Q1.
Wynik porównuje się ze spreadem z bm_test_v2 po jego przeliczeniu.

[ZAŁOŻENIE] L = -30% i -100% to konwencje z literatury (Shumway 1997), źródło nie otwarte w tej sesji.
Użycie: python3 -I scripts/delist_sensitivity.py
"""
import json
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FR = ROOT / "data" / "cache" / date.today().isoformat() / "sec_frames"


def ciks(y):
    f = FR / f"StockholdersEquity_{y}.json"
    if not f.exists():
        return None
    return {int(r["cik"]) for r in json.loads(f.read_text(encoding="utf-8")).get("data", [])}


def main():
    rates = {}
    for y in range(2009, 2024):
        a, b = ciks(y), ciks(y + 2)
        if a is None or b is None:
            continue
        rates[y] = round(len(a - b) / len(a) / 2, 4)  # na rok, średnio z 2 lat
    avg = sum(rates.values()) / len(rates)
    print("roczny odsetek znikających z ramek (średnio z 2 lat), po latach:", rates)
    print(f"średnia: {avg:.3%} rocznie")
    print("\nSpadek rocznego zwrotu Q5 (pp) = srednia_znikania * k * f * |L|; spread Q5-Q1 maleje o tyle samo (Q1: k=1)")
    print("k=Q5/średnia  f=udział delistingów wynikowych  L=zwrot przy delistingu  -> spadek spreadu (pp/rok)")
    for k in (1, 2, 3):
        for f in (0.25, 0.5, 1.0):
            for L in (-0.30, -1.0):
                drag_q5 = avg * k * f * abs(L) * 100
                drag_q1 = avg * 1 * f * abs(L) * 100
                print(f"k={k}  f={f:.2f}  L={L:+.0%}  -> {drag_q5 - drag_q1:5.1f} pp/rok")


if __name__ == "__main__":
    main()
