# Przegląd pozycji w silniku i kandydaci AI (18.12.2026)

Skrypt: `scripts/holdings_review.py` → `data/views/holdings_review.json`. Wyceny z 17.12 (NBP 245/A). Opis, NIE test, bez nowej próby.

## Pozycje [PRZETESTOWANE]
| Linia | Wartość PLN | Zysk PLN | Podatek przy zamknięciu teraz | v5 percentyl | Mom. 12-1 |
|---|---|---|---|---|---|
| LRCX (XTB_EUR) | 6 672 | −2 229 | −423 (oszczędność) | 99,9 | +54% |
| AMAT (XTB_EUR) | 7 040 | −1 864 | −354 | 90,7 | +55% |
| NVDA ×2 (XTB_PLN) | 27 463 | −2 540 | −483 | 88,2 | +16% |
| AMZN (IKE) | 8 631 | +303 | 0 | 71,2 | — |
| MU (XTB_USD) | 14 252 | −281 | −53 | 66,0 | +275% |
| GOOGL (XTB_PLN) | 14 766 | −229 | −43 | 75,8 (v5 fund) | — |
| V (IKE) | 8 809 | +1 249 | 0 | nie wiem | — |
| AVGO (IKE + XTB_PLN) | 13 559 | +2 970 | 0 + 397 | nie wiem | −19% |
| TSM (IKE + XTB_PLN) | 29 228 | +1 733 | 0 + 498 | nie wiem | +41% |
| WDC (IKE) | 3 161 | +52 | 0 | nie wiem | +125% |
| ASM, ASML, SK Hynix (XTB_EUR) | 23 126 | −4 453 | −847 | nie wiem | ASML +49% |
| ASM (XTB_PLN) | 27 305 | −708 | −135 | nie wiem | — |
| LLY (XTB_PLN) | 22 041 | +12 459 | **+2 367** | nie wiem | — |
| UNH (XTB_PLN) | 7 468 | +2 396 | +455 | nie wiem | — |

## Wnioski
- **Silnik nie wskazuje słabych pozycji wśród tych, które ocenia:** LRCX, AMAT, NVDA są w górnym kwintylu; AMZN, MU, GOOGL w drugim. Żadna nie jest w dolnych dwóch [PRZETESTOWANE].
- **„Wzrosty już minęły” przeczy jedynemu czynnikowi, który przeszedł bramkę:** momentum (12-1, rezydualne) mówi, że zwycięzcy ostatnich 12 mies. częściej dalej wygrywają w 3–12 mies. [CYTOWANE: Jegadeesh i Titman 1993; bramka JKP v2]. MU (+275%) i WDC (+125%) to najsilniejsze momentum w portfelu.
- **Spoza AI/semi:** LLY, UNH, V (oraz AMZN, GOOGL częściowo). Silnik ich nie ocenia: nie wiem.
- **Koszt podatkowy decyduje:**
  - V na IKE: zamknięcie bez podatku (prowizja 0,29%, min. 4 USD) — najtańsze źródło środków na AI.
  - LLY na XTB: zamknięcie w 2026 = +12 459 PLN zysku = ok. 2 367 PLN Belki, co z nawiązką zjada efekt rotacji strat (ok. 1 667 PLN). Zamknięcie w styczniu 2027 przesuwa podatek o rok.
  - UNH na XTB: ok. 455 PLN Belki w 2026.
- **Kandydaci AI z górnego kwintyla v5 (spoza portfela):** KLAC (85,0), SMCI (80,6), PENG (83,7). NXPI i TXN są w Q5, ale to nie AI (analog, motoryzacja). Popularne nazwy AI wypadają słabiej: MRVL 64,4; ANET 59,6; ARM 52,6; CRDO 50,7; AMD 42,9; ALAB 36,1 [PRZETESTOWANE].

## H5 (weto jakościowe, subagent 18.12)
- **SMCI: WETO.** Q1 FY27 z „zamknięciem finansowym niezakończonym”, bez audytu [CYTOWANE: exhibit 99.1, 03.11.2026, EDGAR]; materialna słabość kontroli i negatywna opinia BDO [NIEZWERYFIKOWANE: agregatory]; śledztwa DOJ/SEC wokół eksportu [CYTOWANE: CFO Dive, Fortune].
- **KLAC: nie wiem → formalnie NIE przechodzi.** Brak negatywnych zdarzeń w znalezionych źródłach; treść 8-K z 06.11.2026 (poz. 5.07 głosowanie akcjonariuszy, 8.01) niezweryfikowana; insiderzy: sprzedaże 10b5-1, brak zakupów [NIEZWERYFIKOWANE]; rewizje EPS: nie wiem.
- PENG: brak weta (H5 z 18.12, wcześniejszy subagent).
- Kandydaci AI po H5: PENG (przechodzi), KLAC (do weryfikacji 8-K), SMCI (odrzucona).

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
- **Status H5 KLAC:** nadal „nie wiem”, bo nie ma treści 8-K z negatywnym zdarzeniem ani jego braku. Formalnie NIE przechodzi, dopóki ktoś nie przeczyta filingu.
- Wpływ na plan: wariant z KLAC zostaje z ceną 151,30 USD, ale bez zakupu do czasu zamknięcia weryfikacji H5.
