# HANDOFF 2026-12-15 (zamknięcie etapu: strategia jakości)
Repo `Andrzejdzierzakk/apiii`, gałąź `claude/nifty-noether-zabnb5` (bez PR bez prośby). Najpierw CLAUDE.md, potem ten plik, potem `reports/2026-12-15-strategia-jakosci-modelu.md`. Poprzednia wersja tego pliku: historia git.

## 1. Data i reżim
- 15.12.2026. Brak potwierdzonego czynnika (52 próby: 37 bazowe + nr 38–51 + niezarejestrowany v5). Punkt odniesienia: „nie robić nic" i SMH.
- Rotacja podatkowa wstrzymana na prośbę użytkownika. Agenci zawsze `model: haiku`. Potok zamrożony, `pipeline_freeze.py --check` = OK.

## 2. Policzone i zacommitowane
- Strategia po red-team: `reports/2026-12-15-strategia-jakosci-modelu.md` (ścieżki A podatki/koszty/ryzyko, B test JKP, C forward-log; sekcja 6 = poprawki red-team).
- Bramka JKP v2: `data/jkp_bramka_kompozyt.json` (ex-US wal. t 4,25, SE 0,058; USA t 0,76, SE 0,233); `reports/2026-12-15-bramka-jkp-v2.md`.
- v5 i v5-cap1B (prereg #51) w forward-log 2026-12-15; rozliczenie najwcześniej ~11.03.2027 (`forward_log.py settle`).
- `scripts/run_monthly.py` (obserwacja miesięczna; bez harmonogramu; bilans FY2025, zmiana roku = nowa prereg).
- Podatki/portfel: `tax_rotation.py` → `data/tax_rotation.json` (strata 10 703 PLN bez flag); `portfolio_risk.py` → `data/portfolio_risk.json` (IKE 0% i poza FX; XTB netto 3 subkont; FX 0,5%; lista `dozwolone_do_sprzedazy` w config PUSTA = brak sprzedaży).
- Skanery „tonącego statku": v1 `titanic_screen.py` (progi a priori, JEDYNY do forward-logu), v2–v4 (`titanic_screen_v2/3/4.py`; progi po obejrzeniu danych; NIE do decyzji). v3: wycena P/E>50, zarząd Form 4 (brak danych). v4: R1 przychody ≤0% r/r, M1 marża < 90% poprzedniej.
- Research: `reports/Kryteria Wall Street i stan portfela.md`; notatki `research_notes/` (kryteria, 15 spółek, zasady skreśleń: fundusze/indeksy/banki, branże, Form 4 częściowo).

## 3. Ślepe zaułki / niedziałające źródła
- `scripts/titanic_test.py`: WSTRZYMANY. Uniwersum bez spółek zdelistowanych = test sygnałów upadłości mierzy błąd przeżycia. Nie uruchamiać.
- SEC Archives XML (Form 4): 403 bez kontaktu w User-Agent. openinsider.com: 503.
- Hosty IR blokowane (DNS): pr.tsmc.com, prnewswire, globenewswire, news.skhynix.com, ir.appliedmaterials.com, investor.wdc.com, spglobal.com, msci.com, publishing.gs.com.
- JKP: URL tylko w formie z nawiasami `%5B…%5D` (bez nawiasów 404). `all_themes` = 13 tematów, nie cechy.
- 7 pozycji bez CIK w sec_meta: ASML, TSM, AVGO, ASM, V, UNH, 000660.KS.

## 4. Otwarte pytania / blokery
- Kontakt do User-Agent SEC (zgoda użytkownika; to jego dane) → Form 4.
- Czy JKP ma miesiące 2026 (jedyne świeże OOS).
- Lista `dozwolone_do_sprzedazy` (decyzja użytkownika).
- Harmonogram `run_monthly.py` (niezatwierdzony).

## 5. Pierwszy krok w nowej sesji
`python3 -I scripts/pipeline_freeze.py --check`, potem sprawdzić ostatnią datę w `[usa]_[o_score]_[monthly]_[vw_cap].parquet` (JKP), potem prereg kompozytu B wg sekcji 6 strategii: 10 cech (o_score, z_score, kz_index, sale_gr1, sale_gr3, ebit_sale, niq_su, saleq_su, sale_me, ni_inc8q), znaki z literatury, równe wagi, bez wyboru, placebo z odwróconymi znakami, zakończenie przy korelacji z kompozytem v2 > 0,8; red-team prereg przed uruchomieniem.
