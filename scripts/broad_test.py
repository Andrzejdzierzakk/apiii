#!/usr/bin/env python3
"""Szerokie uniwersum (wszystkie sektory poza finansami, spółki notowane dziś): B/M + moc testu na tym samym filtrze głównym.

Źródła: metadane SEC (ticker, SIC), ramki XBRL (kapitał własny, ostatnio złożony fakt), ramki dei (okładkowa liczba akcji, nieprzeliczana),
ceny Yahoo miesięczne ze splitami (cache). Kapitalizacja = cena NOMINALNA z MIESIĄCA okładki (miesięczny close, skorygowany do jednostek z daty) * akcje z okładki. Filtr: scripts/filters.py.
OBCIĄŻENIA: tylko spółki notowane dziś (przeżywalność), brak kosztów, kapitał z ramek = wartość z najnowszego zgłoszenia (możliwy mały wpływ restatements),
dei od 2009 (pierwsze formowanie: FY2008 z okładek 2009), tickers[0] jako stała tożsamość spółki.
Użycie: python3 -I scripts/broad_test.py data/prereg/<plik>.json > /tmp/broad.log 2>&1   |   --print-params
"""
import json
import sys
from datetime import datetime
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bm_test_20y as m  # noqa: E402
import bm_test_v2 as v2  # noqa: E402
import calibrate_momentum as cal  # noqa: E402
import mde as mdemod  # noqa: E402
import filters  # noqa: E402
import pipeline_freeze  # noqa: E402
import prereg_gate  # noqa: E402

CACHE = m.CACHE
LISTED = {"NYSE", "Nasdaq", "NYSE American", "NYSEArca", "Cboe BZX"}
MIN_PRZEKROJ = 100
PODOKRESY = {"2008-2018": (2008, 2018), "2019-2024": (2019, 2024)}
PARAMS = {"test": "bm_broad", "filtr_glowny": filters.FILTR_GLOWNY, "warianty": ["bez_filtra", "filtr_glowny"],
          "wykluczenia": "finanse_SIC_6000_6999", "uniwersum": "notowane_dzis_sec_meta_ceny_yahoo_cache",
          "podokresy_rok_bilansu": ["2008-2018", "2019-2024"], "min_przekroj": MIN_PRZEKROJ,
          "kapital": "ramki_StockholdersEquity", "akcje": "dei_okladka_ramki", "moc": "momentum_wstrzykniecie_100_prob_t_roczny_df", "placebo": "permutacja_BM_w_przekroju_20_prob", "werdykt": "maszynowy_z_prereg"}


def universe():
    meta = json.loads((CACHE / "sec_meta.json").read_text(encoding="utf-8"))
    out = {}
    for c, v in meta.items():
        if not v.get("tickers") or not v.get("gielda") or not (set(v["gielda"]) & LISTED):
            continue
        sic = int(v["sic"]) if str(v.get("sic") or "").isdigit() else None
        if sic is not None and 6000 <= sic <= 6999:
            continue
        out[int(c)] = {"ticker": v["tickers"][0], "sic": sic}
    return out


def universe_all():
    """Wszystkie notowane spółki (włącznie z finansami) — do testów czysto cenowych."""
    meta = json.loads((CACHE / "sec_meta.json").read_text(encoding="utf-8"))
    out = {}
    for c, v in meta.items():
        if v.get("tickers") and v.get("gielda") and (set(v["gielda"]) & LISTED):
            out[int(c)] = {"ticker": v["tickers"][0], "sic": v.get("sic")}
    return out


def frame_rows(path):
    f = CACHE / "sec_frames" / path
    return json.loads(f.read_text(encoding="utf-8")).get("data", []) if f.exists() else []


def cover_map():
    """{(cik, y): (end, shares)}: najwcześniejsza okładka w (1 stycznia y+1, 30 kwietnia y+1]."""
    best = {}
    for y in range(2005, 2026):
        lo, hi = f"{y+1}-01-01", f"{y+1}-04-30"
        for src in (f"dei_shares_{y}Q4I.json", f"dei_shares_{y+1}Q1I.json"):
            for r in frame_rows(src):
                if lo < r["end"] <= hi and r.get("val", 0) > 0:
                    k = (int(r["cik"]), y)
                    if k not in best or r["end"] < best[k][0]:
                        best[k] = (r["end"], r["val"])
    return best


def build_panel(uni, data):
    eq = {}
    for y in range(2005, 2026):
        for r in frame_rows(f"StockholdersEquity_{y}.json"):
            if int(r["cik"]) in uni and r["val"] > 0:
                eq[(int(r["cik"]), y)] = r["val"]
    cov = cover_map()
    panel = {}
    for cik, d in data.items():
        b = {}
        for y in range(2005, 2025):
            e, c = eq.get((cik, y)), cov.get((cik, y))
            if not e or not c:
                continue
            dt = datetime.strptime(c[0], "%Y-%m-%d")
            px = d["mon"].get((dt.year, dt.month))
            if not px:
                continue
            mcap = px[0] * v2.split_factor_after(d["splits"], dt.year, dt.month, dt.day) * c[1]
            if mcap > 0:
                b[y] = e / mcap
        if b:
            panel[cik] = (d, b)
    return panel


def run_bm(panel, filtr):
    years = []
    for y in range(2005, 2025):
        fy, fm = y + 1, 6
        cand = []
        for cik, (d, b) in panel.items():
            if y not in b:
                continue
            cur = d["mon"].get((fy, fm))
            if not cur:
                continue
            px_nom = cur[0] * v2.split_factor_after(d["splits"], fy, 6, 30)
            dv = cur[0] * cur[2] if len(cur) > 2 else 0.0
            rets = []
            for k in range(1, 13):
                a, p = d["mon"].get(m.next_month(fy, fm, k)), d["mon"].get(m.next_month(fy, fm, k - 1))
                rets.append(a[1] / p[1] - 1 if a and p and p[1] > 0 else None)
            cand.append((px_nom, dv, (b[y], rets)))
        rows = filters.wybierz(cand) if filtr else [c[2] for c in cand]
        if len(rows) < MIN_PRZEKROJ:
            continue
        sp, vs = [], []
        for k in range(12):
            vals = [(bm, r[k]) for bm, r in rows if r[k] is not None]
            q = m.quintile_stats(vals)
            if not q or q[0] is None or q[4] is None:
                continue
            sp.append(q[4] - q[0])
            vs.append(q[4] - sum(v for _, v in vals) / len(vals))
        if sp:
            years.append({"rok": y, "n": len(rows), "spread": sp, "vs_avg": vs})
    out = {"n_po_latach": {r["rok"]: r["n"] for r in years}}
    for name, (a, b2) in PODOKRESY.items():
        sub = [r for r in years if a <= r["rok"] <= b2]
        out[name] = {"Q5-Q1": v2.stats([r["spread"] for r in sub]), "Q5-sr": v2.stats([r["vs_avg"] for r in sub])}
    out["caly"] = {"Q5-Q1": v2.stats([r["spread"] for r in years]), "Q5-sr": v2.stats([r["vs_avg"] for r in years])}
    return out


def moc_momentum(uni):
    """Kontrola mocy na szerokim uniwersum: momentum 12-1 + wstrzyknięty efekt (filtr główny), 100 prób na wariant."""
    cal.m.cik_to_ticker = lambda: {c: u["ticker"] for c, u in uni.items()}
    secs = cal.build_cross_sections(True)
    res = {"przekrojow": len(secs), "mediana_spolek": int(np.median([len(s[1]) for s in secs]))}
    sub = {ym: cal.quint_spread(mom, ret) for ym, mom, ret in secs}
    mu, tn, ty, n = cal.summarize(sub)
    res["momentum_caly"] = {"Q5-Q1_pp_mies": round(mu, 3), "t_naiwny": round(tn, 2), "t_roczny": round(ty, 2), "miesiecy": n}
    sec9 = [(ym, mom, ret) for ym, mom, ret in secs if 2009 <= ym[0] <= 2019]
    df = len({ym[0] for ym, _, _ in sec9}) - 1
    prog = mdemod.t_crit_5pct(df)
    res["prog_t_roczny_df"] = [df, prog]
    for delta in (0.0, 0.0025, 0.005, 0.01):
        tn, ty = [], []
        for _ in range(100):
            sp = {ym: cal.quint_spread(cal.RNG.random(len(mom)), ret, delta) for ym, mom, ret in sec9}
            _, a, b, _ = cal.summarize(sp)
            tn.append(a)
            ty.append(b)
        res[f"wykrycia_delta_{delta*100:.2f}pp"] = {"t_naiwny>2": round(float((abs(np.array(tn)) > 2).mean()), 3),
                                                    "t_roczny>t(df)": round(float((abs(np.array(ty)) > prog).mean()), 3)}
    return res


def placebo_bm(panel, n=20):
    """Placebo wycieku: B/M permutowane w przekroju w każdym roku; spread musi być ok. 0."""
    rng = np.random.default_rng(20261215)
    lata = sorted({y for _, (_, b) in panel.items() for y in b})
    out = []
    for _ in range(n):
        nowe = {cik: (d, {}) for cik, (d, b) in panel.items()}
        for y in lata:
            ck = [c for c, (d, b) in panel.items() if y in b]
            vals = rng.permutation([panel[c][1][y] for c in ck])
            for c, v in zip(ck, vals):
                nowe[c][1][y] = float(v)
        st = run_bm(nowe, True)["caly"]["Q5-Q1"]
        if st:
            out.append((st["srednia_mies_pp"], st["t_roczny"], st["prog_t_5pct"]))
    sr = np.array([o[0] for o in out])
    return {"prob": len(out), "srednia_pp": round(float(sr.mean()), 3), "sd_pp": round(float(sr.std(ddof=1)), 3),
            "odsetek_istotnych": round(float(np.mean([(o[1] is not None and o[2] is not None and abs(o[1]) > o[2]) for o in out])), 3)}


def werdykt(res_filtr, prereg_json):
    """Maszynowa ocena kryterium z prereg: ten sam znak (zgodny z kierunkiem) w obu podokresach i całości, t_roczny>t(df),
    boot_p<0,05 (rozstrzygający, >=8 lat), |efekt|>=MDE z prereg. W przeciwnym razie NIEROZSTRZYGNIĘTE."""
    kier = prereg_json["kierunek"]
    mde = prereg_json["mde_pp_mies"]
    s = {k: res_filtr[k]["Q5-Q1"] for k in list(PODOKRESY) + ["caly"]}
    if any(v is None for v in s.values()):
        return {"werdykt": "NIEROZSTRZYGNIĘTE", "powod": "brak danych w podokresie"}
    znaki = all(v["srednia_mies_pp"] * kier > 0 for v in s.values())
    c = s["caly"]
    war = {"ten_sam_znak_zgodny_z_kierunkiem": znaki, "t_roczny_ponad_prog": bool(c["istotne_5pct"]),
           "boot_p_ponizej_0.05": bool(c["boot_p"] is not None and c["boot_p"] < 0.05 and c["boot_rozstrzygajace"]),
           "efekt_ponad_MDE": abs(c["srednia_mies_pp"]) >= mde}
    return {"werdykt": "SPEŁNIA_KRYTERIUM" if all(war.values()) else "NIEROZSTRZYGNIĘTE", "warunki": war,
            "MDE_prereg_pp_mies": mde, "MDE_zmierzone_pp_mies": c["mde_pp_mies_80pct"],
            "moc_wystarczajaca": bool(c["mde_pp_mies_80pct"] is not None and c["mde_pp_mies_80pct"] <= mde)}


def sprawdz_dane():
    brak = [f for y in range(2008, 2025) for f in (f"dei_shares_{y}Q4I.json", f"dei_shares_{y+1}Q1I.json", f"StockholdersEquity_{y}.json")
            if not (CACHE / "sec_frames" / f).exists()]
    if brak:
        sys.exit(f"BRAK DANYCH: {len(brak)} plików ramek, np. {brak[:3]}")


def main():
    if "--print-params" in sys.argv:
        print(json.dumps(PARAMS, ensure_ascii=False))
        return
    if len(sys.argv) < 2:
        sys.exit("wymagany prereg: python3 -I scripts/broad_test.py <data/prereg/...json>")
    gate = prereg_gate.require(sys.argv[1], PARAMS)
    prereg_json = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    sprawdz_dane()
    uni = universe()
    print(f"spółek notowanych (bez finansów) z tickerem: {len(uni)}")
    data = {}
    for cik, u in uni.items():
        d = v2.load_ev(u["ticker"])
        if d:
            data[cik] = d
    print(f"z cenami Yahoo: {len(data)}")
    panel = build_panel(uni, data)
    print(f"spółek z B/M: {len(panel)}")
    if len(panel) < 1000:
        sys.exit(f"ZA MAŁY PANEL ({len(panel)} < 1000): dane niekompletne")
    res = {"bez_filtra": run_bm(panel, False), "filtr_glowny": run_bm(panel, True)}
    res["werdykt_filtr_glowny"] = werdykt(res["filtr_glowny"], prereg_json)
    res["placebo_bm"] = placebo_bm(panel)
    res["moc_momentum"] = moc_momentum(uni)
    meta = {"prereg": gate, "pipeline": pipeline_freeze.load()["wersja"], "parametry": PARAMS}
    (m.ROOT / "data" / "broad_results.json").write_text(json.dumps({"_meta": meta, **res}, ensure_ascii=False, indent=1), encoding="utf-8")
    prereg_gate.sciezka_wyniku(sys.argv[1]).write_text(json.dumps({"_meta": meta, **res}, ensure_ascii=False, indent=1), encoding="utf-8")
    for k in ("bez_filtra", "filtr_glowny"):
        print("==", k, "n po latach:", res[k]["n_po_latach"])
        for per in list(PODOKRESY) + ["caly"]:
            s = res[k][per]["Q5-Q1"]
            if s:
                print(f"  {per}: Q5-Q1 {s['srednia_mies_pp']:+.3f} pp/mies | t_rok {s['t_roczny']} (prog {s['prog_t_5pct']}) | boot_p {s['boot_p']} | MDE {s['mde_pp_mies_80pct']} | lat {s['lat']}")
    print("WERDYKT wg prereg:", json.dumps(res["werdykt_filtr_glowny"], ensure_ascii=False))
    print("placebo B/M:", json.dumps(res["placebo_bm"], ensure_ascii=False))
    print("moc/momentum:", json.dumps(res["moc_momentum"], ensure_ascii=False))


if __name__ == "__main__":
    main()
