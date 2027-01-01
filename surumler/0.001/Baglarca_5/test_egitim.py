import unittest
import numpy as np
from vektor_egit import egit, ornek, sayim
from baglarca5 import Bag


class Egitim(unittest.TestCase):
    def test_boyut_ve_tekrar(self):
        isim, v = egit(ornek())
        self.assertEqual(isim, list(ornek()))
        self.assertEqual(v.dtype, np.int8)
        self.assertEqual(v.shape, (3, 28))
        self.assertEqual(len(v.tobytes()), 84)
        np.testing.assert_array_equal(egit(ornek())[1], v)
        bag = Bag(isim, v)
        self.assertEqual(bag.yakin(v[0], 1)[0][0], isim[0])

    def test_veri(self):
        np.testing.assert_allclose(np.linalg.norm(sayim(ornek()), axis=1), 1, atol=1e-6)
        for veri in ({}, {"abc":["kelime"]}, {"abc":[""]*4}):
            with self.assertRaises(ValueError):
                egit(veri)


if __name__ == "__main__":
    unittest.main()
