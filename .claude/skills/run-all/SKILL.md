---
name: run-all
description: Pełne odświeżenie rankingu półprzewodników (informacyjnie — model nie ma potwierdzonego czynnika, patrz CLAUDE.md) z H5 subagentami, zapisem do dziennika forward-log i Red-Teamem. Użyj automatycznie, gdy użytkownik prosi o pełny skan, odświeżenie rankingu lub nowe okazje. NIE używaj przy pytaniu o jedną spółkę lub teorię.
---
0. Najpierw przeczytaj sekcję „Model” w CLAUDE.md: jeśli brak potwierdzonego czynnika, raport ma to napisać w pierwszym zdaniu, a ranking jest tylko informacyjny.
1. Jeśli brak `data/cache/<dziś>/broad_px.pkl`: `python3 scripts/factor_tests_broad.py` (odświeża ceny uniwersum EDGAR). Potem ranking: `python3 scripts/model_v4_today.py` (wynik `data/model_v4_today.json`; v3 tylko porównawczo; wyjście do `/tmp/run.log`, w czacie `tail -n 25`). Stara matryca D4 (`screen_semis.py`) nie ma przewagi w backteście (IC −0,02) — nie używaj jej do rankingu.
2. Weź górny kwintyl v4 (płynność; tylko informacyjnie — wycofany jako sygnał po red-teamie). Stres (Altman < 1,81 / DN/EBITDA > 3), H1/H2/Beneish = flagi ryzyka, nie bramki. Zawsze porównaj z SMH i „nie robić nic”.
3. Dla top 10 odpal równolegle agentów `h5-analyst` (po 3–4 spółki na agenta). H5 = WETO lub brak weta; to jedyna bramka jakościowa.
4. Zapisz ranking do dziennika: `python3 scripts/forward_log.py save data/model_v4_today.json` (nie nadpisuje istniejących wpisów) i rozlicz stare: `python3 scripts/forward_log.py settle`.
5. Jeśli ranking koliduje z koszykiem strat, uruchom skill `tax-rotation`.
6. Raport `reports/YYYY-MM-DD-ranking-v4.md`: tabela górnego kwintyla (ADV20, flagi, H5) + porównanie z SMH, opcja „nie robić nic”, sloty z 7 000 USD, wariant +10 000 PLN, wyniki rozliczonych wpisów forward-log. Na końcu Red-Team (skill `red-team`, max 200 słów).
7. Commit `data/`, `reports/` na bieżący branch; w czacie zwięzłe podsumowanie.
