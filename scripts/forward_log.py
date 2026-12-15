#!/usr/bin/env python3
"""Dziennik rankingów do rozliczenia na przyszłych danych (jedyny prawdziwy test modelu).
  save [plik]: zapisuje ranking (domyślnie data/model_v3_today.json; v4: data/model_v4_today.json) + ceny zamknięcia do data/forward_log/<sesja>.json
  settle : rozlicza wpisy starsze niż H sesji: top5/top10 vs średnia uniwersum (nie mediana: skośność) vs SMH vs „nie robić nic” (0%).
Ceny: yfinance (Close, skorygowane auto_adjust). Wynik rozliczenia dopisywany do tego samego pliku."""
import json
import sys
from pathlib import Path

import threading
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone

import numpy as np
import pandas as pd

try:
    import yfinance as yf
except ImportError:   # brak yfinance: zapasowe pobieranie przez endpoint chart Yahoo (bez instalacji pakietów)
    yf = None

ROOT = Path(__file__).resolve().parent.parent
LOG = ROOT / "data" / "forward_log"
H = 60  # sesji, z góry ustalony horyzont


_lock = threading.Lock()
_last = [0.0]


def parsuj_chart(body):
    """Zwraca pd.Series skorygowanego zamknięcia (adjclose; splity i dywidendy) indeksowaną datą sesji, albo None."""
    try:
        r = json.loads(body)["chart"]["result"][0]
        adj = r["indicators"]["adjclose"][0]["adjclose"]
        idx = [datetime.fromtimestamp(t, tz=timezone.utc).date() for t in r["timestamp"]]
    except (KeyError, IndexError, TypeError, ValueError):
        return None
    return pd.Series({pd.Timestamp(d): float(v) for d, v in zip(idx, adj) if v is not None})


def _pobierz(t, p1, p2, rate=4.0):
    url = f"https://query1.finance.yahoo.com/v8/finance/chart/{t}?period1={p1}&period2={p2}&interval=1d&events=div%7Csplit"
    for proba in range(5):
        with _lock:
            wait = _last[0] + 1.0 / rate - time.time()
            if wait > 0:
                time.sleep(wait)
            _last[0] = time.time()
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (research cache)"}), timeout=30) as resp:
                return parsuj_chart(resp.read().decode("utf-8"))
        except Exception:
            time.sleep(2 * (proba + 1))
    return None


def px(tickers, start):
    tickers = sorted(set(tickers))
    if yf is not None:
        d = yf.download(tickers, start=start, auto_adjust=True, progress=False)["Close"]
        return d.dropna(how="all")
    p1 = int((pd.Timestamp(start) - pd.Timedelta(days=4)).timestamp())
    p2 = int((datetime.now(timezone.utc) + timedelta(days=2)).timestamp())
    with ThreadPoolExecutor(4) as ex:
        serie = list(ex.map(lambda t: _pobierz(t, p1, p2), tickers))
    d = pd.DataFrame({t: s for t, s in zip(tickers, serie) if s is not None})
    d = d.sort_index()
    return d.loc[d.index >= pd.Timestamp(start)].dropna(how="all")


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
        start = p.iloc[0]   # ta sama seria skorygowana co cena końcowa (dywidendy i splity po wpisie nie psują zwrotu); ceny_start w pliku = ślad audytowy
        def cena0(t):
            if t in start and np.isfinite(start[t]):
                return float(start[t])
            return e["ceny_start"].get(t)
        # wszystkie spółki z rankingu (i SMH), także te bez zapisanej ceny startowej (brak z powodu limitów przy zapisie)
        r = {t: float(end[t] / cena0(t) - 1) for t in e["ranking"] + ["SMH"] if t in end and np.isfinite(end[t]) and cena0(t)}
        uni = [r[t] for t in e["ranking"] if t in r]
        top = lambda k: float(np.mean([r[t] for t in e["ranking"][:k] if t in r]))  # noqa: E731
        e["rozliczenie"] = {"data_konca": str(p.index[e["horyzont_sesji"]].date()), "top5": top(5), "top10": top(10), "top_kwintyl": top(max(1, round(len(e["ranking"]) * 0.2))),
                            "srednia_uniwersum": float(np.mean(uni)), "mediana_uniwersum": float(np.median(uni)), "SMH": r.get("SMH"), "nie_robic_nic": 0.0,
                            "dolny_kwintyl": float(np.mean([r[t] for t in e["ranking"][-max(1, round(len(e["ranking"]) * 0.2)):] if t in r])),
                            "top5_minus_srednia": top(5) - float(np.mean(uni)), "brak_ceny": [t for t in e["ranking"] if t not in r]}
        f.write_text(json.dumps(e, indent=1, ensure_ascii=False))
        print(f.name, {k: round(v, 4) if isinstance(v, float) else v for k, v in e["rozliczenie"].items()})


if __name__ == "__main__":
    {"save": save, "settle": settle}[sys.argv[1]](*sys.argv[2:])
