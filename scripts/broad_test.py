#!/usr/bin/env python3
"""Szerokie uniwersum (wszystkie sektory, spółki notowane dziś): B/M i momentum + moc testu.

Źródła: metadane SEC (ticker, SIC), ramki XBRL (kapitał własny), ramki dei (okładkowa liczba akcji, nieprzeliczana),
ceny Yahoo miesięczne ze splitami (cache). Kapitalizacja = cena nominalna z dnia okładki * akcje z okładki.
Wykluczone: finanse (SIC 6000-6999), brak tickera/cen. OBCIĄŻENIE: tylko spółki notowane dziś (przeżywalność).
Użycie: python3 -I scripts/broad_test.py > /tmp/broad.log 2>&1
"""
import json
import sys
from datetime import datetime
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bm_test_20y as m  # noqa: E402
import bm_test_v2 as v2  # noqa: E402
import bm_test_v3 as v3  # noqa: E402

CACHE = m.CACHE
LISTED = {"NYSE", "Nasdaq", "NYSE American", "NYSEArca", "Cboe BZX"}
MIN_PRICE, MIN_MCAP = 5.0, 100e6


def universe():
    meta = json.loads((CACHE / "sec_meta.json").read_text(encoding="utf-8"))
    out = {}
    for c, v in meta.items():
        if not v.get("tickers") or not v.get("gielda") or not (set(v["gielda"]) & LISTED):
            continue
        sic = int(v["sic"]) if str(v.get("sic") or "").isdigit() else None
        if sic is not None and 6000 <= sic <= 6999:
            continue
        out[int(c)] = {"ticker": v["tickers"][0], "sic": sic}
    return out


def frame_rows(path):
    f = CACHE / "sec_frames" / path
    return json.loads(f.read_text(encoding="utf-8")).get("data", []) if f.exists() else []


def cover_map():
    """{(cik, y): (end, shares)} -- najwcześniejsza okładka w (1 stycznia y+1, 30 kwietnia y+1]."""
    best = {}
    for y in range(2005, 2026):
        lo, hi = f"{y+1}-01-01", f"{y+1}-04-30"
        for src in (f"dei_shares_{y}Q4I.json", f"dei_shares_{y+1}Q1I.json"):
            for r in frame_rows(src):
                if lo < r["end"] <= hi and r.get("val", 0) > 0:
                    k = (int(r["cik"]), y)
                    if k not in best or r["end"] < best[k][0]:
                        best[k] = (r["end"], r["val"])
    return best


def main():
    uni = universe()
    print(f"spółek notowanych (bez finansów) z tickerem: {len(uni)}")
    eq = {}
    for y in range(2005, 2026):
        for r in frame_rows(f"StockholdersEquity_{y}.json"):
            if int(r["cik"]) in uni and r["val"] > 0:
                eq[(int(r["cik"]), y)] = r["val"]
    cov = cover_map()
    data = {}
    for cik, u in uni.items():
        d = v2.load_ev(u["ticker"])
        if d:
            data[cik] = d
    print(f"z cenami Yahoo: {len(data)}")
    panel = {}
    for cik, d in data.items():
        b = {}
        for y in range(2005, 2025):
            e, c = eq.get((cik, y)), cov.get((cik, y))
            if not e or not c:
                continue
            dt = datetime.strptime(c[0], "%Y-%m-%d")
            px = d["mon"].get((dt.year, dt.month))
            if not px:
                continue
            mcap = px[0] * v2.split_factor_after(d["splits"], dt.year, dt.month, dt.day) * c[1]
            if mcap > 0:
                b[y] = (e / mcap, mcap)
        if b:
            panel[cik] = (d, b)
    print(f"spółek z B/M: {len(panel)}")

    def run_bm(filtr):
        years = []
        for y in range(2005, 2025):
            fy, fm = y + 1, 6
            rows = []
            for cik, (d, b) in panel.items():
                if y not in b:
                    continue
                bm, mcap = b[y]
                cur = d["mon"].get((fy, fm))
                if not cur:
                    continue
                if filtr and (cur[0] * v2.split_factor_after(d["splits"], fy, 6, 30) < MIN_PRICE or mcap < MIN_MCAP):
                    continue
                rets = []
                for k in range(1, 13):
                    a, p = d["mon"].get(m.next_month(fy, fm, k)), d["mon"].get(m.next_month(fy, fm, k - 1))
                    rets.append(a[1] / p[1] - 1 if a and p else None)
                rows.append((bm, rets))
            if len(rows) < 50:
                continue
            sp, vs = [], []
            for k in range(12):
                vals = [(bm, r[k]) for bm, r in rows if r[k] is not None]
                q = m.quintile_stats(vals)
                if not q or q[0] is None or q[4] is None:
                    continue
                sp.append(q[4] - q[0])
                vs.append(q[4] - sum(v for _, v in vals) / len(vals))
            if sp:
                years.append({"rok": y, "n": len(rows), "spread": sp, "vs_avg": vs})
        out = {}
        for name, (a, b2) in {"2006-2008": (2005, 2007), "2009-2019": (2008, 2018), "2020-2026": (2019, 2024)}.items():
            sub = [r for r in years if a <= r["rok"] <= b2]
            out[name] = {"Q5-Q1": v2.stats([r["spread"] for r in sub]), "Q5-sr": v2.stats([r["vs_avg"] for r in sub]),
                         "n": {r["rok"]: r["n"] for r in sub}}
        out["caly"] = {"Q5-Q1": v2.stats([r["spread"] for r in years]), "Q5-sr": v2.stats([r["vs_avg"] for r in years])}
        return out

    res = {"bm_bez_filtra": run_bm(False), "bm_filtr_cena5_mcap100": run_bm(True)}
    for k, r in res.items():
        print("==", k)
        for per, v in r.items():
            s = v["Q5-Q1"]
            print(f"  {per}: Q5-Q1 {s['srednia_mies_pp'] if s else None} pp/mies, t_rok {s['t_roczny'] if s else None}, t_nai {s['t_naiwny'] if s else None}", ("n=" + str(v.get("n"))) if v.get("n") else "")
    (m.ROOT / "data" / "broad_results.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
