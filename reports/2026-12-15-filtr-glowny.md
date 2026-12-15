# Jeden filtr główny w potoku (pipeline-v6): wyniki B/M, issuance, kalibracja (15.12.2026)

Filtr (`scripts/filters.py`, jedna definicja): cena nominalna (skorygowana o późniejsze splity) ≥ 5 USD w miesiącu formowania, potem dolarowy wolumen miesiąca formowania ≥ 20. percentyl przekroju. Specyfikacja główna każdego testu; warianty bez filtra tylko diagnostycznie.
Prereg zacommitowany przed testem i wymuszony bramką (`prereg_gate.py`): B/M `data/prereg/2026-12-15-bm_v3_filtr_glowny.json` (próba #43), issuance `2026-12-15-issuance_filtr_glowny.json` (#44); licznik prób 44. Kryterium z prereg: NIEROZSTRZYGNIĘTE, chyba że ten sam znak w obu podokresach, t_roczny > próg t(df), boot_p<0,05 i efekt ≥ MDE (1,4 pp/mies. zapisane z góry). Tagi: [PRZETESTOWANE].

## B/M (Q5−Q1, pp/mies.), filtr główny
| Okres | Efekt | t roczny (próg t(df)) | boot_p | CI95 | MDE | lat |
|---|---|---|---|---|---|---|
| 2009–2019 | +0,07 | 0,16 (2,26) | 0,86 | [−0,75; 0,85] | 1,34 | 10 |
| 2020–2026 (formowania 2020–2024) | +1,37 | 1,41 (2,78) | 0,11 | [−0,07; 3,31] | 3,51 | 5 |
| cały | +0,50 | 1,13 (2,145) | 0,24 | [−0,29; 1,38] | 1,32 | 15 |
Diagnostyka bez filtra: cały +0,715 (t 1,30, boot_p 0,17); 2020–2026 boot_p 0,0 to artefakt 5 lat (bootstrap oznaczony jako nierozstrzygający poniżej 8 lat).
**Werdykt wg prereg: NIEROZSTRZYGNIĘTE** (znak dodatni w obu podokresach, ale t < próg, boot_p > 0,05, efekt < MDE).

## Issuance (Q1−Q5, niska minus wysoka emisja), filtr główny
| Okres | prawda (splity Yahoo) | t roczny | boot_p | MDE | heurystyka starego kodu |
|---|---|---|---|---|---|
| 2009–2019 | −0,25 | −0,74 | 0,44 | 1,07 | −0,33 |
| 2020–2026 | +0,75 | 0,61 | 0,50 | 4,40 | +0,53 |
| cały | +0,105 | 0,22 | 0,86 | 1,43 | −0,02 |
**Werdykt wg prereg: NIEROZSTRZYGNIĘTE** (znaki przeciwne w podokresach, t≈0,2). Heurystyka starego kodu daje mniej więcej ten sam wniosek po filtrze; kontaminacja splitami była istotna głównie bez filtra.

## Kalibracja momentum (filtr główny, mediana przekroju 161 spółek) i moc
| Efekt wstrzyknięty | Wykrycie (|t|>2): filtr główny | bez filtra (poprzednio) |
|---|---|---|
| 0,25 pp/mies. | 19–23% | 8–10% |
| 0,5 pp/mies. | 60–63% | 22–25% |
| 1,0 pp/mies. | 99,7% | 62–64% |
Placebo: fałszywe alarmy 3% (t naiwny) i 7% (t roczny). Momentum 12-1 po filtrze: +0,25 pp/mies. (t_nai 0,59; t_rok 0,77), 2009–2019 −0,16, 2020–2026 +0,96: znak zgodny z literaturą, nieistotny.
Filtr usuwa szum ze skrajnych zwrotów, więc moc rośnie kilkukrotnie dla schematu z rebalansem miesięcznym. B/M i issuance (formowanie roczne, N_eff≈15 lat) mają MDE ok. 1,3–1,4 pp/mies. (ok. 16%/rok), wiele razy ponad typową premię czynnikową.

## Deflated Sharpe (N=44 z rejestru, liczby z plików wyników)
| Wynik | SR roczny | E[max SR] | DSR |
|---|---|---|---|
| B/M filtr główny, cały | 0,32 | 0,59 | 0,15 |
| B/M filtr główny 2020–2026 | 0,88 | 1,17 | 0,29 |
| issuance (prawda), cały | 0,08 | 0,60 | 0,03 |
| momentum 12-1, cały | 0,13 | 0,49 | 0,05 |
Żaden wynik nie przekracza szumu z 44 prób.

## Wnioski
1. B/M i issuance: nierozstrzygnięte; test nie ma mocy dla realistycznych premii przy 15 latach rocznego formowania. To NIE jest dowód braku efektu.
2. Szerszy rynek (więcej spółek) i miesięczne rebalansowanie podnoszą moc; sam czas (lata) jest ograniczeniem, którego nie usuniemy bez starszych danych.
3. Przeżywalność i koszty nadal nieuwzględnione.


> KOREKTA (Fama-MacBeth, `reports/2026-12-15-fama-macbeth.md`): wykrywalności ze wstrzykniętym efektem w losowy sygnał (tabela mocy kalibracji) zawyżają moc dla realnych czynników; wiarygodne jest MDE z błędu standardowego rzeczywistego szeregu (B/M ok. 1,1–1,4 pp/mies.).
