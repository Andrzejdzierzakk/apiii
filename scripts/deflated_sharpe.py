#!/usr/bin/env python3
"""Deflated Sharpe Ratio (Bailey & López de Prado 2014) dla naszych prób, liczone własnoręcznie z wzoru
(pakiet PyPI `deflated-sharpe` ma niepotwierdzoną jakość wg researchu — patrz raport; tu własna, sprawdzalna implementacja).
DSR odpowiada na pytanie: czy obserwowany Sharpe NAJLEPSZEGO czynnika jest lepszy, niż oczekiwalibyśmy
przypadkiem, próbując N czynników, z których każdy miał szum o wariancji V (wariancja Sharpe'ów między próbami)?

Wzór:
  SR0 = sqrt(V) * [(1-gamma)*Φ^-1(1-1/N) + gamma*Φ^-1(1-1/(N*e))]      (oczekiwane MAX z N szumów, gamma=Euler-Mascheroni)
  sigma_SR = sqrt((1 - skew*SR + (kurt-1)/4*SR^2) / (T-1))             (błąd std Sharpe z korektą na skośność/kurtozę)
  DSR = Φ((SR - SR0) / sigma_SR)

Liczymy SR dla 27 jednorodnych prób (panel y60, dev 2016-2024, co 20 sesji): 22 z testu szerokiego + rev_g_plynne +
3 sektorowo-neutralne + 5 z literatury. SR_i = średnia / odchylenie std kwartalnych spreadów czynnika i (ten sam
sposób co bootstrap w test_factor). insider_klaster (zdarzeniowy) i ip_semi_timing (miesięczny, inna częstotliwość)
są WYŁĄCZONE z tej listy ze względów strukturalnych, ale liczą się do N (konserwatywnie zawyża to DSR progu).
Wynik: data/deflated_sharpe.json."""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import norm, skew, kurtosis

sys.path.insert(0, str(Path(__file__).resolve().parent))
import factor_tests_broad as B  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
GAMMA = 0.5772156649


def quarterly_spread(df, f, y):
    rows = []
    for d, g in df.dropna(subset=[y, f]).groupby("data"):
        if len(g) < 25:
            continue
        if f in ("H1", "H2", "H3", "H4", "stres_ok"):
            p, n = g[g[f] == 1][y], g[g[f] == 0][y]
            if len(p) < 5 or len(n) < 5:
                continue
            sp = p.mean() - n.mean()
        else:
            sp = g[g[f] >= g[f].quantile(0.8)][y].mean() - g[y].mean()
        rows.append((d, sp))
    if len(rows) < 12:
        return None
    s = pd.Series(dict(rows))
    return s.groupby(s.index.to_period("Q")).mean()


def sharpe_series(q):
    return float(q.mean() / q.std(ddof=1)), len(q), float(skew(q)), float(kurtosis(q))  # kurtosis: excess


def dsr(sr, t_obs, sk, kt, n_trials, var_sr):
    sr0 = np.sqrt(var_sr) * ((1 - GAMMA) * norm.ppf(1 - 1 / n_trials) + GAMMA * norm.ppf(1 - 1 / (n_trials * np.e)))
    sig = np.sqrt(max((1 - sk * sr + (kt - 1) / 4 * sr ** 2) / (t_obs - 1), 1e-12))
    return float(norm.cdf((sr - sr0) / sig)), float(sr0)


def main():
    sic = {s["ticker"]: s["sic"] for s in json.loads((ROOT / "data" / "edgar_universe.json").read_text())["spolki"]}
    df = B.build().copy()
    df["sic"] = df.t.map(sic)
    for y in ("y60",):
        df[y + "_sek"] = df[y] - df.groupby(["data", "sic"])[y].transform("mean")
    dev = df[df.data < B.HOLD]

    broad_factors = list(B.FACTORS)  # 22
    srs = {}
    for f in broad_factors:
        q = quarterly_spread(dev, f, "y60")
        if q is not None:
            srs[f] = sharpe_series(q)
    for f in ("rev_g", "log_adv", "dist200"):  # sektorowo neutralne
        q = quarterly_spread(dev, f, "y60_sek")
        if q is not None:
            srs[f + "_sektor"] = sharpe_series(q)
    # rev_g w płynnych (z osobnego skryptu, przybliżenie: liczymy tu identycznie na podzbiorze)
    liqmask = dev.groupby("data")["log_adv"].transform(lambda s: s.rank(pct=True)) >= 0.6
    q = quarterly_spread(dev[liqmask], "rev_g", "y60")
    if q is not None:
        srs["rev_g_plynne"] = sharpe_series(q)
    lit = json.loads((ROOT / "data" / "literature_factors.json").read_text())
    for f in ("ey", "bm", "op_prof", "panika_reversal"):
        d = lit[f]["rozwoj"]
        if d and d.get("n_dat"):
            # przybliżenie SR z dostępnych pól (spread, CI90 -> odchylenie std z przedziału ufności 90%, z=1.645)
            sd = (d["CI90"][1] - d["CI90"][0]) / (2 * 1.645) * np.sqrt(d["n_dat"])
            if sd > 0:
                srs[f] = (float(d["spread"] / (sd / np.sqrt(d["n_dat"]))), d["n_dat"], 0.0, 0.0)

    n_trials = 32  # licznik Holma na dziś (22 + rev_g_plynne + 3 sektorowe + 5 literatury + insider_klaster + ip_semi_timing)
    var_sr = float(np.var([v[0] for v in srs.values()], ddof=1))
    out = {"n_trials_holm": n_trials, "n_prob_w_dsr": len(srs), "wariancja_SR_miedzy_probami": round(var_sr, 4), "wyniki": {}}
    for f, (sr, t_obs, sk, kt) in sorted(srs.items(), key=lambda kv: -kv[1][0]):
        p_dsr, sr0 = dsr(sr, t_obs, sk, kt, n_trials, var_sr)
        out["wyniki"][f] = {"SR_obserwowany": round(sr, 3), "SR0_oczekiwany_przypadkiem": round(sr0, 3),
                            "DSR_percentyl": round(p_dsr, 4), "n_dat": t_obs}
    (ROOT / "data" / "deflated_sharpe.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
    print("n_trials", n_trials, "var_SR", round(var_sr, 4))
    for f, v in sorted(out["wyniki"].items(), key=lambda kv: -kv[1]["SR_obserwowany"])[:8]:
        print(f, v)


if __name__ == "__main__":
    main()
