#!/usr/bin/env python3
"""Test kz_index (Kaplan-Zingales) z definicją długu D (próba #56).

Pre-rejestracja: data/prereg/2026-12-16-kz_index_nowa_D.json. Bramka: scripts/prereg_gate.py (parametry PARAMS muszą
być identyczne z prereg). Uruchomienie:
  python3 -I scripts/kz_test.py data/prereg/2026-12-16-kz_index_nowa_D.json

Konstrukcja (zgodna z prereg):
- Formowanie czerwiec roku Y (= fy+1), fy 2008..2022 -> Y 2009..2023. Trzymanie 12 mies. (lipiec Y .. czerwiec Y+1),
  rebalans roczny; okna nie nakładają się, więc 15 lat = 180 miesięcy spreadu.
- Filtr główny (filters.wybierz) stosowany NAJPIERW do wszystkich spółek z ceną w czerwcu Y, potem kwintyle kz
  wśród przefiltrowanych spółek z kz_index.
- Winsoryzacja kz 1/99 w przekroju roku. Kwintyle po kz (Q5 = najwyższe kz).
- Zwroty = adjclose (jedna seria Yahoo). Spółka bez pełnych 12 miesięcy zwrotów jest pomijana w danym roku.
- Spread miesięczny = średnia Q5 − średnia Q1 (w pp). Koszt: 0,2 pp rocznie na spread = 0,2/12 pp miesięcznie
  [ZAŁOŻENIE, odejmowane od wyniku]. Decyzja tylko na wyniku netto.
- Statystyka decyzyjna: średnia rocznych spreadów netto (średnia z 12 miesięcy na rok). Bootstrap po latach
  (boot.boot_mean), t Newey-West (lag 12) na szeregu miesięcznym, próg t = t(df) z mde.t_crit_5pct.
- Podokresy wg roku FORMOWANIA: 2009–2016 i 2017–2023.
- Holdout 2025+ nieużyty: ostatni miesiąc trzymania to czerwiec 2024 (asercja poniżej).
- Lata z pustym kwintylem (< 3 spółek w którejś grupie po filtrze i kz) są pomijane i zapisywane w wyniku.

Werdykt wg prereg: SUKCES tylko gdy jednocześnie: znak zgodny z kierunkiem (-1) w obu podokresach, |t_NW| > próg,
bootstrap p < 0,05, |średnia netto| >= MDE (0,67 pp/mies.) i >= 30 lat efektywnych. W pozostałych przypadkach
NIEROZSTRZYGNIĘTE. Przy 15 latach (<30) wynik jest zawsze NIEROZSTRZYGNIĘTY, niezależnie od znaku.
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
PREREG = ROOT / "data" / "prereg" / "2026-12-16-kz_index_nowa_D.json"

# Dokładnie jak w pre-rejestracji (prereg_gate porównuje słowniki).
PARAMS = {"test": "kz_index_nowa_D", "cecha": "kz_index", "kierunek": -1, "formowanie": "czerwiec fy+1",
          "fy_zakres": [2008, 2022], "trzymanie_mies": 12, "rebalans": "roczny", "kwintyle": 5,
          "winsoryzacja": [0.01, 0.99], "filtr_glowny": "FILTR_GLOWNY", "podokresy": ["2009-2016", "2017-2023"],
          "okno_konca": "2024-06", "holdout_2025plus": "nietknięty",
          "definicja_D": "DebtCurrent|LongTermDebtCurrent + LongTermDebtNoncurrent|LongTermDebt",
          "sd_zalozone_pp": 3.2, "koszt_rt_pp": 0.2}

KIERUNEK = -1
MDE_PP = 0.67            # z pre-rejestracji (mde.mde_pp przy sd 3,2 i 180 mies.)
KOSZT_ROCZNY_PP = 0.2    # [ZAŁOŻENIE] koszt spreadu rocznie
MIN_NA_KWINTYL = 3
PODOKRESY = {"2009-2016": (2009, 2016), "2017-2023": (2017, 2023)}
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
    with open(CSV, encoding="utf-8") as f:
        return list(csv.DictReader(f))


def przekroj_roku(Y, wiersze, cache):
    """Zwraca listę (kz_zwins, mon) przefiltrowanych spółek z kz_index dla formowania czerwiec Y."""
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
    """Miesięczne spready (pp, brutto) dla lat trzymania formowania Y; None gdy rok pominięty."""
    dane = przekroj_roku(Y, wiersze, cache)
    if len(dane) < 2 * MIN_NA_KWINTYL:
        return None, f"za mało spółek z kz po filtrze: {len(dane)}"
    kz = np.array([d[0] for d in dane])
    lo, hi = np.percentile(kz, [1, 99])
    kz = np.clip(kz, lo, hi)
    cuts = np.quantile(kz, [0.2, 0.4, 0.6, 0.8])
    grupa = np.digitize(kz, cuts) + 1  # 1..5, 5 = najwyższe kz
    miesiace = trzymanie(Y)
    q1, q5 = [], []
    for g, (_, mon, _) in zip(grupa, dane):
        if g not in (1, 5):
            continue
        rets = [zwrot_miesiaca(mon, ym) for ym in miesiace]
        if any(x is None for x in rets):
            continue
        (q5 if g == 5 else q1).append(rets)
    if len(q1) < MIN_NA_KWINTYL or len(q5) < MIN_NA_KWINTYL:
        return None, f"za mało pełnych spółek w kwintylu: Q1={len(q1)} Q5={len(q5)}"
    m1 = np.mean(np.array(q1), axis=0)
    m5 = np.mean(np.array(q5), axis=0)
    return list((m5 - m1) * 100), f"Q1={len(q1)} Q5={len(q5)}"


def main():
    brama = prereg_gate.require(PREREG, PARAMS)  # sys.exit przy niezgodności prereg/parametrów/potoku
    wiersze = wczytaj_wiersze()
    cache = {}
    miesieczne = []   # (Y, spread_brutto_pp) w kolejności chronologicznej
    pominiete = {}
    for Y in range(2009, 2024):
        sp, info = spread_roku(Y, wiersze, cache)
        if sp is None:
            pominiete[Y] = info
            continue
        for x in sp:
            miesieczne.append((Y, x))
    assert miesieczne, "brak danych"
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

    n_eff = len(yearly)
    warunki = {
        "znak_zgodny_w_obu_podokresach": all(p["zgodny_znak"] for p in podokresy.values()),
        "t_NW_ponad_prog": abs(t_nw) > prog_t,
        "boot_p_ponizej_0.05": boot is not None and boot["p_boot"] < 0.05,
        "efekt_ponad_MDE": abs(srednia_roczna) >= MDE_PP,
        "min_30_lat_efektywnych": n_eff >= 30,
    }
    sukces = all(warunki.values())
    werdykt = "SUKCES (wg prereg)" if sukces else "NIEROZSTRZYGNIĘTE"

    wynik = {
        "_meta": {"prereg": brama["prereg"], "sha256": brama["sha256"], "proba_nr": brama["proba_nr"],
                  "pipeline": "pipeline-v23", "parametry": PARAMS},
        "lata_formowania": lata, "pominiete_lata": pominiete,
        "miesiecy": len(netto), "lat_efektywnych": n_eff,
        "srednia_roczna_netto_pp_mies": round(srednia_roczna, 4),
        "srednia_roczna_brutto_pp_mies": round(float(np.mean(list(brutto_rocznie.values()))), 4),
        "nw_t_netto": round(t_nw, 3), "nw_prog_t": round(prog_t, 3), "df": df,
        "bootstrap": boot, "podokresy": podokresy, "warunki": warunki,
        "MDE_pp_mies": MDE_PP, "werdykt": werdykt,
        "uwaga": "Wynik ex ante wg prereg; 15 lat formowania < 30 efektywnych obserwacji -> nierozstrzygnięty z konstrukcji."
    }
    out = prereg_gate.sciezka_wyniku(PREREG)
    out.write_text(json.dumps(wynik, ensure_ascii=False, indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o)),
                   encoding="utf-8")
    print(json.dumps({k: wynik[k] for k in ["lat_efektywnych", "srednia_roczna_netto_pp_mies", "srednia_roczna_brutto_pp_mies",
                                            "nw_t_netto", "nw_prog_t", "bootstrap", "podokresy", "warunki", "werdykt"]},
                     ensure_ascii=False, indent=1, default=str))
    print("zapisano:", out.relative_to(ROOT))


if __name__ == "__main__":
    main()
