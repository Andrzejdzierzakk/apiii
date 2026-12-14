---
name: compound
description: Zapisuje wykryte blokady API, pułapki w danych i działające obejścia (workarounds) do docs/learnings.md (nie do CLAUDE.md, który ładuje się w każdej turze). Użyj automatycznie po zakończeniu zadania, w którym trzeba było obejść błąd API, zmapować ticker lub naprawić nietrywialny błąd skryptu, aby kolejne sesje nie powtarzały tej samej pracy.
---
Przejrzyj problemy techniczne, limity API i działające obejścia z tej sesji: $ARGUMENTS

1. Wyłuskaj 1–3 trwałe reguły oszczędzające tokeny w przyszłych sesjach (działające źródła danych, poprawne mapowanie tickerów, pułapki API).
2. Dopisz te 1–3 linijki do `docs/learnings.md` (utwórz plik, jeśli brak). NIE dopisuj do `CLAUDE.md`: ładuje się w każdej turze. Do `CLAUDE.md` wolno dodać najwyżej jedną linię odsyłacza.
3. Zacommituj jako "chore: compound session learnings into docs/learnings.md" i krótko potwierdź, co dodano.
