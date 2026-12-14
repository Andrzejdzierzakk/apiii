# Project Rules: Semi-Screener (Token Economy & Anti-Hallucination)
- Źródło prawdy: metodologia z `matryca.txt` (z pominięciem nieaktualnych Części B, G, H oraz wzoru tolerowanej straty z D6) i stan portfela z `config/portfolio.yaml`.
- Cel główny: znalezienie spółki półprzewodnikowej o najwyższym potencjale odbicia pod (1) alokację slotu z 7 000 USD oraz (2) rotację podatkową (zebranie ~10 526 PLN strat na XTB pod zbicie ~2 000 PLN Belki za 2026).
- Code-First: ZAKAZ wczytywania surowych JSON-ów z API dla 20 spółek do czatu. Obliczenia (H1–H4, H6, H7, sloty 7 000 USD, wariant +10 000 PLN za 2 tyg., XTB 19% Belki, koncentracja D5 przy rho=0.8 — tylko informacyjnie: od 14.12.2026 użytkownik NIE stosuje limitu 15% na spółkę ani progu udziału AI/semi (dopuszcza 100%; parametry w `config/portfolio.yaml`), punktacja D4) rób wyłącznie w Pythonie (`scripts/`).
- Cache: zapisuj odpowiedzi API w `data/cache/YYYY-MM-DD/` i korzystaj z `data/manual_overrides.json`, jeśli istnieje.
- Research jakościowy (H5, Form 4, rewizje) wykonuj subagentami WYŁĄCZNIE dla spółek, które przeszły twarde bramki ilościowe (lub top 5 watchlisty w reżimie B/C).
- Rygor: styl polski, zero wstępów. Każdą liczbę/twierdzenie oznaczaj tagiem: `[PRZETESTOWANE]`, `[CYTOWANE]`, `[ZAŁOŻENIE]`, `[NIEZWERYFIKOWANE]`. Brak danej = „nie wiem” = bramka NIE PRZECHODZI. Ignoruj wadliwe endpointy Alpha Vantage (`REALTIME_BULK_QUOTES`, `COMPANY_OVERVIEW`, `TIME_SERIES_DAILY_ADJUSTED`). Nie pisz „kup” ani „sprzedaj”. Opcja „nie robić nic” jest zawsze w rankingu.

## Model odbicia (v3, od 14.12.2026)
- Ranking: przychód r/r (najnowszy kwartał; `scripts/model_v3_today.py`, raport `reports/2026-12-14-test-bramek-i-model-v3.md`). Wybieraj top 5–10, sygnał siedzi w ogonie.
- Twardy filtr tylko stresu: Altman < 1,81 lub dług netto/EBITDA > 3. H1/H2/Beneish = flagi ryzyka, nie bramki (test 2016–26: odcinały zwycięzców). H5 bez zmian.
- v2 (zmienność/spadek) tylko informacyjnie = zakład na odbicie sektora. Bez przewagi: residual 20 s, jakość marż, momentum, SUE, czekanie na EMA10.
- Anty-przeuczenie: każdy nowy czynnik → pre-rejestracja, placebo, holdout, poprawka na liczbę prób. Rankingi zapisuj z datą i rozliczaj po 60 sesjach.

## Token Guard (Web Bash & Context)
- `pip install` zawsze z `-q`.
- Skrypty/testy/curl: pełny wynik do `/tmp/run.log`, w czacie tylko `tail -n 25 /tmp/run.log` lub podsumowanie błędów. Zakaz drukowania surowego HTML/JSON na konsolę.
- Nie czytaj ponownie całego `matryca.txt` w trakcie sesji — `grep` lub zakres linii (`sed -n 'A,Bp'`).
- Narzędzia (14.12.2026): `forward_log.py save|settle` (dziennik rankingów, rozliczenie po 60 sesjach; pierwszy wpis 2026-12-11 → rozliczenie 2027-03-11), `prereg.py` (pre-rejestracja przed testem), `tax_rotation.py` (koszyk strat z kursami NBP, flagi FIFO/GAAR), agent `h5-analyst` (H5 w stałym JSON). Skille: run-all (v3), factor-lab, forward-log, tax-rotation.
