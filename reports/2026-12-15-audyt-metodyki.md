# Audyt metodyki: jak testujemy, jak szukamy danych, jak poprawiamy model (15.12.2026)

Tagi: [PRZETESTOWANE] policzone w sesji, [CYTOWANE] ze źródła otwartego w sesji, [ZAŁOŻENIE], [NIEZWERYFIKOWANE]. Standard odniesienia: jawne zasady badawcze (Harvey-Liu-Zhu: próg t≈3 po korekcie na wielokrotne testy; Bailey-López de Prado: jawna liczba prób, Deflated Sharpe; replikacja poza próbą), a nie kryteria konkretnej osoby: nie znalazłem publicznych materiałów o Tomaszu Treli, więc nie wiem, jakie ma kryteria [NIEZWERYFIKOWANE].

## Ocena ogólna
Proces ma dobre elementy (pre-rejestracja, Holm, holdout, weryfikacja cytatów, ceny z cache), ale w obecnej postaci **nie daje ani wiarygodnych odkryć, ani wiarygodnych odrzuceń**. Powody poniżej, od najważniejszych.

## A. Testowanie

1. **Za mała moc testu — odrzucenia nic nie znaczą** [PRZETESTOWANE, `data/calibration_momentum.json`]. Wstrzyknięty efekt 0,25 pp/mies. wykrywany w 8–10% prób, 0,5 pp w 22–25%, 1,0 pp w 62–64% (120 miesięcy, ~275 spółek). Typowe premie czynnikowe (3–6%/rok) są niewykrywalne. Wynik „brak efektu” w 37 próbach to głównie „brak mocy”. Ryzyko: fałszywe odrzucenia. Poprawka: raportować minimalny wykrywalny efekt (MDE) przy każdym teście; nie ogłaszać odrzuceń poniżej MDE; większa próba (więcej spółek, dłuższa historia).
2. **Błędy potoku danych zmieniały wyniki o rząd wielkości** [PRZETESTOWANE]. B/M: v1 +2,0 pp/mies. (t≈3,4) → v2 +0,06 → v3 +0,72 (t≈1,3). Przyczyny: `adjclose` z późniejszymi splitami × akcje z bilansu (v1), mieszanka przeliczonych i nieprzeliczonych akcji w ramkach XBRL (v2). Stary `issuance` (`factor_tests_broad.py`): heurystyka splitów 2:1/10:1 myli się w 76% okien ze splitem. Poprawka: testy jednostkowe potoku (znany wynik, znak, skala) przed każdym użyciem; **brak jakichkolwiek testów jednostkowych dziś**.
3. **Obciążenie przeżywalnością nienaprawione** [PRZETESTOWANE częściowo]. Uniwersum = spółki notowane dziś; z 6379 filerów 2010 nie ma w 2025 aż 4363 (część to fuzje). Momentum 12-1 daje znak przeciwny do literatury (−0,61 pp/mies.), co jest zgodne z tym obciążeniem [ZAŁOŻENIE]. Poprawka: dane z delistingami (CRSP/Compustat) albo jawna analiza wrażliwości (`scripts/delist_sensitivity.py`: do ok. 17 pp/rok przy skrajnych założeniach).
4. **Ogród rozwidlających się ścieżek.** B/M testowany w 5 wariantach (14.12 oraz v1, v2, v3, filtry), filtry (cena ≥5 USD, kapitalizacja ≥100 mln) dodane **po** zobaczeniu wyniku, podokresy dobrane po fakcie. Pre-rejestracje (`data/prereg/*`) mają stałe, generyczne `kryterium` (Holm, bootstrap, holdout 2025+), które **nie odpowiada** faktycznie liczonym statystykom (t roczny, t naiwny). Poprawka: prereg ma zawierać dokładną statystykę, filtry, okno, kryterium sukcesu i MDE; każdy wariant to nowa próba w liczniku.
5. **Licznik prób niespójny** (`prereg.py`: stała +22; CLAUDE.md: 37; pliki: 35) [PRZETESTOWANE]. Poprawka: jeden rejestr prób (plik), bez magicznych stałych.
6. **Próba za krótka** (stare testy 2016–2026; nowe 2009–2026) wobec literatury (dekady). Podokres 2005–2008 niemożliwy: dane `dei` od 2009 [PRZETESTOWANE]. Poprawka: dane starsze (CRSP) lub zastrzeżenie, że wniosek dotyczy tylko okresu.
7. **Dane fundamentalne bez punktu w czasie.** Ramki XBRL zwracają ostatnio złożony fakt (wartości po restatement/splicie), więc to nie są dane znane w dniu decyzji. Poprawka: używać wartości z pierwotnego zgłoszenia (`filed`) i opóźnienia zgłoszenia.
8. **Brak metryk poza spreadem:** brak IC, obrotu, kosztów, pojemności, benchmarku (SMH, równa waga). Poprawka: rangowe IC co 21 sesji (jak w HANDOFF), koszty bp per obrót.

## B. Szukanie danych i kandydatów

9. **Kandydaci z agentów LLM mają słabą jakość dowodową** [PRZETESTOWANE, `scripts/verify_quotes.py`]. Z 118 cytatów: 30 dosłownych w abstrakcie recenzowanego artykułu (A/T1), 7 FRED sprawdzonych ręcznie, 4 preprinty, 75 nie przeszło (26 prasa/strony, 8 YouTube, reszta niedopasowana lub niesklasyfikowana). Agent widzi wyniki wyszukiwania (tytuły, linki), nie pełny tekst; WebSearch nie zwraca treści stron. Poprawka: pełny tekst lub abstrakt z DOI, cytat sprawdzany programowo, hierarchia źródeł (T1 recenzowane > T2 preprint > T3 książka > T4 prasa > T5 YouTube); T4/T5 tylko do generowania pomysłów, nigdy jako dowód.
10. **Pula to głównie znane czynniki z literatury** (zoo), nie hipotezy z mechanizmem dla naszego uniwersum. Brak wymaganej karty tezy (mechanizm, znak, warunek obalenia). Poprawka: karta tezy obowiązkowa przed prereg.
11. **Blokady sieci** (nber.org, aqr.com, econpapers, ssrn, sec.gov/Archives, stooq) zawężają źródła pierwotne; część klasyków w ogóle nieotwarta [PRZETESTOWANE]. Poprawka: lista dozwolonych hostów lub dane od użytkownika.

## C. Poprawianie modelu

12. **Brak punktu odniesienia „co ten potok wykrywa”** przed pierwszym testem czynnika. Dopiero kalibracja na momentum (dziś) pokazała niską moc. Poprawka: kalibracja i placebo jako stały etap potoku.
13. **Niespójność celu:** użytkownik chce wyboru pojedynczej spółki pod slot 7 000 USD, a testy badają spread kwintylowy w uniwersum 300–500 spółek. Sygnał kwintylowy ≠ wybór jednej spółki. Poprawka: jasno rozdzielić „czynnik w koszyku” i „wybór jednej spółki”; dla tego drugiego brak dowodu.
14. **Forward-log** (`forward_log.py`, od 2026-12-11, rozliczenie 2027-03-11) to jedyne uczciwe OOS; nic jeszcze nie rozliczono [PRZETESTOWANE].
15. **Rewizje i zmiany metody bez wersjonowania wyników:** v1/v2/v3 B/M, nowe filtry. Poprawka: wersjonować i zamrażać potok przed testem czynnika; jeden raport z listą błędów i datami.

## Priorytety (rekomendacja, kolejność wpływu na wiarygodność)
1. Testy jednostkowe potoku i kalibracja przed każdym czynnikiem (A2, C12).
2. MDE przy każdym teście, nie raportować „odrzucenia” poniżej MDE (A1).
3. Dane punktowe w czasie i delistingi lub jawna wrażliwość (A3, A7).
4. Jeden rejestr prób, prereg z pełną specyfikacją (A4, A5).
5. Karty tez i hierarchia źródeł (B9, B10).
6. Poszerzenie uniwersum, żeby podnieść moc (w toku: `scripts/fetch_universe_all.py`, `scripts/broad_test.py`).

## Uwagi do ustaleń agenta Haiku

Niezależny audyt agenta Haiku (38 punktów, wszystkie tagowane jako ustalenia agenta [NIEZWERYFIKOWANE]); poniżej to, co sprawdziłem sam w kodzie lub arytmetyce:

**Potwierdzone [PRZETESTOWANE]**
- Holm liczony z m=25 na uniwersum, nie na całej rodzinie: 0,0315×25=0,7875; przy m=72 wychodzi 1,0. Wniosek „0 z N” się nie zmienia, ale raportowane wartości Holm były błędne.
- v3 wybierał NAJPÓŹNIEJ złożony kapitał (`reverse=True`), czyli wartości po późniejszych restatements (look-ahead). Naprawione w pipeline-v2 (najwcześniej złożony 10-K) + test jednostkowy.
- Analiza zależała od `date.today()` (cache po dacie). Naprawione: data przypięta (`PIPELINE_DATA_DAY`, domyślnie 2026-12-15).
- v2 nadal używa akcji z ramek XBRL (niespójne jednostki), więc porównanie v2 z v3 nie jest czyste; v2 wycofany z wniosków.
- Testy nie czytają pliku prereg (poza wzmianką w docstringu `issuance_test.py`): egzekwowanie prereg nadal niepełne.
- Statystyka decyzyjna: t roczny z progiem t_{df} (df=lat-1) i MDE w wynikach (nowe w pipeline-v2); wcześniej próg 2 niezależnie od df, fałszywe alarmy placebo 8% zamiast 5% dla t rocznego.

**Poprawione w pipeline-v2:** przypięta data, kapitał punktowy w czasie, próg t(df) i MDE w `stats`, 3 nowe testy (17 łącznie).

**Przyjęte do realizacji, jeszcze nie zrobione:** (1) bootstrap blokowy po latach jako statystyka decyzyjna; (2) test czyta parametry z prereg i zapisuje jego sha256; (3) kontrola dodatnia na znanym efekcie z danych (momentum ma znak przeciwny do literatury, przyczyna niewyjaśniona: przeżywalność lub błąd); (4) próg pokrycia danych (przerwać przy <90%); (5) holdout 2025–2026 wydzielony; (6) Holm po całej rodzinie z rejestru prób; (7) point-in-time SIC i uniwersum; (8) tier źródła z domeny `zrodlo_url`, nie z pracy znalezionej w OpenAlex; (9) status czynników w jednej tabeli.

**Korekta moich wcześniejszych słów:** po naprawie splitów `issuance` ma t<1, ale przy mocy testu rzędu 20–60% dla realistycznych premii status to „nierozstrzygnięte”, a nie „odrzucone”. To samo dotyczy B/M.

**Nie przyjęte bez dowodu:** tezy agenta dotyczące plików, których nie czytał (np. robust(), forward_log.py, power_analysis.txt, kod testu odreagowania) pozostają niesprawdzone.


## Audyt 2 (skille red-team + verify + 3 niezależnych red-teamerów Haiku), 15.12.2026
Skill `verify`: 14 twierdzeń liczbowych z raportów POTWIERDZONYCH w plikach wyników [PRZETESTOWANE]; wykryto błąd pochodzenia: `bm_v3_results.json` powstał PRZED zmianą kodu (kapitał punktowy w czasie), więc nie odpowiadał zamrożonemu potokowi.

**Potwierdzone i naprawione (pipeline-v5, 36 testów):**
1. Wyniki B/M v3 odtworzone pod zamrożonym kodem jako próba #42 z własnym prereg (`data/prereg/2026-12-15-bm_v3_pit.json`, MDE 1,7 pp/mies.): cały +0,715 pp/mies., t_roczny 1,30 (próg t(14)=2,145), boot_p 0,17, CI95 [−0,28; +1,82] pp, MDE 1,64 pp/mies.; z filtrem +0,329, boot_p 0,46, MDE 1,31 [PRZETESTOWANE]. Werdykt wg prereg: NIEROZSTRZYGNIĘTE (efekt < MDE).
2. Testy za `if __name__` nie uruchamiały się bezpośrednio: naprawione (36 testów w obu trybach).
3. Test progów t porównywał tablicę samą ze sobą: dodany niezależny test przez całkowanie gęstości t (zgodność do 0,002).
4. `deflate.py` miał liczby wpisane ręcznie: teraz czyta pliki wyników; dodany do zamrożenia. Nowe testy: MDE roczny, Deflated Sharpe, rejestr prób.
5. Data cache przypięta także w `fetch_universe_all.py`.
6. CLAUDE.md: Holm 0,7875 liczony z m=25 (przy m=72: 1,0) i bootstrap blokami rocznymi.
7. Tag agenta „CYTOWANE” (63 kandydatów) nie był uzgodniony z weryfikacją: 21 z nich nie ma A/A*. Utworzono `data/candidates/dopuszczeni_do_prereg.json`: 41 z 118 (A/A* i T1/T1-dane/T2); tylko oni mogą wejść do prereg, i to na poziomie abstraktu.

**Twierdzenia agentów odrzucone lub skorygowane:** (a) `log_adv` bez błędu splitów: iloczyn ceny i wolumenu jest ciągły przez splity NVDA 10:1, AAPL 4:1, TSLA 3:1, więc wolumen z Yahoo jest przeliczony [PRZETESTOWANE]; (b) „ramki zwracają wartości z pierwszego zgłoszenia” jest błędne: ramki dają ostatnio złożony fakt; (c) „deflate.py bez ścieżki” błędne, plik istnieje; (d) „N_eff momentum <30” myli lata z obserwacjami (251 miesięcy); (e) HANDOFF „30+7+75=112 z 118” był skrótem pomijającym A/T2 (4), A/T3 (1), B (1); (f) „t naiwny zawsze optymistyczny” zbyt mocne: dla Q5-sr t naiwny 1,76 < t roczny 1,86.

**Otwarte, krytyczne:** (1) KONTROLA DODATNIA: momentum ma znak przeciwny do literatury; dopóki nie wyjaśnimy (przeżywalność czy błąd), potok jest niezwalidowany i wyniki B/M/issuance warunkowe; warunek unieważnienia: jeśli po uwzględnieniu przeżywalności znak nadal jest odwrócony, potok jest wadliwy. (2) przeżywalność (brak cen zdelistowanych); (3) brak kosztów; (4) OOS 2025+ zużyty; (5) kryterium prereg jako wolny tekst, MDE wpisywane ręcznie (nie egzekwowane maszynowo); (6) kompletność splitów Yahoo i `tickers[0]` jako stała tożsamość nie sprawdzone; (7) filtr ujemnego kapitału usuwa najniższe B/M; (8) etykieta „2020–2026” oznacza formowania 2020–2024.

## Audyt 3 (15.12.2026): niezależny red-team całości + źródła danych
Arytmetyka raportów potwierdzona przez audytora (średnie ważone podokresów, MDE↔t, DSR, Holm) [PRZETESTOWANE przez agenta].

**Naprawione w pipeline-v15 (66 testów):**
1. Prereg mógł zostać zmieniony i ponownie zacommitowany po wyniku: rejestr prób zapisuje teraz sumę SHA-256 przy rejestracji, a bramka odrzuca prereg o innej sumie.
2. `--zgodna-z` z dowolnym powodem pozwalał zachować prereg po dowolnej zmianie: teraz zmiana plików rdzenia (filtr, bootstrap, MDE, bramka, prereg, rejestr, zamrożenie) zakazuje zgodności, a każdy wpis zgodności zawiera automatyczną listę zmienionych plików z sumami przed/po.
3. MDE liczone raz z z=1,96, raz z t(df): jedna funkcja `mde.mde_t(se, df)` z progiem t(df) we wszystkich testach; werdykty mają flagę `moc_wystarczajaca` (MDE zmierzone ≤ MDE z prereg), więc brak efektu przy za małej mocy jest jawnie opisany.
4. Wyniki kolejnych prób nadpisywały ten sam plik (wynik #42 nadpisany przez #43): każdy prereg ma teraz osobny plik `data/results/<prereg>.json`.
5. Etykiety mocy w `momentum_all.py` (nachylenie rangi vs spread kwintyli, losowy sygnał) i opis Deflated Sharpe (to nie P(SR>0)) poprawione.

**Krzywa specyfikacji B/M (wszystkie warianty policzone 15.12; Q5−Q1 lub nachylenie, pp/mies.):**
| Wariant | Efekt | t | Uwagi |
|---|---|---|---|
| v1 tech (błąd splitów) | +2,04 | 3,35 (roczny) | wadliwy |
| v2 tech (niespójne jednostki) | +0,06 | 0,13 | wadliwy |
| v3 tech bez filtra | +0,72 | 1,30 | kapitał najpóźniej złożony |
| v3 tech cena≥5 + mcap≥100 mln | +0,33 | 0,74 | |
| v3 PIT (#42) bez filtra / z filtrem cena+mcap | +0,715 / +0,33 | 1,30 / 0,75 | |
| v3 filtr główny (#43) | +0,50 | 1,13 | |
| szerokie kwintyle filtr główny (#46) | +0,07 | 0,18 | bez filtra −8,9 (artefakt) |
| Fama-MacBeth filtr główny (#47) | +0,007 | 0,02 | bez filtra +0,17 |
| French HML 2009-07..2025-06 (referencja) | −0,07% | −0,24 | ważony kapitalizacją 2x3 |
Żaden poprawny wariant nie przekracza progu; rozrzut poprawnych wariantów +0,007 do +0,72 pp mieści się w ich MDE (1,1–1,6). Wniosek „nierozstrzygnięte” nie zależy od wyboru specyfikacji.

**Przyjęte, nienaprawione (otwarte):** filtr główny przyjęty po diagnostyce kontroli dodatniej (ryzyko doboru po wyniku; cena ≥5 USD to standard z literatury [ZAŁOŻENIE]); kapitał z ramek XBRL w szerokich testach to wartość najnowsza (wpływ zmierzony tylko na podzbiorze tech: +0,722 → +0,715); spółki wieloklasowe w ramkach dei mogą mieć niepełną liczbę akcji [NIEZWERYFIKOWANE]; Holm na całej rodzinie i `robust()` nie są w bramce (zastępczo Deflated Sharpe z N z rejestru); kalibracje (kontrola dodatnia, French) nie są liczone jako próby, bo nie testują wyboru spółek; przeżywalność i koszty.
**Odrzucone po sprawdzeniu:** wolumen Yahoo nieskorygowany o splity (test na NVDA/AAPL/TSLA); `main()` bez sprawdzenia zamrożenia (robi to bramka).
