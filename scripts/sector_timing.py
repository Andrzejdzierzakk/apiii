#!/usr/bin/env python3
"""Sygnał sektorowy (timing SMH, NIE wybór spółki): momentum produkcji przemysłowej USA w półprzewodnikach
(FRED IPG3344S, miesięczne, SA) jako proxy cyklu zamówień/book-to-bill (WSTS/SEMI niedostępne za darmo z hostów
dozwolonych w tym środowisku — patrz raport). Pre-rejestracja: data/prereg/2026-12-14-ip_semi_timing.json.

Metoda: zmiana 3-miesięczna IP (mom3 = IP_t/IP_t-3 - 1), opóźniona 45 dni (publikacja G.17 ma lag ~15-45 dni;
ALFRED, czyli dane punkt-w-czasie bez rewizji, jest zablokowany w tej sieci -> używamy szeregu PO rewizjach,
co jest optymistycznym ZAŁOŻENIEM i ryzykiem look-ahead, jawnie opisanym w raporcie).
Cel: zwrot SMH do przodu 1 i 3 miesiące. Szereg czasowy (nie przekrój) -> bootstrap blokami kwartalnymi,
dev 2001-01 (start SMH) do 2024-12, holdout 2025+. To TIMING sektora, nie ranking spółek.
Wynik: data/sector_timing.json."""
import json
from pathlib import Path

import numpy as np
import pandas as pd
import requests

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / "data" / "cache" / "2026-12-14"
f = CACHE / "fred_ipg3344s.csv"
if not f.exists():
    f.write_text(requests.get("https://fred.stlouisfed.org/graph/fredgraph.csv?id=IPG3344S", timeout=30).text)
ip = pd.read_csv(f, parse_dates=["observation_date"]).set_index("observation_date")["IPG3344S"]
ip.index = ip.index + pd.Timedelta(days=45)  # opóźnienie publikacji (konserwatywnie)
mom3 = (ip / ip.shift(3) - 1).dropna()

px = pd.read_pickle(sorted(CACHE.glob("broad_px.pkl"))[0] if (CACHE / "broad_px.pkl").exists() else next(ROOT.glob("data/cache/*/broad_px.pkl")))
smh = px["c"]["SMH"].dropna()
mo = smh.resample("ME").last()
fwd1, fwd3 = mo.shift(-1) / mo - 1, mo.shift(-3) / mo - 1
sig = mom3.reindex(mo.index, method="ffill")
d = pd.DataFrame({"sig": sig, "fwd1": fwd1, "fwd3": fwd3}).dropna()
dev, hold = d[d.index < "2025-01-01"], d[d.index >= "2025-01-01"]


def ts_test(d, y, q_lo=None, q_hi=None, n=4000):
    """Bootstrap blokami kwartalnymi, poprawnie: za każdym razem losujemy kwartały z powtórzeniami z d,
    liczymy spread hi-lo NA RESAMPLE (progi tercyli ustalone z pełnej próby dev, żeby nie przeuczać się na resample)."""
    q_lo = d.sig.quantile(1 / 3) if q_lo is None else q_lo
    q_hi = d.sig.quantile(2 / 3) if q_hi is None else q_hi
    hi, lo = d[d.sig >= q_hi], d[d.sig <= q_lo]
    sp = hi[y].mean() - lo[y].mean()
    ic = d["sig"].corr(d[y], method="spearman")
    qtrs = sorted(d.index.to_period("Q").unique())
    rng = np.random.default_rng(1)
    boot = []
    for _ in range(n):
        pick = rng.choice(qtrs, len(qtrs))
        rs = pd.concat([d[d.index.to_period("Q") == per] for per in pick])
        h, l_ = rs[rs.sig >= q_hi], rs[rs.sig <= q_lo]
        boot.append(h[y].mean() - l_[y].mean() if len(h) and len(l_) else np.nan)
    boot = np.array([b for b in boot if not np.isnan(b)])
    p = 2 * min((boot <= 0).mean(), (boot >= 0).mean()) if len(boot) else np.nan
    return {"spread_tercyl": round(float(sp), 4), "IC": round(float(ic), 3), "n": len(d),
            "p_block": round(float(max(p, 1 / n)), 4) if not np.isnan(p) else None,
            "CI90": [round(float(np.percentile(boot, 5)), 4), round(float(np.percentile(boot, 95)), 4)] if len(boot) else None,
            "sr_wysoki": round(float(hi[y].mean()), 4), "sr_niski": round(float(lo[y].mean()), 4)}


qlo, qhi = dev.sig.quantile(1 / 3), dev.sig.quantile(2 / 3)  # progi z dev, też stosowane do holdoutu (bez przeuczania)
res = {"dev_fwd1": ts_test(dev, "fwd1", qlo, qhi), "dev_fwd3": ts_test(dev, "fwd3", qlo, qhi),
       "holdout_fwd1": ts_test(hold, "fwd1", qlo, qhi) if len(hold) > 6 else {"n": len(hold), "uwaga": "za mało miesięcy"},
       "holdout_fwd3": ts_test(hold, "fwd3", qlo, qhi) if len(hold) > 6 else {"n": len(hold), "uwaga": "za mało miesięcy"},
       "uwaga_metodologiczna": "IPG3344S z FRED to szereg PO rewizjach (ALFRED/vintage zablokowany w tej sieci) -> optymistyczne [ZAŁOŻENIE], realny look-ahead nieznanej wielkości."}
(ROOT / "data" / "sector_timing.json").write_text(json.dumps(res, indent=1, ensure_ascii=False))
print(json.dumps(res, indent=1, ensure_ascii=False))
