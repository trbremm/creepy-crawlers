"""Only disposable synthetic inputs. Exercise the real Pandora entry point."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from mendel import ouro_scope
from .intake import Memory, tokens


class Hive4(unittest.TestCase):
    def test_branch_and_boundary(self):
        m = Memory()
        m.feed(b"red light stops\nblue light goes\nred light stops\nblue light goes")
        self.assertEqual(m.suggest("blue light")[-1]["depth"],2)
        self.assertEqual(m.suggest("red light")[-1]["depth"],1)
        self.assertEqual(m.suggest("stops")[-1]["depth"],0)
        self.assertEqual(m.suggest("light goes",True)[-1]["candidates"][0][0],"blue")
        self.assertEqual(m.neighbours("missing"),[])

    def test_utf8(self):
        self.assertEqual(tokens("CAFÉ ação 月光"),tokens("cafe\u0301 AÇÃO 月 光"))
        m = Memory()
        self.assertTrue(m.feed("月光".encode()))
        self.assertEqual(m.suggest("月")[-1]["candidates"],[("光",1)])
        self.assertFalse(m.feed("月光".encode()))

    def test_no_answer(self):
        with self.assertRaises(ValueError):
            ouro_scope.grow(dict(ouro_scope.write(),answer=1))

    def test_restart(self):
        with tempfile.TemporaryDirectory() as d:
            target = Path(d)/"m.ouro.gz"
            def invoke(*args, raw=b""):
                return json.loads(subprocess.check_output(
                    [sys.executable,"-B","-m","pandora","hive4","--memory",str(target),*args],input=raw))
            raw = b"the red moth rests\nthe blue moth flies"
            self.assertEqual(invoke("eat","-",raw=raw)["added"],1)
            saved = target.read_bytes()
            self.assertEqual(invoke("eat","-",raw=raw)["added"],0)
            self.assertEqual(invoke("recall","red")[-1]["candidates"],[["moth",1]])
            self.assertEqual(invoke("recall","rests","--before")[-1]["candidates"],[["moth",1]])
            self.assertEqual(invoke("similar","red")[0][0],"blue")
            self.assertEqual(target.read_bytes(),saved)
            self.assertEqual(invoke("eat","-",raw=b"red leaf")["documents"],2)
            self.assertEqual(invoke("recall","red")[-1]["alternatives"],2)
            self.assertEqual(invoke("stream","--every","3",raw=b"red leaf\nred rock\nred rock\n")["added"],1)
            self.assertEqual(invoke("recall","red")[-1]["alternatives"],3)
