"""Testy budowy cech (build_features_6): cena nominalna i dolarowy wolumen przy splitach.
Plik spoza zamrożonego rdzenia (nie w pipeline_freeze.FROZEN). Uruchomienie: python3 -I -m unittest discover -s tests -v
"""
import json
import sys
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import build_features_6 as bf  # noqa: E402


def ts(y, m, d):
    return int(datetime(y, m, d, 13, 30, tzinfo=timezone.utc).timestamp())


def zapisz(katalog, ticker, bary, splity):
    """bary: [(ts, close, volume)], splity: {ts: {date, numerator, denominator}} - format Yahoo chart."""
    dane = {"chart": {"result": [{
        "timestamp": [b[0] for b in bary],
        "indicators": {"quote": [{"close": [b[1] for b in bary], "volume": [b[2] for b in bary]}]},
        "events": {"splits": splity},
    }]}}
    (katalog / f"{ticker}.json").write_text(json.dumps(dane), encoding="utf-8")


class CenaNominalna(unittest.TestCase):
    def setUp(self):
        self._yf = bf.YF
        self._tmp = tempfile.TemporaryDirectory()
        bf.YF = Path(self._tmp.name)

    def tearDown(self):
        bf.YF = self._yf
        self._tmp.cleanup()

    def test_split_pozniejszy_podnosi_cene_do_nominalnej(self):
        # AAPL-podobny przypadek: czerwiec 2020 close skorygowany o split 4:1 z sierpnia 2020
        zapisz(bf.YF, "TST", [(ts(2020, 6, 1), 91.2, 800_000_000)],
               {str(ts(2020, 8, 31)): {"date": ts(2020, 8, 31), "numerator": 4.0, "denominator": 1.0}})
        w = bf.ceny_czerwiec("TST", 2020)
        self.assertAlmostEqual(w["cena_nom"], 364.8, places=6)
        self.assertAlmostEqual(w["cena_adj"], 91.2, places=6)

    def test_split_przed_czerwcem_nie_zmienia_ceny(self):
        zapisz(bf.YF, "TST", [(ts(2020, 6, 1), 50.0, 1_000)],
               {str(ts(2020, 3, 2)): {"date": ts(2020, 3, 2), "numerator": 2.0, "denominator": 1.0}})
        self.assertAlmostEqual(bf.ceny_czerwiec("TST", 2020)["cena_nom"], 50.0, places=6)

    def test_split_30_czerwca_jest_przed_zamknieciem(self):
        # Split 30.06 przed zamknięciem czerwca: close jest już po podziale, nie wolno mnożyć (rozjazd z bm_test_v2 - patrz HANDOFF)
        zapisz(bf.YF, "TST", [(ts(2014, 6, 1), 10.0, 500)],
               {str(ts(2014, 6, 30)): {"date": ts(2014, 6, 30), "numerator": 2.0, "denominator": 1.0}})
        self.assertAlmostEqual(bf.ceny_czerwiec("TST", 2014)["cena_nom"], 10.0, places=6)

    def test_reverse_split_zmniejsza_cene(self):
        zapisz(bf.YF, "TST", [(ts(2021, 6, 1), 2.0, 100)],
               {str(ts(2021, 9, 1)): {"date": ts(2021, 9, 1), "numerator": 1.0, "denominator": 10.0}})
        self.assertAlmostEqual(bf.ceny_czerwiec("TST", 2021)["cena_nom"], 0.2, places=6)

    def test_dolarowy_wolumen_niezalezny_od_splitow(self):
        # close x volume jest taki sam przed i po korekcie (split 4:1: cena x4, wolumen /4 w wartościach nominalnych)
        zapisz(bf.YF, "TST", [(ts(2020, 6, 1), 91.2, 800_000_000)],
               {str(ts(2020, 8, 31)): {"date": ts(2020, 8, 31), "numerator": 4.0, "denominator": 1.0}})
        w = bf.ceny_czerwiec("TST", 2020)
        self.assertAlmostEqual(w["dol_vol"], 91.2 * 800_000_000, places=0)

    def test_brak_pliku_i_brak_czerwca(self):
        self.assertIsNone(bf.ceny_czerwiec("NIEMA", 2020))
        zapisz(bf.YF, "TST", [(ts(2020, 5, 1), 10.0, 1)], {})
        self.assertIsNone(bf.ceny_czerwiec("TST", 2020))


class SplitFactorPoprawka(unittest.TestCase):
    """Poprawka 16.12 w bm_test_v2.split_factor_after: splity PO KOŃCU dnia, nie od jego początku."""

    def setUp(self):
        import bm_test_v2 as v2
        self.f = v2.split_factor_after

    def test_split_30_czerwca_nie_liczony_dla_czerwca(self):
        sp = [(ts(2014, 6, 30), 2.0)]
        self.assertAlmostEqual(self.f(sp, 2014, 6, 30), 1.0)

    def test_split_1_lipca_liczony_dla_czerwca(self):
        sp = [(ts(2014, 7, 1), 2.0)]
        self.assertAlmostEqual(self.f(sp, 2014, 6, 30), 2.0)

    def test_split_29_dnia_nie_liczony_dla_konca_miesiaca(self):
        # miesięczna świeca kończy się 30.06 - split 29.06 jest przed zamknięciem
        sp = [(ts(2014, 6, 29), 3.0)]
        self.assertAlmostEqual(self.f(sp, 2014, 6, 30), 1.0)

    def test_domyslny_koniec_roku(self):
        sp = [(ts(2015, 1, 2), 4.0), (ts(2014, 12, 31), 2.0)]
        self.assertAlmostEqual(self.f(sp, 2014), 4.0)


class KaplanZingales(unittest.TestCase):
    """kz_index: wzór Lamont-Polk-Saa-Requejo; wartość oczekiwana liczona ręcznie w teście (nie przez funkcję)."""

    def setUp(self):
        self.kz = bf.kaplan_zingales

    def test_znana_wartosc(self):
        # CF=(10+5)/100=0,15; Q=(1000+500-400)/1000=1,1; Lev=250/650; Div=2/100; Cash=30/100
        oczek = -1.002 * 0.15 + 0.283 * 1.1 + 3.139 * (250 / 650) - 39.368 * 0.02 - 1.315 * 0.30
        wynik = self.kz(10, 5, 100, 1000, 500, 400, 200, 50, 30, -2)  # dywidenda ujemna w XBRL: bierzemy modu
        self.assertAlmostEqual(wynik, oczek, places=9)

    def test_brak_skladnika_daje_none(self):
        self.assertIsNone(self.kz(10, 5, 100, 1000, 500, 400, 200, None, 30, 2))
        self.assertIsNone(self.kz(10, None, 100, 1000, 500, 400, 200, 50, 30, 2))

    def test_zerowy_ppe_i_ta(self):
        self.assertIsNone(self.kz(10, 5, 0, 1000, 500, 400, 200, 50, 30, 2))
        self.assertIsNone(self.kz(10, 5, 100, 0, 500, 400, 200, 50, 30, 2))

    def test_zadluzenie_zerowe_i_kapital_ujemny(self):
        self.assertIsNone(self.kz(10, 5, 100, 1000, 500, -300, 0, 0, 30, 2))


if __name__ == "__main__":
    unittest.main()
