# Audyt kodu i dokumentacji — 16.12.2026

Zakres: pliki potoku (`scripts/filters.py`, `build_features_6.py`, `fetch_sec_gap_frames.py`, `bm_test_v2.py` – `split_factor_after`), skrypty filtra (`broad_test`, `fm_test`, `kompozyt_test`, `momentum_all`, `issuance_test`, `koszyk_kompozyt`, `ranking_v5`, `calibrate_momentum`), dokumenty opisujące dane i stan (HANDOFF.md, raport pokrycia, szkic prereg). Nie audytowano całego repo (ok. 100 skryptów).

## Wynik testów
- `python3 -I -m unittest discover -s tests`: 97 testów OK (w tym 6 nowych w `tests/test_features.py`) [PRZETESTOWANE].
- `pipeline_freeze.py --check`: OK [PRZETESTOWANE].

## Naprawione w tym audycie
1. **Cena nominalna (błąd w cechach, naprawiony 16.12).** `cena_cze` była ceną skorygowaną o splity z Yahoo, nie nominalną. Przykład AAPL, czerwiec 2020: 91,2 zamiast 364,8 [PRZETESTOWANE]. Po poprawce 4 292 z 38 767 wierszy zmienia stronę progu 5 USD [PRZETESTOWANE].
2. **Dokumentacja nieaktualna:** raport pokrycia (twierdził, że cena nie jest korygowana i że PP&E/dług nie są pobrane), HANDOFF (liczba plików, krok z wolumenem), szkic prereg (twierdził, że kz_index niemożliwy z braku dywidend i gotówki – te dane są w cache za 17 lat [PRZETESTOWANE]). Poprawione.
3. **Nagłówek i komentarz w `build_features_6.py`** mówiły, że PP&E i dług brakuje. Poprawione.

## Otwarte ustalenia (nie naprawiane — wymagają decyzji lub zmiany zamrożonego potoku)
1. **[NAPRAWIONE 16.12, pipeline-v19, commit aa26d93] Rozjazd 30 czerwca (zamrożony kod).** Poprawka objęła też wywołania z dniem 28 (342 splity w ostatnich 3 dniach miesiąca). Opis pierwotny: `bm_test_v2.split_factor_after(splits, fy, 6, 30)` liczy jako „późniejsze” splity z 30 czerwca (`ts > 30.06 00:00`). Czerwcowy close jest już po takim splicie, więc splity z 30.06 nie powinny być mnożone. `build_features_6` i nowy test postępują poprawnie. W cache jest 11 splitów z 30 czerwca [PRZETESTOWANE]. Wpływ na wyniki zamrożonych testów: nieoszacowany (zależy, ile z nich wpada w formowanie czerwiec). Poprawka = zmiana pliku z `FROZEN` → testy + ponowne zamrożenie + sprawdzenie, czy wyniki zmieniają się istotnie.
2. **Ticker z `sec_meta.json` (przeżywalność i zmiany tickera).** Ceny mapowane po bieżącym tickerze. Ryzyko: ponowne użycie tickera przez inną spółkę lub zmiana tickera, czyli cena z Yahoo nie odpowiada CIK. Nie sprawdzono liczby takich przypadków [NIEZWERYFIKOWANE].
3. **`rama()` bierze pierwszy wiersz (`setdefault`) dla każdego CIK.** Dla akcji (`CommonStockSharesOutstanding`) i innych ramek nie sprawdzono, czy pierwszy wiersz jest właściwą wartością na koniec roku (np. klasa akcji). Dane frames zwykle mają jeden fakt na podmiot i okres, ale nie zweryfikowano [NIEZWERYFIKOWANE].
4. **`filters.wybierz()` i wartości `None`.** Jeśli kandydat ma wolumen `None`, `np.percentile` lub porównanie zwróci błąd. Obecne wywołania nie przekazują `None`, bo wolumen pochodzi z DataFrame [ZAŁOŻENIE]; nie ma testu na ten przypadek.
5. **Kapitał własny — KOREKTA (16.12, później):** wcześniej napisałem, że StockholdersEquity nie ma w cache. To błąd: jest 21 ramek `StockholdersEquity_<y>.json` (2005–2025) [PRZETESTOWANE: ls]. Otwarte zostaje tylko: brak DebtCurrent w 47 914 z 51 807 wierszy: brak danej nie może być traktowany jako 0 bez decyzji (reguła „brak danej = nie wiem”).
6. **Manifest SHA-256 (`data/cache/2026-12-15/sec_gap_frames_manifest.json`)** nie obejmuje 51 nowych plików (PP&E, dług). Nie zaktualizowano.
7. **[ZAMKNIĘTE] Surowe JSON-y SEC (51 plików)** zacommitowane 16.12 (commit 834aaec, 17 MB).

## Co sprawdzono i jest zgodne
- Pozostałe skrypty filtra liczą cenę nominalną przez `v2.split_factor_after` (zgodnie z założeniem; tylko punkt 1 wyżej rozjeżdża się na 30 czerwca).
- Wartości w raporcie pokrycia po aktualizacji zgadzają się z `data/features/pokrycie.json` [PRZETESTOWANE].
- Liczba wierszy 51 807 i pokrycie sale_gr1, ebit_sale, o_score, z_score, niq_su zgadzają się z HANDOFF [PRZETESTOWANE].
