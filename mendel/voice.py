"""Grow a six-neighbour organ between the channel receptors and five expression taps."""
import json
from . import partners


def write(name):
    if name not in ("spark","yang"):
        raise ValueError("Unknown founder")
    return dict(format="ear-voice-v1", founder=name, shape=[5,5,7], substeps=3,
                lateral=.075, axial=.29, damping=.87, restore=.025,
                plasticity=.045, fatigue=6., coupling=.65, copy=.45,
                ears=[[2,0],[3,1],[4,2],[3,3],[2,4],[1,3],[0,2],[1,1]],
                taps=[[2,1],[3,1],[3,2],[2,0],[1,1]])


def grow(card):
    gene=write(card["founder"])
    if json.dumps(gene,sort_keys=True)!=json.dumps(card,sort_keys=True,allow_nan=False):
        raise ValueError("Invalid voice organ")
    board=partners.yin() if gene["founder"]=="spark" else partners.yang()
    nx,ny,nz=gene["shape"]
    def index(x,y,z):
        return x+nx*(y+ny*z)
    edges=[]
    for z in range(nz):
        for y in range(ny):
            for x in range(nx):
                a=index(x,y,z)
                for dx,dy,dz in ((1,0,0),(0,1,0),(0,0,1)):
                    if x+dx<nx and y+dy<ny and z+dz<nz:
                        edges.append([a,index(x+dx,y+dy,z+dz),dz,int(dz and z==nz//2)])
    # Same spatial readout as volumes/curious.mjs. Opposite faces
    # pull the two existing contacts with opposite normals.
    n=len(board["bonds"])
    ports=[]
    for i,(x,y) in enumerate(gene["taps"],14):
        ports.append([index(x,y,nz-1),index(nx-1-x,ny-1-y,nz-1),
                      (19*i+3)%n,(23*i+1)%n])
    board["voice"]=dict(**gene,edges=edges,ports=ports,
                        inputs=[index(x,y,0) for x,y in gene["ears"]])
    return board
