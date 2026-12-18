#!/usr/bin/env python3
"""Optymalizacja ruchów (18.12.2026): które linie zamknąć i gdzie ulokować środki, by zmaksymalizować OCZEKIWANY WYNIK SILNIKA
w ~6 mies. po kosztach i podatku. Opis/planowanie, NIE test czynnika, bez nowej próby.

Cel (PLN, 6 mies.): Delta = oszczędność Belki (strata zamykanych linii XTB obniża podatek 2026 liczony od bazy 10 526 PLN)
                          + alfa silnika (wartość * K * (średni percentyl lokat - percentyl zamykanych linii))
                          - koszty (FX XTB 0,5% na każdej nogach w walucie obcej w sub-koncie, wejście + wyjście; IKE 0,29% na nogę).
K [ZAŁOŻENIE]: środek posteriora JKP: 1,5 pp/rok brutto dla Q5 vs średnia = ~40 pkt percentyla -> 0,0188 pp / pkt / 6 mies. (dolna granica 80% < 0 -> test K=0).
Percentyl = v5 rozszerzony (cap1B 841) z holdings_v5_ext.py; szum metody ok. ±15 pkt [PRZETESTOWANE] -> test odporności (symulacja szumu).
Ograniczenia: bez ponownego wejścia w zamknięte instrumenty (GAAR); linie z ryzykiem FIFO (TSM, ASM w XTB_PLN) wyłączone;
weto H5 (SMCI) wyłączone; docelowo 3 najlepsze netto cele na konto, równe wagi. Strata ponad bazę podatkową nie jest wyceniana (0).
Wyjście: data/views/optimize_moves.json + tabela.
"""
import itertools
import json
import sys
from pathlib import Path

import numpy as np
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import holdings_v5_ext as hx  # noqa: E402
import ranking_v5 as r5  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
KURS = {"PLN": 1.0, "USD": 4.1587, "EUR": 4.4504}
K = 0.000188  # ułamek wartości na 1 pkt percentyla / 6 mies.
BAZA_STRAT = 10526.0  # cel_strat_pln: zrealizowany zysk 2026, którego dotyczy Belka (~2 000 PLN)
FX, IKE_P = 0.005, 0.0029
KAND = {"NXPI": "USD", "TXN": "USD", "KLAC": "USD", "PENG": "USD"}  # kandydaci spoza portfela, po H5 (SMCI: weto)
FIFO = {("TSM", "XTB_PLN"), ("ASM", "XTB_PLN")}


def waluta_notowania(p):
    return p["waluta_notowania"]


def main():
    r5.FY, r5.FM = 2026, 11
    U = r5.main("2026-12-15", "1000000000", "v5-cap1B")
    cfg = yaml.safe_load((ROOT / "config/portfolio.yaml").read_text())
    ext = json.loads((ROOT / "data/views/holdings_v5_ext.json").read_text())
    score = {t: w["v5_cap1B (841)"] for t, w in ext.items()}
    for t in KAND:
        c, _, _ = hx.skladniki(hx.SYM.get(t, t))
        c = {k: v for k, v in c.items() if not k.startswith("_")}
        score[t] = hx.pozycja(c, U)[0]
    # linie
    lin = []
    for p in cfg["pozycje"]:
        k = (p["ticker"], p["konto"])
        lin.append({"id": f"{p['ticker']}|{p['konto']}|{p['waluta_notowania']}", "t": p["ticker"], "konto": p["konto"], "wal": p["waluta_notowania"],
                    "w": p["wartosc"] * KURS[p["waluta_wartosci"]], "pnl": p["zysk_niezrealizowany"] * KURS[p["waluta_wartosci"]],
                    "s": score[p["ticker"]], "ike": p["konto"].startswith("BOS_IKE"), "fifo": k in FIFO})
    konta = sorted({l["konto"] for l in lin})
    kwal = {"XTB_EUR": "EUR", "XTB_USD": "USD", "XTB_PLN": "PLN", "BOS_IKE_USD": "USD"}
    moze = [l for l in lin if not l["fifo"]]
    lista_celow = sorted({l["t"] for l in lin} | set(KAND))
    cel_wal = {t: next((l["wal"] for l in lin if l["t"] == t), KAND.get(t, "USD")) for t in lista_celow}

    def koszt_nogi(konto, wal_instr):
        if konto.startswith("BOS_IKE"):
            return IKE_P
        return FX if kwal[konto] != wal_instr else 0.0  # XTB: przewalutowanie, gdy waluta instrumentu ≠ waluta sub-konta

    def ocen(sprzed, sc, k=K, g=1.0, wyjscie=True):
        zam = [l for l in moze if l["id"] in sprzed]
        zamt = {l["t"] for l in zam}
        netto = BAZA_STRAT + sum(l["pnl"] for l in zam if not l["ike"])
        podatek_po = 0.19 * max(0.0, netto)
        oszcz = g * (0.19 * BAZA_STRAT - podatek_po)  # g=1: trwała oszczędność (górna granica); g<1: tylko wartość odroczenia (zamiennik ma niższą cenę nabycia)
        alfa = koszty = 0.0
        szczegoly = []
        for kn in konta:
            zk = [l for l in zam if l["konto"] == kn]
            if not zk:
                continue
            P = sum(l["w"] for l in zk)
            sred_z = sum(l["w"] * sc[l["t"]] for l in zk) / P
            koszt_s = sum(l["w"] * koszt_nogi(kn, l["wal"]) for l in zk)
            kand = [(sc[t] * k - (2 if wyjscie else 1) * koszt_nogi(kn, cel_wal[t]), t) for t in lista_celow if t not in zamt]
            kand.sort(reverse=True)
            cele = [t for _, t in kand[:3]]
            sred_c = sum(sc[t] for t in cele) / len(cele)
            koszt_b = P * sum((2 if wyjscie else 1) * koszt_nogi(kn, cel_wal[t]) for t in cele) / len(cele)  # wejście (+ wyjście przy krótkim trzymaniu)
            alfa += P * k * (sred_c - sred_z)
            koszty += koszt_s + koszt_b
            szczegoly.append({"konto": kn, "wartosc": round(P), "cele": cele, "sred_zam": round(sred_z, 1), "sred_cele": round(sred_c, 1)})
        return oszcz + alfa - koszty, {"oszczednosc_belki": round(oszcz), "alfa": round(alfa), "koszty": round(koszty), "netto_strata_xtb": round(netto - BAZA_STRAT),
                                       "zamkniecia": sorted(l["id"] for l in zam), "alokacja": szczegoly}

    kandydaci = [l["id"] for l in moze if l["pnl"] < 0 or l["ike"] or l["pnl"] < 3000]
    zbior = []
    for n in range(0, min(len(kandydaci), 11) + 1):
        zbior.extend(itertools.combinations(kandydaci, n))
    SC = [("A trwała oszczędność (g=1), wyjście kosztuje", 1.0, True), ("B odroczenie 1 rok, 5% (g=0,05), wyjście kosztuje", 0.05, True),
          ("C odroczenie 3 lata (g=0,14), wyjście kosztuje", 0.14, True), ("D odroczenie 1 rok, bez kosztu wyjścia (trzymanie długie)", 0.05, False)]
    wynik = {}
    for nazwa, g, wy in SC:
        for kk, kn_ in ((K, "K=0,000188"), (0.0, "K=0")):
            najl = max(((ocen(set(c), score, kk, g, wy), c) for c in zbior), key=lambda x: x[0][0])
            (v, d), c = najl
            wynik[f"{nazwa} | {kn_}"] = {"delta_pln": round(v), **d}
    (ROOT / "data/views/optimize_moves.json").write_text(json.dumps({"score": score, "scenariusze": wynik}, ensure_ascii=False, indent=1))
    print("percentyle:", {t: round(s, 1) for t, s in sorted(score.items(), key=lambda x: -x[1])})
    for k_, o in wynik.items():
        print(f"{k_}: Δ={o['delta_pln']} PLN | Belka {o['oszczednosc_belki']} alfa {o['alfa']} koszty {o['koszty']} | zamknięcia ({len(o['zamkniecia'])}): {[z.split('|')[0]+'/'+z.split('|')[1] for z in o['zamkniecia']]}")


if __name__ == "__main__":
    main()
