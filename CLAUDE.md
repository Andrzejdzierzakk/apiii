# Project Rules: Semi-Screener (Token Economy & Anti-Hallucination)
- Źródło prawdy: metodologia z `matryca.txt` (z pominięciem nieaktualnych Części B, G, H oraz wzoru tolerowanej straty z D6) i stan portfela z `config/portfolio.yaml`.
- Cel główny: znalezienie spółki półprzewodnikowej o najwyższym potencjale odbicia pod (1) alokację slotu z 7 000 USD oraz (2) rotację podatkową (zebranie ~10 526 PLN strat na XTB pod zbicie ~2 000 PLN Belki za 2026).
- Code-First: ZAKAZ wczytywania surowych JSON-ów z API dla 20 spółek do czatu. Obliczenia (H1–H4, H6, H7, sloty 7 000 USD, wariant +10 000 PLN za 2 tyg., XTB 19% Belki, koncentracja D5 przy rho=0.8 — tylko informacyjnie: od 14.12.2026 użytkownik NIE stosuje limitu 15% na spółkę ani progu udziału AI/semi (dopuszcza 100%; parametry w `config/portfolio.yaml`), punktacja D4) rób wyłącznie w Pythonie (`scripts/`).
- Cache: zapisuj odpowiedzi API w `data/cache/YYYY-MM-DD/` i korzystaj z `data/manual_overrides.json`, jeśli istnieje.
- Research jakościowy (H5, Form 4, rewizje) wykonuj subagentami WYŁĄCZNIE dla spółek, które przeszły twarde bramki ilościowe (lub top 5 watchlisty w reżimie B/C).
- Rygor: styl polski, zero wstępów. Każdą liczbę/twierdzenie oznaczaj tagiem: `[PRZETESTOWANE]`, `[CYTOWANE]`, `[ZAŁOŻENIE]`, `[NIEZWERYFIKOWANE]`. Brak danej = „nie wiem” = bramka NIE PRZECHODZI. Ignoruj wadliwe endpointy Alpha Vantage (`REALTIME_BULK_QUOTES`, `COMPANY_OVERVIEW`, `TIME_SERIES_DAILY_ADJUSTED`). Nie pisz „kup” ani „sprzedaj”. Opcja „nie robić nic” jest zawsze w rankingu.

## Model (14.12.2026, po red-teamie v4 i teście literatury): BRAK potwierdzonego czynnika wyboru spółek
- 31 czynników testowanych (22 szeroki test + rev_g_plynne + log_adv_sektor/rev_g_sektor/dist200_sektor + EY/B-M/rentowność operacyjna/panika-reversal/klastry insiderów) — ŻADEN nie przeszedł Holma + kontroli odporności (`robust()`: bez 5 największych wkładów, bez najlepszego roku, monotoniczność kwintyli). Szczegóły: `reports/2026-12-14-test-szeroki-edgar.md`, `reports/2026-12-14-model-v4.md`, `reports/2026-12-14-literatura-i-moc-testu.md`.
- **Dlaczego:** rachunek mocy testu (prawo Grinolda) pokazuje, że przy ~70 silnie skorelowanych spółkach (ρ≈0,5) i 10 latach danych, realistyczne IC (0,02–0,10 po zaniku post-publikacyjnym) daje t≈0,5–1,2, a próg istotności (Harvey-Liu-Zhu) to 3,0 (`data/power_analysis.txt`). "Nic nie działa" to oczekiwany wynik przy tej wielkości próby, nie błąd metody — żeby to zmienić, potrzeba szerszego uniwersum (inne giełdy) lub dłuższej historii (spółki wycofane), nie kolejnego czynnika.
- Wyrzucone: rev_g (v3), log_adv (v4, obalone red-teamem jako "5 megacapów w 2023"), dist200, momentum, SUE, marże, zmienność/spadek (v2), EV/EBIT, B/M, rentowność operacyjna, reversal po panice, klastry insiderów, stara matryca D4. Bramki H1–H4 i stres = flagi ryzyka. H5 = weto (nietestowalne historycznie, jedyna aktywna bramka jakościowa).
- Rankingi v3/v4 tylko informacyjnie/archiwalnie. Uczciwy punkt odniesienia: „nie robić nic" i SMH. AVGO: H5 brak weta, ale bez przewagi ilościowej — jak każda duża spółka AI (patrz raport pkt 3).
- Anty-przeuczenie (skill factor-lab): `prereg.py` przed testem (licznik prób ≥31), Holm, holdout 2025+, spread vs ŚREDNIA, bootstrap blokami 2 kwartałów, `robust()` obowiązkowy.

## Token Guard (Web Bash & Context)
- `pip install` zawsze z `-q`.
- Skrypty/testy/curl: pełny wynik do `/tmp/run.log`, w czacie tylko `tail -n 25 /tmp/run.log` lub podsumowanie błędów. Zakaz drukowania surowego HTML/JSON na konsolę.
- Nie czytaj ponownie całego `matryca.txt` w trakcie sesji — `grep` lub zakres linii (`sed -n 'A,Bp'`).
- Narzędzia (14.12.2026): `forward_log.py save|settle` (dziennik rankingów, rozliczenie po 60 sesjach; pierwszy wpis 2026-12-11 → rozliczenie 2027-03-11), `prereg.py` (pre-rejestracja przed testem), `tax_rotation.py` (koszyk strat z kursami NBP, flagi FIFO/GAAR), agent `h5-analyst` (H5 w stałym JSON). Skille: run-all (v3), factor-lab, forward-log, tax-rotation.
