---
name: red-team
description: Izolowany, bezlitosny audyt konkretnego ruchu giełdowego, rotacji lub tezy inwestycyjnej przez świeżego subagenta (bez historii rozmowy). Użyj automatycznie, gdy użytkownik rozważa konkretne wejście, rotację pod Belkę, zmianę w portfelu lub prosi o sprawdzenie słabych punktów pomysłu.
---
Przeprowadź bezlitosny red-teaming dla ruchu/pomysłu: $ARGUMENTS

1. Odpal osobnego subagenta (model: opus), przekazując mu WYŁĄCZNIE `config/portfolio.yaml` oraz czysty opis rozważanego ruchu (bez historii naszej rozmowy).
2. Zadanie subagenta: załóż, że ten ruch skończył się bolesną stratą za 3–6 miesięcy (szczególnie przy >60% ekspozycji w półprzewodnikach).
3. Zwróć max 200 słów w 4 punktach:
   - 3 najgroźniejsze punkty awarii (konkretny mechanizm),
   - ukryte założenia bez twardych dowodów (confirmation bias),
   - czego brakuje w danych,
   - najtańszy test lub warunek unieważnienia (Kill-Switch), który obala tę tezę.
