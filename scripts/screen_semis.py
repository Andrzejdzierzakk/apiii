#!/usr/bin/env python3
"""Semi-screener: matryca.txt (D1-D8, E) + config/portfolio.yaml -> data/screen_summary.md, data/screen_latest.json.

Klucze: ALPHAVANTAGE_API_KEY (ceny, sprawozdania, SPLITS), opcjonalnie FRED_API_KEY.
Brak danej = "nie wiem" = bramka NIE PRZECHODZI. Nieużywane endpointy AV: REALTIME_BULK_QUOTES,
COMPANY_OVERVIEW, TIME_SERIES_DAILY_ADJUSTED.
"""
import csv
import io
import json
import math
import os
import sys
import time
from datetime import date
from pathlib import Path

import requests
import yaml

ROOT = Path(__file__).resolve().parent.parent
TODAY = date.today().isoformat()
CACHE = ROOT / "data" / "cache" / TODAY
OVERRIDES = ROOT / "data" / "manual_overrides.json"
AV_KEY = next((os.environ[k] for k in ("ALPHAVANTAGE_API_KEY", "ALPHA_VANTAGE_API_KEY", "AV_API_KEY") if os.environ.get(k)), None)
AV_SLEEP = float(os.environ.get("AV_SLEEP", "1.0"))

# D1 (18) + ASM + 000660.KS. Symbole AV dla zagranicznych są [ZAŁOŻENIE], nadpisz w overrides: "av_symbol".
UNIVERSE = {
    "NVDA": "Projektowanie, AI", "AVGO": "Projektowanie, AI", "AMD": "Projektowanie, AI", "MRVL": "Projektowanie, AI",
    "QCOM": "Projektowanie, AI", "ARM": "Projektowanie, AI", "TSM": "Foundry", "INTC": "Foundry",
    "ASML": "Sprzęt", "AMAT": "Sprzęt", "LRCX": "Sprzęt", "KLAC": "Sprzęt", "ASM": "Sprzęt", "MU": "Pamięci",
    "000660.KS": "Pamięci", "TXN": "Analogowe i mocy", "ADI": "Analogowe i mocy", "ON": "Analogowe i mocy",
    "NXPI": "Analogowe i mocy", "MCHP": "Analogowe i mocy",
}
AV_SYMBOL = {"ASM": "ASMIY", "000660.KS": "000660.KRX"}
NO_FORM4 = {"TSM", "ASML", "ASM", "000660.KS"}  # D4.6 = N/A
QUOTE_CCY = {"ASM": "EUR", "000660.KS": "KRW"}  # waluta instrumentu w XTB
BENCH = ["SMH", "SOXX", "SPY"]  # SPY = proxy S&P 500 [ZAŁOŻENIE]
# D4.4 ryzyko cyklu/koncentracji/geopolityki, 0-3 [ZAŁOŻENIE, ocena własna wg segmentu]
RISK_PTS = {"NVDA": 1, "AVGO": 2, "AMD": 1, "MRVL": 1, "QCOM": 1, "ARM": 1, "TSM": 0, "INTC": 1, "ASML": 2, "AMAT": 2,
            "LRCX": 2, "KLAC": 2, "ASM": 2, "MU": 0, "000660.KS": 0, "TXN": 3, "ADI": 3, "ON": 2, "NXPI": 2, "MCHP": 2}
# D4 pod potencjał odbicia: nacisk na 2,3,5,6 [ZAŁOŻENIE]
WEIGHTS = {"jakosc": 15, "wycena": 20, "rewizje": 20, "ryzyko": 10, "dyslokacja": 15, "insiderzy": 15, "wykonalnosc": 5}
RHO, TAX_ROIC, BELKA, FX_XTB = 0.8, 0.18, 0.19, 0.005
CALLS = {"n": 0, "stop": False, "errors": []}


def load_overrides():
    return json.loads(OVERRIDES.read_text()) if OVERRIDES.exists() else {}


def cached(name, fetch, validate=lambda d: bool(d)):
    CACHE.mkdir(parents=True, exist_ok=True)
    f = CACHE / (name.replace("/", "_") + ".json")
    if f.exists():
        return json.loads(f.read_text())
    try:
        d = fetch()
    except Exception as e:  # noqa: BLE001
        CALLS["errors"].append(f"{name}: {type(e).__name__}: {str(e)[:80]}")
        return None
    if d is not None and validate(d):
        f.write_text(json.dumps(d))
        return d
    return None


def av(function, **params):
    """Wywołanie Alpha Vantage z obsługą limitów. Zwraca dict albo None."""
    if not AV_KEY or CALLS["stop"]:
        return None
    for attempt in range(2):
        time.sleep(AV_SLEEP)
        CALLS["n"] += 1
        r = requests.get("https://www.alphavantage.co/query", params={"function": function, "apikey": AV_KEY, **params}, timeout=30)
        d = r.json()
        msg = d.get("Note") or d.get("Information") or d.get("Error Message") if isinstance(d, dict) else None
        if not msg:
            return d
        low = msg.lower()
        CALLS["errors"].append(f"AV {function} {params.get('symbol', '')}: {msg[:90]}")
        if "per day" in low or "premium" in low:
            CALLS["stop"] = True
            return None
        if "per minute" in low or "rate limit" in low or "frequency" in low:
            time.sleep(61)
            continue
        return None
    return None


def http_text(url, **kw):
    r = requests.get(url, timeout=30, **kw)
    r.raise_for_status()
    return r.text


# ---------- rynek ----------
def fetch_vix():
    out = {}
    def fred():
        key = os.environ.get("FRED_API_KEY")
        if key:
            j = requests.get("https://api.stlouisfed.org/fred/series/observations", params={"series_id": "VIXCLS", "api_key": key, "file_type": "json", "sort_order": "desc", "limit": 10}, timeout=30).json()
            rows = [(o["date"], o["value"]) for o in j["observations"]]
        else:
            rows = [(r["DATE"] if "DATE" in r else r["observation_date"], r["VIXCLS"]) for r in csv.DictReader(io.StringIO(http_text("https://fred.stlouisfed.org/graph/fredgraph.csv?id=VIXCLS")))][::-1]
        for d, v in rows:
            if v not in (".", ""):
                return {"data": d, "vix": float(v)}
    def cboe():
        rows = list(csv.DictReader(io.StringIO(http_text("https://cdn.cboe.com/api/global/us_indices/daily_prices/VIX_History.csv"))))
        r = rows[-1]
        return {"data": r["DATE"], "vix": float(r["CLOSE"])}
    out["FRED_VIXCLS"] = cached("vix_fred", fred)
    out["CBOE"] = cached("vix_cboe", cboe)
    return out


def daily(sym, splits=None):
    d = cached(f"daily_{sym}", lambda: av("TIME_SERIES_DAILY", symbol=sym, outputsize="compact"), lambda x: "Time Series (Daily)" in x)
    if not d:
        return None
    ts = sorted(d["Time Series (Daily)"].items(), reverse=True)
    rows = [{"d": k, "o": float(v["1. open"]), "c": float(v["4. close"]), "v": float(v["5. volume"])} for k, v in ts]
    for s in (splits or []):  # dane nieskorygowane -> koryguj o splity (E.3)
        for r in rows:
            if r["d"] < s["date"]:
                r["o"] /= s["factor"]
                r["c"] /= s["factor"]
                r["v"] *= s["factor"]
    return rows


def get_splits(sym):
    d = cached(f"splits_{sym}", lambda: av("SPLITS", symbol=sym), lambda x: "data" in x)
    out = []
    for s in (d or {}).get("data", []):
        try:
            out.append({"date": s["effective_date"], "factor": float(s["split_factor"])})
        except (KeyError, ValueError):
            pass
    return out if d else None


def ema(vals_new_first, n):
    vals = vals_new_first[::-1]
    k = 2 / (n + 1)
    e = sum(vals[:n]) / n
    for v in vals[n:]:
        e = v * k + e * (1 - k)
    return e


def price_metrics(rows, quote):
    if not rows or len(rows) < 21:
        return None
    cl = [r["c"] for r in rows]
    px = quote or cl[0]
    chg20 = px / cl[20] - 1
    m = {"cena": px, "data": rows[0]["d"], "chg20": chg20, "gap_ost": rows[0]["o"] / rows[1]["c"] - 1,
         "avg_dolar_vol_20": sum(r["c"] * r["v"] for r in rows[:20]) / 20}
    if len(rows) >= 60:
        m["ema50"] = ema(cl, 50)
        m["od_ema50"] = px / m["ema50"] - 1
    return m


# ---------- fundamenty ----------
def num(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


def fund_report(sym):
    inc = cached(f"inc_{sym}", lambda: av("INCOME_STATEMENT", symbol=sym), lambda x: "annualReports" in x)
    bal = cached(f"bal_{sym}", lambda: av("BALANCE_SHEET", symbol=sym), lambda x: "annualReports" in x)
    cf = cached(f"cf_{sym}", lambda: av("CASH_FLOW", symbol=sym), lambda x: "annualReports" in x)
    return inc, bal, cf


def first(d, *keys):
    for k in keys:
        v = num(d.get(k))
        if v is not None:
            return v
    return None


def debt_cash(b):
    debt = first(b, "shortLongTermDebtTotal")
    if debt is None:
        parts = [num(b.get("currentDebt") or b.get("shortTermDebt")), num(b.get("longTermDebt"))]
        debt = sum(p for p in parts if p is not None) if any(p is not None for p in parts) else None
    return debt, first(b, "cashAndShortTermInvestments", "cashAndCashEquivalentsAtCarryingValue")


def beneish(I, B, C):
    try:
        t, p = 0, 1
        g = lambda r, k: num(r.get(k))  # noqa: E731
        rev = [g(I[i], "totalRevenue") for i in (t, p)]
        gp = [g(I[i], "grossProfit") for i in (t, p)]
        ar = [g(B[i], "currentNetReceivables") or 0 for i in (t, p)]
        ca = [g(B[i], "totalCurrentAssets") for i in (t, p)]
        ppe = [g(B[i], "propertyPlantEquipment") or 0 for i in (t, p)]
        sec = [g(B[i], "longTermInvestments") or 0 for i in (t, p)]
        ta = [g(B[i], "totalAssets") for i in (t, p)]
        cl = [g(B[i], "totalCurrentLiabilities") for i in (t, p)]
        ltd = [g(B[i], "longTermDebt") or 0 for i in (t, p)]
        sga = [g(I[i], "sellingGeneralAndAdministrative") or 0 for i in (t, p)]
        dep = [g(C[i], "depreciationDepletionAndAmortization") for i in (t, p)]
        ni, cfo = g(I[t], "netIncome"), g(C[t], "operatingCashflow")
        gm = [gp[i] / rev[i] for i in (0, 1)]
        dsri = (ar[0] / rev[0]) / (ar[1] / rev[1])
        gmi = gm[1] / gm[0]
        aqi = (1 - (ca[0] + ppe[0] + sec[0]) / ta[0]) / (1 - (ca[1] + ppe[1] + sec[1]) / ta[1])
        sgi = rev[0] / rev[1]
        depi = (dep[1] / (dep[1] + ppe[1])) / (dep[0] / (dep[0] + ppe[0]))
        sgai = (sga[0] / rev[0]) / (sga[1] / rev[1])
        lvgi = ((cl[0] + ltd[0]) / ta[0]) / ((cl[1] + ltd[1]) / ta[1])
        tata = (ni - cfo) / ta[0]
        return -4.84 + .920 * dsri + .528 * gmi + .404 * aqi + .892 * sgi + .115 * depi - .172 * sgai + 4.679 * tata - .327 * lvgi
    except (TypeError, ZeroDivisionError, IndexError):
        return None


def fundamentals(sym, price):
    inc, bal, cf = fund_report(sym)
    if not (inc and bal and cf):
        return None
    IA, BA, CA_ = inc["annualReports"], bal["annualReports"], cf["annualReports"]
    IQ = inc.get("quarterlyReports", [])
    f = {"waluta_sprawozdan": IA[0].get("reportedCurrency")}
    gms = [num(r.get("grossProfit")) / num(r.get("totalRevenue")) for r in IA[:5] if num(r.get("grossProfit")) is not None and num(r.get("totalRevenue"))]
    f["gm5"] = sum(gms) / 5 if len(gms) == 5 else None
    f["gm_range_pp"] = (max(gms) - min(gms)) * 100 if len(gms) == 5 else None
    q = IQ[:4]
    f["gm_ttm"] = (sum(num(r.get("grossProfit")) for r in q) / sum(num(r.get("totalRevenue")) for r in q)) if len(q) == 4 and all(num(r.get("grossProfit")) is not None and num(r.get("totalRevenue")) for r in q) else None
    ro = []
    for i in range(min(5, len(IA), len(BA))):
        ebit = first(IA[i], "ebit", "operatingIncome")
        debt, cash = debt_cash(BA[i])
        eq = num(BA[i].get("totalShareholderEquity"))
        if None in (ebit, debt, cash, eq) or eq + debt - cash <= 0:
            continue
        ro.append(ebit * (1 - TAX_ROIC) / (eq + debt - cash))
    f["roic5"] = sum(ro) / 5 if len(ro) == 5 else None
    debt, cash = debt_cash(BA[0])
    ebit = first(IA[0], "ebit", "operatingIncome")
    ebitda = first(IA[0], "ebitda")
    if ebitda is None and ebit is not None and num(IA[0].get("depreciationAndAmortization")) is not None:
        ebitda = ebit + num(IA[0]["depreciationAndAmortization"])
    if debt is not None and cash is not None and ebitda:
        nd = debt - cash
        f["net_debt"] = nd
        f["nd_ebitda"] = nd / ebitda if ebitda > 0 else (-1.0 if nd <= 0 else None)
    else:
        f["nd_ebitda"] = None
    # Altman (Z dla USD; Z'' dla lekkich aktywami lub gdy kapitalizacja z ADR/innej waluty niewiarygodna)
    b = BA[0]
    ta, tl = num(b.get("totalAssets")), num(b.get("totalLiabilities"))
    wc = (num(b.get("totalCurrentAssets")) or 0) - (num(b.get("totalCurrentLiabilities")) or 0)
    re_, eq, sales = num(b.get("retainedEarnings")), num(b.get("totalShareholderEquity")), num(IA[0].get("totalRevenue"))
    ppe = num(b.get("propertyPlantEquipment")) or 0
    shares = num(b.get("commonStockSharesOutstanding"))
    z = None
    if ta and tl and None not in (re_, ebit, eq):
        z2 = 6.56 * wc / ta + 3.26 * re_ / ta + 6.72 * ebit / ta + 1.05 * eq / tl
        light = ppe / ta < 0.15
        use_z2 = light or f["waluta_sprawozdan"] != "USD" or not shares or not price
        if use_z2:
            z, f["altman_typ"], f["altman_prog"] = z2, "Z''", 2.60
        else:
            mve = price * shares
            z = 1.2 * wc / ta + 1.4 * re_ / ta + 3.3 * ebit / ta + 0.6 * mve / tl + sales / ta
            f["altman_typ"], f["altman_prog"] = "Z", 2.99
    f["altman"] = z
    f["beneish"] = beneish(IA, BA, CA_)
    return f


# ---------- bramki i punktacja ----------
def gate(cond):
    return "nie wiem" if cond is None else ("tak" if cond else "nie")


def gates(fd, pm, avail, usd_pln):
    g = {}
    fd = fd or {}
    gm5, gmt = fd.get("gm5"), fd.get("gm_ttm")
    g["H1"] = gate(None if gm5 is None or gmt is None else (gm5 > .40 and gmt > .40))
    g["H2"] = gate(None if fd.get("roic5") is None else fd["roic5"] > .15)
    g["H3"] = gate(None if fd.get("nd_ebitda") is None else fd["nd_ebitda"] < 1.5)
    az, bm = fd.get("altman"), fd.get("beneish")
    g["H4"] = gate(None if az is None or bm is None else (az > fd["altman_prog"] and bm < -1.78))
    g["H5"] = "nie wiem"  # kwalifikacyjne: subagenci / overrides "h5"
    g["H6"] = gate(None if not pm else pm["chg20"] <= -0.15)
    h7 = None
    if pm and avail is not None and pm.get("waluta") == "USD":
        h7 = None if pm.get("avg_dolar_vol_20") is None else (bool(avail) and pm["avg_dolar_vol_20"] >= 50e6)
    g["H7"] = gate(h7)
    return g


def pts_linear(x, lo, hi):  # lo->0 pkt, hi->3 pkt
    return max(0.0, min(3.0, 3 * (x - lo) / (hi - lo)))


def score(sym, fd, pm, slot, ov, h5_ok):
    fd = fd or {}
    s = {}
    parts = [pts_linear(fd["gm5"] * 100, 40, 50)] if fd.get("gm5") is not None else []
    if fd.get("roic5") is not None: parts.append(pts_linear(fd["roic5"] * 100, 15, 25))
    if fd.get("gm_range_pp") is not None: parts.append(pts_linear(-fd["gm_range_pp"], -10, -5))
    if fd.get("nd_ebitda") is not None: parts.append(pts_linear(-fd["nd_ebitda"], -1.5, 0))
    s["jakosc"] = sum(parts) / len(parts) if len(parts) == 4 else 0.0
    pe = ov.get("pe_percentile_5y")
    s["wycena"] = 0.0 if pe is None else pts_linear(-pe, -80, -20)
    s["rewizje"] = float(ov.get("rewizje_pkt", 0))
    s["ryzyko"] = float(RISK_PTS.get(sym, 0))
    drop = -(pm["chg20"] * 100) if pm else 0
    s["dyslokacja"] = 0.0 if drop < 25 else (3.0 if drop >= 40 else 1 + 1.99 * (drop - 25) / 15)
    if s["dyslokacja"] > 2 and not h5_ok:
        s["dyslokacja"] = 2.0  # głęboko tylko przy czystym H5
    ins = ov.get("insider_pkt", "NA" if sym in NO_FORM4 else 0)
    s["insiderzy"] = None if ins == "NA" else float(ins)
    s["wykonalnosc"] = float(slot["pkt"]) if slot else 0.0
    w = {k: v for k, v in WEIGHTS.items() if s[k] is not None}
    tot = sum(w.values())
    return round(sum(w[k] * s[k] / 3 for k in w) / tot * 100, 1), {k: (None if v is None else round(v, 2)) for k, v in s.items()}


def slot_calc(price, usd_amount, account, qccy, usd_pln):
    """D6: slot w USD; XTB ułamki, 0% prowizji, FX 0,5% dla instrumentu nie-USD; IKE całe akcje, 0,29% min 4 USD."""
    if not price:
        return None
    if account.startswith("XTB"):
        fx = 0.0 if qccy == "USD" else FX_XTB
        sh = math.floor(usd_amount / (price * (1 + fx)) * 1e4) / 1e4
        cost = sh * price * (1 + fx)
        pkt = 3 if fx == 0 else 2
        return {"konto": account, "akcje": sh, "koszt_usd": round(cost, 2), "prowizja_fx_usd": round(sh * price * fx, 2), "niewykorzystane_usd": round(usd_amount - cost, 2), "ulamki": True, "pkt": pkt}
    n = int(usd_amount // price)
    while n > 0 and n * price + max(4, .0029 * n * price) > usd_amount:
        n -= 1
    comm = max(4, .0029 * n * price) if n else 0
    unused = usd_amount - n * price - comm
    pkt = 0 if n <= 1 or unused / usd_amount > .30 else (3 if n >= 5 and unused / usd_amount < .05 else 2 if n >= 3 else 1)
    return {"konto": account, "akcje": n, "koszt_usd": round(n * price + comm, 2), "prowizja_fx_usd": round(comm, 2), "niewykorzystane_usd": round(unused, 2), "ulamki": False, "pkt": pkt}


def belka_scenarios(invest_pln, fx_pct):
    out = {}
    for r in (0.15, 0.08, -0.10, -0.20):
        gross = invest_pln * r - 2 * fx_pct * invest_pln
        tax = BELKA * max(gross, 0)
        out[f"{r:+.0%}"] = {"netto_pln": round(gross - tax, 0), "tarcza_pln_jesli_sa_zyski_do_odliczenia": round(BELKA * max(-gross, 0), 0)}
    return out


# ---------- portfel ----------
def portfolio_calc(cfg, rate):
    usd, eur = rate["usd"], rate["eur"]
    conv = {"PLN": 1.0, "USD": usd, "EUR": eur}
    expo, semi, tot = {}, 0.0, 0.0
    for p in cfg["pozycje"]:
        v = p["wartosc"] * conv[p["waluta_wartosci"]]
        expo[p["ticker"]] = expo.get(p["ticker"], 0) + v
        tot += v
        semi += v if p["sektor"] == "semi" else 0
    s = cfg["podsumowanie"]
    cash = s["wolne_usd"] * usd + s["wolne_eur_xtb"] * eur
    return {"ekspozycja_pln": {k: round(v) for k, v in expo.items()}, "akcje_pln": round(tot), "gotowka_pln": round(cash),
            "razem_policzone_pln": round(tot + cash), "semi_policzone_pln": round(semi),
            "razem_yaml_pln": s["wartosc_portfela_pln"], "semi_yaml_pln": s["wartosc_polprzewodnikow_pln"]}


def tax_basket(cfg, rate, target=10526.0):
    """Koszyk strat na XTB (nie IKE). XTB_PLN: partie_stratne_pln; EUR/USD: strata w walucie konta x kurs [ZAŁOŻENIE: bez historycznych kursów]."""
    conv = {"PLN": 1.0, "USD": rate["usd"], "EUR": rate["eur"]}
    cands = []
    for p in cfg["pozycje"]:
        if not p["konto"].startswith("XTB"):
            continue
        if "partie_stratne_pln" in p:
            loss = -p["partie_stratne_pln"]
        elif p["zysk_niezrealizowany"] < 0:
            loss = -p["zysk_niezrealizowany"] * conv[p["waluta_wartosci"]]
        else:
            continue
        val = p["wartosc"] * conv[p["waluta_wartosci"]]
        if val >= 2000:
            cands.append({"konto": p["konto"], "ticker": p["ticker"], "strata_pln": round(loss), "wartosc_pln": round(val), "semi": p["sektor"] == "semi"})
    cands.sort(key=lambda c: -c["strata_pln"])
    basket, acc = [], 0.0
    for c in cands:
        if acc >= target:
            break
        basket.append(c)
        acc += c["strata_pln"]
    return {"cel_pln": target, "tarcza_belki_pln": round(target * BELKA), "kandydaci": cands, "koszyk": basket, "suma_strat_koszyka_pln": round(acc),
            "wartosc_do_przekierowania_pln": sum(c["wartosc_pln"] for c in basket), "z_czego_semi_pln": sum(c["wartosc_pln"] for c in basket if c["semi"]),
            "uwaga": "Odkup tego samego waloru = odroczenie, nie oszczędność [ZAŁOŻENIE z części B]. Kryterium partii >=10% poniżej kosztu: [NIEZWERYFIKOWANE] (brak danych per partia)."}


def eff_bets(n):
    return n / (1 + (n - 1) * RHO)


# ---------- główny przebieg ----------
def main():
    # Workaround: bez klucza AV dane dostarcza build_overrides.py (Yahoo/FRED/NBP/SEC); odśwież raz dziennie
    if not AV_KEY and "--no-build" not in sys.argv:
        stale = not OVERRIDES.exists() or date.fromtimestamp(OVERRIDES.stat().st_mtime).isoformat() != TODAY
        if stale:
            import subprocess
            subprocess.run([sys.executable, str(ROOT / "scripts" / "build_overrides.py")], check=False)
    cfg = yaml.safe_load((ROOT / "config" / "portfolio.yaml").read_text())
    ov = load_overrides()
    S = cfg["podsumowanie"]
    rate = {"usd": cfg["kursy_bazowe"]["usd_pln"], "eur": cfg["kursy_bazowe"]["eur_pln"], "zrodlo": "portfolio.yaml [ZAŁOŻENIE]"}
    if ov.get("usd_pln"):
        rate.update(usd=ov["usd_pln"], eur=ov.get("eur_pln", rate["eur"]), zrodlo=ov.get("fx_zrodlo", "overrides"))
    else:
        fx = cached("fx_usdpln", lambda: av("CURRENCY_EXCHANGE_RATE", from_currency="USD", to_currency="PLN"), lambda x: "Realtime Currency Exchange Rate" in x)
        if fx:
            rate.update(usd=float(fx["Realtime Currency Exchange Rate"]["5. Exchange Rate"]), zrodlo="Alpha Vantage [PRZETESTOWANE]")
    pf = portfolio_calc(cfg, rate)
    total = pf["razem_yaml_pln"]  # baza udziałów = wartość z pliku (pole podsumowania)

    vix = ov.get("vix") or fetch_vix()
    # --- ceny: faza 1 (wszystkie), potem fundamenty od najgłębszego spadku ---
    prices, quotes, splits = {}, {}, {}
    bench = {}
    for sym in BENCH:
        bench[sym] = ov.get("bench", {}).get(sym) or price_metrics(daily(sym), None)
    for t in UNIVERSE:
        o = ov.get("prices", {}).get(t)
        if o:
            prices[t] = {"waluta": "USD", "zrodlo": "overrides", "gap_ost": None, "avg_dolar_vol_20": None, **o}
            continue
        sym = ov.get("av_symbol", {}).get(t) or AV_SYMBOL.get(t, t)
        sp = get_splits(sym)
        rows = daily(sym, sp)
        q = cached(f"quote_{sym}", lambda s=sym: av("GLOBAL_QUOTE", symbol=s), lambda x: x.get("Global Quote", {}).get("05. price"))
        qp = float(q["Global Quote"]["05. price"]) if q else None
        pm = price_metrics(rows, qp)
        if pm:
            pm.update(waluta="KRW" if t == "000660.KS" else "USD", zrodlo=f"AV {sym}", splity_sprawdzone=sp is not None)
        prices[t] = pm
    order = sorted(UNIVERSE, key=lambda t: (prices[t] or {}).get("chg20", 9))
    funds = {}
    for t in order:
        o = ov.get("fundamentals", {}).get(t)
        if o:
            funds[t] = {**o, "altman_prog": o.get("altman_prog", 2.99)}
            continue
        sym = ov.get("av_symbol", {}).get(t) or AV_SYMBOL.get(t, t)
        funds[t] = fundamentals(sym, (prices[t] or {}).get("cena"))

    # --- reżim D2 ---
    v = [x["vix"] for x in vix.values() if x]
    half = [t for t in UNIVERSE if prices[t] and prices[t]["chg20"] <= -.15]
    known = sum(1 for t in UNIVERSE if prices[t])
    if len(v) == 2 and min(v) > 25 and known and len(half) >= known / 2:
        regime = "A"
    elif len(v) == 2 and min(v) > 25:
        regime = "B (VIX>25, ale <połowa uniwersum -15%/20 sesji)"
    elif len(v) == 2 and max(v) < 20:
        regime = "C"
    elif len(v) == 2:
        regime = "B"
    else:
        regime = "nie wiem (brak 2 źródeł VIX) -> traktuj jak B"
    contradictions = []
    if len(v) == 2 and abs(v[0] - v[1]) > 1.0:
        contradictions.append(f"VIX: źródła różnią się o {abs(v[0]-v[1]):.1f} pkt")

    # --- bramki + punktacja ---
    acct = S["konto_dla_7000_usd"]
    slot_usd = S["wolne_usd"] / S["liczba_slotow_na_7000_usd"]
    rows_out, avail_ov = [], ov.get("dostepnosc", {})
    held = set(cfg_t["ticker"] for cfg_t in cfg["pozycje"] if cfg_t["konto"].startswith("XTB"))
    for t, seg in UNIVERSE.items():
        pm, fd = prices[t], funds[t]
        avail = avail_ov.get(t, True if t in held else None)  # H7: dostępność musi potwierdzić użytkownik
        g = gates(fd, pm, avail, rate["usd"])
        o = ov.get("scoring", {}).get(t, {})
        if o.get("h5") in ("ok", "fail"):
            g["H5"] = "tak" if o["h5"] == "ok" else "nie"
        qccy = QUOTE_CCY.get(t, "USD")
        slot = slot_calc(pm["cena"], slot_usd, acct, qccy, rate["usd"]) if pm and pm.get("waluta") == "USD" else None
        if g["H7"] == "tak" and slot and not slot["ulamki"] and slot["akcje"] < 3:
            g["H7"] = "nie"
        sc, parts = score(t, fd, pm, slot, o, g["H5"] == "tak")
        if not pm:
            sc = None  # brak cen = brak punktacji (nie wiem)
        quant = [g[k] for k in ("H1", "H2", "H3", "H4", "H6", "H7")]
        qual_only = [g[k] for k in ("H1", "H2", "H3", "H4", "H7")]
        expo = pf["ekspozycja_pln"].get(t, 0)
        usd_cap = 0.15 * total - expo
        if "nie" in quant or "nie wiem" in quant:
            dec = "watchlista" if all(x == "tak" for x in qual_only) else ("pomiń/nie wiem" if "nie wiem" in quant else "pomiń")
        elif g["H5"] == "nie":
            dec = "pomiń (H5)"
        elif g["H5"] == "nie wiem":
            dec = "kandydat ilościowy, czeka na H5"
        else:
            dec = "kandydat" if sc >= 70 else ("obserwacja" if sc >= 50 else "pomiń")
        if dec.startswith("kandydat") and regime[0] != "A":
            dec += " (silnik dyslokacji wstrzymany: reżim " + regime[0] + ")"
        rows_out.append({"ticker": t, "segment": seg, "cena": pm and round(pm["cena"], 2), "chg20_pct": pm and round(pm["chg20"] * 100, 1),
                         "od_ema50_pct": pm and pm.get("od_ema50") is not None and round(pm["od_ema50"] * 100, 1), "gap_ost_pct": pm and pm.get("gap_ost") is not None and round(pm["gap_ost"] * 100, 1),
                         "bramki": g, "fundamenty": fd, "punkty": parts, "wynik_D4": sc, "decyzja": dec, "w_portfelu": expo > 0,
                         "ekspozycja_pln": expo, "udzial_pct": round(expo / total * 100, 2), "zapas_do_15pct_pln": round(usd_cap),
                         "slot": slot, "belka_netto_slot": belka_scenarios(slot_usd * rate["usd"], 0 if qccy == "USD" else FX_XTB) if (slot and acct.startswith("XTB")) else None})
    rank_pool = [r for r in rows_out if r["cena"] and r["decyzja"] != "pomiń/nie wiem"]
    rank_pool.sort(key=lambda r: -(r["wynik_D4"] or 0))
    slot_pln = slot_usd * rate["usd"]
    rankA = [r["ticker"] for r in rank_pool if not r["w_portfelu"]][:5]
    rankB = [r["ticker"] for r in rank_pool if r["zapas_do_15pct_pln"] >= slot_pln][:5]

    # --- D5 + warianty gotówki ---
    semi_t = pf["semi_policzone_pln"]
    n_semi = len({p["ticker"] for p in cfg["pozycje"] if p["sektor"] == "semi"})
    prog = S["prog_koncentracji_ai_semi_pct"] / 100
    semi_yaml = S["wartosc_polprzewodnikow_pln"]
    variants = {}
    for name, add, newmoney in [("1 slot", slot_pln, 0), ("2 sloty (7 000 USD)", 2 * slot_pln, 0), ("2 sloty + 10 000 PLN", 2 * slot_pln + S["planowana_gotowka_za_2_tyg_pln"], S["planowana_gotowka_za_2_tyg_pln"])]:
        share = (semi_yaml + add) / (total + newmoney)
        variants[name] = {"kwota_pln": round(add), "udzial_semi_po_pct": round(share * 100, 1), "powyzej_progu": share > prog}
    max_semi_add = prog * total - semi_yaml
    max_semi_add_new = prog * (total + S["planowana_gotowka_za_2_tyg_pln"]) - semi_yaml
    d5 = {"semi_dzis_pct": round(semi_yaml / total * 100, 2), "prog_pct": prog * 100, "n_semi_pozycji": n_semi,
          "efektywna_liczba_zakladow_dzis": round(eff_bets(n_semi), 2), "efektywna_po_dodaniu_1": round(eff_bets(n_semi + 1), 2),
          "max_nowych_semi_do_progu_pln": round(max_semi_add), "max_nowych_semi_do_progu_z_10k_pln": round(max_semi_add_new), "warianty": variants,
          "rho": RHO}
    basket = tax_basket(cfg, rate)
    basket["semi_po_sprzedazy_koszyka_i_odkupie_innego_semi_pct"] = d5["semi_dzis_pct"]
    basket["uwaga_koncentracja"] = "Rotacja semi->semi nie zmienia udziału semi; sprzedaż GOOGL i zakup semi zwiększa udział."

    out = {"data": TODAY, "rezim": regime, "vix": vix, "sprzecznosci": contradictions, "kursy": rate, "benchmarki": bench,
           "portfel": pf, "d5": d5, "spolki": rows_out, "ranking_A_spoza_portfela": rankA, "ranking_B_z_zapasem_15pct": rankB,
           "koszyk_strat_xtb": basket, "wywolania_av": CALLS["n"], "bledy": CALLS["errors"][:30], "klucz_av": bool(AV_KEY)}
    (ROOT / "data").mkdir(exist_ok=True)
    (ROOT / "data" / "screen_latest.json").write_text(json.dumps(out, indent=1, ensure_ascii=False, default=str))
    (ROOT / "data" / "screen_summary.md").write_text(summary(out, ov))


def f1(x, spec=".1f"):
    return "?" if x is None or x is False else format(x, spec)


def summary(o, ov):
    L = [f"# Screen {o['data']} (pełne dane: data/screen_latest.json)", ""]
    vx = {k: (v and v["vix"]) for k, v in o["vix"].items()} if isinstance(o["vix"], dict) else o["vix"]
    L += [f"**Reżim:** {o['rezim']}  |  VIX: {vx}  [{'PRZETESTOWANE' if all(vx.values()) else 'NIEZWERYFIKOWANE: brak danych'}]"]
    b = o["benchmarki"]
    L += ["Sektor/S&P (20 sesji): " + ", ".join(f"{k} {f1(v and v['chg20'] * 100)}%" for k, v in b.items()) + "  (SPY = proxy S&P 500 [ZAŁOŻENIE])"]
    L += [f"USD/PLN {o['kursy']['usd']:.4f} ({o['kursy']['zrodlo']}); wywołania AV: {o['wywolania_av']}; klucz AV: {'tak' if o['klucz_av'] else 'BRAK'}"]
    if o["sprzecznosci"] or o["bledy"]:
        L += ["Sprzeczności/błędy: " + "; ".join(o["sprzecznosci"] + o["bledy"][:3])[:300]]
    L += ["", "| Ticker | Cena | 20s % | H1 | H2 | H3 | H4 | H5 | H6 | H7 | D4 | Decyzja |", "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    ab = {"tak": "T", "nie": "N", "nie wiem": "?"}
    for r in sorted(o["spolki"], key=lambda r: -(r["wynik_D4"] or 0)):
        g = r["bramki"]
        L.append(f"| {r['ticker']} | {f1(r['cena'], '.2f')} | {f1(r['chg20_pct'])} | " + " | ".join(ab[g[k]] for k in ("H1", "H2", "H3", "H4", "H5", "H6", "H7")) + f" | {f1(r['wynik_D4'])} | {r['decyzja'][:42]} |")
    L += ["", "T=tak, N=nie, ?=nie wiem (=nie przechodzi). H5 wymaga subagentów lub overrides. Punkty D4 bez danych (wycena, rewizje, insiderzy) = 0 [ZAŁOŻENIE].", ""]
    L += [f"Ranking A (spoza portfela): {', '.join(o['ranking_A_spoza_portfela']) or 'brak danych'}", f"Ranking B (zapas do 15% >= slot): {', '.join(o['ranking_B_z_zapasem_15pct']) or 'brak danych'}", ""]
    d, p = o["d5"], o["portfel"]
    L += [f"**D5:** semi dziś {d['semi_dzis_pct']}% (próg {d['prog_pct']}%); {d['n_semi_pozycji']} spółek semi = {d['efektywna_liczba_zakladow_dzis']} zakładu przy rho={d['rho']} [ZAŁOŻENIE].",
          f"Zapas do progu: {d['max_nowych_semi_do_progu_pln']} PLN nowych semi ({d['max_nowych_semi_do_progu_z_10k_pln']} z +10 000 PLN)."]
    for k, v in d["warianty"].items():
        L.append(f"- {k}: {v['kwota_pln']} PLN -> semi {v['udzial_semi_po_pct']}%{' (POWYŻEJ PROGU)' if v['powyzej_progu'] else ''}")
    L += [f"Kontrola: portfel z pozycji+gotówki {p['razem_policzone_pln']} vs yaml {p['razem_yaml_pln']}; semi {p['semi_policzone_pln']} vs {p['semi_yaml_pln']} PLN [PRZETESTOWANE].", ""]
    big = sorted(p["ekspozycja_pln"].items(), key=lambda kv: -kv[1])[:5]
    L += ["Największe ekspozycje (limit 15% = " + str(round(0.15 * p["razem_yaml_pln"])) + " PLN): " + ", ".join(f"{k} {v / p['razem_yaml_pln'] * 100:.1f}%" for k, v in big), ""]
    s0 = next((r for r in o["spolki"] if r["slot"]), None)
    if s0:
        L += [f"Slot ({s0['slot']['konto']}): ułamki={'tak' if s0['slot']['ulamki'] else 'nie'}; przykład {s0['ticker']}: {s0['slot']['akcje']} akcji, koszt {s0['slot']['koszt_usd']} USD, prowizja/FX {s0['slot']['prowizja_fx_usd']} USD, wolne {s0['slot']['niewykorzystane_usd']} USD [PRZETESTOWANE]"]
        if s0["belka_netto_slot"]:
            L += ["Belka 19% (netto PLN dla slotu, bez tarczy): " + ", ".join(f"{k}: {v['netto_pln']:.0f}" for k, v in s0["belka_netto_slot"].items())]
    k = o["koszyk_strat_xtb"]
    L += ["", f"**Koszyk strat XTB** (cel {k['cel_pln']:.0f} PLN straty => tarcza ~{k['tarcza_belki_pln']} PLN Belki) [ZAŁOŻENIE: cel z config]:"]
    for c in k["koszyk"]:
        L.append(f"- {c['konto']} {c['ticker']}: strata {c['strata_pln']} PLN, wartość {c['wartosc_pln']} PLN{' (semi)' if c['semi'] else ''}")
    L += [f"Suma {k['suma_strat_koszyka_pln']} PLN; do przekierowania {k['wartosc_do_przekierowania_pln']} PLN (w tym semi {k['z_czego_semi_pln']}). {k['uwaga']}", k["uwaga_koncentracja"], ""]
    L += ["**Opcja zerowa (nie robić nic):** zawsze w rankingu; koszt = niezrealizowana strata podatkowa do 31.12 i niewykorzystana tarcza ~2 000 PLN [ZAŁOŻENIE].",
          "Wyjście: EMA50 lub 60 dni (co pierwsze), bez sztywnego stop-lossu (D7)."]
    L = L[:100]
    return "\n".join(L) + "\n"


if __name__ == "__main__":
    sys.exit(main())
