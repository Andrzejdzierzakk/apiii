#!/usr/bin/env python3
"""Plan egzekucji (sekcja 7 raportu), wszystko liczone w kodzie:
CTLH na XTB, ostatnie daty transakcji (rozliczenie w 2026), sloty z 7 000 USD, transza +10 000 PLN,
blokady limitu 15%, próg 65% semi, wrażliwość USD/PLN +-5%, Belka 19%.

Użycie: python scripts/execution_plan.py --matryca TICKER --makler T1,T2
"""
import argparse
import json
from datetime import date, timedelta
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
BELKA, FX_XTB = 0.19, 0.005
CTLH_MIN_PCT, CTLH_MIN_PLN, TARGET = 0.10, 2000.0, 10526.0

# [ZAŁOŻENIE] kalendarze: dni bez sesji / bez rozrachunku na przełomie 2026/27
US_CLOSED = {date(2026, 12, 25), date(2027, 1, 1)}
EU_TRADE_CLOSED = {date(2026, 12, 24), date(2026, 12, 25), date(2026, 12, 31), date(2027, 1, 1)}  # Xetra
T2_CLOSED = {date(2026, 12, 25), date(2026, 12, 26), date(2027, 1, 1)}  # TARGET2


def add_bd(d, n, closed):
    while n:
        d += timedelta(days=1)
        if d.weekday() < 5 and d not in closed:
            n -= 1
    return d


def last_trade_date(settle_days, trade_closed, settle_closed, year_end=date(2026, 12, 31)):
    d = year_end
    while True:
        if d.weekday() < 5 and d not in trade_closed and add_bd(d, settle_days, settle_closed) <= year_end:
            return d
        d -= timedelta(days=1)


def ctlh(cfg, rate, exclude=()):
    conv = {"PLN": 1.0, "USD": rate["usd"], "EUR": rate["eur"]}
    rows = []
    for p in cfg["pozycje"]:
        if not p["konto"].startswith("XTB"):
            continue
        val = p["wartosc"] * conv[p["waluta_wartosci"]]
        z = p["zysk_niezrealizowany"] * conv[p["waluta_wartosci"]]
        loss = -p["partie_stratne_pln"] if "partie_stratne_pln" in p else max(-z, 0.0)
        if loss <= 0:
            continue
        cost_line = val - z
        mixed = "partie_stratne_pln" in p and abs(p["partie_stratne_pln"] - p["zysk_niezrealizowany"]) > 0.01
        if not mixed:
            pct, pct_tag = loss / cost_line, "PRZETESTOWANE" if p["waluta_wartosci"] == "PLN" else "ZAŁOŻENIE: strata EUR/USD x bieżący kurs NBP, bez kursów historycznych"
            val_loss, val_tag = val, "PRZETESTOWANE"
        else:  # partie mieszane: dolna granica % straty = strata partii stratnych / koszt całej linii
            pct, pct_tag = loss / cost_line, "PRZETESTOWANE jako dolna granica (koszt partii stratnych <= koszt linii)"
            val_loss, val_tag = None, "NIEZWERYFIKOWANE: brak wartości partii stratnych"
        us = p["waluta_notowania"] == "USD"
        ltd = last_trade_date(1, US_CLOSED, US_CLOSED) if us else last_trade_date(2, EU_TRADE_CLOSED, T2_CLOSED)
        ok_pct = pct >= CTLH_MIN_PCT
        ok_val = None if val_loss is None else val_loss >= CTLH_MIN_PLN
        rows.append({"konto": p["konto"], "ticker": p["ticker"], "nazwa": p["nazwa"], "strata_pln": round(loss), "wartosc_pln": round(val),
                     "strata_pct": round(pct * 100, 1), "pct_tag": pct_tag, "wartosc_tag": val_tag,
                     "spelnia_ctlh": (ok_pct and ok_val) if ok_val is not None else ("tak (warunkowo)" if ok_pct else False),
                     "rynek": "USA T+1" if us else "UE T+2", "ostatnia_sesja": str(ltd), "zalecana_z_buforem": str(ltd - timedelta(days=1 if ltd.weekday() > 0 else 3)),
                     "efektywnosc": loss / val, "semi": p["sektor"] == "semi", "mieszane_partie": mixed})
    # odkup tego samego waloru = tylko odroczenie => z koszyka wykluczamy spółki docelowe rotacji
    elig = [r for r in rows if (r["spelnia_ctlh"] is True or r["spelnia_ctlh"] == "tak (warunkowo)") and r["ticker"] not in exclude and not r["mieszane_partie"]]  # FIFO (art. 24 ust. 10 PIT): linie mieszane poza automatem
    elig.sort(key=lambda r: (r["spelnia_ctlh"] is not True, r["mieszane_partie"], -r["efektywnosc"]))  # FIFO: linie mieszane na koniec
    basket, acc = [], 0.0
    for r in elig:
        if acc >= TARGET:
            break
        need = TARGET - acc
        frac = 1.0 if r["strata_pln"] <= need or r["mieszane_partie"] else need / r["strata_pln"]
        basket.append({**r, "udzial_linii": round(frac, 3), "strata_realizowana_pln": round(r["strata_pln"] * frac), "wartosc_zamykana_pln": round(r["wartosc_pln"] * frac) if not r["mieszane_partie"] else None})
        acc += r["strata_pln"] * frac
    extra = [r for r in rows if r["mieszane_partie"] or r["ticker"] in exclude]
    return rows, basket, acc, [{"ticker": r["ticker"], "konto": r["konto"], "strata_pln": r["strata_pln"], "powod": "partie mieszane (FIFO)" if r["mieszane_partie"] else "cel rotacji (odkup = odroczenie)", "ctlh": r["spelnia_ctlh"]} for r in extra]


def fx_table(inv_usd, usd_pln, xtb_fx):
    out = []
    for r in (0.20, 0.10, 0.0, -0.15):
        row = {"zwrot_akcji": f"{r:+.0%}"}
        for f in (-0.05, 0.0, 0.05):
            start = inv_usd * usd_pln
            end = inv_usd * (1 + r) * usd_pln * (1 + f) * (1 - 2 * xtb_fx)
            gross = end - start
            row[f"USDPLN {f:+.0%}"] = round(gross - BELKA * max(gross, 0))
        out.append(row)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--matryca", default="")
    ap.add_argument("--makler", default="")
    a = ap.parse_args()
    cfg = yaml.safe_load((ROOT / "config" / "portfolio.yaml").read_text())
    scr = json.loads((ROOT / "data" / "screen_latest.json").read_text())
    S = cfg["podsumowanie"]
    rate = {"usd": scr["kursy"]["usd"], "eur": scr["kursy"].get("eur", cfg["kursy_bazowe"]["eur_pln"])}
    total = S["wartosc_portfela_pln"]
    semi = S["wartosc_polprzewodnikow_pln"]
    slot_usd = S["wolne_usd"] / S["liczba_slotow_na_7000_usd"]
    slot_pln = slot_usd * rate["usd"]
    expo = scr["portfel"]["ekspozycja_pln"]
    picks = [t for t in ([a.matryca] + a.makler.split(",")) if t]
    rows, basket, acc, extra = ctlh(cfg, rate, set(picks))
    # ekspozycja po zamknięciu koszyka (bez odkupu tych samych walorów)
    expo_after = dict(expo)
    for b in basket:
        if b["wartosc_zamykana_pln"]:
            expo_after[b["ticker"]] = expo_after.get(b["ticker"], 0) - b["wartosc_zamykana_pln"]
    proceeds = sum(b["wartosc_zamykana_pln"] or 0 for b in basket)
    blocks = []
    for t in [r["ticker"] for r in scr["spolki"]]:
        cap = 0.15 * total - expo.get(t, 0)
        cap_after = 0.15 * total - expo_after.get(t, 0)
        blocks.append({"ticker": t, "udzial_pct": round(expo.get(t, 0) / total * 100, 1), "zapas_pln": round(cap), "zapas_po_koszyku_pln": round(cap_after),
                       "zablokowana_1_slot": cap < slot_pln, "zablokowana_2_sloty": cap < 2 * slot_pln})
    prog = S["prog_koncentracji_ai_semi_pct"] / 100
    head = prog * total - semi
    head_new = prog * (total + S["planowana_gotowka_za_2_tyg_pln"]) - semi
    alloc = {
        "slot_usd": slot_usd, "slot_pln": round(slot_pln),
        "zapas_semi_do_65pct_pln": round(head), "zapas_semi_do_65pct_usd": round(head / rate["usd"]),
        "zapas_semi_z_10k_pln": round(head_new), "dodatkowy_zapas_z_10k_pln": round(head_new - head),
        "wariant_A_2_sloty_semi_udzial_pct": round((semi + 2 * slot_pln) / total * 100, 1),
        "wariant_B_semi_do_progu_reszta_poza_semi_usd": {"semi_usd": round(min(head, 2 * slot_pln) / rate["usd"]), "poza_semi_usd": round(S["wolne_usd"] - min(head, 2 * slot_pln) / rate["usd"])},
        "wariant_C_rotacja_koszyka_pln": round(proceeds), "rotacja_zmiana_udzialu_semi_pp": 0.0,
    }
    fx = {}
    for t in picks:
        r = next((x for x in scr["spolki"] if x["ticker"] == t), None)
        eur = t in ("ASM",)
        fx[t] = {"waluta_ryzyka": "EUR/PLN" if eur else ("KRW" if t == "000660.KS" else "USD/PLN"),
                 "tabela_netto_pln_slot": fx_table(slot_usd, rate["usd"], FX_XTB if (eur or t == "000660.KS") else 0.0),
                 "cena": r and r["cena"]}
    out = {"ctlh_linie": rows, "koszyk": basket, "suma_strat_koszyka_pln": round(acc), "tarcza_pln": round(min(acc, TARGET) * BELKA),
           "wplywy_z_koszyka_pln": round(proceeds), "brakuje_do_celu_pln": round(max(TARGET - acc, 0)), "uzupelnienie_opcje": extra, "blokady_15pct": blocks, "alokacja": alloc, "fx": fx,
           "ostatnia_sesja_us": str(last_trade_date(1, US_CLOSED, US_CLOSED)), "ostatnia_sesja_eu": str(last_trade_date(2, EU_TRADE_CLOSED, T2_CLOSED))}
    (ROOT / "data" / "execution_plan.json").write_text(json.dumps(out, indent=1, ensure_ascii=False, default=str))
    print(json.dumps({k: out[k] for k in ("suma_strat_koszyka_pln", "tarcza_pln", "wplywy_z_koszyka_pln", "alokacja", "ostatnia_sesja_us", "ostatnia_sesja_eu")}, ensure_ascii=False, indent=1))
    for r in rows:
        print(f"{r['konto']:8s} {r['ticker']:10s} strata {r['strata_pln']:6d} PLN ({r['strata_pct']:5.1f}%) wart {r['wartosc_pln']:6d} CTLH={r['spelnia_ctlh']} {r['rynek']} ost.sesja {r['ostatnia_sesja']}")
    print("KOSZYK:", [(b["ticker"], b["konto"], b["udzial_linii"], b["strata_realizowana_pln"]) for b in basket])
    print("BLOKADY 1 slot:", [b["ticker"] for b in blocks if b["zablokowana_1_slot"]])


if __name__ == "__main__":
    main()
