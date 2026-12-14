#!/usr/bin/env python3
"""Decyzja dla finalistów: D4 (matryca), asymetria 1–10, koszyk strat pod Belkę, warianty alokacji (15% / 65%),
scenariusze 60d z USD/PLN ±5%, EMA50. Wejście: data/finalists_*.json, data/extended_*.json, data/qual_*.json,
config/portfolio.yaml. Wyjście: data/finalists_deep_dive.json (+ druk skrócony).
Wagi korekt asymetrii i punkty ryzyka geo = [ZAŁOŻENIE], opisane w polu 'zalozenia'.
"""
import itertools
import json
import math
from datetime import date
from pathlib import Path

import pandas as pd
import yaml

ROOT = Path(__file__).resolve().parent.parent
D = ROOT / "data"
TODAY = date.today()
J = lambda f: json.loads((D / f).read_text())  # noqa: E731

FIN = ["CAMT", "CLS", "VRT", "KLAC", "AMAT", "TSM"]
EXT = ["ASM.AS", "6146.T", "ARM", "ASML", "RMBS", "CDNS", "QCOM", "AVGO", "MPWR", "ANET", "TXN", "NXPI", "8035.T"]
FOREIGN = {"CAMT", "TSM", "8035.T", "ASM.AS", "6146.T", "ASML", "ARM"}  # brak Form 4 → kategoria 6 N/A
# [ZAŁOŻENIE] punkty kat. 4 (0 = wysokie ryzyko cyklu/koncentracji/geo, 3 = niskie)
GEO = {"CAMT": 1, "CLS": 1, "VRT": 2, "KLAC": 1, "AMAT": 1, "TSM": 0, "8035.T": 1, "ASM.AS": 1, "6146.T": 1, "ARM": 1,
       "ASML": 1, "RMBS": 2, "CDNS": 2, "QCOM": 1, "AVGO": 1, "MPWR": 2, "ANET": 1, "TXN": 2, "NXPI": 2}
# katalizator spółkowy w oknie 15–45 dni (do 2027-01-28), z raportów subagentów
KAT = {"TSM": "wyniki Q4 ok. 14–15.01 + przychody grudnia ok. 10.01", "KLAC": "wyniki FQ2 ok. 27.01 [NIEZWERYFIKOWANE]",
       "CLS": "Investor Day 7.01 [CYTOWANE: 8-K 27.10]; wyniki Q4 ok. 28–29.01 [ZAŁOŻENIE]", "ASML": "wyniki Q4 ok. 14–15.01",
       "TXN": "wyniki Q4 ok. 20–27.01 [ZAŁOŻENIE]", "6146.T": "wyniki 28.01 [CYTOWANE]"}
FORM144_CEO = {"KLAC"}  # Form 144 ≤30 dni prawdopodobnie CEO
NIEDOSTEPNE = {"8035.T": "brak TSE w DM BOŚ; XTB tylko TKY.DE (akcja vs CFD niezweryfikowana); lot 100 akcji > slot",
               "6146.T": "TSE: lot 100 akcji ≈ 26–27 tys. USD > slot; brak TSE w DM BOŚ [CYTOWANE: bossa.pl/oferta/rynek-zagraniczny]",
               }


def qual():
    q = {}
    for f in ("qual_fin_camt_klac.json", "qual_fin_cls_vrt.json", "qual_fin_amat_tsm_8035.json", "qual_ext_a.json", "qual_ext_b.json", "qual_ext_c.json"):
        for t, v in J(f).items():
            if t != "dostepnosc":
                q[t] = v
    return q


def fundamentals():
    b = {x["ticker"]: x for x in J("broad_scan.json")["spolki"]}
    a = {x["ticker"]: x for x in J("ai_scan.json")["spolki"]}
    return {t: (b.get(t) or a.get(t)) for t in FIN + EXT}


def pts_quality(f):
    gm, roic, nd = f.get("gm5") or 0, f.get("roic5") or 0, f.get("nd_ebitda")
    if gm > 0.5 and roic > 0.25 and nd is not None and nd < 0:
        return 3
    if gm > 0.4 and roic > 0.15:
        return 2
    return 1


def pts_rev(r):
    return 0 if r is None else 3 if r > 0.05 else 2 if r > 0.02 else 1 if r > 0 else 0


def pts_disl(dd, h5_clean):
    if dd is None:
        return 0
    if dd <= -0.40:
        return 3 if h5_clean else 2
    return 1 if dd <= -0.25 else 0


def pts_exec(px_usd, slot_usd=3500):
    if px_usd is None:
        return 0
    n = slot_usd / px_usd  # XTB: ułamki dostępne
    return 3 if n >= 5 else 2 if n >= 2 else 1 if n >= 1 else 0


def d4(t, f, ex, h5_clean, px_usd):
    w = {"jakosc": 25, "wycena": 15, "rewizje": 15, "ryzyko": 15, "dyslokacja": 10, "insiderzy": 10, "wykonalnosc": 10}
    rev = (ex.get("eps_+1y") or {}).get("rewizja_90d")
    p = {"jakosc": pts_quality(f), "wycena": 0,  # pe_percentile_5y brak → 0 wg D4
         "rewizje": pts_rev(rev), "ryzyko": GEO[t], "dyslokacja": pts_disl(ex.get("od_szczytu"), h5_clean),
         "insiderzy": 0, "wykonalnosc": 0 if t in NIEDOSTEPNE else pts_exec(px_usd)}
    if t in FOREIGN:
        w.pop("insiderzy"), p.pop("insiderzy")
    tot = sum(w.values())
    return round(sum(w[k] * p[k] / 3 for k in w) * 100 / tot, 1), p


def ema(s, n=50):
    return float(s.ewm(span=n, adjust=False).mean().iloc[-1])


def main():
    cfg = yaml.safe_load((ROOT / "config" / "portfolio.yaml").read_text())
    usd, eur = cfg["kursy_bazowe"]["usd_pln"], cfg["kursy_bazowe"]["eur_pln"]
    V = cfg["podsumowanie"]["wartosc_portfela_pln"]
    semi = cfg["podsumowanie"]["wartosc_polprzewodnikow_pln"]
    to_pln = lambda v, c: v * {"PLN": 1, "USD": usd, "EUR": eur}[c]  # noqa: E731
    expo = {}
    for p in cfg["pozycje"]:
        expo[p["ticker"]] = expo.get(p["ticker"], 0) + to_pln(p["wartosc"], p["waluta_wartosci"])
    L = cfg["podsumowanie"]["max_udzial_jednej_spolki_pct"] / 100 * V
    CAP = cfg["podsumowanie"]["prog_koncentracji_ai_semi_pct"] / 100

    fx = J("finalists_extra.json")["fx"]
    ex = {**J("extended_extra.json")["spolki"], **J("finalists_extra.json")["spolki"]}
    qn = {**J("extended_quant.json")["spolki"], **J("finalists_quant.json")["spolki"]}
    fu, q = fundamentals(), qual()
    px = pd.concat([pd.read_pickle(D / "cache" / TODAY.isoformat() / f) for f in ("quant_prices_finalisci.pkl", "quant_prices_extended.pkl")], axis=1)
    px = px.loc[:, ~px.columns.duplicated()]
    px = px[[pd.Timestamp(i).date() < TODAY for i in px.index]]

    rows = {}
    for t in FIN + EXT:
        e, f = ex.get(t, {}), fu.get(t) or {}
        h5 = (q.get(t) or {}).get("h5", "nie zbadano")
        clean = str(h5).startswith("czyste")
        cur = e.get("waluta")
        p_usd = e.get("cena") / (fx["JPY=X"] if cur == "JPY" else 1) if e.get("cena") else None
        if cur == "EUR":
            p_usd = e["cena"] * eur / usd
        score, pts = d4(t, f, e, clean, p_usd)
        b = (qn.get(t) or {}).get("beta", {})
        o = (qn.get(t) or {}).get("opcje", {})
        resid = b.get("residual_20d_vs_SMH")
        dil = e.get("flaga_rozwodnienia")
        adj, why = 0.0, []
        if resid is not None and resid < -0.05:
            adj += 1; why.append("residual < -5% (spadła bardziej niż z bety) +1")
        if resid is not None and resid > 0.05:
            adj -= 1; why.append("residual > +5% (mniej miejsca na powrót) -1")
        if not clean:
            adj -= 1; why.append("H5 flaga -1")
        if t in KAT:
            adj += 1; why.append("katalizator w oknie 15–45 dni +1")
        if dil:
            adj -= 1; why.append("rozwodnienie > +0.5% r/r -1")
        if t in FORM144_CEO:
            adj -= 0.5; why.append("Form 144 CEO ≤30 dni -0.5")
        if t in NIEDOSTEPNE:
            adj -= 3; why.append("niewykonalna: " + NIEDOSTEPNE[t] + " -3")
        asym = int(max(1, min(10, round(score / 10 + adj))))
        sig60 = None
        if t in px.columns:
            r = px[t].dropna().pct_change().dropna()
            sig60 = float(r[-60:].std() * math.sqrt(60))
        ema50 = ema(px[t].dropna()) if t in px.columns else None
        rows[t] = {"cena": e.get("cena"), "waluta": cur, "od_szczytu": e.get("od_szczytu"), "chg_20s": e.get("chg_20s"),
                   "fwd_pe": e.get("fwd_pe"), "rewizja_eps_fy2_90d": (e.get("eps_+1y") or {}).get("rewizja_90d"),
                   "residual_20d_vs_smh": resid, "beta_smh_60": b.get("beta_SMH_60"),
                   "opcje_sty": o.get("styczen"), "opcje_gru": o.get("grudzien_opex"), "opcje_odczyt": o.get("odczyt"),
                   "h5": h5, "h5_powod": (q.get(t) or {}).get("h5_powod"), "rozwodnienie_rr": e.get("akcje_rozwodnione_rr"),
                   "flaga_rozwodnienia": dil, "lazy_prices": {k: v for k, v in ((qn.get(t) or {}).get("lazy_prices") or {}).items() if k != "tekst"},
                   "form144": {k: v for k, v in ((qn.get(t) or {}).get("form144") or {}).items() if k != "ostatnie"}, "d4": score, "d4_punkty": pts,
                   "asymetria_1_10": asym, "asymetria_korekty": why, "katalizator_okno": KAT.get(t),
                   "sigma_60d": round(sig60, 3) if sig60 else None, "ema50": round(ema50, 2) if ema50 else None,
                   "ekspozycja_pln": round(expo.get(t.split(".")[0] if t == "ASM.AS" else t, 0)),
                   "udzial_portfela": round(expo.get("ASM" if t == "ASM.AS" else t, 0) / V, 4)}
    # ---------- koszyk strat ----------
    cand = {"NVDA_PLN(USD+EUR)": -831.46 - 3933.45, "LRCX_EUR": -646.69 * eur, "AMAT_EUR": -514.76 * eur, "MU_USD": -479.40 * usd}
    proceeds = {"NVDA_PLN(USD+EUR)": (4169.11 + 21069.47, "PLN"), "LRCX_EUR": (1353.22, "EUR"), "AMAT_EUR": (1485.83, "EUR"), "MU_USD": (3015.14, "USD")}
    TARGET = 10526
    combos = []
    for k in range(1, 5):
        for c in itertools.combinations(cand, k):
            s = -sum(cand[x] for x in c)
            combos.append({"sklad": list(c), "strata_pln": round(s), "belka_zbita_pln": round(0.19 * min(s, TARGET)),
                           "nadwyzka_na_5_lat_pln": round(max(0, s - TARGET)), "brak_do_celu_pln": round(max(0, TARGET - s))})
    combos.sort(key=lambda x: (x["brak_do_celu_pln"], x["nadwyzka_na_5_lat_pln"]))
    base = ["NVDA_PLN(USD+EUR)", "LRCX_EUR", "AMAT_EUR"]
    gap = TARGET + sum(cand[x] for x in base)
    mu_frac = min(1.0, gap / -cand["MU_USD"])
    optimal = {"sklad": base + [f"MU_USD w {mu_frac:.1%}"], "strata_pln": round(-sum(cand[x] for x in base) - cand["MU_USD"] * mu_frac),
               "belka_zbita_pln": round(0.19 * TARGET), "mu_ilosc_do_zamkniecia": round(3.9858 * mu_frac, 4)}
    freed = {k: proceeds[k] for k in base}
    freed["MU_USD"] = (round(3015.14 * mu_frac, 2), "USD")
    freed_pln = sum(to_pln(v, c) for v, c in freed.values())
    # ---------- alokacja ----------
    slot_pln = 3500 * usd
    cap65 = CAP * V
    semi_after_harvest = semi - freed_pln  # gotówka z rotacji poza semi do czasu reinwestycji
    alloc = {
        "limit_15pct_pln": round(L),
        "zablokowane_limitem": {t: round(expo.get(t, 0)) for t in expo if expo.get(t, 0) > L - 0.01 * V},
        "luz_do_15pct_pln": {t: round(L - expo.get(t, 0)) for t in ("TSM", "AMAT", "CLS", "KLAC", "VRT", "CAMT", "NVDA", "AVGO", "ASM")},
        "semi_dzis_pct": round(semi / V, 4), "semi_luz_do_65pct_pln": round(cap65 - semi),
        "uwolnione_z_rotacji_pln": round(freed_pln), "uwolnione_waluty": freed,
        "slot_pln": round(slot_pln),
        "wariant_B_1slot_semi_pct": round((semi + slot_pln) / V, 4), "wariant_B_2sloty_semi_pct": round((semi + 2 * slot_pln) / V, 4),
        "wariant_B_po_10k_pln_1slot_pct": round((semi + slot_pln) / (V + 10000), 4),
        "wariant_B_po_10k_pln_luz_65_pln": round(CAP * (V + 10000) - semi),
        "n_eff_rho08": {n: round(n / (1 + (n - 1) * 0.8), 2) for n in (1, 2, 3)},
    }
    # ---------- warianty A/B (kwoty PLN; konto/waluta źródła w opisie) ----------
    eur_free = (1353.22 + 1485.83) * eur
    def variant(buys, slots):
        semi_new = semi - freed_pln + sum(buys.values())  # buys zawierają już sloty
        ex_new = {t: round(expo.get(t, 0) - (6606 if t == "AMAT" else 0) + v) for t, v in buys.items()}
        return {"zakupy_pln": {k: round(v) for k, v in buys.items()}, "sloty_7000usd": slots,
                "gotowka_z_rotacji_niezainwestowana_pln": round(freed_pln + slots * slot_pln - sum(buys.values())),
                "rezerwa_usd": 7000 - 3500 * slots, "semi_pct_po": round(semi_new / V, 4),
                "semi_pct_po_10k": round(semi_new / (V + 10000), 4),
                "udzialy_po": {t: round(v / V, 4) for t, v in ex_new.items()},
                "lamie_15pct": [t for t, v in ex_new.items() if v > L], "lamie_65pct": semi_new / V > CAP}
    top3 = sorted(FIN, key=lambda t: (-rows[t]["asymetria_1_10"], -rows[t]["d4"]))[:3]
    wts = {t: rows[t]["asymetria_1_10"] / sum(rows[x]["asymetria_1_10"] for x in top3) for t in top3}
    A = variant({t: freed_pln * w for t, w in wts.items()}, 0)
    B = variant({t: (freed_pln + 2 * slot_pln) * w for t, w in wts.items()}, 2)
    B10 = {t: round((freed_pln + 2 * slot_pln + 10000) * w) for t, w in wts.items()}
    alloc["top3_wagi_wg_asymetrii"] = {t: round(w, 4) for t, w in wts.items()}
    alloc["wariant_A_rotacja"], alloc["wariant_B_rotacja_plus_7000usd"] = A, B
    alloc["wariant_B_plus_10k_pln_kwoty"] = B10
    alloc["wariant_B_plus_10k_semi_pct"] = round((semi - freed_pln + freed_pln + 2 * slot_pln + 10000) / (V + 10000), 4)
    alloc["rozbicie_rotacji"] = {"PLN (NVDA)": round(25238.58), "EUR (LRCX+AMAT)": round(1353.22 + 1485.83, 2), "USD (MU 30,2%)": freed["MU_USD"][0]}
    # ---------- scenariusze 60d ----------
    scen = {}
    for t in FIN:
        s = rows[t]["sigma_60d"]
        drift = 0.03 if rows[t]["rewizja_eps_fy2_90d"] and rows[t]["rewizja_eps_fy2_90d"] > 0.05 else 0.0
        sc = {"dobry": (drift + 0.5 * s, drift + 1.0 * s), "neutralny": (-0.25 * s, 0.25 * s), "zly": (-1.0 * s, -0.5 * s)}
        scen[t] = {k: {"zwrot_usd": [round(a, 3), round(b, 3)],
                       "pln_usd_plus5": [round((1 + a) * 1.05 - 1, 3), round((1 + b) * 1.05 - 1, 3)],
                       "pln_usd_minus5": [round((1 + a) * 0.95 - 1, 3), round((1 + b) * 0.95 - 1, 3)],
                       "netto_xtb_po_belce_srodek": round(((a + b) / 2) * (0.81 if (a + b) > 0 else 1), 3)} for k, (a, b) in sc.items()}
        scen[t]["prawdopodobienstwa"] = {"dobry": "25–35%", "neutralny": "35–45%", "zly": "25–35%"}
    out = {"data": TODAY.isoformat(), "sesja": "2026-12-11", "fx_yahoo": fx, "fx_config": {"USDPLN": usd, "EURPLN": eur},
           "finalisci": {t: rows[t] for t in FIN}, "rozszerzenie_19": {t: rows[t] for t in EXT},
           "koszyk_strat": {"cel_pln": TARGET, "kombinacje": combos[:8], "optimum": optimal}, "alokacja": alloc, "scenariusze_60d": scen,
           "zalozenia": ["GEO 0–3 i korekty asymetrii: [ZAŁOŻENIE] (patrz kod)", "kat. 2 D4 (wycena vs historia) = 0 dla wszystkich: brak percentyla P/E 5 l.",
                         "scenariusze = ±0,5–1,0 σ(60d) z 60 sesji + dryf 3% przy rewizjach >5% [ZAŁOŻENIE]; prawdopodobieństwa orientacyjne [ZAŁOŻENIE]",
                         "straty z kursów configu; ostateczny PIT-8C wg kursów NBP z dnia poprzedzającego zakup/sprzedaż"]}
    (D / "finalists_deep_dive.json").write_text(json.dumps(out, indent=1, ensure_ascii=False, default=str))
    for t in FIN + EXT:
        r = rows[t]
        print(f"{t:7} d4={r['d4']:5} asym={r['asymetria_1_10']:2} resid={r['residual_20d_vs_smh']} h5={str(r['h5'])[:14]:14} ema50={r['ema50']} s60={r['sigma_60d']} udz={r['udzial_portfela']}")
    print("OPT", optimal)
    print("TOP kombinacje", combos[:4])
    for k in ("top3_wagi_wg_asymetrii", "wariant_A_rotacja", "wariant_B_rotacja_plus_7000usd", "wariant_B_plus_10k_pln_kwoty", "wariant_B_plus_10k_semi_pct"):
        print(k, alloc[k])


if __name__ == "__main__":
    main()
