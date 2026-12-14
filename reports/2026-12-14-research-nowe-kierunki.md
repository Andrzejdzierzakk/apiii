# Research: czy jest jakikolwiek nowy kierunek z realną szansą na przewagę?

**Data:** 2026-12-14. Zlecenie: subagent researcher (WebSearch, ~10 zapytań), przegląd literatury — nie backtest.

## Wniosek z góry

Żaden z 6 sprawdzonych kierunków nie ma udokumentowanego IC dla przekroju spółek
półprzewodnikowych, który nasza próba (~70–270 spółek, max 10 lat) mogłaby
statystycznie potwierdzić. Akademicki dowód mają tylko kierunki **ogólnorynkowe**
(linki patentowe, customer momentum, shrinkage bayesowski) — po zawężeniu do
jednego, wąskiego, silnie skorelowanego sektora wracają do tego samego problemu
mocy testu, który już udokumentowaliśmy (`data/power_analysis.txt`).

## 1. Dane z łańcucha dostaw półprzewodników

| Kierunek | Wykonalność | Dowód | Ocena |
|---|---|---|---|
| Ceny spot DRAM/NAND (TrendForce) | historia płatna, brak PIT za darmo | tylko praktycy; opóźnienie spot→Micron ok. 2 lata, niestabilne [CYTOWANE: Seeking Alpha]; szczyty kursu = szczyt ASP tylko w ~50% z 20 lat [CYTOWANE: iTiger] | spekulacja, dotyczy tylko pamięci |
| Book-to-bill SEMI/WSTS | oficjalne płatne; darmowe namiastki: SEAJ Japonia, Census M3 (bez PIT), eksport chipów Korea (PIT, darmowy) [CYTOWANE: Korea Times] | brak pracy o predykcji zwrotów, tylko reakcja współczesna | spekulacja; blisko już odrzuconego FRED IPG3344S — to powtórka |
| Wykorzystanie mocy foundry / lead time | płatne, brak historii | brak prac akademickich | niewykonalne |
| Miesięczne przychody tajwańskie (TSMC, dostawcy, MOPS) | darmowe, PIT (ujawnienie do 10. dnia miesiąca) | replikowane dla Tajwanu: dryf po niespodziance do ogłoszenia kwartalnego, potem znika [CYTOWANE: Chen & Yu 2022, RQFA]; brak testu przeniesienia na spółki US | najlepszy kandydat z grupy, ale to wariant już odrzuconego wzrostu przychodu r/r — szybszy pomiar, nie nowy czynnik |

## 2. Capex hyperscalerów (MSFT/GOOGL/AMZN/META) → zwroty półprzewodników

- Wykonalność: darmowe (10-Q, transkrypty, SEC EDGAR), ale tylko ~40 obserwacji
  kwartalnych w 10 lat, rewizji jeszcze mniej.
- Dowód: tylko praktycy/media. Liczby bez metodologii krążące w sieci (opóźnienia
  Nvidia 1–2 kw., HBM 2–4 kw., infrastruktura 6–18 mies.; korelacja SOX~0,86 z
  wyprzedzeniem ~3 kw.) [CYTOWANE, NIEZWERYFIKOWANE źródło].
- Udokumentowany mechanizm pokrewny: **customer momentum** (Cohen & Frazzini 2008,
  JF) — zwroty klientów przewidują zwroty dostawców, ~1,55%/mies. w skrajnym
  kwintylu [CYTOWANE]. Po publikacji (2008) efekt słabnie i jest nieistotny
  [CYTOWANE: arXiv 2301.11394]. Co-coverage analityków (Ali & Hirshleifer) tłumaczy
  część efektu.
- Ocena: rewizje capex są publiczne i szeroko śledzone — niska szansa na
  niewycenioną informację [ZAŁOŻENIE].

## 3. Shrinkage / empirical Bayes (łączenie lokalnego sygnału z globalnym priorem)

- Wykonalność: darmowe — czynniki JKP dla 93 krajów publiczne (jkpfactors.com).
- Dowód: replikowany akademicko. Jensen, Kelly & Pedersen (JF 2023): hierarchiczny
  empirical Bayes, 153 czynniki w 13 klastrach, większość replikuje się globalnie
  [CYTOWANE]. Chen & Zimmermann: korekta za publication bias tylko ~10–15%.
- Mechanika: waga własnej próby w = τ²/(τ²+SE²). Przy 10 latach i ~100
  skorelowanych spółkach SE jest duże → w≈0 → posterior to w praktyce czysty
  globalny prior.
- **Uczciwa interpretacja: ta metoda NIE ratuje lokalnego sygnału.** Mówi tylko,
  żeby przyjąć globalne premie (quality, value, momentum) jako słaby tilt — ich
  oczekiwany efekt to ułamek procenta rocznie, który przy 1 slocie ginie w szumie
  [ZAŁOŻENIE].

## 4. Dane patentowe (USPTO/PatentsView)

- Wykonalność: darmowe, PIT wg daty przyznania (zgłoszenia publikowane po 18 mies.
  — ryzyko look-ahead), mapowanie cesjonariusz→ticker pracochłonne.
- Dowód: replikowany akademicko, ale cross-sekcyjnie na CAŁYM rynku. Lee, Sun,
  Wang & Zhang (JFE 2019, "Technological Links and Predictable Returns"): zwroty
  firm podobnych technologicznie przewidują zwrot danej firmy, alfa long-short
  117bp/mies. (EW), 69bp (VW, t=3,19), 1963–2012 [CYTOWANE].
- Ryzyko: wewnątrz JEDNEJ branży "bliskość technologiczna" jest prawie stała —
  to osłabia sygnał tam, gdzie go potrzebujemy.

## 5. Koszyk zamiast rankingu pojedynczej spółki

- Wykonalność: darmowe (tylko ceny).
- Dowód: replikowany, ale głównie jako redukcja ryzyka, NIE przewaga zwrotu.
  DeMiguel, Garlappi & Uppal (RFS 2009): żaden z 14 modeli optymalizacji nie bije
  stabilnie 1/N [CYTOWANE]. Wagi odwrotne do zmienności: wyższy Sharpe niż 1/N,
  ale istotnie tylko w 11/16 zbiorów danych. HRP: dowody głównie od autorów,
  kwestionowane (Kaczmarek & Perez 2022).
- **Pewne jest jedno:** koszyk 5–10 nazw obcina ryzyko idiosynkratyczne. Pojedyncza
  spółka to zakład o ~zerowej oczekiwanej przewadze i dużej wariancji
  [ZAŁOŻENIE z arytmetyki dywersyfikacji].

## 6. Stock-picking w wąskich sektorach — nowe prace 2024–26?

- Brak prac z lat 2024–26 na ten temat [PRZETESTOWANE].
- Starsze: Kacperczyk, Sialm & Zheng (2005) — fundusze skoncentrowane sektorowo
  mają dodatnią alfę BRUTTO; Sapp & Yan (2008) — brak przewagi brutto, netto
  gorzej. Teoria Berka-Greena przewiduje zero przewagi NETTO.
- Literatura nie podważa naszego wniosku o mocy testu.

## Rekomendacja

Uczciwa odpowiedź: **prawdopodobnie nie ma darmowego, wykonalnego kierunku, który
dałby wymierną przewagę przy naszych ograniczeniach.** Jedyne kierunki z
akademickim dowodem i darmowymi danymi PIT (miesięczny przychód tajwański jako
szybszy pomiar znanego czynnika, linki patentowe, customer momentum) warto co
najwyżej zapisać w forward-logu jako hipotezy BEZ WAGI w decyzji — nie mają siły
statystycznej możliwej do zweryfikowania na naszej próbie.

Racjonalna zmiana decyzji: **koszyk 5–10 spółek (równe wagi lub odwrotne do
zmienności) zamiast pojedynczego wyboru**, plus pewny, policzalny zysk z rotacji
podatkowej (~2 000 PLN Belki). To jedyne elementy planu z udowodnioną, a nie
hipotetyczną wartością.

## Źródła
Seeking Alpha (spot DRAM), MT.co.kr XI2026, iTiger, BIT Knowledge Hub, Gotrade,
Korea Times, Chen & Yu 2022 RQFA, Cohen & Frazzini 2008 JF, arXiv 2301.11394,
Ali & Hirshleifer NBER w25201, JKP NBER w28432, Chinco/Neuhierl/Weber BFI WP,
Lee/Sun/Wang/Zhang JFE 2019, Alpha Architect, DeMiguel/Garlappi/Uppal,
Rotman (risk-based vs 1/N), HRP (Wikipedia), Kacperczyk/Sialm/Zheng NBER w10770,
Sapp & Yan.
