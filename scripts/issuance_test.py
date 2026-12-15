#!/usr/bin/env python3
"""Emisja akcji po naprawie splitów vs heurystyka starego kodu (10:1, 2:1).

Akcje: dei EntityCommonStockSharesOutstanding z okładek 10-K (Jan-Kwi roku t+1 vs Jan-Kwi roku t), spółki z rokiem kalendarzowym.
Prawdziwa emisja = (sh_t / S) / sh_prev - 1, S = iloczyn splitów Yahoo między datami okładek.
Test (prereg: data/prereg/2026-12-15-issuance_splity_v2.json): kwintyle po emisji, formowanie czerwiec t+1, trzymanie 12 mies.,
spread = Q1 (niska emisja) minus Q5 (wysoka emisja); kierunek -1 z literatury => spread dodatni oznacza zgodność.
Wynik: data/issuance_results.json
"""
import json
import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import audit_issuance as au  # noqa: E402  (heur)
import bm_test_20y as m  # noqa: E402
import bm_test_v2 as v2  # noqa: E402
import bm_test_v3 as v3  # noqa: E402
import filters  # noqa: E402
import pipeline_freeze  # noqa: E402
import prereg_gate  # noqa: E402

PARAMS = {"test": "issuance", "filtr_glowny": filters.FILTR_GLOWNY, "podokresy": ["2009-2019", "2020-2026"],
          "akcje": "dei_okladka", "split": "yahoo_events", "warianty": ["prawda", "heurystyka"], "z_filtrem_i_bez": True}


def covers(sh_rows, y):
    lo, hi = v3.d2ts(f"{y}-01-01"), v3.d2ts(f"{y}-04-30")
    c = sorted([x for x in sh_rows if lo < v3.d2ts(x["end"]) <= hi and x.get("val", 0) > 0], key=lambda x: x["end"])
    return (c[0]["end"], c[0]["val"]) if c else None


def main():
    if "--print-params" in sys.argv:
        print(json.dumps(PARAMS, ensure_ascii=False))
        return
    if len(sys.argv) < 2:
        sys.exit("wymagany prereg: python3 -I scripts/issuance_test.py <data/prereg/...json>")
    gate = prereg_gate.require(sys.argv[1], PARAMS)
    cik_map = m.cik_to_ticker()
    panel = {}
    for cik, tic in cik_map.items():
        d = v2.load_ev(tic)
        c = v3.load_company(cik, tic)
        if not d or not c:
            continue
        b = {}
        for y in m.YEARS:
            cur, prev = covers(c[1], y + 1), covers(c[1], y)
            if not cur or not prev:
                continue
            S = 1.0
            for ts, ratio in d["splits"]:
                if v3.d2ts(prev[0]) < ts <= v3.d2ts(cur[0]):
                    S *= ratio
            r = cur[1] / prev[1]
            dt = datetime.strptime(cur[0], "%Y-%m-%d")
            px = d["mon"].get((dt.year, dt.month))
            mcap = px[0] * v2.split_factor_after(d["splits"], dt.year, dt.month, dt.day) * cur[1] if px else None
            b[y] = (r / S - 1, au.heur(r), mcap)
        if b:
            panel[cik] = (d, b)
    print(f"spółek z danymi: {len(panel)}")

    def run(which, filtr):
        years = []
        for y in m.YEARS:
            if y + 2 > 2026:
                continue
            fy, fm = y + 1, 6
            cand = []
            for cik, (d, b) in panel.items():
                if y not in b:
                    continue
                prawda, heur_v, mcap = b[y]
                cur = d["mon"].get((fy, fm))
                if not cur or not mcap:
                    continue
                px_nom = cur[0] * v2.split_factor_after(d["splits"], fy, 6, 30)
                dv = cur[0] * cur[2] if len(cur) > 2 else 0.0
                rets = []
                for k in range(1, 13):
                    a, p = d["mon"].get(m.next_month(fy, fm, k)), d["mon"].get(m.next_month(fy, fm, k - 1))
                    rets.append(a[1] / p[1] - 1 if a and p else None)
                cand.append((px_nom, dv, ((prawda if which == "prawda" else heur_v), rets)))
            rows = filters.wybierz(cand) if filtr else [c[2] for c in cand]
            if len(rows) < 25:
                continue
            sp, vs = [], []
            for k in range(12):
                vals = [(x, r[k]) for x, r in rows if r[k] is not None]
                q = m.quintile_stats(vals)
                if not q or q[0] is None or q[4] is None:
                    continue
                sp.append(q[0] - q[4])  # niska emisja minus wysoka emisja
                vs.append(q[0] - sum(v for _, v in vals) / len(vals))
            if sp:
                years.append({"rok": y, "n": len(rows), "spread": sp, "vs_avg": vs})
        out = {}
        for name, (a, b2) in {"2009-2019": (2009, 2019), "2020-2026": (2020, 2026)}.items():
            sub = [r for r in years if a <= r["rok"] <= b2]
            out[name] = {"Q1-Q5": v2.stats([r["spread"] for r in sub]), "Q1-sr": v2.stats([r["vs_avg"] for r in sub])}
        out["caly"] = {"Q1-Q5": v2.stats([r["spread"] for r in years]), "Q1-sr": v2.stats([r["vs_avg"] for r in years])}
        return out

    res = {f"{w}_{'glowny' if f else 'bez'}": run(w, f) for w in ("prawda", "heurystyka") for f in (False, True)}
    meta = {"prereg": gate, "pipeline": pipeline_freeze.load()["wersja"], "parametry": PARAMS}
    (m.ROOT / "data" / "issuance_results.json").write_text(json.dumps({"_meta": meta, **res}, ensure_ascii=False, indent=1), encoding="utf-8")
    for k, r in res.items():
        print("==", k)
        for per, v in r.items():
            s = v["Q1-Q5"]
            print(f"  {per}: Q1-Q5 {s['srednia_mies_pp'] if s else None} pp/mies, t_roczny {s['t_roczny'] if s else None}, t_naiwny {s['t_naiwny'] if s else None}")


if __name__ == "__main__":
    main()
