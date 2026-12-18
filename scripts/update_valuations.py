#!/usr/bin/env python3
"""Aktualizacja wycen w config/portfolio.yaml ostatnimi kursami zamknięcia (Yahoo chart) i NBP (tabela A).
Cache: data/cache/<dziś>/quotes/*.json, data/cache/<dziś>/nbp_a.json. UA generyczny.
Koszt (wartosc - zysk) zostaje; nowy zysk = nowa wartość - koszt (w walucie wartości).
partie_stratne_pln: aktualizowane tylko gdy == zysk (wszystkie partie stratne) -> min(0, nowy zysk) [ZAŁOŻENIE];
linie mieszane (TSM, ASM w XTB_PLN) bez zmian -> flaga do ręcznej weryfikacji.
Kontrola: |nowa/stara wartość - 1| > 30% -> linia NIE jest zmieniana (podejrzany ticker/waluta).
Użycie: python3 -I scripts/update_valuations.py [--zapisz]   (bez --zapisz tylko podgląd)
"""
import datetime as dt
import json
import re
import sys
import urllib.request
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
DZIS = dt.date.today().isoformat()
CACHE = ROOT / "data/cache" / DZIS
UA = {"User-Agent": "apiii-research-client generic"}
SYM = {"ASM": "ASM.AS", "ASML": "ASML.AS"}  # notowania EUR na Euronext
CFG = ROOT / "config/portfolio.yaml"


def get(url, plik):
    f = CACHE / plik
    if f.exists():
        return json.loads(f.read_text())
    f.parent.mkdir(parents=True, exist_ok=True)
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30) as r:
        d = json.loads(r.read().decode())
    f.write_text(json.dumps(d))
    return d


def close(sym):
    d = get(f"https://query1.finance.yahoo.com/v8/finance/chart/{sym}?range=5d&interval=1d", f"quotes/{sym}.json")
    r = d["chart"]["result"][0]
    c = [x for x in r["indicators"]["quote"][0]["close"] if x is not None]
    return c[-1], r["meta"].get("currency"), dt.datetime.fromtimestamp(r["timestamp"][-1], dt.timezone.utc).date().isoformat()


def main(zapisz=False):
    nbp = get("https://api.nbp.pl/api/exchangerates/tables/A/?format=json", "nbp_a.json")[0]
    pln = {x["code"]: x["mid"] for x in nbp["rates"]}
    pln["PLN"] = 1.0
    cfg = yaml.safe_load(CFG.read_text())
    zmiany, flagi = [], []
    for p in cfg["pozycje"]:
        t = p["ticker"]
        if p["konto"].startswith("XTB_EUR") or (p["konto"] == "XTB_PLN" and t == "ASM"):
            sym = SYM.get(t, t)
        else:
            sym = SYM.get(t, t) if p["waluta_notowania"] == "EUR" and t in SYM else t
        cena, wal, data = close(sym)
        wal = wal or "USD"
        v_new = p["ilosc"] * cena * pln[wal] / pln[p["waluta_wartosci"]]
        koszt = p["wartosc"] - p["zysk_niezrealizowany"]
        zysk = v_new - koszt
        ratio = v_new / p["wartosc"]
        rec = {"linia": f"{t}|{p['konto']}|{p['waluta_notowania']}", "sym": sym, "cena": round(cena, 4), "wal": wal, "data": data,
               "stara": p["wartosc"], "nowa": round(v_new, 2), "zysk_stary": p["zysk_niezrealizowany"], "zysk_nowy": round(zysk, 2)}
        if abs(ratio - 1) > 0.30:
            flagi.append(rec | {"powod": f"zmiana {ratio:.2f}x > 30%, bez zmian"})
            continue
        ps = p.get("partie_stratne_pln")
        if ps is not None:
            if abs(ps - p["zysk_niezrealizowany"]) <= 1:
                p["partie_stratne_pln"] = round(min(0.0, zysk), 2)
            else:
                flagi.append(rec | {"powod": "partie mieszane: partie_stratne_pln bez zmian (weryfikacja ręczna w XTB)"})
        p["wartosc"], p["zysk_niezrealizowany"] = round(v_new, 2), round(zysk, 2)
        zmiany.append(rec)
    out = {"data": DZIS, "nbp": {"tabela": nbp["no"], "data": nbp["effectiveDate"], "USD": pln["USD"], "EUR": pln["EUR"]},
           "zmiany": zmiany, "flagi": flagi}
    (ROOT / "data/views/valuations_update.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
    for r in zmiany:
        print(f"{r['linia']:24s} {r['sym']:9s} {r['cena']:>10} {r['wal']} {r['data']} | {r['stara']:>10} -> {r['nowa']:>10} | zysk {r['zysk_stary']} -> {r['zysk_nowy']}")
    for r in flagi:
        print("FLAGA", r["linia"], r["powod"])
    print("NBP", out["nbp"])
    if zapisz:
        txt = CFG.read_text()
        txt = re.sub(r'data_aktualizacji: "[^"]*"', f'data_aktualizacji: "{DZIS}"', txt, count=1)
        lines = txt.splitlines()
        it = iter(cfg["pozycje"])
        for i, ln in enumerate(lines):
            if ln.lstrip().startswith("- {konto:"):
                p = next(it)
                ln = re.sub(r"wartosc: [-\d.]+", f"wartosc: {p['wartosc']}", ln)
                ln = re.sub(r"zysk_niezrealizowany: [-\d.]+", f"zysk_niezrealizowany: {p['zysk_niezrealizowany']}", ln)
                if p.get("partie_stratne_pln") is not None:
                    ln = re.sub(r"partie_stratne_pln: [-\d.]+", f"partie_stratne_pln: {p['partie_stratne_pln']}", ln)
                lines[i] = ln
        CFG.write_text("\n".join(lines) + "\n")
        print("zapisano", CFG)


if __name__ == "__main__":
    main("--zapisz" in sys.argv)
