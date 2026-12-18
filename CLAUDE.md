# Project Rules: Semi-Screener (Token Economy & Anti-Hallucination)
- Źródło prawdy: metodologia z `matryca.txt` (z pominięciem nieaktualnych Części B, G, H oraz wzoru tolerowanej straty z D6) i stan portfela z `config/portfolio.yaml`.
- Cel główny: znalezienie spółki półprzewodnikowej o najwyższym potencjale odbicia pod (1) alokację slotu z 7 000 USD oraz (2) rotację podatkową (zebranie ~10 526 PLN strat na XTB pod zbicie ~2 000 PLN Belki za 2026).
- Code-First: ZAKAZ wczytywania surowych JSON-ów z API dla 20 spółek do czatu. Obliczenia (H1–H4, H6, H7, sloty 7 000 USD, wariant +10 000 PLN za 2 tyg., XTB 19% Belki, koncentracja D5 przy rho=0.8 — tylko informacyjnie: od 14.12.2026 użytkownik NIE stosuje limitu 15% na spółkę ani progu udziału AI/semi (dopuszcza 100%; parametry w `config/portfolio.yaml`), punktacja D4) rób wyłącznie w Pythonie (`scripts/`).
- Cache: zapisuj odpowiedzi API w `data/cache/YYYY-MM-DD/` i korzystaj z `data/manual_overrides.json`, jeśli istnieje.
- Research jakościowy (H5, Form 4, rewizje) wykonuj subagentami WYŁĄCZNIE dla spółek, które przeszły twarde bramki ilościowe (lub top 5 watchlisty w reżimie B/C).
- Rygor: styl polski, zero wstępów. Każdą liczbę/twierdzenie oznaczaj tagiem: `[PRZETESTOWANE]`, `[CYTOWANE]`, `[ZAŁOŻENIE]`, `[NIEZWERYFIKOWANE]`. Brak danej = „nie wiem” = bramka NIE PRZECHODZI. Ignoruj wadliwe endpointy Alpha Vantage (`REALTIME_BULK_QUOTES`, `COMPANY_OVERVIEW`, `TIME_SERIES_DAILY_ADJUSTED`). Nie pisz „kup” ani „sprzedaj”. Opcja „nie robić nic” jest zawsze w rankingu.

## Model (14.12.2026): BRAK potwierdzonego czynnika wyboru spółek
- 37 prób na 3 uniwersach (70/241/495 spółek): 0 czynników przeszło Holma + `robust()`; najlepszy log_adv p=0,0315, Holm=0,7875 liczony z m=25 na uniwersum (przy m=72 całej rodziny wychodzi 1,0) [PRZETESTOWANE]. Uczciwy punkt odniesienia: „nie robić nic" i SMH. Bramki H1–H4 = flagi ryzyka; H5 = weto. Rankingi v3/v4 tylko archiwalnie.
- Rekomendacja: koszyk zamiast pojedynczego wyboru; rotacja podatkowa wznowiona 18.12.2026 na prośbę użytkownika (`tax_rotation.py`).
- Anty-przeuczenie: `prereg.py` przed testem (licznik prób: `data/trial_registry.json`, baza 37 + nowe; każdy wariant = nowa próba), Holm, holdout 2025+, spread vs ŚREDNIA, bootstrap blokami rocznymi po latach (`scripts/boot.py`; stary kod: bloki 2 kwartałów), `robust()` obowiązkowy.
- Zamrożony potok (od 15.12.2026): przed testem `python3 -I scripts/pipeline_freeze.py --check`; prereg wymaga jawnego kryterium i MDE (`scripts/mde.py`); „brak efektu" wolno raportować tylko z MDE. Zmiana plików potoku = testy (`tests/`) + ponowne zamrożenie. Audyt: `reports/2026-12-15-audyt-metodyki.md`, kontrola dodatnia: `reports/2026-12-15-kontrola-dodatnia.md`. Specyfikacja GŁÓWNA testu musi mieć filtr ceny nominalnej ≥5 USD i płynności; warianty bez filtra tylko diagnostycznie (wartości skrajne zwrotów psują średnie kwintyli).
- Historia, lista „Wyrzucone”, uzasadnienia: `reports/2026-12-14-stan-modelu.md`, `HANDOFF.md`.

- Bramka mocy (od 17.12.2026): przed budową danych i prereg uruchom `python3 -I scripts/power_gate.py` (--lat/--sd-rok albo --mies/--sd, --efekt). Kod 3 (MDE > efekt) = NIE testować. Max 2 nowe próby/mies.; koniec szukania czynników, jeśli JKP nie da kandydata t>3 w dwóch okresach. Plan: `reports/2026-12-17-plan-nowa-droga.md`.

## Token Guard (Web Bash & Context)
- `pip install` zawsze z `-q`.
- Skrypty/testy/curl: pełny wynik do osobnego logu (np. `/tmp/run.log`), w czacie tylko `tail -n 25` lub podsumowanie błędów. Zakaz drukowania surowego HTML/JSON.
- Nie czytaj ponownie całego `matryca.txt` — `grep` lub `sed -n 'A,Bp'`.
- Narzędzia: `forward_log.py save|settle` (rozliczenie po 60 sesjach; 1. wpis 2026-12-11 → 2027-03-11), `prereg.py`, `tax_rotation.py`, agent `h5-analyst`. Skille w `.claude/skills/`: factor-lab, forward-log, tax-rotation, red-team, verify, handoff, compound (→ `docs/learnings.md`), ponytail, token-hygiene, quant-research.

## Skille: wywołuj SAMODZIELNIE narzędziem Skill, bez prośby użytkownika
Skille nie uruchamiają się „same": uruchamia je model. Gdy sytuacja pasuje, wywołaj skill PRZED pracą ręczną i napisz jedną linię „Skill: <nazwa>". Pominięcie pasującego skilla to błąd procesu.
| Sytuacja | Skill |
|---|---|
| nowy czynnik/filtr/zmiana modelu, prereg, test | `factor-lab`; ocena wiarygodności wyniku przed werdyktem: `quant-research` |
| przed uruchomieniem testu na zamrożonym prereg (bez wyników) i po zmianie potoku | `red-team` (izolowany subagent) |
| przed podaniem nowych liczb/raportu, gdy użytkownik wątpi w liczbę | `verify` |
| obejście blokady API, pułapka danych, naprawa skryptu | `compound` |
| nowy ranking modelu | `forward-log` |
| rotacja podatkowa, Belka, kosz strat | `tax-rotation` |
| koniec etapu lub bardzo długi wątek | `handoff` |
| kontekst > ok. 150 tys. tokenów lub przed kosztowną pracą | `token-hygiene` |
