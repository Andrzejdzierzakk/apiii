---
name: verify
description: Twardy audyt antyhalucynacyjny liczb, obliczeń podatku Belki, limitu 15% i twierdzeń o spółkach. Użyj automatycznie przed podaniem finalnej rekomendacji/planu transakcji z nowymi wyliczeniami, gdy użytkownik wątpi w liczbę lub prosi o sprawdzenie raportu. NIE używaj przy zwykłej dyskusji koncepcyjnej bez liczb.
---
Zweryfikuj bieżący raport, obliczenia lub tezę: $ARGUMENTS

1. Sprawdź KAŻDĄ kluczową liczbę, cenę, limit 15% na pojedynczą spółkę, wyliczenie straty/podatku Belki (19%) oraz zależność bezpośrednio w plikach `data/`, `config/portfolio.yaml` lub uruchamiając krótki skrypt Pythona.
2. Zwróć zwięzłą tabelę: `Twierdzenie / Liczba` | `Status (POTWIERDZONE / BŁĄD / BRAK DOWODU)` | `Dowód (plik:linia lub wynik z Pythona)`.
3. Dla każdej pozycji ze statusem BŁĄD lub BRAK DOWODU wskaż minimalną poprawkę, nie ukrywaj luk.
