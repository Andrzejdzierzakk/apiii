# Aneks: pozostałe spółki semi/infra AI, które przeszły bramki (2026-12-14)

Źródło: `data/finalists_deep_dive.json` → `rozszerzenie_19`, `data/extended_quant.json`, `data/extended_extra.json`, `data/qual_ext_*.json`. Skrypty: `quant_osint_confirm.py`, `finalists_extra.py`, `finalists_decision.py`. Liczby [PRZETESTOWANE], H5 [CYTOWANE/NIEZWERYFIKOWANE wg subagentów], asymetria [ZAŁOŻENIE: reguła korekt jak w raporcie decyzyjnym].

Zbiór: suma spółek z `bramki_ok` w skanie 543 (38) i w skanie AI (25), po usunięciu spółek spoza półprzewodników i infrastruktury AI. Wynik: 6 finalistów (raport `2026-12-14-decyzja-finalisci.md`) + 13 spółek poniżej.

| Ticker | Cena | Od szczytu / 20 s | fwd P/E | Rew. EPS 90 d | Residual vs SMH | P/C sty / IV | H5 | Akcje r/r | D4 | Asym. | Uwaga |
|---|---|---|---|---|---|---|---|---|---|---|---|
| ASML | 1313.11 USD | -33.8% / -12.3% | 20.1 | +10.4% | +0.2% | 0.91 / 0.481 | flaga: Brak komunikatu o obniżce prognoz/utracie klienta [NIEZWERYFIKOWANE]; flaga za ryzyko regulacyjne: reguła BIS  | -2.0% | 61.1 | 6 | H5 flaga -1; katalizator w oknie 15–45 dni +1 |
| RMBS | 82.71 USD | -51.5% / -2.7% | 20.9 | +4.7% | +22.5% | 0.48 / 0.703 | czyste: Brak 8-K w oknie 12.11-14.12 (ostatnie 26.10 wyniki, 4.09 5.02) [CYTOWANE: EDGAR CIK917273]. Tło: trwające śle | -0.5% | 56.7 | 5 | residual > +5% (mniej miejsca na powrót) -1 |
| 6146.T | 43310.0 JPY | -50.9% / -8.6% | 32.6 | +5.4% | n/d | n/d / n/d | czyste: Brak komunikatów TDnet/obniżek w wyszukiwaniu [NIEZWERYFIKOWANE]; TDnet nie sprawdzony bezpośrednio. | n/d | 61.1 | 4 | katalizator w oknie 15–45 dni +1; niewykonalna: TSE: lot 100 akcji ≈ 26–27 tys. USD > slot; brak TSE w DM BOŚ [CYTOWANE: |
| CDNS | 300.29 USD | -27.9% / -9.9% | 31.1 | +3.3% | -2.6% | 0.96 / 0.48 | czyste: Brak 8-K w oknie 12.11-14.12 w EDGAR (ostatni 26.10 wyniki) [CYTOWANE: EDGAR CIK813672]; doniesienie o zwiększ | +0.8% | 50.0 | 4 | rozwodnienie > +0.5% r/r -1 |
| TXN | 275.85 USD | -16.2% / -11.7% | 22.5 | +14.8% | -2.9% | 0.81 / 0.485 | czyste: 8-K 9.11: emisja 2,0 mld USD obligacji (5,0-5,75%, 2028-2036) - finansowanie, nie flaga operacyjna; brak obniż | +0.6% | 43.3 | 4 | katalizator w oknie 15–45 dni +1; rozwodnienie > +0.5% r/r -1 |
| ANET | 189.56 USD | -12.5% / -8.3% | 31.9 | +17.0% | -2.5% | 0.95 / 0.616 | czyste: Brak 8-K w 12.11-14.12 (ostatni 3.11: wyniki Q3) [CYTOWANE: EDGAR CIK1596532]; reiteracja prognozy 2027 (~18,5 | +0.3% | 38.3 | 4 |  |
| ARM | 156.95 USD | -64.3% / -21.4% | 49.8 | +1.0% | +2.0% | 1.29 / 0.784 | flaga: Wyprzedaż -10,15% 7.12 (największy dzień od -14,1% w listopadzie), kurs -64% od czerwcowego szczytu $452,7; za | +0.7% | 48.1 | 3 | H5 flaga -1; rozwodnienie > +0.5% r/r -1 |
| ASM.AS | 616.4 EUR | -42.9% / -11.3% | 17.7 | +12.8% | n/d | n/d / n/d | czyste: Brak negatywnych komunikatów w oknie; tylko program buybacku €300 mln od 11.11 (11,5% wykonane do 4.12) [CYTOW | n/d | 51.9 | 2 | niewykonalna: zablokowana limitem 15% (obecnie 14,9% portfela) -3 |
| MPWR | 1361.21 USD | -19.2% / -5.9% | 28.0 | +34.1% | +8.4% | 0.73 / 0.684 | czyste: Jedyny 8-K w oknie (10.12): dywidenda kwartalna 2,00 USD, wypłata 15.01.2027; brak obniżki prognozy/zmian zarz | +1.8% | 40.0 | 2 | residual > +5% (mniej miejsca na powrót) -1; rozwodnienie > +0.5% r/r -1 |
| QCOM | 155.65 USD | -37.1% / -11.6% | 12.3 | -6.6% | +2.1% | 0.83 / 0.522 | flaga: 8-K 24.11 (5.02): Value Creation Awards PSU 50 mln USD dla CEO Amona i 15 mln dla CFO/COO Palkhiwali (nie zmia | -0.1% | 35.0 | 2 | H5 flaga -1 |
| NXPI | 252.0 USD | -23.4% / -5.3% | 13.4 | +1.4% | +5.8% | 0.23 / 0.518 | czyste: 8-K: 18-19.11 dywidenda 1,014 USD; 25.11 emisja 1 mld EUR obligacji (4,625% 2034, 4,875% 2037); 11.12 gwarancj | +0.1% | 33.3 | 2 | residual > +5% (mniej miejsca na powrót) -1 |
| 8035.T | 7692.0 JPY | -50.8% / -17.3% | 6.1 | +13.6% | n/d | n/d / n/d | n/d:  | n/d | 48.1 | 1 | H5 flaga -1; niewykonalna: brak TSE w DM BOŚ; XTB tylko TKY.DE (akcja vs CFD niezweryfikowana); lot 100 akcji > slot -3 |
| AVGO | 350.8 USD | -26.9% / -3.7% | 11.5 | +1.3% | +7.8% | 0.74 / 0.508 | flaga: 8-K 9.12 (pozycje 2.02/8.01/9.01) wyniki FQ4: przychód ok. 35,4 mld USD, AI +245% r/r, prognoza AI FY27 125 ml | +1.1% | 40.0 | 1 | residual > +5% (mniej miejsca na powrót) -1; H5 flaga -1; rozwodnienie > +0.5% r/r -1 |

## Wnioski
- Żadna z 13 spółek nie przebija TOP 3 (TSM 7, AMAT 6, CAMT 5) pod względem asymetrii [PRZETESTOWANE]. ASML (6) ma flagę H5: BIS i projekt MATCH Act. Bez flagi byłaby równa AMAT, ale w portfelu ma już 3,4% przez XTB EUR.
- Zablokowane: ASM.AS (limit 15%), 6146.T i 8035.T (lot 100 akcji w TSE, brak TSE w DM BOŚ).
- Flagi H5: ARM (SoftBank, -10% 7.12), AVGO (gwarancje leasingowe do ok. 50 mld USD), QCOM (Apple modem), ASML (MATCH Act). RMBS formalnie czyste, ale w tle śledztwo karne DOJ. ANET: Form 144 ok. 452 mln USD w 30 dni (Ullal, 10b5-1).
- MPWR, ANET, TXN, NXPI mają spadek od szczytu < 25%, więc nie ma tu dyslokacji (D4 kat. 5 = 0). To jakość, nie odbicie.
- Wykluczone zgodnie z zakazem (spoza semi/infra AI, choć przeszły bramki skanu 543): ADBE, FIX, P, APP, TPL, DECK, INTU, ODFL, LULU, STLD, EME, WSM, GOOG, GOOGL, MPC, ROL, NFLX, NKE, SLB, VLO, NVR, CTSH, TSLA oraz ze skanu AI: PLTR, MSFT, META.
