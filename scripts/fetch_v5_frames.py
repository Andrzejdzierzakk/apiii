#!/usr/bin/env python3
"""Akwizycja ramek XBRL dla rankingu v5 (cechy z bramki JKP v2: ni_be, ope_be, fcf_me). Nie test; zapis do cache.
Okresy roczne CY{y} (przepływy). Równoległość: 4 zapytania/s (limit SEC)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fetch_universe_all as fu  # noqa: E402

TAGI = ["NetIncomeLoss", "NetCashProvidedByUsedInOperatingActivities", "PaymentsToAcquirePropertyPlantAndEquipment", "OperatingIncomeLoss"]
out = fu.CACHE / "sec_frames"
out.mkdir(parents=True, exist_ok=True)
ok = bad = 0
for y in range(2008, 2026):
    for tag in TAGI:
        f = out / f"{tag}_CY{y}.json"
        if f.exists() and f.stat().st_size > 100:
            continue
        body = fu.get(f"https://data.sec.gov/api/xbrl/frames/us-gaap/{tag}/USD/CY{y}.json", rate=4.0)
        if body:
            f.write_bytes(body); ok += 1
        else:
            bad += 1
print(f"pobrane: {ok} | błędy/brak: {bad}")
