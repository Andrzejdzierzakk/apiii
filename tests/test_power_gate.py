import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import power_gate  # noqa: E402


class PowerGate(unittest.TestCase):
    def test_kz_13_lat_brak_mocy(self):
        r = power_gate.ocena(0.4, lat=13, sd_rok=3.2)
        self.assertAlmostEqual(r["MDE_pp_mies"], 2.681, places=2)
        self.assertFalse(r["dozwolony"])

    def test_jkp_600_mies_efekt_05_dozwolony(self):
        r = power_gate.ocena(0.5, mies=600, sd=3.2)
        self.assertAlmostEqual(r["MDE_pp_mies"], 0.366, places=2)
        self.assertTrue(r["dozwolony"])

    def test_jkp_600_mies_efekt_03_brak_mocy(self):
        self.assertFalse(power_gate.ocena(0.3, mies=600, sd=3.2)["dozwolony"])

    def test_moc_przy_efekcie_rowna_mde_to_okolo_80(self):
        m = power_gate.ocena(1.0, mies=600, sd=3.2)["MDE_pp_mies"]
        r = power_gate.ocena(m, mies=600, sd=3.2)
        self.assertAlmostEqual(r["moc_przy_efekcie"], 0.8, delta=0.02)

    def test_kod_wyjscia(self):
        self.assertEqual(power_gate.main(["--lat", "13", "--sd-rok", "3.2", "--efekt", "0.4"]), 3)
        self.assertEqual(power_gate.main(["--mies", "600", "--sd", "3.2", "--efekt", "0.5"]), 0)


if __name__ == "__main__":
    unittest.main()
