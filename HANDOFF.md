# HANDOFF 2026-12-15 (koniec długiej sesji)
Repo `Andrzejdzierzakk/apiii`, gałąź `claude/nifty-noether-zabnb5` (bez PR bez prośby). Najpierw CLAUDE.md (reguły + tabela skilli do wywołania SAMODZIELNIE), potem ten plik.

## 1. Data i reżim
- 15.12.2026. SMH 422,26 (−36,9% od szczytu z 22.06.2026, stan 14.12) [PRZETESTOWANE wcześniej]. Rotacja podatkowa wstrzymana na prośbę użytkownika. Agenci: zawsze `model: haiku`.
- Model: BRAK potwierdzonego czynnika wyboru spółek. Punkt odniesienia: „nie robić nic" i SMH; koszyk zamiast pojedynczej spółki.

## 2. Policzone i zacommitowane
- Potok ZAMROŻONY `pipeline-v17` (`data/pipeline_freeze.json`; sprawdź `python3 -I scripts/pipeline_freeze.py --check`). 86 testów `tests/test_pipeline.py`. Moduły: `mde.py`, `boot.py` (bootstrap po latach), `prereg_gate.py` (parametry/commit/wersja), `prereg.py` (7 argumentów: kryterium, MDE, parametry JSON), `trial_registry.py` → licznik prób 50 (baza 37 nieodtwarzalna z plików).
- Audyt: `reports/2026-12-15-audyt-metodyki.md` (+ ustalenia agenta Haiku zweryfikowane), `reports/2026-12-15-quant-research-ocena.md` (Deflated Sharpe N=41: B/M v3 0,21; issuance 0,01; momentum 0,00).
- B/M: v1 (t≈3,4) i v2 BŁĘDNE (splity). B/M filtr główny (`data/bm_v3_results.json`, prereg #43): cały +0,50 pp/mies., t_rok 1,13, boot_p 0,24, MDE 1,32: NIEROZSTRZYGNIĘTE (`reports/2026-12-15-filtr-glowny.md`). Issuance (prereg #44, filtr główny): +0,105, t 0,22: nierozstrzygnięte. Stary czynnik issuance zanieczyszczony splitami (76% błędów w oknach splitu).
- Kontrola dodatnia `reports/2026-12-15-kontrola-dodatnia.md`: wyrównanie OK; znak ujemny momentum = artefakt tanich akcji (z filtrem +0,2 pp/mies., t≈0,6). Jeden filtr główny w `scripts/filters.py` (od v6); moc kalibracji: 0,5 pp/mies. 60–63%, 1,0 pp 99,7%.
- Kalibracja momentum `data/calibration_momentum.json`: Q5−Q1 −0,61 pp/mies. (znak odwrotny do literatury; przeżywalność?); moc: efekt 0,5 pp wykrywany w 22–25%, 1,0 pp w 62%.
- Kandydaci czynników: `data/candidates/*.json` (7 klastrów); `data/candidates/quote_check_2026-12-15.json` (118 cytatów: 30 A/T1, 4 A/T2, 1 A/T3, 7 A*, 1 B, 75 C); `data/candidates/dopuszczeni_do_prereg.json` = 41 dopuszczonych. `scripts/verify_quotes.py`.
- `docs/learnings.md` (pułapki: adjclose+akcje, ramki XBRL, blokady).
- Szerokie uniwersum WYKONANE (prereg #46, `reports/2026-12-15-szerokie-uniwersum.md`, `data/broad_results.json`): B/M cały +0,07 pp/mies., t 0,18, podokresy −0,53 i +1,07: NIEROZSTRZYGNIĘTE; placebo OK; moc momentum 0,25 pp 81–84%. Cache `data/cache/2026-12-15/` (sec_meta 6855 CIK, ceny Yahoo 4266 plików, ramki dei/equity).

- Momentum na całym rynku USA z finansami (prereg #48, `reports/2026-12-15-momentum-caly-rynek.md`): +0,18 pp/mies., t 0,57, MDE 0,91: NIEROZSTRZYGNIĘTE.

- GP/A (rentowność) Fama-MacBeth (prereg #49, `reports/2026-12-15-czynnik-rentownosc.md`): filtr główny +0,35 pp/mies., t 1,07; bez filtra +1,10 (t 3,76): efekt koncentruje się w mikrokapach; NIEROZSTRZYGNIĘTE.
- KOMPOZYT fundamentalny z wagami czasowymi 1,0/0,6/0,3 (prereg #50, `reports/2026-12-15-kompozyt-fundamentalny.md`): +0,44 pp/mies., t 0,99, NIEROZSTRZYGNIĘTE; 4 z 5 składników ze znakiem z literatury; bayes +0,26..+0,38 pp/mies. (prior French, założenie). Zapisano w forward-logu: `data/forward_log/2026-12-14-kompozyt-v17.json` (1396 spółek, rozliczenie ok. połowy marca 2027: `python3 -I scripts/forward_log.py settle`), raport `reports/2026-12-15-koszyk-kompozyt-forward.md`. Wpisy forward: v3 (2026-12-11), v4 (2026-12-11), kompozyt (2026-12-14). `forward_log.py` działa bez yfinance (fallback Yahoo chart).
- Walidacja JKP (`reports/2026-12-15-walidacja-jkp.md`, `data/jkp_check.json`): kompozyt 5 czynników +0,22..+0,23%/mies. (t 4,3..5,3) na rynkach rozwiniętych/wschodzących/świat bez USA w 2005-2025; USA +0,15% (t 1,57). Dane: `data.jkpfactors.com` (parquet `[region]_[czynnik]_[monthly]_[vw_cap]`), `scripts/fetch_jkp.py`.
- Walidacja French (`reports/2026-12-15-walidacja-french.md`), audyty (`reports/2026-12-15-audyt-metodyki.md`, sekcje 2 i 3).

## 3. Ślepe zaułki i niedziałające źródła
- Bez kosztów, N_eff<30 (B/M ~15 lat), OOS 2025+ zużyty dla B/M/issuance/momentum: kończymy te czynniki na tym zbiorze (wniosek: nierozstrzygnięte).
- Zablokowane: `www.sec.gov/files`, `/Archives` (403), Stooq (JS), ssrn/nber/econpapers/aqr (DNS). Brak cen spółek zdelistowanych (przeżywalność). XBRL przed 2009 rzadkie; `dei` okładki od 2009.
- Klucze: OpenRouter zapisany, ale 401 (proxy nie podpina); Gemini wymaga nagłówka `x-goog-api-key` (formularz tego nie zapisze → ustawienia środowiska). Brak `pyarrow` → stare pickle w cache 2026-12-14 nieczytelne (nie instalować bez zgody).
- Skill `quant-research` w repo bez `scripts/` i `examples/`. Pluginy (equity-research, QuanterLab) NIEzainstalowane.

## 4. Otwarte pytania / blokery
- Dane z delistingami (CRSP/Compustat?) — bez nich wyniki obciążone przeżywalnością.
- Kryteria „jakościowego modelu" wg Tomasza Treli: nieznane (brak publicznych źródeł); poprosić użytkownika o link.
- Cel: pojedyncza spółka vs koszyk (spread kwintylowy ≠ wybór jednej spółki).
- Zostało z audytu: test czytający prereg we wszystkich skryptach, kontrola dodatnia, próg pokrycia, holdout, Holm po rodzinie, SIC point-in-time.

## 5. Pierwszy krok w nowej sesji
0a. BRAMKA JKP v2 WYKONANA (`reports/2026-12-15-bramka-jkp-v2.md`): dopuszczone qmj, resff3_12_1, fcf_me, ni_be, ope_be; reguła B dla slotu NIE spełniona (dolna 80% netto < 0) → SMH/nie robić nic; następny krok: ranking v5 do forward-log (bez kapitału).
0. PLAN NA NAJBLIŻSZE DNI: `reports/2026-12-15-plan-5-dni.md` (model v5: bramka dowodowa JKP, koszty netto, kompozyt v2 + posterior, ranking v5, automat miesięczny). Zacznij od Dnia 1, chyba że użytkownik zdecyduje inaczej.
1. `git log -3`; `python3 -I scripts/pipeline_freeze.py --check`; `python3 -I -m unittest discover -s tests`.
2. Dokończ ceny: `nohup python3 -I scripts/fetch_universe_all.py prices > /tmp/u_prices.log 2>&1 &` (pomija istniejące), potem commit cache.
3. Fama-MacBeth WYKONANY (prereg #47, `reports/2026-12-15-fama-macbeth.md`): nachylenie cały +0,007 pp/mies., podokresy −0,70 i +1,19: NIEROZSTRZYGNIĘTE; MDE zmierzone 1,13 pp/mies. (FM NIE podniósł mocy; symulacje mocy w losowy sygnał zawyżają moc). Dalszy wzrost mocy tylko przez dłuższe dane (CRSP/Compustat), inne rynki lub forward-log. Nowy test: prereg (7 arg.) + `red-team` PRZED uruchomieniem; poprawka awarii bez zmiany testu: `pipeline_freeze.py --zgodna-z <wersja> --powod`.
4. Skille wywołuj sam wg tabeli w CLAUDE.md. Commity: stopka Co-Authored-By (model zgodny z bieżącym) + Claude-Session.
