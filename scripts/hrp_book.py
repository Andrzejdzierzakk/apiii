#!/usr/bin/env python3
"""Koncentracja ryzyka portfela + HRP z ustaloną częścią (fixed-core, kod użytkownika: scripts/hrp_core.py).

1. Udział semi/AI w KAPITALE vs w RYZYKU (kontrybucja do wariancji, kowariancja Ledoit-Wolf, 252 s).
2. HRP dla wolnej gotówki (7 000 USD) między kandydatami ze skanu szerokiego, przy obecnym portfelu
   traktowanym jako stały rdzeń; limit udziału klastra w wariancji 40% — jak w beat_and_drop_pro.py.
Wynik: data/hrp_book.json
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_overrides as bo  # noqa: E402
import hrp_core  # noqa: E402

R = Path(__file__).resolve().parent.parent
MAP = {"ASM": "ASM.AS"}
N_CAND = 12


def main():
    cfg = yaml.safe_load((R / "config/portfolio.yaml").read_text())
    bs = json.loads((R / "data/broad_scan.json").read_text())
    S = {x["ticker"]: x for x in bs["spolki"]}
    h = pd.read_pickle(bo.CACHE / "broad_history.pkl")
    usd, eur = cfg["kursy_bazowe"]["usd_pln"], cfg["kursy_bazowe"]["eur_pln"]
    conv = {"PLN": 1.0, "USD": usd, "EUR": eur}
    book = {}
    for p in cfg["pozycje"]:
        t = MAP.get(p["ticker"], p["ticker"])
        book[t] = book.get(t, 0) + p["wartosc"] * conv[p["waluta_wartosci"]]
    tot = cfg["podsumowanie"]["wartosc_portfela_pln"]
    cash_pln = cfg["podsumowanie"]["wolne_usd"] * usd
    cands = [x["ticker"] for x in sorted([x for x in bs["spolki"] if x.get("bramki_ok") and not x.get("noz")], key=lambda x: -(x.get("wynik_okazji") or 0))
             if x["ticker"] not in book][:N_CAND]
    syms = list(book) + cands
    px = pd.DataFrame({s: h[s]["Close"] for s in syms if s in h.columns.get_level_values(0)}).ffill().dropna(how="all")
    rets = np.log(px).diff().iloc[-252:].dropna(axis=1, thresh=200).fillna(0)
    cov = hrp_core.shrunk_covariance(rets)

    def cluster(t):
        x = S.get(t, {})
        return "semi_AI" if (x.get("semi") or x.get("segment_ai") or t in ("ASM.AS", "000660.KS", "TSM", "WDC")) else (x.get("sektor") or "inne")
    # 1) obecny portfel: kapitał vs ryzyko
    w = pd.Series({t: v / tot for t, v in book.items() if t in cov.index})
    S_ = cov.loc[w.index, w.index].values
    pv = float(w.values @ S_ @ w.values)
    rc = pd.Series(w.values * (S_ @ w.values) / pv, index=w.index)
    cl = pd.Series({t: cluster(t) for t in w.index})
    cap_share = w.groupby(cl).sum() / w.sum()
    risk_share = rc.groupby(cl).sum()
    # 2) HRP free-capital: rdzeń = obecne pozycje (udział w całym portfelu), wolne = gotówka
    core = {t: v / tot for t, v in book.items() if t in rets.columns}
    clusters = {t: cluster(t) for t in rets.columns}
    free_cap = cash_pln / tot
    core_scaled = {t: v * (1 - free_cap) / sum(core.values()) for t, v in core.items()}
    sleeve = hrp_core.hrp_free_capital_weights(rets[[c for c in rets.columns]], core_scaled, clusters, cap=0.40)
    sleeve = sleeve[sleeve > 0]
    alloc = (sleeve / sleeve.sum() * cash_pln).round(0)
    out = {"kandydaci": cands, "udzial_kapitalu": cap_share.round(3).to_dict(), "udzial_ryzyka": risk_share.round(3).to_dict(),
           "zmiennosc_portfela_roczna": round(float(np.sqrt(pv * 252) / w.sum()), 3),
           "top_kontrybucje_ryzyka": rc.sort_values(ascending=False).head(8).round(3).to_dict(),
           "hrp_alokacja_gotowki_pln": alloc.sort_values(ascending=False).to_dict(),
           "hrp_klastry": {t: clusters[t] for t in alloc.index}, "uwaga": "HRP minimalizuje ryzyko, nie maksymalizuje zysku; wynik indykatywny [ZAŁOŻENIE]"}
    (R / "data/hrp_book.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
    print(json.dumps(out, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
