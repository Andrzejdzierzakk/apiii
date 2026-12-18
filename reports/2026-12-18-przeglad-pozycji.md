# Przegląd pozycji w silniku i kandydaci AI (18.12.2026)

Skrypty: `scripts/holdings_v5_ext.py` (składniki v5 dla wszystkich pozycji) i `scripts/holdings_review.py` → `data/views/holdings_review.json`. Wyceny 17.12 (NBP 245/A). Opis, NIE test, bez nowej próby.

## Jak uzupełniono dane (zamiast „nie wiem”)
- Silnik v5 pomijał spółki zagraniczne (TSM, ASML, ASM, SK Hynix), nie-tech (V, UNH, LLY) i spółki z rokiem obrotowym ≠ kalendarzowy (AVGO, WDC, część LRCX/AMAT/MU). Przyczyna: uniwersum = tech z USA, dane z ramek SEC CY2025.
- Te same 4 składniki (ni_be, ope_be, fcf_me, resff3) policzono dla każdej pozycji: finanse z Yahoo fundamentals-timeseries (najnowszy rok obrotowy zakończony do 30.06.2026), ceny miesięczne ze splitami, ta sama formuła resff3 co w `ranking_v5.py`; wynik ustawiono w przekroju zamrożonych rankingów v5 (1315 i 841 spółek) [PRZETESTOWANE].
- Walidacja na spółkach, które silnik już ocenia: GOOGL, AMZN, LLY, NVDA — ni_be i ope_be zgodne co do cyfry; resff3 identyczne dla wszystkich [PRZETESTOWANE]. Różnice: LRCX, AMAT, MU (inny rok obrotowy) oraz fcf_me (silnik często brak tagów, rozszerzenie liczy z Yahoo): percentyl różni się o ok. 5–15 pkt (LRCX 99,9 → 91,1; AMZN 71,2 → 50,7; NVDA 88,2 → 72,4) — to margines błędu metody [PRZETESTOWANE].
- ASM i SK Hynix mają 3 z 4 składników (brak fcf_me w Yahoo); bramka v5 wymaga ≥3, więc są oceniane [PRZETESTOWANE]. Waluty lokalne (ratio), FX w resff3 pominięty [ZAŁOŻENIE].
- v5 nie jest potwierdzonym czynnikiem (bramka JKP: dolna granica alfy netto < 0). Percentyl = opis profilu, nie prognoza.

## Pozycje [PRZETESTOWANE]
| Linia | Wartość PLN | Zysk PLN | Podatek PLN | v5 percentyl (1315 / 841; w nawiasie wynik silnika dla spółek z uniwersum) | Skł. | Mom. 12-1 | Mom. 1 mies. |
|---|---|---|---|---|---|---|---|
| 000660.KS (XTB_EUR) | 8 060 | -841 | -160 | 98.3 / 97.6 | 3/4 | +94.1% | -1.1% |
| ASML (XTB_EUR) | 8 065 | -1 725 | -328 | 95.3 / 94.2 | 3/4 | +33.4% | +0.3% |
| AMAT (XTB_EUR) | 7 040 | -1 864 | -354 | 94.4 / 93.3 (90.7) | 4/4 | +55.2% | -14.9% |
| WDC (BOS_IKE_USD) | 3 161 | 52 | 0 | 93.5 / 93.1 | 4/4 | +124.6% | -12.1% |
| LRCX (XTB_EUR) | 6 672 | -2 229 | -423 | 91.1 / 91.0 (99.9) | 4/4 | +54.0% | -17.2% |
| V (BOS_IKE_USD) | 8 809 | 1 249 | 0 | 89.8 / 89.4 | 4/4 | +24.4% | +3.9% |
| LLY (XTB_PLN) | 22 041 | 12 459 | 2 367 | 82.1 / 82.3 | 4/4 | +32.4% | -1.5% |
| UNH (XTB_PLN) | 7 468 | 2 396 | 455 | 78.0 / 75.3 | 4/4 | +26.7% | -12.7% |
| TSM (BOS_IKE_USD) | 4 455 | -887 | 0 | 77.1 / 74.2 | 4/4 | +48.4% | -8.0% |
| TSM (XTB_PLN) | 24 773 | 2 620 | 498 | 77.1 / 74.2 | 4/4 | +48.4% | -8.0% |
| NVDA (XTB_PLN) | 4 534 | -466 | -89 | 73.9 / 72.4 (88.2) | 4/4 | +15.9% | -25.5% |
| NVDA (XTB_PLN) | 22 929 | -2 074 | -394 | 73.9 / 72.4 (88.2) | 4/4 | +15.9% | -25.5% |
| MU (XTB_USD) | 14 252 | -281 | -53 | 76.9 / 71.3 (66.0) | 4/4 | +274.6% | -22.0% |
| ASM (XTB_EUR) | 7 001 | -1 887 | -359 | 70.4 / 65.8 | 3/4 | +22.8% | -4.3% |
| ASM (XTB_PLN) | 27 305 | -708 | -135 | 70.4 / 65.8 | 3/4 | +22.8% | -4.3% |
| GOOGL (XTB_PLN) | 14 766 | -229 | -43 | 61.6 / 57.3 | 4/4 | -12.4% | +5.5% |
| AMZN (BOS_IKE_USD) | 8 631 | 303 | 0 | 56.3 / 50.7 (71.2) | 4/4 | +3.1% | +7.7% |
| AVGO (BOS_IKE_USD) | 6 472 | 880 | 0 | 53.4 / 48.9 | 4/4 | -18.5% | -0.5% |
| AVGO (XTB_PLN) | 7 087 | 2 090 | 397 | 53.4 / 48.9 | 4/4 | -18.5% | -0.5% |

## Wnioski
- **Najsłabsze w silniku (dwa kryteria naraz: v5 poniżej 65. percentyla i momentum 12-1 poniżej +5%): AVGO (53,4 / 48,9; −18,5%), AMZN (56,3 / 50,7; +3,1%), GOOGL (61,6 / 57,3; −12,4%).** Wszystkie nadal powyżej mediany rankingu, więc silnik nie ocenia ich jako „słabych”, tylko jako najsłabsze z obecnego portfela [PRZETESTOWANE].
- **Podatek przy zamknięciu:** AVGO i AMZN na IKE: 0 PLN (AVGO IKE zysk +880 PLN, AMZN +303 PLN); AVGO na XTB_PLN: ok. 397 PLN Belki; GOOGL jest stratna (−229 PLN) i już w rotacji B.
- **Najsilniejsze w silniku:** SK Hynix 98,3; ASML 95,3; AMAT 94,4; WDC 93,5; LRCX 91,1; V 89,8 (rozszerzone, 1315). Momentum 1 mies. ujemne dla NVDA (−25,5%), MU (−22,0%), LRCX (−17,2%), AMAT (−14,9%) = skutek korekty, nie sygnał słabości długoterminowej [PRZETESTOWANE].
- **„Wzrosty już minęły”:** momentum 12-1 mówi o kontynuacji zwycięzców [CYTOWANE: Jegadeesh i Titman 1993]. Spółki, które już mocno wzrosły (MU +275%, WDC +125%, SK Hynix +94%), wg silnika są nadal w górnej połowie; sprzedaż ich „bo urosły” jest sprzeczna z modelem.
- **V nie jest słabą spółką wg silnika (89,8)** — wcześniejsza propozycja użycia V jako źródła gotówki wynikała wyłącznie z podatku (IKE, 0 PLN). Przy kryterium „słabe w silniku” źródłem środków z IKE byłyby AVGO (1 556 USD) i AMZN (2 075 USD), nie V.
- **Koszt podatkowy:** LLY na XTB: zamknięcie w 2026 = ok. 2 367 PLN Belki (zysk +12 459 PLN, v5 82,1); UNH ok. 455 PLN (v5 78,0).
- **Kandydaci AI z górnego kwintyla v5 spoza portfela:** KLAC (85,0), SMCI (80,6), PENG (83,7). Popularne nazwy AI słabiej: MRVL 64,4; ANET 59,6; ARM 52,6; CRDO 50,7; AMD 42,9; ALAB 36,1 [PRZETESTOWANE].

## H5 (weto jakościowe, subagent 18.12)
- **SMCI: WETO.** Q1 FY27 z „zamknięciem finansowym niezakończonym”, bez audytu [CYTOWANE: exhibit 99.1, 03.11.2026, EDGAR]; materialna słabość kontroli i negatywna opinia BDO [NIEZWERYFIKOWANE: agregatory]; śledztwa DOJ/SEC wokół eksportu [CYTOWANE: CFO Dive, Fortune].
- **KLAC: brak weta (uzupełnione 18.12).** Rejestr SEC (`data.sec.gov/submissions`): jedyny 8-K w 2026-10/12 to 06.11.2026 z pozycjami 5.07 (głosowanie), 8.01 (inne zdarzenia), 9.01 (załączniki) [CYTOWANE: SEC submissions KLAC, akcesja 0001193125-26-451824]; w oknie 20 sesji (od 18.11) brak jakiegokolwiek 8-K, są tylko Form 4/144. Brak pozycji ostrzegawczych (1.05, 2.06, 3.01, 4.01, 4.02, 5.02) [PRZETESTOWANE: lista pozycji]. Treść 8.01 i kody transakcji Form 4 nieczytane (www.sec.gov blokuje klienta bez identyfikacji); rewizje EPS poza zakresem źródeł [NIEZWERYFIKOWANE].
- PENG: brak weta (H5 z 18.12, wcześniejszy subagent).
- Kandydaci AI po H5: PENG (przechodzi), KLAC (przechodzi, z zastrzeżeniem powyżej), SMCI (odrzucona).

## Kwoty, opcja 1 (`scripts/plan_ai.py` → `data/views/plan_ai.json`) [PRZETESTOWANE arytmetyka; ceny zamknięcia 17.12]
Źródła: rotacja B (XTB_EUR 8 277,39 EUR; XTB_PLN GOOGL 14 766,42 PLN), V na IKE (2 112,06 USD netto), slot 7 000 USD (XTB_USD). Po FX 0,5% na XTB.
Ceny: PENG 43,29; KLAC 151,30 [NIEZWERYFIKOWANE: możliwy split, sprawdzić w XTB]; NVDA 137,77 USD.

Wariant z KLAC (po 1/3):
| Konto | PENG | KLAC | NVDA |
|---|---|---|---|
| XTB_EUR | 2 745,33 EUR | 2 745,33 EUR | 2 745,33 EUR |
| XTB_PLN | 4 897,53 PLN | 4 897,53 PLN | 4 897,53 PLN |
| XTB_USD | 2 333,33 USD | 2 333,33 USD | 2 333,33 USD |
| IKE (całe akcje) | 18 szt. | 4 szt. | 5 szt. (reszta 32,77 USD) |
| Razem | ok. 30 060 PLN | ok. 29 336 PLN | ok. 29 684 PLN |

Wariant bez KLAC (po 1/2): XTB_EUR po 4 118,00 EUR; XTB_PLN po 7 346,29 PLN; XTB_USD po 3 500 USD; IKE PENG 26 szt., NVDA 7 szt.; razem PENG ok. 44 909 PLN, NVDA ok. 44 239 PLN.

Ryzyka: NVDA łącznie ok. 57 tys. PLN (z istniejącymi liniami); PENG to mniejsza spółka (wyższa zmienność). Rozrachunek rotacji w 2026: termin [NIEZWERYFIKOWANE: kalendarz XTB].

## KLAC — sprawdzenie (18.12)
- **Cena 151,30 USD nie jest błędem splitu.** Yahoo: split 10:1 był 12.06.2026, a ostatnie zamknięcie 17.12 to 151,30 [PRZETESTOWANE, dane Yahoo]. Kwoty w planie są poprawne.
- **8-K z 06.11.2026 nie zweryfikowany.** SEC blokuje zapytania bez identyfikacji (generyczny User-Agent): HTTP 403-podobna strona „undeclared automated tool”. Nie podałem danych kontaktowych bez zgody użytkownika [zasada prywatności].
- **Wyszukiwarka:** ten sam 8-K dotyczy zgromadzenia akcjonariuszy 2026 (trzy propozycje, dziewięciu kandydatów do rady). Data w wyniku to ok. 4 listopada, nie 6 [NIEZWERYFIKOWANE]. Wyniki głosowań są w tabelach bez nagłówków, więc nie da się ich odczytać wiarygodnie [NIEZWERYFIKOWANE].
- **Status H5 KLAC (uzupełniony przez rejestr SEC `data.sec.gov`):** 8-K z 06.11.2026 ma pozycje 5.07, 8.01, 9.01; w oknie 20 sesji brak jakiegokolwiek 8-K; brak pozycji ostrzegawczych [CYTOWANE: SEC submissions]. Brak weta. Nieczytane: treść 8.01, kody Form 4, rewizje EPS [NIEZWERYFIKOWANE].
- Wpływ na plan: wariant z KLAC (cena 151,30 USD) jest dopuszczony po H5.
