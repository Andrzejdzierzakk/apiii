---
description: Pełny przebieg skanera: dane z Pythona -> subagenci jakościowi -> raport F -> Red-Team
disable-model-invocation: true
---
1. Uruchom `python scripts/screen_semis.py`. Jeśli brakuje krytycznych danych dla jakiejś spółki, wypisz listę braków i nie zgaduj.
2. Przeczytaj WYŁĄCZNIE `matryca.txt`, `config/portfolio.yaml` oraz `data/screen_summary.md` (i `data/screen_latest.json` tylko dla kandydatów przechodzących bramki ilościowe lub top 5 watchlisty w reżimie B/C).
3. Dla tych spółek odpal równolegle subagentów (sonnet), którzy sprawdzą: H5 (8-K, komunikaty, newsy z 20 sesji), D4.3 (rewizje prognoz zysków po spadku) oraz D4.6 (zakupy insiderów kod P w EDGAR/OpenInsider, bez typu G; dla spółek spoza USA bez Form 4 ustaw N/A i przeskaluj wagi).
4. Przelicz finalną punktację D4 (0–100) skryptem Pythona i wyłoń dwa niezależne rankingi pod kątem potencjału odbicia:
   - Ranking A: najlepsze spółki z uniwersum, których NIE MA jeszcze w `config/portfolio.yaml` (czysty wybór bez kolizji z limitem 15% i bez ryzyka wash-sale).
   - Ranking B: najlepsze spółki z całego uniwersum (18 z D1 + ASM + 000660.KS) po odfiltrowaniu tych, które przekroczyłyby 15% udziału w portfelu.
5. Zapisz pełny raport w formacie Części F do `reports/YYYY-MM-DD-okazje.md` (z opcją „nie robić nic”, sekcją F.6, wyliczeniem slotu z 7 000 USD, wariantem dopłaty +10 000 PLN za 2 tygodnie oraz konkretnym planem rotacji pod tax-loss harvesting ~10 526 PLN straty na XTB).
6. Odpal izolowanego subagenta (opus), przekazując mu TYLKO `reports/YYYY-MM-DD-okazje.md` i `config/portfolio.yaml` — ma w max 200 słowach wypisać błędy metodologiczne, ukryte założenia i najgroźniejszy scenariusz porażki przy obecnej 60.19% koncentracji w semi. Dopisz to jako sekcję Red-Team na końcu raportu.
7. Zacommituj `data/` i `reports/` na bieżący branch, a w czacie wypisz zwięzłe podsumowanie (reżim, tabela zbiorcza, Ranking A i B, koszyk strat pod Belkę + wnioski Red-Teamu).
