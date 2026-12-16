# Top 10 kompozytu przez pół roku (30.06.2026 → 14.12.2026) — diagnostyka, próba #55

Status: **diagnostyka opisowa, NIE werdykt**. Pre-rejestracja: `data/prereg/2026-12-16-top10_pol_roku.json` (sha256 80560e12…, bramka `prereg_gate` OK). Skrypt: `scripts/top10_pol_roku.py`. Wynik: `data/top10_pol_roku_2026-06.json`. Potok: pipeline-v19.

## Wynik [PRZETESTOWANE]
Kupione 30.06.2026 po filtrze głównym (uniwersum 1673 spółek, z kompozytem 1486), trzymane do ostatniej świecy grudnia (dane do ok. 15.12). Zwrot łączny (adjclose), bez rebalansu:

| Portfel | Zwrot |
|---|---|
| Top 10 kompozytu, brutto | −4,98% |
| Top 10 kompozytu, netto (0,2 pp round trip) [ZAŁOŻENIE] | −5,18% |
| Uniwersum po filtrze (średnia równoważona) | −8,00% |
| SMH | −36,75% |
| Nie robić nic | 0,00% |

Top 10: WOLF, EVC, REAL, RNG, TALO, CLYM, COKE, M, PBI, TCMD.

Spread top 10 − uniwersum: +1,20 pp/mies., sd 3,22 pp/mies., t(5) = 0,92, MDE 3,68 pp/mies [PRZETESTOWANE].

## Jak to czytać
- **Gdybyśmy na tym wyszli:** top 10 straciło ok. 5% netto. Lepiej niż uniwersum (−8%) i SMH (−37%), gorzej niż nic nie robić (0%).
- **Werdykt: NIEROZSTRZYGNIĘTY.** Sześć obserwacji miesięcznych (<30), t = 0,92 daleko poniżej progu, spread poniżej MDE. Nie wolno z tego wnioskować ani o przewadze, ani o braku przewagi.
- **Porównanie z pre-rejestracją:** MDE w prereg był 5,7 pp/mies. (założone sd 5 pp, [ZAŁOŻENIE]). Realne sd spreadu wyszło 3,2 pp, więc MDE 3,7 pp. Wniosek nie zmienia się.

## Odchylenia od pre-rejestracji (ujawnione)
1. **Brak ceny końcowej = −100%.** Prereg tego nie precyzował. Wynik główny liczy taki przypadek jako −100% (red-team: pominięcie zawyżałoby wynik przy przeżywalności). Uniwersum: 2 spółki bez ceny końcowej. Top 10: 0 braków, więc wariant bez braków daje ten sam wynik.
2. **Koniec ceny** = ostatni słupek grudnia w cache (dane do ok. 15.12), a nie 14.12 z prereg. Miesięczne świece nie pozwalają na dokładniejszą datę.
3. **Bramka parametrów** porównuje dane zadeklarowane w skrypcie z prereg. Nie wykrywa parametrów, których kod nie używa (np. `sd_zalozone_pp`).

## Ograniczenia, które rozstrzygają o interpretacji
- **Przeżywalność:** uniwersum to spółki notowane dziś, więc zarówno top 10, jak i benchmark są obciążone w górę.
- **Holdout 2025+ wykorzystany jednorazowo** na tej specyfikacji. Kolejna próba na tym samym okresie nie jest już holdoutem.
- **Jedna realizacja, jedno formowanie.** Wynik zależy od daty startu; nie jest estymatą średniej przewagi.
- **Zwroty adjclose**, koszt 0,2 pp round trip [ZAŁOŻENIE]; benchmarki bez kosztów.
- **Płynność:** `dv` = close × volume, oba skorygowane o splity, więc iloczyn jest poprawny (sprawdzone na AAPL 2020).

## Red-team (przed wynikiem, bez wyników)
Subagent (haiku, zgodnie z CLAUDE.md) znalazł: pomijanie braków cen (poprawione, −100%), nieprecyzyjną datę końca (odnotowane), tautologiczną bramkę (odnotowane), niedokładną etykietę benchmarku uniwersum (benchmark = spółki z co najmniej jednym składnikiem; odnotowane). Jego zarzut o nieskorygowanej płynności odrzucono: wolumen w cache jest skorygowany o splity.

## Co dalej
- Ta sama diagnostyka dla innych formowań nie jest werdyktem: każde nowe okno to nowa próba w rejestrze.
- Warunek unieważnienia (kill-switch): jeśli netto top 10 nie będzie wyraźnie powyżej uniwersum przy MDE w kolejnych oknach, model nie przechodzi do kolejnego etapu.
- Holdout 2025+ wyczerpany dla tej specyfikacji.
