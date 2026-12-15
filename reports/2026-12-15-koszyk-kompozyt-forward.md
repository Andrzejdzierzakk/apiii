# Koszyk z kompozytu fundamentalnego zapisany w forward-logu (15.12.2026)

Skill `forward-log`. Model: `kompozyt-v17` (prereg #50, `reports/2026-12-15-kompozyt-fundamentalny.md`; werdykt testu NIEROZSTRZYGNIĘTE). Wpis: `data/forward_log/2026-12-14-kompozyt-v17.json`; szczegóły rankingu: `data/koszyk_kompozyt_2026-12-14.json`; skrypt: `scripts/koszyk_kompozyt.py`. Tagi: [PRZETESTOWANE].
Dzień wpisu 2026-12-14 (ostatnia pełna sesja; dane Yahoo kończą się na 14.12). Rozliczenie po 60 sesjach (ok. połowa marca 2027): `python3 -I scripts/forward_log.py settle`.

## Co zapisano
- Ranking 1396 spółek USA (bez finansów) po filtrze głównym, uporządkowany od najwyższej do najniższej pozycji kompozytu (B/M +, GP/A +, wzrost aktywów −, emisja akcji −, momentum 12-1 +; rangi średnie; min. 3 składniki; średnio 4,2 składnika). Rok bilansu 2025, formowanie w listopadzie 2026.
- Ceny startowe (adjclose) dla spółek z rankingu i SMH.
- Rozliczenie porówna: górny kwintyl (ok. 279 spółek) i top5/top10 ze średnią uniwersum (benchmark równoważony), z dolnym kwintylem, z SMH i z „nie robić nic” (0%).

## Jak czytać
- To zapis do weryfikacji out-of-sample, **nie rekomendacja transakcji**. Wybór pojedynczej spółki z rankingu nie ma dowodu; test dotyczył nachylenia w całym przekroju (spread kwintylowy).
- Oczekiwanie bazowe z naszych danych: nachylenie +0,44 pp/mies. (t 0,99), z priorem Frencha +0,26 do +0,38 pp/mies. [ZAŁOŻENIE]. Dla górnego kwintyla względem średniej to rząd 0,1–0,2 pp miesięcznie, czyli przy 60 sesjach (ok. 3 miesiące) w granicach szumu (odchylenie spreadu kilka pp). Jeden wpis to jedna obserwacja; werdykt wg skilla dopiero przy ≥ 6 rozliczonych wpisach.
- Przeżywalność nie dotyczy wpisu (ranking z dziś), ale koszty transakcyjne i płynność poszczególnych spółek trzeba rozważyć osobno.

## Zmiany narzędzia (`scripts/forward_log.py`)
1. Zapasowe pobieranie cen przez endpoint chart Yahoo, gdy brak `yfinance` (nie instalowałem pakietów).
2. Rozliczenie liczy zwrot z jednej, spójnie skorygowanej serii cen (start z tej samej serii co koniec), więc dywidendy i splity po dacie wpisu nie psują wyniku; zapisane `ceny_start` zostają jako ślad audytowy.
3. Rozliczenie raportuje także dolny kwintyl (spread górny − dolny).
Testy: `tests/test_pipeline.py` (86 testów).
