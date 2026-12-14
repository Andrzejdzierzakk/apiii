#!/usr/bin/env python3
"""Optymalizacja Belki (legalne narzędzia) — liczone w kodzie.

1. Pełna pula niezrealizowanych strat na XTB (nie tylko próg CTLH) i ich użycie:
   a) cel ~10 526 PLN (zbicie podatku od zysków 2026),
   b) nadwyżka: „podniesienie kosztu” (step-up) zyskownych pozycji bez podatku w 2026,
   c) reszta: przeniesienie straty na 5 lat (max 50% rocznie).
2. Koszt podatkowy realizacji zysków (LLY, UNH, AVGO, TSM) — ile Belki przy rotacji w AI.
3. Wartość odroczenia: strategia aktywna 3–6 m (podatek co roku) vs IKE (podatek przy zwrocie / 0% po 60 r.ż.).
4. IKE / IKZE 2027 — limity z data/tax_research.json (jeśli są), IKZE: zwrot PIT 12%/32%.
Wynik: data/tax_plan.json
"""
import json
from pathlib import Path

import yaml

R = Path(__file__).resolve().parent.parent
BELKA = 0.19


def main():
    cfg = yaml.safe_load((R / "config/portfolio.yaml").read_text())
    ex = json.loads((R / "data/execution_plan.json").read_text())
    tr = json.loads((R / "data/tax_research.json").read_text()) if (R / "data/tax_research.json").exists() else {}
    scr = json.loads((R / "data/screen_latest.json").read_text())
    conv = {"PLN": 1.0, "USD": scr["kursy"]["usd"], "EUR": scr["kursy"].get("eur", cfg["kursy_bazowe"]["eur_pln"])}
    losses, gains = [], []
    for p in cfg["pozycje"]:
        if not p["konto"].startswith("XTB"):
            continue
        z = p["zysk_niezrealizowany"] * conv[p["waluta_wartosci"]]
        v = p["wartosc"] * conv[p["waluta_wartosci"]]
        if "partie_stratne_pln" in p:
            losses.append({"konto": p["konto"], "ticker": p["ticker"], "strata": -p["partie_stratne_pln"], "wartosc": v, "mieszane": abs(p["partie_stratne_pln"] - p["zysk_niezrealizowany"]) > 0.01})
            if z - p["partie_stratne_pln"] > 0.01:  # zyskowne partie w tej samej linii
                gains.append({"konto": p["konto"], "ticker": p["ticker"], "zysk": z - p["partie_stratne_pln"], "wartosc": None, "uwaga": "partie zyskowne w linii mieszanej (FIFO)"})
        elif z < 0:
            losses.append({"konto": p["konto"], "ticker": p["ticker"], "strata": -z, "wartosc": v, "mieszane": False})
        elif z > 0:
            gains.append({"konto": p["konto"], "ticker": p["ticker"], "zysk": z, "wartosc": v, "uwaga": ""})
    pool_clean = sum(x["strata"] for x in losses if not x["mieszane"])
    pool_all = sum(x["strata"] for x in losses)
    target = 10526.0
    surplus_clean = pool_clean - target
    # step-up: realizacja zysków do wysokości nadwyżki strat (podatek 0 w 2026, wyższy koszt bazowy na przyszłość)
    gains_sorted = sorted([g for g in gains if g["wartosc"]], key=lambda g: -g["zysk"])
    stepup, left = [], max(surplus_clean, 0)
    for g in gains_sorted:
        if left <= 0:
            break
        use = min(g["zysk"], left)
        frac = use / g["zysk"]
        stepup.append({"ticker": g["ticker"], "konto": g["konto"], "zysk_realizowany": round(use), "udzial_linii": round(frac, 3), "wartosc_pln": round(g["wartosc"] * frac), "belka_uniknieta_pln": round(use * BELKA)})
        left -= use
    gains_total = sum(g["zysk"] for g in gains)
    # odroczenie: strategia aktywna (realizacja co rok) vs IKE (bez podatku w trakcie)
    def fv(cap, r, yrs, annual_tax):
        v = cap
        for _ in range(yrs):
            gain = v * r
            v += gain * (1 - BELKA) if annual_tax else gain
        return v
    defer = []
    for cap in (28000.0,):
        for r in (0.08, 0.12):
            for yrs in (8,):
                taxable = fv(cap, r, yrs, True)
                ike_end = fv(cap, r, yrs, False)
                ike_before60 = cap + (ike_end - cap) * (1 - BELKA)
                defer.append({"kapital": cap, "zwrot_roczny": r, "lata": yrs, "XTB_aktywnie_pln": round(taxable), "IKE_zwrot_przed_60_pln": round(ike_before60), "IKE_po_60_pln": round(ike_end),
                              "przewaga_IKE_przed_60_pln": round(ike_before60 - taxable), "przewaga_IKE_po_60_pln": round(ike_end - taxable)})
    ike_lim = ((tr.get("ike") or {}).get("limit_2027") or {}).get("value")
    ikze_lim = ((tr.get("ikze") or {}).get("limit_2027") or {}).get("value")
    try:
        ikze_lim_f = float(str(ikze_lim).replace(" ", "").replace(",", ".")) if ikze_lim is not None else None
    except ValueError:
        ikze_lim_f = None
    out = {
        "pula_strat_xtb_pln": round(pool_all), "pula_strat_bez_linii_mieszanych_pln": round(pool_clean),
        "straty": [{**x, "strata": round(x["strata"]), "wartosc": round(x["wartosc"])} for x in sorted(losses, key=lambda x: -x["strata"])],
        "cel_2026_pln": target, "tarcza_celu_pln": round(target * BELKA),
        "nadwyzka_strat_pln": round(surplus_clean), "tarcza_nadwyzki_pln": round(max(surplus_clean, 0) * BELKA),
        "zyski_niezrealizowane_xtb_pln": round(gains_total), "belka_gdyby_realizowac_wszystkie_zyski_pln": round(gains_total * BELKA),
        "zyski": [{**g, "zysk": round(g["zysk"]), "wartosc": g["wartosc"] and round(g["wartosc"])} for g in gains_sorted],
        "step_up_2026": stepup, "koszyk_ctlh": {"suma": ex["suma_strat_koszyka_pln"], "tarcza": ex["tarcza_pln"]},
        "odroczenie_ike_vs_xtb": defer,
        "ike_limit_2027": ike_lim, "ikze_limit_2027": ikze_lim,
        "ikze_zwrot_pit_12pct": round(ikze_lim_f * 0.12) if ikze_lim_f else None, "ikze_zwrot_pit_32pct": round(ikze_lim_f * 0.32) if ikze_lim_f else None,
    }
    (R / "data/tax_plan.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
    print(json.dumps({k: v for k, v in out.items() if k not in ("straty", "zyski")}, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
