#!/usr/bin/env python3
"""Pobiera roczne ramki XBRL do rentowności brutto (GP/A) do cache: data/cache/<PIPELINE_DATA_DAY>/sec_frames/.
Okresy roczne CY{y} (przepływy) i chwile CY{y}Q4I (aktywa), lata 2008-2024. Akwizycja danych, nie test."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fetch_universe_all as fu  # noqa: E402

TAGI_ROCZNE = ["GrossProfit", "Revenues", "RevenueFromContractWithCustomerExcludingAssessedTax", "SalesRevenueNet",
               "CostOfRevenue", "CostOfGoodsAndServicesSold", "CostOfGoodsSold"]
out = fu.CACHE / "sec_frames"
out.mkdir(parents=True, exist_ok=True)
ok = bad = 0
for y in range(2008, 2025):
    zad = [(t, f"CY{y}", f"{t}_CY{y}.json") for t in TAGI_ROCZNE] + [("Assets", f"CY{y}Q4I", f"Assets_{y}.json")]
    for tag, okres, nazwa in zad:
        f = out / nazwa
        if f.exists() and f.stat().st_size > 100:
            continue
        body = fu.get(f"https://data.sec.gov/api/xbrl/frames/us-gaap/{tag}/USD/{okres}.json", rate=4.0)
        if body:
            f.write_bytes(body)
            ok += 1
        else:
            bad += 1
print(f"pobrane: {ok} | błędy/brak: {bad}")
