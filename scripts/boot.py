#!/usr/bin/env python3
"""Bootstrap blokowy po latach: statystyka decyzyjna dla średniej rocznych spreadów.

Obserwacje to średnie spreadów z kolejnych lat formowania (okresy trzymania 12 mies. się nie nakładają).
Cyrkularny bootstrap blokowy o długości blok_lat (domyślnie 1 = zwykły bootstrap lat, 2 = bloki dwuletnie dla autokorelacji).
Wynik: średnia, p dwustronne z próbą CENTROWANĄ pod H0 (próba - średnia; p = 2*P(|b*| >= |średnia|); 17.12, poprawka
red-teamu #59: niecentrowana wersja zawyżała istotność, np. p 0,0016 zamiast 0,0106), przedział 95% percentylowy, seed stały.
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
    sample = (y - y.mean())[idx.reshape(n_boot, -1)[:, :n]]   # centrowanie pod H0
    means = sample.mean(axis=1)
    obs = float(y.mean())
    p = min(1.0, float((np.abs(means) >= abs(obs)).mean()))
    lo, hi = np.percentile(y[idx.reshape(n_boot, -1)[:, :n]].mean(axis=1), [2.5, 97.5])
    return {"srednia": obs, "p_boot": round(float(p), 4), "ci95": [float(lo), float(hi)],
            "lat": n, "blok_lat": blok_lat, "rozstrzygajace": n >= MIN_LAT}


def boot_mean_wazone(yearly, wagi, blok_lat=1, n_boot=10000):
    """Jak boot_mean, ale średnia ważona (wagi lat = suma wag miesięcy): estymator sum(W*y)/sum(W) w każdej próbce."""
    y = np.asarray(yearly, dtype=float)
    w = np.asarray(wagi, dtype=float)
    n = len(y)
    if n < 3 or len(w) != n or (w <= 0).any():
        return None
    rng = np.random.default_rng(SEED)
    k = int(np.ceil(n / blok_lat))
    starts = rng.integers(0, n, size=(n_boot, k))
    idx = ((starts[:, :, None] + np.arange(blok_lat)[None, None, :]) % n).reshape(n_boot, -1)[:, :n]
    obs = float((w * y).sum() / w.sum())
    yc = y - obs                                              # centrowanie pod H0 (średnia ważona = 0)
    means0 = (w[idx] * yc[idx]).sum(axis=1) / w[idx].sum(axis=1)
    p = min(1.0, float((np.abs(means0) >= abs(obs)).mean()))
    means = (w[idx] * y[idx]).sum(axis=1) / w[idx].sum(axis=1)
    lo, hi = np.percentile(means, [2.5, 97.5])
    return {"srednia": obs, "p_boot": round(float(p), 4), "ci95": [float(lo), float(hi)],
            "lat": n, "blok_lat": blok_lat, "rozstrzygajace": n >= MIN_LAT}
