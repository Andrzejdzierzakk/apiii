# Walidacja zewnętrzna z danymi JKP (Jensen-Kelly-Pedersen): kompozyt na 4 regionach (15.12.2026)

Źródło: `data.jkpfactors.com` (host dodany do środowiska 15.12; publiczne pliki parquet, dane 1950–2025), `scripts/fetch_jkp.py`, `scripts/jkp_check.py` (plan zacommitowany przed uruchomieniem; kalibracja/prior, nie próba wyboru spółek), wynik `data/jkp_check.json`. Tagi: [PRZETESTOWANE].
Serie: miesięczne zwroty long-short (znak wg literatury) portfeli ważonych kapitalizacją z ograniczeniem wag dla pięciu czynników z naszego kompozytu: B/M (`be_me`), rentowność (`gp_at`), wzrost aktywów (`at_gr1`), emisja netto (`chcsho_12m`), momentum 12-1 (`ret_12_1`); „kompozyt JKP” = średnia tych pięciu. Wartości w % miesięcznie, t Newey-West(12). Uwaga: to inne portfele niż nasze rangi (cap-weighted vs rangi równoważone), więc porównujemy znak i rząd wielkości.

## Kompozyt JKP (średnia 5 czynników), % miesięcznie
| Region | Pełny okres | 2005–2025 | Okno B/M 2009-07..2025-06 | Ostatnie 5 lat | Ważone (1,0/0,6/0,3), 2005–2025 |
|---|---|---|---|---|---|
| USA | +0,34 (t 6,0) | +0,15 (t 1,57) | +0,16 (t 1,35) | +0,41 (t 1,29) | +0,32 |
| Rynki rozwinięte | +0,26 (t 4,4) | +0,22 (t 4,27) | +0,23 (t 3,95) | +0,42 (t 4,59) | +0,27 |
| Rynki wschodzące | +0,32 (t 7,2) | +0,23 (t 4,84) | +0,26 (t 6,08) | +0,20 (t 2,39) | +0,29 |
| Świat bez USA | +0,26 (t 4,9) | +0,23 (t 5,32) | +0,24 (t 5,73) | +0,33 (t 4,60) | +0,26 |

## Składniki pojedynczo, 2005–2025 (% mies., t)
| Składnik | USA | Rozwinięte | Wschodzące | Świat bez USA |
|---|---|---|---|---|
| Wartość (B/M) | −0,05 (−0,22) | +0,16 (0,89) | +0,33 (1,80) | +0,21 (1,23) |
| Rentowność (GP/A) | +0,31 (2,11) | +0,20 (2,15) | +0,22 (1,31) | +0,22 (1,91) |
| Wzrost aktywów | +0,09 (0,49) | +0,08 (0,69) | +0,01 (0,08) | +0,06 (0,56) |
| Emisja netto | +0,21 (1,09) | +0,18 (2,20) | +0,15 (1,90) | +0,16 (3,04) |
| Momentum 12-1 | +0,19 (0,72) | +0,49 (2,51) | +0,43 (2,01) | +0,49 (2,61) |

## Wnioski
1. **Ten sam kompozyt działa poza USA.** W latach 2005–2025 daje +0,22 do +0,23% miesięcznie (t 4,3 do 5,3) na rynkach rozwiniętych, wschodzących i w całym świecie bez USA, także w oknie naszych testów (t 4,0 do 6,1) i w ostatnich 5 latach. To niezależna próba (inne kraje i spółki), więc wzmacnia prior dla kompozytu.
2. **USA po 2005 jest słabsze**, +0,15% (t 1,57), co zgadza się z naszym wynikiem na własnych danych (+0,44 pp w rangach, t 0,99, nierozstrzygnięte) i z Frenchem (HML ≈ 0). W USA ostatnie 5 lat (+0,41%) są mocniejsze niż starsze, co wspiera wagi czasowe.
3. **Najbardziej stabilne składniki poza USA:** momentum (t 2,0 do 2,6) i emisja netto (t 1,9 do 3,0); rentowność istotna w USA, rozwiniętych i świecie bez USA; wartość istotna głównie na wschodzących; wzrost aktywów słaby wszędzie. Kierunek składników jest zgodny z naszym kompozytem, poza wzrostem aktywów, który niewiele wnosi.
4. **Prior do estymaty bayesowskiej (opisowo, wrażliwość):** średnia kompozytu JKP 2005–2025 w czterech regionach ≈ 0,21% mies. (sd 0,15 zakładane). Z naszą estymatą 0,44 ± 0,45 pp daje a posteriori ≈ +0,22 pp (sd 0,14), P(efekt>0) ≈ 0,94 [ZAŁOŻENIE: skala rang vs portfele cap-weighted]. Wcześniejszy prior Frencha (0,35 przed dyskontem; 0,175 po) daje +0,26 do +0,38, więc wnioski są spójne.
5. **Ograniczenia:** JKP używa danych pełnych z CRSP/Compustat, w tym spółek zdelistowanych (lepsze od naszych pod względem przeżywalności), ale to nadal publikowane portfele, z kosztami niewliczonymi. Dla pojedynczych spółek i kosztów nic z tego nie wynika.
