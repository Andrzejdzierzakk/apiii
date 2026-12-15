#!/usr/bin/env python3
"""Jeden rejestr prób: data/trial_registry.json (zamiast stałej +22 w prereg.py).

baza = 37: konserwatywny licznik z CLAUDE.md i reports/2026-12-14-stan-modelu.md; NIE odtwarzalny z plików
(pliki prereg bez *_wynik = 13 + 22 czynniki testu szerokiego = 35; dwie próby różnicy nie mają śladu w plikach) [PRZETESTOWANE na plikach].
Każda NOWA próba (nowy czynnik ALBO nowy wariant tego samego czynnika) dopisuje wpis i zwiększa licznik.
Kalibracje potoku (znany czynnik, placebo) NIE są próbami o przewagę i są liczone osobno.
"""
import json
from datetime import date
from pathlib import Path

REG = Path(__file__).resolve().parent.parent / "data" / "trial_registry.json"


def load():
    return json.loads(REG.read_text(encoding="utf-8"))


def count():
    r = load()
    return r["baza"] + len(r["proby"])


def next_id():
    return count() + 1


def register(nazwa, prereg, uwaga="", sha256=None):
    r = load()
    r["proby"].append({"id": r["baza"] + len(r["proby"]) + 1, "nazwa": nazwa, "data": date.today().isoformat(),
                       "prereg": prereg, "uwaga": uwaga, "sha256": sha256})
    REG.write_text(json.dumps(r, ensure_ascii=False, indent=1), encoding="utf-8")
    return r["proby"][-1]["id"]


if __name__ == "__main__":
    r = load()
    print(f"baza={r['baza']} + nowe={len(r['proby'])} => licznik prób = {count()}; następna = {next_id()}")
    for p in r["proby"]:
        print(f"  #{p['id']} {p['nazwa']} ({p['data']}) {p.get('uwaga','')}")
