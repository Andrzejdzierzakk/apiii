# Poprawa modelu odbicia — badanie czynników i model v2 (2026-12-14)

Skrypt: `scripts/factor_research.py` (`main`, `--deep`, `--robust`, `--v2`, `score_today()`). Dane: `data/factor_research.json`. Audyt metodologii: izolowany subagent Opus.

**Panel** [PRZETESTOWANE]:
- 79 dat co 20 sesji w reżimie przeceny (SMH ≤ -15% od szczytu), 2003–2026; 3 249 obserwacji z 59 spółek.
- Cel: nadwyżka nad SMH w 60 s. Dodatkowo wersja skorygowana o betę: r − β·r_SMH.
- Ten sam cel dla testowanych czynników: 10 cenowych i 4 fundamentalne z kwartalnych danych SEC XBRL, punkt-w-czasie.

## 1. Co działa, a co nie

Przedziały 90% z bootstrapu po epizodach. Efektywne n to liczba epizodów, nie liczba dat.

| Czynnik | Cały panel: IC (90% CI) | Po korekcie o betę | Reżim głęboki SMH ≤ -30% (5 epizodów) | Werdykt |
|---|---|---|---|---|
| **przychód r/r (rev_g)** | **+0,15 (0,05; 0,25)**, 9 epizodów, wszystkie LOO > 0 | **+0,105 (0,02; 0,19)** | +0,10 (tylko 2022) | **jedyny odporny czynnik wyboru spółek**: działa przy rosnącym i spadającym SMH |
| zmienność idiosynkratyczna | +0,07 (-0,01; 0,14) | +0,05 | **+0,11 (0,02; 0,21)** po korekcie o betę | działa tylko w głębokiej przecenie i tylko gdy SMH potem rośnie (+0,17); przy dalszym spadku -0,16 |
| głębokość spadku (dd52) | -0,07 | 0,00 | -0,18 (-0,32; -0,06): głębszy spadek = lepiej | jak wyżej: to zakład na odbicie sektora, nie wybór spółki |
| beta | +0,06 | **-0,12** (-0,20; -0,05) | +0,13, po korekcie -0,03 | sama beta to tylko dźwignia na kierunek rynku |
| SUE | +0,05 (-0,10; 0,20) | +0,05 | 1 epizod | nieistotne |
| momentum 12-1 | +0,01 | +0,01 | -0,12 (przegrani odbijają) | nieistotne |
| residual 20 s, zwrot 5/20 s, jakość marż, Δ marży | ≈ 0 albo ujemne | — | — | **usunąć z rankingu** |

## 2. Model v2

**Reguła:**
- Reżim głęboki (dziś SMH -36%): v2 = 0,50·rank(przychód r/r) + 0,25·rank(zmienność idiosynkratyczna) + 0,25·rank(głębokość spadku).
- Reżim umiarkowany: tylko przychód r/r.
- Filtr: przychód r/r ≤ 0 spada na koniec rankingu.
- Wagi z ściągnięciem do zera zgodnie z zaleceniem audytu.

**Walidacja** (32 daty z pokryciem fundamentów, 2011–2026, 9 epizodów) [PRZETESTOWANE]:

| | IC (90% CI) | Top 5 − mediana, 60 s (90% CI) | IC po korekcie o betę |
|---|---|---|---|
| **v2** | **+0,134 (0,05; 0,22)** | **+6,5 pp (0,9; 12,3)** | **+0,097 (0,03; 0,17)** |
| stary model (dyslokacja + residual) | +0,038 (-0,03; 0,10) | +3,4 pp (-1,8; 9,1) | +0,009 |

⚠ Wagi v2 dobrałem po obejrzeniu tych samych danych [ZAŁOŻENIE: to test stabilności, nie dowód out-of-sample]. Do tego dochodzi błąd przeżycia, bo uniwersum to dzisiejsze spółki. Uczciwie: v2 jest **lepiej uzasadniony niż stary model**, ale przewaga jest skromna.

## 3. Ranking v2 dziś (SMH -36%, reżim głęboki)

Najpierw cała pula 59 spółek [PRZETESTOWANE]. Top v2 to SNDK, CRWV, SMCI, CRDO, CLS, ALAB, DELL, NVDA. **Wszystkie poza CLS nie przechodzą twardych bramek H1–H4** (najczęściej Altman, H4). Bramki zostają, bo ten test ich nie sprawdzał.

Spółki, które przeszły bramki, według v2:

| # w puli 59 | Spółka | v2 | Przychód r/r | Zmienność idio. | Od szczytu | Stary model (asymetria) |
|---|---|---|---|---|---|---|
| 5 | **CLS** | 0,82 | +83% | 0,58 | -57% | 5 |
| 13 | **VRT** | 0,69 | +61% | 0,48 | -54% | 4 |
| 23 | AVGO | 0,55 | +85% | 0,40 | -27% | — |
| 27 | MPWR | 0,52 | +63% | 0,42 | -19% | — |
| 30 | **CAMT** | 0,50 | +27% [ZAŁOŻENIE] | 0,51 | -59% | 5 |
| 32 | ARM | 0,49 | +27% | 0,44 | -64% | — |
| 39 | **TSM** | 0,42 | +61% [CYTOWANE: przychody miesięczne] | 0,19 | -32% | **7** |
| 43 | KLAC | 0,36 | +29% | 0,31 | -53% | 5 |
| 45 | **AMAT** | 0,33 | +25% | 0,32 | -57% | **6** |

**Wnioski dla decyzji:**
- **TOP 3 wg v2 spośród finalistów to CLS, VRT i CAMT.** TSM i AMAT spadają, bo w reżimie głębokiej przeceny są „za spokojne”. TSM ma niską zmienność idiosynkratyczną i najpłytszy spadek, a AMAT najniższą dynamikę przychodów.
- To odwraca poprzednie TOP 3. Różnica wynika z tego, że **v2 w głębokiej przecenie zakłada odbicie sektora**: komponenty zmienności i spadku działały historycznie tylko wtedy, gdy SMH potem rósł. Jeśli sektor dalej spada, CLS i VRT stracą więcej niż TSM.
- **Odporna część v2, czyli przychód r/r, nie odrzuca TSM:** +61% to drugi wynik wśród finalistów. Konserwatywny kompromis: TSM jako rdzeń (przychody), CLS i VRT jako ekspozycja na odbicie [ZAŁOŻENIE: decyzja użytkownika].
- **CLS ma flagę rozwodnienia +9,6% r/r**, której v2 nie mierzy.
- NVDA i MU (Twój koszyk strat) mają wysoki v2: #8 i #14. Realizacja straty i odkup tych samych spółek to ryzyko GAAR, więc realizacja straty i dalsze trzymanie spółek to osobne decyzje.

## 4. Czego nie da się tu poprawić i co dalej
1. **Uniwersum ze spółkami wycofanymi z giełdy:** wymaga płatnej bazy CRSP. Bez tego premia za zmienność jest zawyżona.
2. **Bramki H1–H4:** potrzebny osobny test, czy spółki odrzucone przez Altmana historycznie radziły sobie gorzej. To kolejny krok.
3. **Rewizje EPS i H5:** brak archiwum punkt-w-czasie, więc zostają oceną jakościową.
4. Za 1 kwartał: zapis rankingu v2 z dzisiejszą datą (`data/factor_research.json` → `dzis`). Po 60 sesjach rozliczenie, czyli prawdziwy test out-of-sample.
