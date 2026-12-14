# Decyzja: 6 finalistów — 2026-12-14 (ostatnia sesja 11.12.2026)

Dane: `data/finalists_deep_dive.json` (skrypt `scripts/finalists_decision.py`), `data/finalists_quant.json`, `data/finalists_extra.json`, `data/qual_fin_*.json`. Kurs USD/PLN 4,16 (Yahoo), w configu 4,1319.

## 1. Tabela porównawcza 6 finalistów

| Ticker | Cena USD | Od szczytu / 20 s | fwd P/E | Rewizja EPS 2027, 90 d | Residual 20 d vs SMH | Opcje: P/C OI gru / sty; IV sty; skew sty | H5 | SEC diff / SBC | XTB / BOŚ | Asymetria (1–10) |
|---|---|---|---|---|---|---|---|---|---|---|
| **TSM** | 330,97 | -31,7% / -18,1% | 13,9 | +7,5% | **-8,0%** (β 0,88) | 1,14 / 0,61; 48,9%; -2,2 pp: spokój | **flaga łagodna**: reguła BIS z 19.11 i (wg Reuters) wstrzymanie części zamówień chińskich projektantów ≤16 nm; fundamenty nienaruszone (XI: NT$561,9 mld, +63,5% r/r) | cos 0,9988, +35,8% nowych zdań (20-F); akcje 0,0% r/r → brak flagi | XTB ✓ (posiadane), BOŚ ✓ (posiadane) | **7** |
| **AMAT** | 309,87 | -57,0% / -18,5% | 11,9 | +5,7% | -0,5% (β 1,14) | 1,07 / 1,12; 67,0%; -4,3 pp: umiarkowany strach | **czyste**: w oknie tylko 8-K z wynikami (rekord 10,41 mld USD) i ASR Besi; kara BIS 252,5 mln USD pochodzi z 02.2026 | cos 0,9976 (10-K 11.12.2026), +54,7% nowych zdań, ↑ „export” +2,7/10 tys. słów; akcje -0,7% r/r (buyback) | XTB ✓ (posiadane EUR), BOŚ ✓ | **6** |
| **CAMT** | 84,89 | -59,1% / -19,5% | 16,2 | +6,5% | +3,6% (β 0,96) | 1,07 / 0,68; 73,1%; +0,3 pp: spokój | **czyste**: brak 6-K po 4.11; spadek to obniżki rekomendacji (Goldman Sell 3.12, PT 105; Needham PT 120 10.12) i spadek sektora | cos 0,9993 (20-F/20-F), ↓ gęstość „export/restriction”; akcje +0,8% r/r → **flaga SBC** | XTB: strona CAMT.US istnieje, nie wiem, czy to akcja, czy CFD; BOŚ ✓ NASDAQ | **5** |
| **KLAC** | 142,10 (po splicie 10:1) | -52,8% / -9,5% | 19,3 | +5,8% | **+9,2%** (β 1,10) | 0,93 / 1,30; 68,4%; -8,6 pp: umiarkowany strach | **czyste**: brak 8-K po 6.11; Form 4 tylko A i S; Form 144 z 14.12 na 3,17 mln USD (prawdopodobnie CEO) | cos 0,797: artefakt porównania 10-Q z 10-Q, w którym ryzyka odesłano do 10-K; akcje -0,8% r/r | XTB: strony KLAC.US nie znaleziono; BOŚ ✓ NASDAQ | **5** |
| **CLS** | 202,33 | -57,2% / -20,3% | 9,1 | **+12,5%** | -1,2% (β 1,08) | 0,27 / 0,69; 83,3%; -10,2 pp: spokój | **czyste**: brak negatywnego 8-K; spadki 4.12 (-10,9%) i 7.12 (-8%) to sektor; FCF 2026 obcięty do 460 mln USD (27.10) | cos 0,9885; **akcje +9,6% r/r** (114,98 → 126,11 mln w Q3 2026) → **flaga rozwodnienia** | XTB: nie wiem, czy to akcja, czy CFD; BOŚ ✓ NYSE | **5** |
| **VRT** | 172,29 | -54,2% / -17,8% | 17,5 | +8,7% | +2,7% (β 1,13) | 1,57 / 0,89; 70,9%; -4,3 pp: umiarkowany strach | **czyste**: jedyny 8-K to podwyżka dywidendy z 13.11; obniżki rekomendacji Baird i JPM. Obniżka Wolfe była 9.12.2025, nie 2026 | cos 0,9998; akcje +0,7% r/r → **flaga SBC**; Form 144: dyrektor, 2,87 mln USD (1.12) | XTB: nie wiem, czy to akcja, czy CFD; BOŚ ✓ NYSE | **4** |

Tagi do tabeli:
- [PRZETESTOWANE] cena, spadki, fwd P/E, rewizje (Yahoo `eps_trend`), residual (OLS 120 s przed oknem), opcje (yfinance, wygaśnięcia 18.12.2026 i 15.01.2027), diff SEC (EDGAR, cosinus TF), akcje r/r (SEC XBRL `dei`), D4.
- [CYTOWANE: subagenci, źródła w `data/qual_fin_*.json`] H5 i Form 144 dla KLAC i VRT.
- [ZAŁOŻENIE] Skala asymetrii = D4/10 ± korekty: residual < -5% to +1, residual > +5% to -1, flaga H5 to -1, katalizator w oknie 15–45 dni to +1, rozwodnienie > 0,5% to -1, Form 144 CEO to -0,5.
- [NIEZWERYFIKOWANE] Dostępność w XTB: xtb.com i bossa.pl są zablokowane dla sesji (proxy).

Wyniki D4: CAMT 63,0 / TSM 59,3 / AMAT 56,7 / KLAC 56,7 / VRT 53,3 / CLS 48,3 [PRZETESTOWANE]. Żadna spółka nie ma ≥ 70, więc wszystkie są w strefie obserwacji wg D4. Kategoria 2 (wycena vs 5 lat) to 0 u wszystkich, bo brakuje percentyla P/E. Kategoria insiderów to 0 (zero zakupów z kodem P u KLAC, VRT, AMAT i CLS), a dla CAMT i TSM jest N/A.

Kontekst sektora [CYTOWANE: subagenci]:
- Huang zeznawał w Senacie 1.12 i 3.12, a nie 4.12.
- 4.12 SOX spadł o 6,4%.
- 10.12 SOX spadł o 4,7%: wątpliwości co do zwrotu z capex AI, ostrzeżenie Nvidii o opóźnieniach centrów danych (Nscale), Fed i CPI.
- 8035.T odpada: DM BOŚ nie ma dostępu do TSE, a XTB ma tylko TKY.DE (akcja czy CFD: nie wiem). Lot 100 akcji × 7 692 JPY to ok. 4 757 USD [PRZETESTOWANE], czyli więcej niż slot 3 500 USD.

## 2. Karty TOP 3

Ranking asymetrii: TSM 7 > AMAT 6 > CAMT 5. Przy remisie z KLAC i CLS (po 5) rozstrzyga D4: CAMT 63,0 [PRZETESTOWANE].
**#1 z portfela: TSM. #1 spoza portfela: CAMT.**

### TSM — #1 z obecnego portfela (asymetria 7)
- **Dlaczego rynek się myli:**
  - Residual -8,0% vs SMH [PRZETESTOWANE]: TSM spadła o 8 pp bardziej, niż wynika z bety 0,88.
  - Biznes przyspiesza. Przychody: X NT$586,9 mld (+59,7% r/r), XI NT$561,9 mld (+63,5% r/r) [CYTOWANE: pr.tsmc.com, 6-K]. Konsensus EPS 2027: +7,5% w 90 dni [PRZETESTOWANE].
  - Rynek wycenia ryzyko BIS w całym portfelu klientów, a ograniczenie dotyczy części zamówień chińskich projektantów.
  - Rynek opcji nie widzi paniki: P/C sty 0,61, IV/RV 0,62 [PRZETESTOWANE].
- **Katalizatory 15–45 dni:**
  - przychody grudnia ok. 10.01 [NIEZWERYFIKOWANE];
  - wyniki Q4 i guidance capex 2027 ok. 14–15.01 [NIEZWERYFIKOWANE: data nieogłoszona].
- **Scenariusze 60 d** [ZAŁOŻENIE: ±0,5–1,0 σ(60 d) = 29,1%, dryf +3% przy rewizjach > 5%]:

| Scenariusz | Prawd. | Zwrot USD | PLN przy USD/PLN +5% | PLN przy -5% | Netto XTB po Belce (środek) |
|---|---|---|---|---|---|
| dobry | 25–35% | +17,5% … +32,1% | +23,4% … +38,7% | +11,7% … +25,5% | +20,1% |
| neutralny | 35–45% | -7,3% … +7,3% | -2,6% … +12,6% | -11,9% … +1,9% | 0% |
| zły | 25–35% | -29,1% … -14,5% | -25,6% … -10,3% | -32,6% … -18,8% | -21,8% |

- **Kill-Switch:** dowolne z poniższych:
  - guidance Q1 2027 lub capex 2027 poniżej 2026;
  - TSMC potwierdza, że utrata chińskich zamówień to > 5% przychodu [ZAŁOŻENIE: próg];
  - przychody XII < NT$500 mld [ZAŁOŻENIE].
- **Wyjście:** zamknięcie ≥ EMA50 (382,13 USD [PRZETESTOWANE]) albo 60 dni (ok. 12.03.2027), co nastąpi pierwsze.
- **Limit:** po dołożeniu 7 000 PLN TSM to 14,55% portfela. Dalsze dokładanie blokuje limit 15% [PRZETESTOWANE].

### AMAT — #2, z portfela: rotacja linii EUR (asymetria 6)
- **Dlaczego rynek się myli:**
  - Rekordowy kwartał i guidance Q1 FY27 powyżej konsensusu [CYTOWANE: IR].
  - Konsensus FY27 rośnie: 18,75 → 19,29 USD [CYTOWANE], +5,7% wg Yahoo [PRZETESTOWANE].
  - Cele cenowe obcięto wyłącznie przez kompresję mnożnika. fwd P/E 11,9 przy -57% od szczytu.
  - Residual ≈ 0: to czysty spadek sektora, nie problem spółki.
  - Akcje -0,7% r/r: buyback działa [PRZETESTOWANE].
- **Katalizatory:**
  - TSMC capex 2027 (ok. 14–15.01) jako odczyt dla WFE;
  - wyniki AMAT ok. połowy lutego: poza oknem 45 dni, ale w horyzoncie 60 dni [ZAŁOŻENIE: data].
- **Scenariusze 60 d** [ZAŁOŻENIE: σ(60 d) = 38,7%]:

| Scenariusz | Prawd. | Zwrot USD | PLN przy USD/PLN +5% | PLN przy -5% | Netto XTB (środek) |
|---|---|---|---|---|---|
| dobry | 25–35% | +22,4% … +41,7% | +28,5% … +48,8% | +16,2% … +34,6% | +25,9% |
| neutralny | 35–45% | -9,7% … +9,7% | -5,2% … +15,2% | -14,2% … +4,2% | 0% |
| zły | 25–35% | -38,7% … -19,4% | -35,6% … -15,3% | -41,8% … -23,4% | -29,0% |

- **Kill-Switch:**
  - TSMC lub Samsung tną capex 2027;
  - nowa reguła BIS obejmująca serwis i części do Chin;
  - guidance Q2 FY27 poniżej Q1.
- **Wyjście:** EMA50 373,15 USD albo 60 dni.
- **Uwaga podatkowa:** zamknięcie linii EUR ze stratą i odkup tej samej spółki to ryzyko GAAR (art. 119a OP). W Polsce nie ma reguły wash-sale, a interpretacji brak [CYTOWANE: `data/tax_research.json`]. Alternatywa bez GAAR: zamiast AMAT ta sama kwota w KLAC (WFE, wyniki ok. 27.01).

### CAMT — #1 spoza portfela (asymetria 5)
- **Dlaczego rynek się myli:**
  - -59% od szczytu przy EPS 2027 +6,5% w 90 dni [PRZETESTOWANE].
  - Spadek wynika z obniżek rekomendacji (Goldman, Needham) i spadku sektora. Brak 6-K, obniżki prognozy czy utraty klienta [CYTOWANE: EDGAR].
  - Najwyższe D4 w grupie (63,0) dzięki marży około 50%, ROIC 24,7% i gotówce netto (ND/EBITDA -2,3) [PRZETESTOWANE].
- **Słabość:**
  - brak katalizatora spółkowego w oknie 45 dni: wyniki 17–18.02 [NIEZWERYFIKOWANE];
  - wycena niespójna: Yahoo 16,2× vs ~40× wg Stifel [NIEZWERYFIKOWANE].
- **Katalizatory:** wyniki TSMC i KLAC w styczniu jako sygnał sektora (popyt na inspekcję zaawansowanego pakowania).
- **Scenariusze 60 d** [ZAŁOŻENIE: σ(60 d) = 37,4%]:

| Scenariusz | Prawd. | Zwrot USD | PLN przy USD/PLN +5% | PLN przy -5% | Netto XTB (środek) |
|---|---|---|---|---|---|
| dobry | 25–35% | +21,7% … +40,4% | +27,8% … +47,4% | +15,6% … +33,4% | +25,2% |
| neutralny | 35–45% | -9,3% … +9,3% | -4,8% … +14,8% | -13,9% … +3,9% | 0% |
| zły | 25–35% | -37,4% … -18,7% | -34,3% … -14,6% | -40,5% … -22,8% | -28,0% |

- **Kill-Switch:**
  - 6-K z obniżką guidance Q4/Q1;
  - reguła BIS obejmująca narzędzia inspekcji metrologicznej;
  - utrata klienta HBM lub CoWoS.
- **Wyjście:** EMA50 110,99 USD albo 60 dni.

## 3. Plan egzekucji i podatku Belki (`scripts/finalists_decision.py` na `config/portfolio.yaml`)

### 3a. Koszyk strat (ASM PLN nietknięte: ryzyko FIFO partii +2 741 PLN)

| Kombinacja | Strata PLN | Belka zbita | Nadwyżka na 5 lat / brak do celu |
|---|---|---|---|
| **NVDA PLN (USD+EUR) + LRCX EUR + AMAT EUR + 30,2% MU (1,2018 akcji)** | **10 526** | **2 000** | 0 / 0 |
| NVDA + LRCX + AMAT + MU (całość) | 11 910 | 2 000 | +1 384 (do 50% rocznie przez 5 lat) |
| NVDA + LRCX + AMAT | 9 929 | 1 886 | brak 597 |
| NVDA + LRCX + MU | 9 621 | 1 828 | brak 905 |

Wszystkie liczby: [PRZETESTOWANE] przy kursach z configu.
- Składowe straty:
  - NVDA: -831,46 i -3 933,45 PLN;
  - LRCX: -646,69 EUR × 4,446;
  - AMAT: -514,76 EUR × 4,446;
  - MU: -479,40 USD × 4,1319.
- ⚠ Ostateczny wynik w PIT-8C liczy XTB po kursach średnich NBP z dnia roboczego przed zakupem i przed sprzedażą. Liczby w PLN dla linii EUR/USD mogą odbiegać o kilkaset PLN, dlatego bufor 30,2% MU można podnieść.
- Terminy [ZAŁOŻENIE: rozliczenie w 2026; moment podatkowy nierozstrzygnięty w `tax_research.json`, potwierdź z XTB]:
  - linie EUR (LRCX, AMAT, NVDA-EUR; rozliczenie T+2) najpóźniej 28.12 (pon.);
  - linie USD (NVDA-USD, MU; rozliczenie T+1) najpóźniej 29.12 (wt.).

Uwolnione środki: 25 239 PLN (NVDA) + 2 839,05 EUR (LRCX+AMAT) + 909,16 USD (MU) = **41 618 PLN** [PRZETESTOWANE].

### 3b. Alokacja

Parametry:
- limit 15% = 34 930 PLN;
- udział semi dziś 60,19%, a do progu 65% zostaje 11 197 PLN;
- slot = 3 500 USD = 14 462 PLN.

| | Wariant A: rotacja 1:1, 7 000 USD w rezerwie | Wariant B: rotacja + 1 slot teraz |
|---|---|---|
| TSM (z PLN; FX 0,5%) | 7 000 PLN → **14,55%** portfela | 7 000 PLN → 14,55% |
| AMAT (z EUR, bez FX) albo KLAC (wersja bez GAAR) | 2 839 EUR = 12 622 PLN → 5,42% | 12 622 PLN + ½ slotu (7 231) = 19 853 PLN → 8,53% |
| CAMT (z PLN 11 238 + USD 909) | 15 000 PLN → 6,44% | 15 000 PLN + ½ slotu = 22 231 PLN → 9,55% |
| Niezainwestowane z rotacji | 6 995 PLN (opcja: KLAC, katalizator 27.01, żeby wrócić do ~60%) | 6 995 PLN |
| 7 000 USD | rezerwa 100%; slot 1 tylko przy VIX > 25 i zamknięciu > 2% pod EMA50 | 3 500 USD teraz, 3 500 USD w rezerwie |
| Semi po transakcji | **57,19%** (po +10 000 PLN: 54,83%) | **63,40%** (po +10 000 PLN: 60,79%) |
| Limit 65% | ✓ | ✓. Test 2 slotów: 69,61% ✗, a po +10 000 PLN nadal 66,74% ✗ |

Wszystkie liczby: [PRZETESTOWANE].
- **Blokady limitem 15%:**
  - ASM: 14,93%, luz 170 PLN → zablokowana;
  - TSM: po +7 000 PLN luz ok. 1 057 PLN → praktycznie zablokowana;
  - NVDA: luz 9 692 PLN, ale linia idzie do realizacji straty.
- **D5 przy ρ = 0,8:** 3 nowe pozycje to 1,15 niezależnego zakładu [PRZETESTOWANE]. Dywersyfikacja między TSM, AMAT i CAMT jest pozorna.
- **Transza +10 000 PLN (za 2 tyg.):**
  - w B obniża udział semi do 60,79% i daje luz 17 697 PLN do progu 65% [PRZETESTOWANE];
  - drugi slot nadal łamie próg, więc wchodzi tylko przez rotację.

### 3c. Zasady wejścia
- Wyłącznie zlecenia z limitem. Nie w pierwszych 30 min sesji, czyli USA po 16:00 czasu PL, Xetra po 9:30.
- Cena limitu ≤ zamknięcie poprzedniej sesji [ZAŁOŻENIE].
- Kalendarz [ZAŁOŻENIE: kalendarze NYSE/Xetra]:
  - 24.12: NYSE do 19:00 czasu PL, Xetra zamknięta;
  - 25.12: wszystkie rynki zamknięte;
  - 31.12: Xetra zamknięta;
  - 1.01: zamknięte.
- Kolejność:
  1. realizacja strat (EUR do 28.12, USD do 29.12);
  2. odkupy/rotacja tego samego dnia po 16:00, żeby nie zostawić luki ekspozycji;
  3. wariant B: slot dopiero po zamknięciu wszystkich strat.

## 4. Red-Team (izolowany subagent opus, ≤150 słów)

**TSM:** residual 20d -8,0% przy becie 0,88 to spadek związany z samą spółką, nie z sektorem. Rynek wycenia regułę BIS ≤16 nm o nieznanym zasięgu [NIEZWERYFIKOWANE]. Dołożenie do 14,5% zwiększa koncentrację przy ρ≈0,8 [ZAŁOŻENIE]. *Sygnał:* przychody za grudzień (ok. 10.01) znowu -m/m albo guidance Q1 poniżej konsensusu [ZAŁOŻENIE].

**AMAT:** P/C OI 1,12 i IV 67% pokazują, że rynek opcji zabezpiecza się przed dalszym spadkiem [PRZETESTOWANE]. W ciągu 60 dni nie ma własnego katalizatora. Odkup po realizacji straty niesie ryzyko GAAR i zostawia ekspozycję bez zmian [ZAŁOŻENIE]. *Sygnał:* TSMC obniża capex 2027 w dniu wyników 14–15.01 [ZAŁOŻENIE].

**CAMT:** teza „tanio” opiera się na niespójnej danej: fwd P/E 16,2 według jednego źródła i ~40× według drugiego. Do tego Goldman Sell, ekspozycja na Chiny i brak Form 4. Residual +3,6% oznacza, że kurs nie spadł bardziej, niż tłumaczy rynek, więc mało jest do odrobienia. *Sygnał:* zamknięcie poniżej 80 USD przy rosnącej IV [ZAŁOŻENIE].

**Łącznie:** 3 pozycje ≈ 1,15 niezależnego zakładu, bo wszystkie zależą od jednego czynnika, czyli zwrotu z capex AI [PRZETESTOWANE: D5].

Opcja „nie robić nic” (zrealizować tylko koszyk strat, 41 618 PLN zostawić w gotówce, a 7 000 USD trzymać w rezerwie) zostaje w rankingu. Wtedy udział semi spada do 42,3% [PRZETESTOWANE: (140 168 − 41 618) / 232 869], a tarcza Belki 2 000 PLN pozostaje bez zmian.
