#!/usr/bin/env python3
"""AKWIZYCJA (nie test): brakujące tagi XBRL dla 6 cech kompozytu (o_score, z_score, kz_index, niq_su, saleq_su, ni_inc8q).

Zapis: data/cache/<PIPELINE_DATA_DAY>/sec_frames/ w formacie istniejących plików: <Tag>_CY<y>.json (przepływy roczne),
<Tag>_CY<y>Q<q>.json (przepływy kwartalne), <Tag>_CY<y>Q4I.json (chwile, koniec roku), <Tag>_<y>.json (zgodność z fetch_gpa_frames).
Lata 2009-2025 (XBRL od 2009). Brak danych dla danej ramki = zapis pustego pliku NIE jest robiony; log liczy błędy/brak.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fetch_universe_all as fu  # noqa: E402

ROCZNE = ["DepreciationDepletionAndAmortization", "DepreciationAndAmortization", "PaymentsOfDividends"]  # przepływy
INSTANT = ["AssetsCurrent", "LiabilitiesCurrent", "Liabilities", "RetainedEarningsAccumulatedDeficit",
           "CashAndCashEquivalentsAtCarryingValue",
           "PropertyPlantAndEquipmentNet", "LongTermDebt", "DebtCurrent",
           "LongTermDebtCurrent", "LongTermDebtNoncurrent", "ShortTermBorrowings"]  # kz_index: PP&E i dług (16.12: tagi długu rozszerzone)
KWARTALNE = ["Revenues", "NetIncomeLoss"]
LATA = range(2009, 2026)

out = fu.CACHE / "sec_frames"
out.mkdir(parents=True, exist_ok=True)
ok = bad = skip = 0
for y in LATA:
    zad = []
    for t in ROCZNE:
        zad.append((t, f"CY{y}", f"{t}_CY{y}.json"))
    for t in INSTANT:
        zad.append((t, f"CY{y}Q4I", f"{t}_CY{y}Q4I.json"))
    for t in KWARTALNE:
        for q in (1, 2, 3, 4):
            zad.append((t, f"CY{y}Q{q}", f"{t}_CY{y}Q{q}.json"))
    for tag, okres, nazwa in zad:
        f = out / nazwa
        if f.exists() and f.stat().st_size > 100:
            skip += 1
            continue
        body = fu.get(f"https://data.sec.gov/api/xbrl/frames/us-gaap/{tag}/USD/{okres}.json", rate=4.0)
        if body:
            f.write_bytes(body)
            ok += 1
        else:
            bad += 1
print(f"pobrane: {ok} | istniejące pominięte: {skip} | błędy/brak: {bad}")
