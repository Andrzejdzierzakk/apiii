#!/usr/bin/env python3
"""Bramka pre-rejestracji: test może wystartować tylko ze zgodnym, zacommitowanym prereg.

require(prereg_path, parametry, wymagaj_commitu=True) sprawdza:
  1) pola: czynnik, definicja, kierunek, kryterium, mde_pp_mies, parametry, pipeline, proba_nr
  2) pipeline w prereg == aktualna wersja z data/pipeline_freeze.json oraz sumy plików zgodne (pipeline_freeze.check)
  3) parametry testu == parametry zapisane w prereg (dokładnie)
  4) plik prereg jest w git i bez zmian względem HEAD (wymagaj_commitu)
Zwraca {"prereg": ścieżka, "sha256": ..., "proba_nr": ...} do zapisania w wynikach; przy niezgodności: SystemExit z listą powodów.
"""
import hashlib
import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pipeline_freeze  # noqa: E402
import trial_registry  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
def sha_zgodne(rel, sha, reg):
    """True/False gdy rejestr zna sumę dla tego pliku prereg; None gdy brak wpisu lub sumy (starsze wpisy)."""
    for p in reg.get("proby", []):
        if p.get("prereg") == rel and p.get("sha256"):
            return p["sha256"] == sha
    return None


def sciezka_wyniku(prereg_path):
    """Osobny plik wyniku dla każdego prereg (bez nadpisywania wyników innych prób)."""
    out = ROOT / "data" / "results" / (Path(prereg_path).stem + ".json")
    out.parent.mkdir(parents=True, exist_ok=True)
    return out


POLA = ["czynnik", "definicja", "kierunek", "kryterium", "mde_pp_mies", "parametry", "pipeline", "proba_nr"]


def problemy(prereg_path, parametry, wymagaj_commitu=True, freeze=None):
    p = Path(prereg_path)
    pr = []
    if not p.exists():
        return ["brak pliku prereg"]
    d = json.loads(p.read_text(encoding="utf-8"))
    pr += [f"brak pola {k}" for k in POLA if k not in d]
    if pr:
        return pr
    fr = freeze if freeze is not None else (pipeline_freeze.load() if pipeline_freeze.OUT.exists() else {"wersja": None})
    if d["pipeline"] != fr.get("wersja") and d["pipeline"] not in fr.get("zgodne_z", {}):
        pr.append(f"prereg na {d['pipeline']}, potok to {fr.get('wersja')}")
    if freeze is None:
        ok, pow_ = pipeline_freeze.check()
        pr += pow_ if not ok else []
    if d["parametry"] != parametry:
        pr.append(f"parametry testu różnią się od prereg: test={parametry} prereg={d['parametry']}")
    try:
        rel_r = str(p.resolve().relative_to(ROOT))
        z = sha_zgodne(rel_r, hashlib.sha256(p.read_bytes()).hexdigest(), trial_registry.load())
        if z is False:
            pr.append("prereg zmieniony po rejestracji (suma kontrolna niezgodna z rejestrem prób)")
    except ValueError:
        pass
    if wymagaj_commitu:
        rel = str(p.resolve().relative_to(ROOT))
        tracked = subprocess.run(["git", "ls-files", "--error-unmatch", rel], cwd=ROOT, capture_output=True).returncode == 0
        clean = subprocess.run(["git", "diff", "--quiet", "HEAD", "--", rel], cwd=ROOT).returncode == 0
        if not (tracked and clean):
            pr.append("prereg niezacommitowany lub zmieniony względem HEAD (zacommituj przed testem)")
    return pr


def require(prereg_path, parametry, wymagaj_commitu=True):
    pr = problemy(prereg_path, parametry, wymagaj_commitu)
    if pr:
        sys.exit("BRAMKA PREREG: " + "; ".join(pr))
    p = Path(prereg_path)
    d = json.loads(p.read_text(encoding="utf-8"))
    return {"prereg": str(p), "sha256": hashlib.sha256(p.read_bytes()).hexdigest(), "proba_nr": d["proba_nr"]}
