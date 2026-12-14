#!/usr/bin/env python3
"""Pre-rejestracja czynnika PRZED testem: zapis hipotezy, kierunku i kryterium sukcesu do data/prereg/.
Użycie: python3 scripts/prereg.py <nazwa> "<definicja>" <kierunek +1|-1> "<źródło/literatura>"
Plik nie może być nadpisany; zapisuje hash HEAD, żeby było widać, że powstał przed wynikiem."""
import json
import subprocess
import sys
from datetime import datetime
from pathlib import Path

name, definicja, kierunek, zrodlo = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4]
f = Path(__file__).resolve().parent.parent / "data" / "prereg" / f"{datetime.now():%Y-%m-%d}-{name}.json"
if f.exists():
    sys.exit(f"{f.name} istnieje — pre-rejestracji się nie zmienia; nowa wersja = nowa nazwa (liczy się jako kolejna próba)")
f.parent.mkdir(parents=True, exist_ok=True)
f.write_text(json.dumps({
    "czynnik": name, "definicja": definicja, "kierunek": kierunek, "zrodlo": zrodlo,
    "zapisano": datetime.now().isoformat(timespec="seconds"),
    "git_head": subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip(),
    "kryterium": "Holm p<0.10 (dev 2016–2024, block bootstrap kwartalny) ORAZ ten sam znak po korekcie o betę ORAZ ten sam znak w holdoucie 2025+",
    "proba_nr": len([x for x in f.parent.glob("*.json") if "_wynik" not in x.name]) + 1 + 22,  # +22 czynników testu szerokiego
}, indent=1, ensure_ascii=False))
print("zapisano", f.name)
