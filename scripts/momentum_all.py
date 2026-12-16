#!/usr/bin/env python3
"""Momentum 12-1 na CAŁYM rynku USA notowanym dziś (wszystkie sektory, w tym finanse), filtr główny, 20 lat cen (2005-2026).

Tylko czynniki cenowe (bez fundamentów, więc bez EDGAR-owych ograniczeń). Sygnał: zwrot od t-12 do t-1 (pominięty ostatni miesiąc),
zwrot następnego miesiąca, kwintyle równe wagi, rebalans miesięczny, filtr główny (cena nominalna>=5 USD, płynność>=20. percentyl).
Statystyka decyzyjna: średnie roczne spreadu + bootstrap po latach (boot.py), t Newey-West miesięcznie (12), próg t(df).
OBCIĄŻENIA: przeżywalność (tylko notowane dziś), brak kosztów transakcyjnych, brak spółek spoza USA.
Użycie: python3 -I scripts/momentum_all.py data/prereg/<plik>.json   |   --print-params
"""
import calendar
import json
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bm_test_20y as m  # noqa: E402
import bm_test_v2 as v2  # noqa: E402
import boot as bootmod  # noqa: E402
import broad_test as bt  # noqa: E402
import calibrate_momentum as cal  # noqa: E402
import filters  # noqa: E402
import mde as mdemod  # noqa: E402
import pipeline_freeze  # noqa: E402
import prereg_gate  # noqa: E402

PARAMS = {"test": "momentum_all_us", "sygnal": "zwrot_t-12..t-1_pominiety_ostatni_miesiac", "filtr_glowny": filters.FILTR_GLOWNY,
          "uniwersum": "wszystkie_notowane_dzis_SEC_wlacznie_z_finansami", "okno": "2005-07..2026-11", "min_przekroj": 100,
          "podokresy": ["2005-2012", "2013-2019", "2020-2026"], "statystyka": "srednia_rocznych_spreadow_boot_blok_rok_plus_NW12",
          "placebo": "permutacja_sygnalu_w_przekroju_100", "moc": "wstrzykniecie_0.25_0.5pp_100"}
PODOKRESY = {"2005-2012": (2005, 2012), "2013-2019": (2013, 2019), "2020-2026": (2020, 2026)}
Z = 1.96


def przekroje(data):
    secs = []
    for (y, mo) in cal.months():
        cand = []
        for d in data.values():
            mon = d["mon"]
            a = mon.get(m.next_month(y, mo, -1))
            b = mon.get(m.next_month(y, mo, -12))
            c0, c1 = mon.get((y, mo)), mon.get(m.next_month(y, mo, 1))
            if a and b and c0 and c1 and b[1] > 0 and c0[1] > 0:
                px_nom = c0[0] * v2.split_factor_after(d["splits"], y, mo, calendar.monthrange(y, mo)[1])
                dv = c0[0] * c0[2] if len(c0) > 2 else 0.0
                cand.append((px_nom, dv, (a[1] / b[1] - 1, c1[1] / c0[1] - 1)))
        rows = filters.wybierz(cand)
        if len(rows) >= 100:
            secs.append(((y, mo), np.array([r[0] for r in rows]), np.array([r[1] for r in rows])))
    return secs


def spread_seria(secs, sig_override=None, delta=0.0, rng=None):
    out = []
    for ym, mom, ret in secs:
        s = rng.permutation(mom) if sig_override == "perm" else mom
        if delta:
            rk = np.argsort(np.argsort(s)).astype(float) / (len(s) - 1) - 0.5   # ranga (-0,5..0,5]: spread kwintyli ok. 0,8*delta
            r = ret + delta * rk
        else:
            r = ret
        out.append((ym, cal.quint_spread(s, r)))
    return out


def stat(seria, a, b):
    sub = [(ym, v) for ym, v in seria if a <= ym[0] <= b]
    vals = np.array([v for _, v in sub])
    if len(vals) < 12:
        return None
    mu = vals.mean()
    e = vals - mu
    s = (e * e).sum() / len(e)
    for l in range(1, 13):
        s += 2 * (1 - l / 13) * (e[l:] * e[:-l]).sum() / len(e)
    se = math.sqrt(max(s, 1e-18) / len(e))
    lata = {}
    for ym, v in sub:
        lata.setdefault(ym[0], []).append(v)
    roczne = [float(np.mean(x)) for _, x in sorted(lata.items())]
    bt_ = bootmod.boot_mean(roczne, blok_lat=1)
    return {"srednia_mies_pp": round(mu * 100, 4), "t_NW": round(mu / se, 2), "MDE_pp_mies_80pct": round(mdemod.mde_t(se, max(len(roczne) - 1, 1)) * 100, 4),
            "miesiecy": len(vals), "lat": len(roczne), "boot_p": bt_["p_boot"] if bt_ else None,
            "boot_rozstrzygajace": bt_["rozstrzygajace"] if bt_ else None}


def werdykt(wyn, prereg):
    kier, mde = prereg["kierunek"], prereg["mde_pp_mies"]
    if any(wyn.get(k) is None for k in list(PODOKRESY) + ["caly"]):
        return {"werdykt": "NIEROZSTRZYGNIĘTE", "powod": "brak danych w podokresie"}
    c = wyn["caly"]
    prog = max(Z, mdemod.t_crit_5pct(max(c["lat"] - 1, 1)))
    war = {"ten_sam_znak": bool(all(wyn[k]["srednia_mies_pp"] * kier > 0 for k in list(PODOKRESY) + ["caly"])),
           "t_NW_ponad_prog_klastrow": bool(abs(c["t_NW"]) > prog),
           "boot_p_ponizej_0.05": bool(c["boot_p"] is not None and c["boot_p"] < 0.05 and c["boot_rozstrzygajace"]),
           "efekt_ponad_MDE": bool(abs(c["srednia_mies_pp"]) >= mde)}
    return {"werdykt": "SPEŁNIA_KRYTERIUM" if all(war.values()) else "NIEROZSTRZYGNIĘTE", "warunki": war,
            "prog_t_klastrow": round(prog, 3), "MDE_zmierzone_pp_mies": c["MDE_pp_mies_80pct"], "moc_wystarczajaca": bool(c["MDE_pp_mies_80pct"] <= mde)}


def main():
    if "--print-params" in sys.argv:
        print(json.dumps(PARAMS, ensure_ascii=False))
        return
    if len(sys.argv) < 2:
        sys.exit("wymagany prereg: python3 -I scripts/momentum_all.py <data/prereg/...json>")
    gate = prereg_gate.require(sys.argv[1], PARAMS)
    prereg = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    uni = {c: u for c, u in bt.universe_all().items()}
    data = {c: d for c, u in uni.items() if (d := v2.load_ev(u["ticker"]))}
    print(f"uniwersum (z finansami): {len(uni)} | z cenami: {len(data)}")
    secs = przekroje(data)
    print(f"przekrojów: {len(secs)} | mediana spółek: {int(np.median([len(s[1]) for s in secs]))}")
    seria = spread_seria(secs)
    wyn = {k: stat(seria, a, b) for k, (a, b) in PODOKRESY.items()}
    wyn["caly"] = stat(seria, 2000, 2100)
    rng = np.random.default_rng(20261215)
    plac = [stat(spread_seria(secs, "perm", 0.0, rng), 2000, 2100) for _ in range(100)]
    plac = [p for p in plac if p]
    moc = {}
    for delta in (0.0025, 0.005):
        det = []
        for _ in range(100):
            st = stat(spread_seria(secs, "perm", delta, rng), 2000, 2100)
            if st:
                det.append(abs(st["t_NW"]) > Z)
        moc[f"nachylenie_rangi_{delta*100:.2f}pp_spread_kwintyli_ok_{0.8*delta*100:.2f}pp_LOSOWY_SYGNAL"] = round(float(np.mean(det)), 3)
    res = {"_meta": {"prereg": gate, "pipeline": pipeline_freeze.load()["wersja"], "parametry": PARAMS},
           "wyniki": wyn, "werdykt": werdykt(wyn, prereg),
           "placebo": {"prob": len(plac), "srednia_pp": round(float(np.mean([p["srednia_mies_pp"] for p in plac])), 4),
                       "odsetek_t_ponad_1.96": round(float(np.mean([abs(p["t_NW"]) > Z for p in plac])), 3)},
           "moc_wykrycia_t_NW": moc}
    (m.ROOT / "data" / "momentum_all_results.json").write_text(json.dumps(res, ensure_ascii=False, indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o)), encoding="utf-8")
    prereg_gate.sciezka_wyniku(sys.argv[1]).write_text(json.dumps(res, ensure_ascii=False, indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o)), encoding="utf-8")
    for k, v in wyn.items():
        print(k, v)
    print("WERDYKT:", json.dumps(res["werdykt"], ensure_ascii=False))
    print("placebo:", res["placebo"], "| moc:", moc)


if __name__ == "__main__":
    main()
