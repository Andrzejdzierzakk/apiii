import sys, unittest
sys.path.insert(0, "scripts")
import koszty_netto as k

class T(unittest.TestCase):
    def test_zero_kosztow(self):
        self.assertAlmostEqual(k.koszt_roczny(0, 0, 1e9), 0.0, places=6)
    def test_fx_amortyzacja(self):
        self.assertAlmostEqual(k.koszt_roczny(0, 1, 2.0), 0.005)
    def test_prog_rosnie_z_obrotem(self):
        self.assertGreater(k.alfa_brutto_wymagana(0.002, 1.5, 3), k.alfa_brutto_wymagana(0.002, 0.5, 3))
    def test_prog_ponad_utrate_odroczenia(self):
        self.assertGreater(k.alfa_brutto_wymagana(0, 0, 1e9), k.UTRATA_ODROCZENIA)

if __name__ == "__main__":
    unittest.main()
