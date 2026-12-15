#!/usr/bin/env python3
"""Wersja v3: sygnały v1 (bez zmian progów) + sygnały przyszłościowe: WYCENA i TRANSAKCJE ZARZĄDU.

Progi nowych sygnałów zapisane PRZED odczytem danych z Form 4 (ZAŁOŻENIE, nie walidacja):
  V1  wycena: cena/zysk (ostatni rok FY) > 50 LUB zysk ujemny przy dodatniej cenie,
  I1  zarząd: wartość sprzedaży (kod S, 12 m) > 5× wartości zakupów (kod P) ORAZ sprzedaż > 10 mln USD.
Reguła kandydata bez zmian: >= 3 przyjęte sygnały, w tym co najmniej 1 fundamentalny (F1–F4).
V1 i I1 NIE są fundamentalne (nie liczą się jako jedyny powód kandydata).
Brak danej = NIE WIEM (np. brak liczby akcji, brak pliku insider).

UWAGA: to filtr ryzyka, nie prognoza zwrotów. Nie zwalidowano sygnałów V1/I1 na historii.
Wynik: data/titanic_screen_v3.json
"""
import json
import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import titanic_screen as v1  # noqa: E402

R = Path(__file__).resolve().parent.parent
CACHE = R / "data/cache/2026-12-15"
INSIDER = R / "data/insider_form4.json"
PROG = {"pe_max": 50.0, "insider_stosunek": 5.0, "insider_min_sprzedaz_usd": 10_000_000}
FUND = ("F1", "F2", "F3", "F4")


def liczba_akcji(cik):
    best = None
    for y in range(2020, 2027):
        f = CACHE / "sec_frames" / f"CommonStockSharesOutstanding_{y}.json"
        if not f.exists():
            continue
        for r in json.loads(f.read_text(encoding="utf-8")).get("data", []):
            if r.get("cik") == cik and r.get("val"):
                if best is None or r["end"] > best[0]:
                    best = (r["end"], r["val"])
    return best


def ostatnia_cena(ticker):
    f = CACHE / "yahoo_monthly_ev" / f"{ticker}.json"
    if not f.exists():
        return None
    try:
        adj = [a for a in json.loads(f.read_text())["chart"]["result"][0]["indicators"]["adjclose"][0]["adjclose"] if a is not None]
    except (KeyError, IndexError, TypeError, json.JSONDecodeError):
        return None
    return adj[-1] if adj else None


def wycena(ticker, cik):
    cena = ostatnia_cena(ticker)
    akcje = liczba_akcji(cik)
    ni = v1.serie("NetIncomeLoss", cik)
    if cena is None or akcje is None or not ni:
        return None, "brak ceny, liczby akcji lub zysku"
    mcap = cena * akcje[1]
    ly = max(ni)
    zysk = ni[ly]
    if zysk <= 0:
        return True, f"zysk ujemny FY{ly}, cena dodatnia"
    pe = mcap / zysk
    return pe > PROG["pe_max"], f"P/E={pe:.1f} (FY{ly}, kap. {mcap / 1e9:.1f} mld USD)"


def insider(ticker):
    if not INSIDER.exists():
        return None, "brak data/insider_form4.json"
    d = json.loads(INSIDER.read_text()).get(ticker)
    if not d:
        return None, "brak wpisu"
    kupno, sprzedaz = d.get("zakup_usd"), d.get("sprzedaz_usd")
    if kupno is None or sprzedaz is None:
        return None, "niepełne dane Form 4"
    przyjete = sprzedaz > PROG["insider_min_sprzedaz_usd"] and (kupno == 0 or sprzedaz > PROG["insider_stosunek"] * kupno)
    return przyjete, f"sprzedaż {sprzedaz / 1e6:.1f} mln, zakup {kupno / 1e6:.1f} mln USD (12 m)"


def ocen(ticker, cik):
    bazowe = v1.ocen(ticker, cik)
    syg = dict(bazowe.get("sygnaly", {}))
    notatki = {}
    if cik is not None:
        wv, nv = wycena(ticker, cik)
        syg["V1_wycena_powyzej_50_pe"] = wv
        notatki["V1"] = nv
        wi, ni_ = insider(ticker)
        syg["I1_zarzad_sprzedaz_przewazajaca"] = wi
        notatki["I1"] = ni_
    else:
        syg["V1_wycena_powyzej_50_pe"] = None
        syg["I1_zarzad_sprzedaz_przewazajaca"] = None
    przyjete = [k for k, v in syg.items() if v is True]
    nie_wiem = [k for k, v in syg.items() if v is None]
    fund = [k for k in przyjete if k.startswith(FUND)]
    if len(przyjete) >= 3 and fund:
        status = "KANDYDAT DO PRZEGLĄDU"
    elif nie_wiem:
        status = "NIEPEŁNE DANE (nie oceniono w całości; NIE jest to wynik czysty)"
    else:
        status = "BEZ SYGNAŁÓW (przy pełnych danych)"
    return {"ticker": ticker, "cik": cik, "ostatni_rok_fy": bazowe.get("ostatni_rok_fy"), "status": status, "przyjete": przyjete, "nie_wiem": nie_wiem, "sygnaly": syg, "notatki": notatki}


def main():
    cfg = yaml.safe_load((R / "config/portfolio.yaml").read_text())
    meta = json.loads((CACHE / "sec_meta.json").read_text())
    cik_of = {}
    for c, v in meta.items():
        for tk in v.get("tickers", []):
            cik_of.setdefault(tk, int(c))
    tickers = sorted({p["ticker"] for p in cfg["pozycje"]})
    wyniki = [ocen(t, cik_of.get(t)) for t in tickers]
    out = {"wersja": "v3 (v1 + wycena + zarząd; progi zapisane przed danymi Form 4; NIE zwalidowane)", "progi": PROG,
           "opcja_nie_robic_nic": "zawsze w rankingu: brak sprzedaży", "wyniki": wyniki}
    (R / "data/titanic_screen_v3.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
    for w in wyniki:
        print(f"{w['ticker']:<10} {w['status']:<30} przyjęte={w['przyjete']} nie_wiem={len(w['nie_wiem'])}")


if __name__ == "__main__":
    main()
