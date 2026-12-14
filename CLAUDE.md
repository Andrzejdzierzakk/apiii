# Project Rules: Semi-Screener (Token Economy & Anti-Hallucination)
- Źródło prawdy: metodologia z `matryca.txt` (z pominięciem nieaktualnych Części B, G, H oraz wzoru tolerowanej straty z D6) i stan portfela z `config/portfolio.yaml`.
- Cel główny: znalezienie spółki półprzewodnikowej o najwyższym potencjale odbicia pod (1) alokację slotu z 7 000 USD oraz (2) rotację podatkową (zebranie ~10 526 PLN strat na XTB pod zbicie ~2 000 PLN Belki za 2026).
- Code-First: ZAKAZ wczytywania surowych JSON-ów z API dla 20 spółek do czatu. Obliczenia (H1–H4, H6, H7, sloty 7 000 USD, wariant +10 000 PLN za 2 tyg., XTB 19% Belki, koncentracja D5 przy rho=0.8 — tylko informacyjnie: od 14.12.2026 użytkownik NIE stosuje limitu 15% na spółkę ani progu udziału AI/semi (dopuszcza 100%; parametry w `config/portfolio.yaml`), punktacja D4) rób wyłącznie w Pythonie (`scripts/`).
- Cache: zapisuj odpowiedzi API w `data/cache/YYYY-MM-DD/` i korzystaj z `data/manual_overrides.json`, jeśli istnieje.
- Research jakościowy (H5, Form 4, rewizje) wykonuj subagentami WYŁĄCZNIE dla spółek, które przeszły twarde bramki ilościowe (lub top 5 watchlisty w reżimie B/C).
- Rygor: styl polski, zero wstępów. Każdą liczbę/twierdzenie oznaczaj tagiem: `[PRZETESTOWANE]`, `[CYTOWANE]`, `[ZAŁOŻENIE]`, `[NIEZWERYFIKOWANE]`. Brak danej = „nie wiem” = bramka NIE PRZECHODZI. Ignoruj wadliwe endpointy Alpha Vantage (`REALTIME_BULK_QUOTES`, `COMPANY_OVERVIEW`, `TIME_SERIES_DAILY_ADJUSTED`). Nie pisz „kup” ani „sprzedaj”. Opcja „nie robić nic” jest zawsze w rankingu.

## Model (14.12.2026, po red-teamie v4): BRAK potwierdzonego czynnika wyboru spółek
- v4 (płynność, log_adv) WYCOFANY jako sygnał: bez NVDA/AMD/AVGO/MU/AMAT spread −0,1 pp (p 0,98), bez 2023 p 0,11, kwintyle niemonotoniczne, kierunek z danych (pre-rejestracja zakładała odwrotny), bootstrap 2-kwartałowy p 0,0145 → Holm ×25 > 0,3 (`data/redteam_v4_kontrole.json`, raport `reports/2026-12-14-model-v4.md`). To zakład na kilka megacapów z 2023, nie czynnik.
- Wyrzucone (NIE DZIAŁA): log_adv, rev_g (v3), dist200, momentum, SUE, marże, zmienność/spadek (v2), stara matryca D4. Bramki H1–H4 i stres = flagi ryzyka. H5 = weto (nietestowalne historycznie).
- Rankingi `model_v3_today.py` / `model_v4_today.py` tylko informacyjnie; v4 ≈ koszyk największych spółek ≈ SMH. Uczciwy punkt odniesienia: „nie robić nic” i SMH. Oba modele w `data/forward_log/` (rozliczenie 2027-03-11).
- Anty-przeuczenie (skill factor-lab): `prereg.py` przed testem (licznik prób 26+), Holm, holdout 2025+, spread vs ŚREDNIA, bootstrap blokami 2 kwartałów, `robust()` w `factor_tests_broad.py`: wynik musi przetrwać wyłączenie 5 spółek o największym wkładzie i najlepszego roku oraz mieć monotoniczne kwintyle.
- Największa luka danych: ceny 117 spółek wycofanych 2016–2025 (EODHD/Norgate/Sharadar — użytkownik na razie nie kupuje).

## Token Guard (Web Bash & Context)
- `pip install` zawsze z `-q`.
- Skrypty/testy/curl: pełny wynik do `/tmp/run.log`, w czacie tylko `tail -n 25 /tmp/run.log` lub podsumowanie błędów. Zakaz drukowania surowego HTML/JSON na konsolę.
- Nie czytaj ponownie całego `matryca.txt` w trakcie sesji — `grep` lub zakres linii (`sed -n 'A,Bp'`).
- Narzędzia (14.12.2026): `forward_log.py save|settle` (dziennik rankingów, rozliczenie po 60 sesjach; pierwszy wpis 2026-12-11 → rozliczenie 2027-03-11), `prereg.py` (pre-rejestracja przed testem), `tax_rotation.py` (koszyk strat z kursami NBP, flagi FIFO/GAAR), agent `h5-analyst` (H5 w stałym JSON). Skille: run-all (v3), factor-lab, forward-log, tax-rotation.
