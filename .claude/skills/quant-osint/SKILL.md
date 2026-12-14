---
name: quant-osint
description: Pogłębiona weryfikacja ilościowa (Beta/Residual Momentum OLS, SUE, opcje/Skew, Lazy Prices SEC Diff) i OSINT ze źródeł pierwotnych (TSMC monthly revenue, CapEx, BIS, Form 144) dla 3–5 finalistów. Użyj automatycznie, gdy użytkownik prosi o pogłębienie analizy kandydatów, OSINT, dane opcyjne, raporty SEC lub dodatkowe potwierdzenie algorytmiczne.
---
Uruchom potwierdzenie Quant + OSINT wyłącznie dla top 3–5 finalistów z najnowszego raportu w `reports/`. Dodatkowy fokus: $ARGUMENTS

Zasada Workaround-First: przy błędzie API/biblioteki przełącz się na alternatywne źródło (`yfinance`, Stooq, SEC EDGAR JSON z nagłówkiem `User-Agent`, komunikaty IR) lub doinstaluj paczkę; brakujące dane oznacz `[NIEZWERYFIKOWANE]`.

1. Uruchom (lub zaktualizuj i uruchom) `scripts/quant_osint_confirm.py` dla finalistów (plus `SMH`, `SPY`): Residual Momentum i Beta (60/120d OLS), SUE (4–8 kw.), opcje (Put/Call OI, IV, Skew dla najbliższych wygasań) oraz Lazy Prices (diff 2 ostatnich 10-Q/10-K z EDGAR). Zapisz `data/quant_confirm_summary.md` (max 80 linii).
2. Odpal równoległych subagentów (sonnet) do OSINT-u ze źródeł pierwotnych: miesięczne przychody TSMC, CapEx hyperscalerów, restrykcje eksportowe BIS/Holandia, Form 144, odejścia kluczowych inżynierów/VP oraz crowding/kalendarz grudniowy.
3. Dopisz/zaktualizuj w najnowszym raporcie sekcję `## 9. Warstwa Quant + OSINT: Macierz Konwikcji` z tabelą (`Spółka | Residual 20d | Opcje/Skew | SEC Diff | OSINT | Werdykt: POTWIERDZA/NEUTRALNE/WETO`) i izolowanym Red-Teamem (subagent opus, max 150 słów).
4. Zacommituj `scripts/`, `data/` i `reports/` na bieżący branch i wypisz zwięzłą Tabelę Konwikcji w czacie.
