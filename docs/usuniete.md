# Usunięte z projektu (17.12.2026)

Odzyskanie: `git log --diff-filter=D --name-only -- scripts/<plik>` → `git checkout <commit>^ -- scripts/<plik>`.

| Plik | Powód |
|---|---|
| `titanic_test.py` | WSTRZYMANY (błąd przeżycia, patrz HANDOFF/raport strategii jakości) |
| `titanic_screen_v2/v3/v4.py` | rankingi archiwalne; zachowano `titanic_screen.py` (v1) do forward-logu |
| `bm_diag_2020.py` | jednorazowa diagnoza, bez odwołań |
| `panic_reversal_v2.py` | czynnik odrzucony, bez odwołań |
| `make_ai_report.py`, `make_broad_report.py`, `make_section9.py` | generatory raportów zastąpione ręcznymi raportami w `reports/`, bez odwołań |

Zachowane celowo: `model_v4_today.py` (używa `forward_log.py`), skrypty kz (dowód #64), `fetch_*` (odtwarzalność danych).
Do decyzji (niezmienione): `ranking_v5`, `gates_and_models`, `model_reliability`, `factor_tests_broad_v2`, `factor_tests_techv3`, `entry_timing`, `sector_timing`, `make_report`.
