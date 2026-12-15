#!/usr/bin/env python3
"""Wersja v2 (OSTRZEJSZA) sygnałów „tonącego statku". Importuje pomocnicze funkcje z titanic_screen.py (v1 bez zmian).

Progi v2 zapisane PRZED uruchomieniem (ZAŁOŻENIE, nie walidacja):
  F1  zysk netto < 0 w OSTATNIM roku FY ORAZ w poprzednim (2 lata, było 3),
  F2  CFO < 0 w ostatnim roku FY (było: 2 lata),
  F3  kapitał własny < 0 na koniec ostatniego roku,
  F4  przychody spadły > 10% r/r (było 20%) LUB wynik operacyjny < 0 w ostatnim roku,
  F5  zysk netto spadł o > 50% r/r (nowy sygnał),
  P5  cena ≤ 50% maksimum z 12 miesięcy (spadek ≥ 50%, było 60%).
Kandydat do przeglądu: ≥ 2 przyjęte sygnały, w tym co najmniej 1 fundamentalny (F1–F5).
Brak danej = NIE WIEM; status NIEPEŁNE DANE nigdy nie jest wynikiem czystym.

UWAGA: v2 wymyślono po obejrzeniu obecnych danych portfela. To NIE jest walidacja. Nie wolno jej nazywać
testem ani dowodem; jej wartość można ocenić dopiero na przyszłych danych (dziennik / forward-log).
Wynik: data/titanic_screen_v2.json
"""
import json
from pathlib import Path

import sys

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import titanic_screen as v1  # noqa: E402

R = Path(__file__).resolve().parent.parent
CACHE = R / "data/cache/2026-12-15"

PROG = {"spadek_przychodow": -0.10, "spadek_zysku": -0.50, "cena_udzial_szczytu": 0.50, "min_przyjetych": 2}


def ocen(ticker, cik):
    if cik is None:
        return {"ticker": ticker, "status": "NIE WIEM", "powod": "brak mapowania CIK (SEC)", "przyjete": [], "nie_wiem": ["wszystkie"], "sygnaly": {}}
    ni, cfo, eq, op, rev = v1.serie("NetIncomeLoss", cik), v1.serie("NetCashProvidedByUsedInOperatingActivities", cik), v1.serie("StockholdersEquity", cik), v1.serie("OperatingIncomeLoss", cik), v1.przychody(cik)
    lata = [max(s) for s in (ni, cfo, op, rev) if s]
    if not lata:
        return {"ticker": ticker, "cik": cik, "status": "NIE WIEM", "powod": "brak danych SEC", "przyjete": [], "nie_wiem": ["wszystkie"], "sygnaly": {}}
    ly = max(lata)
    if ly < 2025:
        return {"ticker": ticker, "cik": cik, "status": "NIE WIEM", "powod": f"dane przestarzałe (ostatni rok {ly})", "przyjete": [], "nie_wiem": ["wszystkie"], "sygnaly": {}}

    def g(s, k):
        return s.get(k)

    def f1():
        a, b = g(ni, ly), g(ni, ly - 1)
        return None if None in (a, b) else (a < 0 and b < 0)

    def f2():
        a = g(cfo, ly)
        return None if a is None else a < 0

    def f3():
        a = g(eq, ly)
        return None if a is None else a < 0

    def f4():
        r0, r1, o0 = g(rev, ly), g(rev, ly - 1), g(op, ly)
        if r0 is None or r1 is None or r1 == 0 or o0 is None:
            return None
        return (r0 / r1 - 1) < PROG["spadek_przychodow"] or o0 < 0

    def f5():
        a, b = g(ni, ly), g(ni, ly - 1)
        if a is None or b is None or b <= 0:
            return None
        return (a / b - 1) < PROG["spadek_zysku"]

    sygnaly = {"F1_zysk_netto_ujemny_2lata": f1(), "F2_CFO_ujemny_rok": f2(), "F3_kapital_wlasny_ujemny": f3(), "F4_przychody_spadek_lub_strata_operacyjna": f4(), "F5_zysk_netto_spadek_50pct": f5()}
    dd = v1.cena_dd(ticker)
    sygnaly["P5_cena_ponizej_50pct_szczytu_12m"] = None if dd is None else dd <= PROG["cena_udzial_szczytu"]

    przyjete = [k for k, v in sygnaly.items() if v is True]
    nie_wiem = [k for k, v in sygnaly.items() if v is None]
    fund = [k for k in przyjete if k[:2] in ("F1", "F2", "F3", "F4", "F5")]
    if len(przyjete) >= PROG["min_przyjetych"] and fund:
        status = "KANDYDAT DO PRZEGLĄDU"
    elif nie_wiem:
        status = "NIEPEŁNE DANE (nie oceniono w całości; NIE jest to wynik czysty)"
    else:
        status = "BEZ SYGNAŁÓW (przy pełnych danych)"
    return {"ticker": ticker, "cik": cik, "ostatni_rok_fy": ly, "status": status, "przyjete": przyjete, "nie_wiem": nie_wiem, "sygnaly": sygnaly}


def main():
    cfg = yaml.safe_load((R / "config/portfolio.yaml").read_text())
    meta = json.loads((CACHE / "sec_meta.json").read_text())
    cik_of = {}
    for c, v in meta.items():
        for tk in v.get("tickers", []):
            cik_of.setdefault(tk, int(c))
    tickers = sorted({p["ticker"] for p in cfg["pozycje"]})
    wyniki = [ocen(t, cik_of.get(t)) for t in tickers]
    out = {
        "wersja": "v2 (ostrzejsza, zdefiniowana po obejrzeniu danych; NIE walidowana)",
        "progi": PROG,
        "uwaga": "Filtr ryzyka, nie prognoza zwrotów. Kandydat = wyłącznie przegląd; sprzedaż wymaga ręcznego wpisu użytkownika.",
        "opcja_nie_robic_nic": "zawsze w rankingu: brak sprzedaży",
        "wyniki": wyniki,
    }
    (R / "data/titanic_screen_v2.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
    for w in wyniki:
        print(f"{w['ticker']:<10} {w['status']:<28} rok={w.get('ostatni_rok_fy', '-')} przyjęte={w.get('przyjete', [])} nie_wiem={len(w.get('nie_wiem', []))}")


if __name__ == "__main__":
    main()
