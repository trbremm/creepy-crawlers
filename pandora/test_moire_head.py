"""Separate head positioning from the stored motor contacts."""
import json
import subprocess
import unittest
from mendel.curved_inquiry import reader
from .cajal_school import ROOT


def sweep():
    script = """
    import {geometry} from './volumes/curved_inquiry.mjs';
    import {readFileSync} from 'node:fs';
    const c=JSON.parse(readFileSync(0,'utf8'));
    const out={};
    for(const reader of ['fixed','pair','direct','single','common','reverse','slip']){
      out[reader]=0;
      for(let t=-330;t<=330;t++){
        const nodes=[{angle:t/1000,children:[1,2]}, {parent:0,side:1}, {parent:0,side:-1}];
        const [l,r]=geometry(nodes,c,{reader})[0];
        if(l===1 && r===2) out[reader]++;
      }
    }
    console.log(JSON.stringify(out));
    """
    raw = subprocess.check_output(['node','--input-type=module','-e',script],
        cwd=ROOT, input=json.dumps(reader(11,'pair')).encode())
    counts=json.loads(raw)
    assert counts['pair']==counts['direct']==counts['common']==661
    assert counts['single']==counts['fixed']<661
    assert counts['reverse']<counts['pair'] and counts['slip']<counts['pair']
    return counts


class HeadPosition(unittest.TestCase):
    def test_matched_sweep(self):
        self.assertEqual(sweep(), {
            "fixed": 395, "pair": 661, "direct": 661, "single": 395,
            "common": 661, "reverse": 201, "slip": 456,
        })


if __name__ == '__main__':
    print(sweep())
