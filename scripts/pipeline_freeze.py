#!/usr/bin/env python3
"""Zamrożenie potoku: uruchamia testy jednostkowe, zapisuje sumy SHA-256 plików potoku i HEAD do data/pipeline_freeze.json.

  python3 -I scripts/pipeline_freeze.py          # testy + zapis zamrożenia
  python3 -I scripts/pipeline_freeze.py --check  # weryfikacja (kod wyjścia 1 przy zmianie)

Po zmianie któregokolwiek pliku z FROZEN trzeba przejść testy i zamrozić ponownie (nowa wersja potoku).
Wyniki sprzed zamrożenia (v1, v2 B/M) nie wchodzą do wniosków o przewadze.
"""
import hashlib
import json
import subprocess
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "pipeline_freeze.json"
RDZEN = {"scripts/filters.py", "scripts/boot.py", "scripts/mde.py", "scripts/prereg_gate.py", "scripts/prereg.py",
         "scripts/trial_registry.py", "scripts/pipeline_freeze.py"}
FROZEN = ["scripts/kz_test.py", "scripts/build_features_6.py", "scripts/build_kz_pit.py", "scripts/fetch_companyfacts.py", "scripts/bm_test_20y.py", "scripts/bm_test_v2.py", "scripts/bm_test_v3.py", "scripts/issuance_test.py",
          "scripts/audit_issuance.py", "scripts/calibrate_momentum.py", "scripts/mde.py", "scripts/verify_quotes.py",
          "scripts/trial_registry.py", "scripts/boot.py", "scripts/prereg_gate.py", "scripts/prereg.py", "scripts/deflate.py", "scripts/filters.py", "scripts/broad_test.py", "scripts/fm_test.py", "scripts/momentum_all.py", "scripts/gpa_test.py", "scripts/kompozyt_test.py", "tests/test_pipeline.py"]


def sha(p):
    return hashlib.sha256((ROOT / p).read_bytes()).hexdigest()


def load():
    return json.loads(OUT.read_text(encoding="utf-8"))


def check():
    if not OUT.exists():
        return False, ["brak data/pipeline_freeze.json"]
    fr = load()
    bad = [p for p, h in fr["pliki"].items() if not (ROOT / p).exists() or sha(p) != h]
    return (not bad), [f"zmieniony {p}" for p in bad]


def main():
    if "--check" in sys.argv:
        ok, powody = check()
        print("OK: potok zgodny z zamrożeniem" if ok else "ZMIANA: " + "; ".join(powody))
        sys.exit(0 if ok else 1)
    r = subprocess.run([sys.executable, "-I", "-m", "unittest", "discover", "-s", "tests"], cwd=ROOT, capture_output=True, text=True)
    tail = (r.stderr or r.stdout).strip().splitlines()[-3:]
    print("\n".join(tail))
    if r.returncode != 0:
        sys.exit("testy nie przeszły — brak zamrożenia")
    prev_fr = load() if OUT.exists() else {"wersja": "pipeline-v0"}
    prev = prev_fr["wersja"]
    wersja = f"pipeline-v{int(prev.rsplit('v', 1)[1]) + 1}"
    zgodne = dict(prev_fr.get("zgodne_z", {}))
    if "--zgodna-z" in sys.argv:
        # jawny, audytowalny wyjątek: poprawka awarii BEZ zmiany definicji testu; prereg z wersji X nadal obowiązuje
        poprzednia = sys.argv[sys.argv.index("--zgodna-z") + 1]
        powod = sys.argv[sys.argv.index("--powod") + 1] if "--powod" in sys.argv else ""
        if not powod:
            sys.exit("--zgodna-z wymaga --powod \"...\"")
        zmienione = {p: [prev_fr.get("pliki", {}).get(p), sha(p)] for p in FROZEN if prev_fr.get("pliki", {}).get(p) != sha(p)}
        rdzen = [p for p in zmienione if p in RDZEN]
        if rdzen:
            sys.exit(f"--zgodna-z niedozwolone: zmieniono rdzeń potoku {rdzen}; wymagany nowy prereg")
        zgodne[poprzednia] = {"powod": powod, "od_wersji": wersja, "data": date.today().isoformat(), "zmienione_pliki": zmienione}
    OUT.write_text(json.dumps({
        "wersja": wersja, "data": date.today().isoformat(), "zgodne_z": zgodne,
        "git_head_przed_zamrozeniem": subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True).stdout.strip(),
        "testy": tail[-1] if tail else "", "pliki": {p: sha(p) for p in FROZEN},
    }, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"zamrożono {wersja}: {len(FROZEN)} plików")


if __name__ == "__main__":
    main()
