---
name: tax-rotation
description: Dobór linii XTB do zamknięcia pod zebranie straty (cel_strat_pln z config) przy kursach NBP, z flagami FIFO i GAAR (art. 119a). Użyj automatycznie, gdy użytkownik pyta o rotację podatkową, Belkę, koszyk strat lub odkupienie sprzedanej spółki.
---
1. Zaktualizuj `config/portfolio.yaml` (pozycje, `partie_stratne_pln`) jeśli użytkownik podał nowe dane; potem `python3 scripts/tax_rotation.py > /tmp/run.log 2>&1; tail -n 25 /tmp/run.log`.
2. Pokaż top 3 kombinacje z `data/tax_rotation.json`: najpierw bez flag, potem z najmniejszą nadwyżką. Flagi:
   - FIFO: linia ma partie zyskowne i stratne; XTB sprzedaje od najstarszej, więc realna strata może być inna — podaj, które partie trzeba sprzedać po kolei.
   - GAAR: spółka jest w top 10 v3 — odkupienie tego samego instrumentu tuż po sprzedaży może być uznane za sztuczną czynność; alternatywa = inna spółka z rankingu o podobnym profilu (`[ZAŁOŻENIE]`, bez opinii prawnej).
3. Termin: rozliczenie US T+1, EU T+2 — ostatnia sesja 2026 z rozrachunkiem w 2026 [NIEZWERYFIKOWANE: sprawdź kalendarz XTB]. Kurs PIT-8C = NBP z dnia roboczego przed transakcją, więc wynik to szacunek ±kurs.
4. Nadwyżka straty nie przepada (5 lat, maks. 50% rocznie). Nie pisz „kup”/„sprzedaj”; „nie robić nic” = brak rotacji, Belka bez zmian.
