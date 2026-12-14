# Test szeroki EDGAR: każdy czynnik osobno (14.12.2026)

**Wniosek: żaden czynnik nie ma potwierdzonej przewagi. Model v3 (przychód r/r) wycofany jako sygnał. Najpierw wiarygodność modelu, potem rankingi.** [PRZETESTOWANE]

## 1. Uniwersum i metoda
- Spółki: SIC 3674/3672/3559/3825/3827 z EDGAR, notowane dziś na Nasdaq/NYSE: 145 → 135 z danymi; 10055 obserwacji, 137 dat co 20 sesji, zakres 2016-02-01–2026-11-24 [PRZETESTOWANE].
- Point-in-time: fundamenty tylko z raportów złożonych przed datą; filtr cena ≥ 3 USD, ADV20 ≥ 5 mln USD.
- Wynik: zwrot 60 sesji; spread = górny kwintyl minus **średnia** uniwersum (bramki: przechodzi minus nie). Bootstrap blokami kwartalnymi, Holm na 22 czynnikach, rozwój 2016–2024, holdout 2025+. Werdykt DZIAŁA = Holm p < 0,10 i ten sam znak po korekcie o betę SMH i w holdoucie.
- **Błąd naprawiony w trakcie:** pierwsza wersja liczyła górny kwintyl minus *medianę*. Zwroty są prawoskośne (średnia > mediana), więc prawie każdy czynnik wychodził dodatnio. Ten sam błąd jest w `factor_research.py` i `gates_and_models.py` → wcześniejsze poziomy spreadów (np. „+2,7 pp dla rev_g”) są zawyżone; IC (Spearman) i porównania z placebo nie są nim skażone [PRZETESTOWANE].

## 2. Wyniki (rozwój 2016–2024, y60)
| Czynnik | Spread | CI90 | p | Holm | IC | Po becie | Przecena SMH | Holdout | Werdykt |
|---|---|---|---|---|---|---|---|---|---|
| log_adv | +1.7 pp | +0.8 pp…+2.7 pp | 0.0015 | 0.033 | 0.043 | +1.1 pp | -0.7 pp | +1.3 pp | DZIAŁA (wyższe lepiej) |
| dist200 | +1.6 pp | +0.4 pp…+3.0 pp | 0.033 | 0.693 | 0.023 | +1.4 pp | +2.1 pp | +1.3 pp | NIE DZIAŁA / nieistotne |
| issuance | +1.4 pp | -0.2 pp…+3.3 pp | 0.1415 | 1.0 | -0.036 | +0.8 pp | +1.4 pp | +4.2 pp | NIE DZIAŁA / nieistotne |
| mom_6_1 | +1.1 pp | -0.2 pp…+2.6 pp | 0.1635 | 1.0 | 0.022 | +0.7 pp | -0.8 pp | +2.9 pp | NIE DZIAŁA / nieistotne |
| H4 | -0.8 pp | -2.2 pp…+0.3 pp | 0.212 | 1.0 | None | -1.0 pp | -2.7 pp | -3.8 pp | NIE DZIAŁA / nieistotne |
| stres_ok | -1.3 pp | -3.2 pp…+0.5 pp | 0.2205 | 1.0 | None | -1.0 pp | -5.1 pp | +0.8 pp | NIE DZIAŁA / nieistotne |
| H3 | -1.1 pp | -2.8 pp…+0.4 pp | 0.2285 | 1.0 | None | -0.8 pp | -3.2 pp | +0.4 pp | NIE DZIAŁA / nieistotne |
| sue | -0.7 pp | -1.8 pp…+0.3 pp | 0.263 | 1.0 | -0.001 | -0.8 pp | -1.3 pp | +1.0 pp | NIE DZIAŁA / nieistotne |
| rev_acc | +1.1 pp | -0.5 pp…+3.1 pp | 0.281 | 1.0 | 0.013 | +1.2 pp | -1.5 pp | -0.3 pp | NIE DZIAŁA / nieistotne |
| asset_g | +0.8 pp | -0.6 pp…+2.3 pp | 0.355 | 1.0 | 0.008 | +0.2 pp | -0.4 pp | +1.5 pp | NIE DZIAŁA / nieistotne |
| H2 | -0.4 pp | -1.6 pp…+0.6 pp | 0.4715 | 1.0 | None | -0.8 pp | -0.3 pp | -1.9 pp | NIE DZIAŁA / nieistotne |
| rd_int | +0.6 pp | -0.9 pp…+2.0 pp | 0.525 | 1.0 | 0.017 | -0.0 pp | +0.8 pp | -1.8 pp | NIE DZIAŁA / nieistotne |
| gm_chg | +0.5 pp | -1.0 pp…+2.0 pp | 0.581 | 1.0 | -0.008 | +0.4 pp | -1.1 pp | +5.4 pp | NIE DZIAŁA / nieistotne |
| mom_12_1 | +0.2 pp | -1.1 pp…+1.9 pp | 0.6255 | 1.0 | -0.005 | -0.0 pp | -2.0 pp | +2.7 pp | NIE DZIAŁA / nieistotne |
| rev_g | +0.4 pp | -1.1 pp…+1.9 pp | 0.6265 | 1.0 | -0.015 | +0.2 pp | -0.7 pp | +5.9 pp | NIE DZIAŁA / nieistotne |
| gp_ta | -0.4 pp | -2.0 pp…+1.2 pp | 0.6565 | 1.0 | 0.039 | -0.7 pp | -3.5 pp | +2.1 pp | NIE DZIAŁA / nieistotne |
| ret20 | -0.2 pp | -1.0 pp…+0.7 pp | 0.7715 | 1.0 | -0.003 | -0.3 pp | -0.2 pp | -0.1 pp | NIE DZIAŁA / nieistotne |
| H1 | -0.2 pp | -2.0 pp…+1.4 pp | 0.7805 | 1.0 | None | -0.6 pp | -1.2 pp | -0.6 pp | NIE DZIAŁA / nieistotne |
| accruals | -0.2 pp | -1.5 pp…+1.2 pp | 0.792 | 1.0 | -0.022 | -0.5 pp | +1.5 pp | -0.2 pp | NIE DZIAŁA / nieistotne |
| beta | +0.2 pp | -0.9 pp…+1.2 pp | 0.816 | 1.0 | 0.025 | -2.6 pp | -0.1 pp | +6.9 pp | NIE DZIAŁA / nieistotne |
| dd52 | +0.0 pp | -1.0 pp…+1.2 pp | 0.841 | 1.0 | 0.055 | +0.4 pp | -2.5 pp | +2.2 pp | NIE DZIAŁA / nieistotne |
| idio_vol | -0.3 pp | -2.3 pp…+2.0 pp | 0.862 | 1.0 | -0.08 | -0.7 pp | +2.1 pp | -0.5 pp | NIE DZIAŁA / nieistotne |

Wszystkie liczby w tabeli: [PRZETESTOWANE] (`data/factor_tests_broad.json`).

## 3. Co zostaje, co wylatuje (i dlaczego)
**Zostaje:**
- **H5 (weto jakościowe)**: nie da się go przetestować historycznie, ale chroni przed znanymi zdarzeniami (śledztwa, restatementy, utrata klienta). Bez zmian.
- **log_adv (płynność/wielkość)** jako *kandydat*, nie sygnał: przeszedł Holma (+1,7 pp, Holm 0,033, po becie +1,1 pp, holdout +1,3 pp), ale (a) pre-rejestrowany kierunek był odwrotny (efekt małych spółek), więc to odkrycie, nie potwierdzenie; (b) w przecenach SMH −0,7 pp; (c) podejrzenie artefaktu przeżywalności — w uniwersum brak spółek przejętych/wycofanych (np. Xilinx, Cypress, Maxim, Mellanox), a przejęcia małych spółek z premią zaniżają zwroty „małych” [ZAŁOŻENIE]. Do potwierdzenia na danych z wycofanymi spółkami.
- Narzędzia anty-przeuczeniowe (pre-rejestracja, Holm, holdout, forward-log).

**Wylatuje z rankingu (NIE DZIAŁA):**
- **rev_g (przychód r/r) — rdzeń v3**: w szerokim uniwersum +0,4 pp, p 0,63, IC −0,015. Pre-rejestrowany test tylko w płynnych 40% (żeby sprawdzić, czy działa wśród dużych): -1.1 pp, p 0.645, po Bonferronim (23 próby) p = 1 [PRZETESTOWANE]. Działał tylko w holdoucie 2025–26 (+9.6 pp w płynnych) = boom AI, nie trwała przewaga. Wcześniejsze IC 0,15 pochodziło z 41 spółek wybranych dziś (przeżywalność + dobór po fakcie).
- **dist200 (trend nad średnią 200 d)**: p 0,033 surowe, Holm 0,69.
- **Momentum 6-1 i 12-1, ret20, dd52, beta, idio_vol (v2)**: brak istotności; v2 = zakład na odbicie sektora, nie wybór spółek.
- **SUE, gm_chg, rev_acc, gp_ta, accruals, asset_g, issuance, rd_int**: brak istotności.
- **Bramki H1–H4**: przechodzące spółki mają gorsze lub równe zwroty (−0,2 do −1,1 pp), nieistotne — zostają tylko jako flagi ryzyka.
- **Filtr stresu (Altman < 1,81 / DN/EBITDA > 3)**: −1,3 pp, w przecenach −5,2 pp (zestresowane spółki odbijają mocniej) → z filtra staje się flagą.

## 4. Co dalej, żeby model był wiarygodny
1. **Ceny spółek wycofanych z obrotu** (największa luka): EDGAR ma 807 CIK w tych SIC, notowanych jest 145. **117 spółek składało 10-K/10-Q/20-F w 2016–2025 i dziś nie jest notowanych** — przy 135 w panelu oznacza to, że brakuje ~46% historycznego uniwersum; 78 z nich ma ślady przejęcia (DEFM14A/S-4/tender), 95 Form 25, 88 Form 15 (część to zmiany domicylu, np. Marvell, ARM) [PRZETESTOWANE, `data/edgar_wypadle_2016_2026.json`, `scripts/edgar_exits.py`]. Przejęcia z premią trafiały głównie w mniejsze spółki → wynik log_adv („więksi lepsi”) może być artefaktem [ZAŁOŻENIE]. Darmowo niedostępne: Stooq blokuje automaty, Yahoo zwraca 0 wierszy dla XLNX/CY/MXIM, brak klucza Alpha Vantage w środowisku [PRZETESTOWANE]. Opcje płatne: EODHD (plugin w katalogu), Norgate, CRSP [NIEZWERYFIKOWANE: pokrycie i cena].
2. ~~Poprawić spread na średnią~~ **zrobione**: `factor_research.py`, `gates_and_models.py`, `backtest_model.py` przeliczone. W wąskim uniwersum (41 spółek) rev_g spada z +2,7 do +1,3 pp (placebo p 0,01), modele z bramkami stają się ujemne, stary model matrycy: top3 −1,1 pp vs średnia (t −0,43) [PRZETESTOWANE]. Wąskie uniwersum nadal pokazuje rev_g dodatnio, szerokie — nie; rozbieżność = dobór spółek po fakcie, dopóki dane z wycofanymi spółkami nie pokażą inaczej.
3. **Forward-log**: wpis v3 z 2026-12-11 rozliczy się 2027-03-11 — jedna obserwacja; sensowny werdykt po ≥ 6 wpisach.
4. Każdy nowy pomysł tylko przez skill factor-lab (licznik prób: 23).

Opcja „nie robić nic” oraz ekspozycja przez cały sektor (SMH) pozostają rozsądnym punktem odniesienia: bez potwierdzonego czynnika wybór pojedynczych spółek nie ma udowodnionej przewagi nad sektorem [PRZETESTOWANE w granicach tego testu].

