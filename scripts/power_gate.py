#!/usr/bin/env python3
"""Bramka mocy PRZED testem czynnika (plan 17.12.2026): czy test w ogóle może wykryć oczekiwany efekt.

Użycie (jedno z dwóch):
  python3 -I scripts/power_gate.py --lat 13 --sd-rok 3.2 --efekt 0.4        # decyzja na średnich rocznych (klastry)
  python3 -I scripts/power_gate.py --mies 600 --sd 3.2 --efekt 0.4          # decyzja na szeregu miesięcznym
Opcje: --max-stosunek 1.0 (domyślnie MDE <= efekt, czyli moc >= ok. 80%), --moc 0.8.

Wyjście: MDE (pp/mies.), stosunek MDE/efekt, moc przy oczekiwanym efekcie (przybliżenie normalne), werdykt.
Kod wyjścia 0 = DOZWOLONY; 3 = BRAK MOCY (nie budować danych ani nie testować).
sd i efekt to [ZAŁOŻENIE], jeśli nie są zmierzone. Bez nowej próby w rejestrze: bramka nie jest testem.
"""
import argparse
import sys
from pathlib import Path
from statistics import NormalDist

sys.path.insert(0, str(Path(__file__).resolve().parent))
import mde  # noqa: E402


def ocena(efekt, lat=None, sd_rok=None, mies=None, sd=None, max_stosunek=1.0, moc=0.8):
    if lat is not None:
        m = mde.mde_roczny(sd_rok, lat, power=moc)
        se = sd_rok / lat ** 0.5
        t_kr = mde.t_crit_5pct(lat - 1)
    else:
        m = mde.mde_pp(sd, mies, power=moc)
        se = sd / mies ** 0.5
        t_kr = NormalDist().inv_cdf(0.975)
    moc_efekt = 1 - NormalDist().cdf(t_kr - efekt / se)
    stosunek = m / efekt
    return {"MDE_pp_mies": round(m, 3), "stosunek_MDE_do_efektu": round(stosunek, 2),
            "moc_przy_efekcie": round(moc_efekt, 2), "dozwolony": stosunek <= max_stosunek}


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--lat", type=int)
    ap.add_argument("--sd-rok", type=float)
    ap.add_argument("--mies", type=int)
    ap.add_argument("--sd", type=float)
    ap.add_argument("--efekt", type=float, required=True)
    ap.add_argument("--max-stosunek", type=float, default=1.0)
    ap.add_argument("--moc", type=float, default=0.8)
    a = ap.parse_args(argv)
    if a.lat and a.sd_rok:
        r = ocena(a.efekt, lat=a.lat, sd_rok=a.sd_rok, max_stosunek=a.max_stosunek, moc=a.moc)
    elif a.mies and a.sd:
        r = ocena(a.efekt, mies=a.mies, sd=a.sd, max_stosunek=a.max_stosunek, moc=a.moc)
    else:
        ap.error("podaj --lat i --sd-rok albo --mies i --sd")
    print(f"MDE {r['MDE_pp_mies']} pp/mies. | efekt {a.efekt} | MDE/efekt {r['stosunek_MDE_do_efektu']} | "
          f"moc przy efekcie {r['moc_przy_efekcie']} | {'DOZWOLONY' if r['dozwolony'] else 'BRAK MOCY'}")
    return 0 if r["dozwolony"] else 3


if __name__ == "__main__":
    sys.exit(main())
