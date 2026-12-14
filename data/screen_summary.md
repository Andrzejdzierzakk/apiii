# Screen 2026-12-14 (pełne dane: data/screen_latest.json)

**Reżim:** nie wiem (brak 2 źródeł VIX) -> traktuj jak B  |  VIX: {'FRED_VIXCLS': None, 'CBOE': None}  [NIEZWERYFIKOWANE: brak danych]
Sektor/S&P (20 sesji): SMH ?%, SOXX ?%, SPY ?%  (SPY = proxy S&P 500 [ZAŁOŻENIE])
USD/PLN 4.1319 (portfolio.yaml [ZAŁOŻENIE]); wywołania AV: 0; klucz AV: BRAK
Sprzeczności/błędy: vix_fred: ProxyError: HTTPSConnectionPool(host='fred.stlouisfed.org', port=443): Max retries exceeded ; vix_cboe: ProxyError: HTTPSConnectionPool(host='cdn.cboe.com', port=443): Max retries exceeded with ur

| Ticker | Cena | 20s % | H1 | H2 | H3 | H4 | H5 | H6 | H7 | D4 | Decyzja |
|---|---|---|---|---|---|---|---|---|---|---|---|
| NVDA | ? | ? | ? | ? | ? | ? | ? | ? | ? | ? | pomiń/nie wiem |
| AVGO | ? | ? | ? | ? | ? | ? | ? | ? | ? | ? | pomiń/nie wiem |
| AMD | ? | ? | ? | ? | ? | ? | ? | ? | ? | ? | pomiń/nie wiem |
| MRVL | ? | ? | ? | ? | ? | ? | ? | ? | ? | ? | pomiń/nie wiem |
| QCOM | ? | ? | ? | ? | ? | ? | ? | ? | ? | ? | pomiń/nie wiem |
| ARM | ? | ? | ? | ? | ? | ? | ? | ? | ? | ? | pomiń/nie wiem |
| TSM | ? | ? | ? | ? | ? | ? | ? | ? | ? | ? | pomiń/nie wiem |
| INTC | ? | ? | ? | ? | ? | ? | ? | ? | ? | ? | pomiń/nie wiem |
| ASML | ? | ? | ? | ? | ? | ? | ? | ? | ? | ? | pomiń/nie wiem |
| AMAT | ? | ? | ? | ? | ? | ? | ? | ? | ? | ? | pomiń/nie wiem |
| LRCX | ? | ? | ? | ? | ? | ? | ? | ? | ? | ? | pomiń/nie wiem |
| KLAC | ? | ? | ? | ? | ? | ? | ? | ? | ? | ? | pomiń/nie wiem |
| ASM | ? | ? | ? | ? | ? | ? | ? | ? | ? | ? | pomiń/nie wiem |
| MU | ? | ? | ? | ? | ? | ? | ? | ? | ? | ? | pomiń/nie wiem |
| 000660.KS | ? | ? | ? | ? | ? | ? | ? | ? | ? | ? | pomiń/nie wiem |
| TXN | ? | ? | ? | ? | ? | ? | ? | ? | ? | ? | pomiń/nie wiem |
| ADI | ? | ? | ? | ? | ? | ? | ? | ? | ? | ? | pomiń/nie wiem |
| ON | ? | ? | ? | ? | ? | ? | ? | ? | ? | ? | pomiń/nie wiem |
| NXPI | ? | ? | ? | ? | ? | ? | ? | ? | ? | ? | pomiń/nie wiem |
| MCHP | ? | ? | ? | ? | ? | ? | ? | ? | ? | ? | pomiń/nie wiem |

T=tak, N=nie, ?=nie wiem (=nie przechodzi). H5 wymaga subagentów lub overrides. Punkty D4 bez danych (wycena, rewizje, insiderzy) = 0 [ZAŁOŻENIE].

Ranking A (spoza portfela): brak danych
Ranking B (zapas do 15% >= slot): brak danych

**D5:** semi dziś 60.19% (próg 65.0%); 9 spółek semi = 1.22 zakładu przy rho=0.8 [ZAŁOŻENIE].
Zapas do progu: 11197 PLN nowych semi (17697 z +10 000 PLN).
- 1 slot: 14462 PLN -> semi 66.4% (POWYŻEJ PROGU)
- 2 sloty (7 000 USD): 28923 PLN -> semi 72.6% (POWYŻEJ PROGU)
- 2 sloty + 10 000 PLN: 38923 PLN -> semi 73.7% (POWYŻEJ PROGU)
Kontrola: portfel z pozycji+gotówki 232869 vs yaml 232869; semi 140168 vs 140168 PLN [PRZETESTOWANE].

Największe ekspozycje (limit 15% = 34930 PLN): ASM 14.9%, TSM 11.5%, NVDA 10.8%, LLY 9.8%, GOOGL 6.0%


**Koszyk strat XTB** (cel 10526 PLN straty => tarcza ~2000 PLN Belki) [ZAŁOŻENIE: cel z config]:
- XTB_PLN NVDA: strata 3933 PLN, wartość 21069 PLN (semi)
- XTB_PLN ASM: strata 3088 PLN, wartość 27667 PLN (semi)
- XTB_EUR LRCX: strata 2875 PLN, wartość 6016 PLN (semi)
- XTB_EUR AMAT: strata 2289 PLN, wartość 6606 PLN (semi)
Suma 12185 PLN; do przekierowania 61358 PLN (w tym semi 61358). Odkup tego samego waloru = odroczenie, nie oszczędność [ZAŁOŻENIE z części B]. Kryterium partii >=10% poniżej kosztu: [NIEZWERYFIKOWANE] (brak danych per partia).
Rotacja semi->semi nie zmienia udziału semi; sprzedaż GOOGL i zakup semi zwiększa udział.

**Opcja zerowa (nie robić nic):** zawsze w rankingu; koszt = niezrealizowana strata podatkowa do 31.12 i niewykorzystana tarcza ~2 000 PLN [ZAŁOŻENIE].
Wyjście: EMA50 lub 60 dni (co pierwsze), bez sztywnego stop-lossu (D7).
