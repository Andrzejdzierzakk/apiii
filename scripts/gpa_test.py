#!/usr/bin/env python3
"""Rentowność brutto GP/A (Novy-Marx 2013) na szerokim uniwersum USA bez finansów: Fama-MacBeth na randze, filtr główny.

GP(y) = GrossProfit z ramki rocznej CY{y}; gdy brak: przychód (Revenues | RevenueFromContractWithCustomerExcludingAssessedTax | SalesRevenueNet)
minus koszt (CostOfRevenue | CostOfGoodsAndServicesSold | CostOfGoodsSold). A(y) = Assets z chwili CY{y}Q4I. GP/A tylko dla A>0.
Formowanie wrzesień y+1 (10-K roku obrotowego do czerwca y+1 jest już złożony), trzymanie 12 mies., ranga w przekroju, miesięczne nachylenia, NW(12), bootstrap po latach, werdykt maszynowy
(funkcje z fm_test.py). ZASTRZEŻENIA (w prereg): czynnik wybrany po obejrzeniu RMW Frencha dodatniego w USA 2009-2025 (ten sam okres) => test
zgodności, nie niezależny dowód; gp_ta testowany wcześniej 14.12 na węższym uniwersum; ramki = wartości najnowsze; przeżywalność; brak kosztów.
Użycie: python3 -I scripts/gpa_test.py data/prereg/<plik>.json   |   --print-params
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bm_test_20y as m  # noqa: E402
import bm_test_v2 as v2  # noqa: E402
import broad_test as bt  # noqa: E402
import filters  # noqa: E402
import fm_test as fm  # noqa: E402
import pipeline_freeze  # noqa: E402
import prereg_gate  # noqa: E402

PRZYCHOD = ["Revenues", "RevenueFromContractWithCustomerExcludingAssessedTax", "SalesRevenueNet"]
KOSZT = ["CostOfRevenue", "CostOfGoodsAndServicesSold", "CostOfGoodsSold"]
PARAMS = {"test": "fm_gpa_broad", "cecha": "GP/A: GrossProfit albo przychod-koszt, przez Assets (ramki XBRL)", "filtr_glowny": filters.FILTR_GLOWNY,
          "wykluczenia": "finanse_SIC_6000_6999", "regresor": "ranga_przekroju_(-0.5,0.5]", "zwroty": "adjclose_winsoryzowane_1_99_w_przekroju_miesiaca",
          "nw_lag": fm.NW_LAG, "min_przekroj": fm.MIN_PRZEKROJ, "podokresy_rok_bilansu": list(fm.PODOKRESY),
          "formowanie": "wrzesien_t+1_trzymanie_12_pazdziernik_do_wrzesnia", "straz": "GrossProfit_CY_2009_2024_wymagane", "decyzja": "werdykt_fm_test"}


def oblicz_gpa(gp, przychod, koszt, aktywa):
    """GP/A z fallbackiem: GP, a gdy brak, przychód minus koszt. None, gdy brak danych lub aktywa <= 0."""
    if aktywa is None or aktywa <= 0:
        return None
    if gp is None:
        if przychod is None or koszt is None:
            return None
        gp = przychod - koszt
    return gp / aktywa


def _mapa(nazwa):
    return {int(r["cik"]): r["val"] for r in bt.frame_rows(nazwa)}


def build_panel_gpa(uni, data):
    panel = {}
    for y in range(2008, 2025):
        gp = _mapa(f"GrossProfit_CY{y}.json")
        rev = [_mapa(f"{t}_CY{y}.json") for t in PRZYCHOD]
        cst = [_mapa(f"{t}_CY{y}.json") for t in KOSZT]
        ast = _mapa(f"Assets_{y}.json")
        for cik in data:
            r = next((mp[cik] for mp in rev if cik in mp), None)
            c = next((mp[cik] for mp in cst if cik in mp), None)
            v = oblicz_gpa(gp.get(cik), r, c, ast.get(cik))
            if v is not None:
                panel.setdefault(cik, (data[cik], {}))[1][y] = v
    return panel


def main():
    if "--print-params" in sys.argv:
        print(json.dumps(PARAMS, ensure_ascii=False))
        return
    if len(sys.argv) < 2:
        sys.exit("wymagany prereg: python3 -I scripts/gpa_test.py <data/prereg/...json>")
    gate = prereg_gate.require(sys.argv[1], PARAMS)
    prereg_json = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    brak = [f for y in range(2008, 2025) for f in (f"Assets_{y}.json",) if not (m.CACHE / "sec_frames" / f).exists()]
    brak += [f"GrossProfit_CY{y}.json" for y in range(2009, 2025) if not (m.CACHE / "sec_frames" / f"GrossProfit_CY{y}.json").exists()]
    if brak:
        sys.exit(f"BRAK DANYCH: {brak[:3]}")
    uni = bt.universe()
    data = {cik: d for cik, u in uni.items() if (d := v2.load_ev(u["ticker"]))}
    panel = build_panel_gpa(uni, data)
    print(f"spółek: uniwersum {len(uni)}, z cenami {len(data)}, z GP/A {len(panel)}")
    if len(panel) < 1000:
        sys.exit(f"ZA MAŁY PANEL ({len(panel)} < 1000)")
    res = {}
    for nazwa, filtr in (("bez_filtra", False), ("filtr_glowny", True)):
        przek = fm.przekroje(panel, filtr, form_m=9)
        res[nazwa] = {"n_po_latach": {y: len(przek[y][0]) for y in sorted(przek)}, **fm.wszystkie(fm.szereg(przek))}
        if filtr:
            pg = przek
    res["werdykt_filtr_glowny"] = fm.werdykt(res["filtr_glowny"], prereg_json)
    res["placebo"] = fm.placebo(pg, prereg_json)
    res["przezywalnosc_scenariusze"] = fm.scenariusze_przezywalnosci()
    meta = {"prereg": gate, "pipeline": pipeline_freeze.load()["wersja"], "parametry": PARAMS}
    prereg_gate.sciezka_wyniku(sys.argv[1]).write_text(json.dumps({"_meta": meta, **res}, ensure_ascii=False, indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o)), encoding="utf-8")
    for k in ("bez_filtra", "filtr_glowny"):
        print("==", k, "n po latach:", res[k]["n_po_latach"])
        for per in list(fm.PODOKRESY) + ["caly"]:
            s = res[k][per]
            if s:
                print(f"  {per}: nachylenie {s['srednia_mies_pp']:+.3f} pp/mies | t_NW {s['t_NW']} | boot_p {s['boot_p']} | MDE {s['MDE_pp_mies_80pct']} | lat {s['lat']}")
    print("WERDYKT wg prereg:", json.dumps(res["werdykt_filtr_glowny"], ensure_ascii=False))
    print("placebo:", json.dumps(res["placebo"], ensure_ascii=False))


if __name__ == "__main__":
    main()
