#!/usr/bin/env python3
"""Eksport PEŁNEGO rankingu v5 (wariant fund, bez progu kapitalizacji) do CSV do ręcznej inspekcji.
Dla każdej spółki: 4 surowe cechy, 4 rangi (0..1), średnia rang, liczba cech, pozycja i percentyl; oznaczenie pozycji portfela.
To NIE jest test hipotezy ani zmiana rankingu. Wywołuje r5.main (te same obliczenia co zamrożony zapis); pliki tymczasowe
data/model_v5_fund_resff3_today.json i data/ranking_v5-fund-resff3_*.json są nieśledzone i usuwane po eksporcie.
Wyjście: data/views/v5_ranking_pelny.csv"""
import csv
import sys
from pathlib import Path

import numpy as np
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ranking_v5 as r5  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent


def main():
    res = r5.main("2026-12-15", "0", "v5-fund-resff3")
    wart, ciki, tick, x, kolej = res["wart"], res["ciki"], res["tick"], res["x"], res["kolej"]
    R = {k: r5.rang(wart[k]) for k in r5.COMP}
    cfg = yaml.safe_load((ROOT / "config/portfolio.yaml").read_text(encoding="utf-8"))
    txt = str(cfg)
    n = len(kolej)
    out = ROOT / "data/views/v5_ranking_pelny.csv"
    with out.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["pozycja", "percentyl", "ticker", "x_srednia_rang", "liczba_cech"] + r5.COMP + [f"ranga_{k}" for k in r5.COMP] + ["w_portfelu"])
        for p, i in enumerate(kolej):
            t = tick[ciki[i]]
            lic = int(sum(np.isfinite(R[k][i]) for k in r5.COMP))
            perc = round(100 * (1 - p / max(1, n - 1)), 1)
            w.writerow([p + 1, perc, t, round(float(x[i]), 4), lic]
                       + [("" if not np.isfinite(wart[k][i]) else round(float(wart[k][i]), 5)) for k in r5.COMP]
                       + [("" if not np.isfinite(R[k][i]) else round(float(R[k][i]), 4)) for k in r5.COMP]
                       + ["tak" if f"'{t}'" in txt else ""])
    print("zapisano", out, "wierszy", n)
    for tmp in ["data/model_v5_fund_resff3_today.json", "data/ranking_v5-fund-resff3_2026-12-15.json"]:
        (ROOT / tmp).unlink(missing_ok=True)


if __name__ == "__main__":
    main()
