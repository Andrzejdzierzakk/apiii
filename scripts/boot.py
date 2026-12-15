#!/usr/bin/env python3
"""Bootstrap blokowy po latach: statystyka decyzyjna dla średniej rocznych spreadów.

Obserwacje to średnie spreadów z kolejnych lat formowania (okresy trzymania 12 mies. się nie nakładają).
Cyrkularny bootstrap blokowy o długości blok_lat (domyślnie 1 = zwykły bootstrap lat, 2 = bloki dwuletnie dla autokorelacji).
Wynik: średnia, p dwustronne (2*min(P(b<=0),P(b>=0)), niecentrowane), przedział 95% percentylowy, seed stały.
Przy małej liczbie lat (<8) wynik oznaczamy jako NIEROZSTRZYGAJĄCY (zbyt mało bloków).
"""
import numpy as np

SEED = 20261215
MIN_LAT = 8


def boot_mean(yearly, blok_lat=1, n_boot=10000):
    y = np.asarray(yearly, dtype=float)
    n = len(y)
    if n < 3:
        return None
    rng = np.random.default_rng(SEED)
    k = int(np.ceil(n / blok_lat))
    starts = rng.integers(0, n, size=(n_boot, k))
    idx = (starts[:, :, None] + np.arange(blok_lat)[None, None, :]) % n   # cyrkularnie
    sample = y[idx.reshape(n_boot, -1)[:, :n]]
    means = sample.mean(axis=1)
    p = min(1.0, 2 * min((means <= 0).mean(), (means >= 0).mean()))
    lo, hi = np.percentile(means, [2.5, 97.5])
    return {"srednia": float(y.mean()), "p_boot": round(float(p), 4), "ci95": [float(lo), float(hi)],
            "lat": n, "blok_lat": blok_lat, "rozstrzygajace": n >= MIN_LAT}
