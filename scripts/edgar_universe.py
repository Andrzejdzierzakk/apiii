#!/usr/bin/env python3
"""Uniwersum półprzewodników z EDGAR wg kodów SIC (bez wyboru tematycznego „AI” → mniej look-ahead).
SIC: 3674 półprzewodniki, 3672 płytki PCB, 3559 maszyny specjalne (sprzęt fab), 3825 przyrządy pomiarowe (testery),
3827 przyrządy optyczne (metrologia/inspekcja). Notowane dziś na NASDAQ/NYSE (company_tickers_exchange.json).
Uwaga: spółki wycofane z giełdy nie mają cen w Yahoo → błąd przeżycia pozostaje (zmniejszony, nie usunięty).
Wynik: data/edgar_universe.json.
"""
import json
import re
import time
from datetime import date
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / "data" / "cache" / date.today().isoformat()
CACHE.mkdir(parents=True, exist_ok=True)
UA = {"User-Agent": "semi-screener research bot"}
SICS = {"3674": "półprzewodniki", "3672": "PCB", "3559": "maszyny specjalne/sprzęt fab", "3825": "przyrządy pomiarowe/testery",
        "3827": "przyrządy optyczne/metrologia"}


def get(url, name):
    f = CACHE / name
    if not f.exists():
        time.sleep(0.2)
        r = requests.get(url, headers=UA, timeout=60)
        r.raise_for_status()
        f.write_text(r.text)
    return f.read_text()


def main():
    ciks = {}
    for sic in SICS:
        start = 0
        while True:
            x = get(f"https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&SIC={sic}&type=&dateb=&owner=include&start={start}&count=100&output=atom",
                    f"edgar_sic_{sic}_{start}.xml")
            found = re.findall(r"<cik>(\d+)</cik>", x)
            for c in found:
                ciks[int(c)] = sic
            if len(found) < 100:
                break
            start += 100
    tex = json.loads(get("https://www.sec.gov/files/company_tickers_exchange.json", "company_tickers_exchange.json"))
    f = tex["fields"]
    uni = []
    for row in tex["data"]:
        r = dict(zip(f, row))
        if r["cik"] in ciks and r["exchange"] in ("Nasdaq", "NYSE") and r["ticker"] and "-" not in r["ticker"]:
            uni.append({"ticker": r["ticker"], "cik": r["cik"], "nazwa": r["name"], "sic": ciks[r["cik"]], "gielda": r["exchange"]})
    seen, out = set(), []
    for u in uni:  # jedna klasa akcji na CIK
        if u["cik"] not in seen:
            seen.add(u["cik"])
            out.append(u)
    res = {"data": date.today().isoformat(), "sic": SICS, "n_cik_edgar": len(ciks), "n_notowane": len(out),
           "per_sic": {s: sum(1 for u in out if u["sic"] == s) for s in SICS}, "spolki": out}
    (ROOT / "data" / "edgar_universe.json").write_text(json.dumps(res, indent=1, ensure_ascii=False))
    print(res["n_cik_edgar"], res["n_notowane"], res["per_sic"])


if __name__ == "__main__":
    main()
