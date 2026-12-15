#!/usr/bin/env python3
"""Sygnały „tonącego statku" dla pozycji portfela — progi USTALONE Z GÓRY, bez dopasowania do zwrotów.

Każdy sygnał jest binarny i policzalny z cache (SEC frames + Yahoo). Progi to ZAŁOŻENIA projektu
(nie wyniki testu, nie optymalizacja). Kandydat do przeglądu = co najmniej 3 z 5 sygnałów PRZYJĘTYCH,
z czego co najmniej jeden fundamentalny (F1–F4). Brak danej = sygnał „NIE WIEM" (nie liczy się jako przyjęty).

Sygnały:
  F1  zysk netto < 0 w każdym z 3 ostatnich lat obrotowych,
  F2  przepływ operacyjny (CFO) < 0 w każdym z 2 ostatnich lat,
  F3  kapitał własny < 0 na koniec ostatniego roku,
  F4  przychody spadły > 20% r/r ORAZ wynik operacyjny < 0 w ostatnim roku,
  P5  cena ≤ 40% maksimum z 12 miesięcy (spadek ≥ 60%, cena Yahoo, miesięczne adjclose).

Rok obrotowy: dla każdej spółki „ostatni rok" = najpóźniejszy koniec okresu z danymi (np. FY czerwiec 2026).
Spółka, której ostatni koniec okresu jest starszy niż 2025-01-01, dostaje NIE WIEM (dane przestarzałe).

Uwaga: to filtr RYZYKA, nie prognoza zwrotów. Żaden sygnał nie był testowany jako czynnik zwrotu.
Wynik nie wykonuje transakcji: lista kandydatów wymaga ręcznego wpisu do dozwolone_do_sprzedazy.
Wynik: data/titanic_screen.json
"""
import json
from datetime import date
from pathlib import Path

import yaml

R = Path(__file__).resolve().parent.parent
CACHE = R / "data/cache/2026-12-15"
PRICE = CACHE / "yahoo_monthly_ev"
PROG_CENA = 0.40
PROG_SPADKU_PRZYCHODOW = -0.20
MIN_PRZYJETYCH = 3
DATA_MIN = date(2025, 1, 1)
LATA = range(2021, 2027)
TAG_PRZYCHODY = ["Revenues", "RevenueFromContractWithCustomerExcludingAssessedTax", "SalesRevenueNet"]


def wczytaj_frame(tag, rok):
    for nazwa in (f"{tag}_CY{rok}.json", f"{tag}_{rok}.json"):
        f = CACHE / "sec_frames" / nazwa
        if f.exists():
            return json.loads(f.read_text(encoding="utf-8")).get("data", [])
    return []


def serie(tag, cik):
    """{koniec_roku: wartość} z wszystkich ramek 2021–2026 dla CIK.
    Przepływy (okres 350–380 dni) i wartości chwilowe (bez startu) mają klucz = rok daty końca.
    Przy kolizji wygrywa wpis z późniejszą datą końca."""
    out, data_konca = {}, {}
    for rok in LATA:
        for r in wczytaj_frame(tag, rok):
            if r.get("cik") != cik or r.get("val") is None or not r.get("end"):
                continue
            try:
                d1 = date.fromisoformat(r["end"])
                if r.get("start"):
                    d0 = date.fromisoformat(r["start"])
                    if not (350 <= (d1 - d0).days <= 380):
                        continue
            except ValueError:
                continue
            k = d1.year
            if k not in data_konca or d1 > data_konca[k]:
                data_konca[k] = d1
                out[k] = r["val"]
    return out


def przychody(cik):
    for tag in TAG_PRZYCHODY:
        s = serie(tag, cik)
        if s:
            return s
    return {}


def cena_dd(ticker):
    f = PRICE / f"{ticker}.json"
    if not f.exists():
        return None
    try:
        r = json.loads(f.read_text())["chart"]["result"][0]
        adj = [x for x in r["indicators"]["adjclose"][0]["adjclose"] if x is not None]
    except (KeyError, IndexError, TypeError, json.JSONDecodeError):
        return None
    if len(adj) < 13:
        return None
    return adj[-1] / max(adj[-13:])


def ocen(ticker, cik):
    if cik is None:
        return {"ticker": ticker, "status": "NIE WIEM", "powod": "brak mapowania CIK (SEC)", "przyjete": [], "nie_wiem": ["wszystkie"], "sygnaly": {}}

    ni, cfo, eq, op, rev = serie("NetIncomeLoss", cik), serie("NetCashProvidedByUsedInOperatingActivities", cik), serie("StockholdersEquity", cik), serie("OperatingIncomeLoss", cik), przychody(cik)
    # rok FY wyznaczamy z przepływów (przychody, zysk, CFO, wynik operacyjny), NIE z kapitału własnego (wartość chwilowa)
    lata = [max(s) for s in (ni, cfo, op, rev) if s]
    if not lata:
        return {"ticker": ticker, "cik": cik, "status": "NIE WIEM", "powod": "brak danych SEC", "przyjete": [], "nie_wiem": ["wszystkie"], "sygnaly": {}}
    ly = max(lata)
    if date(ly, 12, 31) < DATA_MIN:
        return {"ticker": ticker, "cik": cik, "status": "NIE WIEM", "powod": f"dane przestarzałe (ostatni rok {ly})", "przyjete": [], "nie_wiem": ["wszystkie"], "sygnaly": {}}

    def wart(s, k):
        return s.get(k)

    def f1():
        v = [wart(ni, ly - i) for i in range(3)]
        return None if None in v else all(x < 0 for x in v)

    def f2():
        v = [wart(cfo, ly - i) for i in range(2)]
        return None if None in v else all(x < 0 for x in v)

    def f3():
        v = wart(eq, ly)
        return None if v is None else v < 0

    def f4():
        r0, r1, o0 = wart(rev, ly), wart(rev, ly - 1), wart(op, ly)
        if None in (r0, r1, o0) or r1 == 0:
            return None
        return (r0 / r1 - 1) < PROG_SPADKU_PRZYCHODOW and o0 < 0

    sygnaly = {"F1_zysk_netto_ujemny_3lata": f1(), "F2_CFO_ujemny_2lata": f2(), "F3_kapital_wlasny_ujemny": f3(), "F4_przychody_spadek_i_strata_operacyjna": f4()}
    dd = cena_dd(ticker)
    sygnaly["P5_cena_ponizej_40pct_szczytu_12m"] = None if dd is None else dd <= PROG_CENA

    przyjete = [k for k, v in sygnaly.items() if v is True]
    nie_wiem = [k for k, v in sygnaly.items() if v is None]
    fund = [k for k in przyjete if k[:2] in ("F1", "F2", "F3", "F4")]
    if len(przyjete) >= MIN_PRZYJETYCH and fund:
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
        "progi": {"PROG_CENA_udzial_szczytu": PROG_CENA, "PROG_spadku_przychodow": PROG_SPADKU_PRZYCHODOW, "min_przyjetych": MIN_PRZYJETYCH},
        "uwaga": "Filtr ryzyka, nie prognoza zwrotów. Progi a priori [ZAŁOŻENIE]. Kandydat = wyłącznie przegląd; lista do sprzedaży wymaga ręcznego wpisu użytkownika.",
        "opcja_nie_robic_nic": "zawsze w rankingu: brak sprzedaży",
        "wyniki": wyniki,
    }
    (R / "data/titanic_screen.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
    for w in wyniki:
        print(f"{w['ticker']:<10} {w['status']:<28} rok={w.get('ostatni_rok_fy', '-')} przyjęte={len(w.get('przyjete', []))} nie_wiem={len(w.get('nie_wiem', []))} {w.get('powod', '')}")


if __name__ == "__main__":
    main()
