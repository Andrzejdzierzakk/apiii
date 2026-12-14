## 9. Red-Team (izolowany audytor: tylko ten raport + portfolio.yaml)
1. **Stopa bazowa jest słaba.** Mediana „+5,7 pp, n=754” pochodzi z nakładających się okien 63 s z 3 lat jednego reżimu AI. Niezależnych epizodów jest najwyżej kilkadziesiąt. Raport sam przyznaje survivorship bias, ale go nie mierzy. Przy P10 −19,8 pp wynik jest nieodróżnialny od szumu.
2. **Ranking to w praktyce AI-beta.** 6 z 7 „Kapit.” (CAMT, CLS, 8035.T, AMAT, ARM, VRT) to AI/semi. Do tego 80,9% kapitału i 99,4% wariancji w jednym czynniku. Raport podaje 80,9%, a portfolio.yaml 60,19% semi, czyli powyżej progu 65% albo nie, zależnie od definicji.
3. **Anty-FIFO.** Art. 24 ust. 10 PIT nakazuje FIFO. Harvest „3 088 PLN” bez „+2 741 PLN” może być nieważny podatkowo: netto linia ASM daje tylko −346 PLN.
4. **GAAR.** Raport podaje dwa progi: 100 000 PLN (z zastrzeżeniem, że aktualnego tekstu ustawy nie zweryfikowano) i 3 mln PLN z blueprintu. Przy korzyści ~2 000 PLN to mało istotne, ale świadczy o niechlujności.
5. **Żadna spółka nie przechodzi bramek.** H5 to „nie wiem”/„brak” dla całego top 8, XTB to „nie wiem” dla CAMT, CLS i 8035.T, a VIX 23,25 < 25. Zgodnie z regułą „brak danej = bramka NIE PRZECHODZI” żadna spółka nie jest okazją.

### Odpowiedź na Red-Team
- Ad 1 — zgoda [PRZETESTOWANE/ZAŁOŻENIE]. Stopa bazowa służy jako kotwica rozkładu (P10 ≈ −20 pp), a nie jako dowód przewagi. Następny krok: test z niezależnymi epizodami (1 obserwacja na spółkę na epizod), np. alphalens-reloaded lub skfolio z purged CV.
- Ad 2 — obie liczby są poprawne, ale mierzą co innego.
  - 60,19% to sam semi w CAŁYM portfelu, razem z gotówką (definicja portfolio.yaml i progu 65%).
  - 80,9% to semi + AI (z hyperscalerami GOOGL i AMZN oraz software AI) w kapitale ulokowanym w akcjach (definicja HRP).
  - Próg 65% dotyczy pierwszej definicji. Ryzyko czynnikowe opisuje druga.
- Ad 3 — zgoda. Raport nazywa anty-FIFO wyłącznie opcją [NIEZWERYFIKOWANE]. Bez interpretacji KIS linia ASM PLN pozostaje poza koszykiem, a w najgorszym wariancie (FIFO) daje netto tylko −346 PLN [PRZETESTOWANE arytmetycznie].
- Ad 5 — częściowa korekta.
  - AMAT i ASM mają H5 = „brak” [z wcześniejszego researchu] i są dostępne na XTB, bo leżą w portfelu. Bramki H1–H7 przechodzą [PRZETESTOWANE/CYTOWANE].
  - Niespełniony jest warunek reżimu: VIX 23,25 to reżim B, czyli tryb watchlisty i rotacji podatkowej (D2).
  - Wniosek się nie zmienia: przy reżimie B nowych spółek nie uznaje się za okazję do wejścia, tylko za listę obserwacyjną z wyzwalaczem VIX > 25 w 2 źródłach albo czystym H5 po wynikach styczeń/luty.
