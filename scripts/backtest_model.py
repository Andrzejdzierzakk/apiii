#!/usr/bin/env python3
"""Walidacja historyczna modelu asymetrii (point-in-time) na przecenach sektora.

Zdarzenia: SMH spada od szczytu 52t <= -20% i 20 s <= -10% (pierwszy dzień, przerwa 40 s); horyzont 60 sesji.
Uniwersum: spółki semi/infra AI z data/ai_scan.json notowane w USA (bez software/hyperscalerów) — UWAGA: dzisiejsze
uniwersum = błąd przeżycia (survivorship), wynik jest optymistyczny.
Odtwarzalne punkt-w-czasie składniki modelu: jakość (SEC XBRL, tylko raporty roczne złożone przed datą zdarzenia),
dyslokacja (spadek od szczytu), korekta residualu 20 s vs SMH. NIEODTWARZALNE: rewizje EPS, H5, opcje, katalizatory,
Form 4/144, rozwodnienie, ryzyko geo → pominięte.
Wynik: data/backtest_model.json.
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
H = 60
SKIP_SEG = {"Software AI", "Hyperscalerzy"}
REV = ["Revenues", "RevenueFromContractWithCustomerExcludingAssessedTax", "SalesRevenueNet", "SalesRevenueGoodsNet"]


def universe():
    a = json.loads((ROOT / "data" / "ai_scan.json").read_text())["spolki"]
    return [x["ticker"] for x in a if "." not in x["ticker"] and x["segment"] not in SKIP_SEG]


def prices(ts):
    f = CACHE / "bt_prices.pkl"
    if not f.exists():
        yf.download(ts + ["SMH"], period="max", progress=False, auto_adjust=True)["Close"].to_pickle(f)
    d = pd.read_pickle(f)
    return d[d.index.date < date.today()]


def facts(t, cikmap):
    cik = cikmap.get(t)
    if not cik:
        return None
    f = CACHE / f"sec_https___data_sec_gov_api_xbrl_companyfacts_CIK{int(cik):010d}_json"
    if not f.exists():
        time.sleep(0.15)
        r = requests.get(f"https://data.sec.gov/api/xbrl/companyfacts/CIK{int(cik):010d}.json", headers=UA, timeout=60)
        if r.status_code != 200:
            return None
        f.write_text(r.text)
    g = json.loads(f.read_text())["facts"]
    rows = []
    for tax in ("us-gaap", "ifrs-full"):
        for k, v in g.get(tax, {}).items():
            for un, xs in v.get("units", {}).items():
                for x in xs:
                    if x.get("start") and x.get("filed") and x.get("form", "").startswith(("10-K", "20-F", "40-F", "10-Q")):
                        dur = (pd.Timestamp(x["end"]) - pd.Timestamp(x["start"])).days
                        if 350 <= dur <= 380 and not x["form"].startswith("10-Q"):
                            rows.append((k, x["end"], pd.Timestamp(x["filed"]), x["val"]))
                        elif 80 <= dur <= 100 and k == "EarningsPerShareDiluted":
                            rows.append(("EPSQ", x["end"], pd.Timestamp(x["filed"]), x["val"]))
    return pd.DataFrame(rows, columns=["k", "end", "filed", "val"]) if rows else None


def quality(df, when):
    """Punkty jakości 1–3 (jak pts_quality w finalists_decision.py), tylko z raportów złożonych przed 'when'."""
    if df is None:
        return None
    d = df[df["filed"] < when]

    def ser(keys):
        s = d[d["k"].isin(keys)].sort_values("filed").drop_duplicates("end", keep="last").set_index("end")["val"]
        return s.sort_index()
    rev = ser(REV + ["Revenue"])
    gp = ser(["GrossProfit"])
    op = ser(["OperatingIncomeLoss", "ProfitLossFromOperatingActivities"])
    j = pd.concat([rev, gp, op], axis=1, keys=["rev", "gp", "op"]).dropna(subset=["rev"]).tail(5)
    if j.empty or j["gp"].isna().all():
        return None
    gm = (j["gp"] / j["rev"]).mean()
    om = (j["op"] / j["rev"]).mean() if j["op"].notna().any() else 0
    if gm > 0.5 and om > 0.20:
        return 3
    if gm > 0.4 and om > 0.10:
        return 2
    return 1


def sue(df, when):
    """SUE sezonowy z kwartalnego EPS (XBRL), tylko raporty złożone przed 'when'."""
    if df is None:
        return None
    e = df[(df["k"] == "EPSQ") & (df["filed"] < when)].sort_values("filed").drop_duplicates("end", keep="last").set_index("end")["val"].sort_index()
    e.index = pd.to_datetime(e.index)
    if len(e) < 10:
        return None
    d = (e - e.shift(4)).dropna()  # przy kwartałach ciągłych shift(4) = ten sam kwartał rok wcześniej
    d = d[-8:]
    sd = d.iloc[:-1].std()
    return float(d.iloc[-1] / sd) if sd and sd > 0 else None


def events(smh):
    dd = smh / smh.rolling(252, min_periods=200).max() - 1
    r20 = smh.pct_change(20)
    out, last = [], -999
    for i in np.where((dd <= -0.20) & (r20 <= -0.10))[0]:
        if i - last > 40 and i + H < len(smh):
            out.append(i)
        if i - last > 40:
            last = i
    return out


def main():
    ts = universe()
    px = prices(ts)
    cikmap = {k: v for k, v in json.loads((CACHE / "sec_tickers.json").read_text()).items()}
    fx = {t: facts(t, cikmap) for t in ts}
    smh = px["SMH"].dropna()
    rets = px.pct_change()
    recs = []
    for i in events(smh):
        d0 = smh.index[i]
        loc = px.index.get_loc(d0)
        for t in ts:
            s = px[t]
            if s.iloc[:loc + 1].notna().sum() < 260 or pd.isna(s.iloc[loc + H]):
                continue
            hist = s.iloc[:loc + 1].dropna()
            dd = hist.iloc[-1] / hist.iloc[-252:].max() - 1
            r = rets[[t, "SMH"]].iloc[loc - 139:loc + 1].dropna()
            if len(r) < 130:
                continue
            est, last = r.iloc[:-20], r.iloc[-20:]
            b = np.cov(est[t], est["SMH"])[0, 1] / est["SMH"].var()
            resid = (1 + last[t]).prod() - (1 + b * last["SMH"]).prod()
            q = quality(fx[t], d0)
            disl = 3 if dd <= -0.40 else 1 if dd <= -0.25 else 0
            d4_lite = (25 * (q or 1) / 3 + 10 * disl / 3) / 35 * 100
            adj = (1 if resid < -0.05 else 0) - (1 if resid > 0.05 else 0)
            su = sue(fx[t], d0)
            mom = hist.iloc[-21] / hist.iloc[-252] - 1
            fwd = s.iloc[loc + H] / s.iloc[loc] - 1
            fwd_smh = smh.iloc[i + H] / smh.iloc[i] - 1
            recs.append({"zdarzenie": str(d0.date()), "t": t, "dd": dd, "ret20": hist.iloc[-1] / hist.iloc[-21] - 1, "resid": resid,
                         "beta": b, "jakosc": q, "score": d4_lite / 10 + adj, "sue": su, "mom_12_1": mom, "fwd": fwd, "nadwyzka": fwd - fwd_smh})
    df = pd.DataFrame(recs)
    out = {"data": date.today().isoformat(), "uniwersum": len(ts), "zdarzenia": [], "n_obs": len(df)}
    feats = {"score": 1, "resid": -1, "dd": -1, "ret20": -1, "jakosc": 1, "beta": 1, "sue": 1, "mom_12_1": 1}  # znak: oczekiwany kierunek wg modelu
    ics = {k: [] for k in feats}
    top, bot, med, hit = [], [], [], []
    for ev, g in df.groupby("zdarzenie"):
        if len(g) < 10:
            continue
        row = {"data": ev, "n": len(g)}
        for k, sgn in feats.items():
            gg = g.dropna(subset=[k])
            if len(gg) >= 10:
                ic = spearmanr(sgn * gg[k], gg["nadwyzka"]).correlation
                ics[k].append(ic)
                row[f"IC_{k}"] = round(ic, 3)
        srt = g.sort_values("score", ascending=False)
        row["top3"] = list(srt["t"].head(3))
        row["top3_nadwyzka"] = round(srt["nadwyzka"].head(3).mean(), 4)
        row["dol3_nadwyzka"] = round(srt["nadwyzka"].tail(3).mean(), 4)
        row["srednia_uniwersum"] = round(g["nadwyzka"].mean(), 4)  # 14.12: wcześniej mediana
        row["top3_lepsze_od_SMH"] = int((srt["nadwyzka"].head(3) > 0).sum())
        top.append(row["top3_nadwyzka"]); bot.append(row["dol3_nadwyzka"]); med.append(row["srednia_uniwersum"]); hit.append(row["top3_lepsze_od_SMH"])
        out["zdarzenia"].append(row)
    n = len(top)
    tstat = lambda x: round(np.mean(x) / (np.std(x, ddof=1) / np.sqrt(len(x))), 2) if len(x) > 2 else None  # noqa: E731
    out["podsumowanie"] = {
        "n_zdarzen": n,
        "IC_srednie": {k: {"srednia": round(np.mean(v), 3), "t": tstat(v), "dodatnie": f"{sum(x > 0 for x in v)}/{len(v)}"} for k, v in ics.items() if v},
        "top3_srednia_nadwyzka_60s": round(np.mean(top), 4), "dol3": round(np.mean(bot), 4), "srednia_uniwersum": round(np.mean(med), 4),
        "top3_minus_srednia_t": tstat(np.array(top) - np.array(med)),
        "top3_trafnosc_vs_SMH": round(sum(hit) / (3 * n), 3),
        "zdarzenia_top3_lepsze_od_sredniej": f"{sum(a > b for a, b in zip(top, med))}/{n}"}
    (ROOT / "data" / "backtest_model.json").write_text(json.dumps(out, indent=1, ensure_ascii=False, default=str))
    print(json.dumps(out["podsumowanie"], ensure_ascii=False, indent=1))
    for r in out["zdarzenia"]:
        print(r["data"], r["n"], r["top3"], r["top3_nadwyzka"], r["srednia_uniwersum"], r["dol3_nadwyzka"], r.get("IC_score"))


if __name__ == "__main__" and len(__import__("sys").argv) == 1:
    main()


def rerank_today():
    """Finaliści w świetle backtestu: czynniki z dodatnim (choć nieistotnym) IC — SUE, momentum 12-1, rewizje EPS 90d."""
    from scipy.stats import rankdata
    a = {x["ticker"]: x for x in json.loads((ROOT / "data" / "ai_scan.json").read_text())["spolki"]}
    q = json.loads((ROOT / "data" / "finalists_quant.json").read_text())["spolki"]
    dd = json.loads((ROOT / "data" / "finalists_deep_dive.json").read_text())["finalisci"]
    fin = list(dd)
    sue_ = [q[t]["sue"].get("sue_ostatni") for t in fin]
    mom = [a[t].get("mom_12_1") for t in fin]
    rev = [dd[t]["rewizja_eps_fy2_90d"] for t in fin]
    def r(v):
        x = np.array([np.nan if y is None else y for y in v], float)
        out = rankdata(np.nan_to_num(x, nan=np.nanmedian(x))) / len(x)
        return out
    comp = (r(sue_) + r(mom) + r(rev)) / 3
    res = {t: {"sue": s, "mom_12_1": round(m, 3) if m is not None else None, "rewizja_90d": v, "ranking_dowodowy": round(float(c), 3),
               "asymetria_modelu": dd[t]["asymetria_1_10"]} for t, s, m, v, c in zip(fin, sue_, mom, rev, comp)}
    f = ROOT / "data" / "backtest_model.json"
    o = json.loads(f.read_text())
    o["ranking_finalistow_wg_czynnikow_z_dodatnim_IC"] = dict(sorted(res.items(), key=lambda kv: -kv[1]["ranking_dowodowy"]))
    f.write_text(json.dumps(o, indent=1, ensure_ascii=False, default=str))
    for t, v in o["ranking_finalistow_wg_czynnikow_z_dodatnim_IC"].items():
        print(t, v)


if __name__ == "__main__" and len(__import__("sys").argv) > 1 and __import__("sys").argv[1] == "--rerank":
    rerank_today()
