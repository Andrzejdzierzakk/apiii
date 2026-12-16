#!/usr/bin/env python3
"""DIAGNOSTYKA (nie werdykt): co by się stało, gdybyśmy 30.06.2026 kupili top 10 rankingu kompozytu (składniki prereg #50,
kompozyt-v17) i trzymali do ostatniej dostępnej ceny (14.12.2026). Benchmarki: średnia równoważona uniwersum po filtrze
głównym w tym samym dniu, SMH, „nie robić nic” (0%).

Uwagi konstrukcyjne:
- Zwroty = adjclose (dywidendy i splity po stronie Yahoo, jedna seria). Cena do filtru = nominalna (filters.py, poprawka v19).
- Okres 07–12.2026 leży w holdoucie (2025+): jednorazowe użycie na tej specyfikacji, odnotowane w prereg.
- Uniwersum = spółki notowane dziś (przeżywalność): wynik jest optymistycznie obciążony.
- Koszty: wynik brutto i netto (koszt zakładany, 0,2 pp round trip na spółkę) [ZAŁOŻENIE].
- Werdykt zgodnie z prereg: przy 6 miesiącach (<30 obserwacji) wynik jest NIEROZSTRZYGNIĘTY niezależnie od znaku.

Użycie: python3 -I scripts/top10_pol_roku.py   (wynik: data/top10_pol_roku_2026-06.json; log do /tmp)
"""
import calendar
import json
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bm_test_v2 as v2  # noqa: E402
import broad_test as bt  # noqa: E402
import filters  # noqa: E402
import koszyk_kompozyt as kk  # noqa: E402
import kompozyt_test as kt  # noqa: E402
import mde as mdemod  # noqa: E402
import prereg_gate  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
FY, FM = 2026, 6                 # formowanie: czerwiec 2026
BILANS = 2025                    # ostatni rok bilansu znany w czerwcu 2026
TRZYMANIE = [(2026, m) for m in range(7, 13)]   # lipiec–grudzień 2026 (grudzień = częściowy, ostatnia cena 14.12)
N_TOP = 10
KOSZT_RT_PP = 0.2                # [ZAŁOŻENIE] koszt round trip na spółkę, pp
PREREG = ROOT / "data" / "prereg" / "2026-12-16-top10_pol_roku.json"
PARAMS = {"test": "top10_pol_roku", "formowanie": "2026-06-30", "bilans": 2025, "n_top": 10, "trzymanie": "2026-07..2026-12",
          "koniec_ceny": "2026-12-14", "filtr": "FILTR_GLOWNY", "benchmarki": ["uniwersum_po_filtrze", "SMH", "nic"],
          "koszt_rt_pp": 0.2, "holdout_2025plus": True, "sd_zalozone_pp": 5.0}


def zwrot_calosc(d, start, koniec):
    """Zwrot łączny (adjclose) od świecy start do ostatniej dostępnej świecy koniec; None gdy brak."""
    a = d["mon"].get(start)
    b = d["mon"].get(koniec)
    if not a or not b or a[1] <= 0:
        return None
    return b[1] / a[1] - 1


def zwroty_miesieczne(d, start):
    out = []
    prev = d["mon"].get(start)
    for ym in TRZYMANIE:
        cur = d["mon"].get(ym)
        if not prev or not cur or prev[1] <= 0:
            return None
        out.append(cur[1] / prev[1] - 1)
        prev = cur
    return out


def main():
    brama = prereg_gate.require(PREREG, PARAMS)  # sys.exit gdy prereg/parametry/potok niezgodne
    uni = bt.universe()
    data = {cik: d for cik, u in uni.items() if (d := v2.load_ev(u["ticker"]))}
    cov = bt.cover_map()
    comp = kk.skladniki_roku(BILANS, uni, data, cov)
    cand = []
    for cik, c in comp.items():
        d = data[cik]
        cur = d["mon"].get((FY, FM))
        if not cur:
            continue
        px_nom = cur[0] * v2.split_factor_after(d["splits"], FY, FM, calendar.monthrange(FY, FM)[1])
        dv = cur[0] * cur[2] if len(cur) > 2 else 0.0
        cand.append((px_nom, dv, (cik, {**c, "mom": kt.momentum_12_1(d["mon"], FY, FM)})))
    wyb = filters.wybierz(cand)
    wart = {k: np.array([w[1].get(k, float("nan")) for w in wyb], dtype=float) for k in kt.SKLADNIKI}
    x, liczba, _ = kt.zloz(wart)
    ok = np.where(np.isfinite(x))[0]
    kolej = ok[np.argsort(-x[ok])]
    tick = {cik: u["ticker"] for cik, u in uni.items()}
    top = [wyb[i][0] for i in kolej[:N_TOP]]

    # zwroty łączne od czerwca do ostatniej świecy
    koniec = TRZYMANIE[-1]
    # Brak ceny końcowej = -100% (red-team 16.12: pominięcie zawyżałoby wynik przy przeżywalności). Prereg tego nie
    # precyzował: odchylenie odnotowane w wyniku, z wariantem bez brakujących jako wrażliwością.
    top_ret, top_miss = [], []
    for cik in top:
        r = zwrot_calosc(data[cik], (FY, FM), koniec)
        if r is None:
            top_miss.append(tick[cik])
            top_ret.append((tick[cik], -1.0))
        else:
            top_ret.append((tick[cik], r))
    uni_all = [zwrot_calosc(data[w[0]], (FY, FM), koniec) for w in wyb]
    uni_ret = [-1.0 if r is None else r for r in uni_all]
    uni_brak = sum(1 for r in uni_all if r is None)
    top_bez = [r for t_, r in top_ret if t_ not in top_miss]
    smh = v2.load_ev("SMH")
    smh_r = zwrot_calosc(smh, (FY, FM), koniec) if smh else None

    # miesięczne serie (dla t i MDE): równoważone średnie miesięczne top10 i uniwersum
    top_m = [zwroty_miesieczne(data[cik], (FY, FM)) for cik in top]
    top_m = [s for s in top_m if s]
    uni_m = [zwroty_miesieczne(data[w[0]], (FY, FM)) for w in wyb]
    uni_m = [s for s in uni_m if s]
    m_top = np.mean(np.array(top_m), axis=0)
    m_uni = np.mean(np.array(uni_m), axis=0)
    spread = m_top - m_uni
    n = len(spread)
    sd = float(np.std(spread, ddof=1)) if n > 1 else float("nan")
    t = float(np.mean(spread) / (sd / math.sqrt(n))) if sd and sd > 0 else float("nan")
    mde = (mdemod.mde_pp(sd, n) if n > 1 else float("nan"))

    top_mean = float(np.mean([r for _, r in top_ret])) if top_ret else float("nan")
    uni_mean = float(np.mean(uni_ret)) if uni_ret else float("nan")
    wynik = {
        "formowanie": f"{FY}-{FM:02d}-30", "koniec": f"{koniec[0]}-{koniec[1]:02d} (ostatnia dostepna cena 14.12.2026)",
        "uniwersum_po_filtrze": len(wyb), "z_kompozytem": int(len(kolej)),
        "top10": [t_ for t_, _ in top_ret], "top10_bez_ceny_koniec": top_miss,
        "zwrot_top10_brutto_pct": round(top_mean * 100, 2),
        "top10_brak_ceny_koniec_liczba": len(top_miss),
        "zwrot_top10_wrazliwosc_bez_brakow_pct": round(float(np.mean(top_bez)) * 100, 2) if top_bez else None,
        "uniwersum_brak_ceny_koniec_liczba": uni_brak,
        "zwrot_top10_netto_pct": round((top_mean - KOSZT_RT_PP / 100) * 100, 2),
        "zwrot_uniwersum_pct": round(uni_mean * 100, 2),
        "zwrot_smh_pct": None if smh_r is None else round(smh_r * 100, 2),
        "nie_robic_nic_pct": 0.0,
        "miesiecy": n, "spread_sredni_pp_mies": round(float(np.mean(spread)) * 100, 3),
        "sd_spreadu_pp_mies": round(sd * 100, 3) if sd == sd else None,
        "t": round(t, 3) if t == t else None,
        "mde_pp_mies": round(mde * 100, 3) if mde == mde else None,
        "werdykt": "NIEROZSTRZYGNIĘTY (n<30 obserwacji miesięcznych; diagnostyka opisowa)",
        "prereg": {"sciezka": str(PREREG.relative_to(ROOT)), "sha256": brama["sha256"], "proba_nr": brama["proba_nr"]},
    }
    out = ROOT / "data" / "top10_pol_roku_2026-06.json"
    out.write_text(json.dumps(wynik, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(wynik, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
