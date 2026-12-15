# Szerokie uniwersum: B/M na wszystkich sektorach (poza finansami), filtr główny (15.12.2026)

Prereg #46 `data/prereg/2026-12-15-bm_broad_filtr_glowny_v2.json` zacommitowany przed testem (próba #45 nieuruchomiona i zastąpiona po red-team). Potok `pipeline-v9` (zgodny z v8 wg wpisu w `data/pipeline_freeze.json`: poprawka awarii dzielenia przez zero, bez zmiany definicji testu). Test przez bramkę prereg, wynik `data/broad_results.json`. Licznik prób: 46. Tagi: [PRZETESTOWANE].

## Próba
3435 spółek notowanych (bez finansów) z tickerem, 3147 z cenami Yahoo, 2272 z B/M. Przekrój po filtrze głównym: 141 spółek (2009) → 1011 (2024), mediana ok. 800 [z `n_po_latach`]. Obciążenie przeżywalnością (tylko spółki notowane dziś) i brak kosztów nadal obowiązują.

## B/M (Q5−Q1, pp/mies.), filtr główny
| Okres (rok bilansu) | Efekt | t roczny (próg t(df)) | boot_p | MDE | lat |
|---|---|---|---|---|---|
| 2008–2018 | −0,53 | −1,63 (2,26) | 0,087 | 1,02 | 10 |
| 2019–2024 | +1,07 | 1,54 (2,57) | 0,086 | 2,38 | 6 |
| cały | +0,07 | 0,18 (2,13) | 0,87 | 1,12 | 16 |
**Werdykt maszynowy wg prereg: NIEROZSTRZYGNIĘTE** (znaki przeciwne w podokresach, t poniżej progu, boot_p>0,05, efekt poniżej MDE). Diagnostyka bez filtra: cały −8,9 pp/mies. (artefakt wartości skrajnych), co potwierdza konieczność filtra.
Deflated Sharpe (N=46): cały 0,02; 2008–2018 0,00; 2019–2024 0,34 (5–6 lat, niewiarygodne).

## Kontrole
- **Placebo wycieku** (B/M permutowane w przekroju, 20 prób): średni spread −0,026 pp, sd 0,073, istotnych 5% [oczekiwane ok. 5%]. Metoda nie produkuje fałszywego efektu.
- **Moc na szerokim uniwersum** (momentum + wstrzyknięty efekt, mediana przekroju 1014 spółek): efekt 0,25 pp/mies. wykrywany w 81–84% prób, 0,5 pp w 100%; placebo 2–5% [t roczny z progiem t(df=10)=2,228]. Momentum 12-1 po filtrze: +0,23 pp/mies., t 0,69, znak zgodny z literaturą, nieistotny.
- **Wniosek o mocy:** dla schematu z rebalansem miesięcznym szerokie uniwersum daje wysoką moc nawet dla 0,25 pp. Dla B/M z formowaniem rocznym MDE nadal wynosi 1,1 pp/mies. (ok. 13%/rok), bo efektywne N to 16 lat. Szerokość próby podnosi moc przekroju, nie liczbę niezależnych lat.

## Wnioski i dalsze kroki
1. B/M na szerokim uniwersum: nierozstrzygnięte. Znak ujemny w latach 2008–2018 i dodatni w 2019–2024 zgadza się z opisywanym w literaturze okresem słabości wartości w latach 2010., ale to [NIEZWERYFIKOWANE] i nie wnosi dowodu.
2. Aby podnieść moc dla czynników wolnozmiennych (B/M, jakość), standardem jest **regresja Fama-MacBetha** (miesięczne przekroje z ciągłym regresorem, błąd standardowy z szeregu 190+ miesięcznych nachyleń, korekta Newey-West) zamiast rocznych kwintyli; wymaga osobnego prereg i testów jednostkowych (nowa próba).
3. Przeżywalność, koszty transakcyjne i OOS (formowania do 2024 sięgają 2026) pozostają otwarte; potwierdzenie możliwe tylko przez forward-log.


> KOREKTA (Fama-MacBeth, `reports/2026-12-15-fama-macbeth.md`): moc „0,25 pp w 81–84%” dotyczy losowego sygnału z wstrzykniętym efektem i nie przenosi się na realny B/M; zmierzone MDE B/M to 1,1 pp/mies. i Fama-MacBeth go nie obniża.
