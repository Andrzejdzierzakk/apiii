#!/usr/bin/env python3
"""Kompozyt fundamentalny (wartość, rentowność, niska inwestycja, niska emisja, momentum) na szerokim uniwersum USA bez finansów.

SKŁAD Z LITERATURY, nie z naszych wyników: B/M (+), GP/A (+), wzrost aktywów r/r (-), emisja akcji r/r z korektą splitów (-), momentum 12-1 (+).
Kompozyt = średnia rang składników (każda ranga w przekroju po filtrze głównym, znormalizowana do (-0,5; 0,5], po uwzględnieniu znaku), minimum 3 składniki,
potem ranga kompozytu. Test: Fama-MacBeth (jak fm_test.py), formowanie wrzesień roku t+1, trzymanie 12 mies., NW(12), bootstrap po latach, werdykt maszynowy.
Dodatkowo (opisowo, bez werdyktu): nachylenia pojedynczych składników na tej samej próbie oraz estymata bayesowska z priorem z długich danych Frencha.
OBCIĄŻENIA: jak w broad_test.py/fm_test.py (przeżywalność, ramki = wartości najnowsze, brak kosztów, holdout niewydzielony).
Użycie: python3 -I scripts/kompozyt_test.py data/prereg/<plik>.json   |   --print-params
"""
import json
import math
import sys
import warnings
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bm_test_20y as m  # noqa: E402
import boot as bootmod  # noqa: E402
import mde as mdemod  # noqa: E402
import bm_test_v2 as v2  # noqa: E402
import broad_test as bt  # noqa: E402
import filters  # noqa: E402
import fm_test as fm  # noqa: E402
import gpa_test as gp  # noqa: E402
import pipeline_freeze  # noqa: E402
import prereg_gate  # noqa: E402

WAGI_CZASOWE = {"ostatnie_5_lat": 1.0, "5_do_10_lat": 0.6, "starsze": 0.3, "odniesienie": "2026-09", "uwaga": "wagi ustalone z góry [ZAŁOŻENIE], wg wskazania, że nowsze dane są cenniejsze"}
REF_IDX = 2026 * 12 + 8   # wrzesień 2026 = ostatni miesiąc zwrotów dla formowania we wrześniu 2025 (rok bilansu 2024)
SKLADNIKI = {"bm": +1, "gpa": +1, "ag": -1, "iss": -1, "mom": +1}
MIN_SKL = 3
FORM_M = 9
PRIOR = {"zrodlo": "data/french_check.json (średnie pełne okresy: HML 0,30; RMW 0,24; CMA 0,25; MOM 0,61 %/mies.)", "srednia_pelnych": 0.35,
         "warianty": {"bez_dyskonta": {"mu": 0.35, "sd": 0.30}, "dyskonto_50pct": {"mu": 0.175, "sd": 0.30}}}
PARAMS = {"test": "kompozyt_fm_broad", "skladniki": SKLADNIKI, "min_skladnikow": MIN_SKL, "waga": "rowna_rang", "filtr_glowny": filters.FILTR_GLOWNY,
          "wykluczenia": "finanse_SIC_6000_6999", "formowanie": "wrzesien_t+1_trzymanie_12", "nw_lag": fm.NW_LAG, "min_przekroj": fm.MIN_PRZEKROJ,
          "podokresy_rok_bilansu": list(fm.PODOKRESY), "zwroty": "adjclose_winsoryzowane_1_99", "prior": PRIOR, "wagi_czasowe": WAGI_CZASOWE, "decyzja": "werdykt_fm_test_na_statystyce_wazonej"}


def ts(s):
    return int(datetime.strptime(s, "%Y-%m-%d").replace(tzinfo=timezone.utc).timestamp())


def ranga_srednia(x):
    """Ranga w przekroju z uśrednianiem remisów, znormalizowana do [-0,5; 0,5] (n>=2)."""
    x = np.asarray(x, dtype=float)
    n = len(x)
    _, inv, cnt = np.unique(x, return_inverse=True, return_counts=True)
    cum = np.cumsum(cnt)
    avg = (cum - cnt + cum - 1) / 2.0
    return avg[inv] / (n - 1) - 0.5


def zloz(wartosci):
    """wartosci: dict składnik -> tablica (n) z NaN. Zwraca (ranga_kompozytu (n, NaN gdzie <MIN_SKL składników), liczba_skladnikow (n), rangi_skladnikow dict)."""
    n = len(next(iter(wartosci.values())))
    rangi = {}
    for k, znak in SKLADNIKI.items():
        v = np.asarray(wartosci[k], dtype=float)
        ok = np.isfinite(v)
        r = np.full(n, np.nan)
        if ok.sum() >= 20:
            r[ok] = ranga_srednia(v[ok]) * znak
        rangi[k] = r
    M = np.vstack([rangi[k] for k in SKLADNIKI])
    liczba = np.isfinite(M).sum(axis=0)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        sr = np.nanmean(M, axis=0)
    sr = np.where(liczba >= MIN_SKL, sr, np.nan)
    ok = np.isfinite(sr)
    x = np.full(n, np.nan)
    if ok.sum() >= 2:
        x[ok] = ranga_srednia(sr[ok])
    return x, liczba, rangi


def momentum_12_1(mon, fy, fm_):
    a, b = mon.get(m.next_month(fy, fm_, -1)), mon.get(m.next_month(fy, fm_, -12))
    if a and b and b[1] > 0:
        return a[1] / b[1] - 1
    return float("nan")


def posterior(est, se, mu, sd):
    """Normalny prior N(mu, sd^2) i estymata N(est, se^2): średnia i sd rozkładu a posteriori (jednostki jak wejście)."""
    w0, w1 = 1 / sd ** 2, 1 / se ** 2
    return (mu * w0 + est * w1) / (w0 + w1), math.sqrt(1 / (w0 + w1))


def panel_skladnikow(uni, data):
    """{(cik, y): {bm, gpa, ag, iss}} z paneli B/M i GP/A, ramek Assets oraz okładek dei."""
    out = {}
    for cik, (d, b) in bt.build_panel(uni, data).items():
        for y, v in b.items():
            out.setdefault((cik, y), {})["bm"] = v
    for cik, (d, b) in gp.build_panel_gpa(uni, data).items():
        for y, v in b.items():
            out.setdefault((cik, y), {})["gpa"] = v
    aktywa = {y: gp._mapa(f"Assets_{y}.json") for y in range(2008, 2025)}
    for y in range(2009, 2025):
        for cik, a1 in aktywa[y].items():
            a0 = aktywa[y - 1].get(cik)
            if cik in data and a0 and a0 > 0 and a1 and a1 > 0:
                out.setdefault((cik, y), {})["ag"] = a1 / a0 - 1
    cov = bt.cover_map()
    for (cik, y), (end, sh) in cov.items():
        prev = cov.get((cik, y - 1))
        if cik in data and prev and prev[1] > 0:
            S = 1.0
            for sts, ratio in data[cik]["splits"]:
                if ts(prev[0]) < sts <= ts(end):
                    S *= ratio
            out.setdefault((cik, y), {})["iss"] = (sh / S) / prev[1] - 1
    return out


def przekroje_kompozyt(data, comp, filtr, form_m=FORM_M):
    """Dla roku bilansu y: (x_kompozytu, R, rangi składników) po filtrze, tylko wiersze z kompozytem."""
    out = {}
    for y in range(2008, 2025):
        fy, fmm = y + 1, form_m
        cand = []
        for cik, d in data.items():
            c = comp.get((cik, y))
            cur = d["mon"].get((fy, fmm))
            if not c or not cur:
                continue
            px_nom = cur[0] * v2.split_factor_after(d["splits"], fy, fmm, __import__("calendar").monthrange(fy, fmm)[1])
            dv = cur[0] * cur[2] if len(cur) > 2 else 0.0
            rets = []
            for k in range(1, 13):
                a, p = d["mon"].get(m.next_month(fy, fmm, k)), d["mon"].get(m.next_month(fy, fmm, k - 1))
                rets.append(a[1] / p[1] - 1 if a and p and p[1] > 0 else float("nan"))
            cand.append((px_nom, dv, ({**c, "mom": momentum_12_1(d["mon"], fy, fmm)}, rets)))
        rows = filters.wybierz(cand) if filtr else [c[2] for c in cand]
        if len(rows) < fm.MIN_PRZEKROJ:
            continue
        wart = {k: np.array([r[0].get(k, float("nan")) for r in rows], dtype=float) for k in SKLADNIKI}
        x, liczba, rangi = zloz(wart)
        ok = np.isfinite(x)
        if ok.sum() < fm.MIN_PRZEKROJ:
            continue
        R = fm.winsoryzuj(np.array([r[1] for r in rows], dtype=float))
        out[y] = (x[ok], R[ok], {k: rangi[k][ok] for k in SKLADNIKI}, float(liczba[ok].mean()))
    return out


def nachylenia_maska(x, R):
    """Nachylenia przy braku x (NaN) dla części wierszy: wiersze bez x wyłączone."""
    Rm = np.where(np.isfinite(x)[:, None], R, np.nan)
    return fm.nachylenia(np.where(np.isfinite(x), x, 0.0), Rm)


def seria_skladnika(przek, k):
    res = []
    for y in sorted(przek):
        R, rangi = przek[y][1], przek[y][2]
        for s in nachylenia_maska(rangi[k] / SKLADNIKI[k], R):   # ranga bez znaku: oczekiwane nachylenie wg literatury ma znak SKLADNIKI[k]
            res.append((y, float(s)))
    return res


def waga_miesiaca(idx):
    """idx = rok*12 + (miesiąc-1) miesiąca zwrotu; waga wg wieku względem REF_IDX."""
    wiek = (REF_IDX - idx) / 12.0
    return 1.0 if wiek <= 5 else (0.6 if wiek <= 10 else 0.3)


def seria_czasowa(przek, x_override=None, delta=0.0, rng=None, form_m=FORM_M):
    """Lista (rok_bilansu, nachylenie, waga) dla każdego miesiąca zwrotu; opcjonalnie permutacja x i wstrzyknięty efekt (placebo/moc)."""
    out = []
    for y in sorted(przek):
        x, R = przek[y][0], przek[y][1]
        if x_override == "permutacja":
            x = rng.permutation(x)
        Rr = R + delta * x[:, None] if delta else R
        for k, s in enumerate(fm.nachylenia(x, Rr)):
            idx = (y + 1) * 12 + (form_m - 1) + 1 + k
            out.append((y, float(s), waga_miesiaca(idx)))
    return out


def statystyki_wazone(seria, a, b, lag=fm.NW_LAG):
    """Średnia ważona, błąd NW na ważonych resztach g_t=w_t*(b_t-mu), t, MDE, bootstrap ważony po latach."""
    sub = [(y, s, w) for y, s, w in seria if a <= y <= b and np.isfinite(s)]
    if len(sub) < lag + 5:
        return None
    s = np.array([x[1] for x in sub])
    w = np.array([x[2] for x in sub])
    mu = float((w * s).sum() / w.sum())
    g = w * (s - mu)
    T = len(g)
    v = (g * g).sum()
    for l in range(1, lag + 1):
        v += 2 * (1 - l / (lag + 1)) * (g[l:] * g[:-l]).sum()
    se = math.sqrt(max(v, 1e-18)) / w.sum()
    lata = {}
    for y, sl, wi in sub:
        lata.setdefault(y, []).append((sl, wi))
    roczne = [sum(sl * wi for sl, wi in v_) / sum(wi for _, wi in v_) for _, v_ in sorted(lata.items())]
    wagi_lat = [sum(wi for _, wi in v_) for _, v_ in sorted(lata.items())]
    bt_ = bootmod.boot_mean_wazone(roczne, wagi_lat, blok_lat=1)
    return {"srednia_mies_pp": round(mu * 100, 4), "t_NW": round(mu / se, 2), "se_NW_pp": round(se * 100, 4),
            "MDE_pp_mies_80pct": round(mdemod.mde_t(se, max(len(roczne) - 1, 1)) * 100, 4), "miesiecy": T, "lat": len(roczne),
            "n_efektywne_Kisha": round(float(w.sum() ** 2 / (w ** 2).sum()), 1),
            "boot_p": bt_["p_boot"] if bt_ else None,
            "boot_ci95_pp": [round(bt_["ci95"][0] * 100, 4), round(bt_["ci95"][1] * 100, 4)] if bt_ else None,
            "boot_rozstrzygajace": bt_["rozstrzygajace"] if bt_ else None}


def wszystkie_wazone(seria):
    out = {n: statystyki_wazone(seria, a, b) for n, (a, b) in fm.PODOKRESY.items()}
    out["caly"] = statystyki_wazone(seria, 2000, 2100)
    return out


def placebo_wazone(przek, prereg_json, n=100, seed=20261215):
    rng = np.random.default_rng(seed)
    sr, pelna = [], []
    for _ in range(n):
        seria = seria_czasowa(przek, "permutacja", 0.0, rng)
        wyn = wszystkie_wazone(seria)
        if wyn["caly"]:
            sr.append(wyn["caly"]["srednia_mies_pp"])
            pelna.append(fm.werdykt(wyn, prereg_json)["werdykt"] == "SPEŁNIA_KRYTERIUM")
    return {"prob": len(sr), "srednia_pp": round(float(np.mean(sr)), 4), "sd_pp": round(float(np.std(sr, ddof=1)), 4),
            "odsetek_pelnej_reguly": round(float(np.mean(pelna)), 3)}


def main():
    if "--print-params" in sys.argv:
        print(json.dumps(PARAMS, ensure_ascii=False))
        return
    if len(sys.argv) < 2:
        sys.exit("wymagany prereg: python3 -I scripts/kompozyt_test.py <data/prereg/...json>")
    gate = prereg_gate.require(sys.argv[1], PARAMS)
    prereg_json = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    bt.sprawdz_dane()
    brak = [f"GrossProfit_CY{y}.json" for y in range(2009, 2025) if not (m.CACHE / "sec_frames" / f"GrossProfit_CY{y}.json").exists()]
    brak += [f"Assets_{y}.json" for y in range(2008, 2025) if not (m.CACHE / "sec_frames" / f"Assets_{y}.json").exists()]
    if brak:
        sys.exit(f"BRAK DANYCH: {brak[:3]}")
    uni = bt.universe()
    data = {cik: d for cik, u in uni.items() if (d := v2.load_ev(u["ticker"]))}
    comp = panel_skladnikow(uni, data)
    print(f"spółek z cenami {len(data)}, par (spółka, rok) ze składnikami {len(comp)}")
    if len(comp) < 5000:
        sys.exit(f"ZA MAŁY PANEL ({len(comp)} < 5000)")
    res = {}
    for nazwa, filtr in (("bez_filtra", False), ("filtr_glowny", True)):
        przek = przekroje_kompozyt(data, comp, filtr)
        pk_ = {y: (przek[y][0], przek[y][1]) for y in przek}
        res[nazwa] = {"n_po_latach": {y: len(przek[y][0]) for y in sorted(przek)},
                      "srednia_liczba_skladnikow_po_latach": {y: round(przek[y][3], 2) for y in sorted(przek)},
                      "wazone": wszystkie_wazone(seria_czasowa(pk_)), "rowne_wagi": fm.wszystkie(fm.szereg(pk_))}
        if filtr:
            pg = przek
    res["werdykt_filtr_glowny"] = fm.werdykt(res["filtr_glowny"]["wazone"], prereg_json)
    pk = {y: (pg[y][0], pg[y][1]) for y in pg}
    res["placebo"] = placebo_wazone(pk, prereg_json)
    res["skladniki_opisowo"] = {k: fm.wszystkie(seria_skladnika(pg, k)) for k in SKLADNIKI}
    c = res["filtr_glowny"]["wazone"]["caly"]
    res["bayes"] = {nazwa: dict(zip(("srednia_pp", "sd_pp"), [round(v, 4) for v in posterior(c["srednia_mies_pp"], c["se_NW_pp"], p["mu"], p["sd"])]))
                    for nazwa, p in PRIOR["warianty"].items()}
    res["bayes"]["wejscie"] = {"estymata_pp": c["srednia_mies_pp"], "se_NW_pp": c["se_NW_pp"]}
    meta = {"prereg": gate, "pipeline": pipeline_freeze.load()["wersja"], "parametry": PARAMS}
    prereg_gate.sciezka_wyniku(sys.argv[1]).write_text(json.dumps({"_meta": meta, **res}, ensure_ascii=False, indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o)), encoding="utf-8")
    for k in ("bez_filtra", "filtr_glowny"):
        print("==", k, "n po latach:", res[k]["n_po_latach"])
        for wariant in ("wazone", "rowne_wagi"):
            for per in list(fm.PODOKRESY) + ["caly"]:
                s = res[k][wariant][per]
                if s:
                    print(f"  [{wariant}] {per}: nachylenie {s['srednia_mies_pp']:+.3f} pp/mies | t_NW {s['t_NW']} | boot_p {s['boot_p']} | MDE {s['MDE_pp_mies_80pct']} | lat {s['lat']}")
    print("WERDYKT wg prereg:", json.dumps(res["werdykt_filtr_glowny"], ensure_ascii=False))
    print("placebo:", json.dumps(res["placebo"], ensure_ascii=False))
    print("składniki opisowo (cały okres; oczekiwany znak):")
    for k, v in res["skladniki_opisowo"].items():
        s = v["caly"]
        print(f"  {k} ({'+' if SKLADNIKI[k] > 0 else '-'}): {s['srednia_mies_pp']:+.3f} pp/mies | t_NW {s['t_NW']}")
    print("bayes:", json.dumps(res["bayes"], ensure_ascii=False))


if __name__ == "__main__":
    main()
