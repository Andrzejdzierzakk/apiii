# Test bramek H1–H4 i przebudowa modelu bez przeuczenia, 2016–2026 (2026-12-14)

> **ERRATA 14.12.2026 (po teście szerokim):** spready modeli liczone vs *mediana* uniwersum były zawyżone przez skośność zwrotów. Po przeliczeniu vs średnia: M1 rev_g +2,7 → **+1,3 pp** (placebo p 0,01 bez zmian), M2 v2 +2,6 → +1,1 pp, M3/M4 (z bramkami) → ujemne; holdout M1 +7,5 → +3,1 pp; walk-forward +4,1 → +2,4 pp [PRZETESTOWANE, `data/gates_models.json`]. Testy bramek (przechodzi minus nie) nie były skażone. Ten raport dotyczy wąskiego uniwersum 41 spółek wybranych dziś; w szerokim uniwersum EDGAR rev_g nie działa — model v3 wycofany jako sygnał (`reports/2026-12-14-test-szeroki-edgar.md`).

Skrypty: `scripts/gates_and_models.py` (panel, bramki, modele, placebo, walk-forward, holdout, ogon), `scripts/model_v3_today.py`. Dane: `data/gates_models.json`, `data/model_v3_today.json`.

**Panel** [PRZETESTOWANE]:
- 6 834 obserwacji, 59 spółek, co 20 sesji od 01.2016.
- Bramki punkt-w-czasie z 10-K w SEC XBRL. Beneish pominięty.
- Cel: nadwyżka nad SMH w 60 s, także po korekcie o betę.

## Zabezpieczenia przed przeuczeniem
1. **Pre-rejestracja:** 4 warianty ustalone przed uruchomieniem, bez dopasowywania wag.
   - M1: sam przychód r/r;
   - M2: v2;
   - M3: M1 tylko wśród spółek po bramkach;
   - M4: M2 tylko wśród spółek po bramkach.
2. **Okres rozwoju 2016–2024**, a **holdout 2025–2026** liczony raz, na końcu. Zastrzeżenie: czynnik „przychód r/r” wybrałem wcześniej na panelu 2003–2026, więc holdout nie jest w 100% czysty.
3. **Placebo:** 500 losowych wyborów 5 spółek na każdą datę, z czego wynika p-value.
4. **Walk-forward wyboru modelu:** najlepszy wariant z poprzednich 36 miesięcy (z odstępem 90 dni) stosowany na kolejnej dacie.
5. Bootstrap blokami kwartalnymi.

## 1. Bramki H1–H4 [PRZETESTOWANE]

Różnica zwrotu 60 s: spółki przechodzące minus odpadające.

| Bramka | 2016–2024, nadwyżka (90% CI) | Po korekcie o betę | Holdout 2025–26 | Ochrona przed krachem (> -30% w 60 s): przechodzi / odpada |
|---|---|---|---|---|
| H1 marża brutto | -1,0 pp (-2,7; +0,9) | -0,8 pp | **-9,2 pp** (-13,6; -3,8) | **2,0% / 3,4%**, zmienność 0,22 / 0,30 |
| H2 ROIC | -1,0 pp | **-1,5 pp** (-3,0; -0,2) | -2,7 pp | 2,4% / 2,2% |
| H3 dług netto/EBITDA | 0,0 pp | -0,5 pp | -2,5 pp | 2,3% / 2,2% |
| H4 Altman | -1,1 pp | **-1,7 pp** (-3,2; -0,4) | -2,4 pp | 2,3% / 2,5% |
| Wszystkie | -0,7 pp | -0,9 pp | **-4,6 pp** | 2,2% / 2,4% |

**Wnioski:**
- Bramki **nie wybierają zwycięzców**. Systematycznie odcinają szybko rosnące spółki o niższej marży lub zmiennym bilansie, np. CLS, VRT, DELL i SMCI.
- Dawały jedną realną ochronę: **H1 zmniejsza zmienność i częstość krachów** (2,0% vs 3,4%).
- Uwaga: H4 w skanie zawiera też wskaźnik Beneisha, który karze szybki wzrost przychodów. Dlatego SNDK, MU, ALAB, NVDA i CRDO mają H4N mimo Altmana > 12 [PRZETESTOWANE: `ai_scan.json`].
- ⚠ **Błąd przeżycia działa tu przeciwko bramkom.** Spółki, które upadły, wypadły z próby, a właśnie przed nimi chronią H3 i H4. Test nie może wykazać ich wartości ochronnej [ZAŁOŻENIE].

## 2. Modele

| Model | 2016–24: top 5 − mediana (90% CI) | p placebo | Po korekcie o betę | Holdout 2025–26 (p placebo) |
|---|---|---|---|---|
| **M1 przychód r/r** | **+2,7 pp (0,6; 4,4)** | **0,01** | +1,9 pp (0,1; 3,4) | +7,5 pp (0,04) |
| M2 v2 | +2,6 pp (0,4; 4,2) | 0,05 | +1,6 pp (-0,2; 3,2) | +7,5 pp (0,13) |
| M3 M1 + bramki | +1,4 pp (-0,2; 3,0) | 0,44 | -0,1 pp | +7,3 pp (0,008) |
| M4 v2 + bramki | +1,3 pp (-0,3; 3,0) | 0,54 | -0,3 pp | +8,4 pp (0,002) |
| Walk-forward (wybór procesu) | +4,1 pp, 64% dat na plusie | — | — | wybierał M1 w 46 z 73 dat |

**Wnioski:**
- **Najprostszy model, M1 (przychód r/r), jest najlepszy** w okresie rozwoju i jedyny istotny w placebo przy obu celach.
- Komponenty zmienności i spadku z v2 w ostatnich 10 latach nic nie dodają, więc je usuwam. Mniej parametrów to mniejsze ryzyko przeuczenia.
- IC ≈ 0 przy dodatnim spreadzie top 5: sygnał siedzi w ogonie, czyli w spółkach o najszybszym wzroście, a nie w całym rankingu. Wybieramy więc top 5–10, a nie ważymy całego uniwersum.
- W holdoucie wszystkie warianty są dodatnie. Bramki pomogły tylko w 2025–26, ale w okresie rozwoju szkodziły, więc to nie jest trwały efekt.

## 3. Model v3 (przebudowa)
- **Ranking:** przychód r/r, najnowszy kwartał z SEC XBRL; dla emitentów zagranicznych dane z raportów miesięcznych lub 6-K.
- **Bramki jakości (H1, H2, Beneish w H4) przestają być twarde.** Zostają jako flagi ryzyka; H1 w karcie jako informacja o zmienności.
- **Twardy zostaje tylko filtr stresu finansowego:** Altman < 1,81 lub dług netto/EBITDA > 3. To progi z literatury, niedopasowane do danych [CYTOWANE: Altman 1968, strefa zagrożenia].
- **H5** (zdarzenia spółkowe) bez zmian, a **v2 tylko jako informacja** „zakład na odbicie sektora” w reżimie głębokim.

**Ranking v3 dziś** (41 spółek po filtrze stresu; 14 wykluczonych, 6 bez danych) [PRZETESTOWANE]:

| # | Spółka | Przychód r/r | Stare bramki |
|---|---|---|---|
| 1 | SNDK | +378% | H1N, H4N |
| 2 | **MU** (w portfelu, koszyk strat) | +346% | H1N, H4N |
| 3 | SMCI | +298% | H4N |
| 4 | ALAB | +154% | H4N |
| 5 | **NVDA** (w portfelu, koszyk strat) | +103% | H4N |
| 6 | CRDO | +102% | H4N |
| 7 | ONTO | +88% | ✓ (H2N) |
| 8 | AVGO (w portfelu) | +85% | ✓ |
| 9 | **CLS** | +83% | ✓ |
| 12 | **VRT** | +61% | ✓ |
| 14 | **TSM** | +61% | ✓ |
| 30 / 34 / 35 | KLAC / CAMT / AMAT | +29% / +27% / +25% | ✓ |

**Konsekwencje dla planu:**
- **Wśród finalistów: CLS, VRT, TSM.** AMAT i CAMT spadają na dół, bo mają najwolniejszy wzrost przychodów.
- **Konflikt z koszykiem strat:** MU (#2) i NVDA (#5) to dziś najwyżej oceniane spółki w v3. Realizacja straty i odkup tej samej spółki to ryzyko GAAR [CYTOWANE: `tax_research.json`]. Alternatywa: zrealizować stratę i przenieść ekspozycję na spółkę o podobnym profilu, np. MU → SNDK, NVDA → AVGO lub ALAB [ZAŁOŻENIE: decyzja użytkownika, wymaga H5 dla SNDK/ALAB].
- SMCI ma za sobą historię problemów księgowych, a na tę przeszłość model jest ślepy. Bez H5 nie wchodzi do kart.

## 4. Jak testować jeszcze lepiej, bez przeuczenia
1. **Prawdziwy test na nowych danych:** ranking v3 z 11.12.2026 jest zapisany (`data/model_v3_today.json`). Rozliczenie po 60 sesjach, ok. 10.03.2027: top 5 i top 10 vs mediana i SMH. Każdy kolejny ranking z datą zapisywać tak samo.
2. **Uniwersum bez look-ahead:** obecne 59 spółek wybrano w 2026 jako „AI”, więc zawiera przyszłych zwycięzców. Następny krok: wszystkie spółki z kodami SIC 3674/3672/3577 z EDGAR, czyli wszystkie dzisiejsze półprzewodniki bez wyboru tematycznego.
3. **Spółki wycofane z giełdy:** tylko płatnie (CRSP/Norgate). Bez tego wartości H3/H4 nie da się zmierzyć.
4. **Licznik prób:** do dziś 14 czynników × 2 reżimy × 2 cele + 4 modele + 6 bramek. Każdy nowy pomysł musi przejść placebo z poprawką na liczbę prób, np. Bonferroni/Holm, zanim trafi do modelu.
