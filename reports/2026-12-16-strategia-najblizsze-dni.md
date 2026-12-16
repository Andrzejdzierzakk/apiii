# Strategia rozwoju skuteczności i założeń modelu: 17–22.12.2026

Status: aktualizacja planu v2 z 15.12 (`reports/2026-12-15-plan-5-dni.md`), który nadal obowiązuje. Ten dokument uwzględnia zmiany z 16.12. Metoda oceny: skill `quant-research` (moc, efektywna próba, licznik prób, kontrakt OOS).

## 1. Punkt wyjścia (16.12)
- Potwierdzone czynniki: 0. Licznik prób: 55 (baza 37 + 18 w rejestrze) [PRZETESTOWANE: `data/trial_registry.json`].
- Potok pipeline-v19: naprawiona granica splitów (30.06 i dni 29–31 miesiąca). Wyniki sprzed v19 liczono ze starą granicą; wpływ na werdykty jest nieoszacowany [PRZETESTOWANE: 342 z 3307 splitów w ostatnich 3 dniach miesiąca].
- Holdout 2025+ zużyty dla kompozyt-v17 (próba #55): top 10 −5,2% netto, uniwersum −8,0%, SMH −36,8%, „nie robić nic” 0%. Werdykt: NIEROZSTRZYGNIĘTY [PRZETESTOWANE].
- Moc testów USA: MDE 0,9–1,3 pp/mies. przy oczekiwanym efekcie 0,1–0,4 pp/mies. [CYTOWANE: plan v2; efekt ZAŁOŻENIE z priorów]. Test USA nie jest w stanie niczego rozstrzygnąć. JKP ex-US: średnia 0,126 przy MDE 0,16 [PRZETESTOWANE: #54].
- Próg opłacalności slotu: wymagana alfa brutto 0,9–2,0 pp/rok, posterior 1,52 pp/rok, czyli oczekiwana alfa netto ≈ 0 [CYTOWANE: plan v2 A].
- Dane: PP&E, dług, kapitał własny (StockholdersEquity 2005–2025), gotówka i dywidendy są w cache [PRZETESTOWANE: ls]. kz_index da się zbudować; otwarta jest tylko decyzja o braku DebtCurrent.

## 2. Wniosek strategiczny
Kolejne testy czynników na danych USA nie podniosą skuteczności, bo każdy z nich ma MDE kilkukrotnie wyższe od spodziewanego efektu. Efektywna próba to ok. 16 lat, a nie tysiące spółko-miesięcy, bo roczne okna trzymania się nakładają i przekroje są skorelowane [ZAŁOŻENIE, spójne z bootstrapem po latach]. Skuteczność może wzrosnąć tylko trzema drogami:
1. usuwanie błędów pomiaru (splity, przeżywalność, mapowanie tickerów),
2. moc z długich i szerokich danych (JKP, ze spółkami zdelistowanymi),
3. reguły decyzji ustalone przed danymi plus forward-log.

Budżet: najwyżej 1 nowa próba w tym tygodniu, i tylko wtedy, gdy pomiar mocy (dzień 2) ją uzasadni.

## 3. Plan dzienny

| Dzień | Zadanie | Próby | Kryterium ukończenia (ustalone teraz) |
|---|---|---|---|
| 1 (17.12) | **Regresja po v19.** Ponowne uruchomienie kontroli dodatniej, testu kompozytu (prereg #50) i momentum na tych samych prereg przez `pipeline_freeze.py --zgodna-z <wersja z pliku prereg, np. pipeline-v18> --powod "poprawka awarii splitów bez zmiany definicji"` (dozwolone: `bm_test_v2` nie jest w rdzeniu; bramka uznaje `zgodne_z` [PRZETESTOWANE: `prereg_gate.py:50`]). | 0 | Werdykty bez zmian → stare wyniki zachowują ważność. Zmiana któregokolwiek werdyktu → raport i oznaczenie starego wyniku jako nieważnego. |
| 2 (18.12) | **Pomiar mocy przed testem.** Placebo (losowe rangi) dla kompozytu 10 cech na poziomie spółek USA daje realne sd spreadu i MDE z `scripts/mde.py`. Równolegle budowa kz_index (equity jest w cache). | 0 | Jeśli MDE > 0,4 pp/mies., test USA kompozytu 10 cech jest skreślony na stałe; kompozyt zostaje tylko w forward-logu. Jeśli MDE ≤ 0,4: prereg, red-team, bramka (1 próba). |
| 3 (19.12) | **Bramka C z planu v2: JKP z podziałem czasowym.** Prereg kalibracji przed pobraniem danych; selekcja na ex-US 2005–2015 (t > 3), walidacja znaku na 2015–2025 i w USA; posterior tylko z okresu walidacji. | 0 (kalibracja) | Lista cech z dodatnim posteriorem albo jawne „0 cech” (kill-switch b z planu v2). |
| 4 (20–21.12) | **Higiena danych, której brakowało w audycie.** (a) obciążenie przeżywalnością: `edgar_exits.py` i `delist_sensitivity.py` → haircut w pp/rok na średnią uniwersum USA; (b) ponowne użycie tickerów: liczba CIK z niezgodną historią cen; (c) `rama()` z `setdefault`: kontrola wielu faktów na CIK. | 0 | Liczby a–c w raporcie z tagami; haircut wpisany do każdego wyniku USA. |
| 5 (22.12) | **Decyzja wg reguły B (zapisanej 15.12, bez zmian).** Slot 7000 USD trafia do koszyka tylko przy spełnieniu (i), (ii) i (iii). Potem handoff. | 0 | Warunek (iii) (forward-log po 60 sesjach) nie może być spełniony przed marcem 2027, więc spodziewany wynik to SMH lub „nie robić nic” [ZAŁOŻENIE: wynik reguły]. |

## 4. Rewizja założeń modelu

| Założenie | Status | Co zmienia, jeśli fałszywe | Weryfikacja |
|---|---|---|---|
| Uniwersum = spółki notowane dziś | znane obciążenie, nieoszacowane | zawyża średnie i benchmark; top 10 też | dzień 4a |
| Ramki XBRL = wartości ostatnio złożone (nie point-in-time) | [NIEZWERYFIKOWANE] | korekty po dacie formowania wchodzą do cech (look-ahead) | porównanie z pierwszym złożeniem na próbie 50 CIK (poza planem; do decyzji) |
| Cena nominalna = close × późniejsze splity | [PRZETESTOWANE] od v19 | — | testy w `tests/test_features.py` |
| Ticker z `sec_meta.json` odpowiada historii CIK | [NIEZWERYFIKOWANE] | ceny innej spółki pod CIK | dzień 4b |
| Koszt 0,2 pp round trip | [ZAŁOŻENIE] | przy obrocie > 1 próg opłacalności rośnie | potwierdzenie stawek XTB (decyzja użytkownika) |
| Kierunki cech z literatury JKP, nie z danych | zasada potoku | — | prereg |
| sd spreadu w prereg #55 = 5 pp | [ZAŁOŻENIE]; realnie 3,2 pp | MDE zawyżone | dzień 2: sd z placebo zamiast zakładać |
| Brak DebtCurrent = brak danej (nie 0) | ROZSTRZYGNIĘTE 16.12: wykluczenie | traktowanie jako 0 zmienia dźwignię w ok. 92% wierszy | decyzja użytkownika (rekomendacja: wykluczyć wiersz z kz) |

## 5. Czego nie robimy
- Nie testujemy ponownie na okresie 2025+ (holdout zużyty). Kolejna próba na tym okresie to dopasowanie do danych.
- Nie traktujemy top 10 jako wyboru spółek: to jedna realizacja. Ranking służy co najwyżej jako koszyk.
- Nie dodajemy cech bez prioru z literatury i nie przesuwamy okien po wyniku.
- Nie liczymy statystyki t na pojedynczym oknie ani na transakcjach.

## 6. Kill-switch tygodnia
- Dzień 2: MDE > 0,4 i dzień 3: 0 cech → koniec budowy modelu wyboru spółek do rozliczenia forward-logu (marzec 2027). Zostaje obserwacja kompozyt-v17; slot w SMH lub „nie robić nic”.
- Dzień 1: zmiana werdyktu po v19 → stop nowych prac do czasu ponownego audytu wyników z 14–15.12.

## 7. Decyzje do podjęcia przez użytkownika
1. ~~DebtCurrent~~ ROZSTRZYGNIĘTE 16.12: DECYZJA UŻYTKOWNIKA 16.12: brak DebtCurrent = wiersz wykluczony z kz_index (nie 0). Skutek: dane wejściowe kz w najwyżej 2 028 wierszach (54–156 spółek/rok przed filtrem) [PRZETESTOWANE]; kz praktycznie marginalny, specyfikacja główna opisywana jako 9 cech + kz pomocniczo.
2. Progi kill-switch forward-logu z planu v2 (c): −10 pp po 12 mies., −15 pp w dowolnym momencie, IC ≤ 0 przez 24 mies.
3. Stawki XTB (spread, prowizja) do modelu kosztów.
4. Czy robić kontrolę point-in-time XBRL (wymaga pobrania pierwszych złożeń, ok. 50 CIK).

## 8. Realistyczne oczekiwanie
W tym tygodniu nie da się wykazać przewagi nad SMH. Najlepszy osiągalny wynik to: (a) potwierdzenie, że poprawka v19 nie zmieniła werdyktów, (b) liczbowy haircut za przeżywalność, (c) jedna rodzina cech z dodatnim posteriorem z JKP. Przewaga będzie sprawdzalna dopiero po rozliczeniu co najmniej 6 wpisów forward-logu [CYTOWANE: skill forward-log].
