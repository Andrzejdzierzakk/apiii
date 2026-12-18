# OSINT i końcowa ocena portfela (18.12.2026)

Dane: ceny 17.12.2026 (`data/views/valuations_update.json`), metryki `scripts/portfolio_final.py` → `data/views/portfolio_final.json` [PRZETESTOWANE]; H5/OSINT: 12 subagentów haiku (`h5-analyst`) [CYTOWANE: źródła w raportach agentów; wiele z nich to snippety wyszukiwarki = NIEZWERYFIKOWANE]. Brak słów kup/sprzedaj: opisuję ocenę i warianty.

## 1. Metryki portfela [PRZETESTOWANE, ceny 17.12, stałe wagi, 60 mies. 2021-12…2026-11]
| Miara | Wartość |
|---|---|
| Wartość / pozycje | 213 520 PLN / 15 spółek |
| Semi (10 spółek) | 71,1% |
| Semi + AMZN + GOOGL | 82,1% |
| Top 3 (ASM, TSM, NVDA) | 42,6% |
| HHI / efektywna liczba pozycji | 0,095 / 10,6 |
| Waluty | USD 67,8% / EUR 32,2% |
| Konta | XTB_PLN 61,3%, XTB_EUR 17,3%, IKE 14,8%, XTB_USD 6,7% |
| Beta SMH / SPY, korelacja z SMH | 0,46 / 0,97 / 0,71 |
| Zmienność roczna (SMH) | 23,3% (36,1%) |
| Max DD, stałe wagi (60 mies.) | −29,5% (jedna próbka, nie budżet ryzyka) |
| SMH ±10/20/30% w 6 mies. | portfel ±4,6 / ±9,2 / ±13,8% [ZAŁOŻENIE: liniowo, beta 0,46] |
| Niezrealizowany zysk / Belka przy zamknięciu zyskownych linii XTB | 8 860 PLN / ≈3 717 PLN |

Ważony percentyl v5 (rozszerzony fund; AVGO po FY2026 = 66,9): **76,9** [PRZETESTOWANE]. v5 NIE jest potwierdzonym czynnikiem (bramka JKP) — to wskaźnik jakości, nie prognoza. Udział pozycji z v5 ≥85: 19,6%; z v5 <70: 17,2%.

## 2. Pozycje: v5 + momentum + H5/OSINT
Weto H5: `true` = weto, `nie wiem` = bramka nie przechodzi (reguła projektu: brak danej = NIE).

| Spółka | Waga | v5 fund | H5 | Co ustalił OSINT |
|---|---|---|---|---|
| ASM Intl | 16,1% | 70,4 | nie wiem | Q3 +45% r/r, guidance Q4 1,23 mld EUR, 2027 >5,7 mld EUR [CYTOWANE]; przestał raportować zamówienia kwartalne; CFO zmiana po EGM 03.2027; rewizje nie wiem |
| TSM | 13,7% | 77,1 | false | Q3 $46,7 mld (+41%), guidance Q4 52,3–54,3 mld [CYTOWANE: 6-K 15.10]; cła 232/301 bez terminu; capex 60–64 mld; wyniki Q4 ok. połowy stycznia |
| NVDA | 12,9% | 73,9 | **TAK (weto)** | Śledztwo rady (od 08.11), wycofanie polegania na ICFR, NT 10-Q, rezygnacja i powrót CEO 22.11, pozew zbiorowy, eksport do Chin [CYTOWANE: NT 10-Q 04.12, 10-Q 09.12]; cięcia celów BofA/Citi [NIEZWERYFIKOWANE]; brak restatementu wg spółki; insiderzy: 0 zakupów |
| LLY | 10,3% | 82,1 | false | Przychody Q3 +39%, guidance 2026 91–92 mld; Foundayo (T2D) zatwierdzony 11.12; forward P/E ok. 39–40x [NIEZWERYFIKOWANE] |
| GOOGL | 6,9% | 61,6 | false | Cloud +103%, backlog 561 mld; FCF ujemny (capex), wyrok ad tech |
| MU | 6,7% | 76,9 | false | Q1 FY27 przychody ok. 63,6 mld, guidance Q2 68 mld [NIEZWERYFIKOWANE: snippety]; capex w górę; spory Netlist/YMTC; reakcja po wynikach sprzeczna |
| AVGO | 6,3% | 66,9 (po FY26) | false | AI +245%, backstop 43 mld; koncentracja klientów |
| V | 4,1% | 89,8 | nie wiem | Status DOJ/CCCA nieznany; przychody FQ4 +13%; cele w górę |
| AMZN | 4,0% | 56,3 | false | AWS +39%, FCF TTM −42 mld, capex ~220 mld |
| ASML | 3,8% | 95,3 | nie wiem | Q3 11,7 mld EUR, guidance Q4 14,2–15,2 mld; Chiny ok. 20% (granica progu H5); MATCH Act nierozstrzygnięty; rewizje nie wiem |
| SK Hynix | 3,8% | 98,3 | nie wiem | Q3 przychody 104,6 bln KRW (rekord); zysk netto −58% q/q [NIEZWERYFIKOWANE]; obcy sprzedają 11. sesję z rzędu; kurs 18.12 ok. 1,225 mln KRW [NIEZWERYFIKOWANE] |
| UNH | 3,5% | 78,0 | false | DOJ oddalony 14.12; prognoza 2027 EPS >23,50; przychody poniżej konsensusu |
| AMAT | 3,3% | 94,4 | false | FY26 34,45 mld [NIEZWERYFIKOWANE]; Chiny 27%; ≥10 cięć celów po wynikach (wycena); sprawa eksportowa zamknięta (253 mln USD) |
| LRCX | 3,1% | 91,1 | false | Guidance 8,6 mld; Chiny 35% przychodów; 0 zakupów, sprzedaże 10b5-1 |
| WDC | 1,5% | 93,5 | false | Q1 FY27 +55%, guidance 5,1 mld; cele cięte [NIEZWERYFIKOWANE] |

Rewizje EPS 30/90 dni: ustalone wiarygodnie dla żadnej spółki oprócz kierunku prognoz własnych LLY/UNH → **nie wiem** [NIEZWERYFIKOWANE]. Forward P/E z agregatorów rozbieżne (np. LRCX 11,7–19x, AMAT 9–17x) — nie użyto do rankingu.

## 3. Ocena
**Mocne strony** [PRZETESTOWANE/CYTOWANE]
- Jakość fundamentalna (v5) powyżej mediany uniwersum: ważony percentyl 76,9; 5 spółek ≥91 (SK Hynix, ASML, AMAT, WDC, LRCX) + V.
- Zmienność 23,3% vs SMH 36,1%; beta SMH 0,46 — portfel jest łagodniejszy niż koszyk semi, bo ma LLY, UNH, V.
- Brak zakupów insiderów, ale też brak paniki: sprzedaże to plany 10b5-1 [CYTOWANE].

**Słabe punkty**
1. **NVDA (12,9%) ma weto H5**: śledztwo + wycofanie ICFR + pozew. To największy pojedynczy problem jakościowy w portfelu; wynik v5 (73,9) go nie uwzględnia. Wiarygodność części szczegółów (cena 123,62 USD z 14.12, cięcia celów) = snippety [NIEZWERYFIKOWANE]; w configu cena 17.12 = 137,77 USD [PRZETESTOWANE].
2. **ASM (16,1%)**: największa waga, v5 tylko 70,4, H5 nie wiem, ryzyko FIFO (partie mieszane). Duża waga przy średniej jakości.
3. **Koncentracja na jednym czynniku**: semi 71,1% (82,1% z hyperscalerami); korelacja z SMH 0,71. W scenariuszu SMH −30% portfel ≈ −13,8% [ZAŁOŻENIE: liniowo]; realny DD 2021–26 −29,5%.
4. **H5 „nie wiem" dla 27,8% wartości** (ASM, ASML, SK Hynix, V): luka informacyjna, nie sygnał negatywny.
5. **Ryzyko regulacyjne Chiny/MATCH Act**: LRCX 35%, AMAT 27%, ASML ok. 20% sprzedaży z Chin [CYTOWANE]; status ustawy po połowie 2026 nie wiem.
6. **Anomalia danych SK Hynix**: linia w configu 15,26 szt. / 1 810,99 EUR (≈118,7 EUR/akcję) vs notowanie KRX ≈ 1,225 mln KRW (rzędu 750–850 EUR/akcję) → różnica ok. 7× [PRZETESTOWANE co do configu; kurs NIEZWERYFIKOWANE]. Jeśli wartość rzeczywista jest wyższa, SK Hynix ≈ 20% portfela, a strata 840,55 PLN tej linii jest nieaktualna. **Do sprawdzenia w XTB przed jakąkolwiek decyzją.**
7. **Podatek**: rotacja = odroczenie (strata + zamiennik), nie trwała oszczędność; pełny cel 10 526 PLN wymaga flag GAAR (MU, NVDA).

**Pozycje słabsze wg silnika, ale bez weta**: AVGO, AMZN, GOOGL — OSINT nie wykazał weta; tezy (AI, chmura) są żywe, a nisko-percentylowe v5 wynika głównie z FCF/capex. Nie są dowodem do wyjścia.

## 4. Warianty (ranking; „nie robić nic" zawsze w liście)
| # | Wariant | Skutek | Ryzyko |
|---|---|---|---|
| 1 | Nie robić nic | Zachowanie obecnego profilu (beta SMH 0,46, 71% semi); Belka bez zmian | Weto NVDA i waga ASM zostają; brak odroczenia podatku |
| 2 | Ruchy w obrębie sub-kont (odroczenie Belki, bez zmiany ekspozycji; wariant C z optymalizacji) | Δ ≈ +59…+238 PLN — w granicach szumu [PRZETESTOWANE] | Koszty FX 0,5%/noga, GAAR |
| 3 | Zmniejszenie linii z wetem/„nie wiem" (NVDA, ASM) na rzecz pozycji o v5 ≥90 bez weta | Poprawa jakości ważonej; podatek i FIFO | Realizacja zysków; skład semi bez zmian |
| 4 | Pełny cel podatkowy 10 526 PLN | Odroczenie ≈ 2 000 PLN Belki | Flagi GAAR (MU, NVDA×2), FIFO TSM/ASM |

Silnik nie potwierdza czynnika wyboru spółek (0 czynników po Holmie) — różnice v5 to wskazówka, nie dowód. Kolejna kontrola: rozliczenie forward-logu 11.03.2027.

## 5. Otwarte
- Weryfikacja linii SK Hynix w XTB (liczba akcji/wartość).
- Treść 10-Q NVDA (czynniki ryzyka) i wynik śledztwa — termin nie wiem.
- Status DOJ/CCCA dla V; rewizje EPS 30/90 dni (brak wiarygodnego feedu).
- Kalendarz rozrachunku XTB na koniec 2026 [NIEZWERYFIKOWANE].
