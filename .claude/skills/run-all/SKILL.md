---
name: run-all
description: Pełny skan rynku półprzewodników wg matrycy (skrypt Pythona + subagenci jakościowi + raport F + Red-Team). Użyj automatycznie, gdy użytkownik prosi o pełny skan, odświeżenie rankingu, znalezienie nowych okazji na podstawie matryca.txt lub aktualizację raportu. NIE używaj przy drobnych pytaniach o jedną spółkę lub samą teorię.
---
1. Uruchom `python scripts/screen_semis.py`. Jeśli brakuje krytycznych danych dla jakiejś spółki, zastosuj Workaround-First (alternatywne źródło lub wyliczenie z surowych sprawozdań); dopiero gdy obejścia zawiodą, wypisz listę braków i nie zgaduj.
2. Przeczytaj WYŁĄCZNIE `matryca.txt`, `config/portfolio.yaml` oraz `data/screen_summary.md` (i `data/screen_latest.json` tylko dla kandydatów przechodzących bramki ilościowe lub top 5 watchlisty w reżimie B/C).
3. Dla tych spółek odpal równolegle subagentów (sonnet), którzy sprawdzą: H5 (8-K, komunikaty, newsy z 20 sesji), D4.3 (rewizje prognoz zysków po spadku) oraz D4.6 (zakupy insiderów kod P w EDGAR/OpenInsider, bez typu G; dla spółek spoza USA bez Form 4 ustaw N/A i przeskaluj wagi).
4. Przelicz finalną punktację D4 (0–100) skryptem Pythona i wyłoń Ranking A (spółki spoza `config/portfolio.yaml`) oraz Ranking B (całe uniwersum z limitem 15% na spółkę).
5. Zapisz pełny raport w formacie Części F do `reports/YYYY-MM-DD-okazje.md` (z opcją „nie robić nic”, sekcją F.6, slotami z 7 000 USD, wariantem +10 000 PLN za 2 tyg. oraz planem rotacji pod ~10 526 PLN straty na XTB).
6. Odpal izolowanego subagenta (opus) z samym `reports/YYYY-MM-DD-okazje.md` i `config/portfolio.yaml` (max 200 słów Red-Teamu) i dopisz wynik na końcu raportu.
7. Zacommituj `data/` i `reports/` na bieżący branch, a w czacie wypisz zwięzłe podsumowanie.
