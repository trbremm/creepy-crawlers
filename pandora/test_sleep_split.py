import io
import unittest
import numpy as np
from .sleep_split import recipe,sleep_split,fork,school,later,FRESH,REPEAT
from volumes.sleep_split import compete,SplitMemory


class Competition(unittest.TestCase):
    def setUp(self):
        self.board = sleep_split.grow(recipe())
        self.law = self.board["quiet"]["competition"]

    def test_closed(self):
        with self.assertRaises(ValueError):
            sleep_split.grow(dict(recipe(),stock=True))

    def test_two_explanations(self):
        x = np.array([[-1.],[1.]]*6)
        model = compete(x,x,np.zeros(1),self.law)
        self.assertTrue(model["active"][0])
        self.assertLess(model["left"][0],0.)
        self.assertGreater(model["right"][0],0.)
        self.assertFalse(compete(x*0,x,np.zeros(1),self.law)["active"][0])
        self.assertFalse(compete(x,x+2,np.zeros(1),self.law)["active"][0])

    def test_timing(self):
        for seed,_ in FRESH+REPEAT:
            for swap in (0,1):
                _,train,context = fork(self.board,seed,swap)
                np.testing.assert_array_equal(context[1:,:5],train[:-1,:5])
                np.testing.assert_array_equal(context[1:,5:17],context[:-1,19:])
                np.testing.assert_array_equal(context[4:,17:19],train[:-4,5:])
                test,x = later(seed,swap)
                np.testing.assert_array_equal(x[4:,17:19],test[:-4,5:])
                np.testing.assert_array_equal(x[1:,5:17],x[:-1,19:])
                np.testing.assert_array_equal(x[1:,:5],test[:-1,:5])
                np.testing.assert_array_equal(x[0,17:19],train[-1,5:])

    def test_frozen_restart(self):
        for seed,_ in FRESH+REPEAT:
            for swap in (0,1):
                r,train,context = fork(self.board,seed,swap)
                test,x = later(seed,swap)
                models = school(self.board,r,train,context)
                for name in ("early","late","pressure"):
                    model = models[name]
                    buf = io.BytesIO()
                    np.savez(buf,addresses=np.array(list(model.maps)),
                        **{k:np.stack([v[k] for v in model.maps.values()]) for k in next(iter(model.maps.values()))})
                    buf.seek(0)
                    rebuilt = SplitMemory(r,self.law,name)
                    with np.load(buf,allow_pickle=False) as cp:
                        data = dict(cp)
                        addresses = data.pop("addresses")
                        rebuilt.maps = {tuple(a):{k:v[i] for k,v in data.items()} for i,a in enumerate(addresses)}
                    forecast = model.predict(test[:,:5],x)[0]
                    np.testing.assert_array_equal(forecast,rebuilt.predict(test[:,:5],x)[0])
                    if name=="early":
                        changed = x.copy()
                        changed[:,19:] *= -1
                        np.testing.assert_array_equal(forecast,model.predict(test[:,:5],changed)[0])
