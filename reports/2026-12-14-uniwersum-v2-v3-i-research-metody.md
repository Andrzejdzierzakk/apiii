# Uniwersum v2/v3 i research metodologii (14.12.2026)

Wszystkie liczby [PRZETESTOWANE] pochodzą z plików `data/factor_tests_*.json`, chyba że zaznaczono inaczej.

## 1. Test na poszerzonych uniwersach

| Uniwersum | Spółki (z danymi) | Obserwacje | Daty | Najlepszy czynnik (surowe p / Holm) | Wynik |
|---|---|---|---|---|---|
| v1 (oryginał, SIC 5 kodów) | ~70 | — | 137 | — | 0 z 22 przechodzi |
| v2 (hardware + pokrewne) | 241 | 17 290 | 137 | log_adv: 0,0135 / 0,3375 | 0 z 25 przechodzi |
| v3 (cały tech + software) | 495 | 30 588 | 137 | log_adv: 0,0315 / 0,7875 | 0 z 25 przechodzi |

- Pre-rejestracje: `data/prereg/2026-12-14-uniwersum_v2_test.json` (próba #34) i `data/prereg/2026-12-14-tech_uniwersum_v3_test.json` (próba #35).
- Kryterium bez zmian: Holm p<0,10, ten sam znak po korekcie o betę i w holdoucie 2025+, `robust()`.
- Wniosek: poszerzenie z hardware na software **pogorszyło** wynik. Dodany sektor wprowadził heterogeniczność, która rozwodniła sygnał.

**Naprawiony błąd:** `robust()` dostawał nazwę `rev_g_sektor` zamiast `rev_g`, co zrywało test (KeyError). Poprawka w `scripts/factor_tests_broad_v2.py` i `scripts/factor_tests_techv3.py` (commit 3f29bb5).

## 2. Research: nowe kierunki danych

Pełny raport: `reports/2026-12-14-research-nowe-kierunki.md`. Wniosek: żaden z sześciu kierunków (łańcuch dostaw, capex hyperscalerów, shrinkage bayesowski, patenty, koszyk zamiast rankingu, literatura o wąskich sektorach) nie daje wykonalnej przewagi możliwej do wykrycia na naszej próbie.

## 3. Research: metody zwiększające moc testu

Źródło: subagent researchu (opus), 9 wyszukiwań. Liczby oznaczone [ZAŁOŻENIE] to rachunki orientacyjne, nie wyniki testów.

- Żadna zmiana metody nie daje „darmowej" istotności. Najwięcej dają dwie:
  1. **Jedna z góry zarejestrowana hipoteza** (kompozyt 4–6 czynników z różnych klastrów JKP, wagi z literatury) zamiast 37 testów z Holmem. Próg z |z|≈3,2 spada do |z|≥1,96 (≈×1,6). [ZAŁOŻENIE]
  2. **Rangowe IC co 21 sesji** na nienakładających się oknach, zamiast spreadu kwintylowego na nakładających się 60-sesyjnych. Zysk t ×1,2–1,5. [ZAŁOŻENIE]
- Rachunek bazowy (prawo Grinolda, N_eff≈25, T≈126 mies.): IC=0,03 → t≈1,7; IC=0,05 → t≈2,8. Realistyczne wykrycie wymaga IC ≈0,03–0,04.
- Pozostałe zmiany (redukcja szumu przez β i podbranżę, rank/winsoryzacja, BH zamiast Holma) poprawiają rzetelność, nie wykrywalność. Wewnątrzbranżowa standaryzacja czynników jest zgodna z literaturą (Asness-Porter-Stevens 2000).
- ML (Gu-Kelly-Xiu 2020) odradzany: ujemne OOS R² w replikacjach, wymaga ~5–8 tys. spółek z pełną historią.
- **Ryzyko metodologiczne:** wybór składników kompozytu po wynikach 37 czynników jest skażony (ogród rozwidlających się ścieżek). Obrona: próg t≥2,5, rozstrzygnięcie na holdoucie 2025+ i forward-logu.

## 4. Research: darmowe sygnały z EDGAR

Źródło: subagent researchu (sonnet). **Uwaga: subagent nie wykonał żadnego wyszukiwania (0 wywołań narzędzi), więc wszystko pochodzi z pamięci i wymaga weryfikacji.**

- Kandydaci: Lazy Prices (Cohen-Malloy-Nguyen 2020), zmiana zapasów (Thomas-Zhang 2002).
- Lazy Prices: efekt raportowany jako ~30–50 pb/mies. alfy; t≈3 [NIEZWERYFIKOWANE].
- Zapasy: ryzyko zdublowania odrzuconych akruali.
- Przed rejestracją wymagają weryfikacji u źródła.

## 5. Ograniczenia tego raportu

- Liczba prób: `CLAUDE.md` podaje 37, numeracja pre-rejestracji kończy się na 35. Trzeba ustalić jeden licznik.
- Wyniki v2/v3 są w plikach JSON i tym raporcie, nie w osobnych raportach per uniwersum.
