"""Dağıtım kodunun hızlı testleri. Hazır ağırlık veya deney arşivi gerekmez."""
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np

from model import Net
from usage import Activity


class Baglarca8Test(unittest.TestCase):
    def setUp(self):
        x = np.random.default_rng(765301).standard_normal((84, 5, 28))
        self.olaylar = np.rint(x * 120 / np.linalg.norm(x, axis=2, keepdims=True)).astype(np.int8)
        self.ilk = self.olaylar[0]
        self.ses = self.ilk[0:1]
        self.ag = Net()

    def egit(self):
        for olay in self.olaylar:
            self.ag.learn(olay)
        self.ag.sleep()

    def test_tek_gosterim_ve_bes_yonden_hatirlama(self):
        bolge = self.ag.learn(self.ilk)
        self.assertEqual(bolge, 1)
        isaretler = np.zeros(32, dtype=np.int16)
        isaretler[[28, 18, 21, 3]] = [1, -1, 1, -1]
        np.testing.assert_array_equal(self.ag.bias[bolge], 100 * isaretler)
        for kanal in range(5):
            with self.subTest(kanal=kanal):
                y, kabul = self.ag.recall(kanal, self.ilk[kanal:kanal + 1])
                self.assertTrue(kabul[0])
                np.testing.assert_array_equal(y[0], self.ilk)

    def test_bos_ag_ve_eksik_ipucu(self):
        self.assertFalse(self.ag.recall(0, self.ses)[1][0])
        self.ag.learn(self.ilk)
        # İlk sesin bütün bileşenleri sıfırdan farklıdır.
        sorgular = np.zeros((3, 28), dtype=np.int8)
        sorgular[1, :11] = self.ses[0, :11]
        sorgular[2, :12] = self.ses[0, :12]
        _, kabul = self.ag.recall(0, sorgular)
        np.testing.assert_array_equal(kabul, [False, False, True])
        self.assertEqual(self.ag.many(sorgular[0]).shape, (0, 5, 28))

    def test_gecersiz_bicim_ve_kanal(self):
        for olay in (self.ilk[:4], self.ilk.astype(np.int16)):
            with self.assertRaises(ValueError):
                self.ag.learn(olay)
        for kanal, ipucu in ((5, self.ses), (0, self.ses[:, :27]), (0, self.ses.astype(float))):
            with self.assertRaises(ValueError):
                self.ag.recall(kanal, ipucu)

    def test_tekrar_uykuda_yan_baglar_sabit(self):
        self.egit()
        ilk = self.ag.b.copy()
        for _ in range(15):
            self.ag.sleep()
            np.testing.assert_array_equal(self.ag.b, ilk)

    def test_geri_yukleme_ve_salt_okunur_sorgu(self):
        self.egit()
        with TemporaryDirectory() as klasor:
            kayit = Path(klasor) / "ag.bin"
            self.ag.save(kayit)
            once = kayit.read_bytes()
            ag = Net.load(kayit)
            y, kabul = ag.recall(0, self.ses)
            self.assertTrue(kabul[0])
            np.testing.assert_array_equal(y[0], self.ilk)
            np.testing.assert_array_equal(ag.many(self.ses[0]), y)
            ag.save(kayit)
            self.assertEqual(kayit.read_bytes(), once)
            kayit.write_bytes(once[:-1])
            with self.assertRaises(ValueError):
                Net.load(kayit)

    def test_iki_donem_kullanilmayan_zayif_baglar(self):
        self.egit()
        kullanim = Activity(self.ag)
        once = self.ag.b.copy()
        for donem in (1, 2):
            kullanim.begin()
            self.assertEqual(kullanim.observe(0, self.ses), 1)
            self.assertEqual(np.count_nonzero(kullanim.age == 0), 4)
            sayi = kullanim.rest()
            if donem == 1:
                self.assertEqual(sayi, 0)
                np.testing.assert_array_equal(self.ag.b, once)
        self.assertGreater(sayi, 0)
        bolge, i, j = np.where(self.ag.b != once)
        self.assertEqual(len(i), 2 * sayi)
        self.assertTrue((kullanim.age[bolge, i] == 2).all())
        self.assertTrue((kullanim.age[bolge, j] == 2).all())
        self.assertTrue((self.ag.g[bolge, i, j] == 0).all())
        eski = once[bolge, i, j]
        self.assertTrue((np.abs(eski) <= 24).all())
        np.testing.assert_array_equal(self.ag.b[bolge, i, j], np.trunc(eski / 2))


if __name__ == "__main__":
    unittest.main()
