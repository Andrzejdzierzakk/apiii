#!/usr/bin/env python3
"""Widok półprzewodników w ZAMROŻONYM rankingu v5_cap1B (forward-log 2026-12-15, prereg #51). Bez nowej próby:
tylko odczyt istniejącego rankingu (cechy z bramki JKP: rentowność ni_be/ope_be, fcf_me, rezydualne momentum).
Semi = SIC 3674 (półprzewodniki), 3559 (maszyny specjalne, w tym sprzęt do fabów), 3825 (przyrządy pomiarowe)
[ZAŁOŻENIE: przybliżenie sektora; SIC 3559/3825 zawiera też spółki spoza semi].
Wyjście: data/views/semi_v5_<sesja>.json + tabela na stdout. Percentyl 100 = najlepszy w całym rankingu.
Szansa pobicia średniej: Phi(alfa/sigma) [ZAŁOŻENIE: alfa = środek posteriora JKP 1,5 pp/rok brutto
dla górnego kwintyla vs średnia; sigma rezydualna 6 mies. 30% dla jednej spółki].
"""
import json
import math
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
SIC = {"3674", "3559", "3825"}
ALFA_ROK, SIGMA_6M = 0.015, 0.30


def phi(x):
    return 0.5 * (1 + math.erf(x / math.sqrt(2)))


def main(plik="data/forward_log/2026-12-15-v5-cap1B.json"):
    d = json.loads((ROOT / plik).read_text())
    rank = d["ranking"]
    n = len(rank)
    meta = json.loads((ROOT / "data/cache/2026-12-15/sec_meta.json").read_text())
    semi = {t: v["nazwa"] for v in meta.values() if v.get("sic") in SIC for t in v.get("tickers", [])}
    cfg = yaml.safe_load((ROOT / "config/portfolio.yaml").read_text())
    port = {p["ticker"] for p in cfg.get("pozycje", []) if isinstance(p, dict) and "ticker" in p}
    out = []
    for i, t in enumerate(rank):
        if t in semi or t in port:
            pct = round(100 * (1 - i / n), 1)
            kw = 5 - min(4, int(i * 5 / n))  # 5 = górny kwintyl
            edge = ALFA_ROK / 2 * {5: 1, 4: 0.5, 3: 0, 2: -0.5, 1: -1}[kw]
            out.append({"ticker": t, "nazwa": semi.get(t, ""), "poz": i + 1, "percentyl": pct, "kwintyl": kw,
                        "w_portfelu": t in port, "p_pobicia_sredniej_6m": round(phi(edge / SIGMA_6M), 3)})
    brak = sorted(port - set(rank))
    res = {"sesja": d["sesja"], "model": d["model"], "n_rankingu": n, "spolki": out, "portfel_poza_rankingiem": brak,
           "zalozenia": {"alfa_rok": ALFA_ROK, "sigma_6m": SIGMA_6M, "sic": sorted(SIC)}}
    (ROOT / f"data/views/semi_v5_{d['sesja']}.json").write_text(json.dumps(res, ensure_ascii=False, indent=1))
    print(f"ranking {d['model']} {d['sesja']} n={n}")
    for r in out:
        print(f"{r['poz']:5d} {r['ticker']:7s} pct {r['percentyl']:5.1f} Q{r['kwintyl']} p {r['p_pobicia_sredniej_6m']:.3f}"
              f" {'PORTFEL' if r['w_portfelu'] else ''} {r['nazwa'][:28]}")
    print("portfel poza rankingiem:", brak)


if __name__ == "__main__":
    main(*sys.argv[1:])
