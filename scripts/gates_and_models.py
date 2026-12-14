#!/usr/bin/env python3
"""Test bramek H1–H4 (punkt-w-czasie, SEC XBRL 10-K) + porównanie z góry zarejestrowanych wariantów modelu, 2016–2026.

Bramki (matryca): H1 marża brutto 5 l > 40% i ostatni rok > 40%; H2 ROIC 5 l > 15%; H3 dług netto/EBITDA < 1,5;
H4 Altman Z > 2,99 (Z″ > 2,60 dla firm lekkich aktywami: PP&E/aktywa < 15%). Beneish pominięty (brak pełnych danych).
MVE do Altmana = EntityPublicFloat z 10-K (bez problemu splitów) [ZAŁOŻENIE: przybliżenie kapitalizacji].
Brak danych: raportujemy osobno ('?') i w wariancie 'brak = NIE' (reguła z CLAUDE.md).

Anty-przeuczenie:
- PRE-REJESTRACJA (przed uruchomieniem): M0 losowy/równe wagi (punkt odniesienia = średnia uniwersum), M1 rev_g, M2 v2 (wagi z
  poprzedniego raportu, bez zmian), M3 M1 tylko wśród przechodzących bramki, M4 M2 tylko wśród przechodzących bramki.
- Rozwój: 2016-01..2024-12. HOLDOUT 2025-01..2026-09 liczony raz, na końcu, bez zmian modeli.
- Walk-forward wyboru: co datę wybieramy model z najlepszym średnim spreadem top5−średnia w poprzednich 36 mies.
  (z odstępem 90 dni), stosujemy na dacie → mierzy realną skuteczność procesu wyboru.
- Placebo: 2000 tasowań wyniku w obrębie daty → p-value spreadu top5.
Wynik: data/gates_models.json.
"""
import json
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

import backtest_model as bm
import factor_research as fr

ROOT = Path(__file__).resolve().parent.parent
CACHE = bm.CACHE
START, HOLD = pd.Timestamp("2016-01-01"), pd.Timestamp("2025-01-01")
TAGS = {"rev": bm.REV + ["Revenue"], "gp": ["GrossProfit"], "op": ["OperatingIncomeLoss"],
        "da": ["DepreciationDepletionAndAmortization", "DepreciationAndAmortization", "DepreciationAmortizationAndAccretionNet", "Depreciation"],
        "ta": ["Assets"], "ca": ["AssetsCurrent"], "cl": ["LiabilitiesCurrent"], "tl": ["Liabilities"], "eq": ["StockholdersEquity"],
        "re": ["RetainedEarningsAccumulatedDeficit"], "cash": ["CashAndCashEquivalentsAtCarryingValue"],
        "debt": ["LongTermDebt"], "debt_nc": ["LongTermDebtNoncurrent"], "debt_c": ["LongTermDebtCurrent", "DebtCurrent"],
        "ppe": ["PropertyPlantAndEquipmentNet"], "float": ["EntityPublicFloat"]}
INV = {k: n for n, ks in TAGS.items() for k in ks}


def annual(t, cikmap):
    cik = cikmap.get(t)
    f = CACHE / f"sec_https___data_sec_gov_api_xbrl_companyfacts_CIK{int(cik or 0):010d}_json"
    if not cik or not f.exists():
        return None
    g = json.loads(f.read_text())["facts"]
    rows = []
    for tax in ("us-gaap", "dei"):
        for k, v in g.get(tax, {}).items():
            n = INV.get(k)
            if not n:
                continue
            for xs in v.get("units", {}).values():
                for x in xs:
                    if not x.get("filed") or not str(x.get("form", "")).startswith(("10-K", "20-F", "40-F")):
                        continue
                    if x.get("start") and not 350 <= (pd.Timestamp(x["end"]) - pd.Timestamp(x["start"])).days <= 380:
                        continue
                    rows.append((n, pd.Timestamp(x["end"]), pd.Timestamp(x["filed"]), float(x["val"])))
    return pd.DataFrame(rows, columns=["n", "end", "filed", "val"]) if rows else None


def gates(a, when):
    out = {"H1": None, "H2": None, "H3": None, "H4": None}
    if a is None:
        return out
    d = a[a["filed"] < when]
    if d.empty:
        return out
    s = {n: g.sort_values("filed").drop_duplicates("end", keep="last").set_index("end")["val"].sort_index() for n, g in d.groupby("n")}
    last = lambda n: s[n].iloc[-1] if n in s and len(s[n]) else np.nan  # noqa: E731
    if "rev" in s and "gp" in s:
        gm = (s["gp"] / s["rev"]).dropna().tail(5)
        if len(gm):
            out["H1"] = bool(gm.mean() > 0.40 and gm.iloc[-1] > 0.40)
    debt = last("debt") if not np.isnan(last("debt")) else np.nansum([last("debt_nc"), last("debt_c")])
    cash = last("cash")
    if "op" in s and "eq" in s:
        ic = s["eq"] + (0 if np.isnan(debt) else debt) - (0 if np.isnan(cash) else cash)
        roic = (s["op"] * 0.79 / ic.reindex(s["op"].index)).replace([np.inf, -np.inf], np.nan).dropna().tail(5)
        if len(roic):
            out["H2"] = bool(roic.mean() > 0.15)
    op, da = last("op"), last("da")
    if not np.isnan(op):
        ebitda = op + (0 if np.isnan(da) else da)
        nd = (0 if np.isnan(debt) else debt) - (0 if np.isnan(cash) else cash)
        out["H3"] = bool(ebitda > 0 and nd / ebitda < 1.5)
    ta, ca, cl, re_, rev, mve = last("ta"), last("ca"), last("cl"), last("re"), last("rev"), last("float")
    tl = last("tl") if not np.isnan(last("tl")) else ta - last("eq")
    if not any(np.isnan(x) for x in (ta, ca, cl, re_, op, tl)) and ta > 0 and tl > 0:
        wc = ca - cl
        light = (last("ppe") / ta) < 0.15 if not np.isnan(last("ppe")) else False
        if light:
            z = 6.56 * wc / ta + 3.26 * re_ / ta + 6.72 * op / ta + 1.05 * (ta - tl) / tl
            out["H4"] = bool(z > 2.60)
        elif not np.isnan(mve) and not np.isnan(rev):
            z = 1.2 * wc / ta + 1.4 * re_ / ta + 3.3 * op / ta + 0.6 * mve / tl + 1.0 * rev / ta
            out["H4"] = bool(z > 2.99)
    return out


def build_panel():
    f = CACHE / "gates_panel.pkl"
    if f.exists():
        return pd.read_pickle(f)
    ts = bm.universe()
    px = bm.prices(ts)
    cikmap = json.loads((CACHE / "sec_tickers.json").read_text())
    qs = {t: fr.quarterly(t, cikmap) for t in ts}
    an = {t: annual(t, cikmap) for t in ts}
    smh, rets = px["SMH"], px.pct_change()
    dd_smh = smh / smh.rolling(252, min_periods=200).max() - 1
    idx = [i for i in range(400, len(px) - 1, 20) if px.index[i] >= START]
    recs = []
    for i in idx:
        d0 = px.index[i]
        f60 = smh.iloc[i + 60] / smh.iloc[i] - 1 if i + 60 < len(px) else np.nan
        for t in ts:
            s = px[t].iloc[:i + 1].dropna()
            r = rets[[t, "SMH"]].iloc[i - 139:i + 1].dropna()
            if len(s) < 260 or len(r) < 130:
                continue
            est = r.iloc[:-20]
            b = np.cov(est[t], est["SMH"])[0, 1] / est["SMH"].var()
            res = r[t].iloc[-60:] - b * r["SMH"].iloc[-60:]
            row = {"data": d0, "t": t, "beta": b, "idio_vol": res.std() * np.sqrt(252), "dd52": s.iloc[-1] / s.iloc[-252:].max() - 1,
                   "smh_dd": dd_smh.iloc[i], "smh60": f60}
            row["rev_g"] = fr.fund_feats(qs[t], d0)["rev_g"]
            row.update(gates(an[t], d0))
            if i + 60 < len(px) and not pd.isna(px[t].iloc[i + 60]):
                row["y60"] = px[t].iloc[i + 60] / s.iloc[-1] - 1 - f60
                row["y60_res"] = row["y60"] + f60 * (1 - b)
            recs.append(row)
    df = pd.DataFrame(recs)
    df.to_pickle(f)
    return df


def gate_test(df, y):
    out = {}
    df = df.dropna(subset=[y])
    df = df.assign(ALL=df[["H1", "H2", "H3", "H4"]].apply(lambda r: None if r.isna().any() else bool(r.all()), axis=1),
                   ALL_bd_nie=df[["H1", "H2", "H3", "H4"]].apply(lambda r: bool((r == True).all()), axis=1))  # noqa: E712
    for gname in ("H1", "H2", "H3", "H4", "ALL", "ALL_bd_nie"):
        diffs = []
        for d, g in df.groupby("data"):
            p, n = g[g[gname] == True][y], g[g[gname] == False][y]  # noqa: E712
            if len(p) >= 3 and len(n) >= 3:
                diffs.append((d, p.mean() - n.mean()))
        if not diffs:
            continue
        s = pd.Series(dict(diffs))
        q = s.groupby(s.index.to_period("Q")).mean()  # bloki kwartalne do bootstrapu
        boot = [np.random.default_rng(k).choice(q.values, len(q)).mean() for k in range(2000)]
        out[gname] = {"przechodzi_minus_odpada": round(s.mean(), 4), "CI90": [round(np.percentile(boot, 5), 4), round(np.percentile(boot, 95), 4)],
                      "dodatnie_daty": round((s > 0).mean(), 2), "n_dat": len(s),
                      "udzial_przechodzacych": round(float((df[gname] == True).mean()), 2), "udzial_nie_wiem": round(float(df[gname].isna().mean()), 2)}  # noqa: E712
    return out


def models():
    def m1(g):
        return g["rev_g"].rank(pct=True)

    def m2(g):
        deep = g["smh_dd"].iloc[0] <= -0.30
        return fr.score_v2(g, deep)

    def gated(fn):
        def inner(g):
            sc = fn(g)
            ok = g[["H1", "H2", "H3", "H4"]].eq(True).all(axis=1)
            return sc.where(ok)
        return inner
    return {"M1_rev_g": m1, "M2_v2": m2, "M3_rev_g+bramki": gated(m1), "M4_v2+bramki": gated(m2)}


def per_date(df, y, k=5):
    rows = []
    for d, g in df.dropna(subset=[y]).groupby("data"):
        if len(g) < 20:
            continue
        for name, fn in models().items():
            sc = fn(g)
            gg = g.assign(sc=sc).dropna(subset=["sc"])
            if len(gg) < 8:
                continue
            rows.append({"data": d, "m": name, "spread": gg.nlargest(k, "sc")[y].mean() - g[y].mean(),
                         "ic": spearmanr(gg["sc"], gg[y]).correlation})
    return pd.DataFrame(rows)


def summarize(p):
    out = {}
    for m, g in p.groupby("m"):
        q = g.set_index("data")["spread"]
        qq = q.groupby(q.index.to_period("Q")).mean()
        boot = [np.random.default_rng(k).choice(qq.values, len(qq)).mean() for k in range(2000)]
        out[m] = {"top5_minus_srednia": round(q.mean(), 4), "CI90": [round(np.percentile(boot, 5), 4), round(np.percentile(boot, 95), 4)],
                  "IC": round(g["ic"].mean(), 3), "trafnosc": round((q > 0).mean(), 2), "n_dat": len(q)}
    return out


def placebo(df, y, name, n=500, k=5):
    fn = models()[name]
    real, null = [], np.zeros(n)
    rng = np.random.default_rng(3)
    for d, g in df.dropna(subset=[y]).groupby("data"):
        if len(g) < 20:
            continue
        sc = fn(g)
        gg = g.assign(sc=sc).dropna(subset=["sc"])
        if len(gg) < 8:
            continue
        med = g[y].mean()  # średnia uniwersum (14.12: wcześniej mediana)
        real.append(gg.nlargest(k, "sc")[y].mean() - med)
        vals = gg[y].values
        null += np.array([rng.choice(vals, k, replace=False).mean() - med for _ in range(n)])
    nd = len(real)
    return {"spread": round(float(np.mean(real)), 4), "p_value": round(float((null / nd >= np.mean(real)).mean()), 3), "n_dat": nd}


def walk_forward(p):
    p = p.copy()
    dts = sorted(p["data"].unique())
    chosen = []
    for d in dts:
        tr = p[(p["data"] < d - pd.Timedelta(days=90)) & (p["data"] >= d - pd.Timedelta(days=90 + 3 * 365))]
        if tr["data"].nunique() < 12:
            continue
        best = tr.groupby("m")["spread"].mean().idxmax()
        row = p[(p["data"] == d) & (p["m"] == best)]
        if len(row):
            chosen.append({"data": d, "model": best, "spread": float(row["spread"].iloc[0])})
    c = pd.DataFrame(chosen)
    return {"top5_minus_srednia": round(c["spread"].mean(), 4), "trafnosc": round((c["spread"] > 0).mean(), 2), "n_dat": len(c),
            "wybory": c["model"].value_counts().to_dict()}


def main():
    df = build_panel()
    df["data"] = pd.to_datetime(df["data"])
    dev, hold = df[df["data"] < HOLD], df[df["data"] >= HOLD]
    out = {"data": date.today().isoformat(), "n_obs": len(df), "zakres": [str(df["data"].min().date()), str(df["data"].max().date())],
           "pre_rejestracja": list(models()), "liczba_prob": "4 modele × 2 cele × 2 okresy + 6 bramek × 2 cele"}
    out["bramki_rozwoj"] = {y: gate_test(dev, y) for y in ("y60", "y60_res")}
    out["bramki_przecena_smh<=-15%"] = gate_test(dev[dev["smh_dd"] <= -0.15], "y60")
    pdev = {y: per_date(dev, y) for y in ("y60", "y60_res")}
    out["modele_rozwoj"] = {y: summarize(p) for y, p in pdev.items()}
    out["modele_rozwoj_przecena"] = summarize(per_date(dev[dev["smh_dd"] <= -0.15], "y60"))
    out["placebo_rozwoj_y60"] = {m: placebo(dev, "y60", m) for m in models()}
    out["walk_forward_rozwoj_y60"] = walk_forward(pdev["y60"])
    # HOLDOUT — jednorazowo
    ph = {y: per_date(hold, y) for y in ("y60", "y60_res")}
    out["HOLDOUT_2025_2026"] = {"modele": {y: summarize(p) for y, p in ph.items() if len(p)},
                                "bramki_y60": gate_test(hold, "y60"), "placebo_y60": {m: placebo(hold, "y60", m) for m in models()}}
    (ROOT / "data" / "gates_models.json").write_text(json.dumps(out, indent=1, ensure_ascii=False, default=str))
    print(json.dumps(out, ensure_ascii=False, indent=0, default=str)[:7000])


if __name__ == "__main__" and len(__import__("sys").argv) == 1:
    main()


def tail_risk():
    """Czy bramki chronią przed krachem: odsetek obserwacji z y60 (surowy zwrot spółki) < -30% i 5. percentyl."""
    df = pd.read_pickle(CACHE / "gates_panel.pkl").dropna(subset=["y60"])
    df["raw60"] = df["y60"] + df["smh60"]
    df["ALL"] = df[["H1", "H2", "H3", "H4"]].eq(True).all(axis=1)
    out = {}
    for gname in ("H1", "H2", "H3", "H4", "ALL"):
        p, n = df[df[gname] == True]["raw60"], df[df[gname] == False]["raw60"]  # noqa: E712
        out[gname] = {"krach<-30%_przechodzi": round(float((p < -0.30).mean()), 4), "krach<-30%_odpada": round(float((n < -0.30).mean()), 4),
                      "p5_przechodzi": round(float(p.quantile(0.05)), 3), "p5_odpada": round(float(n.quantile(0.05)), 3),
                      "sd_przechodzi": round(float(p.std()), 3), "sd_odpada": round(float(n.std()), 3)}
    o = json.loads((ROOT / "data" / "gates_models.json").read_text())
    o["bramki_ryzyko_ogona"] = out
    (ROOT / "data" / "gates_models.json").write_text(json.dumps(o, indent=1, ensure_ascii=False))
    for k, v in out.items():
        print(k, v)


if __name__ == "__main__" and len(__import__("sys").argv) > 1 and __import__("sys").argv[1] == "--tail":
    tail_risk()
