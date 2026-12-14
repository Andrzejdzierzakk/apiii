#!/usr/bin/env python3
"""Warstwa potwierdzenia Quant dla finalistów (bez ciężkiego ML).

1. Beta i residual momentum (OLS 60/120 sesji vs SMH i SPY), korelacja krocząca 20d vs 120d.
2. SUE: sezonowy (EPS_q - EPS_q-4)/odch. std. z SEC XBRL + niespodzianki vs konsensus (Yahoo).
3. Opcje (yfinance): Put/Call OI, średnia IV ATM, skew (IV put ~7,5% OTM - IV call ~7,5% OTM), IV/RV.
4. Lazy Prices: cosinus TF dwóch ostatnich raportów tego samego typu (EDGAR) + nowe zdania z ryzykiem.
5. Form 144 (EDGAR): planowane sprzedaże insiderów 30/90 dni.

Użycie: python scripts/quant_osint_confirm.py AMAT LRCX AMD ASML
"""
import html
import json
import math
import re
import sys
import time
from collections import Counter
from datetime import date, timedelta
from pathlib import Path

import pandas as pd
import requests
import yfinance as yf

ROOT = Path(__file__).resolve().parent.parent
TODAY = date.today()
CACHE = ROOT / "data" / "cache" / TODAY.isoformat()
CACHE.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(Path(__file__).resolve().parent))
try:
    import sec_edgar  # edgartools; brak → stare parsery
except ImportError:
    sec_edgar = None
UA = {"User-Agent": "semi-screener research bot (contact: n/a)"}
RISK = ["export", "tariff", "delay", "weakness", "inventory", "lawsuit", "impairment", "customer concentration",
        "china", "restriction", "license", "sanction", "material weakness", "investigation"]


def sec(url, binary=False):
    f = CACHE / ("sec_" + re.sub(r"[^A-Za-z0-9]", "_", url)[-120:])
    if f.exists():
        return f.read_text()
    time.sleep(0.15)
    r = requests.get(url, headers=UA, timeout=60)
    r.raise_for_status()
    f.write_text(r.text)
    return r.text


# ---------- 1. beta / residual ----------
def closes(tickers):
    f = CACHE / "quant_prices.pkl"
    if f.exists():
        d = pd.read_pickle(f)
    else:
        d = yf.download(tickers, period="2y", progress=False, auto_adjust=True)["Close"]
        d.to_pickle(f)
    d.index = pd.to_datetime(d.index).date
    return d[[i < TODAY for i in d.index]]  # tylko zamknięte sesje


def ols(y, x):
    mx, my = x.mean(), y.mean()
    b = ((x - mx) * (y - my)).sum() / ((x - mx) ** 2).sum()
    a = my - b * mx
    res = y - (a + b * x)
    r2 = 1 - (res ** 2).sum() / ((y - my) ** 2).sum()
    return a, b, r2


def beta_block(px, t):
    r = px.pct_change().dropna()
    out = {}
    for bench in ("SMH", "SPY"):
        for n in (60, 120):
            a, b, r2 = ols(r[t][-n:], r[bench][-n:])
            out[f"beta_{bench}_{n}"] = round(b, 2)
            out[f"r2_{bench}_{n}"] = round(r2, 2)
    # residual 20d: beta/alfa z 120 sesji PRZED ostatnimi 20 (bez zanieczyszczenia oknem testu)
    est = r.iloc[-140:-20]
    a, b, _ = ols(est[t], est["SMH"])
    last = r.iloc[-20:]
    act = float((1 + last[t]).prod() - 1)
    smh = float((1 + last["SMH"]).prod() - 1)
    exp = (1 + a) ** 20 * (1 + b * smh) - 1 if False else a * 20 + b * smh
    out.update({"zwrot_20d": round(act, 4), "smh_20d": round(smh, 4), "oczekiwany_20d_z_bety": round(exp, 4),
                "residual_20d_vs_SMH": round(act - exp, 4), "beta_est_120_przed": round(b, 2)})
    out["corr_20d"] = round(float(r[t][-20:].corr(r["SMH"][-20:])), 2)
    out["corr_120d"] = round(float(r[t][-120:].corr(r["SMH"][-120:])), 2)
    out["zmiennosc_20d"] = round(float(r[t][-20:].std() * math.sqrt(252)), 3)
    out["charakter_spadku"] = ("specyficzny dla spółki" if out["residual_20d_vs_SMH"] < -0.05 and out["corr_20d"] < out["corr_120d"] - 0.1
                               else "systemowy (sektor)" if abs(out["residual_20d_vs_SMH"]) <= 0.05 else
                               "gorzej niż sektor" if out["residual_20d_vs_SMH"] < 0 else "lepiej niż sektor")
    return out


# ---------- 2. SUE ----------
def cik_of(t):
    f = CACHE / "sec_tickers.json"
    m = json.loads(f.read_text()) if f.exists() else {v["ticker"]: v["cik_str"] for v in json.loads(sec("https://www.sec.gov/files/company_tickers.json")).values()}
    return m.get(t)


def sue_block(t):
    out = {}
    try:
        eh = yf.Ticker(t).earnings_history
        rows = [{"kw": str(i.date()) if hasattr(i, "date") else str(i), "eps": float(r["epsActual"]), "est": float(r["epsEstimate"]), "surprise_pct": float(r["surprisePercent"])} for i, r in eh.iterrows()]
        out["niespodzianki_yahoo"] = rows
        s = [r["surprise_pct"] for r in rows]
        out["trend_niespodzianek"] = "słabnie" if len(s) >= 3 and s[-1] < s[0] else "rośnie" if len(s) >= 3 and s[-1] > s[0] else "?"
    except Exception as e:  # noqa: BLE001
        out["yahoo_blad"] = str(e)[:80]
    cik = cik_of(t)
    if not cik:
        out["sue_sezonowy"] = None
        out["sue_uwaga"] = "brak w SEC XBRL (emitent zagraniczny) [NIEZWERYFIKOWANE]"
        return out
    try:
        j = json.loads(sec(f"https://data.sec.gov/api/xbrl/companyfacts/CIK{cik:010d}.json"))
        e = j["facts"]["us-gaap"]["EarningsPerShareDiluted"]["units"]["USD/shares"]
        q = {}
        for x in e:
            fr = x.get("frame", "")
            if re.fullmatch(r"CY\d{4}Q\d", fr):
                q[fr] = x["val"]
        keys = sorted(q)
        diffs = []
        for k in keys:
            y, n = int(k[2:6]), int(k[-1])
            prev = f"CY{y - 1}Q{n}"
            if prev in q:
                diffs.append((k, q[k] - q[prev]))
        if len(diffs) >= 5:
            sd = pd.Series([d for _, d in diffs[:-1]]).std()
            out["sue_seria"] = [{"kw": k, "dEPS_rr": round(d, 3), "SUE": round(d / sd, 2) if sd else None} for k, d in diffs[-8:]]
            out["sue_ostatni"] = out["sue_seria"][-1]["SUE"]
            last4 = [x["SUE"] for x in out["sue_seria"][-4:] if x["SUE"] is not None]
            out["sue_trend"] = "rośnie" if len(last4) >= 2 and last4[-1] > last4[0] else "słabnie" if len(last4) >= 2 else "?"
        else:
            out["sue_ostatni"] = None
            out["sue_uwaga"] = f"za mało kwartałów z ramką XBRL ({len(diffs)})"
    except Exception as e:  # noqa: BLE001
        out["sue_blad"] = str(e)[:80]
    return out


# ---------- 3. opcje ----------
def iv_near(df, target):
    d = df[(df["openInterest"] > 0) & (df["impliedVolatility"] > 0.01) & (df["bid"] > 0)]
    if not len(d):
        return None
    i = (d["strike"] - target).abs().idxmin()
    return float(d.loc[i, "impliedVolatility"])


def options_block(t, spot, rv20):
    tk = yf.Ticker(t)
    exps = list(tk.options)
    if not exps:
        return {"blad": "brak opcji w USA [NIEZWERYFIKOWANE]"}
    dec = [e for e in exps if e.startswith("2026-12")]
    jan = [e for e in exps if e.startswith("2027-01")]
    pick = []
    if dec:
        pick.append(("grudzien_opex", "2026-12-18" if "2026-12-18" in dec else dec[0]))
    if jan:
        mo = [e for e in jan if 15 <= int(e[-2:]) <= 21]  # miesięczne (3. piątek)
        pick.append(("styczen", mo[0] if mo else jan[-1]))
    out = {"spot": round(spot, 2)}
    for name, e in pick:
        c = tk.option_chain(e)
        coi, poi = float(c.calls["openInterest"].fillna(0).sum()), float(c.puts["openInterest"].fillna(0).sum())
        cv, pv = float(c.calls["volume"].fillna(0).sum()), float(c.puts["volume"].fillna(0).sum())
        atm = [iv_near(c.calls, spot), iv_near(c.puts, spot)]
        atm = [x for x in atm if x]
        put_otm, call_otm = iv_near(c.puts, spot * 0.925), iv_near(c.calls, spot * 1.075)
        iv = sum(atm) / len(atm) if atm else None
        out[name] = {"wygasniecie": e, "pc_oi": round(poi / coi, 2) if coi else None, "pc_vol": round(pv / cv, 2) if cv else None,
                     "iv_atm": round(iv, 3) if iv else None, "skew_put_minus_call": round(put_otm - call_otm, 3) if put_otm and call_otm else None,
                     "iv_do_rv20": round(iv / rv20, 2) if iv and rv20 else None, "oi_call": int(coi), "oi_put": int(poi)}
    j = out.get("styczen") or out.get("grudzien_opex") or {}
    pc, sk, ivr = j.get("pc_oi"), j.get("skew_put_minus_call"), j.get("iv_do_rv20")
    if pc is None or sk is None:
        out["odczyt"] = "nie wiem"
    elif pc > 1.2 and sk > 0.08:
        out["odczyt"] = "panika (drogie puty, przewaga putów)"
    elif pc < 0.7 and sk < 0.03:
        out["odczyt"] = "spokój/samozadowolenie (tanie puty)"
    else:
        out["odczyt"] = "umiarkowany strach"
    out["uwaga"] = "IV z Yahoo dla opcji o niskiej płynności bywa zaszumiona [ZAŁOŻENIE: filtr OI>0, bid>0]"
    return out


# ---------- 4. Lazy Prices ----------
def doc_text(cik, acc, doc):
    raw = sec(f"https://www.sec.gov/Archives/edgar/data/{cik}/{acc.replace('-', '')}/{doc}")
    raw = re.sub(r"(?is)<(script|style|ix:header).*?</\1>", " ", raw)
    txt = html.unescape(re.sub(r"(?s)<[^>]+>", " ", raw))
    return re.sub(r"\s+", " ", txt)


def tf(text):
    return Counter(w for w in re.findall(r"[a-z]{3,}", text.lower()))


def cosine(a, b):
    num = sum(a[k] * b.get(k, 0) for k in a)
    return num / (math.sqrt(sum(v * v for v in a.values())) * math.sqrt(sum(v * v for v in b.values())))


def risk_density(text):
    low = text.lower()
    n = max(len(low.split()), 1)
    return {w: round(low.count(w) / n * 10000, 2) for w in RISK}


def lazy_block(t):
    cik = cik_of(t)
    if not cik:
        return {"blad": "brak CIK [NIEZWERYFIKOWANE]"}
    sub = json.loads(sec(f"https://data.sec.gov/submissions/CIK{cik:010d}.json"))["filings"]["recent"]
    forms = list(zip(sub["form"], sub["filingDate"], sub["accessionNumber"], sub["primaryDocument"]))
    rep = [f for f in forms if f[0] in ("10-Q", "10-K", "20-F")]
    if len(rep) < 2:
        return {"blad": "mniej niż 2 raporty"}
    latest = rep[0]
    same = [f for f in rep[1:] if f[0] == latest[0]]
    prev = same[0] if same else rep[1]
    ra, rb = (sec_edgar.risk_factors(latest[2], CACHE), sec_edgar.risk_factors(prev[2], CACHE)) if sec_edgar else (None, None)
    zrodlo = "Item 1A (edgartools)" if ra and rb else "pełny dokument (regex HTML)"
    a, b = (ra, rb) if ra and rb else (doc_text(cik, latest[2], latest[3]), doc_text(cik, prev[2], prev[3]))
    sim = cosine(tf(a), tf(b))
    sa = set(s.strip() for s in re.split(r"(?<=[.;])\s+", a) if 60 < len(s) < 700)
    sb = set(s.strip() for s in re.split(r"(?<=[.;])\s+", b) if 60 < len(s) < 700)
    new = sa - sb
    scored = []
    for s in new:
        lo = s.lower()
        hits = [w for w in RISK if w in lo]
        if hits and not re.search(r"\d{1,3},\d{3}", s):  # pomijamy wiersze tabel liczbowych
            scored.append((len(hits), hits, s))
    scored.sort(key=lambda x: (-x[0], len(x[2])))
    da, db = risk_density(a), risk_density(b)
    delta = {w: round(da[w] - db[w], 2) for w in RISK if abs(da[w] - db[w]) >= 0.3}
    return {"tekst": zrodlo, "najnowszy": f"{latest[0]} {latest[1]}", "porownanie_z": f"{prev[0]} {prev[1]}", "cosinus": round(sim, 4),
            "udzial_nowych_zdan": round(len(new) / max(len(sa), 1), 3), "nowe_zdania_z_ryzykiem": len(scored),
            "zmiana_gestosci_slow_ryzyka_na_10k": delta, "top3_nowe_ryzyka": [{"slowa": h, "zdanie": s[:400]} for _, h, s in scored[:3]]}


# ---------- 5. Form 144 ----------
def form144_block(t):
    cik = cik_of(t)
    if not cik:
        return {"blad": "brak CIK (emitent zagraniczny) [NIEZWERYFIKOWANE]"}
    sub = json.loads(sec(f"https://data.sec.gov/submissions/CIK{cik:010d}.json"))["filings"]["recent"]
    rows = []
    for f, d, acc in zip(sub["form"], sub["filingDate"], sub["accessionNumber"]):
        if f == "144" and d >= (TODAY - timedelta(days=90)).isoformat():
            ed = sec_edgar.form144(acc, CACHE) if sec_edgar else None
            if ed is not None:
                rows.append({"data": d, **ed})
                continue
            try:
                x = sec(f"https://www.sec.gov/Archives/edgar/data/{cik}/{acc.replace('-', '')}/primary_doc.xml")
            except Exception:  # noqa: BLE001
                continue
            v = re.search(r"<aggregateMarketValue>([\d.]+)</aggregateMarketValue>", x)
            who = re.search(r"<nameOfPersonForWhoseAccountTheSecuritiesAreToBeSold>(.*?)</", x)
            rows.append({"data": d, "osoba": who and who.group(1), "wartosc_usd": float(v.group(1)) if v else None})
    d30 = (TODAY - timedelta(days=30)).isoformat()
    return {"liczba_90d": len(rows), "liczba_30d": sum(1 for r in rows if r["data"] >= d30),
            "wartosc_30d_usd": round(sum(r["wartosc_usd"] or 0 for r in rows if r["data"] >= d30)),
            "wartosc_90d_usd": round(sum(r["wartosc_usd"] or 0 for r in rows)), "ostatnie": rows[:5]}


def main():
    fin = sys.argv[1:] or ["AMAT", "LRCX", "AMD", "ASML"]
    px = closes(fin + ["SMH", "SPY"])
    out = {"data": TODAY.isoformat(), "sesja_ostatnia": str(px.index[-1]), "finalisci": fin, "spolki": {}, "obejscia": []}
    for t in fin:
        res = {}
        for name, fn in (("beta", lambda: beta_block(px, t)), ("sue", lambda: sue_block(t)),
                         ("lazy_prices", lambda: lazy_block(t)), ("form144", lambda: form144_block(t))):
            try:
                res[name] = fn()
            except Exception as e:  # noqa: BLE001
                res[name] = {"blad": f"{type(e).__name__}: {str(e)[:100]}"}
                out["obejscia"].append(f"{t} {name}: {type(e).__name__}")
        try:
            spot = float(yf.Ticker(t).fast_info["last_price"])
            res["opcje"] = options_block(t, spot, res["beta"].get("zmiennosc_20d"))
        except Exception as e:  # noqa: BLE001
            res["opcje"] = {"blad": f"{type(e).__name__}: {str(e)[:100]}"}
        out["spolki"][t] = res
        print(t, "ok", file=sys.stderr)
    (ROOT / "data" / "quant_confirm.json").write_text(json.dumps(out, indent=1, ensure_ascii=False, default=str))
    (ROOT / "data" / "quant_confirm_summary.md").write_text(summary(out))
    print((ROOT / "data" / "quant_confirm_summary.md").read_text())


def pct(x):
    return "?" if x is None else f"{x * 100:+.1f}%"


def summary(o):
    L = [f"# Quant confirm {o['data']} (ostatnia zamknięta sesja {o['sesja_ostatnia']}) — dane: data/quant_confirm.json", ""]
    L += ["| Spółka | β SMH 60/120 | Ret 20d | Oczek. z β | Residual 20d | Corr 20/120 | Charakter |", "|---|---|---|---|---|---|---|"]
    for t, r in o["spolki"].items():
        b = r["beta"]
        if "blad" in b:
            L.append(f"| {t} | ? | ? | ? | ? | ? | {b['blad']} |")
            continue
        L.append(f"| {t} | {b['beta_SMH_60']}/{b['beta_SMH_120']} | {pct(b['zwrot_20d'])} | {pct(b['oczekiwany_20d_z_bety'])} | {pct(b['residual_20d_vs_SMH'])} | {b['corr_20d']}/{b['corr_120d']} | {b['charakter_spadku']} |")
    L += ["", "| Spółka | SUE ost. | SUE trend | Niespodzianki Yahoo (%) | Opcje: P/C OI | IV ATM | Skew P−C | IV/RV20 | Odczyt | Form 144 30d/90d (USD) |", "|---|---|---|---|---|---|---|---|---|---|"]
    for t, r in o["spolki"].items():
        s, op, f4 = r["sue"], r["opcje"], r["form144"]
        sp = ", ".join(f"{x['surprise_pct'] * 100:.1f}" for x in s.get("niespodzianki_yahoo", [])) or "?"
        j = op.get("styczen") or op.get("grudzien_opex") or {}
        L.append(f"| {t} | {s.get('sue_ostatni', '?')} | {s.get('sue_trend', s.get('trend_niespodzianek', '?'))} | {sp} | {j.get('pc_oi', '?')} | {j.get('iv_atm', '?')} | {j.get('skew_put_minus_call', '?')} | {j.get('iv_do_rv20', '?')} | {op.get('odczyt', op.get('blad', '?'))} | "
                 + (f"{f4.get('wartosc_30d_usd', '?'):,} / {f4.get('wartosc_90d_usd', '?'):,}".replace(",", " ") if "blad" not in f4 else "N/A") + " |")
    L += ["", "## Lazy Prices (EDGAR)"]
    for t, r in o["spolki"].items():
        lp = r["lazy_prices"]
        if "blad" in lp:
            L.append(f"- {t}: {lp['blad']}")
            continue
        L.append(f"- **{t}**: {lp['najnowszy']} vs {lp['porownanie_z']}; cosinus {lp['cosinus']}; nowe zdania {pct(lp['udzial_nowych_zdan'])}; zdania z ryzykiem {lp['nowe_zdania_z_ryzykiem']}; Δ gęstości/10k słów: {lp['zmiana_gestosci_slow_ryzyka_na_10k']}")
        for x in lp["top3_nowe_ryzyka"]:
            L.append(f"  - [{', '.join(x['slowa'])}] {x['zdanie'][:220]}")
    if o["obejscia"]:
        L += ["", "Błędy/obejścia: " + "; ".join(o["obejscia"])]
    return "\n".join(L[:80]) + "\n"


if __name__ == "__main__":
    main()
