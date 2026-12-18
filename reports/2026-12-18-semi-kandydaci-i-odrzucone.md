# Półprzewodniki: kandydaci i odrzucone (18.12.2026)

Źródło: zamrożony ranking v5_cap1B (forward-log 2026-12-15, prereg #51; cechy z bramki JKP: rentowność, FCF/kapitalizacja, rezydualne momentum), widok `scripts/semi_v5_view.py` → `data/views/semi_v5_2026-12-15.json`. Bez nowej próby (odczyt istniejącego rankingu).

## Szansa (uczciwie)
- Najlepszy znany dowód (JKP, posterior USA): górny kwintyl vs średnia ok. +1,5 pp/rok brutto, dolna granica 80% netto < 0 [PRZETESTOWANE, `reports/2026-12-15-bramka-jkp-v2.md`].
- Przełożenie na szansę pobicia średniej w 6 mies.: pojedyncza spółka ok. 51%, koszyk 5–10 spółek ok. 51,5% [ZAŁOŻENIE: sigma rezydualna 30%/6 mies., korelacja reszt 0,3]. 55% nie jest osiągalne żadnym zweryfikowanym czynnikiem.
- Odrzucanie słabych (dolny kwintyl) ma w literaturze większy efekt niż wybór najlepszych [CYTOWANE: Stambaugh, Yu, Yuan 2012, anomalie silniejsze po stronie short].

## Górny kwintyl (Q5) — półprzewodniki
| Spółka | Poz./841 | Portfel | H5 (weto) |
|---|---|---|---|
| LRCX | 2 | tak | — (w portfelu) |
| AMAT | 79 | tak | — |
| NXPI | 87 | nie | brak weta; gwarancja VSMC do ok. 480 mln USD [CYTOWANE: 8-K 11.12.2026] |
| NVDA | 100 | tak | — |
| TXN | 102 | nie | brak weta; dług 2 mld USD, przejęcie SLAB [NIEZWERYFIKOWANE] |
| PENG | 138 | nie | brak weta; zbycie Cree LED, guidance FY27 podniesiony [CYTOWANE: PR 06.10.2026] |
Rewizje EPS i Form 4: nie wiem dla wszystkich.

## Dolny kwintyl (Q1) — odrzucone
SEDG, UCTT, MXL, SITM, AAOI, LASR, AMBA [PRZETESTOWANE: pozycje 675–779/841]. Q2 (słabe): m.in. INTC, LSCC, MTSI, SLAB, SMTC, ICHR, AXTI, COHU, ALGM, SYNA.

## Portfel poza rankingiem (nie wiem)
000660.KS, ASM, ASML, AVGO, TSM, WDC (oraz spoza semi: GOOGL, LLY, UNH, V) — brak w uniwersum US XBRL lub filtrze; bramka NIE PRZECHODZI z braku danej.

## Konflikt z rotacją podatkową
LRCX (#2) i AMAT (#79) są w kombinacji 1 rotacji. Zamknięcie i ponowne otwarcie tej samej spółki = ryzyko GAAR [ZAŁOŻENIE, bez opinii prawnej]. Wariant: zamiennik o podobnym profilu z Q5 (NXPI, TXN) albo SMH.

## Ranking opcji
1. Rotacja (kombinacja 1) + reinwestycja w koszyk Q5 bez tych samych instrumentów (np. NXPI, TXN, NVDA już w portfelu) lub SMH.
2. Rotacja + SMH.
3. Nie robić nic.
Rozliczenie prospektywne v5_cap1B: 2027-03-11 (forward-log).
