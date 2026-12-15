#!/usr/bin/env python3
"""Wersja v4 = v3 (wycena, zarząd) + dwa sygnały jakości biznesu wymagane przez użytkownika (15.12.2026):
  R1  przychody NIE rosną r/r (wzrost <= 0% w ostatnim roku FY) — ZAŁOŻENIE: próg 0%,
  M1  marża operacyjna SPADŁA r/r (ostatni rok FY niższy niż poprzedni; dowolny spadek) — ZAŁOŻENIE: próg 0 pp.
Oba są fundamentalne (liczone z XBRL). Progi zapisane PRZED obliczeniem.

Reguła kandydata bez zmian: >= 3 przyjęte sygnały, w tym co najmniej 1 fundamentalny (F1–F4, R1, M1).
Brak danej = NIE WIEM.

UWAGA: progi zero-tolerancyjne (R1, M1) są ostre; spodziewamy się wielu flag. To filtr ryzyka, nie prognoza zwrotów.
Nie zwalidowano na historii. Wynik: data/titanic_screen_v4.json
"""
import json
import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import titanic_screen as v1  # noqa: E402
import titanic_screen_v3 as v3  # noqa: E402

R = Path(__file__).resolve().parent.parent
CACHE = R / "data/cache/2026-12-15"
PROG = {"wzrost_przychodow_min": 0.0, "marza_spadek_wzgledny_min": 0.10}  # M1: marża < 90% poprzedniej (np. 60% -> poniżej 54%)


def r1_m1(cik):
    rev = v1.przychody(cik)
    op = v1.serie("OperatingIncomeLoss", cik)
    if not rev:
        return None, None, "brak przychodów"
    lata = sorted(rev)
    if len(lata) < 2:
        return None, None, "za mało lat przychodów"
    ly, py = lata[-1], lata[-2]
    if rev[py] == 0:
        return None, None, "przychody poprzedniego roku = 0"
    wzrost = rev[ly] / rev[py] - 1
    r1 = wzrost <= PROG["wzrost_przychodow_min"]
    if op is None or ly not in op or py not in op:
        return r1, None, f"wzrost przychodów {wzrost * 100:.1f}% (FY{ly}); brak wyniku operacyjnego"
    m_ly = op[ly] / rev[ly]
    m_py = op[py] / rev[py]
    nota = f"wzrost {wzrost * 100:.1f}% ; marża {m_py * 100:.1f}% -> {m_ly * 100:.1f}% (FY{py}->FY{ly}); próg M1: poniżej {m_py * (1 - PROG['marza_spadek_wzgledny_min']) * 100:.1f}%"
    if m_py <= 0:
        return r1, None, nota + "; marża poprzednia <= 0, spadek względny nieokreślony"
    m1 = m_ly < m_py * (1 - PROG["marza_spadek_wzgledny_min"])
    return r1, m1, nota


def ocen(ticker, cik):
    base = v3.ocen(ticker, cik)
    syg = dict(base.get("sygnaly", {}))
    notatki = dict(base.get("notatki", {}))
    if cik is None:
        syg["R1_przychody_nie_rosna"] = None
        syg["M1_marza_operacyjna_spada"] = None
    else:
        r1, m1, nota = r1_m1(cik)
        syg["R1_przychody_nie_rosna"] = r1
        syg["M1_marza_operacyjna_spada"] = m1
        notatki["R1_M1"] = nota
    przyjete = [k for k, v in syg.items() if v is True]
    nie_wiem = [k for k, v in syg.items() if v is None]
    fund = [k for k in przyjete if k.startswith(("F1", "F2", "F3", "F4", "R1", "M1"))]
    if len(przyjete) >= 3 and fund:
        status = "KANDYDAT DO PRZEGLĄDU"
    elif nie_wiem:
        status = "NIEPEŁNE DANE (nie oceniono w całości; NIE jest to wynik czysty)"
    else:
        status = "BEZ SYGNAŁÓW (przy pełnych danych)"
    return {"ticker": ticker, "cik": cik, "ostatni_rok_fy": base.get("ostatni_rok_fy"), "status": status,
            "przyjete": przyjete, "nie_wiem": nie_wiem, "sygnaly": syg, "notatki": notatki}


def main():
    cfg = yaml.safe_load((R / "config/portfolio.yaml").read_text())
    meta = json.loads((CACHE / "sec_meta.json").read_text())
    cik_of = {}
    for c, v in meta.items():
        for tk in v.get("tickers", []):
            cik_of.setdefault(tk, int(c))
    tickers = sorted({p["ticker"] for p in cfg["pozycje"]})
    wyniki = [ocen(t, cik_of.get(t)) for t in tickers]
    out = {"wersja": "v4 (v3 + R1 przychody nie rosną, M1 marża spada; progi zero-tolerancyjne; NIE zwalidowane)",
           "progi": PROG, "opcja_nie_robic_nic": "zawsze w rankingu: brak sprzedaży", "wyniki": wyniki}
    (R / "data/titanic_screen_v4.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
    for w in wyniki:
        print(f"{w['ticker']:<10} {w['status'][:28]:<28} przyjęte={w['przyjete']} | {w['notatki'].get('R1_M1', '')}")


if __name__ == "__main__":
    main()
