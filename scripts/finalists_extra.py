#!/usr/bin/env python3
"""Uzupełnienie tabeli finalistów: cena, spadek od szczytu 52t / 20s, fwd P/E, rewizja EPS 90d,
rozwodnienie (akcje rozwodnione r/r > +0.5% = flaga), SBC/przychody TTM, lot 8035.T.
Wynik: data/finalists_extra.json. Użycie: python scripts/finalists_extra.py [plik.json] CAMT CLS VRT KLAC AMAT TSM 8035.T
"""
import json
import sys
from datetime import date
from pathlib import Path

import yfinance as yf

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / "data" / "cache" / date.today().isoformat()
CACHE.mkdir(parents=True, exist_ok=True)


def row(df, *names):
    for n in names:
        if df is not None and n in df.index:
            s = df.loc[n].dropna()
            if len(s):
                return s
    return None


def one(t):
    tk = yf.Ticker(t)
    h = tk.history(period="1y", auto_adjust=True)["Close"].dropna()
    h = h[h.index.date < date.today()]
    px = float(h.iloc[-1])
    out = {"cena": round(px, 2), "data": str(h.index[-1].date()), "szczyt_52t": round(float(h.max()), 2),
           "od_szczytu": round(px / float(h.max()) - 1, 4), "chg_20s": round(px / float(h.iloc[-21]) - 1, 4)}
    info = tk.info
    out["waluta"] = info.get("currency")
    out["fwd_pe"] = round(info["forwardPE"], 1) if info.get("forwardPE") else None
    try:
        et = tk.eps_trend
        for per in ("0y", "+1y"):
            if per in et.index:
                cur, ago = et.loc[per, "current"], et.loc[per, "90daysAgo"]
                out[f"eps_{per}"] = {"teraz": round(float(cur), 2), "90d_temu": round(float(ago), 2),
                                     "rewizja_90d": round(float(cur) / float(ago) - 1, 4) if ago else None}
    except Exception as e:  # noqa: BLE001
        out["eps_blad"] = type(e).__name__
    q = tk.quarterly_income_stmt
    sh = row(q, "Diluted Average Shares", "Basic Average Shares")
    if sh is not None and len(sh) >= 5:
        out["akcje_rozwodnione_rr"] = round(float(sh.iloc[0]) / float(sh.iloc[4]) - 1, 4)
    elif sh is not None and len(sh) >= 2:
        a = tk.income_stmt
        sa = row(a, "Diluted Average Shares", "Basic Average Shares")
        if sa is not None and len(sa) >= 2:
            out["akcje_rozwodnione_rr"] = round(float(sa.iloc[0]) / float(sa.iloc[1]) - 1, 4)
            out["akcje_uwaga"] = "roczne (brak 5 kwartałów)"
    cf = tk.quarterly_cashflow
    sbc, rev = row(cf, "Stock Based Compensation"), row(q, "Total Revenue")
    if sbc is not None and rev is not None and len(sbc) >= 4 and len(rev) >= 4:
        out["sbc_do_przychodow_ttm"] = round(float(sbc.iloc[:4].sum()) / float(rev.iloc[:4].sum()), 4)
    try:
        out["xbrl"] = xbrl_dilution(t)
        if out.get("akcje_rozwodnione_rr") is None and "akcje_rr" in out["xbrl"]:
            out["akcje_rozwodnione_rr"] = out["xbrl"]["akcje_rr"]
    except Exception as e:  # noqa: BLE001
        out["xbrl_blad"] = type(e).__name__
    d = out.get("akcje_rozwodnione_rr")
    out["flaga_rozwodnienia"] = None if d is None else d > 0.005
    if t.endswith(".T"):
        out["lot_akcji"] = 100
        out["koszt_lotu_lokalnie"] = round(px * 100)
    return out


CIK = {"CAMT": 1109138, "CLS": 1030894, "VRT": 1674101, "KLAC": 319201, "AMAT": 6951, "TSM": 1046179,
       "ARM": 1973239, "ASML": 937966, "RMBS": 917273, "CDNS": 813672, "QCOM": 804328, "AVGO": 1730168,
       "MPWR": 1280452, "ANET": 1596532, "TXN": 97476, "NXPI": 1413447}


def xbrl_dilution(t):
    """SEC XBRL: akcje (dei) ostatnie vs ~1 rok wcześniej (korekta splitu x10/x1:10), SBC roczne/kwartalne."""
    import requests
    cik = CIK.get(t)
    if not cik:
        return {}
    f = CACHE / f"sec_https___data_sec_gov_api_xbrl_companyfacts_CIK{cik:010d}_json"
    if not f.exists():
        f.write_text(requests.get(f"https://data.sec.gov/api/xbrl/companyfacts/CIK{cik:010d}.json",
                                  headers={"User-Agent": "semi-screener research bot"}, timeout=60).text)
    g = json.loads(f.read_text())["facts"]
    s = sorted({x["end"]: x["val"] for x in g["dei"]["EntityCommonStockSharesOutstanding"]["units"]["shares"]}.items())
    end, now = s[-1]
    prev = min(s[:-1], key=lambda x: abs((date.fromisoformat(end) - date.fromisoformat(x[0])).days - 365))
    r = now / prev[1]
    split = 10 if r > 5 else 0.1 if r < 0.2 else 1
    out = {"akcje_rr": round(r / split - 1, 4), "akcje_okno": f"{prev[0]}->{end}", "split_korekta": split, "zrodlo_akcji": "SEC XBRL dei"}
    for tax in ("us-gaap", "ifrs-full"):
        for k in ("ShareBasedCompensation", "AllocatedShareBasedCompensationExpense"):
            v = g.get(tax, {}).get(k, {}).get("units", {})
            for un, xs in v.items():
                yr = [x for x in xs if x.get("start") and (date.fromisoformat(x["end"]) - date.fromisoformat(x["start"])).days > 350]
                if yr:
                    x = max(yr, key=lambda x: x["end"])
                    out["sbc_roczne"] = {"okres_do": x["end"], "wartosc": x["val"], "waluta": un}
                    return out
    return out


def main():
    ts = sys.argv[1:]
    out_name = ts.pop(0) if ts and ts[0].endswith(".json") else "finalists_extra.json"
    fx = {}
    for p in ("USDPLN=X", "JPY=X"):
        s = yf.Ticker(p).history(period="5d")["Close"].dropna()
        fx[p] = round(float(s.iloc[-1]), 4)
    res = {"data": date.today().isoformat(), "fx": fx, "spolki": {}}
    for t in ts:
        try:
            res["spolki"][t] = one(t)
        except Exception as e:  # noqa: BLE001
            res["spolki"][t] = {"blad": f"{type(e).__name__}: {str(e)[:80]}"}
    j = res["spolki"].get("8035.T", {})
    if "koszt_lotu_lokalnie" in j:
        j["koszt_lotu_usd"] = round(j["koszt_lotu_lokalnie"] / fx["JPY=X"])
    (ROOT / "data" / out_name).write_text(json.dumps(res, indent=1, ensure_ascii=False))
    for t, v in res["spolki"].items():
        print(t, {k: v.get(k) for k in ("cena", "od_szczytu", "chg_20s", "fwd_pe", "akcje_rozwodnione_rr", "sbc_do_przychodow_ttm", "blad")},
              (v.get("eps_+1y") or {}).get("rewizja_90d"), v.get("koszt_lotu_usd"))
    print(fx)


if __name__ == "__main__":
    main()
