# Project Rules: Semi-Screener (Token Economy & Anti-Hallucination)
- Źródło prawdy: metodologia z `matryca.txt` (z pominięciem nieaktualnych Części B, G, H oraz wzoru tolerowanej straty z D6) i stan portfela z `config/portfolio.yaml`.
- Cel główny: znalezienie spółki półprzewodnikowej o najwyższym potencjale odbicia pod (1) alokację slotu z 7 000 USD oraz (2) rotację podatkową (zebranie ~10 526 PLN strat na XTB pod zbicie ~2 000 PLN Belki za 2026).
- Code-First: ZAKAZ wczytywania surowych JSON-ów z API dla 20 spółek do czatu. Obliczenia (H1–H4, H6, H7, sloty 7 000 USD, wariant +10 000 PLN za 2 tyg., XTB 19% Belki, koncentracja D5 przy rho=0.8 — tylko informacyjnie: od 14.12.2026 użytkownik NIE stosuje limitu 15% na spółkę ani progu udziału AI/semi (dopuszcza 100%; parametry w `config/portfolio.yaml`), punktacja D4) rób wyłącznie w Pythonie (`scripts/`).
- Cache: zapisuj odpowiedzi API w `data/cache/YYYY-MM-DD/` i korzystaj z `data/manual_overrides.json`, jeśli istnieje.
- Research jakościowy (H5, Form 4, rewizje) wykonuj subagentami WYŁĄCZNIE dla spółek, które przeszły twarde bramki ilościowe (lub top 5 watchlisty w reżimie B/C).
- Rygor: styl polski, zero wstępów. Każdą liczbę/twierdzenie oznaczaj tagiem: `[PRZETESTOWANE]`, `[CYTOWANE]`, `[ZAŁOŻENIE]`, `[NIEZWERYFIKOWANE]`. Brak danej = „nie wiem” = bramka NIE PRZECHODZI. Ignoruj wadliwe endpointy Alpha Vantage (`REALTIME_BULK_QUOTES`, `COMPANY_OVERVIEW`, `TIME_SERIES_DAILY_ADJUSTED`). Nie pisz „kup” ani „sprzedaj”. Opcja „nie robić nic” jest zawsze w rankingu.

## Model (stan po teście szerokim EDGAR, 14.12.2026)
- BRAK potwierdzonego czynnika wyboru spółek. Szeroki test (135 notowanych spółek SIC 3674/3672/3559/3825/3827, 2016–2026, 22 czynniki + Holm; raport `reports/2026-12-14-test-szeroki-edgar.md`): rev_g, momentum, SUE, marże, zmienność, spadek, bramki H1–H4 i filtr stresu = NIE DZIAŁA. rev_g z v3 to artefakt wąskiego uniwersum i boomu 2025–26 (pre-rejestrowany test w płynnej podgrupie też negatywny).
- log_adv (płynność/wielkość) przeszedł Holma, ale ze znakiem ODWROTNYM do pre-rejestracji i nie działa w przecenach → kandydat, nie sygnał; podejrzenie artefaktu przeżywalności (brak cen spółek przejętych/wycofanych).
- Priorytet użytkownika: najpierw wiarygodność modelu, potem rankingi. Rankingi (v3 i inne) tylko informacyjnie i z tym zastrzeżeniem; v3 logowany w `data/forward_log/` jako test na przyszłych danych. H5 bez zmian (weto jakościowe, nietestowalne historycznie). H1/H2/Beneish/stres = flagi ryzyka.
- Anty-przeuczenie: każdy nowy czynnik → skill factor-lab (`prereg.py` przed testem, placebo, Holm z licznikiem prób w `data/prereg/`, holdout 2025+). Spread = górny kwintyl minus ŚREDNIA (nie mediana — skośność zawyża wynik).

## Token Guard (Web Bash & Context)
- `pip install` zawsze z `-q`.
- Skrypty/testy/curl: pełny wynik do `/tmp/run.log`, w czacie tylko `tail -n 25 /tmp/run.log` lub podsumowanie błędów. Zakaz drukowania surowego HTML/JSON na konsolę.
- Nie czytaj ponownie całego `matryca.txt` w trakcie sesji — `grep` lub zakres linii (`sed -n 'A,Bp'`).
- Narzędzia (14.12.2026): `forward_log.py save|settle` (dziennik rankingów, rozliczenie po 60 sesjach; pierwszy wpis 2026-12-11 → rozliczenie 2027-03-11), `prereg.py` (pre-rejestracja przed testem), `tax_rotation.py` (koszyk strat z kursami NBP, flagi FIFO/GAAR), agent `h5-analyst` (H5 w stałym JSON). Skille: run-all (v3), factor-lab, forward-log, tax-rotation.
