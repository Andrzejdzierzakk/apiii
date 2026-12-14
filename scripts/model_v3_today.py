#!/usr/bin/env python3
"""Model v3 (po teście bramek 2016–2026): ranking = przychód r/r (najsilniejszy, prosty czynnik; v2 nic nie dodaje),
filtr tylko 'stres finansowy' zamiast bramek jakości: Altman < 1,81 lub dług netto/EBITDA > 3 → wykluczenie
(progi z literatury, nie dopasowane do danych). Reżim głęboki: v2 pokazujemy obok jako 'zakład na odbicie'.
Wejście: data/factor_research.json (dzis), data/ai_scan.json. Wynik: data/model_v3_today.json."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
o = json.loads((ROOT / "data" / "factor_research.json").read_text())["dzis"]
a = {x["ticker"]: x for x in json.loads((ROOT / "data" / "ai_scan.json").read_text())["spolki"]}
rows = []
for x in o["ranking"]:
    t, f = x["t"], a.get(x["t"], {})
    alt, nd = f.get("altman"), f.get("nd_ebitda")
    stres = (alt is not None and alt < 1.81) or (nd is not None and nd > 3)
    rows.append({"t": t, "rev_g": x["rev_g"], "v2": x["v2"], "altman": alt, "nd_ebitda": nd, "stres": stres,
                 "stare_bramki": f.get("bramki"), "segment": f.get("segment")})
ok = sorted([r for r in rows if r["rev_g"] is not None and not r["stres"]], key=lambda r: -r["rev_g"])
for i, r in enumerate(ok, 1):
    r["v3_poz"] = i
res = {"sesja": o["sesja"], "rezim": o["rezim"], "smh_dd": o["smh_dd"], "ranking_v3": ok,
       "wykluczone_stres": [r["t"] for r in rows if r["stres"]], "brak_rev_g": [r["t"] for r in rows if r["rev_g"] is None]}
(ROOT / "data" / "model_v3_today.json").write_text(json.dumps(res, indent=1, ensure_ascii=False))
fin = {"TSM", "AMAT", "CAMT", "CLS", "KLAC", "VRT"}
for r in ok[:15]:
    print(r["v3_poz"], r["t"], round(r["rev_g"], 2), round(r["v2"], 2), r["altman"] and round(r["altman"], 1), r["nd_ebitda"] and round(r["nd_ebitda"], 2), r["stare_bramki"])
print("finaliści:", [(r["v3_poz"], r["t"], round(r["rev_g"], 2)) for r in ok if r["t"] in fin], "z", len(ok))
print("stres:", res["wykluczone_stres"], "brak rev_g:", res["brak_rev_g"])
