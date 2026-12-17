#!/usr/bin/env python3
"""Test kz_index (Kaplan-Zingales) z punktem czasowym (PIT) z SEC companyfacts, próba #64 (kz_index_v9_D).

Pre-rejestracja: data/prereg/2026-12-17-kz_index_v9_D.json. Bramka: scripts/prereg_gate.py (PARAMS muszą być
identyczne z prereg). Uruchomienie (DOPIERO po red-team i zatwierdzeniu użytkownika):
  python3 -I scripts/kz_test.py

Dane: kz z data/features/kz_pit.csv (scripts/build_kz_pit.py; wartości zgłoszone do 30.06 roku formowania).
Filtr główny i ceny z data/features/firm_year_features.csv.

Konstrukcja (zgodna z prereg):
- Formowanie czerwiec roku Y (= fy+1), fy 2010..2022 -> Y 2011..2023. Trzymanie 12 mies. (lipiec Y .. czerwiec Y+1),
  rebalans roczny; 13 lat = 156 miesięcy.
- Filtr główny (filters.wybierz) przed kwintylami; progi kz ex ante po przefiltrowanych spółkach z kz.
  Q5 = najwyższe kz, Q1 = najniższe.
- Zwroty adjclose miesięczne. Spółka bez pełnych 12 miesięcy zwrotów nie wchodzi do średnich (survivorship).
  Winsoryzacja zwrotów 1/99 per miesiąc w przekroju spółek z pełnymi zwrotami.
- Spread = średnia Q5 − średnia Q1 (pp). Zysk strategii z kierunku: KIERUNEK * spread (kierunek −1: long Q1, short Q5).
- Zysk netto miesięczny = KIERUNEK * spread − koszt (0,2 pp rocznie / 12) [ZAŁOŻENIE].
- Statystyka decyzyjna: średnia z rocznych średnich zysku netto. Bootstrap po latach (boot.boot_mean, blok 1 rok),
  t Newey-West (lag 12) na szeregu miesięcznym, próg t = t(df), df = lata − 1.
  Holm: p_holm = min(1, m * p_bootstrap), m = liczba prób w rejestrze (trial_registry.count()).
  Robust: średnia zysku po usunięciu najlepszego roku > 0 oraz po usunięciu dwóch najlepszych lat > 0.
- Podokresy wg roku FORMOWANIA: 2011–2016 i 2017–2023 (zysk dodatni w obu).
- Holdout 2025+ nieużyty: ostatni miesiąc trzymania to czerwiec 2024 (asercja).
- Kill-switch przed statystyką: < 11 lat lub > 2 pominięte lata -> brak wyniku (exit 2).

Werdykt: SUKCES tylko gdy wszystkie warunki z `warunki` są spełnione. Inaczej NIEROZSTRZYGNIĘTE.
"""
import csv
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bm_test_v2 as v2  # noqa: E402  (load_ev: ceny miesięczne Yahoo)
import boot as bootmod  # noqa: E402
import filters  # noqa: E402
import fm_test as fm  # noqa: E402  (nw: Newey-West)
import mde as mdemod  # noqa: E402
import prereg_gate  # noqa: E402
import trial_registry  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
CSV = ROOT / "data" / "features" / "firm_year_features.csv"
KZ_CSV = ROOT / "data" / "features" / "kz_pit.csv"
PREREG = ROOT / "data" / "prereg" / "2026-12-17-kz_index_v9_D.json"
SEC_META = ROOT / "data" / "cache" / "2026-12-15" / "sec_meta.json"

# Dokładnie jak w pre-rejestracji (prereg_gate porównuje słowniki).
PARAMS = {"test": "kz_index_v9_D", "cecha": "kz_index_pit", "kierunek": -1, "formowanie": "czerwiec fy+1",
          "fy_zakres": [2010, 2022], "trzymanie_mies": 12, "rebalans": "roczny", "kwintyle": 5,
          "winsoryzacja_zwrotow_mies": [0.01, 0.99], "winsoryzacja_kz": None, "filtr_glowny": "FILTR_GLOWNY",
          "podokresy": ["2011-2016", "2017-2023"], "okno_konca": "2024-06", "holdout_2025plus": "nietknięty",
          "pit": "companyfacts: wartości z filed <= 30.06 roku formowania; przepływy okres 350-380 dni, koniec w roku fy",
          "definicja_D": "DebtCurrent (a gdy brak LongTermDebtCurrent) + LongTermDebtNoncurrent (bez fallbacku do LongTermDebt)",
          "akcje": "CommonStockSharesOutstanding lub dei:EntityCommonStockSharesOutstanding, koniec <= cutoff, zgłoszone <= cutoff",
          "koszt_zysku": "zysk = kierunek*spread - koszt (kierunek wchodzi przed kosztem)",
          "holm": "p_holm = min(1, m*p_boot), m = 64 (stała: wszystkie próby do #64 włącznie)",
          "robust": "srednia bez najlepszego roku > 0 oraz bez 2 najlepszych lat > 0",
          "sd_zalozone_pp": 3.2, "koszt_rt_pp": 0.2,
          "mde_metoda": "roczna: mde_roczny(3.2, 11) konserwatywne (prog sukcesu, najmniejsza dopuszczalna liczba lat); mde_roczny(3.2/sqrt(12), 11) opcja",
          "kill_switch": {"min_lat": 11, "max_pominietych_lat": 2, "min_na_kwintyl": 3},
          "ograniczenie_selekcji": "wykluczenie braków długu/dywidend PIT nie jest losowe; wynik dotyczy podzbioru spółek z pełnymi danymi",
          "wykluczenie_sic": [6000, 6999], "sic_pusty": "nie wykluczona (nieznany SIC; liczba raportowana)",
          "uniwersum": "spółki notowane dziś (survivorship); wykluczone spółki bez 12 pełnych miesięcy zwrotów", "dlug_brak_tagow": "wiersz wykluczony (brak zgłoszenia PIT długu)",
          "dywidendy_brak_tagow": "brak wszystkich 5 tagów dywidend w companyfacts -> 0 [ZAŁOŻENIE: niepłacąca]; tag jest, brak zgłoszenia PIT -> wiersz wykluczony", "me_akcje": "akcje PIT x splity (zgłoszenie, 1 lipca) przed ceną nominalną czerwca",
          "fye": "koniec roku fy lub (fy+1 i miesiąc <= 2)", "bootstrap": "centrowany pod H0 (boot.py, pipeline-v24)"}

KIERUNEK = -1
MDE_PP_OPT = round(mdemod.mde_roczny(3.2 / 12 ** 0.5, 11), 2)  # iid w obrębie roku [ZAŁOŻENIE]; 11 lat = minimum
MDE_PP_KONSERW = round(mdemod.mde_roczny(3.2, 11), 2)           # próg sukcesu (najmniejsza dopuszczalna liczba lat)
HOLM_M = 64                                                     # stała rodzina prób (nie count() w chwili uruchomienia)
MIN_LAT_KZ = 11
KOSZT_ROCZNY_PP = 0.2    # [ZAŁOŻENIE] koszt spreadu rocznie
MIN_NA_KWINTYL = 3
MAX_POMINIETYCH = 2
PODOKRESY = {"2011-2016": (2011, 2016), "2017-2023": (2017, 2023)}
OSTATNI_MIESIAC = (2024, 6)


def trzymanie(Y):
    return [(Y, m) for m in range(7, 13)] + [(Y + 1, m) for m in range(1, 7)]


def zwrot_miesiaca(mon, ym):
    """Zwrot adjclose za miesiąc ym (poprzedni miesiąc kalendarzowy jako baza); None gdy brak."""
    y, m = ym
    prev = (y, m - 1) if m > 1 else (y - 1, 12)
    a, b = mon.get(prev), mon.get(ym)
    if not a or not b or a[1] <= 0:
        return None
    return b[1] / a[1] - 1


def wczytaj_wiersze():
    kz = {}
    for r in csv.DictReader(open(KZ_CSV, encoding="utf-8")):
        if r["kz_pit"] != "":
            kz[(int(r["cik"]), int(r["fy"]))] = r["kz_pit"]
    wiersze = []
    for r in csv.DictReader(open(CSV, encoding="utf-8")):
        if not r["cik"] or not r["fy"]:
            continue
        r["kz_index_pit"] = kz.get((int(r["cik"]), int(r["fy"])), "")
        wiersze.append(r)
    return wiersze


SIC_LOW, SIC_HIGH = PARAMS["wykluczenie_sic"]
_META = None


def finanse(cik):
    """True gdy SIC spółki w 6000-6999 (sec_meta). Pusty/brakujący SIC = nieznany -> False (nie wykluczona; liczba raportowana)."""
    global _META
    if _META is None:
        _META = json.loads(SEC_META.read_text(encoding="utf-8"))
    sic = str(_META.get(str(int(cik)), {}).get("sic") or "").strip()
    return sic != "" and SIC_LOW <= int(sic) <= SIC_HIGH


def przekroj_roku(Y, wiersze, cache):
    """Lista (kz_pit, mon, ticker) przefiltrowanych spółek z kz_pit dla formowania czerwiec Y (bez finansów)."""
    cand = []
    for r in wiersze:
        if int(r["fy"]) + 1 != Y or r["cena_cze"] == "" or r["dolar_vol_m"] == "":
            continue
        if finanse(r["cik"]):
            continue
        cand.append((float(r["cena_cze"]), float(r["dolar_vol_m"]), r))
    przefiltrowane = filters.wybierz(cand)
    out = []
    for r in przefiltrowane:
        if r["kz_index_pit"] == "" or not r["ticker"]:
            continue
        if r["ticker"] not in cache:
            cache[r["ticker"]] = v2.load_ev(r["ticker"])
        mon = cache[r["ticker"]]["mon"] if cache[r["ticker"]] else None
        if mon is None:
            continue
        out.append((float(r["kz_index_pit"]), mon, r["ticker"]))
    return out


def spread_roku(Y, wiersze, cache):
    """Miesięczne spready Q5−Q1 (pp, brutto, przed kierunkiem) dla lat trzymania formowania Y; (None, powód) gdy pominięty."""
    dane = przekroj_roku(Y, wiersze, cache)
    if len(dane) < 2 * MIN_NA_KWINTYL:
        return None, f"za mało spółek z kz po filtrze: {len(dane)}"
    kz_all = np.array([d[0] for d in dane])
    cuts = np.quantile(kz_all, [0.2, 0.4, 0.6, 0.8])
    grupa_all = np.digitize(kz_all, cuts) + 1
    miesiace = trzymanie(Y)
    rety, grupy = [], []
    for g, (_, mon, _) in zip(grupa_all, dane):
        rets = [zwrot_miesiaca(mon, ym) for ym in miesiace]
        if any(x is None for x in rets):
            continue
        rety.append(rets)
        grupy.append(g)
    if not rety:
        return None, "brak spółek z pełnymi zwrotami"
    R = np.array(rety, dtype=float)
    grupy = np.array(grupy)
    lo = np.percentile(R, 1, axis=0)
    hi = np.percentile(R, 99, axis=0)
    Rw = np.clip(R, lo, hi)
    q1, q5 = Rw[grupy == 1], Rw[grupy == 5]
    if len(q1) < MIN_NA_KWINTYL or len(q5) < MIN_NA_KWINTYL:
        return None, f"za mało pełnych spółek w kwintylu: Q1={len(q1)} Q5={len(q5)}"
    spread = (q5.mean(axis=0) - q1.mean(axis=0)) * 100
    return [float(x) for x in spread], f"Q1={len(q1)} Q5={len(q5)}"


def main():
    brama = prereg_gate.require(PREREG, PARAMS)  # sys.exit przy niezgodności prereg/parametrów/potoku
    wiersze = wczytaj_wiersze()
    cache = {}
    zysk = []   # (Y, zysk_brutto_pp) = KIERUNEK * spread
    pominiete = {}
    for Y in range(2011, 2024):
        sp, info = spread_roku(Y, wiersze, cache)
        if sp is None:
            pominiete[Y] = info
            continue
        for x in sp:
            zysk.append((Y, KIERUNEK * x))
    assert zysk, "brak danych"
    ostatni = max(trzymanie(Y)[-1] for Y in {Y for Y, _ in zysk})
    assert ostatni <= OSTATNI_MIESIAC, f"holdout naruszony: {ostatni}"

    lata = sorted({Y for Y, _ in zysk})
    if len(lata) < MIN_LAT_KZ or len(pominiete) > MAX_POMINIETYCH:
        print("KILL-SWITCH: za mało lat lub za dużo pominiętych:", pominiete)
        sys.exit(2)

    koszt_mies = KOSZT_ROCZNY_PP / 12
    netto = np.array([x - koszt_mies for _, x in zysk])            # zysk netto miesięczny (kierunek przed kosztem)
    rocznie = {Y: float(np.mean([x - koszt_mies for YY, x in zysk if YY == Y])) for Y in lata}
    brutto_rocznie = {Y: float(np.mean([x for YY, x in zysk if YY == Y])) for Y in lata}
    yearly = [rocznie[Y] for Y in lata]
    srednia_roczna = float(np.mean(yearly))

    nw = fm.nw(netto, lag=fm.NW_LAG)
    t_nw = float(nw["t"]) if isinstance(nw, dict) else float(nw[2])
    boot = bootmod.boot_mean(yearly, blok_lat=1)
    df = len(yearly) - 1
    prog_t = mdemod.t_crit_5pct(df)

    m_proby = HOLM_M
    p_holm = min(1.0, m_proby * boot["p_boot"]) if boot is not None else 1.0

    usuniete_najlepszy = sorted(yearly)[:-1]
    najlepsze_dwa = sorted(lata, key=lambda Y: rocznie[Y])[:-2]
    sr_bez_najlepszego = float(np.mean(usuniete_najlepszy)) if usuniete_najlepszy else float("nan")
    sr_bez_dwoch = float(np.mean([rocznie[Y] for Y in lata if Y not in sorted(lata, key=lambda Y: rocznie[Y])[-2:]])) \
        if len(lata) > 2 else float("nan")

    podokresy = {}
    for nazwa, (a, b) in PODOKRESY.items():
        ly = [rocznie[Y] for Y in lata if a <= Y <= b]
        podokresy[nazwa] = {"lat": len(ly), "srednia_roczna_netto_pp_mies": round(float(np.mean(ly)), 4) if ly else None,
                            "dodatni_zysk": bool(ly) and float(np.mean(ly)) > 0}

    warunki = {
        "zysk_dodatni_w_obu_podokresach": all(p["dodatni_zysk"] for p in podokresy.values()),
        "t_NW_ponad_prog": t_nw > prog_t,
        "boot_p_ponizej_0.05": boot is not None and boot["p_boot"] < 0.05,
        "holm_p_ponizej_0.05": p_holm < 0.05,
        "efekt_ponad_MDE_konserw": srednia_roczna >= MDE_PP_KONSERW,
        "robust_bez_najlepszego_roku_dodatni": sr_bez_najlepszego > 0,
        "robust_bez_dwoch_najlepszych_lat_dodatni": sr_bez_dwoch > 0,
        "boot_rozstrzygajace": boot is not None and boot["rozstrzygajace"],
    }
    sukces = all(warunki.values())
    werdykt = "SUKCES (wg prereg)" if sukces else "NIEROZSTRZYGNIĘTE"

    wynik = {
        "_meta": {"prereg": brama["prereg"], "sha256": brama["sha256"], "proba_nr": brama["proba_nr"],
                  "pipeline": brama.get("pipeline"), "parametry": PARAMS, "liczba_prob_holm": m_proby},
        "lata_formowania": lata, "pominiete_lata": pominiete,
        "miesiecy": len(netto), "lat": len(lata),
        "srednia_roczna_netto_pp_mies": round(srednia_roczna, 4),
        "srednia_roczna_brutto_pp_mies": round(float(np.mean(list(brutto_rocznie.values()))), 4),
        "nw_t_netto": round(t_nw, 3), "nw_prog_t": round(prog_t, 3), "df": df,
        "bootstrap": boot, "p_holm": round(p_holm, 4),
        "robust": {"bez_najlepszego_roku": round(sr_bez_najlepszego, 4), "bez_dwoch_najlepszych_lat": round(sr_bez_dwoch, 4)},
        "podokresy": podokresy, "warunki": warunki,
        "MDE_pp_mies_konserw": MDE_PP_KONSERW, "MDE_pp_mies_opt": MDE_PP_OPT, "werdykt": werdykt,
    }
    out = prereg_gate.sciezka_wyniku(PREREG)
    out.write_text(json.dumps(wynik, ensure_ascii=False, indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o)),
                   encoding="utf-8")
    print(json.dumps({k: wynik[k] for k in ["lat", "srednia_roczna_netto_pp_mies", "nw_t_netto", "nw_prog_t", "p_holm",
                                            "bootstrap", "robust", "podokresy", "warunki", "werdykt"]},
                     ensure_ascii=False, indent=1, default=str))
    print("zapisano:", out.relative_to(ROOT))


if __name__ == "__main__":
    main()
