# Project Rules: Semi-Screener (Token Economy & Anti-Hallucination)
- Źródło prawdy: metodologia z `matryca.txt` (z pominięciem nieaktualnych Części B, G, H oraz wzoru tolerowanej straty z D6) i stan portfela z `config/portfolio.yaml`.
- Cel główny: znalezienie spółki półprzewodnikowej o najwyższym potencjale odbicia pod (1) alokację slotu z 7 000 USD oraz (2) rotację podatkową (zebranie ~10 526 PLN strat na XTB pod zbicie ~2 000 PLN Belki za 2026).
- Code-First: ZAKAZ wczytywania surowych JSON-ów z API dla 20 spółek do czatu. Obliczenia (H1–H4, H6, H7, sloty 7 000 USD, wariant +10 000 PLN za 2 tyg., XTB 19% Belki, koncentracja D5 przy rho=0.8 — tylko informacyjnie: od 14.12.2026 użytkownik NIE stosuje limitu 15% na spółkę ani progu udziału AI/semi (dopuszcza 100%; parametry w `config/portfolio.yaml`), punktacja D4) rób wyłącznie w Pythonie (`scripts/`).
- Cache: zapisuj odpowiedzi API w `data/cache/YYYY-MM-DD/` i korzystaj z `data/manual_overrides.json`, jeśli istnieje.
- Research jakościowy (H5, Form 4, rewizje) wykonuj subagentami WYŁĄCZNIE dla spółek, które przeszły twarde bramki ilościowe (lub top 5 watchlisty w reżimie B/C).
- Rygor: styl polski, zero wstępów. Każdą liczbę/twierdzenie oznaczaj tagiem: `[PRZETESTOWANE]`, `[CYTOWANE]`, `[ZAŁOŻENIE]`, `[NIEZWERYFIKOWANE]`. Brak danej = „nie wiem” = bramka NIE PRZECHODZI. Ignoruj wadliwe endpointy Alpha Vantage (`REALTIME_BULK_QUOTES`, `COMPANY_OVERVIEW`, `TIME_SERIES_DAILY_ADJUSTED`). Nie pisz „kup” ani „sprzedaj”. Opcja „nie robić nic” jest zawsze w rankingu.

## Model v4 (14.12.2026, po teście szerokim EDGAR i neutralizacji sektorowej)
- Ranking: płynność/wielkość = log obrotu 20 sesji w USD (`scripts/model_v4_today.py` → `data/model_v4_today.json`); sygnał = górny kwintyl. Jedyny czynnik, który przeszedł: Holm 0,0625 przy 26 próbach (sektorowo neutralnie), po becie +1,2 pp, holdout +1,7 pp na 60 sesji. Raport `reports/2026-12-14-model-v4.md`.
- Ograniczenia: efekt mały (~+1,5 pp/60 sesji), w przecenach SMH nieistotny (−0,7 pp) — a dziś reżim głęboki; brak 117 wycofanych spółek (efekt znika dopiero, gdyby miały średnio +4,5 pp/60 sesji nadwyżki). Górny kwintyl ≈ największe spółki ≈ SMH, więc przewaga nad samym SMH jest niepotwierdzona.
- Wyrzucone (NIE DZIAŁA, także sektorowo): rev_g (v3), dist200, momentum, SUE, marże, zmienność/spadek (v2), stara matryca D4; bramki H1–H4 i stres = tylko flagi ryzyka. H5 = weto (nietestowalne historycznie).
- Dziennik: `forward_log.py save data/model_v4_today.json` (v4) obok v3; rozliczenie po 60 sesjach (2027-03-11). Werdykt o przewadze po ≥ 6 wpisach.
- Anty-przeuczenie: każdy nowy czynnik → skill factor-lab (`prereg.py` przed testem; licznik prób = 26 + nowe; Holm; holdout 2025+). Spread = górny kwintyl minus ŚREDNIA uniwersum.

## Token Guard (Web Bash & Context)
- `pip install` zawsze z `-q`.
- Skrypty/testy/curl: pełny wynik do `/tmp/run.log`, w czacie tylko `tail -n 25 /tmp/run.log` lub podsumowanie błędów. Zakaz drukowania surowego HTML/JSON na konsolę.
- Nie czytaj ponownie całego `matryca.txt` w trakcie sesji — `grep` lub zakres linii (`sed -n 'A,Bp'`).
- Narzędzia (14.12.2026): `forward_log.py save|settle` (dziennik rankingów, rozliczenie po 60 sesjach; pierwszy wpis 2026-12-11 → rozliczenie 2027-03-11), `prereg.py` (pre-rejestracja przed testem), `tax_rotation.py` (koszyk strat z kursami NBP, flagi FIFO/GAAR), agent `h5-analyst` (H5 w stałym JSON). Skille: run-all (v3), factor-lab, forward-log, tax-rotation.
