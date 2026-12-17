# HANDOFF 2026-12-17 (zamknięcie wątku kz; nowy plan)
Repo `Andrzejdzierzakk/apiii`, gałąź `claude/kind-maxwell-8nrvq0` (bez PR bez prośby). Najpierw CLAUDE.md, potem ten plik, potem `reports/2026-12-17-plan-nowa-droga.md`.

## 1. Data i reżim
- 17.12.2026. Brak potwierdzonego czynnika (64 próby, 0 po Holmie). Najwyższy nr próby: #64 (kz, NIEROZSTRZYGNIĘTE).
- Punkty odniesienia: „nie robić nic”, SMH. Rotacja podatkowa wstrzymana (prośba użytkownika).
- Agenci zawsze `model: haiku`. Zamrożenie: pipeline-v30 (`python3 -I scripts/pipeline_freeze.py --check` musi dać OK).
- Użytkownik prosi o krótkie odpowiedzi.

## 2. Co zrobione i zacommitowane
- Poprawka `boot.py`: bootstrap centrowany pod H0 (pipeline-v24). Stare wyniki mają niecentrowane `boot_p` — lista w planie, sekcja 6.
- kz (Kaplan-Zingales) z PIT: `scripts/fetch_companyfacts.py` (cache 1,2 GB poza gitem, `.gitignore`), `scripts/build_kz_pit.py` → `data/features/kz_pit.csv`, test `scripts/kz_test.py`. Wynik #64: +0,07 pp/mies., t 0,33, p_boot 0,72, MDE 2,96 (`reports/2026-12-17-czynnik-kz-v9.md`). Wątek zamknięty.
- Top-10 sprzed pół roku (#55, holdout 2025+ zużyty): `reports/2026-12-16-czynnik-top10-pol-roku.md`.
- Poprawka splitów (v19), unieważnione #42 i #45, regresja po v19: `reports/2026-12-16-*`.
- Pliki w zamrożeniu obejmują teraz kz_test, build_kz_pit, fetch_companyfacts, build_features_6.

## 3. Ślepe zaułki
- Własne dane SEC dla czynników o małym priorze: kosztowne (9 preregów kz), wynik nierozstrzygający (MDE 2,96 vs efekt 0,2–0,5).
- Ramki CY SEC nie mają daty `filed`; PIT wymaga `companyfacts`.
- `scripts/titanic_test.py` WSTRZYMANY (błąd przeżycia). JKP: URL tylko z `%5B…%5D`.
- SEC Form 4: 403 bez kontaktu w UA (użytkownik NIE zatwierdził danych osobistych). Hosty IR zablokowane (DNS).

## 4. Otwarte decyzje użytkownika
- Wznowić rotację podatkową? Lista `dozwolone_do_sprzedazy` PUSTA.
- Przeliczyć stare wyniki regresją po v24 (plan, sekcja 6)?
- JKP wg bramki mocy (MDE ≤ 0,5 pp/mies.) albo koniec szukania czynników.

## 5. Pierwszy krok w nowej sesji
1. `python3 -I scripts/pipeline_freeze.py --check` (OK).
2. Zapytać o decyzje z sekcji 4. Żadnego nowego testu bez bramki mocy (`scripts/mde.py`).


## Aktualizacja 17.12 (wieczór)
- Regresja po v24: `reports/2026-12-17-regresja-po-v24.md` (0 zmian werdyktów).
- Dodano `scripts/power_gate.py` + test; reguła w CLAUDE.md. Usunięto 9 skryptów (`docs/usuniete.md`).
- Rotacja podatkowa przeliczona (`data/tax_rotation.json`): top bez flag = LRCX, AMAT, ASM, ASML, 000660.KS (XTB_EUR), GOOGL (XTB_PLN) → strata 10 683 PLN vs cel 10 526 [PRZETESTOWANE, NBP 17.12; termin/kurs PIT-8C NIEZWERYFIKOWANE]. Brak nowej próby czynnika uzasadnionej.
