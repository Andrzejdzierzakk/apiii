# Fama-MacBeth na szerokim uniwersum: B/M (15.12.2026)

Prereg #47 `data/prereg/2026-12-15-fm_bm_broad_filtr_glowny.json` zacommitowany przed testem, red-team (Haiku) przed zamrożeniem, potok `pipeline-v11` (zgodny z v10: poprawka serializacji JSON po awarii przed zapisem jakichkolwiek wyników). Wynik: `data/fm_results.json`; licznik prób 47. Tagi: [PRZETESTOWANE].
Konstrukcja: miesięczne regresje przekrojowe zwrotu na randze B/M (−0,5…0,5], próba po filtrze głównym ustalona w czerwcu t+1 na 12 miesięcy, zwroty winsoryzowane 1/99%, t Newey-West (12), bootstrap po latach. 2272 spółek z B/M; przekrój po filtrze 141 (2009) → 1011 (2024).

## Wyniki (nachylenie = oczekiwany spread najwyższy minus najniższy B/M, pp/mies.), filtr główny
| Okres (rok bilansu) | Nachylenie | t NW | boot_p | MDE zmierzone | lat |
|---|---|---|---|---|---|
| 2008–2018 | −0,70 | −1,88 | 0,035 | 1,05 | 10 |
| 2019–2024 | +1,19 | 1,70 | 0,12 | 1,95 | 6 |
| cały | +0,007 | 0,02 | 0,99 | 1,13 | 16 |
**Werdykt maszynowy wg prereg: NIEROZSTRZYGNIĘTE** (znaki przeciwne w podokresach, t≈0, boot_p>0,05, efekt poniżej MDE). Bez filtra (diagnostyka): cały +0,17 (t 0,39). Ujemne nachylenie 2008–2018 (boot_p 0,035) zgadza się z okresem słabości wartości w latach 2010. opisywanym w literaturze [NIEZWERYFIKOWANE] i nie jest dowodem czynnika.

## Kontrole
- **Placebo** (permutacja rang, 100 prób): średnie nachylenie −0,003 pp, sd 0,10; t_NW>1,96 w 11% prób (NW z 12 opóźnieniami jest lekko liberalny), ale **pełna reguła decyzyjna 0%**, czyli wymagany zestaw warunków nie daje fałszywych odkryć.
- **Wstrzyknięty efekt:** 0,25 pp: t_NW wykrywa 74%, pełna reguła 1%; 0,5 pp: 99% i 58%. Estymata odzyskuje wstrzyknięte nachylenie (0,24 i 0,50 pp).
- **Scenariusze przeżywalności** (zawyżenie dodatniego nachylenia, pp/mies.): umiarkowany (k=2, f=0,5, strata 100%) ok. 0,35; skrajny (k=3, f=1, strata 100%) ok. 1,4 [ZAŁOŻENIE na podstawie rocznego odsetka znikających filerów 8,4%, `scripts/delist_sensitivity.py`]. Przy MDE ≈ 1,1 pp zawyżenie może być porównywalne z efektem, więc nawet „spełnia kryterium” nie byłoby potwierdzeniem.

## KOREKTA wcześniejszych twierdzeń o mocy [istotna]
1. **FM nie podniósł mocy.** Zmierzone MDE (1,13 pp/mies., ok. 14%/rok) jest takie samo jak dla rocznych kwintyli (1,1–1,3). Prereg zakładał 0,5 pp [ZAŁOŻENIE nietrafione].
2. **Przyczyna:** błąd standardowy nachylenia B/M wynika głównie ze wspólnej, czasowej zmienności premii wartość-wzrost (duże wahania spreadu z miesiąca na miesiąc i z roku na rok), a nie z liczby spółek w przekroju. Więcej spółek nie obniża tej składowej; pomagają tylko dłuższe okresy lub inne rynki.
3. **Symulacje mocy ze wstrzyknięciem w LOSOWY sygnał zawyżają moc dla prawdziwych cech** (placebo FM ma sd nachylenia 0,10 pp, a prawdziwe B/M ma SE_NW 0,40 pp; wstrzyknięty efekt 0,5 pp wykrywany w 99%, ale zmierzone MDE B/M to 1,13 pp). Dotyczy to też `calibrate_momentum.py` i `moc_momentum` w `broad_test.py`: tam podane wykrywalności (np. 0,25 pp w 81–84% dla szerokiego uniwersum, 0,5 pp w 60–100%) odnoszą się do losowego sygnału i NIE przenoszą się na realne czynniki. Wiarygodne są MDE liczone z błędu standardowego rzeczywistego szeregu (`mde_pp_mies_80pct`, `MDE_pp_mies_80pct`).
4. Wniosek praktyczny: dla B/M i podobnych wolnozmiennych czynników realistyczne MDE to ok. 1,1–1,3 pp/mies. (ok. 13–16%/rok) przy 16 latach; typowe premie czynnikowe są rzędu 0,2–0,5 pp/mies., więc na tych danych żaden wynik nie rozstrzygnie. Poprawić moc mogą: dłuższe dane (CRSP/Compustat od 1963), inne rynki (osobne niezależne próby) lub forward-log.
