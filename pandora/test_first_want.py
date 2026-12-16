"""Intrinsic reward and memory controls without a hive, database or live BOLT."""
import json
import subprocess
import unittest

from . import first_want as want


class FirstWantTest(unittest.TestCase):
    def test_forecast_comparison_and_memory(self):
        script = """
import {readFileSync} from 'node:fs';
import assert from 'node:assert/strict';
import {explorer} from './pandora/first_want.mjs';
const program=JSON.parse(readFileSync(0,'utf8'));
const pool=[{name:'east',slot:30},{name:'north',slot:30},{name:'wait',slot:0}];
for(const initial of pool){
  const cfg={program,plan:{first:initial.name,rate:.5}};
  const b=explorer(cfg);
  assert.equal(b.choose(pool),initial);
  for(const a of pool){
    const trace=a===initial?[0,10]:[0,0];
    assert.equal(b.observe(a,trace).progress,0);
    const second=b.observe(a,trace);
    assert.equal(second.progress>0,a===initial);
  }
  assert.equal(b.choose(pool),initial);
  const resumed=explorer(cfg,JSON.parse(JSON.stringify(b.memory)));
  assert.equal(resumed.choose(pool),initial);
  assert.deepEqual(resumed.observe(initial,[0,10]),b.observe(initial,[0,10]));
  assert.throws(()=>b.observe(initial,[null,0]));
  assert.throws(()=>b.observe(initial,[0]));
  let last;
  for(let i=0;i<30;i++)last=b.observe(initial,[0,10]);
  assert.ok(Math.abs(last.progress)<.001);
  assert.notEqual(b.choose(pool),initial);
  assert.ok(b.observe(initial,[0,-10]).progress<.001);
}
"""
        program = want.engine.Compiler(want.gene()).build(prune_dead=True)
        subprocess.run(["node", "--input-type=module", "-e", script],
                       cwd=want.creature.ROOT, input=json.dumps(program), text=True, check=True)

    def test_untrusted_plan(self):
        with self.assertRaises(ValueError):
            want.plan_for(lambda *args, **kwargs: "drive / 0.4", "test", [])
        with self.assertRaises(ValueError):
            want.plan_for(lambda *args, **kwargs: "wait / -1", "test", [])

