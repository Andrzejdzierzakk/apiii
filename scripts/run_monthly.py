#!/usr/bin/env python3
"""Miesięczna obserwacja (plan v2, krok E): liczy warianty v5 i v5_cap1B dla ostatniego pełnego miesiąca,
zapisuje wpisy do forward-logu i (bez --dry) commituje i wypycha wyniki.

Użycie:
  python3 -I scripts/run_monthly.py [--fm YYYY-MM] [--dry] [--commit]
  --fm      miesiąc formowania (domyślnie ostatni pełny miesiąc)
  --dry     tylko policzenie rankingów, bez zapisu do forward-logu i bez commitu
  --commit  po zapisie: git add / commit / push wyników (bez tego nic nie jest commitowane)

Definicja (zgodna z preregiem v5_cap1B, id #51): bilans FY2025 (stała, do pierwszych pełnych sprawozdań FY2026),
formowanie = ostatni dzień miesiąca FM, filtr ceny >=5 USD i płynności jak w filters.py.
UWAGA: po zmianie roku bilansu (ok. marca 2027) to jest NOWA definicja i wymaga nowego preregu.
"""
import calendar
import datetime as dt
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
import ranking_v5 as r  # noqa: E402


def ostatni_pelny_miesiac(dzis):
    y, m = (dzis.year, dzis.month - 1) if dzis.month > 1 else (dzis.year - 1, 12)
    return y, m


def main(argv):
    dry, commit = "--dry" in argv, "--commit" in argv
    fm = None
    if "--fm" in argv:
        y, m = argv[argv.index("--fm") + 1].split("-")
        fm = (int(y), int(m))
    fy, fm_m = fm or ostatni_pelny_miesiac(dt.date.today())
    sesja = f"{fy:04d}-{fm_m:02d}-{calendar.monthrange(fy, fm_m)[1]:02d}"
    print(f"formowanie: {sesja} | bilans FY2025 | tryb: {'DRY' if dry else 'zapis'}")
    r.FY, r.FM = fy, fm_m
    r.main(sesja, "0", "v5-fund-resff3")
    r.main(sesja, "1000000000", "v5-cap1B")
    if dry:
        print("dry: pominięto zapis do forward-logu i commit")
        return
    for plik in ("model_v5_fund_resff3_today.json", "model_v5_cap1B_today.json"):
        subprocess.run([sys.executable, "-I", str(ROOT / "scripts" / "forward_log.py"), "save", str(ROOT / "data" / plik)], check=True)
    if commit:
        sc = ["data/model_v5_fund_resff3_today.json", "data/model_v5_cap1B_today.json", "data/forward_log", f"data/ranking_v5-fund-resff3_{sesja}.json", f"data/ranking_v5-cap1B_{sesja}.json"]
        subprocess.run(["git", "add", *sc], cwd=ROOT, check=False)
        subprocess.run(["git", "commit", "-q", "-m", f"Obserwacja miesieczna {sesja}: v5 i v5-cap1B (forward-log, bez kapitalu)\n\nCo-Authored-By: Claude Haiku 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01Bg9rPRYr3kPV9Poa6bt7MF"], cwd=ROOT, check=False)
        subprocess.run(["git", "push", "-q", "-u", "origin", "HEAD:claude/nifty-noether-zabnb5"], cwd=ROOT, check=False)


if __name__ == "__main__":
    main(sys.argv[1:])
