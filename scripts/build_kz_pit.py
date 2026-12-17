#!/usr/bin/env python3
"""kz_index z punktem czasowym (PIT) z SEC companyfacts (data/cache/2026-12-16/companyfacts/).

Zasada PIT: dla formowania czerwiec Y = fy+1 używamy wyłącznie zgłoszeń z datą `filed` <= 30.06.Y.
- przepływy (NI, DA, dywidendy): okres 350-380 dni, koniec w roku fy; spośród zgłoszonych przed cutoff
  bierzemy największy koniec okresu, a przy remisie najpóźniej zgłoszony;
- stany (Assets, PP&E, CEQ, LTD, DebtCurrent, Cash): koniec w roku fy (PP&E: fy-1), j.w.;
- akcje (CommonStockSharesOutstanding, dei:EntityCommonStockSharesOutstanding): najnowszy koniec <= cutoff, zgłoszony <= cutoff;
- ME = cena nominalna czerwca Y (build_features_6.ceny_czerwiec) x akcje PIT.
Dług D = DebtCurrent (a gdy brak LongTermDebtCurrent) + LongTermDebtNoncurrent (bez fallbacku do LongTermDebt).
Dywidendy: brak WSZYSTKICH tagów dywidend w companyfacts spółki -> 0 (niepłacący); są tagi, ale brak zgłoszenia
PIT dla fy -> None (wykluczona). Wzór KZ identyczny z build_features_6.kaplan_zingales.

Wynik: data/features/kz_pit.csv (cik, fy, ticker, kz_pit, powod). Uruchomienie: python3 -I scripts/build_kz_pit.py
"""
import csv
import json
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_features_6 as b6  # noqa: E402  (ceny_czerwiec: nominalna cena czerwca)

CSV_IN = ROOT / "data" / "features" / "firm_year_features.csv"
CF = ROOT / "data" / "cache" / "2026-12-16" / "companyfacts"
CSV_OUT = ROOT / "data" / "features" / "kz_pit.csv"
FORMY_ROCZNE = ("10-K", "20-F", "40-F")
TAG_DIV = ["PaymentsOfDividends", "PaymentsOfDividendsCommonStock", "DividendsCommonStockCash",
           "DividendsCommonStock", "PaymentsOfOrdinaryDividends"]
TAG_DLUGU = ["DebtCurrent", "LongTermDebtCurrent", "LongTermDebtNoncurrent", "LongTermDebt", "ShortTermBorrowings"]
TAG_DA = ["DepreciationDepletionAndAmortization", "DepreciationAndAmortization",
          "DepreciationAmortizationAndAccretionNet"]

_cache = {}


def facts(cik):
    if cik not in _cache:
        f = CF / f"CIK{int(cik):010d}.json"
        _cache[cik] = json.loads(f.read_text(encoding="utf-8")) if f.exists() else None
    return _cache[cik]


def rek(cik, tag, cutoff):
    """Rekordy USD tagu, zgłoszone <= cutoff (lista słowników)."""
    d = facts(cik)
    if d is None:
        return None
    lista = d.get("facts", {}).get(tag)
    if not lista:
        return []
    return [r for r in lista if r.get("filed") and r["filed"] <= cutoff and r.get("jedn") in ("USD", "shares")]


def fy_ok(end, fy):
    """Koniec okresu należy do roku fy; FYE w styczniu/lutym roku fy+1 liczy się jako fy (17.12, red-team #59)."""
    y, m = int(end[:4]), int(end[5:7])
    return y == fy or (y == fy + 1 and m <= 2)


def _dni(r):
    return (date.fromisoformat(r["end"]) - date.fromisoformat(r["start"])).days


def przeplyw(cik, tagi, fy, cutoff):
    for tag in tagi:
        rs = rek(cik, tag, cutoff)
        if rs is None or not rs:
            continue
        rs = [r for r in rs if r.get("start") and r.get("end") and 350 <= _dni(r) <= 380
              and r.get("form", "").startswith(FORMY_ROCZNE) and fy_ok(r["end"], fy)]
        if rs:
            best = max(rs, key=lambda r: (r["end"], r["filed"]))
            return best["val"]
    return None


def stan(cik, tag, fy, cutoff):
    rs = rek(cik, tag, cutoff)
    if not rs:
        return None
    rs = [r for r in rs if not r.get("start") and r.get("end") and r.get("form", "").startswith(FORMY_ROCZNE)
          and fy_ok(r["end"], fy)]
    if not rs:
        return None
    return max(rs, key=lambda r: (r["end"], r["filed"]))["val"]


def akcje(cik, cutoff, ticker, fy):
    """Akcje PIT skorygowane o splity między zgłoszeniem a 30.06 fy+1 (#61): splity z datą > dzień zgłoszenia i < 1 lipca.
    Spójne z ceną nominalną czerwca (ceny_czerwiec mnoży tylko splity od 1 lipca)."""
    for tag in ("CommonStockSharesOutstanding", "EntityCommonStockSharesOutstanding"):
        rs = rek(cik, tag, cutoff)
        if rs:
            rs = [r for r in rs if r.get("end") and r["end"] <= cutoff]
            if rs:
                best = max(rs, key=lambda r: (r["end"], r["filed"]))
                return best["val"] * split_akcji(ticker, best["filed"], fy + 1)
    return None


def split_akcji(ticker, filed, rok):
    """Iloczyn stosunków splitów Yahoo o dacie w (filed, 1 lipca rok]; 1.0 gdy brak danych."""
    if not ticker:
        return 1.0
    f = b6.YF / f"{ticker}.json"
    if not f.exists():
        return 1.0
    try:
        r = json.loads(f.read_text(encoding="utf-8"))["chart"]["result"][0]
    except Exception:
        return 1.0
    from datetime import datetime, timezone
    t0 = datetime.fromisoformat(filed).replace(tzinfo=timezone.utc).timestamp() + 86400
    t1 = datetime(rok, 7, 1, tzinfo=timezone.utc).timestamp()
    F = 1.0
    for sp in ((r.get("events") or {}).get("splits") or {}).values():
        d = float(sp.get("date") or 0)
        if t0 <= d < t1:
            num, den = float(sp.get("numerator") or 0), float(sp.get("denominator") or 0)
            if num > 0 and den > 0:
                F *= num / den
    return F


def bez_tagow(cik, tagi):
    """True gdy companyfacts spółki nie ma żadnego z podanych tagów (także gdy brak pliku: False)."""
    d = facts(cik)
    return d is not None and all(not d.get("facts", {}).get(t) for t in tagi)


def dywidendy(cik, fy, cutoff):
    """#64: zgłoszenie dywidend PIT -> |wartość|; spółka bez ŻADNEGO z 5 tagów dywidend -> 0 [ZAŁOŻENIE: niepłacąca];
    tag jest, ale brak zgłoszenia PIT dla fy -> None (wiersz wykluczony)."""
    for t in TAG_DIV:
        v = przeplyw(cik, [t], fy, cutoff)
        if v is not None:
            return abs(v)
    if bez_tagow(cik, TAG_DIV):
        return 0.0
    return None


def kz(ni, da, ppe_lag, ta, me, ceq, ltd, dcur, cash, div):
    """Identyczny wzór jak build_features_6.kaplan_zingales (bez zmian)."""
    if None in (ni, da, ppe_lag, ta, me, ceq, ltd, dcur, cash, div) or ppe_lag <= 0 or ta <= 0:
        return None
    dl = ltd + dcur
    if dl + ceq <= 0:
        return None
    cf = (ni + da) / ppe_lag
    q = (ta + me - ceq) / ta
    lev = dl / (dl + ceq)
    return -1.002 * cf + 0.283 * q + 3.139 * lev - 39.368 * (abs(div) / ppe_lag) - 1.315 * (cash / ppe_lag)


def wiersz(cik, ticker, fy):
    cutoff = f"{fy + 1}-06-30"
    ni = przeplyw(cik, ["NetIncomeLoss"], fy, cutoff)
    da = przeplyw(cik, TAG_DA, fy, cutoff)
    ta = stan(cik, "Assets", fy, cutoff)
    ppe = stan(cik, "PropertyPlantAndEquipmentNet", fy - 1, cutoff)
    ceq = stan(cik, "StockholdersEquity", fy, cutoff)
    ltdn = stan(cik, "LongTermDebtNoncurrent", fy, cutoff)
    dcur = stan(cik, "DebtCurrent", fy, cutoff)
    if dcur is None:
        dcur = stan(cik, "LongTermDebtCurrent", fy, cutoff)
    cash = stan(cik, "CashAndCashEquivalentsAtCarryingValue", fy, cutoff)
    div = dywidendy(cik, fy, cutoff)
    sh = akcje(cik, cutoff, ticker, fy)
    cz = b6.ceny_czerwiec(ticker, fy + 1) if ticker else None
    p = cz["cena_nom"] if cz else None
    me = p * sh if (p and sh) else None
    braki = [n for n, v in [("NI", ni), ("DA", da), ("TA", ta), ("PPE_lag", ppe), ("CEQ", ceq), ("LTD_N", ltdn),
                             ("DCUR", dcur), ("CASH", cash), ("DIV", div), ("ME", me)] if v is None]
    val = kz(ni, da, ppe, ta, me, ceq, ltdn, dcur, cash, div)
    return val, ("" if val is not None else "brak:" + ",".join(braki))


def main():
    rows = [r for r in csv.DictReader(open(CSV_IN, encoding="utf-8")) if r["cik"] and r["fy"]
            and 2010 <= int(r["fy"]) <= 2022]
    wyniki = []
    for r in rows:
        cik, fy = int(r["cik"]), int(r["fy"])
        val, powod = wiersz(cik, r["ticker"], fy)
        wyniki.append({"cik": cik, "fy": fy, "ticker": r["ticker"], "kz_pit": "" if val is None else val,
                       "powod": powod})
    with open(CSV_OUT, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["cik", "fy", "ticker", "kz_pit", "powod"])
        w.writeheader()
        w.writerows(wyniki)
    n = sum(1 for x in wyniki if x["kz_pit"] != "")
    print(f"wiersze={len(wyniki)} kz_pit={n} zapisano: {CSV_OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    sys.exit(main())
