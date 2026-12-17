# Usunięte z projektu (17.12.2026)

Odzyskanie: `git log --diff-filter=D --name-only -- scripts/<plik>` → `git checkout <commit>^ -- scripts/<plik>`.

| Plik | Powód |
|---|---|
| `titanic_test.py` | WSTRZYMANY (błąd przeżycia, patrz HANDOFF/raport strategii jakości) |
| `titanic_screen_v2/v3/v4.py` | rankingi archiwalne; zachowano `titanic_screen.py` (v1) do forward-logu |
| `bm_diag_2020.py` | jednorazowa diagnoza, bez odwołań |
| `panic_reversal_v2.py` | czynnik odrzucony, bez odwołań |
| `make_ai_report.py`, `make_broad_report.py`, `make_section9.py` | generatory raportów zastąpione ręcznymi raportami w `reports/`, bez odwołań |

| `gates_and_models.py`, `model_reliability.py` (JSON `data/model_reliability.json` zostaje), `factor_tests_broad_v2.py`, `factor_tests_techv3.py`, `entry_timing.py`, `sector_timing.py`, `make_report.py` | starsze testy/modele z przeuczeniem (Holm, 0 czynników), bez odwołań w kodzie |

Zachowane celowo: `ranking_v5.py` (importuje `run_monthly.py`), `model_v4_today.py` (używa `forward_log.py`), skrypty kz (dowód #64), `fetch_*` (odtwarzalność danych).
