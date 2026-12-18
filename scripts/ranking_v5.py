#!/usr/bin/env python3
"""Ranking v5 (plan v2, po bramce JKP v2): kompozyt z 4 cech, które przeszły bramkę (reguła B) lub są ich pierwowzorem.
Cechy (średnia rang, równe wagi, wymagane >=3 z 4 składników; wszystkie „wyższe = lepsze"):
  ni_be      = zysk netto / kapitał własny (FY2025)                    [JKP: ni_be]
  ope_be     = zysk operacyjny / kapitał własny (FY2025)               [JKP: ope_be; uwaga: OperatingIncomeLoss jako przybliżenie operating profit]
  fcf_me     = (CFO − CapEx) / kapitalizacja (FY2025, cena z miesiąca okładki) [JKP: fcf_me]
  resff3     = rezydualne momentum: suma reszt FF3 z 11 miesięcy FM-11..FM-1; bety z 36 miesięcy FM-47..FM-12 (poza oknem
               momentum, bez look-ahead) [JKP: resff3_12_1; przybliżenie: zwroty adj. close Yahoo, FF3 z French]
NIE w v5: qmj (pełna definicja QMJ niezaimplementowana; ni_be/ope_be są jego częściowym pokryciem, korelacje 0,87/0,81).
Filtr główny jak w koszyk_kompozyt (cena nominalna >=5 USD, płynność 20. perc.). Formowanie: FY2025 bilans, FM=2026-11 (jak kompozyt v17).
To NIE jest test hipotezy (nie zmienia licznika prób); zapis do forward-logu. Wyjście: data/model_v5_today.json + data/ranking_v5_<sesja>.json.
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
import koszyk_kompozyt as kk  # noqa: E402

Y = 2025
FY, FM = 2026, 11
COMP = ["ni_be", "ope_be", "fcf_me", "resff3"]
MIN_SKL = 3
FRENCH = m.CACHE / "french" / "F-F_Research_Data_5_Factors_2x3_CSV.zip"


def ff3():
    """{(Y,M): (mkt, smb, hml, rf)} w ułamkach miesiąca z pliku French (5 czynników 2x3)."""
    import zipfile
    out = {}
    with zipfile.ZipFile(FRENCH) as z:
        for line in z.read(z.namelist()[0]).decode("utf-8", "ignore").splitlines():
            p = [x.strip() for x in line.split(",")]
            if len(p) >= 5 and p[0].isdigit() and len(p[0]) == 6:
                try:
                    v = [float(x) / 100 for x in p[1:5]]
                except ValueError:
                    continue
                out[(int(p[0][:4]), int(p[0][4:]))] = tuple(v[:3]) + (v[3],)
    return out


def resid_mom(mon, F):
    """Rezydualne 12-1: beta FF3 z okna FM-47..FM-12, suma reszt FM-11..FM-1. None przy braku danych."""
    def prev(k, n):
        y, mm = k
        t = y * 12 + mm - 1 - n
        return (t // 12, t % 12 + 1)
    def r(k):
        a, b = mon.get(k), mon.get(prev(k, 1))
        if a and b and b[1] and b[1] > 0 and a[1] is not None:
            return a[1] / b[1] - 1
        return None
    X, yv = [], []
    for n in range(47, 11, -1):
        k = prev((FY, FM), n)
        if k in F:
            rr = r(k)
            if rr is None:
                continue
            mk, smb, hml, rf = F[k]
            X.append([1.0, mk, smb, hml]); yv.append(rr - rf)
    if len(yv) < 24:
        return None
    X, yv = np.array(X), np.array(yv)
    beta = np.linalg.lstsq(X, yv, rcond=None)[0]
    tot, n_ok = 0.0, 0
    for n in range(11, 0, -1):  # FM-11..FM-1
        k = prev((FY, FM), n)
        rr = r(k)
        if rr is None or k not in F:
            return None
        mk, smb, hml, rf = F[k]
        pred = beta[0] + beta[1] * mk + beta[2] * smb + beta[3] * hml
        tot += (rr - rf) - pred; n_ok += 1
    return tot if n_ok == 11 else None


def rang(v):
    """Ranga 0..1 (wyższe lepsze), NaN zachowane."""
    v = np.asarray(v, dtype=float)
    out = np.full(v.shape, np.nan)
    ok = np.isfinite(v)
    if ok.sum() == 0:
        return out
    order = np.argsort(np.argsort(v[ok]))
    out[ok] = order / max(1, ok.sum() - 1)
    return out


def main(sesja="2026-12-15", prog_mcap="0", nazwa="v5-fund-resff3"):
    prog = float(prog_mcap)
    uni = bt.universe()
    data = {cik: d for cik, d in ((c, v2.load_ev(u["ticker"])) for c, u in uni.items()) if d}
    cov = bt.cover_map()
    eq = {int(r["cik"]): r["val"] for r in bt.frame_rows(f"StockholdersEquity_{Y}.json") if r["val"] > 0}
    ni = gp._mapa(f"NetIncomeLoss_CY{Y}.json")
    ocf = gp._mapa(f"NetCashProvidedByUsedInOperatingActivities_CY{Y}.json")
    capex = gp._mapa(f"PaymentsToAcquirePropertyPlantAndEquipment_CY{Y}.json")
    opi = gp._mapa(f"OperatingIncomeLoss_CY{Y}.json")
    F = ff3()
    cand, feats = [], {}
    for cik, d in data.items():
        cur = d["mon"].get((FY, FM))
        if not cur:
            continue
        px_nom = cur[0] * v2.split_factor_after(d["splits"], FY, FM, calendar.monthrange(FY, FM)[1])
        dv = cur[0] * cur[2] if len(cur) > 2 else 0.0
        cv = cov.get((cik, Y))
        mcap = None
        if cv and eq.get(cik):
            end, sh = cv
            px = d["mon"].get((int(end[:4]), int(end[5:7])))
            if px:
                mcap = px[0] * v2.split_factor_after(d["splits"], int(end[:4]), int(end[5:7]), int(end[8:10])) * sh
        c = {"mcap": mcap if mcap else float("nan")}
        if cik in eq and cik in ni:
            c["ni_be"] = ni[cik] / eq[cik]
        if cik in eq and cik in opi:
            c["ope_be"] = opi[cik] / eq[cik]
        if mcap and mcap > 0 and cik in ocf and cik in capex:
            c["fcf_me"] = (ocf[cik] - capex[cik]) / mcap
        rm = resid_mom(d["mon"], F)
        if rm is not None:
            c["resff3"] = rm
        cand.append((px_nom, dv, cik))
        feats[cik] = c
    wyb = filters.wybierz(cand)
    if prog > 0:
        wyb = [c for c in wyb if np.isfinite(feats[c].get("mcap", np.nan)) and feats[c]["mcap"] >= prog]
    if len(wyb) < 300:
        sys.exit(f"ZA MAŁO SPÓŁEK PO FILTRZE ({len(wyb)})")
    ciki = list(wyb)
    wart = {k: np.array([feats[c].get(k, np.nan) for c in ciki], dtype=float) for k in COMP}
    R = {k: rang(wart[k]) for k in COMP}
    rr = np.vstack([R[k] for k in COMP])
    liczba = np.isfinite(rr).sum(axis=0)
    with np.errstate(invalid="ignore"):
        x = np.nanmean(rr, axis=0)
    x[liczba < MIN_SKL] = np.nan
    idx = np.where(np.isfinite(x))[0]
    kolej = idx[np.argsort(-x[idx])]
    tick = {c: u["ticker"] for c, u in uni.items()}
    print(f"uniwersum {len(uni)} | z cenami {len(data)} | po filtrze {len(wyb)} | z v5 (>=3 składniki) {len(kolej)}")
    for k in COMP:
        print(f"  pokrycie {k}: {int(np.isfinite(wart[k]).sum())}")
    ranking = [{"t": tick[ciki[i]]} for i in kolej]
    (m.ROOT / "data" / (f"model_{nazwa.replace('-','_')}_today.json")).write_text(json.dumps(
        {"sesja": sesja, "model": nazwa, "rezim": "ranking po bramce JKP v2 (bez kapitału; forward-log)", "ranking": ranking},
        ensure_ascii=False, indent=1), encoding="utf-8")
    det = [{"poz": p + 1, "ticker": tick[ciki[i]], "x": round(float(x[i]), 3), **{k: (None if not np.isfinite(wart[k][i]) else round(float(wart[k][i]), 4)) for k in COMP}}
           for p, i in enumerate(kolej)]
    (m.ROOT / "data" / f"ranking_{nazwa}_{sesja}.json").write_text(json.dumps({"sesja": sesja, "n": len(kolej), "top25": det[:25], "dol10": det[-10:],
        "uwaga": "Ranking v5 bez testu; składniki qmj pominięty; resff3 przybliżony. Nie rekomendacja transakcji."}, ensure_ascii=False, indent=1), encoding="utf-8")
    print("top 12:", [r["ticker"] for r in det[:12]])
    return {"wart": wart, "ciki": ciki, "tick": tick, "x": x, "kolej": kolej}


if __name__ == "__main__":
    main(*sys.argv[1:])
