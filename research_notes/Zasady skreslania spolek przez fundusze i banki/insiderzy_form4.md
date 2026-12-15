# Insiderzy Form 4: NVDA, AMZN, GOOGL, LLY, LRCX, AMAT, MU, WDC (2026-01-01 do 2026-12-15)

## Status danych (wynik ograniczony)
- Indeksy zgłoszeń z EDGAR (`data.sec.gov/submissions`) pobrane dla 8 CIK [CYTOWANE: data.sec.gov, cache `data/cache/2026-12-15/sec/`, retrieval 2026-12-15].
- Pliki XML Form 4 na `www.sec.gov/Archives` zwracają HTTP 403 ("undeclared automated tool"). Nie obchodziłem tej blokady (nie podszywałem się pod przeglądarkę, nie wpisałem wymyślonego kontaktu). Kody transakcji (P/S) i wartości USD: **nie wiem**.
- Agregatory openinsider.com: 8 prób, wszystkie HTTP 503. Wyszukiwarka: wyniki głównie z 2025.
- Liczby poniżej to liczby zgłoszeń Form 4 (nie transakcji) z pola `recent` indeksu (ok. 1000 ostatnich wpisów; pliki historyczne `files` nie były sprawdzone, więc styczniowe zgłoszenia przy dużych emitentach mogą być niepełne).

## Liczba zgłoszeń Form 4 w 2026 i zgłoszenia 8-K pozycja 5.02

| Spółka | Form 4 (zgłoszenia) | P (kod) | S (kod) | Wartość USD | 8-K 5.02 w 2026 |
|---|---|---|---|---|---|
| NVDA | 77 [CYTOWANE] | nie wiem | nie wiem | nie wiem | 8 [CYTOWANE] |
| AMZN | 69 [CYTOWANE] | nie wiem | nie wiem | nie wiem | 1 [CYTOWANE] |
| GOOGL | 161 [CYTOWANE] | nie wiem | nie wiem | nie wiem | 5 [CYTOWANE] |
| LLY | 100 [CYTOWANE] | nie wiem | nie wiem | nie wiem | 0 [CYTOWANE] |
| LRCX | 50 [CYTOWANE] | nie wiem | nie wiem | nie wiem | 2 [CYTOWANE] |
| AMAT | 43 [CYTOWANE] | nie wiem | nie wiem | nie wiem | 1 [CYTOWANE] |
| MU | 57 [CYTOWANE] | nie wiem | nie wiem | nie wiem | 3 [CYTOWANE] |
| WDC | 136 [CYTOWANE] | nie wiem | nie wiem | nie wiem | 1 [CYTOWANE] |

Przykładowe akcesja (accession) z indeksu: NVDA 0001243821-26-000011 (2026-12-11, Form 4 w indeksie). Pełna lista akcesji: `data/cache/2026-12-15/sec/list.log`.

## 8-K pozycja 5.02 (tylko metadane indeksu, treść nie sprawdzona)
- NVDA: 0001045810-26-000100 (2026-12-09); -000090 (2026-11-23); -000082 (2026-11-12); -000060 (2026-07-02); -000028 (2026-05-08); -000026 (2026-04-27); -000024 (2026-03-06); -000003 (2026-01-23). [CYTOWANE]
- GOOGL: 0001193125-26-267578 (2026-06-11, pozycje 5.02, 5.07, 9.01); 0001652044-26-000059 (2026-06-05); -000034 (2026-04-10); -000031 (2026-04-02); -000026 (2026-03-06). [CYTOWANE]
- MU: 0001104659-26-123389 (2026-11-05); 0001104659-26-101067 (2026-08-26); 0001104659-26-071845 (2026-06-09). [CYTOWANE]
- LRCX: 0000707549-26-000043 (2026-08-27); 0000707549-26-000012 (2026-02-03). [CYTOWANE]
- AMAT: 0001628280-26-059257 (2026-08-27, pozycje 5.02, 7.01, 9.01). [CYTOWANE]
- WDC: 0001628280-26-038632 (2026-05-28, pozycje 5.02, 7.01, 9.01). [CYTOWANE]
- AMZN: 0001018724-26-000036 (2026-09-09). [CYTOWANE]
- LLY: brak w indeksie. [CYTOWANE]
- Kto i jakie stanowisko: **nie wiem** (treść 8-K nie była pobrana; pozycja 5.02 nie mówi sama z siebie, kogo dotyczy).

## Odpowiedzi na kluczowe pytania
1. **Zakupy na rynku otwartym (P) w 2026 przez dyrektorów/oficerów:** nie wiem. Nie udało się odczytać kodów transakcji.
2. **Sprzedaże (S) skoncentrowane u CEO/CFO, udział w posiadaniu:** nie wiem.
3. **Plany 10b5-1:** nie wiem dla 2026. Secondary: NVDA, prezes/CEO J. Huang przyjął plan 10b5-1 z 20.03.2025 na do 6 mln akcji (sprzedaże od 20.06.2025) [NIEZWERYFIKOWANE: wyniki wyszukiwania, poza oknem 2026]. Ten sam wynik wspomina o sprzedaży ok. 4,2 mln akcji przez dyrektora M. Stevensa we wrześniu 2026 bez planu 10b5-1 [NIEZWERYFIKOWANE: jedno źródło, IBTimes; to samo źródło nazywa Huanga "byłym CEO", co jest sprzeczne z innymi źródłami, więc nie traktować jako ustalone].

## Luki do domknięcia (następny krok)
- Dostęp do `sec.gov/Archives` z deklarowanym User-Agent zawierającym kontakt (wymagane przez politykę SEC). Potrzebna decyzja użytkownika co do kontaktu w nagłówku.
- Alternatywnie: ponowna próba openinsider.com lub innego agregatora po ustąpieniu 503.
- Pliki historyczne `files` z indeksu EDGAR (sprawdzenie pełności 2026 przy NVDA, GOOGL, WDC, AMZN).
- Treść 8-K 5.02 (kto odchodzi/przychodzi).
