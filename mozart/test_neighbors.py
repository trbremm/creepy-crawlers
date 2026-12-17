import unittest
import torch
from pandora.mozart_neighbors import schedule, world
from volumes.neighbor_angles import delta, subtract


class Neighbors(unittest.TestCase):
    def test_schedule(self):
        y = world(False)[1]
        perm = torch.arange(len(y))
        for mode,lengths in (("mixed",(16,4)),("exchange",(4,16))):
            labels = y[schedule(y,perm,mode)]
            for label,n in zip(labels.T,lengths):
                self.assertTrue(torch.equal(label,2*(perm//n%2)-1))

    def test_learned_contact(self):
        a = torch.tensor([-1.,1.,-1.,1.])
        b = torch.tensor([1.,1.,-1.,-1.])
        for gain in (-2.,2.):
            x = torch.stack((a,b+a*gain),1)
            p,g = subtract(x,"live",None)
            self.assertEqual(float(g),gain)
            self.assertTrue(torch.equal(p[:,1],b))

    def test_replay_equivalence(self):
        rng = torch.Generator().manual_seed(7)
        x,y,w = [torch.randn(*dims,generator=rng,dtype=torch.double)
                 for dims in [(128,32),(128,2),(32,2)]]
        a,b = [delta(x,y,w,1536,cached) for cached in (True,False)]
        torch.testing.assert_close(a,b,rtol=1e-9,atol=1e-10)
