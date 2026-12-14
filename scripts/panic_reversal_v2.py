#!/usr/bin/env python3
"""Próba 33: odreagowanie po panice, wejście epizodowe (23 epizody VIX>=25, 2016-2024, zamiast 17 dat z siatki
co 20 sesji), test (a) tylko US [kontrola źródła mocy: więcej epizodów], (b) US+19 globalnych pure-play
[kontrola źródła mocy: szerszy przekrój]. Sygnał = -ret20 (bez bety, by objąć rynki bez wspólnego benchmarku).
Cel = fwd60 (w walucie/kalendarzu lokalnym) minus przekrojowa średnia tego dnia (więc waluta nie ma znaczenia
dla samego zwrotu %, choć nie konwertujemy FX - [ZAŁOŻENIE] pomijalne dla dużych, płynnych blue chipów).
Bootstrap blokami PO EPIZODACH (23 klastry - naturalna jednostka tego testu, nie kwartał).
Pre-rejestracja: data/prereg/2026-12-14-panika_reversal_v2.json. Wynik: data/panic_reversal_v2.json."""
import json
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / "data" / "cache" / "2026-12-14"

vix = pd.read_csv(CACHE / "vixcls.csv", parse_dates=["observation_date"]).set_index("observation_date")["VIXCLS"].dropna()
vix = vix["2016-01-01":"2024-12-31"]
hi = vix[vix >= 25]
gaps = hi.index.to_series().diff().dt.days
episodes = hi.index[(gaps.isna()) | (gaps > 10)]

broad = pd.read_pickle(CACHE / "broad_px.pkl")
c_us, v_us = broad["c"], broad["v"]
glob = pd.read_pickle(CACHE / "global_px.pkl")
glob = {t: df.tz_localize(None) for t, df in glob.items()}  # różne strefy czasowe giełd -> naiwne daty


def panel_for(tickers, price_of):
    """Dla każdego epizodu i tickera: ret20 na dzień epizodu (na własnym kalendarzu tickera), fwd60 od epizodu."""
    rows = []
    for ep in episodes:
        for t in tickers:
            s = price_of(t)
            if s is None or len(s) < 260:
                continue
            idx = s.index[s.index <= ep]
            if len(idx) < 260:
                continue
            i = s.index.get_loc(idx[-1])
            if i < 21 or i + 60 >= len(s):
                continue
            ret20 = s.iloc[i] / s.iloc[i - 20] - 1
            fwd60 = s.iloc[i + 60] / s.iloc[i] - 1
            rows.append({"ep": ep, "t": t, "ret20": ret20, "fwd60": fwd60})
    return pd.DataFrame(rows)


def test_episodic(df, n=4000):
    df = df.copy()
    df["ex"] = df["fwd60"] - df.groupby("ep")["fwd60"].transform("mean")
    rows = []
    for ep, g in df.groupby("ep"):
        if len(g) < 5:
            continue
        lo = g[g.ret20 <= g.ret20.quantile(0.2)]
        rows.append((ep, lo["ex"].mean(), len(g)))
    if len(rows) < 5:
        return {"n_epizodow": len(rows)}
    s = pd.DataFrame(rows, columns=["ep", "sp", "n"])
    rng = np.random.default_rng(1)
    boot = np.array([rng.choice(s["sp"], len(s)).mean() for _ in range(n)])
    p = 2 * min((boot <= 0).mean(), (boot >= 0).mean())
    return {"spread": round(float(s["sp"].mean()), 4), "CI90": [round(float(np.percentile(boot, 5)), 4), round(float(np.percentile(boot, 95)), 4)],
            "p": round(float(max(p, 1 / n)), 4), "n_epizodow": len(s), "sr_n_spolek": round(float(s["n"].mean()), 1)}


us_tickers = [t for t in c_us.columns if t != "SMH"]
res = {
    "a_tylko_US_epizody": test_episodic(panel_for(us_tickers, lambda t: c_us[t].dropna() if t in c_us.columns else None)),
    "b_US_plus_globalne": test_episodic(pd.concat([
        panel_for(us_tickers, lambda t: c_us[t].dropna() if t in c_us.columns else None),
        panel_for(list(glob), lambda t: glob[t]["Close"].dropna() if t in glob else None)])),
    "liczba_epizodow_siatka_oryginalna": 17, "liczba_epizodow_v2": len(episodes),
    "epizody": [str(e.date()) for e in episodes],
}
(ROOT / "data" / "panic_reversal_v2.json").write_text(json.dumps(res, indent=1, ensure_ascii=False, default=str))
print(json.dumps({k: v for k, v in res.items() if k != "epizody"}, indent=1, ensure_ascii=False, default=str))
