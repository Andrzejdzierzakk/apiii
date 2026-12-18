#!/usr/bin/env python3
"""Rozszerzony przegląd pozycji (18.12.2026): składniki v5 (ni_be, ope_be, fcf_me, resff3) liczone dla WSZYSTKICH pozycji portfela,
także tych spoza uniwersum silnika (spółki zagraniczne, nie-tech, rok obrotowy ≠ kalendarzowy), i ustawione w przekroju rankingów v5 z 15.12.
Źródło finansów: Yahoo fundamentals-timeseries (najnowszy rok obrotowy zakończony do 30.06.2026, czyli raport znany w miesiącu formowania; silnik używa CY2025); ceny: Yahoo miesięczne ze zdarzeniami.
Walidacja: te same składniki dla spółek, które silnik już ocenia (SEC frames) — odchylenia w raporcie.
To NIE jest nowy test hipotezy ani zmiana rankingu; opis. Przybliżenia: waluty lokalne dla spółek zagranicznych (ratio), FX pominięty w resff3.
Wyjście: data/views/holdings_v5_ext.json + tabela.
"""
import json
import sys
import time
import urllib.request
from pathlib import Path

import numpy as np
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bm_test_v2 as v2  # noqa: E402
import ranking_v5 as r5  # noqa: E402
import calendar  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
C = ROOT / "data/cache/2026-12-18"
EV_DAY = ROOT / "data/cache/2026-12-15/yahoo_monthly_ev"
EV_NEW = C / "yahoo_monthly_ev"
UA = {"User-Agent": "Mozilla/5.0 (research cache)"}
SYM = {"TSM": "2330.TW", "ASML": "ASML.AS", "ASM": "ASM.AS"}  # notowania lokalne (waluta = waluta sprawozdań)
TYPY = ["annualNetIncomeCommonStockholders", "annualNetIncome", "annualOperatingIncome", "annualStockholdersEquity",
        "annualOperatingCashFlow", "annualCapitalExpenditure", "annualOrdinarySharesNumber"]


def pobierz(url, plik):
    f = Path(plik)
    if f.exists() and f.stat().st_size > 100:
        return f.read_bytes()
    f.parent.mkdir(parents=True, exist_ok=True)
    for i in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30) as r:
                b = r.read()
            f.write_bytes(b)
            return b
        except Exception:
            time.sleep(4 * (i + 1))
    return b""


def ev(sym):
    for d in (EV_DAY, EV_NEW):
        if (d / f"{sym}.json").exists() and (d / f"{sym}.json").stat().st_size > 100:
            v2.EV_DIR = d
            return v2.load_ev(sym)
    pobierz(f"https://query1.finance.yahoo.com/v8/finance/chart/{sym}?period1=1104537600&period2={int(time.time())}&interval=1mo&events=div%7Csplit",
            EV_NEW / f"{sym}.json")
    v2.EV_DIR = EV_NEW
    return v2.load_ev(sym)


def fin(sym):
    b = pobierz(f"https://query1.finance.yahoo.com/ws/fundamentals-timeseries/v1/finance/timeseries/{sym}?type={','.join(TYPY)}&merge=false&period1=1577836800&period2=1797638400",
                C / f"ft_{sym}.json")
    out = {}
    for r in json.loads(b)["timeseries"]["result"]:
        t = r["meta"]["type"][0]
        for x in r.get(t, []) or []:
            if x and "2025-01-01" <= x.get("asOfDate", "") <= "2026-06-30" and x.get("reportedValue", {}).get("raw") is not None:
                if t not in out or x["asOfDate"] > out[t][0]:  # najnowszy rok obrotowy zakończony do 30.06.2026 (raport dostępny w FM)
                    out[t] = (x["asOfDate"], float(x["reportedValue"]["raw"]), x.get("currencyCode"))
    return out


def skladniki(sym):
    d = ev(sym)
    f = fin(sym)
    c, braki = {}, []
    if not d:
        return c, ["ceny"], f
    ni = f.get("annualNetIncomeCommonStockholders") or f.get("annualNetIncome")
    eq, opi = f.get("annualStockholdersEquity"), f.get("annualOperatingIncome")
    ocf, cap, sh = f.get("annualOperatingCashFlow"), f.get("annualCapitalExpenditure"), f.get("annualOrdinarySharesNumber")
    if ni and eq and eq[1] > 0:
        c["ni_be"] = ni[1] / eq[1]
    if opi and eq and eq[1] > 0:
        c["ope_be"] = opi[1] / eq[1]
    if ocf and cap and sh:
        end = ocf[0]
        y, mo, dd = int(end[:4]), int(end[5:7]), int(end[8:10])
        px = d["mon"].get((y, mo))
        if px:
            mcap = px[0] * v2.split_factor_after(d["splits"], y, mo, dd) * sh[1]
            c["fcf_me"] = (ocf[1] - abs(cap[1])) / mcap
    rm = r5.resid_mom(d["mon"], r5.ff3())
    if rm is not None:
        c["resff3"] = rm
    braki = [k for k in r5.COMP if k not in c]
    m = d["mon"]
    a, b, z = m.get((2025, 11)), m.get((2026, 10)), m.get((2026, 11))
    if a and b and z:
        c["_mom_12_1_pct"] = round(100 * (b[1] / a[1] - 1), 1)
        c["_mom_1m_pct"] = round(100 * (z[1] / b[1] - 1), 1)
    return c, braki, f


def pozycja(c, U):
    """Percentyl złożonego x w przekroju U (wynik main ranking_v5)."""
    rk = []
    for k in r5.COMP:
        w = U["wart"][k]
        ok = np.isfinite(w)
        if k in c and ok.sum() > 1:
            rk.append((w[ok] < c[k]).sum() / (ok.sum() - 1))
    if len(rk) < r5.MIN_SKL:
        return None, len(rk)
    x = float(np.mean(rk))
    xs = U["x"][np.isfinite(U["x"])]
    return round(100 * float((xs < x).mean()), 1), len(rk)


def main():
    r5.FY, r5.FM = 2026, 11
    U = {"v5_fund (1315)": r5.main("2026-12-15", "0", "v5-fund-resff3"),
         "v5_cap1B (841)": r5.main("2026-12-15", "1000000000", "v5-cap1B")}
    cfg = yaml.safe_load((ROOT / "config/portfolio.yaml").read_text())
    tick = sorted({p["ticker"] for p in cfg["pozycje"]})
    out = {}
    for t in tick:
        sym = SYM.get(t, t)
        c, braki, f = skladniki(sym)
        mom = {k: c.pop(k) for k in list(c) if k.startswith("_")}
        wiersz = {"sym": sym, "skladniki": {k: round(float(v), 4) for k, v in c.items()}, "braki": braki, **mom}
        for nazwa, u in U.items():
            wiersz[nazwa] = pozycja(c, u)[0]
            wiersz["n_skl"] = pozycja(c, u)[1]
        # walidacja vs silnik, jeśli spółka jest w uniwersum
        ciki = {u["tick"][ck]: i for u in [U["v5_fund (1315)"]] for i, ck in enumerate(u["ciki"])}
        if t in ciki:
            i = ciki[t]
            wiersz["silnik"] = {k: (None if not np.isfinite(U["v5_fund (1315)"]["wart"][k][i]) else round(float(U["v5_fund (1315)"]["wart"][k][i]), 4)) for k in r5.COMP}
        out[t] = wiersz
        time.sleep(0.5)
    (ROOT / "data/views/holdings_v5_ext.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
    print(f"{'ticker':10s} {'fund':>6s} {'cap1B':>6s} n  braki  | składniki | silnik (walidacja)")
    for t, w in out.items():
        print(f"{t:10s} {str(w['v5_fund (1315)']):>6s} {str(w['v5_cap1B (841)']):>6s} {w['n_skl']} {w['braki']} | {w['skladniki']} | {w.get('silnik','-')}")


if __name__ == "__main__":
    main()
