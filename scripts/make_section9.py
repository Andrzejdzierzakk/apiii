#!/usr/bin/env python3
"""Dopisuje/aktualizuje sekcję 9 (Quant + OSINT) w najnowszym reports/*-okazje.md. Liczby z JSON-ów."""
import glob
import json
import re
from pathlib import Path

R = Path(__file__).resolve().parent.parent
J = lambda p: json.loads((R / p).read_text())  # noqa: E731
q, seq, ex = J("data/quant_confirm.json"), J("data/sequence_plan.json"), J("data/execution_plan.json")
sup, ops, crowd = J("data/osint_supply.json"), J("data/osint_ops.json"), J("data/osint_crowding.json")
Qs = q["spolki"]


def pc(x):
    return "?" if x is None else f"{x * 100:+.1f}%"


def opt(t):
    o = Qs[t]["opcje"]
    j = o.get("styczen") or {}
    return f"P/C OI {j.get('pc_oi')}, IV {j.get('iv_atm')}, skew {j.get('skew_put_minus_call')}, IV/RV {j.get('iv_do_rv20')} → {o.get('odczyt')}"


def lp(t):
    x = Qs[t]["lazy_prices"]
    d = x["zmiana_gestosci_slow_ryzyka_na_10k"]
    up = {k: v for k, v in d.items() if v > 0}
    return f"cos {x['cosinus']}; ↑ {', '.join(f'{k} +{v}' for k, v in up.items()) or 'brak wzrostów'}"


VERD = {
    "AMAT": ("POTWIERDZA", "spadek czysto sektorowy, SUE rośnie, brak Form 144 w 90 dniach, rynek opcji bez paniki; OSINT: WFE 2027 > +30% wg CEO (2.12), Blue Whale +30% w 13F"),
    "ASML": ("NEUTRALNE", "spadek sektorowy, niespodzianki rosną, brak Form 144 (emitent zagraniczny — N/A); ryzyko MATCH Act/Chiny ok. 23% sprzedaży systemów; H6 nadal nie przechodzi"),
    "LRCX": ("FLAGA WETO", "Chiny ok. 35% przychodu (OSINT), w 10-Q wyraźnie rośnie gęstość słów: restriction, license, tariff, export; niespodzianki EPS gasną (8,1% → 0,9%); najwyższy skew putów z finalistów; do tego H4 (Beneish) z raportu bazowego"),
    "AMD": ("FLAGA WETO", "residual −15,5% vs SMH = słabość własna, nie sektora; Form 144 w 30 dniach ≈ 45,6 mln USD (w tym Lisa Su 37,4 mln USD, 16.11 — plan 10b5-1 [NIEZWERYFIKOWANE]); Point72 −99% w 13F; do tego H2 z raportu bazowego"),
}

L = ["", "## 9. Warstwa Quant + OSINT: Macierz Konwikcji i Plan Ruchów", ""]
L.append(f"Finaliści z sekcji 7: AMAT (Matryca), LRCX i AMD (Makler), ASML (obserwacja). Dane: ostatnia zamknięta sesja {q['sesja_ostatnia']}, opcje — stan bieżący 14.12. Skrypty: `scripts/quant_osint_confirm.py`, `scripts/sequence_plan.py`; wyniki: `data/quant_confirm.json`, `data/quant_confirm_summary.md`, `data/osint_*.json`.")
L.append("")
L.append("### 9.1 Tabela Konwikcji")
L.append("")
L.append("| Spółka | Residual 20d vs SMH | Opcje / Skew (styczeń) | Lazy Prices (SEC Diff) | OSINT Supply Chain / Zarząd | Werdykt |")
L.append("|---|---|---|---|---|---|")
for t in ("AMAT", "ASML", "LRCX", "AMD"):
    b = Qs[t]["beta"]
    f4 = Qs[t]["form144"]
    f4s = "Form 144: N/A (brak Form 4/144)" if "blad" in f4 else f"Form 144 30d: {f4['wartosc_30d_usd'] / 1e6:.1f} mln USD"
    L.append(f"| {t} | {pc(b['residual_20d_vs_SMH'])} (β {b['beta_est_120_przed']}; {b['charakter_spadku']}) | {opt(t)} | {lp(t)} | {f4s}; {(sup.get('wplyw_spolki', {}).get(t) or {}).get('sygnal', '?')} (supply) / {(ops.get(t) or {}).get('sygnal', '?')} (zarząd) | **{VERD[t][0]}** |")
L.append("")
L.append("Tagi: residual, β, korelacje, SUE, opcje, Lazy Prices, Form 144 — [PRZETESTOWANE] (Python: Yahoo + SEC EDGAR). Kolumna OSINT — [CYTOWANE] ze snippetów WebSearch (bez otwierania stron), część [NIEZWERYFIKOWANE]. Progi werdyktu — [ZAŁOŻENIE].")
L.append("")
for t in ("AMAT", "ASML", "LRCX", "AMD"):
    s = Qs[t]["sue"]
    L.append(f"- **{t} — {VERD[t][0]}:** {VERD[t][1]}. SUE (sezonowy, SEC XBRL): {s.get('sue_ostatni', 'N/A')} ({s.get('sue_trend', s.get('sue_uwaga', '?'))}); niespodzianki vs konsensus (Yahoo, 4 kw.): " + ", ".join(f"{x['surprise_pct'] * 100:.1f}%" for x in s.get("niespodzianki_yahoo", [])) + ".")
L.append("")
L.append("**Odczyt rynku opcji (wszyscy finaliści):** IV/RV20 ≈ 0,70–0,78 i skew put−call 0,01–0,06 → rynek wycenia umiarkowany strach, nie kapitulację [PRZETESTOWANE]. Po dnie paniki zwykle widać IV > RV i stromy skew; tu tego brak, więc „dno z kapitulacją” nie jest potwierdzone [ZAŁOŻENIE: interpretacja].")
L.append("")
L.append("**Supply chain [CYTOWANE]:** TSMC listopad 2026 NT$" + f"{sup['tsmc_listopad']['przychod_ntd_mld']} mld ({sup['tsmc_listopad']['rr_pct']:+}% r/r, {sup['tsmc_listopad']['mm_pct']:+}% m/m), narastająco {sup['tsmc_listopad'].get('narastajaco_rr_pct', '?')}% r/r — popyt na wafle bez śladu załamania. Capex TSMC 2027 nieogłoszony; szacunki brokerów 83–90 mld USD [NIEZWERYFIKOWANE]. Hyperscalerzy: kierunek capex w górę u MSFT/META/AMZN/GOOGL, bez liczb na 2027. Eksport: reguła BIS z 19.11, MATCH Act nieuchwalony (wersje NDAA z 8.12 zawierają przepisy o kontroli eksportu, brak daty głosowania). Crowding: „long semis” w BofA FMS spadł z 82% (VII) do 39% (XI) — tłok maleje, ale wciąż najwyższy trade [CYTOWANE, wtórnie].")
L.append("")
L.append("**Kalendarz [CYTOWANE]:** OpEx/triple witching 18.12.2026; rekonstytucja Nasdaq-100 od 21.12 (finaliści niewymienieni); tax-loss selling do 29–30.12; TSMC wyniki IV kw. ok. 14.01.2027 [NIEZWERYFIKOWANE]; LRCX/ASML ok. 27–28.01 [NIEZWERYFIKOWANE].")
L.append("")
L.append("### 9.2 Zintegrowana sekwencja ruchów (XII 2026 – I 2027) [PRZETESTOWANE: `scripts/sequence_plan.py`]")
L.append("")
L.append("| Krok | Okno | Działanie | Semi po kroku | AMAT | Max 1 spółka |")
L.append("|---|---|---|---|---|---|")
for s in seq["kroki"]:
    semi = s.get("udzial_semi_pct", s.get("udzial_semi_po_A_pct", s.get("udzial_semi_jesli_calosc_poza_semi_pct")))
    L.append(f"| {s['krok']} | {s['okno']} | {s['opis']} | {semi}% | {s.get('udzial_AMAT_pct', s.get('udzial_AMAT_po_B_pct', '—'))}% | {s.get('max_spolka', '—')} {s.get('max_udzial_jednej_pct', '')} |")
L.append("")
L.append("Koszyk CTLH po werdyktach (LRCX z FLAGĄ WETO trafia do koszyka — zamknięcie bez odkupu = trwała korzyść; AMAT i ASML wyłączone, bo są celami): " + "; ".join(f"{b['konto']} {b['ticker']} {b['strata_realizowana_pln']} PLN ({int(b['udzial_linii'] * 100)}% linii)" for b in ex["koszyk"]) + f". Suma **{ex['suma_strat_koszyka_pln']} PLN → tarcza ≈ {ex['tarcza_pln']} PLN** [PRZETESTOWANE]. Zyskowna partia ASM (+2 741,19 PLN) nietknięta: linia ASM XTB_PLN poza koszykiem (FIFO). MU zamykane w ~54% linii.")
L.append("")
L.append("Zasady sekwencji: (1) nic przed OpEx 18.12 (pinning, ruchy wokół wygasania); (2) najpierw zamknięcia CTLH, potem wejścia — żaden krok nie zwiększa semi powyżej 65% ani jednej spółki powyżej 15%; (3) wpływy z CTLH (≈45 tys. PLN) zostają poza semi do wyzwalaczy — to obniża udział semi z 60,2% do ~41–53% [PRZETESTOWANE]; (4) slot 2 i transza +10 000 PLN dopiero po wynikach TSMC; (5) zlecenia z limitem, nie w pierwszych 30 min, bez uśredniania w dół [ZAŁOŻENIE].")
L.append("")
L.append("### 9.3 Co warstwa Quant + OSINT zmieniła")
L.append("")
L.append("- **Podnosi pewność:** **AMAT** — spadek w 100% wyjaśniony betą sektora (residual −0,5%), SUE 2,6 i rosnący, zero Form 144 w 90 dniach, pozytywny sygnał popytowy (WFE 2027). Pozostaje jedynym finalistą bez flagi. Słabość: niespodzianki vs konsensus maleją (7,9% → 2,6%) [PRZETESTOWANE].")
L.append("- **Ukryta pułapka:** **AMD** — spadek o 15,5 pp głębszy niż wynika z bety (problem spółki, nie sektora) + skumulowane Form 144 zarządu. **LRCX** — narastający język ryzyka eksportowego w 10-Q i 35% przychodu z Chin przy MATCH Act w NDAA; „najgłębsza dyslokacja” Maklera jest częściowo wyceną realnego ryzyka regulacyjnego.")
L.append("- Wybór Maklera z sekcji 7 (LRCX/AMD) **nie przechodzi** warstwy potwierdzenia; Wybór Matrycy (AMAT) przechodzi.")
L.append("")
L.append("**Zastosowane obejścia (sekcja 9):** opcje i niespodzianki EPS z Yahoo (yfinance); `get_earnings_dates` zablokowane (finance.yahoo.com) → SUE sezonowy z SEC XBRL companyfacts (ramki CYxxxxQn; brak dla ASML — emitent zagraniczny); Lazy Prices z EDGAR (nagłówek User-Agent), TF-cosinus i różnica zdań w czystym Pythonie, bez scikit-learn; ASML porównany 20-F vs 20-F (80% nowych zdań = przebudowa dokumentu, sygnał słaby); Form 144 z XML EDGAR; OSINT przez WebSearch (WebFetch niedostępny) — snippety, nie pełne teksty.")

rep = sorted(glob.glob(str(R / "reports" / "*-okazje.md")))[-1]
txt = Path(rep).read_text()
txt = re.sub(r"\n## 9\. Warstwa Quant \+ OSINT.*?(?=\n## Red-Team \(sekcja 9\)|\Z)", "", txt, flags=re.S)
txt = re.sub(r"\n## Red-Team \(sekcja 9\).*\Z", "", txt, flags=re.S)
Path(rep).write_text(txt.rstrip("\n") + "\n" + "\n".join(L) + "\n")
(R / "data" / "section9.md").write_text("\n".join(L).lstrip("\n") + "\n")
print(rep, "sekcja 9:", len(L), "linii")
