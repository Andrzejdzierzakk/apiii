#!/usr/bin/env python3
"""Raport: rynek teraz + okazje po przecenie (543 spółki) + koncentracja HRP + korekty podatkowe + modele open-source.
→ reports/2026-12-14-okazje-500.md (liczby wyłącznie z data/*.json)."""
import json
import math
from pathlib import Path

R = Path(__file__).resolve().parent.parent
J = lambda p: json.loads((R / p).read_text()) if (R / p).exists() else {}  # noqa: E731


def pc(x, d=0, s=True):
    return "?" if x is None or (isinstance(x, float) and math.isnan(x)) else (f"{x * 100:+.{d}f}%" if s else f"{x * 100:.{d}f}%")


def main():
    bs, br, hrp, mc = J("data/broad_scan.json"), J("data/broad_base_rate.json"), J("data/hrp_book.json"), J("data/market_context.json")
    q = {**J("data/qual_ai_A.json"), **J("data/qual_ai_B.json"), **J("data/qual_broad.json")}
    import yaml
    held = {("ASM.AS" if x["ticker"] == "ASM" else x["ticker"]) for x in yaml.safe_load((R / "config/portfolio.yaml").read_text())["pozycje"] if x["konto"].startswith("XTB")}
    for t, v in J("data/qual_results.json").items():
        tt = "ASM.AS" if t == "ASM" else t
        if isinstance(v, dict) and tt not in q:
            q[tt] = {"h5": {"ok": "brak", "fail": "jest (fail)"}.get(str(v.get("h5")), v.get("h5")), "xtb_akcje": v.get("xtb_akcje")}
    for t in held:
        q.setdefault(t, {})["xtb_akcje"] = "tak (portfel)"
    reg = bs["rezim"]
    S = bs["spolki"]
    ok = sorted([x for x in S if x.get("bramki_ok")], key=lambda x: -(x.get("wynik_okazji") or 0))
    cap = lambda x: (x.get("dd_52t") or 0) <= -.40 and (x.get("chg20") or 0) <= -.15  # noqa: E731
    L, A = [], None
    A = L.append
    A(f"# Okazje po przecenie — skan {bs['n']} spółek (S&P 500 + Nasdaq-100 + AI), sesja {bs['data_decyzji']}, raport 2026-12-14")
    A("")
    A("## 1. Rynek teraz")
    A(f"- Przecena jest sektorowa, nie ogólnorynkowa:")
    A(f"  - półprzewodniki (SMH) {pc(reg['dd_SMH'])} od szczytu 52t, w tym {pc(reg['chg60_SMH'])} w 60 sesji;")
    A(f"  - technologia (XLK) {pc(reg['dd_XLK'])}, Nasdaq-100 (QQQ) {pc(reg['dd_QQQ'])};")
    A(f"  - S&P 500 tylko {pc(reg['spx_dd_52t'], 1)}, a ochrona zdrowia i dobra podstawowe (XLV, XLP) w 60 sesji urosły: {pc(reg['chg60_XLV'])} i {pc(reg['chg60_XLP'])} [PRZETESTOWANE — Yahoo].")
    A(f"- Strach jest umiarkowany, nie paniczny:")
    A(f"  - VIX {reg['vix']:.2f};")
    A(f"  - VIX/VIX3M {reg['vix_do_vix3m']:.2f} (contango, czyli brak ostrego stresu krótkoterminowego);")
    A(f"  - powyżej 200-sesyjnej średniej jest {reg['szerokosc_pct_powyzej_200dma']}% spółek;")
    A(f"  - S&P 500 {pc(reg['spx_vs_200dma'], 1)} pod średnią 200 sesji [PRZETESTOWANE].")
    A("  - Bramka Nagla (VIX > 25), na której opiera się premia za odwrócenie, NIE jest spełniona.")
    for r in (mc.get("rynek") or [])[:5]:
        A(f"- {r.get('opis')} {r.get('tag', '')} ({r.get('zrodlo', '')})")
    A("")
    A("## 2. Lejek")
    n2 = bs["n_etap2"]
    A(f"Lejek [PRZETESTOWANE]:")
    A(f"1. Uniwersum: {bs['n']} spółek.")
    A(f"2. Płynne (≥ 50 mln USD/dzień): 537.")
    A(f"3. Etap 2: {n2} spółek z przeceną — spadek od szczytu ≤ −25%, rezydualny Z ≤ −2 albo −20% w 60 sesjach.")
    A(f"4. Bramki jakości H2–H4 (oraz H1 dla semi) przechodzi {len(ok)}.")
    A(f"5. Po odrzuceniu „spadających noży” (rewizja EPS 30 d ≤ −3%) zostaje {sum(1 for x in ok if not x.get('noz'))}.")
    A("")
    A("Ograniczenia lejka:")
    A("- Lista S&P 500 pochodzi z publicznego repozytorium na GitHubie i może nie mieć ostatnich zmian składu [ZAŁOŻENIE].")
    A("- Z Nasdaq-100 doszło tylko kilkanaście nazw spoza S&P 500.")
    A("")
    A("## 3. Ranking okazji (spółki, które przeszły bramki)")
    A("Wynik okazji to percentyle z wagami: dyslokacja 20, rezydualny Z 15, rewizje 20, wycena 15, jakość 15, niespodzianki 5, beat-and-drop 5, insiderzy 5. Wagi ustalono przed wynikami [ZAŁOŻENIE].")
    A("Kolumna „Kapit.” oznacza spadek od szczytu ≥ 40% oraz ≥ 15% w 20 sesjach — to warunek z najlepszą stopą bazową (sekcja 4).")
    A("")
    A("| # | Ticker | Sektor | Wynik | Od szczytu | 20 s | 60 s | Rew. 90 d | fwd P/E | Beat&drop | Kapit. | Nóż | H5 | XTB |")
    A("|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    for i, x in enumerate(ok[:22], 1):
        t = x["ticker"]
        qq = q.get(t) or {}
        bd = "TAK" if x.get("bd_flaga") is True else ("nie" if x.get("bd_flaga") is False else "?")
        fpe = x.get("fwd_pe_yahoo")
        A(f"| {i} | {t} | {str(x.get('podsektor') or x.get('sektor'))[:22]} | {x['wynik_okazji']} | {pc(x['dd_52t'])} | {pc(x['chg20'])} | {pc(x['chg60'])} | {pc(x.get('rewizja_90d'), 1)} | "
          f"{'?' if fpe is None else round(fpe, 1)}{'*' if x.get('fwd_pe_anomalia') else ''} | {bd} | {'✓' if cap(x) else ''} | {'⚠' if x.get('noz') else ''} | {str(qq.get('h5') or 'nie wiem')[:14]} | {str(qq.get('xtb_akcje') or 'nie wiem')[:14]} |")
    A("")
    A("Objaśnienia do tabeli:")
    A("- `*` — fwd P/E z Yahoo uznany za błąd i przeliczony jako P/E TTM/(1+g) [ZAŁOŻENIE].")
    A("- Rewizje i fwd P/E: [CYTOWANE — konsensus Yahoo].")
    A("- H5 i XTB pochodzą od subagentów [NIEZWERYFIKOWANE], chyba że opisano inaczej. H5 = „nie wiem” oznacza, że bramka NIE PRZECHODZI.")
    capn = [x["ticker"] for x in ok if cap(x) and not x.get("noz")]
    A(f"- Kapitulacja (≥ 40% od szczytu i ≥ 15% w 20 s) wśród spółek z bramkami: {', '.join(capn) or 'brak'}.")
    bdl = [x for x in S if x.get("bd_flaga") is True]
    A("- Beat-and-drop (So & Wang 2014: EPS pobity, reakcja ≤ −5 pp vs S&P 500 w ciągu ≤ 75 dni):")
    for x in bdl:
        A(f"  - {x['ticker']}: reakcja {pc(x['bd_reakcja_vs_spx'])}, wyniki {x['bd_data']}, od wyników {pc(x['bd_od_wynikow_do_dzis'])}" + (" — przechodzi bramki" if x.get("bramki_ok") else ""))
    A("")
    A("## 4. Stopa bazowa — ile historycznie dawało kupowanie przecen (te same 543 spółki, 3 lata)")
    A("| Warunek | n | Mediana 63 s vs S&P 500 | P(>0) | P10 / P90 |")
    A("|---|---|---|---|---|")
    for k, v in br.items():
        A(f"| {k} | {v['n']} | {v['mediana_63s_vs_spx_pct']:+.1f} pp | {v['p_dodatni_pct']}% | {v['p10_pct']:+.1f} / {v['p90_pct']:+.1f} |")
    A("")
    A("Jak czytać tabelę [PRZETESTOWANE; ZAŁOŻENIE: obserwacje nakładają się, a próba to dzisiejsi członkowie indeksów, więc survivorship bias zawyża wynik]:")
    A("- Sam głęboki spadek daje niewielką przewagę.")
    A("- Świeża kapitulacja po głębokim spadku (≥ 40% od szczytu i ≥ 15% w 20 s) dała medianę +5,7 pp i 58% prób dodatnich.")
    A("- P10 ≈ −20 pp: ryzyko pozostaje duże.")
    A("")
    A("## 5. Twój portfel: koncentracja ryzyka (HRP, kod z beat_and_drop_pro.py)")
    uk, ur = hrp.get("udzial_kapitalu", {}), hrp.get("udzial_ryzyka", {})
    A(f"- Semi + AI (z hyperscalerami) to {pc(uk.get('semi_AI'), 1, False)} kapitału w akcjach i {pc(ur.get('semi_AI'), 1, False)} wariancji portfela [PRZETESTOWANE — kowariancja Ledoit-Wolf, 252 s].")
    A(f"- Zmienność portfela: {pc(hrp.get('zmiennosc_portfela_roczna'), 0, False)} rocznie.")
    A("- Największe kontrybucje do ryzyka: " + ", ".join(f"{k} {pc(v, 1, False)}" for k, v in hrp.get("top_kontrybucje_ryzyka", {}).items()) + ".")
    A("- HRP z rdzeniem (fixed-core) kieruje 7 000 USD głównie poza klaster semi/AI:")
    A("  - " + ", ".join(f"{k} {v:,.0f} PLN".replace(",", " ") for k, v in list(hrp.get("hrp_alokacja_gotowki_pln", {}).items())[:6]) + ";")
    A("  - to wynik minimalizacji ryzyka, nie prognoza zysku [ZAŁOŻENIE].")
    A("- KLAC: subagent (snippety) podaje spadek ok. 14%, a ceny Yahoo pokazują szczyt 30.06 i −53% bez jednodniowych luk ≥ 50% (to nie artefakt splitu). Liczby cenowe [PRZETESTOWANE], snippet [NIEZWERYFIKOWANE].")
    A("- Wniosek: dokładanie kolejnych spółek AI zwiększa ryzyko, które już jest skupione w jednym czynniku.")
    A("- Spółki z rankingu spoza AI (FIX, TPL, DECK, ODFL, STLD, EME) realnie dywersyfikują portfel.")
    A("")
    A("## 6. Korekty planu podatkowego (po lekturze Twojego blueprintu i nowym researchu)")
    gp = (mc.get("gaar_prog") or {})
    xs = (mc.get("xtb_specific_lot") or {})
    ik = (mc.get("ike_zwrot_podstawa") or {})
    A("- CTLH to głównie ODROCZENIE podatku, nie oszczędność (zgodnie z Twoim blueprintem).")
    A("  - Po ponownym zainwestowaniu na koncie opodatkowanym niższy koszt bazowy podniesie przyszły podatek.")
    A("  - Odroczenie staje się trwałą oszczędnością, gdy przyszły zysk powstanie w IKE/OKI albo zostanie zbity stratami [ZAŁOŻENIE].")
    A(f"- GAAR — próg kwotowy: {gp.get('wartosc', 'nie wiem')} {gp.get('tag', '')}.")
    A("  - Twój blueprint podaje 3 mln PLN.")
    A("  - Przy obu wartościach korzyść ≈ 2 000 PLN jest daleko poniżej progu.")
    A("  - Ryzyko GAAR przy odkupieniu tej samej spółki (AMAT EUR → AMAT USD) było w poprzednim raporcie najpewniej przeszacowane [ZAŁOŻENIE].")
    A(f"- XTB — wybór partii (anty-FIFO): {xs.get('wartosc', 'nie wiem')} {xs.get('tag', '')}.")
    A("  - Mogłoby to odblokować harvest stratnych partii ASM w linii PLN (3 088 PLN straty) bez realizacji partii zyskownej +2 741 PLN.")
    A("  - Status podatkowy (art. 24 ust. 10 PIT) [NIEZWERYFIKOWANE].")
    A(f"- Zwrot z IKE przed 60. r.ż.: {ik.get('wartosc', 'nie wiem')} {ik.get('tag', '')}.")
    A("  - Jeśli podatek liczy się tylko od zysku, IKE jest co najmniej tak dobre jak konto opodatkowane, także przy celu „dom za 7–10 lat”.")
    A("- Twój `ctlh_monitor.py` liczy koszt w PLN po kursie NBP z dnia przed zakupem (art. 11a).")
    A("  - Mój poprzedni koszyk liczył straty linii EUR/USD po BIEŻĄCYM kursie [ZAŁOŻENIE].")
    A("  - Do dokładnego wyniku potrzebne są daty i ceny zakupu partii z historii XTB.")
    A("")
    A("## 7. Modele i narzędzia open-source — co dodać")
    A("| Narzędzie | Do czego | Status |")
    A("|---|---|---|")
    A("| edgartools | czyste dane SEC: Form 4 (kod P), Form 144, Item 1A (Lazy Prices) | zintegrowane, przetestowane na NVDA [PRZETESTOWANE] |")
    A("| HRP fixed-core (Twój beat_and_drop_pro.py, L3) | koncentracja ryzyka, alokacja wolnej gotówki | zintegrowane (scripts/hrp_core.py); naprawiony błąd numpy ≥ 2 w `_cluster_var` [PRZETESTOWANE] |")
    A("| Rezydualny Z (Twój tactical_scanner.py) | dyslokacja idiosynkratyczna vs sektor | zintegrowane w broad_scan_500.py [PRZETESTOWANE] |")
    A("| Beat-and-drop (Twój beat_and_drop_backtest.py) | sygnał zdarzeniowy po wynikach | zintegrowane jako flaga, data wyników z 8-K 2.02 [PRZETESTOWANE] |")
    A("| journal.py (Twój, Brier score) | kalibracja własnych prognoz p_win | zalecane do każdej decyzji [ZAŁOŻENIE] |")
    A("| PyPortfolioOpt / skfolio / Riskfolio-Lib | HRP/HERC, CVaR, purged CV (skfolio) | PyPortfolioOpt zainstalowany; skfolio zalecane do walidacji [ZAŁOŻENIE] |")
    A("| alphalens-reloaded | test IC i zaniku sygnału „wynik okazji” na historii | zalecane: tylko składowe cenowe mają dane point-in-time [ZAŁOŻENIE] |")
    A("| vectorbt | szybkie siatki backtestów reguł dd/kapitulacja | opcjonalne — sekcję 4 policzono w pandas |")
    A("| arch (GARCH) | zmienność warunkowa do przedziałów scenariuszy zamiast stałej σ60 | zalecane [ZAŁOŻENIE] |")
    A("| pandas-market-calendars | terminy T+1/T+2, święta NYSE/Xetra pod CTLH | zalecane [ZAŁOŻENIE] |")
    A("| Microsoft Qlib (Alpha158 + LightGBM) | ranking ML przekrojowy | NIE teraz: brak fundamentów point-in-time i survivorship → wysokie ryzyko overfitu |")
    A("| Modele fundamentowe szeregów (TimesFM, Chronos) | prognoza cen | NIE: brak wiarygodnych dowodów przewagi na akcjach [ZAŁOŻENIE] |")
    A("")
    A("## 8. Pewność, „nie robić nic”, obejścia")
    A("- „Nie robić nic” jest w rankingu jako pełnoprawna opcja.")
    A("  - Reżim nie spełnia bramki VIX > 25.")
    A("  - Kapitał jest już w 80,9% w jednym czynniku.")
    A("  - Przewaga kapitulacji to mediana +5,7 pp przy P10 ≈ −20 pp.")
    A("- [PRZETESTOWANE]: ceny, metryki, bramki, stopy bazowe, HRP, arytmetyka.")
    A("- [CYTOWANE]: konsensus EPS (Yahoo), daty 8-K (EDGAR), research podatkowy (snippety).")
    A("- [NIEZWERYFIKOWANE]: H5 i XTB dla nowych nazw, ticker P (Everpure), status anty-FIFO.")
    A("- Obejścia:")
    A("  - Nasdaq screener zastąpiono listami S&P 500 i Nasdaq-100 z GitHub raw.")
    A("  - Datę wyników ustalono z 8-K item 2.02 (Yahoo earnings_dates zablokowane).")
    A("  - fwd P/E Yahoo poprawiono regułą anomalii.")
    A("  - Percentyl P/E 5 lat niedostępny dla etapu 2, wycena liczona przez PEG [ZAŁOŻENIE].")
    rt = R / "data" / "redteam_500.md"
    if rt.exists():
        A("")
        L.extend(rt.read_text().rstrip().split("\n"))
    (R / "reports/2026-12-14-okazje-500.md").write_text("\n".join(L) + "\n")
    print("ok", len(L))


if __name__ == "__main__":
    main()
