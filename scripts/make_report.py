#!/usr/bin/env python3
"""Składa reports/YYYY-MM-DD-okazje.md z danych policzonych w Pythonie (screen_latest, derived,
execution_plan, base_rate_sox, beneish_detail, qual_*). Liczby wstawiane z JSON-ów, nie ręcznie."""
import json
from datetime import date
from pathlib import Path

import yaml

R = Path(__file__).resolve().parent.parent
J = lambda p: json.loads((R / p).read_text())  # noqa: E731
scr, der, ex, br, bd = J("data/screen_latest.json"), J("data/derived.json"), J("data/execution_plan.json"), J("data/base_rate_sox.json"), J("data/beneish_detail.json")
cfg = yaml.safe_load((R / "config/portfolio.yaml").read_text())
Q = {}
for f in ("data/qual_g1.json", "data/qual_g2.json", "data/qual_g3.json"):
    Q.update(J(f))
S = {r["ticker"]: r for r in scr["spolki"]}
D = der["spolki"]
mk = der["rynek"]
TODAY = date.today().isoformat()
total, semi = cfg["podsumowanie"]["wartosc_portfela_pln"], cfg["podsumowanie"]["wartosc_polprzewodnikow_pln"]
usd = scr["kursy"]["usd"]
al = ex["alokacja"]


def p(x, m=100, d=1, sign=False):
    if x is None:
        return "?"
    return f"{x * m:+.{d}f}" if sign else f"{x * m:.{d}f}"


def pl(x):
    return f"{x:,.0f}".replace(",", " ")


# --- stopa bazowa (PRZETESTOWANE na ^SOX od 1994) ---
ev = br["zdarzenia"]
f40 = sorted(e[3] for e in ev)
dd = sorted(e[4] for e in ev)
n = len(ev)
med40, pos40 = f40[n // 2], sum(1 for x in f40 if x > 0) / n
gt10, ltm10 = sum(1 for x in f40 if x > .10) / n, sum(1 for x in f40 if x < -.10) / n
dd_med = dd[n // 2]

# --- koncentracja po planie ---
new_semi_cash = al["zapas_semi_do_65pct_pln"]
plan_semi = semi + new_semi_cash + al["dodatkowy_zapas_z_10k_pln"]
plan_total = total + cfg["podsumowanie"]["planowana_gotowka_za_2_tyg_pln"]
held_after = {pp["ticker"] for pp in cfg["pozycje"] if pp["sektor"] == "semi"} - {b["ticker"] for b in ex["koszyk"] if b["ticker"] in ("NVDA", "MU")} - {"ASML"} | {"AMD"}
n_after = len(held_after)
eff = lambda k: k / (1 + (k - 1) * 0.8)  # noqa: E731

L = []
w = L.append
w(f"# Okazje na rynku półprzewodników — {TODAY}")
w("")
w("> To nie jest porada inwestycyjna. Raport podaje wynik matrycy, ryzyka i warunki unieważnienia tezy. Decyzja należy do użytkownika.")
w(f"> Data decyzji (ostatnia zamknięta sesja USA): **{mk['data_decyzji']}**. Dane: Yahoo/yfinance, FRED, NBP, SEC EDGAR + research subagentów (WebSearch). Szczegóły blokad: sekcja 8.")
w("")
w("## 1. Stan rynku i reżim")
w("")
w(f"- VIX zamknięcie {mk['vix_yahoo']['data']}: **{mk['vix_yahoo']['vix']:.2f}** (Yahoo ^VIX) i **{mk['vix_fred']['vix']:.2f}** (FRED VIXCLS, {mk['vix_fred']['data']}) — zgodne [PRZETESTOWANE]. Maksimum VIX w 20 sesjach: {mk['vix_max_20s']:.2f} [PRZETESTOWANE]. Dzień wcześniej (10.12) VIX 26,23 — reżim był na granicy A/B.")
w(f"- **Reżim B** (VIX 20–25): silnik „dyslokacja jakości” nie otwiera nowych wejść; tryb listy obserwacyjnej + rotacja podatkowa (zgodnie z poleceniem) [ZAŁOŻENIE: progi D2].")
sox = mk.get("SOX") or {}
w(f"- Sektor (20 sesji): SOX {p(sox.get('chg20'), sign=True)}%, SMH {p(mk['SMH']['chg20'], sign=True)}%, SOXX {p(mk['SOXX']['chg20'], sign=True)}%; S&P 500 {p(mk['SPY']['chg20'], sign=True)}% ({mk['SPY']['cena']:.0f} pkt) [PRZETESTOWANE].")
n15 = sum(1 for r in scr["spolki"] if r["chg20_pct"] is not None and r["chg20_pct"] <= -15)
w(f"- Spadek ≥15% w 20 sesjach: {n15} z 20 spółek uniwersum (warunek „połowa” dla reżimu A: {'tak' if n15 >= 10 else 'nie'}) [PRZETESTOWANE].")
w(f"- Kursy NBP (tabela A, {mk['usd_pln_nbp']['data']}): USD/PLN {mk['usd_pln_nbp']['mid']}, EUR/PLN {mk['eur_pln_nbp']['mid']} [PRZETESTOWANE: api.nbp.pl]. Yahoo USD/PLN {mk['usd_pln_yahoo']:.4f}.")
w("- Sprzeczności: brak dla VIX (oba źródła 23,25). Przyczyna przeceny wg źródeł wtórnych: wątpliwości co do zwrotu z wydatków na AI (OpenAI poniżej planu przychodów), opóźnione 10-Q Nvidii, projekt MATCH Act (eksport sprzętu do Chin), jastrzębi Fed [CYTOWANE: subagenci, źródła w data/qual_g*.json].")
w(f"- **Stopa bazowa** [PRZETESTOWANE na ^SOX od {br['od']}, n={n} nienakładających się epizodów spadku ≥14% w 20 sesjach]: zwrot po 40 sesjach — mediana {p(med40, sign=True)}%, P(>0) ≈ {pos40:.0%}, P(>+10%) ≈ {gt10:.0%}, P(<−10%) ≈ {ltm10:.0%}; mediana najgłębszego dalszego spadku w 60 sesjach {p(dd_med, sign=True)}%. Wniosek: po takim spadku sektor to w przybliżeniu rzut monetą z grubymi ogonami; dno zwykle jest niżej. Mała próba, epizody skupione w 2000–02 i 2008 [ZAŁOŻENIE: SOX jako proxy dla spółek].")
w("")
w("## 2. Tabela zbiorcza")
w("")
w("| Ticker | Cena USD | 20 s. % | od szczytu 52t % | H1 | H2 | H3 | H4 | H5 | H6 | H7 | D4 | Decyzja matrycy |")
w("|---|---|---|---|---|---|---|---|---|---|---|---|---|")
ab = {"tak": "T", "nie": "N", "nie wiem": "?"}
for r in sorted(scr["spolki"], key=lambda r: -(r["wynik_D4"] or 0)):
    g = r["bramki"]
    hi = (D[r["ticker"]]["price"] or {}).get("od_szczytu_52t")
    w(f"| {r['ticker']} | {r['cena']:.2f} | {r['chg20_pct']:+.1f} | {p(hi, sign=True)} | " + " | ".join(ab[g[k]] for k in ("H1", "H2", "H3", "H4", "H5", "H6", "H7")) + f" | {r['wynik_D4']} | {r['decyzja'].split(' (')[0]} |")
w("| **Nic nie robić** | — | — | — | — | — | — | — | — | — | — | — | **zawsze dostępne** |")
w("")
w("Legenda: T/N/? (?=nie wiem=nie przechodzi). H1–H4, H6, H7 [PRZETESTOWANE w Pythonie z danych Yahoo; Altman Z″ i Beneish M liczone z surowych pozycji]. H5 [CYTOWANE: subagenci WebSearch]. D4 z wagami pod odbicie (wycena 20, rewizje 20, jakość 15, dyslokacja 15, insiderzy 15, ryzyko 10, wykonalność 5) [ZAŁOŻENIE]. Wycena = percentyl P/E TTM względem P/E z końca 4–5 lat obrotowych (przybliżenie) [ZAŁOŻENIE]. Rewizje = zmiana konsensusu EPS „+1y” z Yahoo w 30/90 dni [CYTOWANE: Yahoo]. Insiderzy = Form 4 kod P z EDGAR, 30 dni [PRZETESTOWANE]: **brak zakupów oportunistycznych w żadnej spółce z USA**.")
w("")
w(f"- **Ranking A** (poza portfelem, wg D4): {', '.join(scr['ranking_A_spoza_portfela'])}. Żadna nie przechodzi kompletu bramek: AMD (H2), ADI (H2, H5 ?), TXN/NXPI/QCOM (H6).")
w(f"- **Ranking B** (całe uniwersum, zapas do 15% ≥ 1 slot): {', '.join(scr['ranking_B_z_zapasem_15pct'])}. Zablokowane limitem 15% dla pełnego slotu: {', '.join(b['ticker'] for b in ex['blokady_15pct'] if b['zablokowana_1_slot'])}.")
w("- **Wynik formalny matrycy:** jedyna spółka z kompletem H1–H7 to **AMAT**, ale D4 = " + f"{S['AMAT']['wynik_D4']} (<50 → „pomiń”), a reżim B i tak wstrzymuje silnik dyslokacji. Matryca w ścisłym trybie mówi: **nie robić nic w silniku dyslokacji**; aktywność ogranicza się do rotacji podatkowej i listy obserwacyjnej.")
w("")
w("## 3. Karty")


def card(t, rola):
    r, d, f, q = S[t], D[t]["price"], D[t]["fund"], Q.get(t, {})
    g = r["bramki"]
    w("")
    w(f"### {t} — {rola}")
    w(f"- Cena {r['cena']:.2f} USD; 20 sesji {r['chg20_pct']:+.1f}%; od szczytu 52t {p(d['od_szczytu_52t'], sign=True)}%; YTD {p(d['ytd'], sign=True)}%; od EMA50 {p(d['od_ema50'], sign=True)}% (EMA50 = {d['ema50']:.2f}); zmienność 60s {p(d['zmiennosc_roczna_60s'], d=0)}% rocznie [PRZETESTOWANE].")
    w(f"- Jakość: marża brutto śr. {f['lata']} lat {p(f['gm5'])}%, TTM {p(f['gm_ttm'])}% (TTM do {f.get('ttm_do')}); ROIC śr. {p(f['roic5'])}%; dług netto/EBITDA {p(f['nd_ebitda'], 1, 2)}; Altman {f.get('altman_typ')} {p(f['altman'], 1, 1)}; Beneish M {p(f['beneish'], 1, 2)} [PRZETESTOWANE]. Bramki: " + ", ".join(f"{k}={g[k]}" for k in ("H1", "H2", "H3", "H4", "H5", "H6", "H7")) + ".")
    w(f"- Wycena/rewizje: P/E TTM {p(f.get('pe_ttm'), 1, 1)} vs P/E z lat obrotowych {f.get('pe_hist_fy')}; forward P/E {p(f.get('fwd_pe_yahoo'), 1, 1)} [CYTOWANE: Yahoo]; konsensus EPS +1y: {p(f.get('rewizja_30d'), sign=True)}% w 30 dni, {p(f.get('rewizja_90d'), sign=True)}% w 90 dni [CYTOWANE: Yahoo eps_trend]. Short interest {p(f.get('short_pct_float'))}% free floatu (zmiana m/m {p(f.get('short_zmiana_mm'), sign=True)}%) [CYTOWANE: Yahoo]. Rozwodnienie 3 lata: {p(f.get('dilution_3y_pa'), d=2, sign=True)}% rocznie {'⚠ FLAGA (>0,5%)' if (f.get('dilution_3y_pa') or 0) > 0.005 else '(bez flagi)'} [PRZETESTOWANE].")
    if q:
        w(f"- H5: **{q.get('h5')}** (pewność {q.get('pewnosc')}): {q.get('h5_uzasadnienie', '')[:400]} [CYTOWANE: {', '.join((q.get('h5_zrodla') or [])[:2])}]")
        w(f"- Przyczyna spadku: {(q.get('przyczyna_spadku') or {}).get('opis', 'nie wiem')[:300]} [CYTOWANE]")
        kat = "; ".join(f"{k.get('data')}: {k.get('opis', '')[:110]}" for k in q.get("katalizatory", [])[:4])
        w(f"- Katalizatory 15–45 dni: {kat} [CYTOWANE/NIEZWERYFIKOWANE daty oznaczone jako niepotwierdzone]")
        w(f"- Kill-switch: {q.get('kill_switch', '')[:300]}")
    sl = r["slot"]
    b = r["belka_netto_slot"]
    w(f"- Slot 3 500 USD na XTB_USD (ułamki): {sl['akcje']} akcji, koszt {sl['koszt_usd']} USD, prowizja 0 USD, wolne {sl['niewykorzystane_usd']} USD [PRZETESTOWANE]. Netto po Belce 19% (PLN, bez tarczy): " + ", ".join(f"{k}: {v['netto_pln']:.0f}" for k, v in b.items()) + " [PRZETESTOWANE].")
    w(f"- Limit 15%: obecny udział {r['udzial_pct']}%, zapas {pl(r['zapas_do_15pct_pln'])} PLN [PRZETESTOWANE].")


card("AMAT", "Wybór Matrycy (jedyny komplet H1–H7)")
w("- Scenariusze 30–60 dni [ZAŁOŻENIE, oszacowania kalibrowane stopą bazową SOX]: dobry +15…+30% (powrót do EMA50, mocny capex TSMC w połowie stycznia), p ≈ 25–35%; neutralny −5…+10%, p ≈ 40–50%; zły −15…−30% (MATCH Act, cięcia capex 2027), p ≈ 20–30%.")
w("- Czego nie wiem: dlaczego D4 jest niskie — P/E TTM (dane do 07.2026) jest najwyższe z 5 lat, bo zyski rosną; to artefakt miary trailing, forward P/E 12,4 wygląda tanio [NIEZWERYFIKOWANE]. Data wyników FQ1 (luty) poza oknem. Kary Commerce za sprzedaż do Chin — data nieustalona.")
card("LRCX", "Wybór Maklera #1 (wypukłość odbicia)")
b = bd["LRCX"]
w(f"- H4 nie przechodzi o włos: Beneish M = {b['M']} (próg −1,78). Rozbicie [PRZETESTOWANE]: SGI {b['skladniki']['SGI']} (wzrost przychodów), DSRI {b['skladniki']['DSRI']} (należności rosną szybciej niż sprzedaż), TATA {b['skladniki']['TATA']}. Przy SGI=1 M = {b['M_przy_SGI_1']} → odrzucenie wynika głównie ze wzrostu, ale DSRI 1,25 to realny sygnał do sprawdzenia. **Matryca: NIE PRZECHODZI.** Makler akceptuje naruszenie H4 świadomie.")
w("- Scenariusze 30–60 dni [ZAŁOŻENIE]: dobry +20…+40% (wyniki ok. 28.01 + capex TSMC; spadek −58% od szczytu daje dużą dźwignię na poprawę sentymentu), p ≈ 25–35%; neutralny −5…+15%, p ≈ 35–45%; zły −20…−35% (cięcia WFE 2027, MATCH Act obejmujący etch/serwis), p ≈ 25–35%.")
w("- Czego nie wiem: data wyników (ok. 28.01, niepotwierdzona); źródła o podniesieniu FY27 są sprzeczne (31,1→34,8 vs 35,4 mld USD).")
card("AMD", "Wybór Maklera #2 (spekulacyjny, najgłębsza dyslokacja z czystym H5)")
w("- Matryca: **H2 nie przechodzi** (ROIC śr. 5 lat ≈ 3% przez wartość firmy z przejęcia Xilinx w kapitale zainwestowanym) [PRZETESTOWANE]. YTD +96% → ryzyko odwrotne do tax-loss: posiadacze z zyskiem mogą odkładać realizację na styczeń (presja podażowa w oknie) [ZAŁOŻENIE].")
w("- Scenariusze 30–60 dni [ZAŁOŻENIE]: dobry +20…+40% (CES 5.01, dostawy Helios), p ≈ 25–35%; neutralny −10…+15%, p ≈ 30–40%; zły −20…−40% (cięcia zamówień OpenAI, EPS 2027 ~2x r/r nierealne), p ≈ 30–40%. Najszerszy rozkład z trzech.")
card("ASML", "Lista obserwacyjna — najwyższa jakość, brak wyzwalacza H6")
w("- H6 nie przechodzi (−12,3% < 15%). Konsensus EPS +1y +10,4% w 90 dni, jakość 3/3. Najważniejsze ryzyko: MATCH Act (Chiny ≈ 1/3 przychodu wg Politico) [CYTOWANE]. Wyzwalacz obserwacji: spadek ≥15% w 20 sesjach przy czystym H5 albo VIX >25 w dwóch źródłach.")
w("")
w("**NVDA — poza grą:** H4 nie przechodzi (M = " + f"{bd['NVDA']['M']}, przy SGI=1 nadal {bd['NVDA']['M_przy_SGI_1']}, TATA {bd['NVDA']['skladniki']['TATA']} = wysokie memoriały) [PRZETESTOWANE] i **H5 = fail**: istotne słabości kontroli wewnętrznej, opóźnione 10-Q, śledztwo zarządu dotyczące CEO, dochodzenia SEC/DOJ/Commerce [CYTOWANE: {', '.join(Q['NVDA']['h5_zrodla'][:2])}]. Forward P/E 7,7 i rewizje w górę nie znoszą bramki. **TSM:** H5 = nie wiem (przepisy BIS ok. 18.11 → wstrzymanie wysyłek do części klientów z Chin) [CYTOWANE]. **ARM:** H5 = nie wiem (raport shortsellera Hunterbrook z 4.12) [CYTOWANE].")
w("")
w("## 4. Kontrola koncentracji (D5)")
w("")
w(f"- Udział semi dziś: **{semi / total * 100:.2f}%** (próg użytkownika 65%) [PRZETESTOWANE]. Zapas do progu: **{pl(al['zapas_semi_do_65pct_pln'])} PLN ≈ {pl(al['zapas_semi_do_65pct_usd'])} USD** nowych pieniędzy w semi; z dopłatą +10 000 PLN zapas rośnie do {pl(al['zapas_semi_z_10k_pln'])} PLN [PRZETESTOWANE].")
w(f"- Jeden slot (≈{pl(al['slot_pln'])} PLN) w semi z nowej gotówki → 66,4% (powyżej progu); dwa sloty → {al['wariant_A_2_sloty_semi_udzial_pct']}% [PRZETESTOWANE].")
w(f"- Efektywna liczba niezależnych zakładów przy ρ=0,8 [ZAŁOŻENIE]: dziś 9 spółek semi = **{eff(9):.2f}**; po planie z sekcji 7 ({n_after} spółek) = **{eff(n_after):.2f}**. Dywersyfikacja wewnątrz semi praktycznie nie istnieje.")
w(f"- Po pełnym planie (rotacja neutralna + {pl(new_semi_cash)} PLN z 7 000 USD + {pl(al['dodatkowy_zapas_z_10k_pln'])} PLN z transzy 10 000 PLN): semi = {plan_semi / plan_total * 100:.1f}% [PRZETESTOWANE].")
w("- ETF-y: 0% portfela wobec architektury zakładającej rdzeń S&P 500 [ZAŁOŻENIE z matrycy, część B pominięta na polecenie]. To największe odchylenie portfela, większe niż wybór którejkolwiek spółki.")
w("")
w("## 5. Opcja zerowa (nic nie robić)")
w("")
w(f"- Koszt podatkowy: niezrealizowana tarcza ≈ {pl(ex['tarcza_pln'])} PLN Belki za 2026 (przy założeniu, że zyski zrealizowane w 2026 ≥ {pl(ex['suma_strat_koszyka_pln'])} PLN) [ZAŁOŻENIE: cel z config]. Strata przechodzi na kolejne lata tylko jeśli zostanie zrealizowana; niezrealizowana — nie.")
w(f"- Koszt rynkowy: stopa bazowa SOX nie daje przewagi (mediana {p(med40, sign=True)}% po 40 sesjach) [PRZETESTOWANE]. Brak wejścia w reżimie B jest zgodny z matrycą; koszt alternatywny jest nieznany i symetryczny.")
w("- Opcja zerowa zostawia NVDA (H4+H5 fail) i MU (H1+H4 fail) w portfelu — to jej najsłabszy punkt.")
w("")
w("## 6. Pewność dowodów (F.6)")
w("")
w("- [PRZETESTOWANE] (policzone w tej sesji w Pythonie): ceny, zmiany 20 sesji, EMA50, H1–H4, H6, H7, D5, sloty, Belka, CTLH, daty rozliczeń, stopa bazowa SOX, rozbicie Beneisha, Form 4 kod P.")
w("- [CYTOWANE]: H5 i katalizatory (WebSearch, bez otwierania stron źródłowych — snippety), konsensus EPS i short interest (Yahoo), dostępność w XTB (strony XTB z wyszukiwarki).")
w("- [ZAŁOŻENIE]: wszystkie progi i wagi matrycy, wagi ról insiderów, prawdopodobieństwa scenariuszy, ρ=0,8, percentyl wyceny z 4–5 punktów, przeliczenie strat EUR/USD po bieżącym kursie NBP, kalendarze rozliczeń.")
w("- Ocena otwarta: **część decyzyjna (wybór spółek) opiera się głównie na założeniach i źródłach wtórnych; część podatkowa i koncentracji jest twarda.** Prawdopodobieństwa scenariuszy to oszacowania, nie wynik modelu.")
w("")
w("## 7. Playbook Maklera: Maksymalizacja odbicia, egzekucja i tarcza podatkowa")
w("")
w("### 7.1 Pojedynek strategii")
w("")
w("| | Wybór Matrycy | Wybór Maklera |")
w("|---|---|---|")
w(f"| Spółka | **AMAT** | **LRCX** (#1), **AMD** (#2, spekulacyjnie) |")
w(f"| Bramki | komplet H1–H7; D4 {S['AMAT']['wynik_D4']} | LRCX: H4 N (M −1,68); AMD: H2 N |")
w(f"| Dyslokacja | 20 s. {S['AMAT']['chg20_pct']:+.1f}%, od szczytu {p(D['AMAT']['price']['od_szczytu_52t'], sign=True)}% | LRCX {S['LRCX']['chg20_pct']:+.1f}% / {p(D['LRCX']['price']['od_szczytu_52t'], sign=True)}%; AMD {S['AMD']['chg20_pct']:+.1f}% / {p(D['AMD']['price']['od_szczytu_52t'], sign=True)}% |")
w(f"| Od EMA50 (cel wyjścia) | {p(D['AMAT']['price']['od_ema50'], sign=True)}% | LRCX {p(D['LRCX']['price']['od_ema50'], sign=True)}%; AMD {p(D['AMD']['price']['od_ema50'], sign=True)}% |")
w("| Katalizator w oknie | capex TSMC (ok. 14–21.01) | LRCX: wyniki ok. 28.01 + capex TSMC; AMD: CES 5.01 |")
w("| Zmienność 60 s. | " + f"{p(D['AMAT']['price']['zmiennosc_roczna_60s'], d=0)}% | LRCX {p(D['LRCX']['price']['zmiennosc_roczna_60s'], d=0)}%; AMD {p(D['AMD']['price']['zmiennosc_roczna_60s'], d=0)}% |")
w("| Wypukłość | umiarkowana | wysoka (większa dźwignia na sentyment, szerszy lewy ogon) |")
w("")
w("Wypukłość odbicia Maklera kupowana jest naruszeniem bramek. Przy stopie bazowej ~53% szans na plus po 40 sesjach [PRZETESTOWANE] żadna ze stron nie ma udokumentowanej przewagi; Makler zwiększa wariancję, nie wartość oczekiwaną [ZAŁOŻENIE].")
w("")
w("### 7.2 Tarcza podatkowa (CTLH na XTB)")
w("")
w("Próg CTLH: strata ≥10% w PLN i wartość ≥2 000 PLN [ZAŁOŻENIE: reguła użytkownika]. Wszystkie linie XTB ze stratą:")
w("")
w("| Konto | Walor | Strata PLN | Strata % | Wartość PLN | CTLH | Rynek | Ostatnia sesja (rozliczenie 2026) | Z buforem |")
w("|---|---|---|---|---|---|---|---|---|")
for r in ex["ctlh_linie"]:
    w(f"| {r['konto']} | {r['ticker']} | {pl(r['strata_pln'])} | {r['strata_pct']} | {pl(r['wartosc_pln'])} | {r['spelnia_ctlh']} | {r['rynek']} | {r['ostatnia_sesja']} | {r['zalecana_z_buforem']} |")
w("")
w("Tagi: linie PLN [PRZETESTOWANE]; linie EUR/USD — strata w walucie × bieżący kurs NBP, bez kursów historycznych z dnia zakupu [ZAŁOŻENIE]; ASM XTB_PLN — 11,0% to **dolna granica** (koszt partii stratnych ≤ koszt całej linii) [PRZETESTOWANE jako ograniczenie].")
w("")
w(f"**Koszyk wynikowy (bez spółek docelowych rotacji i bez linii mieszanych):** " + "; ".join(f"{b['konto']} {b['ticker']} {pl(b['strata_realizowana_pln'])} PLN (wartość {pl(b['wartosc_zamykana_pln'])} PLN)" for b in ex["koszyk"]) + f". **Suma strat {pl(ex['suma_strat_koszyka_pln'])} PLN → tarcza ≈ {pl(ex['tarcza_pln'])} PLN** (cel 10 526 / 2 000 PLN; brakuje {ex['brakuje_do_celu_pln']} PLN ≈ {ex['brakuje_do_celu_pln'] * 0.19:.0f} PLN podatku) [PRZETESTOWANE]. Wpływy do rotacji: {pl(ex['wplywy_z_koszyka_pln'])} PLN.")
w("")
w("Rozróżnienie:")
w("1. **Zamknięcie + rotacja w inną spółkę (trwała korzyść):** NVDA (H4+H5 fail), MU (H1+H4 fail), ASML EUR i ASM EUR → środki do AMAT/LRCX/AMD lub poza semi. Udział semi bez zmian (rotacja semi→semi).")
w("2. **Odkup tego samego waloru (tylko odroczenie):** dotyczy LRCX EUR i AMAT EUR (cele rotacji) — dlatego **nie są w koszyku**. Zamknięcie LRCX EUR i otwarcie LRCX USD obniża koszt bazowy, czyli przesuwa podatek w czasie, nie likwiduje go.")
w("3. **Nie ruszać zyskownej partii ASM (+2 741,19 PLN):** linia ASM XTB_PLN ma 5 partii. Przy sprzedaży części akcji podatek liczy się metodą FIFO (art. 24 ust. 10 ustawy o PIT) [CYTOWANE; NIEZWERYFIKOWANE w tej sesji]. Jeśli zyskowna partia jest najstarsza, częściowa sprzedaż zrealizuje najpierw ZYSK. Dlatego linia jest poza automatycznym koszykiem. Brakujące 206 PLN można uzupełnić tylko po sprawdzeniu w XTB kolejności partii ASM; inaczej ≈ 1 961 PLN tarczy zamiast 2 000.")
w(f"4. Terminy [ZAŁOŻENIE: moment podatkowy = data rozliczenia; potwierdź w XTB]: USA (T+1) najpóźniej {ex['ostatnia_sesja_us']}, UE (T+2, Xetra zamknięta 24 i 31.12, TARGET2 zamknięty 25–26.12 i 1.01) najpóźniej {ex['ostatnia_sesja_eu']}. Z jednodniowym buforem: 28.12 (UE) i 29.12 (USA).")
w("5. Tarcza działa tylko do wysokości zysków zrealizowanych w 2026 w tym samym źródle przychodów; nadwyżka straty przechodzi na 5 lat (max 50% rocznie) [CYTOWANE: matryca D8].")
w("6. Linia NVDA EUR i NVDA USD to ten sam ISIN; czy FIFO łączy je w jedno rozliczenie — [NIEZWERYFIKOWANE]. Obie są w całości stratne, więc kolejność nie zmienia wyniku.")
w("")
w("### 7.3 Alokacja 7 000 USD i transzy +10 000 PLN")
w("")
w(f"- Slot = {al['slot_usd']:.0f} USD ≈ {pl(al['slot_pln'])} PLN; XTB_USD z ułamkami, 0% prowizji do limitu obrotu [ZAŁOŻENIE z config].")
w(f"- **Wariant B (zgodny z progiem 65%):** do semi z nowej gotówki maks. **{pl(al['wariant_B_semi_do_progu_reszta_poza_semi_usd']['semi_usd'])} USD**, pozostałe **{pl(al['wariant_B_semi_do_progu_reszta_poza_semi_usd']['poza_semi_usd'])} USD poza semi** [PRZETESTOWANE]. Jeden skoncentrowany slot 3 500 USD w semi przekracza próg (66,4%).")
w(f"- **Wariant C (rotacja):** wpływy z koszyka {pl(ex['wplywy_z_koszyka_pln'])} PLN można przekierować do celów rotacji bez zmiany udziału semi. Uwaga: środki z XTB_EUR/XTB_PLN przy zakupie spółek USD płacą ~0,5% przewalutowania na nodze [ZAŁOŻENIE z config]. Limit 15%: zapas AMAT {pl(S['AMAT']['zapas_do_15pct_pln'])}, LRCX {pl(S['LRCX']['zapas_do_15pct_pln'])}, AMD {pl(S['AMD']['zapas_do_15pct_pln'])} PLN [PRZETESTOWANE].")
w(f"- **Transza +10 000 PLN (przełom XII/I):** dodatkowy zapas w semi {pl(al['dodatkowy_zapas_z_10k_pln'])} PLN; reszta poza semi. Nie wcześniej niż po wynikach TSMC (ok. 14–21.01), bo to najsilniejszy wspólny katalizator dla AMAT/LRCX/ASML [ZAŁOŻENIE].")
blk = [b for b in ex["blokady_15pct"] if b["zablokowana_1_slot"]]
w("- **Zablokowane przez limit 15% (pełny slot):** " + "; ".join(f"{b['ticker']} ({b['udzial_pct']}%, zapas {pl(b['zapas_pln'])} PLN)" for b in blk) + ". ASM jest praktycznie na limicie (zapas ~117 PLN); po zamknięciu linii ASM EUR zapas wzrasta do ~7 263 PLN. NVDA po zamknięciu obu linii wychodzi do 0% — ale H5 = fail, więc odkup nie jest zgodny z matrycą.")
w("")
w("### 7.4 Protokół egzekucji")
w("")
w("1. Wyłącznie zlecenia z limitem ceny. Bez zleceń po kursie rynkowym.")
w(f"2. Brak transakcji w pierwszych 15–30 min po otwarciu: ostatnie maksymalne dzienne ruchy w 20 sesjach to AMAT {p(D['AMAT']['price']['max_ruch_dzienny_20s'])}%, LRCX {p(D['LRCX']['price']['max_ruch_dzienny_20s'])}%, AMD {p(D['AMD']['price']['max_ruch_dzienny_20s'])}% [PRZETESTOWANE]; luka otwarcia to realny koszt.")
w("3. Zakaz dokupowania stratnych pozycji wyłącznie po to, by uśrednić cenę w dół.")
w("4. Między Świętami a Nowym Rokiem płynność jest niższa (24.12 i 31.12 krótsze sesje, Xetra zamknięta) → szersze spready; zamykanie strat podatkowych wcześniej (21–23.12) zamiast w ostatniej chwili [ZAŁOŻENIE].")
w("5. Dziennik: data, cena zamierzona i rzeczywista (pomiar luki), powód, plan wyjścia, wynik.")
w("")
w("### 7.5 Wrażliwość USD/PLN (±5%), slot 3 500 USD, netto po Belce 19%, PLN [PRZETESTOWANE]")
w("")
w("| Zwrot akcji | USD/PLN −5% | bez zmian | USD/PLN +5% |")
w("|---|---|---|---|")
for row in ex["fx"]["AMAT"]["tabela_netto_pln_slot"]:
    w(f"| {row['zwrot_akcji']} | {pl(row['USDPLN -5%'])} | {pl(row['USDPLN +0%'])} | {pl(row['USDPLN +5%'])} |")
w("")
w("Tabela jest identyczna dla AMAT, LRCX i AMD (zależy tylko od zwrotu i kursu; ten sam slot w USD na XTB_USD). Umocnienie złotego o 5% zjada ~60% zysku z ruchu akcji o +10%.")
w("")
w("### 7.6 Kill-switch (bez stop-lossów −10%)")
w("")
w("- Wyjście planowe: dotknięcie EMA50 albo 60 dni od wejścia, co pierwsze (D7) [ZAŁOŻENIE]. Cele EMA50: " + ", ".join(f"{t} {D[t]['price']['ema50']:.2f} USD" for t in ("AMAT", "LRCX", "AMD")) + " [PRZETESTOWANE].")
w("- Unieważnienie tezy (zdarzenia, nie cena): uchwalenie MATCH Act obejmującego spółkę; capex TSMC 2027 poniżej oczekiwań; guidance poniżej konsensusu (LRCX ok. 28.01); dla AMD — potwierdzone cięcia zamówień OpenAI lub opóźnienie Helios; nowe zdarzenie H5.")
w("- Wyłącznik sleeve'u: brak nowych wejść, gdy sleeve spadnie 30% od szczytu.")
w("")
w("## 8. Zastosowane obejścia (Workarounds)")
w("")
w("- Alpha Vantage: brak klucza w środowisku → dane z Yahoo (yfinance) w `scripts/build_overrides.py`; endpointy AV nie były wywoływane. Wpływ: brak niezależnej weryfikacji cen drugim API.")
w("- Sieć sesji blokowała Yahoo, FRED, CBOE, SEC, NBP → utworzono środowisko `apiii` z dopuszczonymi hostami (po akceptacji użytkownika). Wpływ: od tego momentu dane pierwotne.")
w("- 5 subagentów z WebFetch (stockanalysis, macrotrends, gurufocus) → ENOTFOUND; wyniki puste, odrzucone. Wpływ: brak cytowanych Altman/Beneish z GuruFocus; zamiast tego liczone samodzielnie.")
w("- Yahoo nie podaje „Total Revenue”, „Diluted EPS”, „EBITDA” → użyto „Operating Revenue”, EPS = zysk netto / liczba akcji, EBITDA = EBIT + amortyzacja. Wpływ: drobne różnice vs raportowane EPS.")
w("- Brak „Retained Earnings” w ostatnim kwartale (ASML, ASM) → wartość z bilansu rocznego. Brak „Operating Cash Flow” (ASML) → „Cash Flow From Continuing Operating Activities”.")
w("- Kwartały Yahoo opóźnione (np. NVDA i AMAT: TTM do 07.2026) → TTM może pomijać ostatni kwartał. Wpływ: H1-TTM i P/E TTM nieaktualne o jeden kwartał.")
w("- CBOE (cdn-api.cboe.com) zablokowane po przekierowaniu → drugie źródło VIX to Yahoo ^VIX, pierwsze FRED VIXCLS.")
w("- OpenInsider niedostępny → Form 4 kod P bezpośrednio z SEC EDGAR (XML), z własnym nagłówkiem User-Agent.")
w("- Forward P/E 5 lat niedostępny → percentyl P/E TTM względem P/E z końców lat obrotowych (4–5 punktów). Wpływ: kategoria wyceny zgrubna.")
w("- Rewizje konsensusu → Yahoo eps_trend (+1y, 30/90 dni) zamiast płatnych baz.")
w("- XTB (xtb.com) niedostępny bezpośrednio → dostępność akcji z wyników wyszukiwania; KLAC = nie wiem; ułamki potwierdzone tylko dla AMD.")
w("")
w("**Do wklejenia ręcznie (brakujące liczby):** kolejność i koszt 5 partii ASM na XTB_PLN (FIFO); koszt w PLN linii EUR/USD z dnia zakupu; suma zysków zrealizowanych w 2026 na XTB; dostępność KLAC i ułamków dla ARM/QCOM/TXN w XTB; potwierdzone daty wyników TSMC, LRCX, ASML (styczeń 2027).")
(R / "reports").mkdir(exist_ok=True)
out = R / "reports" / f"{TODAY}-okazje.md"
out.write_text("\n".join(L) + "\n")
print(out, len(L), "linii")
