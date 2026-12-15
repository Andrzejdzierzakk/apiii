#!/usr/bin/env python3
"""Minimalny wykrywalny efekt (MDE) dla testu średniej miesięcznego spreadu.

mde_pp(sd_mies, n_mies, alpha=0.05, power=0.8): przybliżenie normalne dwustronne,
MDE = (z_{1-alpha/2} + z_{power}) * sd / sqrt(n), w tych samych jednostkach co sd (np. pp/mies.).
Zasada potoku: wynik „brak efektu” raportujemy WYŁĄCZNIE razem z MDE; odrzucenie ma sens tylko dla efektów >= MDE.
"""
import math
from statistics import NormalDist


T5 = {1: 12.706, 2: 4.303, 3: 3.182, 4: 2.776, 5: 2.571, 6: 2.447, 7: 2.365, 8: 2.306, 9: 2.262, 10: 2.228,
      11: 2.201, 12: 2.179, 13: 2.160, 14: 2.145, 15: 2.131, 16: 2.120, 17: 2.110, 18: 2.101, 19: 2.093, 20: 2.086,
      25: 2.060, 30: 2.042, 60: 2.000}  # dwustronny próg 5% rozkładu t [ZAŁOŻENIE: standardowa tablica, nie otwarta w sesji]


def t_crit_5pct(df: int) -> float:
    if df < 1:
        raise ValueError("df>=1")
    if df in T5:
        return T5[df]
    keys = sorted(T5)
    for lo, hi in zip(keys, keys[1:]):
        if lo < df < hi:
            return T5[lo] + (T5[hi] - T5[lo]) * (df - lo) / (hi - lo)
    return 1.96


def mde_roczny(sd_roczny: float, n_lat: int, power: float = 0.8) -> float:
    """MDE dla statystyki decyzyjnej: średnia z średnich rocznych, df=n_lat-1 (jednostki jak sd_roczny)."""
    z_power = NormalDist().inv_cdf(power)
    return (t_crit_5pct(n_lat - 1) + z_power) * sd_roczny / math.sqrt(n_lat)


def mde_t(se: float, df: int, power: float = 0.8) -> float:
    """MDE dla testu z progiem t(df) i mocą power: (t_crit(df) + z_power) * SE (jednostki jak SE). Wspólne dla wszystkich testów."""
    return (t_crit_5pct(max(int(df), 1)) + NormalDist().inv_cdf(power)) * se


def mde_pp(sd_mies: float, n_mies: int, alpha: float = 0.05, power: float = 0.8) -> float:
    if n_mies < 2 or sd_mies <= 0:
        raise ValueError("potrzeba n>=2 i sd>0")
    z = NormalDist().inv_cdf
    return (z(1 - alpha / 2) + z(power)) * sd_mies / math.sqrt(n_mies)


if __name__ == "__main__":
    # przykład: sd spreadu 4 pp/mies., 120 miesięcy
    print(f"MDE (sd=4 pp, n=120): {mde_pp(4.0, 120):.2f} pp/mies.")
