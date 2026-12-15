#!/usr/bin/env python3
"""Szerokie uniwersum: metadane SEC (równolegle, limit ~8 zapytań/s) + ramki dei okładek + ceny Yahoo (zdarzenia).

Etapy (argument): meta | dei | prices
  meta  : CIK z ramki StockholdersEquity 2024/2025 -> submissions (ticker, giełda, SIC) -> data/cache/<dziś>/sec_meta.json
  dei   : ramki dei EntityCommonStockSharesOutstanding CY{y}Q4I i CY{y}Q1I dla 2005..2026 -> cache/sec_frames/
  prices: Yahoo miesięcznie ze splitami dla spółek notowanych (NYSE/Nasdaq/...) -> cache/yahoo_monthly_ev/
Użycie: python3 -I scripts/fetch_universe_all.py meta > /tmp/u_meta.log 2>&1
"""
import json
import sys
import threading
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / "data" / "cache" / os.environ.get("PIPELINE_DATA_DAY", "2026-12-15")
META = CACHE / "sec_meta.json"
UA = {"User-Agent": "apiii-research-client generic"}
LISTED = {"NYSE", "Nasdaq", "NYSE American", "NYSEArca", "Cboe BZX"}
_lock = threading.Lock()
_last = [0.0]


def throttle(rate):
    with _lock:
        now = time.time()
        wait = _last[0] + 1.0 / rate - now
        if wait > 0:
            time.sleep(wait)
        _last[0] = time.time()


def get(url, rate=8.0, headers=UA, tries=3):
    for a in range(tries):
        throttle(rate)
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=60) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code in (429, 503) and a < tries - 1:
                time.sleep(5 * (a + 1))
                continue
            return None
        except Exception:
            time.sleep(2)
    return None


def stage_meta():
    ciks = set()
    for y in (2024, 2025):
        f = CACHE / "sec_frames" / f"StockholdersEquity_{y}.json"
        if f.exists():
            ciks |= {int(r["cik"]) for r in json.loads(f.read_text(encoding="utf-8")).get("data", [])}
    meta = json.loads(META.read_text(encoding="utf-8")) if META.exists() else {}
    todo = [c for c in sorted(ciks) if str(c) not in meta or "_blad" in meta[str(c)]]
    print(f"CIK: {len(ciks)} | do pobrania: {len(todo)}", flush=True)

    def one(c):
        body = get(f"https://data.sec.gov/submissions/CIK{c:010d}.json")
        if not body:
            return c, {"_blad": "fetch"}
        d = json.loads(body)
        return c, {"nazwa": d.get("name"), "sic": d.get("sic"), "tickers": d.get("tickers", []), "gielda": d.get("exchanges", [])}

    done = 0
    with ThreadPoolExecutor(8) as ex:
        for c, v in ex.map(one, todo):
            meta[str(c)] = v
            done += 1
            if done % 500 == 0:
                META.write_text(json.dumps(meta, ensure_ascii=False), encoding="utf-8")
                print(f"postęp {done}/{len(todo)}", flush=True)
    META.write_text(json.dumps(meta, ensure_ascii=False), encoding="utf-8")
    listed = sum(1 for v in meta.values() if v.get("gielda") and set(v["gielda"]) & LISTED and v.get("tickers"))
    print(f"gotowe: {len(meta)} CIK | notowane z tickerem: {listed} | błędy: {sum('_blad' in v for v in meta.values())}")


def stage_dei():
    out = CACHE / "sec_frames"
    out.mkdir(parents=True, exist_ok=True)
    jobs = [(y, q) for y in range(2005, 2027) for q in ("Q4I", "Q1I")]

    def one(job):
        y, q = job
        f = out / f"dei_shares_{y}{q}.json"
        if f.exists() and f.stat().st_size > 100:
            return job, "cache"
        body = get(f"https://data.sec.gov/api/xbrl/frames/dei/EntityCommonStockSharesOutstanding/shares/CY{y}{q}.json", rate=4.0)
        if body:
            f.write_bytes(body)
            return job, "ok"
        return job, "blad"

    res = list(ThreadPoolExecutor(3).map(one, jobs))
    print("dei:", sum(r == "ok" for _, r in res), "nowe |", sum(r == "cache" for _, r in res), "cache |", sum(r == "blad" for _, r in res), "błędy")


def stage_prices():
    out = CACHE / "yahoo_monthly_ev"
    out.mkdir(parents=True, exist_ok=True)
    meta = json.loads(META.read_text(encoding="utf-8"))
    tick = sorted({v["tickers"][0] for v in meta.values()
                   if v.get("tickers") and v.get("gielda") and set(v["gielda"]) & LISTED})
    todo = [t for t in tick if not (out / f"{t}.json").exists()]
    print(f"tickerów notowanych: {len(tick)} | do pobrania: {len(todo)}", flush=True)
    p2 = int(time.time())

    def one(t):
        url = (f"https://query1.finance.yahoo.com/v8/finance/chart/{t}?period1=1104537600&period2={p2}"
               f"&interval=1mo&events=div%7Csplit")
        body = get(url, rate=4.0, headers={"User-Agent": "Mozilla/5.0 (research cache)"})
        if body and body.startswith(b"{"):
            (out / f"{t}.json").write_bytes(body)
            return 1
        return 0

    ok = 0
    with ThreadPoolExecutor(4) as ex:
        for i, r in enumerate(ex.map(one, todo), 1):
            ok += r
            if i % 500 == 0:
                print(f"postęp {i}/{len(todo)} ok={ok}", flush=True)
    print(f"gotowe: ok={ok} z {len(todo)}")


if __name__ == "__main__":
    {"meta": stage_meta, "dei": stage_dei, "prices": stage_prices}[sys.argv[1]]()
