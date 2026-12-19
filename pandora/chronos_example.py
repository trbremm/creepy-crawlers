"""Build a short simulated inspection loop. No radio, devices or saved sessions."""
import gzip
import json
import math
from .bolt_trial import controller,ROOT
from .compass import Arena


def roll(key,seed):
    a=Arena(key,seed,extent=(.47,.35))
    cmd=dict(speed=0.,heading=0.)
    light=dict(panel=key=='yin')
    frames=[]
    with controller(live=True,cord=True) as step:
        for i in range(260):
            sample=a.advance(cmd,.1)
            sample['light']=light
            cmd=step(sample,i)
            mind=cmd['mind']
            ink=mind['ink']
            light.update(own=ink['rgb'],ack=ink['id'],displayed=ink['line'])
            assert len(mind["fields"])==5 and all(len(f[1])==236 for f in mind['fields'])
            frames.append(dict(t=round(sample['t'],1),position=sample['position'],
                acceleration=sample['accelerometer'],attitude=sample['attitude'],
                gyroscope=sample['gyroscope'],velocity=math.hypot(*sample['velocity']),
                motor=round(cmd['speed']*200),heading=cmd['heading'],action=mind['action'],
                chorus=mind['chorus'],vote=mind['vote'],wave=mind['wave'],
                impulse=mind['impulse'],ink=ink,fields=mind['fields']))
    return frames


if __name__=='__main__':
    data={name:roll(name,seed) for name,seed in [('yin',71),('yang',97)]}
    payload=json.dumps(data,allow_nan=False,separators=(',',':')).encode()
    (ROOT/'sphero/chronos-example.json.gz').write_bytes(gzip.compress(payload,mtime=0))
