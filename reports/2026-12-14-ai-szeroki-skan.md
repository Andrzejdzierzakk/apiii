# Szeroki skan AI (3–6 m) + plan podatkowy — 2026-12-11 (sesja decyzyjna), raport 2026-12-14

## 1. Werdykt w 6 punktach
1. Uniwersum 80 spółek AI (11 segmentów); ilościowe bramki H1–H4 + płynność przechodzi 25 [PRZETESTOWANE].
2. Bramki ilościowe + H5 = „brak” + dostępność XTB spełniają tylko spółki już sprawdzone wcześniej: ASM.AS, ASML, AMAT (ASM ma już 14,9% portfela ⇒ limit 15% wiąże) — dla 8035.T, MPWR, CLS, ANET, VRT, TXN subagenci zwrócili H5 = „nie wiem” [NIEZWERYFIKOWANE] ⇒ bramka NIE PRZECHODZI (reguła CLAUDE.md).
3. Najwyższe wyniki 3–6 m mają pamięci (SK hynix, WDC, STX, MU, SNDK) — wszystkie odpadają na H1 (marża <40%) i/lub H4; to zakład na cykl cen DRAM/NAND, nie na jakość [PRZETESTOWANE].
4. Pewniejszy „zysk soon” niż typowanie odbicia: tarcza CTLH ≈2000 PLN (2026) + opcjonalnie 1323 PLN z nadwyżki strat (przeniesienie na 2027+) [PRZETESTOWANE arytmetycznie].
5. Od 1.01.2027: IKE 30 099 PLN (limit 2026 już wykorzystany) i OKI (zwolnienie do 100 tys. PLN aktywów) — miejsce na transakcje 3–6 m bez bieżącej Belki [CYTOWANE-snippet; szczegóły OKI NIEZWERYFIKOWANE].
6. „Nie robić nic” pozostaje w rankingu; przy reżimie B (VIX 23,25) i medianie SOX +0,4% po 40 sesjach przewaga wejścia przed wynikami (styczeń/luty) jest statystycznie niewielka [PRZETESTOWANE — data/base_rate_sox.json].

## 2. Ranking 3–6 m (top 20 z 80; pełna tabela: data/ai_scan_summary.md)
Wynik = percentyle: rewizje 25, niespodzianki 15, momentum 12-1 15, wycena (PEG) 15, jakość 15, dyslokacja 15; brak danej = 25. percentyl [ZAŁOŻENIE — wagi własne, nie z matrycy D4].

| # | Ticker | Segment | Wynik | Rew. 90d | Mom 12-1 | Od szczytu | fwd P/E | Bramki ilościowe | H5 | XTB |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 000660.KS | Foundry/pamięci/st | 79.2 | +13.6% | +133% | -60% | 2.2 | H1N H2N H3T H4T plynT ✗ | nie wiem | tak (w p |
| 2 | WDC | Foundry/pamięci/st | 78.1 | +25.0% | +72% | -59% | 8.2 | H1N H2T H3T H4N plynT ✗ | nie wiem | nie wiem |
| 3 | ALAB | Chipy AI/compute | 73.4 | +13.1% | +41% | -61% | 27.5 | H1T H2? H3T H4N plynT ✗ | nie wiem | nie wiem |
| 4 | STX | Foundry/pamięci/st | 71.9 | +15.9% | +85% | -53% | 8.4 | H1N H2T H3T H4T plynT ✗ | nie wiem | nie wiem |
| 5 | MU | Foundry/pamięci/st | 70.8 | +17.8% | +208% | -38% | 4.0 | H1N H2T H3T H4N plynT ✗ | nie wiem | tak (w p |
| 6 | LITE | Sieci/optyka | 69.9 | +20.4% | +77% | -49% | 15.2 | H1n/d H2N H3T H4T plynT ✗ | nie wiem | nie wiem |
| 7 | SNDK | Foundry/pamięci/st | 69.6 | +7.2% | +320% | -71% | 2.6 | H1N H2? H3T H4N plynT ✗ | nie wiem | nie wiem |
| 8 | MRVL | Chipy AI/compute | 68.6 | +28.9% | +83% | -53% | 18.3 | H1T H2N H3T H4N plynT ✗ | nie wiem | tak |
| 9 | 8035.T | Sprzęt fab | 68.3 | +13.6% | +44% | -51% | 17.4* | H1T H2T H3T H4T plynT ✓ | nie wiem | nie wiem |
| 10 | 6857.T | Sprzęt fab | 68.2 | +24.3% | +54% | -39% | 111.8 | H1T H2T H3T H4? plynT ✗ | nie wiem | nie wiem |
| 11 | SMCI | Serwery | 68.0 | +30.4% | -13% | -57% | 3.2 | H1n/d H2T H3T H4N plynT ✗ | nie wiem | nie wiem |
| 12 | DELL | Serwery | 67.9 | +23.6% | +166% | -49% | 9.0 | H1n/d H2T H3T H4N plynT ✗ | nie wiem | nie wiem |
| 13 | HPE | Serwery | 67.1 | +20.3% | +99% | -43% | 7.2 | H1n/d H2N H3N H4N plynT ✗ | nie wiem | nie wiem |
| 14 | MPWR | Chipy AI/compute | 66.5 | +34.1% | +51% | -19% | 29.3 | H1T H2T H3T H4T plynT ✓ | nie wiem | nie wiem |
| 15 | AEIS | Sprzęt fab | 65.0 | +18.0% | +5% | -46% | 11.9 | H1N H2N H3T H4T plynT ✗ | nie wiem | nie wiem |
| 16 | AMD | Chipy AI/compute | 62.5 | +13.3% | +150% | -35% | 24.3 | H1T H2N H3T H4T plynT ✗ | brak | tak |
| 17 | CLS | Sieci/optyka | 62.3 | +12.5% | -30% | -57% | 9.3 | H1n/d H2T H3T H4T plynT ✓ | nie wiem | nie wiem |
| 18 | NVDA | Chipy AI/compute | 62.0 | +6.6% | -5% | -47% | 7.7 | H1T H2T H3T H4N plynT ✗ | jest (fail) | tak (w p |
| 19 | ANET | Sieci/optyka | 61.8 | +17.0% | +49% | -13% | 32.7 | H1n/d H2T H3T H4T plynT ✓ | nie wiem | nie wiem |
| 20 | ASM.AS | Sprzęt fab | 60.5 | +12.8% | +40% | -43% | 18.0 | H1T H2T H3T H4T plynT ✓ | brak | tak (w p |

`*` fwd P/E Yahoo uznany za błędny (np. 8035.T: forwardEps 1 280 JPY vs trailing 178 JPY) i zastąpiony P/E TTM/(1+g) [PRZETESTOWANE wykrycie; ZAŁOŻENIE korekty]. Ceny/wyceny: [PRZETESTOWANE] (Yahoo, sesja 2026-12-11); rewizje i niespodzianki: [CYTOWANE] (konsensus Yahoo).

## 3. Karty finalistów (przeszli bramki ilościowe)
Slot = 3500 USD ≈ 14 462 PLN; limit 15% = 34 930 PLN [PRZETESTOWANE]. Scenariusze: log-normalny, dryf 0, σ = zmienność 60 s — to szerokość niepewności, nie prognoza [ZAŁOŻENIE].

| Ticker | Wynik | 20 s | σ roczna | 3 m P10/P50/P90 | 6 m P10/P50/P90 | β SMH | Wyniki | Ekspozycja teraz | H5 | XTB | Główne ryzyko |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 8035.T | 68.3 | -17% | 72% | -41%/-6%/+49% | -54%/-12%/+69% | 0.43 | 2027-02-05 | 0 PLN (0.0%) | nie wiem | nie wiem | nie wiem (z wyszukiwania: brak jawnej wzmianki; typowo eksport do Chin |
| MPWR | 66.5 | -6% | 89% | -49%/-9%/+60% | -63%/-18%/+84% | 1.23 | 2027-02-04 | 0 PLN (0.0%) | nie wiem | nie wiem | ostrożność wokół laptopów i zapasów; wycena po silnym wzroście [CYTOWA |
| CLS | 62.3 | -20% | 90% | -49%/-10%/+61% | -64%/-18%/+85% | 1.08 | 2027-01-27 | 0 PLN (0.0%) | nie wiem | nie wiem | spalanie gotówki: FCF 2026 obcięty do $460 mln, ujemny przepływ w 2027 |
| ANET | 61.8 | -8% | 68% | -39%/-6%/+46% | -52%/-11%/+65% | 0.86 | 2027-02-09 | 0 PLN (0.0%) | nie wiem | nie wiem | nie wiem [NIEZWERYFIKOWANE]; ZAŁOŻENIE: capex hyperscalerów i wycena |
| ASM.AS | 60.5 | -11% | 61% | -35%/-5%/+41% | -47%/-9%/+58% | 0.7 | 2027-02-23 | 34 761 PLN (14.9%) | brak | tak (w portfelu XTB) | nie wiem |
| VRT | 59.4 | -18% | 87% | -48%/-9%/+59% | -63%/-17%/+82% | 1.13 | 2027-02-10 | 0 PLN (0.0%) | nie wiem | nie wiem | Wycena i zmienność: akcje -50% od maja wg capital.com; wrażliwość na c |
| ASML | 58.0 | -12% | 53% | -31%/-3%/+36% | -42%/-7%/+51% | 0.72 | 2027-01-27 | 8 018 PLN (3.4%) | brak | tak (w portfelu XTB) | nie wiem |
| TXN | 57.4 | -12% | 58% | -34%/-4%/+39% | -45%/-8%/+55% | 0.79 | 2027-01-26 | 0 PLN (0.0%) | nie wiem | nie wiem | Wycena: P/E ok. 36x (tradingkey.com) po wzroście ok. 62% YTD (trefis.c |
| AMAT | 54.6 | -19% | 79% | -44%/-8%/+54% | -58%/-15%/+75% | 1.14 | 2027-02-11 | 6 606 PLN (2.8%) | brak | tak (w portfelu XTB) | nie wiem |
| ARM | 53.2 | -21% | 98% | -53%/-11%/+66% | -68%/-21%/+91% | 1.36 | 2027-02-03 | 0 PLN (0.0%) | nie wiem | tak | Wrażliwość na sentyment AI, akcje -53% w 6 mies. (swingtradebot.com 7. |

Odczyt [ZAŁOŻENIE]: przy σ 58–98% rocznie przedział P10–P90 na 3 m to ok. ±40–60 pp — ranking przesuwa szanse o kilka pp, nie gwarantuje kierunku.

## 4. Koncentracja (D5, ρ = 0,8)
- Udział semi dziś: 60.19% [PRZETESTOWANE]; nie-semi AI z korelacją 60 s do SMH ≥ 0,75: CLS, ANET, VRT — traktowane jako ten sam czynnik (ρ ≈ 0,8) [ZAŁOŻENIE]. Dywersyfikacja „poza semi” przez CLS/ANET/VRT jest pozorna.
- Po CTLH (S1) udział semi spada do 40.8% — powstaje zapas do progu 65% ≈ 56 354 PLN na AI/semi łącznie [PRZETESTOWANE — data/sequence_plan.json].
- Jeden slot 3500 USD = 6.2% portfela; żaden nowy finalista nie ma dziś ekspozycji, więc limit 15% nie wiąże przy 1–2 slotach [PRZETESTOWANE].

## 5. Podatki — co realnie zmniejsza Belkę (tylko legalne narzędzia)
| # | Ruch | Kwota bazowa | Efekt podatkowy | Termin | Pewność |
|---|---|---|---|---|---|
| 1 | CTLH koszyk (LRCX EUR, ASM EUR, NVDA×2, MU 54%) | strata 10526 PLN | −2000 PLN Belki 2026 | UE do 29.12, USA do 30.12 (z buforem 28/29.12) | [PRZETESTOWANE] arytmetyka; [ZAŁOŻENIE] moment = rozliczenie |
| 2 | Nadwyżka strat (czyste linie/reszty poza koszykiem: AMAT EUR 2306, MU USD 914, ASML EUR 1776, GOOGL PLN 1122, 000660.KS EUR 846) | 6965 PLN | −1323 PLN Belki — w 2027+ (max 50% straty rocznie, 5 lat) lub w 2026 przez „step-up” LLY | jak wyżej | [PRZETESTOWANE] arytmetyka; [CYTOWANE] zasada 5 lat/50% |
| 3 | IKE 2027 (BOŚ/XTB) — transakcje 3–6 m w IKE zamiast na XTB opodatkowanym | 30 099 PLN | 0 PLN Belki w trakcie; wypłata po 60 r.ż. bez podatku; zwrot przed 60 r.ż. = 19% (podstawa: NIE WIEM) | od 2.01.2027 | [CYTOWANE-snippet] limit; [NIEZWERYFIKOWANE] podstawa zwrotu |
| 4 | OKI (ustawa Dz.U. 2026 poz. 1098, od 1.01.2027) | do 100 000 PLN aktywów | zysk zwolniony z Belki do limitu; powyżej podatek od wartości (0,85–1%?) | gdy broker otworzy OKI | [CYTOWANE-snippet]; stawka/konstrukcja i dostępność u XTB/BOŚ [NIEZWERYFIKOWANE] |
| 5 | IKZE 2027 | 12 039,60 PLN | zwrot PIT 1445 PLN (12%) / 3853 PLN (32%); blokada do 65 r.ż.; wypłata 10% ryczałt | 2027 | [CYTOWANE-snippet] |
| 6 | Nie realizować zysków w 2026 (LLY +13 130, UNH +2 188, AVGO +1 350 PLN) | 20824 PLN | odroczenie 3956 PLN Belki | — | [PRZETESTOWANE] |

Wartość odroczenia (kapitał 28 000 PLN, 8 lat — horyzont domu): przy 8%/rok IKE przed 60 r.ż. +1029 PLN, po 60 r.ż. +5556 PLN; przy 12%/rok +2666 / +10518 PLN vs XTB z coroczną realizacją [PRZETESTOWANE arytmetycznie; ZAŁOŻENIE: zwrot opodatkowany tylko od zysku, stopy zwrotu umowne].

Pułapki:
- Wash-sale: w PL brak reguły wprost, ale odkupienie tego samego papieru zaraz po stracie (np. AMAT EUR → AMAT USD) może zostać zakwestionowane jako „sztuczne” (GAAR, art. 119a Ordynacji) [CYTOWANE-snippet; ryzyko dla małych kwot NIEZWERYFIKOWANE]. Bezpieczniej: strata na A, ekspozycja przez inny papier B.
- FIFO (art. 24 ust. 10 PIT): linie mieszane (ASM PLN z partią +2 741 PLN, TSM PLN) — sprzedaż może zrealizować partie zyskowne; wyłączone z koszyka [PRZETESTOWANE wyłączenie; CYTOWANE zasada].
- Moment podatkowy dla akcji zagranicznych (dzień transakcji vs rozliczenia) — brak interpretacji KIS w wynikach; bufor 1 sesji [NIEZWERYFIKOWANE].
- Belka nie znika — legalnie można ją zmniejszyć stratami, odroczyć i przesunąć zyski do IKE/OKI. Gwarancji 0 PLN podatku nie ma.

## 6. Sekwencja (najmądrzejsze kroki „soon”)
| Okno | Krok | Uwagi |
|---|---|---|
| 15–19.12 | Weryfikacja H5/H7 dla 8035.T, MPWR, CLS, ANET, VRT, TXN (dostępność na XTB, ułamki); sprawdzenie u XTB/BOŚ terminu OKI | bez zmian w pozycjach; OpEx 18.12 |
| 21–23.12 (twardo UE 29.12, USA 30.12) | S1 CTLH: koszyk 10526 PLN → tarcza 2000 PLN; wariant +: dalsze czyste straty (nadwyżka 6965 PLN) | zlecenia z limitem, nie w pierwszych 15–30 min; płynność świąteczna |
| 22–30.12 | S2: slot 1 z 7 000 USD wg istniejącego planu (AMAT — jedyny z pełną matrycą) albo „nie robić nic” | bez uśredniania w dół |
| 2–9.01.2027 | IKE 2027 30 099 PLN (np. z wpływów CTLH 45 156 PLN): miejsce na najwyżej punktowane nazwy 3–6 m po potwierdzeniu H5/H7 | transakcje krótkoterminowe w IKE nie generują bieżącej Belki |
| 14–21.01 (TSMC) → 26.01–10.02 (TXN, CLS, ARM, MPWR, 8035.T, ANET, VRT) | S3/S4: slot 2 i +10 000 PLN warunkowo — po wynikach, przy czystym H5 | daty wyników [CYTOWANE — Yahoo]; ANET/8035.T z subagentów: nie wiem |

## 7. Ranking opcji (z „nie robić nic”)
| Opcja | Oczekiwany efekt | Pewność |
|---|---|---|
| CTLH + przeniesienie nadwyżki strat | +2000 PLN (2026) + do 1323 PLN (2027+) niezależnie od rynku | wysoka [PRZETESTOWANE] |
| IKE 2027 jako „wehikuł” transakcji 3–6 m | 19% zysku z tych transakcji nie płacone teraz | średnia [CYTOWANE / zwrot przed 60 NIEZWERYFIKOWANE] |
| Slot 1 w AMAT (pełna matryca, D4 32,3) | rozkład 3 m P10/P90 ±~45% wokół zera | niska przewaga [ZAŁOŻENIE] |
| Slot w nowym finaliście (8035.T/MPWR/CLS/ANET/VRT) | wyższy wynik 3–6 m, ale H5/H7 = nie wiem | niespełniona bramka |
| Pamięci (SK hynix, MU, WDC, STX, SNDK) | najwyższe wyniki momentum/rewizji, ale H1/H4 ✗ — cykl | poza matrycą |
| Nie robić nic (poza CTLH) | 0 PLN ryzyka nowej pozycji; gotówka 7 000 USD czeka na wyniki styczeń/luty | zawsze dostępna |

## 8. Pewność dowodów i obejścia
- [PRZETESTOWANE]: ceny, zmienność, β, marże, ROIC, ND/EBITDA, Altman, Beneish (Yahoo/SEC, kod `scripts/ai_universe_scan.py`); arytmetyka podatkowa (`scripts/tax_optimizer.py`).
- [CYTOWANE]: konsensus EPS i niespodzianki (Yahoo), limity IKE/IKZE 2027, status OKI (snippety WebSearch).
- [NIEZWERYFIKOWANE]: H5 i dostępność na XTB dla nowych finalistów, podstawa podatku przy zwrocie IKE, szczegóły OKI, moment podatkowy.
- Obejścia: (1) fwd P/E Yahoo 8035.T zły (forwardEps ×7 vs trailing) → wykrycie regułą TTM/fwd > 2,5×(1+g) i zastąpienie; (2) WebFetch na podatki.gov.pl/xtb.com zablokowany → WebSearch snippety; (3) aktualność cen spółek JP/KR/EU przeliczona kursami Yahoo (JPY=X, KRW=X, EURUSD=X).

## 9. Red-Team (izolowany audytor, tylko ten raport + portfolio.yaml)
1. **Ranking to pozorna precyzja.** Wagi są „własne, nie z matrycy D4”, a brak danej liczy się jako 25. percentyl. Różnica 7,8 pkt między 8035.T (68,3) a ASM.AS (60,5) ginie w przedziale P10–P90 na 3 m wynoszącym „±40–60 pp”. Scenariusze mają dryf 0 i zależą tylko od σ, więc wynik rankingu w ogóle do nich nie wchodzi [CYTOWANE].
2. **Plan sam stwarza ryzyko GAAR.** S2 kieruje slot 1 w AMAT, a nadwyżka strat obejmuje „AMAT EUR 2306”. To dokładnie przykład „AMAT EUR → AMAT USD” z sekcji pułapek [CYTOWANE].
3. **Ryzyko podwójnego liczenia.** Te 1323 PLN z przeniesienia wymagają przyszłych zysków na XTB. Plan jednocześnie odracza LLY (+13 130 PLN) i przenosi handel do IKE/OKI. Z kolei „step-up LLY” znosi odroczenie 3956 PLN, więc tych efektów nie można sumować [CYTOWANE; wniosek ZAŁOŻENIE].
4. **Spadek semi do 40,8% jest tylko księgowy.** Wpływy z CTLH (45 156 PLN) wracają w AI przez IKE (30 099 PLN) i sloty. Uniwersum to wyłącznie 80 spółek AI, a jedyną alternatywą jest „nic” [CYTOWANE].
5. **Skala.** Tarcza 2000 PLN to 0,86% portfela. P10 na 3 m dla jednego slotu (−41% × 14 462 PLN) to ≈ −5 930 PLN [PRZETESTOWANE arytmetycznie].

### Korekty po Red-Teamie
- Ad 2 [PRZETESTOWANE]: jeśli slot 1 idzie w AMAT, linia AMAT EUR zostaje poza harvestem. Nadwyżka spada wtedy z 6 965 do 4 659 PLN, a tarcza z 1 323 do ≈885 PLN.
- Ad 3 [ZAŁOŻENIE]: przeniesienie straty i step-up LLY wykluczają się — trzeba wybrać jedno. Przeniesienie ma wartość tylko wtedy, gdy w latach 2027–2031 powstaną opodatkowane zyski poza IKE/OKI (np. przyszła realizacja LLY, UNH, AVGO). Tarczę 2026 (2 000 PLN) i odroczenie LLY można sumować. Step-upu z odroczeniem LLY sumować nie można.
- Ad 1 i 5: ranking służy do kolejności weryfikacji H5/H7, nie do szacowania zysku. Wielkość slotu ma uwzględniać P10 ≈ −41% na 3 m.
- Ad 4: wpływy z CTLH nie muszą wracać do AI. W rankingu opcji „nie robić nic” lub instrument spoza AI to pełnoprawne warianty. Udział semi + AI po reinwestycji należy liczyć łącznie (ρ 0,8).
