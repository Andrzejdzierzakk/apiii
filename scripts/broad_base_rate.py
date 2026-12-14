#!/usr/bin/env python3
"""Stopa bazowa: zwrot 63 s (vs S&P 500) po spadku od szczytu 52t ≤ progu; 543 spółki, 3 lata, próbka co 5 sesji.
Uwaga: survivorship bias (dzisiejsi członkowie indeksów) zawyża wynik [ZAŁOŻENIE]. Wynik: data/broad_base_rate.json"""
import json, sys
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_overrides as bo  # noqa: E402

R = Path(__file__).resolve().parent.parent
h = pd.read_pickle(bo.CACHE / "broad_history.pkl")
syms = [s for s in h.columns.get_level_values(0).unique() if not s.startswith("^") and "=" not in s]
C = pd.DataFrame({s: h[s]["Close"] for s in syms}).sort_index().ffill(limit=3)
spx = h["^GSPC"]["Close"].reindex(C.index).ffill()
dd = C / C.rolling(252, min_periods=200).max() - 1
fwd = (C.shift(-63) / C - 1).sub(spx.shift(-63) / spx - 1, axis=0)
mom20 = C / C.shift(20) - 1
idx = C.index[252:-63:5]
out = {}
for name, mask in {"wszystkie": dd.notna(), "dd<=-25%": dd <= -.25, "dd<=-40%": dd <= -.40, "dd<=-55%": dd <= -.55,
                   "dd<=-40% i 20s<=-15%": (dd <= -.40) & (mom20 <= -.15)}.items():
    v = fwd.loc[idx][mask.loc[idx]].stack().dropna()
    out[name] = {"n": int(len(v)), "mediana_63s_vs_spx_pct": round(float(v.median() * 100), 1), "p_dodatni_pct": round(float((v > 0).mean() * 100), 1),
                 "p10_pct": round(float(v.quantile(.1) * 100), 1), "p90_pct": round(float(v.quantile(.9) * 100), 1)}
(R / "data/broad_base_rate.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
print(json.dumps(out, indent=1, ensure_ascii=False))
