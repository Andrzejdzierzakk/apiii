# Strategia ulepszeń modelu na podstawie Master Report (15.12.2026)

Tagi: [PRZETESTOWANE] = nasz skrypt/wynik w repo lub obliczenie tutaj; [CYTOWANE] = liczba z załączonego raportu, niezweryfikowana u źródła; [ZAŁOŻENIE]; [NIEZWERYFIKOWANE]. Metoda oceny: skill quant-research (jedna próba = szum; mapuj, nie wybieraj; moc przed werdyktem).

## 1. Ocena wiarygodności raportu

**Mocne (zgodne z naszymi wynikami i literaturą):**
- Zanik po publikacji i po kosztach (McLean–Pontiff 26%/58%, Chen–Velikov 68→4 pb/mies., Hou–Xue–Zhang 65–82% nie przechodzi) [CYTOWANE]. To ta sama diagnoza, którą mamy: 0 z 50 prób przeszło Holma [PRZETESTOWANE]. Wniosek HXZ o mikrokapitalizacji jest niezależnym potwierdzeniem naszego filtru głównego (cena ≥5 USD + płynność), przy którym GP/A spada z t=3,76 do t=1,07 [PRZETESTOWANE].
- Słaba jakość w USA po 2016 (QMJ +0,14%/mies., t=0,45) [CYTOWANE] jest spójna z naszym GP/A (+0,35 pp, t=1,07) i JKP USA (t=1,57) [PRZETESTOWANE].
- Arytmetyka P(porażki w 6 mies.) przy TE 8% rocznie: 43% / 50% / 53,5% dla α=+2/0/−1 pp [PRZETESTOWANE, przeliczone: zgodne z raportem].

**Słabe / do sprawdzenia:**
- Oczekiwana alfa netto (IKE ~0, XTB −0,5 pp; P(α>0) 50%/40%) to „szacunek własny" Raportu 3, bez wyprowadzenia [ZAŁOŻENIE]. Używać jako rząd wielkości, nie jako wynik.
- Źródła z 2025–2026 (TestedAlpha: Form 4, Summitward: QMJ, assetwhisper: SPIVA, LMU: SUGP) to źródła wtórne/robocze (tier T3–T5) [NIEZWERYFIKOWANE]; nie wchodzą do prereg bez sprawdzenia treści.
- Wagi 5-warstwowej architektury (35/30/20/15 %, LightGBM, progi ATR) nie wynikają z żadnych danych [ZAŁOŻENIE]. Każdy parametr to kolejna próba; z naszą efektywną próbą nie do zidentyfikowania.
- Rozbieżności wewnętrzne: koszt BOŚ 1,0–2,3% (tabela) vs 1,3–2,3% (sekcja 3.3). MinBTL: raport 6,4 lat dla N=100; przybliżenie 2·ln N/SR² daje 9,2 lat (N=100) i 7,8 lat (N=50, nasz stan) [PRZETESTOWANE, przybliżenie; dokładny wzór Bailey–López de Prado do sprawdzenia w deflate.py].
- Raport chce t>3 (Harvey–Liu–Zhu) i DSR≥0,95; my stosujemy Holma + `robust()` + bootstrap po latach (surowsze lub równoważne). Nie dokładamy drugiego progu, tylko dodajemy MinBTL do raportów.

## 2. Kluczowy wniosek o mocy (dlaczego nie „testujemy po kolei czynników z raportu")

Zmierzone MDE w USA przy 21 latach: 0,9–1,3 pp/mies. (momentum 0,91; B/M 1,13; kompozyt 1,33) [PRZETESTOWANE]. Efekty z raportu są mniejsze:

| Czynnik z raportu | Efekt [CYTOWANE] | Moc przy SE≈0,40 [PRZETESTOWANE] | Lat do 80% mocy |
|---|---|---|---|
| QMJ po 2016 | 0,14 pp/mies. | 5% | ~1370 |
| Lazy Prices | 0,34–0,44 | 13–20% | 130–230 |
| 52W high | 0,45 | 20% | ~130 |
| Star firms | 0,73 | 44% | ~50 |
| ΔCVOL (opcje) | 1,09 | 77% | ~23 |

Wniosek: pojedynczy test czynnika z raportu w USA będzie NIEROZSTRZYGNIĘTY niezależnie od tego, czy czynnik istnieje. Pętla „prereg → test → odrzuć/przyjmij" nie ma tu mocy; kolejne próby tylko podnoszą N (teraz 50) i próg Holma. Zmiana strategii poniżej wynika właśnie z tego.

## 3. Strategia: od testowania do dopuszczania z priorów + pewne zyski z implementacji

Zasada: wartość oczekiwana alfy jest bliska 0 i niemierzalna, a koszty i podatki są pewne i mierzalne. Najpierw zyski pewne, potem priory, testy tylko tam, gdzie jest moc.

### Krok A. Weryfikacja źródeł (0 prób, tani) — pierwszy
Haiku-agenci (tier T1–T5, treść streszczenia, jak `verify_quotes.py`) sprawdzają ~12 kluczowych twierdzeń: McLean–Pontiff, Chen–Velikov, HXZ, Novy-Marx, Piotroski, Cohen–Malloy–Nguyen, Da–Gurun–Warachka, George–Hwang, Bali–Cakici–Whitelaw (MAX), Barroso–Santa-Clara, Novy-Marx–Velikov (bufory), Avramov–Cheng–Metzker. Wynik do `data/candidates/2026-12-15-master_report.json` (8. klaster, ten sam JSON). Źródła T3–T5 oznaczone i nie dopuszczone.

### Krok B. Koszty, podatek, bufory (pewna wartość, 0 prób)
1. Nowy skrypt `scripts/koszty_netto.py` (nie w potoku zamrożonym; jeśli wejdzie do testu → zgodnie z regułą refreeze): spread 0,10–0,30%, wpływ rynkowy wg FIM (13,7 pb przy 2% DTV; przy 7000 USD ≈ 0), FX XTB 0,5% wejście+wyjście, podatek 19% PIT-38 rocznie [CYTOWANE: parametry z raportu; stawki XTB do potwierdzenia na dzień transakcji].
2. Raportować każdy ranking/koszyk NETTO; próg opłacalności względem SMH/„nie robić nic": wymagana alfa brutto ≈ 1,0–1,6 pp rocznie na XTB [CYTOWANE].
3. Reguła buforu w `koszyk_kompozyt.py`: wejście z top 10% rankingu, trzymanie do top 30% (redukcja obrotu ~42% wg Novy-Marx–Velikov [CYTOWANE]). To zmiana reguły budowy koszyka, nie czynnika — wymaga jednego prereg (1 próba) i nie zmienia rankingu.
4. Wszystkie zlecenia z limitem; przy kwocie 7000 USD wpływ rynkowy pomijalny, więc dominuje FX + podatek.

### Krok C. Walidacja zewnętrzna JKP (kalibracja, nie liczona do prób)
Najsilniejsza dźwignia mocy: JKP daje te same cechy w 4 regionach × 20 lat (t≈4–5 poza USA dla kompozytu) [PRZETESTOWANE]. Rozszerzyć `fetch_jkp.py` o cechy z raportu, jeśli istnieją w JKP: 52W high (`prc_highprc_252d`), residual momentum (`resff3_12_1`), MAX (`rmax1_21d`), `ocf_me`/`fcf_me`, `qmj`, `f_score`, `ni_be`, `ope_be` [NIEZWERYFIKOWANE: nazwy do sprawdzenia w pliku availability; NIE drukować całego JSON-a]. Dla każdej: t i znak globalnie vs USA vs podokresy 2005–15/2015–25. Kryterium dopuszczenia do kompozytu (ustalone ZANIM zobaczymy liczby, zapisane w prereg kalibracji):
- ≥2 niezależne źródła T1 (z kroku A),
- t>3 w „developed ex-US" lub „world ex-US" 2005–2025 (JKP),
- znak w USA zgodny (bez wymogu istotności),
- zysk po kosztach > 0 przy założeniach z kroku B.

### Krok D. Czynniki ze zmiennych, które już mamy (mało prób, rodzina z jednym Holmem)
Dostępne z cache miesięcznych cen + XBRL + French: residual momentum 12–2 (French cache), proximity 52W high (z cen miesięcznych: przybliżenie, bez dziennych), FCF/EV i OCF/EV (XBRL frames: OCF, CapEx), Piotroski F-Score (XBRL roczne), wolatilność-skalowane momentum (Barroso–Santa-Clara). Wymagają danych dziennych i NIE są dostępne w obecnym cache: MAX, Frog-in-the-Pan ID (limit Yahoo; pobranie dzienne ~4,3 tys. tickerów = osobne zadanie z ryzykiem 429).
- Jeden prereg zbiorczy „rodzina cenowo-fundamentalna v1" (≤5 wariantów; licznik prób 50 → ≤55), jedno kryterium, Holm w rodzinie, MDE z prereg, werdykt „nierozstrzygnięte" jest oczekiwanym wynikiem (patrz sekcja 2). Cel testu: spójność znaku i brak sprzeczności z JKP, nie potwierdzenie.
- `red-team` przed uruchomieniem (Haiku, izolowany).

### Krok E. Czego NIE budować (dane niedostępne lub brak mocy)
- Lazy Prices, SUE.txt/PEAD.txt (teksty 10-K/transkrypcje): `www.sec.gov/Archives` zwraca 403, brak darmowych transkrypcji [PRZETESTOWANE wcześniej]. Do odblokowania tylko przez użytkownika (host) lub płatne źródło.
- ΔCVOL/ΔPVOL (opcje), short interest, rewizje analityków FREV/REV6 (IBES): brak darmowych danych.
- SURGE/SUGP/ΔEGP kwartalnie: frames XBRL nie mają daty złożenia (look-ahead — znana pułapka), wymagałyby companyfacts per spółka; koszt wysoki, moc niska → odłożone.
- 5-warstwowy system z LightGBM, wagi 35/30/20/15, stop-lossy ATR: zbyt wiele stopni swobody względem efektywnej próby; Avramov–Cheng–Metzker: zyski ML spadają o 64–77% po usunięciu spółek trudnych do arbitrażu [CYTOWANE]. Odrzucone do czasu pojawienia się wyniku, który to uzasadni.

### Krok F. Co robi „model" dla Twojego slotu (semi, 7000 USD)
W uniwersum ~70 spółek półprzewodnikowych przekrój nie ma mocy (wyniki z 14.12) [PRZETESTOWANE]. Praktyczna konstrukcja: koszyk tiltowany priorami (kompozyt: B/M, GP/A, asset growth, issuance, momentum) vs SMH, z buforem, netto po kosztach; alternatywa „nie robić nic" i SMH zawsze w rankingu. Oczekiwana alfa netto ≈ 0 ± kilka pp; raport sam wskazuje model jako część satelitarną (20–30% akcji) po ≥6 mies. paper-tradingu [CYTOWANE].

### Krok G. Kill conditions i dziennik prospektywny
Przyjąć z raportu, dostosowane do forward-log (rozliczenie po 60 sesjach, 1. wpis 2026-12-11 → 2027-03-11): skumulowana nadwyżka netto < −10 pp po 12 mies. lub < −15 pp w dowolnym momencie; 24-mies. IC Spearmana ≤ 0; koszty rzeczywiste > 0,5% rocznie (XTB); rozjazd backtest–papier > 1 pp/kwartał [CYTOWANE; progi ZAŁOŻENIE do zatwierdzenia]. Dodać do `forward_log.py settle` kolumnę netto i IC. Bezwarunkowy powrót do pasywnego ETF przy braku dodatniej alfy netto po 3 latach.

## 4. Kolejność i budżet prób

| # | Krok | Prób | Wynik |
|---|---|---|---|
| 1 | A: weryfikacja źródeł | 0 | lista dopuszczonych |
| 2 | B1–B2: koszty netto | 0 | raporty netto |
| 3 | C: JKP rozszerzone | 0 (kalibracja) | tabela t, znaki, podokresy |
| 4 | B3: bufor top10/top30 | 1 | prereg reguły koszyka |
| 5 | D: rodzina v1 | ≤5 | spójność znaku, nie dowód |
| 6 | G: kill/IC w forward-log | 0 | rozliczenie 03.2027 |

Stan licznika: 50; po całości ≤56 [ZAŁOŻENIE]. Werdykt „przewaga modelu" dopiero po rozliczeniu dziennika (≥6 wpisów wg skilla forward-log); do tego czasu uczciwy punkt odniesienia to „nie robić nic" i SMH.
