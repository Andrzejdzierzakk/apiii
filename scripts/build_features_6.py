#!/usr/bin/env python3
"""BUDOWA CECH (nie test): 6 cech kompozytu JKP na poziomie spółek z ramek XBRL + cen Yahoo.

Wyjście: data/features/firm_year_features.csv  (klucz: cik, fy; formowanie = czerwiec fy+1; cena = koniec czerwca fy+1)
Raport pokrycia: data/features/pokrycie.json

Definicje (przybliżenia JKP na danych XBRL; [ZAŁOŻENIE] wobec Compustat):
  sale_gr1  = S_fy / S_{fy-1} - 1 ; sale_gr3 = S_fy / S_{fy-3} - 1  (wartości z ramek CY)
  ebit_sale = EBIT_fy / S_fy
  sale_me   = S_fy / ME                         ME = cena(czerwiec fy+1) x akcje_fy
  z_score   = Altman Z (1.2 WC/TA + 1.4 RE/TA + 3.3 EBIT/TA + 0.6 ME/TL + 1.0 S/TA), wyższy = lepszy
  o_score   = -Ohlson O (wyższy = mniejsze ryzyko), O wg Ohlsona (1980)
  kz_index  = Kaplan-Zingales (kaplan_zingales), ZBUDOWANY 16.12; pokrycie: patrz pokrycie.json (po #58: 3314 firmo-lat 2010-2022). Surowe: ppe, ltd, dcur (XBRL Q4I); kapitał własny jest w ramkach
              StockholdersEquity_<y>.json; decyzja 16.12: brak DebtCurrent = wiersz bez kz (nie 0); max 2 028 wierszy
  Cena i wolumen: cena_cze = NOMINALNA (close x iloczyn późniejszych splitów); dolar_vol_m = close x volume czerwca
  niq_su    = (NI_q - NI_{q-4}) / sd(NI_{q}-NI_{q-4}, 8 ost. kw.)  (SUE kwartalny, po kw. Q4 wyliczonym)
  saleq_su  = to samo dla przychodów
  ni_inc8q  = liczba wzrostów NI r/r w 8 ostatnich kwartałach
Kwartał Q4 = FY - (Q1+Q2+Q3), tylko gdy wszystkie cztery są w ramkach. Formowanie czerwiec fy+1 widzi kwartały do grudnia fy
(konserwatywnie: bez Q1 fy+1), dane roczne fy (10-K zwykle złożone przed czerwcem fy+1).
Brak danej = pusta komórka (NIE WIEM -> cecha nie liczy się dla spółki).
"""
import csv
import json
import math
import statistics
from datetime import datetime, timezone
from pathlib import Path

R = Path(__file__).resolve().parent.parent
SEC = R / "data/cache/2026-12-15/sec_frames"
YF = R / "data/cache/2026-12-15/yahoo_monthly_ev"
META = json.load(open(R / "data/cache/2026-12-15/sec_meta.json"))
OUT = R / "data/features"
OUT.mkdir(parents=True, exist_ok=True)
LATA = range(2008, 2025)  # fy; formowanie czerwiec fy+1 (do 2025)


def rama(nazwa):
    """{cik: val} dla pierwszego istniejącego pliku ramki; None gdy brak."""
    f = SEC / nazwa
    if not f.exists():
        return None
    out = {}
    for w in json.load(open(f))["data"]:
        out.setdefault(int(w["cik"]), float(w["val"]))
    return out


def div_kz(R0, cik):
    """#58: |dywidendy|. Brak ramki roku -> None (brak danej). Ramka istnieje, spółki w niej nie ma -> 0 (niepłacący)."""
    if not R0["DIV_RAMKA"]:
        return None
    v = R0["DIV"].get(cik)
    return 0.0 if v is None else abs(v)


def przychody(fy, okres):
    for t in ["Revenues", "RevenueFromContractWithCustomerExcludingAssessedTax", "SalesRevenueNet"]:
        r = rama(f"{t}_{okres}.json")
        if r:
            return r
    return None


cache_rocz = {}


def roczne(fy):
    """Słownik wielkości rocznych dla fy."""
    if fy in cache_rocz:
        return cache_rocz[fy]
    d = {}
    d["S"] = przychody(fy, f"CY{fy}") or {}
    d["EBIT"] = rama(f"OperatingIncomeLoss_CY{fy}.json") or {}
    d["NI"] = rama(f"NetIncomeLoss_CY{fy}.json") or {}
    da = rama(f"DepreciationDepletionAndAmortization_CY{fy}.json") or {}
    if not da:
        da = rama(f"DepreciationAndAmortization_CY{fy}.json") or {}
    d["DA"] = da
    d["TA"] = rama(f"Assets_{fy}.json") or {}
    d["CA"] = rama(f"AssetsCurrent_CY{fy}Q4I.json") or {}
    d["CL"] = rama(f"LiabilitiesCurrent_CY{fy}Q4I.json") or {}
    d["TL"] = rama(f"Liabilities_CY{fy}Q4I.json") or {}
    d["RE"] = rama(f"RetainedEarningsAccumulatedDeficit_CY{fy}Q4I.json") or {}
    d["SH"] = rama(f"CommonStockSharesOutstanding_{fy}.json") or {}
    d["PPE"] = rama(f"PropertyPlantAndEquipmentNet_CY{fy}Q4I.json") or {}
    d["LTD"] = rama(f"LongTermDebt_CY{fy}Q4I.json") or {}
    d["DCUR"] = rama(f"DebtCurrent_CY{fy}Q4I.json") or {}
    d["CEQ"] = rama(f"StockholdersEquity_{fy}.json") or {}
    # definicja długu (decyzja a, 16.12): bieżący = DebtCurrent, a gdy brak LongTermDebtCurrent; długoterminowy = LongTermDebtNoncurrent
    d["DCUR_N"] = {**(rama(f"LongTermDebtCurrent_CY{fy}Q4I.json") or {}), **d["DCUR"]}
    d["LTD_N"] = rama(f"LongTermDebtNoncurrent_CY{fy}Q4I.json") or {}  # 17.12 (red-team #56): bez fallbacku do LongTermDebt (suma zawiera część bieżącą)
    d["CASH"] = rama(f"CashAndCashEquivalentsAtCarryingValue_CY{fy}Q4I.json") or {}
    d["DIV"] = rama(f"PaymentsOfDividends_CY{fy}.json") or {}
    d["DIV_RAMKA"] = (SEC / f"PaymentsOfDividends_CY{fy}.json").exists()  # #58: ramka istnieje -> spółka nieobecna = Div 0
    cache_rocz[fy] = d
    return d


def kwartalne_ramki(y):
    """Kwartały y: Q1-Q3 z ramek, Q4 = FY - Q1..Q3 gdy wszystkie są."""
    q = {}
    for t in ["NetIncomeLoss", "Revenues"]:
        for k in (1, 2, 3):
            r = rama(f"{t}_CY{y}Q{k}.json") if t == "NetIncomeLoss" else przychody(y, f"CY{y}Q{k}")
            q[(t, k)] = r or {}
        if t == "NetIncomeLoss":
            fy = rama(f"NetIncomeLoss_CY{y}.json") or {}
        else:
            fy = przychody(y, f"CY{y}") or {}
        q[(t, "FY")] = fy
    return q


def kwart_serie(y):
    """{cik: {kw_index: (NI, S)}} z kwartałami 1..4 roku y; kw_index = 4*y + q."""
    ser = {}
    q = kwartalne_ramki(y)
    for cik in set().union(*[set(q[(t, k)]) for t in ["NetIncomeLoss", "Revenues"] for k in (1, 2, 3)]):
        wiersz = {}
        for k in (1, 2, 3):
            ni = q[("NetIncomeLoss", k)].get(cik)
            s = q[("Revenues", k)].get(cik)
            if ni is not None and s is not None:
                wiersz[4 * y + k] = (ni, s)
        fyni, fys = q[("NetIncomeLoss", "FY")].get(cik), q[("Revenues", "FY")].get(cik)
        if len(wiersz) == 3 and fyni is not None and fys is not None:
            ni_q1_3 = sum(v[0] for v in wiersz.values())
            s_q1_3 = sum(v[1] for v in wiersz.values())
            wiersz[4 * y + 4] = (fyni - ni_q1_3, fys - s_q1_3)
        ser[cik] = wiersz
    return ser


def ceny_czerwiec(ticker, rok):
    """Miesiąc formowania = czerwiec rok. Yahoo 'close' i 'volume' są skorygowane o WSZYSTKIE splity (także późniejsze),
    więc: cena_nom = close x iloczyn stosunków splitów o dacie >= 1 lipca rok (cena jak notowana wtedy, do progu 5 USD);
    dol_vol = close x volume (niezależny od splitów). cena_adj = surowe close. None gdy brak.
    [ZAŁOŻENIE] split w trakcie czerwca nie jest rozdzielany (miesięczna świeca mieszana)."""
    f = YF / f"{ticker}.json"
    if not f.exists():
        return None
    try:
        r = json.load(open(f))["chart"]["result"][0]
        q = r["indicators"]["quote"][0]
    except Exception:
        return None
    odciecie = datetime(rok, 7, 1, tzinfo=timezone.utc).timestamp()
    F = 1.0
    for s in ((r.get("events") or {}).get("splits") or {}).values():
        if (s.get("date") or 0) >= odciecie:
            num, den = float(s.get("numerator") or 0), float(s.get("denominator") or 0)
            if num > 0 and den > 0:
                F *= num / den
    for ts, c, v in zip(r["timestamp"], q["close"], q["volume"]):
        d = datetime.fromtimestamp(ts, tz=timezone.utc)
        if d.year == rok and d.month == 6 and c is not None:
            return {"cena_nom": float(c) * F, "cena_adj": float(c),
                    "dol_vol": float(c) * float(v) if v is not None else None}
    return None


def kaplan_zingales(ni, da, ppe_lag, ta, me, ceq, ltd, dcur, cash, div):
    """Kaplan-Zingales (1997), wersja Lamont-Polk-Saa-Requejo (2001). [ZAŁOŻENIE] wobec JKP: kierunek i mianownik PP&E z roku poprzedniego.
    KZ = -1,002*CF/PPE_lag + 0,283*Q + 3,139*Lev - 39,368*Div/PPE_lag - 1,315*Cash/PPE_lag
    CF = NI + DA; Q = (TA + ME - CEQ)/TA; Lev = D/(D + CEQ), D = LTD + DCUR; Div = |wypłacone dywidendy|.
    Brak któregokolwiek składnika albo PPE_lag <= 0 albo TA <= 0 -> None (wiersz bez kz_index).
    """
    if None in (ni, da, ppe_lag, ta, me, ceq, ltd, dcur, cash, div) or ppe_lag <= 0 or ta <= 0:
        return None
    dl = ltd + dcur
    if dl + ceq <= 0:
        return None
    cf = (ni + da) / ppe_lag
    q = (ta + me - ceq) / ta
    lev = dl / (dl + ceq)
    return -1.002 * cf + 0.283 * q + 3.139 * lev - 39.368 * (abs(div) / ppe_lag) - 1.315 * (cash / ppe_lag)


def su(xs):
    """SUE: ostatnia różnica / odch. std 8 ostatnich różnic r/r."""
    if len(xs) < 9:
        return None
    ost = xs[-8:]
    sd = statistics.pstdev(ost)
    return None if sd == 0 else xs[-1] / sd


def main():
    wiersze = []
    licz = {k: 0 for k in ["sale_gr1", "sale_gr3", "ebit_sale", "sale_me", "z_score", "o_score", "kz_index", "niq_su", "saleq_su", "ni_inc8q", "wszystkie_ceny"]}
    for fy in LATA:
        R0, R1, R2, R3 = roczne(fy), roczne(fy - 1), roczne(fy - 2), roczne(fy - 3)
        # kwartały: do grudnia fy (serie z fy i fy-1 dla lagów r/r)
        kw = {}
        for y in (fy - 3, fy - 2, fy - 1, fy):  # 16 kwartałów: 9 różnic r/r wymaga >=13
            for cik, w in kwart_serie(y).items():
                kw.setdefault(cik, {}).update(w)
        ciki = set(R0["S"]) | set(R0["TA"])
        for cik in ciki:
            meta = META.get(str(cik)) or {}
            tick = (meta.get("tickers") or [None])[0]
            if not tick:
                continue
            cz = ceny_czerwiec(tick, fy + 1)
            p = cz["cena_nom"] if cz else None
            if p is not None:
                licz["wszystkie_ceny"] += 1
            sh = R0["SH"].get(cik)
            me = p * sh if (p and sh) else None
            S = R0["S"].get(cik)
            Sp = R1["S"].get(cik)
            S3 = R3["S"].get(cik)
            EBIT = R0["EBIT"].get(cik)
            TA = R0["TA"].get(cik)
            row = {"cik": cik, "fy": fy, "ticker": tick, "cena_cze": p or "", "cena_adj_cze": cz["cena_adj"] if cz else "",
                   "dolar_vol_m": (cz["dol_vol"] if cz and cz["dol_vol"] is not None else ""), "me": me or "",
                   "ppe": R0["PPE"].get(cik, ""), "ltd": R0["LTD"].get(cik, ""), "dcur": R0["DCUR"].get(cik, "")}
            row["sale_gr1"] = (S / Sp - 1) if (S and Sp and Sp > 0) else ""
            row["sale_gr3"] = (S / S3 - 1) if (S and S3 and S3 > 0) else ""
            row["ebit_sale"] = (EBIT / S) if (EBIT is not None and S and S > 0) else ""
            row["sale_me"] = (S / me) if (S and me and me > 0) else ""
            # Altman Z
            WC = (R0["CA"].get(cik) - R0["CL"].get(cik)) if (cik in R0["CA"] and cik in R0["CL"]) else None
            RE = R0["RE"].get(cik)
            TL = R0["TL"].get(cik)
            if None not in (WC, RE, EBIT, me, TL, S, TA) and TA and TL and TA > 0 and TL > 0:
                z = 1.2 * WC / TA + 1.4 * RE / TA + 3.3 * EBIT / TA + 0.6 * me / TL + 1.0 * S / TA
                row["z_score"] = z
            else:
                row["z_score"] = ""
            # Ohlson O (negowany: wyższy = lepszy)
            NI = R0["NI"].get(cik)
            NIp = R1["NI"].get(cik)
            NIpp = R2["NI"].get(cik)
            DA = R0["DA"].get(cik)
            CL = R0["CL"].get(cik)
            CA = R0["CA"].get(cik)
            if None not in (TA, TL, WC, CL, CA, NI, DA, NIp) and TA > 0 and CA > 0 and TL > 0:
                ffo = NI + DA
                intwo = 1.0 if (NI < 0 and NIp is not None and NIp < 0) else 0.0
                oeneg = 1.0 if TL > TA else 0.0
                chin = (NI - NIp) / (abs(NI) + abs(NIp)) if (abs(NI) + abs(NIp)) > 0 else 0.0
                O = (-1.32 - 0.407 * math.log(TA) + 6.03 * TL / TA - 1.43 * WC / TA + 0.0757 * CL / CA
                     - 1.72 * oeneg - 2.37 * NI / TA - 1.83 * ffo / TL + 0.285 * intwo - 0.521 * chin)
                row["o_score"] = -O
            else:
                row["o_score"] = ""
            kz = kaplan_zingales(NI, DA, R1["PPE"].get(cik), TA, me, R0["CEQ"].get(cik), R0["LTD_N"].get(cik),
                                 R0["DCUR_N"].get(cik), R0["CASH"].get(cik), div_kz(R0, cik))
            row["kz_index"] = "" if kz is None else kz
            # kwartalne SUE: indeks kwartału = 4*fy + q (Q4 fy = 4*fy+4)
            wk = kw.get(cik, {})
            idx = sorted(i for i in wk if i <= 4 * fy + 4)
            if len(idx) >= 12:
                # różnice r/r dla kwartałów z pełną historią (q-4 obecne)
                roznice_ni, roznice_s = [], []
                for i in idx:
                    if (i - 4) in wk:
                        roznice_ni.append((i, wk[i][0] - wk[i - 4][0]))
                        roznice_s.append((i, wk[i][1] - wk[i - 4][1]))
                roznice_ni.sort(); roznice_s.sort()
                if len(roznice_ni) >= 9:
                    xs = [v for _, v in roznice_ni]
                    row["niq_su"] = su(xs) if su(xs) is not None else ""
                    row["ni_inc8q"] = sum(1 for v in xs[-8:] if v > 0)
                else:
                    row["niq_su"] = ""; row["ni_inc8q"] = ""
                if len(roznice_s) >= 9:
                    xs = [v for _, v in roznice_s]
                    row["saleq_su"] = su(xs) if su(xs) is not None else ""
                else:
                    row["saleq_su"] = ""
            else:
                row["niq_su"] = ""; row["saleq_su"] = ""; row["ni_inc8q"] = ""
            for k in licz:
                if k in row and row[k] != "":
                    licz[k] += 1
            wiersze.append(row)
    cols = ["cik", "fy", "ticker", "cena_cze", "cena_adj_cze", "dolar_vol_m", "ppe", "ltd", "dcur", "me", "sale_gr1", "sale_gr3",
            "ebit_sale", "sale_me", "z_score", "o_score", "kz_index", "niq_su", "saleq_su", "ni_inc8q"]
    with open(OUT / "firm_year_features.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        for r in wiersze:
            w.writerow({k: r.get(k, "") for k in cols})
    pokr = {"wierszy_firma_rok": len(wiersze), "pokrycie_niepuste": licz,
            "uwaga": "kz_index zbudowany (wiersze bez DebtCurrent/LTD/PP&E/CEQ/CASH/TA wykluczone; brak ramki dywidend roku = wykluczenie, ramka bez spółki = Div 0; 2010-2022: 3314 firmo-lat, #58); cena_cze = nominalna (close x późniejsze splity); dolar_vol_m = close x volume czerwca"}
    json.dump(pokr, open(OUT / "pokrycie.json", "w"), indent=1)
    print(json.dumps(pokr, indent=1))


if __name__ == "__main__":
    main()
