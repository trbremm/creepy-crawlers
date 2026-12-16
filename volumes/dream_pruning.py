"""Form extra counterfactual questions solely from the sleeping reader."""
import numpy as np
from .question_pruning import QuestionSleeper, spare

DREAMS = ("linear","dream","rotate","noise","distant")


def unit(x):
    return x/np.maximum(np.linalg.norm(x,axis=1,keepdims=True),1e-12)


def additions(q,theta,arm):
    # Traverse the same ring once, pairing consecutive orientations.
    a = q[np.argsort(theta,kind="stable")]
    b = np.roll(a,len(a)//2-1 if arm=="distant" else 1,axis=0)
    if arm=="linear":
        return unit(a + np.where(np.arange(len(a))[:,None]%2,1.,-1.)*b)
    if arm=="noise":
        return unit(np.random.default_rng(5519).normal(size=a.shape))
    if arm not in ("dream","rotate","distant"):
        raise ValueError(arm)
    product = unit(a*b)
    return np.roll(product,1,axis=1) if arm=="rotate" else product


class DreamSleeper(QuestionSleeper):
    def begin(self,arm):
        if self.law.get("dream",{}).get("interference")!="product":
            raise ValueError("Missing dream rule")
        self.variant = arm
        super().begin("questions" if arm in DREAMS else arm)

    def select(self,source,arm):
        if self.variant not in DREAMS:
            return super().select(source,arm)
        q = unit(source.T)
        extra = additions(q,self.theta,self.variant)
        return spare(source,np.vstack((q,extra)),self.law["keep"])


class SensorySleeper(QuestionSleeper):
    def begin(self,arm):
        if arm not in ("aligned","offset"):
            raise ValueError(arm)
        self.offset = arm=="offset"
        super().begin("questions")

    def fields(self):
        q = unit(self.memory[0].T)
        t = self.gate.tissue
        wave = t.wave[:,:2*t.s["fingers"]]
        mask = np.cos(self.law["shift_step"]*wave[:,np.arange(len(q))%wave.shape[1]].T)
        if self.offset:
            mask = np.roll(mask,1,axis=1)
        return np.vstack((q,unit(q*mask)))

    def select(self,source,arm):
        return spare(source,self.fields(),self.law["keep"])
