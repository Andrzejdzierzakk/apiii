# kz_index z nową definicją długu (decyzja a): pokrycie i karta tezy (bez testu)

Data: 16.12.2026. Decyzja użytkownika (a) z 16.12. Status: **dane pobrane i pokrycie policzone; test NIE uruchomiony; pre-rejestracji NIE zarejestrowano** (czeka na zatwierdzenie parametrów, bo zablokuje definicję i zużyje numer próby).

## Zmiana definicji D [PRZETESTOWANE]
- Pobrano 51 ramek (bez błędów): `LongTermDebtCurrent`, `LongTermDebtNoncurrent`, `ShortTermBorrowings` (2009–2025).
- Bieżący dług: `DebtCurrent`, a gdy brak, `LongTermDebtCurrent`.
- Długoterminowy: `LongTermDebtNoncurrent`, a gdy brak, `LongTermDebt`.
- D = bieżący + długoterminowy; brak któregokolwiek składnika → wiersz bez kz_index. `ShortTermBorrowings` NIE wchodzi do D [ZAŁOŻENIE: do decyzji przy prereg].

## Pokrycie [PRZETESTOWANE]
| Wariant | Firma-rok z kompletnym D (z 105 886) |
|---|---|
| Stara D (DebtCurrent + LTD) | 3 530 (3,3%) |
| Nowa D | 25 975 (24,5%) |

Brak tagu długu bieżącego zostaje głównym ograniczeniem (76 645 przypadków).

**kz_index w zbiorze cech (51 807 wierszy): 1 022** (było 211). W każdym roku 30–85 spółek (1,5–2,5% przekroju). Rozkład: mediana −3,09; p1 −397; p99 3,83; min −60 619; brak NaN/inf. **Ogon skrajny**, więc konieczna winsoryzacja (proponowane 1/99 w przekroju roku).

## Dlaczego test nie jest jeszcze sensowny
- **Moc:** przy założonym sd spreadu 3,2 pp/mies. [ZAŁOŻENIE: sd spreadu top 10] i 192 miesiącach MDE ≈ **0,65 pp/mies.** Oczekiwany efekt z literatury rzędu 0,2–0,5 pp/mies. [ZAŁOŻENIE, nie zweryfikowane] → test byłby NIEROZSTRZYGAJĄCY. Przy 60 miesiącach MDE ≈ 1,16.
- **Selekcja próby:** kz liczy się tylko dla spółek z pełnym zestawem tagów długu. To podzbiór większych, raportujących spółek; wynik nie dotyczy całego uniwersum.
- **Zbyt mało spółek na kwintyl:** 30–85 spółek rocznie daje kilkanaście spółek na kwintyl.

## Karta tezy (szkic, do zatwierdzenia)
- **Mechanizm:** spółki o wyższym kz (bardziej ograniczone finansowo) mają wyższą przeciętną stopę zwrotu lub niższą? Literatura (Lamont, Polk, Saa-Requejo 2001) wskazuje na **niższe zwroty przy wysokim kz**, czyli kierunek **−1** [NIEZWERYFIKOWANE: z pamięci, źródło do sprawdzenia przed prereg].
- **Falsyfikator:** dodatni lub zerowy spread (wysoki kz minus niski kz) w obu podokresach ze znakiem zgodnym z kierunkiem.
- **Kryterium:** zgodnie z procedurą (t NW > próg klastrów, bootstrap po latach, MDE i <30 efektywnych obserwacji = nierozstrzygnięte).
- **Winsoryzacja:** 1/99 w przekroju roku (kz) przed kwintylami.

## Decyzja do zatwierdzenia
Zarejestrować pre-rejestrację kz_index z nową definicją D jako próbę **#56** (zużywa numer, blokuje definicję) i potem uruchomić test przez bramkę, czy odłożyć do czasu, aż pokrycie wzrośnie (np. po dodaniu ShortTermBorrowings do D lub innych źródeł długu)?
