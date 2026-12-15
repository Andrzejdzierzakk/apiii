#!/usr/bin/env python3
"""Pobiera publiczne zwroty czynnikowe JKP (Jensen-Kelly-Pedersen 2023) do data/cache/<PIPELINE_DATA_DAY>/jkp/ (parquet).
Plik: https://data.jkpfactors.com/public/[region]_[czynnik|temat]_[monthly]_[vw_cap].parquet (CSV nie istnieje)."""
import sys
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bm_test_20y as m  # noqa: E402

REGIONY = ["usa", "developed", "emerging", "world_ex_us"]
NAZWY = ["all_themes", "be_me", "gp_at", "at_gr1", "chcsho_12m", "ret_12_1", "qmj", "op_at", "ni_me", "ebitda_mev",
          # kandydaci z Master Report/literatury, lista ustalona 15.12.2026 PRZED pobraniem (brakujące nazwy NIE są zastępowane):
          "resff3_12_1", "prc_highprc_252d", "rmax1_21d", "fcf_me", "ocf_me", "f_score", "ni_be", "ope_be", "ret_6_1"]
OUT = m.CACHE / "jkp"


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    ok = bad = 0
    for r in REGIONY:
        for n in NAZWY:
            f = OUT / f"{r}__{n}.parquet"
            if f.exists() and f.stat().st_size > 1000:
                continue
            nazwa = f"[{r}]_[{n}]_[monthly]_[vw_cap]".replace("[", "%5B").replace("]", "%5D")
            try:
                with urllib.request.urlopen(urllib.request.Request(f"https://data.jkpfactors.com/public/{nazwa}.parquet", headers={"User-Agent": "Mozilla/5.0"}), timeout=60) as resp:
                    f.write_bytes(resp.read())
                ok += 1
            except Exception as e:
                bad += 1
                print("brak:", r, n, type(e).__name__)
    print(f"pobrane: {ok} | błędy/brak: {bad}")


if __name__ == "__main__":
    main()
