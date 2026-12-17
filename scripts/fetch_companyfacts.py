#!/usr/bin/env python3
"""Pobiera SEC companyfacts dla CIK-ów z firm_year_features.csv i zapisuje tylko tagi potrzebne do kz (z datą `filed`).

Wynik: data/cache/2026-12-16/companyfacts/CIK<10 cyfr>.json (format: {"cik", "facts": {tag: [rekordy]}}).
Rekord: end, start, val, accn, fy, fp, form, filed. Pełne surowe pliki NIE są zapisywane (rozmiar).
Uruchomienie: python3 -I scripts/fetch_companyfacts.py   (wznawia: pomija pliki już zapisane)
User-Agent generyczny (bez danych użytkownika), limit ok. 8 żądań/s (wymóg SEC: 10/s).
"""
import csv
import json
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CSV = ROOT / "data" / "features" / "firm_year_features.csv"
OUT = ROOT / "data" / "cache" / "2026-12-16" / "companyfacts"
UA = "apiii-research-client generic"
TAGI = {
    "us-gaap": [
        "NetIncomeLoss", "DepreciationDepletionAndAmortization", "DepreciationAndAmortization",
        "DepreciationAmortizationAndAccretionNet", "Assets", "PropertyPlantAndEquipmentNet",
        "StockholdersEquity", "LongTermDebtNoncurrent", "LongTermDebtCurrent", "LongTermDebt",
        "DebtCurrent", "CashAndCashEquivalentsAtCarryingValue", "PaymentsOfDividends",
        "PaymentsOfDividendsCommonStock", "Revenues", "RevenueFromContractWithCustomerExcludingAssessedTax",
        "SalesRevenueNet", "OperatingIncomeLoss", "Liabilities", "LiabilitiesCurrent", "AssetsCurrent",
        "RetainedEarningsAccumulatedDeficit", "ShortTermBorrowings", "CommonStockSharesOutstanding",
        "DividendsCommonStockCash", "DividendsCommonStock", "PaymentsOfOrdinaryDividends",
    ],
    "dei": ["EntityCommonStockSharesOutstanding"],
}
POLA = ["end", "start", "val", "accn", "fy", "fp", "form", "filed"]


def pobierz(cik10):
    url = f"https://data.sec.gov/api/xbrl/companyfacts/CIK{cik10}.json"
    for proba in range(5):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=60) as r:
                return json.loads(r.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
            if e.code in (429, 503):
                time.sleep(5 * (proba + 1))
                continue
            raise
        except urllib.error.URLError:
            time.sleep(5 * (proba + 1))
    return "BLAD"


def odfiltruj(raw, cik10):
    out = {}
    for tax, tagi in TAGI.items():
        for tag in tagi:
            fakt = raw.get("facts", {}).get(tax, {}).get(tag)
            if not fakt:
                continue
            rek = []
            for jednostka, lista in fakt.get("units", {}).items():
                for x in lista:
                    if x.get("filed") is None:
                        continue
                    rek.append({"jedn": jednostka, **{k: x.get(k) for k in POLA}})
            if rek:
                out[tag] = rek
    return {"cik": cik10, "facts": out}


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    ciks = sorted({int(r["cik"]) for r in csv.DictReader(open(CSV, encoding="utf-8")) if r["cik"]})
    braki, bledy, pobrane = [], [], 0
    for i, c in enumerate(ciks, 1):
        cik10 = f"{c:010d}"
        f = OUT / f"CIK{cik10}.json"
        if f.exists():
            continue
        raw = pobierz(cik10)
        if raw is None:
            braki.append(cik10)
            f.write_text(json.dumps({"cik": cik10, "facts": {}, "uwaga": "404"}), encoding="utf-8")
        elif raw == "BLAD":
            bledy.append(cik10)
        else:
            f.write_text(json.dumps(odfiltruj(raw, cik10), ensure_ascii=False), encoding="utf-8")
            pobrane += 1
        time.sleep(0.13)
        if i % 250 == 0:
            print(f"{i}/{len(ciks)} pobrane={pobrane} brak={len(braki)} bledy={len(bledy)}", flush=True)
    print(f"KONIEC pobrane={pobrane} brak_404={len(braki)} bledy={len(bledy)}", flush=True)
    (OUT / "_manifest.json").write_text(json.dumps({"cik_razem": len(ciks), "pobrane": pobrane,
                                                    "404": braki, "bledy": bledy}, ensure_ascii=False), encoding="utf-8")
    return 0 if not bledy else 1


if __name__ == "__main__":
    sys.exit(main())
