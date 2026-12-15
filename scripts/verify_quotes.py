#!/usr/bin/env python3
"""Weryfikacja dosłowności cytatów z data/candidates/*.json.

Dla każdego unikalnego cytatu szuka pracy w OpenAlex (wyszukiwanie po początku cytatu),
odtwarza abstrakt z inverted index i sprawdza, czy znormalizowany cytat występuje w tekście.

Stopnie dowodu:
  A  – cytat dosłowny w abstrakcie znalezionej pracy (match pełny)
  A* – cytat ręcznie sprawdzony na stronie źródła (wpisany w MANUAL)
  B  – tylko częściowe dopasowanie (pierwsze 60 znaków) albo brak DOI w wyniku
  C  – brak cytatu, cytat nie znaleziony, błąd źródła

Wynik: data/candidates/quote_check_2026-12-15.json oraz podsumowanie na stdout.
Użycie: python3 scripts/verify_quotes.py   (pełny wynik do /tmp/run.log, w czacie tail)
"""
import glob
import json
import re
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CAND_DIR = ROOT / "data" / "candidates"
OUT = CAND_DIR / "quote_check_2026-12-15.json"

# Cytaty sprawdzone ręcznie na stronie FRED (2026-12-15, curl + grep).
MANUAL = {
    "calculated as the spread between 10-Year Treasury Constant Maturity (BC_10YEAR) and 3-Month Treasury",
    "A value of 1 is a recessionary period",
    "The breakeven inflation rate represents a measure of expected inflation derived from 10-Year Treasury",
    "basket of goods and services paid by urban consumers",
}


def source_tier(url, work=None):
    """Jakość źródła, niezależnie od dosłowności cytatu.

    T1 – recenzowany artykuł (journal-article, DOI) lub oficjalne dane (SEC, FRED)
    T2 – preprint / praca robocza uniwersytecka (arXiv, SSRN, NBER, dyplom)
    T3 – książka lub rozdział / przegląd
    T4 – prasa, blog, serwis finansowy, strona firmy
    T5 – YouTube / podcast / social media (bez transkryptu)
    """
    u = (url or "").lower()
    if "youtube.com" in u:
        return "T5"
    if "sec.gov" in u or "fred.stlouisfed.org" in u:
        return "T1-dane"
    if "arxiv.org" in u:
        return "T2"
    if work is not None:
        typ = (work.get("type") or "").lower()
        if typ in ("article", "journal-article"):
            return "T1"
        if typ in ("book", "book-chapter", "review", "reference-entry"):
            return "T3"
        if typ in ("preprint", "dissertation", "posted-content", "other"):
            return "T2"
        if typ:
            return "T3?"
    if u.startswith("https://api.openalex.org"):
        return "T?-sprawdz-typ"
    return "T4?"


def norm(s: str) -> str:
    s = s.replace("‐", "-").replace("‑", "-").replace("–", "-").replace("—", "-")
    s = s.replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"')
    s = re.sub(r"\s+", " ", s).strip().lower()
    return s.strip(" .;:,")


def load_candidates():
    items = []
    for f in sorted(CAND_DIR.glob("2026-12-15-*.json")):
        d = json.loads(f.read_text(encoding="utf-8"))
        rows = d if isinstance(d, list) else d.get("kandydaci", [])
        for r in rows:
            items.append({"plik": f.name, "czynnik": r.get("czynnik"), "cytat": r.get("cytat"),
                          "tag": r.get("tag"), "zrodlo_url": r.get("zrodlo_url")})
    return items


def get_json(url: str, retries: int = 2):
    for attempt in range(retries + 1):
        try:
            with urllib.request.urlopen(url, timeout=30) as r:
                return json.loads(r.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            if e.code == 429 and attempt < retries:
                time.sleep(5 * (attempt + 1))
                continue
            raise
    return None


def abstract_of(work: dict) -> str:
    inv = work.get("abstract_inverted_index") or {}
    if not inv:
        return ""
    size = max(p for poss in inv.values() for p in poss) + 1
    words = [""] * size
    for w, poss in inv.items():
        for p in poss:
            words[p] = w
    return " ".join(words)


def check_quote(quote: str):
    """Zwraca (stopień, dopasowanie, doi) dla jednego cytatu."""
    if quote in MANUAL or any(m.lower() in quote.lower() for m in MANUAL):
        return "A*", "manual_fred", None, "T1-dane"
    q = norm(quote)
    head = " ".join(quote.split()[:10])
    url = ("https://api.openalex.org/works?search=" + urllib.parse.quote(head)
           + "&per-page=5&select=display_name,doi,type,abstract_inverted_index")
    try:
        data = get_json(url)
    except Exception as e:  # sieć / 429 po ponowieniach
        return "C", f"blad:{type(e).__name__}", None, "?"
    time.sleep(1.0)
    best = ("C", "no_match", None, "?")
    for w in (data or {}).get("results", []):
        ab = norm(abstract_of(w))
        if not ab:
            continue
        if q and q in ab:
            return "A", "full_abstract", w.get("doi"), source_tier(url, w)
        if len(q) >= 60 and q[:60] in ab:
            best = ("B", "partial_60", w.get("doi"), source_tier(url, w))
    return best


def main():
    items = load_candidates()
    cache = {}
    results = []
    for it in items:
        quote = it["cytat"]
        if not quote:
            tier = source_tier(it["zrodlo_url"])
            results.append({**it, "stopien": "C", "dopasowanie": "brak_cytatu", "doi": None, "zrodlo_typ": tier})
            continue
        if quote not in cache:
            cache[quote] = check_quote(quote)
        stopien, dop, doi, tier = cache[quote]
        if tier.startswith("T?") or tier == "T4?":
            tier = source_tier(it["zrodlo_url"]) if "youtube" in (it["zrodlo_url"] or "") or "fred" in (it["zrodlo_url"] or "") else tier
        results.append({**it, "stopien": stopien, "dopasowanie": dop, "doi": doi, "zrodlo_typ": tier})

    OUT.write_text(json.dumps(results, ensure_ascii=False, indent=1), encoding="utf-8")
    counts = {}
    for r in results:
        counts[r["stopien"]] = counts.get(r["stopien"], 0) + 1
    print("kandydatów:", len(results), "| unikalnych cytatów sprawdzonych:", len(cache))
    print("stopnie:", counts)
    print("--- stopień A/A* ---")
    for r in results:
        if r["stopien"] in ("A", "A*"):
            print(r["stopien"], "|", r["plik"], "|", r["czynnik"], "|", r["doi"] or r["zrodlo_url"])


if __name__ == "__main__":
    main()
