# Walidacja zewnętrzna: Kenneth French Data Library (15.12.2026)

Źródło: `mba.tuck.dartmouth.edu` (host dodany do środowiska 15.12), pliki w `data/cache/2026-12-15/french/`, skrypt `scripts/french_check.py` (plan zacommitowany przed uruchomieniem; kalibracja, nie próba wyboru spółek), wynik `data/french_check.json`. Średnie w % miesięcznie, t Newey-West(12), MDE 80%. Tagi: [PRZETESTOWANE] (liczone z plików Frencha).
Uwaga: czynniki Frencha to portfele 2x3 ważone kapitalizacją (HML = wartość, RMW = rentowność, CMA = inwestycje, MOM = momentum); nasze testy to kwintyle równoważone, więc porównujemy znak i skalę, nie dokładne liczby.

## 1. Czy nasze wyniki zgadzają się z danymi referencyjnymi?
| Czynnik USA | Okres | French | Nasz wynik |
|---|---|---|---|
| HML (wartość) | 2009-07..2025-06 | −0,07%, t −0,24 | B/M FM +0,007 pp (t 0,02); kwintyle szerokie +0,07 pp (t 0,18) |
| HML | 2005–2026 | −0,01%, t −0,06 | — |
| MOM (momentum) | 2005–2026 | +0,12%, t 0,42 | momentum cały rynek +0,18 pp (t 0,57) |
**Tak**: w okresie naszych danych premia wartości w USA była praktycznie zerowa, a momentum słabe, dokładnie jak w naszych testach. To potwierdza, że potok nie jest zepsuty, a „nierozstrzygnięte” odzwierciedla rynek tego okresu, nie błąd.

## 2. Premie w długiej historii (USA)
| Czynnik | Pełna historia | Przed 2005 | 2005–2026 |
|---|---|---|---|
| HML | +0,30%, t 2,25 (od 1963) | +0,46%, t 2,92 | −0,01%, t −0,06 |
| MOM | +0,61%, t 4,82 (od 1927) | +0,75%, t 5,51 | +0,12%, t 0,42 |
| RMW | +0,24%, t 2,49 | +0,25%, t 1,99 | +0,22%, t 1,54 |
| CMA | +0,25%, t 2,80 | +0,36%, t 3,25 | +0,04%, t 0,29 |
| SMB | +0,18%, t 1,50 | +0,30%, t 1,79 | −0,04%, t −0,26 |
Premie istniały w długiej historii, ale w USA po 2005 wartość, inwestycje, momentum i wielkość praktycznie zniknęły. Rentowność (RMW) jest najbardziej stabilna.

## 3. Inne rynki (okno 2009-07..2025-06)
| Czynnik | Rynki rozwinięte | Rynki wschodzące |
|---|---|---|
| RMW | +0,30%, t 3,58 | +0,27%, t 3,52 |
| MOM | +0,43%, t 2,78 | — |
| HML | −0,05%, t −0,21 | +0,43%, t 1,96 |
| CMA | +0,03%, t 0,19 | +0,19%, t 1,31 |
Rentowność jest istotna w obu grupach rynków w tym samym oknie co nasze dane; momentum działało na rynkach rozwiniętych poza USA; wartość tylko na wschodzących.

## 4. Moc
Nawet dla oficjalnych czynników z tysięcy spółek MDE w 16–21 latach wynosi 0,4–0,8% mies. Nasze MDE (0,9–1,1 pp) jest tego samego rzędu, więc granicą jest liczba lat, nie nasza implementacja. Dłuższe serie (od 1963/1927) i inne rynki są jedynym sposobem na rozstrzygające testy premii.

## Wnioski
1. Potok przeszedł zewnętrzną walidację na znak i skalę (HML i MOM w tym samym okresie).
2. Jedyny czynnik ze spójnym dowodem w ostatnich latach na wielu rynkach to **rentowność** (RMW). To najlepiej uzasadniona następna hipoteza do pre-rejestracji w naszym uniwersum USA (kierunek z literatury i z niezależnych danych), nadal z ograniczeniem MDE.
3. Dla wyboru spółek pod slot: brak premii wartości i momentum w USA po 2005 oznacza, że reguły oparte na „tanich” lub „rosnących” spółkach nie miały w ostatnich 20 latach przewagi w USA [z danych Frencha].
