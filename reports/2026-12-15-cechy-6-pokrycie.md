# Budowa 6 cech kompozytu na poziomie spółek — pokrycie (BEZ testu)

Status: **cechy zbudowane, nie testowane, nie zarejestrowane w `data/trial_registry.json`**. Wynik nie jest dowodem niczego. Skrypt: `scripts/build_features_6.py`. Dane: `data/features/firm_year_features.csv` (51 807 wierszy firma-rok), `data/features/pokrycie.json`.

Klucz: (cik, fy). Formowanie: czerwiec fy+1. Cena = zamknięcie czerwca fy+1 NOMINALNE (Yahoo close x iloczyn późniejszych splitów; aktualizacja 16.12: wcześniejsza wersja używała cen skorygowanych o splity). Wolumen: `dolar_vol_m` = close x volume czerwca (niezależny od splitów). Dane roczne z ramek XBRL fy. Kolumny dodatkowe: `cena_adj_cze` (surowe close), `ppe`, `ltd`, `dcur` (Q4I).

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
| **kz_index** | **211** | **ZBUDOWANY 16.12** (Kaplan-Zingales); brak DebtCurrent wyklucza wiersz (decyzja użytkownika); wąskie gardło: DebtCurrent w 6 828 z 105 886 firma-rok w cache [PRZETESTOWANE] |

Ceny: 38 767 wierszy ma cenę czerwca (nominalną) i dolarowy wolumen `dolar_vol_m`; 28 491 ma ME > 0. Wartości z `data/features/pokrycie.json` po aktualizacji 16.12 [PRZETESTOWANE].
Wiersze z ceną nominalną <5 USD: 30 593 z 38 767 (przy cenie skorygowanej o splity: 34 481); 4 292 wierszy zmienia stronę progu [PRZETESTOWANE].

## Ograniczenia (do uwzględnienia przed rejestracją)

1. **kz_index nie jest policzony.** PP&E i dług zostały pobrane (16.12), kapitał własny jest w cache (`StockholdersEquity_<y>`, korekta 16.12); DECYZJA UŻYTKOWNIKA 16.12: brak DebtCurrent = wiersz wykluczony z kz_index (nie 0). Skutek: dane wejściowe kz w najwyżej 2 028 wierszach (54–156 spółek/rok przed filtrem) [PRZETESTOWANE]; kz praktycznie marginalny, specyfikacja główna opisywana jako 9 cech + kz pomocniczo. Specyfikacja z 10 cechami zmienia się na 9, jeśli kz wykluczony; musi być jawnie opisane w prereg.
2. **Uniwersum = spółki z tickerem w `sec_meta.json` i notowaniem w Yahoo, obecnie.** To przeżywalność: spółki zdelistowane nie wchodzą. Obciążenie jest znane z poprzednich testów.
3. **Filtr główny:** wolumen dołączony (`dolar_vol_m`), ale sam filtr (`scripts/filters.py`: cena ≥5 USD, 20. percentyl) nie jest zastosowany do wierszy CSV. Stosują go skrypty testów (`broad_test.py` itd.) przez `v2.split_factor_after` (patrz audyt: 30 czerwca różni się od `build_features_6`).
4. **Skrajne wartości.** z_score ma 99. percentyl ~1,4 mln (małe mianowniki, np. TL bliskie zera). ebit_sale 1. percentyl −398. Test musi winsoryzować w przekroju (jak `broad_test.py`) i/lub wykluczać przy małym mianowniku.
5. **Przybliżenia definicji JKP.** Składy z XBRL, nie Compustat: wynik będzie własną wersją kompozytu.
6. **Q4 kwartalne** wyliczane jako FY − Q1..Q3 tylko przy pełnych czterech składnikach. Ramki Q4 z XBRL są częściowe (ok. połowy firm).

## Następny krok (nie wykonany)

1. Zastosować filtr główny (wolumen już w wierszach) i ujednolicić `split_factor_after` (patrz audyt 16.12).
2. Zdecydować o kz_index (kapitał własny + DebtCurrent, albo jawnie wykluczyć).
3. Pre-rejestracja specyfikacji głównej z MDE (`scripts/mde.py`), red-team (skill `red-team`), dopiero test.
