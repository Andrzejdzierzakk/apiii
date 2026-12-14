# Backtest modelu asymetrii — czy wskazuje przyszłych zwycięzców? (2026-12-14)

Skrypt: `scripts/backtest_model.py`. Dane: `data/backtest_model.json`.

**Metoda** [PRZETESTOWANE]:
- 32 przeceny sektora: SMH ≤ -20% od szczytu 52 t i ≤ -10% w 20 s, lata 2001–2026, przerwa 40 sesji między zdarzeniami.
- Uniwersum: 59 spółek semi/infra AI ze skanu AI, notowanych w USA. Łącznie 1 301 obserwacji spółka × zdarzenie.
- Cel: nadwyżka zwrotu nad SMH w 60 sesjach, czyli horyzont naszych kart.
- Wszystkie cechy liczone punkt-w-czasie, z raportów SEC złożonych przed datą zdarzenia.

## Wynik: odtwarzalna część modelu nie wskazuje zwycięzców

| Miara | Wynik |
|---|---|
| IC (Spearman) wyniku asymetrii vs nadwyżka 60 s | **-0,02** (t = -0,52; dodatnie w 15 z 32 zdarzeń) |
| TOP 3 modelu: średnia nadwyżka 60 s | **+0,3%** |
| Mediana uniwersum | +0,7% |
| Ostatnie 3 modelu („najgorsze”) | **+2,8%** |
| TOP 3 lepsze od SMH | 49% przypadków (rzut monetą) |
| TOP 3 lepsze od mediany | 14 z 32 zdarzeń |

Składniki osobno (IC ze znakiem zgodnym z intencją modelu):

| Czynnik | IC średnie | t | Dodatnie | Wniosek |
|---|---|---|---|---|
| residual 20 s vs SMH (im niższy, tym lepiej) | +0,01 | 0,23 | 14/32 | brak efektu |
| głębokość spadku od szczytu | -0,02 | -0,30 | 16/32 | brak efektu: głębszy spadek nie daje lepszego odbicia |
| zwrot 20 s (odwrócenie) | +0,02 | 0,35 | 17/32 | brak efektu |
| jakość (marża brutto/operacyjna, XBRL) | -0,10 | -1,44 | 4/14 | raczej **ujemny**: po panice odbijają mocniej słabsze spółki o wyższej becie |
| beta | +0,04 | 0,86 | 19/32 | słabo dodatni |
| **SUE (niespodzianka EPS, XBRL)** | **+0,07** | 1,34 | 8/13 | jedyny wyraźnie dodatni kierunek, ale nieistotny |
| **momentum 12-1** | **+0,04** | 1,03 | 18/32 | słabo dodatni |

**Wniosek:**
- Rdzeń modelu nie ma historycznej przewagi: dyslokacja, residual i jakość jako sygnały „odbicia”. Wynik ≈ losowy wybór z uniwersum.
- Kierunek zgadza się z literaturą tylko dla czynników „fundamentalnego pędu”: SUE, momentum i (nietestowalne tu) rewizje EPS [CYTOWANE: Chan, Jegadeesh, Lakonishok 1996 w `matryca.txt`]. Żaden nie jest istotny statystycznie (t < 2).

## Czego test NIE sprawdza (więc nie wiem, czy działa)
- Rewizje EPS konsensusu: brak archiwum punkt-w-czasie w darmowych źródłach.
- H5, opcje, katalizatory, Form 4/144, rozwodnienie, ryzyko geo.

**Ograniczenia, które zawyżają lub zaszumiają wynik:**
- **Błąd przeżycia:** uniwersum to dzisiejsze spółki, bez upadłych. Mimo to TOP 3 nie wygrało.
- Jakość i SUE dostępne dopiero od ok. 2009 r. (XBRL), czyli tylko 13–14 zdarzeń.
- Zdarzenia z 2001–2002 i 2008 nakładają się na długie bessy.

## Co to zmienia w obecnej decyzji

Finaliści ułożeni według czynników z dodatnim IC (równe wagi rang: SUE, momentum 12-1, rewizja EPS 90 d) [PRZETESTOWANE]:

| Spółka | SUE | Mom 12-1 | Rewizja 90 d | Ranking „dowodowy” | Asymetria modelu |
|---|---|---|---|---|---|
| VRT | 2,88 | +13,6% | +8,7% | **0,78** | 4 |
| TSM | n/d (FPI) | +33,3% | +7,5% | **0,69** | 7 |
| AMAT | 2,60 | +43,6% | +5,7% | **0,67** | 6 |
| CLS | 1,55 | -30,3% | +12,5% | 0,58 | 5 |
| CAMT | 1,54 | -11,6% | +6,5% | 0,39 | 5 |
| KLAC | 0,22 | +30,0% | +5,8% | 0,39 | 5 |

- **TSM i AMAT** trzymają się w czołówce obu rankingów, więc wniosek jest odporny na wybór metody.
- **CAMT** spada na dół. Jej miejsce w TOP 3 opierało się na D4 (jakość + dyslokacja), czyli właśnie na składnikach bez historycznej przewagi. Kandydatem na trzecie miejsce staje się **VRT**: najwyższe SUE, rosnące rewizje, H5 czyste, mniejsza zależność od Chin [ZAŁOŻENIE: zamiana do decyzji użytkownika].
- Ranking „dowodowy” ma słabe podstawy (t < 2). Traktuj go jako rozstrzygnięcie remisu, nie jako prognozę.
- **Moment wejścia:** backtest z `2026-12-14-moment-wejscia-bez-limitow.md` też nie dał przewagi czekania. Transze służą kontroli ryzyka, nie poprawie oczekiwanego zwrotu.
- Opcja „nie robić nic” zostaje. Historycznie losowa spółka z uniwersum dawała ≈ SMH, więc tańszą alternatywą dla wyboru spółek jest sam SMH [ZAŁOŻENIE: dostępność ETF w XTB do sprawdzenia].
