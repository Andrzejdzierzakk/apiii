# Czynnik kz_index (Kaplan-Zingales, PIT) — próba #64 (kz_index_v9_D)

Status: **NIEROZSTRZYGNIĘTE** (wg prereg `data/prereg/2026-12-17-kz_index_v9_D.json`, pipeline-v30).
Wynik: `data/results/2026-12-17-kz_index_v9_D.json` (uruchomienie 17.12.2026).

## Wynik [PRZETESTOWANE]
- Lata formowania: 13 (2011–2023), brak pominiętych. Kill-switch (min 11 lat) nie zadziałał.
- Średni roczny zysk netto (kierunek −1, po koszcie 0,2 pp/rok): **+0,07 pp/mies.**
- t NW (lag 12): 0,33 vs próg 2,18 (t 5%, df 12).
- Bootstrap (centrowany, blok 1 rok): p = 0,72; 95% CI [−0,29; 0,45].
- Holm (m = 64): p_holm = 1,0.
- Podokresy: 2011–2016 +0,10; 2017–2023 +0,04 (oba dodatnie).
- Robust: bez najlepszego roku −0,05; bez dwóch najlepszych lat −0,14 (oba ujemne).
- MDE konserwatywne: **2,96 pp/mies.** (sd 3,2 pp [ZAŁOŻENIE]).

## Interpretacja
- Efekt nie przekracza progu sukcesu i nie przechodzi Holma ani robust.
- Wynik zerowy wolno raportować tylko z MDE: test wykrywa efekty od ok. 2,96 pp/mies.; efekty rzędu 0,1–0,5 pp/mies. są w jego zasięgu zerowym.
- Dodatni średni zysk nie jest stabilny: znak zmienia się po usunięciu najlepszych lat.

## Ograniczenia (z prereg i red-teamu #64) [ZAŁOŻENIE/NIEZWERYFIKOWANE]
- Selekcja długu: 77% wierszy kz_pit bez wartości (głównie spółki bez długu, potencjalnie niski KZ). Kierunek błędu nieznany.
- Dywidendy: spółka bez żadnego z 5 tagów = Div 0 [ZAŁOŻENIE: niepłacąca].
- Survivorship: uniwersum notowane dziś; 185 CIK bez SIC nie wykluczonych.
- Współczynniki KZ i kierunek −1 [NIEZWERYFIKOWANE w pełnym tekście LPS 2001].
- Ekstrema KZ (min −7 532, max 153 542) nie zweryfikowane jako błędy danych.

## Kontrola przed uruchomieniem
- Red-team #64: brak crashów i sprzeczności prereg/kod; zastrzeżenia jak wyżej.
- Bramka parametrów OK; pipeline-v30 zgodny z zamrożeniem.
