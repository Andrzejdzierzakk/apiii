# Jak przeanalizować działanie silnika v5 (przewodnik audytu)

Stan: 18.12.2026. Tagi: [PRZETESTOWANE] policzone w repo, [CYTOWANE] z pliku/raportu w repo, [ZAŁOŻENIE], [NIEZWERYFIKOWANE].
To przewodnik do samodzielnej kontroli, nie rekomendacja transakcji.

## 0. Trzy rzeczy, które trzeba wiedzieć na starcie (korekty wcześniejszego skrótowego opisu)

1. **v5 NIE jest rankingiem samych półprzewodników.** Uniwersum to spółki notowane dziś na NYSE/Nasdaq/NYSE American/NYSEArca/Cboe BZX z metadanych SEC, bez finansów (SIC 6000–6999): 3 435 spółek → 3 147 z cenami → **1 619 po filtrze głównym → 1 316 z wynikiem v5** (≥3 z 4 cech) [PRZETESTOWANE: `scripts/v5_eksport.py`, log]. Półprzewodniki są w nim jedną z grup. Szczyt rankingu to m.in. CCSI, FTNT, NTAP, LRCX, OGN, LNG [PRZETESTOWANE].
2. **9 z 15 pozycji portfela NIE ma wyniku z samego silnika.** W pełnym rankingu są tylko NVDA, MU, LRCX, AMAT, GOOGL, AMZN. Brakuje: AVGO, TSM, ASML, ASM, SK Hynix, WDC, V, LLY, UNH (spółki zagraniczne, rok obrotowy ≠ kalendarzowy, wykluczenie SIC, brak ≥3 cech) [PRZETESTOWANE]. Dla nich percentyle w raportach pochodzą z **metody rozszerzonej** (`scripts/holdings_v5_ext.py`, dane Yahoo, najnowszy rok obrotowy do 30.06.2026) z marginesem ok. ±15 pkt percentyla [CYTOWANE: `reports/2026-12-18-przeglad-pozycji.md`].
3. **Dwie liczby dla tej samej spółki to nie błąd, tylko dwie metody.** Przykład (silnik vs rozszerzona): NVDA 88,6 vs 73,9; LRCX 99,8 vs 91,1; AMAT 91,3 vs 94,4; PENG 87,5 vs 83,7; KLAC 84,9 vs 85,0 [PRZETESTOWANE]. Raport OSINT portfela używa wartości rozszerzonych. Różnice do 15 pkt są w granicach metody — traktuj percentyl jako przedział, nie punkt.

## 1. Co v5 mierzy, a czego nie

- **Mierzy:** jakość finansową (rentowność kapitału, przepływy pieniężne względem wyceny) i momentum „oczyszczone" z rynku/wielkości/wartości.
- **Nie przewiduje cen.** Jest ułożony z cech, które w literaturze (JKP, Jensen–Kelly–Pedersen) dawały premię w innych regionach; w USA premia jest słabsza i niepewna [CYTOWANE: `reports/2026-12-15-bramka-jkp-v2.md`].
- **Status naukowy:** bramka JKP v2 — reguła B (dolna granica 80% alfy NETTO > 0) **niespełniona**; slot 7 000 USD przez nią nie przechodzi. v5 służy jako wpis do dziennika prospektywnego (obserwacja bez kapitału) [CYTOWANE].
- **Reszta projektu:** 64 próby testowe, 0 czynników po Holmie + `robust()`; uczciwy punkt odniesienia: „nie robić nic" i SMH [CYTOWANE: `CLAUDE.md`, `reports/2026-12-14-stan-modelu.md`].

## 2. Przepływ obliczeń krok po kroku (`scripts/ranking_v5.py`, 168 linii)

| Krok | Co się dzieje | Gdzie w kodzie |
|---|---|---|
| 1. Uniwersum | spółki z `sec_meta.json`, giełdy z `LISTED`, bez SIC 6000–6999 | `broad_test.py:36 universe()` |
| 2. Ceny | miesięczne ceny Yahoo ze zdarzeniami (splity, dywidendy) z cache | `bm_test_v2.load_ev` |
| 3. Filtr główny | cena **nominalna** (po późniejszych splitach) ≥ 5 USD, potem dolarowy wolumen ≥ 20. percentyl przekroju | `filters.py` (`wybierz`) |
| 4. Cechy fundamentalne (rok bilansu **2025**) | `ni_be` = zysk netto / kapitał własny; `ope_be` = zysk operacyjny / kapitał własny; `fcf_me` = (CFO − CapEx) / kapitalizacja | `ranking_v5.py:104-130` |
| 5. Momentum rezydualne `resff3` | regresja zwrotów nadwyżkowych na Mkt, SMB, HML (Fama–French) z 36 miesięcy FM-47…FM-12; suma reszt z 11 miesięcy FM-11…FM-1 (pomija ostatni miesiąc) | `resid_mom`, linia 51 |
| 6. Rangi | każda cecha → ranga 0…1 w przekroju (NaN zachowane) | `rang`, linia 87 |
| 7. Kompozyt | średnia dostępnych rang, równe wagi; wymagane ≥3 z 4 | linie 144–148 |
| 8. Zapis | `data/model_v5_*_today.json`, `data/ranking_v5-*.json`, potem `forward_log.py save` | linie 150–165 |

Parametry stałe: `Y = 2025`, `FY, FM = 2026, 11` (formowanie w listopadzie 2026), `MIN_SKL = 3` [CYTOWANE: linie 28–31].

**Wariant `cap1B`** = ten sam ranking z progiem kapitalizacji ≥ 1 mld USD (841 spółek w dzienniku); **wariant `fund`** = bez progu (1 315 w dzienniku) [CYTOWANE: `data/forward_log/`].

## 3. Pliki do przejrzenia (kolejność czytania)

Wszystkie poniższe pliki są w pakiecie do pobrania `v5-pakiet.zip`.

1. `docs/jak-analizowac-v5.md` — ten przewodnik.
2. `data/views/v5_ranking_pelny.csv` — **pełny ranking** 1 316 spółek: surowe cechy, rangi, średnia, pozycja, percentyl, kolumna `w_portfelu`.
3. `scripts/ranking_v5.py`, `scripts/filters.py`, `scripts/koszyk_kompozyt.py` — kod silnika i filtra.
4. `scripts/holdings_v5_ext.py` — metoda rozszerzona dla pozycji spoza uniwersum; `data/views/holdings_v5_ext.json`, `holdings_review.json`.
5. `scripts/v5_eksport.py` — generator CSV (powtarzalność).
6. `data/forward_log/2026-12-15-v5-cap1B.json`, `…-v5-fund-resff3.json` — zapis rankingów do rozliczenia 11.03.2027.
7. `reports/2026-12-15-bramka-jkp-v2.md` — skąd wzięły się 4 cechy i dlaczego wynik NIE jest dowodem.
8. `reports/2026-12-15-kontrola-dodatnia.md`, `reports/2026-12-15-audyt-metodyki.md` — czy potok mierzy poprawnie i jakie ma wady.
9. `reports/2026-12-15-fama-macbeth.md`, `reports/2026-12-17-plan-nowa-droga.md`, `reports/2026-12-14-stan-modelu.md` — co przetestowano i dlaczego szukanie czynników jest zamykane.
10. `reports/2026-12-18-przeglad-pozycji.md`, `reports/2026-12-18-osint-portfel.md` — zastosowanie do portfela.
11. `CLAUDE.md` — reguły projektu.

## 4. Jak odtworzyć wynik na własnej maszynie (kolejność poleceń)

Wymagane: cache SEC/Yahoo (`data/cache/…`, część w `.gitignore`: `companyfacts` ~1,2 GB — pełne odtworzenie wymaga ponownego pobrania) i `numpy`, `pyyaml`.

```bash
python3 -I scripts/pipeline_freeze.py --check                      # czy kod potoku jest niezmieniony (exit 0)
python3 -I -m unittest discover -s tests > /tmp/testy.log 2>&1; tail -n 5 /tmp/testy.log   # 110 testów
python3 -I scripts/v5_eksport.py > /tmp/eksport.log 2>&1; tail -n 12 /tmp/eksport.log     # odtwarza ranking i CSV
```

Oczekiwany log: `uniwersum 3435 | z cenami 3147 | po filtrze 1619 | z v5 1316`; pokrycie cech: ni_be 1409, ope_be 1323, **fcf_me 765**, resff3 1481 [PRZETESTOWANE: 18.12.2026, 2,3 s przy gotowym cache].

**Różnica względem zapisanego dziennika [PRZETESTOWANE]:** dziennik `fund` ma 1 315 spółek, odtworzenie 1 316 (dodatkowo GLSI, pozycja 1 084, percentyl 17,6). Kolejność różni się u 341 spółek o ≤3 miejsc, **top 100 jest identyczny**. Przyczyna: dodatkowa spółka zmienia normalizację rang (n−1) — [ZAŁOŻENIE, niezweryfikowane diffem danych]; dziennik NIE jest nadpisywany (zapis historyczny pozostaje rozliczeniową wersją).

## 5. Ręczny test jednej spółki (przykład LRCX, 3 cechy)

Z CSV (`data/views/v5_ranking_pelny.csv`) [PRZETESTOWANE]:

| Cecha | Surowa wartość | Ranga 0…1 |
|---|---|---|
| ni_be | 0,71613 | 0,9673 |
| ope_be | 0,80823 | 0,9561 |
| fcf_me | brak | — |
| resff3 | 0,60601 | 0,8473 |

Średnia rang = (0,9673 + 0,9561 + 0,8473) / 3 = **0,9236** = kolumna `x_srednia_rang` ✔. Pozycja 4 z 1 316, percentyl 99,8. Zrób to samo dla innej spółki; jeśli średnia się nie zgadza, jest błąd.

Sprawdź też:
- Czy `liczba_cech` = liczbie niepustych rang?
- Czy ranga rośnie z wartością cechy (kolumny surowa vs ranga)?
- Czy pozycja 1 ma najwyższą `x`?

## 6. Znane słabości — gdzie szukać błędów (od najważniejszych)

1. **Dane fundamentalne bez punktu w czasie** [CYTOWANE: audyt A7]. Ramki XBRL zwracają ostatnio złożony fakt (po ewentualnych restatementach), nie wartość znaną w dniu decyzji. Dla FY2025 przy formowaniu w 11.2026 wpływ jest mały, ale nieprzetestowany.
2. **Przeżywalność:** uniwersum = spółki notowane dziś; wyniki historyczne zawyża brak bankrutów [CYTOWANE: audyt A3]. Dla rankingu bieżącego (nie backtestu) nie dotyczy, dla oceny skuteczności tak.
3. **`fcf_me` ma pokrycie 765 / 1 619 (47%)** [PRZETESTOWANE]: ok. połowa spółek ma wynik z 3 cech zamiast 4, więc ich `x` jest średnią innego zestawu. Spółki z 3 vs 4 cechami nie są w pełni porównywalne (CSV: 664 spółki z 3, 652 z 4).
4. **Efektywnie 3 grupy cech, nie 4:** ni_be i ope_be to częściowe pokrycie qmj (korelacje z qmj 0,87 i 0,81 w teście JKP), więc dwie z czterech cech mierzą w dużej mierze rentowność → ok. 50% wagi kompozytu to jedna grupa [CYTOWANE: bramka JKP; wniosek o wadze: ZAŁOŻENIE].
5. **`ope_be` używa `OperatingIncomeLoss` jako przybliżenia** zysku operacyjnego; `resff3` to przybliżenie JKP z cen skorygowanych (adj. close Yahoo) i French 5-factor 2x3 [CYTOWANE: nagłówek `ranking_v5.py`].
6. **Wartości skrajne:** ujemny kapitał własny jest wykluczany (`val > 0`), ale np. GLSI ma ni_be −54,8 — ranga to ratuje (rangi nie wrażliwe na outliery), ale pokazuje jakość danych. Przejrzyj w CSV końcówkę rankingu.
7. **Brak qmj** (pełna definicja nieimplementowana) [CYTOWANE].
8. **Wynik jest przekrojowy:** percentyl mówi „lepsza niż X% uniwersum", nie „zyska X%".
9. **Moc testu:** MDE przy 13 latach ok. 3 pp/mies.; „brak efektu" ≠ „brak premii" [CYTOWANE: `reports/2026-12-17-plan-nowa-droga.md`, audyt A1].
10. **Pozycje spoza uniwersum** oceniane metodą z marginesem ±15 pkt (§0.2–0.3); waluty lokalne (FX pominięty w `resff3`).

## 7. Jak ocenić, czy v5 „działa"

- **Jedyny uczciwy test: dziennik prospektywny.** `python3 -I scripts/forward_log.py settle` po 60 sesjach (1. wpis 2026-12-11 → 2027-03-11; wpisy v5 z 15.12 → rozliczenie ok. połowy marca 2027): top5/top10 vs średnia uniwersum (nie mediana) vs SMH vs „nie robić nic" [CYTOWANE: nagłówek `forward_log.py`].
- **Kryterium z góry** (zapisz, zanim zobaczysz wynik): np. top-decyl v5 vs średnia uniwersum i vs SMH po kosztach, z błędem standardowym; jedna obserwacja (jeden kwartał) nie ma mocy statystycznej [ZAŁOŻENIE].
- **Kill-switch:** wynik rozliczenia nie jest lepszy od „nie robić nic" lub SMH po kosztach → v5 pozostaje opisem jakości, nie narzędziem wyboru [ZAŁOŻENIE].
- Max 2 nowe próby/mies.; koniec szukania czynników, jeśli JKP nie da kandydata t>3 w dwóch okresach [CYTOWANE: `CLAUDE.md`].

## 8. Lista kontrolna audytu (12 punktów)

1. `pipeline_freeze.py --check` = OK; 110 testów OK.
2. `v5_eksport.py` odtwarza 1 316 wierszy; top 100 zgodny z dziennikiem.
3. Ręcznie przelicz 3 spółki (§5).
4. Sprawdź pokrycie cech (§6.3) i wpływ na pozycję spółek z 3 cechami.
5. Porównaj 5 spółek: silnik vs metoda rozszerzona (różnice > 15 pkt = flaga).
6. Wybierz losowo 5 spółek i porównaj `ni_be`, `ope_be` z surowymi danymi SEC (companyfacts) — kierunek i rząd wielkości.
7. Sprawdź `resff3` dla 1 spółki własnym skryptem (regresja FF3, okna FM-47…FM-12 i FM-11…FM-1).
8. Przeczytaj `bramka-jkp-v2` — czy reguła B jest zrozumiała i niespełniona.
9. Przeczytaj `kontrola-dodatnia` — czy potok daje poprawny znak na sygnale-wyroczni.
10. Przeczytaj `audyt-metodyki` — które wady są naprawione, które nie (A3, A7).
11. Zapisz kryterium rozliczenia przed 11.03.2027.
12. Zdecyduj, czy v5 ma wpływ na decyzje (w obecnym stanie: wskazówka jakości, H5 = weto, „nie robić nic" zawsze w rankingu).

## 9. Słowniczek

- **Percentyl v5** — odsetek uniwersum z niższym kompozytem (99,8 = lepsza niż 99,8% spółek).
- **Ranga** — pozycja cechy w przekroju przeskalowana do 0…1.
- **H5** — bramka jakościowa (8-K, Form 4, rewizje); jedyne weto.
- **JKP** — Jensen–Kelly–Pedersen, baza „factor zoo" (premie czynnikowe w wielu krajach).
- **Holm** — korekta wielokrotnych testów; **MDE** — minimalny wykrywalny efekt.
- **Forward-log** — zapis rankingu z datą, rozliczany na przyszłych danych.
- **FM** — miesiąc formowania portfela (11.2026); **FY** — rok formowania.
