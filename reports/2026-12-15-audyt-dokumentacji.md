# Audyt własnej dokumentacji i procesu (15.12.2026, skill verify + przegląd)

Cel: sprawdzić, czy liczby, tagi, założenia i użycie skilli w raportach są zgodne z plikami źródłowymi i z CLAUDE.md.

## 1. Liczby [PRZETESTOWANE, skill verify]
- Raport bramki JKP v2 (`reports/2026-12-15-bramka-jkp-v2.md`): średnie, t NW, SE i posterior zgodne z `data/jkp_bramka_kompozyt.json` i `data/jkp_bramka.json`.
- Koszty (`plan-5-dni` i `plan v2`): zapisane „1,0–2,0 pp/rok". Dokładny zakres z `data/koszty_netto_tabela.json` to **0,9–2,0 pp/rok**. Poprawiam.

## 2. Błędy w oznaczeniach (poprawione w tym commicie)
- **„Prior brutto 2,4–4,8 pp/rok" w planie v2 oznaczony jako [PRZETESTOWANE].** Źródło to założenie z planu v1 („+0,2–0,4 pp/mies. [ZAŁOŻENIE]"), które NIE zostało policzone. Bramka JKP v2 policzyła posterior: środek **1,52 pp/rok brutto** (0,127 pp/mies.). Czyli założenie było za optymistyczne. Poprawione na [ZAŁOŻENIE, obalone przez bramkę].
- **MDE 1,33 w preregu v5_cap1B** to założenie z kompozytu #50, a nie policzona wartość dla tego uniwersum. Oznaczenie w preregu: [ZAŁOŻENIE].

## 3. Liczenie prób (błąd, nie naprawiony retro)
- `v5-fund-resff3` (ranking po bramce JKP) **nie został zarejestrowany** jako próba, choć CLAUDE.md wymaga, by każdy wariant był nową próbą. Wybór 4 cech pochodzi z wyników bramki, więc to pełnoprawny wariant.
- Efektywna liczba prób to **52**, a nie 51 (rejestr: 50 + v5_cap1B #51 + v5 niezarejestrowane). Nie zmieniam numeracji wpisu #51 (ma sha256 w rejestrze). Ten audyt jest jawnym zapisem brakującej próby.
- Bramka JKP v2 zarejestrowana jako kalibracja (poza licznikiem). Uzasadnienie: to walidacja zewnętrzna, nie wybór wariantu. Przyjmuję, ale oznaczam jako dyskusyjne.

## 4. Użycie skilli (CLAUDE.md: wywołuj samodzielnie)
| Skill | Kiedy powinien być użyty | Co zrobiono |
|---|---|---|
| quant-research | ocena wiarygodności wyniku | tak (Master Report) |
| red-team | przed testem na zamrożonym preregu i po zmianie potoku | tak dla planu v1; **NIE przed preregiem i liczeniem v5_cap1B ani przed v5 fund-resff3** — błąd |
| factor-lab | nowy czynnik / prereg | tak dla bramki; procedury karty tezy i MDE per cecha nie wykonałem w pełni — brak |
| verify | przed podaniem nowych liczb | dopiero teraz; wcześniej tylko do sprawdzenia audytora — błąd |
| forward-log | nowy ranking | tak (v5, v5_cap1B) |
| compound | po obejściu blokady / pułapce danych | **nie** — brak wpisu w `docs/learnings.md` o wolnym `save` (rate limit, ~10 min), o `DSGR/TECH/OGN` bez cen i o kolejności filtrów |
| handoff | koniec etapu | częściowo (HANDOFF.md zaktualizowany wpisem 0a/0, bez pełnego handoff) |

## 5. Odchylenia procesowe
- **Kolejność filtrów w cap1B:** płynność (20. percentyl) liczona na uniwersum PRZED progiem 1 mld. Prereg mówi „filtry jak w filters.py" — zgodne literalnie, ale nie jest to czyste „płynność w obrębie spółek ≥1 mld". Zapisuję jako znane odchylenie.
- **`fcf_me` pokrywa 654–765 spółek** (zależnie od wariantu), a brak tagu CapEx nie jest losowy. Obciążenie opisane w raporcie v5, nie zaniknie.
- **resff3** to przybliżenie (zwroty adj. close, FF3 z French), nie definicja JKP.
- **Brak red-team przed uruchomieniem rankingów v5 i v5_cap1B.** Do zrobienia przed ewentualnym dopisaniem wyniku do werdyktu.

## 6. Wnioski
1. Liczby w raportach są prawidłowe; błędy dotyczą etykiet (założenie oznaczone jako przetestowane) i liczenia prób.
2. Najważniejsza poprawka: prior 2,4–4,8 pp/rok był nieuzasadnionym założeniem, które bramka obaliła (1,5 pp/rok brutto).
3. Mimo to decyzja dla slotu nie zmienia się: netto ≈ 0 albo poniżej progu opłacalności.
