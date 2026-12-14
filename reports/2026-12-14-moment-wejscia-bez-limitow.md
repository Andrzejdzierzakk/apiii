# Moment wejścia + alokacja bez limitów (2026-12-14)

Zmiana parametrów (decyzja użytkownika z 14.12.2026): **brak limitu 15% na spółkę i brak progu 65% udziału AI/semi**, dopuszczalne 100%. Zmiany są w `config/portfolio.yaml` i `CLAUDE.md`. D5 (ρ = 0,8) zostaje wyłącznie jako informacja. Ten plik zastępuje sekcję 3b raportu `2026-12-14-decyzja-finalisci.md`. Koszyk strat (10 526 PLN, czyli 2 000 PLN Belki) się nie zmienia.

Dane: `data/entry_timing.json` (`scripts/entry_timing.py`), `data/finalists_deep_dive.json` (`scripts/finalists_decision.py`).

## 1. Co mówi historia o momencie wejścia [PRZETESTOWANE]

Sygnał: spadek od szczytu 52 t ≤ -30% i zwrot 20 s ≤ -15%. Wszystkie reguły mierzone do wspólnego końca t+80 sesji.

| Reguła wejścia | ^SOX 1994–2026 (n = 27): średnia / mediana / % dodatnich | SMH 2000–2026 (n = 16) |
|---|---|---|
| natychmiast (t+1) | +1,5% / +2,0% / 56% | +3,8% / +4,7% / 56% |
| czekaj 5 sesji | +3,8% / +1,7% / 56% | +5,7% / +5,5% / 63% |
| czekaj 10 sesji | +1,2% / -0,1% / 48% | +4,9% / +7,1% / 63% |
| czekaj 20 sesji | +0,9% / -2,4% / 44% | +3,9% / +9,9% / 56% |
| pierwsze zamknięcie > EMA10 | -0,7% / -4,4% / 44% | +3,7% / +8,3% / 63% |
| 3 transze (t+1, t+10, t+20) | +1,2% / +1,9% / 52% | +4,2% / +9,1% / 63% |

- **Wniosek:** żadna reguła nie daje stabilnej przewagi. Różnice są mniejsze niż rozrzut, a próba mała. Czekanie na potwierdzenie trendu (EMA10) na SOX pogarszało wynik. Transze nie podnoszą oczekiwanego wyniku, ale zmniejszają ryzyko trafienia w zły dzień.
- **Dziś:**
  - SOX: -37,4% od szczytu, -12,7% w 20 s. Bieżący sygnał wystąpił 5.11.2026, czyli 25 sesji temu.
  - Typowy dołek po sygnale wypadał w medianie po 23 (SOX) i 15,5 (SMH) sesji, średnio -9,5% / -11,0% poniżej ceny wejścia.
  - Jesteśmy więc w strefie, w której dołek historycznie już się formował. Słaby sygnał [ZAŁOŻENIE: n małe, ostatnie sygnały: 2008, 2009, 2011, 2020, 2022, 2025].
- **Sezonowość** (SOX, n = 32 lata): 15.12–15.01 średnio +4,3%, mediana +3,3%, 72% lat na plusie. Same 15–31.12: +1,1%, 69% lat na plusie.
  - Wniosek: luka ekspozycji między realizacją straty a reinwestycją kosztuje statystycznie więcej niż czekanie.

## 2. Alokacja bez limitów: wagi wg asymetrii TOP 3 (TSM 7 : AMAT 6 : CAMT 5) [PRZETESTOWANE]

| | Wariant A: tylko rotacja | Wariant B: rotacja + 7 000 USD | B + 10 000 PLN |
|---|---|---|---|
| TSM (38,9%) | 16 185 PLN → 18,5% portfela | 27 433 PLN → 23,3% | 31 321 PLN |
| AMAT albo ASM (33,3%) | 13 873 PLN → 6,0% | 23 514 PLN → 10,1% | 26 847 PLN |
| CAMT (27,8%) | 11 560 PLN → 5,0% | 19 595 PLN → 8,4% | 22 372 PLN |
| Udział semi po transakcji | 60,2% | 72,6% | 73,7% |
| Rezerwa | 7 000 USD | 0 | 0 |

- **AMAT czy ASM na środki w EUR (2 839 EUR):**
  - Po zdjęciu limitu ASM.AS ma asymetrię 6 (D4 63,0), tyle samo co AMAT (D4 56,7) [PRZETESTOWANE].
  - ASM z konta EUR to brak przewalutowania i **brak ryzyka GAAR**, bo nie odkupujesz spółki, na której realizujesz stratę.
  - Minusy ASM: brak danych opcyjnych i residualu (notowanie w Amsterdamie), wyniki ok. przełomu stycznia i lutego [ZAŁOŻENIE].
  - Nie dokładaj do partii ASM na rachunku PLN: FIFO partii z zyskiem +2 741 PLN.
- **Koncentracja:** TSM w wariancie B to 23% portfela, a cała trójka przy ρ = 0,8 to 1,15 niezależnego zakładu. Akceptujesz to świadomie.

## 3. Harmonogram transz (zlecenia z limitem, USA po 16:00 czasu PL)

| Transza | Kiedy | Co | Uzasadnienie |
|---|---|---|---|
| **T0** | od jutra do 23.12, na czerwonej sesji | slot 1: 3 500 USD → TSM (z konta USD, bez przewalutowania); limit ≤ zamknięcie poprzedniej sesji -1% [ZAŁOŻENIE] | jesteśmy 25 sesji po sygnale, w strefie typowego dołka; sezonowość 15.12–15.01 jest dodatnia |
| **T1** | 28.12 (EUR) i 29.12 (USD), ta sama sesja | realizacja strat, potem reinwestycja 41 618 PLN wg wag: PLN → TSM/CAMT, EUR → AMAT albo ASM, USD → CAMT | bez luki ekspozycji w oknie sezonowym; termin podatkowy |
| **T2** | 5–12.01, przed wynikami TSMC (ok. 14–15.01) | slot 2: 3 500 USD → AMAT/CAMT (WFE i packaging reagują na capex TSMC) | katalizator jest sednem tezy; IV TSM 49% oznacza ok. ±3% dziennie [PRZETESTOWANE] |
| **T3** | dzień po wynikach TSMC | 10 000 PLN → TSM, ale tylko jeśli capex/guidance 2027 ≥ 2026 (Kill-Switch nie zadziałał); inaczej zostaje w gotówce | potwierdzenie zamiast zgadywania; ewentualny wyższy koszt wejścia to cena informacji |

- **Unikaj:**
  - 18.12 (wygaśnięcie kwartalnych opcji, pinning, wahania);
  - 24.12 (skrócona sesja NYSE do 19:00 czasu PL, Xetra zamknięta, szerokie spready);
  - 25.12, 31.12 (Xetra) i 1.01;
  - pierwszych 30 min każdej sesji.
- **Przyspieszenie:** VIX > 25 (dziś 23,25) przy zamknięciu SOX poniżej dołka z 10.12 → T2 wcześniej, bo kupujesz strach, a nie potwierdzenie [ZAŁOŻENIE].
- Opcja „nie robić nic” zostaje: realizujesz tylko koszyk strat, a gotówka czeka.
