# Screen 2026-12-14 (pełne dane: data/screen_latest.json)

**Reżim:** B  |  VIX: {'FRED_VIXCLS': 23.25, 'Yahoo_^VIX': 23.25}  [PRZETESTOWANE]
Sektor/S&P (20 sesji): SMH -14.9%, SOXX -13.7%, SPY -6.9%  (SPY = proxy S&P 500 [ZAŁOŻENIE])
USD/PLN 4.1325 (NBP tabela A [PRZETESTOWANE: api.nbp.pl]); wywołania AV: 0; klucz AV: BRAK

| Ticker | Cena | 20s % | H1 | H2 | H3 | H4 | H5 | H6 | H7 | D4 | Decyzja |
|---|---|---|---|---|---|---|---|---|---|---|---|
| ASM | 663.37 | -11.3 | T | T | T | T | T | N | T | 73.3 | watchlista |
| ASML | 1313.11 | -12.3 | T | T | T | T | T | N | T | 66.7 | watchlista |
| NVDA | 127.53 | -23.3 | T | T | T | N | N | T | T | 59.6 | pomiń |
| AMD | 420.28 | -28.2 | T | N | T | T | T | T | T | 55.8 | pomiń |
| TXN | 275.85 | -11.7 | T | T | T | T | ? | N | T | 46.7 | watchlista |
| ADI | 338.61 | -17.3 | T | N | T | T | ? | T | T | 45.7 | pomiń |
| AVGO | 350.80 | -3.7 | T | T | T | T | T | N | T | 45.5 | watchlista |
| NXPI | 252.00 | -5.7 | T | T | T | T | ? | N | T | 45.4 | watchlista |
| KLAC | 142.10 | -9.7 | T | T | T | T | ? | N | ? | 42.9 | pomiń/nie wiem |
| TSM | 330.97 | -18.4 | T | T | T | T | ? | T | T | 42.7 | kandydat ilościowy, czeka na H5 (silnik dy |
| LRCX | 182.15 | -22.1 | T | T | T | N | T | T | T | 41.9 | pomiń |
| QCOM | 155.65 | -12.1 | T | T | T | T | T | N | T | 41.7 | watchlista |
| MRVL | 148.86 | -9.5 | T | N | T | N | ? | N | T | 33.9 | pomiń |
| AMAT | 309.87 | -18.7 | T | T | T | T | T | T | T | 32.3 | pomiń |
| 000660.KS | 878.64 | -4.2 | N | N | T | T | ? | N | T | 31.9 | pomiń |
| MU | 756.75 | -5.2 | N | T | T | N | ? | N | T | 31.4 | pomiń |
| ON | 63.77 | -13.5 | N | T | T | T | ? | N | T | 27.2 | pomiń |
| ARM | 156.95 | -21.4 | T | T | T | T | ? | T | T | 26.3 | kandydat ilościowy, czeka na H5 (silnik dy |
| INTC | 54.65 | -10.7 | N | N | T | N | ? | N | T | 18.8 | pomiń |
| MCHP | 59.50 | -4.2 | T | N | N | T | ? | N | T | 15.4 | pomiń |

T=tak, N=nie, ?=nie wiem (=nie przechodzi). H5 wymaga subagentów lub overrides. Punkty D4 bez danych (wycena, rewizje, insiderzy) = 0 [ZAŁOŻENIE].

Ranking A (spoza portfela): AMD, TXN, ADI, NXPI, QCOM
Ranking B (zapas do 15% >= slot): ASML, AMD, TXN, ADI, AVGO

**D5:** semi dziś 60.19% (próg 65.0%); 9 spółek semi = 1.22 zakładu przy rho=0.8 [ZAŁOŻENIE].
Zapas do progu: 11197 PLN nowych semi (17697 z +10 000 PLN).
- 1 slot: 14464 PLN -> semi 66.4% (POWYŻEJ PROGU)
- 2 sloty (7 000 USD): 28928 PLN -> semi 72.6% (POWYŻEJ PROGU)
- 2 sloty + 10 000 PLN: 38928 PLN -> semi 73.7% (POWYŻEJ PROGU)
Kontrola: portfel z pozycji+gotówki 233145 vs yaml 232869; semi 140435 vs 140168 PLN [PRZETESTOWANE].

Największe ekspozycje (limit 15% = 34930 PLN): ASM 14.9%, TSM 11.5%, NVDA 10.8%, LLY 9.8%, GOOGL 6.0%

Slot (XTB_USD): ułamki=tak; przykład NVDA: 27.4445 akcji, koszt 3500.0 USD, prowizja/FX 0.0 USD, wolne 0.0 USD [PRZETESTOWANE]
Belka 19% (netto PLN dla slotu, bez tarczy): +15%: 1757, +8%: 937, -10%: -1446, -20%: -2893

**Koszyk strat XTB** (cel 10526 PLN straty => tarcza ~2000 PLN Belki) [ZAŁOŻENIE: cel z config]:
- XTB_PLN NVDA: strata 3933 PLN, wartość 21069 PLN (semi)
- XTB_PLN ASM: strata 3088 PLN, wartość 27667 PLN (semi)
- XTB_EUR LRCX: strata 2896 PLN, wartość 6061 PLN (semi)
- XTB_EUR AMAT: strata 2306 PLN, wartość 6655 PLN (semi)
Suma 12223 PLN; do przekierowania 61452 PLN (w tym semi 61452). Odkup tego samego waloru = odroczenie, nie oszczędność [ZAŁOŻENIE z części B]. Kryterium partii >=10% poniżej kosztu: [NIEZWERYFIKOWANE] (brak danych per partia).
Rotacja semi->semi nie zmienia udziału semi; sprzedaż GOOGL i zakup semi zwiększa udział.

**Opcja zerowa (nie robić nic):** zawsze w rankingu; koszt = niezrealizowana strata podatkowa do 31.12 i niewykorzystana tarcza ~2 000 PLN [ZAŁOŻENIE].
Wyjście: EMA50 lub 60 dni (co pierwsze), bez sztywnego stop-lossu (D7).
