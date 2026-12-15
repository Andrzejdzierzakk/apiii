#!/usr/bin/env python3
"""Miesięczne ceny ze zdarzeniami (splity, dywidendy) -- do kapitalizacji bez zaglądania w przyszłość.

Zapis surowych odpowiedzi: data/cache/YYYY-MM-DD/yahoo_monthly/<ticker>.json (cache, pomija istniejące).
Wynik podsumowania: stdout (użyj: python3 -I scripts/fetch_prices_20y.py > /tmp/run.log 2>&1).
"""
import json
import time
import urllib.error
import urllib.request
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DAY = date.today().isoformat()
OUT = ROOT / "data" / "cache" / DAY / "yahoo_monthly_ev"
P1 = 1104537600  # 2005-01-01 UTC
P2 = int(time.time())
UA = {"User-Agent": "Mozilla/5.0 (research cache)"}


def tickers():
    sp = json.loads((ROOT / "data" / "tech_universe_broad.json").read_text(encoding="utf-8"))["spolki"]
    t = sorted({s["ticker"] for s in sp if s.get("ticker")})
    return t + ["SMH"]


def fetch(sym: str):
    url = (f"https://query1.finance.yahoo.com/v8/finance/chart/{sym}"
           f"?period1={P1}&period2={P2}&interval=1mo&events=div%7Csplit")
    for attempt in range(3):
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=30) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code == 429 and attempt < 2:
                time.sleep(5 * (attempt + 1))
                continue
            return f"HTTP{e.code}".encode()
        except Exception as e:
            if attempt < 2:
                time.sleep(2)
                continue
            return f"ERR:{type(e).__name__}".encode()
    return b"ERR:unknown"


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    syms = tickers()
    ok = bad = cached = 0
    bad_list = []
    for i, sym in enumerate(syms, 1):
        f = OUT / f"{sym}.json"
        if f.exists() and f.stat().st_size > 50:
            cached += 1
            continue
        body = fetch(sym)
        if body.startswith((b"HTTP", b"ERR")):
            bad += 1
            bad_list.append((sym, body.decode()[:30]))
        else:
            f.write_bytes(body)
            ok += 1
        time.sleep(0.25)
        if i % 100 == 0:
            print(f"postęp {i}/{len(syms)} | ok={ok} cache={cached} błąd={bad}", flush=True)
    print(f"gotowe: {len(syms)} symboli | nowe={ok} z cache={cached} błędy={bad}")
    if bad_list:
        print("błędy (pierwsze 20):", bad_list[:20])


if __name__ == "__main__":
    main()
