#!/usr/bin/env python3
"""Uniwersum v2: poszerzone o sąsiednie kody SIC (sprzęt/komponenty/łączność), USTALONE PRZED sprawdzeniem
liczby spółek czy ich zwrotów — kryterium: cały łańcuch sprzętu AI-infra wg klasyfikacji SIC, nie wybór
tematyczny. Dodane do istniejących 5 (3674/3672/3559/3825/3827): komputery i peryferia (3571/3572/3577/3578),
łączność/komunikacja (3576/3661/3663/3669), komponenty elektroniczne ogólnie (3670), przyrządy analityczne (3826).
Celowo WYKLUCZONE: SIC 7372 (oprogramowanie) — zbyt szerokie (tysiące niepowiązanych spółek SaaS); EDA (CDNS/SNPS)
to osobny, ręczny dodatek, nie blanket-scrape. Wynik: data/edgar_universe_v2.json."""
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
        "3827": "przyrządy optyczne/metrologia", "3571": "komputery elektroniczne", "3572": "pamięci masowe",
        "3577": "sprzęt peryferyjny", "3578": "maszyny liczące", "3576": "sprzęt komunikacji komputerowej",
        "3661": "aparatura telefoniczna/telegraficzna", "3663": "sprzęt radiowy/TV/nadawczy",
        "3669": "sprzęt komunikacyjny (inny)", "3670": "komponenty elektroniczne (ogólnie)", "3826": "przyrządy analityczne"}
EDA_RECZNIE = {"CDNS": "Cadence Design Systems", "SNPS": "Synopsys"}  # SIC 7372, dodane ręcznie


def get(url, name):
    f = CACHE / name
    if not f.exists():
        time.sleep(0.15)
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
                    f"edgarv2_sic_{sic}_{start}.xml")
            found = re.findall(r"<cik>(\d+)</cik>", x)
            for c in found:
                ciks.setdefault(int(c), sic)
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
        if r["ticker"] in EDA_RECZNIE and r["cik"] not in ciks:
            uni.append({"ticker": r["ticker"], "cik": r["cik"], "nazwa": r["name"], "sic": "7372_reczny", "gielda": r["exchange"]})
    seen, out = set(), []
    for u in uni:
        if u["cik"] not in seen:
            seen.add(u["cik"])
            out.append(u)
    res = {"data": date.today().isoformat(), "sic": SICS, "n_cik_edgar": len(ciks), "n_notowane": len(out),
           "per_sic": {s: sum(1 for u in out if u["sic"] == s) for s in list(SICS) + ["7372_reczny"]}, "spolki": out}
    (ROOT / "data" / "edgar_universe_v2.json").write_text(json.dumps(res, indent=1, ensure_ascii=False))
    print(res["n_cik_edgar"], res["n_notowane"], res["per_sic"])


if __name__ == "__main__":
    main()
