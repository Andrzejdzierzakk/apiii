#!/usr/bin/env python3
"""Minimalny wykrywalny efekt (MDE) dla testu średniej miesięcznego spreadu.

mde_pp(sd_mies, n_mies, alpha=0.05, power=0.8): przybliżenie normalne dwustronne,
MDE = (z_{1-alpha/2} + z_{power}) * sd / sqrt(n), w tych samych jednostkach co sd (np. pp/mies.).
Zasada potoku: wynik „brak efektu” raportujemy WYŁĄCZNIE razem z MDE; odrzucenie ma sens tylko dla efektów >= MDE.
"""
import math
from statistics import NormalDist


def mde_pp(sd_mies: float, n_mies: int, alpha: float = 0.05, power: float = 0.8) -> float:
    if n_mies < 2 or sd_mies <= 0:
        raise ValueError("potrzeba n>=2 i sd>0")
    z = NormalDist().inv_cdf
    return (z(1 - alpha / 2) + z(power)) * sd_mies / math.sqrt(n_mies)


if __name__ == "__main__":
    # przykład: sd spreadu 4 pp/mies., 120 miesięcy
    print(f"MDE (sd=4 pp, n=120): {mde_pp(4.0, 120):.2f} pp/mies.")
