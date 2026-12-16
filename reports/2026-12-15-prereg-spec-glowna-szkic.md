# Szkic pre-rejestracji: specyfikacja GŁÓWNA kompozytu 10 cech (poziom spółek, filtr ≥5 USD + płynność)

Status: **SZKIC, NIE zarejestrowany**. Nie ma pliku w `data/prereg/`, nie ma wpisu w `data/trial_registry.json`, nie uruchomiono testu. Powód: spec wymaga danych, których cache nie ma (sekcja 2). Rejestracja przed zbudowaniem danych dałaby próbę na nieistniejący test.

## 1. Hipoteza i kierunek

- Kompozyt równych wag 10 cech JKP (o_score, z_score, kz_index, sale_gr1, sale_gr3, ebit_sale, niq_su, saleq_su, sale_me, ni_inc8q) liczony na poziomie spółek, kierunek dodatni wg dokumentacji JKP [ZAŁOŻENIE].
- Test: sortowanie w przekroju po filtrze głównym (`scripts/filters.py`: cena nominalna ≥5 USD, potem płynność ≥20. percentyl), formowanie koniec czerwca, trzymanie 12 mies., Fama-MacBeth na randze kompozytu lub spread kwintyli, NW(12), bootstrap blokowy po latach (`scripts/boot.py`).
- Okno: 2005-01 → 2025-12. Holdout: brak świeżych danych po 2025-12-31 [PRZETESTOWANE: dane JKP kończą się 2025-12-31]. Okres 2016–2025 był już użyty przez bramkę v2, więc wynik będzie historyczny, nie OOS.

## 2. Wykonalność z obecnego cache (sprawdzone 15.12)

Cache SEC frames (`data/cache/2026-12-15/sec_frames/`) zawiera roczne wartości: Assets, Revenues (i warianty), GrossProfit, CostOfRevenue, OperatingIncomeLoss, NetIncomeLoss, NetCashProvidedByUsedInOperatingActivities, PaymentsToAcquirePropertyPlantAndEquipment, StockholdersEquity, CommonStockSharesOutstanding. Brak: AssetsCurrent, LiabilitiesCurrent, Liabilities, RetainedEarnings, D&A, kwartalne przychody i zysk, dywidendy, gotówka.

| Cecha | Wymagane składniki | Stan w cache |
|---|---|---|
| sale_gr1, sale_gr3 | Revenues rocznie | TAK |
| ebit_sale | OperatingIncomeLoss, Revenues | TAK |
| sale_me | Revenues, akcje, cena | TAK (cena: yahoo_monthly_ev) |
| o_score | TA, TL, WC, CL, CA, NI, FFO, flaga ujemnego kapitału | NIE (brak CA, CL, TL, D&A) |
| z_score | WC, RE, EBIT, MVE, TL, Sales, TA | NIE (brak WC, RE, TL) |
| kz_index | CF, dywidendy, gotówka, PPE, Q | NIE TEŻ ZBUDOWANY: dywidendy, gotówka i PP&E/dług są w cache (16.12); kapitał własny też (StockholdersEquity_<y>); otwarta decyzja o DebtCurrent |
| niq_su, saleq_su, ni_inc8q | dane KWARTALNE | NIE (cache tylko roczny) |

**Wynik: 4 z 10 cech wykonalne z cache, 6 wymaga nowych pobrań.** Nowe pobrania: frames `data.sec.gov` dla AssetsCurrent, LiabilitiesCurrent, Liabilities, RetainedEarnings, DepreciationDepletionAndAmortization, PaymentsOfDividends, Cash oraz kwartalnych Revenues i NetIncomeLoss. Host `data.sec.gov` jest na liście dozwolonych. Pobrania mają iść do `data/cache/YYYY-MM-DD/`.

Uwaga o zgodności z JKP: definicje JKP są oparte na Compustat. Odtworzenie z XBRL da inne wartości, więc wynik nie będzie replikacją JKP, tylko własną wersją kompozytu [ZAŁOŻENIE].

## 3. Kryterium sukcesu (szkic, do ustalenia przed rejestracją)

- Średnia spreadu (górny minus dolny kwintyl) > 0 **oraz** bootstrap blokowy po latach p < 0,05/N_prób (N z rejestru po dopisaniu tej próby),
- ten sam znak w podokresach 2005–2014 i 2015–2025,
- placebo (losowe znaki per cecha per miesiąc, 1000 losowań) p < 0,05,
- kontrola momentum (ret_12_1) i be_me jako porównanie, nie warunek,
- MDE z `scripts/mde.py`. Brak efektu raportowany jako NIEROZSTRZYGAJĄCY, jeśli MDE > oczekiwany efekt.

Przed rejestracją red-team na specyfikacji (skill `red-team`, bez wyników).

## 4. Co może się nie udać (ryzyko)

- Próba kompozytu z 6 cechami szacowanymi z XBRL może mieć mało spółek po filtrze: konieczna liczba obserwacji przed testem.
- Przeżywalność: uniwersum to spółki obecne dziś, więc wynik jest obciążony w górę (znane z poprzednich testów).
- Kontrola dodatnia: przed testem sprawdzić, czy pipeline znajduje znany efekt (`reports/2026-12-15-kontrola-dodatnia.md`).

## 5. Decyzja dla użytkownika

Dalszy krok wymaga pobrań z `data.sec.gov` (6 nowych tagów, ok. 20 frames) i budowy kodu cech. To kilka godzin pracy i zmiana potoku, który jest zamrożony. Po pobraniu: pre-rejestracja, red-team, test. Nie ma to wpływu na żadną decyzję portfelową, bo model nie ma potwierdzonego czynnika (`CLAUDE.md`).
