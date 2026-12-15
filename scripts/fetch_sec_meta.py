#!/usr/bin/env python3
"""Metadane spółek z SEC (data.sec.gov/submissions): ticker, giełda, SIC.

Źródło CIK: ramki XBRL StockholdersEquity (lata 2010, 2015, 2020, 2025) z cache.
Zapis zwarty (bez historii składanych dokumentów): data/cache/<dziś>/sec_meta.json
Tylko spółki z tickerem na NYSE/Nasdaq (inne odpadają).
Użycie: python3 -I scripts/fetch_sec_meta.py > /tmp/meta.log 2>&1
"""
import json
import time
import urllib.error
import urllib.request
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DAY = date.today().isoformat()
CACHE = ROOT / "data" / "cache" / DAY
OUT = CACHE / "sec_meta.json"
UA = {"User-Agent": "apiii-research-client generic"}
LISTED = {"NYSE", "Nasdaq", "NYSE American", "NYSEArca", "Cboe BZX"}


def cik_union():
    ciks = set()
    for y in (2010, 2015, 2020, 2025):
        f = CACHE / "sec_frames" / f"StockholdersEquity_{y}.json"
        if not f.exists():
            continue
        for row in json.loads(f.read_text(encoding="utf-8")).get("data", []):
            ciks.add(int(row["cik"]))
    return sorted(ciks)


def fetch_meta(cik: int):
    url = f"https://data.sec.gov/submissions/CIK{cik:010d}.json"
    for attempt in range(3):
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=30) as r:
                d = json.loads(r.read().decode("utf-8"))
            return {"nazwa": d.get("name"), "sic": d.get("sic"),
                    "tickers": d.get("tickers", []), "gielda": d.get("exchanges", [])}
        except urllib.error.HTTPError as e:
            if e.code == 429 and attempt < 2:
                time.sleep(5 * (attempt + 1))
                continue
            return {"_blad": f"HTTP{e.code}"}
        except Exception:
            if attempt < 2:
                time.sleep(2)
                continue
            return {"_blad": "ERR"}
    return {"_blad": "unknown"}


def main():
    CACHE.mkdir(parents=True, exist_ok=True)
    existing = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {}
    ciks = cik_union()
    print(f"CIK do pobrania: {len(ciks)} (już w cache: {len(existing)})", flush=True)
    done = 0
    for i, c in enumerate(ciks, 1):
        key = str(c)
        if key in existing:
            continue
        existing[key] = fetch_meta(c)
        done += 1
        time.sleep(0.12)
        if i % 500 == 0:
            OUT.write_text(json.dumps(existing, ensure_ascii=False), encoding="utf-8")
            print(f"postęp {i}/{len(ciks)} nowe={done}", flush=True)
    OUT.write_text(json.dumps(existing, ensure_ascii=False), encoding="utf-8")
    listed = {k: v for k, v in existing.items() if v.get("gielda") and set(v["gielda"]) & LISTED}
    blad = sum(1 for v in existing.values() if "_blad" in v)
    print(f"gotowe: {len(existing)} CIK | na giełdzie {len(listed)} | błędy {blad}")


if __name__ == "__main__":
    main()
