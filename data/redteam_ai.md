## 9. Red-Team (izolowany audytor, tylko ten raport + portfolio.yaml)
1. **Ranking to pozorna precyzja.** Wagi są „własne, nie z matrycy D4”, a brak danej liczy się jako 25. percentyl. Różnica 7,8 pkt między 8035.T (68,3) a ASM.AS (60,5) ginie w przedziale P10–P90 na 3 m wynoszącym „±40–60 pp”. Scenariusze mają dryf 0 i zależą tylko od σ, więc wynik rankingu w ogóle do nich nie wchodzi [CYTOWANE].
2. **Plan sam stwarza ryzyko GAAR.** S2 kieruje slot 1 w AMAT, a nadwyżka strat obejmuje „AMAT EUR 2306”. To dokładnie przykład „AMAT EUR → AMAT USD” z sekcji pułapek [CYTOWANE].
3. **Ryzyko podwójnego liczenia.** Te 1323 PLN z przeniesienia wymagają przyszłych zysków na XTB. Plan jednocześnie odracza LLY (+13 130 PLN) i przenosi handel do IKE/OKI. Z kolei „step-up LLY” znosi odroczenie 3956 PLN, więc tych efektów nie można sumować [CYTOWANE; wniosek ZAŁOŻENIE].
4. **Spadek semi do 40,8% jest tylko księgowy.** Wpływy z CTLH (45 156 PLN) wracają w AI przez IKE (30 099 PLN) i sloty. Uniwersum to wyłącznie 80 spółek AI, a jedyną alternatywą jest „nic” [CYTOWANE].
5. **Skala.** Tarcza 2000 PLN to 0,86% portfela. P10 na 3 m dla jednego slotu (−41% × 14 462 PLN) to ≈ −5 930 PLN [PRZETESTOWANE arytmetycznie].

### Korekty po Red-Teamie
- Ad 2 [PRZETESTOWANE]: jeśli slot 1 idzie w AMAT, linia AMAT EUR zostaje poza harvestem. Nadwyżka spada wtedy z 6 965 do 4 659 PLN, a tarcza z 1 323 do ≈885 PLN.
- Ad 3 [ZAŁOŻENIE]: przeniesienie straty i step-up LLY wykluczają się — trzeba wybrać jedno. Przeniesienie ma wartość tylko wtedy, gdy w latach 2027–2031 powstaną opodatkowane zyski poza IKE/OKI (np. przyszła realizacja LLY, UNH, AVGO). Tarczę 2026 (2 000 PLN) i odroczenie LLY można sumować. Step-upu z odroczeniem LLY sumować nie można.
- Ad 1 i 5: ranking służy do kolejności weryfikacji H5/H7, nie do szacowania zysku. Wielkość slotu ma uwzględniać P10 ≈ −41% na 3 m.
- Ad 4: wpływy z CTLH nie muszą wracać do AI. W rankingu opcji „nie robić nic” lub instrument spoza AI to pełnoprawne warianty. Udział semi + AI po reinwestycji należy liczyć łącznie (ρ 0,8).
