#!/usr/bin/env python3
"""Test kz_index (Kaplan-Zingales) z definicją długu D bez fallbacku (próba #57; #56 unieważniona przed uruchomieniem).

Pre-rejestracja: data/prereg/2026-12-16-kz_index_v2_D.json. Bramka: scripts/prereg_gate.py (PARAMS muszą być
identyczne z prereg). Uruchomienie (DOPIERO po red-team i zatwierdzeniu użytkownika):
  python3 -I scripts/kz_test.py

Konstrukcja (zgodna z prereg):
- Formowanie czerwiec roku Y (= fy+1), fy 2010..2022 -> Y 2011..2023. Trzymanie 12 mies. (lipiec Y .. czerwiec Y+1),
  rebalans roczny; okna nie nakładają się: 13 lat = 156 miesięcy spreadu.
- Filtr główny (filters.wybierz) stosowany NAJPIERW do spółek z ceną w czerwcu Y; progi kwintyli kz liczone po wszystkich
  przefiltrowanych spółkach z kz_index (ex ante). Q5 = najwyższe kz, Q1 = najniższe.
- Zwroty = adjclose (jedna seria Yahoo), miesięczne. Spółka bez pełnych 12 miesięcy zwrotów nie wchodzi do średnich
  (uwaga: to survivorship-owe; uniwersum jest notowane dziś). Winsoryzacja zwrotów 1/99 PER MIESIĄC w przekroju
  spółek z pełnymi zwrotami (przed średnimi kwintylu). Winsoryzacji kz nie ma (nie zmienia członkostwa w kwintylach).
- Spread miesięczny = średnia Q5 − średnia Q1 (pp). Koszt 0,2 pp rocznie = 0,2/12 pp miesięcznie [ZAŁOŻENIE].
- Statystyka decyzyjna: średnia z rocznych średnich spreadu netto. Bootstrap po latach (boot.boot_mean, blok 1 rok),
  t Newey-West (lag 12) na szeregu miesięcznym, próg t = t(df) z mde.t_crit_5pct, df = lata − 1.
- Podokresy wg roku FORMOWANIA: 2011–2016 i 2017–2023.
- Holdout 2025+ nieużyty: ostatni miesiąc trzymania to czerwiec 2024 (asercja poniżej).
- Lata z za małym kwintylem (< 3 pełnych spółek) są pomijane i zapisywane w wyniku.

Werdykt wg prereg: SUKCES tylko gdy jednocześnie: znak zgodny z kierunkiem (-1) w obu podokresach, |t_NW| > próg,
bootstrap p < 0,05, |średnia netto roczna| >= MDE konserwatywne (2,68 pp/mies.) i boot.rozstrzygajace (>= 8 lat).
Kill-switch (przed statystyką): < 8 lat lub > 2 pominięte lata -> brak wyniku, exit 2.
Brak dywidend: ramka roku istnieje, spółki nie ma -> Div 0 (build_features_6.div_kz).
W pozostałych przypadkach NIEROZSTRZYGNIĘTE.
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

ROOT = Path(__file__).resolve().parent.parent
CSV = ROOT / "data" / "features" / "firm_year_features.csv"
PREREG = ROOT / "data" / "prereg" / "2026-12-16-kz_index_v3_D.json"

# Dokładnie jak w pre-rejestracji (prereg_gate porównuje słowniki).
PARAMS = {"test": "kz_index_v3_D", "cecha": "kz_index", "kierunek": -1, "formowanie": "czerwiec fy+1",
          "fy_zakres": [2010, 2022], "trzymanie_mies": 12, "rebalans": "roczny", "kwintyle": 5,
          "winsoryzacja_zwrotow_mies": [0.01, 0.99], "winsoryzacja_kz": None, "filtr_glowny": "FILTR_GLOWNY",
          "podokresy": ["2011-2016", "2017-2023"], "okno_konca": "2024-06", "holdout_2025plus": "nietknięty",
          "definicja_D": "DebtCurrent|LongTermDebtCurrent + LongTermDebtNoncurrent (bez fallbacku do LongTermDebt)",
          "dywidendy": "brak ramki roku -> None (wiersz wykluczony); ramka istnieje, spółki nie ma -> 0",
          "pit": "ograniczenie: ramki CY bez daty filed; okno fy+1 >= 4 mies. po końcu roku fiskalnego",
          "sd_zalozone_pp": 3.2, "koszt_rt_pp": 0.2,
          "mde_metoda": "roczna: mde_roczny(3.2/sqrt(12), 13) opt.; mde_roczny(3.2, 13) konserw. (prog sukcesu)",
          "kill_switch": {"min_lat": 8, "max_pominietych_lat": 2, "min_na_kwintyl": 3}}

KIERUNEK = -1
MDE_PP_OPT = round(mdemod.mde_roczny(3.2 / 12 ** 0.5, 13), 2)  # iid w obrębie roku [ZAŁOŻENIE]: 0,77
MDE_PP_KONSERW = round(mdemod.mde_roczny(3.2, 13), 2)  # bez uśredniania w roku: 2,68; próg sukcesu
MAX_POMINIETYCH = 2
KOSZT_ROCZNY_PP = 0.2    # [ZAŁOŻENIE] koszt spreadu rocznie
MIN_NA_KWINTYL = 3
PODOKRESY = {"2011-2016": (2011, 2016), "2017-2023": (2017, 2023)}
OSTATNI_MIESIAC = (2024, 6)


def lata_formowania(mies):
    return sorted({Y for Y, _ in mies})


def mdemod_min_lat():
    return bootmod.MIN_LAT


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
    with open(CSV, encoding="utf-8") as f:
        return list(csv.DictReader(f))


def przekroj_roku(Y, wiersze, cache):
    """Lista (kz_index, mon, ticker) przefiltrowanych spółek z kz_index dla formowania czerwiec Y."""
    cand = []
    for r in wiersze:
        if int(r["fy"]) + 1 != Y or r["cena_cze"] == "" or r["dolar_vol_m"] == "":
            continue
        cand.append((float(r["cena_cze"]), float(r["dolar_vol_m"]), r))
    przefiltrowane = filters.wybierz(cand)
    out = []
    for r in przefiltrowane:
        if r["kz_index"] == "" or not r["ticker"]:
            continue
        if r["ticker"] not in cache:
            cache[r["ticker"]] = v2.load_ev(r["ticker"])
        mon = cache[r["ticker"]]["mon"] if cache[r["ticker"]] else None
        if mon is None:
            continue
        out.append((float(r["kz_index"]), mon, r["ticker"]))
    return out


def spread_roku(Y, wiersze, cache):
    """Miesięczne spready (pp, brutto) dla lat trzymania formowania Y; (None, powód) gdy rok pominięty."""
    dane = przekroj_roku(Y, wiersze, cache)
    if len(dane) < 2 * MIN_NA_KWINTYL:
        return None, f"za mało spółek z kz po filtrze: {len(dane)}"
    kz_all = np.array([d[0] for d in dane])
    cuts = np.quantile(kz_all, [0.2, 0.4, 0.6, 0.8])  # progi ex ante po wszystkich przefiltrowanych
    grupa_all = np.digitize(kz_all, cuts) + 1          # 1..5, 5 = najwyższe kz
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
    Rw = np.clip(R, lo, hi)                             # winsoryzacja 1/99 per miesiąc w przekroju
    q1, q5 = Rw[grupy == 1], Rw[grupy == 5]
    if len(q1) < MIN_NA_KWINTYL or len(q5) < MIN_NA_KWINTYL:
        return None, f"za mało pełnych spółek w kwintylu: Q1={len(q1)} Q5={len(q5)}"
    spread = (q5.mean(axis=0) - q1.mean(axis=0)) * 100
    return [float(x) for x in spread], f"Q1={len(q1)} Q5={len(q5)}"


def main():
    brama = prereg_gate.require(PREREG, PARAMS)  # sys.exit przy niezgodności prereg/parametrów/potoku
    wiersze = wczytaj_wiersze()
    cache = {}
    miesieczne = []   # (Y, spread_brutto_pp) w kolejności chronologicznej
    pominiete = {}
    for Y in range(2011, 2024):
        sp, info = spread_roku(Y, wiersze, cache)
        if sp is None:
            pominiete[Y] = info
            continue
        for x in sp:
            miesieczne.append((Y, x))
    assert miesieczne, "brak danych"
    if len(lata_formowania(miesieczne)) < mdemod_min_lat() or len(pominiete) > MAX_POMINIETYCH:
        print("KILL-SWITCH: za mało lat lub za dużo pominiętych:", pominiete)
        sys.exit(2)
    ostatni = max(trzymanie(Y)[-1] for Y in {Y for Y, _ in miesieczne})
    assert ostatni <= OSTATNI_MIESIAC, f"holdout naruszony: {ostatni}"

    koszt_mies = KOSZT_ROCZNY_PP / 12
    netto = np.array([x - koszt_mies for _, x in miesieczne])
    lata = sorted({Y for Y, _ in miesieczne})
    rocznie = {Y: float(np.mean([x - koszt_mies for YY, x in miesieczne if YY == Y])) for Y in lata}
    brutto_rocznie = {Y: float(np.mean([x for YY, x in miesieczne if YY == Y])) for Y in lata}
    yearly = [rocznie[Y] for Y in lata]
    srednia_roczna = float(np.mean(yearly))

    nw = fm.nw(netto, lag=fm.NW_LAG)
    t_nw = float(nw["t"]) if isinstance(nw, dict) else float(nw[2])
    boot = bootmod.boot_mean(yearly, blok_lat=1)
    df = len(yearly) - 1
    prog_t = mdemod.t_crit_5pct(df)

    podokresy = {}
    for nazwa, (a, b) in PODOKRESY.items():
        ly = [rocznie[Y] for Y in lata if a <= Y <= b]
        podokresy[nazwa] = {"lat": len(ly), "srednia_roczna_netto_pp_mies": round(float(np.mean(ly)), 4) if ly else None,
                            "zgodny_znak": bool(ly) and float(np.mean(ly)) * KIERUNEK > 0}

    warunki = {
        "znak_zgodny_w_obu_podokresach": all(p["zgodny_znak"] for p in podokresy.values()),
        "t_NW_ponad_prog": abs(t_nw) > prog_t,
        "boot_p_ponizej_0.05": boot is not None and boot["p_boot"] < 0.05,
        "efekt_ponad_MDE_konserw": abs(srednia_roczna) >= MDE_PP_KONSERW,
        "min_lat_rozstrzygajace_boot": boot is not None and boot["rozstrzygajace"],
    }
    sukces = all(warunki.values())
    werdykt = "SUKCES (wg prereg)" if sukces else "NIEROZSTRZYGNIĘTE"

    wynik = {
        "_meta": {"prereg": brama["prereg"], "sha256": brama["sha256"], "proba_nr": brama["proba_nr"],
                  "pipeline": brama.get("pipeline"), "parametry": PARAMS},
        "lata_formowania": lata, "pominiete_lata": pominiete,
        "miesiecy": len(netto), "lat": len(lata),
        "srednia_roczna_netto_pp_mies": round(srednia_roczna, 4),
        "srednia_roczna_brutto_pp_mies": round(float(np.mean(list(brutto_rocznie.values()))), 4),
        "nw_t_netto": round(t_nw, 3), "nw_prog_t": round(prog_t, 3), "df": df,
        "bootstrap": boot, "podokresy": podokresy, "warunki": warunki,
        "MDE_pp_mies_opt": MDE_PP_OPT, "MDE_pp_mies_konserw": MDE_PP_KONSERW, "werdykt": werdykt,
    }
    out = prereg_gate.sciezka_wyniku(PREREG)
    out.write_text(json.dumps(wynik, ensure_ascii=False, indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o)),
                   encoding="utf-8")
    print(json.dumps({k: wynik[k] for k in ["lat", "srednia_roczna_netto_pp_mies", "srednia_roczna_brutto_pp_mies",
                                            "nw_t_netto", "nw_prog_t", "bootstrap", "podokresy", "warunki", "werdykt"]},
                     ensure_ascii=False, indent=1, default=str))
    print("zapisano:", out.relative_to(ROOT))


if __name__ == "__main__":
    main()
