"""Replay only the original dormant arm and freeze the moment of connection."""
import json
import numpy as np
import dormant as d


def main():
    first = json.loads((d.Path(__file__).with_name('dormant.json')).read_text())
    out = {}
    for seed in d.b.SEEDS:
        events = []
        result,layer = d.evolve(seed,'dormant',events)
        saved = first[str(seed)]['dormant']
        assert all(saved[k]==v for k,v in result.items())
        assert np.array_equal(layer,saved['layer'])
        assert len(events)==saved['direct']
        for e in events:
            x = np.array(e['layer'])
            assert np.allclose(d.signal(x,d.geometry(seed)),e['signals'])
            assert (np.array(e['signals'])>0).tolist()==[False,True,True,False]
            assert np.array_equal(d.signal(x*0,d.geometry(seed)),d.OLD)
        events[0]['replay'] = d.dialogue(seed,np.array(events[0]['layer']))
        out[seed] = events
        print(seed,[(e['lineage'],e['switch'],e['births']) for e in events],flush=True)
    d.Path(__file__).with_suffix('.json').write_text(json.dumps(out,indent=2))


if __name__=='__main__':
    main()
