import json
import unittest
import numpy as np
from volumes.plastic_port import PlasticPort
from volumes.transport import carry, roll_frame, increments
from .insulation import setup
from .transport_lab import loop


class Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.t,cls.m,cls.h = setup(1)
        cls.x = loop(1,.2)

    def test_passive(self):
        p = PlasticPort(self.t,self.m)
        np.testing.assert_allclose(p.pass_shape(self.x),self.m.mix@self.x,atol=1e-14)
        for x in self.x:
            p.visit(x)
        for directional in [False,True]:
            y = p.layer.transmit(self.x,p.layer.passage(directional))
            np.testing.assert_allclose(y.sum(1),self.x.sum(1),atol=1e-13)
            self.assertLess(np.linalg.norm(y),np.linalg.norm(self.x))
        np.testing.assert_allclose(p.pass_shape(self.x+1),p.pass_shape(self.x)+1,atol=1e-12)

    def test_geometry(self):
        p=PlasticPort(self.t,self.m)
        g=p.geometry
        rot=np.array([[0,0,1],[0,1,0],[-1,0,0]])
        rigid=g.x@rot.T-g.x
        raw=g.measures(rigid)
        for k in ("length","hinge"):
            self.assertLess(max(raw[k]),1e-12)
        self.assertGreater(max(raw["kernel"]),.01)
        self.assertLess(max(g.measures(rigid,rot[:,2])["kernel"]),1e-12)
        np.testing.assert_allclose(carry(g,[rigid]),1,atol=1e-12)

    def test_holonomy(self):
        g=PlasticPort(self.t,self.m).geometry
        z=carry(g,self.x)
        self.assertGreater(np.linalg.norm(z.imag),.01)
        np.testing.assert_allclose(carry(g,self.x[::-1]),z.conj(),atol=1e-13)
        np.testing.assert_allclose(carry(g,self.x.repeat(2,axis=0)),z,atol=1e-13)
        np.testing.assert_allclose(carry(g,np.concatenate((self.x,self.x[::-1]))),1,atol=1e-13)
        np.testing.assert_allclose(roll_frame(g,self.x[::-1])@roll_frame(g,self.x),
                                   np.tile(np.eye(3),(len(g.i),1,1)),atol=1e-12)

    def test_seams_and_restart(self):
        a,b=self.x[:12],self.x[12:]
        p=PlasticPort(self.t,self.m)
        for x in a:
            p.visit(x)
        p.rest()
        q=PlasticPort(self.t,self.m)
        q.restore(json.loads(json.dumps(p.snapshot())))
        for x in b:
            p.visit(x)
            q.visit(x)
        p.rest()
        q.rest()
        self.assertEqual(p.snapshot(),q.snapshot())
        direct=PlasticPort(self.t,self.m)
        u,v=(roll_frame(p.geometry,x) for x in (a,b))
        direct.compose(u)
        direct.compose(v)
        np.testing.assert_allclose(p.contact("opposed"),direct.contact("opposed"),atol=1e-13)
        self.assertGreater(np.linalg.norm(p.contact("opposed")),1e-7)
        other=PlasticPort(self.t,self.m)
        other.compose(v)
        other.compose(u)
        np.testing.assert_allclose(p.contact("opposed"),-other.contact("opposed"),atol=1e-13)
        q.right=q.left.copy()
        np.testing.assert_array_equal(q.contact("opposed"),0)
        q=PlasticPort(self.t,self.m)
        q.compose(u)
        q.compose(u)
        np.testing.assert_array_equal(q.contact("opposed"),0)
        invalid=p.snapshot()
        invalid["frame"][0][0][0]=42
        with self.assertRaises(ValueError):
            q.restore(invalid)

    def test_continuous(self):
        p=PlasticPort(self.t,self.m)
        for r in increments(p.geometry,self.x,close=False):
            p.compose(r)
        # A final return to rest completes the path, without an extra
        # rotation when the last sampled shape was already at rest.
        xy=np.concatenate((self.x,np.zeros_like(self.x[:1])))
        q=PlasticPort(self.t,self.m)
        for r in increments(q.geometry,xy,close=False):
            q.compose(r)
        np.testing.assert_allclose(q.left,roll_frame(q.geometry,self.x),atol=1e-12)
        self.assertGreater(np.linalg.norm(q.left-p.left),1e-7)
        self.assertGreater(np.linalg.norm(q.contact("opposed")),1e-8)
