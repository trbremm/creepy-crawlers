import unittest
import numpy as np
from .tuning import Tissue, grow, write, labels, modes, spectrum, block, info, SITE, norm


class Tuning(unittest.TestCase):
    def test_cube(self):
        y = labels(8)
        np.testing.assert_array_equal(y.T@y,8*np.eye(3))
        self.assertAlmostEqual(info(y[:,0],y[:,1]),0)
        self.assertAlmostEqual(info(y[:,0],-y[:,0]),1)

    def test_modes(self):
        t = Tissue(grow(write()))
        rates,v = modes(t)
        self.assertTrue(np.all(rates>=3-1e-10))
        np.testing.assert_allclose(v.T@v,np.eye(48),atol=1e-12)
        # Compare modal transfer to a direct complex solve.
        f = np.exp(-norm(t.origin[t.cells]-SITE)**2/.25)
        force = np.zeros(48)
        force[::3] = f/norm(f)
        k = (v*rates)@v.T
        s = spectrum(t)
        for hz,z in zip(s["hz"][::8],s["susceptibility"][::8]):
            x = np.linalg.solve(k+2j*np.pi*hz*np.eye(48),force)
            self.assertLess(abs(force@x-complex(*z)),1e-11)

    def test_dead_path(self):
        x = block(grow(write()),np.random.default_rng(7),["both","rigid","rest","fade"])
        for name in ("rest","rigid"):
            rows = np.reshape(x[name],(2,2,2,18))
            np.testing.assert_array_equal(rows[:,0],rows[:,1])
        np.testing.assert_array_equal(x["rigid"][0],x["rigid"][4])
        for name in ("both","fade2"):
            self.assertGreater(norm(np.subtract(x[name][0],x[name][4])),1e-8)
