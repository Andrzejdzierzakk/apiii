# Momentum 12-1 na całym rynku USA (wszystkie sektory, w tym finanse), 20 lat (15.12.2026)

Prereg #48 `data/prereg/2026-12-15-momentum_all_us_filtr_glowny.json` zacommitowany przed testem; red-team przed uruchomieniem; potok `pipeline-v14` (zgodny z v12/v13: dopisanie pliku do zamrożenia i poprawka etykiety symulacji mocy po red-team, bez zmiany reguły decyzyjnej). Wynik `data/momentum_all_results.json`. Licznik prób 48. Tagi: [PRZETESTOWANE].

Próba: 4573 spółki notowane dziś (SEC), 4187 z cenami Yahoo 2005–2026; po filtrze głównym mediana 1401 spółek w przekroju; 251 miesięcy.

| Okres | Q5−Q1 pp/mies. | t NW(12) | boot_p (lata) | MDE | lat |
|---|---|---|---|---|---|
| 2005–2012 | −0,46 | −0,58 | 0,66 | 2,19 | 7 |
| 2013–2019 | +0,43 | 1,45 | 0,21 | 0,83 | 7 |
| 2020–2026 | +0,59 | 1,57 | 0,007* | 1,04 | 7 |
| cały | +0,18 | 0,57 | 0,52 | 0,91 | 21 |
*7 lat: bootstrap oznaczony jako nierozstrzygający (<8 lat).
**Werdykt maszynowy wg prereg: NIEROZSTRZYGNIĘTE** (znak ujemny w 2005–2012 z załamaniem 2009, t poniżej progu 2,09, efekt poniżej MDE 0,91). Deflated Sharpe (N=48): ok. 0,03.
Placebo (permutacja sygnału, 100 prób): średnio +0,002 pp, t>1,96 w 7%. Moc z wstrzyknięciem w losowy sygnał (95% dla 0,25 pp) zawyża moc dla realnego czynnika (patrz `reports/2026-12-15-fama-macbeth.md`); wiarygodne jest MDE 0,91 pp/mies.

Ograniczenia: przeżywalność (tylko notowane dziś), brak kosztów (miesięczny rebalans momentum ma wysoki obrót), ostatni słupek (grudzień 2026) częściowy na 15.12, wśród spółek z NYSE Arca mogą być trusty/ETF składające 10-K, tickers[0] jako stała tożsamość; brak spółek spoza USA.

Wniosek: nawet przy ok. 1400 spółkach i 21 latach MDE ≈ 0,9 pp/mies. (ok. 11%/rok). Ogranicza to zmienność czasowa premii, nie liczba spółek. Ten wynik potwierdza diagnozę z Fama-MacBetha.
