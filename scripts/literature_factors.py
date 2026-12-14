#!/usr/bin/env python3
"""Pięć czynników z literatury (pre-rejestracja: data/prereg/2026-12-14-{ey,bm,op_prof,insider_klaster,panika_reversal}.json).
Panel i metoda jak w factor_tests_broad.py (uniwersum EDGAR SIC, co 20 sesji od 2016, y60 = zwrot 60 sesji minus SMH,
spread = górny kwintyl minus średnia, bootstrap blokami 2 kwartałów, robust(): bez 5 największych wkładów i najlepszego roku).
- ey = EBIT/EV, bm = kapitał/kapitalizacja, op_prof = EBIT/kapitał; kapitalizacja = EntityPublicFloat × cena_d / cena w dniu float
  (float to wartość akcji w wolnym obrocie — przybliżenie kapitalizacji, bez problemu splitów).
- panika_reversal: −(ret20 − beta·ret20 SMH) tylko w datach z VIX ≥ 25 (FRED VIXCLS).
- insider_klaster: zdarzenia z OpenInsider (Form 4, kod P): ≥ 2 różnych insiderów w 30 dniach, łącznie ≥ 100 tys. USD;
  wejście na zamknięciu sesji po dacie zgłoszenia, zwrot 60 sesji minus SMH minus średnia uniwersum panelu tego okna.
Holm łącznie ze wszystkimi próbami (22 + 1 + 3 + 5 = 31). Wynik: data/literature_factors.json."""
import io
import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
import requests

sys.path.insert(0, str(Path(__file__).resolve().parent))
import factor_tests_broad as B  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
C = B.CACHE
P = pd.read_pickle(C / "broad_px.pkl")
c = P["c"][P["c"].index.date < B.date.today()]
uni = json.loads((ROOT / "data" / "edgar_universe.json").read_text())["spolki"]
df = B.build().copy()


# ---------- ey / bm / op_prof ----------
def val_factors(t, cik, dates):
    g = B.companyfacts(cik)
    if not g:
        return {}
    q, a = B.parse(g)
    out = {}
    for d in dates:
        S = {n: B.series(a, n, d) for n in ("op", "eq", "debt", "debt_nc", "debt_c", "cash", "float")}
        last = lambda n: S[n].iloc[-1] if len(S[n]) else np.nan  # noqa: E731
        o = {}
        op, eq, fl = last("op"), last("eq"), last("float")
        if not np.isnan(op) and not np.isnan(eq) and eq > 0:
            o["op_prof"] = op / eq
        if not np.isnan(fl) and fl > 0:
            fd = S["float"].index[-1]
            p0 = c[t].loc[:fd].dropna()
            if len(p0) and (d - fd).days < 550:
                mcap = fl * c[t].loc[d] / p0.iloc[-1]
                debt = last("debt") if not np.isnan(last("debt")) else np.nansum([last("debt_nc"), last("debt_c")])
                ev = mcap + (0 if np.isnan(debt) else debt) - (0 if np.isnan(last("cash")) else last("cash"))
                if not np.isnan(op) and ev > 0:
                    o["ey"] = op / ev
                if not np.isnan(eq):
                    o["bm"] = eq / mcap
        out[d] = o
    return out


cik = {u["ticker"]: u["cik"] for u in uni}
extra = []
for t, g in df.groupby("t"):
    for d, o in val_factors(t, cik[t], list(g["data"])).items():
        extra.append({"t": t, "data": d, **o})
df = df.merge(pd.DataFrame(extra), on=["t", "data"], how="left")

# ---------- panika ----------
vix = pd.read_csv(C / "vixcls.csv", parse_dates=["observation_date"], index_col="observation_date")["VIXCLS"].dropna()
smh20 = c["SMH"] / c["SMH"].shift(20) - 1
df["vix"] = df["data"].map(lambda d: vix.loc[:d].iloc[-1])
df["panika_reversal"] = -(df["ret20"] - df["beta"] * df["data"].map(smh20))
pan = df[df["vix"] >= 25]

dev, hold = df[df.data < B.HOLD], df[df.data >= B.HOLD]
res = {}
for f, d_dev, d_hold in [("ey", dev, hold), ("bm", dev, hold), ("op_prof", dev, hold),
                         ("panika_reversal", pan[pan.data < B.HOLD], pan[pan.data >= B.HOLD])]:
    r = {"pokrycie": round(float(d_dev[f].notna().mean()), 2), "rozwoj": B.test_factor(d_dev, f, "y60"),
         "po_becie": B.test_factor(d_dev, f, "y60_res"), "holdout": B.test_factor(d_hold, f, "y60")}
    try:
        r["robust"] = B.robust(d_dev, f, "y60")
    except Exception as e:  # noqa: BLE001
        r["robust"] = {"blad": str(e)[:120]}
    res[f] = r


# ---------- insider klaster ----------
def oi(t):
    f = C / "openinsider" / f"{t}.html"
    if not f.exists():
        url = ("http://openinsider.com/screener?s=" + t + "&o=&pl=&ph=&ll=&lh=&fd=-1&fdr=01%2F01%2F2015+-+12%2F14%2F2026&td=0&tdr=&fdlyl="
               "&fdlyh=&daysago=&xp=1&vl=&vh=&ocl=&och=&sic1=-1&sicl=100&sich=9999&grp=0&nfl=&nfh=&nil=&nih=&nol=&noh=&v2l=&v2h=&oc2l="
               "&oc2h=&sortcol=0&cnt=1000&page=1")
        time.sleep(1.0)
        f.write_text(requests.get(url, headers={"User-Agent": "Mozilla/5.0"}, timeout=60).text)
    ts = [x for x in pd.read_html(io.StringIO(f.read_text())) if any("Trade" in str(k) for k in x.columns)]
    if not ts:
        return pd.DataFrame(columns=["filed", "who", "val"])
    x = ts[0]
    x.columns = [str(k).replace("\xa0", " ") for k in x.columns]
    x = x[x["Trade Type"].astype(str).str.startswith("P")]
    return pd.DataFrame({"filed": pd.to_datetime(x["Filing Date"]).dt.normalize(), "who": x["Insider Name"],
                         "val": pd.to_numeric(x["Value"].astype(str).str.replace(r"[$,+]", "", regex=True), errors="coerce")})


ev = []
for t in df["t"].unique():
    x = oi(t).sort_values("filed") if t in c.columns else pd.DataFrame(columns=["filed", "who", "val"])
    last_ev = None
    for i, r in x.iterrows():
        w = x[(x.filed <= r.filed) & (x.filed > r.filed - pd.Timedelta(days=30))]
        if w["who"].nunique() >= 2 and w["val"].sum() >= 1e5 and (last_ev is None or (r.filed - last_ev).days > 60):
            ev.append((t, r.filed))
            last_ev = r.filed
rows = []
idx = c.index
for t, fdate in ev:
    k = idx.searchsorted(fdate, side="right")  # pierwsza sesja po dniu zgłoszenia
    if k + 60 >= len(idx) or pd.isna(c[t].iloc[k]) or pd.isna(c[t].iloc[k + 60]) or idx[k] < B.START:
        continue
    r60 = c.iloc[k + 60] / c.iloc[k] - 1
    univ = r60[[u for u in df["t"].unique() if u in r60.index]].dropna()
    rows.append({"t": t, "data": idx[k], "ex": float(r60[t] - univ.mean())})
E = pd.DataFrame(rows)


def ev_test(e):
    if len(e) < 8:
        return {"n": len(e)}
    qm = e.groupby(e["data"].dt.to_period("Q"))["ex"].mean().values
    rng = np.random.default_rng(1)
    boot = np.array([rng.choice(qm, len(qm)).mean() for _ in range(4000)])
    return {"n": len(e), "srednia_nadwyzka": round(float(e.ex.mean()), 4), "mediana": round(float(e.ex.median()), 4),
            "trafnosc": round(float((e.ex > 0).mean()), 2), "CI90": [round(float(np.percentile(boot, 5)), 4), round(float(np.percentile(boot, 95)), 4)],
            "p": round(float(max(2 * min((boot <= 0).mean(), (boot >= 0).mean()), 1 / 4000)), 4)}


if len(E):
    top = E[E.data < B.HOLD].groupby("t")["ex"].sum().nlargest(3).index.tolist()
    res["insider_klaster"] = {"rozwoj": ev_test(E[E.data < B.HOLD]), "holdout": ev_test(E[E.data >= B.HOLD]),
                              "bez_3_najwiekszych": ev_test(E[(E.data < B.HOLD) & ~E.t.isin(top)]), "wylaczone": top,
                              "zdarzenia": [[r.t, str(r.data.date()), round(r.ex, 4)] for r in E.itertuples()]}
else:
    res["insider_klaster"] = {"rozwoj": {"n": 0}}

# ---------- Holm (31 prób) ----------
ps = {k: v["rozwoj_y60"]["p"] for k, v in json.loads((ROOT / "data" / "factor_tests_broad.json").read_text())["czynniki"].items() if v.get("rozwoj_y60")}
ps["rev_g_plynne"] = json.loads((ROOT / "data" / "prereg" / "2026-12-14-rev_g_plynne_wynik.json").read_text())["dev"]["p"]
ps.update({k: v["rozwoj"]["p"] for k, v in json.loads((ROOT / "data" / "model_reliability.json").read_text()).items() if isinstance(v, dict) and v.get("rozwoj")})
for k, v in res.items():
    if v["rozwoj"].get("p") is not None:
        ps[k] = v["rozwoj"]["p"]
hm = B.holm(ps)
for k, v in res.items():
    d = v["rozwoj"]
    sp = d.get("spread", d.get("srednia_nadwyzka"))
    rb = v.get("robust", {})
    rob_ok = (k == "insider_klaster" and (v.get("bez_3_najwiekszych", {}).get("p", 1) < 0.10)) or (
        isinstance(rb, dict) and (rb.get("bez_top") or {}).get("p", 1) < 0.10 and (rb.get("bez_najlepszego_roku") or {}).get("p", 1) < 0.10)
    hsp = (v.get("holdout") or {}).get("spread", (v.get("holdout") or {}).get("srednia_nadwyzka"))
    ok = hm.get(k, 1) < 0.10 and sp is not None and sp > 0 and rob_ok and (hsp is None or hsp > 0)
    v.update({"p_holm_31": hm.get(k), "werdykt": "DZIAŁA" if ok else "NIE DZIAŁA"})
res["n_prob_holm"] = len(ps)
(ROOT / "data" / "literature_factors.json").write_text(json.dumps(res, indent=1, ensure_ascii=False, default=str))
for k, v in res.items():
    if isinstance(v, dict):
        print(k, v.get("werdykt"), "holm", v.get("p_holm_31"), "| dev", json.dumps(v["rozwoj"], default=str)[:160],
              "| hold", json.dumps(v.get("holdout"), default=str)[:90])
