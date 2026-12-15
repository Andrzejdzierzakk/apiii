#!/usr/bin/env python3
"""Aktualny ranking kompozytu fundamentalnego (prereg #50) na dzień formowania: rok bilansu 2025, miesiąc formowania 2026-11.

Te same składniki i znaki co w scripts/kompozyt_test.py (B/M +, GP/A +, wzrost aktywów -, emisja akcji -, momentum 12-1 +), te same rangi średnie,
filtr główny w miesiącu formowania. To NIE jest nowy test hipotezy, tylko zastosowanie zamrożonego kompozytu do bieżących danych (wejście do forward-logu).
Wyjście: data/model_kompozyt_today.json (format forward_log.py save) i data/koszyk_kompozyt_<sesja>.json (szczegóły top i dół).
Użycie: python3 -I scripts/koszyk_kompozyt.py [sesja=YYYY-MM-DD]
"""
import calendar
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bm_test_20y as m  # noqa: E402
import bm_test_v2 as v2  # noqa: E402
import broad_test as bt  # noqa: E402
import filters  # noqa: E402
import gpa_test as gp  # noqa: E402
import kompozyt_test as kt  # noqa: E402

Y_BILANS = 2025          # ostatni rok bilansu znany w grudniu 2026
FY, FM = 2026, 11         # miesiąc formowania: ostatni pełny miesiąc zwrotów (listopad 2026)


def skladniki_roku(y, uni, data, cov):
    """{cik: {bm, gpa, ag, iss}} dla roku bilansu y (kopia logiki panel_skladnikow dla pojedynczego roku)."""
    out = {}
    eq = {int(r["cik"]): r["val"] for r in bt.frame_rows(f"StockholdersEquity_{y}.json") if r["val"] > 0}
    gp_ = gp._mapa(f"GrossProfit_CY{y}.json")
    rev = [gp._mapa(f"{t}_CY{y}.json") for t in gp.PRZYCHOD]
    cst = [gp._mapa(f"{t}_CY{y}.json") for t in gp.KOSZT]
    a1, a0 = gp._mapa(f"Assets_{y}.json"), gp._mapa(f"Assets_{y-1}.json")
    for cik, d in data.items():
        c = {}
        cv = cov.get((cik, y))
        if cv and eq.get(cik):
            end, sh = cv
            Y, M = int(end[:4]), int(end[5:7])
            px = d["mon"].get((Y, M))
            if px:
                mcap = px[0] * v2.split_factor_after(d["splits"], Y, M, int(end[8:10])) * sh
                if mcap > 0:
                    c["bm"] = eq[cik] / mcap
        r = next((mp[cik] for mp in rev if cik in mp), None)
        k = next((mp[cik] for mp in cst if cik in mp), None)
        v = gp.oblicz_gpa(gp_.get(cik), r, k, a1.get(cik))
        if v is not None:
            c["gpa"] = v
        if a0.get(cik) and a0[cik] > 0 and a1.get(cik) and a1[cik] > 0:
            c["ag"] = a1[cik] / a0[cik] - 1
        prev = cov.get((cik, y - 1))
        if cv and prev and prev[1] > 0:
            S = 1.0
            for sts, ratio in d["splits"]:
                if kt.ts(prev[0]) < sts <= kt.ts(cv[0]):
                    S *= ratio
            c["iss"] = (cv[1] / S) / prev[1] - 1
        if c:
            out[cik] = c
    return out


def main(sesja="2026-12-15"):
    uni = bt.universe()
    data = {cik: d for cik, u in uni.items() if (d := v2.load_ev(u["ticker"]))}
    cov = bt.cover_map()
    comp = skladniki_roku(Y_BILANS, uni, data, cov)
    cand = []
    for cik, c in comp.items():
        d = data[cik]
        cur = d["mon"].get((FY, FM))
        if not cur:
            continue
        px_nom = cur[0] * v2.split_factor_after(d["splits"], FY, FM, calendar.monthrange(FY, FM)[1])
        dv = cur[0] * cur[2] if len(cur) > 2 else 0.0
        cand.append((px_nom, dv, (cik, {**c, "mom": kt.momentum_12_1(d["mon"], FY, FM)}, px_nom)))
    wyb = filters.wybierz(cand)
    print(f"uniwersum {len(uni)}, z cenami {len(data)}, ze składnikami {len(comp)}, po filtrze głównym {len(wyb)}")
    if len(wyb) < 300:
        sys.exit(f"ZA MAŁO SPÓŁEK PO FILTRZE ({len(wyb)}): dane niekompletne")
    wart = {k: np.array([w[1].get(k, float("nan")) for w in wyb], dtype=float) for k in kt.SKLADNIKI}
    x, liczba, rangi = kt.zloz(wart)
    ok = np.isfinite(x)
    idx = np.where(ok)[0]
    kolej = idx[np.argsort(-x[idx])]
    print(f"z kompozytem (>= {kt.MIN_SKL} składniki): {len(kolej)} | średnia liczba składników: {liczba[ok].mean():.2f}")
    tick = {cik: u["ticker"] for cik, u in uni.items()}
    sic = {cik: u["sic"] for cik, u in uni.items()}
    ranking = [{"t": tick[wyb[i][0]]} for i in kolej]
    model = {"sesja": sesja, "model": "kompozyt-v17", "rezim": "kompozyt fundamentalny (prereg #50), wagi czasowe tylko w teście; ranking bez wag czasowych",
             "ranking": ranking}
    (m.ROOT / "data" / "model_kompozyt_today.json").write_text(json.dumps(model, ensure_ascii=False, indent=1), encoding="utf-8")
    n = len(kolej)
    kw = max(1, round(n * 0.2))

    def wiersz(i, poz):
        cik, c, px_nom = wyb[i]
        return {"poz": poz, "ticker": tick[cik], "sic": sic[cik], "cena_nominalna": round(float(px_nom), 2), "kompozyt_ranga": round(float(x[i]), 3),
                "skladniki": {k: (None if not np.isfinite(wart[k][i]) else round(float(wart[k][i]), 4)) for k in kt.SKLADNIKI}, "liczba_skladnikow": int(liczba[i])}
    szczegoly = {"sesja": sesja, "n_w_rankingu": n, "kwintyl_n": kw,
                 "top25": [wiersz(i, p + 1) for p, i in enumerate(kolej[:25])], "dol10": [wiersz(i, n - 9 + p) for p, i in enumerate(kolej[-10:])],
                 "uwaga": "Ranking kompozytu NIE jest zweryfikowany (prereg #50: nierozstrzygnięte); to zapis do forward-logu, nie rekomendacja transakcji."}
    (m.ROOT / "data" / f"koszyk_kompozyt_{sesja}.json").write_text(json.dumps(szczegoly, ensure_ascii=False, indent=1), encoding="utf-8")
    print("top 12:", [r["ticker"] for r in szczegoly["top25"][:12]])
    print("dół 5:", [r["ticker"] for r in szczegoly["dol10"][-5:]])


if __name__ == "__main__":
    main(*sys.argv[1:])
