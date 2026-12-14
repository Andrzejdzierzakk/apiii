# Deflated Sharpe Ratio (32 próby) i repozytoria GitHub — 14.12.2026

## 1. Deflated Sharpe Ratio — niezależna kontrola, czy coś przebija szum
Policzony własnoręcznie wg wzoru Baileya i López de Prado (2014); pakiet PyPI `deflated-sharpe` ma niepotwierdzoną jakość (patrz pkt 2), więc nie instalowaliśmy go w ciemno. DSR pyta: czy obserwowany Sharpe NAJLEPSZEGO czynnika przebija oczekiwane MAKSIMUM Sharpe'a z 32 czysto losowych prób (SR0)?

**SR0 (oczekiwane maksimum przypadkiem przy 32 próbach) = 0.631.**

| Czynnik | SR obserwowany | SR0 (szum, 32 prób) | DSR (percentyl) |
|---|---|---|---|
| panika_reversal | 0.951 | 0.631 | 0.927 |
| log_adv | 0.498 | 0.631 | 0.2046 |
| log_adv_sektor | 0.455 | 0.631 | 0.1316 |
| op_prof | 0.424 | 0.631 | 0.0123 |
| dist200 | 0.363 | 0.631 | 0.0549 |
| dist200_sektor | 0.335 | 0.631 | 0.0396 |
| issuance | 0.233 | 0.631 | 0.0062 |
| mom_6_1 | 0.233 | 0.631 | 0.0119 |

Pełne dane: `data/deflated_sharpe.json`. **Tylko jeden czynnik zbliża się do SR0: `panika_reversal` (reversal po panice, VIX≥25) — SR 0,95 > SR0 0,63, DSR na 92,7 percentylu (próg istotności to zwykle 95).** Wszystkie pozostałe, włącznie z log_adv (SR 0,50), NIE przebijają nawet oczekiwanego szumu z 32 prób. To niezależnie potwierdza nasz wcześniejszy wniosek: po poprawce na wielokrotne testowanie nic nie działa — **poza jednym kandydatem na granicy, za mało zmierzonym (tylko 17 epizodów VIX≥25 w 10 lat)**.

**Weryfikacja log_adv_sektor (Holm32=0,08, formalnie najbliżej progu 0,10):** przeszedł tę samą kontrolę odporności co surowy log_adv — bez 5 tych samych spółek (NVDA/AMD/AVGO/MU/AMAT) spread spada do −0,1 pp (p=0,98), kwintyle niemonotoniczne (`data/redteam_v4_sektor_kontrole.json`). **Ginie identycznie** — sektorowa neutralizacja nie oddziela NVDA od AMD/AVGO, bo są w tym samym kodzie SIC. Potwierdza to, że żadna wersja log_adv nie przechodzi.

**Wniosek praktyczny:** jedyny kierunek z realną szansą to reversal sektora po panice — ale wymaga więcej epizodów, czyli albo dłuższej historii (dane sprzed 2016, czego nie mamy bez płatnych źródeł), albo szerszego rynku (inne sektory/giełdy z własnymi epizodami VIX, nie tylko US semi). Osobna, świeża pre-rejestracja i test na nowych danych — nie na tych samych 17 epizodach.

## 2. Repozytoria GitHub i biblioteki (agent, zweryfikowane gdzie się dało)

| Kategoria | Repo | Ocena | Decyzja |
|---|---|---|---|
| Anty-przeuczenie | `pypbo` (esvhd), `alphaengine`/`quantOSC` (PyPI) | PBO/CPCV/DSR gotowe, ale jakość/testy niepotwierdzone | NIE instalować w ciemno; `pip install` zablokowany klasyfikatorem tej sesji — i tak lepiej zweryfikować kod przed zaufaniem mu |
| Anty-przeuczenie | Deflated Sharpe Ratio | wzór Bailey-López de Prado | **Zaimplementowany samodzielnie** (`scripts/deflated_sharpe.py`) — patrz pkt 1, bez zależności od niezweryfikowanego pakietu |
| Anty-przeuczenie | Holm/Bonferroni | brak gotowego finansowego pakietu | Mamy własną, sprawdzoną niezależnym przeliczeniem implementację w `factor_tests_broad.py` — wystarcza |
| Analiza czynników | alphalens-reloaded, vectorbt, qlib (Microsoft) | dojrzałe, ale żaden nie ma natywnego Holm/CPCV/PBO/DSR, a qlib/vectorbt to przerost formy dla 70-145 spółek | Nie integrować |
| Dane SEC EDGAR | `dgunning/edgartools` (MIT) | upraszcza companyfacts, ale point-in-time (`filed` vs `period_end`) niepotwierdzone w dokumentacji | Do ręcznej weryfikacji w kodzie, zanim zastąpiłby nasz własny parser — nie zmieniamy teraz działającego kodu bez pewności |
| Ceny delistingów | — | NIE ZNALEZIONO żadnego darmowego repo łączącego SEC Form 25/15 z cenami | Potwierdza wcześniejszy wniosek: to luka rynkowa, trzeba płacić (EODHD/Norgate) albo żyć bez tego |
| Czynniki z literatury | `bkelly-lab/jkp-data` (JKP, 153 czynniki, JF 2023) | dane firm-level tylko przez płatny WRDS; same zwroty czynników darmowe na JKPfactors.com | Można skopiować FORMUŁY i tak liczyć na naszym uniwersum EDGAR — osobne zadanie, nie teraz |
| Insider clusters | — | NIE ZNALEZIONO gotowego kodu | Już zaimplementowane od zera w `scripts/literature_factors.py` |
| Sektor/makro timing | — | NIE ZNALEZIONO projektu łączącego FRED z timingiem SOX/SMH | Też zaimplementowane od zera w `scripts/sector_timing.py` |

**Podsumowanie:** żadna biblioteka nie rozwiązuje za nas rdzenia problemu (zbyt mała, skorelowana próbka). Jedyna realna luka do wypełnienia gotowym kodem to ewentualnie `edgartools` jako szybszy parser EDGAR — ale wymaga weryfikacji point-in-time przed zamianą.
