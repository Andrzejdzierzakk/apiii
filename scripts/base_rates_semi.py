#!/usr/bin/env python3
"""Stopy bazowe (opis, NIE test czynnika, bez nowej próby): jak często spółki semi i SMH rosną w 6 mies.
Okna niezachodzące: start styczeń i lipiec, 2007–2026. Uniwersum: tickery semi (SIC 3674/3559/3825) z cache yahoo_monthly.
UWAGA: uniwersum = spółki notowane dziś (błąd przeżycia) -> stopy dla pojedynczych spółek ZAWYŻONE [ZAŁOŻENIE: kierunek].
Wyjście: data/views/base_rates_semi.json + podsumowanie.
"""
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bm_test_20y as m  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
SIC = {"3674", "3559", "3825"}


def r6(p, y, mo):
    a, b = p.get((y, mo)), p.get(m.next_month(y, mo, 6))
    return b / a - 1 if a and b else None


def main():
    meta = json.loads((ROOT / "data/cache/2026-12-15/sec_meta.json").read_text())
    tick = sorted({t for v in meta.values() if v.get("sic") in SIC for t in v.get("tickers", [])})
    ceny = {t: p for t in tick if (p := m.monthly_prices(t))}
    smh = m.monthly_prices("SMH")
    okna = [(y, mo) for y in range(2007, 2026) for mo in (1, 7) if (y, mo) <= (2026, 5)]
    sp, s_up, s_20, s_bt, kosz, smh_r = 0, 0, 0, 0, [], []
    for y, mo in okna:
        b = r6(smh, y, mo)
        if b is None:
            continue
        smh_r.append(b)
        rs = [x for p in ceny.values() if (x := r6(p, y, mo)) is not None]
        kosz.append(sum(rs) / len(rs))
        for x in rs:
            sp += 1; s_up += x > 0; s_20 += x > 0.2; s_bt += x > b
    f = lambda xs, c: round(sum(c(x) for x in xs) / len(xs), 3)
    res = {"okna": len(smh_r), "spolek": len(ceny), "obserwacji_spolka_okno": sp,
           "spolka_P_wzrost": round(s_up / sp, 3), "spolka_P_wzrost_20": round(s_20 / sp, 3), "spolka_P_bije_SMH": round(s_bt / sp, 3),
           "SMH_P_wzrost": f(smh_r, lambda x: x > 0), "SMH_P_wzrost_20": f(smh_r, lambda x: x > 0.2),
           "koszyk_rowny_P_wzrost": f(kosz, lambda x: x > 0), "koszyk_P_bije_SMH": round(sum(k > s for k, s in zip(kosz, smh_r)) / len(kosz), 3),
           "SMH_sredni_6m": round(sum(smh_r) / len(smh_r), 3)}
    (ROOT / "data/views/base_rates_semi.json").write_text(json.dumps(res, indent=1))
    print(res)


if __name__ == "__main__":
    main()
