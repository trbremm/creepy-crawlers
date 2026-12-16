"""Local predictive savings, costly contact fields and offline consolidation."""
import numpy as np
from .oriented import Tissue
from .foresight import Bridge


class Contacts(Tissue):
    def __init__(self,board):
        super().__init__(board)
        self.cfg = board["plastic"]
        self.address = np.zeros((0,self.s["contacts"]))
        self.rest = np.zeros((2,0,len(self.axis)))
        self.credit = np.zeros((0,len(self.axis)))
        self.scale = np.ones(len(self.axis))
        self.cursor = 0

    def match(self,raw):
        return np.maximum(0.,np.einsum("ij,j->i",self.address,raw))**4

    def key(self,history,action):
        return self.match(super().key(history,action))

    def locate(self,history,motor):
        raw = super().key(history,motor)
        weights = self.match(raw)
        if len(weights) and weights.max()>self.cfg["match"]:
            return int(weights.argmax())
        if len(weights)>=self.cfg["capacity"]:
            j = int(self.credit.mean(1).argmin())
            self.address[j] = raw
            self.rest[:,j] = 0.
            self.credit[j] = 0.
            return j
        self.address = np.vstack((self.address,raw))
        self.credit = np.vstack((self.credit,np.zeros(len(self.axis))))
        self.rest = np.concatenate((self.rest,np.zeros((2,1,len(self.axis)))),axis=1)
        return len(weights)

    def update(self,history,motor,push):
        j = self.locate(history,motor)
        field = self.rest[0,j]
        target = self.axis @ -push
        # A predictive contact earns the squared error it saved over silence.
        benefit = target**2-(target-field)**2
        self.credit[j] += .35*(benefit-self.credit[j])
        field += self.s["yield_rate"]*(target-field)
        # Second, slower incident face. Its maintenance also costs heat.
        self.rest[1,j] += .36*(target-self.rest[1,j])

    def maintain(self,heat,mode):
        if not len(self.address):
            return
        cfg = self.cfg
        protection = np.clip(self.credit/.09,0.,1.)
        loss = cfg["floor"]+(cfg["decay"]+.035*heat)*(1-protection)
        if mode=="uniform":
            loss.fill(loss.mean())
        elif mode=="keep":
            loss.fill(cfg["floor"])
        self.rest *= 1-loss[None,:,:]

    def expense(self):
        # Address and credit upkeep plus the amplitudes of both stored faces.
        return .15*len(self.address)+np.abs(self.rest).sum()/len(self.axis)

    def prune(self):
        n = len(self.address)
        k = int(n*self.cfg["trim"])
        if not k:
            return
        before = np.mean(self.rest[0]**2,axis=0)
        keep = np.ones(n,dtype=bool)
        keep[np.argsort(self.credit.mean(1),kind="stable")[:k]] = False
        self.address = self.address[keep].copy()
        self.credit = self.credit[keep].copy()
        self.rest = self.rest[:,keep].copy()
        after = np.mean(self.rest[0]**2,axis=0)
        self.scale *= np.clip(np.sqrt((before+.001)/(after+.001)),.75,1.25)
        self.cursor %= len(self.address)

    def replay(self):
        if not len(self.address):
            return
        # Circulate one retained address per tick. No world or recorded path.
        j = self.cursor%len(self.address)
        weights = self.match(self.address[j])
        predicted = np.einsum("i,ij->j",weights,self.rest[0])
        delta = self.rest[1,j]-predicted
        self.rest[0] += self.cfg["replay"]*weights[:,None]*delta
        self.cursor = (j+1)%len(self.address)


class Sleeper(Bridge):
    def __init__(self,board,seed,mode):
        super().__init__(board,seed)
        self.tissue = Contacts(board)
        self.mode = mode

    def approach(self,texture,strain):
        self.stationary[0] = texture
        # The inherited motor reader sums the two faces. During readout expose
        # only the working face, scaled by the local receptor calibration.
        t = self.tissue
        store = t.rest
        t.rest = np.stack((store[0]*t.scale,np.zeros_like(store[1])))
        try:
            return self.intend(strain,0.)
        finally:
            t.rest = store

    def contact(self,direction,push):
        self.tissue.update(self.stationary,self.motors[int(direction>0)],push)

    def quiet(self,prune,replay):
        if prune:
            self.tissue.prune()
        if replay:
            self.tissue.replay()
