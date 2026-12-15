#!/usr/bin/env python3
"""Diagnostyka wyniku B/M 2020–2026: co napędza spread Q5-Q1.

Sprawdza: wynik rok po roku, liczebność kwintyli, wpływ wartości skrajnych B/M (winsoryzacja 1/99%),
koncentrację (kilka spółek w Q5), oraz spread po wykluczeniu 5 najlepszych spółek Q5.
Użycie: python3 -I scripts/bm_diag_2020.py > /tmp/diag.log 2>&1
"""
import json
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bm_test_20y as m  # noqa: E402


MIN_PRICE = 5.0       # [ZAŁOŻENIE] standard: odrzuć akcje < 5 USD na formowaniu
MIN_MCAP = 100e6     # [ZAŁOŻENIE] prosty próg mikrokapów: kapitalizacja < 100 mln USD odpada


def build_rows(y, eq, sh, prices, cik_map, filtr=False):
    fy, fm = y + 1, 6
    rows = []
    for cik, p in prices.items():
        e = eq.get((cik, y))
        s = sh.get((cik, y))
        pr = p.get((fy, fm))
        if not e or e <= 0 or not s or s <= 0 or not pr:
            continue
        if filtr and (pr < MIN_PRICE or pr * s < MIN_MCAP):
            continue
        bm = e / (pr * s)
        rets = []
        for k in range(1, 13):
            a = p.get(m.next_month(fy, fm, k))
            b = p.get(m.next_month(fy, fm, k - 1))
            rets.append(a / b - 1 if a and b else None)
        # średni zwrot 12-mies. (tylko pełne okno)
        if any(r is None for r in rets):
            continue
        avg = sum(rets) / 12
        rows.append({"cik": cik, "ticker": cik_map[cik], "bm": bm, "ret_rocz": avg,
                     "eq": e, "pr": pr})
    return rows


def spread(rows, key="bm"):
    rows = sorted(rows, key=lambda r: r[key])
    n = len(rows)
    if n < 25:
        return None, None, None
    q = [[] for _ in range(5)]
    for i, r in enumerate(rows):
        q[min(4, i * 5 // n)].append(r)
    avg = lambda b: sum(x["ret_rocz"] for x in b) / len(b)
    return avg(q[4]) - avg(q[0]), q, n


def main():
    cik_map = m.cik_to_ticker()
    eq, sh = {}, {}
    for y in range(2019, 2025):
        for row in m.frame("StockholdersEquity", "USD", y).get("data", []):
            if row.get("cik") in cik_map:
                eq[(row["cik"], y)] = row["val"]
        for row in m.frame("CommonStockSharesOutstanding", "shares", y).get("data", []):
            if row.get("cik") in cik_map:
                sh[(row["cik"], y)] = row["val"]
    prices = {}
    for cik, tic in cik_map.items():
        p = m.monthly_prices(tic)
        if p:
            prices[cik] = p

    for filtr in (False, True):
        tryb = "BEZ filtra" if not filtr else f"FILTR cena>={MIN_PRICE:.0f} USD, kapitalizacja>={MIN_MCAP/1e6:.0f} mln"
        print(f"\n== {tryb} ==")
        print("rok | n | Q5-Q1 średnio miesięcznie (pp) | Q5 mediana B/M | Q1 mediana B/M")
        rows_all = []
        for y in range(2019, 2025):
            rows = build_rows(y, eq, sh, prices, cik_map, filtr=filtr)
            sp, q, n = spread(rows)
            if sp is None:
                print(y, "| za mało danych")
                continue
            for r in rows:
                r["rok"] = y
            rows_all.extend(rows)
            print(f"{y} | {n} | {sp*100:.2f} | {statistics.median(r['bm'] for r in q[4]):.2f} | {statistics.median(r['bm'] for r in q[0]):.2f}")
        if not rows_all:
            continue
        # winsoryzacja ZWROTÓW 1/99% (rankingi B/M nie zmieniają się od przycinania B/M)
        rets = sorted(r["ret_rocz"] for r in rows_all)
        lo_r, hi_r = rets[int(0.01 * len(rets))], rets[int(0.99 * len(rets)) - 1]
        for r in rows_all:
            r["ret_w"] = min(max(r["ret_rocz"], lo_r), hi_r)
        sp_raw, q, _ = spread(rows_all)
        sp_w = (sum(r["ret_w"] for r in q[4]) / len(q[4])) - (sum(r["ret_w"] for r in q[0]) / len(q[0]))
        print(f"łącznie: Q5-Q1 surowe {sp_raw*100:.2f} pp/mies., zwroty winsoryzowane 1/99% {sp_w*100:.2f} pp/mies.")
        top = sorted(q[4], key=lambda r: r["ret_rocz"], reverse=True)[:5]
        print("top 5 w Q5 (ticker, rok, średni zwrot mies. pp):",
              [(r["ticker"], r["rok"], round(r["ret_rocz"] * 100, 1)) for r in top])
        rest = [r for r in rows_all if r not in top]
        sp_rest, _, _ = spread(rest)
        print(f"po wykluczeniu top 5 z Q5: {sp_rest*100:.2f} pp/mies.")
    rows_all = []
    for y in range(2019, 2025):
        for r in build_rows(y, eq, sh, prices, cik_map):
            r["rok"] = y
            rows_all.append(r)
    if not rows_all:
        return
    sp_raw, q, _ = spread(rows_all)
    # kapitał ujemny nie wchodzi; sprawdź skalę kapitału w Q5 (mikrokapy z małym kapitałem?)
    eq_q5 = statistics.median(r["eq"] for r in q[4])
    eq_q1 = statistics.median(r["eq"] for r in q[0])
    print(f"mediana kapitału własnego (mln USD): Q5 {eq_q5/1e6:.0f}, Q1 {eq_q1/1e6:.0f}")


if __name__ == "__main__":
    main()
