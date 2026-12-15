#!/usr/bin/env python3
"""B/M v3: kapitalizacja w spójnych jednostkach z daty okładki 10-K.

Problem v1/v2: liczba akcji z ramek XBRL jest raz przeliczona po splitach, raz nie (mieszanka), więc cena*akcje bywa niespójna.
v3: akcje = dei EntityCommonStockSharesOutstanding z okładki 10-K (wartość z dnia składania, nigdy nie przeliczana),
cena = close(miesiąc daty okładki) * iloczyn splitów po tej dacie (czyli cena nominalna z dnia okładki).
Kapitał własny: StockholdersEquity na koniec grudnia roku t (tylko spółki z rokiem obrotowym = kalendarzowy).
Formowanie: czerwiec t+1, trzymanie 12 mies. (jak v1/v2), zwroty z adjclose. Wynik: data/bm_v3_results.json.
"""
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bm_test_20y as m  # noqa: E402
import bm_test_v2 as v2  # noqa: E402
import filters  # noqa: E402
import prereg_gate  # noqa: E402
import pipeline_freeze  # noqa: E402

OLD = m.ROOT / "data" / "cache" / "2026-12-14"
PARAMS = {"test": "bm_v3", "filtr_glowny": filters.FILTR_GLOWNY, "warianty": ["bez_filtra", "filtr_glowny"],
          "podokresy": ["2009-2019", "2020-2026"], "kapital": "najwczesniej_zlozony_10K", "akcje": "dei_okladka"}


def d2ts(s):
    return int(datetime.strptime(s, "%Y-%m-%d").replace(tzinfo=timezone.utc).timestamp())


def load_company(cik, tic):
    f = OLD / f"sec_https___data_sec_gov_api_xbrl_companyfacts_CIK{int(cik):010d}_json"
    if not f.exists():
        return None
    try:
        cf = json.loads(f.read_text(encoding="utf-8"))
        eq_rows = cf["facts"]["us-gaap"]["StockholdersEquity"]["units"]["USD"]
        sh_rows = cf["facts"]["dei"]["EntityCommonStockSharesOutstanding"]["units"]["shares"]
    except (KeyError, json.JSONDecodeError):
        return None
    return eq_rows, sh_rows


def bm_by_year(eq_rows, sh_rows, d):
    out = {}
    for y in m.YEARS:
        # kapitał na 31.12.y (±10 dni), preferuj 10-K
        eqs = [x for x in eq_rows if "-12-" in x["end"][:7] + "-" and abs(d2ts(x["end"]) - d2ts(f"{y}-12-31")) <= 10 * 86400]
        if not eqs:
            continue
        eqs.sort(key=lambda x: (not str(x.get("form", "")).startswith("10-K"), x.get("filed", "")))  # 10-K, najwcześniej złożony (punkt w czasie)
        e = eqs[0]["val"]
        # okładka 10-K: najwcześniejsza data end w (1 stycznia y+1, 30 kwietnia y+1]
        lo, hi = d2ts(f"{y+1}-01-01"), d2ts(f"{y+1}-04-30")
        cov = sorted([x for x in sh_rows if lo < d2ts(x["end"]) <= hi and x.get("val", 0) > 0], key=lambda x: x["end"])
        if not cov or e <= 0:
            continue
        sh, cend = cov[0]["val"], cov[0]["end"]
        dt = datetime.strptime(cend, "%Y-%m-%d")
        cur = d["mon"].get((dt.year, dt.month))
        if not cur:
            continue
        px = cur[0] * v2.split_factor_after(d["splits"], dt.year, dt.month, dt.day)
        mcap = px * sh
        out[y] = (e / mcap, mcap)
    return out


def main():
    if "--print-params" in sys.argv:
        print(json.dumps(PARAMS, ensure_ascii=False))
        return
    if len(sys.argv) < 2:
        sys.exit("wymagany prereg: python3 -I scripts/bm_test_v3.py <data/prereg/...json>")
    gate = prereg_gate.require(sys.argv[1], PARAMS)
    cik_map = m.cik_to_ticker()
    panel = {}
    used = 0
    for cik, tic in cik_map.items():
        d = v2.load_ev(tic)
        c = load_company(cik, tic)
        if not d or not c:
            continue
        b = bm_by_year(c[0], c[1], d)
        if b:
            panel[cik] = (d, b)
            used += 1
    print(f"spółek z równoległymi danymi (kapitał + okładka + ceny): {used}")

    def run(filtr):
        years = []
        for y in m.YEARS:
            if y + 2 > 2026:
                continue
            fy, fm = y + 1, 6
            cand = []
            for cik, (d, b) in panel.items():
                if y not in b:
                    continue
                bm, mcap = b[y]
                cur = d["mon"].get((fy, fm))
                if not cur:
                    continue
                px_nom = cur[0] * v2.split_factor_after(d["splits"], fy, 6, 30)
                dv = cur[0] * cur[2] if len(cur) > 2 else 0.0
                rets = []
                for k in range(1, 13):
                    a = d["mon"].get(m.next_month(fy, fm, k))
                    p = d["mon"].get(m.next_month(fy, fm, k - 1))
                    rets.append(a[1] / p[1] - 1 if a and p else None)
                cand.append((px_nom, dv, (bm, rets)))
            rows = filters.wybierz(cand) if filtr else [c[2] for c in cand]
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
        for name, (a, b2) in {"2009-2019": (2009, 2019), "2020-2026": (2020, 2026)}.items():
            sub = [r for r in years if a <= r["rok"] <= b2]
            out[name] = {"Q5-Q1": v2.stats([r["spread"] for r in sub]), "Q5-sr": v2.stats([r["vs_avg"] for r in sub]),
                         "n": {r["rok"]: r["n"] for r in sub}}
        out["caly"] = {"Q5-Q1": v2.stats([r["spread"] for r in years]), "Q5-sr": v2.stats([r["vs_avg"] for r in years])}
        return out

    res = {"bez_filtra": run(False), "filtr_glowny": run(True)}
    meta = {"prereg": gate, "pipeline": pipeline_freeze.load()["wersja"], "parametry": PARAMS}
    (m.ROOT / "data" / "bm_v3_results.json").write_text(json.dumps({"_meta": meta, **res}, ensure_ascii=False, indent=1), encoding="utf-8")
    for tryb, r in res.items():
        print("==", tryb)
        for per, v in r.items():
            print(per, json.dumps(v, ensure_ascii=False))


if __name__ == "__main__":
    main()
