# Budowa 6 cech kompozytu na poziomie spółek — pokrycie (BEZ testu)

Status: **cechy zbudowane, nie testowane, nie zarejestrowane w `data/trial_registry.json`**. Wynik nie jest dowodem niczego. Skrypt: `scripts/build_features_6.py`. Dane: `data/features/firm_year_features.csv` (51 807 wierszy firma-rok), `data/features/pokrycie.json`.

Klucz: (cik, fy). Formowanie: czerwiec fy+1, cena = zamknięcie czerwca fy+1 (Yahoo, nominalne). Dane roczne z ramek XBRL fy.

## Pokrycie (niepuste wartości z 51 807 wierszy)

| Cecha | Wierszy | Uwagi |
|---|---|---|
| sale_gr1 | 19 167 | r/r, wymaga przychodów fy i fy-1 |
| sale_gr3 | 13 861 | 3-letni wzrost |
| ebit_sale | 18 418 | EBIT = OperatingIncomeLoss |
| sale_me | 12 114 | wymaga ceny i akcji |
| z_score | 6 832 | Altman; wymaga ceny i RE, TL, WC |
| o_score | 15 993 | Ohlson, negowany (wyższy = mniejsze ryzyko) |
| niq_su | 9 291 | SUE kwartalny, Q4 = FY − (Q1+Q2+Q3) |
| saleq_su | 9 112 | jak wyżej dla przychodów |
| ni_inc8q | 9 291 | liczba wzrostów NI r/r w 8 kwartałach |
| **kz_index** | **0** | **NIE zbudowano**: brak PP&E i długu w cache |

Ceny: 38 767 wierszy ma cenę czerwca; 28 491 ma ME > 0.

## Ograniczenia (do uwzględnienia przed rejestracją)

1. **kz_index nie jest policzony.** Wymaga PP&E i długu (LongTermDebt, DebtCurrent, PropertyPlantAndEquipmentNet), których nie pobrano. Specyfikacja z 10 cechami zmienia się na 9, to musi być jawnie opisane w prereg. Alternatywa: pobrać te tagi.
2. **Uniwersum = spółki z tickerem w `sec_meta.json` i notowaniem w Yahoo, obecnie.** To przeżywalność: spółki zdelistowane nie wchodzą. Obciążenie jest znane z poprzednich testów.
3. **Filtr główny nie jest jeszcze zastosowany.** Cena ≥5 USD i płynność (20. percentyl dolarowego wolumenu, `scripts/filters.py`) wymagają wolumenu, który nie został jeszcze dołączony do wierszy. Cena jest nominalna z Yahoo; korekty splitów nie robiono po stronie skryptu.
4. **Skrajne wartości.** z_score ma 99. percentyl ~1,4 mln (małe mianowniki, np. TL bliskie zera). ebit_sale 1. percentyl −398. Test musi winsoryzować w przekroju (jak `broad_test.py`) i/lub wykluczać przy małym mianowniku.
5. **Przybliżenia definicji JKP.** Składy z XBRL, nie Compustat: wynik będzie własną wersją kompozytu.
6. **Q4 kwartalne** wyliczane jako FY − Q1..Q3 tylko przy pełnych czterech składnikach. Ramki Q4 z XBRL są częściowe (ok. połowy firm).

## Następny krok (nie wykonany)

1. Dołączyć wolumen do wierszy i zastosować filtr główny.
2. Zdecydować o kz_index (pobrać PP&E i dług, albo jawnie wykluczyć).
3. Pre-rejestracja specyfikacji głównej z MDE (`scripts/mde.py`), red-team (skill `red-team`), dopiero test.
