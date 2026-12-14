---
name: red-team
description: Izolowany, bezlitosny audyt ruchu giełdowego, rotacji, tezy inwestycyjnej LUB wyniku backtestu przez świeżego subagenta (bez historii rozmowy). Użyj automatycznie, gdy użytkownik rozważa wejście, rotację pod Belkę, zmianę w portfelu, nowy czynnik modelu lub prosi o sprawdzenie słabych punktów.
---
Red-team dla: $ARGUMENTS

1. Odpal osobnego subagenta (opus) z WYŁĄCZNIE: `config/portfolio.yaml` + czysty opis ruchu, ALBO (dla backtestu) skrypt testu + plik wyników JSON. Bez historii rozmowy.
2. Ruch: załóż bolesną stratę za 3–6 miesięcy. Backtest: załóż, że wynik jest fałszywy.
3. Max 200 słów, 4 punkty:
   - 3 najgroźniejsze mechanizmy awarii (dla backtestu obowiązkowo sprawdź: patrzenie w przyszłość — daty złożenia vs daty zdarzeń; przeżywalność uniwersum; liczbę prób vs poprawkę; nakładanie okien),
   - ukryte założenia bez dowodów,
   - brakujące dane,
   - najtańszy test lub warunek unieważnienia (Kill-Switch).
