---
name: factor-lab
description: Rygorystyczny test nowego czynnika lub zmiany modelu bez przeuczenia - pre-rejestracja, placebo, poprawka Holma, korekta o betę, holdout. Użyj automatycznie, gdy użytkownik proponuje nowy czynnik, filtr, wagę, bramkę lub chce poprawić skuteczność modelu.
---
Czynnik/zmiana: $ARGUMENTS

1. PRZED jakimkolwiek wynikiem: `python3 scripts/prereg.py <nazwa> "<definicja>" <+1|-1> "<literatura>"`, potem commit pliku z `data/prereg/`. Kierunek z literatury/ekonomii, nie z danych. Nie zmieniaj definicji po zobaczeniu wyniku (nowa wersja = nowa próba).
2. Test: dodaj czynnik do `FACTORS` w `scripts/factor_tests_broad.py` (uniwersum EDGAR SIC, point-in-time po dacie złożenia, od 2016) i uruchom; wynik do `/tmp/run.log`, w czacie `tail -n 25`.
3. Werdykt DZIAŁA tylko gdy (bootstrap blokami 2 kwartałów, wbudowany w `test_factor`) ORAZ `robust()` z `factor_tests_broad.py` przechodzi: spread dodatni i istotny (p < 0,10) po wyłączeniu 5 spółek o największym wkładzie i po wyłączeniu najlepszego roku, kwintyle monotoniczne; oraz: Holm p < 0,10 w dev 2016–2024 (liczba prób = wszystkie pliki w `data/prereg/`), ten sam znak po korekcie o betę SMH, ten sam znak w holdoucie 2025+, i spread top-kwintyl przebija placebo (`placebo()` z `scripts/gates_and_models.py`: tasowanie wyniku w obrębie daty, p < 0,05). Inaczej „NIE DZIAŁA” — czynnik nie wchodzi do modelu.
4. Czynnik DZIAŁA → wchodzi do modelu jako kolejny wpis forward-log (`model` = nowa nazwa), stary model loguj równolegle, dopóki nowy nie wygra na ≥ 6 rozliczonych wpisach.
5. Skill `red-team` w trybie backtestu na skrypcie + wyniku. Raport `reports/YYYY-MM-DD-czynnik-<nazwa>.md`, commit.
