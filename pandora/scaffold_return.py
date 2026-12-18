"""Reoffer optional help to the independently trained state."""
import json
from .scaffold_cart import OUT, PATHS, develop, prepare, block
from volumes.motor_branch import MotorBranch


def again(row):
    seed = row['seed']
    baseline = json.loads((OUT/f'{seed}.json').read_bytes())
    original = prepare(row)
    result = []
    for polarity in (0,1):
        net = MotorBranch.restore(original.checkpoint())
        first = block(net,5000+seed,polarity,'fade')
        assert first==baseline['twins'][polarity]['fade']
        saved = net.checkpoint()
        cold = develop(row,0)
        cold.rng.setstate(original.rng.getstate())
        arms = dict(cold=block(cold,5000+seed,polarity,'fade'))
        for name,change,mode in [('reverse',1,'request'),('stable',0,'request'),('cut',1,'none')]:
            arms[name]=block(MotorBranch.restore(saved),6000+seed,polarity^change,mode,128)
        result.append(arms)
    return result


if __name__ == '__main__':
    import sys
    lo,hi = map(int,sys.argv[1:])
    for row in json.loads(PATHS.read_bytes()):
        if lo<=row['seed']<hi:
            (OUT/f"return-{row['seed']}.json").write_text(json.dumps(again(row))+'\n',encoding='utf8')
            print(row['seed'],flush=True)
