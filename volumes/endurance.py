"""Fast pressure memory, two time projections and a separate need for stimulation."""
from pathlib import Path
import numpy as np
from .pain import Alarm
from .oriented import Tissue


class Texture:
    """One batch item per independent strip. Rebuild the contact history each visit."""
    def __init__(self, seeds):
        import torch
        from neurons.plastic import PlasticRing, Rule
        source = Path(__file__).resolve().parents[1]/"library/parts/habit_links_s1.pt"
        weights = torch.load(source, weights_only=True, map_location="cpu")
        rule = Rule()
        rule.load_state_dict({k[5:]:v for k,v in weights.items() if k.startswith("rule_")})
        self.n = len(seeds)
        self.ring = PlasticRing({k:v for k,v in weights.items() if not k.startswith("rule_")},
                                16,1.,np.random.default_rng(116),self.n,rule=rule)
        # Same Gaussian touch and bump-height projection as neurons/habit_school.py.
        angles = np.arange(16)*2*np.pi/16
        points = np.array([np.random.default_rng(i).uniform(-np.pi,np.pi) for i in seeds])
        d = (angles[None,:]-points[:,None]+np.pi)%(2*np.pi)-np.pi
        self.bump = torch.tensor(np.exp(-.5*(d/(.6*2*np.pi/16))**2),dtype=torch.float32)
        self.blank = torch.zeros((self.n,16,2))

    def pulse(self, bump, other):
        import torch
        x = self.blank.clone()
        x[torch.arange(self.n),:,torch.as_tensor(other,dtype=torch.long)] = bump
        heights = []
        for tick in range(9):
            y = self.ring.step(x if tick<3 else self.blank)
            if 1 <= tick <= 3:
                heights.append((y*bump).sum(1)/bump.square().sum(1))
        return torch.stack(heights).mean(0).numpy()

    def approach(self, repeated):
        import torch
        self.ring.reset(self.n)
        old = torch.where(torch.as_tensor(repeated)[:,None],self.bump,self.bump.roll(8,1))
        for _ in range(4):
            self.ring.step(self.blank)
        for i in range(9):
            peak = self.pulse(old,[0]*self.n)
            if i == 0:
                self.first = peak
        return self.loss(self.pulse(self.bump,[0]*self.n))

    def finish(self, changed):
        return self.loss(self.pulse(self.bump,changed))

    def loss(self, peak):
        return np.clip(1.-peak/np.maximum(self.first,.001),0.,1.).astype(float)


class Endure(Alarm):
    def __init__(self, board, seed):
        super().__init__(board,seed,"RG")
        self.interest = Tissue(board)
        self.inverse = np.linalg.pinv(self.tissue.axis)

    def novelty_key(self):
        h = self.stationary.copy()
        h[0,0] = .08*self.boredom
        return h

    def sensitivity(self, cut):
        return 1., .17

    def choose(self, needs, cut=None):
        axis = self.tissue.axis
        drive = axis @ needs
        if cut=="drive":
            drive.fill(0)
        strain, curiosity = self.sensitivity(cut)
        pressures, self.forecasts = [], []
        for port in self.motors:
            key = self.tissue.key(self.address,port)
            even,odd = np.einsum("i,kij->kj",key,self.tissue.rest)
            near, late = even+odd, even-odd
            key = self.interest.key(self.novelty_key(),port)
            even,odd = np.einsum("i,kij->kj",key,self.interest.rest)
            stimulation = even+odd
            familiar = even-odd
            if cut=="empty":
                for field in (near,late,stimulation,familiar):
                    field.fill(0)
            # Untried contacts initially excite both motor sheets. Experience
            # replaces this optimism with felt changes. Texture has its own drive.
            texture = np.sum(axis,axis=1)
            want = 0. if cut in ("boredom","drive") else self.boredom
            p = (strain*near+self.reach*late)*drive + curiosity*want*texture*stimulation
            p += .21*texture*(texture-familiar)
            pressures.append(p)
            self.forecasts.append([list(self.inverse@f) for f in (near,late,stimulation)])
        active = self.rng.normal(0,.35,(2,len(drive)))
        for _ in range(6):
            spread = active @ self.links.T
            active = np.tanh(pressures+.55*spread-.4*spread[::-1])
        signal = active.mean(axis=1) @ self.motors
        return dict(depth=int(signal[0]>0),field=active.mean(axis=1).tolist())

    def feel_result(self, stop, before, immediate, final, after):
        motor = self.motors[stop]
        self.tissue.write(self.address,[motor],[[before-immediate,immediate-final]])
        self.interest.write(self.novelty_key(),[motor],[[[self.boredom-after]*2,[1.,1.]]])
