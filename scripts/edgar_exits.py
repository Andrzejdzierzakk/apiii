#!/usr/bin/env python3
"""Luka przeżywalności: spółki z SIC uniwersum (edgar_universe) z raportami 10-K/10-Q/20-F w 2016–2025, dziś nienotowane.
Ślady wyjścia z submissions EDGAR: DEFM14A/S-4/tender (przejęcie), Form 25 (delisting), Form 15 (wyrejestrowanie).
Wynik: data/edgar_wypadle_2016_2026.json."""
import re, json, time, glob, requests
from pathlib import Path
C = Path("data/cache/2026-12-14"); UA = {"User-Agent": "semi-screener research bot admin@example.com"}
ciks = set()
for f in glob.glob(str(C / "edgar_sic_*.xml")):
    ciks |= set(re.findall(r"<cik>(\d+)</cik>", open(f).read()))
u = json.load(open("data/edgar_universe.json")); listed = {str(int(s["cik"])) for s in u["spolki"]}
rest = sorted({str(int(c)) for c in ciks} - listed)
out = []
for c in rest:
    f = C / f"sub_{c}.json"
    if not f.exists():
        r = requests.get(f"https://data.sec.gov/submissions/CIK{int(c):010d}.json", headers=UA, timeout=30); time.sleep(0.12)
        if r.status_code != 200: continue
        f.write_text(r.text)
    d = json.loads(f.read_text()); rec = d["filings"]["recent"]
    per = [(dt, fm) for dt, fm in zip(rec["filingDate"], rec["form"]) if fm in ("10-K", "10-Q", "20-F")]
    act = [dt for dt, fm in per if "2016-01-01" <= dt <= "2025-12-31"]
    if not act: continue
    forms = set(rec["form"])
    out.append({"cik": c, "nazwa": d["name"], "tickery": d.get("tickers"), "ost_raport": max(act),
                "form25": any(x.startswith("25") for x in forms), "form15": any(x.startswith("15") for x in forms),
                "s4_defm14a": bool(forms & {"DEFM14A", "S-4", "SC TO-T", "SC 14D9"})})
json.dump(out, open("data/edgar_wypadle_2016_2026.json", "w"), indent=1, ensure_ascii=False)
print("CIK w SIC:", len(ciks), "nienotowane:", len(rest), "z raportami 2016-25:", len(out))
print("ślady przejęcia (DEFM14A/S-4/tender):", sum(x["s4_defm14a"] for x in out), "Form 25:", sum(x["form25"] for x in out), "Form 15:", sum(x["form15"] for x in out))
print("przykłady:", [x["nazwa"][:25] for x in out[:12]])
