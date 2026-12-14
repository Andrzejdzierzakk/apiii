---
name: verify
description: Twardy audyt antyhalucynacyjny liczb, obliczeń Belki/koszyka strat i twierdzeń o spółkach w raporcie lub odpowiedzi. Użyj automatycznie przed podaniem finalnego planu transakcji z nowymi wyliczeniami, gdy użytkownik wątpi w liczbę lub prosi o sprawdzenie raportu. NIE używaj przy dyskusji koncepcyjnej bez liczb.
---
Zweryfikuj: $ARGUMENTS

1. Każdą kluczową liczbę (cena, strata, Belka 19%, pozycja w rankingu v3, wynik backtestu) porównaj z plikiem źródłowym w `data/*.json` lub `config/portfolio.yaml` (krótki skrypt Pythona, nie czytaj całych JSON-ów do czatu). Limitów koncentracji (15% / próg AI) NIE sprawdzaj — od 14.12.2026 użytkownik ich nie stosuje.
2. Sprawdź tagi: liczba z backtestu/skryptu = `[PRZETESTOWANE]`, z dokumentu = `[CYTOWANE]` ze źródłem, reszta `[ZAŁOŻENIE]`/`[NIEZWERYFIKOWANE]`. Brak tagu = BŁĄD.
3. Sprawdź twierdzenia o przewadze modelu: czy wynik pochodzi z holdoutu/dziennika `data/forward_log/`, czy tylko z próby uczącej (wtedy oznacz jako „historyczne, nie dowód”).
4. Zwróć tabelę `Twierdzenie | Status (POTWIERDZONE / BŁĄD / BRAK DOWODU) | Dowód (plik:klucz lub wynik)` i minimalną poprawkę dla każdego BŁĘDU/BRAKU.
