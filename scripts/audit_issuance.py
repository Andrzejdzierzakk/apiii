#!/usr/bin/env python3
"""Audyt czynnika 'issuance' z factor_tests_broad.py na TYCH SAMYCH danych (dei EntityCommonStockSharesOutstanding z companyfacts).

Heurystyka z kodu: r = sh_t / sh_{t-~300d}; r/10 gdy r>5; r*10 gdy r<0.2; potem r/2 gdy r>1.8; r*2 gdy r<0.55; issuance = r-1.
Prawda: r / S - 1, gdzie S = iloczyn splitów Yahoo między datami okładek (end).
Użycie: python3 -I scripts/audit_issuance.py > /tmp/aud.log 2>&1
"""
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bm_test_20y as m  # noqa: E402
import bm_test_v2 as v2  # noqa: E402

OLD = m.ROOT / "data" / "cache" / "2026-12-14"


def heur(r):
    r = r / 10 if r > 5 else r * 10 if r < 0.2 else r
    r = r / 2 if r > 1.8 else r * 2 if r < 0.55 else r
    return r - 1


def ts(s):
    return int(datetime.strptime(s, "%Y-%m-%d").replace(tzinfo=timezone.utc).timestamp())


def main():
    cik_map = m.cik_to_ticker()
    n = bad = nsplit = bsplit = nnos = bnos = files = 0
    ex = []
    for cik, tic in cik_map.items():
        f = OLD / f"sec_https___data_sec_gov_api_xbrl_companyfacts_CIK{int(cik):010d}_json"
        if not f.exists():
            continue
        d = v2.load_ev(tic)
        if not d:
            continue
        try:
            cf = json.loads(f.read_text(encoding="utf-8"))
            rows = cf["facts"]["dei"]["EntityCommonStockSharesOutstanding"]["units"]["shares"]
        except (KeyError, json.JSONDecodeError):
            continue
        files += 1
        ser = {}
        for x in rows:
            if x.get("val") and x["val"] > 0:
                ser[x["end"]] = x["val"]
        ends = sorted(ser)
        for i, e in enumerate(ends):
            t = ts(e)
            prev = [p for p in ends[:i] if t - ts(p) >= 300 * 86400]
            if not prev:
                continue
            p = prev[-1]
            r = ser[e] / ser[p]
            S = 1.0
            for sts, ratio in d["splits"]:
                if ts(p) < sts <= t:
                    S *= ratio
            truth = r / S - 1
            err = abs(heur(r) - truth)
            n += 1
            bad += err > 0.2
            if abs(S - 1) > 1e-9:
                nsplit += 1
                bsplit += err > 0.2
                if err > 0.2 and len(ex) < 6:
                    ex.append((tic, e, round(S, 2), round(r, 2), round(heur(r), 2), round(truth, 2)))
            else:
                nnos += 1
                bnos += err > 0.2
    print(f"spółek z danymi dei: {files} | obserwacji: {n}")
    print(f"błąd heurystyki >0,2 łącznie: {bad} ({bad/max(n,1):.1%})")
    print(f"w oknach ze splitem: {bsplit}/{nsplit} ({bsplit/max(nsplit,1):.1%}) | bez splitu: {bnos}/{nnos} ({bnos/max(nnos,1):.1%})")
    print("przykłady (ticker, end, split, r, heurystyka, prawda):", ex)


if __name__ == "__main__":
    main()
