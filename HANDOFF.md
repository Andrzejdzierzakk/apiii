# HANDOFF 2026-12-15 (zamknięcie etapu: kompozyt 10 cech, poziom spółek)
Repo `Andrzejdzierzakk/apiii`, gałąź `claude/nifty-noether-zabnb5` (bez PR bez prośby). Najpierw CLAUDE.md, potem ten plik.

## 1. Data i reżim
- 15.12.2026. Brak potwierdzonego czynnika. Najwyższy nr próby w rejestrze: #54 (diagnostyczny JKP).
- Punkty odniesienia: „nie robić nic", SMH. Rotacja podatkowa wstrzymana (prośba użytkownika).
- Agenci zawsze `model: haiku`. `pipeline_freeze.py --check` = OK.
- Użytkownik prosi o krótkie odpowiedzi (oszczędność tokenów).

## 2. Policzone i zacommitowane
- Diagnostyka JKP (#54, NIE dowód): `scripts/kompozyt_jkp_diag.py`, `data/kompozyt_jkp_diag.json`, `reports/2026-12-15-kompozyt-jkp-diag.md`. World_ex_US 2005–2025: średnia 0,126 pp/mies., bootstrap 0,066–0,191, MDE 0,16 (wynik poniżej), kontrola ret_12_1 0,49.
- Szkic specyfikacji głównej (NIE zarejestrowany): `reports/2026-12-15-prereg-spec-glowna-szkic.md`.
- Dane SEC (ramki XBRL 2009–2025, 323 pliki = 272 z commita b04810f + 51 dodanych 16.12: PP&E, LongTermDebt, DebtCurrent; 51 NIE w git): `scripts/fetch_sec_gap_frames.py`, manifest `data/cache/2026-12-15/sec_gap_frames_manifest.json` (NIE zaktualizowany o 51 nowych).
- 16.12: cena_cze = NOMINALNA (close x późniejsze splity; Yahoo close/volume są skorygowane o splity). Dodano `dolar_vol_m`, `cena_adj_cze`, `ppe`, `ltd`, `dcur` w `firm_year_features.csv`. Commit 7a9d4cc.
- Cechy na poziomie spółek (9 z 10): `scripts/build_features_6.py` → `data/features/firm_year_features.csv` (51 807 wierszy firma-rok), `data/features/pokrycie.json`, `reports/2026-12-15-cechy-6-pokrycie.md`.
- Pokrycie: sale_gr1 19 167; ebit_sale 18 418; o_score 15 993; z_score 6 832; niq_su 9 291; kz_index 211 (ZBUDOWANY 16.12; `reports/2026-12-16-kz-index.md`; wąskie gardło DebtCurrent).
- Starsze: `scripts/run_monthly.py` (bez harmonogramu), `tax_rotation.py`, `portfolio_risk.py` (lista `dozwolone_do_sprzedazy` PUSTA), skanery `titanic_screen*.py` (v1 jedyny do forward-logu; v2–v4 nie do decyzji).

## 3. Ślepe zaułki / niedziałające źródła
- `scripts/titanic_test.py`: WSTRZYMANY (błąd przeżycia: uniwersum bez zdelistowanych). Nie uruchamiać.
- JKP: URL tylko z nawiasami `%5B…%5D` (bez nawiasów 404). `all_themes` to tematy, nie cechy.
- SEC Archives XML (Form 4): 403 bez kontaktu w User-Agent. openinsider.com: 503.
- Hosty IR zablokowane (DNS): pr.tsmc.com, prnewswire, globenewswire, news.skhynix.com, ir.appliedmaterials.com, investor.wdc.com, spglobal.com, msci.com.
- Ramki kwartalne Q4 w XBRL są niepełne (ok. połowy firm): liczyć Q4 jako FY − (Q1..Q3), tylko przy pełnych czterech.
- Do 9 różnic r/r potrzeba 13 kwartałów (okno 12 dawało zera; naprawione przez 4 lata historii).

## 4. Otwarte pytania / blokery
- kz_index ZBUDOWANY 16.12 (211 wierszy; wymaga winsoryzacji; decyzja: (a) dopobrać tagi długu z nową pre-rejestracją albo (b) zamknąć kz). Wcześniej: PP&E i dług pobrane (16.12), kapitał własny JEST w cache (`StockholdersEquity_<y>.json`, 2005–2025; korekta 16.12: wcześniejszy wpis „brak equity” był błędny). Otwarte: DebtCurrent tylko w 3 893 z 51 807 wierszy (brak ≠ 0 bez decyzji). Decyzja: zbudować kz albo wykluczyć jawnie w prereg. DECYZJA UŻYTKOWNIKA 16.12: brak DebtCurrent = wiersz wykluczony z kz_index (nie 0). Skutek: dane wejściowe kz w najwyżej 2 028 wierszach (54–156 spółek/rok przed filtrem) [PRZETESTOWANE]; kz praktycznie marginalny, specyfikacja główna opisywana jako 9 cech + kz pomocniczo.
- Filtr główny (`scripts/filters.py`: cena ≥5 USD, płynność ≥20. pct): wolumen dołączony (`dolar_vol_m`), filtr NIE zastosowany do wierszy CSV.
- Rozjazd (audyt 16.12): `bm_test_v2.split_factor_after(…, fy, 6, 30)` liczy splity z 30 czerwca jako „późniejsze” (11 takich splitów w cache). `build_features_6` nie (poprawnie). Zamrożony kod: poprawka = zmiana potoku (testy + ponowne zamrożenie).
- Przeżywalność: uniwersum = spółki z tickerem w Yahoo dziś. Opisać w prereg.
- Kontakt User-Agent SEC do Form 4: użytkownik NIE zatwierdził (dane osobiste). Nie wysyłać.
- Lista `dozwolone_do_sprzedazy` i harmonogram `run_monthly.py`: decyzje użytkownika.

## 5. Pierwszy krok w nowej sesji
1. `python3 -I scripts/pipeline_freeze.py --check` (musi być OK).
2. Zapytać użytkownika, czy pobrać PP&E i dług oraz dołączyć wolumen do filtra. Użytkownik na razie: „nie teraz", czekać na potwierdzenie.
3. Wolumen: ZROBIONE 16.12. Dalej: filtr główny na wierszach → kz_index (decyzja a/b) → prereg specyfikacji głównej (MDE z `scripts/mde.py`, kryterium, liczba cech) → red-team (skill `red-team`) → dopiero test.
