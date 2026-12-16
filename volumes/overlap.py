"""Angular modes of the fractal branches meet before the stem's vector port."""
import numpy as np


def modes(node,orders):
    z=complex(*node["acceleration"])
    local=abs(z)*np.exp(1j*orders*np.angle(z))
    if not node["children"]:
        return local
    return .5*local+.25*sum(modes(c,orders) for c in node["children"])


class Ring:
    def __init__(self,spec):
        self.orders=np.asarray(spec["orders"])
        theta=2*np.pi*np.arange(spec["sites"])/spec["sites"]
        self.basis=np.exp(-1j*self.orders[:,None]*theta)
        self.scale=spec["scale"]

    def route(self,root,arrow):
        # Carry the actual plastic route's rotation and attenuation to each order.
        z=complex(*root["signal"])
        if not z:return np.zeros(len(self.orders),complex)
        gain=complex(*arrow)/z
        return modes(root,self.orders)*abs(gain)*np.exp(1j*self.orders*np.angle(gain))

    def read(self,spectrum,linear=False):
        field=(spectrum@self.basis).real
        if not linear:
            field=self.scale*np.tanh(field/self.scale)
        z=2*np.mean(field*self.basis[0].conj())
        return [float(z.real),float(z.imag)]

    def overlap(self,roots,signals):
        past,future=[self.route(root,arrow) for root,arrow in zip(roots,signals,strict=True)]
        total=(past+future)/2
        shifted=past*np.exp(1j*np.where(self.orders==1,0,self.orders*np.pi/4))
        pulse=self.read(total)
        linear=self.read(total,True)
        np.testing.assert_allclose(linear,np.mean(signals,axis=0),atol=1e-12,rtol=0)
        probes=dict(noSecond=self.read(total*(self.orders!=2)),noFourth=self.read(total*(self.orders!=4)),
                    shifted=self.read((shifted+future)/2),linear=linear,restored=pulse)
        return dict(pulse=pulse,probes=probes,
                    spectra=[[[float(z.real),float(z.imag)] for z in side] for side in (past,future)])
