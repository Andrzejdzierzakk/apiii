# Cel projektu i droga do jego osiągnięcia (18.12.2026)

Tagi: [PRZETESTOWANE] policzone w repo, [CYTOWANE] z pliku projektu, [ZAŁOŻENIE], [NIEZWERYFIKOWANE]. To opis projektu, nie rekomendacja transakcji; „nie robić nic" jest zawsze pełnoprawną opcją.

## 1. Cel

**Cel główny (CLAUDE.md):** znaleźć spółkę półprzewodnikową o najwyższym potencjale odbicia pod (1) alokację slotu 7 000 USD oraz (2) rotację podatkową: zebranie ok. 10 526 PLN strat na XTB pod zbicie ok. 2 000 PLN podatku Belki za 2026 [CYTOWANE].

**Doprecyzowania użytkownika w trakcie pracy** [CYTOWANE: rozmowa, HANDOFF]:
- horyzont 3–6 miesięcy, krótkie trzymanie, wejście po korekcie (SMH −30% od szczytu 22.06.2026);
- wyłącznie spółki indywidualne (bez ETF), możliwość zamknięcia słabszych linii na rzecz mocniejszych;
- szacowana szansa na duży upside rzędu 55% jako cel orientacyjny; odrzucenie słabych spółek;
- od 14.12.2026 brak limitów koncentracji (15% na spółkę, próg AI/semi) — parametry w `config/portfolio.yaml`;
- brak „pewności": wynik ma być oceną z prawdopodobieństwami i z jawnymi ograniczeniami.

**Co jest, a co nie jest celem:**
- Jest: wiarygodna, sprawdzalna ocena pozycji i opcji (z „nie robić nic" w rankingu), niższe ryzyko błędu danych, mniejszy podatek.
- Nie jest: obietnica zysku ani wskazanie „pewniaka"; silnik nie przewiduje cen.

## 2. Czego nauczył się projekt (stan na 18.12.2026)

| Ustalenie | Dowód |
|---|---|
| Brak potwierdzonego czynnika wyboru spółek: 64 próby, 0 po Holmie + `robust()` | [CYTOWANE: `CLAUDE.md`, `reports/2026-12-14-stan-modelu.md`] |
| Moc testów jest za mała: MDE ok. 3 pp/mies. przy 13 latach vs oczekiwany efekt 0,2–0,5 pp | [PRZETESTOWANE: `reports/2026-12-17-plan-nowa-droga.md`] |
| Wybór jednej spółki jest bardziej szumem niż przewagą: pojedyncza spółka rośnie w 54% okien 6-mies., bije SMH w 40% | [PRZETESTOWANE: `reports/2026-12-18-strategia-55.md`] |
| SMH rośnie w 68% okien 6-mies. (38 okien 2007–2026); koszyk semi 66% | [PRZETESTOWANE: tamże] |
| Po sytuacjach „jak dziś" (po korekcie): P(wzrost 6 mies.) 54%, mediana +22%, najgorszy −31,8% (n=13) | [PRZETESTOWANE: `reports/2026-12-18-po-korekcie.md`] |
| Rotacja podatkowa to odroczenie podatku, nie trwała oszczędność (trwała tylko, gdy podatek nigdy nie wróci) | [CYTOWANE: `reports/2026-12-18-optymalizacja-ruchow.md`] |
| v5 (ranking jakości) nie przeszedł bramki JKP (reguła B) | [CYTOWANE: `reports/2026-12-15-bramka-jkp-v2.md`] |

**Wniosek:** pierwotne sformułowanie celu („znaleźć najlepszą spółkę") nie ma wystarczającego poparcia statystycznego. Projekt przeszedł z szukania jednej spółki do **dyscypliny decyzyjnej**: uczciwe punkty odniesienia, odsiew ryzyk, optymalizacja podatku i jawne prawdopodobieństwa. Szansa rzędu 55% na wzrost w 6 miesięcy jest osiągalna jako **stopa bazowa sektora/koszyka** (66–68% okien na plus), nie jako przewaga wynikająca z wyboru spółki. Szansa na duży upside (np. >+20%) nie została osobno oszacowana [PRZETESTOWANE dla wzrostu; ZAŁOŻENIE dla interpretacji celu].

## 3. Jak dążymy do celu — warstwy

```
dane → ranking jakości (v5) → bramki ryzyka (H1–H4) → weto jakościowe (H5/OSINT)
     → stopy bazowe i scenariusze → portfel i podatek → opcje, w tym „nie robić nic"
                      ↑ kontrola: zamrożony potok, testy, forward-log, red-team, verify
```

### 3.1 Dane i cache (zasady Code-First)
- Obliczenia tylko w Pythonie (`scripts/`); do czatu nie trafiają surowe JSON-y.
- Odpowiedzi API w `data/cache/YYYY-MM-DD/`; ręczne poprawki w `data/manual_overrides.json`; stan portfela w `config/portfolio.yaml`.
- Wadliwe endpointy Alpha Vantage są ignorowane; SEC: `data.sec.gov` działa z generycznym UA, `www.sec.gov/Archives` bywa blokowane [CYTOWANE: `docs/learnings.md`].

### 3.2 Silnik jakości v5 (`scripts/ranking_v5.py`)
- 4 cechy po bramce JKP: `ni_be`, `ope_be`, `fcf_me`, `resff3`; średnia rang; 1 316 spółek.
- Status: wskazówka jakości i dziennik prospektywny, nie potwierdzony czynnik. Opis w `docs/jak-analizowac-v5.md`.

### 3.3 Bramki ryzyka i weto
- H1–H4: flagi ryzyka (nie decydują same).
- **H5 = jedyne weto**: 8-K, komunikaty, Form 4, rewizje z ostatnich 20 sesji; wykonują subagenci `h5-analyst` (zawsze model haiku), tylko dla spółek po bramkach ilościowych lub z portfela.
- Brak danej = „nie wiem" = bramka nie przechodzi.

### 3.4 Stopy bazowe i scenariusze
- `scripts/base_rates_semi.py`, `mix_sim.py`, `after_correction.py`: jak często SMH, koszyk i pojedyncza spółka rosły w oknach 6-mies.; symulacja miksu ETF/spółki; sytuacje po korekcie.
- Cel: oszacować prawdopodobieństwo z błędem, a nie zadeklarować pewność.

### 3.5 Portfel i podatek
- `scripts/portfolio_final.py`: koncentracja, beta, zmienność, scenariusze SMH ±10/20/30%.
- `scripts/tax_rotation.py`, `optimize_moves.py`, `reinvest_plan.py`: dobór linii XTB do zamknięcia (strata ≈10 526 PLN), flagi FIFO i GAAR, FX 0,5%/noga, IKE (0% Belki); koszt wyjścia i odroczenie.
- Kursy NBP z dnia roboczego przed transakcją; wynik to szacunek ±kurs.

### 3.6 Anty-przeuczenie (jak nie oszukać samych siebie)
- Prereg przed każdym testem (`prereg.py`), licznik prób w `data/trial_registry.json` (64); każdy wariant = nowa próba.
- Poprawka Holma, holdout 2025+ (zużyty), bootstrap blokami rocznymi (`boot.py`, v24), `robust()` obowiązkowy.
- Bramka mocy (`power_gate.py`, `mde.py`): kod 3 = nie testować; „brak efektu" tylko z MDE.
- Zamrożony potok (`pipeline_freeze.py`, pipeline-v30) + 110 testów; zmiana kodu = testy + ponowne zamrożenie.
- Filtr główny: cena nominalna ≥5 USD i płynność ≥20. percentyl (`filters.py`).

### 3.7 Kontrola jakości
- Skille: `factor-lab`, `quant-research`, `red-team` (izolowany subagent bez historii), `verify`, `compound` (→ `docs/learnings.md`), `forward-log`, `tax-rotation`, `handoff`, `token-hygiene`.
- Oznaczanie każdej liczby tagiem; zakaz słów „kup"/„sprzedaj".
- **Forward-log:** wpisy z 11.12 i 15.12.2026, rozliczenie po 60 sesjach (ok. 11.03.2027): top5/top10 vs średnia uniwersum vs SMH vs „nie robić nic" — jedyny czysty test.

## 4. Reguły zakończenia i ograniczenia
- Max 2 nowe próby/mies.; koniec szukania czynników, jeśli JKP nie da kandydata t>3 w dwóch okresach [CYTOWANE: plan nowej drogi].
- Skrzywienie przeżywalności (uniwersum = spółki notowane dziś) i brak danych punktowych w czasie nadal otwarte [CYTOWANE: audyt metodyki].
- Dane OSINT w dużej części ze snippetów wyszukiwarki = [NIEZWERYFIKOWANE]; kalendarz rozrachunku XTB 2026 [NIEZWERYFIKOWANE].
- Wykonanie transakcji po stronie użytkownika; `dozwolone_do_sprzedazy` w configu jest puste.

## 5. Jak mierzyć postęp (zdefiniowane z góry)
1. Zgodność kodu: `pipeline_freeze.py --check`, testy OK.
2. Brak luk w przeglądzie pozycji (bez „nie wiem" tam, gdzie da się ustalić).
3. Dokładność podatku: kombinacja linii ≈10 526 PLN strat, flagi FIFO/GAAR opisane.
4. Rozliczenie forward-logu 11.03.2027 vs „nie robić nic" i SMH po kosztach.
5. Decyzje użytkownika podjęte z pełną listą opcji i ryzyk, z zapisem w `HANDOFF.md`.

## 6. Następne kroki (otwarte decyzje użytkownika)
- Weryfikacja linii SK Hynix i partii FIFO (ASM, TSM) w XTB.
- Wybór wariantu: nie robić nic / ruchy w sub-kontach / zmniejszenie NVDA i ASM / pełny cel podatkowy.
- Opcjonalnie: osobny test wpływu brakującego `fcf_me` na ranking v5.
