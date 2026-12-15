#!/usr/bin/env python3
"""DIAGNOSTYCZNY test kompozytu 10 cech JKP (prereg: data/prereg/2026-12-15-kompozyt-jkp-10-cech-diag-v3.json).

Cel: opis, nie dowód i nie reguła decyzyjna. Raportuje średnią miesięczną kompozytu, przedział bootstrapa
blokowego po latach, podokresy, kontrolę znaku (be_me, ret_12_1) i rozkład placebo (losowe znaki).
Wynik: data/kompozyt_jkp_diag.json
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prereg_gate  # noqa: E402

R = Path(__file__).resolve().parent.parent
JKP = R / "data/cache/2026-12-15/jkp"
PREREG = R / "data/prereg/2026-12-15-kompozyt-jkp-10-cech-diag-v3.json"
OUT = R / "data/kompozyt_jkp_diag.json"
REGION = "world_ex_us"
CECHY = ["o_score", "z_score", "kz_index", "sale_gr1", "sale_gr3", "ebit_sale", "niq_su", "saleq_su", "sale_me", "ni_inc8q"]
KONTROLA = ["be_me", "ret_12_1"]


def seria(nazwa):
    d = pd.read_parquet(JKP / f"{REGION}__{nazwa}.parquet")
    d = d[(d["location"] == REGION) & (d["freq"] == "monthly") & (d["weighting"] == "vw_cap")]
    d = d[d["name"] == nazwa]
    s = d.assign(date=pd.to_datetime(d["date"])).set_index("date")["ret"].sort_index()
    return s.dropna()


def main():
    parametry = json.loads(PREREG.read_text())["parametry"]
    prereg_gate.require(PREREG, parametry)  # zgodność z pre-rejestracją; SystemExit przy niezgodności

    cechy = {n: seria(n) for n in CECHY}
    kontrola = {n: seria(n) for n in KONTROLA}
    wspolne = sorted(set.intersection(*[set(s.index) for s in cechy.values()]))
    wspolne = [d for d in wspolne if pd.Timestamp("2005-01-01") <= d <= pd.Timestamp("2025-12-31")]  # okno z prereg
    ramka = pd.DataFrame({n: cechy[n].reindex(wspolne) for n in CECHY}).dropna()
    kompozyt = ramka.mean(axis=1)
    rok = kompozyt.index.year.values
    lata = sorted(set(rok))

    srednia = float(kompozyt.mean())
    rocznie = np.array([kompozyt[rok == y].mean() for y in lata])
    rng = np.random.default_rng(20261215)
    boot = np.empty(10000)
    for i in range(10000):
        wyb = rng.choice(len(lata), size=len(lata), replace=True)
        boot[i] = rocznie[wyb].mean()
    ci = [float(np.percentile(boot, 2.5)), float(np.percentile(boot, 97.5))]

    def podokres(a, b):
        m = (kompozyt.index.year >= a) & (kompozyt.index.year <= b)
        return float(kompozyt[m].mean()), int(m.sum())

    podokresy = {"2005-2014": podokres(2005, 2014), "2015-2025": podokres(2015, 2025)}

    kontr = {}
    for n, s in kontrola.items():
        kontr[n] = float(s.reindex(kompozyt.index).dropna().mean())

    # placebo: losowy znak per cecha per miesiąc, statystyka = średnia miesięczna
    arr = ramka.values
    plac = np.empty(1000)
    for i in range(1000):
        znaki = rng.choice([-1.0, 1.0], size=arr.shape)
        plac[i] = (arr * znaki).mean(axis=1).mean()
    udzial_placebo = float(np.mean(np.abs(plac) >= abs(srednia)))

    out = {
        "prereg": str(PREREG.relative_to(R)),
        "charakter": "DIAGNOSTYCZNY: opis, nie dowód, nie reguła decyzyjna",
        "okno_miesiecy": int(len(kompozyt)),
        "okno": [str(kompozyt.index.min().date()), str(kompozyt.index.max().date())],
        "srednia_miesieczna_pp": round(100 * srednia, 4),
        "przedzial_95_bootstrap_pp": [round(100 * ci[0], 4), round(100 * ci[1], 4)],
        "podokresy_pp": {k: [round(100 * v[0], 4), v[1]] for k, v in podokresy.items()},
        "kontrola_znaku_pp": {k: round(100 * v, 4) for k, v in kontr.items()},
        "placebo": {"udzial_|srednia|>=obserwowanej": udzial_placebo, "mediana_pp": round(100 * float(np.median(plac)), 4), "p5_p95_pp": [round(100 * float(np.percentile(plac, 5)), 4), round(100 * float(np.percentile(plac, 95)), 4)]},
        "uwaga": "Filtr ceny >=5 USD nie zastosowany (dane JKP agregowane). Kierunek znaków [ZAŁOŻENIE]. Brak OOS.",
        "gate": "ok",
    }
    OUT.write_text(json.dumps(out, indent=1, ensure_ascii=False))
    print(json.dumps(out, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
