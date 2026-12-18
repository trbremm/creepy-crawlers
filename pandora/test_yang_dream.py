"""Public, offline controls. No access to a paired device or private checkpoint."""
import json
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from .yang_dream import CORE, FILES, ROOT, core_command, genes, run, starting


class DreamTests(unittest.TestCase):
    def test_genome(self):
        card = genes.write()
        board = genes.grow(card)
        self.assertEqual(board.pop("sleep"), card["sleep"])
        self.assertEqual(board, genes.partner_thump.grow(card["parent"]))
        card["sleep"]["budget"] += 1
        with self.assertRaises(ValueError):
            genes.grow(card)

    def test_public_start(self):
        with patch.dict(os.environ):
            os.environ.pop("YANG_DREAM_CHECKPOINT", None)
            board, state = starting()
            self.assertIsNone(state)
            row = run(board, state, 3, "cycle", False)
            self.assertEqual(len(set(row["ids"])), 8)
            with TemporaryDirectory() as tmp:
                os.environ["YANG_DREAM_CHECKPOINT"] = str(Path(tmp)/"absent.json")
                with self.assertRaises(FileNotFoundError):
                    starting()

    def test_motion_rehearsal(self):
        cmd = core_command(CORE)
        cmd[2:2] = ["--allow-fs-read="+f for f in FILES]
        prefix, sep, _ = cmd[-1].partition("for await(const line")
        self.assertTrue(sep)
        cmd[-1] = prefix + """
import assert from 'node:assert/strict';
import {develop as dreamBrain} from './volumes/yang_dream.mjs';
for await(const line of createInterface({input:process.stdin})){
  const board=JSON.parse(line);
  const parent=grow(board), child=dreamBrain(grow,board);
  assert.deepEqual(child.dream(),[]);
  assert.throws(()=>child.dream('bogus'));
  for(let i=0;i<67;i++){
    const velocity=[.02*Math.sin(i),.01*Math.cos(i)];
    const p={t:i/10,light:0,velocity,ports:{velocity,applied_roll:[.02,0],
      accelerometer:[0,0,1]}};
    assert.deepEqual(child.sense(p,{eye:true}),parent.sense(p,{eye:true}));
  }
  const before=child.save(), restored=dreamBrain(grow,board,structuredClone(before));
  assert.equal(before.sleep.events.length,64);
  assert.equal(before.sleep.events[0].tick,4);
  const order=[...before.sleep.events].sort((a,b)=>b.error-a.error).slice(0,8).map(e=>e.tick);
  const mixed=dreamBrain(grow,board,structuredClone(before));
  const ids=mixed.dream();
  assert.equal(new Set(ids).size,8);
  assert.deepEqual(ids.slice(4),order.slice(0,4));
  const ordinary=before.sleep.events.filter(e=>!order.slice(0,4).includes(e.tick));
  assert.deepEqual(ids.slice(0,4),[7,22,37,52].map(i=>ordinary[i].tick));
  assert.deepEqual(mixed.dream(),[]);
  assert.deepEqual(restored.dream('none'),[]);
  assert.deepEqual(restored.save(),before);
  assert.deepEqual(child.dream('priority'),order);
  assert.deepEqual(restored.dream('uniform'),[8,16,24,32,40,48,56,64]);
  const after=child.save();
  assert.notDeepEqual(after.aster.even,before.aster.even);
  assert.notDeepEqual(after.aster.even,restored.save().aster.even);
  assert.deepEqual(child.dream(),[]);
  const resume=dreamBrain(grow,board,JSON.parse(JSON.stringify(after)));
  assert.deepEqual(resume.dream(),[]);
  const p={t:6.7,velocity:[0,0],light:0,ports:{velocity:[0,0],applied_roll:[0,0]}};
  assert.deepEqual(resume.sense(p,{eye:true}),child.sense(p,{eye:true}));
  before.sleep.events[0].error=-1;
  assert.throws(()=>dreamBrain(grow,board,before));
  assert.equal(attempts,0);
}
"""
        subprocess.run(cmd, cwd=ROOT, input=json.dumps(genes.grow(genes.write())).encode(), check=True)
