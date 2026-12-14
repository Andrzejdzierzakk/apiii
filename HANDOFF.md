# HANDOFF 2026-12-14 (koniec długiej sesji)

Repo `Andrzejdzierzakk/apiii`, gałąź **`claude/nifty-noether-zabnb5`** (ostatni commit przed tym plikiem: `b044a76`). Najpierw przeczytaj `CLAUDE.md` (reguły stałe, ładuje się sam), potem ten plik. Nie czytaj całego `matryca.txt`.

## 1. Cel i zasady (skrót, pełne w CLAUDE.md)
- Cel: znaleźć spółkę tech/półprzewodnikową o największym potencjale pod slot 7 000 USD. Rotacja podatkowa (Belka, ~2 000 PLN) jest **chwilowo wstrzymana na prośbę użytkownika** („teraz ważne, żeby model działał").
- Użytkownik interesuje się głównie technologią, dopuszcza testy na innych sektorach i koszyk do ~500 spółek. Limit 15% na spółkę nie obowiązuje (dopuszcza 100%).
- Styl polski, zero wstępów. Każda liczba ma tag `[PRZETESTOWANE]` / `[CYTOWANE]` / `[ZAŁOŻENIE]` / `[NIEZWERYFIKOWANE]`. Brak danej = „nie wiem". Nigdy „kup"/„sprzedaj". „Nie robić nic" zawsze w rankingu.
- Obliczenia tylko w Pythonie (`scripts/`), pełny wynik do `/tmp/run.log`, w czacie `tail -n 25`. Żadnych surowych JSON-ów w czacie.
- Użytkownik wymaga: **najpierw sprawdź treść, potem decyduj** (nie odrzucaj niczego bez przeczytania), i nie instaluj nic bez zgody. Commity wolno robić na gałąź sesji, stopka: `Co-Authored-By: Claude <model> <noreply@anthropic.com>` oraz `Claude-Session: https://claude.ai/code/session_01Bg9rPNztsywXhoPFbqrgRC` (model zgodny z aktualnym).

## 2. Stan modelu: BRAK potwierdzonego czynnika wyboru spółek
Metoda testu: pre-rejestracja (`scripts/prereg.py`), daty co 20 sesji (137), cel = zwrot 60 sesji minus SMH, spread górnego kwintyla minus średnia przekroju, bootstrap blokami 2 kwartałów, Holm, holdout 2025+, `robust()` (bez top-5 spółek, bez najlepszego roku, monotoniczność kwintyli).

| Uniwersum | Spółki | Obserwacje | Najlepszy czynnik | Surowe p / Holm | Wynik |
|---|---|---|---|---|---|
| v1 (SIC półprzewodniki) | ~70 | — | log_adv | — | 0/22 |
| v2 (hardware + pokrewne) | 241 | 17 290 | log_adv | 0,0135 / 0,3375 | 0/25 |
| v3 (cały tech + software SIC 7371-7373) | 495 | 30 588 | log_adv | 0,0315 / 0,7875 | 0/25 |

[PRZETESTOWANE] Dane: `data/factor_tests_broad_v2.json`, `data/factor_tests_techv3.json`. Raport: `reports/2026-12-14-uniwersum-v2-v3-i-research-metody.md`.
- Poszerzenie do software'u **pogorszyło** wynik (heterogeniczność branż).
- Odrzucone: wzrost przychodów, log_adv (obalony red-teamem jako „5 megacapów w 2023"), momentum, SUE, marże, zmienność, EV/EBIT, B/M, rentowność, akruale, emisja, R&D, wzrost aktywów, klastry insiderów, sektor-timing FRED (znak odwrotny do hipotezy).
- **Odreagowanie po korekcie** (teza użytkownika: „po dużym spadku duży upside"): test wprost dwukrotnie. Siatka 17 dat: spread +2,66 pp, p=0,133, kwintyle niemonotoniczne. Epizody (23 zdarzenia VIX≥25): p=0,38 (US) i 0,345 (US+globalne). [PRZETESTOWANE] Teza jest prawdopodobnie prawdziwa dla **sektora** (SMH), nie daje podstaw do wyboru **której** spółki.
- Stan rynku 14.12.2026 [PRZETESTOWANE, yfinance]: SMH 422,26, czyli -36,9% od szczytu 668,91 z 22.06.2026, -13,25% w 20 sesji.
- Deflated Sharpe (`scripts/deflated_sharpe.py`): jedynie `panika_reversal` zbliża się do progu szumu (SR 0,951 vs SR0 0,631), ale to tylko 17 punktów.
- AVGO: H5 = brak weta (wyniki FQ4 FY26 z 9.12.2026), ale bez przewagi ilościowej. Pozycja już w portfelu na plusie.
- **Niespójność do poprawy:** CLAUDE.md mówi o 37 próbach, numeracja `data/prereg/` kończy się na 35. Ustal jeden licznik.

## 3. Wnioski z researchu (dwa raporty subagentów, 14.12)
- `reports/2026-12-14-research-nowe-kierunki.md`: dane łańcucha dostaw, capex hyperscalerów, shrinkage bayesowski, patenty, koszyk, literatura 2024-26. Żaden kierunek nie daje przewagi wykrywalnej na naszej próbie.
- Metodologia mocy testu (opus, z wyszukiwaniem) [ZAŁOŻENIE, rachunki orientacyjne]: realnie podnoszą moc tylko dwie rzeczy: (1) **jedna z góry zarejestrowana hipoteza** (kompozyt 4–6 czynników z różnych klastrów JKP, z-score wewnątrz podbranży, równe wagi, próg t≥2,5, werdykt na holdoucie 2025+ i forward-logu) zamiast 37 testów z Holmem, (2) **rangowe IC co 21 sesji na nienakładających się oknach**. Razem mniej więcej połowa wymaganego IC. Sufit: IC 0,03 daje t≈1,7, IC 0,05 daje t≈2,8 (N_eff≈25, T≈126 mies.). Ryzyko: skład kompozytu nie może być dobrany po wynikach 37 czynników (ogród rozwidlających się ścieżek).
- Raport sygnałów EDGAR (Lazy Prices, zmiana zapasów) **powstał bez żadnego wyszukiwania** (z pamięci), więc liczby t≈3 są [NIEZWERYFIKOWANE].
- Szczera ocena: przy obecnych danych i ograniczeniach prawdopodobnie **nie ma wykrywalnej przewagi w wyborze pojedynczej spółki**. Pewne wartości to koszyk i podatki.

## 4. Narzędzia i środowisko
- Skille w `.claude/skills/` (10): factor-lab, forward-log, tax-rotation, red-team, verify, handoff, compound (zapis do `docs/learnings.md`), ponytail (5.4.0), token-hygiene, quant-research. Usunięte jako zbędne: run-all, quant-osint, caveman, find-skills, trading-strategy-review, /research. **Samoczynne uruchamianie skilli NIE zostało potwierdzone**: w poprzedniej sesji 0 wywołań. Przetestuj w tej sesji: poproś o coś pasującego (np. „sprawdź zużycie tokenów" → token-hygiene) i zobacz, czy się uruchomi.
- Zainstalowano w kontenerze poprzedniej sesji (może nie istnieć w nowej): `edgartools` 6.6.0 (pip; przetestowany, wyciąga Item 1A z 10-K NVDA, 114 773 znaków), `9router` 0.6.2, `omniroute` 3.8.55 (npm global, nigdy nie uruchomione), RTK 0.49.0 (zbudowany `cargo install --path /home/user/rtk-ai/rtk --locked`, ~4,5 min; `rtk init -g --auto-patch` wykonany: hook PreToolUse/Bash w `~/.claude/settings.json`; `rtk gain` bez danych do czasu restartu; w nowym kontenerze powtórz oba polecenia, klon: `git clone --depth 1 https://github.com/rtk-ai/rtk /home/user/rtk-ai/rtk`). Skrypt `install.sh` RTK dostaje 403 z GitHub Releases, dlatego budowa ze źródeł. Telemetria RTK domyślnie wyłączona.
- **Routery (9Router/OmniRoute/CCR) nie nadają się do tej chmury:** panele `localhost` są w kontenerze, nie u użytkownika; DeepSeek, OpenRouter i Mistral zablokowane (403); `ANTHROPIC_BASE_URL` w `~/.claude/settings.json` kontenera mógłby zepsuć sesję po restarcie. Mają sens tylko na lokalnym CLI użytkownika. Niczego tu nie konfiguruj.
- Sieć sesji: dozwolone m.in. github.com, data.sec.gov, www.sec.gov, fred.stlouisfed.org, Yahoo Finance, stooq, pypi, npm, crates.io. Zablokowane: arXiv/OpenAlex/Semantic Scholar, eodhd, tiingo, wikipedia, semi.org, alfred. `pip install` nowych pakietów bywa blokowany przez klasyfikator (nie obchodź, napisz kod sam).
- Subagenty kosztują 70–85 tys. tokenów każdy: używaj tylko, gdy potrzebny osobny kontekst (red-team, H5). Model dobieraj parametrem `model` (haiku = czytanie/szukanie, sonnet = standardowa praca, opus = tylko trudna analiza).
- Pułapka: powiadomienie „background command completed" przy `nohup … &` dotyczy samego uruchomienia, nie zadania. Czekaj na `Monitor` z warunkiem na plik wynikowy lub `rc=`.

## 5. Co robić dalej (w tej kolejności)
1. **Decyzja o kierunku (zapytaj użytkownika jednym pytaniem):** (a) jeden pre-rejestrowany kompozyt + rangowe IC, albo (b) uznać, że wybór spółki nie ma wykrywalnej przewagi i przejść na koszyk. Rekomendacja: (a) jako jedna ostatnia, uczciwa próba, z góry określonym kryterium porażki.
2. Jeśli (a): zdefiniuj kompozyt **z literatury, nie z naszych wyników** (np. jakość/rentowność, inwestycje, value, momentum, niskie ryzyko, po jednym z klastra), zapisz `prereg.py` **przed** uruchomieniem, policz rangowe IC co 21 sesji na uniwersum v3 (495 spółek) ze standaryzacją wewnątrz podbranży SIC i celem rezydualnym (minus β·SMH i średnia podbranży). Rozstrzygnięcie: t≥2,5 na dev ORAZ ten sam znak na holdoucie 2025+. Użyj skilli `factor-lab` i `quant-research`, na koniec `red-team` (izolowany subagent).
3. Opcjonalnie: zweryfikuj Lazy Prices **u źródła** (WebSearch/WebFetch, nie z pamięci), dopiero potem pre-rejestruj. Parser: `edgartools` (`Company(t).get_filings(form="10-K")`, `doc["Item 1A"]`).
4. Jeśli (b) albo test (a) nie przejdzie: zbuduj i udokumentuj koszyk (równe wagi lub odwrotne do zmienności) względem SMH i „nie robić nic", z kosztami i wnioskiem o rotacji podatkowej.
5. Porządki: ujednolić licznik prób (37 vs 35); odchudzić `CLAUDE.md` (5,8 KB, ładuje się co turę) przenosząc historię prób do `reports/` (czeka na zgodę użytkownika); dokończyć RTK (`rtk init -g`, `rtk gain`) jeśli użytkownik nadal tego chce.
6. Na końcu pracy: commit i push na `claude/nifty-noether-zabnb5`, bez PR, chyba że użytkownik poprosi.

## 6. Opcjonalnie: stos routerów na komputerze użytkownika (nie w chmurze)
Nie zweryfikowane (routery nigdy nie były uruchomione). Na własnym komputerze: `rtk init -g`, potem `npm i -g 9router omniroute`, uruchom `9router` (port 20128) i `PORT=20129 omniroute`, skonfiguruj panele w przeglądarce i dopiero potem dopisz `env` do `~/.claude/settings.json` bez nadpisywania `hooks`. Aliasy `claude-direct` (bez proxy) zostaw zawsze jako wyjście awaryjne.

## 7. Plan „równoległe agenty researchowe” (ustalone 14.12.2026, do wykonania w nowym oknie)
- Środowisko `apiii` ma już dodane hosty: openrouter.ai, api.deepseek.com, api.mistral.ai, arxiv.org, export.arxiv.org, api.openalex.org, api.semanticscholar.org, youtube.com, www.youtube.com, ssrn.com. **Klucze API darmowych modeli nie są jeszcze zapisane** — użyć `request_credential` (host + nazwa) przed pierwszym wywołaniem; gemini jest osiągalne przez *.googleapis.com. Zweryfikować w nowej sesji, że hosty faktycznie przepuszczają (YouTube może blokować transkrypty).
- Agenci (Haiku przez Agent, ew. darmowe modele przez OpenRouter) równolegle, po jednym na klaster: wartość/jakość, momentum/rewizje, jakość zysków/księgowość, insiderzy/flow, sezonowość/makro, książki/teoria, wystąpienia ekspertów (YT). **Bez limitu 3 kandydatów** — zbierać wszystko, co wygląda na mądre i jakościowe; każdy kandydat w stałym JSON: czynnik, definicja z danych EDGAR/cen, źródło (URL + cytat), kierunek, wymagane dane. Brak URL+cytatu = [NIEZWERYFIKOWANE] = odpada.
- Agenci tylko zbierają. Test robi kod: `prereg.py` → factor-lab (Holm, holdout 2025+, `robust()`) → quant-research. Dużą pulę kandydatów redukować PRZED testem do kompozytów/klastrów (1 pre-rejestracja na kompozyt), żeby nie rosła liczba prób (ogród rozwidlających się ścieżek). Raport do `reports/`.
