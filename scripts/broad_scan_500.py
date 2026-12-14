#!/usr/bin/env python3
"""Szeroki skan okazji po przecenie: S&P 500 + Nasdaq-100 + uniwersum AI (~600 spółek).

Etap 1 (wszystkie, tylko ceny — 1 pobranie zbiorcze):
  spadek od szczytu 52t, zmiany 20/60/120 s, odległość od 200 DMA, zmienność,
  dolarowy obrót, REZYDUALNY Z-score 10 s (regresja na rynek + ETF sektora, okno 60 s,
  rozkład 252 s; metoda z tactical_scanner.py użytkownika), percentyl empiryczny,
  świeca potwierdzająca (close > high poprzedniej sesji), wolumen/ADV20.
  Reżim rynku: VIX, VIX/VIX3M, SPX vs 200 DMA, szerokość rynku (% spółek > 200 DMA),
  mediana spadku od szczytu per sektor.
Etap 2 (najbardziej przecenione płynne, ≤ MAX2): fundamenty (H1–H4 jak w matrycy),
  rewizje EPS 30/90 d, fwd P/E vs własna historia, niespodzianki,
  „beat-and-drop” (So & Wang 2014): ostatnie wyniki (8-K item 2.02 z EDGAR) z pobitym EPS,
  ale reakcją 2-sesyjną ≤ −5 pp vs S&P 500; Form 4 (zakupy insiderów) dla top 25.
Wynik: data/broad_scan.json, data/broad_scan_summary.md

Progi i wagi zapisane PRZED kontaktem z wynikami (pre-registered) [ZAŁOŻENIE].
"""
import csv
import json
import math
import sys
import time
from datetime import datetime, timedelta
from pathlib import Path

import numpy as np
import pandas as pd
import yfinance as yf

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_overrides as bo  # noqa: E402
import ai_universe_scan as ai  # noqa: E402

R = Path(__file__).resolve().parent.parent
UNI = bo.CACHE / "universe"

# ---------------- progi (pre-registered) ----------------
LIQ_MIN = 50e6            # H7: ≥ 50 mln USD dziennie
STAGE2_DD = -0.25         # do etapu 2: spadek od szczytu ≤ −25% ...
STAGE2_Z = -2.0           # ... lub rezydualny Z10 ≤ −2
STAGE2_CHG60 = -0.20      # ... lub −20% w 60 sesji
MAX2 = 170
BD_REACT = -0.05          # beat-and-drop: reakcja 2-sesyjna vs SPX ≤ −5 pp
BD_DAYS = 75              # i nie starsza niż 75 dni kalendarzowych
KNIFE_REV30 = -0.03       # „spadający nóż”: rewizja EPS 30 d ≤ −3%
W2 = {"dyslokacja": 20, "rezydualna": 15, "rewizje": 20, "wycena": 15, "jakosc": 15, "niespodzianki": 5, "beat_drop": 5, "insiderzy": 5}

SECTOR_ETF = {"Information Technology": "XLK", "Technology": "XLK", "Financials": "XLF", "Health Care": "XLV", "Consumer Discretionary": "XLY",
              "Consumer Staples": "XLP", "Energy": "XLE", "Industrials": "XLI", "Materials": "XLB", "Utilities": "XLU", "Real Estate": "XLRE",
              "Communication Services": "XLC", "Telecommunications": "XLC", "Health": "XLV", "Consumer Services": "XLY"}
BENCH = ["SPY", "QQQ", "SMH", "^VIX", "^VIX3M", "^GSPC", "EURUSD=X", "KRW=X", "JPY=X", "TWD=X"] + sorted(set(SECTOR_ETF.values()))


def universe():
    rows = {}
    with open(UNI / "sp500.csv") as f:
        for r in csv.DictReader(f):
            t = r["Symbol"].replace(".", "-")
            semi = "Semiconductor" in r["GICS Sub-Industry"]
            rows[t] = {"ticker": t, "nazwa": r["Security"], "sektor": r["GICS Sector"], "podsektor": r["GICS Sub-Industry"], "zrodlo": "SP500",
                       "etf": "SMH" if semi else SECTOR_ETF.get(r["GICS Sector"], "SPY"), "semi": semi}
    with open(UNI / "ndx.csv") as f:
        for r in csv.DictReader(f):
            t = r["Ticker"].replace(".", "-")
            if t in rows:
                rows[t]["zrodlo"] += "+NDX"
                continue
            semi = "Semiconductor" in (r.get("GICS_Sub_Industry") or "")
            rows[t] = {"ticker": t, "nazwa": r["Company"], "sektor": r["GICS_Sector"], "podsektor": r.get("GICS_Sub_Industry"), "zrodlo": "NDX",
                       "etf": "SMH" if semi else SECTOR_ETF.get(r["GICS_Sector"], "QQQ"), "semi": semi}
    for seg, ts in ai.SEG.items():
        for t in ts:
            semi = seg in ai.SEMI_SEG
            if t in rows:
                rows[t]["segment_ai"] = seg
                rows[t]["semi"] = rows[t]["semi"] or semi
                if semi:
                    rows[t]["etf"] = "SMH"
                continue
            rows[t] = {"ticker": t, "nazwa": t, "sektor": "AI (poza indeksami)", "podsektor": seg, "zrodlo": "AI", "etf": "SMH" if semi else "QQQ", "semi": semi, "segment_ai": seg}
    return rows


def download(tickers):
    f = bo.CACHE / "broad_history.pkl"
    if f.exists():
        return pd.read_pickle(f)
    parts = []
    syms = list(tickers) + BENCH
    for i in range(0, len(syms), 120):
        ch = syms[i:i + 120]
        for attempt in range(3):
            try:
                d = yf.download(ch, period="3y", progress=False, auto_adjust=False, group_by="ticker", threads=True)
                parts.append(d)
                break
            except Exception as e:  # noqa: BLE001
                print("download retry", i, e, file=sys.stderr)
                time.sleep(5 * (attempt + 1))
        time.sleep(2)
        print(f"pobrano {min(i + 120, len(syms))}/{len(syms)}", file=sys.stderr)
    h = pd.concat(parts, axis=1)
    h = h.loc[:, ~h.columns.duplicated()]
    h.to_pickle(f)
    return h


def resid_z(y, mkt, ind, win=60, zwin=10, look=252):
    """Rezydualny Z (tactical_scanner.py): reszty z kroczącej regresji y ~ rynek + sektor (bez danej z dnia i w estymacji)."""
    df = pd.concat([y, mkt, ind], axis=1, join="inner").dropna()
    if len(df) < win + look + zwin:
        return None, None
    df = df.iloc[-(win + look + zwin + 5):]
    X = np.column_stack([np.ones(len(df)), df.iloc[:, 1].values, df.iloc[:, 2].values])
    Y = df.iloc[:, 0].values
    res = np.full(len(df), np.nan)
    for i in range(win, len(df)):
        b, *_ = np.linalg.lstsq(X[i - win:i], Y[i - win:i], rcond=None)
        res[i] = Y[i] - X[i] @ b
    cum = pd.Series(res).rolling(zwin).sum().dropna()
    if len(cum) < look:
        return None, None
    s = cum.iloc[-look:]
    cur = float(cum.iloc[-1])
    sd = float(s.std(ddof=1))
    return ((cur - float(s.mean())) / sd if sd > 0 else None), float((s <= cur).mean())


def stage1(h, rows, D):
    D = pd.Timestamp(D)

    def ser(sym, col="Close"):
        try:
            s = h[sym][col].dropna()
        except KeyError:
            return pd.Series(dtype=float)
        return s[s.index <= D]
    lr = {}

    def logret(sym):
        if sym not in lr:
            s = ser(sym)
            lr[sym] = np.log(s).diff().dropna()
        return lr[sym]
    out = []
    above200 = []
    for t, meta in rows.items():
        c, hi, v = ser(t), ser(t, "High"), ser(t, "Volume")
        if len(c) < 260:
            out.append({**meta, "blad": "brak/za krótka historia cen"})
            continue
        ccy = ai.ccy_of(t)
        px_usd = c
        if ccy != "USD":
            fx = ser({"EUR": "EURUSD=X", "KRW": "KRW=X", "JPY": "JPY=X"}[ccy]).reindex(c.index).ffill()
            px_usd = c * fx if ccy == "EUR" else c / fx
        dv = (px_usd * v).iloc[-20:].mean()
        last = float(c.iloc[-1])
        ma200 = float(c.iloc[-200:].mean())
        above200.append(last > ma200)
        z, pct = resid_z(logret(t), logret("SPY"), logret(meta["etf"]) if meta["etf"] != "SPY" else logret("QQQ"))
        r = np.log(c).diff().dropna()
        out.append({**meta, "cena": last, "waluta": ccy, "dd_52t": last / float(c.iloc[-252:].max()) - 1,
                    "chg20": last / float(c.iloc[-21]) - 1, "chg60": last / float(c.iloc[-61]) - 1, "chg120": last / float(c.iloc[-121]) - 1,
                    "chg250": last / float(c.iloc[-251]) - 1, "od_200dma": last / ma200 - 1, "vol60": float(r.iloc[-60:].std() * math.sqrt(252)),
                    "adv20_usd": float(dv), "z_rez10": z, "pct_rez10": pct, "wolumen_vs_20": float(v.iloc[-1] / v.iloc[-21:-1].mean()) if v.iloc[-21:-1].mean() > 0 else None,
                    "potwierdzenie": bool(len(hi) > 2 and c.iloc[-1] > hi.iloc[-2])})
    # reżim
    spx = ser("^GSPC")
    vix, vix3 = ser("^VIX"), ser("^VIX3M")
    reg = {"data": str(D), "vix": float(vix.iloc[-1]) if len(vix) else None, "vix3m": float(vix3.iloc[-1]) if len(vix3) else None,
           "spx_dd_52t": float(spx.iloc[-1] / spx.iloc[-252:].max() - 1), "spx_vs_200dma": float(spx.iloc[-1] / spx.iloc[-200:].mean() - 1),
           "szerokosc_pct_powyzej_200dma": round(100 * sum(above200) / len(above200), 1), "n": len(above200)}
    reg["vix_do_vix3m"] = reg["vix"] / reg["vix3m"] if reg["vix"] and reg["vix3m"] else None
    for e in ["SMH", "QQQ"] + sorted(set(SECTOR_ETF.values())):
        s = ser(e)
        if len(s) > 252:
            reg[f"dd_{e}"] = float(s.iloc[-1] / s.iloc[-252:].max() - 1)
            reg[f"chg60_{e}"] = float(s.iloc[-1] / s.iloc[-61] - 1)
    return pd.DataFrame(out).set_index("ticker"), reg


def beat_and_drop(t, h, D):
    """Data ostatnich wyników = najnowszy 8-K z item 2.02 (EDGAR). Reakcja [−1, +1] vs ^GSPC. Beat = ostatnia niespodzianka EPS > 0 (Yahoo)."""
    try:
        cik_map = bo.cache_json("sec_tickers", lambda: {v["ticker"]: v["cik_str"] for v in bo.sec_get("https://www.sec.gov/files/company_tickers.json").json().values()})
        cik = cik_map.get(t.replace("-", "."), cik_map.get(t))
        if not cik:
            return {"bd_info": "brak CIK (spoza SEC)"}
        sub = bo.cache_json(f"sec_sub_{t}", lambda: bo.sec_get(f"https://data.sec.gov/submissions/CIK{cik:010d}.json").json()["filings"]["recent"])
        idx = [i for i, f in enumerate(sub["form"]) if f == "8-K" and "2.02" in (sub.get("items") or [""] * len(sub["form"]))[i]]
        if not idx:
            return {"bd_info": "brak 8-K 2.02"}
        i = idx[0]
        acc = sub.get("acceptanceDateTime", [None] * len(sub["form"]))[i] or ""
        fd = pd.Timestamp(sub["filingDate"][i])
        amc = len(acc) >= 13 and int(acc[11:13]) >= 16  # EDGAR acceptanceDateTime = czas ET (oznaczony Z); ≥16:00 → reakcja następnej sesji [ZAŁOŻENIE]
        DT = pd.Timestamp(D)
        c = h[t]["Close"].dropna()
        g = h["^GSPC"]["Close"].dropna()
        c, g = c[c.index <= DT], g[g.index <= DT]
        pos = c.index.searchsorted(fd + (pd.Timedelta(days=1) if amc else pd.Timedelta(0)))
        if pos >= len(c) or pos < 1:
            return {"bd_data": str(fd.date()), "bd_info": "reakcja poza zakresem"}
        react_day = c.index[pos]
        end = min(pos + 1, len(c) - 1)
        r_s = float(c.iloc[end] / c.iloc[pos - 1] - 1)
        g0, g1 = g.asof(c.index[pos - 1]), g.asof(c.index[end])
        r_ex = r_s - float(g1 / g0 - 1)
        eh = bo.cache_json(f"eh_last_{t}", lambda: _eh_last(t))
        beat = eh.get("surprise_last")
        age = (pd.Timestamp(D) - fd).days
        flag = beat is not None and beat > 0 and r_ex <= BD_REACT and age <= BD_DAYS
        # stan po reakcji: zamknięcie luki? (cena vs close przed wynikami)
        gap_left = float(c.iloc[-1] / c.iloc[pos - 1] - 1)
        return {"bd_data": str(fd.date()), "bd_reakcja_dzien": str(react_day.date()), "bd_reakcja_vs_spx": r_ex, "bd_niespodzianka_eps": beat,
                "bd_flaga": bool(flag), "bd_od_wynikow_do_dzis": gap_left, "bd_wiek_dni": age}
    except Exception as e:  # noqa: BLE001
        return {"bd_info": f"błąd: {str(e)[:60]}"}


def _eh_last(t):
    try:
        eh = yf.Ticker(t).earnings_history
        s = [float(x) for x in eh["surprisePercent"].dropna()]
        return {"surprise_last": s[-1] if s else None}
    except Exception:  # noqa: BLE001
        return {"surprise_last": None}


def main():
    if "--rescore" in sys.argv:
        d = json.loads((R / "data" / "broad_scan.json").read_text())
        df = pd.DataFrame(d["spolki"]).set_index("ticker")
        if "fwd_pe_anomalia" in df:  # przywróć surowe fwd P/E
            df["fwd_pe_yahoo"] = df.get("fwd_pe_raw", df["fwd_pe_yahoo"])
        df["fwd_pe_raw"] = df["fwd_pe_yahoo"]
        df = score(df, df.index[df["etap2"]])
        d["spolki"] = json.loads(df.reset_index().to_json(orient="records"))
        (R / "data" / "broad_scan.json").write_text(json.dumps(d, indent=1, ensure_ascii=False))
        (R / "data" / "broad_scan_summary.md").write_text(summary(df, d["rezim"], d["data_decyzji"]))
        return print((R / "data" / "broad_scan_summary.md").read_text())
    rows = universe()
    print(f"uniwersum: {len(rows)}", file=sys.stderr)
    for t in rows:
        if ai.ccy_of(t) != "USD":
            bo.QCCY[t] = ai.ccy_of(t)
    bo.FX_Y["JPY"] = "JPY=X"
    h = download(list(rows))
    D = bo.decision_date(h)
    s1, reg = stage1(h, rows, D)
    (R / "data" / "market_regime.json").write_text(json.dumps(reg, indent=1))
    liq = s1["adv20_usd"] >= LIQ_MIN
    cand = s1[liq & ((s1["dd_52t"] <= STAGE2_DD) | (s1["z_rez10"] <= STAGE2_Z) | (s1["chg60"] <= STAGE2_CHG60))].sort_values("dd_52t")
    cand = cand.head(MAX2)
    print(f"etap 1: {len(s1)} spółek, płynnych {int(liq.sum())}, do etapu 2: {len(cand)}", file=sys.stderr)
    recs = []
    for k, (t, x) in enumerate(cand.iterrows(), 1):
        rec = {"ticker": t}
        try:
            pm = bo.price_metrics(h, t, D)
            fd = bo.fundamentals(t, t, h, D, pm) if pm else {}
        except Exception as e:  # noqa: BLE001
            fd = {"blad_fund": str(e)[:80]}
        for kk in ("gm5", "gm_ttm", "roic5", "nd_ebitda", "altman", "altman_prog", "beneish", "fwd_pe_yahoo", "pe_ttm", "pe_percentile_5y",
                   "rewizja_30d", "rewizja_90d", "short_pct_float", "dilution_3y_pa", "wyniki_data", "lata", "blad_fund"):
            rec[kk] = fd.get(kk)
        rec.update(bo.cache_json(f"eps_extra_{t}", lambda: ai._eps_extra(t)))
        if ai.ccy_of(t) == "USD":
            rec.update(beat_and_drop(t, h, D))
        recs.append(rec)
        print(f"{k}/{len(cand)} {t}", file=sys.stderr)
    df = s1.join(pd.DataFrame(recs).set_index("ticker"), how="left")
    df = score(df, cand.index)
    # insiderzy dla top 25 (tylko USA)
    top = [t for t in df[df["etap2"] & df["bramki_ok"]].sort_values("wynik_okazji", ascending=False).index if ai.ccy_of(t) == "USD"][:25]
    for t in top:
        try:
            pts, used = bo.insider_score(bo.form4_purchases(t))
        except Exception:  # noqa: BLE001
            pts, used = None, []
        df.loc[t, "insider_pkt"] = pts
        df.loc[t, "insider_osoby"] = ", ".join(f"{u['osoba']} ({u['rola']})" for u in used)[:120] if used else ""
    df = score(df, cand.index)
    out = {"data_decyzji": str(D), "rezim": reg, "n": len(df), "n_etap2": int(df["etap2"].sum()), "wagi": W2,
           "progi": {"LIQ_MIN": LIQ_MIN, "STAGE2_DD": STAGE2_DD, "STAGE2_Z": STAGE2_Z, "STAGE2_CHG60": STAGE2_CHG60, "BD_REACT": BD_REACT, "BD_DAYS": BD_DAYS, "KNIFE_REV30": KNIFE_REV30},
           "spolki": json.loads(df.reset_index().to_json(orient="records"))}
    (R / "data" / "broad_scan.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
    (R / "data" / "broad_scan_summary.md").write_text(summary(df, reg, D))
    print((R / "data" / "broad_scan_summary.md").read_text())


def score(df, stage2_idx):
    df["etap2"] = df.index.isin(stage2_idx)
    num = lambda c: pd.to_numeric(df.get(c), errors="coerce")  # noqa: E731
    h1 = (num("gm5") > .40) & (num("gm_ttm") > .40)
    h2, h3 = num("roic5") > .15, num("nd_ebitda") < 1.5
    h4 = (num("altman") > num("altman_prog").fillna(2.99)) & (num("beneish") < -1.78)
    liq = num("adv20_usd") >= LIQ_MIN

    def g(mask, col):
        return np.where(num(col).isna(), "?", np.where(mask, "T", "N"))
    df["bramki"] = ["H1" + (a if s else "n/d") + " H2" + b + " H3" + c_ + " H4" + d_ for a, b, c_, d_, s in zip(g(h1, "gm5"), g(h2, "roic5"), g(h3, "nd_ebitda"), g(h4, "altman"), df["semi"])]
    h4_known = num("altman").notna() & num("beneish").notna()
    df["bramki_ok"] = df["etap2"] & liq & h2.fillna(False) & h3.fillna(False) & h4.fillna(False) & h4_known & (h1.fillna(False) | ~df["semi"].astype(bool))
    rev = num("rewizja_30d").fillna(0) * .5 + num("rewizja_90d").fillna(0) * .5
    rev[num("rewizja_30d").isna() & num("rewizja_90d").isna()] = np.nan
    df["rew_mix"] = rev
    df["noz"] = num("rewizja_30d") <= KNIFE_REV30
    E = df["etap2"]

    def pr(s, asc=True):
        s = s.where(E)
        return s.rank(pct=True, ascending=asc)
    fwd, ttm, gg = num("fwd_pe_yahoo"), num("pe_ttm"), num("wzrost_eps_1y").clip(lower=0).fillna(0)
    bad = (fwd > 0) & (ttm > 0) & (ttm / fwd > 2.5 * (1 + gg))  # anomalia Yahoo (jak w ai_universe_scan) [ZAŁOŻENIE]
    df["fwd_pe_anomalia"] = bad
    df["fwd_pe_yahoo"] = fwd.where(~bad, ttm / (1 + gg))
    val = pr(num("pe_percentile_5y"), asc=False)
    peg = num("fwd_pe_yahoo") / (num("wzrost_eps_1y") * 100)
    peg[(num("wzrost_eps_1y") <= 0) | (num("fwd_pe_yahoo") <= 0)] = np.nan
    val = val.fillna(pr(peg, asc=False))
    qual = pr(num("gm5")).fillna(.5) / 3 + pr(num("roic5")).fillna(.5) / 3 + pr(num("nd_ebitda"), asc=False).fillna(.5) / 3
    ins = num("insider_pkt") if "insider_pkt" in df else pd.Series(np.nan, index=df.index)
    F = pd.DataFrame({"dyslokacja": pr(num("dd_52t"), asc=False), "rezydualna": pr(num("z_rez10"), asc=False), "rewizje": pr(rev),
                      "wycena": val, "jakosc": qual.where(E), "niespodzianki": pr(num("niespodzianka_2kw")),
                      "beat_drop": df.get("bd_flaga").map({True: 1.0, False: 0.0}) if "bd_flaga" in df else np.nan,
                      "insiderzy": (ins / 3).where(E)})
    df["dane_czynnikow"] = F.notna().sum(axis=1)
    F = F.fillna(.25).where(E)  # brak danej = 25. percentyl [ZAŁOŻENIE]
    df["wynik_okazji"] = (sum(F[k] * w for k, w in W2.items()) / sum(W2.values()) * 100).round(1)
    for k in W2:
        df[f"pct_{k}"] = (F[k] * 100).round(0)
    return df


def p(x, d=0):
    return "?" if x is None or (isinstance(x, float) and math.isnan(x)) else f"{x * 100:+.{d}f}"


def summary(df, reg, D):
    L = [f"# Skan okazji po przecenie — {len(df)} spółek (S&P 500 + Nasdaq-100 + AI), sesja {D}", "",
         f"Reżim: VIX {reg['vix']:.2f}, VIX/VIX3M {reg['vix_do_vix3m']:.2f}, S&P 500 od szczytu {p(reg['spx_dd_52t'], 1)}%, vs 200 DMA {p(reg['spx_vs_200dma'], 1)}%, "
         f"spółek > 200 DMA: {reg['szerokosc_pct_powyzej_200dma']}% [PRZETESTOWANE — Yahoo]", "",
         "Sektory (ETF, spadek od szczytu 52t / 60 s): " + ", ".join(f"{e} {p(reg.get('dd_' + e))}/{p(reg.get('chg60_' + e))}" for e in ["SMH", "QQQ", "XLK", "XLC", "XLY", "XLF", "XLV", "XLI", "XLE", "XLU", "XLP", "XLB", "XLRE"] if reg.get("dd_" + e) is not None), "",
         f"Etap 2: {int(df['etap2'].sum())} najbardziej przecenionych płynnych; bramki H2–H4 (+H1 dla semi) przechodzi {int(df['bramki_ok'].sum())}.", "",
         "| # | Ticker | Sektor | Wynik | Od szczytu | 60 s | Z rez. 10 s | Rew. 30/90 d | P/E pct 5 l | fwd P/E | Beat&drop | Insid. | Nóż | Bramki |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    ok = df[df["bramki_ok"]].sort_values("wynik_okazji", ascending=False)
    for i, (t, x) in enumerate(ok.head(40).iterrows(), 1):
        bd = "TAK" if x.get("bd_flaga") is True else ("nie" if x.get("bd_flaga") is False else "?")
        L.append(f"| {i} | {t} | {str(x['sektor'])[:16]} | {x['wynik_okazji']} | {p(x['dd_52t'])}% | {p(x['chg60'])}% | {'?' if pd.isna(x.get('z_rez10')) else round(x['z_rez10'], 1)} | "
                 f"{p(x.get('rewizja_30d'), 1)}/{p(x.get('rewizja_90d'), 1)} | {'?' if pd.isna(x.get('pe_percentile_5y')) else round(x['pe_percentile_5y'])} | "
                 f"{'?' if pd.isna(x.get('fwd_pe_yahoo')) else round(x['fwd_pe_yahoo'], 1)}{'*' if x.get('fwd_pe_anomalia') is True else ''} | {bd} | {'' if pd.isna(x.get('insider_pkt', np.nan)) else int(x['insider_pkt'])} | {'⚠' if x.get('noz') is True else ''} | {x['bramki']} |")
    bd = df[df.get("bd_flaga") == True]  # noqa: E712
    L += ["", "Beat-and-drop (EPS pobity, reakcja ≤ −5 pp vs S&P 500, ≤ 75 dni): " + (", ".join(f"{t} ({p(x['bd_reakcja_vs_spx'])} pp, {x['bd_data']}, od wyników {p(x['bd_od_wynikow_do_dzis'])}%)" for t, x in bd.iterrows()) or "brak")]
    return "\n".join(L[:90]) + "\n"


if __name__ == "__main__":
    main()
