# Literatura czynnikowa, moc testu i AVGO (14.12.2026)

**Wniosek 1: pięć kolejnych czynników z literatury (Tier-1 i taktycznych) też nie przechodzi kontroli odporności w naszym uniwersum.**
**Wniosek 2: to nie przypadek — przy ~70 silnie skorelowanych spółkach i 10 latach danych test strukturalnie nie ma mocy wykryć realistycznego IC (0,02–0,10). Model „nic nie działa" jest więc oczekiwanym wynikiem, nie błędem metody.**
**Wniosek 3: AVGO nie dostaje żadnej przewagi z modelu — ani jej nie traci. Stoi tam, gdzie każda duża, droga dziś spółka AI: brak weta H5, brak sygnału ilościowego.**

## 1. Moc testu (prawo Grinolda, IR = IC·√BR)
Przy realistycznym IC z literatury (0,02–0,10, po zaniku post-publikacyjnym McLean-Pontiff −58%) i efektywnej szerokości uwzględniającej korelację (ρ≈0,5 w sektorze półprzewodników), prawdopodobieństwo trafienia w pojedynczym roku jest blisko rzutu monetą [PRZETESTOWANE, `data/power_analysis.txt`]:

| IC | Portfel | Szerokość/rok | IR | P(rok) | P(10 lat) |
|---|---|---|---|---|---|
| 0,02 | 5 spółek | 6,7 | 0,05 | 52% | 56% |
| 0,05 | 5 spółek | 6,7 | 0,13 | 55% | 66% |
| 0,10 | 5 spółek | 6,7 | 0,26 | 60% | 79% |

Test wykrywający (t = IC·√(n_dat·N_eff)) przy 113 datach i N_eff≈5 (konserwatywnie): IC 0,05 daje t≈1,2. **Próg Harvey-Liu-Zhu to t>3,0.** Żeby go przebić przy tym IC, trzeba by ok. 7× więcej niezależnych obserwacji — czyli albo szerszego uniwersum (globalny semi, nie tylko US), albo dłuższej historii (dane z wycofanymi spółkami), albo wyższej częstotliwości (ale wtedy rośnie koszt transakcyjny). Żadnego z tych trzech nie mamy w pełni dostępnego bez płatnych danych.

## 2. Pięć czynników z literatury — testy pre-rejestrowane (`data/prereg/`), Holm na 31 próbach

| Czynnik | Pokrycie | Rozwój 2016–24 | p | Holm(31) | Odporność | Holdout | Werdykt |
|---|---|---|---|---|---|---|---|
| EV/EBIT (Greenblatt) | 0.67 | -0.6 pp | 0.446 | 1.0 | bez 5 nazw p=0.065, monot.=False | +1.0 pp (p=0.9245) | NIE DZIAŁA |
| Wartość księgowa/kapitalizacja (Fama-French) | 0.68 | -0.1 pp | 0.88 | 1.0 | bez 5 nazw p=0.105, monot.=False | +0.3 pp (p=0.9525) | NIE DZIAŁA |
| Rentowność operacyjna/kapitał (Novy-Marx, RMW) | 0.9 | +0.2 pp | 0.7355 | 1.0 | bez 5 nazw p=0.009, monot.=False | -2.3 pp (p=0.3625) | NIE DZIAŁA |
| Reversal po panice, VIX≥25 (Nagel 2012) | 1.0 | +2.7 pp | 0.133 | 1.0 | bez 5 nazw p=0.3415, monot.=False | — (p=None) | NIE DZIAŁA |
| Klastry zakupów insiderów (Jeng-Metrick-Zeckhauser) | — | +6.4 pp | 0.0255 | 0.7395 | bez 3 nazw: p=0.1355 | -8.9 pp (p=0.026) | NIE DZIAŁA |

Szczegóły i dowody: [PRZETESTOWANE], `data/literature_factors.json`, `scripts/literature_factors.py`.

**Dlaczego żaden nie przeszedł:**
- **EY, B/M (wycena):** pokrycie tylko 67–68% (brak `EntityPublicFloat` u mniejszych/zagranicznych spółek), kwintyle niemonotoniczne, znikają po usunięciu 5 największych wkładów. W holdoucie kierunek się odwraca.
- **Rentowność operacyjna:** pokrycie 90%, ale napędzana przez NVDA/AMD/AVGO/SEDG/KLAC (bez nich p=0,009 → ujemny, nie dodatni), niemonotoniczna, ginie bez najlepszego roku.
- **Reversal po panice:** tylko 17 dat z VIX≥25 w 10 latach — za mało, by cokolwiek orzec (p=0,133, brak holdoutu).
- **Klastry insiderów:** 89 zdarzeń, surowe p=0,0255, ale mediana nadwyżki jest UJEMNA (−0,09%), trafność 49% — średnią ciągną 3 spółki (ENPH, LSCC, FSLR, solar/LED a nie core semi). Bez nich p=0,1355. W holdoucie nadwyżka ujemna (−8,9%). Nie przechodzi.

## 3. Gdzie jest Broadcom (AVGO) w tej analizie
Broadcom nie dostaje żadnej przewagi z modelu — bo model nie daje przewagi nikomu. To nie znaczy „unikaj", tylko „model milczy". Stan faktyczny [PRZETESTOWANE/CYTOWANE, pliki źródłowe]:

- **Już jest w portfelu, na plusie:** DM BOŚ IKE 4 szt. (+58,64 USD), XTB PLN 4,38 szt. (+1350,08 PLN) — brak strat do zbicia pod Belkę z tej pozycji.
- **Wyniki FQ4 FY2026 (9.12.2026):** przychód 35,44 mld USD (+97% r/r), AI semi 22,3 mld (+245% r/r, powyżej własnej prognozy), EPS non-GAAP 3,91 vs konsensus 3,83, prognoza FQ1 ≈38,7 mld, AI FY2027 podniesione do 125 z 115 mld USD [CYTOWANE, agent h5-analyst].
- **H5: BRAK WETA**, pewność średnia. Brak zakupów insiderów kod P w 90 dniach (same sprzedaże/kody F), ale też brak czerwonych flag (brak 8-K o śledztwie/odejściu/restatemencie).
- **Ranking v3 (wycofany, rev_g):** pozycja 8 z ok. 40 (rev_g 85,5%). **Ranking v4 (wycofany, płynność):** pozycja 4, górny kwintyl — ale to właśnie ten efekt red-team obalił jako „5 megacapów w 2023", a AVGO jest jedną z tych 5 spółek.
- **Z czynników dziś testowanych:** żaden nie działa, więc żaden nie daje AVGO ani przewagi, ani ostrzeżenia. Forward P/E 11,5 wygląda tanio, ale wartość (EY/B-M) akurat wyszła z testu jako czynnik bez potwierdzonej przewagi w tym uniwersum.
- **Dlaczego "każdy wskazuje AVGO":** to konsensus rynkowy po bardzo mocnych wynikach, nie sygnał z naszego modelu. Konsensus sam w sobie nie jest przewagą — jeśli wszyscy już to wiedzą, jest to w dużej mierze w cenie. Nasz model nie ma narzędzia do zmierzenia, czy rynek NIE doceniał tych wyników (post-earnings drift w dużych spółkach jest martwy od ok. 2006 — Martineau), więc nie możemy tego potwierdzić ani zaprzeczyć.

**Wprost:** model nie potrafi dziś powiedzieć, że AVGO (czy jakakolwiek inna spółka) ma wyższy potencjał odbicia niż reszta górnego kwintyla sektora. Jedyne uczciwe stwierdzenia: (1) H5 nie wyklucza AVGO, (2) jest fundamentalnie droga tylko pozornie tania (rosnące szybko zyski maskują multiplikator), (3) ekspozycja na AVGO ≈ ekspozycja na SMH/duże AI capex, bo to już 10,5 mld USD dziennego obrotu [PRZETESTOWANE] — jedna z najbardziej "indeksowych" spółek sektora.

## 4. Co jeszcze da się zrobić bez płatnych danych
- Rozszerzyć uniwersum o Tajwan/Koreę/Japonię/Europę (TSE, KRX, Euronext) przez yfinance — więcej niezależnych obserwacji, inny reżim rynkowy.
- Insider clusters poza SIC-ami core: za mało zdarzeń w 10 lat przy 70 spółkach — rozszerzenie uniwersum pomogłoby też tu.
- Dalsze testy czynników mijają się z celem, dopóki moc testu jest tak niska — priorytet to raczej rozszerzenie próby niż kolejny czynnik.

