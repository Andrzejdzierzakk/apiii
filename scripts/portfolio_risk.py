#!/usr/bin/env python3
"""Analiza ryzyka portfela + podatek zmiany wag (bez prognozy zwrotów).

Zasady użytkownika (wpisane w kod):
  - sprzedajemy TYLKO spółki z listy `dozwolone_do_sprzedazy` w config/portfolio.yaml (ocena użytkownika,
    „przyszłość w czarnych barwach"); pusta lista = brak sprzedaży, model nic nie zmienia,
  - konto BOS_IKE_USD: sprzedaż bez podatku i nie wchodzi do puli strat XTB [PRZETESTOWANE: 0% Belki z config],
  - XTB ma 3 subkonta (PLN, EUR, USD) u jednego brokera: zyski/straty netujemy przekrojowo w PLN [ZAŁOŻENIE],
  - sprzedaż z XTB: Belka 19% od zysku netto po odliczeniu puli strat 2026 (data/tax_plan.json) [ZAŁOŻENIE].

Żaden czynnik nie przeszedł bramki (docs/learnings.md, 14.12), więc NIE optymalizujemy oczekiwanego zwrotu.
Minimalizujemy wariancję portfela w zbiorze dozwolonych ruchów (long-only, suma wag = 1, brak nowej gotówki).
Wynik: data/portfolio_risk.json
"""
import json
from pathlib import Path

import numpy as np
import yaml

R = Path(__file__).resolve().parent.parent
CACHE = R / "data/cache/2026-12-15/yahoo_monthly_ev"
BELKA = 0.19
MIESIECY = 60
IKE = "BOS_IKE_USD"
FX_XTB = 0.005  # przewalutowanie na XTB: 0,5% od kwoty (zalecenie użytkownika; do weryfikacji w cenniku XTB)


def przelicz(p, pole, kursy):
    conv = {"PLN": 1.0, "USD": kursy["usd_pln"], "EUR": kursy["eur_pln"]}
    return p[pole] * conv[p["waluta_wartosci"]]


def miesieczne_stopy(ticker):
    f = CACHE / f"{ticker}.json"
    if not f.exists():
        return None
    try:
        r = json.loads(f.read_text())["chart"]["result"][0]
        adj = r["indicators"]["adjclose"][0]["adjclose"]
    except (KeyError, IndexError, TypeError, json.JSONDecodeError):
        return None
    px = np.array([x for x in adj if x is not None], dtype=float)
    if len(px) < MIESIECY + 1:
        return None
    return np.diff(np.log(px[-(MIESIECY + 1):]))


def rzut_na_budzet(v, budzet):
    """Rzut na {v>=0, sum v = budzet} (Duchi et al.)."""
    if budzet <= 0:
        return np.zeros_like(v)
    u = np.sort(v)[::-1]
    css = np.cumsum(u)
    rho = np.nonzero(u * np.arange(1, len(v) + 1) > (css - budzet))[0][-1]
    theta = (css[rho] - budzet) / (rho + 1.0)
    return np.maximum(v - theta, 0)


def min_wariancji(cov, lb, iters=5000):
    """Min w'Cw przy w >= lb, sum w = 1. Projected gradient; start = lb + nadwyżka równo."""
    n = len(lb)
    budzet = 1.0 - lb.sum()
    w = lb + rzut_na_budzet(np.ones(n) / n * budzet, budzet)
    lr = 1.0 / (2 * np.linalg.eigvalsh(cov).max() + 1e-12)
    for _ in range(iters):
        w_new = lb + rzut_na_budzet(w - lr * 2 * cov @ w - lb, budzet)
        if np.abs(w_new - w).max() < 1e-10:
            w = w_new
            break
        w = w_new
    return w


def main():
    cfg = yaml.safe_load((R / "config/portfolio.yaml").read_text())
    kursy = cfg["kursy_bazowe"]
    dozw = set(cfg["podsumowanie"].get("dozwolone_do_sprzedazy") or [])
    tax_plan = json.loads((R / "data/tax_plan.json").read_text())
    pula_xtb = float(tax_plan["pula_strat_xtb_pln"])

    agg = {}
    for p in cfg["pozycje"]:
        t = p["ticker"]
        a = agg.setdefault(t, {"wartosc": 0.0, "sektor": p["sektor"], "linie": []})
        v = przelicz(p, "wartosc", kursy)
        z = przelicz(p, "zysk_niezrealizowany", kursy)
        a["wartosc"] += v
        a["linie"].append({"konto": p["konto"], "wartosc": v, "zysk": z, "ccy": p["waluta_notowania"]})
    razem = sum(a["wartosc"] for a in agg.values())

    pokryte, brak, stopy = [], [], {}
    for t in agg:
        s = miesieczne_stopy(t)
        if s is None:
            brak.append(t)
        else:
            pokryte.append(t)
            stopy[t] = s

    wart = np.array([agg[t]["wartosc"] for t in pokryte])
    suma_pokr = wart.sum()
    w_obecne = wart / suma_pokr
    ret = np.column_stack([stopy[t] for t in pokryte])
    cov = np.cov(ret, rowvar=False) * 12
    vol = lambda w: float(np.sqrt(w @ cov @ w))
    rc = w_obecne * (cov @ w_obecne) / vol(w_obecne) ** 2

    # tylko dozwolone do sprzedazy mogą spaść; reszta nie może zmaleć (lb = obecna waga)
    lb = np.array([0.0 if t in dozw else w_obecne[i] for i, t in enumerate(pokryte)])
    w_mv = min_wariancji(cov, lb)

    # sprzedaże: z IKE najpierw (0% Belki), potem z XTB proporcjonalnie do wartości linii
    zmiana = (w_mv - w_obecne) * suma_pokr
    sprzedaz = []
    zysk_xtb_real = 0.0
    sprzedaz_ccy = {"PLN": 0.0, "EUR": 0.0, "USD": 0.0}  # PLN; tylko subkonta XTB
    kupno_ccy = {"PLN": 0.0, "EUR": 0.0, "USD": 0.0}
    for i, t in enumerate(pokryte):
        if zmiana[i] >= -1e-6:
            continue
        do_sprzedania = -zmiana[i]
        a = agg[t]
        linie = sorted(a["linie"], key=lambda l: l["konto"] != IKE)  # IKE najpierw
        zost = do_sprzedania
        rozbicie = []
        for l in linie:
            if zost <= 0:
                break
            ile = min(zost, l["wartosc"])
            udz = ile / l["wartosc"]
            zysk = l["zysk"] * udz
            zost -= ile
            rozbicie.append({"konto": l["konto"], "sprzedaz_pln": round(ile), "zysk_pln": round(zysk)})
            if l["konto"] != IKE:
                zysk_xtb_real += zysk
                sprzedaz_ccy[l["ccy"]] += ile
        sprzedaz.append({"ticker": t, "sprzedaz_pln": round(do_sprzedania), "rozbicie": rozbicie})

    # zakupy: waluta notowania linii XTB o największej wartości danego tickera
    for i, t in enumerate(pokryte):
        if zmiana[i] > 1e-6:
            xtb = [l for l in agg[t]["linie"] if l["konto"] != IKE] or agg[t]["linie"]
            ccy = max(xtb, key=lambda l: l["wartosc"])["ccy"]
            kupno_ccy[ccy] += zmiana[i]
    # przewalutowanie: 0,5% XTB od min(nadwyżki, niedobory) walut w PLN [ZAŁOŻENIE: wolumen = kwota zmieniana walutę]
    nadwyzki = sum(max(sprzedaz_ccy[c] - kupno_ccy[c], 0) for c in sprzedaz_ccy)
    niedobory = sum(max(kupno_ccy[c] - sprzedaz_ccy[c], 0) for c in sprzedaz_ccy)
    wolumen_fx = min(nadwyzki, niedobory)
    koszt_fx = wolumen_fx * FX_XTB

    # ekspozycja walutowa portfela (obecna vs cel)
    def ekspozycja(wagi):
        e = {"PLN": 0.0, "EUR": 0.0, "USD": 0.0}
        for i, t in enumerate(pokryte):
            xtb = [l for l in agg[t]["linie"] if l["konto"] != IKE] or agg[t]["linie"]
            ccy = max(xtb, key=lambda l: l["wartosc"])["ccy"]
            e[ccy] += wagi[i]
        return {c: round(100 * v, 2) for c, v in e.items()}

    waluty_obecne = ekspozycja(w_obecne)
    waluty_cel = ekspozycja(w_mv)

    # podatek: Belka 19% tylko od netto zysku XTB po odliczeniu puli strat 2026 (pula dostępna, nie przekracza zysku)
    netto_xtb = max(zysk_xtb_real - pula_xtb, 0.0) if zysk_xtb_real > 0 else 0.0
    belka = netto_xtb * BELKA

    out = {
        "uwaga": "Ryzyko, nie prognoza zwrotów. Optymalizacja tylko w obrębie dozwolonych sprzedaży; bez nowej gotówki.",
        "wartosc_portfela_pln": round(razem),
        "dozwolone_do_sprzedazy": sorted(dozw),
        "wykluczone_brak_danych": [{"ticker": t, "udzial_pct": round(100 * agg[t]["wartosc"] / razem, 2)} for t in brak],
        "udzial_wykluczonych_pct": round(100 * sum(agg[t]["wartosc"] for t in brak) / razem, 2),
        "okno_miesiecy": MIESIECY,
        "zmiennosc_roczna": {"obecne": round(vol(w_obecne), 4), "min_wariancji_w_dozwolonych": round(vol(w_mv), 4)},
        "wagi": [{"ticker": t, "obecna_pct": round(100 * w_obecne[i], 2), "cel_pct": round(100 * w_mv[i], 2), "wklad_ryzyka_pct": round(100 * rc[i], 2), "dozwolona_sprzedaz": t in dozw} for i, t in enumerate(pokryte)],
        "udzial_semi_obecne_pct": round(100 * sum(w_obecne[i] for i, t in enumerate(pokryte) if agg[t]["sektor"] == "semi"), 2),
        "udzial_semi_cel_pct": round(100 * sum(w_mv[i] for i, t in enumerate(pokryte) if agg[t]["sektor"] == "semi"), 2),
        "sprzedaze": sprzedaz,
        "zysk_xtb_realizowany_pln": round(zysk_xtb_real),
        "pula_strat_xtb_2026_pln": round(pula_xtb),
        "belka_netto_pln": round(belka),
        "przewalutowanie": {"wolumen_pln": round(wolumen_fx), "koszt_pln": round(koszt_fx), "stawka": FX_XTB, "sprzedaz_wg_waluty_pln": {c: round(v) for c, v in sprzedaz_ccy.items()}, "kupno_wg_waluty_pln": {c: round(v) for c, v in kupno_ccy.items()}},
        "ekspozycja_walutowa_pct": {"obecna": waluty_obecne, "cel": waluty_cel},
        "zalozenia": [
            "[ZAŁOŻENIE] Lista dozwolonych sprzedaży = ocena użytkownika; kod nie ocenia perspektyw spółek.",
            "[ZAŁOŻENIE] Sprzedaż najpierw z IKE (0% Belki, poza pulą strat), potem z XTB proporcjonalnie.",
            "[ZAŁOŻENIE] Zyski/straty z 3 subkont XTB netowane przekrojowo w PLN (ten sam broker).",
            "[ZAŁOŻENIE] Kowariancja z 60 miesięcy log-stóp, bez kurczenia; bez kosztów transakcyjnych.",
            "[ZAŁOŻENIE] Przewalutowanie: 0,5% XTB od min(nadwyżki, niedobory) walut; kupno w walucie notowania największej linii XTB; IKE poza FX.",
            "[ZAŁOŻENIE] Koszt FX nie zmniejsza podstawy podatkowej (wariant konserwatywny; do potwierdzenia z księgowaniem XTB).",
        ],
    }
    (R / "data/portfolio_risk.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
    print(json.dumps({k: out[k] for k in ("wartosc_portfela_pln", "dozwolone_do_sprzedazy", "udzial_wykluczonych_pct", "zmiennosc_roczna", "udzial_semi_obecne_pct", "udzial_semi_cel_pct", "belka_netto_pln")}, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
