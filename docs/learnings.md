# Wnioski z sesji (techniczne: blokady API, pułapki danych, obejścia)

## 2026-12-15: B/M na 20 latach, pułapki danych
- **Yahoo `adjclose` + liczba akcji z XBRL = zaglądanie w przyszłość.** adjclose jest korygowane o PÓŹNIEJSZE splity. Spółki, które się potem podzieliły (zwycięzcy), mają zaniżoną kapitalizację i trafiają do Q5 (wysokie B/M). Efekt: spread Q5-Q1 +2,0 pp/mies. (t≈3,4) w v1 spadł do +0,06 pp/mies. (t≈0,13) w v2 [PRZETESTOWANE, `scripts/bm_test_20y.py` vs `scripts/bm_test_v2.py`]. Obejście: pobierać z `&events=div%7Csplit`, kapitalizację liczyć w jednostkach akcji z daty bilansu (`scripts/bm_test_v2.py`).
- Kwintyle są rankingiem: winsoryzacja wskaźnika (B/M) nie zmienia przydziału; kontrolować wartości skrajne zwrotów i filtr cena/kapitalizacja.
- Ramki XBRL (`data.sec.gov/api/xbrl/frames/us-gaap/<Tag>/USD/CY<rok>Q4I.json`) działają i dają całą populację filerów w jednym zapytaniu; przed 2009 pokrycie rzadkie (2005: 249, 2007: 871, 2009: 4350 wpisów kapitału) [PRZETESTOWANE].
- Zablokowane/nieużyteczne: `www.sec.gov/files/company_tickers*.json`, `www.sec.gov/Archives/...` (403), Stooq (strona weryfikacji JS), ssrn.com, nber.org, econpapers.repec.org (DNS). `data.sec.gov/submissions/CIK*.json` działa (zwarty zapis: tylko sic/tickers/exchanges), ale ~13 200 CIK z jednego wątku trwa godziny.
- Ceny spółek zdelistowanych: brak w dozwolonych hostach (Yahoo tylko aktywne). Zniknęło z ramek XBRL 4363 z 6379 firm z 2010 do 2025 (część to fuzje) [PRZETESTOWANE]. `scripts/delist_sensitivity.py`: nawet przy k=3, f=1, L=-100% spadek spreadu ≤ ok. 17 pp/rok.
- OpenAlex search bywa 429; WebSearch zwraca tylko tytuły i linki, nie treść stron; cytat musi być sprawdzony programowo (`scripts/verify_quotes.py`).
