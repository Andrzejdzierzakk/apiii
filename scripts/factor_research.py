#!/usr/bin/env python3
"""Badanie czynników odbicia po przecenach semi + walk-forward (bez look-ahead).

Panel: co 20 sesji od 2003, gdy SMH <= -15% od szczytu 52t (reżim przeceny); cel: nadwyżka nad SMH w 60 i 20 sesjach.
Czynniki (punkt-w-czasie): ceny (ret5, ret20, mom_6_1, mom_12_1, dd52, beta, vol60, idio_vol, resid20, dist200)
oraz SEC XBRL kwartalnie (sue, rev_g = przychód r/r, rev_acc = przyspieszenie, gm_chg = zmiana marży brutto r/r).
Walk-forward: dla każdej daty testu trenujemy tylko na datach, których okno 60 s zamknęło się przed datą testu;
wybór czynników: średnie IC > 0 po nadaniu znaku i t > 1,5 (t skorygowane o nakładanie okien, /sqrt(3)).
Wynik: data/factor_research.json. Uwaga: uniwersum dzisiejsze → błąd przeżycia.
"""
import json
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

import backtest_model as bm

ROOT = Path(__file__).resolve().parent.parent
CACHE = bm.CACHE
REV = bm.REV + ["Revenue"]
PRICE_F = ["ret5", "ret20", "mom_6_1", "mom_12_1", "dd52", "beta", "vol60", "idio_vol", "resid20", "dist200"]
FUND_F = ["sue", "rev_g", "rev_acc", "gm_chg"]
FEATS = PRICE_F + FUND_F


def quarterly(t, cikmap):
    cik = cikmap.get(t)
    if not cik:
        return None
    f = CACHE / f"sec_https___data_sec_gov_api_xbrl_companyfacts_CIK{int(cik):010d}_json"
    if not f.exists():
        bm.facts(t, cikmap)
    if not f.exists():
        return None
    g = json.loads(f.read_text())["facts"]
    rows = []
    for tax in ("us-gaap", "ifrs-full"):
        for k, v in g.get(tax, {}).items():
            kk = "REV" if k in REV else "GP" if k == "GrossProfit" else "EPS" if k == "EarningsPerShareDiluted" else None
            if not kk:
                continue
            for xs in v.get("units", {}).values():
                for x in xs:
                    if x.get("start") and x.get("filed"):
                        dur = (pd.Timestamp(x["end"]) - pd.Timestamp(x["start"])).days
                        if 80 <= dur <= 100:
                            rows.append((kk, pd.Timestamp(x["end"]), pd.Timestamp(x["filed"]), x["val"]))
    return pd.DataFrame(rows, columns=["k", "end", "filed", "val"]) if rows else None


def fund_feats(q, when):
    out = {k: np.nan for k in FUND_F}
    if q is None:
        return out
    d = q[q["filed"] < when]

    def ser(k):
        s = d[d["k"] == k].sort_values("filed").drop_duplicates("end", keep="last").set_index("end")["val"].sort_index()
        return s
    rev, gp, eps = ser("REV"), ser("GP"), ser("EPS")

    def yoy(s, i):  # wartość kwartału i vs ten sam kwartał rok wcześniej (koniec okresu 350–380 dni wcześniej)
        e = s.index[i]
        prev = s[(s.index >= e - pd.Timedelta(days=380)) & (s.index <= e - pd.Timedelta(days=350))]
        return (s.iloc[i], prev.iloc[-1]) if len(prev) else (None, None)
    if len(rev) >= 5 and (when - rev.index[-1]).days < 200:
        a, b = yoy(rev, -1)
        if b:
            out["rev_g"] = a / b - 1
            a2, b2 = yoy(rev, -2)
            if b2:
                out["rev_acc"] = out["rev_g"] - (a2 / b2 - 1)
        if len(gp) >= 5 and gp.index[-1] == rev.index[-1]:
            g1, g0 = yoy(gp, -1)
            if g0 and b:
                out["gm_chg"] = g1 / a - g0 / b
    if len(eps) >= 10 and (when - eps.index[-1]).days < 200:
        diffs = []
        for i in range(-8, 0):
            a, b = yoy(eps, i)
            if b is not None:
                diffs.append(a - b)
        if len(diffs) >= 5 and np.std(diffs[:-1]) > 0:
            out["sue"] = diffs[-1] / np.std(diffs[:-1], ddof=1)
    return out


def panel():
    ts = bm.universe()
    px = bm.prices(ts)
    cikmap = json.loads((CACHE / "sec_tickers.json").read_text())
    qs = {t: quarterly(t, cikmap) for t in ts}
    smh = px["SMH"]
    rets = px.pct_change()
    dd_smh = smh / smh.rolling(252, min_periods=200).max() - 1
    idx = [i for i in range(400, len(px) - 1, 20) if dd_smh.iloc[i] <= -0.15 and px.index[i].year >= 2003]
    recs = []
    for i in idx:
        d0 = px.index[i]
        for t in ts:
            s = px[t].iloc[:i + 1].dropna()
            if len(s) < 260:
                continue
            r = rets[[t, "SMH"]].iloc[i - 139:i + 1].dropna()
            if len(r) < 130:
                continue
            est, last = r.iloc[:-20], r.iloc[-20:]
            b = np.cov(est[t], est["SMH"])[0, 1] / est["SMH"].var()
            res = r[t].iloc[-60:] - b * r["SMH"].iloc[-60:]
            row = {"data": d0, "t": t, "ret5": s.iloc[-1] / s.iloc[-6] - 1, "ret20": s.iloc[-1] / s.iloc[-21] - 1,
                   "mom_6_1": s.iloc[-21] / s.iloc[-127] - 1, "mom_12_1": s.iloc[-21] / s.iloc[-252] - 1,
                   "dd52": s.iloc[-1] / s.iloc[-252:].max() - 1, "beta": b, "vol60": r[t].iloc[-60:].std() * np.sqrt(252),
                   "idio_vol": res.std() * np.sqrt(252), "resid20": (1 + last[t]).prod() - (1 + b * last["SMH"]).prod(),
                   "dist200": s.iloc[-1] / s.iloc[-200:].mean() - 1, "smh_dd": dd_smh.iloc[i]}
            row.update(fund_feats(qs[t], d0))
            for h in (20, 60):
                if i + h < len(px) and not pd.isna(px[t].iloc[i + h]):
                    row[f"y{h}"] = (px[t].iloc[i + h] / s.iloc[-1] - 1) - (smh.iloc[i + h] / smh.iloc[i] - 1)
            recs.append(row)
    return pd.DataFrame(recs)


def ic_series(df, f, y="y60"):
    out = {}
    for d, g in df.groupby("data"):
        g = g.dropna(subset=[f, y])
        if len(g) >= 10:
            out[d] = spearmanr(g[f], g[y]).correlation
    return pd.Series(out, dtype=float)


def tstat(s, overlap=3):
    s = s.dropna()
    return float(s.mean() / (s.std(ddof=1) / np.sqrt(len(s))) / np.sqrt(overlap)) if len(s) > 3 else np.nan


def composite(g, signs):
    z = pd.DataFrame({f: sgn * g[f].rank(pct=True) for f, sgn in signs.items()})
    return z.mean(axis=1, skipna=True)


def evaluate(df, scorer, y="y60", k=5):
    rows = []
    for d, g in df.groupby("data"):
        g = g.dropna(subset=[y])
        if len(g) < 15:
            continue
        sc = scorer(d, g)
        if sc is None or sc.notna().sum() < 10:
            continue
        g = g.assign(sc=sc).dropna(subset=["sc"])
        top = g.nlargest(k, "sc")[y].mean()
        rows.append({"data": d, "ic": spearmanr(g["sc"], g[y]).correlation, "topk": top, "med": g[y].mean(),  # średnia (14.12: mediana zawyżała spread przez skośność)

                     "botk": g.nsmallest(k, "sc")[y].mean()})
    r = pd.DataFrame(rows)
    if r.empty:
        return None
    sp = r["topk"] - r["med"]
    return {"n_dat": len(r), "IC_srednie": round(r["ic"].mean(), 3), "IC_t": round(tstat(r["ic"]), 2),
            f"top{k}_minus_srednia": round(sp.mean(), 4), "spread_t": round(tstat(sp), 2),
            f"top{k}_minus_bottom{k}": round((r["topk"] - r["botk"]).mean(), 4),
            "trafnosc_top_gt_srednia": round((sp > 0).mean(), 3)}


def main():
    f = CACHE / "factor_panel.pkl"
    df = panel() if not f.exists() else pd.read_pickle(f)
    df.to_pickle(f)
    df["data"] = pd.to_datetime(df["data"])
    out = {"data": date.today().isoformat(), "n_obs": len(df), "n_dat": int(df["data"].nunique()),
           "zakres": [str(df["data"].min().date()), str(df["data"].max().date())]}
    # 1. jednoczynnikowo
    uni = {}
    for ff in FEATS:
        for y in ("y60", "y20"):
            s = ic_series(df, ff, y)
            uni.setdefault(ff, {})[y] = {"IC": round(s.mean(), 3), "t": round(tstat(s, 3 if y == "y60" else 1), 2),
                                         "dodatnie": round((s > 0).mean(), 2), "n": len(s)}
    out["jednoczynnikowo"] = uni
    # 2. warunkowo: głęboka (SMH <= -30%) vs umiarkowana przecena
    cond = {}
    for name, m in (("gleboka_<=-30%", df["smh_dd"] <= -0.30), ("umiarkowana_-15..-30%", df["smh_dd"] > -0.30)):
        cond[name] = {ff: round(ic_series(df[m], ff).mean(), 3) for ff in FEATS}
    out["warunkowo_IC_y60"] = cond
    # 3. walk-forward
    dates = sorted(df["data"].unique())

    def wf_scorer(d, g):
        train = df[df["data"] <= pd.Timestamp(d) - pd.Timedelta(days=95)]  # 60 sesji ≈ 87 dni kalendarzowych + zapas
        if train["data"].nunique() < 12:
            return None
        signs = {}
        for ff in FEATS:
            s = ic_series(train, ff)
            if len(s) >= 8 and abs(tstat(s)) > 1.5:
                signs[ff] = np.sign(s.mean())
        wf_scorer.log.append({"data": str(pd.Timestamp(d).date()), "czynniki": {k: int(v) for k, v in signs.items()}})
        return composite(g, signs) if signs else None
    wf_scorer.log = []
    old = lambda d, g: -g["resid20"].rank(pct=True) * 0 + (-g["dd52"]).rank(pct=True) - g["resid20"].rank(pct=True)  # noqa: E731
    prior = {"sue": 1, "mom_12_1": 1, "beta": 1}
    out["walk_forward"] = {"model_WF": evaluate(df, wf_scorer), "stary_model_dyslokacja_residual": evaluate(df, old),
                           "priorytet_literatura_sue_mom_beta": evaluate(df, lambda d, g: composite(g, prior)),
                           "wybory_czynnikow_ostatnie": wf_scorer.log[-3:]}
    (ROOT / "data" / "factor_research.json").write_text(json.dumps(out, indent=1, ensure_ascii=False, default=str))
    print(out["n_obs"], out["n_dat"], out["zakres"])
    for ff, v in uni.items():
        print(f"{ff:9}", v["y60"], v["y20"])
    for k, v in cond.items():
        print(k, v)
    for k, v in out["walk_forward"].items():
        print(k, v)


if __name__ == "__main__" and len(__import__("sys").argv) == 1:
    main()


def deep_regime():
    """Reżim głębokiej przeceny (SMH <= -30%): IC z t, epizody, walk-forward tylko na datach głębokich."""
    df = pd.read_pickle(CACHE / "factor_panel.pkl")
    df["data"] = pd.to_datetime(df["data"])
    deep = df[df["smh_dd"] <= -0.30]
    dts = sorted(deep["data"].unique())
    ep, last = [], None
    for d in dts:  # epizod = ciąg dat bez przerwy > 120 dni
        if last is None or (d - last).days > 120:
            ep.append([d])
        else:
            ep[-1].append(d)
        last = d
    res = {"n_dat": len(dts), "epizody": [f"{e[0].date()}..{e[-1].date()} ({len(e)})" for e in ep], "IC": {}}
    for ff in FEATS:
        s = ic_series(deep, ff)
        # t na poziomie epizodów (średnie IC epizodu) — konserwatywnie
        epi = [s[[d for d in e if d in s.index]].mean() for e in ep if any(d in s.index for d in e)]
        res["IC"][ff] = {"IC": round(s.mean(), 3), "t_daty": round(tstat(s), 2), "dodatnie": round((s > 0).mean(), 2),
                         "IC_epizody": [round(x, 3) for x in epi]}
    # walk-forward: trening wyłącznie na wcześniejszych epizodach głębokich (cały epizod testowy niewidoczny)
    rows = []
    for k in range(2, len(ep)):
        train = deep[deep["data"].isin([d for e in ep[:k] for d in e])]
        signs = {}
        for ff in FEATS:
            s = ic_series(train, ff)
            if len(s) >= 5 and abs(s.mean()) > 0.05 and (np.sign(s) == np.sign(s.mean())).mean() >= 0.6:
                signs[ff] = np.sign(s.mean())
        test = deep[deep["data"].isin(ep[k])]
        r = evaluate(test, lambda d, g: composite(g, signs) if signs else None)
        base = evaluate(test, lambda d, g: (-g["dd52"]).rank(pct=True) - g["resid20"].rank(pct=True))
        rows.append({"epizod_test": res["epizody"][k], "czynniki_z_treningu": {a: int(b) for a, b in signs.items()}, "nowy": r, "stary": base})
    res["walk_forward_epizody"] = rows
    o = json.loads((ROOT / "data" / "factor_research.json").read_text())
    o["rezim_gleboki"] = res
    (ROOT / "data" / "factor_research.json").write_text(json.dumps(o, indent=1, ensure_ascii=False, default=str))
    print(res["n_dat"], res["epizody"])
    for ff, v in res["IC"].items():
        print(f"{ff:9}", v)
    for r in rows:
        print(r["epizod_test"], r["czynniki_z_treningu"], "\n   NOWY", r["nowy"], "\n   STARY", r["stary"])


if __name__ == "__main__" and len(__import__("sys").argv) > 1 and __import__("sys").argv[1] == "--deep":
    deep_regime()


# emitenci zagraniczni bez kwartalnego XBRL: przychód r/r z innych źródeł
REV_OVERRIDE = {"TSM": (0.61, "[CYTOWANE: TSMC X+XI 2026 +59,7%/+63,5% r/r, pr.tsmc.com]"),
                "CAMT": (0.27, "[ZAŁOŻENIE: Q3 2026 161,3 mln USD vs Q3 2025 ≈ (H2 2025 z 20-F)/2 = 127 mln]")}


def score_today():
    """Model 'reżim głęboki' (wnioski z deep_regime): rank(vol60) + rank(beta) + rank(-dd52); remis: rev_g/sue."""
    ts = bm.universe()
    px = bm.prices(ts)
    cikmap = json.loads((CACHE / "sec_tickers.json").read_text())
    rets = px.pct_change()
    smh = px["SMH"].dropna()
    i = len(px) - 1
    rows = []
    for t in ts:
        s = px[t].iloc[:i + 1].dropna()
        r = rets[[t, "SMH"]].iloc[i - 139:i + 1].dropna()
        if len(s) < 260 or len(r) < 130:
            continue
        est = r.iloc[:-20]
        b = np.cov(est[t], est["SMH"])[0, 1] / est["SMH"].var()
        res_ = r[t].iloc[-60:] - b * r["SMH"].iloc[-60:]
        row = {"t": t, "vol60": r[t].iloc[-60:].std() * np.sqrt(252), "beta": b, "dd52": s.iloc[-1] / s.iloc[-252:].max() - 1,
               "mom_12_1": s.iloc[-21] / s.iloc[-252] - 1, "idio_vol": res_.std() * np.sqrt(252)}
        row.update(fund_feats(quarterly(t, cikmap), px.index[i]))
        if t in REV_OVERRIDE and pd.isna(row.get("rev_g")):
            row["rev_g"] = REV_OVERRIDE[t][0]
        rows.append(row)
    d = pd.DataFrame(rows).set_index("t")
    d["model_gleboki"] = (d["vol60"].rank(pct=True) + d["beta"].rank(pct=True) + (-d["dd52"]).rank(pct=True)) / 3
    d["fund_tiebreak"] = d[["rev_g", "sue"]].rank(pct=True).mean(axis=1)
    d["v2"] = score_v2(d, deep=True)
    d = d.sort_values("v2", ascending=False)
    smh_dd = float(smh.iloc[-1] / smh.iloc[-252:].max() - 1)
    o = json.loads((ROOT / "data" / "factor_research.json").read_text())
    o["dzis"] = {"sesja": str(px.index[i].date()), "smh_dd": round(smh_dd, 4), "rezim": "gleboki" if smh_dd <= -0.30 else "umiarkowany",
                 "ranking": json.loads(d.round(4).reset_index().to_json(orient="records"))}
    (ROOT / "data" / "factor_research.json").write_text(json.dumps(o, indent=1, ensure_ascii=False, default=str))
    print(o["dzis"]["sesja"], smh_dd)
    print(d[["v2", "rev_g", "idio_vol", "dd52", "beta", "sue"]].round(3).head(15).to_string())
    fin = ["TSM", "AMAT", "CAMT", "CLS", "KLAC", "VRT"]
    d["poz"] = range(1, len(d) + 1)
    print(d.loc[[f for f in fin if f in d.index], ["poz", "v2", "model_gleboki", "idio_vol", "dd52", "rev_g", "sue"]].round(3).to_string(), "z", len(d))



def robustness(nboot=2000, seed=7):
    """Testy audytora: (1) cel rezydualny r - beta*r_SMH, (2) bootstrap blokowy po epizodach + leave-one-episode-out,
    (3) podział: SMH w 60 s rośnie vs spada. Reżim głęboki SMH <= -30% oraz cały panel (SMH <= -15%)."""
    df = pd.read_pickle(CACHE / "factor_panel.pkl")
    df["data"] = pd.to_datetime(df["data"])
    px = bm.prices(bm.universe())
    smh = px["SMH"]
    fwd = {d: smh.iloc[px.index.get_loc(d) + 60] / smh.loc[d] - 1 for d in df["data"].unique() if px.index.get_loc(d) + 60 < len(px)}
    df["smh60"] = df["data"].map(fwd)
    df["y60_res"] = df["y60"] + df["smh60"] - df["beta"] * df["smh60"]  # = r - beta * r_SMH
    df["vol_res"] = df["idio_vol"]
    rng = np.random.default_rng(seed)
    out = {}
    for name, sub in (("gleboki", df[df["smh_dd"] <= -0.30]), ("caly_panel", df)):
        dts = sorted(sub["data"].unique())
        ep, last = [], None
        for d in dts:
            if last is None or (d - last).days > 120:
                ep.append([])
            ep[-1].append(d)
            last = d
        res = {"n_epizodow": len(ep)}
        for ff in ("vol60", "idio_vol", "beta", "dd52", "rev_g", "sue", "mom_12_1"):
            r = {}
            for y in ("y60", "y60_res"):
                s = ic_series(sub, ff, y)
                epi = np.array([s[[d for d in e if d in s.index]].mean() for e in ep if any(d in s.index for d in e)])
                if len(epi) < 2:
                    r[y] = {"IC": round(float(s.mean()), 3) if len(s) else None, "uwaga": "≤1 epizod"}
                    continue
                boot = [rng.choice(epi, len(epi), replace=True).mean() for _ in range(nboot)]
                loo = [round(float(np.delete(epi, k).mean()), 3) for k in range(len(epi))]
                r[y] = {"IC_epizody_sr": round(float(epi.mean()), 3), "CI90": [round(float(np.percentile(boot, 5)), 3), round(float(np.percentile(boot, 95)), 3)],
                        "LOO_min_max": [min(loo), max(loo)], "n_ep": len(epi)}
            for lab, m in (("SMH60_wzrost", sub["smh60"] > 0), ("SMH60_spadek", sub["smh60"] <= 0)):
                s = ic_series(sub[m], ff, "y60_res")
                r[lab] = {"IC_res": round(float(s.mean()), 3) if len(s) else None, "n_dat": len(s)}
            res[ff] = r
        out[name] = res
    o = json.loads((ROOT / "data" / "factor_research.json").read_text())
    o["odpornosc"] = out
    (ROOT / "data" / "factor_research.json").write_text(json.dumps(o, indent=1, ensure_ascii=False, default=str))
    for name, res in out.items():
        print("==", name, "epizodów", res["n_epizodow"])
        for ff, r in res.items():
            if ff != "n_epizodow":
                print(f"{ff:9}", json.dumps(r, ensure_ascii=False))


if __name__ == "__main__" and len(__import__("sys").argv) > 1 and __import__("sys").argv[1] == "--robust":
    robustness()


V2_W = {"rev_g": 0.5, "idio_vol": 0.25, "dd52": -0.25}  # wagi a priori z testów odporności, z ściąganiem (audyt)


def score_v2(g, deep=True):
    w = V2_W if deep else {"rev_g": 1.0}
    parts = [abs(v) * (np.sign(v) * g[k]).rank(pct=True) for k, v in w.items()]
    s = sum(p.fillna(0.5 * abs(w[k])) for p, k in zip(parts, w))  # brak danych → neutralnie
    return s.where(g["rev_g"].isna() | (g["rev_g"] > 0), s - 1)   # filtr: rev_g <= 0 na koniec rankingu


def validate_v2(nboot=2000, seed=11):
    df = pd.read_pickle(CACHE / "factor_panel.pkl")
    df["data"] = pd.to_datetime(df["data"])
    px = bm.prices(bm.universe())
    smh = px["SMH"]
    fwd = {d: smh.iloc[px.index.get_loc(d) + 60] / smh.loc[d] - 1 for d in df["data"].unique() if px.index.get_loc(d) + 60 < len(px)}
    df["y60_res"] = df["y60"] + df["data"].map(fwd) * (1 - df["beta"])
    df = df[df.groupby("data")["rev_g"].transform(lambda s: s.notna().sum()) >= 10]  # daty z pokryciem fundamentów
    old = lambda g: (-g["dd52"]).rank(pct=True) - g["resid20"].rank(pct=True)  # noqa: E731
    rng = np.random.default_rng(seed)
    out = {"n_dat": int(df["data"].nunique()), "zakres": [str(df["data"].min().date()), str(df["data"].max().date())]}
    for y in ("y60", "y60_res"):
        per = []
        for d, g in df.groupby("data"):
            g = g.dropna(subset=[y])
            if len(g) < 15:
                continue
            deep = g["smh_dd"].iloc[0] <= -0.30
            for name, sc in (("v2", score_v2(g, deep)), ("stary", old(g))):
                gg = g.assign(sc=sc)
                per.append({"data": d, "m": name, "ic": spearmanr(gg["sc"], gg[y]).correlation,
                            "top5": gg.nlargest(5, "sc")[y].mean() - gg[y].mean()})
        p = pd.DataFrame(per)
        dts = sorted(p["data"].unique())
        ep, last = {}, None
        k = -1
        for d in dts:
            if last is None or (d - last).days > 120:
                k += 1
            ep[d] = k
            last = d
        p["ep"] = p["data"].map(ep)
        res = {}
        for m, g in p.groupby("m"):
            e = g.groupby("ep")[["ic", "top5"]].mean()
            boot = [e.iloc[rng.integers(0, len(e), len(e))].mean() for _ in range(nboot)]
            b = pd.DataFrame(boot)
            res[m] = {"IC": round(e["ic"].mean(), 3), "IC_CI90": [round(b["ic"].quantile(.05), 3), round(b["ic"].quantile(.95), 3)],
                      "top5_minus_srednia": round(e["top5"].mean(), 4), "top5_CI90": [round(b["top5"].quantile(.05), 4), round(b["top5"].quantile(.95), 4)],
                      "epizody_top5_dodatnie": f"{int((e['top5'] > 0).sum())}/{len(e)}"}
        out[y] = res
    o = json.loads((ROOT / "data" / "factor_research.json").read_text())
    o["model_v2"] = {"wagi_gleboki": V2_W, "wagi_umiarkowany": {"rev_g": 1.0}, "filtr": "rev_g > 0", "walidacja": out,
                     "uwaga": "wagi dobrane po obejrzeniu danych (in-sample) — walidacja epizodami to kontrola stabilności, nie dowód OOS"}
    (ROOT / "data" / "factor_research.json").write_text(json.dumps(o, indent=1, ensure_ascii=False, default=str))
    print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__" and len(__import__("sys").argv) > 1 and __import__("sys").argv[1] == "--v2":
    validate_v2()

if __name__ == "__main__" and len(__import__("sys").argv) > 1 and __import__("sys").argv[1] == "--today":
    score_today()
