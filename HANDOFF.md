# HANDOFF 2026-12-18
Repo `Andrzejdzierzakk/apiii`, gałąź `claude/kind-maxwell-8nrvq0` (bez PR bez prośby). Czytaj: CLAUDE.md → ten plik → `reports/2026-12-17-plan-nowa-droga.md`.

## 1. Data i reżim
- 18.12.2026. Brak potwierdzonego czynnika: 64 próby, 0 po Holmie; ostatnia #64 (kz) NIEROZSTRZYGNIĘTE [PRZETESTOWANE].
- Punkty odniesienia: „nie robić nic”, SMH. Agenci zawsze `model: haiku`. Odpowiedzi krótkie.
- Zamrożenie pipeline-v30: `python3 -I scripts/pipeline_freeze.py --check` = OK. Testy: 110 OK.

## 2. Zrobione i zacommitowane
- Plan nowej drogi: `reports/2026-12-17-plan-nowa-droga.md` (diagnoza mocy, reguły zakończenia).
- Regresja po v24 (bootstrap centrowany): `reports/2026-12-17-regresja-po-v24.md`, wyniki `data/regresja_post_v24/`; 0 zmian werdyktów.
- Bramka mocy: `scripts/power_gate.py` + `tests/test_power_gate.py`; reguła w CLAUDE.md (kod 3 = nie testować; max 2 próby/mies.).
- kz zamknięty (#64: +0,07 pp/mies., t 0,33, MDE 2,96): `reports/2026-12-17-czynnik-kz-v9.md`; skrypty kz zostają jako dowód.
- Sprzątanie: usunięto 16 skryptów, lista i odzysk w `docs/usuniete.md`. Zostały `ranking_v5` (run_monthly), `model_v4_today` (forward_log).
- Rotacja podatkowa (`data/tax_rotation.json`, NBP 17.12): LRCX, AMAT, ASM, ASML, 000660.KS (XTB_EUR) + GOOGL (XTB_PLN) = strata 10 683 PLN vs cel 10 526, bez flag [PRZETESTOWANE]; kolejne kombinacje z NVDA mają flagę GAAR. Termin rozrachunku i kurs PIT-8C [NIEZWERYFIKOWANE].
- Forward-log: 1. wpis 2026-12-11 → rozliczenie 2027-03-11.

- 18.12: widok semi v5 (`reports/2026-12-18-semi-kandydaci-i-odrzucone.md`), stopy bazowe i strategia ≥55% (`reports/2026-12-18-strategia-55.md`): SMH 68% okien 6-mies. na plus, pojedyncza spółka 54%, bije SMH 40% [PRZETESTOWANE].

- 18.12: przegląd pozycji bez luk (`reports/2026-12-18-przeglad-pozycji.md`, `scripts/holdings_v5_ext.py`); KLAC bez weta (rejestr SEC); kwoty opcja 1: `scripts/plan_ai.py`. Najsłabsze w silniku: AVGO, AMZN, GOOGL.

- 18.12: OSINT AVGO/AMZN/GOOGL (`reports/2026-12-18-osint-avgo-amzn-googl.md`): brak weta; v5 AVGO po 10-K FY2026 = 64 pct (było 49). Optymalizacja ruchów: `reports/2026-12-18-optymalizacja-ruchow.md` — rotacja = odroczenie podatku, przewaga ruchów 60–240 PLN (A: 1 599 PLN przy trwałej oszczędności).

## 3. Ślepe zaułki
- Własne dane SEC dla czynników o małym priorze: kosztowne, MDE 2,96 vs efekt 0,2–0,5.
- Ramki CY SEC bez daty `filed`; PIT tylko z `companyfacts`.
- `titanic_test` usunięty (błąd przeżycia). JKP: URL tylko z `%5B…%5D`.
- SEC Form 4: 403 bez kontaktu w UA (dane osobiste NIE zatwierdzone). Hosty IR zablokowane (DNS).

## 4. Otwarte
- Rotacja podatkowa WZNOWIONA 18.12 (zgoda użytkownika); wynik bez zmian vs 17.12; wykonanie transakcji po stronie użytkownika; `dozwolone_do_sprzedazy` nadal PUSTA.
- JKP (`data/cache/2026-12-15/jkp`, 86 plików): kandydat tylko po `power_gate.py` (600 mies., MDE 0,366 pp) i z mechanizmem; koniec szukania, jeśli brak t>3 w dwóch okresach.
- Żadna nowa próba czynnika nie jest obecnie uzasadniona.

## 5. Pierwszy krok
1. `python3 -I scripts/pipeline_freeze.py --check`.
2. Zapytać o rotację podatkową (termin XTB przed końcem 2026) i o JKP; bez bramki mocy nic nie testować.

## 18.12.2026 — OSINT portfela i ocena końcowa
- `reports/2026-12-18-osint-portfel.md`: H5/OSINT dla 15 pozycji (12 subagentów haiku), metryki z `scripts/portfolio_final.py` → `data/views/portfolio_final.json`.
- Weto H5: NVDA (śledztwo rady, wycofanie ICFR) = TAK; ASM, ASML, SK Hynix, V = nie wiem; reszta false.
- Do sprawdzenia przez użytkownika: wartość linii SK Hynix w XTB (config ≈7× niższy niż kurs KRX); FIFO ASM/TSM w XTB_PLN.
- Decyzja otwarta: wariant ruchów (nie robić nic / sub-konta / zmniejszenie NVDA+ASM / pełny cel podatkowy). `dozwolone_do_sprzedazy` nadal puste.
