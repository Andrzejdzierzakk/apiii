# Optymalizacja ruchów wg silnika (18.12.2026)

Skrypt: `scripts/optimize_moves.py` → `data/views/optimize_moves.json`. Przeszukano wszystkie zestawy zamknięć linii (do 11 z 18 linii; linie z ryzykiem FIFO wyłączone), alokację 3 najlepszych celów na konto, koszty FX XTB (0,5%/noga w walucie obcej, wejście + wyjście), prowizję IKE 0,29%/noga i podatek. Opis/planowanie, NIE test czynnika, bez nowej próby.

## Korekta wcześniejszej oceny [PRZETESTOWANE rachunek]
Zbicie Belki za 2026 stratą z rotacji jest ODROCZENIEM, nie trwałą oszczędnością: zamiennik kupiony taniej ma niższą cenę nabycia, więc przy sprzedaży z zyskiem podatek wróci (np. PIT-38 za 2027, termin 30.04.2028). Trwała oszczędność tylko, jeśli późniejsze zyski zostaną skompensowane stratami lub pozycja nigdy nie zostanie zrealizowana z zyskiem [ZAŁOŻENIE]. Wcześniejsze sformułowanie „zysk podatkowy praktycznie pewny” było za mocne: pewne jest obniżenie podatku 2026 (do 2 000 PLN), a nie trwały zysk w tej wysokości.

## Wyniki (Δ = oszczędność Belki + alfa silnika − koszty, PLN w 6 mies.; nie robić nic = 0)
| Założenie o podatku | Koszt wyjścia | Najlepszy zestaw | Δ (K=0,000188) | Δ (K=0, brak alfy) |
|---|---|---|---|---|
| A: trwała oszczędność (górna granica) | tak | zamknięcie AMAT, ASML, ASM, LRCX (XTB_EUR), MU (XTB_USD), NVDA ×2 (XTB_PLN): strata 10 526 PLN | **+1 599** | +1 431 |
| B: odroczenie 1 rok, 5% | tak | ASM, LRCX, MU | +138 | +59 |
| C: odroczenie 3 lata | tak | AMAT, ASM, LRCX, MU (strata 6 260 PLN) | +238 | +167 |
| D: odroczenie 1 rok, bez kosztu wyjścia | nie | ASM, LRCX, MU, AVGO + AMZN z IKE | +179 | +59 |

- **Jedyny duży wynik (A) zależy od założenia, że podatek nigdy nie wróci.** Przy realistycznym odroczeniu (B–D) przewaga nad „nie robić nic” to 59–238 PLN, czyli poniżej szumu wyceny i kosztów, których nie da się dokładnie wyliczyć (spread, poślizg) [ZAŁOŻENIE].
- **Alfa silnika jest mała:** 72–225 PLN na pół roku na przesuniętych ok. 35–55 tys. PLN (K = 0,0188 pp na punkt percentyla/6 mies., środek posteriora JKP; dolna granica 80% jest ujemna) [ZAŁOŻENIE z `bramka-jkp-v2`].
- **Szum metody:** percentyle rozszerzone różnią się od oficjalnych o ok. ±15 pkt. Wiarygodna jest tylko różnica grup: AVGO 49, AMZN 51, GOOGL 57 vs cele 88–98 (≥30 pkt). Różnice w górnej grupie (SK Hynix 97,6; ASML 94,2; AMAT 93,3; WDC 93,1; LRCX 91,0; KLAC 90,5; NXPI 89,7; V 89,4; TXN 88,9) są w szumie.

## Rozwiązania (ranking)
1. **Ruch tylko w obrębie sub-kont i walut (bez FX)** — zestaw C: zamknięcie linii LRCX, AMAT, ASM (XTB_EUR, łącznie ok. 20 713 PLN) i MU (XTB_USD, 14 252 PLN). Docelowo w XTB_EUR: SK Hynix, ASML, NVDA (linia EUR); w XTB_USD: WDC, KLAC, NXPI. Strata 6 260 PLN → podatek 2026 niższy o ok. 1 189 PLN (odroczone). Δ ≈ +170…+240 PLN. Uwaga: zamknięcie MU i NVDA ma flagę GAAR przy ponownym wejściu (nie ma go w tym zestawie); LRCX, AMAT, ASM nie wchodzą ponownie.
2. **Pełny cel podatkowy (A)** — tylko jeśli traktujesz oszczędność jako trwałą; strata 10 526 PLN → Belka 2026 = 0 (wcześniej ok. 2 000 PLN). Koszty ok. 604 PLN, w tym FX na sub-koncie PLN (NVDA).
3. **Ruch „jakościowy” z IKE:** AVGO (6 472 PLN) i AMZN (8 631 PLN) → SK Hynix, ASML, AMAT: alfa ok. 122 PLN vs koszty ok. 131 PLN, podatek 0. Zysk netto ≈ 0 (bez przewagi).
4. **Nie robić nic:** Δ = 0, bez kosztów; Belka za 2026 ok. 2 000 PLN.

## Co NIE jest wynikiem silnika
Silnik nie przewiduje kierunku sektora. W ~6 mies. upside wynika głównie z wzrostu całego sektora: po podobnych korektach SMH rósł w 54% przypadków przy medianie +22% (n = 13; `reports/2026-12-18-po-korekcie.md`) [PRZETESTOWANE]. Wybór konkretnych linii zmienia wynik o rząd 0,1–0,5% portfela, a nie o rząd wielkości.
