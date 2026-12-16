"""Only felt results, contact, pressure and chosen motor enter this register."""
import numpy as np
from .recurrence import Recurrence, DELAY
from .dream_pruning import DreamSleeper, spare, unit


class Witness(Recurrence):
    state = Recurrence.state+("episodes","queue","seen")

    def __init__(self,gate,law):
        super().__init__(gate,"time")
        self.episodes = np.zeros((law["capacity"],7))
        self.queue = np.zeros((DELAY,5))
        self.seen = np.zeros(1,dtype=int)

    def ask(self,touch,needs):
        action,request = super().ask(touch,needs)
        self.present = np.r_[touch,self.pads,action]
        return action,request

    def advance(self,outcome):
        slot = int(self.count[0])%DELAY
        if outcome is not None:
            start,end = outcome
            old = self.queue[slot]
            history = self.gate.stationary.copy()
            history[:2] = old[:4].reshape(2,2)
            key = self.gate.tissue.key(history,self.gate.motors[int(old[4])])
            assert np.array_equal(key,self.pending[slot])
            index = int(self.seen[0])%len(self.episodes)
            self.episodes[index] = np.r_[old,start-end]
            self.seen += 1
        self.queue[slot] = self.present
        return super().advance(outcome)


def evidence(residual):
    positive = np.maximum(0.,residual).mean(axis=0)
    negative = np.maximum(0.,-residual).mean(axis=0)
    return float(2*np.minimum(positive,negative).mean())


def subjects(address):
    # No interpolation across motor channels. Exclude isolated inputs.
    d = np.linalg.norm(address[:,None,:4]-address[None,:,:4],axis=-1)
    d[address[:,4,None]!=address[None,:,4]] = np.inf
    np.fill_diagonal(d,np.inf)
    return d.argmin(axis=1),np.isfinite(d.min(axis=1))


def allocation(weights,n):
    if weights.sum()<=0:
        return np.zeros(len(weights),dtype=int)
    quota = n*weights/weights.sum()
    counts = np.floor(quota).astype(int)
    counts[np.argsort(counts-quota,kind="stable")[:n-counts.sum()]] += 1
    return counts


DISPUTES = ("conflict","moved","uniform","peak","anchor")


class DisputeSleeper(DreamSleeper):
    def keys(self,addresses):
        g = self.gate
        history = g.stationary.copy()
        result = []
        for a in addresses:
            history[:2] = a[:4].reshape(2,2)
            result.append(g.tissue.key(history,g.motors[int(a[4])]))
        return np.array(result)

    def settle(self,episodes):
        self.address,index,self.visits = np.unique(episodes[:,:5],axis=0,
                                                  return_inverse=True,return_counts=True)
        index = index.ravel()
        self.contact = self.keys(self.address)
        predictions = self.contact @ self.memory[0]
        self.conflict = np.zeros(len(self.address))
        self.peak = np.zeros_like(self.conflict)
        for i,prediction in enumerate(predictions):
            residual = episodes[index==i,5:] @ self.axis.T-prediction
            self.conflict[i] = evidence(residual)
            self.peak[i] = np.abs(residual).mean(axis=1).max()
        self.partner,self.eligible = subjects(self.address)

    def imagine(self,arm):
        law = self.law["dispute"]
        weights = self.conflict.copy()
        if arm=="moved":
            weights[self.eligible] = np.roll(weights[self.eligible],1)
        elif arm=="uniform":
            weights.fill(1.)
        elif arm=="peak":
            weights = self.peak.copy()
        elif arm not in ("conflict","anchor"):
            raise ValueError(arm)
        self.counts = allocation(weights*self.eligible,law["questions"])
        candidates = []
        for i,n in enumerate(self.counts):
            a = self.address[i]
            b = self.address[self.partner[i]]
            for j in range(n):
                mix = 0. if arm=="anchor" else law["reach"]*(j+.5)/n
                candidates.append(a+mix*(b-a))
        self.imagined = np.array(candidates).reshape(-1,5)
        return self.keys(candidates) if candidates else np.empty((0,len(self.rows)))

    def begin(self,arm):
        self.mode_at_sleep = arm
        super().begin("questions" if arm in DISPUTES else arm)

    def select(self,source,arm):
        if self.mode_at_sleep not in DISPUTES:
            return super().select(source,arm)
        self.extra = self.imagine(self.mode_at_sleep)
        return spare(source,np.vstack((unit(source.T),self.extra)),self.law["keep"])
