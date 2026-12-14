#!/usr/bin/env python3
"""Globalne pure-play spółki półprzewodnikowe (Tajwan/Korea/Japonia/Europa/HK), wybrane PRZED sprawdzeniem
cen wg kryterium: znana firma foundry/sprzęt/pamięci/EDA/materiały z głównych indeksów branżowych regionu,
niezależnie od historycznych zwrotów (lista zapisana w scripts/prereg/... przed pobraniem danych).
Pobiera ceny (Close, Volume) z yfinance, każda spółka na WŁASNYM kalendarzu (różne giełdy/święta).
Wynik: data/cache/<dziś>/global_px.pkl (słownik ticker -> DataFrame[Close,Volume])."""
import json
from pathlib import Path

import yfinance as yf

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / "data" / "cache" / "2026-12-14"
TICKERS = {  # ticker: (nazwa, kraj, rola)
    "2330.TW": ("TSMC", "Tajwan", "foundry"), "2454.TW": ("MediaTek", "Tajwan", "fabless"),
    "3711.TW": ("ASE Technology", "Tajwan", "OSAT"), "5347.TWO": ("Vanguard Intl Semi", "Tajwan", "foundry"),
    "005930.KS": ("Samsung Electronics", "Korea", "pamięci/foundry"), "000660.KS": ("SK Hynix", "Korea", "pamięci"),
    "8035.T": ("Tokyo Electron", "Japonia", "sprzęt"), "6723.T": ("Renesas", "Japonia", "fabless"),
    "6857.T": ("Advantest", "Japonia", "sprzęt testowy"), "3436.T": ("SUMCO", "Japonia", "wafery"),
    "4062.T": ("Ibiden", "Japonia", "substraty"), "6963.T": ("Rohm", "Japonia", "IDM"),
    "ASML.AS": ("ASML", "Holandia", "sprzęt"), "BESI.AS": ("BE Semiconductor", "Holandia", "sprzęt"),
    "IFX.DE": ("Infineon", "Niemcy", "IDM"), "AIXA.DE": ("Aixtron", "Niemcy", "sprzęt"),
    "SOI.PA": ("Soitec", "Francja", "materiały"), "0981.HK": ("SMIC", "Chiny", "foundry"),
    "1347.HK": ("Hua Hong Semiconductor", "Chiny", "foundry"),
}


def main():
    f = CACHE / "global_px.pkl"
    if f.exists():
        return
    out = {}
    for t in TICKERS:
        h = yf.Ticker(t).history(start="2014-06-01", auto_adjust=True)
        if len(h) >= 1000:
            out[t] = h[["Close", "Volume"]]
    import pandas as pd
    pd.to_pickle(out, f)
    (ROOT / "data" / "global_universe.json").write_text(json.dumps(
        {t: {"nazwa": n, "kraj": k, "rola": r, "n_sesji": len(out[t]) if t in out else 0, "start": str(out[t].index[0].date()) if t in out else None}
         for t, (n, k, r) in TICKERS.items()}, indent=1, ensure_ascii=False))
    print("pobrano", len(out), "z", len(TICKERS))


if __name__ == "__main__":
    main()
