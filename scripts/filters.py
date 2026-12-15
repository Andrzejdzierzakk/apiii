#!/usr/bin/env python3
"""JEDNA definicja filtra głównego potoku (od pipeline-v6). Wszystkie testy czynnikowe używają go jako specyfikacji głównej.

Powód (kontrola dodatnia 15.12): bez filtra średnie kwintyli psują ekstremalne zwroty tanich akcji i błędy danych
(417 z 645 292 ticker-miesięcy ma zwrot >+300%/<-95%, 89% z nich cena <5 USD).
Reguła: (1) cena NOMINALNA (skorygowana o późniejsze splity) w miesiącu formowania >= 5 USD; (2) wśród pozostałych dolarowy wolumen
miesiąca formowania >= 20. percentyl przekroju. Warianty bez filtra wolno raportować tylko jako diagnostykę.
"""
import numpy as np

FILTR_GLOWNY = {"cena_nominalna_min_usd": 5.0, "plynnosc_percentyl_min": 20,
                "plynnosc": "dolarowy_wolumen_miesiaca_formowania", "kolejnosc": "cena_potem_plynnosc"}


def wybierz(kandydaci, filtr=FILTR_GLOWNY):
    """kandydaci: lista (cena_nominalna, dolarowy_wolumen, ładunek). Zwraca ładunki po filtrze."""
    po_cenie = [k for k in kandydaci if k[0] >= filtr["cena_nominalna_min_usd"]]
    if not po_cenie:
        return []
    prog = np.percentile([k[1] for k in po_cenie], filtr["plynnosc_percentyl_min"])
    return [k[2] for k in po_cenie if k[1] >= prog]
