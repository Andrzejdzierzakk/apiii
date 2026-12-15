# Strategia: skąd może przyjść wynik jakościowy (15.12.2026)

Skill: quant-research (metoda: https://github.com/Jimmy7892/quant-research-skill). Wersja przed przeglądem red-team; uwagi red-team w sekcji 6.

## 1. Diagnoza bez upiększeń

- 52 próby, 0 czynników przeszło Holma i `robust()` [PRZETESTOWANE: data/trial_registry.json, CLAUDE.md].
- Na naszym uniwersum USA test pojedynczego czynnika ma MDE 0,9–1,3 pp/mies., a efekty z literatury to 0,1–0,7 pp/mies. Taki test nie może rozstrzygnąć [PRZETESTOWANE: mde.py, raport plan-5-dni].
- Bramka JKP v2: walidacja ex-US t=4,25 (SE ≈ 0,058 pp/mies.), USA t=0,76 (SE 0,233) [PRZETESTOWANE: data/jkp_bramka_kompozyt.json]. Moc jest w danych globalnych, nie w samym USA.
- **Błąd procesu z dzisiejszej sesji:** w ok. godzinę powstały 4 wersje skanera „tonącego statku" (v1–v4), a progi v2–v4 ustalano po obejrzeniu danych portfela. To jest wybieranie ścieżki pod wynik. Te wersje NIE mogą służyć do decyzji, dopóki nie zostaną sprawdzone na danych, których nie oglądaliśmy.
- **Test historyczny skanera na naszym cache jest wadliwy z założenia:** uniwersum to obecne tickery z sec_meta i Yahoo. Spółki, które naprawdę zatonęły, zostały zdelistowane i ich tam nie ma. Test sygnałów upadłości na samych ocalałych mierzy głównie błąd przeżycia [ZAŁOŻENIE: kierunek obciążenia, nie zmierzony]. `scripts/titanic_test.py` wstrzymany i nie zostanie uruchomiony.

## 2. Gdzie leży wartość: pewna vs niepewna

| Źródło wartości | Pewność | Rząd wielkości | Status |
|---|---|---|---|
| Podatek: zbicie Belki stratami XTB | wysoka (prawo, liczby z konta) | ok. 2 000 PLN w 2026 [PRZETESTOWANE: tax_rotation.json] | narzędzie gotowe, decyzja wstrzymana przez użytkownika |
| Koszt FX 0,5% na przewalutowaniu | wysoka | 0,5% od kwoty każdej konwersji [CYTOWANE: użytkownik] | model gotowy (portfolio_risk.py) |
| Lokalizacja aktywów IKE vs XTB | wysoka co do kierunku | zależy od obrotu [ZAŁOŻENIE] | niepoliczone |
| Ryzyko koncentracji (67% semi w pokrytej części) | wysoka co do ekspozycji | zmienność 29,7% r/r [PRZETESTOWANE: portfolio_risk.json] | policzone |
| Alfa z wyboru spółek | niska | netto ≈ 0 przy obecnym priorze [PRZETESTOWANE: bramka JKP v2] | brak dowodu |

Wniosek: pewne pieniądze leżą w podatkach, kosztach i kontroli ryzyka. Alfy z wyboru spółek nie umiemy dziś udowodnić.

## 3. Trzy ścieżki

### A. Silnik decyzji portfelowych (pewne oszczędności)
Jedna tabela na pozycję: konto, waluta, zysk/strata podatkowa, koszt FX wyjścia, wkład w ryzyko, flaga skanera v1. Każda możliwa zmiana pokazuje koszt netto (Belka + FX + spread) obok opcji „nie robić nic". Bez prognozy zwrotów.

### B. Rzetelny test kryteriów sprzedaży na danych JKP (jedna próba)
- Dane: JKP, czynniki dla USA, ex-US i developed, ze spółkami zdelistowanymi [CYTOWANE: data.jkpfactors.com]. Dostępność sprawdzona 15.12 (HTTP 206): o_score, z_score, kz_index, sale_gr1, sale_gr3, ebit_sale, niq_su, saleq_su, sale_me, ni_inc8q [PRZETESTOWANE: curl].
- Mapowanie kryteriów użytkownika: wzrost przychodów → sale_gr1, sale_gr3; marża → ebit_sale; zagrożenie upadłością → o_score, z_score; wycena → sale_me; „coś się psuje" → niq_su, saleq_su (niespodzianki wynikowe) i ni_inc8q.
- Projekt jak bramka v2: wybór na ex-US 2005–2015, walidacja 2016–2025 ex-US i USA. Lista cech, kierunki z literatury i kryterium zapisane w prereg PRZED pobraniem zwrotów. Jeden kompozyt = jedna próba (#53).
- Moc: dla walidacji ex-US MDE ≈ 2,8 × 0,058 ≈ 0,16 pp/mies. [PRZETESTOWANE: z SE bramki v2; ZAŁOŻENIE: podobna zmienność kompozytu]. To pierwszy test w projekcie z mocą porównywalną z efektami z literatury.
- Wynik przekłada się na portfel przez RANGI w uniwersum USA (pozycja w dolnym kwintylu kompozytu), a nie przez arbitralne progi.

### C. Uczciwość w czasie rzeczywistym
- Miesięczny forward-log rankingów (`run_monthly.py`) i flag skanera v1 (jedynego z progami ustalonymi z góry).
- Kill-switch zatwierdzony 15.12 bez zmian.

## 4. Czego przestajemy robić
- Nowych progów skanerów bez prereg.
- Testów sygnałów upadłości na cache bez spółek zdelistowanych.
- Kolejnych iteracji na już zużytych danych USA 2005–2025 (zasada OOS).

## 5. Dane, które zmieniłyby obraz (decyzja użytkownika)
- Form 4 (transakcje zarządu): wymaga kontaktu w nagłówku User-Agent dla SEC.
- Konsensus prognoz (przychody 1–3 lata): brak darmowego źródła; częściowym zastępstwem są niespodzianki wynikowe JKP (niq_su, saleq_su) [ZAŁOŻENIE].
- Mapowanie CIK/20-F dla 7 spółek zagranicznych.

## 6. Uwagi red-team (izolowany agent, 15.12) i decyzje

| Uwaga red-team | Ocena | Zmiana planu B |
|---|---|---|
| Okno 2005–2025 JKP zużyte przez bramkę v2 | częściowo trafna: 10 cech to nowe serie, ale okno i reżim (jakość ex-US działała) są znane, a cechy upadłości korelują z rentownością | warunek zakończenia: korelacja nowego kompozytu z kompozytem v2 > 0,8 w okresie walidacji = brak nowej informacji, koniec |
| Wybór spośród 10 cech progiem t>3 to rodzina prób, nie 1 | trafna | JEDEN kompozyt ze wszystkich 10 cech, znaki z literatury, równe wagi, BEZ kroku wyboru; 1 próba (#53) |
| Spread long-short ≠ unikanie pojedynczych spółek | trafna | wynik B traktujemy jako dowód kierunku, nie regułę sprzedaży; reguła dla 15 pozycji wymaga osobnej prereg |
| USA osobno nie rozstrzygnie (MDE ≈ 0,65 pp/mies.) | trafna [PRZETESTOWANE: SE 0,233] | decyzja na ex-US i developed; USA tylko jako zgodność znaku |
| Placebo | trafna, tania | ta sama procedura z odwróconymi znakami musi dać wynik ujemny; inaczej procedura nie rozróżnia sygnału |
| Licznik prób 52 vs „37 + nowe" | wyjaśnione: 37 bazowe + nr 38–51 + niezarejestrowany v5 = 52 | bez zmian |
| MDE 0,16 zakłada zmienność jak v2 | trafna | MDE liczone z danych selekcji 2005–2015 przed walidacją |
| Świeże okno | trafna | jeśli JKP ma miesiące 2026, to okno 2026 jest jedynym naprawdę nowym OOS; sprawdzić przed prereg |

## 7. Kolejność kroków
1. Prereg kompozytu JKP (B) w wersji z sekcji 6 (jeden kompozyt, placebo, warunki zakończenia) i przegląd red-team prereg, bez wyników.
2. Pobranie 10 cech JKP i uruchomienie bramki przez prereg_gate.
3. Silnik decyzji portfelowych (A).
4. Forward-log flag v1 (C), co miesiąc.
5. „Nie robić nic" pozostaje punktem odniesienia w każdej tabeli.
