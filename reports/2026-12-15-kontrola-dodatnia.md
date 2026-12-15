# Kontrola dodatnia potoku: dlaczego momentum 12-1 miało znak ujemny (15.12.2026)

Plan i kryteria zapisane PRZED uruchomieniem: `scripts/positive_control.py` (commit `18f8218`). Wyniki: `data/positive_control.json`, `/tmp/pc.log`. Kalibracja, nie próba o przewagę (licznik prób bez zmian).
Tagi: [PRZETESTOWANE] policzone, [ZAŁOŻENIE], [NIEZWERYFIKOWANE].

## Wyniki wg hipotez
**H1 błąd wyrównania/indeksowania: ODRZUCONA** [PRZETESTOWANE]
- Znane wartości: NVDA zwrot 2024-01 = +24,24% (oczekiwane ok. +24%), nominalny close AAPL 2020-12 = 132,69 (oczekiwane 132,69) [oczekiwania z pamięci, ZAŁOŻENIE].
- Wyrocznia (sygnał = zwrot następnego miesiąca): spread +42,4 pp/mies. (t 46,8); odwrócony znak: −42,4 pp (symetria). Sygnał losowy: +0,34 pp (t 0,95). Daty i kierunek spreadu są poprawne.

**H2 załamania momentum: CZĘŚCIOWO POTWIERDZONA.** Spread po latach (filtr, szerokie uniwersum) jest ujemny w 2009 (−5,4 pp/mies.) i 2016 (−1,5), zgodnie z załamaniem momentum po kryzysie. Bez miesięcy 2009-03..06 i 2020-03..06 wynik filtrowany rośnie: +0,34 pp/mies. (t 1,21), ale nadal nieistotny.

**H3 skład próby: GŁÓWNA PRZYCZYNA ZNAKU UJEMNEGO** [PRZETESTOWANE]
| Zbiór | Filtr (cena nominalna ≥5 USD, płynność ≥20. percentyl) | Q5−Q1 pp/mies. | t | Q1−śr. |
|---|---|---|---|---|
| tech 584 | brak | −0,61 | −1,12 | +0,57 |
| tech 584 | tak | +0,25 | +0,59 | −0,19 |
| szerokie 4266 | brak | −15,05 | −1,07 | +11,41 |
| szerokie 4266 | tak | +0,19 | +0,61 | −0,12 |
Bez filtra przegrani (Q1) „wygrywają” o 11 pp miesięcznie w szerokim uniwersum, co jest absurdalne. Przyczyna: ekstremalne zwroty z tanich akcji. W danych 417 z 645 292 obserwacji ticker-miesiąc (0,065%) ma zwrot >+300% lub <−95%, a 89% z nich dotyczy akcji poniżej 5 USD; są wśród nich artefakty (np. PPCB +2 499 900% przy cenie ok. 0). Rok 2024 w nieprzefiltrowanym szerokim uniwersum ma spread −297 pp/mies. Po filtrze znak jest dodatni, jak w literaturze, ale mały i nieistotny.

## Wnioski
1. **Potok jest poprawny w wyrównaniu dat i kierunku spreadu** (H1 odrzucona), a znak momentum jest zgodny z literaturą po standardowym filtrze. Warunek unieważnienia z audytu (znak odwrócony po filtrze) NIE zaszedł.
2. **Czego kontrola NIE dowodzi:** moc na realistycznych premiach. Momentum po filtrze to +0,2–0,3 pp/mies. (t≈0,6) przy MDE ok. 1 pp/mies.; potok nie wykryje premii tej wielkości w tej próbie. Przeżywalność nadal nienaprawiona.
3. **Wyniki „bez filtra” są niewiarygodne** (dominują wartości skrajne i błędy danych). Dotyczy to też wcześniejszych wariantów B/M i issuance „bez filtra”: wiążące są warianty z filtrem (B/M +0,33 pp/mies., t 0,75, MDE 1,3; issuance +0,14, t 0,31), oba nierozstrzygnięte.
4. **Reguła od teraz:** specyfikacja główna musi mieć filtr ceny nominalnej ≥5 USD i płynności (oraz kontrolę zwrotów skrajnych); warianty bez filtra tylko jako diagnostyka. Zasada wpisana do CLAUDE.md.
5. Dwa różne filtry w kodzie (B/M: cena ≥5 USD i kapitalizacja ≥100 mln USD; kontrola: cena ≥5 USD i płynność) to niespójność do ujednolicenia w kolejnej wersji potoku (jedna definicja w pliku konfiguracyjnym i w prereg).


> KOREKTA: tabela mocy w tym i następnych raportach opisuje losowy sygnał; patrz `reports/2026-12-15-fama-macbeth.md`.
