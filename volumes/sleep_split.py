"""Competition between opposite forecast errors at a common sensory address."""
import numpy as np
from .disagreement import Witness
from .recurrence import DELAY


class Recorder(Witness):
    state = Witness.state+("past","last","contexts","waiting")

    def __init__(self,gate,law):
        super().__init__(gate,law)
        self.past = np.zeros(17)
        self.last = np.zeros(2)
        self.contexts = np.zeros((law["capacity"],31))
        self.waiting = np.zeros((DELAY,31))

    def ask(self,touch,needs):
        self.early = np.r_[self.past,self.last]
        return super().ask(touch,needs)

    def advance(self,outcome):
        # Alarm's release address exists before the interrupt and delivery.
        # It is retained until the next contact. No delivery flag enters.
        pressure = self.gate.address.ravel().copy()
        slot = int(self.count[0])%DELAY
        if outcome is not None:
            self.contexts[int(self.seen[0])%len(self.episodes)] = self.waiting[slot]
            self.last[:] = outcome[0]-outcome[1]
        self.waiting[slot] = np.r_[self.early,pressure]
        self.past[:] = np.r_[self.present,pressure]
        return super().advance(outcome)


def coordinates(context,arm):
    # Fixed port scales for touch, motor, pressure trace and felt recovery.
    history = context[:,:19] / np.array([.12]*4+[1.]+[.055]*12+[.52]*2)
    contact = context[:,19:]/.055
    if arm=="early":
        return history
    if arm=="pressure":
        return contact
    return np.column_stack((history,contact))


def compete(x,y,forecast,law):
    """One local two-sided readout per site. The unsplit answer is the mean."""
    n = len(y)
    pooled = y.mean(axis=0)
    above = (y>forecast+1e-12).astype(float)
    below = (y<forecast-1e-12).astype(float)
    def prototype(votes):
        return (votes.T @ x)/np.maximum(votes.sum(axis=0)[:,None],1)
    high,low = prototype(above),prototype(below)
    direction = high-low
    midpoint = (high+low)*.5
    threshold = (midpoint*direction).sum(axis=1)
    right = (x @ direction.T > threshold).astype(float)
    minimum = law["minimum"]
    active = ((above.sum(axis=0)>=minimum)&(below.sum(axis=0)>=minimum)&
              (right.sum(axis=0)>=minimum)&(n-right.sum(axis=0)>=minimum)&
              (np.linalg.norm(direction,axis=1)>1e-10))
    def branch(votes):
        estimate = ((votes*y).sum(axis=0)+law["prior"]*pooled)/(votes.sum(axis=0)+law["prior"])
        return np.where(active,estimate,pooled)
    return dict(direction=direction,threshold=threshold,pool=pooled,active=active,
                left=branch(1-right),right=branch(right))


class SplitMemory:
    def __init__(self,reader,law,arm):
        self.reader,self.law,self.arm = reader,law,arm
        self.maps = {}

    def original(self,a):
        return self.reader.keys(np.array([a]))[0] @ self.reader.memory[0]

    def sleep(self,episodes,contexts,shuffle=None):
        self.maps.clear()
        for a in np.unique(episodes[:,:5],axis=0):
            mask = (episodes[:,:5]==a).all(axis=1)
            y = episodes[mask,5:] @ self.reader.axis.T
            x = coordinates(contexts[mask],self.arm)
            if shuffle is not None:
                x = x[shuffle.permutation(len(x))]
            self.maps[tuple(a)] = compete(x,y,self.original(a),self.law)

    def predict(self,addresses,contexts,cut=None):
        output = np.empty((len(addresses),len(self.reader.axis)))
        active = np.zeros_like(output,dtype=bool)
        x = coordinates(contexts,self.arm)
        for a in np.unique(addresses,axis=0):
            mask = (addresses==a).all(axis=1)
            m = self.maps.get(tuple(a))
            if m is None or cut=="original":
                output[mask] = self.original(a)
                continue
            active[mask] = m["active"]
            if cut=="pool":
                output[mask] = m["pool"]
                continue
            choose = x[mask] @ m["direction"].T > m["threshold"]
            if cut=="exchange":
                choose = ~choose
            output[mask] = np.where(choose,m["right"],m["left"])
        return output,active


def choose_channel(x,y,forecast,law):
    """Compete sites' proposed forks on records excluded from their fit."""
    folds = law["folds"]
    scores = np.zeros((folds,x.shape[1]+1))
    for f in range(folds):
        held = np.arange(len(y))%folds==f
        if not held.any() or held.all():
            return -1
        train = y[~held]
        scores[f,-1] = np.square(y[held]-train.mean(axis=0)).sum()
        for j in range(x.shape[1]):
            col = x[:,j:j+1]
            fork = compete(col[~held],train,forecast,law)
            right = col[held] @ fork["direction"].T > fork["threshold"]
            guess = np.where(right,fork["right"],fork["left"])
            scores[f,j] = np.square(y[held]-guess).sum()
    total = scores.sum(axis=0)
    wins = (scores[:,:-1]<scores[:,[-1]]).sum(axis=0)
    allowed = ((wins>=law["required_wins"])&
               (total[:-1]<(1-law["improvement"])*total[-1]))
    return int(np.argmin(np.where(allowed,total[:-1],np.inf))) if allowed.any() else -1


class ChannelContest(SplitMemory):
    def sleep(self,episodes,contexts,shuffle=None):
        self.maps.clear()
        self.winners = {}
        for a in np.unique(episodes[:,:5],axis=0):
            mask = (episodes[:,:5]==a).all(axis=1)
            y = episodes[mask,5:] @ self.reader.axis.T
            x = coordinates(contexts[mask],self.arm)
            if shuffle is not None:
                x = x[shuffle.permutation(len(x))]
            original = self.original(a)
            j = choose_channel(x,y,original,self.law)
            self.winners[tuple(a)] = j
            selected = np.zeros_like(x)
            if j>=0:
                selected[:,j] = x[:,j]
            self.maps[tuple(a)] = compete(selected,y,original,self.law)
