---
name: factor-lab
description: Rygorystyczny test nowego czynnika lub zmiany modelu bez przeuczenia - pre-rejestracja, placebo, poprawka Holma, korekta o betę, holdout. Użyj automatycznie, gdy użytkownik proponuje nowy czynnik, filtr, wagę, bramkę lub chce poprawić skuteczność modelu.
---
Czynnik/zmiana: $ARGUMENTS

Procedura zgodna z zamrożonym potokiem (od pipeline-v3, 15.12.2026). Reguły ogólne: CLAUDE.md; ocena wiarygodności: skill `quant-research`.

1. Przed testem: `python3 -I scripts/pipeline_freeze.py --check` (musi być OK) i `python3 -I -m unittest discover -s tests`.
2. Karta tezy: mechanizm, kierunek z literatury (nie z danych), falsyfikator, MDE (`scripts/mde.py`; test o MDE wyższym niż spodziewany efekt jest NIEROZSTRZYGAJĄCY).
3. Prereg: `python3 -I scripts/prereg.py <nazwa> "<definicja z filtrami, oknem, rebalansem>" <+1|-1> "<źródło>" "<kryterium sukcesu>" <MDE_pp_mies> '<parametry JSON>'`, potem commit pliku z `data/prereg/`. Każdy wariant (filtr, okno, definicja) = nowa próba w `data/trial_registry.json`.
4. Test uruchamiany przez bramkę `scripts/prereg_gate.py` (parametry testu muszą być identyczne z prereg, plik prereg zacommitowany, wersja potoku zgodna). Wynik zapisuje sha256 prereg.
5. Decyzja tylko wg kryterium z prereg: statystyka decyzyjna = średnia rocznych spreadów, bootstrap blokowy po latach (`scripts/boot.py`, p), próg t(df) i MDE w wynikach; Deflated Sharpe z N z rejestru (`scripts/deflate.py`); wynik bez kosztów nie jest wynikiem; <30 efektywnych obserwacji = nierozstrzygnięte; holdout 2025+ wolno użyć raz, na zamrożonej specyfikacji.
6. Nie zmieniaj definicji po wyniku. Brak efektu raportuj wyłącznie z MDE jako „nierozstrzygnięte”, nie „odrzucone”, gdy moc < 80%.
7. Dopiero potem: skill `red-team` na prereg i kodzie (przed uruchomieniem, bez wyników) oraz raport `reports/YYYY-MM-DD-czynnik-<nazwa>.md`.

Uwaga: stary `scripts/factor_tests_broad.py` zawiera wadliwą heurystykę splitów w czynniku `issuance` (audyt 15.12) i nie służy do nowych wniosków.
