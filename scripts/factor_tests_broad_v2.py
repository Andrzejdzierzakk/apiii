#!/usr/bin/env python3
"""Powtórka testu 22 czynników (+ sektorowo-neutralne) na POSZERZONYM uniwersum EDGAR (data/edgar_universe_v2.json,
268 spółek zamiast 145 — patrz scripts/edgar_universe_v2.py). Pre-rejestracja: data/prereg/2026-12-14-uniwersum_v2_test.json.
Reużywa logiki z factor_tests_broad.py (companyfacts, parse, fund, test_factor, robust, holm) — osobne cache
(broad_v2_*.pkl) i osobny plik wynikowy (data/factor_tests_broad_v2.json), żeby nie nadpisać oryginału."""
import json
import sys
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd
import yfinance as yf

sys.path.insert(0, str(Path(__file__).resolve().parent))
import factor_tests_broad as B  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / "data" / "cache" / date.today().isoformat()


def build_v2():
    f = CACHE / "broad_v2_panel.pkl"
    if f.exists():
        return pd.read_pickle(f)
    uni = json.loads((ROOT / "data" / "edgar_universe_v2.json").read_text())["spolki"]
    ts = [u["ticker"] for u in uni]
    pf = CACHE / "broad_v2_px.pkl"
    if not pf.exists():
        raw = yf.download(ts + ["SMH"], start="2014-06-01", progress=False, auto_adjust=True, threads=True)
        pd.to_pickle({"c": raw["Close"], "v": raw["Volume"]}, pf)
    P = pd.read_pickle(pf)
    c, v = P["c"], P["v"]
    c = c[c.index.date < date.today()]
    v = v.loc[c.index]
    fac = {}
    for u in uni:
        g = B.companyfacts(u["cik"])
        fac[u["ticker"]] = B.parse(g) if g else None
    smh, rets = c["SMH"], c.pct_change()
    dds = smh / smh.rolling(252, min_periods=200).max() - 1
    recs = []
    for i in [i for i in range(300, len(c), 20) if c.index[i] >= B.START]:
        d0 = c.index[i]
        f60 = smh.iloc[i + 60] / smh.iloc[i] - 1 if i + 60 < len(c) else np.nan
        for t in ts:
            if t not in c.columns or fac.get(t) is None:
                continue
            s = c[t].iloc[:i + 1].dropna()
            if len(s) < 260 or s.iloc[-1] < 3:
                continue
            adv = float((c[t].iloc[i - 19:i + 1] * v[t].iloc[i - 19:i + 1]).mean())
            if not adv or adv < 5e6:
                continue
            r = rets[[t, "SMH"]].iloc[i - 139:i + 1].dropna()
            if len(r) < 130:
                continue
            est = r.iloc[:-20]
            b = np.cov(est[t], est["SMH"])[0, 1] / est["SMH"].var()
            res = r[t].iloc[-60:] - b * r["SMH"].iloc[-60:]
            row = {"data": d0, "t": t, "smh_dd": dds.iloc[i], "beta": b, "idio_vol": res.std() * np.sqrt(252),
                   "ret20": s.iloc[-1] / s.iloc[-21] - 1, "mom_12_1": s.iloc[-21] / s.iloc[-252] - 1, "mom_6_1": s.iloc[-21] / s.iloc[-127] - 1,
                   "dd52": s.iloc[-1] / s.iloc[-252:].max() - 1, "dist200": s.iloc[-1] / s.iloc[-200:].mean() - 1, "log_adv": np.log(adv)}
            row.update(B.fund(*fac[t], d0))
            if i + 60 < len(c) and not pd.isna(c[t].iloc[i + 60]):
                row["y60"] = c[t].iloc[i + 60] / s.iloc[-1] - 1 - f60
                row["y60_res"] = row["y60"] + f60 * (1 - b)
            recs.append(row)
    df = pd.DataFrame(recs)
    df.to_pickle(f)
    return df


def main():
    df = build_v2()
    df["data"] = pd.to_datetime(df["data"])
    sic = {s["ticker"]: s["sic"] for s in json.loads((ROOT / "data" / "edgar_universe_v2.json").read_text())["spolki"]}
    df["sic"] = df.t.map(sic)
    df["y60_sek"] = df.y60 - df.groupby(["data", "sic"]).y60.transform("mean")
    dev, hold, sell = df[df["data"] < B.HOLD], df[df["data"] >= B.HOLD], df[(df["data"] < B.HOLD) & (df["smh_dd"] <= -0.15)]
    res = {}
    for f in B.FACTORS:
        if f not in df:
            continue
        res[f] = {"opis": B.FACTORS[f][1], "kierunek_literatura": B.FACTORS[f][0], "pokrycie": round(float(df[f].notna().mean()), 2),
                  "rozwoj_y60": B.test_factor(dev, f, "y60"), "rozwoj_y60_res": B.test_factor(dev, f, "y60_res"),
                  "rozwoj_przecena_y60": B.test_factor(sell, f, "y60"), "holdout_y60": B.test_factor(hold, f, "y60")}
    for f in ("rev_g", "log_adv", "dist200"):
        res[f + "_sektor"] = {"opis": "sektorowo-neutralne " + f, "rozwoj_y60": B.test_factor(dev, f, "y60_sek"),
                              "rozwoj_y60_res": None, "rozwoj_przecena_y60": None, "holdout_y60": B.test_factor(hold, f, "y60_sek")}
    ph = B.holm({f: r["rozwoj_y60"]["p"] for f, r in res.items() if r["rozwoj_y60"]})
    for f, r in res.items():
        r["p_holm"] = ph.get(f)
        d, br, h = r["rozwoj_y60"], r.get("rozwoj_y60_res"), r["holdout_y60"]
        rb = B.robust(dev, f[:-7] if f.endswith("_sektor") else f, "y60_sek" if f.endswith("_sektor") else "y60") if d else {}
        r["robust"] = rb
        rob_ok = bool(rb and (rb.get("bez_top") or {}).get("p", 1) < 0.10 and (rb.get("bez_najlepszego_roku") or {}).get("p", 1) < 0.10)
        sign_ok = d and h and np.sign(d["spread"]) == np.sign(h["spread"]) and (br is None or np.sign(d["spread"]) == np.sign(br["spread"]))
        ok = bool(d and r["p_holm"] is not None and r["p_holm"] < 0.10 and sign_ok and rob_ok)
        r["werdykt"] = ("DZIAŁA (" + ("wyższe lepiej" if d["spread"] > 0 else "niższe lepiej") + ")") if ok else "NIE DZIAŁA / nieistotne"
    out = {"data": date.today().isoformat(), "n_obs": len(df), "n_spolek": int(df["t"].nunique()), "n_dat": int(df["data"].nunique()),
           "zakres": [str(df["data"].min().date()), str(df["data"].max().date())], "czynniki": res}
    (ROOT / "data" / "factor_tests_broad_v2.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
    print(out["n_obs"], out["n_spolek"], out["n_dat"], out["zakres"])
    for f, r in sorted(res.items(), key=lambda kv: kv[1]["p_holm"] if kv[1]["p_holm"] is not None else 9):
        d = r["rozwoj_y60"] or {}
        print(f"{f:16} pokr={r.get('pokrycie','-')} dev={d.get('spread')} p={d.get('p')} holm={r['p_holm']} IC={d.get('IC')} werdykt={r['werdykt']}")


if __name__ == "__main__":
    main()
