#!/usr/bin/env python3
"""TEST PRE-REJESTROWANY: czy sygnały „tonącego statku" v1 (titanic_screen.py, progi a priori) przewidują
gorsze stopy zwrotu następne 12 miesięcy względem uniwersum.

Procedura (zamrożona, patrz prereg w data/prereg/2026-12-15-tonacy-statek-v1.json):
  - formowanie: 31 grudnia roku y, y = 2011..2024 (14 przekrojów),
  - dane finansowe: wyłącznie roczne okresy, których data końca + 90 dni <= data formowania (bez patrzenia w przyszłość),
  - sygnały: F1–F4 + P5 z titanic_screen (progi bez zmian), spełnione >= 3 i co najmniej 1 fundamentalny => FLAGA,
  - wynik roczny y: spread = średni nadmiarowy zwrot NIE-flagowanych minus średni nadmiarowy zwrot flagowanych
    (nadmiar = zwrot 12m minus średnia przekroju uniwersum); dodatni spread = flagowane gorsze (zgodne z tezą),
  - rok bez co najmniej 5 flagowanych spółek jest pomijany,
  - statystyka decyzyjna: średnia spreadów rocznych, bootstrap blokowy po latach (scripts/boot.py), seed stały,
  - kryterium: średnia > 0, p < 0,05 (dwustronne), spread > 0 w obu podokresach 2011–2017 i 2018–2024, łącznie >= 30 spółko-lat flagowanych.
    Brak spełnienia = NIEROZSTRZYGAJĄCE (raportujemy z MDE), a nie „odrzucone".

Ograniczenia (ujawnione z góry):
  - uniwersum = obecne tickery z sec_meta (brak spółek zdelistowanych => błąd przeżycia; obciąża wynik w kierunku lepszych zwrotów przegranych),
  - ceny: miesięczne adjclose z cache Yahoo; tickery bez cen = pominięte,
  - nie ma danych rewizji konsensusu, guidance ani zmian zarządu (sygnały przyszłościowe poza zakresem).
"""
import json
import sys
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import boot  # noqa: E402
import prereg_gate  # noqa: E402

R = Path(__file__).resolve().parent.parent
CACHE = R / "data/cache/2026-12-15"
PRICE = CACHE / "yahoo_monthly_ev"
OUT = R / "data/titanic_test_results.json"
PREREG = R / "data/prereg/2026-12-15-tonacy-statek-v1.json"
PARAMS = {"formowanie_od": 2011, "formowanie_do": 2024, "horyzont_mies": 12, "lag_dni": 90,
          "prog_flag": 3, "min_flagowanych": 5, "min_spolko_lat": 30, "podokresy": [[2011, 2017], [2018, 2024]],
          "progi": {"zysk_lata": 3, "cfo_lata": 2, "spadek_przychodow": -0.20, "cena_udzial_szczytu": 0.40}}
TAG_REV = ["Revenues", "RevenueFromContractWithCustomerExcludingAssessedTax", "SalesRevenueNet"]


def wczytaj_frame(tag, rok):
    for nazwa in (f"{tag}_CY{rok}.json", f"{tag}_{rok}.json"):
        f = CACHE / "sec_frames" / nazwa
        if f.exists():
            return json.loads(f.read_text(encoding="utf-8")).get("data", [])
    return []


def szeregi(tag):
    """{cik: {data_konca: wartość}} dla okresów rocznych (350–380 dni) lub wartości chwilowych."""
    out = {}
    for rok in range(2005, 2027):
        for r in wczytaj_frame(tag, rok):
            if r.get("val") is None or not r.get("end") or r.get("cik") is None:
                continue
            try:
                d1 = date.fromisoformat(r["end"])
                if r.get("start"):
                    d0 = date.fromisoformat(r["start"])
                    if not (350 <= (d1 - d0).days <= 380):
                        continue
            except ValueError:
                continue
            out.setdefault(int(r["cik"]), {})[d1] = r["val"]
    return out


def ceny_miesieczne(ticker):
    """{(rok, miesiąc): ostatnia adjclose w miesiącu} z cache Yahoo."""
    f = PRICE / f"{ticker}.json"
    if not f.exists():
        return None
    try:
        r = json.loads(f.read_text())["chart"]["result"][0]
        ts = r["timestamp"]
        adj = r["indicators"]["adjclose"][0]["adjclose"]
    except (KeyError, IndexError, TypeError, json.JSONDecodeError):
        return None
    out = {}
    for t, a in zip(ts, adj):
        if a is None:
            continue
        d = datetime.fromtimestamp(t, tz=timezone.utc)
        out[(d.year, d.month)] = a
    return out


def flagi(cik, fy, dane, ceny_form, rok):
    """Sygnały v1 na dzień formowania 31.12.rok. fy = {cik: {data_konca: wartość}}."""
    cutoff = date(rok, 12, 31) - timedelta(days=PARAMS["lag_dni"])

    def ostatnie(s, n):
        if s is None:
            return None
        konce = sorted(d for d in s if d <= cutoff)
        if len(konce) < n:
            return None
        return [s[d] for d in konce[-n:]]

    ni = ostatnie(fy["ni"].get(cik), 3)
    cfo = ostatnie(fy["cfo"].get(cik), 2)
    eq = ostatnie(fy["eq"].get(cik), 1)
    rev = ostatnie(fy["rev"].get(cik), 2)
    op = ostatnie(fy["op"].get(cik), 1)
    syg = {}
    syg["F1"] = None if ni is None else all(x < 0 for x in ni)
    syg["F2"] = None if cfo is None else all(x < 0 for x in cfo)
    syg["F3"] = None if eq is None else eq[0] < 0
    # F4 wg prereg: przychody spadły o >20% r/r ORAZ wynik operacyjny < 0. ostatnie() zwraca chronologicznie: rev[0]=poprzedni rok, rev[1]=ostatni
    if rev is None or op is None or rev[0] == 0:
        syg["F4"] = None
    else:
        syg["F4"] = (rev[1] / rev[0] - 1) < PARAMS["progi"]["spadek_przychodow"] and op[0] < 0
    # P5 wg prereg: cena na 31.12 <= 40% maksimum miesięcznych adjclose z roku formowania
    if ceny_form is None or ceny_form.get((rok, 12)) is None:
        syg["P5"] = None
    else:
        okno = [ceny_form[(rok, m)] for m in range(1, 13) if (rok, m) in ceny_form]
        syg["P5"] = None if len(okno) < 6 else (ceny_form[(rok, 12)] / max(okno)) <= PARAMS["progi"]["cena_udzial_szczytu"]
    przyjete = [k for k, v in syg.items() if v is True]
    nie_wiem = [k for k, v in syg.items() if v is None]
    if len(przyjete) >= PARAMS["prog_flag"] and any(k in ("F1", "F2", "F3", "F4") for k in przyjete):
        return True, syg
    if nie_wiem:
        return None, syg  # nie wiem: nie flagujemy i nie liczymy do uniwersum czystego
    return False, syg


def main():
    ok_gate = prereg_gate.require(PREREG, PARAMS) if PREREG.exists() else None
    meta = json.loads((CACHE / "sec_meta.json").read_text())
    cik_ticker = {}
    for c, v in meta.items():
        for tk in v.get("tickers", []):
            cik_ticker.setdefault(int(c), tk)
    fy = {"ni": szeregi("NetIncomeLoss"), "cfo": szeregi("NetCashProvidedByUsedInOperatingActivities"),
          "eq": szeregi("StockholdersEquity"), "op": szeregi("OperatingIncomeLoss")}
    rev_src = {}
    for tag in TAG_REV:
        s = szeregi(tag)
        for cik, v in s.items():
            rev_src.setdefault(cik, v)
    fy["rev"] = rev_src
    ceny = {}
    lata = []
    for rok in range(PARAMS["formowanie_od"], PARAMS["formowanie_do"] + 1):
        wyn = {"rok": rok, "n_uniw": 0, "n_flag": 0, "n_nie_flag": 0, "nie_wiem": 0, "spread_pp": None, "skip": None}
        nad_flag, nad_nie = [], []
        rets = []
        for cik, tk in cik_ticker.items():
            if tk not in ceny:
                ceny[tk] = ceny_miesieczne(tk)
            c = ceny[tk]
            if c is None:
                continue
            p0, p1 = c.get((rok, 12)), c.get((rok + 1, 12))
            if p0 is None or p1 is None or p0 <= 0:
                continue
            rets.append((cik, np.log(p1 / p0)))
        if len(rets) < 20:
            wyn["skip"] = "za mało spółek"
            lata.append(wyn)
            continue
        srednia = float(np.mean([r for _, r in rets]))
        wyn["n_uniw"] = len(rets)
        for cik, r in rets:
            flaga, _ = flagi(cik, fy, None, ceny.get(cik_ticker[cik]), rok)
            if flaga is None:
                wyn["nie_wiem"] += 1
            elif flaga:
                nad_flag.append(r - srednia)
            else:
                nad_nie.append(r - srednia)
        wyn["n_flag"], wyn["n_nie_flag"] = len(nad_flag), len(nad_nie)
        if len(nad_flag) < PARAMS["min_flagowanych"] or not nad_nie:
            wyn["skip"] = f"flagowanych {len(nad_flag)} < {PARAMS['min_flagowanych']}"
        else:
            wyn["spread_pp"] = 100 * (np.mean(nad_nie) - np.mean(nad_flag))
        lata.append(wyn)
    spready = [x["spread_pp"] for x in lata if x["spread_pp"] is not None]
    lata_ok = [x["rok"] for x in lata if x["spread_pp"] is not None]
    wynik = {"parametry": PARAMS, "prereg": str(PREREG.relative_to(R)) if PREREG.exists() else None,
             "prereg_gate": ok_gate, "lata": lata}
    if len(spready) >= 2:
        wynik["boot"] = boot.boot_mean(np.array(spready), blok_lat=1)
    wynik["spolko_lat_flagowanych"] = int(sum(x["n_flag"] for x in lata))
    wynik["podokresy"] = {}
    for a, b in PARAMS["podokresy"]:
        sub = [x["spread_pp"] for x in lata if x["spread_pp"] is not None and a <= x["rok"] <= b]
        wynik["podokresy"][f"{a}-{b}"] = {"n_lat": len(sub), "srednia_pp": float(np.mean(sub)) if sub else None}
    OUT.write_text(json.dumps(wynik, indent=1, ensure_ascii=False, default=str))
    print(f"lata z spreadem: {lata_ok}")
    print(f"spread średni (pp/12m): {np.mean(spready) if spready else 'brak'}")
    print(f"spółko-lat flagowanych: {wynik['spolko_lat_flagowanych']}")
    print(f"boot: {wynik.get('boot')}")
    print(f"podokresy: {wynik['podokresy']}")


if __name__ == "__main__":
    main()
