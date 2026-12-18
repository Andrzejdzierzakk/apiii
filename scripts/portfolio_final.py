#!/usr/bin/env python3
"""Końcowa ocena portfela (18.12.2026): koncentracja, ekspozycja semi/AI, waluty, beta do SMH i SPY, zmienność, historyczny max DD
(stałe wagi z dziś, 60 mies. miesięcznych zwrotów adj; waluty lokalne, FX pominięty), scenariusze SMH ±, podatek niezrealizowany.
Opis, NIE test. Wyceny: config (17.12), NBP 245/A. Wyjście: data/views/portfolio_final.json + tabela.
"""
import json
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import holdings_v5_ext as hx  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
KURS = {"PLN": 1.0, "USD": 4.1587, "EUR": 4.4504}
SEMI = {"NVDA", "AVGO", "TSM", "MU", "LRCX", "AMAT", "ASML", "ASM", "000660.KS", "WDC"}  # WDC: pamięć masowa AI (przybliżenie)
AI_DUZE = {"AMZN", "GOOGL"}  # hyperscalery: ekspozycja pośrednia na AI [ZAŁOŻENIE]


def zwroty(sym, n=60):
    d = hx.ev(hx.SYM.get(sym, sym))
    ks = sorted(d["mon"])[:-1]  # bez bieżącego, niepełnego miesiąca
    ks = ks[-(n + 1):]
    p = np.array([d["mon"][k][1] for k in ks])
    return dict(zip(ks[1:], p[1:] / p[:-1] - 1))


def main():
    cfg = yaml.safe_load((ROOT / "config/portfolio.yaml").read_text())
    poz = cfg["pozycje"]
    tickers = sorted({p["ticker"] for p in poz})
    w_pln = defaultdict(float)
    for p in poz:
        w_pln[p["ticker"]] += p["wartosc"] * KURS[p["waluta_wartosci"]]
    total = sum(w_pln.values())
    wagi = {t: v / total for t, v in w_pln.items()}
    R = {t: zwroty(t) for t in tickers}
    smh, spy = zwroty("SMH"), zwroty("SPY")
    wspolne = sorted(set(smh) & set(spy) & set.intersection(*[set(r) for r in R.values()]))
    pr = np.array([sum(wagi[t] * R[t][k] for t in tickers) for k in wspolne])
    rs, rp = np.array([smh[k] for k in wspolne]), np.array([spy[k] for k in wspolne])
    beta_smh = float(np.cov(pr, rs)[0, 1] / np.var(rs, ddof=1))
    beta_spy = float(np.cov(pr, rp)[0, 1] / np.var(rp, ddof=1))
    corr = float(np.corrcoef(pr, rs)[0, 1])
    eq = np.cumprod(1 + pr)
    dd = float(np.min(eq / np.maximum.accumulate(eq) - 1))
    waluty = defaultdict(float)
    for p in poz:
        waluty[p["waluta_notowania"]] += p["wartosc"] * KURS[p["waluta_wartosci"]]
    zysk = sum(p["zysk_niezrealizowany"] * KURS[p["waluta_wartosci"]] for p in poz)
    belka_xtb = sum(0.19 * p["zysk_niezrealizowany"] * KURS[p["waluta_wartosci"]] for p in poz if p["konto"].startswith("XTB") and p["zysk_niezrealizowany"] > 0)
    konta = defaultdict(float)
    for p in poz:
        konta[p["konto"]] += p["wartosc"] * KURS[p["waluta_wartosci"]]
    out = {"suma_pln": round(total), "n_spolek": len(tickers),
           "wagi_pct": {t: round(100 * w, 1) for t, w in sorted(wagi.items(), key=lambda x: -x[1])},
           "semi_pct": round(100 * sum(wagi[t] for t in tickers if t in SEMI), 1),
           "semi_plus_hyperscalery_pct": round(100 * sum(wagi[t] for t in tickers if t in SEMI | AI_DUZE), 1),
           "top3_pct": round(100 * sum(sorted(wagi.values(), reverse=True)[:3]), 1),
           "HHI": round(sum(w * w for w in wagi.values()), 3), "efektywna_liczba_pozycji": round(1 / sum(w * w for w in wagi.values()), 1),
           "waluty_pct": {k: round(100 * v / total, 1) for k, v in waluty.items()},
           "konta_pct": {k: round(100 * v / total, 1) for k, v in konta.items()},
           "beta_SMH": round(beta_smh, 2), "beta_SPY": round(beta_spy, 2), "korelacja_SMH": round(corr, 2),
           "zmiennosc_roczna_pct": round(100 * float(np.std(pr, ddof=1) * np.sqrt(12)), 1), "zmiennosc_SMH_pct": round(100 * float(np.std(rs, ddof=1) * np.sqrt(12)), 1),
           "maxDD_stale_wagi_pct": round(100 * dd, 1), "miesiecy": len(wspolne), "okres": [list(wspolne[0]), list(wspolne[-1])],
           "scenariusze_6m_pct": {f"SMH {s:+d}%": round(100 * beta_smh * s / 100, 1) for s in (-30, -20, -10, 10, 20, 30)},
           "niezrealizowany_zysk_pln": round(zysk), "belka_od_zyskow_xtb_pln": round(belka_xtb)}
    (ROOT / "data/views/portfolio_final.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
    print(json.dumps({k: v for k, v in out.items() if k not in ("wagi_pct",)}, ensure_ascii=False))
    print("wagi:", out["wagi_pct"])


if __name__ == "__main__":
    main()
