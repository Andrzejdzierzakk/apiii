# Kompozyt 10 cech JKP — wynik DIAGNOSTYCZNY (trial #54)

Charakter: diagnostyka, **nie dowód** i **nie reguła decyzyjna**. Pre-rejestracja: `data/prereg/2026-12-15-kompozyt-jkp-10-cech-diag-v3.json` (zacommitowana, bramka `prereg_gate` przeszła). Kod: `scripts/kompozyt_jkp_diag.py`. Wyniki: `data/kompozyt_jkp_diag.json`.

## Wyniki (world_ex_us, JKP vw_cap, 2005-01 → 2025-12, 252 mies.)

| Miara | Wartość | Tag |
|---|---|---|
| Średnia miesięczna kompozytu (równe wagi, 10 cech, znak +1) | 0,126 pp/mies. | [PRZETESTOWANE] |
| Przedział 95% (bootstrap blokowy po latach, 10 000 prób, seed 20261215) | 0,066 – 0,191 pp/mies. | [PRZETESTOWANE] |
| Podokres 2005–2014 (120 mies.) | 0,136 pp/mies. | [PRZETESTOWANE] |
| Podokres 2015–2025 (132 mies.) | 0,117 pp/mies. | [PRZETESTOWANE] |
| Kontrola: be_me (średnia) | 0,213 pp/mies. | [PRZETESTOWANE] |
| Kontrola: ret_12_1 (średnia) | 0,492 pp/mies. | [PRZETESTOWANE] |
| Placebo (1000 losowań znaków per cecha per miesiąc): udział \|średnia\| ≥ obserwowanej | 0,0 | [PRZETESTOWANE] |
| Placebo: p5 – p95 | −0,042 – 0,040 pp/mies. | [PRZETESTOWANE] |
| MDE z prereg | 0,16 pp/mies. | [ZAŁOŻENIE] |

## Co z tego wynika (i czego nie wolno z tego wyciągać)

- Średnia kompozytu jest dodatnia w obu podokresach, a przedział bootstrapa nie obejmuje zera. To jest jedyny pozytywny sygnał w tym teście.
- Średnia 0,126 pp/mies. jest **poniżej MDE 0,16 pp/mies.** Test nie ma mocy, by rozstrzygnąć, czy efekt jest realny o wielkości MDE. Nie wolno go nazwać potwierdzeniem.
- Kontrola momentum (ret_12_1, 0,49 pp/mies.) jest ponad trzykrotnie wyższa niż kompozyt. Kompozyt nie pokonuje prostej kontroli momentum na tej próbie.
- Placebo jest silne tylko w sensie, że losowe znaki dają wartości bliskie zera. Nie testuje to alternatywnej specyfikacji ani selekcji cech.
- Brak filtra ceny ≥5 USD i płynności (dane JKP są agregowane). To ograniczenie specyfikacji głównej, nie tylko diagnostyki.
- Brak kosztów transakcyjnych, brak rebalansu i brak OOS: dane JKP kończą się 2025-12-31, więc nie ma świeżego okna. Okres 2016–2025 był już użyty przez bramkę v2.
- Wybór 10 cech i równe wagi zostały zdefiniowane przed uruchomieniem, ale kierunek znaków (+1 dla wszystkich) jest [ZAŁOŻENIE], nie wynik weryfikacji.
- Liczba prób w rejestrze: trial #54. Ten wynik nie kwalifikuje się jako „zwycięski” kandydat do modelu i nie zmienia rekomendacji z `reports/2026-12-14-stan-modelu.md`: koszyk zamiast pojedynczego wyboru, „nie robić nic" i SMH jako punkty odniesienia.

## Następny krok (poza zakresem tego testu)

Specyfikacja główna z filtrem ceny ≥5 USD i płynnością wymaga nowej pre-rejestracji (nowa próba w rejestrze) oraz danych z poziomu spółek, nie agregatów JKP.
