#!/usr/bin/env python3
"""Symulacja opisowa miksu ETF / spółki indywidualne (18.12.2026). NIE test czynnika, NIE zmienia licznika prób.
Ceny miesięczne (adjclose) z cache 2026-12-15/yahoo_monthly. ETF = SMH. Spółki = równa waga WSZYSTKICH spółek semi
dostępnych w danym miesiącu (bez wyboru: ranking v5 nie istnieje historycznie). Miks utrzymywany co miesiąc (rebalans).
Koszt: ZAŁOŻENIE 0,30% rocznie od części w spółkach (spread+FX), 0,10% rocznie od ETF.
Uwagi: uniwersum = spółki notowane dziś (błąd przeżycia) -> wynik spółek ZAWYŻONY. Okno: lata z danymi SMH.
Wyjście: data/views/mix_sim.json.
"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bm_test_20y as m  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
SIC = {"3674", "3559", "3825"}
MIXY = {"A_tylko_ETF": 0.0, "B_70_spolek_30_ETF": 0.70, "B2_60_spolek_40_ETF": 0.60, "C_tylko_spolki": 1.0}
KOSZT_SPOLKI, KOSZT_ETF = 0.0030, 0.0010


def stopy(p):
    ks = sorted(p)
    return {ks[i]: p[ks[i]] / p[ks[i - 1]] - 1 for i in range(1, len(ks)) if ks[i - 1] in p and p[ks[i - 1]] > 0}


def main():
    meta = json.loads((ROOT / "data/cache/2026-12-15/sec_meta.json").read_text())
    tick = sorted({t for v in meta.values() if v.get("sic") in SIC for t in v.get("tickers", [])})
    st = {t: stopy(p) for t in tick if (p := m.monthly_prices(t))}
    smh = stopy(m.monthly_prices("SMH"))
    miesiace = sorted(smh)
    srednia = {}
    for k in miesiace:
        r = [s[k] for s in st.values() if k in s]
        srednia[k] = float(np.mean(r)) if len(r) >= 10 else None
    okres = [k for k in miesiace if srednia.get(k) is not None]
    out = {"spolek": len(st), "miesiecy": len(okres), "okres": [okres[0], okres[-1]], "miksy": {}}
    rets = {}
    for name, w in MIXY.items():
        r = []
        for k in okres:
            ks = srednia[k]
            koszt = w * KOSZT_SPOLKI + (1 - w) * KOSZT_ETF
            r.append(w * ks + (1 - w) * smh[k] - koszt / 12)
        rets[name] = np.array(r)
    base = rets["A_tylko_ETF"]
    lata = len(okres) / 12
    for name, r in rets.items():
        eq = np.cumprod(1 + r)
        dd = np.min(eq / np.maximum.accumulate(np.concatenate([[1.0], eq]))[1:] - 1)
        roll = np.array([np.prod(1 + r[i:i + 6]) - 1 for i in range(len(r) - 5)])
        rollb = np.array([np.prod(1 + base[i:i + 6]) - 1 for i in range(len(base) - 5)])
        out["miksy"][name] = {
            "CAGR_pct": round(100 * (eq[-1] ** (1 / lata) - 1), 2),
            "zmiennosc_roczna_pct": round(100 * np.std(r) * np.sqrt(12), 2),
            "max_DD_pct": round(100 * dd, 1),
            "najgorsze_6m_pct": round(100 * roll.min(), 1),
            "P_6m_wzrost": round(float(np.mean(roll > 0)), 3),
            "P_6m_bije_ETF": round(float(np.mean(roll > rollb)), 3),
            "wartosc_1000_USD_koniec": round(1000 * eq[-1], 0),
            "okna_6m": int(len(roll)),
        }
    (ROOT / "data/views").mkdir(parents=True, exist_ok=True)
    (ROOT / "data/views/mix_sim.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
    print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
