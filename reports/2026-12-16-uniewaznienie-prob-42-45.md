# Unieważnienie prób #42 (bm_v3_pit) i #45 (bm_broad_filtr_glowny)

Data: 16.12.2026. Decyzja użytkownika po regresji po v19 (`reports/2026-12-16-regresja-po-v19.md`).

## Powód [PRZETESTOWANE]
Bramka `prereg_gate` odrzuca oba testy: parametry skryptu różnią się od pre-rejestracji.
- #42 `bm_v3_pit` (pipeline v3): prereg nie zawiera kluczy `test`, `warianty`, `filtr_glowny`, które ma skrypt.
- #45 `bm_broad_filtr_glowny` (v7): prereg nie zawiera `placebo`, `werdykt`, `wykluczenia`, `moc` w pełnej postaci, które ma skrypt.
Skrypty zmieniono po rejestracji, a więc testy nie były wykonywane zgodnie z pre-rejestracją.

## Skutek
- **Wyniki #42 i #45 są nieważne**: nie wchodzą do wniosków ani do żadnego werdyktu.
- **Pre-rejestracje nie zostały zmienione** (pliki w `data/prereg/` pozostają jak były, zacommitowane).
- **Liczba prób N nie zmienia się**: obie próby pozostają w rejestrze i w liczniku (55). Korekta na wielokrotne testy wymaga pełnej liczby prób, także unieważnionych. Wpis w `data/trial_registry.json` ma uwagę „UNIEWAŻNIONA”.
- **Nieoznaczone pliki wynikowe:** `data/regresja_post_v19/bm_v3_pit_results.json` i `broad45_results.json` NIE pochodzą z #42/#45. Są kopiami globalnych plików wynikowych z poprzednich uruchomień innych prób i nie da się ich przypisać. Nie traktować ich jako wyników #42/#45.

## Co z tego wynika dla wniosków
- Żaden wynik „bm_v3_pit” ani „bm_broad_filtr_glowny” (v7) nie jest dowodem. Wyniki tych wariantów, które przeszły bramkę (#43 `bm_v3_filtr_glowny`, #46 `bm_broad_filtr_glowny_v2`), pozostają ważne zgodnie z ich pre-rejestracjami.
- Jeśli w przyszłości te warianty mają być ponownie zbadane, trzeba je zarejestrować jako nowe próby z aktualnymi parametrami (koszt: +2 do N).
