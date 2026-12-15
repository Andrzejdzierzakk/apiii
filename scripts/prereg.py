#!/usr/bin/env python3
"""Pre-rejestracja czynnika PRZED testem: zapis hipotezy, kierunku, DOKŁADNEGO kryterium i MDE do data/prereg/.

Użycie:
  python3 scripts/prereg.py <nazwa> "<definicja>" <kierunek +1|-1> "<źródło>" "<kryterium sukcesu>" <MDE_pp_mies> '<parametry JSON>'
  parametry JSON (np. {"filtr":false,"podokresy":["2009-2019","2020-2026"]}) muszą być IDENTYCZNE z parametrami testu (scripts/prereg_gate.py)

Wymagane: kryterium sukcesu (np. 't_roczny>=2,5 w podokresach 2009-2019 i 2020-2026, ten sam znak') i MDE (pp/mies. z scripts/mde.py;
test o MDE wyższym niż spodziewany efekt z literatury jest oznaczany jako NIEROZSTRZYGAJĄCY).
Przed zapisem: sprawdza zamrożony potok (data/pipeline_freeze.json); gdy pliki się zmieniły, odmawia.
Numer próby pochodzi z rejestru data/trial_registry.json. Plik nie może być nadpisany.
"""
import hashlib
import json
import subprocess
import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pipeline_freeze  # noqa: E402
import trial_registry  # noqa: E402

if len(sys.argv) != 8:
    sys.exit(__doc__)
name, definicja, kierunek, zrodlo, kryterium, mde = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4], sys.argv[5], float(sys.argv[6])
parametry = json.loads(sys.argv[7])
ok, powody = pipeline_freeze.check()
if not ok:
    sys.exit("Potok zmieniony po zamrożeniu: " + "; ".join(powody) + ". Zamroź ponownie (scripts/pipeline_freeze.py) po testach.")
root = Path(__file__).resolve().parent.parent
f = root / "data" / "prereg" / f"{datetime.now():%Y-%m-%d}-{name}.json"
if f.exists():
    sys.exit(f"{f.name} istnieje — pre-rejestracji się nie zmienia; nowa wersja = nowa nazwa (liczy się jako kolejna próba)")
f.parent.mkdir(parents=True, exist_ok=True)
nr = trial_registry.next_id()
f.write_text(json.dumps({
    "czynnik": name, "definicja": definicja, "kierunek": kierunek, "zrodlo": zrodlo,
    "zapisano": datetime.now().isoformat(timespec="seconds"),
    "git_head": subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip(),
    "kryterium": kryterium, "mde_pp_mies": mde, "parametry": parametry, "pipeline": pipeline_freeze.load()["wersja"],
    "proba_nr": nr,
}, indent=1, ensure_ascii=False))
trial_registry.register(name, str(f.relative_to(root)), sha256=hashlib.sha256(f.read_bytes()).hexdigest())
print(f"zapisano {f.name} jako próba #{nr}; MDE={mde} pp/mies.")
