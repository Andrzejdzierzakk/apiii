#!/usr/bin/env python3
"""Osobny test KAŻDEGO czynnika na szerokim uniwersum półprzewodników z EDGAR (SIC), 2016–2026.

Pre-rejestracja (przed uruchomieniem): lista czynników poniżej z kierunkiem oczekiwanym z literatury
(+ = wyższa wartość lepiej). Test dwustronny; kierunek z literatury służy tylko do opisu zgodności.
Procedura dla każdego czynnika OSOBNO:
  - co 20 sesji od 2016: spółki z ceną >= 3 USD, obrotem 20 s >= 5 mln USD, historią >= 260 sesji (punkt-w-czasie);
  - górny kwintyl minus mediana nadwyżki 60 s nad SMH (oraz po korekcie o betę) + IC Spearmana;
  - bootstrap blokami kwartalnymi → 90% CI i p dwustronne; poprawka Holma na liczbę czynników;
  - rozwój 2016–2024, HOLDOUT 2025+ raportowany tylko dla porównania (nie do wyboru);
  - podział: wszystkie daty vs przecena (SMH <= -15%).
Werdykt: DZIAŁA = Holm p < 0,10 w rozwoju dla nadwyżki ORAZ ten sam znak po korekcie o betę ORAZ ten sam znak w holdoucie.
Wynik: data/factor_tests_broad.json.
"""
import json
import time
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd
import requests
import yfinance as yf
from scipy.stats import spearmanr

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / "data" / "cache" / date.today().isoformat()
UA = {"User-Agent": "semi-screener research bot"}
START, HOLD = pd.Timestamp("2016-01-01"), pd.Timestamp("2025-01-01")
FACTORS = {  # nazwa: (kierunek z literatury, opis)
    "rev_g": (+1, "przychód r/r (kwartał)"), "rev_acc": (+1, "przyspieszenie przychodu r/r"), "gm_chg": (+1, "zmiana marży brutto r/r"),
    "sue": (+1, "niespodzianka EPS sezonowa"), "mom_12_1": (+1, "momentum 12-1"), "mom_6_1": (+1, "momentum 6-1"),
    "ret20": (-1, "odwrócenie 20 s"), "dd52": (-1, "głębokość spadku od szczytu (niżej = lepiej?)"), "dist200": (-1, "odległość od 200 DMA"),
    "beta": (+1, "beta vs SMH"), "idio_vol": (-1, "zmienność idiosynkratyczna (anomalia niskiej zmienności)"),
    "log_adv": (-1, "wielkość/płynność (efekt małych spółek)"), "asset_g": (-1, "wzrost aktywów r/r (efekt inwestycji)"),
    "gp_ta": (+1, "zysk brutto/aktywa (Novy-Marx)"), "accruals": (-1, "memoriał (NI-CFO)/aktywa (Sloan)"),
    "rd_int": (+1, "R&D/przychody"), "issuance": (-1, "emisja akcji r/r"),
    "H1": (+1, "bramka marża brutto"), "H2": (+1, "bramka ROIC"), "H3": (+1, "bramka dług netto/EBITDA"), "H4": (+1, "bramka Altman"),
    "stres_ok": (+1, "brak stresu: Altman >= 1,81 i ND/EBITDA <= 3"),
}
QTAGS = {"REV": ["Revenues", "RevenueFromContractWithCustomerExcludingAssessedTax", "SalesRevenueNet", "SalesRevenueGoodsNet", "Revenue"],
         "GP": ["GrossProfit"], "EPS": ["EarningsPerShareDiluted"]}
ATAGS = {"rev": QTAGS["REV"], "gp": ["GrossProfit"], "op": ["OperatingIncomeLoss"], "ni": ["NetIncomeLoss"],
         "cfo": ["NetCashProvidedByUsedInOperatingActivities"], "rd": ["ResearchAndDevelopmentExpense"],
         "da": ["DepreciationDepletionAndAmortization", "DepreciationAndAmortization", "DepreciationAmortizationAndAccretionNet", "Depreciation"],
         "ta": ["Assets"], "ca": ["AssetsCurrent"], "cl": ["LiabilitiesCurrent"], "tl": ["Liabilities"], "eq": ["StockholdersEquity"],
         "re": ["RetainedEarningsAccumulatedDeficit"], "cash": ["CashAndCashEquivalentsAtCarryingValue"], "debt": ["LongTermDebt"],
         "debt_nc": ["LongTermDebtNoncurrent"], "debt_c": ["LongTermDebtCurrent", "DebtCurrent"], "ppe": ["PropertyPlantAndEquipmentNet"],
         "float": ["EntityPublicFloat"], "shares": ["EntityCommonStockSharesOutstanding"]}
QINV = {k: n for n, ks in QTAGS.items() for k in ks}
AINV = {k: n for n, ks in ATAGS.items() for k in ks}


def companyfacts(cik):
    f = CACHE / f"sec_https___data_sec_gov_api_xbrl_companyfacts_CIK{int(cik):010d}_json"
    if not f.exists():
        time.sleep(0.12)
        r = requests.get(f"https://data.sec.gov/api/xbrl/companyfacts/CIK{int(cik):010d}.json", headers=UA, timeout=60)
        if r.status_code != 200:
            return None
        f.write_text(r.text)
    try:
        return json.loads(f.read_text())["facts"]
    except Exception:  # noqa: BLE001
        return None


def parse(g):
    q, a = [], []
    for tax in ("us-gaap", "dei"):
        for k, v in g.get(tax, {}).items():
            qn, an = QINV.get(k), AINV.get(k)
            if not qn and not an:
                continue
            for xs in v.get("units", {}).values():
                for x in xs:
                    if not x.get("filed"):
                        continue
                    end, filed, val = pd.Timestamp(x["end"]), pd.Timestamp(x["filed"]), float(x["val"])
                    dur = (end - pd.Timestamp(x["start"])).days if x.get("start") else None
                    if qn and dur and 80 <= dur <= 100:
                        q.append((qn, end, filed, val))
                    if an and (dur is None or 350 <= dur <= 380) and (an == "shares" or str(x.get("form", "")).startswith(("10-K", "20-F", "40-F"))):
                        a.append((an, end, filed, val))
    cols = ["n", "end", "filed", "val"]
    return pd.DataFrame(q, columns=cols), pd.DataFrame(a, columns=cols)


def series(df, n, when):
    d = df[(df["n"] == n) & (df["filed"] < when)]
    return d.sort_values("filed").drop_duplicates("end", keep="last").set_index("end")["val"].sort_index()


def yoy(s, i):
    e = s.index[i]
    p = s[(s.index >= e - pd.Timedelta(days=380)) & (s.index <= e - pd.Timedelta(days=350))]
    return (s.iloc[i], p.iloc[-1]) if len(p) else (None, None)


def fund(q, a, when):
    o = {}
    rev, gp, eps = series(q, "REV", when), series(q, "GP", when), series(q, "EPS", when)
    if len(rev) >= 5 and (when - rev.index[-1]).days < 200:
        x, y = yoy(rev, -1)
        if y:
            o["rev_g"] = x / y - 1
            x2, y2 = yoy(rev, -2)
            if y2:
                o["rev_acc"] = o["rev_g"] - (x2 / y2 - 1)
            if len(gp) and gp.index[-1] == rev.index[-1]:
                g1, g0 = yoy(gp, -1)
                if g0:
                    o["gm_chg"] = g1 / x - g0 / y
    if len(eps) >= 10 and (when - eps.index[-1]).days < 200:
        diffs = [p - r for p, r in (yoy(eps, i) for i in range(-8, 0)) if r is not None]
        if len(diffs) >= 5 and np.std(diffs[:-1], ddof=1) > 0:
            o["sue"] = diffs[-1] / np.std(diffs[:-1], ddof=1)
    S = {n: series(a, n, when) for n in ATAGS}
    last = lambda n: S[n].iloc[-1] if len(S[n]) else np.nan  # noqa: E731
    ta = last("ta")
    if len(S["ta"]) >= 2 and S["ta"].iloc[-2] > 0:
        o["asset_g"] = S["ta"].iloc[-1] / S["ta"].iloc[-2] - 1
    if ta and ta > 0:
        if not np.isnan(last("gp")):
            o["gp_ta"] = last("gp") / ta
        if not np.isnan(last("ni")) and not np.isnan(last("cfo")):
            o["accruals"] = (last("ni") - last("cfo")) / ta
    if not np.isnan(last("rd")) and last("rev") > 0:
        o["rd_int"] = last("rd") / last("rev")
    sh = S["shares"]
    if len(sh) >= 2:
        prev = sh[sh.index <= sh.index[-1] - pd.Timedelta(days=300)]
        if len(prev):
            r = sh.iloc[-1] / prev.iloc[-1]
            r = r / 10 if r > 5 else r * 10 if r < 0.2 else r  # korekta splitów 10:1
            r = r / 2 if r > 1.8 else r * 2 if r < 0.55 else r  # i 2:1
            o["issuance"] = r - 1
    # bramki
    if len(S["rev"]) and len(S["gp"]):
        gm = (S["gp"] / S["rev"]).dropna().tail(5)
        if len(gm):
            o["H1"] = float(gm.mean() > 0.40 and gm.iloc[-1] > 0.40)
    debt = last("debt") if not np.isnan(last("debt")) else np.nansum([last("debt_nc"), last("debt_c")])
    debt, cash = (0 if np.isnan(debt) else debt), (0 if np.isnan(last("cash")) else last("cash"))
    if len(S["op"]) and len(S["eq"]):
        roic = (S["op"] * 0.79 / (S["eq"] + debt - cash).reindex(S["op"].index)).replace([np.inf, -np.inf], np.nan).dropna().tail(5)
        if len(roic):
            o["H2"] = float(roic.mean() > 0.15)
    op = last("op")
    nd_e = None
    if not np.isnan(op):
        ebitda = op + (0 if np.isnan(last("da")) else last("da"))
        nd_e = (debt - cash) / ebitda if ebitda > 0 else np.inf
        o["H3"] = float(nd_e < 1.5)
    ca, cl, re_, rv, mve = last("ca"), last("cl"), last("re"), last("rev"), last("float")
    tl = last("tl") if not np.isnan(last("tl")) else ta - last("eq")
    z = None
    if not any(np.isnan(v) for v in (ta, ca, cl, re_, op, tl)) and ta > 0 and tl > 0:
        if not np.isnan(mve) and not np.isnan(rv):
            z = 1.2 * (ca - cl) / ta + 1.4 * re_ / ta + 3.3 * op / ta + 0.6 * mve / tl + 1.0 * rv / ta
        else:
            z = 6.56 * (ca - cl) / ta + 3.26 * re_ / ta + 6.72 * op / ta + 1.05 * (ta - tl) / tl
        light = (last("ppe") / ta) < 0.15 if not np.isnan(last("ppe")) else False
        o["H4"] = float(z > (2.60 if light else 2.99))
    if z is not None and nd_e is not None:
        o["stres_ok"] = float(z >= 1.81 and nd_e <= 3)
    return o


def build():
    f = CACHE / "broad_panel.pkl"
    if f.exists():
        return pd.read_pickle(f)
    uni = json.loads((ROOT / "data" / "edgar_universe.json").read_text())["spolki"]
    ts = [u["ticker"] for u in uni]
    pf = CACHE / "broad_px.pkl"
    if not pf.exists():
        raw = yf.download(ts + ["SMH"], start="2014-06-01", progress=False, auto_adjust=True, threads=True)
        pd.to_pickle({"c": raw["Close"], "v": raw["Volume"]}, pf)
    P = pd.read_pickle(pf)
    c, v = P["c"], P["v"]
    c = c[c.index.date < date.today()]
    v = v.loc[c.index]
    fac = {}
    for u in uni:
        g = companyfacts(u["cik"])
        fac[u["ticker"]] = parse(g) if g else None
    smh, rets = c["SMH"], c.pct_change()
    dds = smh / smh.rolling(252, min_periods=200).max() - 1
    recs = []
    for i in [i for i in range(300, len(c), 20) if c.index[i] >= START]:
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
            row.update(fund(*fac[t], d0))
            if i + 60 < len(c) and not pd.isna(c[t].iloc[i + 60]):
                row["y60"] = c[t].iloc[i + 60] / s.iloc[-1] - 1 - f60
                row["y60_res"] = row["y60"] + f60 * (1 - b)
            recs.append(row)
    df = pd.DataFrame(recs)
    df.to_pickle(f)
    return df


def robust(df, f, y, k=5):
    """Kontrole red-teamu: bez k spółek o największym wkładzie do spreadu górnego kwintyla, bez najlepszego roku,
    monotoniczność kwintyli. Czynnik bez tych kontrol nie może dostać werdyktu DZIAŁA."""
    d = df.dropna(subset=[f, y]).copy()
    d["q"] = d.groupby("data")[f].transform(lambda s: pd.qcut(s.rank(method="first"), 5, labels=False))
    d["ex"] = d[y] - d.groupby("data")[y].transform("mean")
    top = d[d.q == 4].groupby("t")["ex"].sum().nlargest(k).index.tolist()
    yr = d[d.q == 4].groupby(d.data.dt.year)["ex"].mean().idxmax()
    qs = d.groupby("q")["ex"].mean().round(4).tolist()
    return {"bez_top_spolek": top, "bez_top": test_factor(d[~d.t.isin(top)], f, y), "bez_roku": int(yr),
            "bez_najlepszego_roku": test_factor(d[d.data.dt.year != yr], f, y), "kwintyle_Q1_Q5": qs,
            "monotoniczne": all(b >= a for a, b in zip(qs, qs[1:])) or all(b <= a for a, b in zip(qs, qs[1:]))}


def test_factor(df, f, y):
    """Górny kwintyl minus średnia uniwersum (poprawka 14.12: wcześniej mediana → dodatnie obciążenie przez skośność); bramki: przechodzi minus nie; IC; bootstrap blokami kwartalnymi."""
    rows = []
    for d, g in df.dropna(subset=[y, f]).groupby("data"):
        if len(g) < 25:
            continue
        if f in ("H1", "H2", "H3", "H4", "stres_ok"):
            p, n = g[g[f] == 1][y], g[g[f] == 0][y]
            if len(p) < 5 or len(n) < 5:
                continue
            spread, ic = p.mean() - n.mean(), np.nan
        else:
            top = g[g[f] >= g[f].quantile(0.8)][y]
            spread, ic = top.mean() - g[y].mean(), spearmanr(g[f], g[y]).correlation
        rows.append((d, spread, ic, len(g)))
    if len(rows) < 12:
        return None
    s = pd.DataFrame(rows, columns=["d", "sp", "ic", "n"]).set_index("d")
    q = s["sp"].groupby(s.index.to_period("Q")).mean().values
    rng = np.random.default_rng(1)
    # bootstrap blokowy po 2 kwartały (red-team 14.12: AC1 kwartałów ≈ 0,28 → bloki 1-kwartałowe zaniżały p)
    boot = np.array([np.concatenate([q[i:i + 2] for i in rng.integers(0, len(q) - 1, len(q) // 2)]).mean() for _ in range(4000)])
    p = 2 * min((boot <= 0).mean(), (boot >= 0).mean())
    return {"spread": round(float(s["sp"].mean()), 4), "CI90": [round(float(np.percentile(boot, 5)), 4), round(float(np.percentile(boot, 95)), 4)],
            "p": round(float(max(p, 1 / 4000)), 4), "IC": round(float(s["ic"].mean()), 3) if s["ic"].notna().any() else None,
            "n_dat": len(s), "sr_n_spolek": int(s["n"].mean())}


def holm(ps):
    items = sorted(ps.items(), key=lambda kv: kv[1])
    m, out, prev = len(items), {}, 0
    for k, (name, p) in enumerate(items):
        adj = min(1.0, max(prev, (m - k) * p))
        out[name], prev = round(adj, 4), adj
    return out


def main():
    df = build()
    df["data"] = pd.to_datetime(df["data"])
    dev, hold, sell = df[df["data"] < HOLD], df[df["data"] >= HOLD], df[(df["data"] < HOLD) & (df["smh_dd"] <= -0.15)]
    res = {}
    for f in FACTORS:
        res[f] = {"opis": FACTORS[f][1], "kierunek_literatura": FACTORS[f][0], "pokrycie": round(float(df[f].notna().mean()), 2) if f in df else 0,
                  "rozwoj_y60": test_factor(dev, f, "y60") if f in df else None, "rozwoj_y60_res": test_factor(dev, f, "y60_res") if f in df else None,
                  "rozwoj_przecena_y60": test_factor(sell, f, "y60") if f in df else None, "holdout_y60": test_factor(hold, f, "y60") if f in df else None}
    ph = holm({f: r["rozwoj_y60"]["p"] for f, r in res.items() if r["rozwoj_y60"]})
    for f, r in res.items():
        r["p_holm"] = ph.get(f)
        d, br, h = r["rozwoj_y60"], r["rozwoj_y60_res"], r["holdout_y60"]
        rb = robust(dev, f, "y60") if f in df and d else {}
        rob_ok = bool(rb and (rb.get("bez_top") or {}).get("p", 1) < 0.10 and (rb.get("bez_najlepszego_roku") or {}).get("p", 1) < 0.10)
        r["robust"] = rb
        ok = bool(d and br and h and r["p_holm"] is not None and r["p_holm"] < 0.10 and np.sign(d["spread"]) == np.sign(br["spread"]) == np.sign(h["spread"]) and rob_ok)
        r["werdykt"] = ("DZIAŁA (" + ("wyższe lepiej" if d["spread"] > 0 else "niższe lepiej") + ")") if ok else "NIE DZIAŁA / nieistotne"
    out = {"data": date.today().isoformat(), "n_obs": len(df), "n_spolek": int(df["t"].nunique()), "n_dat": int(df["data"].nunique()),
           "zakres": [str(df["data"].min().date()), str(df["data"].max().date())], "czynniki": res}
    (ROOT / "data" / "factor_tests_broad.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
    print(out["n_obs"], out["n_spolek"], out["n_dat"], out["zakres"])
    for f, r in sorted(res.items(), key=lambda kv: kv[1]["p_holm"] if kv[1]["p_holm"] is not None else 9):
        d, b, s, h = r["rozwoj_y60"] or {}, r["rozwoj_y60_res"] or {}, r["rozwoj_przecena_y60"] or {}, r["holdout_y60"] or {}
        print(f"{f:9} pokr={r['pokrycie']} dev={d.get('spread')} CI={d.get('CI90')} p={d.get('p')} holm={r['p_holm']} IC={d.get('IC')} | res={b.get('spread')} | przecena={s.get('spread')} | hold={h.get('spread')} | {r['werdykt']}")


if __name__ == "__main__":
    main()
