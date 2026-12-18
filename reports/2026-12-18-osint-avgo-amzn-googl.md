# OSINT po korekcie: AVGO, AMZN, GOOGL (18.12.2026)

Źródła: subagenci H5 (haiku, rejestr SEC `data.sec.gov` + wyszukiwanie), ceny Yahoo 17.12, 10-K AVGO z 16.12 (SEC companyfacts). Opis, NIE rekomendacja, bez nowej próby. Tagi z raportów subagentów zachowane.

## Zachowanie ceny w korekcie [PRZETESTOWANE]
| | Od szczytu 52 t | Od dołka 60 s | 60 sesji | SMH 60 sesji |
|---|---|---|---|---|
| AVGO | −18,9% | +33,5% | +9,6% | −22,1% |
| AMZN | −8,7% | +7,9% | +4,1% | −22,1% |
| GOOGL | −30,3% | +6,6% | −17,1% | −22,1% |

## AVGO — weto H5: brak
- Byk: Q4 FY26 przychody 35,4 mld USD (+97% r/r), AI 22,3 mld (+245%); guidance Q1 FY27 38,7 mld (+100%), AI 26,0 mld [CYTOWANE: 8-K Ex.99.1, 09.12.2026]. Forward P/E ok. 18× vs 24× średnia 5-letnia [NIEZWERYFIKOWANE: tikr]. Dług długoterminowy 57,2 mld (z 62,0) [CYTOWANE: 8-K].
- Niedźwiedź: zobowiązanie warunkowe ok. 43 mld USD (backstop SPV kupującej racki AI) [CYTOWANE: 8-K 2.03, 27.10.2026]; top 5 klientów ok. 50% przychodów [CYTOWANE: 10-K 16.12.2026]; regulatorzy Korea/Japonia/UE, eksport do Chin [CYTOWANE: 10-K].
- Rewizje: mieszane (cięcia KeyBanc 575→490, Jefferies 550→500, RBC 400→350; podwyżki JPM 580→600, BofA 460→500) [NIEZWERYFIKOWANE]; kierunek 30/90 dni: nie wiem.
- Insiderzy: 14.12 sprzedaż Samueli ok. 701 806 akcji po 349–366 USD w planie 10b5-1 (neutralna); CFO: kod F (podatek); zakupów P brak [CYTOWANE: Form 4].
- **Silnik był nieaktualny:** v5 używał FY2025. Z 10-K FY2026 (NI 45,5 mld, kapitał 112,5 mld, zysk operacyjny 54,7 mld, OCF 47,2 mld, capex 2,0 mld) AVGO: ni_be 0,404, ope_be 0,487, fcf_me 0,029 → percentyl **64,0 (cap1B) / 66,9 (fund)** zamiast 48,9 / 53,4 [PRZETESTOWANE]. Głównym obciążeniem zostaje rezydualne momentum (−0,467).

## AMZN — weto H5: brak
- Byk: AWS +39,3% r/r (ok. 184 mld USD run-rate), zysk operacyjny AWS 17,8 mld vs 11,4 mld; operating income Q3 28,1 mld (rekord, marża 13,9%); guidance Q4 sprzedaż 240–247 mld [CYTOWANE: constellationr, streetinsider, 29.10.2026]. Konsensus celu 327 USD vs cena ok. 252 (11.12) [CYTOWANE: tikr].
- Niedźwiedź: FCF ujemny, TTM −42,4 mld USD; 9M 2026 OCF 113,8 − capex 175,7 = −61,8 mld [CYTOWANE: axios, 10-Q]; dług nominalny 180,9 mld (z 68,8 mld) [CYTOWANE: 10-Q]; capex 2026 ok. 220 mld, 2027 „znacznie więcej”; FTC + 22 stany [CYTOWANE: 10-Q]; backlog AWS 496 vs 578 mld — źródła sprzeczne [NIEZWERYFIKOWANE].
- Rewizje: cel konsensusu 332 → 327 USD (26.10 → 15.12), lekko w dół; EPS 2028 w górę [CYTOWANE: tikr]. Insiderzy: tylko sprzedaże 10b5-1, zakupów brak w sprawdzonej próbie [NIEZWERYFIKOWANE].

## GOOGL — weto H5: brak (zastrzeżenia)
- Byk: Q3 przychody 127,6 mld (+25%), Cloud 30,7 mld (+103%, marża 36,2%), backlog Cloud 561 mld [CYTOWANE: 9to5google, neoteo, 28.10.2026]; TPU: umowa Anthropic z Google/Broadcom [CYTOWANE: anthropic.com].
- Niedźwiedź: capex 9M 131,95 mld vs 63,6 mld, FCF Q3 −9,1 mld [CYTOWANE: XBRL]; dług rośnie (28,7 mld w Q3); wyrok ad tech 02.09.2026 (remedia behawioralne, apelacja) [CYTOWANE: techcrunch]; kara UE DMA 890 mln EUR [CYTOWANE: Komisja Europejska]; odejście Jeffa Deana [CYTOWANE: investing.com]; zero skupów akcji w 9M [CYTOWANE: 10-Q].
- Rewizje analityków: nie wiem. Kody Form 4: nie zweryfikowane (www.sec.gov blokuje klienta) [NIEZWERYFIKOWANE].

## Wniosek
- AVGO: najlepiej poparta fundamentami i względną siłą; po aktualizacji danych silnik daje 64–67 percentyla, czyli średnio-wysoki profil; słaby jest tylko komponent momentum. Nie jest „słabą pozycją” w sensie silnika.
- AMZN: odporna cenowo (−8,7% od szczytu), AWS przyspiesza, ale FCF ujemny, dług ×2,6; „czarny koń” tylko pod warunkiem, że capex zacznie się zwracać.
- GOOGL: zachowuje się jak sektor (−30%), ma najmocniejsze liczby Cloud i najsłabszą względną siłę; ryzyka regulacyjne.
- Wpływ na plan ruchów: AVGO i AMZN nie powinny być traktowane jako źródło środków z IKE; wariant „zamiana AVGO/AMZN z IKE” (ok. 0 PLN netto) odpada. Rozwiązanie w obrębie sub-kont (zamknięcie LRCX, AMAT, ASM, MU) nie zależy od tej oceny.
- Ograniczenia: dane wtórne (agregatory) oznaczono; kierunek rewizji EPS 30/90 dni nie wiem dla wszystkich trzech spółek.
