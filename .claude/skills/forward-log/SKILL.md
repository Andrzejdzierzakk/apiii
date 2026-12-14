---
name: forward-log
description: Zapis rankingu modelu z datą i jego rozliczenie po 60 sesjach na prawdziwych przyszłych danych (top5/top10 vs mediana vs SMH vs nie robić nic). Użyj automatycznie po każdym nowym rankingu, gdy użytkownik pyta, czy model działa naprawdę, lub gdy odpala się zaplanowane rozliczenie.
---
1. Zapis: `python3 scripts/forward_log.py save` (bierze `data/model_v3_today.json`; istniejących wpisów NIE nadpisuje — zmiana modelu = nowy wpis z nową nazwą modelu).
2. Rozliczenie: `python3 scripts/forward_log.py settle > /tmp/run.log 2>&1; tail -n 25 /tmp/run.log`.
3. Interpretacja: jeden wpis to 1 obserwacja, nie dowód. Raportuj skumulowaną listę wpisów: ile razy top5 > mediana, średnia różnica, oraz porównanie z historycznym oczekiwaniem (+2,7 pp na 60 sesji, M1 rev_g, test 2016–26). Werdykt o przewadze dopiero przy ≥ 6 rozliczonych wpisach; wcześniej „za mało danych”.
4. Wynik do `reports/YYYY-MM-DD-rozliczenie-forward.md` (tagi `[PRZETESTOWANE]`), commit `data/forward_log/` i raportu.
