"""Koszty netto i próg opłacalności slotu XTB (USD) względem SMH.
Parametry: [CYTOWANE] z Master Report (stawki XTB do potwierdzenia w dniu transakcji) lub [ZAŁOŻENIE].
Model: subkonto USD (FX tylko wejście+wyjście z całości), prowizja 0, spread na każdej transakcji,
podatek 19% od zysku, utrata odroczenia podatku (0,45 pp/rok przy 10 latach, CYTOWANE).
"""
import itertools, json, sys

SPREAD = (0.001, 0.002, 0.003)      # CYTOWANE: 0,10-0,30% (round trip = spread całkowity)
OBROT = (0.5, 1.0, 1.5)             # ZAŁOŻENIE: sprzedaż jako ułamek portfela rocznie (bufor ~0,5)
HORYZONT = (1.0, 3.0)               # lata trzymania slotu (FX amortyzowany)
FX_JEDNOSTRONNY = 0.005             # CYTOWANE: 0,50% wejście i 0,50% wyjście
BELKA = 0.19
UTRATA_ODROCZENIA = 0.0045          # CYTOWANE: 0,45 pp/rok (10 lat)

def koszt_roczny(spread, obrot, horyzont):
    """Koszt brutto jako ułamek portfela rocznie (spread*obrót + FX amortyzowany)."""
    return spread * obrot + 2 * FX_JEDNOSTRONNY / horyzont

def alfa_brutto_wymagana(spread, obrot, horyzont):
    """Alfa brutto vs SMH przy której netto po podatku = 0 (koszty odliczalne)."""
    return koszt_roczny(spread, obrot, horyzont) + UTRATA_ODROCZENIA / (1 - BELKA)

def tabela():
    return [dict(spread=s, obrot=o, horyzont=h, koszt=koszt_roczny(s, o, h),
                 wymagana_alfa_brutto=alfa_brutto_wymagana(s, o, h))
            for s, o, h in itertools.product(SPREAD, OBROT, HORYZONT)]

if __name__ == "__main__":
    t = tabela()
    for r in t:
        print(f"spread {r['spread']*100:.2f}% obrót {r['obrot']:.1f} horyzont {r['horyzont']:.0f}r: "
              f"koszt {r['koszt']*100:.2f}%/r, wymagana alfa brutto {r['wymagana_alfa_brutto']*100:.2f} pp/r")
    json.dump(t, open("data/koszty_netto_tabela.json", "w"), indent=1)
