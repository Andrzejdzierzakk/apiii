## 9. Warstwa Quant + OSINT: Macierz Konwikcji i Plan Ruchów

Finaliści z sekcji 7: AMAT (Matryca), LRCX i AMD (Makler), ASML (obserwacja). Dane: ostatnia zamknięta sesja 2026-12-11, opcje — stan bieżący 14.12. Skrypty: `scripts/quant_osint_confirm.py`, `scripts/sequence_plan.py`; wyniki: `data/quant_confirm.json`, `data/quant_confirm_summary.md`, `data/osint_*.json`.

### 9.1 Tabela Konwikcji

| Spółka | Residual 20d vs SMH | Opcje / Skew (styczeń) | Lazy Prices (SEC Diff) | OSINT Supply Chain / Zarząd | Werdykt |
|---|---|---|---|---|---|
| AMAT | -0.5% (β 1.34; systemowy (sektor)) | P/C OI 1.12, IV 0.672, skew 0.01, IV/RV 0.72 → umiarkowany strach | cos 0.9992; ↑ export +1.57, delay +0.31 | Form 144 30d: 0.0 mln USD; NEUTRALNY (supply) / POZYTYWNY (zarząd) | **POTWIERDZA** |
| ASML | +0.2% (β 0.9; systemowy (sektor)) | P/C OI 0.91, IV 0.475, skew 0.023, IV/RV 0.78 → umiarkowany strach | cos 0.9984; ↑ tariff +0.55 | Form 144 30d: 0.0 mln USD; NEUTRALNY (supply) / NEUTRALNY (zarząd) | **NEUTRALNE** |
| LRCX | -0.3% (β 1.46; systemowy (sektor)) | P/C OI 0.79, IV 0.684, skew 0.063, IV/RV 0.74 → umiarkowany strach | cos 0.9833; ↑ export +0.97, tariff +1.11, delay +0.33, inventory +0.73, restriction +1.45, license +1.44, investigation +0.78 | Form 144 30d: 0.0 mln USD; NEGATYWNY (supply) / NEUTRALNY (zarząd) | **FLAGA WETO** |
| AMD | -15.5% (β 1.39; gorzej niż sektor) | P/C OI 1.14, IV 0.708, skew 0.02, IV/RV 0.7 → umiarkowany strach | cos 0.9918; ↑ delay +0.78, inventory +0.32 | Form 144 30d: 45.6 mln USD; POZYTYWNY (supply) / NEUTRALNY (zarząd) | **FLAGA WETO** |

Tagi: residual, β, korelacje, SUE, opcje, Lazy Prices, Form 144 — [PRZETESTOWANE] (Python: Yahoo + SEC EDGAR). Kolumna OSINT — [CYTOWANE] ze snippetów WebSearch (bez otwierania stron), część [NIEZWERYFIKOWANE]. Progi werdyktu — [ZAŁOŻENIE].

- **AMAT — POTWIERDZA:** spadek czysto sektorowy, SUE rośnie, brak Form 144 w 90 dniach, rynek opcji bez paniki; OSINT: WFE 2027 > +30% wg CEO (2.12), Blue Whale +30% w 13F. SUE (sezonowy, SEC XBRL): 2.6 (rośnie); niespodzianki vs konsensus (Yahoo, 4 kw.): 7.9%, 6.5%, 3.1%, 2.6%.
- **ASML — NEUTRALNE:** spadek sektorowy, niespodzianki rosną, brak Form 144 (emitent zagraniczny — N/A); ryzyko MATCH Act/Chiny ok. 23% sprzedaży systemów; H6 nadal nie przechodzi. SUE (sezonowy, SEC XBRL): N/A (?); niespodzianki vs konsensus (Yahoo, 4 kw.): -2.7%, 8.0%, 9.1%, 9.9%.
- **LRCX — FLAGA WETO:** Chiny ok. 35% przychodu (OSINT), w 10-Q wyraźnie rośnie gęstość słów: restriction, license, tariff, export; niespodzianki EPS gasną (8,1% → 0,9%); najwyższy skew putów z finalistów; do tego H4 (Beneish) z raportu bazowego. SUE (sezonowy, SEC XBRL): 0.37 (rośnie); niespodzianki vs konsensus (Yahoo, 4 kw.): 8.7%, 7.9%, 8.1%, 0.9%.
- **AMD — FLAGA WETO:** residual −15,5% vs SMH = słabość własna, nie sektora; Form 144 w 30 dniach ≈ 45,6 mln USD (w tym Lisa Su 37,4 mln USD, 16.11 — plan 10b5-1 [NIEZWERYFIKOWANE]); Point72 −99% w 13F; do tego H2 z raportu bazowego. SUE (sezonowy, SEC XBRL): 1.69 (rośnie); niespodzianki vs konsensus (Yahoo, 4 kw.): 15.5%, 5.8%, 3.2%, 7.4%.

**Odczyt rynku opcji (wszyscy finaliści):** IV/RV20 ≈ 0,70–0,78 i skew put−call 0,01–0,06 → rynek wycenia umiarkowany strach, nie kapitulację [PRZETESTOWANE]. Po dnie paniki zwykle widać IV > RV i stromy skew; tu tego brak, więc „dno z kapitulacją” nie jest potwierdzone [ZAŁOŻENIE: interpretacja].

**Supply chain [CYTOWANE]:** TSMC listopad 2026 NT$561.91 mld (+63.5% r/r, -4.3% m/m), narastająco 45.3% r/r — popyt na wafle bez śladu załamania. Capex TSMC 2027 nieogłoszony; szacunki brokerów 83–90 mld USD [NIEZWERYFIKOWANE]. Hyperscalerzy: kierunek capex w górę u MSFT/META/AMZN/GOOGL, bez liczb na 2027. Eksport: reguła BIS z 19.11, MATCH Act nieuchwalony (wersje NDAA z 8.12 zawierają przepisy o kontroli eksportu, brak daty głosowania). Crowding: „long semis” w BofA FMS spadł z 82% (VII) do 39% (XI) — tłok maleje, ale wciąż najwyższy trade [CYTOWANE, wtórnie].

**Kalendarz [CYTOWANE]:** OpEx/triple witching 18.12.2026; rekonstytucja Nasdaq-100 od 21.12 (finaliści niewymienieni); tax-loss selling do 29–30.12; TSMC wyniki IV kw. ok. 14.01.2027 [NIEZWERYFIKOWANE]; LRCX/ASML ok. 27–28.01 [NIEZWERYFIKOWANE].

### 9.2 Zintegrowana sekwencja ruchów (XII 2026 – I 2027) [PRZETESTOWANE: `scripts/sequence_plan.py`]

| Krok | Okno | Działanie | Semi po kroku | AMAT | Max 1 spółka |
|---|---|---|---|---|---|
| S0 stan | dziś | stan wyjściowy | 60.2% | 2.9% | ASM 14.9 |
| S1 CTLH | 21–23.12 (po OpEx 18.12 i rekonstytucji NDX 21.12); twardy termin UE 29.12, USA 30.12 | zamknięcie koszyka: strata 10526 PLN, tarcza ≈2000 PLN, wpływy 45156 PLN | 40.8% | 2.9% | ASM 11.9 |
| S2 slot 1 | 22–23.12 lub 28–30.12, zlecenia z limitem, nie w pierwszych 30 min | AMAT: 14464 PLN ≈ 3500 USD z XTB_USD (bez FX) | 47.0% | 9.1% | ASM 11.9 |
| S3 slot 2 (warunkowy) | po wynikach TSMC (ok. 14–21.01.2027) | wariant A: ASML 14464 PLN, jeśli spadek ≥15%/20 sesji przy czystym H5 albo VIX>25 w 2 źródłach; wariant B: AMAT tylko do limitu 15% = 13812 PLN ≈ 3342 USD; wariant C: poza semi | 53.2% | 15.0% | —  |
| S4 +10 000 PLN | ≈28.12–04.01 wpływ; użycie po TSMC i przed wynikami ASML/LRCX (ok. 27–28.01) | zapas do progu 65% po wariancie A: 33925 PLN; wpływy z CTLH 45156 PLN pozostają poza semi do wyzwalaczy [ZAŁOŻENIE] | 51.0% | —% | —  |

Koszyk CTLH po werdyktach (LRCX z FLAGĄ WETO trafia do koszyka — zamknięcie bez odkupu = trwała korzyść; AMAT i ASML wyłączone, bo są celami): XTB_EUR LRCX 2896 PLN (100% linii); XTB_EUR ASM 1799 PLN (100% linii); XTB_PLN NVDA 831 PLN (100% linii); XTB_PLN NVDA 3933 PLN (100% linii); XTB_USD MU 1067 PLN (53% linii). Suma **10526 PLN → tarcza ≈ 2000 PLN** [PRZETESTOWANE]. Zyskowna partia ASM (+2 741,19 PLN) nietknięta: linia ASM XTB_PLN poza koszykiem (FIFO). MU zamykane w ~54% linii.

Zasady sekwencji: (1) nic przed OpEx 18.12 (pinning, ruchy wokół wygasania); (2) najpierw zamknięcia CTLH, potem wejścia — żaden krok nie zwiększa semi powyżej 65% ani jednej spółki powyżej 15%; (3) wpływy z CTLH (≈45 tys. PLN) zostają poza semi do wyzwalaczy — to obniża udział semi z 60,2% do ~41–53% [PRZETESTOWANE]; (4) slot 2 i transza +10 000 PLN dopiero po wynikach TSMC; (5) zlecenia z limitem, nie w pierwszych 30 min, bez uśredniania w dół [ZAŁOŻENIE].

### 9.3 Co warstwa Quant + OSINT zmieniła

- **Podnosi pewność:** **AMAT** — spadek w 100% wyjaśniony betą sektora (residual −0,5%), SUE 2,6 i rosnący, zero Form 144 w 90 dniach, pozytywny sygnał popytowy (WFE 2027). Pozostaje jedynym finalistą bez flagi. Słabość: niespodzianki vs konsensus maleją (7,9% → 2,6%) [PRZETESTOWANE].
- **Ukryta pułapka:** **AMD** — spadek o 15,5 pp głębszy niż wynika z bety (problem spółki, nie sektora) + skumulowane Form 144 zarządu. **LRCX** — narastający język ryzyka eksportowego w 10-Q i 35% przychodu z Chin przy MATCH Act w NDAA; „najgłębsza dyslokacja” Maklera jest częściowo wyceną realnego ryzyka regulacyjnego.
- Wybór Maklera z sekcji 7 (LRCX/AMD) **nie przechodzi** warstwy potwierdzenia; Wybór Matrycy (AMAT) przechodzi.

**Zastosowane obejścia (sekcja 9):** opcje i niespodzianki EPS z Yahoo (yfinance); `get_earnings_dates` zablokowane (finance.yahoo.com) → SUE sezonowy z SEC XBRL companyfacts (ramki CYxxxxQn; brak dla ASML — emitent zagraniczny); Lazy Prices z EDGAR (nagłówek User-Agent), TF-cosinus i różnica zdań w czystym Pythonie, bez scikit-learn; ASML porównany 20-F vs 20-F (80% nowych zdań = przebudowa dokumentu, sygnał słaby); Form 144 z XML EDGAR; OSINT przez WebSearch (WebFetch niedostępny) — snippety, nie pełne teksty.
