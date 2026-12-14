# Sygnał sektorowy (timing SMH) i inne źródła — 14.12.2026

**32. próba (po 31 wcześniejszych): sygnał produkcji przemysłowej (proxy book-to-bill) jako TIMING sektora, nie wybór spółki — kierunek wyszedł ODWROTNY do pre-rejestracji, więc NIE DZIAŁA wg naszych reguł, mimo że wynik jest spójny i graniczy z istotnością.**

## 1. Co testowaliśmy i dlaczego to co innego niż dotychczas
Dotąd wszystkie testy to przekrój (który z ~70 spółek sektora wybrać). Problem mocy (prawo Grinolda) dotyczy tej osi. Sygnał **czasowy** (kiedy być w całym sektorze) ma inną strukturę: mniej jednostek przekrojowych, ale dłuższą, mniej skorelowaną historię. Dlatego sprawdziliśmy produkcję przemysłową USA w półprzewodnikach (FRED `IPG3344S`, miesięcznie od 1972) jako zastępnik SEMI book-to-bill / WSTS billings (oba niedostępne za darmo z hostów dozwolonych w tej sieci — `wsts.org`, `semi.org`, `en.wikipedia.org` są zablokowane, agent zweryfikował).

Pre-rejestracja (`data/prereg/2026-12-14-ip_semi_timing.json`): kierunek +1 — przyspieszenie produkcji (3-mies. zmiana, opóźnione 45 dni) → wyższy zwrot SMH do przodu. Logika: rosnące zamówienia/produkcja = popyt rośnie = bycze.

## 2. Wynik
| | Spread (górna tercyla − dolna) | IC | p (bootstrap blokowy) | CI90 |
|---|---|---|---|---|
| Rozwój 2001-2024, zwrot 1 mies. | -2.3 pp | -0.142 | 0.1025 | -4.7 pp…+0.0 pp |
| Rozwój, zwrot 3 mies. | -2.9 pp | -0.075 | 0.368 | -7.9 pp…+2.4 pp |
| Holdout 2025+, zwrot 1 mies. | -7.2 pp | -0.412 | 0.1199 | -13.5 pp…+0.4 pp |
| Holdout 2025+, zwrot 3 mies. | -0.2 pp | -0.114 | 0.9882 | -22.7 pp…+24.8 pp |

Liczby: [PRZETESTOWANE], `data/sector_timing.json`, `scripts/sector_timing.py`.

**Interpretacja:** kierunek jest ODWROTNY do pre-rejestracji — przyspieszenie produkcji poprzedza NIŻSZE zwroty SMH, spójnie w dev (IC −0,14, p 0,10 na 1 mies.) i w holdoucie (IC −0,41). To ciekawa hipoteza (produkcja przyspiesza późno w cyklu, blisko szczytu — klasyczny „kup plotkę, sprzedaj fakty") i wyjaśnienie niekiedy spotykane w literaturze (indicator procykliczny/spóźniony), ale **wg naszych reguł to NIE jest potwierdzenie** — zakładaliśmy inny kierunek, więc żeby to zaliczyć, trzeba by pre-zarejestrować hipotezę OD NOWA z kierunkiem −1 i przetestować na jeszcze innych danych (my już „zużyliśmy" te dane na tę próbę). Zapisane jako próba nr 32 w liczniku Holma.

**Ograniczenie metodologiczne:** `FRED IPG3344S` to szereg PO rewizjach (ALFRED z danymi punkt-w-czasie bez rewizji jest zablokowany w tej sieci) — rzeczywisty sygnał dostępny inwestorowi w danym miesiącu mógł różnić się od tego, co testujemy. To [ZAŁOŻENIE] optymistyczne w obie strony (nie wiemy, czy zawyża, czy zaniża wynik).

## 3. Agent: darmowe dane SEMI book-to-bill / WSTS
Nie znalazł nic — wszystkie trzy sprawdzane hosty (`en.wikipedia.org`, `semi.org`, `wsts.org`) są zablokowane w sieci tej sesji (DNS nie rozwiązuje), więc agent nie mógł nawet sprawdzić, czy dane tam są. **To nie znaczy, że dane nie istnieją — znaczy, że nie mogliśmy sprawdzić.** Żeby to zrobić, trzeba dodać te trzy hosty do dozwolonej listy sieciowej środowiska (to zwykłe strony informacyjne, nie API wymagające klucza).

## 4. Agent: repozytoria GitHub i biblioteki
W trakcie — wynik w kolejnej wiadomości.

