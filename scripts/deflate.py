#!/usr/bin/env python3
"""Deflated Sharpe (wzór z references/04-selection-bias.md skilla quant-research) dla wyników z data/*_results.json.

SR_roczny = t_naiwny * sqrt(12 / n_miesiecy);  SE(S) = sqrt((1 + S^2/2) / T), T = n/12 lat;
E[max SR | N prób, zero efektu] = SE * ((1-g)*Z(1-1/N) + g*Z(1-1/(N*e))), g=0.5772.
DSR = Phi((SR - E[max]) / SE): prawdopodobieństwo, że prawdziwy Sharpe przewyższa oczekiwane maksimum z N prób bez efektu (istotność po selekcji; N z data/trial_registry.json), a nie P(SR>0).
Uwaga: SR liczony z t naiwnego (miesięcznego); dla okresów trzymania 12 mies. efektywne N to liczba lat, więc SR jest optymistyczny.
"""
import json
import math
from pathlib import Path
from statistics import NormalDist

ROOT = Path(__file__).resolve().parent.parent
G = 0.5772156649
Z = NormalDist().inv_cdf
PHI = NormalDist().cdf


def sr_ann(t_naiwny, n_mies):
    return t_naiwny * math.sqrt(12.0 / n_mies)


def se_sr(sr, lat):
    return math.sqrt((1 + sr * sr / 2) / lat)


def emax(se, n_prob):
    if n_prob <= 1:
        return 0.0
    return se * ((1 - G) * Z(1 - 1 / n_prob) + G * Z(1 - 1 / (n_prob * math.e)))


def deflate(t_naiwny, n_mies, n_prob):
    sr = sr_ann(t_naiwny, n_mies)
    lat = n_mies / 12.0
    se = se_sr(sr, lat)
    e = emax(se, n_prob)
    return {"SR_ann": round(sr, 3), "SE": round(se, 3), "E_max_szum": round(e, 3),
            "DSR_prawdopodobienstwo": round(PHI((sr - e) / se), 3), "lat": round(lat, 1), "N": n_prob}


def wiersze(data_dir=None):
    """Pary (opis, t_naiwny, n_miesiecy) czytane Z PLIKÓW wyników (bez wpisywania ręcznego)."""
    base = Path(data_dir) if data_dir else ROOT / "data"
    L = lambda f: json.loads((base / f).read_text(encoding="utf-8"))
    b3, iss, cal = L("bm_v3_results.json"), L("issuance_results.json"), L("calibration_momentum.json")
    out = {}
    for opis, blok, per, klucz in [("B/M filtr główny, cały", b3["filtr_glowny"], "caly", "Q5-Q1"),
                                    ("B/M filtr główny 2020-2026", b3["filtr_glowny"], "2020-2026", "Q5-Q1"),
                                    ("issuance (prawda) filtr główny, cały", iss["prawda_glowny"], "caly", "Q1-Q5")]:
        st = blok[per][klucz]
        out[opis] = (st["t_naiwny"], st["miesiecy"])
    m = cal["momentum"]["cały"]
    out["momentum 12-1 filtr główny, cały"] = (m["t_naiwny"], m["miesiecy"])
    return out


def main():
    reg = json.loads((ROOT / "data" / "trial_registry.json").read_text(encoding="utf-8"))
    N = reg["baza"] + len(reg["proby"])
    print(f"N prób (rejestr): {N}")
    for opis, (t, n) in wiersze().items():
        print(opis, "->", deflate(t, n, N))


if __name__ == "__main__":
    main()
