# Regresja po poprawce boot.py (pipeline-v24, bootstrap centrowany pod H0)

Przeliczono prereg #43, #44, #46, #47, #48, #49, #50 bez nowych prób (bramka przepuściła). Wyniki: `data/regresja_post_v24/`. Porównanie `boot_p` post_v19 → post_v24 [PRZETESTOWANE].

- Zmiany werdyktów: 0 [PRZETESTOWANE]. Wszystkie p-wartości się zmieniły.
- Przekroczenia progu 0,05 tylko w górę (mniej istotne):
  - bm_v3 filtr_główny, całość Q5−średnia: 0,0400 → 0,0592
  - bm_v3 bez_filtra, całość Q5−średnia: 0,0426 → 0,0508
  - broad46 bez_filtra 2019–2024 Q5−Q1: 0,0324 → 0,0854; Q5−średnia: 0,0204 → 0,0746
- Maks. |Δp|: gpa 0,0176; kompozyt 0,0531; bm_v3 0,0388; broad46 0,1216; fm 0,0416; issuance 0,0477; momentum 0,0683.
- #47 filtr_główny 2008–2018: boot_p 0,0417 (nachylenie −0,701), całość 0,986; MDE zmierzone 1,1995 pp/mies.
- Werdykty z logów: fm47, kompozyt, gpa, momentum, broad46 = NIEROZSTRZYGNIĘTE; issuance i bm43: werdykt w JSON bez zmian.

Wniosek: stary bootstrap zawyżał istotność; żaden dotychczasowy wynik nie zyskał na poprawce.
