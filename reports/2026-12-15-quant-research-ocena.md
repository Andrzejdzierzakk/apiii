# Ocena wiarygodności wg skilla quant-research (15.12.2026)

Metoda: skill `quant-research` (bramki faz 1–5); `scripts/deflate.py` (wzór z `references/04-selection-bias.md`). Uwaga: kopia skilla w repo nie ma folderów `scripts/` ani `examples/` (tylko `SKILL.md` i `references/`), więc jego skryptów nie mogłem uruchomić; Deflated Sharpe policzyłem własnym kodem wg wzoru z referencji.
Tagi: [PRZETESTOWANE] policzone, [ZAŁOŻENIE], [NIEZWERYFIKOWANE].

## Bramki
| Faza | Wymóg skilla | Nasz stan | Werdykt |
|---|---|---|---|
| 1. Ramy | hipoteza + falsyfikator + podział OOS zapisane PRZED kodem; licznik prób | prereg i rejestr prób są (od pipeline-v3); holdout 2025+ był już użyty: formowanie 2024 trzyma do połowy 2026, a v1–v3 B/M, issuance i momentum zawierały te dane | **OOS zużyty** dla B/M, issuance, momentum; dalsze iteracje na tych danych to dopasowanie |
| 2. Symulacja | koszty włączone; brak look-ahead; ≥30 efektywnych obserwacji | **brak kosztów w jakimkolwiek teście**; B/M ma ok. 15 lat (efektywne N≈15 przy rebalansie rocznym), momentum ok. 250 miesięcy; look-ahead naprawiony (splity, kapitał punktowy) | **niespełniona**: koszty = 0, N_eff<30 dla B/M |
| 3. Powierzchnia | mapa parametrów, plateau, region | brak: jeden zestaw parametrów na czynnik (B/M: kwintyle, czerwiec, 12 mies.); filtry dodane po wyniku | **niespełniona** |
| 4. Korekta | Deflated Sharpe z N, walk-forward, wrażliwość na koszty | DSR niżej; walk-forward brak | **niespełniona** |
| 5. Decyzja | kryterium z góry, rozmiar z ogona | kryterium w prereg dopiero od pipeline-v3 | n/d |

## Deflated Sharpe (N=41 z `data/trial_registry.json`) [PRZETESTOWANE]
| Wynik | SR roczny | E[max SR] z szumu | DSR (prawdop. SR>0) |
|---|---|---|---|
| B/M v3, bez filtra, cały | 0,37 | 0,59 | 0,21 |
| B/M v3, filtr cena/mcap, cały | 0,21 | 0,57 | 0,08 |
| B/M v3, 2020–2026 (5 lat) | 0,91 | 1,17 | 0,31 |
| issuance (prawda), cały | −0,08 | 0,57 | 0,01 |
| momentum 12-1, cały | −0,25 | 0,49 | 0,00 |

Żaden wynik nie przekracza E[max SR] z szumu przy 41 próbach. SR liczony z t naiwnego jest optymistyczny dla trzymań 12-miesięcznych (efektywne N = lata), więc prawdziwe DSR jest niższe lub równe powyższym.

## Werdykt wg skilla
- **„Brak istotnej przewagi” jest właściwym wnioskiem, ale w znaczeniu: nierozstrzygnięte.** Poniżej ~30 efektywnych obserwacji skill uznaje metryki za niezdefiniowane, więc nie ogłaszamy ani odkrycia, ani odrzucenia B/M i issuance. Dla momentum N_eff jest wystarczające, ale wynik ma znak przeciwny do literatury, a koszty (obrót miesięczny) i przeżywalność są nieuwzględnione.
- **Reguły zakończenia analizy:** B/M, issuance i momentum na tym zbiorze kończymy. Dalsze warianty to dopasowanie, bo OOS jest zużyty. Nowy OOS = dane po 2026-12-11 (`forward_log.py`, rozliczenie 2027-03-11) lub niezależny zbiór (inne rynki, dane z delistingami).
- **Co mogłoby zmienić werdykt:** (1) szerokie uniwersum (więcej spółek podnosi N_eff przekroju, nie liczbę lat), (2) koszty wliczone, (3) mapa powierzchni parametrów zamiast jednego zestawu, (4) dane z delistingami.

## Skille w projekcie
Używane w tej sesji przez narzędzie Skill: dopiero teraz `quant-research`. Wcześniej te same czynności robiłem ręcznie (audyt przez agenta Haiku zamiast `red-team`, wpisy do `docs/learnings.md` zamiast `compound`, ręczna weryfikacja zamiast `verify`).


## Aktualizacja po audycie 2 (N=42, B/M v3 odtworzony, `scripts/deflate.py` czyta pliki wyników) [PRZETESTOWANE]
| Wynik | SR roczny | E[max SR] | DSR |
|---|---|---|---|
| B/M v3 bez filtra, cały | 0,37 | 0,59 | 0,21 |
| B/M v3 filtr cena/mcap, cały | 0,21 | 0,58 | 0,08 |
| B/M v3 bez filtra 2020–2026 (formowania 2020–2024) | 0,83 | 1,15 | 0,27 |
| issuance (prawda), cały | −0,08 | 0,57 | 0,01 |
| momentum 12-1, cały | −0,25 | 0,49 | 0,00 |
Poprzednia tabela (N=41, liczby wpisane ręcznie) jest zastąpiona. Wniosek bez zmian: żaden wynik nie przekracza szumu; B/M i issuance nierozstrzygnięte (MDE B/M 1,3–1,6 pp/mies. wobec obserwowanych 0,3–0,7). Uwaga: „t naiwny optymistyczny” nie zawsze (Q5-sr: 1,76 vs 1,86).


## Aktualizacja 3 (pipeline-v6, filtr główny, N=44): patrz `reports/2026-12-15-filtr-glowny.md` (DSR: B/M 0,15; B/M 2020–2026 0,29; issuance 0,03; momentum 0,05). Tabele wyżej oparte na wariantach bez filtra są diagnostyczne.
