#!/usr/bin/env python3
"""Obejście braku klucza Alpha Vantage: dane z Yahoo (yfinance), FRED, NBP, SEC EDGAR
-> metryki matrycy liczone w Pythonie -> data/manual_overrides.json + data/derived.json.

Brak surowej liczby => None => bramka "nie wiem". Data decyzji = ostatnia ZAMKNIĘTA sesja USA przed dziś.
"""
import csv
import io
import json
import math
import re
import sys
import time
from datetime import date, timedelta
from pathlib import Path

import pandas as pd
import requests
import yfinance as yf

ROOT = Path(__file__).resolve().parent.parent
TODAY = date.today()
CACHE = ROOT / "data" / "cache" / TODAY.isoformat()
CACHE.mkdir(parents=True, exist_ok=True)
try:
    import sec_edgar
except ImportError:  # brak edgartools → stary parser
    sec_edgar = None
SEC_UA = {"User-Agent": "semi-screener research bot (contact: n/a)"}
TAX_ROIC = 0.18  # [ZAŁOŻENIE] środek 15-21% z D3

YF = {"NVDA": "NVDA", "AVGO": "AVGO", "AMD": "AMD", "MRVL": "MRVL", "QCOM": "QCOM", "ARM": "ARM", "TSM": "TSM", "INTC": "INTC",
      "ASML": "ASML", "AMAT": "AMAT", "LRCX": "LRCX", "KLAC": "KLAC", "ASM": "ASM.AS", "MU": "MU", "000660.KS": "000660.KS",
      "TXN": "TXN", "ADI": "ADI", "ON": "ON", "NXPI": "NXPI", "MCHP": "MCHP"}
QCCY = {"ASM.AS": "EUR", "000660.KS": "KRW"}
ADR_RATIO = {"TSM": 5}  # 1 ADR = 5 akcji zwykłych [CYTOWANE: prospekt ADR TSMC; NIEZWERYFIKOWANE w tej sesji]
FX_Y = {"EUR": "EURUSD=X", "KRW": "KRW=X", "TWD": "TWD=X"}  # EURUSD = USD za 1 EUR; KRW=X, TWD=X = waluta za 1 USD
BENCH = {"SMH": "SMH", "SOXX": "SOXX", "SPY": "^GSPC", "SOX": "^SOX", "VIX": "^VIX"}
NO_FORM4 = {"TSM", "ASML", "ASM", "000660.KS"}


def cache_json(name, fn):
    f = CACHE / f"{name}.json"
    if f.exists():
        return json.loads(f.read_text())
    d = fn()
    f.write_text(json.dumps(d, default=str))
    return d


def nz(x):
    try:
        x = float(x)
        return None if math.isnan(x) else x
    except (TypeError, ValueError):
        return None


# ---------------- ceny ----------------
def history():
    f = CACHE / "yf_history.pkl"
    if f.exists():
        return pd.read_pickle(f)
    syms = list(YF.values()) + list(BENCH.values()) + list(FX_Y.values()) + ["PLN=X", "EURPLN=X"]
    d = yf.download(syms, period="6y", progress=False, auto_adjust=False, group_by="ticker", threads=True)
    d.to_pickle(f)
    return d


def series(h, sym, col="Close"):
    s = h[sym][col].dropna()
    s.index = pd.to_datetime(s.index).date
    return s


def decision_date(h):
    s = series(h, "SPY" if "SPY" in h.columns.get_level_values(0) else "^GSPC")
    return max(d for d in s.index if d < TODAY)


def ema(vals, n):
    k = 2 / (n + 1)
    e = sum(vals[:n]) / n
    for v in vals[n:]:
        e = v * k + e * (1 - k)
    return e


def price_metrics(h, sym, D):
    c = series(h, sym)
    c = c[c.index <= D]
    o, v = series(h, sym, "Open"), series(h, sym, "Volume")
    if len(c) < 61:
        return None
    vals = list(c.values)
    c0, c20 = vals[-1], vals[-21]
    fx = 1.0
    ccy = QCCY.get(sym, "USD")
    if ccy != "USD":
        r = series(h, FX_Y[ccy])
        r = r[r.index <= D].iloc[-1]
        fx = r if ccy == "EUR" else 1 / r
    y = c[[d for d in c.index if d <= date(D.year - 1, 12, 31)]]
    last_dates = list(c.index[-21:])
    dv = [c[d] * v.get(d, float("nan")) for d in last_dates[-20:]]
    dv = [x for x in dv if not math.isnan(x)]
    hi52 = c[c.index > D - timedelta(days=365)].max()
    rets = c.pct_change().dropna()[-20:]
    e50 = ema(vals[-200:] if len(vals) >= 200 else vals, 50)
    return {"cena": c0 * fx, "cena_lokalna": c0, "waluta_lokalna": ccy, "data": str(D), "c20": c20, "chg20": c0 / c20 - 1,
            "ema50": e50, "od_ema50": c0 / e50 - 1, "gap_ost": (o.get(D) / vals[-2] - 1) if o.get(D) else None,
            "avg_dolar_vol_20": (sum(dv) / len(dv)) * fx if dv else None, "ytd": c0 / y.iloc[-1] - 1 if len(y) else None,
            "od_szczytu_52t": c0 / hi52 - 1, "chg60": c0 / vals[-61] - 1, "max_ruch_dzienny_20s": float(rets.abs().max()),
            "zmiennosc_roczna_60s": float(c.pct_change().dropna()[-60:].std() * math.sqrt(252)), "zrodlo": "Yahoo/yfinance"}


# ---------------- fundamenty ----------------
def row(df, *names):
    for nme in names:
        if df is not None and nme in df.index:
            return df.loc[nme]
    return None


def at(r, col):
    return None if r is None else nz(r.get(col))


def beneish(I, B, C):
    try:
        t, p = I.columns[0], I.columns[1]
        g = lambda df, names, col: at(row(df, *names), col)  # noqa: E731
        rev = [g(I, ["Total Revenue", "Operating Revenue"], c) for c in (t, p)]
        gp = [g(I, ["Gross Profit"], c) for c in (t, p)]
        ar = [g(B, ["Accounts Receivable", "Receivables"], c) or 0 for c in (t, p)]
        ca = [g(B, ["Current Assets"], c) for c in (t, p)]
        ppe = [g(B, ["Net PPE"], c) or 0 for c in (t, p)]
        sec = [g(B, ["Investments And Advances", "Long Term Equity Investment"], c) or 0 for c in (t, p)]
        ta = [g(B, ["Total Assets"], c) for c in (t, p)]
        cl = [g(B, ["Current Liabilities"], c) for c in (t, p)]
        ltd = [g(B, ["Long Term Debt"], c) or 0 for c in (t, p)]
        sga = [g(I, ["Selling General And Administration"], c) or 0 for c in (t, p)]
        dep = [g(C, ["Depreciation And Amortization", "Depreciation Amortization Depletion"], c) or g(I, ["Reconciled Depreciation"], c) for c in (t, p)]
        ni, cfo = g(I, ["Net Income"], t), g(C, ["Operating Cash Flow", "Cash Flow From Continuing Operating Activities"], t)
        gm = [gp[i] / rev[i] for i in (0, 1)]
        dsri = (ar[0] / rev[0]) / (ar[1] / rev[1]) if ar[1] else 1.0
        gmi = gm[1] / gm[0]
        aqi = (1 - (ca[0] + ppe[0] + sec[0]) / ta[0]) / (1 - (ca[1] + ppe[1] + sec[1]) / ta[1])
        sgi = rev[0] / rev[1]
        depi = (dep[1] / (dep[1] + ppe[1])) / (dep[0] / (dep[0] + ppe[0]))
        sgai = (sga[0] / rev[0]) / (sga[1] / rev[1]) if sga[1] else 1.0
        lvgi = ((cl[0] + ltd[0]) / ta[0]) / ((cl[1] + ltd[1]) / ta[1])
        tata = (ni - cfo) / ta[0]
        m = -4.84 + .920 * dsri + .528 * gmi + .404 * aqi + .892 * sgi + .115 * depi - .172 * sgai + 4.679 * tata - .327 * lvgi
        return None if math.isnan(m) else m
    except (TypeError, ZeroDivisionError, IndexError, KeyError):
        return None


def fx_at(h, ccy, d):
    """Kurs: USD za 1 jednostkę waluty `ccy` na dzień d (lub najbliższy wcześniejszy)."""
    if ccy == "USD":
        return 1.0
    s = series(h, FX_Y[ccy])
    s = s[s.index <= d]
    if not len(s):
        return None
    r = s.iloc[-1]
    return r if ccy == "EUR" else 1 / r


def fundamentals(tk, sym, h, D, pm):
    t = yf.Ticker(sym)
    I, B, C = t.income_stmt, t.balance_sheet, t.cashflow
    IQ, BQ = t.quarterly_income_stmt, t.quarterly_balance_sheet
    info = cache_json(f"info_{tk}", lambda: {k: v for k, v in t.info.items() if isinstance(v, (int, float, str, bool, type(None)))})
    out = {"waluta_sprawozdan": info.get("financialCurrency"), "lata": 0, "notatki": []}
    cols = [c for c in I.columns if at(row(I, "Total Revenue", "Operating Revenue"), c)][:5]
    out["lata"] = len(cols)
    gms = [at(row(I, "Gross Profit"), c) / at(row(I, "Total Revenue", "Operating Revenue"), c) for c in cols if at(row(I, "Gross Profit"), c) is not None]
    need = 5 if len(cols) >= 5 else 4  # [ZAŁOŻENIE] Yahoo daje 4-5 lat; 4 lata akceptowane z flagą
    if len(cols) < 5:
        out["notatki"].append(f"tylko {len(cols)} lat sprawozdań (Yahoo) zamiast 5 [ZAŁOŻENIE]")
    out["gm5"] = sum(gms) / len(gms) if len(gms) >= need else None
    out["gm_range_pp"] = (max(gms) - min(gms)) * 100 if len(gms) >= need else None
    q = list(IQ.columns[:4]) if IQ is not None else []
    gpq, rvq = [at(row(IQ, "Gross Profit"), c) for c in q], [at(row(IQ, "Total Revenue", "Operating Revenue"), c) for c in q]
    out["gm_ttm"] = sum(gpq) / sum(rvq) if len(q) == 4 and None not in gpq + rvq and sum(rvq) else None
    ro = []
    for c in cols:
        ebit = at(row(I, "Operating Income", "EBIT"), c)
        eq = at(row(B, "Stockholders Equity", "Common Stock Equity"), c) if c in B.columns else None
        debt = at(row(B, "Total Debt"), c) if c in B.columns else None
        debt = 0.0 if debt is None and eq is not None else debt  # brak pozycji długu w Yahoo = brak długu [ZAŁOŻENIE]
        cash = at(row(B, "Cash Cash Equivalents And Short Term Investments", "Cash And Cash Equivalents"), c) if c in B.columns else None
        if None in (ebit, eq, debt, cash):
            continue
        ic = eq + debt - cash
        if ic <= 0:
            if ebit > 0:
                ro.append(1.0)
                out["notatki"].append(f"{c.date()}: kapitał zainwestowany<=0, ROIC cap 100% [ZAŁOŻENIE]")
            continue
        ro.append(ebit * (1 - TAX_ROIC) / ic)
    out["roic_lata"] = [round(r, 3) for r in ro]
    out["roic5"] = sum(ro) / len(ro) if len(ro) >= need else None
    eb = [at(row(IQ, "EBITDA", "Normalized EBITDA"), c) for c in q]
    if None in eb:
        eb = [(at(row(IQ, "Operating Income"), c) or 0) + (at(row(IQ, "Reconciled Depreciation"), c) or 0) if at(row(IQ, "Operating Income"), c) is not None else None for c in q]
    ebitda = sum(eb) if len(q) == 4 and None not in eb else at(row(I, "EBITDA", "Normalized EBITDA"), I.columns[0])
    bc = BQ.columns[0] if BQ is not None and len(BQ.columns) else B.columns[0]
    Bx = BQ if BQ is not None and len(BQ.columns) else B
    debt = at(row(Bx, "Total Debt"), bc) or 0.0
    cash = at(row(Bx, "Cash Cash Equivalents And Short Term Investments", "Cash And Cash Equivalents"), bc)
    out["bilans_data"] = str(bc.date())
    out["ttm_do"] = str(q[0].date()) if q else None
    if cash is not None and ebitda:
        out["net_debt"] = debt - cash
        out["nd_ebitda"] = (debt - cash) / ebitda if ebitda > 0 else (-1.0 if debt <= cash else None)
    else:
        out["nd_ebitda"] = None
    def bal(name):  # kwartalny bilans; gdy pozycja pusta -> ostatni roczny [ZAŁOŻENIE]
        v = at(row(Bx, name), bc)
        if v is None and B is not None and len(B.columns):
            v = at(row(B, name), B.columns[0])
            if v is not None:
                out["notatki"].append(f"{name}: z bilansu rocznego {B.columns[0].date()}")
        return v
    ta, tl = bal("Total Assets"), bal("Total Liabilities Net Minority Interest")
    ca, cl = bal("Current Assets"), bal("Current Liabilities")
    re_, eq, ppe = bal("Retained Earnings"), bal("Stockholders Equity"), bal("Net PPE")
    oq = [at(row(IQ, "Operating Income"), c) for c in q]
    ebit_ttm = sum(oq) if len(q) == 4 and None not in oq else None
    sales = sum(rvq) if len(q) == 4 and None not in rvq else None
    z = None
    if None not in (ta, tl, ca, cl, re_, eq, ebit_ttm) and ta and tl:
        wc = ca - cl
        mcap = nz(info.get("marketCap"))
        same_ccy = info.get("financialCurrency") == info.get("currency")
        light = ppe is not None and ppe / ta < 0.15
        if light or not same_ccy or not mcap or sales is None:
            z = 6.56 * wc / ta + 3.26 * re_ / ta + 6.72 * ebit_ttm / ta + 1.05 * eq / tl
            out["altman_typ"], out["altman_prog"] = "Z''", 2.60
        else:
            z = 1.2 * wc / ta + 1.4 * re_ / ta + 3.3 * ebit_ttm / ta + 0.6 * mcap / tl + sales / ta
            out["altman_typ"], out["altman_prog"] = "Z", 2.99
    out["altman"] = z
    out["beneish"] = beneish(I, B, C) if len(I.columns) >= 2 and len(B.columns) >= 2 and len(C.columns) >= 2 else None
    # rozwodnienie: średnioroczna zmiana średniej ważonej liczby akcji rozwodnionych, 3 lata
    sh = [at(row(I, "Diluted Average Shares"), c) for c in I.columns[:4]]
    if None in sh or len(sh) < 4:
        sh = [at(row(B, "Ordinary Shares Number", "Share Issued"), c) for c in B.columns[:4]]  # akcje na koniec okresu
    out["dilution_3y_pa"] = (sh[0] / sh[3]) ** (1 / 3) - 1 if len(sh) == 4 and None not in sh and sh[3] else None
    # wycena: P/E (trailing) teraz vs P/E na koniec każdego roku obrotowego (cena z dnia końca roku / EPS roczny)
    fin_ccy, q_ccy = info.get("financialCurrency") or "USD", QCCY.get(sym, "USD")
    ratio = ADR_RATIO.get(tk, 1)
    c = series(h, sym)
    hist_pe = []
    for col in I.columns[:5]:
        eps = at(row(I, "Diluted EPS"), col)
        if eps is None and col in B.columns and at(row(B, "Ordinary Shares Number"), col):
            eps = (at(row(I, "Net Income"), col) or 0) / at(row(B, "Ordinary Shares Number"), col)
        px = c[c.index <= col.date()]
        if not eps or eps <= 0 or not len(px):
            continue
        k = (fx_at(h, fin_ccy, col.date()) or float("nan")) / (fx_at(h, q_ccy, col.date()) or float("nan"))
        hist_pe.append(px.iloc[-1] / (eps * ratio * k))
    epsq = [at(row(IQ, "Diluted EPS"), cq) for cq in q]
    if None in epsq and BQ is not None and len(BQ.columns) and at(row(BQ, "Ordinary Shares Number"), BQ.columns[0]):
        nq = [at(row(IQ, "Net Income"), cq) for cq in q]
        epsq = [x / at(row(BQ, "Ordinary Shares Number"), BQ.columns[0]) if x is not None else None for x in nq]
    pe_now = None
    if len(q) == 4 and None not in epsq and sum(epsq) > 0 and pm:
        k = (fx_at(h, fin_ccy, D) or float("nan")) / (fx_at(h, q_ccy, D) or float("nan"))
        pe_now = pm["cena_lokalna"] / (sum(epsq) * ratio * k)
    hist_pe = [x for x in hist_pe if not math.isnan(x)]
    out["pe_ttm"] = pe_now
    out["pe_hist_fy"] = [round(x, 1) for x in hist_pe]
    out["pe_percentile_5y"] = (sum(1 for x in hist_pe if x <= pe_now) / len(hist_pe) * 100) if pe_now and not math.isnan(pe_now) and len(hist_pe) >= 4 else None
    out["fwd_pe_yahoo"] = nz(info.get("forwardPE"))
    out["short_pct_float"] = nz(info.get("shortPercentOfFloat"))
    ss, sp = nz(info.get("sharesShort")), nz(info.get("sharesShortPriorMonth"))
    out["short_zmiana_mm"] = ss / sp - 1 if ss and sp else None
    # rewizje (D4.3): konsensus EPS +1y: teraz vs 30 i 90 dni temu (Yahoo eps_trend)
    try:
        et = t.eps_trend
        r = et.loc["+1y"]
        out["eps_1y"] = {"teraz": nz(r["current"]), "30d": nz(r["30daysAgo"]), "90d": nz(r["90daysAgo"])}
        out["rewizja_30d"] = out["eps_1y"]["teraz"] / out["eps_1y"]["30d"] - 1 if out["eps_1y"]["30d"] else None
        out["rewizja_90d"] = out["eps_1y"]["teraz"] / out["eps_1y"]["90d"] - 1 if out["eps_1y"]["90d"] else None
    except Exception:  # noqa: BLE001
        out["rewizja_30d"] = out["rewizja_90d"] = None
    try:
        cal = t.calendar or {}
        ed = cal.get("Earnings Date")
        out["wyniki_data"] = str(ed[0]) if ed else None
    except Exception:  # noqa: BLE001
        out["wyniki_data"] = None
    return out


def rev_pts(r30, r90):
    """[ZAŁOŻENIE] mapowanie rewizji EPS +1y na 0-3 pkt (D4.3)."""
    if r30 is None:
        return None
    if r30 >= 0.03 or (r90 is not None and r90 >= 0.08):
        return 3
    if r30 >= 0.01:
        return 2
    if r30 >= -0.01:
        return 1
    return 0


# ---------------- insiderzy: SEC EDGAR Form 4, kod P ----------------
def sec_get(url):
    time.sleep(0.15)
    r = requests.get(url, headers=SEC_UA, timeout=30)
    r.raise_for_status()
    return r


def form4_purchases(tk, since_days=1100):
    """Zwraca listę zakupów na otwartym rynku (kod P) z Form 4 w EDGAR: data, osoba, rola, wartość."""
    cik_map = cache_json("sec_tickers", lambda: {v["ticker"]: v["cik_str"] for v in sec_get("https://www.sec.gov/files/company_tickers.json").json().values()})
    cik = cik_map.get(tk)
    if not cik:
        return None
    sub = cache_json(f"sec_sub_{tk}", lambda: sec_get(f"https://data.sec.gov/submissions/CIK{cik:010d}.json").json()["filings"]["recent"])
    cutoff = (TODAY - timedelta(days=since_days)).isoformat()
    out = []
    idx = [i for i, f in enumerate(sub["form"]) if f == "4" and sub["filingDate"][i] >= cutoff]

    def fetch_all(ids):
        res = []
        for i in ids:
            ed = sec_edgar.form4_purchases(sub["accessionNumber"][i], CACHE) if sec_edgar else None
            if ed is not None:  # edgartools; przy błędzie fallback na ręczny parser XML poniżej
                res.extend(ed)
                continue
            acc = sub["accessionNumber"][i].replace("-", "")
            doc = sub["primaryDocument"][i].split("/")[-1]
            try:
                x = sec_get(f"https://www.sec.gov/Archives/edgar/data/{cik}/{acc}/{doc}").text
            except Exception:  # noqa: BLE001
                continue
            if "<transactionCode>P</transactionCode>" not in x:
                continue
            name = re.search(r"<rptOwnerName>(.*?)</rptOwnerName>", x)
            title = re.search(r"<officerTitle>(.*?)</officerTitle>", x)
            is_dir = "<isDirector>1</isDirector>" in x or "<isDirector>true</isDirector>" in x
            for m in re.finditer(r"<nonDerivativeTransaction>(.*?)</nonDerivativeTransaction>", x, re.S):
                b = m.group(1)
                if "<transactionCode>P</transactionCode>" not in b:
                    continue
                d = re.search(r"<transactionDate>\s*<value>(.*?)</value>", b)
                sh = re.search(r"<transactionShares>\s*<value>(.*?)</value>", b)
                px = re.search(r"<transactionPricePerShare>\s*<value>(.*?)</value>", b)
                res.append({"data": d and d.group(1)[:10], "osoba": name and name.group(1), "rola": (title.group(1) if title else ("Director" if is_dir else "inny")),
                            "wartosc_usd": (float(sh.group(1)) * float(px.group(1))) if sh and px else None})
        return res
    # pobieramy XML tylko z ostatnich ~3 lat, ale tylko gdy spółka ma Form 4 w ostatnich 45 dniach (oszczędność zapytań)
    recent = [i for i in idx if sub["filingDate"][i] >= (TODAY - timedelta(days=45)).isoformat()]
    rec = cache_json(f"form4P_recent_{tk}", lambda: fetch_all(recent))
    if not rec:
        return []
    # zakupy w oknie 45 dni => pobierz historię 3 lat, by odsiać rutynowych kupujących
    return cache_json(f"form4P_3y_{tk}", lambda: fetch_all(idx[:400]))


def insider_score(purch):
    """D4.6 + filtr oportunistyczny (Cohen-Malloy-Pomorski): rutynowy = kupował w tym samym miesiącu w 3 poprzednich latach.
    Wagi ról: CEO/CFO 1.0, zarząd (Director) 0.7, inni 0.4 [ZAŁOŻENIE: wagi od użytkownika]."""
    if purch is None:
        return None, []
    recent = [p for p in purch if p["data"] and p["data"] >= (TODAY - timedelta(days=30)).isoformat()]
    used, w = [], 0.0
    for p in recent:
        m, y = p["data"][5:7], int(p["data"][:4])
        prev_years = {int(q["data"][:4]) for q in purch if q["osoba"] == p["osoba"] and q["data"] and q["data"][5:7] == m and int(q["data"][:4]) < y}
        routine = {y - 1, y - 2, y - 3} <= prev_years
        role = (p["rola"] or "").upper()
        wt = 1.0 if ("CEO" in role or "CHIEF EXECUTIVE" in role or "CFO" in role or "CHIEF FINANCIAL" in role) else 0.7 if "DIRECTOR" in role else 0.4
        if routine:
            continue
        if p["osoba"] not in [u["osoba"] for u in used]:
            used.append({**p, "waga": wt})
            w += wt
    ceo_cfo = any(u["waga"] == 1.0 for u in used)
    pts = 3 if (len(used) >= 3 and ceo_cfo) else 2 if w >= 1.0 else 1 if w > 0 else 0
    return pts, used


# ---------------- rynek ----------------
def market(h, D):
    m = {"data_decyzji": str(D)}
    try:
        rows = list(csv.reader(io.StringIO(requests.get("https://fred.stlouisfed.org/graph/fredgraph.csv?id=VIXCLS", timeout=30).text)))[1:]
        rows = [r for r in rows if r[1] not in (".", "")]
        m["vix_fred"] = {"data": rows[-1][0], "vix": float(rows[-1][1])}
    except Exception as e:  # noqa: BLE001
        m["vix_fred"] = None
        m["vix_fred_blad"] = str(e)[:80]
    v = series(h, "^VIX")
    v = v[v.index <= D]
    m["vix_yahoo"] = {"data": str(v.index[-1]), "vix": float(v.iloc[-1])}
    fd = m["vix_fred"] and m["vix_fred"]["data"]
    if fd:
        vv = series(h, "^VIX")
        same = vv[vv.index == date.fromisoformat(fd)]
        m["vix_yahoo_w_dniu_fred"] = float(same.iloc[0]) if len(same) else None
    vm = series(h, "^VIX")
    m["vix_max_20s"] = float(vm[vm.index <= D][-20:].max())
    for k, s in BENCH.items():
        if k != "VIX":
            m[k] = price_metrics(h, s, D)
    for c in ("usd", "eur"):
        try:
            j = requests.get(f"https://api.nbp.pl/api/exchangerates/rates/a/{c}/{D}/?format=json", timeout=30).json()
            m[f"{c}_pln_nbp"] = {"data": j["rates"][0]["effectiveDate"], "mid": j["rates"][0]["mid"]}
        except Exception:  # noqa: BLE001
            m[f"{c}_pln_nbp"] = None
    p = series(h, "PLN=X")
    m["usd_pln_yahoo"] = float(p[p.index <= D].iloc[-1])
    return m


def main():
    h = history()
    D = decision_date(h)
    mk = market(h, D)
    ov = {"zrodlo": f"build_overrides.py: Yahoo/yfinance + FRED + NBP + SEC EDGAR, data decyzji {D}", "prices": {}, "fundamentals": {}, "scoring": {}, "bench": {}, "dostepnosc": {}}
    usd = (mk.get("usd_pln_nbp") or {}).get("mid") or mk["usd_pln_yahoo"]
    eur = (mk.get("eur_pln_nbp") or {}).get("mid")
    ov["usd_pln"], ov["fx_zrodlo"] = usd, "NBP tabela A [PRZETESTOWANE: api.nbp.pl]" if mk.get("usd_pln_nbp") else "Yahoo PLN=X"
    if eur:
        ov["eur_pln"] = eur
    ov["vix"] = {"FRED_VIXCLS": mk["vix_fred"], "Yahoo_^VIX": mk["vix_yahoo"]}
    for k in ("SMH", "SOXX", "SPY"):
        if mk.get(k):
            ov["bench"][k] = {"cena": mk[k]["cena"], "chg20": mk[k]["chg20"]}
    derived = {"rynek": mk, "spolki": {}}
    for tk, sym in YF.items():
        pm = price_metrics(h, sym, D)
        if pm:
            ov["prices"][tk] = pm
        try:
            fd = fundamentals(tk, sym, h, D, pm)
        except Exception as e:  # noqa: BLE001
            fd = {"blad": f"{type(e).__name__}: {str(e)[:80]}"}
        ov["fundamentals"][tk] = {k: fd.get(k) for k in ("gm5", "gm_ttm", "gm_range_pp", "roic5", "nd_ebitda", "altman", "beneish", "net_debt")}
        ov["fundamentals"][tk]["altman_prog"] = fd.get("altman_prog", 2.99)
        sc = {}
        if fd.get("pe_percentile_5y") is not None:
            sc["pe_percentile_5y"] = fd["pe_percentile_5y"]
        rp = rev_pts(fd.get("rewizja_30d"), fd.get("rewizja_90d"))
        if rp is not None:
            sc["rewizje_pkt"] = rp
        ins_used = []
        if tk not in NO_FORM4:
            try:
                purch = form4_purchases(tk)
                ip, ins_used = insider_score(purch)
                if ip is not None:
                    sc["insider_pkt"] = ip
                fd["form4_P_3lata"] = len(purch or [])
            except Exception as e:  # noqa: BLE001
                fd["form4_blad"] = str(e)[:80]
        fd["insiderzy_oportunistyczni_30d"] = ins_used
        ov["scoring"][tk] = sc
        derived["spolki"][tk] = {"price": pm, "fund": fd}
        print(f"{tk:10s} chg20={pm and pm['chg20'] * 100:6.1f}%  gm5={fd.get('gm5')}  roic5={fd.get('roic5')}  Z={fd.get('altman')}  M={fd.get('beneish')}", file=sys.stderr)
    # wyniki jakościowe (H5 itd.) od subagentów, jeśli są
    qf = ROOT / "data" / "qual_results.json"
    if qf.exists():
        for tk, q in json.loads(qf.read_text()).items():
            sc = ov["scoring"].setdefault(tk, {})
            for k in ("h5", "rewizje_pkt", "insider_pkt"):
                if q.get(k) is not None:
                    sc[k] = q[k]
            if isinstance(q.get("xtb_akcje"), bool):
                ov["dostepnosc"][tk] = q["xtb_akcje"]
    (ROOT / "data" / "manual_overrides.json").write_text(json.dumps(ov, indent=1, ensure_ascii=False, default=str))
    (ROOT / "data" / "derived.json").write_text(json.dumps(derived, indent=1, ensure_ascii=False, default=str))
    print(f"OK: data decyzji {D}, ceny {len(ov['prices'])}/20, VIX FRED={mk['vix_fred']} Yahoo={mk['vix_yahoo']}, USD/PLN={usd}")


if __name__ == "__main__":
    main()
