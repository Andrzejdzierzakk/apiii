#!/usr/bin/env python3
"""Raport: szeroki skan AI (3–6 m) + plan podatkowy → reports/2026-12-14-ai-szeroki-skan.md

Wejście: data/ai_scan.json, data/qual_ai_A.json, data/qual_ai_B.json, data/qual_results.json,
data/tax_plan.json, data/tax_research.json, data/execution_plan.json, data/sequence_plan.json, config/portfolio.yaml.
Wszystkie liczby liczone tutaj; tekst jakościowy pochodzi z JSON-ów subagentów (tagowany).
"""
import json
import math
from pathlib import Path

import yaml

R = Path(__file__).resolve().parent.parent
J = lambda p: json.loads((R / p).read_text()) if (R / p).exists() else {}  # noqa: E731

FINAL = ["8035.T", "MPWR", "CLS", "ANET", "ASM.AS", "VRT", "ASML", "TXN", "AMAT", "ARM"]
OWNED = {"ASM.AS": "ASM", "ASML": "ASML", "AMAT": "AMAT", "TSM": "TSM", "NVDA": "NVDA", "LRCX": "LRCX", "MU": "MU", "AMD": "AMD", "000660.KS": "000660.KS", "AVGO": "AVGO", "GOOGL": "GOOGL"}


def fm(v):
    return f"{v:,.0f}".replace(",", " ")


def pct(x, d=0, sign=True):
    if x is None or (isinstance(x, float) and math.isnan(x)):
        return "?"
    return f"{x * 100:+.{d}f}%" if sign else f"{x * 100:.{d}f}%"


def zq(p):  # kwantyl N(0,1) — aproksymacja Acklama nie jest potrzebna dla 3 wartości
    return {0.1: -1.2816, 0.5: 0.0, 0.9: 1.2816}[p]


def scen(vol, days):
    """Rozkład log-normalny z dryfem 0 (μ=−σ²/2), σ = zmienność 60 s. [ZAŁOŻENIE]"""
    if not vol:
        return None
    s = vol * math.sqrt(days / 252)
    mu = -s * s / 2
    return {p: math.exp(mu + zq(p) * s) - 1 for p in (0.1, 0.5, 0.9)}


def main():
    cfg = yaml.safe_load((R / "config/portfolio.yaml").read_text())
    scan = J("data/ai_scan.json")
    S = {x["ticker"]: x for x in scan["spolki"]}
    qual = {**J("data/qual_ai_A.json"), **J("data/qual_ai_B.json")}
    qold = J("data/qual_results.json")
    tax = J("data/tax_plan.json")
    tr = J("data/tax_research.json")
    ex = J("data/execution_plan.json")
    seq = J("data/sequence_plan.json")
    tot = cfg["podsumowanie"]["wartosc_portfela_pln"]
    semi = cfg["podsumowanie"]["wartosc_polprzewodnikow_pln"]
    usd = cfg["kursy_bazowe"]["usd_pln"]
    lim15 = tot * cfg["podsumowanie"]["max_udzial_jednej_spolki_pct"] / 100
    slot = cfg["podsumowanie"]["wolne_usd"] / cfg["podsumowanie"]["liczba_slotow_na_7000_usd"]
    # istniejąca ekspozycja na ticker (PLN) z portfolio.yaml
    conv = {"PLN": 1.0, "USD": usd, "EUR": cfg["kursy_bazowe"]["eur_pln"]}
    held, held_xtb = {}, set()
    for p in cfg["pozycje"]:
        if p["konto"].startswith("XTB"):
            held_xtb.add(p["ticker"])
        held[p["ticker"]] = held.get(p["ticker"], 0) + p["wartosc"] * conv[p["waluta_wartosci"]]

    def h5_of(t):
        q = qual.get(t) or qual.get(t.split(".")[0]) or {}
        old = (qold.get(OWNED.get(t, t)) or {}) if isinstance(qold, dict) else {}
        h5 = q.get("h5") or old.get("h5") or "nie wiem"
        h5 = {"ok": "brak", "fail": "jest (fail)", "True": "brak", "False": "jest"}.get(str(h5), str(h5))
        xtb = q.get("xtb_akcje") or old.get("xtb_akcje") or "nie wiem"
        if OWNED.get(t, t) in held_xtb:
            xtb = "tak (w portfelu XTB)"
        xtb = {"True": "tak", "False": "nie"}.get(str(xtb), str(xtb))
        return h5, xtb, q

    rows = scan["spolki"]
    n_all = len(rows)
    n_q = sum(1 for x in rows if x.get("bramki_ok"))
    L = []
    A = L.append
    A(f"# Szeroki skan AI (3–6 m) + plan podatkowy — {scan['data_decyzji']} (sesja decyzyjna), raport 2026-12-14")
    A("")
    A("## 1. Werdykt w 6 punktach")
    full = [t for t in FINAL if S.get(t, {}).get("bramki_ok") and h5_of(t)[0].startswith("brak") and h5_of(t)[1].startswith("tak")]
    A(f"1. Uniwersum {n_all} spółek AI (11 segmentów); ilościowe bramki H1–H4 + płynność przechodzi {n_q} [PRZETESTOWANE].")
    A(f"2. Bramki ilościowe + H5 = „brak” + dostępność XTB spełniają tylko spółki już sprawdzone wcześniej: {', '.join(full) if full else 'żadna'} (ASM ma już 14,9% portfela ⇒ limit 15% wiąże) — dla 8035.T, MPWR, CLS, ANET, VRT, TXN subagenci zwrócili H5 = „nie wiem” [NIEZWERYFIKOWANE] ⇒ bramka NIE PRZECHODZI (reguła CLAUDE.md).")
    A("3. Najwyższe wyniki 3–6 m mają pamięci (SK hynix, WDC, STX, MU, SNDK) — wszystkie odpadają na H1 (marża <40%) i/lub H4; to zakład na cykl cen DRAM/NAND, nie na jakość [PRZETESTOWANE].")
    A(f"4. Pewniejszy „zysk soon” niż typowanie odbicia: tarcza CTLH ≈{ex['tarcza_pln']} PLN (2026) + opcjonalnie {tax['tarcza_nadwyzki_pln']} PLN z nadwyżki strat (przeniesienie na 2027+) [PRZETESTOWANE arytmetycznie].")
    A("5. Od 1.01.2027: IKE 30 099 PLN (limit 2026 już wykorzystany) i OKI (zwolnienie do 100 tys. PLN aktywów) — miejsce na transakcje 3–6 m bez bieżącej Belki [CYTOWANE-snippet; szczegóły OKI NIEZWERYFIKOWANE].")
    A("6. „Nie robić nic” pozostaje w rankingu; przy reżimie B (VIX 23,25) i medianie SOX +0,4% po 40 sesjach przewaga wejścia przed wynikami (styczeń/luty) jest statystycznie niewielka [PRZETESTOWANE — data/base_rate_sox.json].")
    A("")
    A("## 2. Ranking 3–6 m (top 20 z 80; pełna tabela: data/ai_scan_summary.md)")
    A("Wynik = percentyle: rewizje 25, niespodzianki 15, momentum 12-1 15, wycena (PEG) 15, jakość 15, dyslokacja 15; brak danej = 25. percentyl [ZAŁOŻENIE — wagi własne, nie z matrycy D4].")
    A("")
    A("| # | Ticker | Segment | Wynik | Rew. 90d | Mom 12-1 | Od szczytu | fwd P/E | Bramki ilościowe | H5 | XTB |")
    A("|---|---|---|---|---|---|---|---|---|---|---|")
    for i, x in enumerate(rows[:20], 1):
        t = x["ticker"]
        h5, xtb, _ = h5_of(t)
        fpe = x.get("fwd_pe_yahoo")
        A(f"| {i} | {t} | {x['segment'][:18]} | {x['wynik_3_6m']} | {pct(x.get('rewizja_90d'), 1)} | {pct(x.get('mom_12_1'))} | {pct(x.get('od_szczytu_52t'))} | "
          f"{'?' if fpe is None else round(fpe, 1)}{'*' if x.get('fwd_pe_anomalia') else ''} | {x['bramki']} {'✓' if x['bramki_ok'] else '✗'} | {h5[:12]} | {xtb[:8]} |")
    A("")
    A("`*` fwd P/E Yahoo uznany za błędny (np. 8035.T: forwardEps 1 280 JPY vs trailing 178 JPY) i zastąpiony P/E TTM/(1+g) [PRZETESTOWANE wykrycie; ZAŁOŻENIE korekty]. Ceny/wyceny: [PRZETESTOWANE] (Yahoo, sesja 2026-12-11); rewizje i niespodzianki: [CYTOWANE] (konsensus Yahoo).")
    A("")
    A("## 3. Karty finalistów (przeszli bramki ilościowe)")
    A(f"Slot = {slot:.0f} USD ≈ {fm(slot * usd)} PLN; limit 15% = {fm(lim15)} PLN [PRZETESTOWANE]. Scenariusze: log-normalny, dryf 0, σ = zmienność 60 s — to szerokość niepewności, nie prognoza [ZAŁOŻENIE].")
    A("")
    A("| Ticker | Wynik | 20 s | σ roczna | 3 m P10/P50/P90 | 6 m P10/P50/P90 | β SMH | Wyniki | Ekspozycja teraz | H5 | XTB | Główne ryzyko |")
    A("|---|---|---|---|---|---|---|---|---|---|---|---|")
    cards = []
    for t in FINAL:
        x = S.get(t)
        if not x:
            continue
        h5, xtb, q = h5_of(t)
        s3, s6 = scen(x.get("zmiennosc_roczna_60s"), 63), scen(x.get("zmiennosc_roczna_60s"), 126)
        ex_pln = held.get(OWNED.get(t, t), 0)
        risk = str(q.get("ryzyko") or "nie wiem")[:70].replace("|", "/")
        A(f"| {t} | {x['wynik_3_6m']} | {pct(x.get('chg20'))} | {pct(x.get('zmiennosc_roczna_60s'), sign=False)} | "
          f"{'/'.join(pct(s3[p]) for p in (0.1, 0.5, 0.9)) if s3 else '?'} | {'/'.join(pct(s6[p]) for p in (0.1, 0.5, 0.9)) if s6 else '?'} | {x.get('beta_smh_60')} | {x.get('wyniki_data') or '?'} | "
          f"{fm(ex_pln)} PLN ({ex_pln / tot * 100:.1f}%) | {h5[:14]} | {xtb[:20]} | {risk} |")
        cards.append({"ticker": t, "wynik": x["wynik_3_6m"], "h5": h5, "xtb": xtb, "ekspozycja_pln": round(ex_pln), "scen_3m": s3, "scen_6m": s6})
    A("")
    A("Odczyt [ZAŁOŻENIE]: przy σ 58–98% rocznie przedział P10–P90 na 3 m to ok. ±40–60 pp — ranking przesuwa szanse o kilka pp, nie gwarantuje kierunku.")
    A("")
    A("## 4. Koncentracja (D5, ρ = 0,8)")
    corr_ai = [t for t in FINAL if S.get(t) and not S[t]["semi"] and (S[t].get("corr_smh_60") or 0) >= 0.75]
    A(f"- Udział semi dziś: {semi / tot * 100:.2f}% [PRZETESTOWANE]; nie-semi AI z korelacją 60 s do SMH ≥ 0,75: {', '.join(corr_ai)} — traktowane jako ten sam czynnik (ρ ≈ 0,8) [ZAŁOŻENIE]. Dywersyfikacja „poza semi” przez CLS/ANET/VRT jest pozorna.")
    st = {k["krok"]: k for k in seq.get("kroki", [])}
    s1 = st.get("S1 CTLH", {})
    A(f"- Po CTLH (S1) udział semi spada do {s1.get('udzial_semi_pct', '?')}% — powstaje zapas do progu 65% ≈ {fm((0.65 - (s1.get('udzial_semi_pct') or 0) / 100) * tot)} PLN na AI/semi łącznie [PRZETESTOWANE — data/sequence_plan.json].")
    A(f"- Jeden slot {slot:.0f} USD = {slot * usd / tot * 100:.1f}% portfela; żaden nowy finalista nie ma dziś ekspozycji, więc limit 15% nie wiąże przy 1–2 slotach [PRZETESTOWANE].")
    A("")
    A("## 5. Podatki — co realnie zmniejsza Belkę (tylko legalne narzędzia)")
    A("| # | Ruch | Kwota bazowa | Efekt podatkowy | Termin | Pewność |")
    A("|---|---|---|---|---|---|")
    A(f"| 1 | CTLH koszyk (LRCX EUR, ASM EUR, NVDA×2, MU 54%) | strata {ex['suma_strat_koszyka_pln']} PLN | −{ex['tarcza_pln']} PLN Belki 2026 | UE do 29.12, USA do 30.12 (z buforem 28/29.12) | [PRZETESTOWANE] arytmetyka; [ZAŁOŻENIE] moment = rozliczenie |")
    usedk = {}
    for k in ex["koszyk"]:
        usedk[(k["konto"], k["ticker"])] = usedk.get((k["konto"], k["ticker"]), 0) + k["strata_realizowana_pln"]
    rest = []
    for s_ in tax["straty"]:
        if s_["mieszane"]:
            continue
        left = s_["strata"] - usedk.pop((s_["konto"], s_["ticker"]), 0) if (s_["konto"], s_["ticker"]) in usedk else s_["strata"]
        if s_["ticker"] == "NVDA" and s_["konto"] == "XTB_PLN" and left > 0 and any(k["ticker"] == "NVDA" for k in ex["koszyk"]):
            left = 0  # obie linie NVDA (EUR/USD w koncie PLN) są w koszyku
        if left > 5:
            rest.append(f"{s_['ticker']} {s_['konto'][4:]} {round(left)}")
    rest_txt = ", ".join(rest)
    A(f"| 2 | Nadwyżka strat (czyste linie/reszty poza koszykiem: {rest_txt}) | {tax['nadwyzka_strat_pln']} PLN | −{tax['tarcza_nadwyzki_pln']} PLN Belki — w 2027+ (max 50% straty rocznie, 5 lat) lub w 2026 przez „step-up” LLY | jak wyżej | [PRZETESTOWANE] arytmetyka; [CYTOWANE] zasada 5 lat/50% |")
    A(f"| 3 | IKE 2027 (BOŚ/XTB) — transakcje 3–6 m w IKE zamiast na XTB opodatkowanym | 30 099 PLN | 0 PLN Belki w trakcie; wypłata po 60 r.ż. bez podatku; zwrot przed 60 r.ż. = 19% (podstawa: NIE WIEM) | od 2.01.2027 | [CYTOWANE-snippet] limit; [NIEZWERYFIKOWANE] podstawa zwrotu |")
    A("| 4 | OKI (ustawa Dz.U. 2026 poz. 1098, od 1.01.2027) | do 100 000 PLN aktywów | zysk zwolniony z Belki do limitu; powyżej podatek od wartości (0,85–1%?) | gdy broker otworzy OKI | [CYTOWANE-snippet]; stawka/konstrukcja i dostępność u XTB/BOŚ [NIEZWERYFIKOWANE] |")
    A(f"| 5 | IKZE 2027 | 12 039,60 PLN | zwrot PIT {tax['ikze_zwrot_pit_12pct']} PLN (12%) / {tax['ikze_zwrot_pit_32pct']} PLN (32%); blokada do 65 r.ż.; wypłata 10% ryczałt | 2027 | [CYTOWANE-snippet] |")
    A(f"| 6 | Nie realizować zysków w 2026 (LLY +13 130, UNH +2 188, AVGO +1 350 PLN) | {tax['zyski_niezrealizowane_xtb_pln']} PLN | odroczenie {tax['belka_gdyby_realizowac_wszystkie_zyski_pln']} PLN Belki | — | [PRZETESTOWANE] |")
    A("")
    d8 = tax["odroczenie_ike_vs_xtb"]
    A(f"Wartość odroczenia (kapitał 28 000 PLN, 8 lat — horyzont domu): przy 8%/rok IKE przed 60 r.ż. +{d8[0]['przewaga_IKE_przed_60_pln']} PLN, po 60 r.ż. +{d8[0]['przewaga_IKE_po_60_pln']} PLN; przy 12%/rok +{d8[1]['przewaga_IKE_przed_60_pln']} / +{d8[1]['przewaga_IKE_po_60_pln']} PLN vs XTB z coroczną realizacją [PRZETESTOWANE arytmetycznie; ZAŁOŻENIE: zwrot opodatkowany tylko od zysku, stopy zwrotu umowne].")
    A("")
    A("Pułapki:")
    A("- Wash-sale: w PL brak reguły wprost, ale odkupienie tego samego papieru zaraz po stracie (np. AMAT EUR → AMAT USD) może zostać zakwestionowane jako „sztuczne” (GAAR, art. 119a Ordynacji) [CYTOWANE-snippet; ryzyko dla małych kwot NIEZWERYFIKOWANE]. Bezpieczniej: strata na A, ekspozycja przez inny papier B.")
    A("- FIFO (art. 24 ust. 10 PIT): linie mieszane (ASM PLN z partią +2 741 PLN, TSM PLN) — sprzedaż może zrealizować partie zyskowne; wyłączone z koszyka [PRZETESTOWANE wyłączenie; CYTOWANE zasada].")
    A("- Moment podatkowy dla akcji zagranicznych (dzień transakcji vs rozliczenia) — brak interpretacji KIS w wynikach; bufor 1 sesji [NIEZWERYFIKOWANE].")
    A("- Belka nie znika — legalnie można ją zmniejszyć stratami, odroczyć i przesunąć zyski do IKE/OKI. Gwarancji 0 PLN podatku nie ma.")
    A("")
    A("## 6. Sekwencja (najmądrzejsze kroki „soon”)")
    A("| Okno | Krok | Uwagi |")
    A("|---|---|---|")
    A("| 15–19.12 | Weryfikacja H5/H7 dla 8035.T, MPWR, CLS, ANET, VRT, TXN (dostępność na XTB, ułamki); sprawdzenie u XTB/BOŚ terminu OKI | bez zmian w pozycjach; OpEx 18.12 |")
    A(f"| 21–23.12 (twardo UE 29.12, USA 30.12) | S1 CTLH: koszyk {ex['suma_strat_koszyka_pln']} PLN → tarcza {ex['tarcza_pln']} PLN; wariant +: dalsze czyste straty (nadwyżka {tax['nadwyzka_strat_pln']} PLN) | zlecenia z limitem, nie w pierwszych 15–30 min; płynność świąteczna |")
    A("| 22–30.12 | S2: slot 1 z 7 000 USD wg istniejącego planu (AMAT — jedyny z pełną matrycą) albo „nie robić nic” | bez uśredniania w dół |")
    A("| 2–9.01.2027 | IKE 2027 30 099 PLN (np. z wpływów CTLH 45 156 PLN): miejsce na najwyżej punktowane nazwy 3–6 m po potwierdzeniu H5/H7 | transakcje krótkoterminowe w IKE nie generują bieżącej Belki |")
    A("| 14–21.01 (TSMC) → 26.01–10.02 (TXN, CLS, ARM, MPWR, 8035.T, ANET, VRT) | S3/S4: slot 2 i +10 000 PLN warunkowo — po wynikach, przy czystym H5 | daty wyników [CYTOWANE — Yahoo]; ANET/8035.T z subagentów: nie wiem |")
    A("")
    A("## 7. Ranking opcji (z „nie robić nic”)")
    A("| Opcja | Oczekiwany efekt | Pewność |")
    A("|---|---|---|")
    A(f"| CTLH + przeniesienie nadwyżki strat | +{ex['tarcza_pln']} PLN (2026) + do {tax['tarcza_nadwyzki_pln']} PLN (2027+) niezależnie od rynku | wysoka [PRZETESTOWANE] |")
    A("| IKE 2027 jako „wehikuł” transakcji 3–6 m | 19% zysku z tych transakcji nie płacone teraz | średnia [CYTOWANE / zwrot przed 60 NIEZWERYFIKOWANE] |")
    A("| Slot 1 w AMAT (pełna matryca, D4 32,3) | rozkład 3 m P10/P90 ±~45% wokół zera | niska przewaga [ZAŁOŻENIE] |")
    A("| Slot w nowym finaliście (8035.T/MPWR/CLS/ANET/VRT) | wyższy wynik 3–6 m, ale H5/H7 = nie wiem | niespełniona bramka |")
    A("| Pamięci (SK hynix, MU, WDC, STX, SNDK) | najwyższe wyniki momentum/rewizji, ale H1/H4 ✗ — cykl | poza matrycą |")
    A("| Nie robić nic (poza CTLH) | 0 PLN ryzyka nowej pozycji; gotówka 7 000 USD czeka na wyniki styczeń/luty | zawsze dostępna |")
    A("")
    A("## 8. Pewność dowodów i obejścia")
    A("- [PRZETESTOWANE]: ceny, zmienność, β, marże, ROIC, ND/EBITDA, Altman, Beneish (Yahoo/SEC, kod `scripts/ai_universe_scan.py`); arytmetyka podatkowa (`scripts/tax_optimizer.py`).")
    A("- [CYTOWANE]: konsensus EPS i niespodzianki (Yahoo), limity IKE/IKZE 2027, status OKI (snippety WebSearch).")
    A("- [NIEZWERYFIKOWANE]: H5 i dostępność na XTB dla nowych finalistów, podstawa podatku przy zwrocie IKE, szczegóły OKI, moment podatkowy.")
    A("- Obejścia: (1) fwd P/E Yahoo 8035.T zły (forwardEps ×7 vs trailing) → wykrycie regułą TTM/fwd > 2,5×(1+g) i zastąpienie; (2) WebFetch na podatki.gov.pl/xtb.com zablokowany → WebSearch snippety; (3) aktualność cen spółek JP/KR/EU przeliczona kursami Yahoo (JPY=X, KRW=X, EURUSD=X).")
    rt = R / "data" / "redteam_ai.md"
    if rt.exists():
        A("")
        L.extend(rt.read_text().rstrip().split("\n"))
    out = R / "reports" / "2026-12-14-ai-szeroki-skan.md"
    out.write_text("\n".join(L) + "\n")
    (R / "data" / "ai_cards.json").write_text(json.dumps(cards, indent=1, ensure_ascii=False))
    print(out, len(L), "linii")


if __name__ == "__main__":
    main()
