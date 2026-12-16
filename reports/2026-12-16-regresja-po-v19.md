# Regresja po pipeline-v19 (poprawka split_factor_after): dzień 1 planu

Data: 16.12.2026. Plan: `reports/2026-12-16-strategia-najblizsze-dni.md`, dzień 1. Próby: 0 nowych.
Potok: pipeline-v19 → po wyjątkach zgodności v23. Wyjątki (`pipeline_freeze.py --zgodna-z`): v3, v6, v7, v16, każdy z powodem „zmiana kodu bez zmiany definicji testu, rdzeń bez zmian”. Rdzeń (`filters`, `boot`, `mde`, `prereg*`, `trial_registry`) nietknięty.

## Wynik [PRZETESTOWANE]

| Prereg | Test | Werdykt przed | Werdykt po | Zmiana liczb |
|---|---|---|---|---|
| #50 kompozyt_fm (v17) | kompozyt_test | NIEROZSTRZYGNIĘTE | NIEROZSTRZYGNIĘTE | max ~0,01 pp (bayes, bez filtra) |
| #49 fm_gpa (v16) | gpa_test | NIEROZSTRZYGNIĘTE | NIEROZSTRZYGNIĘTE | max ~0,005 (boot_p 0,070 → 0,070) |
| #47 fm_bm (v10) | fm_test | NIEROZSTRZYGNIĘTE | NIEROZSTRZYGNIĘTE | MDE filtr główny 1,13 → 1,20 pp/mies. |
| #48 momentum (v12) | momentum_all | NIEROZSTRZYGNIĘTE | NIEROZSTRZYGNIĘTE | ~0,01 pp |
| #44 issuance (v6) | issuance_test | (zapisany) | bez zmian w wynikach (0 różnic) | 0 |
| #43 bm_v3 (v6) | bm_test_v3 | (zapisany) | bez zmian w wariancie głównym | 0 w głównym |
| #46 bm_broad_v2 (v8) | broad_test | (zapisany) | bez zmian w wariancie głównym | 0 w głównym |

**Werdykty: 0 zmian w 7 testach.** Zmiany liczb są rzędu setnych pp/mies.

## Ustalenia (wymagają uwagi)
1. **Jedna zmiana przekroczyła próg 0,05 w wariancie diagnostycznym:** broad_test, bez filtra, 2008–2018, Q5−Q1: boot_p 0,0492 → 0,0522 [PRZETESTOWANE]. Wariant bez filtra jest tylko diagnostyczny, werdykt nie zmienia się, ale pokazuje, że p-wartości w pobliżu progu są wrażliwe na poprawkę splitów.
2. **Dwa testy nie przeszły bramki, bo ich parametry różnią się od pre-rejestracji** [PRZETESTOWANE, bramka]:
   - #42 `bm_v3_pit` (pipeline v3): prereg nie ma kluczy `test`, `warianty`, `filtr_glowny`; skrypt ma je od czasu rejestracji.
   - #45 `bm_broad_filtr_glowny` (v7): prereg nie ma `placebo`, `werdykt`, `wykluczenia` w pełnej postaci; skrypt je dodał po rejestracji.
   **Oznacza to, że te dwa wyniki zostały policzone skryptem o innych parametrach niż zarejestrowane.** Nie poprawiam pre-rejestracji wstecz. Te dwa wyniki nie mogą wejść do wniosków bez osobnego audytu. Do decyzji użytkownika: unieważnić je jako niezgodne z prereg czy zarejestrować ponownie jako nowe próby.
3. **Wyniki globalne są nadpisywane:** `bm_v3_results.json` i `broad_results.json` pochodzą z ostatniego uruchomienia w parze (#42/#43 i #45/#46). Porównanie dla tych plików jest odniesieniem warunkowym. Po poprawce skrypty nie zapisują już pełnych wyników per prereg (tylko `data/results/`).
4. **Notatka o pliku w korzeniu:** przy porządkowaniu uruchomień zablokowana została komenda usuwania `/status.txt` (poza repo). Nic nie usunięto; plik w korzeniu może pochodzić z błędnego pierwszego uruchomienia skryptu tła.

## Pliki
- `data/regresja_pre_v19/` — wyniki przed zmianą (punkt odniesienia).
- `data/regresja_post_v19/` — wyniki po zmianie.
- Zamrożenie: `data/pipeline_freeze.json` (v23, wyjątki zgodności w polu `zgodne_z`).

## Co dalej (dzień 2 planu)
Pomiar mocy przed testem (placebo, realne sd spreadu) i kz_index, zgodnie z planem. Nie uruchamiam nowych prób przed tym pomiarem.
