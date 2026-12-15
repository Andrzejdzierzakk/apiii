# Bramka JKP v2 (plan v2, krok C): wynik 15.12.2026

Kalibracja/prior, nie próba wyboru spółek (licznik prób bez zmian: 50). Plan zapisany w `scripts/jkp_bramka.py` i zacommitowany (6b589b9) przed pobraniem 9 nowych cech i przed uruchomieniem. Dane: JKP, serie ret vw_cap (znak wg literatury). Wynik: `data/jkp_bramka.json`, `data/jkp_bramka_kompozyt.json`.

## Wynik bramki [PRZETESTOWANE]
Selekcja: world_ex_us 2005–2015, t_NW(12) > 3,0, średnia > 0. Walidacja: średnia > 0 w world_ex_us i USA 2016–2025.
Dopuszczone (5 z 18): **qmj, resff3_12_1 (momentum rezydualne), fcf_me, ni_be, ope_be**.
Odrzucone m.in.: be_me, gp_at, at_gr1, chcsho_12m, ret_12_1 (momentum zwykłe: selekcja t=1,39 mimo walidacji ex-US t=3,44), prc_highprc_252d (sel t=0,85, wal ex-US t=3,31), rmax1_21d, f_score (sel t=5,13, ale USA wal −0,02), ret_6_1.
Wada reguły (jawnie): okno selekcji ma tylko 11 lat i obejmuje krach momentum 2009, więc próg t>3 odrzuca plausibilne czynniki (momentum, 52W high), które w walidacji ex-US mają t>3. Reguły nie zmieniam po wynikach.
Pięć dopuszczonych NIE jest pięcioma niezależnymi dowodami: korelacje walidacyjne qmj–ni_be 0,87, qmj–ope_be 0,81 [PRZETESTOWANE]; efektywnie 3 grupy: rentowność, momentum rezydualne, wartość z przepływów (fcf_me).
Cechy widziane wcześniej w pełnej próbie (be_me, gp_at, at_gr1, chcsho_12m, ret_12_1) i tak nie przeszły.

## Kompozyt 5 dopuszczonych (równe wagi), okres walidacji 2016–2025 [PRZETESTOWANE]
| Region | średnia %/mies. | t NW | SE |
|---|---|---|---|
| world_ex_us | +0,247 | 4,25 | 0,058 |
| developed | +0,259 | 4,01 | 0,065 |
| USA | +0,176 | 0,76 | 0,233 |
(selekcja 2005–2015: world_ex_us +0,384 t=5,71; USA +0,246 t=2,04 — okres wybrany pod bramkę, nie do posteriora.)

## Posterior dla USA (tylko okres walidacji) [ZAŁOŻENIE: prior = 50% premii ex-US]
| Odchylenie prioru | średnia %/mies. | P(>0) | alfa BRUTTO pp/rok: dolna 80% / środek / górna 80% |
|---|---|---|---|
| 0,058 (= SE ex-US; bazowy) | +0,127 | 0,99 | 0,65 / 1,52 / 2,38 |
| 0,10 | +0,132 | 0,92 | 0,17 / 1,58 / 2,99 |
| 0,15 (niepewność strukturalna USA vs ex-US) | +0,139 | 0,87 | −0,27 / 1,67 / 3,61 |
Wariant bazowy jest zbyt pewny: zakłada, że premia USA to dokładnie 50% ex-US, bez niepewności strukturalnej; uczciwszy jest wariant 0,10–0,15.

## Reguła decyzyjna B (zatwierdzona) [PRZETESTOWANE arytmetyka]
- (ii) ≥3 cechy: spełnione formalnie (5; efektywnie 3 grupy).
- (i) dolna granica 80% alfy NETTO > 0: **niespełniona**. Alfa brutto, środek 1,5–1,7 pp/rok, a próg opłacalności XTB 1,0–2,0 pp/rok (`koszty_netto.py`), więc netto środek ≈ −0,5…+0,7 pp/rok, a dolna granica ujemna we wszystkich wariantach.
- Dodatkowo premia JKP to portfel long-short ważony kapitalizacją, bez kosztów; zwrot long-only względem SMH będzie niższy [ZAŁOŻENIE: rząd połowy].
- (iii) forward-log: jeszcze brak wpisu v5, rozliczenie najwcześniej marzec 2027.
**Wniosek: slot 7000 USD nie przechodzi reguły; opcje pozostają „nie robić nic" / SMH. Kompozyt v2 ma sens wyłącznie jako obserwacja w dzienniku prospektywnym.**

## Co dalej (propozycja)
1. Zbudować ranking v5 dla USA z dopuszczonych cech (wymaga danych, których nie mamy: qmj, fcf_me, ni_be, ope_be z XBRL = nowe zmienne; resff3 z cen + French) i zapisać wpis `v5` w forward-log (bez kapitału).
2. Nowy prior tylko, jeśli pojawi się niezależne źródło mocy (CRSP/Compustat lub inne rynki na poziomie spółek).
