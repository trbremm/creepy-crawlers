"""Prepare separate offline sensory fields for the optional twin port."""
import json
from pathlib import Path
import subprocess
from mendel import hemispheres
from .cord_life import ROOT,encode,NAMES
from .tide_match import ambiguous


def prepare(folder):
    folder.mkdir(parents=True,exist_ok=True)
    board=hemispheres.grow(hemispheres.persistence())
    for name in NAMES:
        values=[r[2] for r in ambiguous(name,1103,220,True)]
        state=subprocess.check_output(['node','--input-type=module','-e',"""
          import {returns} from './volumes/cord-return.mjs';
          import {readFileSync} from 'node:fs';
          const {g,values}=JSON.parse(readFileSync(0,'utf8'));
          const field=returns(g);
          for(const y of values)field.observe(y);
          field.gap();
          console.log(JSON.stringify(field.save()));
        """],cwd=ROOT,input=encode(dict(g=board['body']['ears']['returns'],values=values)))
        data=json.loads(state)
        assert data['lessons']==len(values)-3 and data['sites']
        (folder/(name+'.json')).write_bytes(encode(dict(name=name,field=data)))
        print(name,data['lessons'],len(data['sites']),flush=True)


if __name__=='__main__':
    import sys
    prepare(Path(sys.argv[1]))
