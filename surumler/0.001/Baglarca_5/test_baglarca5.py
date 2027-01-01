"""Küçük yapay veriyle yapısal sınamalar. Dil başarısı ölçülmez."""

import sys
import unittest

import numpy as np

from baglarca5 import BOYUT, Bag, Dil8, anl, dis_vektor, kanallar


def yapay():
    # Gerçek kavramlara bağlı olmayan üç uydurma kök ve üç dik eksen.
    ad = ["zıva", "pülo", "ilüv"]
    v = np.eye(3, 28, dtype=np.int8) * 120
    # Testte ağ boyutları korunur. Sıfır ağırlıklar eşit puan üretir.
    ag = {k: np.zeros(h * (n + m) + m, "<f2") for k, (n, h, m) in BOYUT.items()}
    return ad, v, ag


def paketler():
    rng = np.random.default_rng(7305)
    g = np.full((85, 28), 136, dtype=np.uint8)
    s = np.full((33, 28), 136, dtype=np.uint8)
    g[:, :12] = rng.integers(0, 256, (85, 12), dtype=np.uint8)
    s[:, 12:] = rng.integers(0, 256, (33, 16), dtype=np.uint8)
    return g, s


def prototip(x):
    return np.rint(x * (127 / np.max(np.abs(x)))).astype(np.int8)


class Deneme(unittest.TestCase):
    def setUp(self):
        self.ad, self.v, self.ag = yapay()
        self.b = Bag(self.ad, self.v)

    def test_satir(self):
        v = self.b.vektor("  ZIVA ")
        self.assertEqual(v.shape, (28,))
        self.assertEqual(v.nbytes, 28)
        self.assertEqual(v.dtype, np.int8)
        np.testing.assert_array_equal(v, self.v[0])
        np.testing.assert_array_equal(self.b.vektor("İLÜV"), self.v[2])
        v.fill(-1)
        np.testing.assert_array_equal(self.b.vektor(self.ad[0]), self.v[0])
        self.assertIsNone(self.b.vektor("qzx"))
        self.assertEqual(self.b.yakin(None), [])

    def test_yakin(self):
        self.assertEqual(self.b.yakin(self.v[1], 1), [(self.ad[1], 1.0)])
        self.assertEqual(self.b.yakin(-self.v[0])[-1], (self.ad[0], -1.0))

    def test_bicim(self):
        for v in (self.v[:, :27], self.v.astype("u1"), self.v * 0):
            with self.assertRaises(ValueError):
                Bag(self.ad, v)
        with self.assertRaises(ValueError):
            Bag([self.ad[0]] * 3, self.v)
        with self.assertRaises(ValueError):
            self.b.vektor(self.ad[0], g=paketler()[0])
        with self.assertRaises(ValueError):
            list(kanallar(g=np.zeros((85, 28), "i1")))
        with self.assertRaises(ValueError):
            list(kanallar(s=np.zeros((33, 27), "u1")))

    def test_duyu(self):
        g, s = paketler()
        x, y = dict(kanallar(g, s)).values()
        self.assertEqual((x.size, y.size), (532, 560))
        gw = np.stack([prototip(x), -prototip(x)])
        sw = np.stack([prototip(y), -prototip(y)])
        ters = self.ad[1::-1]
        bag = Bag(self.ad, self.v, duyu=(ters, gw, sw))
        for gor, ses in ((g, None), (None, s), (g, s)):
            np.testing.assert_array_equal(bag.vektor(g=gor, s=ses), self.v[1])
        self.assertIsNone(bag.vektor(g=np.full_like(g, 136), s=np.full_like(s, 136)))
        cakisma = Bag(self.ad, self.v, duyu=(ters, gw, sw[::-1]))
        self.assertIsNone(cakisma.vektor(g=g, s=s))
        dusuk = Bag(self.ad, self.v, duyu=(ters, gw * 0, sw))
        self.assertIsNone(dusuk.vektor(g=g, s=s))

    def test_eslesme(self):
        d = Dil8(self.ad, self.v, self.ag)
        # Eşit kök puanında ilk satır seçilir. Eşit tanıma puanı kabul edilir.
        kod = d.kodla("zıva pülo", {})
        self.assertEqual(kod[0].shape, (2, 28))
        self.assertEqual(kod[1:], (0.5, 1))
        np.testing.assert_array_equal(dis_vektor(kod), self.v[0])
        np.testing.assert_array_equal(anl(kod, kod), [1, 0, 0, 0, 1, 1])
        self.assertEqual(d.deger(kod, kod), 0.5)
        self.assertEqual(d.deger(None, kod), 0.0)
        self.assertEqual(d.cozum("zıva"), [("zıva", "zıva", "ozne")])
        rows = [(1, "zıva"), (2, "pülo")]
        self.assertEqual(d.ara(rows, ["zıva", ""]), [(rows[0], 0.5), None])
        self.assertIsNone(dis_vektor(d.kodla("", {})))

    def test_red(self):
        self.ag["tanima"][-1] = -1
        d = Dil8(self.ad, self.v, self.ag)
        self.assertIsNone(d.vektor("zıva"))
        self.ag["tanima"][-1] = 0
        self.ag["anlam8"][-1] = -1
        d = Dil8(self.ad, self.v, self.ag)
        self.assertEqual(d.ara([(0, "zıva")], ["zıva"]), [None])

    def test_sinir(self):
        d = Dil8(self.ad, self.v, self.ag)
        for q in ([], ["zıva"] * 65):
            with self.assertRaises(ValueError):
                d.ara([], q)
        with self.assertRaises(ValueError):
            d.kodla("k" * 33, {})
        with self.assertRaises(ValueError):
            d.kodla("zıva", {str(i): None for i in range(2048)})
        self.ag["rol"] = self.ag["rol"][:-1]
        with self.assertRaises(ValueError):
            Dil8(self.ad, self.v, self.ag)

    def test_bos_agirlik_disinda(self):
        rng = np.random.default_rng(158)
        for w in self.ag.values():
            w[:] = rng.normal(0, 0.07, w.size)
        d = Dil8(self.ad, self.v, self.ag)
        x, y = d.olumsuz("zıva"), d.olumsuz("pülo")
        self.assertTrue(0 < x < 1 and 0 < y < 1)
        self.assertNotEqual(x, y)


if __name__ == "__main__":
    if sys.argv[1:] == ["--ornek"]:
        ad, v, _ = yapay()
        bag = Bag(ad, v)
        satir = bag.vektor(ad[1])
        print("Yapay satır", satir.tolist())
        print("Bayt sayısı", satir.nbytes)
        print("En yakın yapay kök", bag.yakin(satir, 1))
    else:
        unittest.main()
