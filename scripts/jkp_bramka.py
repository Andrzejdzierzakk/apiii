#!/usr/bin/env python3
"""Bramka dowodowa JKP dla kompozytu v2 (plan v2, krok C). KALIBRACJA/prior, nie próba wyboru spółek; nie zwiększa licznika prób.

PLAN (zapisany i zacommitowany PRZED pobraniem nowych cech i przed uruchomieniem; kryteriów nie zmieniać po zobaczeniu wyników):
 - kandydaci (lista z Master Report/literatury, ustalona przed danymi): be_me, gp_at, at_gr1, chcsho_12m, ret_12_1, qmj, op_at, ni_me, ebitda_mev,
   resff3_12_1, prc_highprc_252d, rmax1_21d, fcf_me, ocf_me, f_score, ni_be, ope_be, ret_6_1. Brakujące w JKP nazwy zostają „brak", nie są zastępowane.
 - serie JKP ret (vw_cap, już ze znakiem wg kierunku literatury; poprawność znaku sprawdzana na kontrolach ret_12_1 i be_me w pełnej próbie).
 - SELEKCJA: region world_ex_us, 2005-01..2015-12; kryterium: średnia > 0 i t Newey-West(12) > 3,0.
 - WALIDACJA (cecha musi spełnić WSZYSTKIE): world_ex_us 2016-01..2025-12 średnia > 0; USA 2016-01..2025-12 średnia > 0 (istotności nie wymagamy, raportujemy t);
   pomocniczo developed 2016-2025 średnia > 0 (informacyjnie).
 - Reguła decyzyjna B (zatwierdzona 15.12.2026): do kompozytu v2 tylko cechy, które przeszły SELEKCJĘ i WALIDACJĘ; potrzeba >= 3 cech, inaczej koniec budowy kompozytu v2 (kill-switch b).
 - Posterior (osobny krok): wyłącznie z okresu walidacji (2016-2025), nie z selekcji.
 - Znana wada: 5 cech (be_me, gp_at, at_gr1, chcsho_12m, ret_12_1) widziałem już w pełnej próbie (jkp_check), więc dla nich selekcja nie jest ślepa; oznaczone w wyniku.
Wynik: data/jkp_bramka.json, raport reports/2026-12-15-bramka-jkp-v2.md.
"""
import json
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bm_test_20y as m  # noqa: E402
import fm_test as fm  # noqa: E402

KAND = ["be_me", "gp_at", "at_gr1", "chcsho_12m", "ret_12_1", "qmj", "op_at", "ni_me", "ebitda_mev",
        "resff3_12_1", "prc_highprc_252d", "rmax1_21d", "fcf_me", "ocf_me", "f_score", "ni_be", "ope_be", "ret_6_1"]
JUZ_WIDZIANE = {"be_me", "gp_at", "at_gr1", "chcsho_12m", "ret_12_1"}
DIR = m.CACHE / "jkp"
SEL = ("2005-01-01", "2015-12-31")
WAL = ("2016-01-01", "2025-12-31")
PROG_T = 3.0
MIN_CECH = 3


def seria(region, n):
    f = DIR / f"{region}__{n}.parquet"
    if not f.exists():
        return None
    d = pd.read_parquet(f)
    d["date"] = pd.to_datetime(d["date"])
    return d.set_index("date")["ret"]


def stat(s, okno):
    if s is None:
        return None
    s = s.loc[(s.index >= pd.Timestamp(okno[0])) & (s.index <= pd.Timestamp(okno[1]))].dropna()
    if len(s) < 60:
        return None
    st = fm.nw(s.values)
    return {"miesiecy": int(st["T"]), "srednia_pct_mies": round(float(st["srednia"]) * 100, 3), "t_NW": round(float(st["t"]), 2)}


def ocena(n):
    wx, us, dv = seria("world_ex_us", n), seria("usa", n), seria("developed", n)
    sel, wal_wx, wal_us, wal_dv = stat(wx, SEL), stat(wx, WAL), stat(us, WAL), stat(dv, WAL)
    r = {"cecha": n, "juz_widziane": n in JUZ_WIDZIANE, "selekcja_world_ex_us": sel, "walidacja_world_ex_us": wal_wx,
         "walidacja_usa": wal_us, "walidacja_developed_info": wal_dv, "usa_2005_2015_info": stat(us, SEL)}
    if sel is None or wal_wx is None or wal_us is None:
        r["wynik"] = "brak danych"
        return r
    r["przeszla_selekcje"] = bool(sel["srednia_pct_mies"] > 0 and sel["t_NW"] > PROG_T)
    r["przeszla_walidacje"] = bool(wal_wx["srednia_pct_mies"] > 0 and wal_us["srednia_pct_mies"] > 0)
    r["wynik"] = "DOPUSZCZONA" if (r["przeszla_selekcje"] and r["przeszla_walidacje"]) else "ODRZUCONA"
    return r


def main():
    wyn = [ocena(n) for n in KAND]
    dop = [r["cecha"] for r in wyn if r["wynik"] == "DOPUSZCZONA"]
    out = {"kryteria": {"selekcja": SEL, "walidacja": WAL, "prog_t": PROG_T, "min_cech": MIN_CECH}, "cechy": wyn, "dopuszczone": dop,
           "decyzja_B": "kompozyt v2 mozliwy" if len(dop) >= MIN_CECH else "KILL (b): za malo cech, koniec budowy kompozytu v2"}
    (m.ROOT / "data" / "jkp_bramka.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    for r in wyn:
        s, w, u = r.get("selekcja_world_ex_us"), r.get("walidacja_world_ex_us"), r.get("walidacja_usa")
        f = lambda x: f"{x['srednia_pct_mies']:+.2f}% t={x['t_NW']}" if x else "brak"
        print(f"{r['cecha']:17s} {r['wynik']:12s} sel {f(s)} | wal_wx {f(w)} | wal_usa {f(u)}" + (" [widziane]" if r['juz_widziane'] else ""))
    print("dopuszczone:", dop, "|", out["decyzja_B"])


if __name__ == "__main__":
    main()
