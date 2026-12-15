# Kompozyt fundamentalny z wagami czasowymi: Fama-MacBeth, szerokie uniwersum USA (15.12.2026)

Prereg #50 `data/prereg/2026-12-15-kompozyt_fm_broad_filtr_glowny.json` zacommitowany przed testem; red-team (Haiku) przed zamrożeniem (uwagi: rangi średnie przy remisach i diagnostyka liczby składników wprowadzone); potok `pipeline-v17`; wynik `data/results/2026-12-15-kompozyt_fm_broad_filtr_glowny.json`. Licznik prób 50. Tagi: [PRZETESTOWANE], [ZAŁOŻENIE].

**Konstrukcja.** Skład z literatury, nie z naszych wyników: B/M (+), rentowność brutto GP/A (+), wzrost aktywów (−), emisja akcji z korektą splitów (−), momentum 12-1 (+). Ranga w przekroju po filtrze głównym, średnia rang (min. 3 składniki), potem ranga kompozytu; formowanie we wrześniu t+1, trzymanie 12 miesięcy, regresje miesięczne. **Wagi czasowe** (zgodnie z Twoim wskazaniem, zapisane w prereg przed testem): ostatnie 5 lat 1,0; 5–10 lat 0,6; starsze 0,3 [liczby: ZAŁOŻENIE]. Średnia, błąd Newey-West i bootstrap po latach są ważone; wynik z równymi wagami tylko obok.

## Wyniki: nachylenie kompozytu (spread najwyższa minus najniższa ranga, pp/mies.), filtr główny
| Okres (rok bilansu) | Ważone | t NW | boot_p | MDE | Równe wagi |
|---|---|---|---|---|---|
| 2008–2018 | −0,17 | −0,69 | 0,57 | 0,75 | −0,07 |
| 2019–2024 | +0,90 | 1,27 | 0,15 | 2,41 | +0,85 |
| cały | **+0,44** | 0,99 | 0,31 | 1,33 | +0,28 |
Efektywne N (Kish) ok. 60% nominalnego przy tych wagach. **Werdykt maszynowy wg prereg: NIEROZSTRZYGNIĘTE** (znaki przeciwne w podokresach, t poniżej progu 2,13, efekt poniżej MDE; moc niewystarczająca względem MDE 0,8 z prereg). Placebo (100 prób): średnio −0,0005 pp, pełna reguła decyzyjna 0%.
Ważenie podnosi estymatę z +0,28 do +0,44, bo ostatnie 5 lat są mocniejsze (+0,90); to nie zmienia werdyktu.

## Składniki pojedynczo (opisowo, ta sama próba, bez werdyktu; nachylenie rangi wartości surowej)
| Składnik (oczekiwany znak) | Nachylenie pp/mies. | t NW | Znak zgodny z literaturą |
|---|---|---|---|
| B/M (+) | −0,13 | −0,35 | nie |
| GP/A (+) | +0,30 | 0,92 | tak |
| wzrost aktywów (−) | −0,08 | −0,22 | tak |
| emisja akcji (−) | −0,31 | −0,95 | tak |
| momentum (+) | +0,24 | 1,06 | tak |
Cztery z pięciu składników mają znak z literatury, żaden nie jest istotny; wartość (B/M) ma odwrócony znak, zgodnie z danymi Frencha (HML ≈ 0 po 2005).

## Estymata bayesowska z priorem z długich danych (opisowo) [ZAŁOŻENIE: prior]
Prior: średnia premii Frencha pełnych okresów (HML 0,30; RMW 0,24; CMA 0,25; MOM 0,61) = 0,35 pp/mies., sd 0,30; wariant z dyskontem 50% (zanik po publikacji, wdrożenie) = 0,175.
| Prior | Estymata a posteriori | sd | P(efekt>0) |
|---|---|---|---|
| 0,35 (bez dyskonta) | +0,38 pp/mies. | 0,25 | 0,94 |
| 0,175 (dyskonto 50%) | +0,26 pp/mies. | 0,25 | 0,85 |
(Dane: estymata 0,44, SE 0,45 [t NW].) To szacunek warunkowy od założonego priora; nie jest dowodem z naszych danych. Przeżywalność może zawyżać estymatę o ok. 0,35 pp/mies. w scenariuszu umiarkowanym [ZAŁOŻENIE], więc przy dyskoncie 50% oczekiwany efekt netto byłby bliski zera.

## Diagnostyka bez filtra
Nachylenie kompozytu +1,69 pp/mies. (t 3,24, boot_p 0,0004): istotne, ale w całości z mikrokapów i akcji tanich/mało płynnych, których nie da się realnie kupić (po filtrze głównym t 0,99).

## Wnioski
1. Na naszych danych (16 lat) kompozyt nie jest rozstrzygający. Moc ograniczona jest zmiennością czasową premii, nie liczbą spółek.
2. Zgodność znaków 4 z 5 składników i bayesowski szacunek (+0,26 do +0,38 pp/mies.) uzasadniają ostrożne użycie kompozytu jako **koszyka o umiarkowanym przechyleniu**, a nie sygnału wyboru pojedynczej spółki.
3. Weryfikacja możliwa wyłącznie przez forward-log i dane out-of-sample (inne rynki, JKP); przeżywalność i koszty pozostają nieuwzględnione.
