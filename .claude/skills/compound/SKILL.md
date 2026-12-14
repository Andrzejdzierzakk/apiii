---
name: compound
description: Zapisuje wykryte blokady API, pułapki w danych i działające obejścia (workarounds) do CLAUDE.md. Użyj automatycznie po zakończeniu zadania, w którym trzeba było obejść błąd API, zmapować ticker lub naprawić nietrywialny błąd skryptu, aby kolejne sesje nie powtarzały tej samej pracy.
---
Przejrzyj problemy techniczne, limity API i działające obejścia z tej sesji: $ARGUMENTS

1. Wyłuskaj 1–3 trwałe reguły oszczędzające tokeny w przyszłych sesjach (działające źródła danych, poprawne mapowanie tickerów, pułapki API).
2. Dopisz te 1–3 linijki do `CLAUDE.md`, pilnując limitu max 100 linii dla całego pliku.
3. Zacommituj jako "chore: compound session learnings into CLAUDE.md" i krótko potwierdź, co dodano.
