#!/usr/bin/env python3
"""Fama-MacBeth: miesięczne regresje przekrojowe zwrotu na randze B/M, szerokie uniwersum, filtr główny.

Konstrukcja (zgodna z prereg): dla roku bilansu y próba = spółki z B/M (okładki 10-K, kapitał z ramek) po filtrze głównym w czerwcu y+1,
stała na 12 miesięcy (lipiec y+1 .. czerwiec y+2). Regresor = ranga B/M w przekroju znormalizowana do (-0,5; 0,5], więc nachylenie = oczekiwana
różnica zwrotu miesięcznego między najwyższym a najniższym B/M (jak spread kwintylowy, ale z wszystkich spółek). Zwroty (adjclose) winsoryzowane 1/99% w przekroju miesiąca.
Statystyki: średnie nachylenie, t Newey-West (opóźnienie 12; Bartlett), średnie roczne + bootstrap blokowy po latach (boot.py), MDE = (1,96+0,8416)*SE_NW.
Kontrole: placebo (permutacja rang B/M w przekroju roku, 50 prób) i moc (wstrzyknięte nachylenie 0,25 i 0,5 pp/mies., 50 prób).
OBCIĄŻENIA jak w broad_test.py: przeżywalność, brak kosztów, kapitał z ramek (ostatnio złożony), tickers[0].
Użycie: python3 -I scripts/fm_test.py data/prereg/<plik>.json > /tmp/fm.log 2>&1   |   --print-params
"""
import calendar
import json
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import boot as bootmod  # noqa: E402
import bm_test_20y as m  # noqa: E402
import bm_test_v2 as v2  # noqa: E402
import broad_test as bt  # noqa: E402
import filters  # noqa: E402
import mde as mdemod  # noqa: E402
import pipeline_freeze  # noqa: E402
import prereg_gate  # noqa: E402

NW_LAG = 12
MIN_PRZEKROJ = 100
PODOKRESY = {"2008-2018": (2008, 2018), "2019-2024": (2019, 2024)}
Z_ALFA, Z_MOC = 1.96, 0.8416
PARAMS = {"test": "fm_bm_broad", "filtr_glowny": filters.FILTR_GLOWNY, "regresor": "ranga_przekroju_BM_(-0.5,0.5]",
          "zwroty": "adjclose_winsoryzowane_1_99_w_przekroju_miesiaca", "nw_lag": NW_LAG, "min_przekroj": MIN_PRZEKROJ,
          "podokresy_rok_bilansu": ["2008-2018", "2019-2024"], "warianty": ["bez_filtra", "filtr_glowny"],
          "placebo": "permutacja_rang_100_pelna_regula", "moc": "wstrzykniecie_0.25_0.5pp_100_prob_pelna_regula", "prog_t": "max(1.96,t_crit(lat-1))",
          "decyzja": "znak_obu_podokresow_i_calosci_NWt_ponad_prog_klastrow_boot_roczny_p_ponizej_0.05_efekt_ponad_MDE"}


def ranga(x):
    """Ranga w przekroju znormalizowana do [-0,5; 0,5] (n>=2)."""
    n = len(x)
    return np.argsort(np.argsort(x)).astype(float) / (n - 1) - 0.5


def winsoryzuj(R, lo=1, hi=99):
    """Przycina każdą kolumnę (miesiąc) do percentyli lo/hi liczonych na wartościach skończonych."""
    out = R.copy()
    for k in range(R.shape[1]):
        col = R[:, k]
        ok = np.isfinite(col)
        if ok.sum() >= 10:
            a, b = np.percentile(col[ok], [lo, hi])
            out[ok, k] = np.clip(col[ok], a, b)
    return out


def nachylenia(x, R):
    """OLS z wyrazem wolnym: nachylenie zwrotu miesięcznego na x, osobno dla każdej kolumny R (NaN pomijane)."""
    msk = np.isfinite(R)
    n = msk.sum(axis=0).astype(float)
    Rz = np.where(msk, R, 0.0)
    with np.errstate(invalid="ignore", divide="ignore"):
        xbar = (x[:, None] * msk).sum(axis=0) / n
        rbar = Rz.sum(axis=0) / n
        dx = (x[:, None] - xbar[None, :]) * msk
        sxx = (dx ** 2).sum(axis=0)
        sxy = (dx * (Rz - rbar[None, :])).sum(axis=0)
        return np.where((n >= 10) & (sxx > 0), sxy / sxx, np.nan)


def nw(b, lag=NW_LAG):
    """Średnia, błąd standardowy Newey-West (Bartlett) i t dla szeregu b."""
    b = np.asarray(b, dtype=float)
    b = b[np.isfinite(b)]
    T = len(b)
    if T < lag + 5:
        return None
    mu = b.mean()
    e = b - mu
    s = (e * e).sum() / T
    for l in range(1, lag + 1):
        s += 2 * (1 - l / (lag + 1)) * (e[l:] * e[:-l]).sum() / T
    se = math.sqrt(max(s, 1e-18) / T)
    return {"srednia": mu, "se": se, "t": mu / se, "T": T}


def przekroje(panel, filtr, form_m=6):
    """Dla każdego roku bilansu y: (x_ranga, R_zwinsoryzowane[n,12]) po filtrze; None gdy przekrój < MIN_PRZEKROJ."""
    out = {}
    for y in range(2005, 2025):
        fy, fm = y + 1, form_m
        cand = []
        for cik, (d, b) in panel.items():
            if y not in b:
                continue
            cur = d["mon"].get((fy, fm))
            if not cur:
                continue
            px_nom = cur[0] * v2.split_factor_after(d["splits"], fy, fm, calendar.monthrange(fy, fm)[1])
            dv = cur[0] * cur[2] if len(cur) > 2 else 0.0
            rets = []
            for k in range(1, 13):
                a, p = d["mon"].get(m.next_month(fy, fm, k)), d["mon"].get(m.next_month(fy, fm, k - 1))
                rets.append(a[1] / p[1] - 1 if a and p and p[1] > 0 else float("nan"))
            cand.append((px_nom, dv, (b[y], rets)))
        rows = filters.wybierz(cand) if filtr else [c[2] for c in cand]
        if len(rows) < MIN_PRZEKROJ:
            continue
        x = ranga(np.array([r[0] for r in rows]))
        R = winsoryzuj(np.array([r[1] for r in rows], dtype=float))
        out[y] = (x, R)
    return out


def szereg(przek, x_override=None, delta=0.0, rng=None):
    """Zwraca listę (rok_bilansu, nachylenie) dla wszystkich miesięcy; x_override/delta do placebo i wstrzyknięcia."""
    res = []
    for y in sorted(przek):
        x, R = przek[y]
        if x_override == "permutacja":
            x = rng.permutation(x)
        Rr = R + delta * x[:, None] if delta else R
        for s in nachylenia(x, Rr):
            res.append((y, float(s)))
    return res


def statystyki(seria, a, b):
    sub = [s for (y, s) in seria if a <= y <= b and np.isfinite(s)]
    st = nw(sub)
    if st is None:
        return None
    lata = {}
    for y, s in seria:
        if a <= y <= b and np.isfinite(s):
            lata.setdefault(y, []).append(s)
    roczne = [float(np.mean(v)) for _, v in sorted(lata.items())]
    bt_ = bootmod.boot_mean(roczne, blok_lat=1)
    return {"srednia_mies_pp": round(st["srednia"] * 100, 4), "t_NW": round(st["t"], 2), "se_NW_pp": round(st["se"] * 100, 4),
            "MDE_pp_mies_80pct": round(mdemod.mde_t(st["se"], max(len(roczne) - 1, 1)) * 100, 4), "miesiecy": st["T"], "lat": len(roczne),
            "boot_p": bt_["p_boot"] if bt_ else None, "boot_ci95_pp": [round(bt_["ci95"][0] * 100, 4), round(bt_["ci95"][1] * 100, 4)] if bt_ else None,
            "boot_rozstrzygajace": bt_["rozstrzygajace"] if bt_ else None}


def wszystkie(seria):
    out = {name: statystyki(seria, a, b) for name, (a, b) in PODOKRESY.items()}
    out["caly"] = statystyki(seria, 2000, 2100)
    return out


def werdykt(wyn, prereg_json):
    kier, mde = prereg_json["kierunek"], prereg_json["mde_pp_mies"]
    if any(wyn.get(k) is None for k in list(PODOKRESY) + ["caly"]):
        return {"werdykt": "NIEROZSTRZYGNIĘTE", "powod": "brak danych w podokresie"}
    c = wyn["caly"]
    war = {"ten_sam_znak_zgodny_z_kierunkiem": all(wyn[k]["srednia_mies_pp"] * kier > 0 for k in list(PODOKRESY) + ["caly"]),
           "t_NW_ponad_prog_klastrow": abs(c["t_NW"]) > max(Z_ALFA, mdemod.t_crit_5pct(max(c["lat"] - 1, 1))),
           "boot_p_ponizej_0.05": bool(c["boot_p"] is not None and c["boot_p"] < 0.05 and c["boot_rozstrzygajace"]),
           "efekt_ponad_MDE_prereg": abs(c["srednia_mies_pp"]) >= mde}
    war = {k: bool(v) for k, v in war.items()}
    return {"werdykt": "SPEŁNIA_KRYTERIUM" if all(war.values()) else "NIEROZSTRZYGNIĘTE", "warunki": war,
            "prog_t_klastrow": max(Z_ALFA, mdemod.t_crit_5pct(max(c["lat"] - 1, 1))),
            "MDE_prereg_pp_mies": mde, "MDE_zmierzone_pp_mies": c["MDE_pp_mies_80pct"],
            "moc_wystarczajaca": bool(c["MDE_pp_mies_80pct"] <= mde),
            "uwaga": "przeżywalność (brak spółek zdelistowanych) może zawyżać dodatni efekt; wynik nigdy nie jest potwierdzający bez forward-log"}


def _pelna_regula(seria, prereg_json):
    """Pełny werdykt (podokresy + bootstrap + progi) dla szeregu nachyleń."""
    return werdykt(wszystkie(seria), prereg_json)["werdykt"] == "SPEŁNIA_KRYTERIUM"


def placebo(przek, prereg_json, n=100, seed=20261215):
    rng = np.random.default_rng(seed)
    sr, ist, pelna = [], [], []
    for _ in range(n):
        seria = szereg(przek, "permutacja", 0.0, rng)
        st = nw([x for _, x in seria])
        if st:
            sr.append(st["srednia"] * 100)
            ist.append(abs(st["t"]) > Z_ALFA)
            pelna.append(_pelna_regula(seria, prereg_json))
    return {"prob": len(sr), "srednia_pp": round(float(np.mean(sr)), 4), "sd_pp": round(float(np.std(sr, ddof=1)), 4),
            "odsetek_t_NW_ponad_1.96": round(float(np.mean(ist)), 3), "odsetek_pelnej_reguly": round(float(np.mean(pelna)), 3)}


def moc(przek, prereg_json, n=100, seed=20261216):
    rng = np.random.default_rng(seed)
    out = {}
    for delta in (0.0025, 0.005):
        det, pelna, est = [], [], []
        for _ in range(n):
            seria = szereg(przek, "permutacja", delta, rng)
            st = nw([x for _, x in seria])
            if st:
                det.append(st["t"] > Z_ALFA)
                est.append(st["srednia"] * 100)
                pelna.append(_pelna_regula(seria, prereg_json))
        out[f"delta_{delta*100:.2f}pp"] = {"wykrycia_t_NW": round(float(np.mean(det)), 3), "wykrycia_pelna_regula": round(float(np.mean(pelna)), 3),
                                          "srednia_estymata_pp": round(float(np.mean(est)), 4)}
    return out


ODSETEK_ZNIKAN = 0.0839   # średni roczny odsetek filerów znikających z ramek XBRL 2009-2023 [PRZETESTOWANE, scripts/delist_sensitivity.py]


def scenariusze_przezywalnosci():
    """Szacunek zawyżenia nachylenia (pp/mies.) przez brak zdelistowanych: ODSETEK*(k-1)*f*|L|/12*100; k=ryzyko górnego/dolnego końca rang, f=udział delistingów wynikowych."""
    out = []
    for k in (1.5, 2, 3):
        for f in (0.25, 0.5, 1.0):
            for L in (0.3, 1.0):
                out.append({"k": k, "f": f, "L": L, "zawyzenie_pp_mies": round(ODSETEK_ZNIKAN * (k - 1) * f * L / 12 * 100, 3)})
    return out


def main():
    if "--print-params" in sys.argv:
        print(json.dumps(PARAMS, ensure_ascii=False))
        return
    if len(sys.argv) < 2:
        sys.exit("wymagany prereg: python3 -I scripts/fm_test.py <data/prereg/...json>")
    gate = prereg_gate.require(sys.argv[1], PARAMS)
    prereg_json = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    bt.sprawdz_dane()
    uni = bt.universe()
    data = {cik: d for cik, u in uni.items() if (d := v2.load_ev(u["ticker"]))}
    panel = bt.build_panel(uni, data)
    print(f"spółek: uniwersum {len(uni)}, z cenami {len(data)}, z B/M {len(panel)}")
    if len(panel) < 1000:
        sys.exit(f"ZA MAŁY PANEL ({len(panel)} < 1000)")
    res = {}
    for nazwa, filtr in (("bez_filtra", False), ("filtr_glowny", True)):
        przek = przekroje(panel, filtr)
        res[nazwa] = {"n_po_latach": {y: len(przek[y][0]) for y in sorted(przek)}, **wszystkie(szereg(przek))}
        if filtr:
            przek_glowny = przek
    res["werdykt_filtr_glowny"] = werdykt(res["filtr_glowny"], prereg_json)
    res["placebo"] = placebo(przek_glowny, prereg_json)
    res["moc"] = moc(przek_glowny, prereg_json)
    res["przezywalnosc_scenariusze"] = scenariusze_przezywalnosci()
    meta = {"prereg": gate, "pipeline": pipeline_freeze.load()["wersja"], "parametry": PARAMS}
    (m.ROOT / "data" / "fm_results.json").write_text(json.dumps({"_meta": meta, **res}, ensure_ascii=False, indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o)), encoding="utf-8")
    prereg_gate.sciezka_wyniku(sys.argv[1]).write_text(json.dumps({"_meta": meta, **res}, ensure_ascii=False, indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o)), encoding="utf-8")
    for k in ("bez_filtra", "filtr_glowny"):
        print("==", k, "n po latach:", res[k]["n_po_latach"])
        for per in list(PODOKRESY) + ["caly"]:
            s = res[k][per]
            if s:
                print(f"  {per}: nachylenie {s['srednia_mies_pp']:+.3f} pp/mies | t_NW {s['t_NW']} | boot_p {s['boot_p']} | MDE {s['MDE_pp_mies_80pct']} | lat {s['lat']}")
    print("WERDYKT wg prereg:", json.dumps(res["werdykt_filtr_glowny"], ensure_ascii=False))
    print("placebo:", json.dumps(res["placebo"], ensure_ascii=False))
    print("moc:", json.dumps(res["moc"], ensure_ascii=False))


if __name__ == "__main__":
    main()
