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
(dopisek po otrzymaniu raportu niezależnego audytora)
