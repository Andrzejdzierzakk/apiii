#!/usr/bin/env python3
"""Przegląd pozycji portfela w silniku (18.12.2026): pozycja w zamrożonych rankingach v5 (forward-log 2026-12-15),
momentum 12-1 i 1 mies. z cache yahoo_monthly, koszt podatkowy zamknięcia teraz. Opis, NIE test, bez nowej próby.
Koszt podatku: XTB = 19% od zysku (strata = oszczędność przy zysku w 2026), BOS_IKE = 0 [CYTOWANE: config].
Wyjście: data/views/holdings_review.json + tabela.
"""
import json
import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bm_test_20y as m  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
RANK = {"v5_cap1B": "data/forward_log/2026-12-15-v5-cap1B.json", "v5_fund": "data/forward_log/2026-12-15-v5-fund-resff3.json"}


def pct(rank, t):
    return round(100 * (1 - rank.index(t) / len(rank)), 1) if t in rank else None


def mom(t):
    p = m.monthly_prices(t)
    if not p:
        return None, None
    ks = sorted(p)
    if len(ks) < 14:
        return None, None
    # ostatni pełny miesiąc = ks[-2] (ks[-1] może być niepełny)
    a, b, c = p[ks[-14]], p[ks[-3]], p[ks[-2]]
    return round(100 * (b / a - 1), 1), round(100 * (c / b - 1), 1)


def main():
    cfg = yaml.safe_load((ROOT / "config/portfolio.yaml").read_text())
    kurs = {"PLN": 1.0, "USD": 4.1587, "EUR": 4.4504}  # NBP 245/A z 17.12 [PRZETESTOWANE: update_valuations]
    rk = {k: json.loads((ROOT / v).read_text())["ranking"] for k, v in RANK.items()}
    out = []
    for p in cfg["pozycje"]:
        t = p["ticker"]
        v = p["wartosc"] * kurs[p["waluta_wartosci"]]
        z = p["zysk_niezrealizowany"] * kurs[p["waluta_wartosci"]]
        ike = p["konto"].startswith("BOS_IKE")
        m12, m1 = mom(t)
        out.append({"linia": f"{t}|{p['konto']}|{p['waluta_notowania']}", "ticker": t, "sektor": p.get("sektor"),
                    "wartosc_pln": round(v), "zysk_pln": round(z),
                    "podatek_przy_zamknieciu_pln": 0 if ike else round(0.19 * z),
                    "v5_cap1B_pct": pct(rk["v5_cap1B"], t), "v5_fund_pct": pct(rk["v5_fund"], t),
                    "mom_12_1_pct": m12, "mom_1m_pct": m1})
    (ROOT / "data/views/holdings_review.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
    print(f"{'linia':26s} {'wart':>7s} {'zysk':>7s} {'podatek':>7s} {'cap1B':>6s} {'fund':>6s} {'m12-1':>6s} {'m1':>6s}")
    for r in sorted(out, key=lambda r: -(r["v5_cap1B_pct"] or r["v5_fund_pct"] or -1)):
        f = lambda x: "-" if x is None else str(x)
        print(f"{r['linia']:26s} {r['wartosc_pln']:7d} {r['zysk_pln']:7d} {r['podatek_przy_zamknieciu_pln']:7d} "
              f"{f(r['v5_cap1B_pct']):>6s} {f(r['v5_fund_pct']):>6s} {f(r['mom_12_1_pct']):>6s} {f(r['mom_1m_pct']):>6s}")


if __name__ == "__main__":
    main()
