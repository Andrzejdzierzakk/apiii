# Plan nowej drogi (17.12.2026): mniej testów czynników, więcej decyzji, które da się obronić

Powód: 64 próby, 0 czynników po Holmie (`CLAUDE.md`); wątek kz (#56–#64) zakończony wynikiem NIEROZSTRZYGNIĘTE (`reports/2026-12-17-czynnik-kz-v9.md`).

## 1. Diagnoza
- **Moc testów za mała [PRZETESTOWANE]:** przy 13 latach i sd 3,2 pp MDE konserwatywne = 2,96 pp/mies. (`scripts/mde.py`). Oczekiwany efekt czynnika 0,2–0,5 pp/mies. [ZAŁOŻENIE z preregów]. Test wykrywa efekty 6–15 razy większe od spodziewanych, więc wynik NIEROZSTRZYGNIĘTE jest przesądzony konstrukcją.
- **Poprzeczka rośnie, moc nie [PRZETESTOWANE]:** przy Holmie z m = 64 próg to p < 0,05/64; przy df = 12 odpowiada to |t| ≈ 4,46.
- **Koszt:** kz = 9 preregów (#56–#64), 2 pobrania SEC (5 013 CIK), 5 rund red-teamu. Wynik +0,07 pp/mies., t 0,33, p 0,72, MDE 2,96 dało się przewidzieć przed budową danych.
- **Skrzywienie przeżywalności:** uniwersum = spółki notowane dziś; każdy test historyczny na nim jest podejrzany.
- **Narzędzie nie pasuje do celu:** decyzja dotyczy jednego slotu 7 000 USD w półprzewodnikach; szum pojedynczej spółki [ZAŁOŻENIE: zmienność 40–60% rocznie] zagłusza przewagę czynnika przekrojowego.

## 2. Czego unikać
1. Testu, gdy MDE jest większe niż spodziewany efekt.
2. Budowy własnych danych (SEC) dla pomysłów o małym priorze.
3. Testów historycznych na dzisiejszym uniwersum bez opisu skrzywienia.
4. Kolejnych wersji specyfikacji tego samego czynnika po każdym zarzucie red-teamu.
5. Czytania NIEROZSTRZYGNIĘTE jako sygnału w którąkolwiek stronę; „brak efektu” tylko z MDE.
6. Wyboru jednej spółki na podstawie czynnika przekrojowego.

## 3. Nowa droga (kolejność)
1. **Podatki i koszty (najpewniejsza przewaga).** Rotacja podatkowa ok. 2 000 PLN Belki przy zebraniu ok. 10 526 PLN strat [CYTOWANE z CLAUDE.md]; wstrzymana na prośbę użytkownika. Do przeglądu: FX i prowizje XTB, rotacja. Wymaga decyzji użytkownika.
2. **Bramka mocy przed każdym testem.** Liczymy MDE (`scripts/mde.py`) z dostępnej historii przed budową danych. Jeśli MDE > 2 × oczekiwany efekt: nie testujemy.
3. **Czynniki tylko na JKP** (86 plików w `data/cache/2026-12-15/jkp`, serie od 1990-tych, bez skrzywienia przeżywalności). Przy ok. 600 miesiącach MDE = 0,37 pp/mies. [PRZETESTOWANE: `mde_pp(3.2, 600)`]. Bramka JKP z 15.12 (`reports/2026-12-15-bramka-jkp-v2.md`) nie dała kandydata na slot 7 000 USD.
4. **Wdrożenie przez koszyk lub ETF**, nie jedną spółkę: czynnik jako przechylenie koszyka.
5. **Dziennik prospektywny** (`forward_log.py`, rozliczenie 2027-03-11) jako jedyny czysty test bez zużycia historii.

## 4. Reguły zakończenia
- Najwyżej 2 nowe próby miesięcznie, każda po bramce mocy i z mechanizmem ekonomicznym.
- Jeśli JKP nie da kandydata z t > 3 w dwóch niezależnych okresach: koniec szukania czynników. Zostają: „nie robić nic”, SMH, koszyk, podatki.
- Licznik prób nie rośnie dla zmian technicznych w danych; każda zmiana definicji czynnika po wyniku = nowa próba i koniec tego czynnika.
- Holdout 2025+ jest zużyty dla top-10 (#55); nie używać.

## 5. Wątek kz — zamknięty
- #56–#63: zastąpione przed uruchomieniem. #64 (`kz_index_v9_D`): uruchomiona, NIEROZSTRZYGNIĘTE. Brak dalszych wersji.
- Ograniczenia pozostają w raporcie kz: selekcja długu (77% wierszy bez kz), Div 0 bez tagów [ZAŁOŻENIE], survivorship, współczynniki KZ [NIEZWERYFIKOWANE].

## 6. Wyniki z niecentrowanym bootstrapem (do przeliczenia)
Do pipeline-v24 `boot.py` liczył p niecentrowane (zawyżona istotność; przykład: p 0,0016 zamiast 0,0106 [PRZETESTOWANE na syntetycznych danych]). Klucz w wynikach: `boot_p`.
Pliki z `boot_p` (min p; liczba p < 0,05): `data/bm_v3_results.json` (0,0; 4), `data/momentum_all_results.json` (0,0066; 1), `data/regresja_post_v19/`: fm_results (0,0348; 1), bm_v3_filtr_glowny (0,0; 4), bm_v3_pit (0,0; 4), broad45 (0,0204; 2), broad46 (0,0204; 2), issuance (0,0; 2), momentum_all (0,0066; 1), 2026-12-15-fm_gpa_broad_filtr_glowny (0,0; 2), 2026-12-15-kompozyt_fm_broad_filtr_glowny (0,0; 7).
- Wpływ: stare p tylko zawyżały istotność; żaden czynnik nie przeszedł Holma ani `robust()` [CYTOWANE z CLAUDE.md], więc werdykt pozytywny się nie odwraca. Liczb p z tych plików nie cytować; przeliczyć regresją po v24 przed użyciem.
- `data/regresja_post_v19/bm_v3_pit_results.json` i `broad45_results.json` nie są wynikami prób #42 i #45 (unieważnione 16.12).

## 7. Decyzje użytkownika
- Wznowić rotację podatkową (krok 1)? Lista `dozwolone_do_sprzedazy` jest pusta.
- Przeliczyć stare wyniki regresją po v24 (krok z sekcji 6)?
- Czy kontynuować JKP wg bramki mocy (krok 3), czy zakończyć szukanie czynników teraz?
