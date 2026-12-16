#!/usr/bin/env python3
"""B/M v2: poprawiona kapitalizacja (bez zaglądania w przyszłość przez splity).

Błąd w v1: cena adjclose z Yahoo jest korygowana o PÓŹNIEJSZE splity, a liczba akcji z XBRL pochodzi z grudnia t.
Spółki, które się potem podzieliły (zwycięzcy), dostawały zaniżoną kapitalizację i trafiały do Q5 (wysokie B/M).

Poprawka: kapitalizacja = close(czerwiec t+1, skorygowany o splity) * iloczyn_splitów_po_grudniu_t * akcje(grudzień t),
czyli cena w jednostkach akcji z daty bilansu. Zwroty z adjclose (zwrot całkowity).

Wariant z filtrem: cena nominalna w czerwcu >= 5 USD i kapitalizacja >= 100 mln USD.
Użycie: python3 -I scripts/bm_test_v2.py > /tmp/bm2.log 2>&1
"""
import json
import math
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bm_test_20y as m  # noqa: E402
import boot as bootmod  # noqa: E402
import mde as mdemod  # noqa: E402

ROOT = m.ROOT
EV_DIR = m.CACHE / "yahoo_monthly_ev"
MIN_PRICE, MIN_MCAP = 5.0, 100e6
SUBPERIODS = {"2009-2019": (2009, 2019), "2020-2026": (2020, 2026)}


def load_ev(ticker):
    f = EV_DIR / f"{ticker}.json"
    if not f.exists() or f.stat().st_size < 50:
        return None
    try:
        r = json.loads(f.read_text(encoding="utf-8"))["chart"]["result"][0]
        ts = r["timestamp"]
        close = r["indicators"]["quote"][0]["close"]
        adj = r["indicators"]["adjclose"][0]["adjclose"]
        vol = r["indicators"]["quote"][0]["volume"]
    except (KeyError, IndexError, TypeError, json.JSONDecodeError):
        return None
    splits = []
    for v in (r.get("events", {}).get("splits", {}) or {}).values():
        try:
            splits.append((int(v["date"]), float(v["numerator"]) / float(v["denominator"])))
        except (KeyError, ValueError, ZeroDivisionError):
            continue
    mon = {}
    for t, c, a, vv in zip(ts, close, adj, vol):
        if c is None or a is None:
            continue
        dt = datetime.fromtimestamp(t, tz=timezone.utc)
        mon[(dt.year, dt.month)] = (float(c), float(a), float(vv or 0))
    return {"mon": mon, "splits": sorted(splits)}


def split_factor_after(splits, year, month=12, day=31):
    """Iloczyn stosunków splitów, które nastąpiły PO KOŃCU dnia (year, month, day) (UTC).
    Poprawka 16.12: wcześniej granicą był początek dnia, więc split z tego dnia (np. 30.06 przed zamknięciem)
    był błędnie mnożony. Teraz: ts >= początek następnego dnia. Wywołania z miesięczną świecą podają ostatni dzień miesiąca."""
    cutoff = int((datetime(year, month, day, tzinfo=timezone.utc) + timedelta(days=1)).timestamp())
    f = 1.0
    for ts, ratio in splits:
        if ts >= cutoff:
            f *= ratio
    return f


def stats(series):
    flat = [x for s in series for x in s]
    if len(flat) < 6:
        return None
    mu = sum(flat) / len(flat)
    sd = math.sqrt(sum((x - mu) ** 2 for x in flat) / (len(flat) - 1))
    yearly = [sum(s) / len(s) for s in series if s]
    ym = sum(yearly) / len(yearly)
    ys = math.sqrt(sum((x - ym) ** 2 for x in yearly) / (len(yearly) - 1)) if len(yearly) > 1 else 0
    t_roczny = round(ym / (ys / math.sqrt(len(yearly))), 2) if ys > 0 else None
    prog = mdemod.t_crit_5pct(len(yearly) - 1) if len(yearly) > 1 else None
    bt = bootmod.boot_mean(yearly, blok_lat=1)
    return {"miesiecy": len(flat), "lat": len(yearly), "srednia_mies_pp": round(mu * 100, 3),
            "boot_p": bt["p_boot"] if bt else None, "boot_rozstrzygajace": bt["rozstrzygajace"] if bt else None,
            "boot_ci95_pp_mies": [round(bt["ci95"][0] * 100, 3), round(bt["ci95"][1] * 100, 3)] if bt else None,
            "t_naiwny": round(mu / (sd / math.sqrt(len(flat))), 2) if sd > 0 else None,
            "t_roczny": t_roczny, "prog_t_5pct": prog,
            "istotne_5pct": (abs(t_roczny) > prog) if (t_roczny is not None and prog) else None,
            "mde_pp_mies_80pct": round(mdemod.mde_roczny(ys, len(yearly)) * 100, 3) if ys > 0 and len(yearly) > 1 else None}


def run(filtr, eq, sh, data):
    years = []
    for y in m.YEARS:
        if y + 2 > 2026:
            continue
        fy, fm = y + 1, 6
        rows = []
        for cik, d in data.items():
            e, s = eq.get((cik, y)), sh.get((cik, y))
            cur = d["mon"].get((fy, fm))
            if not e or e <= 0 or not s or s <= 0 or not cur:
                continue
            px_bal = cur[0] * split_factor_after(d["splits"], y)         # cena w jednostkach akcji z bilansu
            mcap = px_bal * s
            px_nom = cur[0] * split_factor_after(d["splits"], fy, 6, 30)  # cena nominalna w czerwcu
            if filtr and (px_nom < MIN_PRICE or mcap < MIN_MCAP):
                continue
            rets = []
            for k in range(1, 13):
                a = d["mon"].get(m.next_month(fy, fm, k))
                b = d["mon"].get(m.next_month(fy, fm, k - 1))
                rets.append(a[1] / b[1] - 1 if a and b else None)
            rows.append((e / mcap, rets))
        if len(rows) < 25:
            continue
        sp, vs = [], []
        for k in range(12):
            vals = [(bm, r[k]) for bm, r in rows if r[k] is not None]
            q = m.quintile_stats(vals)
            if not q or q[0] is None or q[4] is None:
                continue
            sp.append(q[4] - q[0])
            vs.append(q[4] - sum(v for _, v in vals) / len(vals))
        if sp:
            years.append({"rok": y, "n": len(rows), "spread": sp, "vs_avg": vs})
    out = {}
    for name, (a, b) in SUBPERIODS.items():
        sub = [r for r in years if a <= r["rok"] <= b]
        out[name] = {"Q5-Q1": stats([r["spread"] for r in sub]), "Q5-sr": stats([r["vs_avg"] for r in sub]),
                     "n_spolek_po_latach": {r["rok"]: r["n"] for r in sub}}
    out["caly"] = {"Q5-Q1": stats([r["spread"] for r in years]), "Q5-sr": stats([r["vs_avg"] for r in years])}
    return out


def main():
    cik_map = m.cik_to_ticker()
    eq, sh = {}, {}
    for y in m.YEARS:
        for row in m.frame("StockholdersEquity", "USD", y).get("data", []):
            if row.get("cik") in cik_map:
                eq[(row["cik"], y)] = row["val"]
        for row in m.frame("CommonStockSharesOutstanding", "shares", y).get("data", []):
            if row.get("cik") in cik_map:
                sh[(row["cik"], y)] = row["val"]
    data = {}
    for cik, tic in cik_map.items():
        d = load_ev(tic)
        if d:
            data[cik] = d
    print(f"spółek z cenami i splitami: {len(data)}")
    res = {"bez_filtra": run(False, eq, sh, data), "filtr_cena5_mcap100": run(True, eq, sh, data)}
    (ROOT / "data" / "bm_v2_results.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    for tryb, r in res.items():
        print("==", tryb)
        for per, v in r.items():
            print(per, json.dumps({k: v[k] for k in v if k != "n_spolek_po_latach"}, ensure_ascii=False))


if __name__ == "__main__":
    main()
