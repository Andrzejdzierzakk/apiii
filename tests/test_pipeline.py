"""Testy jednostkowe zamrożonego potoku: znane wyniki, znaki, skale, odporność na splity.
Uruchomienie: python3 -I -m unittest discover -s tests -v
"""
import sys
import unittest
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import audit_issuance as au  # noqa: E402
import bm_test_20y as m  # noqa: E402
import bm_test_v2 as v2  # noqa: E402
import bm_test_v3 as v3  # noqa: E402
import calibrate_momentum as cal  # noqa: E402
import mde  # noqa: E402


def ts(s):
    return int(datetime.strptime(s, "%Y-%m-%d").replace(tzinfo=timezone.utc).timestamp())


class SplitFactor(unittest.TestCase):
    def test_brak_splitow(self):
        self.assertEqual(v2.split_factor_after([], 2020), 1.0)

    def test_tylko_splity_po_dacie(self):
        splits = [(ts("2019-06-01"), 2.0), (ts("2021-08-01"), 4.0)]
        self.assertEqual(v2.split_factor_after(splits, 2020), 4.0)   # po 31.12.2020 tylko 4:1
        self.assertEqual(v2.split_factor_after(splits, 2018), 8.0)   # po 31.12.2018 oba
        self.assertEqual(v2.split_factor_after(splits, 2022), 1.0)


class Kwintyle(unittest.TestCase):
    def test_kwintyle_znana_kolejnosc(self):
        vals = [(float(i), float(i)) for i in range(50)]  # sygnał = zwrot
        q = m.quintile_stats(vals)
        self.assertEqual(len(q), 5)
        self.assertTrue(all(q[i] < q[i + 1] for i in range(4)))
        self.assertAlmostEqual(q[0], 4.5)   # średnia 0..9
        self.assertAlmostEqual(q[4], 44.5)  # średnia 40..49

    def test_za_mala_probka(self):
        self.assertIsNone(m.quintile_stats([(1.0, 1.0)] * 10))


class Statystyki(unittest.TestCase):
    def test_srednia_i_t(self):
        series = [[0.01] * 12, [0.03] * 12]
        s = v2.stats(series)
        self.assertAlmostEqual(s["srednia_mies_pp"], 2.0, places=3)
        self.assertEqual(s["lat"], 2)

    def test_za_malo_danych(self):
        self.assertIsNone(v2.stats([[0.01, 0.02]]))


class Issuance(unittest.TestCase):
    def test_znany_blad_starej_heurystyki(self):
        # split 4:1 bez emisji: r=4 -> stara heurystyka daje +100% (błąd), prawda = 0
        self.assertAlmostEqual(au.heur(4.0), 1.0)
        self.assertAlmostEqual(4.0 / 4.0 - 1, 0.0)

    def test_split_2_do_1_dziala(self):
        self.assertAlmostEqual(au.heur(2.0), 0.0)
        self.assertAlmostEqual(au.heur(10.0), 0.0)


class KapitalizacjaV3(unittest.TestCase):
    def test_bm_niezalezne_od_pozniejszego_splitu(self):
        # bilans 31.12.2020: kapitał 100; okładka 10.02.2021: 10 akcji; cena z dnia okładki 20 USD (nominalna)
        # później split 2:1 (sierpień 2021) => Yahoo close w lutym 2021 = 10 (skorygowany)
        eq_rows = [{"end": "2020-12-31", "val": 100.0, "form": "10-K", "filed": "2021-02-10"}]
        sh_rows = [{"end": "2021-02-10", "val": 10}]
        d = {"mon": {(2021, 2): (10.0, 10.0)}, "splits": [(ts("2021-08-01"), 2.0)]}
        out = v3.bm_by_year(eq_rows, sh_rows, d)
        bm, mcap = out[2020]
        self.assertAlmostEqual(mcap, 200.0)   # 20 USD * 10 akcji
        self.assertAlmostEqual(bm, 0.5)

    def test_bm_ten_sam_bez_splitu(self):
        eq_rows = [{"end": "2020-12-31", "val": 100.0, "form": "10-K", "filed": "2021-02-10"}]
        sh_rows = [{"end": "2021-02-10", "val": 10}]
        d = {"mon": {(2021, 2): (20.0, 20.0)}, "splits": []}
        self.assertAlmostEqual(v3.bm_by_year(eq_rows, sh_rows, d)[2020][0], 0.5)


class Kalibracja(unittest.TestCase):
    def test_wstrzykniety_efekt_ma_dodatni_znak(self):
        rng = np.random.default_rng(1)
        s = np.mean([cal.quint_spread(rng.random(500), rng.normal(0, 0.05, 500), delta=0.02) for _ in range(300)])
        self.assertGreater(s, 0.015)   # spodziewane ~0.02
        self.assertLess(s, 0.025)

    def test_placebo_blisko_zera(self):
        rng = np.random.default_rng(2)
        s = [cal.quint_spread(rng.random(500), rng.normal(0, 0.05, 500)) for _ in range(500)]
        self.assertLess(abs(np.mean(s)), 0.005)


class MDE(unittest.TestCase):
    def test_znana_wartosc(self):
        # (1.96+0.8416)*sd/sqrt(n): sd=4, n=100 => 2.8016*4/10 = 1.1206
        self.assertAlmostEqual(mde.mde_pp(4.0, 100), 1.1206, places=3)

    def test_maleje_z_n(self):
        self.assertGreater(mde.mde_pp(4.0, 50), mde.mde_pp(4.0, 200))



class ProgiT(unittest.TestCase):
    def test_znane_progi(self):
        self.assertAlmostEqual(mde.t_crit_5pct(10), 2.228, places=3)
        self.assertAlmostEqual(mde.t_crit_5pct(4), 2.776, places=3)
        self.assertGreater(mde.t_crit_5pct(4), mde.t_crit_5pct(10))
        self.assertAlmostEqual(mde.t_crit_5pct(500), 1.96)

    def test_stats_ma_prog_i_mde(self):
        s = v2.stats([[0.01, 0.02, 0.0, 0.03] * 3, [0.0, 0.01, 0.02, 0.01] * 3, [0.03, 0.0, 0.01, 0.02] * 3])
        self.assertIn("prog_t_5pct", s)
        self.assertIn("mde_pp_mies_80pct", s)
        self.assertAlmostEqual(s["prog_t_5pct"], 4.303, places=3)  # df=2

    def test_v3_wybiera_najwczesniej_zlozony_kapital(self):
        eq_rows = [{"end": "2020-12-31", "val": 150.0, "form": "10-K", "filed": "2022-02-10"},   # późniejsza restatement
                   {"end": "2020-12-31", "val": 100.0, "form": "10-K", "filed": "2021-02-10"}]
        sh_rows = [{"end": "2021-02-10", "val": 10}]
        d = {"mon": {(2021, 2): (20.0, 20.0)}, "splits": []}
        self.assertAlmostEqual(v3.bm_by_year(eq_rows, sh_rows, d)[2020][0], 0.5)  # 100/200, nie 150/200


import boot  # noqa: E402
import prereg_gate  # noqa: E402


class Bootstrap(unittest.TestCase):
    def test_silny_efekt_p_male(self):
        y = [0.02, 0.03, 0.025, 0.04, 0.015, 0.03, 0.02, 0.035, 0.028, 0.022]
        r = boot.boot_mean(y)
        self.assertLess(r["p_boot"], 0.05)
        self.assertTrue(r["rozstrzygajace"])
        self.assertGreater(r["ci95"][0], 0)

    def test_szum_p_duze(self):
        y = [0.02, -0.03, 0.01, -0.02, 0.03, -0.01, 0.0, -0.02, 0.02, -0.01]
        r = boot.boot_mean(y)
        self.assertGreater(r["p_boot"], 0.3)
        self.assertLess(r["ci95"][0], 0)
        self.assertGreater(r["ci95"][1], 0)

    def test_powtarzalnosc(self):
        y = [0.01, 0.02, -0.01, 0.03, 0.0, 0.015, -0.005, 0.02]
        self.assertEqual(boot.boot_mean(y), boot.boot_mean(y))

    def test_malo_lat_nierozstrzygajace(self):
        self.assertFalse(boot.boot_mean([0.01, 0.02, 0.03, 0.04, 0.05])["rozstrzygajace"])

    def test_za_malo_danych(self):
        self.assertIsNone(boot.boot_mean([0.01, 0.02]))


class BramkaPrereg(unittest.TestCase):
    base = {"czynnik": "x", "definicja": "d", "kierunek": 1, "kryterium": "k", "mde_pp_mies": 1.0,
            "parametry": {"filtr": False}, "pipeline": "pipeline-v9", "proba_nr": 42}

    def _plik(self, d):
        import json
        import tempfile
        f = Path(tempfile.mkdtemp()) / "p.json"
        f.write_text(json.dumps(d))
        return f

    def test_zgodny(self):
        f = self._plik(self.base)
        self.assertEqual(prereg_gate.problemy(f, {"filtr": False}, wymagaj_commitu=False, freeze={"wersja": "pipeline-v9"}), [])

    def test_inne_parametry(self):
        f = self._plik(self.base)
        pr = prereg_gate.problemy(f, {"filtr": True}, wymagaj_commitu=False, freeze={"wersja": "pipeline-v9"})
        self.assertTrue(any("parametry" in x for x in pr))

    def test_inna_wersja_potoku(self):
        f = self._plik(self.base)
        pr = prereg_gate.problemy(f, {"filtr": False}, wymagaj_commitu=False, freeze={"wersja": "pipeline-v10"})
        self.assertTrue(any("potok" in x for x in pr))

    def test_brak_pola(self):
        d = dict(self.base)
        del d["mde_pp_mies"]
        pr = prereg_gate.problemy(self._plik(d), {"filtr": False}, wymagaj_commitu=False, freeze={"wersja": "pipeline-v9"})
        self.assertTrue(any("mde_pp_mies" in x for x in pr))

    def test_brak_pliku(self):
        self.assertEqual(prereg_gate.problemy("/tmp/nie_ma_takiego.json", {}, wymagaj_commitu=False), ["brak pliku prereg"])


import json  # noqa: E402
import math  # noqa: E402
import deflate  # noqa: E402


def _t_dwustronny_ogon(df, x, n=20000):
    """P(|T|>x) przez całkowanie numeryczne gęstości t (Simpson) — niezależnie od tablicy w mde.py."""
    c = math.gamma((df + 1) / 2) / (math.sqrt(df * math.pi) * math.gamma(df / 2))
    pdf = lambda t: c * (1 + t * t / df) ** (-(df + 1) / 2)
    h = x / n
    s = pdf(0) + pdf(x) + sum((4 if i % 2 else 2) * pdf(i * h) for i in range(1, n))
    return 1 - 2 * s * h / 3


class ProgiTNiezaleznie(unittest.TestCase):
    def test_tablica_zgodna_z_calkowaniem(self):
        for df in (1, 2, 4, 10, 20, 30, 60):
            self.assertAlmostEqual(_t_dwustronny_ogon(df, mde.T5[df]), 0.05, delta=0.002, msg=f"df={df}")


class MDERoczny(unittest.TestCase):
    def test_znana_wartosc(self):
        # df=9 -> 2.262; z_power=0.8416; sd=2, n=10: (2.262+0.8416)*2/sqrt(10)=1.9629
        self.assertAlmostEqual(mde.mde_roczny(2.0, 10), 1.9629, places=3)

    def test_rosnie_z_sd_maleje_z_n(self):
        self.assertGreater(mde.mde_roczny(3.0, 10), mde.mde_roczny(2.0, 10))
        self.assertGreater(mde.mde_roczny(2.0, 8), mde.mde_roczny(2.0, 20))


class DeflatedSharpe(unittest.TestCase):
    def test_brak_selekcji(self):
        self.assertEqual(deflate.emax(0.3, 1), 0.0)

    def test_rosnie_z_liczba_prob(self):
        self.assertLess(deflate.emax(0.3, 10), deflate.emax(0.3, 100))

    def test_znana_wartosc(self):
        self.assertAlmostEqual(deflate.emax(0.267, 41), 0.587, places=2)

    def test_dsr_w_zakresie_i_znak(self):
        d = deflate.deflate(2.0, 120, 41)
        self.assertTrue(0.0 <= d["DSR_prawdopodobienstwo"] <= 1.0)
        self.assertLess(deflate.deflate(-1.0, 120, 41)["DSR_prawdopodobienstwo"], d["DSR_prawdopodobienstwo"])

    def test_wiersze_z_plikow(self):
        import tempfile
        d = Path(tempfile.mkdtemp())
        st = lambda t, n: {"t_naiwny": t, "miesiecy": n}
        (d / "bm_v3_results.json").write_text(json.dumps({"filtr_glowny": {"caly": {"Q5-Q1": st(1.0, 180)}, "2020-2026": {"Q5-Q1": st(2.0, 60)}}}))
        (d / "issuance_results.json").write_text(json.dumps({"prawda_glowny": {"caly": {"Q1-Q5": st(-0.5, 180)}}}))
        (d / "calibration_momentum.json").write_text(json.dumps({"momentum": {"cały": st(0.6, 251)}}))
        w = deflate.wiersze(d)
        self.assertEqual(sorted(w.values()), sorted([(1.0, 180), (2.0, 60), (-0.5, 180), (0.6, 251)]))


class RejestrProb(unittest.TestCase):
    def test_numeracja_ciagla_i_licznik(self):
        reg = json.loads((ROOT / "data" / "trial_registry.json").read_text(encoding="utf-8"))
        ids = [p["id"] for p in reg["proby"]]
        self.assertEqual(ids, list(range(reg["baza"] + 1, reg["baza"] + 1 + len(ids))))
        self.assertGreaterEqual(reg["baza"] + len(ids), 42)   # nigdy poniżej stanu z 15.12.2026


import filters  # noqa: E402


class FiltrGlowny(unittest.TestCase):
    def test_cena_potem_plynnosc(self):
        # 10 akcji: ceny 1..10, wolumeny rosnące; cena>=5 zostawia 6 (5..10); 20. percentyl wolumenu tych 6 odcina najmniej płynną
        kand = [(float(i), float(i * 100), i) for i in range(1, 11)]
        wyb = filters.wybierz(kand)
        self.assertNotIn(1, wyb)
        self.assertNotIn(4, wyb)    # cena < 5
        self.assertNotIn(5, wyb)    # najniższy dolarowy wolumen wśród cen >=5 (poniżej 20. percentyla)
        self.assertIn(10, wyb)

    def test_pusty_wynik_gdy_wszystko_tanie(self):
        self.assertEqual(filters.wybierz([(1.0, 100.0, 1), (4.9, 100.0, 2)]), [])

    def test_prog_dokladnie_5(self):
        self.assertIn(7, filters.wybierz([(5.0, 10.0, 7), (50.0, 10.0, 8), (60.0, 10.0, 9)]))

    def test_load_ev_ma_wolumen_trzeci(self):
        import tempfile
        d = Path(tempfile.mkdtemp())
        f = d / "ZZZ.json"
        f.write_text(json.dumps({"chart": {"result": [{"timestamp": [1609459200], "indicators": {
            "quote": [{"close": [10.0], "volume": [1234.0]}], "adjclose": [{"adjclose": [9.5]}]}}]}}))
        old = v2.EV_DIR
        v2.EV_DIR = d
        try:
            r = v2.load_ev("ZZZ")
        finally:
            v2.EV_DIR = old
        self.assertEqual(list(r["mon"].values())[0], (10.0, 9.5, 1234.0))


import broad_test  # noqa: E402


class SzerokiTest(unittest.TestCase):
    def _panel(self, n=200, cena=20.0, wolumen=1e6):
        panel = {}
        for i in range(n):
            bm = (i + 1) / n
            mon = {}
            p = cena
            ym = (2011, 6)
            for k in range(13):
                mon[ym] = (p, p, wolumen)
                p *= 1 + 0.02 * bm   # wyższe B/M => wyższy zwrot miesięczny
                ym = m.next_month(ym[0], ym[1], 1)
            panel[i] = ({"mon": mon, "splits": []}, {2010: bm})
        return panel

    def test_zakodowany_efekt_odzyskany(self):
        r = broad_test.run_bm(self._panel(), True)
        self.assertEqual(r["n_po_latach"], {2010: 200})
        self.assertGreater(r["caly"]["Q5-Q1"]["srednia_mies_pp"], 0.8)   # ok. 0,02*(0,9-0,1)=1,6 pp

    def test_filtr_odcina_tanie_akcje(self):
        r = broad_test.run_bm(self._panel(cena=2.0), True)
        self.assertEqual(r["n_po_latach"], {})   # wszystko <5 USD => brak przekroju
        self.assertEqual(broad_test.run_bm(self._panel(cena=2.0), False)["n_po_latach"], {2010: 200})

    def test_za_maly_przekroj_pomijany(self):
        self.assertEqual(broad_test.run_bm(self._panel(n=50), False)["n_po_latach"], {})


class WerdyktMaszynowy(unittest.TestCase):
    def _s(self, mean, boot_p=0.01, istotne=True, rozstrz=True, mde=1.0):
        return {"Q5-Q1": {"srednia_mies_pp": mean, "istotne_5pct": istotne, "boot_p": boot_p, "boot_rozstrzygajace": rozstrz,
                          "mde_pp_mies_80pct": mde}}

    def test_spelnia(self):
        r = {"2008-2018": self._s(1.5), "2019-2024": self._s(1.2), "caly": self._s(1.4)}
        self.assertEqual(broad_test.werdykt(r, {"kierunek": 1, "mde_pp_mies": 1.0})["werdykt"], "SPEŁNIA_KRYTERIUM")

    def test_rozne_znaki_nierozstrzygniete(self):
        r = {"2008-2018": self._s(1.5), "2019-2024": self._s(-0.2), "caly": self._s(1.4)}
        self.assertEqual(broad_test.werdykt(r, {"kierunek": 1, "mde_pp_mies": 1.0})["werdykt"], "NIEROZSTRZYGNIĘTE")

    def test_efekt_ponizej_mde(self):
        r = {"2008-2018": self._s(0.5), "2019-2024": self._s(0.6), "caly": self._s(0.55)}
        self.assertEqual(broad_test.werdykt(r, {"kierunek": 1, "mde_pp_mies": 1.0})["werdykt"], "NIEROZSTRZYGNIĘTE")

    def test_kierunek_ujemny(self):
        r = {"2008-2018": self._s(-1.5), "2019-2024": self._s(-1.2), "caly": self._s(-1.4)}
        self.assertEqual(broad_test.werdykt(r, {"kierunek": -1, "mde_pp_mies": 1.0})["werdykt"], "SPEŁNIA_KRYTERIUM")

    def test_placebo_bez_efektu(self):
        r = broad_test.placebo_bm(self._panel_sztuczny(), n=5)
        self.assertEqual(r["prob"], 5)
        self.assertLess(abs(r["srednia_pp"]), 1.0)

    def _panel_sztuczny(self):
        return SzerokiTest()._panel(n=200)


class ZgodnoscWersji(unittest.TestCase):
    base = BramkaPrereg.base

    def test_zgodna_wersja_akceptowana(self):
        f = BramkaPrereg()._plik(self.base)   # prereg na pipeline-v9
        fr = {"wersja": "pipeline-v10", "zgodne_z": {"pipeline-v9": {"powod": "awaria bez zmiany definicji"}}}
        self.assertEqual(prereg_gate.problemy(f, {"filtr": False}, wymagaj_commitu=False, freeze=fr), [])

    def test_niezgodna_bez_wpisu(self):
        f = BramkaPrereg()._plik(self.base)
        fr = {"wersja": "pipeline-v10", "zgodne_z": {}}
        self.assertTrue(any("potok" in x for x in prereg_gate.problemy(f, {"filtr": False}, wymagaj_commitu=False, freeze=fr)))


import fm_test  # noqa: E402


class FamaMacBeth(unittest.TestCase):
    def test_ranga(self):
        np.testing.assert_allclose(fm_test.ranga(np.array([10.0, 30.0, 20.0])), [-0.5, 0.5, 0.0])

    def test_nachylenie_dokladne_bez_szumu(self):
        x = fm_test.ranga(np.arange(100.0))
        R = np.column_stack([0.01 + 0.03 * x, -0.02 + 0.05 * x])
        np.testing.assert_allclose(fm_test.nachylenia(x, R), [0.03, 0.05], atol=1e-10)

    def test_nachylenie_pomija_brakujace(self):
        x = fm_test.ranga(np.arange(50.0))
        R = (0.02 * x)[:, None].copy()
        R[::5, 0] = np.nan
        self.assertAlmostEqual(float(fm_test.nachylenia(x, R)[0]), 0.02, places=9)

    def test_winsoryzacja(self):
        R = np.array([[v] for v in list(np.linspace(0, 1, 998)) + [1000.0, -1000.0]], dtype=float)
        W = fm_test.winsoryzuj(R)
        self.assertLess(W.max(), 2.0)
        self.assertGreater(W.min(), -2.0)

    def test_nw_iid_bliskie_klasycznemu(self):
        rng = np.random.default_rng(3)
        b = rng.normal(0.01, 0.05, 600)
        st = fm_test.nw(b, lag=6)
        klas = b.mean() / (b.std(ddof=1) / math.sqrt(len(b)))
        self.assertAlmostEqual(st["t"], klas, delta=0.4)

    def test_nw_autokorelacja_zwieksza_blad(self):
        rng = np.random.default_rng(4)
        e = rng.normal(0, 1, 800)
        b = np.zeros(800)
        for i in range(1, 800):
            b[i] = 0.8 * b[i - 1] + e[i]
        st = fm_test.nw(b, lag=12)
        naiwny_se = b.std(ddof=1) / math.sqrt(len(b))
        self.assertGreater(st["se"], 1.5 * naiwny_se)

    def test_przekroj_i_seria_odzyskuja_efekt(self):
        panel = SzerokiTest()._panel(n=200)
        przek = fm_test.przekroje(panel, True)
        self.assertEqual(list(przek), [2010])
        x, R = przek[2010]
        self.assertEqual(R.shape, (200, 12))
        s = [v for _, v in fm_test.szereg(przek)]
        self.assertTrue(all(0.01 < v < 0.03 for v in s))   # wbudowane ok. 0,02 na jednostkę rangi

    def test_placebo_bez_efektu_i_moc_ze_znakiem(self):
        rng = np.random.default_rng(5)
        przek = {}
        for y in range(2008, 2024):
            x = fm_test.ranga(rng.random(300))
            przek[y] = (x, rng.normal(0, 0.1, (300, 12)))
        pj = {"kierunek": 1, "mde_pp_mies": 0.5}
        p = fm_test.placebo(przek, pj, n=10)
        self.assertLess(abs(p["srednia_pp"]), 0.5)
        mo = fm_test.moc(przek, pj, n=10)
        self.assertAlmostEqual(mo["delta_0.50pp"]["srednia_estymata_pp"], 0.5, delta=0.2)
        self.assertGreaterEqual(mo["delta_0.50pp"]["wykrycia_t_NW"], mo["delta_0.25pp"]["wykrycia_t_NW"])

    def test_wynik_serializowalny_do_json(self):
        s = lambda mean: {"srednia_mies_pp": np.float64(mean), "t_NW": np.float64(3.0), "boot_p": 0.01, "boot_rozstrzygajace": True,
                          "MDE_pp_mies_80pct": 0.4, "lat": 16}
        w = fm_test.werdykt({"2008-2018": s(0.6), "2019-2024": s(0.7), "caly": s(0.65)}, {"kierunek": 1, "mde_pp_mies": 0.5})
        json.dumps(w)   # nie może rzucić TypeError (np.bool_)

    def test_scenariusze_przezywalnosci(self):
        sc = fm_test.scenariusze_przezywalnosci()
        self.assertEqual(len(sc), 18)
        self.assertTrue(all(x["zawyzenie_pp_mies"] > 0 for x in sc))
        sred = [x for x in sc if (x["k"], x["f"], x["L"]) == (2, 0.5, 1.0)][0]
        self.assertAlmostEqual(sred["zawyzenie_pp_mies"], 0.0839 * 1 * 0.5 * 1.0 / 12 * 100, places=3)

    def test_werdykt_prog_klastrow(self):
        s = lambda mean, t, lat: {"srednia_mies_pp": mean, "t_NW": t, "boot_p": 0.01, "boot_rozstrzygajace": True, "MDE_pp_mies_80pct": 0.4, "lat": lat}
        # t=2.0 przekracza 1,96, ale przy 6 klastrach próg t(5)=2,57 => NIEROZSTRZYGNIĘTE
        r = {"2008-2018": s(0.6, 3, 10), "2019-2024": s(0.7, 3, 6), "caly": s(0.65, 2.0, 6)}
        self.assertEqual(fm_test.werdykt(r, {"kierunek": 1, "mde_pp_mies": 0.5})["werdykt"], "NIEROZSTRZYGNIĘTE")

    def test_werdykt(self):
        s = lambda mean, t=3.0, p=0.01: {"srednia_mies_pp": mean, "t_NW": t, "boot_p": p, "boot_rozstrzygajace": True, "MDE_pp_mies_80pct": 0.4, "lat": 16}
        ok = {"2008-2018": s(0.6), "2019-2024": s(0.7), "caly": s(0.65)}
        self.assertEqual(fm_test.werdykt(ok, {"kierunek": 1, "mde_pp_mies": 0.5})["werdykt"], "SPEŁNIA_KRYTERIUM")
        zly = {"2008-2018": s(-0.6), "2019-2024": s(0.7), "caly": s(0.65)}
        self.assertEqual(fm_test.werdykt(zly, {"kierunek": 1, "mde_pp_mies": 0.5})["werdykt"], "NIEROZSTRZYGNIĘTE")
        slaby = {"2008-2018": s(0.1), "2019-2024": s(0.1), "caly": s(0.1, t=1.0, p=0.4)}
        self.assertEqual(fm_test.werdykt(slaby, {"kierunek": 1, "mde_pp_mies": 0.5})["werdykt"], "NIEROZSTRZYGNIĘTE")


class PoprawkiAudytu3(unittest.TestCase):
    def test_sha_prereg_z_rejestru(self):
        reg = {"proby": [{"prereg": "data/prereg/x.json", "sha256": "abc"}, {"prereg": "data/prereg/y.json"}]}
        self.assertTrue(prereg_gate.sha_zgodne("data/prereg/x.json", "abc", reg))
        self.assertFalse(prereg_gate.sha_zgodne("data/prereg/x.json", "zmieniony", reg))
        self.assertIsNone(prereg_gate.sha_zgodne("data/prereg/y.json", "cokolwiek", reg))   # starszy wpis bez sumy
        self.assertIsNone(prereg_gate.sha_zgodne("data/prereg/brak.json", "abc", reg))

    def test_mde_t_wspolna_funkcja(self):
        self.assertAlmostEqual(mde.mde_t(1.0, 10), 2.228 + 0.8416, places=3)
        self.assertGreater(mde.mde_t(1.0, 5), mde.mde_t(1.0, 30))

    def test_flaga_mocy_w_werdykcie_fm(self):
        s = lambda mean, mde_: {"srednia_mies_pp": mean, "t_NW": 0.5, "boot_p": 0.5, "boot_rozstrzygajace": True, "MDE_pp_mies_80pct": mde_, "lat": 16}
        w = fm_test.werdykt({"2008-2018": s(0.1, 1.1), "2019-2024": s(0.1, 1.1), "caly": s(0.1, 1.1)}, {"kierunek": 1, "mde_pp_mies": 0.5})
        self.assertEqual(w["werdykt"], "NIEROZSTRZYGNIĘTE")
        self.assertFalse(w["moc_wystarczajaca"])

    def test_rdzen_potoku_zdefiniowany(self):
        import pipeline_freeze
        self.assertIn("scripts/filters.py", pipeline_freeze.RDZEN)
        self.assertTrue(pipeline_freeze.RDZEN <= set(pipeline_freeze.FROZEN) | {"scripts/pipeline_freeze.py"})


import gpa_test  # noqa: E402


class RentownoscGPA(unittest.TestCase):
    def test_gp_bezposrednio(self):
        self.assertAlmostEqual(gpa_test.oblicz_gpa(30.0, None, None, 100.0), 0.30)

    def test_fallback_przychod_minus_koszt(self):
        self.assertAlmostEqual(gpa_test.oblicz_gpa(None, 100.0, 60.0, 200.0), 0.20)

    def test_gp_ma_pierwszenstwo(self):
        self.assertAlmostEqual(gpa_test.oblicz_gpa(50.0, 100.0, 90.0, 100.0), 0.50)

    def test_brak_danych_i_ujemne_aktywa(self):
        self.assertIsNone(gpa_test.oblicz_gpa(None, 100.0, None, 100.0))
        self.assertIsNone(gpa_test.oblicz_gpa(10.0, None, None, 0.0))
        self.assertIsNone(gpa_test.oblicz_gpa(10.0, None, None, None))


class FormowanieWrzesien(unittest.TestCase):
    def test_przekroj_wrzesnia_ma_12_miesiecy_od_pazdziernika(self):
        # panel sztuczny zbudowany na czerwcu: dla form_m=9 ceny z (2011,9) istnieją, zwroty od (2011,10)
        panel = SzerokiTest()._panel(n=200)
        przek = fm_test.przekroje(panel, False, form_m=9)
        self.assertEqual(list(przek), [2010])
        x, R = przek[2010]
        self.assertEqual(R.shape, (200, 12))
        # tylko 9 z 12 miesięcy ma dane (rok syntetyczny kończy się w czerwcu 2012)
        self.assertEqual(int(np.isfinite(R).any(axis=0).sum()), 9)


import kompozyt_test as kt  # noqa: E402


class Kompozyt(unittest.TestCase):
    def _wart(self, n=100, seed=0):
        rng = np.random.default_rng(seed)
        return {k: rng.normal(size=n) for k in kt.SKLADNIKI}

    def test_znak_skladnikow_odwraca_rangi(self):
        w = self._wart()
        w["ag"] = np.arange(100.0)          # rosnący wzrost aktywów = gorszy (znak -)
        x, liczba, rangi = kt.zloz(w)
        self.assertEqual(float(rangi["ag"][0]), 0.5)      # najniższy wzrost => najwyższa ranga po odwróceniu
        self.assertEqual(float(rangi["ag"][99]), -0.5)

    def test_kompozyt_podaza_za_wszystkimi_skladnikami(self):
        n = 200
        baza = np.linspace(0, 1, n)
        w = {"bm": baza, "gpa": baza, "ag": -baza, "iss": -baza, "mom": baza}   # wszystkie wskazują ten sam porządek
        x, liczba, rangi = kt.zloz(w)
        self.assertTrue(np.all(np.diff(x) > 0))
        self.assertEqual(int(liczba.min()), 5)

    def test_min_trzy_skladniki(self):
        w = self._wart(100)
        for k in ("bm", "gpa", "ag"):
            w[k][:10] = np.nan                 # pierwsze 10 wierszy ma tylko 2 składniki
        x, liczba, rangi = kt.zloz(w)
        self.assertTrue(np.all(np.isnan(x[:10])))
        self.assertTrue(np.all(np.isfinite(x[10:])))

    def test_momentum_12_1(self):
        mon = {m.next_month(2011, 9, -12): (1, 100.0), m.next_month(2011, 9, -1): (1, 150.0), (2011, 9): (1, 90.0)}
        self.assertAlmostEqual(kt.momentum_12_1(mon, 2011, 9), 0.5)   # pomija ostatni miesiąc (90 ignorowane)
        self.assertTrue(math.isnan(kt.momentum_12_1({}, 2011, 9)))

    def test_posterior(self):
        mu, sd = kt.posterior(1.0, 0.5, 0.0, 0.5)     # równe wagi => środek
        self.assertAlmostEqual(mu, 0.5)
        self.assertAlmostEqual(sd, math.sqrt(0.5 * 0.5 * 0.5 / (0.5 ** 2 + 0.5 ** 2)) * 1.0, places=6) if False else self.assertAlmostEqual(sd, 0.5 / math.sqrt(2), places=6)
        mu2, _ = kt.posterior(1.0, 0.01, 0.0, 10.0)   # bardzo precyzyjna estymata dominuje
        self.assertAlmostEqual(mu2, 1.0, places=2)

    def test_efekt_z_jednego_skladnika_odzyskany(self):
        rng = np.random.default_rng(9)
        przek = {}
        for y in range(2008, 2024):
            w = {k: rng.normal(size=300) for k in kt.SKLADNIKI}
            x, liczba, rangi = kt.zloz(w)
            R = rng.normal(0, 0.1, (300, 12)) + 0.02 * np.where(np.isfinite(rangi["bm"]), rangi["bm"], 0.0)[:, None]
            przek[y] = (x, R, rangi, 5.0)   # format jak z przekroje_kompozyt: (x, R, rangi, srednia_liczba_skladnikow)
        s = np.mean([v for _, v in kt.seria_skladnika(przek, "bm")])
        self.assertAlmostEqual(s, 0.02, delta=0.005)       # nachylenie rangi B/M odzyskane


class WagiCzasowe(unittest.TestCase):
    def test_waga_miesiaca(self):
        ref = kt.REF_IDX
        self.assertEqual(kt.waga_miesiaca(ref), 1.0)                  # najnowszy miesiąc
        self.assertEqual(kt.waga_miesiaca(ref - 5 * 12), 1.0)         # dokładnie 5 lat
        self.assertEqual(kt.waga_miesiaca(ref - 5 * 12 - 1), 0.6)
        self.assertEqual(kt.waga_miesiaca(ref - 10 * 12 - 1), 0.3)

    def test_srednia_wazona_przy_rownych_wagach_rowna_zwyklej(self):
        seria = [(2010 + i // 12, 0.01 * (i % 5), 1.0) for i in range(120)]
        st = kt.statystyki_wazone(seria, 2000, 2100)
        self.assertAlmostEqual(st["srednia_mies_pp"], np.mean([s for _, s, _ in seria]) * 100, places=3)
        self.assertAlmostEqual(st["n_efektywne_Kisha"], 120.0, places=1)

    def test_nowsze_dane_waza_wiecej(self):
        # stare lata +1 pp, nowe lata -1 pp; wagi 0,3 vs 1,0 => średnia ważona ujemna
        seria = [(2010, 0.01, 0.3)] * 60 + [(2020, -0.01, 1.0)] * 60
        self.assertLess(kt.statystyki_wazone(seria, 2000, 2100)["srednia_mies_pp"], 0.0)

    def test_nw_wazone_zbiega_do_klasycznego_przy_iid_i_rownych_wagach(self):
        rng = np.random.default_rng(11)
        b = rng.normal(0.01, 0.05, 600)
        seria = [(2000 + i // 12, float(v), 1.0) for i, v in enumerate(b)]
        st = kt.statystyki_wazone(seria, 1900, 2100, lag=6)
        klas = b.mean() / (b.std(ddof=1) / math.sqrt(len(b)))
        self.assertAlmostEqual(st["t_NW"], klas, delta=0.5)

    def test_bootstrap_wazony(self):
        import boot
        y = [0.02, 0.03, 0.025, 0.04, 0.015, 0.03, 0.02, 0.035, 0.028, 0.022]
        r = boot.boot_mean_wazone(y, [12.0] * 10)
        self.assertLess(r["p_boot"], 0.05)
        self.assertIsNone(boot.boot_mean_wazone(y, [1.0] * 9))        # niezgodna długość
        # zerowa/ujemna waga niedozwolona
        self.assertIsNone(boot.boot_mean_wazone(y, [0.0] + [1.0] * 9))


class RangiSrednie(unittest.TestCase):
    def test_remisy_uśredniane_niezaleznie_od_kolejnosci(self):
        a = kt.ranga_srednia(np.array([0.0, 0.0, 1.0, 2.0]))
        b = kt.ranga_srednia(np.array([2.0, 0.0, 1.0, 0.0]))
        np.testing.assert_allclose(a, [-1 / 3, -1 / 3, 1 / 6, 0.5], atol=1e-9)
        np.testing.assert_allclose(sorted(a), sorted(b))
        self.assertAlmostEqual(float(a.sum()), 0.0, places=9)    # rangi średnie zachowują średnią 0 dla symetrycznej siatki

    def test_bez_remisow_jak_ranga(self):
        x = np.array([5.0, 1.0, 3.0])
        np.testing.assert_allclose(kt.ranga_srednia(x), fm_test.ranga(x))


import forward_log as fl  # noqa: E402
import pandas as pd  # noqa: E402


class ForwardLog(unittest.TestCase):
    def test_parsuj_chart(self):
        body = json.dumps({"chart": {"result": [{"timestamp": [1609459200, 1609545600], "indicators": {"adjclose": [{"adjclose": [10.0, None]}]}}]}})
        s = fl.parsuj_chart(body)
        self.assertEqual(len(s), 1)
        self.assertAlmostEqual(float(s.iloc[0]), 10.0)
        self.assertIsNone(fl.parsuj_chart("{}"))

    def test_settle_uzywa_spojnej_ceny_startowej_i_dolnego_kwintyla(self):
        import tempfile
        d = Path(tempfile.mkdtemp())
        ranking = [f"A{i}" for i in range(10)]
        entry = {"sesja": "2026-12-15", "model": "t", "horyzont_sesji": 3, "rezim": None, "ranking": ranking,
                 "ceny_start": {t: 100.0 for t in ranking + ["SMH"]}, "rozliczenie": None}
        (d / "e.json").write_text(json.dumps(entry))
        dni = pd.date_range("2026-12-15", periods=5, freq="B")
        # start w nowej serii inny niż zapisany (korekta dywidendy): zwrot ma być liczony z nowej serii
        ceny = pd.DataFrame({t: [50.0, 50.0, 50.0, 55.0 + (i if i < 5 else -i), 56.0] for i, t in enumerate(ranking)}, index=dni)
        ceny["SMH"] = [50.0, 50.0, 50.0, 50.0, 50.0]
        old_log, old_px = fl.LOG, fl.px
        fl.LOG, fl.px = d, lambda tickers, start: ceny
        try:
            fl.settle()
        finally:
            fl.LOG, fl.px = old_log, old_px
        r = json.loads((d / "e.json").read_text())["rozliczenie"]
        self.assertAlmostEqual(r["SMH"], 0.0)                       # 50/50 z nowej serii, nie 50/100
        self.assertAlmostEqual(r["srednia_uniwersum"], np.mean([(55.0 + (i if i < 5 else -i)) / 50.0 - 1 for i in range(10)]))
        self.assertIn("dolny_kwintyl", r)
        self.assertGreater(r["top_kwintyl"], r["dolny_kwintyl"])


class ForwardLogBrakCenyStartowej(unittest.TestCase):
    def test_settle_uwzglednia_spolke_bez_zapisanej_ceny_startowej(self):
        import tempfile
        d = Path(tempfile.mkdtemp())
        ranking = [f"B{i}" for i in range(10)]
        entry = {"sesja": "2026-12-14", "model": "t", "horyzont_sesji": 2, "rezim": None, "ranking": ranking,
                 "ceny_start": {t: 10.0 for t in ranking[1:] + ["SMH"]}, "rozliczenie": None}   # B0 bez ceny startowej
        (d / "e.json").write_text(json.dumps(entry))
        dni = pd.date_range("2026-12-14", periods=4, freq="B")
        ceny = pd.DataFrame({t: [10.0, 10.0, 12.0, 12.0] for t in ranking}, index=dni)
        ceny["SMH"] = [10.0, 10.0, 10.0, 10.0]
        old_log, old_px = fl.LOG, fl.px
        fl.LOG, fl.px = d, lambda tickers, start: ceny
        try:
            fl.settle()
        finally:
            fl.LOG, fl.px = old_log, old_px
        r = json.loads((d / "e.json").read_text())["rozliczenie"]
        self.assertEqual(r["brak_ceny"], [])
        self.assertAlmostEqual(r["top5"], 0.2)          # B0 liczona (12/10-1), nie pomijana


if __name__ == "__main__":
    unittest.main()
