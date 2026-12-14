# Stan modelu 14.12.2026 (przeniesione z CLAUDE.md)

## Wynik
- 37 prób [PRZETESTOWANE] na trzech uniwersach: ~70 spółek (oryg.), 268/241 (hardware+pokrewne), 584/495 (cały tech + software SIC 7371-7373). Żaden czynnik nie przeszedł Holma + `robust()`. Najlepszy na v3: log_adv p=0,0315, Holm=0,7875. Poszerzenie uniwersum nie pomogło (heterogeniczność software ≠ semi).
- Licznik prób: CLAUDE.md podawał 37, numeracja `data/prereg/` kończy się na #35 (niespójność do wyjaśnienia; przyjmować ≥37 jako konserwatywne).
- Szczegóły: `reports/2026-12-14-test-szeroki-edgar.md`, `-model-v4.md`, `-literatura-i-moc-testu.md`, `-research-nowe-kierunki.md`, `-uniwersum-v2-v3-i-research-metody.md`, `data/factor_tests_broad_v2.json`, `data/factor_tests_techv3.json`.

## Dlaczego
Moc testu (Grinold): przy skorelowanych spółkach i ≤10 latach danych realistyczne IC 0,02–0,10 daje t≈0,5–1,2; próg HLZ = 3,0 (`data/power_analysis.txt`). Research 6 kierunków (łańcuch dostaw, capex hyperscalerów, shrinkage bayesowski, patenty, koszyk, literatura 2024-26): brak darmowego, wykonalnego kierunku z wykrywalną przewagą.

## Odreagowanie po korekcie
SMH −36,9% od szczytu (14.12.2026). Siatka 17 dat i 23 epizody VIX≥25: nieistotne, niemonotoniczne. Teza prawdziwa dla sektora/koszyka, nie wskazuje KTÓREJ spółki (ρ≈0,5-0,8).

## Wyrzucone
rev_g (v3), log_adv (v4, obalone red-teamem: „5 megacapów w 2023”), dist200, momentum, SUE, marże, zmienność/spadek (v2), EV/EBIT, B/M, rentowność operacyjna, reversal po panice (x2), klastry insiderów, sektor-timing (FRED IPG3344S, kierunek odwrotny), stara matryca D4.

## Zasady
Bramki H1–H4 i stres = flagi ryzyka. H5 = weto (jedyna aktywna bramka jakościowa). Rankingi v3/v4 archiwalne. AVGO: H5 bez weta, bez przewagi ilościowej. Rekomendacja: koszyk (równe wagi/odwrotne do zmienności) + rotacja podatkowa (priorytet chwilowo obniżony na prośbę użytkownika).

## Narzędzia usunięte 14.12.2026
run-all, quant-osint (wycofany ranking v3), caveman, find-skills (rejestr nie działał), trading-strategy-review (23 KB, dubel red-team), /research (brak deep-research, hosty zablokowane).
