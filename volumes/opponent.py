"""One wave sheet with local elastic traces and yielding motor contacts."""
import torch


class Sheet:
    def __init__(self,K,faces,shape,seed,device,internal=False):
        self.shape=shape
        self.n=len(K)
        rng=torch.Generator(device=device).manual_seed(seed)
        self.K=torch.as_tensor(K,device=device,dtype=torch.float32)
        self.F=torch.as_tensor(faces,device=device,dtype=torch.float32)
        self.interior=1-self.F.sum(0)
        self.random=lambda:torch.rand((*shape,self.n),device=device,generator=rng)
        self.mass=.90+.20*self.random()
        # Asymmetric local stiffness and weak lateral contacts between
        # corresponding sites of neighbouring patches. Periodic outer edges.
        self.k=.94+.12*self.random()
        self.shifts=[]
        for axis,width in enumerate(shape):
            if width>1:
                self.shifts.append((axis,.01+.025*self.random()))
        self.z=torch.zeros_like(self.mass)
        self.rest=torch.zeros((2,*self.mass.shape),device=device)
        self.internal=internal
        self.links=self.rest
        self.reset()

    def reset(self):
        self.x=self.z.clone()
        self.v=self.z.clone()
        self.fast=self.z.clone()
        self.slow=self.z.clone()

    def integrate(self,force):
        stress=(self.x@self.K)*self.k
        for axis,g in self.shifts:
            dim=axis-self.mass.ndim
            flux=g*(self.x-self.x.roll(1,dim))
            stress+=flux-flux.roll(-1,dim)
        retention=.92+.07*self.links if self.internal else .92
        self.v=retention*self.v+(force@self.F-stress)/self.mass
        self.x=self.x+self.v
        return self.x.square()+self.v.square()

    def excite(self,force,separate=False):
        energy=self.integrate(force)
        # Diagnostic only. Two independent solves remove the cross term.
        if separate:energy=energy.sum(0)
        if energy.ndim!=self.fast.ndim:
            self.fast=torch.zeros_like(energy)
            self.slow=torch.zeros_like(energy)
        self.fast.lerp_(energy,.25)
        self.slow.lerp_(energy,.015)
        self.strain=(self.fast-self.slow)/(self.fast+self.slow+.004)*self.interior
        return self.strain

    def deform(self,dose,plasticity):
        # A contact can yield in either direction from its neutral position.
        self.rest.addcmul_(dose[:,None,None,None],self.strain,value=plasticity)
        self.rest.clamp_(-1,1)

    def port(self,contacts,drive):
        if self.internal:
            # Identical tensile response at every interior spring. Only
            # propagation inside the wave medium is allowed to change.
            return (3*drive)*(self.fast/(.05+self.fast)*self.interior).flatten(1).mean(1)
        # Local work projected on the existing exploration field. No phase,
        # pairing, global class choice or fitted decoder.
        return (3*drive)*(contacts*self.strain).flatten(1).mean(1)

