# Czy „tuż po korekcie” to dobry moment? (18.12.2026)

Skrypt: `scripts/after_correction.py` → `data/views/after_correction.json`. Dane: SMH dzienne 2000–2026 (Yahoo). Opis, NIE test czynnika, bez nowej próby.

## Stan dziś [PRZETESTOWANE]
SMH 17.12: −30,0% od szczytu 52 t (22.06.2026), +17,1% od dołka 60 s (20.11.2026; dołek −40,2% od szczytu). Korekta jest faktem.

## Co działo się potem historycznie [PRZETESTOWANE]
| Warunek | n | P(wzrost 60 s ≈ 3 mies.) | Mediana 60 s | P(wzrost 120 s ≈ 6 mies.) | Mediana 120 s | Najgorszy 120 s |
|---|---|---|---|---|---|---|
| Każdy dzień (baza) | 6 303–6 363 | 65,2% | +4,7% | 69,1% | +9,0% | −61,6% |
| Przecena (≤ −20% od szczytu, ≤ −10% w 20 s) | 30–31 | 58,1% | +3,1% | 60,0% | +5,7% | −50,7% |
| Jak dziś (≤ −25% od szczytu, ≥ +15% od dołka) | 13 | 53,8% | +9,5% | 53,8% | +22,0% | −31,8% |

Daty „jak dziś”: 2001 ×2, 2002 ×3, 2003, 2004, 2008, 2009 ×2, 2022 ×2, 2025 (oraz 23.11.2026, jeszcze bez wyniku).

## Wniosek
- Po korekcie szansa wzrostu NIE jest wyższa niż zwykle (54–60% vs 65–69%). Wyższa jest mediana zysku (+22% w 6 mies. w sytuacji „jak dziś”), ale też rozrzut: albo mocne odbicie (2003, 2009, 2022–2023, 2025), albo dalszy spadek (2001–2002, 2008).
- n = 13: błąd standardowy P ok. 14 pp, więc 54% nie odróżnia się ani od 50%, ani od 69% [PRZETESTOWANE arytmetyka].
- Teza „genialny moment” to [NIEZWERYFIKOWANE]: dane mówią „większa wypłata, ta sama lub niższa szansa”.

## Krótkie trzymanie (3–6 mies.)
- Koszt rundy XTB: FX 0,5% przy wejściu i 0,5% przy wyjściu [CYTOWANE: koszty_netto.py] + spread; przy 3 mies. to ok. 1–1,5% zysku [ZAŁOŻENIE].
- Belka 19% od zysku przy zamknięciu w 2027 (nowy rok podatkowy; strata z rotacji 2026 przechodzi na 5 lat, maks. 50% rocznie).
- Przy krótkim horyzoncie wynik zależy głównie od kierunku sektora; wybór spółki dokłada rozrzut, nie szansę (symulacja miksu: P(bije SMH) 52%, nieistotne).
