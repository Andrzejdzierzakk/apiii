#!/usr/bin/env python3
"""Dziennik rankingów do rozliczenia na przyszłych danych (jedyny prawdziwy test modelu).
  save [plik]: zapisuje ranking (domyślnie data/model_v3_today.json; v4: data/model_v4_today.json) + ceny zamknięcia do data/forward_log/<sesja>.json
  settle : rozlicza wpisy starsze niż H sesji: top5/top10 vs średnia uniwersum (nie mediana: skośność) vs SMH vs „nie robić nic” (0%).
Ceny: yfinance (Close, skorygowane auto_adjust). Wynik rozliczenia dopisywany do tego samego pliku."""
import json
import sys
from pathlib import Path

import numpy as np
import yfinance as yf

ROOT = Path(__file__).resolve().parent.parent
LOG = ROOT / "data" / "forward_log"
H = 60  # sesji, z góry ustalony horyzont


def px(tickers, start):
    d = yf.download(sorted(set(tickers)), start=start, auto_adjust=True, progress=False)["Close"]
    return d.dropna(how="all")


def save(src="data/model_v3_today.json"):
    m = json.loads((ROOT / src).read_text())
    name = m.get("model", "v3 rev_g")
    f = LOG / (f"{m['sesja']}.json" if name == "v3 rev_g" else f"{m['sesja']}-{name.split()[0]}.json")
    if f.exists():
        sys.exit(f"{f.name} już istnieje — dziennika nie nadpisujemy")
    rank = [r["t"] for r in m.get("ranking_v3") or m["ranking"]]
    p = px(rank + ["SMH"], m["sesja"])
    p = p.loc[p.index >= m["sesja"]].iloc[0]
    LOG.mkdir(parents=True, exist_ok=True)
    f.write_text(json.dumps({"sesja": m["sesja"], "model": name, "horyzont_sesji": H, "rezim": m.get("rezim"),
                             "ranking": rank, "ceny_start": {t: round(float(p[t]), 4) for t in p.index if np.isfinite(p[t])},
                             "rozliczenie": None}, indent=1, ensure_ascii=False))
    print("zapisano", f.name, len(rank), "spółek")


def settle():
    for f in sorted(LOG.glob("*.json")):
        e = json.loads(f.read_text())
        if e["rozliczenie"]:
            continue
        p = px(e["ranking"] + ["SMH"], e["sesja"])
        if len(p) <= e["horyzont_sesji"]:
            print(f.name, f"za wcześnie ({len(p) - 1}/{e['horyzont_sesji']} sesji)")
            continue
        end = p.iloc[e["horyzont_sesji"]]
        r = {t: float(end[t] / e["ceny_start"][t] - 1) for t in e["ceny_start"] if t in end and np.isfinite(end[t])}
        uni = [r[t] for t in e["ranking"] if t in r]
        top = lambda k: float(np.mean([r[t] for t in e["ranking"][:k] if t in r]))  # noqa: E731
        e["rozliczenie"] = {"data_konca": str(p.index[e["horyzont_sesji"]].date()), "top5": top(5), "top10": top(10), "top_kwintyl": top(max(1, round(len(e["ranking"]) * 0.2))),
                            "srednia_uniwersum": float(np.mean(uni)), "mediana_uniwersum": float(np.median(uni)), "SMH": r.get("SMH"), "nie_robic_nic": 0.0,
                            "top5_minus_srednia": top(5) - float(np.mean(uni)), "brak_ceny": [t for t in e["ranking"] if t not in r]}
        f.write_text(json.dumps(e, indent=1, ensure_ascii=False))
        print(f.name, {k: round(v, 4) if isinstance(v, float) else v for k, v in e["rozliczenie"].items()})


if __name__ == "__main__":
    {"save": save, "settle": settle}[sys.argv[1]](*sys.argv[2:])
