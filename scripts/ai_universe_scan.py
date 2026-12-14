#!/usr/bin/env python3
"""Szeroki skan spółek AI (~80) pod horyzont 3–6 miesięcy. Wszystko liczone w Pythonie.

Ranking złożony (percentyle przekrojowe) [ZAŁOŻENIE: wagi]:
  rewizje EPS +1y (30/90 dni) 25%  — dryf rewizji [CYTOWANE: Chan, Jegadeesh, Lakonishok 1996]
  niespodzianki EPS (2 ost. kw.) 15% — PEAD [CYTOWANE: Bernard, Thomas 1989]
  momentum 12-1 15%                 — [CYTOWANE: Jegadeesh, Titman 1993]
  wycena PEG (fwd P/E / wzrost EPS) 15%
  jakość (marża, ROIC, dług) 15%
  dyslokacja (od szczytu 52t) 15%   — potencjał odbicia [ZAŁOŻENIE, słabsze dowody]
Bramki twarde (matryca D3, poza H1 dla nie-semi): H2 ROIC>15%, H3 ND/EBITDA<1.5, H4 Altman/Beneish, płynność >=50 mln USD/d.
Wynik: data/ai_scan.json, data/ai_scan_summary.md
"""
import json
import math
import sys
from pathlib import Path

import pandas as pd
import yfinance as yf

sys.path.insert(0, str(Path(__file__).parent))
import build_overrides as bo  # noqa: E402

R = Path(__file__).resolve().parent.parent
SEG = {
    "Chipy AI/compute": ["NVDA", "AVGO", "AMD", "MRVL", "ARM", "QCOM", "ALAB", "CRDO", "MPWR", "RMBS", "LSCC"],
    "Foundry/pamięci/storage": ["TSM", "INTC", "MU", "000660.KS", "005930.KS", "WDC", "STX", "SNDK"],
    "Sprzęt fab": ["ASML", "AMAT", "LRCX", "KLAC", "TER", "ENTG", "ONTO", "CAMT", "NVMI", "AEIS", "ASM.AS", "BESI.AS", "8035.T", "6857.T", "6146.T"],
    "EDA/IP": ["SNPS", "CDNS"],
    "Analog/power semi": ["TXN", "ADI", "ON", "NXPI", "MCHP"],
    "Sieci/optyka": ["ANET", "CSCO", "CIEN", "COHR", "LITE", "FN", "CLS"],
    "Serwery": ["DELL", "SMCI", "HPE"],
    "Zasilanie/chłodzenie/energia": ["VRT", "ETN", "GEV", "VST", "CEG", "TLN", "PWR", "NVT", "MOD"],
    "Data center/neocloud": ["ORCL", "CRWV", "NBIS", "EQIX", "DLR", "IREN"],
    "Hyperscalerzy": ["MSFT", "GOOGL", "AMZN", "META"],
    "Software AI": ["PLTR", "NOW", "CRM", "SNOW", "DDOG", "MDB", "NET", "CRWD", "ADBE", "APP"],
}
SEMI_SEG = {"Chipy AI/compute", "Foundry/pamięci/storage", "Sprzęt fab", "EDA/IP", "Analog/power semi"}
W = {"rewizje": 25, "niespodzianki": 15, "momentum": 15, "wycena": 15, "jakosc": 15, "dyslokacja": 15}


def ccy_of(s):
    return "JPY" if s.endswith(".T") else "EUR" if s.endswith(".AS") else "KRW" if s.endswith(".KS") else "USD"


def main():
    if "--rescore" in sys.argv:
        d = json.loads((R / "data" / "ai_scan.json").read_text())
        df = pd.DataFrame(d["spolki"]).set_index("ticker")
        if "fwd_pe_raw" in df:
            df["fwd_pe_yahoo"] = df["fwd_pe_raw"]
        keep = [c for c in df.columns if not c.startswith("pct_") and c not in ("bramki", "bramki_ok", "peg", "dane_czynnikow", "wynik_3_6m", "rew_mix", "fwd_pe_anomalia", "fwd_pe_raw")]
        return score(df[keep], d["data_decyzji"])
    uni = [(t, seg) for seg, ts in SEG.items() for t in ts]
    for s, _ in uni:
        if ccy_of(s) != "USD":
            bo.QCCY[s] = ccy_of(s)
    bo.FX_Y["JPY"] = "JPY=X"
    f = bo.CACHE / "ai_history.pkl"
    if f.exists():
        h = pd.read_pickle(f)
    else:
        syms = [s for s, _ in uni] + ["SMH", "QQQ", "^GSPC", "EURUSD=X", "KRW=X", "TWD=X", "JPY=X"]
        h = yf.download(syms, period="3y", progress=False, auto_adjust=False, group_by="ticker", threads=True)
        h.to_pickle(f)
    D = bo.decision_date(h)
    smh = bo.series(h, "SMH")
    smh = smh[smh.index <= D]
    rows = []
    for t, seg in uni:
        rec = {"ticker": t, "segment": seg, "semi": seg in SEMI_SEG}
        try:
            pm = bo.price_metrics(h, t, D)
        except Exception as e:  # noqa: BLE001
            pm = None
            rec["blad_cen"] = str(e)[:60]
        if not pm:
            rows.append(rec)
            continue
        c = bo.series(h, t)
        c = c[c.index <= D]
        rec.update({k: pm[k] for k in ("cena", "cena_lokalna", "waluta_lokalna", "chg20", "chg60", "od_szczytu_52t", "od_ema50", "zmiennosc_roczna_60s", "avg_dolar_vol_20", "ytd")})
        rec["mom_12_1"] = c.iloc[-22] / c.iloc[-253] - 1 if len(c) > 253 else None
        rec["chg126"] = c.iloc[-1] / c.iloc[-127] - 1 if len(c) > 127 else None
        r = c.pct_change().dropna()
        rs = smh.pct_change().dropna()
        jj = pd.concat([r, rs], axis=1, join="inner").dropna()[-60:]
        if len(jj) > 40:
            x, y = jj.iloc[:, 1], jj.iloc[:, 0]
            b = ((x - x.mean()) * (y - y.mean())).sum() / ((x - x.mean()) ** 2).sum()
            rec["beta_smh_60"] = round(float(b), 2)
            rec["corr_smh_60"] = round(float(y.corr(x)), 2)
        try:
            fd = bo.fundamentals(t.replace(".", "_") if False else t, t, h, D, pm)
        except Exception as e:  # noqa: BLE001
            fd = {"blad": str(e)[:80]}
        for k in ("gm5", "gm_ttm", "roic5", "nd_ebitda", "altman", "altman_prog", "beneish", "fwd_pe_yahoo", "pe_ttm", "rewizja_30d", "rewizja_90d", "short_pct_float", "dilution_3y_pa", "wyniki_data", "lata"):
            rec[k] = fd.get(k)
        # wzrost EPS 0y -> +1y oraz niespodzianki (cache JSON)
        extra = bo.cache_json(f"eps_extra_{t}", lambda: _eps_extra(t))
        rec.update(extra)
        rows.append(rec)
        print(t, "ok", file=sys.stderr)
    df = pd.DataFrame(rows).set_index("ticker")
    score(df, D)


def score(df, D):
    # ---------- sanity fwd P/E (Yahoo: forwardEps w złej skali, np. 8035.T po splicie) ----------
    fwd = pd.to_numeric(df["fwd_pe_yahoo"], errors="coerce")
    ttm = pd.to_numeric(df["pe_ttm"], errors="coerce")
    gg = pd.to_numeric(df["wzrost_eps_1y"], errors="coerce").clip(lower=0).fillna(0)
    bad = (fwd > 0) & (ttm > 0) & (ttm / fwd > 2.5 * (1 + gg))
    df["fwd_pe_anomalia"] = bad
    df["fwd_pe_raw"] = fwd
    df.loc[bad, "fwd_pe_yahoo"] = (ttm / (1 + gg))[bad]  # [ZAŁOŻENIE] konserwatywna zamiana
    # ---------- bramki ----------
    def gate(v):
        return "?" if v is None else ("T" if v else "N")
    g = {}
    for t, x in df.iterrows():
        h1 = None if pd.isna(x.get("gm5")) else (x["gm5"] > .40 and (x.get("gm_ttm") or 0) > .40)
        h2 = None if pd.isna(x.get("roic5")) else x["roic5"] > .15
        h3 = None if pd.isna(x.get("nd_ebitda")) else x["nd_ebitda"] < 1.5
        h4 = None if pd.isna(x.get("altman")) or pd.isna(x.get("beneish")) else (x["altman"] > (x.get("altman_prog") or 2.99) and x["beneish"] < -1.78)
        liq = None if pd.isna(x.get("avg_dolar_vol_20")) else x["avg_dolar_vol_20"] >= 50e6
        g[t] = {"H1": gate(h1) if x["semi"] else "n/d", "H2": gate(h2), "H3": gate(h3), "H4": gate(h4), "plyn": gate(liq)}
    df["bramki"] = pd.Series({t: " ".join(f"{k}{v}" for k, v in d.items()) for t, d in g.items()})
    df["bramki_ok"] = pd.Series({t: all(v in ("T", "n/d") for v in d.values()) for t, d in g.items()})
    # ---------- czynniki (percentyle) ----------
    def pr(s, asc=True):
        s = pd.to_numeric(s, errors="coerce")
        return s.rank(pct=True, ascending=asc)
    rev = pd.to_numeric(df.get("rewizja_30d"), errors="coerce").fillna(0) * 0.5 + pd.to_numeric(df.get("rewizja_90d"), errors="coerce").fillna(0) * 0.5
    rev[df["rewizja_30d"].isna() & df["rewizja_90d"].isna()] = float("nan")
    peg = pd.to_numeric(df["fwd_pe_yahoo"], errors="coerce") / (pd.to_numeric(df["wzrost_eps_1y"], errors="coerce") * 100)
    peg[(pd.to_numeric(df["wzrost_eps_1y"], errors="coerce") <= 0) | (pd.to_numeric(df["fwd_pe_yahoo"], errors="coerce") <= 0)] = float("nan")
    df["peg"] = peg
    qual = pr(df["gm5"]).fillna(0.5) / 3 + pr(df["roic5"]).fillna(0.5) / 3 + pr(df["nd_ebitda"], asc=False).fillna(0.5) / 3
    F = pd.DataFrame({
        "rewizje": pr(rev), "niespodzianki": pr(df["niespodzianka_2kw"]), "momentum": pr(df["mom_12_1"]),
        "wycena": pr(peg, asc=False), "jakosc": qual, "dyslokacja": pr(df["od_szczytu_52t"], asc=False),
    })
    df["dane_czynnikow"] = F.notna().sum(axis=1)
    F = F.fillna(0.25)  # brak danej = kara (poniżej mediany) [ZAŁOŻENIE]
    df["wynik_3_6m"] = (sum(F[k] * w for k, w in W.items()) / sum(W.values()) * 100).round(1)
    for k in W:
        df[f"pct_{k}"] = (F[k] * 100).round(0)
    df["rew_mix"] = rev
    df = df.sort_values("wynik_3_6m", ascending=False)
    out = {"data_decyzji": str(D), "n": len(df), "wagi": W, "spolki": json.loads(df.reset_index().to_json(orient="records"))}
    (R / "data" / "ai_scan.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
    (R / "data" / "ai_scan_summary.md").write_text(summary(df, D))
    print((R / "data" / "ai_scan_summary.md").read_text())


def _eps_extra(t):
    out = {"wzrost_eps_1y": None, "niespodzianka_2kw": None}
    tk = yf.Ticker(t)
    try:
        et = tk.eps_trend
        c0, c1 = float(et.loc["0y", "current"]), float(et.loc["+1y", "current"])
        if c0 > 0:
            out["wzrost_eps_1y"] = c1 / c0 - 1
    except Exception:  # noqa: BLE001
        pass
    try:
        eh = tk.earnings_history
        s = [float(x) for x in eh["surprisePercent"].dropna()][-2:]
        if s:
            out["niespodzianka_2kw"] = sum(s) / len(s)
    except Exception:  # noqa: BLE001
        pass
    return out


def p(x, m=100, d=0, sign=True):
    if x is None or (isinstance(x, float) and math.isnan(x)):
        return "?"
    return f"{x * m:+.{d}f}" if sign else f"{x * m:.{d}f}"


def summary(df, D):
    L = [f"# Szeroki skan AI — data decyzji {D}, n={len(df)} (pełne dane: data/ai_scan.json)", "",
         "| # | Ticker | Segment | Wynik 3–6m | Rew. EPS 30/90d % | Niesp. % | Mom 12-1 % | Od szczytu % | 20s % | fwd P/E | PEG | Bramki | OK |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for i, (t, x) in enumerate(df.head(40).iterrows(), 1):
        L.append(f"| {i} | {t} | {x['segment'][:16]} | {x['wynik_3_6m']} | {p(x.get('rewizja_30d'), d=1)}/{p(x.get('rewizja_90d'), d=1)} | {p(x.get('niespodzianka_2kw'), d=1)} | {p(x.get('mom_12_1'))} | {p(x.get('od_szczytu_52t'))} | {p(x.get('chg20'))} | "
                 f"{'?' if pd.isna(x.get('fwd_pe_yahoo')) else round(x['fwd_pe_yahoo'], 1)}{'*' if x.get('fwd_pe_anomalia') else ''} | {'?' if pd.isna(x.get('peg')) else round(x['peg'], 2)} | {x['bramki']} | {'✓' if x['bramki_ok'] else '✗'} |")
    ok = df[df["bramki_ok"]].head(10)
    L += ["", "* fwd P/E zastąpiony przez P/E TTM/(1+wzrost EPS) — anomalia Yahoo (TTM/fwd > 2,5×(1+g)) [ZAŁOŻENIE]: " + ", ".join(df[df.get("fwd_pe_anomalia", False) == True].index)]
    L += ["", "Top 10 z kompletem bramek: " + ", ".join(f"{t} ({x['wynik_3_6m']})" for t, x in ok.iterrows())]
    L += ["Brak cen: " + ", ".join(df[df["cena"].isna()].index) if "cena" in df and df["cena"].isna().any() else ""]
    return "\n".join(L[:80]) + "\n"


if __name__ == "__main__":
    main()
