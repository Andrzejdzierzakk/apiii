#!/usr/bin/env python3
"""Test B/M w trzech podokresach: 2005–2008, 2009–2019, 2020–2026.

Dane:
  - kapitał własny i liczba akcji: SEC XBRL frames (us-gaap StockholdersEquity, CommonStockSharesOutstanding),
    koniec grudnia roku t; cache: data/cache/<dziś>/sec_frames/
  - ceny miesięczne (adjclose): cache z scripts/fetch_prices_20y.py

Konstrukcja (zgodna z data/prereg/2026-12-15-bm_20y_podokresy.json):
  - formowanie: koniec czerwca t+1, B/M = equity_t / (cena_czerwiec_t+1 * akcje_grudzień_t), equity > 0
  - kwintyle równe wagi, przeliczenie co rok w czerwcu, trzymanie lipiec t+1 .. czerwiec t+2
  - wyniki: spread Q5-Q1, Q5 minus średnia przekroju; t naiwny (miesięczny) i t roczny (średnie roczne)

OBCIĄŻENIE: uniwersum = spółki obecne dziś (przeżywalność); zdelistowane spółki nie są w danych.
Wynik wyżej niż prawdziwy, zwłaszcza dla grupy Q1 (przecenione, potem bankructwa).

Użycie: python3 -I scripts/bm_test_20y.py > /tmp/run.log 2>&1 ; tail -n 25 /tmp/run.log
"""
import json
import math
import time
import urllib.error
import urllib.request
import os
from datetime import date, datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DAY = os.environ.get("PIPELINE_DATA_DAY", "2026-12-15")  # przypięta data danych (powtarzalność)
CACHE = ROOT / "data" / "cache" / DAY
PRICE_DIR = CACHE / "yahoo_monthly"
SEC_DIR = CACHE / "sec_frames"
UA = {"User-Agent": "apiii-research-client generic"}
YEARS = range(2005, 2026)  # lata końca grudnia t (formowanie w czerwcu t+1)
SUBPERIODS = {"2005-2008": (2005, 2008), "2009-2019": (2009, 2019), "2020-2026": (2020, 2026)}


def cik_to_ticker():
    sp = json.loads((ROOT / "data" / "tech_universe_broad.json").read_text(encoding="utf-8"))["spolki"]
    return {int(s["cik"]): s["ticker"] for s in sp if s.get("ticker") and s.get("cik")}


def frame(concept: str, unit: str, year: int) -> dict:
    SEC_DIR.mkdir(parents=True, exist_ok=True)
    f = SEC_DIR / f"{concept}_{year}.json"
    if f.exists() and f.stat().st_size > 100:
        return json.loads(f.read_text(encoding="utf-8"))
    url = f"https://data.sec.gov/api/xbrl/frames/us-gaap/{concept}/{unit}/CY{year}Q4I.json"
    for attempt in range(3):
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=60) as r:
                body = r.read()
            f.write_bytes(body)
            return json.loads(body)
        except urllib.error.HTTPError as e:
            if e.code == 429 or e.code >= 500:
                time.sleep(5 * (attempt + 1))
                continue
            return {"data": [], "_blad": f"HTTP{e.code}"}
        except Exception:
            time.sleep(2)
    return {"data": [], "_blad": "ERR"}


def monthly_prices(ticker: str):
    """Zwraca {(rok, miesiąc): adjclose} albo None."""
    f = PRICE_DIR / f"{ticker}.json"
    if not f.exists() or f.stat().st_size < 50:
        return None
    try:
        d = json.loads(f.read_text(encoding="utf-8"))
        r = d["chart"]["result"][0]
        ts = r["timestamp"]
        adj = r["indicators"]["adjclose"][0]["adjclose"]
    except (KeyError, IndexError, TypeError, json.JSONDecodeError):
        return None
    out = {}
    for t, p in zip(ts, adj):
        if p is None:
            continue
        dt = datetime.fromtimestamp(t, tz=timezone.utc)
        out[(dt.year, dt.month)] = float(p)
    return out


def next_month(y, m, k=1):
    total = y * 12 + (m - 1) + k
    return total // 12, total % 12 + 1


def quintile_stats(values):
    """values: lista (wskaźnik, zwrot) -> przydział do 5 kwintyli po wskaźniku (1 = najniższy)."""
    vals = sorted(values, key=lambda x: x[0])
    n = len(vals)
    if n < 25:
        return None
    buckets = [[] for _ in range(5)]
    for i, (_, r) in enumerate(vals):
        buckets[min(4, i * 5 // n)].append(r)
    return [sum(b) / len(b) if b else None for b in buckets]


def main():
    cik_map = cik_to_ticker()
    eq = {}
    sh = {}
    for y in YEARS:
        fe = frame("StockholdersEquity", "USD", y)
        fs = frame("CommonStockSharesOutstanding", "shares", y)
        for row in fe.get("data", []):
            if row.get("cik") in cik_map:
                eq[(row["cik"], y)] = row["val"]
        for row in fs.get("data", []):
            if row.get("cik") in cik_map:
                sh[(row["cik"], y)] = row["val"]
    print(f"XBRL: wpisy kapitału={len(eq)} akcji={len(sh)} (spółek z mapowaniem: {len(cik_map)})")

    prices = {}
    for cik, tic in cik_map.items():
        p = monthly_prices(tic)
        if p:
            prices[cik] = p
    print(f"ceny: spółek z danymi={len(prices)}")

    results = {}
    all_years = []
    for y in YEARS:
        if y + 2 > 2026:
            continue
        # formowanie: czerwiec y+1
        fy, fm = y + 1, 6
        rows = []
        for cik, p in prices.items():
            e = eq.get((cik, y))
            s = sh.get((cik, y))
            pr = p.get((fy, fm))
            if not e or e <= 0 or not s or s <= 0 or not pr:
                continue
            bm = e / (pr * s)
            # zwroty miesięczne lipiec fy .. czerwiec fy+1
            rets = []
            for k in range(1, 13):
                ym_now = next_month(fy, fm, k)
                ym_prev = next_month(fy, fm, k - 1)
                a, b = p.get(ym_now), p.get(ym_prev)
                if a and b:
                    rets.append(a / b - 1)
                else:
                    rets.append(None)
            rows.append((bm, rets))
        if len(rows) < 25:
            continue
        # kwintyle wg B/M, zwroty miesięczne
        month_q = []  # [miesiąc][kwintyl] -> średni zwrot
        month_mean = []
        for k in range(12):
            vals = [(bm, rets[k]) for bm, rets in rows if rets[k] is not None]
            q = quintile_stats(vals)
            if q is None:
                month_q.append(None)
                month_mean.append(None)
                continue
            month_q.append(q)
            month_mean.append(sum(v for _, v in vals) / len(vals))
        valid = [(q, m) for q, m in zip(month_q, month_mean) if q is not None and q[0] is not None and q[4] is not None]
        if not valid:
            continue
        spread = [q[4] - q[0] for q, _ in valid]  # Q5 (wysoki B/M) minus Q1 (niski B/M)
        vs_avg = [q[4] - m for q, m in valid]
        all_years.append({"rok_formowania": y, "n": len(rows), "spread_mies": spread,
                          "q5_minus_srednia_mies": vs_avg})

    def stats(series):
        flat = [x for s in series for x in s]
        if len(flat) < 6:
            return None
        mu = sum(flat) / len(flat)
        sd = math.sqrt(sum((x - mu) ** 2 for x in flat) / (len(flat) - 1))
        t_m = mu / (sd / math.sqrt(len(flat))) if sd > 0 else None
        yearly = [sum(s) / len(s) for s in series if s]
        ym = sum(yearly) / len(yearly)
        ys = math.sqrt(sum((x - ym) ** 2 for x in yearly) / (len(yearly) - 1)) if len(yearly) > 1 else 0
        t_y = ym / (ys / math.sqrt(len(yearly))) if ys > 0 else None
        return {"miesiecy": len(flat), "lat": len(yearly),
                "srednia_mies_pp": round(mu * 100, 3),
                "rocznie_pp": round(mu * 12 * 100, 2),
                "t_naiwny": round(t_m, 2) if t_m is not None else None,
                "t_roczny": round(t_y, 2) if t_y is not None else None}

    for name, (a, b) in SUBPERIODS.items():
        sub = [r for r in all_years if a <= r["rok_formowania"] <= b]
        results[name] = {
            "spread_Q5_Q1": stats([r["spread_mies"] for r in sub]),
            "Q5_minus_srednia": stats([r["q5_minus_srednia_mies"] for r in sub]),
            "lata_formowania": [r["rok_formowania"] for r in sub],
        }
    results["caly_okres"] = {
        "spread_Q5_Q1": stats([r["spread_mies"] for r in all_years]),
        "Q5_minus_srednia": stats([r["q5_minus_srednia_mies"] for r in all_years]),
    }
    out = ROOT / "data" / "bm_20y_results.json"
    out.write_text(json.dumps(results, ensure_ascii=False, indent=1), encoding="utf-8")
    for name, res in results.items():
        print(name, json.dumps(res, ensure_ascii=False))
    print("zapisano:", out)


if __name__ == "__main__":
    main()
