---
name: quant-osint
description: Pogłębiona weryfikacja ryzyka i OSINT dla 3–5 finalistów rankingu v3 - rozwodnienie, Form 144, miesięczne przychody (TSMC i dostawcy) jako najświeższy pomiar przychodu r/r, CapEx hyperscalerów, BIS. Użyj automatycznie, gdy użytkownik prosi o pogłębienie analizy kandydatów, OSINT lub dodatkowe potwierdzenie.
---
Finaliści = top 3–5 z `data/model_v3_today.json` po H5. Fokus: $ARGUMENTS

Testy 2016–2026 pokazały BRAK przewagi dla: residual momentum, SUE, jakości marż, momentum, opcji/skew. Te wskaźniki można podać informacyjnie, ale NIE mogą zmieniać werdyktu. Po teście szerokim (14.12.2026) żaden czynnik nie ma potwierdzonej przewagi — OSINT służy do wyłapywania ryzyka i weta, nie do potwierdzania wyboru.

1. `python3 scripts/finalists_extra.py <tickery>` → rozwodnienie (SEC dei shares), rewizje EPS 90 d; `python3 scripts/quant_osint_confirm.py` tylko po Form 144 i Lazy Prices (wynik do osobnego pliku, nie nadpisuj `data/quant_confirm.json`).
2. Równoległe subagenty (sonnet) ze źródeł pierwotnych: miesięczne przychody TSMC/dostawców (trend vs kwartał w modelu), CapEx hyperscalerów (ostatnie 10-Q), restrykcje BIS/Holandia, Form 144 zarządu, odejścia VP.
3. Tabela `Spółka | rev_g model | rev_g świeży (OSINT) | Rozwodnienie | Form 144 | Werdykt: POTWIERDZA / NEUTRALNE / WETO` + Red-Team (max 150 słów). Brak danej = NEUTRALNE z `[NIEZWERYFIKOWANE]`, nigdy POTWIERDZA.
4. Commit `scripts/`, `data/`, `reports/`.
