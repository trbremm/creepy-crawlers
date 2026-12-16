"""Fixed Mendel recipes and independent memory branches for the T1 console."""
import math
from functools import lru_cache
from .roam import ROOT,load,digest,signature,reconnect,read_state

BRAINS={'rings':'Rings','effort':'Fatigue','soft':'Soft cloud','strong':'Storm','pair':'Twins','aster':'Aster','spark':'Spark'}
PLANAR={'odometry','light','feedback','rings'}


def recipe(key):
    from mendel import effort,hypercloud
    from .hypercloud import cards
    if key=='spark':
        from mendel.partners import yin
        return 'effort',yin()
    if key=='aster':
        from mendel import aster
        return 'aster',aster.grow(aster.write())
    if key=='effort':
        return 'effort',effort.grow(effort.write())
    return 'hypercloud',hypercloud.grow(cards()[key])


def branch(key,base=None):
    core,board=recipe(key)
    folder=(base or ROOT/'frankenbolt-console')/key
    folder.mkdir(exist_ok=True,parents=True)
    chain=digest([key,signature(board),*[(ROOT/'volumes'/f'{file}.mjs').read_text(encoding='utf-8-sig')
        for file in ('seams','resistance','critical_stream','effort',*(['hypercloud','aster'] if core=='aster' else ['hypercloud'] if core=='hypercloud' else []))]])
    state=None
    sessions=sorted(folder.glob('session-*'))
    for session in sessions:
        path=session/'window-01.json'
        if not path.exists():continue
        if key=='pair':
            doc=load(path)
            check=doc.pop('checksum')
            if (digest(doc)!=check or doc['brain']!=signature(board) or doc['body']!='SB-978B'
                    or doc['version']!=1):raise ValueError('incompatible paired memory')
            state={k:reconnect(doc['state'][k]) for k in ('left','right')}
        else:
            if key=='spark' and 'voice' in load(path)['state']:
                from .voice_memory import equipped
                core,board=equipped('spark',load(path)['state'])
            doc=read_state(path,board)
            if core=='voice_spark' and 'voice' not in doc['state']:
                raise ValueError('missing Spark voice')
            check=doc['checksum']
            state=reconnect(doc['state'])
        if doc['parent']!=chain:raise ValueError('incompatible brain lineage')
        chain=check
    return core,board,dict(state=state,checksum=chain),folder/f'session-{len(sessions)+1:06}'


class Scope:
    """Raw observation before sensory cuts. Never supplies input to a brain."""
    def __init__(self):
        self.path=[]
        self.xy=[0.,0.]
        self.prev=None
        self.levels={}
        self.readings={}
        self.last={}

    def meter(self,k,x,scale,unit,t):
        if not math.isfinite(x):return
        self.last[k]=t
        self.levels[k]=round(min(1,abs(x)/scale),3)
        self.readings[k]=f'{x:.2f}'.rstrip('0').rstrip('.')+unit

    def observe(self,s):
        t=s.get('t',0)
        p=s['ports']
        v=s.get('velocity',[0.,0.])
        if self.prev:
            before,w=self.prev
            if 0<t-before<=.4:
                for i in (0,1):self.xy[i]+=50*(t-before)*(v[i]+w[i])
        self.prev=t,v
        if not self.path or math.dist(self.xy,self.path[-1])>=.1:
            self.path.append([round(x,2) for x in self.xy])
            if len(self.path)>480:self.path=self.path[::2]
        if 'light' in s:self.meter('light',s['light'],250,' lx',t)
        if 'velocity' in p:self.meter('odometry',100*math.hypot(*v),20,' cm/s',t)
        for k,port,scale,unit in [('north','north',360,'°'),('orientation','attitude',180,'°'),
                ('gyro','gyroscope',180,'°/s'),('accel','accelerometer',2,' g'),
                ('power','voltage',4.2,' V'),('feedback','applied_roll',.024,''),
                ('ir','ir',2,''),('display','applied_leds',64,'')]:
            if port in p:
                value=p[port][-1] if k=='orientation' else math.hypot(*p[port])
                self.meter(k,value,scale,unit,t)
        if 'collision' in p:self.meter('impact',1,1,' hit',t)
        if 'message' in p:self.meter('ir',p['message'][0],255,'',t)
        if 'applied_matrix' in p and 'applied_leds' not in p:
            self.meter('display',math.hypot(*p['applied_matrix'][2:]),56,'',t)
        for k in list(self.levels):
            if t-self.last[k]>.65:
                del self.levels[k]
                del self.readings[k]

    def snapshot(self):
        return dict(path=self.path.copy(),levels=self.levels.copy(),readings=self.readings.copy(),
                    seconds=round(self.prev[0],1) if self.prev else 0)


@lru_cache(maxsize=1)
def example():
    from .roam import rows
    scope=Scope()
    frames=[]
    for r in rows(ROOT/'frankenbolt-effort/run-4/window-01.jsonl')[1:]:
        scope.observe(r['sample'])
        sample=scope.snapshot()
        sample['cm']=round(r['travel_m']*100)
        sample['points']=len(sample.pop('path'))
        frames.append(sample)
    return dict(frames=frames,path=scope.path)

