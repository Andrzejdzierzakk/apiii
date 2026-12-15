# Rentowność brutto GP/A (Novy-Marx): Fama-MacBeth, szerokie uniwersum USA (15.12.2026)

Prereg #49 `data/prereg/2026-12-15-fm_gpa_broad_filtr_glowny.json` zacommitowany przed testem; red-team (Haiku) przed zamrożeniem; potok `pipeline-v16`; wynik `data/results/2026-12-15-fm_gpa_broad_filtr_glowny.json`. Licznik prób 49. Tagi: [PRZETESTOWANE].
Cecha: GP/A = GrossProfit (albo przychód − koszt) / Assets z ramek XBRL; 2250 spółek USA bez finansów z GP/A; formowanie we wrześniu roku t+1 (korekta look-ahead wskazana przez red-team: 10-K roczne do czerwca jest już złożony), trzymanie 12 mies.; ranga w przekroju; filtr główny.
**ZASTRZEŻENIE:** czynnik wybrany po obejrzeniu dodatniego RMW Frencha w USA 2009–2025 (ten sam okres): to test zgodności z danymi referencyjnymi, nie niezależny dowód.

## Wyniki (nachylenie = oczekiwany spread najwyższa minus najniższa rentowność, pp/mies.)
| Wariant | Okres (rok bilansu) | Nachylenie | t NW | boot_p | MDE | lat |
|---|---|---|---|---|---|---|
| filtr główny | 2008–2018 | +0,77 | 2,05 | 0,070 | 1,16 | 10 |
| filtr główny | 2019–2024 | −0,35 | −0,71 | 0,15 | 1,70 | 6 |
| filtr główny | cały | +0,35 | 1,07 | 0,27 | 0,97 | 16 |
| bez filtra (diagnostyka) | 2008–2018 | +1,27 | 3,77 | 0,00* | 1,04 | 11 |
| bez filtra (diagnostyka) | cały | +1,10 | 3,76 | 0,00* | 0,87 | 17 |
*Bootstrap po latach: p=0 oznacza, że żadna próbka lat nie dała średniej ≤0; 11–17 lat, ale wynik zależy od mikrokapów, patrz niżej.
**Werdykt maszynowy wg prereg (filtr główny): NIEROZSTRZYGNIĘTE** (znaki przeciwne w podokresach, t poniżej progu 2,13, efekt poniżej MDE 0,97; moc niewystarczająca względem MDE 0,6 z prereg). Placebo (100 prób): średnio +0,015 pp, pełna reguła decyzyjna 0%.

## Interpretacja
1. **Zgodność z referencją.** Nachylenie w filtrze głównym (+0,35 pp, t 1,07) ma ten sam znak i podobną skalę co RMW Frencha w USA 2009–2025 (+0,25%/mies., t 1,91, portfele ważone kapitalizacją).
2. **Efekt koncentruje się w tanich i mało płynnych akcjach.** Bez filtra nachylenie jest 3 razy większe i istotne (t 3,76), po filtrze zanika do nieistotnego. To zgodne z opisywanym w literaturze „efektem junk” (nierentowne mikrokapy przegrywają) [NIEZWERYFIKOWANE], ale takich akcji nie da się realnie kupić w wolumenie. Znaczy to też, że wybór filtra decyduje o wniosku; filtr główny został przyjęty po kontroli dodatniej momentum, więc jest to ryzyko doboru po wyniku (patrz audyt 3).
3. **Okres 2019–2024 ujemny** (−0,35), zgodny z rotacją ryzykownych, nierentownych spółek w latach 2020–2021 [NIEZWERYFIKOWANE].
4. Ograniczenia: wartości z ramek XBRL są najnowsze (zrestatowane), przeżywalność (scenariusz umiarkowany ≈ +0,35 pp zawyżenia), brak kosztów, holdout niewydzielony.
