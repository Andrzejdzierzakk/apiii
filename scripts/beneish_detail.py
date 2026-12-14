#!/usr/bin/env python3
"""Rozbicie Beneish M na 8 składników (diagnoza, czy H4 odrzuca przez wzrost przychodów SGI)."""
import json
import sys
from pathlib import Path

import yfinance as yf

sys.path.insert(0, str(Path(__file__).parent))
from build_overrides import at, row  # noqa: E402

W = {"DSRI": .920, "GMI": .528, "AQI": .404, "SGI": .892, "DEPI": .115, "SGAI": -.172, "TATA": 4.679, "LVGI": -.327}
out = {}
for tk in sys.argv[1:]:
    t = yf.Ticker(tk)
    I, B, C = t.income_stmt, t.balance_sheet, t.cashflow
    c0, c1 = I.columns[0], I.columns[1]
    g = lambda df, n, c: at(row(df, *n), c)  # noqa: E731
    R = ["Total Revenue", "Operating Revenue"]
    rev = [g(I, R, c) for c in (c0, c1)]
    gp = [g(I, ["Gross Profit"], c) for c in (c0, c1)]
    ar = [g(B, ["Accounts Receivable", "Receivables"], c) or 0 for c in (c0, c1)]
    ca = [g(B, ["Current Assets"], c) for c in (c0, c1)]
    ppe = [g(B, ["Net PPE"], c) or 0 for c in (c0, c1)]
    sec = [g(B, ["Investments And Advances", "Long Term Equity Investment"], c) or 0 for c in (c0, c1)]
    ta = [g(B, ["Total Assets"], c) for c in (c0, c1)]
    cl = [g(B, ["Current Liabilities"], c) for c in (c0, c1)]
    ltd = [g(B, ["Long Term Debt"], c) or 0 for c in (c0, c1)]
    sga = [g(I, ["Selling General And Administration"], c) or 0 for c in (c0, c1)]
    dep = [g(C, ["Depreciation And Amortization"], c) for c in (c0, c1)]
    ni, cfo = g(I, ["Net Income"], c0), g(C, ["Operating Cash Flow", "Cash Flow From Continuing Operating Activities"], c0)
    v = {"DSRI": (ar[0] / rev[0]) / (ar[1] / rev[1]), "GMI": (gp[1] / rev[1]) / (gp[0] / rev[0]),
         "AQI": (1 - (ca[0] + ppe[0] + sec[0]) / ta[0]) / (1 - (ca[1] + ppe[1] + sec[1]) / ta[1]), "SGI": rev[0] / rev[1],
         "DEPI": (dep[1] / (dep[1] + ppe[1])) / (dep[0] / (dep[0] + ppe[0])), "SGAI": (sga[0] / rev[0]) / (sga[1] / rev[1]),
         "TATA": (ni - cfo) / ta[0], "LVGI": ((cl[0] + ltd[0]) / ta[0]) / ((cl[1] + ltd[1]) / ta[1])}
    m = -4.84 + sum(W[k] * v[k] for k in W)
    m_neutral_sgi = m - W["SGI"] * (v["SGI"] - 1)  # M przy SGI=1 (bez efektu wzrostu)
    out[tk] = {"rok": str(c0.date()), "skladniki": {k: round(x, 3) for k, x in v.items()}, "M": round(m, 2), "M_przy_SGI_1": round(m_neutral_sgi, 2)}
    print(tk, out[tk])
Path(__file__).resolve().parent.parent.joinpath("data", "beneish_detail.json").write_text(json.dumps(out, indent=1))
